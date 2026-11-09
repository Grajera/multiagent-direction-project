#!/usr/bin/env python3
"""find_wreck_site.py — TOOLS (kept out of src/ and tests/, per the
user's rule: separate findable folders, documented).

picks the s2 crash site AND the s2 fleet layout from the REAL 778-box
world_v1 cache — never a hand-planted fake box pile. the s2 law to
satisfy, in full:

  AERIAL BLIND (pre-push): NO aerial angle can resolve the marker.
    tested two ways: STRICT (vantage = ground(v)+80 over every point —
    a superset argument over hover altitudes) AND EXACT (the single
    plane z = ground(uav_spawn)+80 that the s2 UAV actually hovers at —
    move_mode hover keeps z fixed). a site that has ANY clear
    resolving angle is REJECTED: occlusion must EMERGE from real
    geometry, we do not script it.
  13-ray pre-check first (overhead + 4 cardinals x 100/200/300/400 m):
    one clear pre-check ray = definite clear aerial angle = skip cheap,
    so the full ~2.6k-vantage grid only runs on promising piles.
  GROUND LAW (post-push): one push_debris lane (box CENTERS within
    LANE_R of the site) must reopen the marker: the parked rover
    (marker xy, ground+2) sees the marker (a ray inside a surviving
    solid is blocked; after the push none contains these points) AND
    a few approach offsets resolve it — so "one push suffices" is true
    BEFORE the mission runs.
  COMMS CHAIN (the law that moved the fleet): a link needs 3-D dist
    <= MIN of both radio ranges AND world.los clear (comms.py).
    c2<->uav caps at 450 m, uav<->rover at 250 m. every pile in the
    cache that passes the blind laws sits ~900 m from s1's c2 spawn —
    so s1's spawns CANNOT relay from there. the world is never faked;
    the scenario author's SPAWN knobs move instead. the tool therefore
    also searches a LAYOUT: uav spawn (a hover plane that is itself
    aerial-blind at the site), a c2 spot within 425 m LOS-clear of
    over-site post-push and within 440 m LOS-clear of the uav spawn
    (the t=10 ORDER must fly), a rover_b spot within the uav spawn's
    250 m HELLO ring LOS-clear (the t~12 TASK must land) whose drive
    to the site is a sane 150-340 m AND that satisfies the loader's
    SHOVE law (run_mission.SHOVE_MAST_M): the spawn's SENSOR PLANE
    (ground+z_m) must clear the marker by 1 m, and the straight drive
    must never rise above that plane — a rover drives ON its sensor
    plane (agent.py: the mast never sinks to marker center), so a low
    spawn BURIES the camera in the hill and the push happens blind.
    (s2's first recommendation, -76.24/256.96, sat 12.8 m under its
    marker: the both-eyes test caught the fiction; the tool now
    enforces what the loader enforces.)
  SCAN POWER: the s1 crash_a (-150,250) must come out NOT blind on the
    same code path — if the scan can't find the clear angle s1 proves
    exists, a "blind" verdict anywhere is worthless.

the loader RE-VERIFIES the chosen site with the same
world.aerial_blind (wreck_footprint + rover_only_lock asserts), so
this tool is the search, the loader is the law.

run: python3 -I tools/find_wreck_site.py   (CPU only, minutes budget)
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))

import numpy as np
from world import World, APW_MM

LANE_R = 12.0                      # push_debris lane radius (s2 yaml)
CAM_UAV = {"focal_mm": 8.0, "res_x": 1920, "apw_mm": APW_MM,
           "min_px": 2.0, "marker_size_m": 1.2}
UAV_START_S1 = (-200.0, 150.0)     # s1 spawn, for the scan-power probe
ROVER_R_M, UAV_R_M, LINK_MARGIN = 250.0, 450.0, 25.0
SHOVE_MAST_M = 1.0                     # mirrors run_mission.SHOVE_MAST_M
RESOLVE_R = CAM_UAV["focal_mm"] * 1.2 * CAM_UAV["res_x"] / (2.0 * APW_MM)


def d3(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def precheck_clear(w, m):
    """any of the 13 cheap rays clear AND resolvable -> site NOT blind."""
    mx, my, mz = m
    rays = [(mx, my, mz + 80.0)]
    for dist in (100.0, 200.0, 300.0, 400.0):
        for dx, dy in ((dist, 0), (-dist, 0), (0, dist), (0, -dist)):
            vx, vy = mx + dx, my + dy
            if not w.in_grid(vx, vy):
                continue
            rays.append((vx, vy, w.ground_at(vx, vy) + 80.0))
    for v in rays:
        if d3(v, m) <= RESOLVE_R and w.los(v, m):
            return True
    return False


def ground_law(w, m):
    """one push (centers within LANE_R of the SITE) reopens the marker:
    the parked rover (marker xy at ground+2) sees it AND a few approach
    offsets resolve it. returns (ok, boxes_removed) on a scratch copy."""
    w2 = World()
    idxs = w2.boxes_near(m[0], m[1], LANE_R)
    w2.remove_boxes(idxs)
    parked = (m[0], m[1], w.ground_at(m[0], m[1]) + 2.0)
    if w2.los_blocked(parked, m):            # the marker itself, up close
        return False, len(idxs)
    for dx, dy in ((10, 0), (-10, 0), (0, 10), (0, -10), (7, 7)):
        p = (m[0] + dx, m[1] + dy, w.ground_at(m[0] + dx, m[1] + dy) + 2.0)
        ok, _px, _d = w2.cam_sees(CAM_UAV, p, m, 1.2, 2.0)
        if not ok:
            return False, len(idxs)
    return True, len(idxs)


def layout(w, m):
    """search uav spawn / c2 spot / rover_b spot that make the whole
    comms chain lawful around this site. deterministic angular scan.
    returns (spawn, c2pt, rover, zu, dc2, drive) or None."""
    mx, my, mz = m
    for r_s in (140.0, 170.0, 200.0, 230.0):        # uav spawn ring
        for k in range(24):
            ang = k * 15.0
            sx, sy = mx + r_s * np.cos(np.radians(ang)), \
                my + r_s * np.sin(np.radians(ang))
            if not w.in_grid(sx, sy) or w.boxes_near(sx, sy, 30.0).size:
                continue                            # don't spawn inside a block
            zu = w.ground_at(sx, sy) + 80.0
            if zu <= mz + 1.0 or zu - mz > RESOLVE_R - 20.0:
                continue                            # plane can't look down / too far
            # (the UAV's flight to over-site needs no link — links matter at
            # the ORDER/TASK/REPORT instants, checked below and in verify)
            for r_c in (340.0, 370.0, 400.0, 430.0):  # c2 ring
                for j in range(24):
                    ca = j * 15.0
                    cx, cy = m[0] + r_c * np.cos(np.radians(ca)), \
                        m[1] + r_c * np.sin(np.radians(ca))
                    if not w.in_grid(cx, cy):
                        continue
                    cz = w.ground_at(cx, cy) + 2.0
                    if abs(w.ground_at(cx, cy)) > 1e8:
                        continue
                    c2pt = (cx, cy, cz)
                    if d3((m[0], m[1], zu), c2pt) > UAV_R_M - LINK_MARGIN:
                        continue                    # REPORT relay cap (post-push
                    if d3(c2pt, (sx, sy, zu)) > UAV_R_M - 10.0:
                        continue                    # t=10 ORDER cap
                    for r_b in (60.0, 90.0, 120.0, 150.0, 180.0, 210.0):
                        for q in range(24):
                            ba = q * 15.0
                            bx, by = sx + r_b * np.cos(np.radians(ba)), \
                                sy + r_b * np.sin(np.radians(ba))
                            if not w.in_grid(bx, by):
                                continue
                            bz = w.ground_at(bx, by) + 2.0
                            rover = (bx, by, bz)
                            drive = ((bx - m[0]) ** 2 + (by - m[1]) ** 2) ** 0.5
                            if not (150.0 <= drive <= 340.0):
                                continue
                            if d3(rover, (sx, sy, zu)) > ROVER_R_M - 10.0:
                                continue            # HELLO/TASK ring (3-D!)
                            if w.boxes_near(bx, by, 10.0).size:
                                continue            # not parked ON a pile
                            if bz < m[2] + SHOVE_MAST_M:
                                continue            # SHOVE law: plane clears marker
                            if any(w.ground_at(bx + (m[0] - bx) * t,
                                               by + (m[1] - by) * t) > bz + 1e-9
                                   for t in np.linspace(0.0, 1.0,
                                                        int(drive) + 1)):
                                continue            # drive never buries the mast
                            return (sx, sy), (cx, cy), (bx, by), zu, \
                                d3((m[0], m[1], zu), (cx, cy, cz)), drive
    return None


def verify(w, m, spawn, c2pt, rover, zu):
    """FULL law on the layout: pre-edit LOS for ORDER (c2<->spawn) and
    TASK (spawn<->rover); post-push vertical column, over<->c2 LOS,
    marker visible from parked + offsets, and the exact-plane grid."""
    c2pt = (c2pt[0], c2pt[1], w.ground_at(*c2pt) + 2.0)
    rover = (rover[0], rover[1], w.ground_at(*rover) + 2.0)
    if rover[2] < m[2] + SHOVE_MAST_M:
        return (f"shovel sensor plane z={rover[2]:.1f} below marker "
                f"{m[2]:.1f}+{SHOVE_MAST_M:g} (loader refuses: blind shovel)")
    drive = ((rover[0] - m[0]) ** 2 + (rover[1] - m[1]) ** 2) ** 0.5
    if any(w.ground_at(rover[0] + (m[0] - rover[0]) * t,
                       rover[1] + (m[1] - rover[1]) * t) > rover[2] + 1e-9
           for t in np.linspace(0.0, 1.0, int(drive) + 1)):
        return "drive path rises over the sensor plane (mast buried en route)"
    if not w.los((spawn[0], spawn[1], zu), c2pt):
        return "ORDER link c2<->uav-spawn blocked (pre-edit)"
    if not w.los((spawn[0], spawn[1], zu), rover):
        return "TASK link uav-spawn<->rover blocked (pre-edit)"
    b_exact, ve = w.aerial_blind(m, CAM_UAV, z=zu, grid_m=15.0)
    if not b_exact:
        return f"exact plane z={zu:.1f} NOT blind (clear vantage {ve})"
    w2 = World()
    w2.remove_boxes(w2.boxes_near(m[0], m[1], LANE_R))
    over = (m[0], m[1], zu)
    if not w2.los(m, over):
        return "post-push vertical rover<->uav-over-site column blocked"
    if not w2.los(over, c2pt):
        return "post-push uav-over-site<->c2 blocked"
    return None


def main():
    t0 = time.time()
    w = World()

    # scan power: s1's crash_a is aerial-RESOLVABLE (s1 goal_met at t=60
    # proves the UAV saw it from the air) — a scan blind to THAT verdict
    # would be worthless for finding a blind site.
    sm1 = (-150.0, 250.0, w.ground_at(-150.0, 250.0) + 0.6)
    zu1 = w.ground_at(*UAV_START_S1) + 80.0
    blind_s1, v1 = w.aerial_blind(sm1, CAM_UAV, z=zu1, grid_m=15.0)
    print(f"scan power: s1 crash_a aerial_blind={blind_s1} "
          f"(clear vantage {tuple(round(c, 1) for c in v1) if v1 else None}) "
          f"— want False")
    if blind_s1:
        print("ABORT: the scan cannot reproduce s1's aerial visibility; "
              "every blind verdict would be a lie.")
        return 1

    g = np.array([w.ground_at((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
                  for lo, hi in zip(w.lo, w.hi)])
    relief = w.hi[:, 2] - g
    cand = np.nonzero((relief >= 8.0) & (relief <= 30.0))[0]
    print(f"{len(cand)} boxes stand 8-30 m over their ground: candidates")

    finalists = []
    for n, i in enumerate(cand):
        cx, cy = (w.lo[i][0] + w.hi[i][0]) / 2, (w.lo[i][1] + w.hi[i][1]) / 2
        m = (cx, cy, w.ground_at(cx, cy) + 0.6)
        if precheck_clear(w, m):
            continue
        b_strict, _vs = w.aerial_blind(m, CAM_UAV, z=None, grid_m=15.0)
        if not b_strict:
            continue
        gl, nrem = ground_law(w, m)
        if not gl:
            continue
        lay = layout(w, m)
        if lay is None:
            continue
        (sx, sy), (cx2, cy2), (bx, by), zu, dc2, drive = lay
        finalists.append((drive, i, w.name[i], m, (sx, sy), (cx2, cy2),
                          (bx, by), zu, dc2, nrem))
        if (n + 1) % 25 == 0:
            print(f"  ...{n + 1}/{len(cand)} scanned "
                  f"({time.time() - t0:.0f} s, {len(finalists)} finalists)")

    finalists.sort(key=lambda r: r[0])
    print(f"\n{len(finalists)} finalists (blind+ground+layout, exact-plane "
          f"grid still to run) — verifying top 8:")
    good = []
    for drive, i, name, m, sp, c2, rv, zu, dc2, nrem in finalists[:8]:
        bad = verify(w, m, sp, c2, rv, zu)
        tag = f"  FAIL {bad}" if bad else "  ALL LAWS PASS"
        print(f"  drive {drive:6.1f}  site ({m[0]:7.1f},{m[1]:7.1f})  "
              f"under #{i} {name.split('/')[-1]:24s}  lane {nrem:2d} boxes  "
              f"uav_spawn ({sp[0]:6.1f},{sp[1]:6.1f}) z{zu:5.1f}  "
              f"c2 ({c2[0]:6.1f},{c2[1]:6.1f})  dc2 {dc2:5.1f}{tag}")
        if not bad:
            good.append((drive, name, m, sp, c2, rv, zu, dc2, nrem))
    if not good:
        print("no finalist passed every law — widen the rings/band or "
              "re-examine the laws; do NOT fake it.")
        return 1
    drive, name, m, sp, c2, rv, zu, dc2, nrem = good[0]
    print(f"\nRECOMMEND s2 layout (shortest lawful drive among verified "
          f"finalists — a SEARCH heuristic, not a law):")
    print(f"  site crash_w pos [{round(m[0], 2)}, {round(m[1], 2)}] "
          f"(under {name.split('/')[-1]!r}; {nrem} boxes in the "
          f"{LANE_R:g} m push lane; strict AND exact-plane blind both hold)")
    print(f"  uav  start [{round(sp[0], 2)}, {round(sp[1], 2)}]  "
          f"(hover plane z={zu:.1f})")
    print(f"  c2   pos    [{round(c2[0], 2)}, {round(c2[1], 2)}]  "
          f"(over-site->c2 3-D {dc2:.0f} m < {UAV_R_M:g}, LOS clear post-push)")
    print(f"  rover_b start [{round(rv[0], 2)}, {round(rv[1], 2)}]  "
          f"(in the {ROVER_R_M:g} m HELLO ring of the uav spawn; "
          f"drive {drive:.0f} m ~{drive / 2.5:.0f} s)")

    # the SHIPPED layout is what the loader's law sees — verify the exact
    # numbers in scenarios/s2_confirm40.yaml against the same full laws
    # (the rings above sample the search grid; the yaml's spot may sit
    # between samples and still be lawful — what matters is the law).
    import yaml as _yaml
    yp = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "scenarios", "s2_confirm40.yaml")
    raw = _yaml.safe_load(open(yp))
    site = raw["sites"][0]
    mx, my = (float(v) for v in site["pos"])
    m2 = (mx, my, w.ground_at(mx, my) + 0.6)
    su = raw["fleet"]["uav"]["start"]
    zu2 = w.ground_at(float(su[0]), float(su[1])) + 80.0
    c22 = raw["fleet"]["c2"]["pos"]
    rv2 = raw["fleet"]["rover_b"]["start"]
    bad = verify(w, m2, (float(su[0]), float(su[1])), (float(c22[0]), float(c22[1])),
                 (float(rv2[0]), float(rv2[1])), zu2)
    dr = ((rv2[0] - mx) ** 2 + (rv2[1] - my) ** 2) ** 0.5
    print(f"\nSHIPPED s2_confirm40.yaml layout ({mx:g},{my:g}) "
          f"uav ({su[0]:g},{su[1]:g}) z{zu2:.1f} c2 ({c22[0]:g},{c22[1]:g}) "
          f"rover_b ({rv2[0]:g},{rv2[1]:g}) drive {dr:.1f} m: "
          + (f"FAIL {bad}" if bad else "ALL LAWS PASS"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
