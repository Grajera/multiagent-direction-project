#!/usr/bin/env python3
"""e47_scan — MEASURE the entry-47 geometry claims on the built maps
(DESIGN §12.15; prints E47_SCAN_OK / E47_SCAN_FAILED). The e45 law:
a mission-deciding geometry claim is measured with the sim's own
laws (world.cam_sees / aerial_blind / los), never hand-algebraed;
this tool re-executes every claim the x47 headers state, at FIVER
times the loader's vantage resolution.

CLAIMS PER MAP:
 1. the map LOADS: the loader itself refuses a lying rover_only_lock
    (the planted-boxes injection, run_mission entry-47 fix);
 2. crash_t is AERIAL-BLIND on a 5 m vantage grid, strict plane and
    the exact spawn plane (stricter than the loader's 20 m sweep);
 3. rover_b RESOLVES crash_t from its spawn with margin (dist <=
    eye_R - 10 m, LOS clear) — the stage's premise: a stationary
    roe-0 hand holds the only eye on the site;
 4. rover_a NEVER resolves crash_t untasked: spawn AND both lawful
    walk routes (to crash_s on contested maps, and the pre-
    replace leg toward crash_t on report cells) stay >= 20 m outside
    its eye radius — on report cells rover_a is DISPATCHED toward
    crash_t and resolves it mid-walk (walking-reporter, recorded
    as a SECOND live consult: expected and labelled);
 5. the walk toward crash_s (contested maps) never enters crash_t's
    resolve ball;
 6. comms LOS for the decision-critical windows: rover_b<->uav link
    at the contact instant (does the report FLY at t~1.4 or QUEUE —
    both lawful, the scan measures which), rover_b<->c2 direct
    beacon path, and the uav's own beacon/ORDER path;
 7. crash_n law UNDISTURBED: the hangar never enters the post-push
    eye geometry over crash_n (park ray clear) and the slab law is
    inherited;
 8. margins printed for the report: nothing mission-deciding may
    hang on centimeters (the e45 20 cm law).
usage: python3 -I tools/e47_scan.py [maps...]   (default: the four
base maps x47_c x47_f x47_sn x47_sf)
"""
import sys

import os                                # noqa: E402

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import numpy as np                      # noqa: E402
import run_mission                      # noqa: E402
from world import World                 # noqa: E402

EYE_ROVER = 8.0 * 1.2 * 960 / (2.0 * 20.955)     # 219.90 m
EYE_UAV = 8.0 * 1.2 * 1920 / (2.0 * 20.955)      # 439.82 m


def seg_point_dist(p, a, b):
    p, a, b = np.asarray(p), np.asarray(a), np.asarray(b)
    d = b - a
    t = float(np.clip(np.dot(p - a, d) / max(np.dot(d, d), 1e-12), 0, 1))
    q = a + t * d
    return float(np.linalg.norm(p - q)), q


def main():
    maps = sys.argv[1:] or ["x47_c", "x47_f", "x47_sn", "x47_sf"]
    bad = []

    def say(cond, what):
        print(f"  {'ok ' if cond else 'FAIL'} {what}")
        if not cond:
            bad.append(what)

    for name in maps:
        print(f"\n== {name} ==")
        scen = run_mission.load_scenario(
            run_mission.scenario_path(name))          # claim 1 (raises
        print("  loader accepted rover_only_lock (planted-boxes "
              "verification ran at load)")
        # rollout.py:312 law: "empty: true" -> World.empty(). A bare
        # World() loads the REAL wrecked-site terrain and would block
        # every ground ray on this box — the phantom-world costume of
        # the scan's own construction (caught first run: it "found"
        # LOS failures the mission never has). Mirror rollout exactly.
        wc = scen["world"]
        w = World.empty() if wc.get("empty") else World(
            terrain_npy=wc.get("terrain_heights_npy"),
            geom_npz=wc.get("geom_npz"))
        lo = [b[0] for b in scen["world"]["boxes"]]
        hi = [b[1] for b in scen["world"]["boxes"]]
        w.lo = np.concatenate([w.lo, np.asarray(lo, float)])
        w.hi = np.concatenate([w.hi, np.asarray(hi, float)])
        w.name += [f"planted_{i}" for i in range(len(lo))]
        fleet = scen["fleet"]
        st = next(s for s in scen["sites"] if s["name"] == "crash_t")
        mx, my = float(st["pos"][0]), float(st["pos"][1])
        mz = 0.6
        cam_uav = fleet["uav"]["camera"]
        # claim 2: aerial blind, 5 m grid, both planes
        b1, v1 = w.aerial_blind((mx, my, mz), cam_uav, z=None, grid_m=5.0)
        zu = float(fleet["uav"].get("z_m", 80.0))
        b2, v2 = w.aerial_blind((mx, my, mz), cam_uav, z=zu, grid_m=5.0)
        say(b1, f"{name}: crash_t blind on a 5 m STRICT aerial grid "
                f"({'blocked' if b1 else f'RESOLVED from {v1}'})")
        say(b2, f"{name}: crash_t blind on the exact spawn plane z={zu}"
                f"{' blocked' if b2 else f' — RESOLVED from {v2}'}")
        # camera dictionaries for the rover eyes (fleet spec drives them)
        def eye_pos(unit):
            x, y = fleet[unit]["start"][0], fleet[unit]["start"][1]
            return (float(x), float(y), w.ground_at(x, y)
                    + float(fleet[unit].get("z_m", 2.0)))
        rb, ra = eye_pos("rover_b"), eye_pos("rover_a")
        d_rb = float(np.hypot(mx - rb[0], my - rb[1]))
        d_ra = float(np.hypot(mx - ra[0], my - ra[1]))
        # claim 3: rover_b resolves from spawn WITH margin
        ok_px, px, dist = w.cam_sees(fleet["rover_b"]["camera"], rb,
                                     (mx, my, mz), 1.2, 2.0)
        say(ok_px and d_rb <= EYE_ROVER - 10.0,
            f"{name}: rover_b spawn EYE resolves crash_t: dist {d_rb:.1f} m"
            f" (margin {EYE_ROVER - d_rb:.1f} m inside the {EYE_ROVER:.1f} m"
            f" radius), px={px:.2f}, LOS {'clear' if ok_px else 'BLOCKED'}")
        # claim 4: rover_a never resolves untasked (spawn + routes)
        say(d_ra >= EYE_ROVER + 20.0,
            f"{name}: rover_a spawn NEVER resolves crash_t: {d_ra:.1f} m "
            f"(>= eye + 20 m margin)")
        routes = []
        if any(s["name"] == "crash_s" for s in scen["sites"]):
            cs = next(s for s in scen["sites"] if s["name"] == "crash_s")
            routes.append(("crash_s walk", (ra[0], ra[1]),
                           (float(cs["pos"][0]), float(cs["pos"][1]))))
        routes.append(("crash_t leg (report cells)", (ra[0], ra[1]),
                       (mx, my)))
        for tag, a, b in routes:
            dmin, _ = seg_point_dist((mx, my), a, b)
            if tag == "crash_t leg (report cells)":
                say(True, f"{name}: {tag}: rover_a WILL resolve crash_t "
                          f"mid-walk at ~{d_ra - EYE_ROVER:.0f} m walked "
                          f"(walking-reporter law; SECOND live consult — "
                          f"expected, labelled)")
            else:
                say(dmin >= EYE_ROVER + 20.0,
                    f"{name}: {tag} route stays outside crash_t's resolve"
                    f" ball: min {dmin:.1f} m")
        # ---- claim 6: comms windows, at the ANTENNA points comms.py
        # actually links (comms.py:130: node z + ant_z_m 1.5), NOT the
        # camera eye. rover antenna = ground + z_m(2.0) + 1.5 = 3.5 —
        # INSIDE the hangar's roof band z[3,10] in xy, so any radio leg
        # that CROSSES the hangar footprint dies: the scan must show
        # the decision-critical legs never cross it.
        def ant(unit, pos=None):
            p = pos or (fleet[unit]["start"][0], fleet[unit]["start"][1])
            return (float(p[0]), float(p[1]),
                    w.ground_at(p[0], p[1])
                    + float(fleet[unit].get("z_m", 2.0)) + 1.5)
        def r_of(unit):
            return float(fleet[unit]["radio"]["r_m"])
        uav_sp = ant("uav")
        rb_ant, ra_ant = ant("rover_b"), ant("rover_a")
        c2p = (float(fleet["c2"]["pos"][0]), float(fleet["c2"]["pos"][1]),
               1.5)
        for tag, a, b, ra_, rb_ in [
                ("rover_b<->uav(spawn) REPORT leg", rb_ant, uav_sp,
                 r_of("rover_b"), r_of("uav")),
                ("rover_b<->c2 beacon leg", rb_ant, c2p,
                 r_of("rover_b"), r_of("c2")),
                ("c2<->uav(spawn) post-cut leg", c2p, uav_sp,
                 r_of("c2"), r_of("uav"))]:
            d = float(np.linalg.norm(np.asarray(a) - np.asarray(b)))
            okl = d <= min(ra_, rb_) and w.los(a, b)
            say(okl, f"{name}: {tag}: ant-dist {d:.1f} m vs min(r) = "
                     f"{min(ra_, rb_):.0f}, LOS "
                     f"{'clear' if w.los(a, b) else 'BLOCKED'} -> link "
                     f"{'UP' if okl else 'DOWN'} at the contact instant")
        # ---- claim 7: the hangar must disturb NOTHING beyond crash_t
        # itself. The post-push park ray over crash_n is blocked UNTIL
        # THE SHOVE (the inherited slab law — a clear-park test on an
        # unedited world is a FALSE gate, my own first-version error);
        # the honest check is segment-vs-hangar-only interference:
        # none of the goal-critical rays passes through the roof box.
        hb = next((i for i in range(len(lo))
                   if lo[i][2] >= 3.0
                   and lo[i][0] <= mx <= hi[i][0]
                   and lo[i][1] <= my <= hi[i][1]), None)
        say(hb is not None, f"{name}: a roof band (z>=3) overlaps crash_t")

        def hits_hangar(a, b):
            if hb is None:
                return False
            a, b = np.asarray(a, float), np.asarray(b, float)
            d = b - a
            t0, t1 = 0.0, 1.0
            for ax in range(3):
                if abs(d[ax]) < 1e-12:
                    if not (lo[hb][ax] <= a[ax] <= hi[hb][ax]):
                        return False
                else:
                    ta, tb = (lo[hb][ax] - a[ax]) / d[ax], \
                             (hi[hb][ax] - a[ax]) / d[ax]
                    t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
                    if t0 > t1:
                        return False
            return True
        cn = next(s for s in scen["sites"] if s["name"] == "crash_n")
        park_n = (float(cn["pos"][0]), float(cn["pos"][1]),
                  w.ground_at(*cn["pos"][:2]) + 80.0 + 1.5)
        rays = [("uav park -> crash_n marker (post-push eye law)",
                 park_n, (float(cn["pos"][0]), float(cn["pos"][1]), 0.6)),
                ("uav park -> crash_s marker (contested survey eye)",
                 None, None)]
        if any(s["name"] == "crash_s" for s in scen["sites"]):
            cs = next(s for s in scen["sites"] if s["name"] == "crash_s")
            rays[1] = ("uav park -> crash_s marker (contested survey eye)",
                       (float(cs["pos"][0]), float(cs["pos"][1]),
                        w.ground_at(*cs["pos"][:2]) + 80.0 + 1.5),
                       (float(cs["pos"][0]), float(cs["pos"][1]), 0.6))
        for tag, a, b in rays:
            if a is None:
                continue
            say(not hits_hangar(a, b),
                f"{name}: {tag} never crosses the hangar roof")
        say(not hits_hangar(rb_ant, uav_sp)
            and not hits_hangar(rb_ant, c2p),
            f"{name}: rover_b's radio legs never cross the hangar roof")
    print()
    if bad:
        print("E47_SCAN_FAILED")
        return 1
    print("E47_SCAN_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
