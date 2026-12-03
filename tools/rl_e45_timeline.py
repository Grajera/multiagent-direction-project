#!/usr/bin/env python3
"""tools/rl_e45_timeline.py — the entry-45 DECISION-TIMELINE deliverable
(DESIGN §12.13; deliverable 4: "a detailed timeline of the PPO agent's
decisions"). READS ONE committed benchmark run row dir (ledgers only,
NO re-simulation) and prints a markdown timeline:

  * the comms law around the cut: the ORDER's send/queue/deliver rows,
    link_up/link_down for the cut pair, and the count of HELLO beacons
    dropped at the beacon instant (beacons never queue);
  * every tasking CONSULT from the seventh ledger (notes.jsonl, armed
    by instrument: true): t, site, cap, the CANDIDATES as the law saw
    them (grade, fix age, dist, cap_declared), and the CHOSEN action —
    this is the observation-at-decision + selected assignment +
    eligible alternatives deliverable item, straight from the sim's
    own note rows, never reconstructed;
  * every mission-critical decision row (decisions.jsonl): c2's ORDER,
    accepts, work_start, SHUTDOWN rows (shutdowns.jsonl), confirm/
    accept rows (the two-confirmers law shows its confirmers), and
    the goal latch (world_edits.jsonl row);
  * per-agent energy: mode-by-mode Wh totals (push billed vs pack for
    a death is the measured mid-push fact), and the last-heard pack
    levels at the first crash_n consult (what a battery-aware arm
    legitimately knew — the blind family's observation carried none
    of this, by law, and the timeline says so);
  * outcome line straight from the row (goal_met / completion).

Deterministic: everything printed is a ledger row (sorted by t); the
tool adds no numbers the ledgers do not contain (sums are exact sums
of ledger rows).

run: python3 -I tools/rl_e45_timeline.py \
       out/e45_g1_run1/runs/rl_coord_e45/ppo_0
"""
from __future__ import annotations

import json
import os
import sys


def rows(path):
    if not os.path.exists(path):
        return []
    return [json.loads(ln) for ln in open(path)]


def main(argv):
    if len(argv) < 1 or argv[0].startswith("--"):
        print(__doc__)
        return 1
    d = argv[0]
    scen = json.load(open(os.path.join(d, "scenario.json")))["scen"]
    name = os.path.basename(d)
    print(f"# decision timeline — `{name}` ({os.path.basename(os.path.dirname(d))}"
          f" / {name}), ledgers of ONE committed run row")
    print()
    packs = {r: scen["fleet"][r].get("battery_wh")
             for r in ("rover_a", "rover_b") if r in scen["fleet"]}
    uav_blk = scen["fleet"].get("uav", {})
    c2_blk = scen["fleet"].get("c2", {})
    print(f"- declared packs (yaml): {packs}; confirmation law "
          f"(loader-normalized): c2.confirm_required="
          f"{c2_blk.get('confirm_required')} uav lock "
          f"{uav_blk.get('lock_secs')}s {uav_blk.get('lock_law')!r} "
          f"relay_provenance={uav_blk.get('relay_provenance')}; "
          f"faults {[(f['kind'], f.get('at_s'), f.get('until_s')) for f in scen.get('faults', [])]}")
    print()

    comms = rows(os.path.join(d, "comms.jsonl"))
    print("## comms law at the cut (ledger rows)")
    for c in comms:
        pair = {tuple(c.get("pair", ()))} if "pair" in c else set()
        if c["ev"] in ("send", "deliver") and c.get("kind") == "ORDER":
            print(f"- t={c.get('t') or c.get('t_sent')}: ORDER {c['ev']} "
                  f"({c['frm']}->{c['to']}) t_queued={c.get('t_queued')} "
                  f"t_delivered={c.get('t_delivered')}")
        if c["ev"] in ("link_up", "link_down"):
            print(f"- t={c['t']}: {c['ev']} {tuple(c['pair'])}")
    drops = sum(1 for c in comms
                if c["ev"] == "drop" and c.get("kind") == "HELLO"
                and c.get("frm") == "uav" and c.get("to") == "c2")
    print(f"- uav->c2 HELLO beacons dropped at the beacon instant "
          f"(never queued): {drops}")
    print()

    notes = rows(os.path.join(d, "notes.jsonl"))
    print("## tasking consults (seventh ledger: what the LAW saw)")
    first_consult_t = None
    for n in notes:
        if n.get("klass") == "assignment" and n.get("agent") == "uav" \
                and "considered" in n:
            if first_consult_t is None:
                first_consult_t = n["t"]
            print(f"- t={n['t']}: site {n['site']} cap {n['cap']} -> "
                  f"**{n['chosen']}**"
                  + (f" (stale_ok {n['stale_s']}s)" if n.get("stale_s") else ""))
            for c in n["considered"]:
                print(f"    cand {c['rover']}: grade={c['grade']} "
                      f"fix_age={c['fix_age_s']}s dist={c['dist_m']}m "
                      f"cap_declared={c['cap_declared']} "
                      f"banned={c['banned']}"
                      + (f" already_tasked={c['already_tasked']}"
                         if "already_tasked" in c else ""))
    print()

    dec = rows(os.path.join(d, "decisions.jsonl"))
    print("## decision + mission events (decisions/shutdowns/world_edits)")
    for r in sorted(dec, key=lambda r: (r["t"], str(r.get("chosen")))):
        k = r.get("klass")
        if k in ("mission_goal", "confirm_accept", "confirm"):
            print(f"- t={r['t']}: {r.get('agent')} {r.get('chosen')}"
                  + (f" confirmers={r.get('confirmers')}" if r.get("confirmers") else ""))
        elif k in ("assignment",) and r.get("agent") != "uav":
            print(f"- t={r['t']}: {r.get('agent')} {r.get('chosen')}"
                  + (f" verdict_yes={r.get('verdict_yes')}"
                     if "verdict_yes" in r else ""))
        elif k == "work":
            print(f"- t={r['t']}: {r.get('agent')} {r.get('chosen')} "
                  f"secs={r.get('secs')} work_ok={r.get('work_ok_flag')}")
        elif k == "local_distinction":
            pass
        else:
            print(f"- t={r['t']}: {r.get('agent')} [{k}] {r.get('chosen')}")
    for s in rows(os.path.join(d, "shutdowns.jsonl")):
        print(f"- t={s.get('t')}: SHUTDOWN {s.get('name')} "
              f"(wh_capacity {s.get('wh_capacity')})")
    for w in rows(os.path.join(d, "world_edits.jsonl")):
        print(f"- t={w.get('t')}: world_edit {w.get('agent')} "
              f"{w.get('kind')} at {w.get('site')} "
              f"(boxes removed: {w.get('boxes')})")
    print()

    print("## energy (exact sums of energy.jsonl rows)")
    agg = {}
    for r in rows(os.path.join(d, "energy.jsonl")):
        a = agg.setdefault(r["name"], {"m": {}, "tx": 0.0, "left": None})
        a["m"][r["mode"]] = a["m"].get(r["mode"], 0.0) + r["wh_move"]
        a["tx"] += r["wh_tx"]
        a["left"] = r["wh_left"]
    for ag in sorted(agg):
        a = agg[ag]
        tot = sum(a["m"].values()) + a["tx"]
        print(f"- {ag}: spent {tot:.2f} Wh total "
              + ", ".join(f"{m}:{v:.2f}" for m, v in sorted(a["m"].items()))
              + f", tx:{a['tx']:.2f}; final left {a['left']:.2f}")
    if first_consult_t is not None:
        print("- pack levels at the last ledger row <= the first crash_n "
              "consult t=%.0f (what the battery channel could lawfully "
              "report; the blind family's observation contained NONE of "
              "these numbers):" % first_consult_t)
        le = rows(os.path.join(d, "energy.jsonl"))
        for ag in sorted({r["name"] for r in le}):
            last = None
            for r in le:
                if r["name"] == ag and r["t"] <= first_consult_t + 1e-9:
                    last = r["wh_left"]
            print(f"    {ag}: {None if last is None else round(last, 2)} Wh")
    print()
    print(f"(outcome rows are in results.json of the grid run; this tool "
          f"reprints no claim it cannot point at a ledger row for.)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
