#!/usr/bin/env python3
"""tools/e44_figures.py — the entry-44 class figures (entry 44, the
FINAL class deliverables; DESIGN §12.12). Like every viz tool here
this is a VIEW, never a second measurement: every point comes from a
COMMITTED artifact —

  * tools/checkpoints/{ppo,ppo_ra}_v1_s{0,1,2}.diagnostics.csv  (the
    SB3 logger snapshots, entry-34/35 committed sidecars);
  * out/e40_report.json (the entry-40 certified verdicts, committed
    on disk; H2/H3/H4 blocks re-derived by rl_e40_report.py from
    certified rows);
  * out/e44_g1_run{1,2}/ out/e44_g2_run{1,2}/ (the entry-44 gap-fill
    grids, run TWICE per the digest-identity law).

PALETTE/STYLE: imported from viz/ppo_charts.py UNCHANGED — the
validator-approved trio #2a78d6/#eb6834/#1baf7a on #fcfcfb (worst
CVD deltaE 9.2, worst normal 24.0, validate_palette.js --pairs all,
recorded in that file), ink/muted/grid tokens, family hues follow
the entity. NEVER honesty: an arm with no rows prints SKIPPED with a
reason, never a drawn zero.

run: .venv-rl/bin/python3 tools/e44_figures.py [--into DIR]
prints E44_FIGURES_OK + the figure list.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CK_DIR = os.path.join(ROOT, "tools", "checkpoints")
sys.path.insert(0, os.path.join(ROOT, "viz"))
import ppo_charts as P                                        # noqa: E402
import matplotlib.pyplot as plt                               # noqa: E402

SEEDS3 = [0, 1, 2]


def _mean_curve(fam, seeds, key):
    """per-timestep mean of a diagnostics column across seeds; rows
    are index-aligned (every committed CSV is 25 stamped rows)."""
    cols = []
    ts = None
    for s in seeds:
        rows = P._read_csv(os.path.join(CK_DIR, f"{fam}_v1_s{s}.diagnostics.csv"))
        if not rows:
            return None, None
        vals = P._floats(rows, key)
        cols.append(vals)
        ts = [float(r["timesteps"]) for r in rows]
    mean = []
    for i in range(len(ts)):
        v = [c[i] for c in cols if c[i] is not None]
        mean.append(statistics.fmean(v) if v else None)
    return ts, mean


def fig_reward_ablation(out_png):
    """THE reward comparison the class rubric asks for: the ONE-KNOB
    energy-pricing ablation ppo_ra (reward -0.02/Wh -> -0.05/Wh)
    vs ppo, same features/mask/budget, three seeds each (thin = per
    seed, thick = seed mean). Raw per-rollout values, committed."""
    panels = [("rollout/ep_rew_mean", "episode return (mean of 3 seeds)"),
              ("train/approx_kl", "approx KL"),
              ("train/clip_fraction", "clip fraction"),
              ("train/entropy_loss", "entropy loss")]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.6))
    for ax, (key, ttl) in zip(axes.flat, panels):
        for fam, hue in (("ppo", P.C1), ("ppo_ra", P.C2)):
            ts, mean = _mean_curve(fam, SEEDS3, key)
            if ts is None:
                continue
            for s in SEEDS3:
                rows = P._read_csv(os.path.join(CK_DIR,
                                                f"{fam}_v1_s{s}.diagnostics.csv"))
                vals = P._floats(rows, key)
                pair = [(t, v) for t, v in zip([float(r["timesteps"]) for r in rows], vals)
                        if v is not None]
                if pair:
                    ax.plot([p[0] for p in pair], [p[1] for p in pair],
                            lw=1, color=hue, alpha=0.35)
            if mean:
                pair = [(t, v) for t, v in zip(ts, mean) if v is not None]
                ax.plot([p[0] for p in pair], [p[1] for p in pair],
                        lw=2, color=hue, label=fam)
        ax.set_title(ttl, fontsize=9)
        ax.set_xlabel("decisions", fontsize=7.5)
        ax.tick_params(labelsize=7.5)
        P._style(ax)
    axes.flat[0].legend(fontsize=8, loc="lower right")
    P._finish(fig, out_png,
              "Reward ablation: energy price -0.02 -> -0.05 /Wh (one knob)",
              "source: tools/checkpoints/{ppo,ppo_ra}_v1_s{0,1,2}.diagnostics.csv "
              "(committed); eval-side effect on held-out stages: out/e35_numbers_20261128.txt")
    return os.path.basename(out_png)


def _rows_of(run_dir):
    """results.json of an rl_experiment dir -> list of row dicts."""
    p = os.path.join(ROOT, run_dir, "results.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def fig_robustness(out_png, g1_dir, g2_dir, e40_json):
    """one figure, four panels, every point from committed rows:
    (1) goal time by arm on the comms-disrupted battery-visible stage
    (ra_c: per-seed dots for the learned arms);
    (2) ppo_bc trap-clean out of 10 on the four held-out one-factor
    stages (e40 H3);
    (3) crossover-read correctness on e2 (e40 H2: bc vs blind ppo vs
    feas per seed out of 4 crossover pairs);
    (4) confirm-dwell probe: completion vs lock_secs (e44 grid-2 +
    the lock-40 row committed in e40_g3 at (150,150))."""
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.2))
    ok = []

    # ---- panel 1: ra_c four arms
    ax = axes.flat[0]
    rows1 = _rows_of(g1_dir) if g1_dir else None
    if rows1:
        by = {}
        for r in rows1:
            if r["scenario"] != "rl_coord_ra_c" or not r.get("success"):
                continue
            fam = P._fam(r["arm"])
            by.setdefault(fam, []).append((r["arm"], float(r["completion_s"])))
        hue = {"rule_based": P.MUTED, "feas": P.MUTED, "ppo": P.C1, "ppo_bc": P.C2}
        xs, labels = [], []
        for i, fam in enumerate(("rule_based", "feas", "ppo", "ppo_bc")):
            if fam not in by:
                continue
            vals = [v for _, v in by[fam]]
            xs.append(i)
            labels.append(fam + (f" n={len(vals)}" if len(vals) > 1 else ""))
            ax.bar(i, statistics.fmean(vals), width=0.62, color=hue[fam])
            if len(vals) > 1:
                ax.plot([i] * len(vals), vals, "o", ms=5,
                        color=P.INK, alpha=0.65, ls="none")
                ax.annotate(f"{min(vals):.0f}–{max(vals):.0f}",
                            (i, max(vals) + 6), ha="center", fontsize=7)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, fontsize=7.5)
        ax.set_ylabel("goal completion (sim s)")
        ax.set_title("comms cut 0–75 s + stale fixes, battery visible (ra_c)",
                     fontsize=9)
        ok.append("ra_c panel")
    else:
        ax.text(.5, .5, f"SKIPPED: no {g1_dir}", ha="center", fontsize=8)

    # ---- panel 2: e2v trap-clean (H3)
    ax = axes.flat[1]
    d40 = json.load(open(os.path.join(ROOT, e40_json))) if e40_json and \
        os.path.exists(os.path.join(ROOT, e40_json)) else None
    if d40:
        stages = [("e60", "energy 80→60 Wh"), ("e100", "energy 80→100 Wh"),
                  ("d180", "drive 250→180 m"), ("d300", "drive 250→300 m")]
        vals, verdicts = [], []
        for tag, lab in stages:
            blk = d40["H3"]["per_stage"][f"rl_coord_e2v_{tag}"]
            vals.append(blk["trap_clean_seeds"])
            verdicts.append(blk["VERDICT"].split(" ")[0])
        xs = range(len(stages))
        ax.bar(xs, vals, width=0.62, color=P.C2)
        for i, (v, vrd) in enumerate(zip(vals, verdicts)):
            ax.text(i, v + 0.3, f"{v}/10\n{vrd}", ha="center", fontsize=7)
        ax.set_xticks(list(xs))
        ax.set_xticklabels([l for _, l in stages], fontsize=7)
        ax.set_ylim(0, 11.5)
        ax.set_ylabel("ppo_bc seeds all-trap-clean (of 10)")
        ax.set_title("held-out energy/travel-cost changes (e40 H3)", fontsize=9)
        ok.append("e2v panel")
    else:
        ax.text(.5, .5, f"SKIPPED: no {e40_json}", ha="center", fontsize=8)

    # ---- panel 3: crossover read (H2)
    ax = axes.flat[2]
    if d40:
        bc = [d40["H2"]["crossover_correct_per_bc_seed"][str(s)] for s in range(10)]
        ppo = [d40["H2"]["ppo_per_seed_crossover"][str(s)] for s in range(10)]
        fe = [int(x.split("/")[0]) for x in d40["H2"]["feas_agreement_bc"]]
        xs = range(10)
        ax.bar(list(xs), bc, width=0.8, color=P.C2, label="ppo_bc")
        ax.bar([x + 0.25 for x in xs], fe, width=0.25, color=P.MUTED,
               label="feas (agrees bc)")
        ax.plot([x + 0.12 for x in xs], ppo, "o", ms=5, color=P.C1, ls="none",
                label="blind ppo")
        ax.set_xticks(list(xs))
        ax.set_xticklabels([str(x) for x in xs], fontsize=7.5)
        ax.set_xlabel("training seed")
        ax.set_ylabel("correct hands on 4 crossover pairs (e2)")
        ax.set_title("battery crossover at held-out pairs (e40 H2)", fontsize=9)
        ax.legend(fontsize=7.5, loc="upper right")
        ok.append("H2 panel")
    else:
        ax.text(.5, .5, "SKIPPED: no e40 json", ha="center", fontsize=8)

    # ---- panel 4: lock-dwell probe
    ax = axes.flat[3]
    rows2 = _rows_of(g2_dir) if g2_dir else None
    if rows1 and rows2:
        # lock-40 comparison rows ride e40_g3 run1 (pair 150_150)
        g3 = None
        man = os.path.join(ROOT, "out", "e40_grid_dirs.txt")
        if os.path.exists(man):
            for line in open(man):
                if line.startswith("e40_g3_run1 "):
                    g3 = line.split()[1]
        d40lock = {}
        if g3 and os.path.exists(os.path.join(ROOT, g3, "sweep.json")):
            with open(os.path.join(ROOT, g3, "sweep.json")) as f:
                sw = json.load(f)
            for r in sw:                       # sweep.json is the row LIST
                if tuple(r.get("battery_pair_wh", [])) == (150, 150):
                    d40lock[r["arm"]] = float(r["completion_s"]) if r.get("success") else None
        hue = {"rule_based": P.MUTED, "feas": P.MUTED, "ppo": P.C1, "ppo_bc": P.C2}
        for fam in ("rule_based", "feas", "ppo", "ppo_bc"):
            pts = {20: [], 40: [], 60: []}
            for r in rows2:
                lock = 20 if "l20" in r["scenario"] else 60
                if P._fam(r["arm"]) == fam:
                    pts[lock].append((r["arm"], float(r["completion_s"])
                                      if r.get("success") else None))
            for a in ((f"{fam}:0", f"{fam}:1", f"{fam}:2")
                      if fam.startswith("ppo") else (fam,)):
                if a in d40lock and d40lock[a] is not None:
                    pts[40].append((a, d40lock[a]))
            xs, ys = [], []
            for lock in (20, 40, 60):
                vv = [v for _, v in pts[lock] if v is not None]
                if vv:
                    xs.append(lock)
                    ys.append(statistics.fmean(vv))
            if len(xs) >= 2:
                ax.plot(xs, ys, "o-", lw=2, ms=6, color=hue[fam], label=fam)
        ax.set_xlabel("confirm lock_secs (sim s)")
        ax.set_ylabel("goal completion (sim s, e2 @ (150,150))")
        ax.set_title("40 s dwell probe: one knob, e2 baseline", fontsize=9)
        ax.set_xticks([20, 40, 60])
        ax.legend(fontsize=7.5)
        ok.append("lock panel")
    else:
        ax.text(.5, .5, f"SKIPPED: no {g2_dir}", ha="center", fontsize=8)

    P._finish(fig, out_png,
              "Robustness of the learned coordinators — measured, not asserted",
              "sources: " + ", ".join(ok) if ok else "no data")
    return os.path.basename(out_png)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--into", default="deliverables/final_20261207/figures")
    ap.add_argument("--g1", default="out/e44_g1_run1")
    ap.add_argument("--g2", default="out/e44_g2_run1")
    ap.add_argument("--e40", default="out/e40_report.json")
    a = ap.parse_args()
    os.makedirs(a.into, exist_ok=True)
    made = [fig_reward_ablation(os.path.join(a.into, "e44_reward_ablation.png"))]
    made.append(fig_robustness(os.path.join(a.into, "e44_robustness.png"),
                               a.g1, a.g2, a.e40))
    print("E44_FIGURES_OK " + " ".join(made))
    return 0


if __name__ == "__main__":
    sys.exit(main())
