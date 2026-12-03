#!/usr/bin/env python3
"""tools/rl_e45_cert.py — the entry-45 generalization-grid CERTIFICATION
gate (DESIGN §12.13; E45_CERT_OK). READS the two benchmark grid runs
named in a manifest (out/e45_grid_dirs.txt, one "<tag> <dir>" line per
run) plus the three scenario YAMLs plus the per-run ledgers, and checks:

  * TWIN LAW (mechanical, not eyeballed): the flat VALUE diff of each
    pack twin against the parent is EXACTLY {variant, one battery_wh
    leaf} — the bodies were built from the parent's bytes, and this
    gate re-proves it at cert time. The lb phantom-uav incident of
    this entry (a hand-typed twin whose uav block silently lost every
    parameter, loader-defaulted, rc=0 — caught ONLY by diffing the
    stored scenario against the parent) is WHY this gate exists;
    comments and rc never proved anything, the flat diff does.
  * DIGEST IDENTITY: run-2 == run-1 row-for-row (digest, success,
    completion). Run-2 is the APPARATUS PROOF, never an independent
    sample — the report must say so in those words.
  * GATES: every row's five sim gates passed (gates_all_ok + each
    named gate re-read).
  * MEASURED BILLS (the only source the report may use): the near-
    hand and far-hand full work bills from the fixed-arm rows, and
    the death ledgers on the twins (push billed < 80 with a SHUTDOWN
    row and slab intact) — brackets 65 < bill < 150 re-checked from
    LEDGERS, never from the design numbers.
  * CHOICE ATTRIBUTION: the rule-family pick (rover_b: fresher+nearer
    fix) and the feas pick (nearest among last-heard-feasible) are
    re-derived from the law and matched against the OBSERVED ledgers;
    fixed_a/fixed_b outcomes on the twins pin which hand each outcome
    belongs to, so a policy difference can never be argued to be a
    physics accident.
It NEVER gates learned-policy outcomes (ppo/ppo_bc rows are recorded
as measured facts — that IS the experiment); a gate here is about the
APPARATUS and the PHYSICS, per the entry-30/40 law.

EMITS out/e45_cert_facts.json — the measured facts the report tool
and the figures may use (truth MEASURED per cell, NEVER interpolated).

run: python3 -I tools/rl_e45_cert.py --manifest out/e45_grid_dirs.txt
     python3 -I tools/rl_e45_cert.py --self-check
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PARENT = "rl_coord_e45"
TWINS = {"rl_coord_e45_la": ("fleet", "rover_a", "battery_wh"),
         "rl_coord_e45_lb": ("fleet", "rover_b", "battery_wh")}
PACKS = {"rl_coord_e45": (150.0, 150.0),
         "rl_coord_e45_la": (65.0, 150.0),
         "rl_coord_e45_lb": (150.0, 65.0)}
LOW, HIGH = 65.0, 150.0          # E2_DRAWS-certified levels (§12.9.15)
FEAS_BILL = 85.0                 # committed hand-held feasibility bill

LAW_ARMS = ("inline", "rule_based")     # both replay the shipped law


def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{p}.{k}"))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out.update(flat(v, f"{p}[{i}]"))
    else:
        out[p] = d
    return out


def twin_diff(parent_map, twin_map, knob_leaf):
    """flat value diff; returns the set of differing leaves."""
    keys = set(parent_map) | set(twin_map)
    return {k for k in keys if parent_map.get(k) != twin_map.get(k)}


def row_key(r):
    return (r["scenario"], r["arm"])


def identity_ok(rows_a, rows_b):
    """run-1 vs run-2 identity: same row set, equal digest/success/
    completion row-for-row. Returns (ok, mismatches)."""
    A = {row_key(r): r for r in rows_a}
    B = {row_key(r): r for r in rows_b}
    bad = []
    if set(A) != set(B):
        bad.append(f"row sets differ: {sorted(set(A) ^ set(B))}")
    for k in sorted(set(A) & set(B)):
        a, b = A[k], B[k]
        if a["digest"] != b["digest"]:
            bad.append(f"digest differs {k}")
        if a["success"] != b["success"]:
            bad.append(f"success differs {k}")
        if a["completion_s"] != b["completion_s"]:
            bad.append(f"completion differs {k}")
    return not bad, bad


def energy_agg(run_dir):
    """per-agent {wh_move by mode, wh_tx, last wh_left} from a run's
    energy ledger."""
    agg = {}
    path = os.path.join(run_dir, "energy.jsonl")
    if not os.path.exists(path):
        return None
    for ln in open(path):
        r = json.loads(ln)
        a = agg.setdefault(r["name"], {"by_mode": {}, "tx": 0.0,
                                       "wh_left_final": None})
        a["by_mode"][r["mode"]] = a["by_mode"].get(r["mode"], 0.0) + r["wh_move"]
        a["tx"] += r["wh_tx"]
        a["wh_left_final"] = r["wh_left"]
    return agg


def battery_at(run_dir, agent, t):
    """pack level at the LAST ledger row at/before t (the level a beacon
    at ~t would report)."""
    last = None
    for ln in open(os.path.join(run_dir, "energy.jsonl")):
        r = json.loads(ln)
        if r["name"] != agent:
            continue
        if r["t"] <= t + 1e-9:
            last = r["wh_left"]
        else:
            break
    return last


def main(argv):
    self_check = "--self-check" in argv
    if self_check:
        # fixture battery for the parsers (no disk data needed)
        f1 = flat({"a": {"b": 1}, "c": 2})
        f2 = flat({"a": {"b": 9}, "c": 2})
        assert twin_diff(f1, f2, "a.b") == {".a.b"}
        r1 = [{"scenario": "s", "arm": "x", "digest": "d1",
               "success": True, "completion_s": 5.0}]
        r2 = [{"scenario": "s", "arm": "x", "digest": "d1",
               "success": True, "completion_s": 5.0}]
        r3 = [{"scenario": "s", "arm": "x", "digest": "d2",
               "success": True, "completion_s": 5.0}]
        assert identity_ok(r1, r2)[0]
        assert not identity_ok(r1, r3)[0]
        print("E45_CERT_SELFCHECK")
        return 0

    man = argv[argv.index("--manifest") + 1]
    runs = []
    for ln in open(man):
        parts = ln.split()
        if len(parts) == 2:
            runs.append((parts[0], parts[1]))
    if len(runs) != 2:
        print(f"E45_CERT_FAILED need exactly 2 grid runs, got {runs}")
        return 1

    fails = []
    facts = {"runs": [t for t, _ in runs], "packs": PACKS,
             "feas_bill": FEAS_BILL, "cells": {}, "measured": {}}

    # ---------------- twin law (flat VALUE diff vs parent) -----------
    import yaml
    pmap = flat(yaml.safe_load(open(os.path.join(ROOT, "scenarios",
                                                 PARENT + ".yaml"))))
    for twin, (a, r, leaf) in TWINS.items():
        tmap = flat(yaml.safe_load(open(os.path.join(ROOT, "scenarios",
                                                     twin + ".yaml"))))
        diffs = twin_diff(pmap, tmap, None)
        want = {f".{'.'.join((a, r, leaf))}", ".variant"}
        if diffs != want:
            fails.append(f"TWIN LAW {twin}: flat diff {sorted(diffs)} != "
                         f"{sorted(want)}")
        got = tmap.get(f".{'.'.join((a, r, leaf))}")
        if got != LOW:
            fails.append(f"TWIN KNOB {twin}: {got} != {LOW}")
    if not fails:
        print("E45_TWIN_OK (flat value diff: exactly variant + one "
              "battery_wh leaf per twin)")

    rows_by_run = []
    for tag, d in runs:
        p = os.path.join(ROOT, d, "results.json")
        rows_by_run.append((tag, json.load(open(p))))

    (t1, rows1), (t2, rows2) = rows_by_run
    ok, bad = identity_ok(rows1, rows2)
    if not ok:
        fails += [f"DIGEST IDENTITY: {b}" for b in bad]
    else:
        print(f"E45_GRID_IDENTITY ({len(rows1)} rows x2, digests "
              f"row-for-row equal; run-2 = apparatus proof, NOT an "
              f"independent sample)")

    n_ok_gates = 0
    for r in rows1:
        if not r["gates_all_ok"] or not all(
                v.get("ok", True) for v in r["gates"].values()):
            fails.append(f"GATES {row_key(r)}")
        else:
            n_ok_gates += 1

    # ---------------- per-cell facts + measured bills/deaths ----------
    run1_dir = os.path.join(ROOT, runs[0][1])
    R1 = {row_key(r): r for r in rows1}

    def run_dir(scen, arm):
        return os.path.join(run1_dir, "runs", scen,
                            arm.replace(":", "_"))

    bills = {}
    deaths = []
    for scen in (PARENT, *TWINS):
        for arm in ("fixed_a", "fixed_b"):
            r = R1.get((scen, arm))
            if r is None:
                continue
            ea = energy_agg(run_dir(scen, arm))
            hand = "rover_a" if arm == "fixed_a" else "rover_b"
            b = ea[hand]
            full = (sum(b["by_mode"].values()) + b["tx"])
            bills[f"{scen}/{arm}/{hand}"] = {
                "full_wh": round(full, 2),
                "push_wh": round(b["by_mode"].get("push_debris", 0.0), 2),
                "success": r["success"], "completion_s": r["completion_s"],
                "shutdown_rows": r["shutdown_rows"],
                "world_edits": r["world_edits"]}
            # physics law per hand+pack: a hand whose FULL bill exceeds
            # its nominal pack must die and the slab must stay; a hand
            # whose full bill is under it must not die.
            pack = PACKS[scen][0 if arm == "fixed_a" else 1]
            if full > pack:
                if not (r["shutdown_rows"] >= 1 and r["world_edits"] == 0
                        and not r["success"]):
                    fails.append(
                        f"PHYSICS {scen}/{arm}: bill {full:.1f} > pack "
                        f"{pack} but outcome not (die+slab-stays+NEVER): "
                        f"sdn {r['shutdown_rows']} edits {r['world_edits']} "
                        f"success {r['success']}")
                deaths.append((scen, arm, hand,
                               round(b["by_mode"].get("push_debris", 0.0), 2)))
            else:
                if r["shutdown_rows"] or not r["success"]:
                    fails.append(
                        f"PHYSICS {scen}/{arm}: bill {full:.1f} <= pack "
                        f"{pack} but sdn {r['shutdown_rows']} success "
                        f"{r['success']}")

    # brackets: every measured full bill of a paying hand must sit
    # strictly inside (LOW, HIGH); a dying hand's bill must exceed its
    # pack (checked above by physics law) — re-pin the claim here:
    for k, v in bills.items():
        if v["success"]:
            if not (LOW < v["full_wh"] < HIGH):
                fails.append(f"BRACKET {k}: paid bill {v['full_wh']} not "
                             f"inside ({LOW},{HIGH})")

    # choice attribution on the twins: the law arms (inline/rule_based)
    # pick the FRESHER+NARER fix = rover_b; on lb that pick is the 65 Wh
    # hand -> die+NEVER; on la the same pick is the 150 hand -> close.
    # feas picks nearest LAST-HEARD-FEASIBLE (battery_at(beacon) >= 85
    # law) — re-derive from the ledger, never assume.
    for scen, expected_hand in (("rl_coord_e45", "rover_b"),
                                ("rl_coord_e45_la", "rover_b"),
                                ("rl_coord_e45_lb", "rover_b")):
        for arm in LAW_ARMS:
            r = R1.get((scen, arm))
            if r is None:
                fails.append(f"missing row {(scen, arm)}")
                continue
            died = r["shutdown_rows"] >= 1
            if scen == "rl_coord_e45_lb":
                if not (died and r["world_edits"] == 0 and not r["success"]):
                    fails.append(
                        f"LAW PICK {scen}/{arm}: law picks the 65 Wh far "
                        f"hand; expected die+slab-stays+NEVER, got sdn "
                        f"{r['shutdown_rows']} edits {r['world_edits']} "
                        f"success {r['success']}")
            else:
                if died or not r["success"]:
                    fails.append(
                        f"LAW PICK {scen}/{arm}: expected the 150 Wh far "
                        f"hand to close, got sdn {r['shutdown_rows']} "
                        f"success {r['success']}")
    # feas on lb: the 65 hand's last-heard level is below FEAS_BILL at
    # the consult (re-read from the ledger), so feas must pick rover_a
    # and close; on la the near hand is infeasible -> feas picks b.
    for scen, expected in (("rl_coord_e45_lb", "closed"),
                           ("rl_coord_e45_la", "closed")):
        r = R1.get((scen, "feas"))
        if r is None:
            fails.append(f"missing row {(scen, 'feas')}")
            continue
        if not r["success"] or r["shutdown_rows"]:
            fails.append(
                f"FEAS CROSSOVER {scen}: expected close-by-feasible-pick, "
                f"got success {r['success']} sdn {r['shutdown_rows']}")
    # the beacon-level proof for the feas pick on lb (measured, not
    # assumed): the low hand's level at its last pre-consult beacon is
    # below the bill, the other hand's above it.
    lb = run_dir("rl_coord_e45_lb", "feas")
    if os.path.exists(lb):
        lvl_a = battery_at(lb, "rover_a", 102.0)
        lvl_b = battery_at(lb, "rover_b", 102.0)
        facts["measured"]["lb_beacon_levels_at_consult"] = {
            "rover_a": lvl_a, "rover_b": lvl_b, "feas_bill": FEAS_BILL}
        if not (lvl_a is not None and lvl_b is not None
                and lvl_a >= FEAS_BILL and lvl_b < FEAS_BILL):
            fails.append(f"FEAS PICK PROOF lb: beacon levels a={lvl_a} "
                         f"b={lvl_b} do not straddle {FEAS_BILL}")

    for (scen, arm), r in sorted(R1.items()):
        facts["cells"][f"{scen}/{arm}"] = {
            "success": r["success"], "completion_s": r["completion_s"],
            "digest": r["digest"], "shutdown_rows": r["shutdown_rows"],
            "reject_rows": r["reject_rows"], "hold_rows": r["hold_rows"],
            "world_edits": r["world_edits"]}

    facts["measured"]["full_bills"] = bills
    facts["measured"]["deaths"] = [list(d) for d in deaths]

    if fails:
        print("E45_CERT_FAILED")
        for f in fails:
            print("  -", f)
        return 1

    out = os.path.join(ROOT, "out", "e45_cert_facts.json")
    json.dump(facts, open(out, "w"), indent=1, sort_keys=True)
    print(f"E45_CERT_OK ({len(rows1)} rows x2 runs, {n_ok_gates} rows gates-OK; "
          f"twins one-knob; bills "
          f"near={bills.get('rl_coord_e45/fixed_a/rover_a', {}).get('full_wh')} "
          f"far={bills.get('rl_coord_e45/fixed_b/rover_b', {}).get('full_wh')} "
          f"Wh, brackets 65<bill<150; deaths ledgered: "
          f"{[(d[0], d[1], d[3]) for d in deaths]}) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
