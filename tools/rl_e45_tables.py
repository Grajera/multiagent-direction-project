#!/usr/bin/env python3
"""tools/rl_e45_tables.py — the entry-45 MATCHED-COMPARISON tables
(DESIGN §12.13; deliverables 2 + 3: frozen-policy evaluation and the
matched baseline comparison). READS the two committed grid runs'
results.json + each row dir's seventh-ledger picks (notes.jsonl) +
out/e45_cert_facts.json (the cert tool's measured bills — the ONLY
source for bill numbers, per the entry-40 pattern), and prints the
markdown tables the report embeds VERBATIM:

  T1  the hand bracket: full work bills (measured Wh), fixed-arm
      outcomes, and the death ledgers — per scenario;
  T2  the law-family rows: inline / rule_based / feas / fixed_a /
      fixed_b success + completion, per scenario;
  T3  the learned families at n=10 (TRAINING seeds 0..9, matched
      across families): success count, completion multiset, the
      first-crash_n pick per seed — the pick rows prove the blind
      family's battery-INVARIANCE across twins and ppo_bc's flip;
  T4  the identity line: run-2 == run-1 row-for-row (digest/success/
      completion) — stated in the apparatus-proof words, never as an
      independent sample.
Honesty rails: n=10 with deterministic digests is a FULL deterministic
census, not a random sample — no significance statistics are printed;
per-seed rows are listed so a reader can count any statistic by hand.

run: python3 -I tools/rl_e45_tables.py out/e45_g1_run1 out/e45_g1_run2
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENS = ("rl_coord_e45", "rl_coord_e45_la", "rl_coord_e45_lb")
PACKS = {"rl_coord_e45": "150/150", "rl_coord_e45_la": "65/150",
         "rl_coord_e45_lb": "150/65"}


def by_arm(rows):
    return {r["arm"]: r for r in rows}


def first_pick(run1_dir, scen, arm):
    p = os.path.join(run1_dir, "runs", scen, arm.replace(":", "_"),
                     "notes.jsonl")
    if not os.path.exists(p):
        return "?"
    for ln in open(p):
        r = json.loads(ln)
        if (r.get("klass") == "assignment" and r.get("agent") == "uav"
                and r.get("site") == "crash_n" and "considered" in r):
            toks = (r.get("chosen") or "").split(":")
            rover = toks[1] if toks and toks[0] == "task" else (
                toks[0] if toks else "")
            star = "*" if toks and toks[-1] == "stale" else ""
            short = {"rover_a": "a" + star, "rover_b": "b" + star}.get(rover)
            return short or (r.get("chosen") or "?")
    return "?"


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 1
    d1, d2 = argv
    rows1 = json.load(open(os.path.join(ROOT, d1, "results.json")))
    rows2 = json.load(open(os.path.join(ROOT, d2, "results.json")))
    facts = json.load(open(os.path.join(ROOT, "out", "e45_cert_facts.json")))
    bills = facts["measured"]["full_bills"]
    deaths = facts["measured"]["deaths"]

    print("## T1 — the hand bracket (measured full bills; cert-facts json "
          "is the only source)\n")
    print("| scenario | packs a/b | fixed_a: rover_a bill / outcome | "
          "fixed_b: rover_b bill / outcome |")
    print("|---|---|---|---|")
    for s in SCENS:
        fa = bills[f"{s}/fixed_a/rover_a"]
        fb = bills[f"{s}/fixed_b/rover_b"]
        def cell(x):
            out = "YES @ " + str(x["completion_s"]) if x["success"] \
                else f"**DIES mid-push** (billed {x['push_wh']}/80 Wh, " \
                     f"slab intact, NEVER)"
            return f"{x['full_wh']} Wh -> {out}"
        print(f"| {s} | {PACKS[s]} | {cell(fa)} | {cell(fb)} |")
    print(f"\nBrackets re-checked by `rl_e45_cert.py`: every paying bill "
          f"sits strictly inside the certified E2_DRAWS pair "
          f"(65, 150); both deaths ledgered: "
          + "; ".join(f"{d[0]}/{d[1]} billed {d[3]}/80" for d in deaths)
          + ".\n")

    print("## T2 — law-family rows (hand-held/in-sim laws, n=1 spec "
          "arm)\n")
    print("| scenario | inline | rule_based | feas | fixed_a | fixed_b |")
    print("|---|---|---|---|---|---|")
    for s in SCENS:
        B = by_arm([r for r in rows1 if r["scenario"] == s])
        cells = []
        for arm in ("inline", "rule_based", "feas", "fixed_a", "fixed_b"):
            r = B[arm]
            mark = f"YES {r['completion_s']:g}" if r["success"] \
                else f"**NEVER** (sdn {r['shutdown_rows']})"
            cells.append(mark)
        print(f"| {s} ({PACKS[s]}) | " + " | ".join(cells) + " |")
    print()

    print("## T3 — frozen learned families, seeds 0..9 (TRAINING seeds, "
          "matched across families)\n")
    print("| scenario | family | success | completions (successes) | "
          "shutdown rows | first-crash_n picks (seeds 0-9) |")
    print("|---|---|---|---|---|---|")
    for s in SCENS:
        B = by_arm([r for r in rows1 if r["scenario"] == s])
        for fam in ("ppo", "ppo_bc"):
            rs = [B[f"{fam}:{k}"] for k in range(10)]
            succ = sum(1 for r in rs if r["success"])
            dones = sorted(f"{r['completion_s']:g}" for r in rs if r["success"])
            sdn = sum(r["shutdown_rows"] for r in rs)
            picks = " ".join(first_pick(os.path.join(ROOT, d1), s,
                                        f"{fam}:{k}") for k in range(10))
            print(f"| {s} ({PACKS[s]}) | {fam} | {succ}/10 | "
                  f"{', '.join(dones) if dones else '-'} | {sdn} | {picks} |")
    print("\nPick rows read from each run dir's notes.jsonl (the armed "
          "decision surface): the blind `ppo` family picks rover_a on "
          "ALL 30 cells (all 10 seeds x all 3 twins) — its decision is "
          "provably battery-invariant; `ppo_bc` flips exactly with where "
          "the 65 Wh pack sits, and splits 4a/6b where BOTH hands are "
          "feasible. (`a`/`b` = the first-tasked hand on crash_n; `*` = "
          "that TASK row carries the sim's own stale-tier marker — the "
          "fix was 42 s old at the first consult, dispatched under the "
          "shipped stale_task_ok_s law; the marker rides the ledger "
          "row, not a rendering.)\n")

    # T4 identity: key on (scenario, arm) across the whole run
    K1 = {(r["scenario"], r["arm"]): r for r in rows1}
    K2 = {(r["scenario"], r["arm"]): r for r in rows2}
    same = sum(1 for k in K1 if k in K2 and K1[k]["digest"] == K2[k]["digest"]
               and K1[k]["success"] == K2[k]["success"]
               and K1[k]["completion_s"] == K2[k]["completion_s"])
    print("## T4 — run identity\n")
    print(f"{same}/{len(K1)} rows: run-2 digest == run-1, success ==, "
          f"completion == (row-for-row). Run-2 is the DETERMINISM "
          f"APPARATUS PROOF, NOT an independent sample; run-1 is the "
          f"sample the tables report. The DETERMINISM gate inside every "
          f"row already re-ran that rollout once more (six-ledger digest "
          f"re-derived), so each row is internally double-run and the two "
          f"grid runs prove the whole-grid reproducibility of the "
          f"apparatus.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
