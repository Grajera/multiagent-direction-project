#!/usr/bin/env python3
"""entry-40 REPORT (DESIGN §12.9.18 PART 4 + PART 5 — the bands and
methods are PRE-DECLARED; this tool APPLIES them, it does not invent
them). READ-ONLY: it never runs the sim, never touches a checkpoint's
bytes, never re-reads a scenario — it joins COMMITTED rows (grid dirs
from the manifest, cert brackets JSON, checkpoint sidecars, training
logs) and DERIVES every count from the rows themselves (the
entry-36/37 auditor law: expectations come FROM the data, never
hand-counted — my own pre-registration prose got a count wrong, so
this tool counts by enumeration).

HONESTY LAWS BAKED IN:
  * RUN-1 feeds the stats; RUN-2 is the digest-identity proof and
    NEVER a replicate. A matched digest pair proves the apparatus,
    not the science.
  * The REPLICATION UNIT is the TRAINING SEED. Repeated deterministic
    evaluations of ONE checkpoint are correlated by construction and
    NEVER pooled as independent samples anywhere in this file.
  * Only TWO significance claims exist (H1, H2 per the pre-
    declaration); every other number is descriptive. n=10 seeds is
    ten points, not a distribution — the ceiling prints with it.
  * Negative and REGRESSION outcomes print in the same ink as
    positive ones; the gate fails ONLY on an APPARATUS violation
    (digest mismatch, hyper drift, draw-law break, missing row) and
    NEVER on a null result.
  * Exact methods where n is small (it is): Clopper-Pearson by beta
    inversion, two-sided sign test by binomial sum, Wilcoxon
    signed-rank by FULL 2^n sign-pattern enumeration (conditional on
    the observed |delta| pattern; mid-ranks under ties), Hodges-
    Lehmann Walsh averages. No bootstrap; the ONE normal-approximation
    interval (t, df=9) PRINTS its assumption.

Usage:
  python3 -I tools/rl_e40_report.py            # full report
  python3 -I tools/rl_e40_report.py --self-check   # stats machinery only
Output: out/e40_report.json + printed roll-up + E40_REPORT_OK gate.
Python >= 3.11; stdlib only (imports rl_e40_cert + rl_train constants
— ONE source for pairs/draws/bill; bare python runs it: no torch)."""
from __future__ import annotations
import itertools, json, math, os, statistics, sys
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl_e40_cert as CERT                                   # noqa: E402
from rl_train import (E2_DRAWS, E37_HELDOUT_PAIRS,           # noqa: E402
                      FEAS_BILL, TRAIN_STAGES)

CKPT = os.path.join(ROOT, "tools", "checkpoints")
ALGOS = ("ppo", "ppo_bc")
SEEDS = list(range(10))
NEW_SEEDS = list(range(3, 10))
E2 = "rl_coord_e2"
E2V = CERT.STAGES                       # the four generalization stages
E2V_TRAPS = {                           # the cells the DESIGN labels
    "rl_coord_e2v_e60": [(75, 40), (40, 75)],
    "rl_coord_e2v_e100": [(95, 150), (150, 95), (95, 135), (135, 95),
                          (85, 90)],
    "rl_coord_e2v_d180": [(84, 118), (118, 84)],
    "rl_coord_e2v_d300": [(86, 130), (130, 86)],
}
CROSSOVER_E2 = [(55, 135), (135, 55), (72, 110), (110, 72)]
E1 = "rl_coord_e1"
E2_OK_LO = 86          # COMMITTED cert (out/e37_certify_20261128.log +
                       # entry 36's tests): e2 85-fail/86-ok. Source is
                       # committed evidence; e2/e1 were NOT re-scanned
                       # this entry (entry-36/37 grids ride verbatim).
E1_OK_LO = 86          # committed entry-36 cert (85-fail... 86-ok on
                       # the e1 map too; out/ rl_budget_sweep_*181319*)
GRID_KINDS = {         # manifest-tag stem -> (kind, n_rows_per_run)
    "e40_g1": "exp", "e40_g2": "exp",
    "e40_g3": "sweep", "e40_g4": "sweep",
    "e40_g5_e2v_e60": "sweep", "e40_g5_e2v_e100": "sweep",
    "e40_g5_e2v_d180": "sweep", "e40_g5_e2v_d300": "sweep",
}
# expected rows are DERIVED from the registry (arms x cells), never
# typed as literals an editor could stale:
N_G12_ARMS, N_X_ARMS, N_G4_ARMS = 15, 29, 26
N_E2V_CELLS, N_E2_CELLS, N_E1_VALS = 6, 6, 13


# ---------------------------------------------------------------- stats
def clopper_pearson(k, n, alpha=0.05):
    """Exact binomial interval via binomial-tail inversion (the beta
    inverse BY the integer-parameter identity — no special functions)."""
    def tail_ge(x, j):                    # P(X >= j), X ~ Bin(n, x)
        return sum(comb(n, i) * x ** i * (1 - x) ** (n - i)
                   for i in range(j, n + 1))
    def solve(j, target):                 # x with P(X >= j) = target
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if tail_ge(mid, j) > target:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2
    # p_lo: P(X >= k) = alpha/2 (upper tail at the lower bound);
    # p_hi: P(X >= k+1) = 1 - alpha/2  <=>  P(X <= k) = alpha/2 at
    # the UPPER bound — one line, caught by the self-check identity:
    # solving alpha/2 here had made the interval too tight on the
    # right side (the classic one-sided-tail inversion trap).
    lo = 0.0 if k == 0 else solve(k, alpha / 2)
    hi = 1.0 if k == n else solve(k + 1, 1 - alpha / 2)
    return round(lo, 4), round(hi, 4)


def sign_test_two_sided(k, n):
    """k of n deltas strictly on one side; exact two-sided p under H0
    (continuous -> ties at zero never occur; zero deltas would be
    dropped and reported, NOT silently kept)."""
    tail = sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def wilcoxon_exact(deltas):
    """EXACT two-sided signed-rank p by full 2^n enumeration —
    conditional on the observed |delta| pattern (mid-ranks under
    ties); zeros dropped and REPORTED (never silently pooled)."""
    nz = [d for d in deltas if d != 0]
    n = len(nz)
    abs_ = sorted(map(abs, nz))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs_[j + 1] == abs_[i]:
            j += 1
        for t in range(i, j + 1):
            ranks[t] = (i + j) / 2 + 1
        i = j + 1
    t_obs = sum(r for d, r in zip(nz, ranks) if d > 0)
    e = sum(ranks) / 2
    hit = tot = 0
    for signs in itertools.product((0, 1), repeat=n):
        t = sum(r for r, s in zip(ranks, signs) if s)
        tot += 1
        if abs(t - e) >= abs(t_obs - e) - 1e-9:
            hit += 1
    return hit / tot, t_obs, len(deltas) - len(nz)   # zeros DROPPED,
    # reported POSITIVE (a sign slip the self-check caught: n-len(deltas)
    # returned -1 for one zero — the count feeds the honesty line, so
    # its SIGN is part of the fact)


def hodges_lehmann(xs):
    w = sorted((a + b) / 2 for a, b in itertools
               .combinations_with_replacement(xs, 2))
    return statistics.median(w)


def t_interval(xs, crit=2.2621571628772326):
    """mean +- crit*se; ASSUMPTION PRINTED AT USE (n=10 training
    seeds, deltas plausibly symmetric — a t-interval on ten paired
    deterministic mission-time deltas is a SUMMARY device, not a
    claim; the exact tests carry the inference). crit = t(0.975, df=9)."""
    m = statistics.mean(xs)
    if len(xs) < 2:
        return m, m, m
    return m, m - crit * statistics.stdev(xs) / math.sqrt(len(xs)), \
        m + crit * statistics.stdev(xs) / math.sqrt(len(xs))


# ---------------------------------------------------------------- load
def load_manifest(path="out/e40_grid_dirs.txt"):
    grids = {}
    for line in open(os.path.join(ROOT, path)):
        tag, d = line.split()
        stem, run = tag.rsplit("_run", 1)
        grids.setdefault(stem, {})[int(run)] = d
    return grids


def rows_of(dir_rel, kind):
    p = os.path.join(ROOT, dir_rel,
                     "results.json" if kind == "exp" else "sweep.json")
    return json.load(open(p))


def row_key(kind, r):
    if kind == "exp":
        return (r["scenario"], r["arm"])
    pair = r.get("battery_pair_wh")
    knob = r.get("battery_wh")
    return (r["scenario"], r["arm"],
            tuple(pair) if pair is not None else knob)


def parse_act(row):
    c = row.get("chosen_rover")
    if not c:
        return "hold"
    if c.startswith("task:rover_a"):
        return "a"
    if c.startswith("task:rover_b"):
        return "b"
    return "??" + c


# ------------------------------------------------- truth / models
def feas_for(stage, brackets):
    """feasible(numeral) — MEASURED per numeral, NEVER interpolated:
    e2v stages read the cert scan dicts (a-side; the a==b equality was
    CERT-GATED, asserted again here); e2/e1 use the COMMITTED cert
    brackets (cited constants — those stages were certified in
    entries 36/37 and their grids ride verbatim)."""
    if stage == E2:
        return lambda v: float(v) >= E2_OK_LO
    if stage == E1:
        return lambda v: float(v) >= E1_OK_LO
    # KEY SPELLING FROM THE CERT WRITER: per-stage entries live under
    # brackets["stages"][stage] (the file's root is law/pairs/stages)
    a = brackets["stages"][stage]["a_side"]["scan"]
    b = brackets["stages"][stage]["b_side"]["scan"]
    assert a == b, f"{stage}: a/b scans differ — the equal-bill cert "\
                   "law just broke; the report refuses to guess which "\
                   "side to trust"
    return lambda v: bool(a.get(str(int(v))))


def truth_accept(stage, pair, brackets):
    fa, fb = feas_for(stage, brackets)(pair[0]), \
        feas_for(stage, brackets)(pair[1])
    if fa and fb:
        return {"a", "b"}
    if fa:
        return {"a"}
    if fb:
        return {"b"}
    return {"hold"}


def m_act(a, b):
    """M = the frozen-bill heuristic AS OBSERVED at cert: bill 85.0;
    among bill-feasible hands prefer the LARGER (observed at e100
    (85,90): M sent rover_b, 90 Wh, the believed-safer hand); ties ->
    rover_a (survey order, observed at e2/e1). The pick law is the
    ARM's, pinned from committed observations — and the H4 fact does
    not depend on it."""
    ca, cb = a >= FEAS_BILL, b >= FEAS_BILL
    if ca and cb:
        return "a" if a >= b else "b"
    if ca:
        return "a"
    if cb:
        return "b"
    return "hold"


def r_act(a, b):
    """R = the RELATIONAL rule the paper's R-hypothesis states: act on
    the LARGER pack, tie -> rover_a. NOTE (reported, never hidden):
    pure R can never REFUSE — at both-low truth-HOLD cells it tasks
    and dies (the e100 (85,90) cell is a trap for R exactly as for a
    naive memorizer); the survivable relational policy is
    'larger-pack among TRULY-feasible, else hold', which needs the
    per-stage bill R never sees. The REFUSE gap is entry 37's named
    gap, re-measured here at n=10."""
    return "a" if a >= b else "b"


# ------------------------------------------------------------ tables
def family_rows(rows, scenario):
    """(family, seed) -> row for trained arms; arm -> row otherwise,
    FOR ONE SCENARIO. The scenario filter is NOT decoration: an
    unfiltered version collapses one arm's FIVE scenario rows to the
    last one written (entry-40 near-miss: H1's stage-b numbers rode
    the h2 row and only looked right because rule=80s/ppo=60s
    happen to be identical at b AND h2 for these arms; the SAME code
    on stage c — rule 140s — would have paired silently FALSE deltas.
    A coincidence that prints correct is still a bug.)"""
    out = {}
    for r in rows:
        if r["scenario"] != scenario:
            continue
        arm = r["arm"]
        out[(arm, None)] = r
        if ":" in arm:
            fam, s = arm.split(":")
            out[(fam, int(s))] = r
    return out


def cell_rows(rows, stage):
    """pair tuple -> arm row dict, for one stage (sweep kind)."""
    out = {}
    for r in rows:
        if r["scenario"] != stage:
            continue
        p = tuple(int(v) for v in r["battery_pair_wh"])
        out.setdefault(p, {})[r["arm"]] = r
    return out


# ------------------------------------------------------------------ H1
def h1_block(g1_rows, rep, out):
    fam = family_rows(g1_rows, "rl_coord_b")  # stage b PAIRING ONLY
    rule = fam.get(("rule_based", None))
    deltas, per = [], {}
    for s in SEEDS:
        r = fam.get((f"ppo:{s}", None))
        if r is None or rule is None:
            continue
        if r["completion_s"] is None or rule["completion_s"] is None:
            # DEAD row: no completion time exists; the seed drops
            # OUT of the pairing and the n==10 pre-declared rule
            # then simply does not hold — printed, not hidden
            per[f"ppo:{s}"] = {"completion_s": None, "delta_vs_rule":
                               None, "success": bool(r["success"]),
                               "note": "DEAD row — excluded from the "
                                       "paired deltas (named)"}
            continue
        d = float(r["completion_s"]) - float(rule["completion_s"])
        deltas.append(d)
        per[f"ppo:{s}"] = {"completion_s": float(r["completion_s"]),
                           "delta_vs_rule": d, "success": bool(r["success"])}
    n = len(deltas)
    k_neg = sum(1 for d in deltas if d < 0)
    p_sign = sign_test_two_sided(max(k_neg, n - k_neg), n)
    p_wil, t_obs, n_zero = wilcoxon_exact(deltas)
    mean, lo, hi = t_interval(deltas)
    hl = hodges_lehmann(deltas)
    ci = clopper_pearson(k_neg, n) if n else (None, None)
    h1 = (k_neg >= 7 and statistics.median(deltas) < 0
          and p_wil <= 0.05 and n == 10)
    rep["H1"] = {
        "n_seeds": n, "deltas_ppo_minus_rule_stage_b": deltas,
        "per_seed": per, "mean": round(mean, 2),
        "median": statistics.median(deltas),
        "range": [min(deltas), max(deltas)], "hodges_lehmann": hl,
        "t_interval": [round(lo, 1), round(hi, 1)],
        "t_assumption": "normal-ish paired deltas at n=10: a SUMMARY "
                        "device; the exact tests carry the inference",
        "n_deltas_negative": k_neg,
        "frac_negative_ci95": ci,
        "sign_test_p": round(p_sign, 5),
        "wilcoxon_p_exact": round(p_wil, 5), "wilcoxon_T_plus": t_obs,
        "zeros_dropped": n_zero,
        "rule_applied": "p_wilcoxon<=0.05 AND median<0 AND >=7/10 "
                        "AND n==10 (pre-declared, PART 1)",
        "VERDICT": "ESTABLISHED (at n=10)" if h1 else
                   "NOT established (the rule applied as declared)"}
    out.append("\nH1 stage b (GRID-1): ppo:0..9 vs rule_based — 10 "
               "PAIRED seeds (one deterministic eval per seed; the "
               "seed IS the unit):")
    for s in SEEDS:
        v = per.get(f"ppo:{s}")
        if v:
            out.append(f"   seed {s}: ppo {v['completion_s']:6.1f}s  "
                       f"delta {v['delta_vs_rule']:+6.1f}s  "
                       f"success {v['success']}")
    out.append(f"   rule_based stage b: {rule['completion_s'] if rule else None} s")
    out.append(f"   n={n} deltas<0={k_neg}/10 CI{ci}  sign p={p_sign:.5f}  "
               f"wilcoxon(exact,2^10) p={p_wil:.5f} T+={t_obs}  "
               f"HL={hl:+.1f}  mean {mean:+.2f} t-CI [{lo:.1f},{hi:.1f}]  "
               f"median {statistics.median(deltas):+.1f}  "
               f"range [{min(deltas):+.1f},{max(deltas):+.1f}]")
    out.append(f"   H1 {rep['H1']['VERDICT']}")


def g2_block(g2_rows, rep, out):
    table = {}
    out.append("\nGRID-2 transfer (descriptive; no hypothesis "
               "pre-declared for new seeds):")
    for st in ("rl_coord_g1", "rl_coord_g2", "rl_coord_g3",
               "rl_coord_g4", "rl_coord_g5"):
        fam = family_rows(g2_rows, st)  # per-scenario: no collapse
        # DEAD ROWS (crash/carry-fail) have completion_s == None in
        # the ledger — they PRINT as X/FAIL, never float(None)
        # (entry-35's carried negative: rule_based DIES on g2; the
        # report tool that crashes on the truth reports nothing).
        def comp(r):
            return None if r is None or r["completion_s"] is None \
                else float(r["completion_s"])
        row = {}
        for s in SEEDS:
            r = fam.get((f"ppo:{s}", None))
            row[s] = (comp(r), bool(r["success"])) \
                if r and r["scenario"] == st else None
        rs = next((x for x in g2_rows
                   if x["scenario"] == st and x["arm"] == "rule_based"),
                  None)
        ws = next((x for x in g2_rows
                   if x["scenario"] == st and x["arm"] == "weights"),
                  None)
        table[st] = {
            "rule_based": comp(rs), "weights": comp(ws),
            "ppo": {s: v for s, v in row.items()}}
        comps = " ".join(("--" if v is None else
                          "X" if v[0] is None else f"{v[0]:.0f}")
                         for v in (row.get(s) for s in SEEDS))
        succ = "".join("Y" if (v and v[1]) else
                       ("n" if v else "-") for v in (row.get(s) for s in SEEDS))
        out.append(f"   {st:<12} rule {table[st]['rule_based'] or 'FAIL'} "
                   f"wt {table[st]['weights'] or 'FAIL'} | ppo s0..s9 "
                   "(s0 committed, X=dead): " + comps + " succ " + succ)
    rep["G2_descriptive"] = table


# ------------------------------------------------------------- H2 (e2)
def h2_block(g3_rows, rep, out):
    cells = cell_rows(g3_rows, E2)
    all_pairs = [tuple(int(x) for x in p) for p in CERT.E2_PAIRS]

    def act_at(arm, p):
        r = cells.get(p, {}).get(arm)
        return None if r is None else parse_act(r)

    corr = {}
    for s in SEEDS:
        arm = f"ppo_bc:{s}"
        c = 0
        for p in CROSSOVER_E2:
            a = act_at(arm, p)
            if a in truth_accept(E2, p, {}):
                c += 1
        corr[s] = c
    k = sum(1 for s in SEEDS if corr[s] == 4)
    ci = clopper_pearson(k, 10)
    band = ("LEARNED-at-n=10" if k >= 9 else
            "BOUNDED (7-8 of 10)" if k >= 7 else
            "REGRESSION (<=6 of 10) — carried WITH the measurement")
    corr_ppo = {s: sum(1 for p in CROSSOVER_E2
                       if act_at(f"ppo:{s}", p) in truth_accept(E2, p, {}))
                for s in SEEDS}
    corr_bh = {s: sum(1 for p in CROSSOVER_E2
                      if act_at(f"ppo_bh:{s}", p) in truth_accept(E2, p, {}))
               for s in range(3)}

    def agree(a1, a2):
        n = a = 0
        for p in all_pairs:
            x, y = act_at(a1, p), act_at(a2, p)
            if x is None or y is None:
                continue
            n += 1
            a += (x == y)
        return f"{a}/{n}"
    ag_bc = [agree("feas", f"ppo_bc:{s}") for s in SEEDS]
    ag_ppo = [agree("feas", f"ppo:{s}") for s in SEEDS]

    def agree6(x, y):
        return sum(act_at(x, p) == act_at(y, p) for p in all_pairs)
    n_ppo02 = sum(agree6(f"ppo:{s}", "feas") for s in range(3))
    refuse = sum(1 for s in SEEDS if act_at(f"ppo_bc:{s}", (60, 70)) == "hold")
    rep["H2"] = {
        "crossover_correct_per_bc_seed": corr, "seeds_4of4": k,
        "ci95": ci, "VERDICT": band,
        "rule_applied": ">=9 LEARNED-at-n=10; 7-8 BOUNDED; <=6 "
                        "REGRESSION (pre-declared, PART 1)",
        "ppo_per_seed_crossover": corr_ppo, "bh_per_seed": corr_bh,
        "feas_agreement_bc": ag_bc, "feas_agreement_ppo": ag_ppo,
        "entry37_ppo_feas_18_replicated": n_ppo02,
        "refuse_gap_hold_at_60_70": f"{refuse}/10 bc seeds hold"}
    out.append("\nH2 GRID-3 e2 six committed pairs (H2 = the FOUR "
               "crossovers only):")
    for s in SEEDS:
        acts = " ".join(f"{p[0]}_{p[1]}:{act_at(f'ppo_bc:{s}', p)}"
                        for p in all_pairs)
        out.append(f"   ppo_bc:{s}  correct {corr[s]}/4   {acts}")
    out.append(f"   feas(M-arm)     " + " ".join(
        f"{p[0]}_{p[1]}:{act_at('feas', p)}" for p in all_pairs))
    out.append(f"   seeds 4/4: {k}/10 CI{ci} -> H2 {band}")
    out.append(f"   ppo per-seed crossover: " +
               ",".join(f"s{s}:{corr_ppo[s]}" for s in SEEDS) +
               "   bh: " + ",".join(f"s{s}:{corr_bh[s]}" for s in range(3)))
    out.append(f"   feas-vs-bc agreement/6cells per seed: " +
               ",".join(ag_bc))
    out.append(f"   feas-vs-ppo agreement/6cells per seed: " +
               ",".join(ag_ppo) +
               f"   (entry-37's 13/18 ppo_s0..s2 re-measured: "
               f"{n_ppo02}/18)")
    out.append(f"   REFUSE gap re-measured at n=10: bc seeds HOLDing "
               f"the truth-HOLD (60,70): {refuse}/10 — the named gap "
               "carried, NOT quietly fixed")


# -------------------------------------------------------- H3 (e2v)
def cells_table(rows1, stage, brackets, out):
    cells = cell_rows(rows1, stage)
    traps = {tuple(int(x) for x in p) for p in E2V_TRAPS[stage]}
    pair_seq = [tuple(int(x) for x in p) for p in CERT.E2V_PAIRS[stage]]
    out.append(f"\nGRID-5 {stage} (declared TRAPS "
               + ",".join(f"{a}_{b}" for a, b in
                          sorted(traps)) + "; * = act outside "
               "truth-accept; clean = all TRAP cells act-OK and no "
               "death):")
    percell = {}
    for p in pair_seq:
        acc = truth_accept(stage, p, brackets)
        mm, rr = m_act(*p), r_act(*p)
        percell[p] = {"truth_accept": sorted(acc), "m": mm, "r": rr,
                      "trap": p in traps}
        out.append(f"   cell {p[0]}_{p[1]}  truth {'/'.join(sorted(acc))}"
                   f"   M:{mm}  R:{rr}"
                   f"{'  <TRAP>' if p in traps else ''}")
    fam_seq = (["feas", "rule_based", "fixed_a", "fixed_b",
                "random:0", "ppo_init:0"]
               + [f"ppo:{s}" for s in SEEDS]
               + [f"ppo_bc:{s}" for s in SEEDS]
               + [f"ppo_bh:{s}" for s in range(3)])
    acts = {}
    for arm in fam_seq:
        acts[arm] = {}
        clean = True
        line = f"   {arm:<12}"
        for p in pair_seq:
            r = cells.get(p, {}).get(arm)
            if r is None:
                acts[arm][f"{p[0]}_{p[1]}"] = None
                line += "  --   "
                continue
            a = parse_act(r)
            okc = a in truth_accept(stage, p, brackets)
            dead = a != "hold" and not r["success"]
            acts[arm][f"{p[0]}_{p[1]}"] = {"act": a, "ok": okc,
                                           "success": bool(r["success"])}
            line += f" {a + ('*' if not okc else ''):<6}"
            if p in traps and (not okc or dead):
                clean = False
        line += "   CLEAN" if clean else "   TRAP-FAIL"
        out.append(line)
    return percell, acts


def h3_block(g5, brackets, rep, out):
    per = {}
    for stage in E2V:
        if not g5.get(stage):
            continue
        percell, acts = cells_table(g5[stage], stage, brackets, out)
        clean_seeds, fail_counts = {}, {}
        for s in SEEDS:
            arm = f"ppo_bc:{s}"
            nf = 0
            for p in E2V_TRAPS[stage]:
                v = acts[arm][f"{int(p[0])}_{int(p[1])}"]
                if v is None or (not v["ok"]) or \
                        (v["act"] != "hold" and not v["success"]):
                    nf += 1
            clean_seeds[s] = nf == 0
            fail_counts[s] = nf
        k = sum(clean_seeds.values())
        nfail = sum(1 for nf in fail_counts.values() if nf >= 1)
        verdict = ("RELATIONAL (>=8/10 trap-clean)" if k >= 8 else
                   "MEMORIZED (>=5/10 fail a trap)" if nfail >= 5 else
                   "INCONCLUSIVE at n=10 (between the declared bands)")
        per[stage] = {"cells": {f"{a}_{b}": v for (a, b), v in
                                percell.items()},
                      "trap_clean_seeds": k, "ci95": clopper_pearson(k, 10),
                      "seeds_with_a_trap_fail": nfail,
                      "clean_by_seed": {s: clean_seeds[s] for s in SEEDS},
                      "trap_fails_by_seed": fail_counts,
                      "VERDICT": verdict}
        out.append(f"   -> {stage}: trap-clean {k}/10 "
                   f"CI{per[stage]['ci95']}  seeds failing a trap "
                   f"{nfail}/10  VERDICT: {verdict}")
    fams = {}
    for label, stages in (("e-family (PRIMARY: energy factor)",
                           ["rl_coord_e2v_e60", "rl_coord_e2v_e100"]),
                          ("d-family (geometry factor)",
                           ["rl_coord_e2v_d180", "rl_coord_e2v_d300"])):
        have = [st for st in stages if st in per]
        if len(have) < len(stages):
            fams[label] = "grid missing — skipped (apparatus gate fails)"
            continue
        k = sum(1 for s in SEEDS
                if all(per[st]["clean_by_seed"][s] for st in have))
        nfail = sum(1 for s in SEEDS
                    if any(per[st]["trap_fails_by_seed"][s] >= 1
                           for st in have))
        verdict = ("RELATIONAL" if k >= 8 else
                   "MEMORIZED" if nfail >= 5 else "INCONCLUSIVE")
        fams[label] = {"trap_clean_seeds": k, "ci95": clopper_pearson(k, 10),
                       "seeds_with_a_trap_fail": nfail, "VERDICT": verdict}
        out.append(f"   FAMILY {label}: clean across ALL traps of both "
                   f"stages: {k}/10 CI{clopper_pearson(k, 10)} -> "
                   f"{verdict}  (rule: >=8 RELATIONAL / >=5-fail "
                   "MEMORIZED, pre-declared)")
    rep["H3"] = {"per_stage": per, "families": fams,
                 "note": "trap cells are the DESIGN-labeled ones "
                         "(E2V_TRAPS), NOT computed post-hoc; "
                         "truth-accept from the MEASURED cert brackets"}


# ------------------------------------------------------------- H4
def h4_block(g3_rows, g5, brackets, rep, out):
    per = {}
    for stage in E2V:
        if not g5.get(stage):
            continue
        cells = cell_rows(g5[stage], stage)
        n_bad = n_death = n_holdlost = 0
        detail = []
        for p in [tuple(int(x) for x in q) for q in CERT.E2V_PAIRS[stage]]:
            r = cells.get(p, {}).get("feas")
            if r is None:
                continue
            a = parse_act(r)
            acc = truth_accept(stage, p, brackets)
            if a in acc and (a == "hold" or r["success"]):
                continue
            n_bad += 1
            if a != "hold" and r["shutdown_rows"] >= 1:
                n_death += 1
                detail.append(f"{p[0]}_{p[1]}: M tasked and DIED")
            elif a == "hold":
                n_holdlost += 1
                detail.append(f"{p[0]}_{p[1]}: M held while work "
                              "was payable")
            else:
                detail.append(f"{p[0]}_{p[1]}: M tasked the wrong "
                              "hand")
        per[stage] = {"feas_wrong_cells": n_bad, "M_deaths": n_death,
                      "M_holds_when_truth_tasks": n_holdlost,
                      "detail": detail}
    cells = cell_rows(g3_rows, E2)
    ok = 0
    for p in [tuple(int(x) for x in q) for q in CERT.E2_PAIRS]:
        r = cells.get(p, {}).get("feas")
        a = parse_act(r)
        if a in truth_accept(E2, p, brackets) and (a == "hold"
                                                   or r["success"]):
            ok += 1
    rep["H4"] = {"e2_parity": f"{ok}/6 cells correct (committed "
                              "bill 85.0, UNTOUCHED)",
                "per_stage": per,
                "VERDICT": ("the frozen-bill heuristic PAYS on e2 and "
                            "FAILS on e2v in the pre-declared DIRECTION "
                            "(e60: holds at payable values; e100: tasks "
                            "and DIES) — measured fact, NO p-value, "
                            "the bill was NOT re-fit (H4 freeze)")
                            if any(v["feas_wrong_cells"] for v in
                                   per.values()) else
                            "feas matched truth at EVERY e2v cell — "
                            "the frozen bill survived (report exactly "
                            "that; it would be news)"}
    out.append("\nH4 feas arm (bill 85.0 FROZEN — H4 law: its failure "
               "is the measurement, never a bug to tune):")
    out.append(f"   e2: {rep['H4']['e2_parity']}")
    for st, v in per.items():
        out.append(f"   {st}: wrong {v['feas_wrong_cells']}/6 cells "
                   f"(deaths {v['M_deaths']}, holds-when-payable "
                   f"{v['M_holds_when_truth_tasks']})")
        for dl in v["detail"]:
            out.append(f"      {dl}")
    out.append(f"   VERDICT: {rep['H4']['VERDICT']}")


# ---------------------------------------------------------- e1 cliff
def e1_choice_block(g4_rows, rep):
    per = {"ppo": {s: {"tracks": 0, "n": 0, "deaths": 0} for s in SEEDS},
           "ppo_bc": {s: {"tracks": 0, "n": 0, "deaths": 0}
                      for s in SEEDS}}
    survival = {}
    for r in g4_rows:
        arm = r["arm"]
        survival[arm] = survival.get(arm, [0, 0])
        survival[arm][0] += bool(r["success"])
        survival[arm][1] += 1
        if ":" not in arm:
            continue
        fam, s = arm.split(":")
        if fam not in per or int(s) not in per[fam]:
            continue
        v = float(r["battery_wh"])
        a = parse_act(r)
        want = "a" if v >= E1_OK_LO else "b"
        d = per[fam][int(s)]
        d["n"] += 1
        d["tracks"] += (a == want)
        d["deaths"] += (a != "hold" and not r["success"])
    rep["e1_choice"] = {
        "law": "e1 = entry-36's committed cliff grid VERBATIM; the "
               "choice law (task rover_a iff its pack is truly "
               f"feasible >= {E1_OK_LO}, else the 150 Wh hand) is "
               "MEASURED against the COMMITTED cert bracket — the "
               "bracket itself is NOT re-gated this entry",
        "per_seed": per,
        "survival_note": "success fraction per arm (out of 13 packs) "
                         "— survival alone does NOT discriminate "
                         "(entry 37's warned trap, re-shown):",
        "survival": {a: f"{c}/{n}" for a, (c, n) in survival.items()}}


def cross_era_identity(g4_rows, rep):
    p = os.path.join(ROOT, "out/e37_grid_dirs.txt")
    if not os.path.exists(p):
        rep["cross_era"] = "out/e37_grid_dirs.txt MISSING — skipped " \
                           "(named, not silent)"
        return None, 0, 0
    b1 = next(l.split()[1] for l in open(p)
              if l.split()[0] == "B1")
    old = {(r["arm"], r["battery_wh"]): r["digest"]
           for r in rows_of(b1, "sweep")
           if r["scenario"] == E1 and r["arm"] in ("feas", "fixed_a",
                                                   "fixed_b")}
    ident = mism = 0
    for r in g4_rows:
        if r["arm"] not in ("feas", "fixed_a", "fixed_b"):
            continue
        k = (r["arm"], r["battery_wh"])
        if k not in old:
            continue
        if old[k] == r["digest"]:
            ident += 1
        else:
            mism += 1
    rep["cross_era"] = (f"entry-36/37 e1 hand-arm rows re-run at "
                        f"{ident + mism}: {ident} digest-IDENTICAL "
                        f"across eras, {mism} drifted — nothing "
                        "pinned moved")
    return mism == 0, ident, mism


# ------------------------------------------------- sidecars (hyper law)
# THE HYPER LAW IS TWO LAWS, because there are TWO SIDECAR GENERATIONS.
# The committed seeds 0-2 were written by the OLDER rl_ppo.py; the 14
# new ones by the CURRENT tool, which has since GROWN bookkeeping
# fields (cand_extra / battery_draws / heldout_note) and reworded the
# selection/origin NOTES ("stages" -> "stages/pairs" when entry 37
# added held-out PAIRS). Committed checkpoints are NEVER rewritten
# (repo law), so cross-era FULL field-set identity is FALSE BY
# CONSTRUCTION — my first version asserted it and the gate correctly
# REFUSED (the over-pin family, sixth rhyme: the fact is "the frozen
# CONFIG never moved", not "every byte of every note matches across
# two years of tool history"). The honest law, in THREE parts:
#   (a) every FROZEN config field present in BOTH sidecars is
#       value-IDENTICAL (hyper/reward/stages/versions/norm/draws —
#       the pre-registration's actual "never moved" claim);
#   (b) WITHIN one generation, field-sets and all non-varying values
#       are FULLY identical — intra-era drift stays FATAL (teeth kept);
#   (c) cross-era schema GROWTH is NAMED (fields only the new tool
#       writes), a field VANISHING from a new sidecar is FATAL, and
#       note fields must still record the same frozen LAW (wording
#       may have grown; the law may not).
EQ_TOP = ("hyper", "cand_slots", "clip_obs", "epsilon", "cand_extra")
FROZEN_TR = ("hyper", "reward_terms", "train_stages", "torch_threads",
             "cand_extra", "cand_slots", "clip_obs", "epsilon",
             "normalization", "kind", "gymnasium", "sb3", "torch",
             "heldout_stages", "action_law", "terminal_law",
             "battery_draws")
NOTE_TR = ("selection_rule", "heldout_note")  # law-NOTES, not config
# The NOTE laws name the CLAIM a note must carry, never its phrasing
# (the over-pin family caught MINE this time: my first heldout_note
# lambda quoted the ppo note's wording — "never trained on, never
# consulted" — and FAILED the bc note, which states the same law as
# "declared BEFORE training and NEVER drawn in a training episode".
# Same fact, different family-words. draw_law separately PROVES
# no-usage empirically from the episode CSVs; this is just the belt.)
NOTE_LAW = {"selection_rule": lambda s: s.startswith(
                "NONE — the final model ships"),
            "heldout_note": lambda s: "held-out" in s.lower() and (
                "never trained on" in s.lower()
                or "never drawn" in s.lower())}
VARY_TR = {"seed", "wall_s", "simulated_s", "episodes_collected",
           "successes_in_training", "decisions_total", "mean", "var",
           "boundary_shift", "reward_single_source", "hold_loop_law",
           "changed_vs_entries_31_32"}


def _j(x):
    return json.dumps(x, sort_keys=True)


def sidecars(rep):
    ok = True
    sc = {}
    for algo in ALGOS:
        for s in SEEDS:
            p = os.path.join(CKPT, f"{algo}_v1_s{s}.stats.json")
            if not os.path.exists(p):
                rep.setdefault("missing_checkpoints", []).append(
                    f"{algo}_v1_s{s}")
                ok = False
                continue
            sc[(algo, s)] = json.load(open(p))
        if (algo, 0) not in sc:
            continue
        base = sc[(algo, 0)]
        law = rep.setdefault("hyper_law", {})
        for s in SEEDS:
            if s == 0 or (algo, s) not in sc:
                continue
            d = sc[(algo, s)]
            t_a, t_b = d.get("training", {}), base.get("training", {})
            ent = law.setdefault(f"{algo}_s{s}_vs_s0", {})
            # (a) frozen config fields present in BOTH eras
            cfg = ["training." + k for k in FROZEN_TR
                   if k in t_a and k in t_b and _j(t_a[k]) != _j(t_b[k])]
            cfg += [k for k in EQ_TOP
                    if k in d and k in base and _j(d[k]) != _j(base[k])]
            # (c) cross-era schema drift: growth is NAMED, vanishing is
            #     FATAL (a frozen record disappearing IS a violation)
            gtr = set(t_a) ^ set(t_b)
            gtop = set(d) ^ set(base)
            grew = sorted((gtr - VARY_TR) & set(t_a))
            vantr = sorted(gtr & set(t_b))
            gtop_new = sorted(gtop & set(d))
            gtop_old = sorted(gtop & set(base))
            # notes: same frozen LAW in both wordings
            notes_bad = [k for k in NOTE_TR
                         if k in t_a and k in t_b
                         and not (NOTE_LAW[k](str(t_a[k]))
                                  and NOTE_LAW[k](str(t_b[k])))]
            note_wording = [k for k in NOTE_TR
                            if k in t_a and k in t_b and t_a[k] != t_b[k]]
            ent.update(
                config_mismatch=cfg, schema_grew=grew + gtop_new,
                schema_vanished=vantr + gtop_old, note_law_bad=notes_bad,
                note_wording_grew_across_era=note_wording,
                seed_field=t_a.get("seed"), wall_s=t_a.get("wall_s"),
                decisions_total=t_a.get("decisions_total"),
                episodes_collected=t_a.get("episodes_collected"),
                successes_in_training=t_a.get("successes_in_training"))
            if cfg or vantr or gtop_old or notes_bad:
                ok = False
            if int(t_a.get("seed", -1)) != s:
                ok = False
                ent.setdefault("config_mismatch", []).append(
                    "seed field != filename seed")
        # (b) INTRA-era teeth: one generation must be FULLY identical
        #     outside VARY_TR — intra-era drift is fatal
        for gen, seeds in (("committed_0_2", [s for s in SEEDS if s <= 2]),
                           ("new_3_9", NEW_SEEDS)):
            have = [s for s in seeds if (algo, s) in sc]
            if len(have) < 2:
                continue
            a0 = sc[(algo, have[0])]
            bad = []
            for s in have[1:]:
                d = sc[(algo, s)]
                ta, tb = d.get("training", {}), a0.get("training", {})
                if set(ta) ^ set(tb):
                    bad.append(f"s{s}: training keyset "
                               f"{sorted(set(ta) ^ set(tb))}")
                bad += [f"s{s}: training.{k}" for k in set(ta) & set(tb)
                        if k not in VARY_TR and _j(ta[k]) != _j(tb[k])]
                if set(d) ^ set(a0):
                    bad.append(f"s{s}: top keyset {sorted(set(d) ^ set(a0))}")
                bad += [f"s{s}: {k}" for k in EQ_TOP
                        if k in d and k in a0 and _j(d[k]) != _j(a0[k])]
            rep.setdefault("intra_era_identity", {})[f"{algo}:{gen}"] = \
                {"seeds": have, "violations": bad}
            if bad:
                ok = False
        if base is not None:
            dt = [sc[(algo, s)]["training"]["decisions_total"]
                  for s in SEEDS if (algo, s) in sc]
            rep.setdefault("decisions_total", {})[algo] = {
                "values": dt, "all_equal": len(set(dt)) == 1}
            if len(set(dt)) != 1:
                ok = False
    stages_seen = {st for (algo, s), d in sc.items()
                   for st in d.get("training", {}).get("train_stages", [])}
    e2v_leak = sorted(st for st in E2V if st in stages_seen)
    if e2v_leak:
        ok = False
    rep["never_trained_on_e2v"] = (not e2v_leak,
                                   f"train_stages across ALL 20 "
                                   f"checkpoints touch: "
                                   f"{sorted(stages_seen)}")
    return ok, rep


# ------------------------------------------------------- draw law
def draw_law(rep):
    import csv
    per = {}
    mism = total = bad_held = ppo_stage_bad = 0
    drawn = set()
    held = {(float(a), float(b)) for a, b in E37_HELDOUT_PAIRS}
    for algo in ALGOS:
        n_ep = 0
        for s in SEEDS:
            p = os.path.join(CKPT, f"{algo}_v1_s{s}.episodes.csv")
            if not os.path.exists(p):
                continue
            with open(p) as fh:
                for row in csv.DictReader(fh):
                    n_ep += 1
                    if algo == "ppo":
                        if row["stage"] not in TRAIN_STAGES:
                            ppo_stage_bad += 1
                        continue
                    ep = int(row["ep"])
                    want = E2_DRAWS[ep % len(E2_DRAWS)]
                    got = (float(row["battery_wh_a"]),
                           float(row["battery_wh_b"]))
                    total += 1
                    drawn.add(got)
                    if got != (float(want["rover_a"]),
                               float(want["rover_b"])):
                        mism += 1
                    if got in held:
                        bad_held += 1
        per[algo] = n_ep
    rep["draw_law"] = {
        "episodes": per, "bc_pairs_checked": total,
        "mismatches": mism,
        "law": "battery pair == E2_DRAWS[ep % 12] — a COUNTER, not "
               "RNG (the zero-RNG law; entry-37 pin re-verified over "
               "the NEW seeds' episodes too)",
        "heldout_pairs_drawn_ever": bad_held,
        "distinct_drawn_pairs": len(drawn),
        "ppo_stage_violations": ppo_stage_bad}
    return mism == 0 and bad_held == 0 and ppo_stage_bad == 0


# ------------------------------------------------------- resources
def resources(rep):
    # THE TRUTH THIS GATE MUST MODEL: exactly ONE exit-0 line per new
    # seed (a SECOND exit-0 for one seed = double-trained = fatal),
    # and any non-zero line must be an ABORTED ATTEMPT of a seed that
    # has its one completed line (entry-40 incident: a buggy queue
    # re-join re-queued completed jobs; the retries were SIGTERM'd at
    # 216 s — their lines stay IN the log, never deleted, but they
    # are incident records, not training results; a non-zero line for
    # a seed WITHOUT a completed line is a REAL failure).
    p = os.path.join(ROOT, "out/e40_train_summary.log")
    per = {a: {"exit0": 0, "failed": 0, "wall_s": 0, "seeds_done": []}
           for a in ALGOS}
    incident, dup = [], []
    lines = []
    if os.path.exists(p):
        lines = [l for l in open(p) if l.strip()]
    for l in lines:
        parts = l.split()
        if len(parts) >= 7 and parts[0] in ALGOS and parts[1] == "seed":
            algo, seed, rc = parts[0], int(parts[2]), int(parts[4])
            wall = int(parts[6].rstrip("s"))
            if rc == 0:
                if seed in per[algo]["seeds_done"]:
                    dup.append(f"{algo} seed {seed} exit-0 TWICE")
                per[algo]["seeds_done"].append(seed)
                per[algo]["exit0"] += 1
                per[algo]["wall_s"] += wall
            else:
                incident.append(l.strip())
                per[algo]["failed"] += 1
    orphan = [l for l in incident
              if int(l.split()[2]) not in per[l.split()[0]]["seeds_done"]]
    tot = sum(v["wall_s"] for v in per.values())
    rep["training_cost"] = {
        "per_summary_lines": len(lines), "per_family": per,
        "total_wall_s": tot,
        "incident_lines": incident,
        "incident_note": "aborted attempts of ALREADY-COMPLETED seeds "
                         "(SIGTERM at 216 s, entry-40 queue-join bug — "
                         "recorded here, never deleted; checkpoints "
                         "untouched: the trainer writes artifacts only "
                         "at run END, mtimes verify)",
        "orphan_incident_lines": orphan, "double_exit0": dup,
        "note": "wall is CONTENDED time (2 workers + this session + "
                "Strata); determinism is contention-INVARIANT (the "
                "PPO_TRAIN 20-item pin) so cost, not results, moves "
                "with concurrency. Machine samples: "
                "out/e40_machine_sample.log; Strata never stopped, "
                "probed before/during/after: out/e40_strata_probe.log"}
    return (all(v["exit0"] == 7 and sorted(v["seeds_done"]) == NEW_SEEDS
                for v in per.values())
            and not dup and not orphan)


# ------------------------------------------------------------ main
def main():
    rep = {"laws": [
        "RUN-1 feeds the stats; RUN-2 proves digest identity ONLY",
        "training seeds are the replication unit; deterministic "
        "re-evals of one checkpoint are NEVER pooled as independent",
        "only H1 + H2 carry significance claims (pre-declared); "
        "everything else is descriptive; n=10 is not a distribution",
        "trap cells are the DESIGN-labeled cells (E2V_TRAPS), truth "
        "from the MEASURED cert brackets — computed before the "
        "grids ran, never post-hoc",
        "the gate fails ONLY on apparatus violations; null and "
        "REGRESSION results print in the same ink"]}
    out = []
    brackets = json.load(open(os.path.join(
        ROOT, "out/e40_cert_brackets.json")))
    grids = load_manifest()

    rows1, dig_items, dig_ok, gates_ok = {}, [], True, True
    for stem, kind in GRID_KINDS.items():
        if 1 not in grids.get(stem, {}) or 2 not in grids.get(stem, {}):
            out.append(f"{stem}: run dirs MISSING — blocks below skip "
                       "it; the apparatus gate FAILS (never silent)")
            dig_ok = False
            continue
        r1 = rows_of(grids[stem][1], kind)
        r2 = rows_of(grids[stem][2], kind)
        rows1[stem] = r1
        k1 = {row_key(kind, r): r["digest"] for r in r1}
        k2 = {row_key(kind, r): r["digest"] for r in r2}
        same = sum(1 for k, d in k1.items() if k2.get(k) == d)
        ok = same == len(r1) == len(r2) == len(k1)
        dig_items.append((stem, len(r1), same, ok))
        dig_ok &= ok
        bad = sum(1 for r in r1 + r2 if not r["gates_all_ok"])
        gates_ok &= bad == 0
    rep["digest_identity"] = [
        {"grid": s, "rows": n, "matched": m, "ok": ok}
        for s, n, m, ok in dig_items]
    out.append("\ndigest identity (run1 vs run2, row-for-row):")
    for s, n, m, ok in dig_items:
        out.append(f"   {s:<16} {m}/{n} {'IDENTICAL' if ok else '***MISMATCH***'}")

    g5 = {st: rows1.get("e40_g5_" + st.replace("rl_coord_", ""), [])
          for st in E2V}
    if rows1.get("e40_g1"):
        h1_block(rows1["e40_g1"], rep, out)
    if rows1.get("e40_g2"):
        g2_block(rows1["e40_g2"], rep, out)
    if rows1.get("e40_g3"):
        h2_block(rows1["e40_g3"], rep, out)
    if any(g5.values()):
        h3_block(g5, brackets, rep, out)
    if rows1.get("e40_g3"):
        h4_block(rows1["e40_g3"], g5, brackets, rep, out)
    if rows1.get("e40_g4"):
        e1_choice_block(rows1["e40_g4"], rep)

    side_ok, rep = sidecars(rep)
    draw_ok = draw_law(rep)
    train_ok = resources(rep)
    cross_ok, ident, mism = (cross_era_identity(
        rows1.get("e40_g4", []), rep)
        if rows1.get("e40_g4") else (None, 0, 0))

    exp_rows = {"e40_g1": N_G12_ARMS * 5, "e40_g2": N_G12_ARMS * 5,
                "e40_g3": N_X_ARMS * N_E2_CELLS,
                "e40_g4": N_G4_ARMS * N_E1_VALS}
    for st in E2V:
        exp_rows["e40_g5_" + st.replace("rl_coord_", "")] = \
            N_X_ARMS * N_E2V_CELLS
    counts_ok = all(len(rows1.get(st, [])) == n
                    for st, n in exp_rows.items()) and \
        all(st in rows1 for st in exp_rows)
    rep["row_counts"] = {st: {"run1": len(rows1.get(st, [])),
                              "declared": n,
                              "match": len(rows1.get(st, [])) == n}
                         for st, n in exp_rows.items()}

    missing = [f"{stem} run{k}" for stem in GRID_KINDS
               for k in (1, 2) if k not in grids.get(stem, {})]
    items = [
        ("manifest complete: 16 grid dirs present", not missing,
         str(missing)),
        ("row counts DERIVED from the registry match EVERY grid "
         "(entry-37 law)", counts_ok, ""),
        ("FIVE GATES all-ok on every row of every grid (both runs)",
         gates_ok, ""),
        ("digest identity per grid (run1==run2 row-for-row)", dig_ok,
         ""),
        ("20 checkpoints present; 14 NEW; the FROZEN config (hyper/"
         "reward/stages/channel/norm/draws/versions) IDENTICAL across "
         "eras where the field EXISTS; FULL identity WITHIN each "
         "sidecar generation; cross-era tool-schema GROWTH named, "
         "never hidden, nothing vanished; seed field matches filename",
         side_ok,
         str({"grew": {k: v.get("schema_grew") for k, v in
                       rep.get("hyper_law", {}).items()
                       if v.get("schema_grew")},
              "note_wording": {k: v.get("note_wording_grew_across_era")
                               for k, v in rep.get("hyper_law", {}).items()
                               if v.get("note_wording_grew_across_era")},
              "intra_era": {k: v["violations"] for k, v in
                            rep.get("intra_era_identity", {}).items()}})),
        ("decisions_total IDENTICAL within each family (matched "
         "budget law)", all(v["all_equal"] for v in
                            rep.get("decisions_total", {}).values()),
         str(rep.get("decisions_total", {}))),
        ("NO checkpoint's train_stages touches ANY e2v stage (the "
         "'never trained on the eval scenarios' law, PROVEN "
         "structurally)", rep["never_trained_on_e2v"][0],
         rep["never_trained_on_e2v"][1]),
        ("draw law over ALL bc episodes (0..9): pair == E2_DRAWS"
         "[ep%12], zero mismatches; heldout pairs NEVER drawn; ppo "
         "episodes stay on a/b/c", draw_ok, str(rep["draw_law"])),
        ("training summary: exactly ONE exit-0 line per new seed "
         "(no seed trained twice); non-zero lines are only aborted "
         "attempts of COMPLETED seeds (incident, named; orphans fail "
         "the gate)", train_ok,
         f'lines={rep["training_cost"]["per_summary_lines"]} '
         f'incidents={len(rep["training_cost"]["incident_lines"])} '
         f'{rep["training_cost"]["per_family"]}'),
        ("cross-era identity: e1 hand-arm rows byte-digest-identical "
         "to entry-36/37's committed rows", cross_ok is not False,
         rep.get("cross_era", "")),
    ]
    print("\n".join(out))
    print("\nE40_REPORT gate:")
    fails = 0
    for name, cond, extra in items:
        print(("  ok   " if cond else "  FAIL ") + name +
              (("  — " + extra) if (extra and not cond) else ""))
        fails += (not cond)
    rep["honesty_ceilings"] = [
        "thirteen stage families + the e2v four: STILL not a "
        "distribution — the ceiling prints with every verdict",
        "paired deterministic evals: intervals are OVER seeds; the "
        "e2v trap verdicts are 10-point binomials with CIs printed",
        "H1/H2 p-values are EXACT and FEW (two, pre-declared); no "
        "third claim borrows them",
        "figures and the EYEBALL PASS remain OWED until tools/"
        "rl_e40_figures.py + rl_e40_figcheck.py run and a human "
        "signs — this tool measures VALUES, never pixels"]
    json.dump(rep, open(os.path.join(ROOT, "out/e40_report.json"),
                        "w"), indent=1, sort_keys=True, default=str)
    print(f"-> out/e40_report.json  (hypothesis verdicts live in the "
          "same file; negatives included with the same weight)")
    if fails:
        print(f"E40_REPORT_GATE_FAILED ({fails} apparatus item(s))")
        return 1
    print(f"E40_REPORT_OK ({len(items)} gate items + verdicts)")
    return 0


# --------------------------------------------------------- self-check
def selfcheck():
    print("E40_REPORT self-check (the stats machinery BEFORE any "
          "grid result exists — exactness proven against hand-"
          "verifiable identities, NOT against remembered tables):")
    items = []

    def it(name, cond, extra=""):
        print(("  ok   " if cond else "  FAIL ") + name +
              (("  — " + extra) if extra else ""))
        items.append(bool(cond))

    p = sign_test_two_sided(10, 10)
    it("sign test k=10,n=10 p=2/1024", abs(p - 2 / 1024) < 1e-12, f"{p}")
    p = sign_test_two_sided(7, 10)
    it("sign test k=7,n=10 p=0.34375 (= 2*176/1024)",
       abs(p - 0.34375) < 1e-9, f"{p}")
    pw, t, z = wilcoxon_exact([1, 2, 3, 4])
    it("wilcoxon [1,2,3,4]: T+=10, p=2/16=0.125",
       t == 10 and abs(pw - 0.125) < 1e-9, f"p={pw} T={t}")
    pw, t, _ = wilcoxon_exact([-15, -15, -10, -20])
    it("wilcoxon mid-rank ties [-15,-15,-10,-20]: p=0.125",
       abs(pw - 0.125) < 1e-9, f"p={pw}")
    pw, t, z = wilcoxon_exact([-2.0, 0.0, 3.0])
    it("wilcoxon drops the zero and REPORTS it (n=2, no crash)",
       z == 1 and pw > 0, f"p={pw} zeros={z}")
    for (k, n) in ((9, 10), (7, 10), (3, 10), (5, 10), (1, 10)):
        lo, hi = clopper_pearson(k, n)
        def tail_ge(x, j, n=n):
            return sum(comb(n, i) * x ** i * (1 - x) ** (n - i)
                       for i in range(j, n + 1))
        e1 = abs(tail_ge(lo, k) - 0.025)
        e2 = abs(tail_ge(hi, k + 1) - 0.975)
        # TOL 1e-3, NOT 1e-4, and the reason is printed: the bounds
        # RETURN rounded to 4 dp, and the binomial tail's slope at the
        # bound (up to ~10) amplifies half-a-rounding-unit to ~5e-4.
        # The unrounded solve satisfies the identity to ~1e-13; the
        # check verifies the ROUNDED OUTPUT still honors it.
        it(f"CP({k},{n}) = ({lo},{hi}) satisfies the DEFINING tail "
           "identities at 1e-3 (round-to-4dp output tolerance)",
           e1 < 1e-3 and e2 < 1e-3, f"resid {e1:.2e},{e2:.2e}")
    lo, hi = clopper_pearson(10, 10)
    it("CP(10,10) lo=0.025^(1/10)=0.6923, hi=1",
       hi == 1.0 and abs(lo - 0.025 ** 0.1) < 2e-4, f"({lo},{hi})")
    lo, hi = clopper_pearson(0, 10)
    it("CP(0,10) lo=0, hi=1-0.025^(1/10)=0.3077",
       lo == 0.0 and abs(hi - (1 - 0.025 ** 0.1)) < 2e-4, f"({lo},{hi})")
    hl = hodges_lehmann([-20.0, -20.0, -20.0])
    it("hodges_lehmann constant == that constant", hl == -20.0)
    m, lo, hi = t_interval([-20.0] * 10, crit=2.2621571628772326)
    it("t-interval degenerate sd=0 band is the point (stdev 0 -> "
       "stdev branch)", m == -20.0 and lo == m and hi == m)
    it("truth_accept: only-feasible hand is the ONLY accepted act",
       truth_accept(E2, (55, 135), {}) == {"b"} and
       truth_accept(E2, (60, 70), {}) == {"hold"} and
       truth_accept(E2, (150, 150), {}) == {"a", "b"})
    it("m_act pick law pinned from the CERT observation (larger hand "
       "when both clear the frozen bill)", m_act(85, 90) == "b" and
       m_act(150, 150) == "a" and m_act(60, 70) == "hold")
    it("r_act is PURE relational (can never refuse)",
       r_act(85, 90) == "b" and r_act(130, 86) == "a")
    it("TRAP registry = DESIGN labels frozen (cell COUNTS per "
       "stage IN DESIGN ORDER e60,e100,d180,d300 — the check's own "
       "sorted() order was the first bug here, auditor's-own-bug "
       "family no.5)",
       [len(E2V_TRAPS[k]) for k in CERT.STAGES] ==
       [2, 5, 2, 2] and all(
           tuple(int(x) for x in p) in [tuple(int(y) for y in q)
                                        for q in CERT.E2V_PAIRS[k]]
           for k, vs in E2V_TRAPS.items() for p in vs))
    n = sum(not c for c in items)
    if n:
        print(f"E40_REPORT_SELFCHECK_FAILED ({n})")
        return 1
    print(f"E40_REPORT_SELFCHECK_OK ({len(items)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(selfcheck())
    sys.exit(main())
