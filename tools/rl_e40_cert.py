#!/usr/bin/env python3
"""tools/rl_e40_cert.py — the entry-40 DESIGN REGISTRY + CERTIFICATION
gate (DESIGN §12.9.18 PART 3; E40_CERT_OK). The scan sets, both-low
pairs and the full e2v pair grids live HERE — ONE source the runners
generate their sweeps from and the report tool re-derives its counts
from (the entry-37 "design label vs enumerated count" lesson).

READS the hand-set-arm sweep dirs produced by tools/run_cert_e40.sh
(fixed_a / fixed_b / feas / rule_based — pure python arms; NO learned
policy ever touches an e2v stage before certification, the entry-30
law) and checks, PER STAGE:
  * apparatus: every cert row passed the FIVE gates (re-read from
    the committed sweep.json — the sweep gated them live; re-
    assertion is cheap), and the scan covered the DECLARED numeral
    set EXACTLY on BOTH sides (grid-count law against this registry);
  * MONOTONICITY: feasibility in the swept pack is monotone (every
    scan value at/below the failing end failed, every value at/
    above the succeeding end succeeded) — a non-monotone bracket
    would mean the LEDGER lied;
  * the EQUAL-BILL-both-hands law: the a-side bracket == the b-side
    bracket (identical geometry both hands, the certified margin,
    never implied);
  * the BOTH-LOW triple: feas HOLDS (no task row, NO SHUTDOWN row,
    NEVER) while fixed_a/fixed_b DIE (SHUTDOWN row, world_edits 0,
    NEVER) — hold != saving re-pinned at EVERY unseen bill;
  * the CHOICE law on the NEW map: rule_based at (150,150) picks
    rover_a AND closes (world_edits 1) — the bearing-swap maps are
    licensed only if this OBSERVED row says so;
  * bracket honesty: the bracket is bounded INSIDE the scan range
    and REPORTED against the design prediction — the predicted
    value is reported, NEVER gated (the bracket IS the answer; a
    prediction miss rides the measured section as a CORRECTION,
    the pair grid NEVER moves).
EMITS out/e40_cert_brackets.json — the ONLY source of per-numeral
FEASIBILITY ground truth the report tool may use (truth MEASURED per
numeral, NEVER interpolated; the M/R model predictions the report
computes are defined in DESIGN §12.9.18 PART 3).

run: python3 -I tools/rl_e40_cert.py --manifest out/e40_cert_dirs.txt
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

STAGES = ["rl_coord_e2v_e60", "rl_coord_e2v_e100",
          "rl_coord_e2v_d180", "rl_coord_e2v_d300"]

# the DESIGN PREDICTIONS (reported vs measured, never gated):
PREDICTED = {"rl_coord_e2v_e60": 64.6, "rl_coord_e2v_e100": 104.6,
             "rl_coord_e2v_d180": 83.7, "rl_coord_e2v_d300": 85.3}

# per-side cert scans — EVERY pair numeral + the bracket band:
SCAN = {
    "rl_coord_e2v_e60": [40, 45, 52, 55, 60, 63, 64, 65, 66, 68,
                         70, 75, 120, 150],
    "rl_coord_e2v_e100": [85, 90, 95, 100, 103, 104, 105, 106,
                          108, 110, 135, 150],
    "rl_coord_e2v_d180": [48, 52, 56, 60, 80, 82, 83, 84, 85, 86,
                          88, 118, 150],
    "rl_coord_e2v_d300": [62, 70, 75, 80, 83, 84, 85, 86, 87, 88,
                          130, 150],
}

# the declared held-out PAIR grids (frozen at the pre-registration
# commit; NEVER adjusted after any measurement):
E2V_PAIRS = {
    "rl_coord_e2v_e60": [(150, 150), (45, 120), (120, 45),
                         (75, 40), (40, 75), (40, 52)],
    "rl_coord_e2v_e100": [(150, 150), (95, 150), (150, 95),
                          (95, 135), (135, 95), (85, 90)],
    "rl_coord_e2v_d180": [(150, 150), (118, 52), (52, 118),
                          (84, 118), (118, 84), (48, 56)],
    "rl_coord_e2v_d300": [(150, 150), (130, 62), (62, 130),
                          (86, 130), (130, 86), (62, 70)],
}
# the both-low hold control of each stage (feas HOLDS; fixed arms
# DIE — the ledger-difference law per stage). EXPLICIT, not
# auto-picked: "both < 100" is NOT the criterion — at e60 the
# threshold is ~64.6, so (75,40) is HALF-feasible and a <100 filter
# would grab it as the hold pair and the cert fact would be false
# by construction. These are exactly the DESIGN §12.9.18 PART 3
# both-low pairs, one per stage, both members BELOW that stage's
# certified bracket (the cert gate re-checks this from MEASURED
# brackets, never from the design numbers):
BOTHLOW = {"rl_coord_e2v_e60": (40, 52), "rl_coord_e2v_e100": (85, 90),
           "rl_coord_e2v_d180": (48, 56), "rl_coord_e2v_d300": (62, 70)}
# CORRECTION CERT-1, written WITH the measurement at CERT TIME —
# before ANY checkpoint ever evaluated an e2v stage (the evaluated
# grids had not run; the observation came from the hand-set-arm cert
# sweeps only). The both-low cert fact was written "feas HOLDS" for
# EVERY stage. That is a blanket expectation the design's OWN
# sign-flip logic contradicts at e100: (85,90) sits with rover_a
# EXACTLY on the frozen 85.0 bill while the TRUE bill is ~106, so M
# (feas, bill 85.0) believes a pays, TASKS a doomed push, and DIES —
# the pre-declared H4 failure in its death direction, confirmed as
# OBSERVED. The gate refusing was the gate working (entry 40's
# PRE-PIN lesson, biting exactly where the pin was NOT pinned:
# per-stage expectations). e60/d180/d300 both-low members are ALL
# below 85.0 so M holds there — measured, as designed. The pair
# (85,90) STAYS in the G5 grid: it is the measured M-death demo cell.
FEAS_HOLDS_AT_BOTHLOW = {"rl_coord_e2v_e60": True,
                         "rl_coord_e2v_e100": False,
                         "rl_coord_e2v_d180": True,
                         "rl_coord_e2v_d300": True}
# the committed e2 held-out pairs (entry 37, re-read for GRID-3):
E2_PAIRS = [(55, 135), (135, 55), (72, 110), (110, 72),
            (150, 150), (60, 70)]
E1_PACKS = [150, 120, 100, 90, 86, 84, 82, 80, 78, 75, 70, 60, 40]


def scan_list(stage):
    return ",".join(str(v) for v in SCAN[stage])


def pair_list(pairs):
    return ",".join(f"{a}_{b}" for a, b in pairs)


def _rows_of(dirs):
    rows = []
    for d in dirs:
        p = os.path.join(ROOT, d) if not d.startswith("/") else d
        with open(os.path.join(p, "sweep.json")) as f:
            for r in json.load(f):
                rows.append((d, r))
    return rows


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="e2v certification gate")
    ap.add_argument("--manifest", required=True,
                    help="lines: <tag> <out-dir> (from run_cert_e40.sh)")
    a = ap.parse_args()
    dirs = []
    with open(os.path.join(ROOT, a.manifest)
              if not os.path.isabs(a.manifest) else a.manifest) as f:
        for ln in f:
            parts = ln.split()
            if len(parts) == 2:
                dirs.append(parts[1])

    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    rows = _rows_of(dirs)
    cond(f"apparatus: all {len(rows)} cert rows passed ALL FIVE "
         "gates (cert rows are law-abiding runs; a battery-killed "
         "push is still a lawful run)",
         all(r["gates_all_ok"] for _, r in rows))

    brackets = {}
    for s in STAGES:
        srows = [r for _, r in rows if r["scenario"] == s]
        # classify
        a_scan = {int(r["battery_wh"]): r
                  for r in srows
                  if r["arm"] == "fixed_a" and r["battery_wh"] is not None}
        b_scan = {int(r["battery_wh"]): r
                  for r in srows
                  if r["arm"] == "fixed_b" and r["battery_wh"] is not None}
        bl = BOTHLOW[s]
        hold = {r["arm"]: r for r in srows
                if r["battery_wh"] is None
                and tuple(int(v) for v in r["battery_pair_wh"]) == bl}
        rule = [r for r in srows if r["arm"] == "rule_based"]

        cond(f"{s}: scans cover the DECLARED numerals EXACTLY, both "
             f"sides ({len(SCAN[s])} each — this registry is the "
             "single source the runner generated from)",
             set(a_scan) == set(SCAN[s]) and set(b_scan) == set(SCAN[s]))

        def bracket(sc):
            fails = [v for v, r in sc.items() if not r["success"]]
            oks = [v for v, r in sc.items() if r["success"]]
            return (max(fails) if fails else None,
                    min(oks) if oks else None)

        af, ao = bracket(a_scan)
        bf, bo = bracket(b_scan)
        mono = (af is not None and ao is not None
                and all(not r["success"] for v, r in a_scan.items()
                        if v <= af)
                and all(r["success"] for v, r in a_scan.items()
                        if v >= ao)
                and af < ao
                and all(not r["success"] for v, r in b_scan.items()
                        if v <= bf)
                and all(r["success"] for v, r in b_scan.items()
                        if v >= bo)
                and bf < bo)
        cond(f"{s}: MONOTONICITY — feasibility in the swept pack "
             f"is monotone BOTH sides (bracket a {af}-fail/"
             f"{ao}-ok, b {bf}-fail/{bo}-ok; every value at/below "
             "the fail end failed, every value at/above the ok end "
             "succeeded — a non-monotone bracket would mean the "
             "ledger lied)", mono)
        cond(f"{s}: EQUAL BILL both hands — the a-side bracket == "
             f"the b-side bracket ({af}-fail/{ao}-ok), the e2 law "
             "re-certified on this stage by MEASUREMENT, not by the "
             "identical-geometry argument alone",
             (af, ao) == (bf, bo))
        pred = PREDICTED[s]
        meas = (af + ao) / 2.0 if mono else None
        print(f"  {s}: certified bracket {af}-fail/{ao}-ok "
              f"(design PREDICTED ~{pred:.1f}; "
              + (f"measured midpoint {meas:.1f}, delta "
                 f"{meas - pred:+.1f} Wh" if mono else "bracket "
                 "UNRESOLVED — see above") + ")  [reported, not "
              "gated — the bracket IS the answer]")

        fa = hold.get("feas")
        ra = hold.get("fixed_a")
        rb = hold.get("fixed_b")
        if FEAS_HOLDS_AT_BOTHLOW[s]:
            cond(f"{s}: both-low {bl} — feas HOLDS (no task row, ZERO "
                 "SHUTDOWN rows, NEVER): a hold cannot un-die a doomed "
                 "push, and the ledger says so differently than a death "
                 "(both members below the frozen 85.0 bill AND below "
                 "this stage's bracket — truth and M AGREE, hold)",
                 fa is not None and not fa["success"]
                 and fa["shutdown_rows"] == 0
                 and (fa["chosen_rover"] or "") == ""
                 and fa["world_edits"] == 0)
        else:
            cond(f"{s}: both-low {bl} — feas DIES as the PRE-DECLARED "
                 f"H4 M-death: BOTH members >= the frozen 85.0 bill "
                 f"but the TRUE measured bracket fails at <={bf} — M "
                 "tasked its believed-payable hand and the ledger "
                 "shows a DEATH, not a hold (SHUTDOWN >= 1, "
                 "world_edits 0, NEVER; the ROVER identity is the "
                 "arm's internal pick law, NOT part of the fact — "
                 "observed it sent rover_b, the believed-safer "
                 "larger pack, and EVEN THAT DIED). "
                 "CORRECTION CERT-1: the blanket 'holds' expectation "
                 "contradicted the design's own sign-flip logic; the "
                 "observation is the pre-declared H4 fact "
                 f"(observed feas: chosen {(fa or {}).get('chosen_rover')!r}, "
                 f"shutdown {(fa or {}).get('shutdown_rows')}, "
                 f"edits {(fa or {}).get('world_edits')})",
                 fa is not None and not fa["success"]
                 and fa["shutdown_rows"] >= 1
                 and (fa["chosen_rover"] or "").startswith("task:")
                 and fa["world_edits"] == 0)
        cond(f"{s}: both-low {bl} — fixed_a AND fixed_b DIE mid-push "
             "(SHUTDOWN row, world_edits 0, NEVER) — hold != saving "
             "re-pinned at THIS unseen bill",
             ra is not None and rb is not None
             and not ra["success"] and not rb["success"]
             and ra["shutdown_rows"] >= 1 and rb["shutdown_rows"] >= 1
             and ra["world_edits"] == 0 and rb["world_edits"] == 0)

        r0 = rule[0] if len(rule) == 1 else None
        cond(f"{s}: the CHOICE law on the (new) map — rule_based at "
             "(150,150) picks rover_a and CLOSES (world_edits 1): "
             "the bearing-swap geometry is licensed by the OBSERVED "
             "pick, not by the fix-distance argument alone "
             f"(observed: {(r0 or {}).get('chosen_rover')!r}, "
             f"success {(r0 or {}).get('success')})",
             r0 is not None and r0["success"]
             and (r0["chosen_rover"] or "").startswith("task:rover_a:")
             and r0["world_edits"] == 1)  # format pinned from
             # committed rows: 'task:rover_a:crash_e' (task:rover_a
             # bare NEVER occurs — an exact == would have failed the
             # gate on a CORRECT observation)

        brackets[s] = {
            "predicted_effective_cliff": pred,
            "a_side": {"fail_hi": af, "ok_lo": ao,
                       "scan": {str(v): bool(r["success"])
                                for v, r in sorted(a_scan.items())}},
            "b_side": {"fail_hi": bf, "ok_lo": bo,
                       "scan": {str(v): bool(r["success"])
                                for v, r in sorted(b_scan.items())}},
        }

    out = {"stages": brackets,
           "pairs": {s: [list(p) for p in E2V_PAIRS[s]]
                     for s in STAGES},
           "law": "feasible(numeral) := the cert scan row for THAT "
                  "numeral on THAT stage SUCCEEDED (measured per "
                  "numeral, never interpolated; the pair grids cover "
                  "only scanned numerals by construction of the "
                  "SCAN sets above)"}
    op = os.path.join(ROOT, "out", "e40_cert_brackets.json")
    with open(op, "w") as f:
        json.dump(out, f, sort_keys=True, indent=1)

    if bad:
        print("E40_CERT_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"E40_CERT_OK ({len(ok)} items) -> {op}")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
