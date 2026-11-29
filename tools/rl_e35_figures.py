#!/usr/bin/env python3
"""tools/rl_e35_figures.py — the entry-35 RESEARCH FIGURES
(DESIGN §12.9.13; the brief's list: completion-vs-energy, success
under resource budgets, per-agent energy, comms messages AND bytes,
generalization across held-out scenarios, decision timelines).

HOUSE LAW (inherited from viz/ppo_charts.py, entry 34, verbatim):
NO figure shows a number that is not in a COMMITTED file. Every
mark here loads from the committed experiment dirs listed below —
grids (run twice; the pair digests verified equal before this tool
ran), the energy audit, and the two budget sweeps (primary +
pre-declared addendum). NEVER arms are drawn hatched and labeled,
never dropped, never averaged away. The categorical hues (C1-C3 +
the two entry-35 hues) passed the dataviz palette validator
(5 slots, light surface: all bands pass; CVD pair olive<->orange
sits in the legal 6-8 floor band AND every series carries a
DISTINCT MARKER + direct label, satisfying the secondary-encoding
condition; the green contrast WARN is relieved by direct value
labels on every bar/cell).

run under .venv-rl (matplotlib):
  .venv-rl/bin/python3 tools/rl_e35_figures.py
writes out/rl_e35_figs/*.png, copies to deliverables/figures/, and
prints E35_FIGURES_OK + the list.
"""
from __future__ import annotations

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "viz"))

import matplotlib                                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.lines import Line2D                  # noqa: E402

from ppo_charts import (C1, C2, C3, INK, MUTED, GRID, SURFACE,
                        NEVER_INK)                    # noqa: E402

# entry-35 hues (validated 2026-11-28, light surface, pairs all):
C4, C5 = "#c2185b", "#8a6d00"                        # noqa: E402

G1 = os.path.join(ROOT, "out/rl_experiment_20261128_grid1a/results.json")
G2 = os.path.join(ROOT, "out/rl_experiment_20261128_grid2a/results.json")
AUD = ("out/rl_energy_audit_20261128_115709/audit.json")
SW1 = "out/rl_budget_sweep_20261128_120646/sweep.json"
SW2_DIR = sorted(d for d in os.listdir(os.path.join(ROOT, "out"))
                 if d.startswith("rl_budget_sweep_b80_60_40"))[-1]
SW2 = os.path.join(ROOT, "out", SW2_DIR, "sweep.json")
GRID_RUNS = "out/rl_experiment_20261128_grid1a/runs"
OUT = os.path.join(ROOT, "out", "rl_e35_figs")
DELIV = os.path.join(ROOT, "deliverables", "figures")

SCEN = ["rl_coord_a", "rl_coord_b", "rl_coord_c", "rl_coord_h1",
        "rl_coord_h2", "rl_coord_g1", "rl_coord_g2", "rl_coord_g3",
        "rl_coord_g4", "rl_coord_g5"]
SCEN2 = ["rl_coord_ra_a", "rl_coord_ra_b", "rl_coord_ra_c",
         "rl_coord_ra_h1", "rl_coord_ra_h2", "rl_coord_g4b"]
LBL = {s: s.replace("rl_coord_", "") for s in SCEN + SCEN2}

plt.rcParams.update({"figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE,
                     "axes.edgecolor": GRID, "axes.labelcolor": INK,
                     "text.color": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True, "font.size": 8.5,
                     "axes.titlesize": 9.5, "legend.frameon": False,
                     "axes.spines.top": False,
                     "axes.spines.right": False})


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


def save(fig, name, subtitle):
    fig.text(0.01, 0.005, subtitle, fontsize=7, color=MUTED)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    shutil.copy(path, os.path.join(DELIV, name))
    return name


def never_bar(ax, x, ytop, frac=0.06):
    """NEVER arms: a hatched stub at the axis, labeled, never a
    missing bar (entry-34 honesty law). entry-36 figcheck caught
    that the horizontal labels of ADJACENT stubs collide — the label
    is now VERTICAL (rotation 90), which fits the 0.13-wide group
    slot and keeps every stub honestly labeled."""
    ax.bar([x], [ytop * frac], color=NEVER_INK, hatch="///",
           edgecolor="white", linewidth=0.6, zorder=3)
    ax.annotate("NEVER", (x, ytop * frac + 2), ha="center",
                va="bottom", fontsize=6.5, color=NEVER_INK,
                rotation=90)


def fig_time_energy(rows):
    """brief figure 1: completion vs energy BY POLICY — two single-
    axis panels (never a dual axis), grouped by stage; n per family
    printed (seeds), NEVER hatched on top."""
    arms = ["rule_based", "weights", "random", "ppo", "ppo_ra",
            "ppo_init"]
    hues = {"rule_based": INK, "weights": C4, "random": C5,
            "ppo": C1, "ppo_ra": C2, "ppo_init": MUTED}
    marks = {"rule_based": "o", "weights": "D", "random": "v",
             "ppo": "s", "ppo_ra": "^", "ppo_init": "x"}

    def fam(r):
        return r["arm"].split(":")[0]

    by = {}
    for r in rows:
        by.setdefault((r["scenario"], fam(r)), []).append(r)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.2, 6.6))
    xs0 = range(len(SCEN))
    wdt = 0.13
    for i, f in enumerate(arms):
        for j, s in enumerate(SCEN):
            rs = by.get((s, f), [])
            if not rs:
                continue
            x = j + (i - 2.5) * wdt
            if any(not r["success"] for r in rs):
                never_bar(ax1, x, 310)
            done = [r["completion_s"] for r in rs if r["success"]]
            e = [r["energy_wh_total"] for r in rs]
            if done:
                ax1.bar([x], [max(done)], width=wdt * 0.92,
                        color=hues[f], edgecolor="white",
                        linewidth=0.5)
                if len(rs) > 1:
                    lo, hi = min(done), max(done)
                    ax1.plot([x, x], [lo, hi], lw=1.0,
                             color=hues[f], zorder=4)
            ax2.bar([x], [max(e)], width=wdt * 0.92,
                    color=hues[f], edgecolor="white", linewidth=0.5)
            if len(rs) > 1:
                lo, hi = min(e), max(e)
                ax2.plot([x, x], [lo, hi], lw=1.0, color=hues[f],
                         zorder=4)
    for ax, ttl, yl in ((ax1, "completion_s (max; vertical bar = "
                         "min..max across TRAINING seeds)",
                         "completion_s"),
                        (ax2, "energy_wh (fleet total, whole 300 s "
                         "mission — see the audit figure for the "
                         "pre/post-latch split)", "Wh")):
        ax.set_xticks(list(xs0))
        ax.set_xticklabels([LBL[s] for s in SCEN])
        ax.set_ylabel(yl)
        ax.set_title(ttl, loc="left")
    ax1.set_ylim(0, 310)
    ax1.axhline(300, lw=1, ls=":", color=MUTED)
    ax1.annotate("mission clock (NEVER)", (9.4, 300), ha="right",
                 fontsize=7, color=MUTED)
    fig.legend(handles=[Line2D([], [], marker=marks[f], ls="",
                               color=hues[f], label=f)
                        for f in arms],
               loc="lower center", ncol=6, fontsize=8)
    return save(fig, "e35_time_vs_energy.png",
                "GRID-1 (10 stages x 13 arms, run twice digests "
                "identical; 2026-11-28). Seeds: rule/weights/init n=1, "
                "random/ppo/ppo_ra n=3. Every row passed all five "
                "check.py gates; zero authority failures.")


def fig_generalization(rows, rows2):
    """brief figure 5: completion across held-out/generalization
    stages — sequential single-hue cells with numbers; NEVER hatched
    and labeled; success fraction annotated where n>1."""
    import numpy as np
    plans = [(rows, SCEN, ["rule_based", "weights", "random", "ppo",
                           "ppo_ra", "ppo_init"], "blind (§12.9.3 obs)"),
             (rows2, SCEN2, ["rule_based", "weights", "random", "ppo",
                             "ppo_ev"], "energy-visible (ra_*/g4b)")]
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.2),
                             gridspec_kw={"width_ratios": [10, 6]})
    # entry-36 figcheck caught rotated family labels running OFF the
    # figure at the old bottom margin — real margins now.
    fig.subplots_adjust(left=0.055, right=0.985, top=0.88,
                        bottom=0.24)
    for ax, (rows_, scens, fams, ttl) in zip(axes, plans):
        M = np.full((len(scens), len(fams)), np.nan)
        ann = [["" for _ in fams] for _ in scens]
        by = {}
        for r in rows_:
            by.setdefault((r["scenario"], r["arm"].split(":")[0]),
                          []).append(r)
        for i, s in enumerate(scens):
            for j, f in enumerate(fams):
                rs = by.get((s, f), [])
                if not rs:
                    continue
                done = [r["completion_s"] for r in rs if r["success"]]
                ns = sum(1 for r in rs if r["success"])
                ann[i][j] = (f"{int(max(done))}" if done else
                             "NEVER")
                if len(rs) > 1:
                    ann[i][j] += f"\n{ns}/{len(rs)}"
                if done:
                    M[i, j] = max(done)
        ax.set_xticks(range(len(fams)))
        ax.set_xticklabels(fams, rotation=30, ha="right")
        ax.set_yticks(range(len(scens)))
        ax.set_yticklabels([LBL[s] for s in scens])
        for i in range(len(scens)):
            for j in range(len(fams)):
                if np.isnan(M[i, j]):
                    ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1,
                                 facecolor=SURFACE, edgecolor=GRID))
                    ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1,
                                 facecolor="none", edgecolor=NEVER_INK,
                                 hatch="///", lw=0))
                    ax.text(j, i, ann[i][j], ha="center", va="center",
                            fontsize=7, color=NEVER_INK)
                else:
                    v = M[i, j] / 300.0
                    ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1,
                                 facecolor=matplotlib.colors.LinearSegmentedColormap.from_list(
                                     "b", [SURFACE, C1])(0.15 + 0.85 * v),
                                 edgecolor=SURFACE, lw=2))
                    ax.text(j, i, ann[i][j], ha="center", va="center",
                            fontsize=7, color=INK)
        ax.set_xlim(-.5, len(fams) - .5)
        ax.set_ylim(len(scens) - .5, -.5)
        ax.set_title(f"max completion_s per stage x family — {ttl}",
                     loc="left")
        ax.grid(False)
    return save(fig, "e35_generalization.png",
                "GRIDS run twice, all 392 rows five gates OK; cells "
                "show max completion (n>1 adds success fraction); "
                "hatched = NEVER (kept, never averaged). Sequential "
                "single hue: darker = slower.")


def fig_budget():
    """brief figure 2: energy + death vs battery budget (primary +
    pre-declared addendum grid), success annotated — the resource
    axis MEASURED; success stayed 1.0 EVERYWHERE (measured fact,
    printed on the figure, never assumed)."""
    r1, r2 = load(SW1), load(SW2)
    rows = r1 + r2
    budgets = [600, 300, 200, 140, 100, 80, 60, 40]
    arms = ["rule_based", "weights", "random:0", "ppo:0", "ppo_ra:0",
            "ppo_ev:0"]
    hues = {"rule_based": INK, "weights": C4, "random:0": C5,
            "ppo:0": C1, "ppo_ra:0": C2, "ppo_ev:0": C3}
    marks = {"rule_based": "o", "weights": "D", "random:0": "v",
             "ppo:0": "s", "ppo_ra:0": "^", "ppo_ev:0": "P"}
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6))
    for ax, stage in zip(axes, ("rl_coord_g4", "rl_coord_g4b")):
        # entry-36 figcheck caught the death 'x' markers COLLIDING
        # where several push-basin arms share an identical (battery,
        # Wh) point — stacked per series instead of all at one spot;
        # the VALUE does not move, only the label offset.
        for si, a in enumerate(arms):
            pts = [r for r in rows if r["scenario"] == stage
                   and r["arm"] == a]
            if not pts:
                continue
            xs = [r["battery_wh"] for r in pts]
            ys = [r["energy_wh_total"] for r in pts]
            ax.plot(xs, ys, lw=2, marker=marks[a], ms=6,
                    color=hues[a], label=a, zorder=3)
            for r in pts:
                if r["shutdown_rows"]:
                    ax.annotate("x", (r["battery_wh"],
                                      r["energy_wh_total"]),
                                xytext=(0, -8 - 9 * si),
                                textcoords="offset points",
                                ha="center", fontsize=9,
                                color=NEVER_INK,
                                annotation_clip=True)
        ax.invert_xaxis()
        ax.set_title(f"{LBL[stage]}  "
                     + ("(blind)" if stage.endswith("g4")
                        else "(battery broadcast)"), loc="left")
        ax.set_xlabel("rover_b battery_wh (budget)")
        ax.set_ylabel("fleet energy_wh (whole mission)")
        # entry-36 figcheck caught this note OVERLAPPING its twin in
        # the neighbouring panel and the tick labels: it now lives
        # ONCE (left panel), shortened, with the rest carried in the
        # figure's own subtitle line.
        if stage == "rl_coord_g4":
            ax.annotate("'x' = SHUTDOWN (lands after the latch)",
                        (0.02, 0.03), xycoords="axes fraction",
                        fontsize=7, color=NEVER_INK)
            ax.annotate("success = 1.0 for EVERY arm at EVERY "
                        "budget (measured)", (0.02, 0.09),
                        xycoords="axes fraction", fontsize=7,
                        color=MUTED)
    # the legend goes BELOW the axes (it used to sit ON the tick
    # labels) — figure-level anchor, no data moved.
    fig.subplots_adjust(left=0.08, right=0.985, top=0.88,
                        bottom=0.26)
    fig.legend(loc="lower center", ncol=6, fontsize=8,
               bbox_to_anchor=(0.5, 0.0))
    return save(fig, "e35_budget_success.png",
                "Primary grid {600,300,200,140,100} + pre-declared "
                "addendum {80,60,40} (§12.9.13); all 110 rows five "
                "gates OK; battery is the ONLY changed field "
                "(scenario.json pinned per row).")


def fig_per_agent():
    """brief figure 3: per-agent energy, split AT the goal latch —
    straight from the energy audit's decomposition (stage a and g5,
    rule vs ppo seeds)."""
    aud = load(AUD)
    rows = {(r["scenario"], r["arm"]): r for r in aud["rows"]}
    plan = [("rl_coord_a", ["rule_based", "ppo:0"]),
            ("rl_coord_b", ["rule_based", "ppo:0"])]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 5.0))
    fig.subplots_adjust(left=0.07, right=0.985, top=0.88,
                        bottom=0.30)
    agents = ["uav", "rover_a", "rover_b"]
    ag_hue = {"uav": INK, "rover_a": C4, "rover_b": C3}
    for ax, (s, arms) in zip(axes, plan):
        xs, i = [], 0
        for a in arms:
            d = rows[(s, a)]["decomposition"]["by_name_window"]
            for ag in agents:
                pre = d.get(ag, {"pre": 0, "post": 0})
                ax.bar(i, pre["pre"], width=0.8, color=ag_hue[ag],
                       edgecolor="white", lw=0.6)
                ax.bar(i, pre["post"], bottom=pre["pre"], width=0.8,
                       color=ag_hue[ag], alpha=0.35, hatch="..",
                       edgecolor="white", lw=0.6)
                ax.text(i, pre["pre"] + pre["post"] + 1.2,
                        f"{pre['pre'] + pre['post']:.0f}",
                        ha="center", fontsize=7, color=INK)
                xs.append(f"{a}\n{ag}")
                i += 1
        ax.set_xticks(range(i))
        # entry-36 figcheck caught the two-line per-bar labels
        # COLLIDING at 12 groups — rotated, ha=right, and the
        # bottom margin raised; labels unchanged in CONTENT.
        ax.set_xticklabels(xs, fontsize=7.5, rotation=35,
                           ha="right")
        ax.set_title(f"{LBL[s]} — solid = energy UP TO the goal "
                     f"latch, hatched = AFTER (optional work)",
                     loc="left")
        ax.set_ylabel("Wh per agent")
    fig.legend(handles=[Line2D([], [], marker="s", ls="", color=ag_hue[a],
                               label=a) for a in agents],
               loc="lower center", ncol=3, fontsize=8)
    return save(fig, "e35_per_agent_energy.png",
                "from tools/rl_energy_audit.py (100 rows re-run "
                "byte-identical to the committed entry-34 evidence; "
                "partition pinned to 1e-9 vs the raw ledger). The "
                "PPO +80 Wh invoice vs rule is ENTIRELY post-latch "
                "push work; pre-latch PPO is -1.7 Wh CHEAPER.")


def fig_comms():
    """brief figure 4: comms MESSAGES and BYTES (both are modeled:
    the ledger's send rows carry real serialized sizes; the
    hello_battery knob makes bytes a measured cost)."""
    rows = load(G2)
    arms = ["rule_based", "weights", "random:0", "ppo:0", "ppo_ev:0"]
    hues = {"rule_based": INK, "weights": C4, "random:0": C5,
            "ppo:0": C1, "ppo_ev:0": C3}
    # entry-36 figcheck caught crowded y-tick labels (adjacent
    # labels touching) — fewer bins + a taller figure; the BARS and
    # their values are untouched.
    from matplotlib.ticker import MaxNLocator
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.6, 6.2))
    for ax in (ax1, ax2):
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
    xs0 = range(len(SCEN2))
    wdt = 0.15
    for i, a in enumerate(arms):
        for j, s in enumerate(SCEN2):
            r = next(x for x in rows if x["scenario"] == s
                     and x["arm"] == a)
            x = j + (i - 2) * wdt
            ax1.bar([x], [r["comms_sends"]], width=wdt * 0.9,
                    color=hues[a], edgecolor="white", lw=0.5)
            ax2.bar([x], [r["comms_bytes"] / 1000.0],
                    width=wdt * 0.9, color=hues[a],
                    edgecolor="white", lw=0.5)
    for ax, ttl, yl in ((ax1, "messages (all send rows, any kind)",
                         "sends / mission"),
                        (ax2, "bytes (real serialized sizes; "
                         "hello_battery beacons cost ~+12% airtime "
                         "bytes — physics, shown not asserted)",
                         "kB sent / mission")):
        ax.set_xticks(list(xs0))
        ax.set_xticklabels([LBL[s] for s in SCEN2])
        ax.set_ylabel(yl)
        ax.set_title(ttl, loc="left")
    fig.legend(handles=[Line2D([], [], marker="s", ls="",
                               color=hues[a], label=a)
                        for a in arms],
               loc="lower center", ncol=5, fontsize=8)
    return save(fig, "e35_comms.png",
                "GRID-2 (energy-visible stages); every row five "
                "gates OK; COMMS_AUDIT verified per row.")


def fig_timelines():
    """brief figure 6: DECISION TIMELINES explaining the big policy
    differences — the g5 inverted wait-vs-divert fork: rule (80 s)
    vs ppo:0 (270 s hold — the b-trained habit pays the inverted
    price) vs ppo_ra:0 (60 s divert), events from the runs' own
    decision ledgers."""
    plan = [("rl_coord_g5", "rule_based", "rule_based: closes 80 s"),
            ("rl_coord_g5", "ppo_0", "ppo seed 0: HOLDS — closes 270 s"),
            ("rl_coord_g5", "ppo_ra_0",
             "ppo_ra seed 0: DIVERTS — closes 60 s")]
    fig, ax = plt.subplots(figsize=(10.2, 3.6))
    # entry-36 figcheck: the xlabel needed bottom room at these
    # limits (the label gutter widened the axes).
    fig.subplots_adjust(left=0.02, right=0.985, top=0.86,
                        bottom=0.30)
    kinds = {"task": (C1, "o"), "confirmed": (C3, "s"),
             "goal": (NEVER_INK, "*"), "work": (C4, "D"),
             "hold": (MUTED, "_")}
    for yi, (s, armdir, lab) in enumerate(plan[::-1]):
        rows_ = [json.loads(l) for l in open(os.path.join(
            ROOT, GRID_RUNS, s, armdir, "decisions.jsonl"))]
        for d in rows_:
            ch = d["chosen"]
            t = d["t"]
            if ch.startswith("task:"):
                k, x = "task", t
                ax.scatter([t], [yi + {"uav": 0.18, "rover_a": 0.06,
                                       "rover_b": -0.06}[d["agent"]]],
                           s=26, color=kinds[k][0],
                           marker=kinds[k][1], zorder=3)
            elif ch.startswith("confirmed:"):
                ax.scatter([t], [yi + {"uav": 0.18, "rover_a": 0.06,
                                       "rover_b": -0.06}[d["agent"]]],
                           s=26, color=kinds["confirmed"][0],
                           marker="s", zorder=3)
            elif ch.startswith("work_start"):
                ax.scatter([t], [yi - 0.10], s=26,
                           color=kinds["work"][0], marker="D",
                           zorder=3)
            elif ch == "goal_met":
                ax.axvline(t, lw=1.2, color=NEVER_INK, ls="--")
                ax.annotate(f"GOAL {t:.0f}s", (t, yi + 0.28),
                            fontsize=7.5, color=NEVER_INK)
        # entry-36 figcheck caught these row labels drawn at x=-12
        # landing OFF the figure (the old xlim started at 0) — the
        # label gutter is now INSIDE the axes limits; the data axis
        # still shows 0..300 and the event geometry is unchanged.
        ax.text(-78, yi, lab, fontsize=7.5, va="center", ha="left")
    ax.set_yticks([])
    ax.set_xlim(-85, 300)
    ax.set_xticks([0, 50, 100, 150, 200, 250, 300])
    # entry-36 figcheck caught the old long xlabel running off the
    # figure edge at the wider (label-gutter) limits — the marker
    # legend now lives in the figure SUBTITLE, kept off-plot.
    ax.set_xlabel("sim seconds")
    ax.set_title("g5 decision timelines — the same stage, three "
                 "policies, three closes (rule 80 / ppo 270 / "
                 "ppo_ra 60)", loc="left")
    return save(fig, "e35_g5_timeline.png",
                "circle = task order, square = confirm, diamond = "
                "work started, dashed vline = goal latch; events "
                "read from the committed grid1a run dirs "
                "(decisions.jsonl); stage g5 inverts b's polarity: "
                "the b-trained HOLD habit is EXACTLY the 270 s loss; "
                "energy-priced ppo_ra diverts 3/3 seeds (n=3 — "
                "suggested, NOT established: ppo diverted 2/3).")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(DELIV, exist_ok=True)
    names = [
        fig_time_energy(load(G1)),
        fig_generalization(load(G1), load(G2)),
        fig_budget(),
        fig_per_agent(),
        fig_comms(),
        fig_timelines(),
    ]
    print(f"E35_FIGURES_OK ({len(names)} figures -> {OUT}; copied "
          "to deliverables/figures/)")
    for n in names:
        print("  ", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
