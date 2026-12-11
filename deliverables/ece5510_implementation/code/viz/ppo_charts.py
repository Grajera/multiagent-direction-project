#!/usr/bin/env python3
"""viz/ppo_charts.py — the PPO experiment's class + paper figures
(entry 34, DESIGN §12.9.12). Like viz/run_charts.py and
viz/x1_charts.py this is a VIEW, never a second measurement: every
point comes from a COMMITTED artifact —

  * tools/checkpoints/<fam>_v1_s<seed>.diagnostics.csv  (the SB3
    logger snapshots: episode reward/length vs timesteps,
    approx_kl, clip_fraction, entropy, value/policy loss,
    explained variance — the class's required training diagnostics);
  * tools/checkpoints/<fam>_v1_s<seed>.episodes.csv      (every
    collected episode, straight from the sim's ledgers);
  * an experiment run dir's results.json (the eval grid: arms x
    stages with the five gates already scored by check.py).

A figure with no supporting rows is SKIPPED with a printed reason,
never drawn from hope.

PALETTE: the repo's validated dataviz trio (run_charts.py carried
the all-pairs validation: validate_palette.js
"#2a78d6,#eb6834,#1baf7a" --mode light --pairs all -> worst CVD
deltaE 9.2, worst normal 24.0; aqua 2.74:1 -> relief rule: every
series direct-labeled, results.json/curves are the table view).
Series cap THREE, never a cycled fourth hue; identity also rides
position/marker/panel. Bars that encode magnitude over category
wear ONE hue (identity is the axis label; color does no encoding
work there). Untrained/reference arms wear neutral INK (#6b6a66, a
text token not a categorical hue); the trio belongs to the three
LEARNED families and follows each family everywhere. Surface
#fcfcfb (paper PNGs), 2px lines, >=8px markers, recessive grid
(#e8e6e1), text ink #1a1a18.

NEVER honesty: no figure shows a number that is not in a committed
file; NEVER (failed) arms are drawn as a hatched stub labeled
NEVER, never silently dropped, never averaged away.

run `.venv-rl/bin/python3 viz/ppo_charts.py --eval out/<eval_dir>
[--into out/ppo_figs]` -> prints PPO_CHARTS_OK + the figure list
(system python3 has no matplotlib; the .venv-rl does).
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

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                        # noqa: E402
from matplotlib.patches import Rectangle               # noqa: E402

C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"           # validated trio
INK = "#1a1a18"
MUTED = "#6b6a66"                                      # untrained/neutral
GRID = "#e8e6e1"
SURFACE = "#fcfcfb"
NEVER_INK = "#8c3a1d"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "font.size": 9,
    "axes.titlesize": 10, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
})

# family -> hue. The trio carries the three LEARNED families; every
# untrained or no-learning arm is neutral ink. Colors follow the
# entity (family), never its rank or panel. Ablations reuse their
# parent-family hue because the ONLY difference is the one knob.
FAM_HUE = {"rule_based": MUTED, "weights": MUTED, "random": MUTED,
           "ppo_init": MUTED,
           "rl": C2, "rl_sarsa": C3, "ppo": C1,
           "ppo_g99": C1, "ppo_l100": C1}


def _read_csv(path):
    if not os.path.exists(path):
        return None
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _floats(rows, key):
    out = []
    for r in rows:
        v = r.get(key)
        out.append(float(v) if v not in (None, "") else None)
    return out


def _style(ax):
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def _finish(fig, out_png, title, subtitle):
    fig.suptitle(title, fontsize=11, color=INK, y=0.98)
    fig.text(0.01, 0.005, subtitle, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(out_png, dpi=160)
    plt.close(fig)


def _fam(arm):
    """family of an arm string: 'ppo_g99:1' -> 'ppo_g99'."""
    return arm.split(":")[0]


# ------------------------------------------------------------- training

def fig_reward(seeds, out_png):
    """class requirement: EPISODE REWARD vs TIMESTEPS (Monitor
    ep_rew_mean, three independent training seeds = the validated
    trio), plus training success rate from the env's own episode
    ledger (fully supported columns only)."""
    rows = {s: _read_csv(os.path.join(CK_DIR, f"ppo_v1_s{s}.diagnostics.csv"))
            for s in seeds}
    rows = {s: r for s, r in rows.items() if r}
    if not rows:
        return "SKIPPED ppo_training_reward.png: no diagnostics.csv"
    hues = {0: C1, 1: C2, 2: C3}
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.4))
    for s, rws in sorted(rows.items()):
        ts = [float(r["timesteps"]) for r in rws]
        rew = _floats(rws, "rollout/ep_rew_mean")
        pair = [(t, v) for t, v in zip(ts, rew) if v is not None]
        if pair:
            ax1.plot([p[0] for p in pair], [p[1] for p in pair],
                     lw=2, color=hues.get(s, INK),
                     label=f"seed {s}")
    ax1.axhline(0, lw=1, color=GRID)
    ax1.set_ylabel("episode return (mission-metric units)")
    ax1.set_xlabel("env decisions (PPO timesteps)")
    ax1.set_title("reward = entry-31/32 law: −0.02/s time, −0.02/Wh "
                  "energy, −0.05 non-HELLO send, +10 success / "
                  "−10 fail terminal", fontsize=8.5)
    ax1.legend(loc="lower right", fontsize=8)
    _style(ax1)
    win = 50
    for s in sorted(rows):
        eps = _read_csv(os.path.join(CK_DIR, f"ppo_v1_s{s}.episodes.csv"))
        if not eps:
            continue
        ys = [1.0 if r["success"] == "True" else 0.0 for r in eps]
        wx, wy = [], []
        for i in range(win, len(ys) + 1, 10):
            wx.append(i)
            wy.append(statistics.fmean(ys[max(0, i - win):i]))
        if wx:
            ax2.plot(wx, wy, lw=2, marker="o", ms=4,
                     markevery=max(1, len(wx) // 8),
                     color=hues.get(s, INK), label=f"seed {s}")
    ax2.set_ylabel("training success rate")
    ax2.set_xlabel(f"episodes collected (rolling {win}-episode window)")
    ax2.set_ylim(0, 1.05)
    ax2.set_title("success on the TRAIN stages (a/b/c round-robin) — "
                  "held-out stages NEVER trained on", fontsize=8.5)
    ax2.legend(loc="lower right", fontsize=8)
    _style(ax2)
    _finish(fig, out_png, "PPO training behavior (3 independent seeds)",
            "source: tools/checkpoints/ppo_v1_s{0,1,2}.diagnostics.csv + "
            ".episodes.csv (committed); selection rule NONE — final model "
            "ships, no checkpoint cherry-picking")
    return os.path.basename(out_png)


def fig_diagnostics(seeds, out_png):
    """approx_kl, clip_fraction, entropy loss, policy/value loss,
    explained variance — the class's required diagnostics, one
    panel each, the three seeds as the validated trio."""
    rows = {s: _read_csv(os.path.join(CK_DIR, f"ppo_v1_s{s}.diagnostics.csv"))
            for s in seeds}
    rows = {s: r for s, r in rows.items() if r}
    if not rows:
        return "SKIPPED ppo_training_diagnostics.png: no diagnostics"
    panels = [("train/approx_kl", "approx KL (healthy band ~0.01–0.03)"),
              ("train/clip_fraction", "clip fraction (sampled actions "
                                      "whose ratio left [1±0.2])"),
              ("train/entropy_loss", "entropy loss (uniform over 3 "
                                     "slots = ln 3 ≈ 1.10)"),
              ("train/value_loss", "value loss (raw return scale, "
                                   "unnormalized reward)"),
              ("train/policy_gradient_loss", "policy gradient loss "
                                             "(clipped surrogate)"),
              ("train/explained_variance", "explained variance "
                                           "(1 = value net perfect)")]
    hues = {0: C1, 1: C2, 2: C3}
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 5.0))
    for ax, (key, ttl) in zip(axes.flat, panels):
        for s, rws in sorted(rows.items()):
            ts = [float(r["timesteps"]) for r in rws]
            vs = _floats(rws, key)
            pair = [(t, v) for t, v in zip(ts, vs) if v is not None]
            if pair:
                ax.plot([p[0] for p in pair], [p[1] for p in pair], lw=2,
                        color=hues.get(s, INK), label=f"seed {s}")
        ax.set_title(ttl, fontsize=8)
        ax.set_xlabel("decisions", fontsize=7.5)
        ax.tick_params(labelsize=7.5)
        _style(ax)
    axes.flat[0].legend(fontsize=7.5, loc="upper right")
    _finish(fig, out_png, "PPO training diagnostics (SB3 logger, committed)",
            "train/* columns lag one rollout behind the timesteps stamp "
            "(SB3 logger clears name_to_value at dump); documented in "
            "tools/rl_ppo.py DiagnosticsCSV")
    return os.path.basename(out_png)


# ------------------------------------------------------------------ eval

def _load_eval(eval_dir):
    p = os.path.join(eval_dir, "results.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p))


ARM_ORDER = ["inline", "rule_based", "weights",
             "random:0", "random:1", "random:2",
             "rl:0", "rl:1", "rl:2",
             "rl_sarsa:0", "rl_sarsa:1", "rl_sarsa:2",
             "ppo_init:0", "ppo:0", "ppo:1", "ppo:2",
             "ppo_g99:0", "ppo_g99:1", "ppo_l100:0", "ppo_l100:1"]


def _arm_rank(arm):
    return ARM_ORDER.index(arm) if arm in ARM_ORDER else len(ARM_ORDER)


def fig_completion(eval_dir, out_png):
    """completion_s per arm x stage — small multiples (one panel per
    stage), ONE hue (the axis label carries identity); NEVER drawn
    as a hatched stub labeled NEVER, never dropped."""
    rows = _load_eval(eval_dir)
    if not rows:
        return f"SKIPPED ppo_eval_completion.png: no results.json in {eval_dir}"
    stages = ["rl_coord_a", "rl_coord_b", "rl_coord_c",
              "rl_coord_h1", "rl_coord_h2"]
    fig, axes = plt.subplots(1, 5, figsize=(13.0, 3.6))
    for ax, st in zip(axes, stages):
        rr = sorted([r for r in rows if r["scenario"] == st],
                    key=lambda r: _arm_rank(r["arm"]))
        if not rr:
            continue
        ax.bar(range(len(rr)),
               [r["completion_s"] if r["success"] else 1.0 for r in rr],
               width=0.82, color=C1,
               edgecolor="white", linewidth=0.6)
        for i, r in enumerate(rr):
            if not r["success"]:
                # NEVER = never completed: hatched baseline stub +
                # label, drawn, not hidden, not averaged away
                ax.annotate("NEVER", xy=(i, 0), xytext=(i, 40),
                            ha="center", fontsize=6.5, rotation=90,
                            color=NEVER_INK)
                ax.add_patch(Rectangle((i - 0.4, 0), 0.8, 4.0,
                                       facecolor="none",
                                       edgecolor=NEVER_INK,
                                       hatch="///", lw=0.8))
        ax.set_xticks(range(len(rr)))
        ax.set_xticklabels([r["arm"] for r in rr], rotation=90,
                           fontsize=6)
        ax.set_title(st.replace("rl_coord_", "stage "), fontsize=9)
        ax.set_ylabel("completion_s" if st == stages[0] else "")
        ax.set_ylim(0, 320)
        _style(ax)
    _finish(fig, out_png,
            "Eval grid — completion time per arm × stage (hatched "
            "NEVER = mission never completed; drawn, not hidden)",
            "source: committed eval results.json (every row passed all "
            "five check.py gates); h1/h2 held-out — never trained on")
    return os.path.basename(out_png)


def fig_hold_divert(eval_dir, out_png):
    """the B-STAGE DELAYED-CREDIT diagnostic: hold rows per mission
    at stage b per arm (the fork's hold branch, visible), paired with
    completion — two panels, ONE measure each (no dual axis)."""
    rows = _load_eval(eval_dir)
    if not rows:
        return "SKIPPED ppo_hold_divert_b.png: no results.json"
    rr = sorted([r for r in rows if r["scenario"] == "rl_coord_b"],
                key=lambda r: _arm_rank(r["arm"]))
    if not rr:
        return "SKIPPED ppo_hold_divert_b.png: no stage-b rows"
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(9.5, 5.2), sharex=True)
    xs = range(len(rr))
    ax.bar(xs, [r["hold_rows"] for r in rr], width=0.82, color=C3,
           edgecolor="white", linewidth=0.6)
    ax.set_ylabel("uav hold rows / mission")
    ax.set_title("stage b: policy HOLDS (the fork's hold branch "
                 "repeated)", fontsize=8.5)
    for i, r in enumerate(rr):
        if r["hold_rows"] > 0:
            ax.annotate(str(r["hold_rows"]), (i, r["hold_rows"]),
                        ha="center", va="bottom", fontsize=6)
    _style(ax)
    ax2.bar(xs, [r["completion_s"] if r["success"] else 0 for r in rr],
            width=0.82, color=C1, edgecolor="white", linewidth=0.6)
    ax2.set_ylabel("completion_s")
    ax2.set_ylim(0, 320)
    for i, r in enumerate(rr):
        if not r["success"]:
            ax2.annotate("NEVER", (i, 6), ha="center", fontsize=6.5,
                         color=NEVER_INK, rotation=90)
    ax2.set_xlabel("arm")
    _style(ax2)
    ax2.set_xticks(list(xs))
    ax2.set_xticklabels([r["arm"] for r in rr], rotation=60, ha="right",
                        fontsize=7)
    _finish(fig, out_png,
            "The b fork: hold behavior vs mission time (delayed "
            "credit diagnostic)",
            "HOLD at the post-ban fork closes b at ~60; DIVERT "
            "(already_tasked near hand) closes at 270 — the "
            "consequence lands ~150 s after the decision "
            "(entry 33's audit)")
    return os.path.basename(out_png)


def fig_ablation(eval_dir, out_png):
    """the pre-declared delayed-credit ablation: ppo vs ppo_g99 vs
    ppo_l100 (plus the ppo_init no-learning control), per seed, on
    stage b — completion + holds, one measure per panel. Hue is the
    FAMILY (entity), so seeds repeat a hue; identity rides the axis
    label; the ablation bars reuse the parent hue because the ONLY
    difference is the one named knob."""
    rows = _load_eval(eval_dir)
    if not rows:
        return "SKIPPED ppo_ablation_delayed_credit.png: no results.json"
    fams = ("ppo", "ppo_g99", "ppo_l100", "ppo_init")
    sel = sorted([r for r in rows if r["scenario"] == "rl_coord_b"
                  and _fam(r["arm"]) in fams], key=lambda r: r["arm"])
    if len(sel) < 2:
        return "SKIPPED ppo_ablation_delayed_credit.png: <2 ablation rows"
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.8))
    xs = range(len(sel))
    ax.bar(xs, [r["completion_s"] if r["success"] else 0 for r in sel],
           width=0.8, color=[FAM_HUE[_fam(r["arm"])] for r in sel],
           edgecolor="white", linewidth=0.6)
    for i, r in enumerate(sel):
        if not r["success"]:
            ax.annotate("NEVER", (i, 6), ha="center", fontsize=7,
                        color=NEVER_INK, rotation=90)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([r["arm"] for r in sel], rotation=30, fontsize=7.5)
    ax.set_ylabel("completion_s (stage b)")
    ax.set_ylim(0, 320)
    ax.set_title("delayed-credit ablations: γ 1.0→0.99 / λ 0.95→1.00, "
                 "ONE knob each", fontsize=8.5)
    _style(ax)
    ax2.bar(xs, [r["hold_rows"] for r in sel], width=0.8,
            color=[FAM_HUE[_fam(r["arm"])] for r in sel],
            edgecolor="white", linewidth=0.6)
    ax2.set_xticks(list(xs))
    ax2.set_xticklabels([r["arm"] for r in sel], rotation=30, fontsize=7.5)
    ax2.set_ylabel("hold rows (stage b)")
    _style(ax2)
    _finish(fig, out_png,
            "The pre-declared ablation: discounting vs smoothing the "
            "late consequence",
            "identical pipeline per tools/rl_ppo.py ALGOS; each "
            "committed .stats.json sidecar records its exact config")
    return os.path.basename(out_png)


def fig_resources(eval_dir, out_png):
    """the resource-aware axis: fleet energy and comms sends per
    family (mean over every eval stage, every arm incl. failures) —
    NEVER a dual axis: two measures, two panels."""
    rows = _load_eval(eval_dir)
    if not rows:
        return "SKIPPED ppo_resources.png: no results.json"
    fams = ["rule_based", "weights", "random", "ppo_init",
            "rl", "rl_sarsa", "ppo"]
    groups = {}
    for r in rows:
        groups.setdefault(_fam(r["arm"]), []).append(r)
    fams = [f for f in fams if f in groups]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    xs = range(len(fams))
    energy = {f: statistics.fmean(r["energy_wh_total"]
                                  for r in groups[f]) for f in fams}
    ax.bar(xs, [energy[f] for f in fams], width=0.8,
           color=[FAM_HUE[f] for f in fams],
           edgecolor="white", linewidth=0.6)
    for i, f in enumerate(fams):
        ax.annotate(f"{energy[f]:.0f}", (i, energy[f]), ha="center",
                    va="bottom", fontsize=6.5)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(fams, fontsize=7.5, rotation=20)
    ax.set_ylabel("mean fleet energy_wh / mission")
    ax.set_title("energy (every stage, every arm incl. failures)",
                 fontsize=8.5)
    _style(ax)
    sends = {f: statistics.fmean(r["comms_sends"] for r in groups[f])
             for f in fams}
    ax2.bar(xs, [sends[f] for f in fams], width=0.8,
            color=[FAM_HUE[f] for f in fams],
            edgecolor="white", linewidth=0.6)
    for i, f in enumerate(fams):
        ax2.annotate(f"{sends[f]:.0f}", (i, sends[f]), ha="center",
                     va="bottom", fontsize=6.5)
    ax2.set_xticks(list(xs))
    ax2.set_xticklabels(fams, fontsize=7.5, rotation=20)
    ax2.set_ylabel("mean comms sends / mission")
    ax2.set_title("comms sends (every send counted, incl. HELLO)",
                  fontsize=8.5)
    _style(ax2)
    _finish(fig, out_png,
            "Resource axis: fleet energy and comms per family",
            "neutral ink = untrained / no-learning arms; trio = the "
            "learned families, same hue everywhere; HELLO beacon duty "
            "cycle is a constant scenario knob across every arm")
    return os.path.basename(out_png)


def main() -> int:
    ap = argparse.ArgumentParser(description="PPO experiment figures "
                                 "(view-only; committed data only)")
    ap.add_argument("--eval", default=None,
                    help="experiment run dir with results.json")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--into", default=None,
                    help="output dir (default out/ppo_figs/)")
    a = ap.parse_args()
    out = a.into or os.path.join(ROOT, "out", "ppo_figs")
    os.makedirs(out, exist_ok=True)
    seeds = [int(s) for s in a.seeds.split(",") if s != ""]
    made, skipped = [], []
    names = {"fig_completion": "ppo_eval_completion.png",
             "fig_hold_divert": "ppo_hold_divert_b.png",
             "fig_ablation": "ppo_ablation_delayed_credit.png",
             "fig_resources": "ppo_resources.png"}
    todo = [(fig_reward, seeds, "ppo_training_reward.png"),
            (fig_diagnostics, seeds, "ppo_training_diagnostics.png")]
    if a.eval:
        todo += [(fn, a.eval, names[fn.__name__])
                 for fn in (fig_completion, fig_hold_divert,
                            fig_ablation, fig_resources)]
    else:
        skipped.append("SKIPPED 4 eval figures: --eval not given")
    for fn, arg, fname in todo:
        r = fn(arg, os.path.join(out, fname))
        (made if r.startswith("ppo") else skipped).append(r)
    for m in made:
        print("  fig", m)
    for s in skipped:
        print("  ", s)
    print(f"PPO_CHARTS_OK ({len(made)} figures -> {out})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
