#!/usr/bin/env python3
"""x1_probe.py — the x1 geometry search, measured against the real cache.

x1 reuses s2's world core (crash_w at (75,275) buried under the House_6
pile, c2 at (-219.45,445), uav at (-46.24,205) hover = spawn ground+80).
what s2 never needed and x1 MUST have: c2 holds a direct, fresh HELLO
fix on at least one rover (the centralized arm's tasking needs it), and
the delegated/adaptive arms need a rover that is NEAR the marker, inside
the UAV's ring, and ideally occluded from c2 (so centralized is forced
onto the far rover while the low tier acts — the difference comes from
the map + the map's own occluders, not from a scripted choice).

the tool is the search, the loader is the law: this probe only prints
LOS + distances + ground heights for candidate spots; the loader still
refuses every shove/lock violation by name when the yaml loads.

run:  python3 -I tools/x1_probe.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))

from world import World, APW_MM

CAM_UAV = {"focal_mm": 8.0, "res_x": 1920, "apw_mm": APW_MM,
           "min_px": 2.0, "marker_size_m": 1.2}
Z_SENSOR = 2.0                # sensor plane above ground (s2 yaml z_m)
Z_RADIO = 3.5                 # radio point (world.py antenna law: the link
                              # rides ground + z_m 2.0 + ant_z_m 1.5 — this
                              # SUPERSEDES the old ground+2.0 probe point;
                              # every x1 link number below was re-measured
                              # with it, as the loader computes it)
MARKER = (75.0, 275.0)        # crash_w (s2, unchanged)
C2 = (-219.45, 445.0)
UAV = (-46.24, 205.0)         # s2 spawn kept -> plane == s2's 93.4
ROVER_B_KEEP = (130.0, 105.0)  # s2 shovel spawn, 178.7 m from the marker
ROVER_A_CANDIDATES = [        # near the marker, inside the uav ring; probe
    (35.0, 275.0), (75.0, 230.0), (60.0, 230.0), (90.0, 235.0),
    (110.0, 240.0), (115.0, 250.0), (120.0, 230.0), (45.0, 245.0),
]


def d2(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def radio(w, p):
    return (p[0], p[1], w.ground_at(p[0], p[1]) + Z_RADIO)


def sensor(w, p):
    return (p[0], p[1], w.ground_at(p[0], p[1]) + Z_SENSOR)


def main():
    w = World()
    mz = w.ground_at(*MARKER) + 0.6
    plane = w.ground_at(*UAV) + 80.0
    print(f"marker center z = {mz:.2f}   uav hover plane = {plane:.2f}")

    # the exact-plane blindness the loader re-asserts at load (site/cam
    # unchanged from s2, so this only re-confirms the plane choice)
    blind, v = w.aerial_blind((MARKER[0], MARKER[1], mz), CAM_UAV,
                              z=plane, grid_m=20.0)
    print(f"aerial_blind at plane {plane:.1f}: {blind}"
          + ("" if blind else f"  (resolved from {v})"))

    print("\n-- c2 legs (radio point = ground+3.5, antenna law) --")
    c2r = radio(w, C2)
    pairs = [("rover_b s2 spot", ROVER_B_KEEP)] + [
        (f"rover_a cand {p}", p) for p in ROVER_A_CANDIDATES]
    for tag, p in pairs:
        r = radio(w, p)
        print(f"  {tag:26s} d={d2(C2, p):7.1f} m  los={w.los(c2r, r)}")

    print("\n-- uav legs (r_m 450) --")
    ur = radio(w, UAV)
    for tag, p in pairs:
        r = radio(w, p)
        print(f"  {tag:26s} d={d2(UAV, p):7.1f} m  los={w.los(ur, r)}")

    print("\n-- uav over-site relay leg (chase keeps the hover plane) --")
    ov = (MARKER[0], MARKER[1], plane)
    print(f"  over-site<->c2 d={d2(MARKER, C2):.1f} m "
          f"los={w.los(ov, c2r)}   (needs <= 450, uav r_m)")

    print("\n-- candidate spot facts (drive meters, shovel plane law) --")
    for tag, p in pairs:
        g = w.ground_at(*p)
        print(f"  {tag:26s} drive={d2(p, MARKER):6.1f} m  ground={g:6.2f}  "
              f"plane={g + Z_SENSOR:6.2f}  "
              f"clears marker by {g + Z_SENSOR - mz:5.2f} m")

    # THE DECIDER for the near-spot choice: even where the shovel plane
    # clears the marker height, the PILE occludes the marker line — no
    # pre-shove lock is possible anywhere near it (measured 2026-11-22:
    # every candidate False, uav spawn False, only the rover_over_site
    # law after a shove opens a lock). This is why x1 cannot end early.
    print("\n-- los sensor->marker (pre-shove lock possible?) --")
    for tag, p in pairs:
        print(f"  {tag:26s} los={w.los(sensor(w, p), (MARKER[0], MARKER[1], mz))}")
    print(f"  {'uav spawn (eye)':26s} "
          f"los={w.los((UAV[0], UAV[1], plane), (MARKER[0], MARKER[1], mz))}")


if __name__ == "__main__":
    main()
