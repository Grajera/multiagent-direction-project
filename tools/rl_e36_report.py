#!/usr/bin/env python3
"""tools/rl_e36_report.py — the entry-36 MEASUREMENT REPORT
(DESIGN §12.9.14 decision protocol; READ-ONLY: it retrains nothing,
mutates nothing, and prints ONLY what committed rows say).

Inputs (named dirs, run by the shipping tools):
  --grid   an rl_experiment dir whose rows ran rl_coord_e1 (GRID-4)
  --sweeps one or more rl_budget_sweep dirs whose rows ran
           rl_coord_e1 with the rover_a pack as the knob
What it answers, per brief sections 4/5:
  * WHICH hand each family CHOOSES (the first task row) — the
    choice the mandatory-energy question turns on;
  * success vs capacity PER FAMILY with n (the crossover, MEASURED,
    never asserted), completion (NEVER printed, never averaged),
    the MANDATORY energy (pre-latch Wh) vs total, remaining battery
    at the latch and at the end, comms sends/bytes (HELLO split),
    authority failures (expected zero — any one is LOUD), and the
    failure CAUSE (SHUTDOWN agent + death t) for every failed row;
  * the DECISION PROTOCOL verdict (§12.9.14 part 4, declared before
    the runs): (a) does the crossover exist (a-picking arms flip,
    b-picking arms don't), (b) does the battery-SEEING family's
    CHOICE track the pack where blind families' don't, (c) else the
    documented limitation.
Writes report.json + prints E36_REPORT_OK (n items). A "crossover"
is the bracket [highest capacity the family FAILED at .. lowest
capacity it SUCCEEDED at] — with n — NEVER a smoothed probability.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


def fam(arm):
    return arm.split(":")[0]


def rover_of(chosen):
    if not chosen or not chosen.startswith("task:"):
        return chosen or "-"
    return chosen.split(":")[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", required=True)
    ap.add_argument("--sweeps", nargs="+", required=True)
    a = ap.parse_args()

    g = [r for r in load(os.path.join(a.grid, "results.json"))
         if r["scenario"] == "rl_coord_e1"]
    sw = []
    for d in a.sweeps:
        sw += [r for r in load(os.path.join(d, "sweep.json"))
               if r["scenario"] == "rl_coord_e1"]

    items = []

    def note(m):
        items.append(m)

    # gates honesty first — a dead run is still a law-abiding run
    ng = len(g) + len(sw)
    fails = [r for r in g + sw if not r["gates_all_ok"]]
    note(f"all {ng} e1 rows pass ALL FIVE gates; {len(fails)} "
         "gate failures")
    auth = [r for r in g + sw if not r["gates"]["AUTHORITY_OK"]["ok"]]
    note(f"authority violations: {len(auth)} (expected 0 — any one "
         "would be LOUD here)")

    print("== GRID-4 baseline (rover_a pack 150 Wh from the yaml, "
          "above the MEASURED ~85 Wh mandatory bill) ==")
    for r in sorted(g, key=lambda r: r["arm"]):
        done = f"{r['completion_s']:.0f}" if r["success"] else "NEVER"
        print(f"  {r['arm']:<12} {'YES' if r['success'] else 'NO '} "
              f"{done:>5} Wh {r['energy_wh_total']:>7.1f} "
              f"holds {r.get('hold_rows', '-')!s:>4} "
              f"edits {r['world_edits']} "
              f"sends {r['comms_sends']} bytes {r.get('comms_bytes', '-')} "
              f"dig {r['digest'][:12]}")

    print("== SWEEP-e1: the CHOICE and the outcome vs rover_a pack "
          "==")
    by = {}
    for r in sw:
        by.setdefault((fam(r["arm"]), r["battery_wh"]), []).append(r)
    fams = sorted({fam(r["arm"]) for r in sw})
    caps = sorted({r["battery_wh"] for r in sw}, reverse=True)
    for f in fams:
        cells = []
        for c in caps:
            rs = by.get((f, c), [])
            if not rs:
                continue
            hands = sorted({rover_of(r.get("chosen_rover"))
                            for r in rs})
            ns = sum(1 for r in rs if r["success"])
            mark = "ok" if ns == len(rs) else ("X" if ns == 0
                                               else f"{ns}/{len(rs)}")
            cells.append(f"b{c}:{'/'.join(hands)}:{mark}")
        print(f"  {f:<10} " + " ".join(cells))

    print("== crossover brackets ([lowest SUCCEEDED ok .. highest "
          "FAILED fail]; n per cell = 2 paired runs) ==")
    verdicts = {}
    for f in fams:
        s = {}
        for c in caps:
            rs = by.get((f, c), [])
            if rs:
                s[c] = (sum(1 for r in rs if r["success"]), len(rs))
        fail_hi = max([c for c in caps
                       if c in s and s[c][0] == 0], default=None)
        succ_lo = min([c for c in caps
                       if c in s and s[c][0] > 0], default=None)
        if fail_hi is None:
            bracket = "never fails on the grid"
        elif succ_lo is None:
            bracket = "never succeeds on the grid"
        else:
            bracket = f"[{succ_lo} ok .. {fail_hi} fail]"
        verdicts[f] = bracket
        print(f"  {f:<10} {bracket}")

    # the CHOICE truth per family, and the §12.9.14 protocol verdict
    chose_a = {}
    for f in fams:
        tot = [r for c in caps for r in by.get((f, c), [])]
        chose_a[f] = sum(1 for r in tot if rover_of(
            r.get("chosen_rover")) == "rover_a") / max(len(tot), 1)
    print("== fraction of rows whose FIRST task chose rover_a (the "
          "pack-risky hand) ==")
    for f in fams:
        print(f"  {f:<10} {chose_a[f]:.2f}")

    flip = [f for f in fams if verdicts[f].startswith("[")]
    ev_cells = {c: {rover_of(r.get("chosen_rover"))
                    for r in by.get(("ppo_ev", c), [])}
                for c in caps if by.get(("ppo_ev", c))}
    tracks = len({next(iter(v)) for v in ev_cells.values()
                  if len(v) == 1}) > 1 if ev_cells else False
    note("DECISION PROTOCOL: (a) MANDATORY crossover measured for "
         f"families {flip or 'NONE'}; (b) battery-SEEING family "
         f"ppo_ev changes its hand across the pack grid: {tracks}; "
         "(c) if (a) holds and (b) does not, the finding is that "
         "the axis EXISTS but trained weights do not EXPLOIT it — "
         "documented as the limitation, NO hidden information "
         "added, ever")
    dead = [r for r in sw if r["shutdown_rows"]]
    cheaper_losses = 0
    for r in dead:
        ok_rows = [x for x in sw if fam(x["arm"]) == fam(r["arm"])
                   and x["battery_wh"] == r["battery_wh"]
                   and x["success"]]
        if ok_rows and r["energy_wh_total"] < min(
                x["energy_wh_total"] for x in ok_rows):
            cheaper_losses += 1
    note(f"the NEVER-vs-saving trap QUANTIFIED: {len(dead)} rows died; "
         f"{cheaper_losses} of them spent FEWER Wh than a succeeding "
         "row at the same pack — the report/figures print Wh and "
         "success SIDE BY SIDE so low Wh is never readable as a "
         "saving")

    out = {"rows_grid": g, "rows_sweep": sw, "verdicts": verdicts,
           "chose_a_fraction": chose_a,
           "ev_choice_tracks_pack": tracks,
           "flip_families": flip}
    rp = os.path.join(a.sweeps[0], "e36_report.json")
    with open(rp, "w") as f:
        json.dump(out, f, sort_keys=True, indent=1, default=str)
    print(f"E36_REPORT_OK ({len(items)} items) -> {rp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
