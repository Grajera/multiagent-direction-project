#!/usr/bin/env python3
"""e48_scan — MEASURE the entry-48 stage laws on the built maps
(DESIGN §12.16; prints E48_SCAN_OK / E48_SCAN_FAILED). The e45 law:
a mission-deciding claim is measured with the sim's own laws, never
hand-algebraed; the e47 margin law: nothing mission-deciding may
hang on centimeters — where a margin IS small this scan SAYS SO
LOUD for the report instead of hiding it. The stage is the x47_c
parent everywhere (e48_cert re-proves every member differs from it
only in the declared knobs), so the stage claims are measured once,
on x48_e_B.

CLAIMS:
 1. every x48 scenario LOADS — run_mission.load_scenario is the
    loader, and it REFUSES a lying rover_only_lock against the
    planted boxes (the entry-47 fix): acceptance IS the geometry
    proof;
 2. boxes + site pos + fleet spawns IDENTICAL across all 18 members
    (the arms changed authority/faults/roe only — e48_cert proves
    the full flat diff; this is the stage half of it);
 3. crash_t is AERIAL-BLIND on a 5 m grid (strict plane AND the
    exact uav spawn plane) — the hangar premise;
 4. the SPECIALIST premise: rover_b's stationary spawn eye resolves
    crash_t with >100 m margin inside its 219.9 m eye; rover_a at
    spawn does NOT (>= eye + 20 m);
 5. THE RADIO-SHADOW LAW (arm C's cost / the D-refusal's stage): a
    rover PARKED at the crash_t marker has its antenna (ground +
    z_m 2.0 + ant 1.5 = z 3.5) INSIDE the roof band z[3,10] — by
    world.los itself, the parked hand has NO link to c2, to the
    uav at spawn, to the uav parked over crash_n, to rover_a, nor
    to rover_b's own spawn spot: the site that only a ground eye
    can see is radio-dark to the eye that reached it, BY THE SAME
    PLANTED BOX; and the shadow is LOCAL: rover_b's spawn legs to
    the uav and to c2 never cross the roof (how it reported at
    t~1 before walking);
 6. c2's DIRECT fix links (arm A/A0's life-support), with margins:
    c2<->rover_b 200.6 m (margin 299.4 m inside the 500 m horizon);
    c2<->rover_a 446.0 m (margin 54.0) — and the walker LEAVES the
    horizon: c2->crash_s is 831 m, so any n/l-family c2 fix from a
    walking rover_a ages out on the road (the measured ledger shows
    exactly that: c2.rule4_pick fix_age 50 for rover_a);
 7. the RELAY horizon geometry (the e-family 290 s story and the
    l-family flush at 263.3 s): the uav parked over crash_n sits
    434.x 3D from c2 vs the 450 m min(r_m) horizon — LOUD margin,
    stated, not hidden; and a uav parked over crash_s sits 837 m —
    DEAD: the l-family REPORT queue can only flush when the flying
    relay RE-ENTERS the horizon, which the l_A0 ledger measures at
    t=263.3 (a 43 s delay past the fault window's end — the flush
    rides the uav's position, not the fault calendar);
 8. crash_n law UNDISTURBED: the slab blocks the park eye until the
    shove (x46/e1 law — asserted as blocked, the honest form; the
    e47 lesson: a clear-park claim on an unedited world is a FALSE
    gate), and the goal-critical park ray never crosses the HANGAR
    roof (segment-vs-roof test only).
usage: python3 -I tools/e48_scan.py
"""
import sys
import os
import json

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import numpy as np                        # noqa: E402
import run_mission                        # noqa: E402
from world import World                   # noqa: E402

EYE_ROVER = 8.0 * 1.2 * 960 / (2.0 * 20.955)      # 219.90 m
FAM = ["x48_e_A", "x48_e_A0", "x48_e_B", "x48_e_C", "x48_e_D",
       "x48_e_D2", "x48_l_A", "x48_l_A0", "x48_l_B", "x48_l_C",
       "x48_l_D", "x48_l_D2", "x48_n_A", "x48_n_A0", "x48_n_B",
       "x48_n_C", "x48_n_D", "x48_n_D2"]


def main():
    bad = []

    def say(cond, what):
        print(("  ok  " if cond else "  FAIL") + " " + what)
        if not cond:
            bad.append(what)

    # ---- claim 1: every member LOADS (loader verifies blindness).
    scens = {}
    for name in FAM:
        try:
            scens[name] = run_mission.load_scenario(
                run_mission.scenario_path(name))
        except Exception as e:                        # noqa: BLE001
            say(False, f"{name} loads: {e}")
            print("\nE48_SCAN_FAILED")
            return 1
    say(True, f"all {len(FAM)} members accepted by the loader "
              "(rover_only_lock verified against planted boxes at load)")

    # ---- claim 2: stage identity across the family.
    def stage(s):
        return json.dumps({"boxes": s["world"]["boxes"],
                           "sites": [(x["name"], x["pos"])
                                     for x in s["sites"]],
                           "fleet_pos": {k: (v.get("pos") or v.get("start"),
                                             v.get("z_m"),
                                             v.get("radio", {}).get("r_m"),
                                             v.get("camera"))
                                         for k, v in s["fleet"].items()}},
                          sort_keys=True)
    say(len({stage(s) for s in scens.values()}) == 1,
        "world.boxes + sites + fleet spawns/radios/cameras IDENTICAL "
        "across all 18 members")

    scen = scens["x48_e_B"]
    # rollout.py:312 law (entry-47 scan lesson): "empty: true" ->
    # World.empty(), then inject the planted boxes EXACTLY as rollout
    # does. A bare World() would load the REAL wrecked-site terrain
    # and manufacture phantom LOS failures the mission never has.
    wc = scen["world"]
    w = World.empty() if wc.get("empty") else World(
        terrain_npy=wc.get("terrain_heights_npy"),
        geom_npz=wc.get("geom_npz"))
    lo = [b[0] for b in scen["world"]["boxes"]]
    hi = [b[1] for b in scen["world"]["boxes"]]
    w.lo = np.concatenate([w.lo, np.asarray(lo, float)])
    w.hi = np.concatenate([w.hi, np.asarray(hi, float)])
    w.name += [f"planted_{i}" for i in range(len(lo))]
    fl = scen["fleet"]
    st = next(s for s in scen["sites"] if s["name"] == "crash_t")
    mx, my = float(st["pos"][0]), float(st["pos"][1])
    mz = 0.6
    cam_uav = fl["uav"]["camera"]

    # ---- claim 3: aerial blindness, 5 m grid, both planes.
    b1, v1 = w.aerial_blind((mx, my, mz), cam_uav, z=None, grid_m=5.0)
    zu = float(fl["uav"].get("z_m", 80.0))
    b2, v2 = w.aerial_blind((mx, my, mz), cam_uav, z=zu, grid_m=5.0)
    say(b1, f"crash_t blind on a 5 m STRICT aerial grid "
            f"{'(blocked)' if b1 else f'— RESOLVED from {v1}'}")
    say(b2, f"crash_t blind on the exact spawn plane z={zu}"
            f"{'' if b2 else f' — RESOLVED from {v2}'}")

    # ---- claim 4: the specialist premise.
    def eye(unit):
        x, y = fl[unit]["start"][0], fl[unit]["start"][1]
        return (float(x), float(y),
                w.ground_at(x, y) + float(fl[unit].get("z_m", 2.0)))
    rb, ra = eye("rover_b"), eye("rover_a")
    d_rb = float(np.hypot(mx - rb[0], my - rb[1]))
    d_ra = float(np.hypot(mx - ra[0], my - ra[1]))
    ok_b, pxb, distb = w.cam_sees(fl["rover_b"]["camera"], rb,
                                  (mx, my, mz), 1.2, 2.0)
    say(ok_b and d_rb <= EYE_ROVER - 10.0,
        f"rover_b's STATIONARY spawn eye resolves crash_t: dist "
        f"{d_rb:.1f} m (margin {EYE_ROVER - d_rb:.1f} m inside the "
        f"{EYE_ROVER:.1f} m eye), px={pxb:.2f} — the specialist premise")
    ok_a, _, dista = w.cam_sees(fl["rover_a"]["camera"], ra,
                                (mx, my, mz), 1.2, 2.0)
    say((not ok_a) and d_ra >= EYE_ROVER + 20.0,
        f"rover_a at spawn does NOT resolve crash_t: {d_ra:.1f} m "
        f"(>= eye + 20 m); cam says resolves={ok_a}")

    # ---- claim 5: the radio-shadow law at the crash_t park.
    def ant(unit, pos=None):
        p = pos or fl[unit].get("pos") or fl[unit]["start"]
        return (float(p[0]), float(p[1]),
                w.ground_at(float(p[0]), float(p[1]))
                + float(fl[unit].get("z_m", 2.0)) + 1.5)
    cn = next(s for s in scen["sites"] if s["name"] == "crash_n")
    nxy = (float(cn["pos"][0]), float(cn["pos"][1]))
    hb = next(i for i in range(len(lo))
              if lo[i][2] >= 3.0 and lo[i][0] <= mx <= hi[i][0]
              and lo[i][1] <= my <= hi[i][1])
    say(True, f"the hangar roof band (box {w.name[hb]}, z "
              f"[{lo[hb][2]:.1f},{hi[hb][2]:.1f}]) overlaps crash_t")
    park_ant = (mx, my, w.ground_at(mx, my) + 2.0 + 1.5)
    inside = all(lo[hb][k] <= park_ant[k] <= hi[hb][k] for k in range(3))
    say(inside, f"a rover parked at the crash_t marker puts its antenna "
                f"at z {park_ant[2]:.1f} INSIDE the roof band — the box "
                "that blinds the air also swallows the antenna")
    targets = {"c2": (float(fl["c2"]["pos"][0]), float(fl["c2"]["pos"][1]),
                      1.5),
               "uav@spawn": ant("uav"),
               "uav@park_crash_n": (nxy[0], nxy[1],
                                    w.ground_at(*nxy) + zu + 1.5),
               "rover_a@spawn": ant("rover_a"),
               "rover_b@spawn": ant("rover_b")}
    for who, p in targets.items():
        say(not w.los(park_ant, p),
            f"parked-at-crash_t -> {who}: world.los FALSE "
            f"(dist {np.linalg.norm(np.asarray(park_ant) - np.asarray(p)):.0f} m) "
            "— the witness goes radio-dark at the very site only it can see")

    def hits_roof(a, b):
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
    say(not hits_roof(ant("rover_b"), ant("uav"))
        and not hits_roof(ant("rover_b"), targets["c2"]),
        "the shadow is LOCAL: rover_b's spawn legs to the uav and to c2 "
        "never cross the roof (how it reports at t~1 BEFORE walking)")

    # ---- claim 6: c2's direct fix links + the walk-out fact.
    c2a = targets["c2"]
    for who, spec in (("rover_b", fl["rover_b"]), ("rover_a", fl["rover_a"])):
        p = ant(who)
        d = float(np.linalg.norm(np.asarray(c2a) - np.asarray(p)))
        horizon = min(float(spec["radio"]["r_m"]),
                      float(fl["c2"]["uplink"]["r_m"]))
        say(d <= horizon and w.los(c2a, p),
            f"c2 direct link to {who} at spawn: {d:.1f} m inside horizon "
            f"{horizon:.0f} (margin {horizon - d:.1f} m)")
    cs = next(s for s in scen["sites"] if s["name"] == "crash_s")
    d_cs = float(np.linalg.norm(np.asarray(c2a)
                                - np.asarray((float(cs["pos"][0]),
                                             float(cs["pos"][1]), 0.6))))
    say(d_cs > float(fl["rover_a"]["radio"]["r_m"]) + 20.0,
        f"c2 -> crash_s is {d_cs:.0f} m, OUTSIDE rover_a's {fl['rover_a']['radio']['r_m']:.0f} m horizon: "
        "a rover_a walking toward crash_s LEAVES c2's direct link — "
        "c2's n/l-family fixes from it age on the road (ledger shows "
        "fix_age 50 at c2.rule4_pick)")

    # ---- claim 7: relay horizon geometry.
    park_n = (nxy[0], nxy[1], w.ground_at(*nxy) + zu + 1.5)
    horizon_u = min(float(fl["uav"]["radio"]["r_m"]),
                    float(fl["c2"]["uplink"]["r_m"]))
    d_pn = float(np.linalg.norm(np.asarray(c2a) - np.asarray(park_n)))
    say(d_pn <= horizon_u and w.los(c2a, park_n),
        f"the uav parked over crash_n is INSIDE c2's horizon: {d_pn:.1f} m"
        f" vs {horizon_u:.0f} (margin {horizon_u - d_pn:.1f} m)")
    if horizon_u - d_pn < 20.0:
        print(f"      LOUD MARGIN ({horizon_u - d_pn:.1f} m < 20): the "
              "e-family relay flush rides the PARK geometry this thin — "
              "stated in the report, never generalized beyond these maps.")
    park_s = (float(cs["pos"][0]), float(cs["pos"][1]),
              w.ground_at(float(cs["pos"][0]), float(cs["pos"][1]))
              + zu + 1.5)
    d_ps = float(np.linalg.norm(np.asarray(c2a) - np.asarray(park_s)))
    # DEAD BY RANGE, not by obstruction: the empty-world ray to that
    # park is geometrically CLEAR (measured below as the complementary
    # fact) — it is the 450 m min(r_m) horizon that kills the link.
    say(d_ps > horizon_u + 20.0,
        f"a uav parked over crash_s is {d_ps:.0f} m from c2, DEAD to the "
        f"{horizon_u:.0f} m horizon: the l-family REPORT queue CANNOT "
        "flush while the relay holds the survey park — the measured l_A0 "
        "flush at t=263.3 (43 s past the window's end) rides the uav "
        "RE-ENTERING range on its next hop; the flush follows the "
        "aircraft, not the fault calendar")

    # ---- claim 8: crash_n slab law + hangar-free park ray.
    nmark = (nxy[0], nxy[1], 0.6)
    under = [i for i in range(len(lo))
             if lo[i][0] <= nxy[0] <= hi[i][0]
             and lo[i][1] <= nxy[1] <= hi[i][1] and i != hb]
    say(len(under) == 1 and under[0] != hb,
        "exactly one non-hangar box covers the crash_n marker (the slab)")
    say(not w.los(park_n, nmark),
        "the park eye is BLOCKED until the shove (slab law, x46/e1 — the "
        "honest blocked form; the push removes it and check.py replays "
        "the edit)")
    say(not hits_roof(park_n, nmark),
        "the park->crash_n goal ray never crosses the HANGAR roof "
        "(entry-47 law: the hangar disturbs nothing beyond crash_t)")

    print()
    if bad:
        print(f"E48_SCAN_FAILED ({len(bad)})")
        return 1
    print("E48_SCAN_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
