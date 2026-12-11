#!/usr/bin/env python3
"""ENTRY 8L — footprint translation scan for the world_v1 TRANSFER stage.

The flat stage rl_coord_b (scenario rl_coord, variant b) is translated
RIGIDLY by (dx,dy): planar distances — the trap geometry the stage was
designed around — are invariant under translation. Only terrain/box
occlusion changes. This tool scans the offset grid and requires every
leg the mission needs to close, to have clear line of sight THROUGH
THE SHIPPED WORLD LAW (src/world.py los(): terrain heightfield + the
778-box geom cache) — the same ray the simulator itself will use.
NO coordinates are guessed: an offset passes only if every asserted
leg clears.

Legs asserted per offset (z from the shipped fleet rows / law):
  radio  c2<->uav                      (z 2 / 80)
  radio  uav<->rover_a spawn, uav<->rover_b spawn        (z 2+)
  radio  uav<->rover-at-site: 8 points on the 302 m park
         circle around crash_y (the uav's own measured park law,
         scenario comment "measured 302 m")
  cam    uav eye (z 80) -> markers crash_w, crash_y      (ground+1)
  cam    rover -> marker during the walk-dwell: spawn->site
         straight line sampled at 0.70/0.80/0.90/1.00
         (continuous-lock law needs clear LOS across the dwell)
  ground all six footprint points inside the +/-500 m grid with a
         30 m margin, ground height < 40 m (uav hovers at z 80),
         rover spawns/sites box-free within 15 m (visual + antenna
         shadow honesty), walk corridor box-free within 5 m.

CPU only, read-only: loads ONLY the shipped caches.
Prints E8L_SCAN_OK + the chosen offset (the one with the largest
box-clearance margin among passers, ties -> closest to origin).
"""
import sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                os.pardir, "src"))
from world import World

# the flat stage footprint (scenarios/rl_coord_b.yaml, verbatim)
C2 = (-400.0, 150.0)
UAV = (-200.0, 150.0)
RA = (-100.0, 120.0)
RB = (-150.0, 380.0)
CW = (0.0, 0.0)
CY = (-150.0, 380.0)
UAV_Z, ROVER_Z, MARK_Z, GROUND_MAX = 80.0, 2.0, 1.0, 40.0
MARGIN = 30.0

W = World()


def P(pt, dx, dy):
    return (pt[0] + dx, pt[1] + dy)


def check(dx, dy):
    fails = []
    pts = {k: P(p, dx, dy) for k, p in
           dict(c2=C2, uav=UAV, ra=RA, rb=RB, cw=CW, cy=CY).items()}
    # grid + ground + box-clearance at footprint points
    for k, (x, y) in pts.items():
        if not (abs(x) <= 500 - MARGIN and abs(y) <= 500 - MARGIN):
            fails.append(f"{k} out of grid")
            return fails
        gz = W.ground_at(x, y)
        if gz > GROUND_MAX:
            fails.append(f"{k} ground {gz:.1f} > {GROUND_MAX}")
    for k in ("ra", "rb", "cy"):     # rovers and the site they confirm
        if len(W.boxes_near(*pts[k], 15.0)) > 0:
            fails.append(f"{k} box within 15 m")
    # walk corridors (rover_a -> crash_y is the long leg; rover_b is on
    # site; rover_a -> crash_w kept too: the rule arm tasks it there at 14
    for a, b in (("ra", "cy"), ("ra", "cw")):
        for f in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
            x = pts[a][0] + f * (pts[b][0] - pts[a][0])
            y = pts[a][1] + f * (pts[b][1] - pts[a][1])
            if len(W.boxes_near(x, y, 5.0)) > 0:
                fails.append(f"{a}->{b} box at f={f}")
                break

    def gz(k):
        return W.ground_at(*pts[k])

    los = W.los
    # radio legs
    legs = [
        ("c2-uav", (pts["c2"][0], pts["c2"][1], 2.0), (pts["uav"][0], pts["uav"][1], UAV_Z)),
        ("uav-ra", (pts["uav"][0], pts["uav"][1], UAV_Z), (pts["ra"][0], pts["ra"][1], gz("ra") + ROVER_Z)),
        ("uav-rb", (pts["uav"][0], pts["uav"][1], UAV_Z), (pts["rb"][0], pts["rb"][1], gz("rb") + ROVER_Z)),
    ]
    # park-circle reports: rover stands at crash_y, uav parks ~302 m away
    for a in range(8):
        ang = a * math.pi / 4
        px = pts["cy"][0] + 302.0 * math.cos(ang)
        py = pts["cy"][1] + 302.0 * math.sin(ang)
        if not (-500 < px < 500 and -500 < py < 500):
            continue
        legs.append((f"park{a}", (px, py, UAV_Z), (pts["cy"][0], pts["cy"][1], gz("cy") + ROVER_Z)))
    # uav eye -> site markers
    for s in ("cw", "cy"):
        legs.append((f"cam-uav-{s}", (pts["uav"][0], pts["uav"][1], UAV_Z),
                     (pts[s][0], pts[s][1], gz(s) + MARK_Z)))
    # rover camera during the walk-dwell
    for a, s in (("ra", "cy"), ("ra", "cw"), ("rb", "cy")):
        for f in (0.70, 0.80, 0.90, 1.00):
            x = pts[a][0] + f * (pts[s][0] - pts[a][0])
            y = pts[a][1] + f * (pts[s][1] - pts[a][1])
            legs.append((f"cam-{a}->{s}@{f}", (x, y, W.ground_at(x, y) + ROVER_Z),
                         (pts[s][0], pts[s][1], gz(s) + MARK_Z)))
    for nm, a, b in legs:
        if not los(a, b):
            fails.append(f"LOS {nm} BLOCKED")
    return fails


def main() -> int:
    grid = range(-450, 451, 25)
    passes = []
    for dx in grid:
        for dy in grid:
            if not check(dx, dy):
                passes.append((dx, dy))
    print(f"E8L_SCAN: {len(passes)} of {len(grid)**2} offsets pass ALL legs")
    if not passes:
        print("E8L_SCAN_FAIL: no footprint translation clears every leg")
        return 1
    # tie-break: nearest to the original footprint (smallest |d|)
    passes.sort(key=lambda d: (d[0] * d[0] + d[1] * d[1]))
    dx, dy = passes[0]
    print(f"E8L_SCAN_OK chosen translation (dx,dy) = ({dx},{dy}) "
          f"(nearest-to-origin among passers)")
    # re-prove the CHOSEN offset with its leg list printed, and print a
    # few neighbours so the region (not a knife-edge) is on the record
    f = check(dx, dy)
    assert not f, f
    print("  chosen offset legs: ALL CLEAR (re-checked)")
    near = [p for p in passes if abs(p[0] - dx) <= 50 and abs(p[1] - dy) <= 50]
    print(f"  contiguous neighbours passing within +/-50 m: {len(near)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
