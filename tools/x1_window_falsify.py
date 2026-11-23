#!/usr/bin/env python3
"""x1 GRANT-WINDOW FALSIFICATION RUN (DESIGN §12.5 entry 16).

The question entry 15 LEFT OPEN: the adaptive arm == delegated on every
sweep cell EXCEPT timeout40, where it NEVER finishes. Two causes are
confounded in that one cell — (a) the 40 s patience moved the uav-issued
work's EXECUTION to t=245, and (b) the grant window [10,235) closed at
235, so the rover's EXECUTION-TIME issuer check (agent.py: the joule is
spent under the ISSUER's CURRENT hold) refused rover_b's own accepted
TASK, and c2's seated rescue then hit its own banned/stale roster
(none_eligible). Which one is the CAUSE?

CONTROLLED CONTRAST — exactly ONE leaf differs between the two cells:
  baseline  scenarios/x1_adaptive.yaml        + timeout40 axis
            window [10, 235) — the cell entry 15 measured (goal NEVER,
            digest pinned BELOW as an independent backstop)
  variant   scenarios/x1_adaptive_w340.yaml   + the SAME timeout40 axis
            window [10, 340) — the END moved past the measured
            work-execution instant, nothing else
  reference scenarios/x1_delegated.yaml       + the SAME timeout40 axis
            (no window at all: the uav is SEATED THROUGHOUT) — the
            working cell entry 15 scored at goal 330. If removing the
            handover boundary was the whole story, the variant's six
            ledgers must become this cell's BYTE-FOR-BYTE.
All three go through the SAME tools/x1_sweep.run_cell — one code path,
the same axis mutator (the timeout value is applied identically to
all), the same metrics, instrument ON. The scenario parity is CHECKED,
not trusted: the parsed yamls are walked and must differ at exactly
TWO paths (the scenario name, and grants[0].window_s[1]).

Zero policy code touched: the window is scenario DATA (an authority.py
grant row), and the failure is LEFT STANDING in the baseline cell.

The COMPARISON is read back from the cell dumps with observe.Trace —
the same knowledge layer the HUD/panel use, never a second measurement:
  * every task/work/authority decision row (t, agent, chosen)
  * every TASK msg's DELIVERY (send -> landing, from the comms ledger)
  * the rover's OWN work-authority note (issuer, flag, issuer_holds)
  * rejection rows + their recorded reasons (q_why_was_a_task_rejected)
  * the authority seat for the two delegated legs at the decision
    instants (issue t=172, handover t=235, execution t=245)
  * goal time — the honest NEVER kept visible

Writes out/x1_window_<stamp>/:
  <cell>/            the full run dumps (six ledgers + notes + scenario)
  rows.jsonl         the three sweep-format metric rows
  comparison.json    the trace-derived side-by-side (see above)
Exit 0 only if ALL audits are clean, the parsed-dict parity holds, the
baseline cell re-digests the entry-15 hash (the proof the variant
didn't leak into the baseline's path, and the shipped path is intact),
AND the variant's digest equals the reference cell's (the boundary-
removal claim, MEASURED live, not asserted from constants).

Modes (entry 17 added the last two):
  (default)      the CONTRAST: baseline / w340 variant / delegated
                 reference — the entry-16 falsification (X1_WINDOW_OK)
  --band         the window-END band {200,220,235,244,245,260} at
                 timeout40, half-open seat replayed per cell, win235
                 anchor re-digests the entry-15 cell (X1_BAND_OK)
  --revoke       the release law as a SEPARATE variant: baseline,
                 timeout40+revoke, and w340+revoke where the knob
                 MUST be inert (X1_REVOKE_OK)

Usage:  python3 -I tools/x1_window_falsify.py [--band | --revoke]
        [--outdir DIR]
"""
import json
import os
import sys
from datetime import datetime

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from observe import Trace                     # the read layer (entry 14)
from run_mission import scenario_path
from x1_sweep import run_cell                 # ONE run path for both cells

BASELINE, VARIANT, REFERENCE = "adaptive", "adaptive_w340", "delegated"
COND = "timeout40"

# the baseline cell's digest, measured 2026-11-23 in the 30-cell sweep
# (out/x1_sweep_20261123_112557). Pinned here as an INDEPENDENT
# backstop — if this moves, this experiment changed something it must
# not, and the comparison is void.
PINNED_BASELINE = ("3723de5d0958e3f6cd4d13d644ab06f1b339afb43fb4"
                   "ce4b7261645a1e3d2c57")
# the entry-16 collapse fact (w340 + timeout40 == delegated +
# timeout40) — reused by the --revoke mode to prove the revocation
# knob is INERT when authority never breaks mid-flight.
PINNED_COLLAPSE = ("aea8db40a1b9021621ee02a43de7c9683d8a4b5c3d45c"
                   "bdef08c6ff84697ebaa")

# entry 17 band sweep: where does the timeout40 outcome flip as the
# grant window's END moves? 235 is the shipped value (the in-band
# anchor: that cell MUST re-digest PINNED_BASELINE); 244/245 probe
# the HALF-OPEN boundary (the joule instant is 245.0 — a window
# ending at 245.0 is GONE at 245.0, so a closed-window reading would
# show 245 succeed where the half-open law shows it fail).
BAND_ENDS = (200.0, 220.0, 235.0, 244.0, 245.0, 260.0)

# PINS FILLED FROM MEASURED REAL ROWS (entry 17) — the honest order:
# the modes print before they pin; once real cells have run, the
# measured pattern lands here and every later run is guarded against
# drift (empty dict = print-only, never an assumed expectation).
# MEASURED 2026-11-23 (out/x1_window_band_20261123_144606, audits all
# clean, win235 anchor re-digests the entry-15 cell): the flip is
# TWOFOLD, not one boundary. end<=220 SUCCESS (c2 re-seated while the
# hand is still IN RADIO REACH — its TASK lands mid-drive, the hand
# swaps issuer, the joule at 245 is lawful under c2); end in
# {235,244,245} NEVER (the hand parks at ~244.5 INSIDE the pile's
# radio shadow before c2's next tasking grid act at 250 — no lawful
# TASK can reach it); end>=260 SUCCESS (uav still seated AT the joule
# instant — win245 vs win260 is the HALF-OPEN boundary replayed
# exactly: seat GONE at 245.0 for [10,245), uav at 245.0 for
# [10,260)).
BAND_PIN = {200.0: 330.0, 220.0: 330.0, 235.0: None, 244.0: None,
            245.0: None, 260.0: 330.0}
# MEASURED 2026-11-23 (out/x1_window_revoke_20261123_144838): the
# goal of each revoke-mode cell. The law RELEASES the rover at
# 235.0 (the exact half-open boundary — its first act after the
# window closes), the WHEELS stop outside the pile's radio shadow,
# and c2's re-seated TASK (sent 240, the next grid act) LANDS for
# the first time: accept 241, drive, work 251-291, goal t=340 —
# NEVER becomes SUCCESS ten seconds behind the w340 arm, WITHOUT
# any authority being moved, granted or negotiated. The stuck-task
# condition itself was the radio blocker: a released hand parks
# WHERE A LAWFUL RESCUE CAN REACH IT.
REVOKE_PIN = {"baseline": None, "revoke": 340.0, "w340_revoke": 330.0}

# the decision instants whose AUTHORITY SEAT the comparison replays:
#   172 = the uav issues the rover_b TASK (the in-flight order)
#   235 = the shipped window's END (half-open: GONE at 235.0)
#   245 = rover_b is parked on the marker, joule about to be spent
SEATS_AT = (172.0, 235.0, 245.0)
LEGS = ("assignment", "work_action")


def _diff(a, b, path=()):
    """every leaf where two parsed yaml trees disagree — (path, a, b)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            out += _diff(a.get(k), b.get(k), path + (k,))
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff(x, y, path + (i,))
        return out
    return [] if a == b else [(path, a, b)]


def _cell_view(tr):
    """the falsification-relevant rows, read from ledgers/notes only."""
    keep = ("task:", "task_retry", "task_timed_out", "task_accepted",
            "accept_task", "refused_work_ok", "work_start", "work_done",
            "none_eligible")
    return {
        "task_work_rows": [
            {"t": d["t"], "agent": d["agent"], "chosen": d["chosen"],
             "enabled_by": d.get("enabled_by")}
            for d in tr.decisions
            if d["chosen"].startswith(keep)],
        "task_deliveries": [
            {"mid": s["mid"], "frm": s["frm"], "to": s["to"],
             "t_sent": s["t_sent"],
             "landed_at": (max(tr.landed.get(s["to"], {}).get(
                 s["mid"], ())) if tr.landed.get(s["to"], {}).get(
                 s["mid"]) else None)}
            for s in tr.sends if s["kind"] == "TASK"],
        "work_authority_notes": [
            {k: n.get(k) for k in ("t", "agent", "chosen", "issuer",
                                   "work_ok_flag",
                                   "issuer_holds_work_action", "kind",
                                   "secs")}
            for n in tr.notes
            if n.get("rule") == "rover.work_authority_check"],
        "rejections": tr.q_why_was_a_task_rejected(),
        "seats": [{f"{leg}@{t:g}": tr.policy.map_at(t)[leg]
                   for leg in LEGS} for t in SEATS_AT],
    }


def _band(outdir: str) -> int:
    """ENTRY 17 BAND MODE: the grant window's END swept over
    BAND_ENDS, the timeout40 axis fixed, everything else byte-identical
    (same run_cell, same shipped fault pair, same faults). Each cell
    also REPLAYS the half-open seat law at the joule instant from the
    cell's own dumped map — the boundary definition is part of what is
    measured, not assumed. The flip pattern was MEASURED before it was
    pinned (BAND_PIN empty = print-only; filled from real rows after
    the first run, then it guards every later run)."""
    rows, cells = [], {}
    for e in BAND_ENDS:
        cond = f"timeout40+win{e:g}"
        cell = os.path.join(outdir, f"adaptive_{cond}")
        row = run_cell("adaptive", cond, cell)
        rows.append(row)
        tr = Trace.load(cell)
        v = _cell_view(tr)
        seat = {tt: tr.policy.map_at(tt)["work_action"]
                for tt in (244.999, 245.0)}
        cells[f"win{e:g}"] = {
            "row": row, "seat_before_at_245": seat,
            "refused": [d["t"] for d in v["task_work_rows"]
                        if d["chosen"].startswith("refused_work_ok")],
            "work_start": [d["t"] for d in v["task_work_rows"]
                           if d["chosen"].startswith("work_start")],
            "c2_task_deliveries": [
                {"sent": d["t_sent"], "landed": d["landed_at"]}
                for d in v["task_deliveries"] if d["frm"] == "c2"],
        }
        goal = (f"t={row['goal_met_s']:g} by {row['goal_by']}"
                if row["goal_met_s"] is not None else "NEVER")
        anchor = (row["digest"] == PINNED_BASELINE)
        print(f"win{e:g}  digest "
              f"{'ANCHOR=ENTRY-15-CELL' if (e == 235.0 and anchor) else row['digest'][:12] + '…'}  "
              f"audit {'clean' if row['audit_clean'] else 'VIOLATIONS'}  "
              f"goal {goal}  seat@244.999/245.0: "
              f"{seat[244.999]}/{seat[245.0]}  refused {cells[f'win{e:g}']['refused']}  "
              f"work_start {cells[f'win{e:g}']['work_start']}")
    gates = {"audits_clean": all(r["audit_clean"] for r in rows),
             "anchor_win235_re_measures_entry15":
                 next(r["digest"] for r in rows
                      if r["condition"] == "timeout40+win235")
                 == PINNED_BASELINE}
    if BAND_PIN:
        gates["pattern_pinned"] = all(
            next(r["goal_met_s"] for r in rows
                 if r["condition"] == f"timeout40+win{e:g}") == g
            for e, g in BAND_PIN.items())
    with open(os.path.join(outdir, "band.json"), "w") as f:
        json.dump({"ends": list(BAND_ENDS), "cells": cells,
                   "gates": gates, "pinned_pattern": BAND_PIN},
                  f, sort_keys=True, indent=1, default=sorted)
    if all(gates.values()):
        print(f"wrote {outdir}\nX1_BAND_OK")
        return 0
    print("FAIL: " + ", ".join(k for k, b in gates.items() if not b))
    return 1


def _revoke(outdir: str) -> int:
    """ENTRY 17 REVOCATION MODE: three cells through the SAME
    run_cell — baseline adaptive/timeout40 (NO knob — the stuck-task
    condition preserved, digest MUST re-measure PINNED_BASELINE),
    the same cell with the executor law's revoke_on_unseat knob ON
    across the broken handover, and adaptive_w340/timeout40+revoke
    (law ON where authority never breaks mid-flight — MUST re-measure
    PINNED_COLLAPSE BYTE-IDENTICAL: the knob is INERT unless the map
    actually unseats a task's issuer before its joule). The
    stuck-condition test is STRUCTURAL, read from rows: does a
    revoke_task row exist, did the refusal/chase pattern change, does
    the re-seated tier's next TASK now LAND (the hand stopped driving
    into the pile's radio shadow)? — and goal is REPORTED, never
    presumed."""
    spec = (("adaptive", "timeout40", PINNED_BASELINE, "baseline"),
            ("adaptive", "timeout40+revoke", None, "revoke"),
            ("adaptive_w340", "timeout40+revoke", PINNED_COLLAPSE,
             "w340_revoke"))
    cells, gates = {}, {}
    for arm, cond, pin, key in spec:
        cell = os.path.join(outdir, f"{arm}_{cond}")
        row = run_cell(arm, cond, cell)
        tr = Trace.load(cell)
        v = _cell_view(tr)
        rev = [d for d in tr.decisions
               if d["chosen"].startswith("revoke_task:")]
        cells[key] = {
            "arm": arm, "cond": cond, "row": row,
            "revoke_rows": [{"t": d["t"], "agent": d["agent"],
                             "chosen": d["chosen"],
                             "cites": d["enabled_by"]} for d in rev],
            "refused": [d["t"] for d in v["task_work_rows"]
                        if d["chosen"].startswith("refused_work_ok")],
            "work_start": [d["t"] for d in v["task_work_rows"]
                           if d["chosen"].startswith("work_start")],
            "accept_task": [d["t"] for d in v["task_work_rows"]
                            if d["chosen"].startswith("accept_task")],
            "task_deliveries": [
                {"frm": d["frm"], "sent": d["t_sent"],
                 "landed": d["landed_at"]}
                for d in v["task_deliveries"]],
        }
        if pin is not None:
            gates[f"{key}_digest_pinned"] = row["digest"] == pin
        goal = (f"t={row['goal_met_s']:g} by {row['goal_by']}"
                if row["goal_met_s"] is not None else "NEVER")
        print(f"{key:12s} {arm:13s} {cond:20s} digest "
              f"{row['digest'][:12]}…  audit "
              f"{'clean' if row['audit_clean'] else 'VIOLATIONS'}  "
              f"goal {goal}  revoke@{[d['t'] for d in rev]}  "
              f"refused {cells[key]['refused']}  "
              f"work_start {cells[key]['work_start']}")
    gates["audits_clean"] = all(c["row"]["audit_clean"]
                                for c in cells.values())
    # STRUCTURAL stuck-condition readings (measured, then pinned in
    # REVOKE_PIN below so no drift can hide them):
    stuck = {"baseline_chased_refused_never": (
        len(cells["baseline"]["refused"]) == 1
        and not cells["baseline"]["work_start"]),
        "revoke_fired": len(cells["revoke"]["revoke_rows"]) >= 1,
        "w340_knob_inert": not cells["w340_revoke"]["revoke_rows"]}
    if REVOKE_PIN:
        for key, want in REVOKE_PIN.items():
            stuck[f"pin_{key}"] = (
                cells[key]["row"]["goal_met_s"] == want)
    gates.update(stuck)
    with open(os.path.join(outdir, "revoke.json"), "w") as f:
        json.dump({"cells": cells, "gates": gates,
                   "pinned_goals": REVOKE_PIN},
                  f, sort_keys=True, indent=1, default=sorted)
    for k, b in gates.items():
        print(f"  gate {k}: {'OK' if b else 'FIRE'}")
    if all(gates.values()):
        print(f"wrote {outdir}\nX1_REVOKE_OK")
        return 0
    print("FAIL: " + ", ".join(k for k, b in gates.items() if not b))
    return 1


def main() -> int:
    args = sys.argv[1:]
    mode = ("band" if "--band" in args else
            "revoke" if "--revoke" in args else "contrast")
    prefix = {"contrast": "x1_window_", "band": "x1_window_band_",
              "revoke": "x1_window_revoke_"}[mode]
    outdir = (args[args.index("--outdir") + 1] if "--outdir" in args
              else os.path.join(ROOT, "out", prefix +
                                datetime.now().strftime("%Y%m%d_%H%M%S")))
    os.makedirs(outdir, exist_ok=True)
    if mode == "band":
        return _band(outdir)
    if mode == "revoke":
        return _revoke(outdir)

    # 1) PARITY, checked not trusted: the two scenario files must agree
    #    everywhere except the name and the ONE window-end leaf.
    with open(scenario_path(f"x1_{BASELINE}")) as f:
        raw_b = yaml.safe_load(f)
    with open(scenario_path(f"x1_{VARIANT}")) as f:
        raw_v = yaml.safe_load(f)
    diffs = _diff(raw_b, raw_v)
    leaves = {tuple(d[0]): d[2] for d in diffs}
    parity = (sorted(leaves, key=str) == sorted(
                  [("scenario",), ("authority", "grants", 0, "window_s", 1)],
                  key=str)
              and leaves.get(("authority", "grants", 0, "window_s", 1))
              == 340.0
              and leaves.get(("scenario",)) == f"x1_{VARIANT}")
    print("scenario parity: " +
          ("OK — exactly TWO leaves differ: " + ", ".join(
              "/".join(map(str, d[0])) + f" ({d[1]!r} -> {d[2]!r})"
              for d in diffs) if parity else
           f"VIOLATED — {diffs}"))

    # 2) the two cells, ONE run path (run_cell), SAME axis mutator.
    rows, traces = {}, {}
    for arm in (BASELINE, VARIANT, REFERENCE):
        cell = os.path.join(outdir, f"{arm}_{COND}")
        row = run_cell(arm, COND, cell)
        rows[arm] = row
        traces[arm] = Trace.load(cell)
        goal = (f"t={row['goal_met_s']:g} by {row['goal_by']}"
                if row["goal_met_s"] is not None else "NEVER")
        print(f"{arm:14s} {COND}  digest {row['digest'][:12]}…  "
              f"audit {'clean' if row['audit_clean'] else 'VIOLATIONS'}  "
              f"goal {goal}")

    # 3) the trace-derived side-by-side (observe, never a 2nd measure).
    views = {a: _cell_view(tr) for a, tr in traces.items()}
    print(f"\n--- {REFERENCE}_{COND} (reference: uav seated THROUGHOUT, "
          f"no window): digest {rows[REFERENCE]['digest'][:12]}… goal "
          f"{rows[REFERENCE]['goal_met_s']!r}")
    for arm in (BASELINE, VARIANT):
        print(f"\n--- {arm}_{COND}: task/work/authority rows")
        for r_ in views[arm]["task_work_rows"]:
            print(f"  t={r_['t']:6g} {r_['agent']:8s} {r_['chosen']}")
        for d in views[arm]["task_deliveries"]:
            print(f"  TASK {d['mid']} {d['frm']}->{d['to']} sent "
                  f"{d['t_sent']:g} landed {d['landed_at']}")
        for n in views[arm]["work_authority_notes"]:
            print(f"  authority check t={n['t']:g} issuer={n['issuer']} "
                  f"flag={n['work_ok_flag']} issuer_holds_work_action="
                  f"{n['issuer_holds_work_action']}")
        for ln in views[arm]["rejections"]:
            print("  " + ln)
        for s in views[arm]["seats"]:
            print("  seat " + "  ".join(f"{k}={v}" for k, v in s.items()))

    # 4) the verdict GATE (not the narrative — the rows below speak):
    rb, rv, rr = rows[BASELINE], rows[VARIANT], rows[REFERENCE]
    ok_parity = parity
    ok_baseline = rb["digest"] == PINNED_BASELINE
    ok_audits = all(r["audit_clean"] for r in rows.values())
    ok_boundary = rv["digest"] == rr["digest"]
    with open(os.path.join(outdir, "rows.jsonl"), "w") as f:
        for arm in (BASELINE, VARIANT, REFERENCE):
            f.write(json.dumps(rows[arm], sort_keys=True,
                               default=sorted) + "\n")
    with open(os.path.join(outdir, "comparison.json"), "w") as f:
        json.dump({"stamp": os.path.basename(outdir),
                   "parity_diffs": [[list(d[0]), d[1], d[2]]
                                    for d in diffs],
                   "cells": {arm: {"row": rows[arm], "view": views[arm]}
                             for arm in (BASELINE, VARIANT, REFERENCE)},
                   "gates": {"parity": ok_parity,
                             "baseline_digest_pinned": ok_baseline,
                             "audits_clean": ok_audits,
                             "variant_matches_delegated": ok_boundary}},
                 f, sort_keys=True, indent=1, default=sorted)

    print(f"\nbaseline goal {rb['goal_met_s']!r} vs variant goal "
          f"{rv['goal_met_s']!r} vs reference (delegated) goal "
          f"{rr['goal_met_s']!r}; window end is the ONLY difference "
          f"authored between baseline and variant"
          + (" — and the variant's six ledgers are BYTE-IDENTICAL to "
             "the reference: remove the handover from the mission's "
             "decisive span and the two maps trace the SAME run"
             if ok_boundary else
             " — NOTE: variant digest != delegated digest; the "
             "boundary removal did NOT collapse to the reference — "
             "read the traces"))
    if ok_parity and ok_baseline and ok_audits and ok_boundary:
        print(f"wrote {outdir}")
        print("X1_WINDOW_OK")
        return 0
    print("FAIL: " + "; ".join(
        m for m, b in (("parity violated", not ok_parity),
                       ("baseline digest moved", not ok_baseline),
                       ("audit violations", not ok_audits),
                       ("variant digest != delegated reference",
                        not ok_boundary)) if b))
    return 1


if __name__ == "__main__":
    sys.exit(main())
