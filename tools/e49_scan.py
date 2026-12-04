#!/usr/bin/env python3
"""e49_scan — MEASURE the stage premises the entry-49 delegation story
depends on (DESIGN §12.17; prints E49_SCAN_OK / E49_SCAN_FAILED).
Entry 48's scan measured the FULL stage geometry (its claims ride the
x47_c parent, which every x49 member is byte-twin of plus knobs); this
scan measures only what ENTRY 49's argument stands on, on x49_e_C,
with the e45/e47 laws: measure with the sim's own laws, and state
every margin LOUD instead of hiding a small one.

CLAIMS:
 1. every x49 member LOADS — run_mission.load_scenario is the loader,
    and entry 49's loader half (grantee exists + kind rover, every
    scoped site declared) runs AT LOAD: acceptance is the proof the
    records are lawful on THIS fleet, next to the rover_only_lock
    blindness check;
 2. stage identity: world.boxes + sites + spawns/radios/cameras
    identical across all 12 members (the arms moved authority only);
 3. THE INVISIBLE-MARKER LAW — the knowledge premise for a GRANTED
    walk: crash_n is NOT resolvable from rover_a's spawn, rover_b's
    spawn, or the uav's spawn on the UNEDITED planted world (the slab
    hides it), so rover_a's self-tasked walk at t=1 toward crash_n is
    NOT eye-driven: the marker's position rides the scenario's site
    DECLARATIONS — the same lawful knowledge source by which an
    ORDER's payload seeds belief (entry 48 measured exactly this
    asymmetry against arm C's leeway walk); and AFTER the ledgered
    shove (world_edits replayed with World.remove_boxes, the gate
    law) the parked rover eye DOES resolve it: the dwell/CONFIRM the
    ASSIGNMENT grant buys has a real opening, not a hoped-for one;
 4. crash_t stays AERIAL-BLIND (5 m grid + exact uav spawn plane) —
    the hangar premise for the watch_t record;
 5. the specialist margin: rover_b's STATIONARY spawn eye resolves
    crash_t with margin LOUD inside its 219.9 m eye — the watch_t
    grant converts a site that was ALWAYS visible to that hand into a
    CONFIRMED site at t=41 instead of t=~100-plus-tasking; the
    delegation moved AUTHORITY, the eye never moved;
 6. the radio-shadow cost, restated for the DELEGATED hand: a rover
    parked at the crash_t marker puts its antenna z 3.5 INSIDE the
    roof band — world.los FALSE to c2, to the uav at spawn, to the
    uav parked over crash_n, and to rover_a: keeping the eyes on the
    hangar site keeps the hand radio-dark (entry 48's C-e ledger
    measured the 278 dropped rows this law manufactures; the
    delegated arm inherits it HONESTLY);
 7. the ISSUER's links are NOT suppressed (brief §3: never fake a
    comms condition to make delegation look necessary): rover_a and
    rover_b spawn antennas have world.los TRUE to the uav's spawn
    antenna, with range margins stated — under condition e the cut
    pair is [c2, uav], and these rover<->uav legs live through it;
 8. the relay margin stays LOUD: the uav parked over crash_n sits
    ~434.6 m 3-D from c2 vs the 450 m min(r_m) horizon — the
    e-family confirm latches ride this number, so it is printed.
usage: python3 -I tools/e49_scan.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import numpy as np                        # noqa: E402
import run_mission                        # noqa: E402
from world import World                   # noqa: E402

EYE_ROVER = 8.0 * 1.2 * 960 / (2.0 * 20.955)      # 219.90 m

FAM = ["x49_e_A", "x49_e_B", "x49_e_C", "x49_l_A", "x49_l_B", "x49_l_C",
       "x49_n_A", "x49_n_B", "x49_n_C", "x49_p_cap", "x49_p_exp",
       "x49_p_batt"]


def main():
    bad = []

    def say(cond, what):
        print(("  ok  " if cond else "  FAIL") + " " + what)
        if not cond:
            bad.append(what)

    # ---- claim 1: the loader ACCEPTS every member (its entry-49 half
    # validates the grant records against THIS fleet: kind, existence,
    # declared sites; plus the rover_only_lock blindness law).
    scens = {}
    for name in FAM:
        try:
            scens[name] = run_mission.load_scenario(
                run_mission.scenario_path(name))
        except Exception as e:                        # noqa: BLE001
            say(False, f"{name} loads: {e}")
    say(len(scens) == len(FAM),
        f"all {len(FAM)} members accepted by the loader (grantee kind + "
        "declared sites + rover_only_lock verified AT LOAD)")
    withg = [n for n in FAM if scens[n].get("authority_agent_grants")]
    say(sorted(withg) == sorted(["x49_e_C", "x49_l_C", "x49_n_C",
                                 "x49_p_cap", "x49_p_exp", "x49_p_batt"]),
        "exactly the 6 delegated members carry authority_agent_grants "
        "through the loader (A/B cells stay record-free end to end)")

    # ---- claim 2: stage identity.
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
        "across all 12 members")

    scen = scens["x49_e_C"]
    wc = scen["world"]
    lo = [b[0] for b in scen["world"]["boxes"]]
    hi = [b[1] for b in scen["world"]["boxes"]]

    def build_world():
        # rollout.py:312 law (the entry-47 scan lesson): "empty: true"
        # -> World.empty() + the PLANTED boxes exactly as rollout
        # appends them; a bare World() would inherit the real wrecked-
        # site terrain and manufacture phantom LOS failures. TWO
        # copies here: claims 4-8 judge the UNEDITED world (and its
        # name list — remove_boxes SHIFTS w.name, so a stale index is
        # a phantom box name: the box NAMES are captured pre-edit).
        w0 = World.empty() if wc.get("empty") else World(
            terrain_npy=wc.get("terrain_heights_npy"),
            geom_npz=wc.get("geom_npz"))
        w0.lo = np.concatenate([w0.lo, np.asarray(lo, float)])
        w0.hi = np.concatenate([w0.hi, np.asarray(hi, float)])
        w0.name += [f"planted_{i}" for i in range(len(lo))]
        return w0

    w = build_world()
    fl = scen["fleet"]

    def eye(unit, pos=None):
        p = pos or fl[unit].get("pos") or fl[unit]["start"]
        return (float(p[0]), float(p[1]),
                w.ground_at(float(p[0]), float(p[1]))
                + float(fl[unit].get("z_m", 2.0)))

    cn = next(s for s in scen["sites"] if s["name"] == "crash_n")
    nx, ny = float(cn["pos"][0]), float(cn["pos"][1])
    nz = 0.6

    # ---- claim 3: the invisible-marker law, before and after the edit.
    slab = [i for i in range(len(lo))
            if lo[i][0] <= nx <= hi[i][0] and lo[i][1] <= ny <= hi[i][1]
            and lo[i][2] <= nz <= hi[i][2]]
    say(len(slab) == 1,
        f"exactly ONE planted box covers crash_n (box {w.name[slab[0]]}) — "
        "the slab the grant-driven walk must clear")
    for u in ("rover_a", "rover_b"):
        ok, px, dist = w.cam_sees(fl[u]["camera"], eye(u), (nx, ny, nz),
                                  1.2, 2.0)
        say(not ok,
            f"{u} at spawn does NOT resolve crash_n pre-edit "
            f"(dist {dist:.1f} m, resolves={ok}) — the t=1 self-tasked "
            "walk is NOT eye-driven: the position rides the scenario's "
            "site declarations, the same source an ORDER payload uses")
    uo = fl["uav"]
    oku, _, distu = w.cam_sees(uo["camera"], eye("uav"), (nx, ny, nz),
                               1.2, 2.0)
    say(not oku, f"uav at spawn does NOT resolve crash_n pre-edit "
                 f"(dist {distu:.1f} m)")
    we = build_world()                   # fresh: the world_edits law,
    we.remove_boxes(slab)                # gate-style, on its OWN copy
    okp, pxp, distp = we.cam_sees(fl["rover_a"]["camera"],
                                  eye("rover_a", pos=[nx, ny]),
                                  (nx, ny, nz), 1.2, 2.0)
    say(okp, f"POST-edit, the rover parked ON crash_n resolves it "
             f"(dist {distp:.2f} m, px {pxp:.1f}) — the dwell/CONFIRM "
             "the assignment grant keeps has a REAL opening "
             "(pinhole-adjacent park; the x46 shovel-plane law)")

    # ---- claim 4: hangar blindness for the watch_t record's site.
    ct = next(s for s in scen["sites"] if s["name"] == "crash_t")
    mx, my = float(ct["pos"][0]), float(ct["pos"][1])
    mz = 0.6
    b1, v1 = w.aerial_blind((mx, my, mz), uo["camera"], z=None, grid_m=5.0)
    zu = float(uo.get("z_m", 80.0))
    b2, _ = w.aerial_blind((mx, my, mz), uo["camera"], z=zu, grid_m=5.0)
    say(b1, f"crash_t blind on a 5 m STRICT aerial grid "
            f"{'' if b1 else f'— RESOLVED from {v1}'}")
    say(b2, f"crash_t blind on the exact uav spawn plane z={zu}"
            f"{'' if b2 else ' — RESOLVED'}")

    # ---- claim 5: the specialist margin (the eye never moved).
    rb = eye("rover_b")
    d_rb = float(np.hypot(mx - rb[0], my - rb[1]))
    ok_b, pxb, _ = w.cam_sees(fl["rover_b"]["camera"], rb, (mx, my, mz),
                              1.2, 2.0)
    say(ok_b and d_rb <= EYE_ROVER - 100.0,
        f"rover_b's STATIONARY spawn eye resolves crash_t: dist "
        f"{d_rb:.1f} m (margin {EYE_ROVER - d_rb:.1f} m inside the "
        f"{EYE_ROVER:.1f} m eye, px {pxb:.1f}) — the watch_t grant "
        "changed WHO may act on this eye and WHEN, never the eye")

    # ---- claim 6: the radio-shadow cost at the delegated park.
    # (hb and its NAME are computed HERE, before claim 3's
    # remove_boxes shifted w.name — a post-removal name index is the
    # kind of stale-handle slip the audit family exists for.)
    hb = next(i for i in range(len(lo))
              if lo[i][2] >= 3.0 and lo[i][0] <= mx <= hi[i][0]
              and lo[i][1] <= my <= hi[i][1])
    park_ant = (mx, my, w.ground_at(mx, my) + 2.0 + 1.5)
    inside = all(lo[hb][k] <= park_ant[k] <= hi[hb][k] for k in range(3))
    say(inside, f"a rover parked at the crash_t marker puts its antenna "
                f"z {park_ant[2]:.1f} INSIDE the roof band z "
                f"[{lo[hb][2]:.1f},{hi[hb][2]:.1f}] (box {w.name[hb]}) — "
                "the delegated watch keeps the eyes and LOSES the radio")

    def ant(unit, pos=None):
        p = pos or fl[unit].get("pos") or fl[unit]["start"]
        return (float(p[0]), float(p[1]),
                w.ground_at(float(p[0]), float(p[1]))
                + float(fl[unit].get("z_m", 2.0)) + 1.5)

    targets = {"c2": (float(fl["c2"]["pos"][0]), float(fl["c2"]["pos"][1]),
                      1.5),
               "uav@spawn": ant("uav"),
               "uav@park_crash_n": (nx, ny, w.ground_at(nx, ny) + zu + 1.5),
               "rover_a@spawn": ant("rover_a")}
    for who, p in targets.items():
        d = float(np.linalg.norm(np.asarray(park_ant) - np.asarray(p)))
        say(not w.los(park_ant, p),
            f"parked-at-crash_t -> {who}: world.los FALSE (dist {d:.0f} m) "
            "— entry 48 measured the dropped-row cost this law makes; the "
            "delegated arm inherits it honestly")

    # ---- claim 7: the issuer's links are NOT suppressed.
    ua = ant("uav")
    for who, p in (("rover_a@spawn", ant("rover_a")),
                   ("rover_b@spawn", ant("rover_b"))):
        d = float(np.linalg.norm(np.asarray(ua) - np.asarray(p)))
        rr = min(float(fl["uav"]["radio"]["r_m"]),
                 float(fl[who.split("@")[0]]["radio"]["r_m"]))
        say(w.los(ua, p) and d <= rr - 50.0,
            f"{who} -> uav@spawn: world.los TRUE, dist {d:.1f} m vs the "
            f"{rr:.0f} m min(r_m) horizon (margin {rr - d:.1f} m) — the "
            "e-cut pair is [c2, uav]; these rover<->uav legs LIVE through "
            "it (brief §3: comms never artificially suppressed to make "
            "delegation look necessary)")

    # ---- claim 8: the relay margin, LOUD.
    up = (nx, ny, w.ground_at(nx, ny) + zu + 1.5)
    c2a = (float(fl["c2"]["pos"][0]), float(fl["c2"]["pos"][1]), 1.5)
    d8 = float(np.linalg.norm(np.asarray(up) - np.asarray(c2a)))
    hor = min(float(fl["uav"]["radio"]["r_m"]),
              float(fl["c2"]["radio"]["r_m"]))
    say(w.los(up, c2a) and d8 <= hor,
        f"uav parked over crash_n -> c2: los TRUE, {d8:.1f} m vs the "
        f"{hor:.0f} m horizon (margin {hor - d8:.1f} m — LOUD, and the "
        "e-family confirm chain rides it)")

    print()
    if bad:
        print(f"E49_SCAN_FAILED ({len(bad)})")
        return 1
    print("E49_SCAN_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
