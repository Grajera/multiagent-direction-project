#!/usr/bin/env python3
"""tools/rl_e37_report.py — the entry-37 MEASUREMENT REPORT
(DESIGN §12.9.15 decision protocol; READ-ONLY: it retrains nothing,
mutates nothing, and prints ONLY what committed rows say — the
expectations are DERIVED FROM THE DATA, the entry-36 auditor lesson).

Inputs (dirs written by tools/rl_budget_sweep.py, each grid run
TWICE per the digest-identity law):
  --gridA DIR DIR   stage rl_coord_e2, battery PAIR grid
  --gridB DIR DIR   stage rl_coord_e1, the committed e1 pack grid
                    (entry 36's UN-CHANGED benchmark replayed with
                    the NEW arms; the OLD families ride entry 36's
                    committed evidence and are READ, not re-run)
  --gridC DIR DIR   stage rl_coord_e2h, the hidden mirror
  --ck  DIR         checkpoints dir (default tools/checkpoints) for
                    the ppo_bc/ppo_bh sidecars + curves

What it answers, per the pre-declared §12.9.15 part 5 measures:
  (apparatus) five gates on every row of all six dirs; zero
    AUTHORITY_OK failures; digest identity per grid across its two
    runs — the pairs' battery numerals ride HELLO bytes, so an
    IDENTICAL digest across PAIRS would be the anomaly (behavior
    identity would mean nobody reads the pair; the report SAYS this,
    the entry-36 lesson, never a silent cross-pair equality);
  (i)   choice_tracks_pack — per family, per seed: on the four
        solvable crossover pairs does the FIRST task name the rover
        whose pack clears the declared 85.0 bill (n = 4 per seed);
  (ii)  swap-flip — per family, per seed: across the two mirrored
        pair groups, does the chosen rover FLIP when the packs are
        exchanged (plus the honest extra count: rows where one side
        HELD — behavior changed, not as a rover flip);
  (iii) GRID-B brackets [lowest SUCCEEDED ok .. highest FAILED
        fail] per new family, n shown, NEVER smoothed;
  (iv)  bc-vs-feas choice agreement (does the LEARNED arm do what
        the hand-read rule does, pair by pair, hold included);
  (v)   training diagnostics per family/seed READ from the
        committed sidecars/curves (episodes, collected successes,
        wall; last-window ep_rew/approx_kl/clip_fraction/
        explained_variance; the draw law RE-VERIFIED: every
        episodes.csv row's battery pair == rl_train.E2_DRAWS[ep %
        12]) — with the honest word that entry 32's divergence
        alarm is LINEAR-class and NOT APPLICABLE to the MLP;
  the CHANNEL's price — comms sends/bytes delta e2 vs e2h at
        matched (arm, pair) cells (HELLO split), measured, never
        asserted (ppo_bh on both stages is the matched pair the
        pairing law pre-declared);
  the NEVER-vs-saving trap and the HOLD-vs-DIE ledger contrast on
        the (60,70) cell (both read NEVER; the ledgers differ);
  the DECISION PROTOCOL verdict IN ORDER: (a) bc tracks while bh
        does not -> LEARNED (n per seed, brackets, comm cost); (b)
        bc also blind -> the SECOND CLEAN NULL, preserved, no
        re-tune; (c) bc vs feas settles learning-vs-the-rule, and
        the four separations ACCESS / USE / OUTCOME / COST print as
        separate measured facts.
Writes e37_report.json into the first --gridA dir; prints
E37_REPORT_OK (n items).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import rl_train  # noqa: E402  (pure python: E2_DRAWS, FEAS_BILL)

BILL = rl_train.FEAS_BILL
CROSSOVER4 = [(55, 135), (135, 55), (72, 110), (110, 72)]
MIRRORS = [((55, 135), (135, 55)), ((72, 110), (110, 72))]


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


def fam_of(arm):
    return arm.split(":")[0]


def seed_of(arm):
    return arm.split(":")[1] if ":" in arm else "-"


def rover_of(chosen):
    if not chosen or not chosen.startswith("task:"):
        return None
    return chosen.split(":")[1]


def feasible(pair):
    a, b = pair
    fa, fb = a > BILL, b > BILL
    if fa and not fb:
        return "rover_a"
    if fb and not fa:
        return "rover_b"
    return None  # both (nearest tie law decides) or neither (hold)


def pair_of(r):
    return tuple(int(x) for x in r["battery_pair_wh"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gridA", nargs=2, required=True)
    ap.add_argument("--gridB", nargs=2, required=True)
    ap.add_argument("--gridC", nargs=2, required=True)
    ap.add_argument("--ck", default=os.path.join(ROOT, "tools",
                                                 "checkpoints"))
    a = ap.parse_args()

    A = [load(os.path.join(d, "sweep.json")) for d in a.gridA]
    B = [load(os.path.join(d, "sweep.json")) for d in a.gridB]
    C = [load(os.path.join(d, "sweep.json")) for d in a.gridC]
    allrows = A[0] + A[1] + B[0] + B[1] + C[0] + C[1]

    ok, bad, notes = [], [], []

    def cond(m, b):
        (ok if b else bad).append(m)

    def note(m):
        notes.append(m)

    # ------------------------------------------------ apparatus laws
    nfail = [r for r in allrows if not r["gates_all_ok"]]
    cond(f"apparatus law: ALL {len(allrows)} rows across the six "
         "grid dirs pass ALL FIVE gates", not nfail)
    auth = [r for r in allrows if not r["gates"]["AUTHORITY_OK"]["ok"]]
    cond(f"AUTHORITY_OK: {len(auth)} failures (expected 0 — any one "
         "is LOUD)", not auth)

    def identity(d1, d2, label):
        m1 = {str(tuple(map(str, r.get("battery_pair_wh") or
                            [r["battery_wh"]])) ) + "|" + r["arm"]:
              r["digest"] for r in d1}
        m2 = {str(tuple(map(str, r.get("battery_pair_wh") or
                            [r["battery_wh"]])) ) + "|" + r["arm"]:
              r["digest"] for r in d2}
        same = m1 == m2
        cond(f"{label}: digest identity across the two runs "
             f"({len(m1)} cells)", same)

    identity(A[0], A[1], "GRID-A")
    identity(B[0], B[1], "GRID-B")
    identity(C[0], C[1], "GRID-C")
    note("digest honesty on a PAIR grid: identical digests ACROSS "
         "pairs would be the anomaly — the pair numerals ride the "
         "HELLO beacons, so cross-pair digest identity would prove "
         "the air never carries the pair, NOT that behavior agrees "
         "(entry 36's lesson: the 408-byte delta rode battery "
         "NUMERALS; behavior comparisons ride CHOICES here, never "
         "digest equality)")

    # ------------------------------------------------ GRID-A measures
    # per (family, seed) -> {pair: row} (run-1 rows; run 2 is
    # digest-identical, choices too)
    byA = {}
    for r in A[0]:
        byA.setdefault((fam_of(r["arm"]), seed_of(r["arm"]),
                       pair_of(r)), r)
    fams = sorted({(fam_of(r["arm"]), seed_of(r["arm"]))
                   for r in A[0]})

    print("== GRID-A (e2): CHOSEN rover per pair (T=task row, "
          "H=hold/none) ==")
    pairs_sorted = sorted({pair_of(r) for r in A[0]})
    print("  " + f"{'family:seed':<16} " + " ".join(
        f"{p[0]}/{p[1]:>3}" for p in pairs_sorted))
    for f, s in fams:
        cells = []
        for p in pairs_sorted:
            r = byA.get((f, s, p))
            cells.append("  -  " if r is None else
                         ("T" if r["chosen_rover"] else "H"))
        print(f"  {f + ':' + s:<16} " + " ".join(f"{c:>6}"
                                                for c in cells))

    tracks = {}
    for (f, s) in fams:
        rows = [byA.get((f, s, p)) for p in CROSSOVER4]
        if any(r is None for r in rows):
            continue
        good = sum(1 for r in rows
                   if rover_of(r["chosen_rover"]) == feasible(
                       pair_of(r)))
        tracks[(f, s)] = (good, len(rows))
    print("== (i) choice_tracks_pack: first task names the hand "
          "whose pack clears the declared 85.0 bill (of 4 "
          "crossover pairs, per training/eval seed) ==")
    for (f, s), (g, n) in sorted(tracks.items()):
        print(f"  {f + ':' + s:<16} {g}/{n}")

    flips = {}
    for (f, s) in fams:
        tot = hold_only = flip = 0
        for p1, p2 in MIRRORS:
            r1, r2 = byA.get((f, s, p1)), byA.get((f, s, p2))
            if r1 is None or r2 is None:
                continue
            tot += 1
            c1, c2 = rover_of(r1["chosen_rover"]), rover_of(
                r2["chosen_rover"])
            if c1 and c2 and c1 != c2:
                flip += 1
            elif bool(c1) != bool(c2):
                hold_only += 1
        if tot:
            flips[(f, s)] = (flip, hold_only, tot)
    print("== (ii) swap-flip: chosen rover FLIPS when the packs are "
          "exchanged (of 2 mirrored groups; +1 col = a side HELD "
          "instead — behavior changed without a rover flip) ==")
    for (f, s), (fl, ho, tot) in sorted(flips.items()):
        print(f"  {f + ':' + s:<16} flip {fl}/{tot}"
              + (f"  (held-side {ho})" if ho else ""))

    feas_arm = {pair_of(r): r for r in A[0]
                if r["arm"] == "feas"}
    agree = {}
    for (f, s) in fams:
        if f not in ("ppo_bc",):
            continue
        tot = same = 0
        for p in pairs_sorted:
            r = byA.get((f, s, p))
            fr = feas_arm.get(p)
            if r is None or fr is None:
                continue
            tot += 1
            if rover_of(r["chosen_rover"]) == rover_of(
                    fr["chosen_rover"]):
                same += 1
        if tot:
            agree[f + ":" + s] = (same, tot)
    print("== (iv) ppo_bc-vs-feas choice agreement (hold == hold "
          "counts as agreement) ==")
    for k, (sme, tot) in sorted(agree.items()):
        print(f"  {k:<16} {sme}/{tot}")

    # ------------------------------------------------ GRID-B brackets
    print("== (iii) GRID-B brackets on the COMMITTED e1 pack grid "
          "(entry 36's UN-CHANGED benchmark, new arms; "
          "[lowest SUCCEEDED .. highest FAILED]) ==")
    brackets = {}
    byB = {}
    for r in B[0]:
        byB.setdefault((fam_of(r["arm"]), r["battery_wh"]),
                       []).append(r)
    caps = sorted({r["battery_wh"] for r in B[0]})
    for f in sorted({fam_of(r["arm"]) for r in B[0]}):
        cells = []
        succ, fail = [], []
        for c in caps:
            rs = byB.get((f, c), [])
            if not rs:
                continue
            ns = sum(1 for x in rs if x["success"])
            mark = ("ok" if ns == len(rs)
                    else "X" if ns == 0 else f"{ns}/{len(rs)}")
            cells.append(f"{c}:{mark}")
            if ns > 0:
                succ.append(c)
            if ns == 0:
                fail.append(c)
        br = ("never fails on the grid" if not fail else
              "never succeeds on the grid" if not succ else
              f"[{min(succ)} ok .. {max(fail)} fail]")
        brackets[f] = br
        print(f"  {f:<10} {' '.join(cells)}  -> {br}")

    # ------------------------------------------------ channel price
    print("== the CHANNEL's price: comms sends/bytes at matched "
          "(arm,pair) cells, e2 minus e2h (HELLO split) ==")
    cost = {}
    for r in A[0]:
        key = (r["arm"], pair_of(r))
        if key not in {(x["arm"], pair_of(x)) for x in C[0]}:
            continue
        h = next(x for x in C[0]
                 if (x["arm"], pair_of(x)) == key)
        d_bytes = r["comms_bytes"] - h["comms_bytes"]
        d_hello = ((r["comms_bytes"] - r["comms_bytes_non_hello"])
                   - (h["comms_bytes"] - h["comms_bytes_non_hello"]))
        d_sends = r["comms_sends"] - h["comms_sends"]
        cost[key[0]] = cost.get(key[0], (0, 0, 0, 0))
        cost[key[0]] = (cost[key[0]][0] + d_bytes,
                        cost[key[0]][1] + d_hello,
                        cost[key[0]][2] + d_sends,
                        cost[key[0]][3] + 1)
    for k in sorted(cost):
        b, hh, s, n = cost[k]
        print(f"  {k:<10} mean delta over {n} cells: bytes "
              f"{b / n:+.1f} (HELLO {hh / n:+.1f}), sends "
              f"{s / n:+.1f}")

    # ------------------------------------------------ training curves
    print("== (v) training diagnostics READ from the committed "
          "sidecars/curves (the entry-32 alarm is LINEAR-class — "
          "NOT APPLICABLE to the MLP, stated) ==")
    draws_ok, draw_bad = True, []
    diag_last = {}
    for algo in ("ppo_bc", "ppo_bh"):
        for s in (0, 1, 2):
            st_p = os.path.join(a.ck, f"{algo}_v1_s{s}.stats.json")
            ep_p = os.path.join(a.ck, f"{algo}_v1_s{s}.episodes.csv")
            dg_p = os.path.join(a.ck,
                                f"{algo}_v1_s{s}.diagnostics.csv")
            if not (os.path.exists(st_p) and os.path.exists(ep_p)):
                draw_bad.append(f"{algo} s{s}: artifacts missing")
                continue
            st = load(st_p)
            rec = st["training"]
            eps = list(csv.DictReader(open(ep_p)))
            for e in eps:
                want = rl_train.E2_DRAWS[int(e["ep"]) %
                                         len(rl_train.E2_DRAWS)]
                got = {"rover_a": float(e["battery_wh_a"]),
                       "rover_b": float(e["battery_wh_b"])}
                if got != {k: float(v) for k, v in want.items()}:
                    draws_ok = False
                    draw_bad.append(f"{algo} s{s} ep {e['ep']}: "
                                    f"episodes.csv {got} != "
                                    f"E2_DRAWS {want}")
            last = eps[-20:] if len(eps) >= 20 else eps
            sw = sum(1 for e in last if e["success"] == "True")
            kl = cv = cf = ""
            if os.path.exists(dg_p):
                dg = [x for x in csv.DictReader(open(dg_p))
                      if x.get("train/approx_kl")]
                if dg:
                    kl = dg[-1]["train/approx_kl"]
                    cv = dg[-1]["train/explained_variance"]
                    cf = dg[-1]["train/clip_fraction"]
            diag_last[algo + ":" + str(s)] = {
                "episodes": rec["episodes_collected"],
                "training_successes": rec["successes_in_training"],
                "wall_s": rec["wall_s"],
                "last_window_success": f"{sw}/{len(last)}",
                "approx_kl_last": kl, "clip_fraction_last": cf,
                "explained_variance_last": cv,
                "cand_extra": st["cand_extra"]}
            print(f"  {algo + ':' + str(s):<12} eps "
                  f"{rec['episodes_collected']} succ "
                  f"{rec['successes_in_training']} wall "
                  f"{rec['wall_s']}s last20 {sw}/{len(last)} "
                  f"approx_kl {kl or '-'} clip_frac {cf or '-'} "
                  f"expl_var {cv or '-'} cand_extra "
                  f"{st['cand_extra']}")
    cond("DRAW LAW RE-VERIFIED from committed episodes.csv: every "
         "ppo_bc/ppo_bh episode's battery pair equals "
         "rl_train.E2_DRAWS[ep % 12]", draws_ok)
    for m in draw_bad[:5]:
        note("  " + m)

    # --------------------------------- NEVER-vs-saving, hold-vs-die
    deadA = [r for r in A[0] if r["shutdown_rows"]]
    cheaper = 0
    for r in deadA:
        okrows = [x for x in A[0] if pair_of(x) == pair_of(r)
                  and x["success"]]
        if okrows and r["energy_wh_total"] < min(
                x["energy_wh_total"] for x in okrows):
            cheaper += 1
    note(f"NEVER-vs-saving trap MEASURED on the crossover grid: "
         f"{len(deadA)} dead rows, {cheaper} of them spent FEWER Wh "
         "than a succeeding row at the SAME pair — figures and "
         "printouts show Wh beside success so low Wh is never "
         "readable as a saving")
    hold70 = [r for r in A[0] if r["arm"] == "feas"
              and pair_of(r) == (60, 70)]
    die70 = [r for r in A[0] if r["arm"] == "rule_based"
             and pair_of(r) == (60, 70)]
    if hold70 and die70:
        cond("HOLD != DIE at (60,70): feas holds with 0 SHUTDOWN "
             "rows / 0 task rows; the rule tasks-then-dies with a "
             "SHUTDOWN row — BOTH read NEVER, the LEDGERS differ "
             "(NEVER is never called a saving)",
             hold70[0]["shutdown_rows"] == 0
             and hold70[0]["chosen_rover"] is None
             and die70[0]["shutdown_rows"] >= 1
             and die70[0]["world_edits"] == 0)

    # ------------------------------------------------ protocol verdict
    bc_track = {s: tracks.get(("ppo_bc", str(s))) for s in (0, 1, 2)}
    bh_track = {s: tracks.get(("ppo_bh", str(s))) for s in (0, 1, 2)}
    bc_all = all(v and v[0] == v[1] for v in bc_track.values())
    bh_all = all(v and v[0] == v[1] for v in bh_track.values())
    if bc_all and not bh_all:
        verdict = ("(a) LEARNED: ppo_bc names the feasible hand on "
                   "EVERY held-out crossover pair at every seed "
                   "while ppo_bh does not")
    elif not bc_all:
        verdict = ("(b) SECOND CLEAN NULL: ppo_bc does not track "
                   "the pack on the held-out pairs either — the "
                   "distribution + lawful channel + same-class "
                   "learner did not produce the fork. PRESERVED; "
                   "no re-tune, no widened grid after results; the "
                   "feas arm stands as the demonstrated comparison "
                   "(the NUMBER works when READ)")
    else:
        verdict = ("(a-degenerate) BOTH bc and bh track — the "
                   "crossover was readable WITHOUT the battery "
                   "channel (a cue or a constant sufficed); this "
                   "would falsify the access story and is reported "
                   "LOUD, not smoothed")
    bcfeas = sum(v[0] for v in agree.values()), sum(
        v[1] for v in agree.values())
    note(f"DECISION PROTOCOL: {verdict}")
    note(f"(c) LEARNING vs THE RULE: ppo_bc agrees with feas on "
         f"{bcfeas[0]}/{bcfeas[1]} cells (pair+seed); brackets: "
         f"bc {brackets.get('ppo_bc')}, feas {brackets.get('feas')}")
    note(f"(d) the four separations: ACCESS = e2 carries the pack "
         f"(bh trained without it cannot read it; guard refuses it "
         f"where a reader is required); USE = choice_tracks_pack "
         f"per family above; OUTCOME = GRID-B brackets above; "
         f"COST = the beacon byte delta above — each a SEPARATE "
         "measured fact, never one blended claim")

    out = {"tracks": {f"{f}:{s}": v for (f, s), v in tracks.items()},
           "swap_flips": {f"{f}:{s}": v for (f, s), v in
                          flips.items()},
           "bc_feas_agreement": agree,
           "gridB_brackets": brackets,
           "channel_cost_mean": {k: v for k, v in cost.items()},
           "training": diag_last,
           "verdict": verdict}
    rp = os.path.join(ROOT, a.gridA[0], "e37_report.json")
    with open(rp, "w") as f:
        json.dump(out, f, sort_keys=True, indent=1, default=str)
    for m in notes:
        print(m)
    if bad:
        print("E37_REPORT_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"E37_REPORT_OK ({len(ok)} items) -> {rp}")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
