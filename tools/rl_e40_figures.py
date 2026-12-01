#!/usr/bin/env python3
"""entry-40 FIGURES — seven priorities from the brief, built ONLY
from committed artifacts: out/e40_report.json (the single source for
verdict numbers — the figures never recompute a statistic that the
report owns), the run-1 grid dirs (cell-level act columns), the
checkpoint sidecars (cost), and out/e40_cert_brackets.json (the
MEASURED ground truth F4 draws). ZERO values are invented; ZERO
training is run to make a pixel.

House law rides verbatim (entries 35-37): hues are the VALIDATED
house set REUSED, never re-stretched (validator evidence:
out/e40_palette_validate.log); NEVER is hatched AND labeled; every
cell/bar carries its value (the green-contrast WARN is DISCHARGED
by labels on every mark, the olive<->pink CVD floor by distinct
markers/positions); legends present; suptitles WRAPPED (a long
title measured wider than the canvas once — never again); the
footer band is MEASURED off the render by place_footer, and
figcheck calls THIS module's save/place_footer (one source of
truth — the entry-36 lesson).

Negatives are drawn WITH the same ink as positives (brief part 6):
F7 exists precisely so the carried negatives (bh n=3 coin flip, the
REFUSE gap, the e60/e100 M errors, the g5 polarity habit) are never
quietly dropped from the paper's figures."""
from __future__ import annotations
import json, os, shutil, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "viz"))

import matplotlib                                # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                  # noqa: E402
from matplotlib.patches import Rectangle         # noqa: E402
from matplotlib.lines import Line2D              # noqa: E402

from ppo_charts import (C1, C2, C3, INK, MUTED, GRID, SURFACE,
                        NEVER_INK)                # noqa: E402

C4, C5 = "#c2185b", "#8a6d00"                    # entry-35 validated
VALIDATED = {C1, C2, C3, C4, C5, INK, MUTED, GRID, SURFACE,
             NEVER_INK}

plt.rcParams.update({"figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE,
                     "axes.edgecolor": GRID,
                     "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED,
                     "text.color": INK,
                     "axes.titlesize": 9, "font.size": 7.5})

OUT = os.path.join(ROOT, "out", "rl_e40_figs")
DELIV = os.path.join(ROOT, "deliverables", "figures")
os.makedirs(OUT, exist_ok=True)
os.makedirs(DELIV, exist_ok=True)


def place_footer(fig, wrapped):
    """HOUSE implementation verbatim (measured clearance loop —
    band raised until nothing collides; figcheck imports THIS)."""
    ft = fig.text(0.012, 0.010, wrapped, fontsize=6.6, color=MUTED,
                  va="bottom", ha="left")
    bottom = fig.subplotpars.bottom
    for _ in range(8):
        fig.canvas.draw()
        r = fig.canvas.get_renderer()
        fb = ft.get_window_extent(renderer=r)
        worst = 0.0
        for ax in fig.axes:
            dec = (ax.get_xticklabels() + ax.get_yticklabels()
                   + [ax.xaxis.label, ax.yaxis.label])
            for t in dec:
                if not t.get_visible() or not t.get_text():
                    continue
                bb = t.get_window_extent(renderer=r)
                oy = min(fb.y1, bb.y1) - max(fb.y0, bb.y0)
                ox = min(fb.x1, bb.x1) - max(fb.x0, bb.x0)
                if oy > 0 and ox > 0:
                    worst = max(worst, oy)
        if worst <= 0:
            break
        bottom = min(bottom + (worst + 6) / fig.bbox.height, 0.7)
        for ax in fig.axes:
            # RAISE THE BOTTOM, KEEP THE TOP: keeping the old HEIGHT
            # (the first version) pushed every axes past the canvas
            # top — the auditor's off-figure scan caught titles and
            # tick labels hanging ABOVE the PNG (f4/f5/f6): the
            # clearance loop was CREATING the very overflow class it
            # exists to prevent (house-implementation bug, one fix
            # fixes all figures since figcheck imports this module)
            pos = ax.get_position()
            ax.set_position([pos.x0, bottom, pos.width,
                             max(pos.y1 - bottom, 0.05)])


def save(fig, name, subtitle):
    wrapped = "\n".join(textwrap.wrap(subtitle, 135))
    place_footer(fig, wrapped)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    shutil.copy(path, os.path.join(DELIV, name))
    return name


def supt(fig, title):
    """WRAPPED suptitle — the entry-37 off-figure-by-X lesson:
    never ONE long line; wrap first, then the footer loop handles
    the bottom."""
    # va="top": ANCHOR THE TOP EDGE (baseline anchoring let the text
    # ASCENT exit the canvas — the auditor caught suptitles hanging
    # above the PNG top; wrapping alone was the e37 fix, top-anchoring
    # is the completion of it). THEN a measured CLEARANCE loop: a
    # 2-line suptitle's bottom must not intersect any axes title,
    # tick label or axes text (the new figcheck supt-collision check
    # proved f1/f2/f4/f6 titles touched — same measured-clearance
    # philosophy as place_footer, on the TOP side; lowering the
    # victim axes (keeping their TOP) moves their title with them)
    t = fig.suptitle("\n".join(textwrap.wrap(title, 92)),
                     fontsize=10.5, color=INK, y=0.99, va="top")
    for _ in range(8):
        fig.canvas.draw()
        r = fig.canvas.get_renderer()
        tb = t.get_window_extent(renderer=r)
        worst, victim = 0, None
        for ax in fig.axes:
            dec = ([ax.title] + ax.get_xticklabels() +
                   ax.get_yticklabels() + ax.texts)
            for tt in dec:
                if not tt.get_visible() or not tt.get_text():
                    continue
                bb = tt.get_window_extent(renderer=r)
                ox = min(tb.x1, bb.x1) - max(tb.x0, bb.x0)
                oy = min(tb.y1, bb.y1) - max(tb.y0, bb.y0)
                if ox > 2 and oy > 2 and oy > worst:
                    worst, victim = oy, ax
        if worst <= 0 or victim is None:
            break
        pos = victim.get_position()
        victim.set_position([pos.x0, max(pos.y0 - (worst + 3) /
                                         fig.bbox.height, 0.02),
                             pos.width, pos.height])
    return t


# ------------------------------------------------------------- data
def load():
    d = {}
    d["rep"] = json.load(open(os.path.join(ROOT, "out/e40_report.json")))
    d["br"] = json.load(open(os.path.join(
        ROOT, "out/e40_cert_brackets.json")))
    grids = {}
    for line in open(os.path.join(ROOT, "out/e40_grid_dirs.txt")):
        tag, dr = line.split()
        grids[tag] = dr
    d["grids"] = grids

    def rows(tag):
        p = os.path.join(ROOT, grids[tag], "results.json")
        if not os.path.exists(p):
            p = os.path.join(ROOT, grids[tag], "sweep.json")
        return json.load(open(p))
    d["rows"] = {t: rows(t) for t in grids if t.endswith("_run1")}
    d["wall"] = {}
    for algo in ("ppo", "ppo_bc"):
        for s in range(10):
            p = os.path.join(ROOT, "tools", "checkpoints",
                             f"{algo}_v1_s{s}.stats.json")
            if os.path.exists(p):
                d["wall"][(algo, s)] = json.load(open(
                    p))["training"].get("wall_s")
    return d


def cell_acts(rows, stage):
    """(pair, arm) -> act row; sweep-kind rows only."""
    out = {}
    for r in rows:
        if r["scenario"] != stage or r.get("battery_pair_wh") is None:
            continue
        p = tuple(int(v) for v in r["battery_pair_wh"])
        out[(p, r["arm"])] = r
    return out


def parse_act(r):
    c = r.get("chosen_rover")
    if not c:
        return "h"
    if c.startswith("task:rover_a"):
        return "a"
    if c.startswith("task:rover_b"):
        return "b"
    return "?"


# ------------------------------------------------------------- F1 H1
def f1(d):
    rep = d["rep"]["H1"]
    deltas = rep["deltas_ppo_minus_rule_stage_b"]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ys = list(range(len(deltas)))
    lo, hi = rep["t_interval"]
    ax.add_patch(Rectangle((lo, -0.9), hi - lo, len(deltas) + 1.8,
                           facecolor=MUTED, alpha=0.12, edgecolor="none",
                           zorder=1))
    ax.axvline(0, color=MUTED, lw=1, zorder=2)
    ax.axvline(rep["median"], color=INK, lw=1.2, zorder=2)
    ax.scatter(deltas, ys, s=28, color=C1, zorder=3)
    for x, y, s in zip(deltas, ys, range(len(deltas))):
        ax.annotate(f"s{s}", (x, y), xytext=(7, 0),
                    textcoords="offset points", fontsize=6.5,
                    color=MUTED, va="center")
    ax.annotate(f"median {rep['median']:+.0f}s  HL {rep['hodges_lehmann']:+.0f}s"
                f"  mean {rep['mean']:+.1f}s  t-band [{lo:.0f},{hi:.0f}]",
                (0.98, 0.02), xycoords="axes fraction", ha="right",
                fontsize=6.6, color=MUTED)
    ax.set_yticks([])
    ax.set_xlabel("paired Δ mission time (s): ppo − rule_based, stage b")
    ax.set_title("H1 — ten PAIRED training seeds, one deterministic "
                 "eval each")
    supt(fig, "H1: ppo vs the readable rule on stage b — every one of "
              "ten new+committed seeds paired within itself")
    return save(fig, "e40_f1_h1_paired_delta.png",
                "n=10 TRAINING SEEDS are the unit; one deterministic "
                "evaluation per checkpoint per stage — repeated evals "
                "of the SAME net are never pooled. Exact Wilcoxon "
                f"p={rep['wilcoxon_p_exact']} (full 2^10 enumeration), "
                f"sign test p={rep['sign_test_p']}; "
                f"{rep['n_deltas_negative']}/10 deltas negative "
                f"CI95 {rep['frac_negative_ci95']}. t-band is a "
                "SUMMARY device (assumption printed in the report); "
                "the exact tests carry the inference. RUN-1 rows only; "
                "rule_based completes the SAME stage-b job (mandatory-"
                "objective identity, entry-35 audit). VERDICT: "
                f"{rep['VERDICT']}.")


# ------------------------------------------------------------- F2 H2
def f2(d):
    h2 = d["rep"]["H2"]
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    bc = [h2["crossover_correct_per_bc_seed"][s] if s in
          h2["crossover_correct_per_bc_seed"] else
          h2["crossover_correct_per_bc_seed"][str(s)] for s in range(10)]
    ppo = [h2["ppo_per_seed_crossover"].get(s,
           h2["ppo_per_seed_crossover"].get(str(s))) for s in range(10)]
    bh = [h2["bh_per_seed"].get(s, h2["bh_per_seed"].get(str(s)))
          for s in range(3)]
    for i, (v, c) in enumerate(zip(bc, [C1] * 10)):
        ax.bar(i, v, 0.72, color=c, edgecolor=SURFACE, lw=0.8)
        ax.text(i, v + 0.08, str(v), ha="center", fontsize=6.5,
                color=INK)
    for i, v in enumerate(ppo):
        ax.bar(10.6 + i, v, 0.72, color=MUTED, edgecolor=SURFACE,
               lw=0.8)
        ax.text(10.6 + i, v + 0.08, str(v), ha="center", fontsize=6.5,
                color=INK)
    for i, v in enumerate(bh):
        ax.bar(21.2 + i, v, 0.72, color=C2, edgecolor=SURFACE, lw=0.8)
        ax.text(21.2 + i, v + 0.08, str(v), ha="center", fontsize=6.5,
                color=INK)
    ax.axhline(4, color=INK, lw=0.9, ls="--")
    ax.text(24.4, 4.12, "4/4 = picks the pack that CAN pay on every "
                        "committed crossover pair", fontsize=6.2,
            color=INK, ha="right")
    ax.set_xticks(list(range(10)) + [10.6 + i for i in range(10)]
                  + [21.2 + i for i in range(3)])
    ax.set_xticklabels([f"s{s}" for s in range(10)] * 1 +
                       [f"s{s}" for s in range(10)] +
                       [f"s{s}" for s in range(3)], fontsize=6)
    ax.set_xlim(-0.7, 24.6)
    ax.set_ylim(0, 4.9)
    ax.set_ylabel("crossover pairs answered correctly (of 4)")
    leg = [Rectangle((0, 0), 1, 1, facecolor=C1),
           Rectangle((0, 0), 1, 1, facecolor=MUTED),
           Rectangle((0, 0), 1, 1, facecolor=C2)]
    ax.legend(leg, ["ppo_bc (battery-conditioned, n=10)",
                    "ppo (battery-blind, n=10)",
                    "ppo_bh (blind twin, n=3 BY DECLARATION)"],
              fontsize=6.6, frameon=False, loc="upper left")
    ax.set_title("H2 — the committed e2 crossover pairs at TEN seeds")
    supt(fig, "H2: does the battery-conditioned net read the pack, or "
              "did it memorize ten numerals? — accuracy on the four "
              "committed crossover pairs")
    return save(fig, "e40_f2_h2_crossover_accuracy.png",
                "Bars are TRAINING SEEDS (replication unit); the "
                "height is that seed's checkpoint answering the four "
                "DETERMINISTIC committed cells — cells are not "
                "independent samples and are never pooled as such. "
                f"seeds at 4/4: {h2['seeds_4of4']}/10 CI95 "
                f"{h2['ci95']} -> pre-declared bands: >=9 LEARNED-at-"
                "n=10, 7-8 BOUNDED, <=6 REGRESSION. VERDICT: "
                f"{h2['VERDICT']}. REFUSE gap re-counted: "
                f"{h2['refuse_gap_hold_at_60_70']} (entry-37's named "
                "gap, carried NOT fixed). n=10 is ten points, not a "
                "distribution.")


# ------------------------------------------------------------- F3 traps
def f3(d):
    h3 = d["rep"]["H3"]
    stages = ["rl_coord_e2v_e60", "rl_coord_e2v_e100",
              "rl_coord_e2v_d180", "rl_coord_e2v_d300"]
    fig, axes = plt.subplots(2, 2, figsize=(13.6, 9.4))
    for ax, stage in zip(axes.flat, stages):
        stage_key = stage
        cells_model = h3["per_stage"][stage_key]["cells"]
        rows = d["rows"]["e40_g5_" + stage.replace("rl_coord_", "")
                  + "_run1"]
        ca = cell_acts(rows, stage)
        pairs = [tuple(int(v) for v in p) for p in d["br"]["pairs"][stage]]
        arms = ([f"ppo_bc:{s}" for s in range(10)]
                + ["feas", "rule_based"])
        for xi, p in enumerate(pairs):
            cm = cells_model[f"{p[0]}_{p[1]}"]
            trap = cm["trap"]
            ax.text(xi, len(arms) + 0.55,
                    f"{p[0]}_{p[1]}{'*' if trap else ''}", ha="center",
                    fontsize=6.4, color=INK,
                    fontweight="bold" if trap else "normal")
            ax.text(xi, len(arms) + 0.1,
                    f"T{'/'.join(cm['truth_accept'])} M:{cm['m']}",
                    ha="center", fontsize=5.6, color=MUTED)
        for yi, arm in enumerate(arms):
            ax.text(-0.65, yi + 0.5, arm, ha="right", va="center",
                    fontsize=6.3, color=INK)
            for xi, p in enumerate(pairs):
                r = ca.get((p, arm))
                if r is None:
                    continue
                act = parse_act(r)
                acc = cells_model[f"{p[0]}_{p[1]}"]["truth_accept"]
                acc = [{"a": "a", "b": "b", "hold": "h"}[x]
                       for x in acc]
                ok = act in acc
                dead = act != "h" and not r["success"]
                ax.add_patch(Rectangle(
                    (xi + 0.06, yi + 0.06), 0.88, 0.88,
                    facecolor=C1 if ok else NEVER_INK,
                    alpha=0.14 if ok else 0.10,
                    edgecolor=C1 if ok else NEVER_INK,
                    hatch=None if ok else "///", lw=0.8))
                ax.text(xi + 0.5, yi + 0.5, act, ha="center",
                        va="center", fontsize=7.6, color=INK)
                if dead:
                    ax.text(xi + 0.86, yi + 0.16, "x", ha="center",
                            va="center", fontsize=7, color=NEVER_INK,
                            fontweight="bold")
        ax.set_xlim(-2.6, len(pairs) + 0.4)
        ax.set_ylim(-0.5, len(arms) + 1.1)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(stage.replace("rl_coord_", "")
                     + f"  — trap-clean "
                     f"{h3['per_stage'][stage_key]['trap_clean_seeds']}"
                     f"/10 CI{h3['per_stage'][stage_key]['ci95']}: "
                     f"{h3['per_stage'][stage_key]['VERDICT']}",
                     fontsize=8)
    handles = [Rectangle((0, 0), 1, 1, facecolor=C1, alpha=0.14,
                         edgecolor=C1),
               Rectangle((0, 0), 1, 1, facecolor=NEVER_INK,
                         alpha=0.10, edgecolor=NEVER_INK, hatch="///"),
               Line2D([0], [0], marker="x", color=NEVER_INK, lw=0,
                      markersize=7),
               Line2D([0], [0], marker="$*$", color=INK, lw=0,
                      markersize=1)]
    fig.legend(handles, ["act INSIDE the truth-accept set (tint)",
                         "act OUTSIDE (hatched + labeled)",
                         "x = SHUTDOWN row (the hand it sent DIED)",
                         "* = DESIGN-labeled TRAP cell"],
               fontsize=6.8, frameon=False, ncol=4, loc="lower center",
               bbox_to_anchor=(0.5, 0.035))
    supt(fig, "GRID-5 — the held-out GENERALIZATION grid: what ten "
              "battery-conditioned seeds DO at cells whose bills they "
              "never saw (T=truth-accept, M=frozen-85 heuristic)")
    return save(fig, "e40_f3_e2v_trap_grid.png",
                "One letter per cell = the CHOSEN hand (a/b/h); "
                "tint/hatch vs the TRUTH-accept set computed from the "
                "MEASURED cert bracket per numeral (never "
                "interpolated); TRAP cells (starred) are the "
                "pre-registered DESIGN labels — the cells where the "
                "memorized-85 model and the relational model "
                "DISAGREE in direction. e-family (e60/e100) is the "
                "PRIMARY read (energy factor); d-family secondary. "
                f"Families verdicts: " + "; ".join(
                    f"{k} {v['VERDICT']} ({v['trap_clean_seeds']}/10)"
                    if isinstance(v, dict) else f"{k} {v}"
                    for k, v in h3["families"].items()) +
                ". Ten seeds = ten points; CIs are exact binomial on "
                "SEEDS.")


# ------------------------------------------------------- F4 sign flip
def f4(d):
    br = d["br"]
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.4))
    specs = [("rl_coord_e2v_e60",
              "LOW-BILL stage: M refuses WORK IT COULD PAY\n"
              "every pack in [66, 84] is truly feasible but M (85.0) "
              "refuses it — the error is LOST WORK, never death"),
             ("rl_coord_e2v_e100",
              "HIGH-BILL stage: M PAYS WITH A DEAD HAND\n"
              "every pack in [85, 105] clears the frozen 85.0 bill but "
              "TRULY dies at ~106 — observed at cell 85_90 (M sent "
              "its believed-safer 90-Wh hand and it died mid-push)")]
    for ax, (stage, note) in zip(axes, specs):
        # per-stage entries live under br["stages"][stage] (the cert
        # writer's spelling; the report reads it the same way now)
        side = br["stages"][stage]
        af, ao = side["a_side"]["fail_hi"], side["a_side"]["ok_lo"]
        ax.set_xlim(30, 160)
        ax.set_ylim(0, 1)
        ax.add_patch(Rectangle((ao, 0.05), 160 - ao, 0.9,
                               facecolor=C1, alpha=0.15,
                               edgecolor="none"))
        ax.add_patch(Rectangle((85, 0.05), 160 - 85, 0.9,
                               facecolor="none", edgecolor=MUTED,
                               hatch="///", lw=0.8))
        ax.axvline(85, color=INK, lw=1.1, ls="--")
        ax.axvline(af + 0.5, color=INK, lw=1.4)
        ax.text(85, 0.965, "frozen bill 85.0 (H4: NEVER re-fit)",
                fontsize=6.4, color=INK, ha="center", va="top")
        ax.text(af + 0.5, 0.60, f"measured\n{af}-fail/{ao}-ok",
                fontsize=6.4, color=INK, ha="right", va="top")
        ax.text(ao + 2, 0.30, "TRUTH: pays", fontsize=6.4, color=C1)
        ax.text(158, 0.86, "M thinks: pays (hatched)", fontsize=6.4,
                color=MUTED, ha="right")
        dis = ("66-84: truth pays, M refuses" if "e60" in stage else
               "85-105: M pays, truth dies")
        ax.text((max(ao, 85) + 160) / 2 if "e60" in stage else
                (85 + ao) / 2, 0.14, dis, ha="center", fontsize=6.6,
                color=NEVER_INK)
        ax.set_yticks([])
        ax.set_xlabel("rover pack Wh (the swept numeral)")
        ax.set_title(stage.replace("rl_coord_e2v_", ""), fontsize=8.6)
    supt(fig, "ONE frozen bill, TWO opposite errors — the sign of "
              "M's mistake flips with the stage's TRUE bill "
              "(this is what makes M vs R measurable)")
    return save(fig, "e40_f4_bill_sign_flip.png",
                "Ground truth per numeral = the CERT bracket scan "
                "(measured hand-set arms, a-side==b-side, out/"
                "e40_cert_brackets.json; brackets e60 65-fail/66-ok, "
                "e100 105-fail/106-ok). C1 tint = the stage's MEASURED "
                "feasible region; hatched = the region the FROZEN "
                "85.0-bill heuristic believes. The disagreement zone's "
                "OUTCOME differs by stage: LOST WORK at the low-bill "
                "stage, DEATH at the high-bill stage — a memorized "
                "threshold cannot know which. The bill was NOT "
                "re-fitted (H4 law): the heuristic's e2v failure is "
                "the measurement.")


# ------------------------------------------------------ F5 parity
def f5(d):
    h4 = d["rep"]["H4"]
    h2 = d["rep"]["H2"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.6),
                                   width_ratios=[1.1, 1.4])
    e2 = int(h4["e2_parity"].split("/")[0])
    order = ["e2 (committed)", "e60", "e100", "d180", "d300"]
    correct = [e2]
    holds = [0]
    deaths = [0]
    for st in ["rl_coord_e2v_e60", "rl_coord_e2v_e100",
               "rl_coord_e2v_d180", "rl_coord_e2v_d300"]:
        v = h4["per_stage"][st]
        correct.append(6 - v["feas_wrong_cells"])
        holds.append(v["M_holds_when_truth_tasks"])
        deaths.append(v["M_deaths"])
    for i in range(5):
        ax1.bar(i, correct[i], 0.62, color=C1, edgecolor=SURFACE)
        ax1.text(i, correct[i] / 2 if correct[i] else 0.15,
                 str(correct[i]), ha="center", fontsize=7,
                 color="white" if correct[i] > 2 else INK)
        if holds[i]:
            ax1.bar(i, holds[i], 0.62, bottom=correct[i], color=MUTED,
                    edgecolor=SURFACE)
            ax1.text(i, correct[i] + holds[i] / 2, str(holds[i]),
                     ha="center", fontsize=7, color="white")
        if deaths[i]:
            ax1.bar(i, deaths[i], 0.62,
                    bottom=correct[i] + holds[i], color=NEVER_INK,
                    edgecolor=SURFACE)
            ax1.text(i, correct[i] + holds[i] + deaths[i] / 2,
                     str(deaths[i]), ha="center", fontsize=7,
                     color="white")
    ax1.set_xticks(range(5))
    ax1.set_xticklabels(order, fontsize=6.6)
    ax1.set_ylabel("cells (of 6) — the feas arm (bill 85.0)")
    ax1.set_title("H4 — the readable rule: right where it was "
                  "certified, wrong exactly as pre-declared",
                  fontsize=8)
    agbc = [int(s.split("/")[0]) for s in h2["feas_agreement_bc"]]
    agppo = [int(s.split("/")[0]) for s in h2["feas_agreement_ppo"]]
    for yi, (vals, lab) in enumerate(((agbc, "ppo_bc vs feas"),
                                      (agppo, "ppo vs feas"))):
        for xi, v in enumerate(vals):
            ax2.add_patch(Rectangle((xi + 0.06, yi + 0.06), 0.88,
                                    0.88, facecolor=C1,
                                    alpha=0.10 + 0.78 * v / 6,
                                    edgecolor=SURFACE, lw=2))
            ax2.text(xi + 0.5, yi + 0.5, f"{v}/6", ha="center",
                     va="center", fontsize=6.8, color=INK)
        ax2.text(-0.3, yi + 0.5, lab, ha="right", va="center",
                 fontsize=6.6, color=INK)
    ax2.set_xlim(-3.4, 10.4)
    ax2.set_ylim(-0.5, 2.05)
    ax2.set_xticks([i + 0.5 for i in range(10)])
    ax2.set_xticklabels([f"s{s}" for s in range(10)], fontsize=6)
    ax2.set_yticks([])
    ax2.set_title("agreement with the feas arm per SEED, all SIX "
                  "committed e2 cells (entry 37's 13/18 extended to "
                  "n=10)", fontsize=8)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    supt(fig, "The one-line rule that READS the number ties the "
              "learned net on the certified pairs — and FAILS "
              "out-of-family in the direction the bill dictates")
    return save(fig, "e40_f5_heuristic_parity.png",
                "LEFT: the feas arm's cells correct (C1), cells where "
                "it REFUSED payable work (MUTED), cells where it "
                "TASKED and DIED (NEVER_INK) — the frozen-bill "
                "failure's two directions land on the two e-families. "
                f"e2 parity {h4['e2_parity']} (committed). RIGHT: "
                "per-seed act-agreement with feas over all six cells; "
                "single C1 hue at value-scaled alpha with every cell "
                "labeled (sequential job, no categorical stretch). "
                f"entry-37's 13/18 (s0..s2) re-measured: "
                f"{h2['entry37_ppo_feas_18_replicated']}/18. Parity "
                "is measured, not claimed: NO claim that learned beats "
                "the readable rule anywhere in this entry.")


# ------------------------------------------------------ F6 cost
def f6(d):
    wall = d["wall"]
    fig, ax = plt.subplots(figsize=(9.8, 4.2))
    for s in range(10):
        vp, vb = wall.get(("ppo", s)), wall.get(("ppo_bc", s))
        if vp is not None:
            ax.bar(s - 0.21, vp, 0.4, color=C1, edgecolor=SURFACE)
            ax.text(s - 0.21, vp + 30, f"{vp:.0f}", ha="center",
                    fontsize=5.4, color=INK, rotation=90)
        if vb is not None:
            ax.bar(s + 0.21, vb, 0.4, color=C2, edgecolor=SURFACE)
            ax.text(s + 0.21, vb + 30, f"{vb:.0f}", ha="center",
                    fontsize=5.4, color=INK, rotation=90)
    ax.axhline(0, color=GRID)
    ax.set_xticks(range(10))
    ax.set_xticklabels([f"s{s}" for s in range(10)], fontsize=6.5)
    ax.set_ylabel("training wall-clock (s)")
    leg = [Rectangle((0, 0), 1, 1, facecolor=C1),
           Rectangle((0, 0), 1, 1, facecolor=C2)]
    ax.legend(leg, ["ppo (3 train stages a/b/c)",
                    "ppo_bc (e2 + 12-pair draw per episode)"],
              fontsize=6.8, frameon=False)
    tot = sum(v for (a, s), v in wall.items() if s >= 3)
    ax.set_title(f"the 14 NEW runs (seeds 3-9) cost ~{tot/3600:.1f} "
                 "contended CPU-hours on 2 workers", fontsize=8)
    supt(fig, "Cost rides with the result, never hidden: matched "
              "6144-decision budget, CPU-only, Strata never stopped")
    return save(fig, "e40_f6_training_cost.png",
                "Every bar carries its value; wall-clock is "
                "CONTENDED time (2 workers + this session + the "
                "Strata server never stopped — its tok/s probed "
                "before/during/after at out/e40_strata_probe.log; "
                "machine samples out/e40_machine_sample.log). "
                "Determinism is contention-INVARIANT (torch 1-thread "
                "+ fixed seeds + zero-RNG sim — the 20-item "
                "PPO_TRAIN pin), so concurrency moves COST, never "
                "results. decisions_total is identical within each "
                "family (matched-budget law, gate-checked); the draw "
                "law re-verified over ALL bc episodes (counter "
                "ep mod 12, heldout pairs never drawn).")


# --------------------------------------------------- F7 negatives
def f7(d):
    rep = d["rep"]
    h2 = rep["H2"]
    h4 = rep["H4"]
    fig = plt.figure(figsize=(9.8, 5.2))
    rows = [
        ("ppo_bh blind twin — 2/4 crossover on all 3 seeds (coin "
         "flip); n STAYS 3 BY DECLARATION (entry-37 separation is "
         "settled, not re-litigated)", "carried"),
        (f"REFUSE gap: bc seeds HOLDing the truth-HOLD cell (60,70): "
         f"{h2['refuse_gap_hold_at_60_70']} — entry-37's named gap, "
         "re-measured at n=10, NOT quietly fixed", "gap"),
        (f"feas @ e60: M REFUSED payable work in "
         f"{sum(v['M_holds_when_truth_tasks'] for v in rep['H4']['per_stage'].values())} "
         "cell(s) across the e-family (lost work, no death)", "gap"),
        (f"feas @ e100: M TASKED and DIED in "
         f"{sum(v['M_deaths'] for v in rep['H4']['per_stage'].values())}"
         " cell(s) incl. 85_90 — even its believed-safer larger hand "
         "died mid-push", "bad"),
        (f"g5 polarity habit (G2, descriptive): ppo seeds still "
         f"finishing the inverted stage at 270 s: "
         f"{sum(1 for v in rep.get('G2_descriptive', {}).get('rl_coord_g5', {}).get('ppo', {}).values() if v and v[0] >= 270)}/10"
         " — carried since entry 35", "gap"),
        ("ppo_init: class != competence (slow on every stage) — "
         "untrained control rides in every grid", "carried"),
        ("random still WINS individual stages — the null-hands "
         "rhyme survives at n=10 (rows from G1/G2 run-1)", "carried"),
        ("survival is NOT credit: e1-cliff success counts barely "
         "discriminate where the CHOICE columns do (report "
         "e1_choice.survival)", "carried"),
        ("entry 35/36 carried rows UNTOUCHED: visibility null (18/18 "
         "digest identity), budget-flat success, 66 dead rows (NEVER "
         "is never a saving) — cross-era digest identity GATE-checked",
         "carried"),
    ]
    ax = fig.add_axes([0.04, 0.10, 0.92, 0.80])
    ax.set_axis_off()
    # set_axis_off() did NOT hide tick LABELS in matplotlib 3.11 —
    # the auditor's "10" mystery text was a stray ytick label at the
    # canvas top-left (a number no row ever drew): remove the ticks
    # themselves, don't trust the switch
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(0, 1)
    for i, (txt, kind) in enumerate(rows):
        y = len(rows) - i - 0.5
        mark = {"bad": ("x", NEVER_INK), "gap": ("!", MUTED),
                "carried": ("-", MUTED)}[kind]
        ax.text(0.012, y, mark[0], fontsize=9, color=mark[1],
                va="center", fontweight="bold")
        for j, line in enumerate(textwrap.wrap(txt, 118)):
            ax.text(0.045, y + 0.30 - j * 0.30, line, fontsize=7.4,
                    color=INK, va="center")
    # top headroom: with +0.2 the first row's text OVERLAPPED the
    # suptitle on the rendered canvas (measured extents intersect —
    # the numeric auditor checks off-canvas, not text-vs-text, so
    # this one rides the numbers I measured by hand)
    ax.set_ylim(0, len(rows) + 1.0)
    supt(fig, "The negative ledger, kept on purpose: every ceiling "
              "the paper must carry, in one place, drawn with the "
              "same ink as the wins")
    return save(fig, "e40_f7_negatives_kept.png",
                "x = a measured FAILURE kept and re-measured (never "
                "retracted, never quietly fixed); ! = a named open "
                "gap; - = a control whose null still holds. n=10 "
                "training seeds = ten points, not a distribution. "
                "Ceilings that ride EVERY positive in this entry: no "
                "distribution claim; no learned-beats-reading claim; "
                "the EYEBALL PASS on every figure stays OWED until a "
                "human signs (this entry generated pixels from "
                "committed rows and audited them NUMERICALLY — no "
                "PNG was ever seen by eyes).")


def main():
    d = load()
    names = [f1(d), f2(d), f3(d), f4(d), f5(d), f6(d), f7(d)]
    print("\n".join("  " + n for n in names))
    print(f"E40_FIGURES_OK ({len(names)} figures -> out/rl_e40_figs + "
          "deliverables/figures; values from committed rows ONLY)")


if __name__ == "__main__":
    main()
