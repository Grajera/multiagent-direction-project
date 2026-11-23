#!/usr/bin/env python3
"""x1 PARAMETER SWEEP (DESIGN §12.5 entry 14): 3 authority arms ×
4 communication conditions, every cell a FULL headless run with the
instrument knob ON — so each metric can be EXPLAINED from the trace
(who knew what when, which candidates were weighed), not just measured.

The three arms are the shipped x1 yamls — byte-identical except the
authority block. The four conditions only ever SUBTRACT faults from the
arms' own fault block (adding a fault nobody authored would be inventing
physics, not sweeping parameters):

  shipped      as authored: uplink_cut (c2,uav) [10,90) + node_down
               rover_a@75 — the stress the arms were designed against
  clean_sky    faults: [] — every link alive, every hand alive: the
              baseline that separates "authority cost" from "comms cost"
  cut_only     only the uplink cut survives: pure CENTRAL-BRAIN
               isolation — delegated/adaptive keep working locally,
               centralized must wait for the ORDER
  dead_a_only  only the dead rover_a radio survives: pure CAPABILITY
               loss — the tasking law's reject/re-pick path, no isolation

THE PROOF THE SWEEP NEVER TOUCHED THE SHIPPED PATHS: the three
`shipped` cells re-digest BYTE-IDENTICAL to the three pinned digests
(tests/test_x1.py owns those hashes; this tool refuses, loudly, if one
moves). The instrument knob rides every cell because digest() never
hashes notes — the pinned hashes must NOT move even with it on
(pinned in the run_mission gate and in tests/test_observe.py).

CPU only — the strata world files, no kernel, no GPU; the Isaac GPU
sessions stay the author's separate windows.

Writes out/x1_sweep_<stamp>/:
  <arm>_<condition>/   the full dump of each cell (six ledgers +
                       notes.jsonl + scenario.json — an observe.Trace
                       can open any cell directly)
  rows.jsonl           one metric row per cell (ttf per site, goal time,
                       digest, audit, counts) — grep/jq friendly
  summary.json         conditions table + digests + which cells matched
                       the pinned shipped digests
Exit 0 only if all 30 cells ran, all audits are clean, and the three
shipped cells match their pinned digests. run_cell also accepts
COMPOUND axis names joined with "+" (entry 17: the window-END band
{win200..win260} and the revocation {revoke} experiments ride this
same code path through tools/x1_window_falsify.py).

Usage:  python3 -I tools/x1_sweep.py [--outdir DIR] [--quick]
        (--quick runs only the three shipped cells — the proof, cheap)
"""
import glob
import json
import os
import sys
import tempfile
from datetime import datetime

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))
import uav  # time_to_first_command: requirement 7, read from ledgers
from rollout import Rollout
from run_mission import goal_met, load_scenario, scenario_path

ARMS = ("centralized", "delegated", "adaptive")
CONDITIONS = ("shipped", "clean_sky", "cut_only", "dead_a_only",
              # PARAMETER AXES (the 2026-11-23 extension): each axis is
              # applied on top of the SHIPPED fault pair (equivalent
              # comms stress everywhere) and the SAME value into every
              # arm — equivalent conditions, no arm gets a private
              # setting. Points equal to the shipped value are NOT
              # re-run (the shipped cell IS that point; same inputs =
              # same digest, so re-running it would only cost time).
              "hello5", "hello30",          # comms interval (beacon s)
              "age15", "age60",             # observation freshness
                                            # (tasker max_fix_age_s)
              "timeout10", "timeout40")     # ANSWER timeout law

# each axis mutator edits the RAW yaml (the loader stays the law):
def _axis(name, raw):
    fleet = raw["fleet"]
    if name.startswith("hello"):
        v = float(name[5:])
        for spec in fleet.values():
            spec.setdefault("radio", {})["hello_s"] = v
    elif name.startswith("age"):
        v = float(name[3:])
        for who in ("uav", "c2"):
            fleet[who]["max_fix_age_s"] = v
    elif name.startswith("timeout"):
        v = float(name[7:])
        for who in ("uav", "c2"):
            fleet[who]["answer_timeout_s"] = v
    elif name.startswith("win"):
        # WINDOW-END axis (entry 17 band sweep): move the END of the
        # ONE declared grant window to a new point in time — scenario
        # DATA only, the authority law untouched. An arm with no
        # declared window cannot be swept this way: LOUD refusal, not
        # a silent skip.
        v = float(name[3:])
        grants = raw.get("authority", {}).get("grants")
        if not grants or len(grants) != 1:
            raise KeyError(f"win axis needs exactly ONE declared grant "
                           f"window, got {grants!r}")
        grants[0]["window_s"][1] = v
    elif name == "revoke":
        # REVOCATION axis (entry 17): the executor law's fleet knob
        # revoke_on_unseat ON — for EVERY spec that declares a work
        # block (the same value into every arm; a knob, not a
        # per-arm favor). The row behind it is gate-scored by
        # check.py's knob rule.
        for spec in fleet.values():
            if "work" in spec:
                spec["revoke_on_unseat"] = True
    else:
        raise KeyError(f"unknown axis {name!r}")
    return raw

# the three hashes tests/test_x1.py pins; duplicated ON PURPOSE as an
# independent backstop — if the sweep and the test can ever disagree,
# one of them is lying, and a disagreement IS the alarm.
PINNED = {
    "centralized": "2d091e6918e2c1622a738932834a5465accd9e79f085d9444b212cd9182b5f25",
    "delegated": "87173d8e68a8d3bf2a8023d3e63001cb518255dbe3e60dc4d0b3f0cbf7aeccd4",
    "adaptive": "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef",
}


def _faults_for(raw, cond):
    f = list(raw.get("faults", ()))
    if cond == "clean_sky":
        return []
    if cond == "cut_only":
        return [x for x in f if x["kind"] == "uplink_cut"]
    if cond == "dead_a_only":
        return [x for x in f if x["kind"] == "node_down"]
    return f  # shipped: the author's exact block


def run_cell(arm: str, cond: str, outdir: str) -> dict:
    """one cell: load through the REAL loader (temp yaml with the
    condition's faults — and for a PARAMETER AXIS, the shipped faults
    KEPT plus the axis value — instrument on), run, dump, measure.
    A compound axis names parts JOINED WITH "+" (entry 17:
    "timeout40+win245", "timeout40+revoke") — every part applies
    through the same mutator, the SAME law as a single axis."""
    with open(scenario_path(f"x1_{arm}")) as f:
        raw = yaml.safe_load(f)
    axis = cond not in ("shipped", "clean_sky", "cut_only", "dead_a_only")
    raw["faults"] = (raw.get("faults", []) if axis
                     else _faults_for(raw, cond))
    if axis:
        for part in cond.split("+"):
            _axis(part, raw)
    raw["instrument"] = True
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
        yaml.safe_dump(raw, g)
        p = g.name
    try:
        scen = load_scenario(p)
    finally:
        os.unlink(p)
    ro = Rollout(scen).run()
    ro.dump(outdir)
    with open(os.path.join(outdir, "scenario.json"), "w") as fh:
        json.dump({"source_path": scenario_path(f"x1_{arm}"), "scen": scen},
                  fh, sort_keys=True, indent=1)

    gm_agent, gm_t = goal_met(ro)
    audit = ro.audit_decisions()
    comms = ro.net.ledger
    # decision LATENCY, the scoreboard's own formula (task/answer rows
    # minus the LATEST enabled_by cite that LANDED on the decider):
    landed = {}
    for e in comms:
        if e["ev"] == "deliver":
            landed.setdefault((e["to"], e["mid"]), e["t"])
    lat = []
    for d in ro.decisions:
        ch = d["chosen"]
        if ch.startswith(("task:", "answer_yes", "answer_no",
                          "task_accepted", "task_rejected",
                          "task_retry", "task_timed_out")):
            cites = [landed.get((d["agent"], m))
                     for m in (d.get("enabled_by") or [])]
            cites = [c for c in cites if c is not None]
            if cites:
                lat.append(round(d["t"] - max(cites), 3))
    lat.sort()
    # the WHY record (from the notes: the rules' own candidate rows):
    picks = [{"t": n["t"], "rule": n["rule"], "chosen": n["chosen"],
              "considered": n.get("considered")}
             for n in ro.notes
             if n.get("rule") in ("uav._pick_rover", "c2.rule4_pick")]
    row = {
        "arm": arm, "condition": cond,
        "axis": axis,
        "faults": raw["faults"],
        "digest": ro.digest(),
        "pinned_match": (cond == "shipped" and ro.digest() == PINNED[arm]),
        "audit_clean": audit == [],
        "goal_met_s": gm_t, "goal_by": gm_agent,
        "decisions": len(ro.decisions),
        "notes": len(ro.notes),
        "sends": sum(1 for e in comms if e["ev"] == "send"),
        "tx_bytes": sum(e.get("bytes", 0) for e in comms
                        if e["ev"] == "send"),
        "drops": sum(1 for e in comms if e["ev"] == "drop"),
        "link_downs": sum(1 for e in comms if e["ev"] == "link_down"),
        "world_edits": len(ro.world_edits),
        "decision_latency_s": {
            "n": len(lat),
            "min": lat[0] if lat else None,
            "med": lat[len(lat) // 2] if lat else None,
            "max": lat[-1] if lat else None},
        "explain": {
            "waits": [d["chosen"] for d in ro.decisions
                      if d["chosen"].startswith("none_")],
            "rescues": [d["chosen"] for d in ro.decisions
                        if d["chosen"].startswith(("task_retry",
                                                   "task_timed_out"))],
            "stale_acts": [d["chosen"] for d in ro.decisions
                           if ":stale" in d["chosen"]],
            "picks": picks},
        "ttf": uav.time_to_first_command(ro),
    }
    return row


def main() -> int:
    args = sys.argv[1:]
    quick = "--quick" in args
    outdir = None
    if "--outdir" in args:
        outdir = args[args.index("--outdir") + 1]
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    outdir = outdir or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "out", f"x1_sweep_{stamp}")
    os.makedirs(outdir, exist_ok=True)

    conds = ("shipped",) if quick else CONDITIONS
    rows = []
    for arm in ARMS:
        for cond in conds:
            cell = os.path.join(outdir, f"{arm}_{cond}")
            row = run_cell(arm, cond, cell)
            rows.append(row)
            goal = (f"t={row['goal_met_s']:g} by {row['goal_by']}"
                    if row["goal_met_s"] is not None else "NEVER")
            med = row["decision_latency_s"]["med"]
            print(f"{arm:12s} {cond:11s} digest {row['digest'][:12]}… "
                  f"{'PINNED-MATCH' if row['pinned_match'] else 'new'}  "
                  f"audit {'clean' if row['audit_clean'] else 'VIOLATIONS'}  "
                  f"goal {goal}  medlat {med if med is not None else '-'}  "
                  f"tx {row['sends']}msg/{row['tx_bytes']}B  "
                  f"drops {row['drops']}")

    with open(os.path.join(outdir, "rows.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, default=sorted) + "\n")
    summary = {
        "stamp": stamp, "arms": list(ARMS), "conditions": list(conds),
        "pinned": PINNED,
        "pinned_matches": {r["arm"]: r["digest"]
                           for r in rows if r["condition"] == "shipped"},
        "rows": rows,
    }
    with open(os.path.join(outdir, "summary.json"), "w") as f:
        json.dump(summary, f, sort_keys=True, indent=1, default=sorted)
    print(f"\nwrote {outdir}  ({len(rows)} cells)")

    bad = [r for r in rows if r["condition"] == "shipped" and not r["pinned_match"]]
    dirty = [r for r in rows if not r["audit_clean"]]
    if bad:
        print("FAIL: shipped cell digest moved — the sweep touched a "
              "shipped path: " + ", ".join(r["arm"] for r in bad))
        return 1
    if dirty:
        print("FAIL: audit violations: " + ", ".join(
            f"{r['arm']}/{r['condition']}" for r in dirty))
        return 1
    print("X1_SWEEP_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
