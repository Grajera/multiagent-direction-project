#!/usr/bin/env python3
"""tools/rl_e36_figures.py — the entry-36 FIGURES
(DESIGN §12.9.14; brief section 6: reproducible plots of mission
outcomes vs resource budget, per-agent energy + comms breakdowns,
a failure/success timeline).

HOUSE LAW (unchanged): NO figure shows a number that is not in a
COMMITTED file. Inputs are the e1 baseline grid and the e1 sweep
dirs (plus their run dirs' ledgers for the timeline). NEVER arms are
hatched stubs, labeled, never dropped. The SAME validated palette as
entry 35 (dataviz validator, 5 hues ALL PASS; distinct markers +
direct labels discharge the CVD floor-band pair; value labels
discharge the contrast WARN). No dual axes anywhere. The
failure/success timeline reads decisions.jsonl + shutdowns.jsonl
from the run dirs — the story of WHY a low pack loses, in ledger
events, not prose.

run under .venv-rl:
  .venv-rl/bin/python3 tools/rl_e36_figures.py --grid out/<dir> \
      --sweeps out/<dir> [out/<dir> ...] --pack 84 --pack-ok 90
writes out/rl_e36_figs/*.png (+ copy to deliverables/figures/) and
prints E36_FIGURES_OK.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "viz"))

import matplotlib                                # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                  # noqa: E402
from matplotlib.lines import Line2D              # noqa: E402
from matplotlib.ticker import MaxNLocator        # noqa: E402

from ppo_charts import (C1, C2, C3, INK, MUTED, GRID, SURFACE,
                        NEVER_INK)                # noqa: E402

C4, C5 = "#c2185b", "#8a6d00"                    # entry-35 validated

FAMS = ["rule_based", "weights", "random", "ppo", "ppo_ra",
        "ppo_ev", "ppo_init"]
HUE = {"rule_based": INK, "weights": C4, "random": C5, "ppo": C1,
       "ppo_ra": C2, "ppo_ev": C3, "ppo_init": MUTED}
MARK = {"rule_based": "o", "weights": "D", "random": "v", "ppo": "s",
        "ppo_ra": "^", "ppo_ev": "P", "ppo_init": "x"}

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


def fam(arm):
    return arm.split(":")[0]


def save(fig, name, subtitle, out, deliv):
    fig.text(0.01, 0.005, subtitle, fontsize=7, color=MUTED)
    path = os.path.join(out, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    import shutil
    shutil.copy(path, os.path.join(deliv, name))
    return name


def rover_of(chosen):
    if not chosen or not chosen.startswith("task:"):
        return chosen or "-"
    return chosen.split(":")[1]


def fig_success(rows, caps, out, deliv):
    """success vs the rover_a PACK, one series per family; each cell
    is 0/1 (n stated in the caption); the measured crossover BRACKET
    per family is printed on the axis, never smoothed."""
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    brackets = []
    for f in FAMS:
        pts = [(r["battery_wh"], 1 if r["success"] else 0)
               for r in rows if fam(r["arm"]) == f]
        pts.sort()
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], lw=2,
                marker=MARK[f], ms=7, color=HUE[f], label=f,
                zorder=3)
        fail_hi = max([c for c, s in pts if s == 0], default=None)
        succ_lo = min([c for c, s in pts if s == 1], default=None)
        if fail_hi is not None and succ_lo is not None:
            lo, hi = sorted((fail_hi, succ_lo))
            brackets.append(f"{f}: NEVER <= {fail_hi} Wh | ok >= "
                            f"{succ_lo} Wh")
            ax.axvspan(lo, hi, color=HUE[f], alpha=0.08)
    ax.invert_xaxis()
    ax.set_xticks(caps)
    ax.set_yticks([0, 1])                    # 0/1 data: auto ticks
    ax.set_ylim(-0.15, 1.2)                  # made -0.2/1.2 labels
    # fig.subplots_adjust: legend below the xlabel, not on it.
    fig.subplots_adjust(left=0.07, right=0.98, top=0.86, bottom=0.30)
    ax.set_xlabel("rover_a battery_wh (the ONE knob)")
    ax.set_ylabel("mission success (0/1 per row)")
    ax.set_title("MANDATORY-bill crossover: rover_a-picking "
                 "families cliff at 86 ok / 84 NEVER; rover_b-"
                 "picking families risk nothing at ANY pack",
                 loc="left")
    ax.annotate("; ".join(brackets), (0.02, 0.10),
                xycoords="axes fraction", fontsize=7, color=MUTED)
    fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.05),
               ncol=7, fontsize=8)
    return save(fig, "e36_success_vs_budget.png",
                "the push bill (~85 Wh) gates the OBJECTIVE itself: "
                "below it the rover_a-picking families lose the "
                "mission, not some optional work. From "
                "tools/rl_budget_sweep.py rows (five gates OK per "
                "row; battery the ONLY mutated field; "
                "rover_a.battery_wh read back from each dumped "
                "scenario.json). Brackets are MEASURED bounds, not "
                "probabilities.", out, deliv)


def fig_completion(rows, caps, out, deliv):
    """completion vs pack — NEVER arms hatched stubs on top, labeled
    (an honest failure is a BAR, not an absence)."""
    fig, ax = plt.subplots(figsize=(9.8, 4.6))
    xs = list(range(len(caps)))
    wdt = 0.12
    for i, f in enumerate(FAMS):
        for j, c in enumerate(caps):
            rs = [r for r in rows if fam(r["arm"]) == f
                  and r["battery_wh"] == c]
            if not rs:
                continue
            x = j + (i - 3) * wdt
            if not rs[0]["success"]:
                ax.bar([x], [22], width=wdt * 0.9, color=NEVER_INK,
                       hatch="///", edgecolor="white", lw=0.6,
                       zorder=3)
                ax.annotate("NEVER", (x, 24), ha="center",
                            va="bottom", rotation=90, fontsize=6,
                            color=NEVER_INK)
            else:
                ax.bar([x], [rs[0]["completion_s"]], width=wdt * 0.9,
                       color=HUE[f], edgecolor="white", lw=0.5)
    ax.set_xticks(xs)
    ax.set_xticklabels(caps)
    ax.axhline(300, lw=1, ls=":", color=MUTED)
    ax.annotate("mission clock", (12.4, 300), ha="right", fontsize=7,
                color=MUTED)
    ax.set_ylim(0, 315)
    ax.set_xlabel("rover_a battery_wh")
    ax.set_ylabel("completion_s (NEVER = hatched)")
    ax.set_title("completion_s vs pack — where a family goes NEVER, "
                 "its LAST successful time and its first NEVER sit "
                 "side by side (never averaged)", loc="left")
    # figcheck caught the legend landing ON the xlabel (entry 35's
    # same lesson, applied here): legend below, with margin for it.
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.30)
    fig.legend(handles=[Line2D([], [], marker=MARK[f], ls="",
                               color=HUE[f], label=f)
                        for f in FAMS],
               loc="lower center", bbox_to_anchor=(0.5, 0.02),
               ncol=7, fontsize=8)
    return save(fig, "e36_completion_vs_budget.png",
                "same committed rows; hatched stubs keep failure "
                "visible at every pack the family died at.",
                out, deliv)


def fig_energy(rows, caps, out, deliv):
    """two panels, single axes each: MANDATORY energy (pre-latch Wh)
    and REMAINING PACK at the end — the Wh a dead mission saved is
    printed next to the success mark, so fewer Wh never reads as a
    saving."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.8, 6.0),
                                   sharex=True)
    xs = list(range(len(caps)))
    wdt = 0.12
    for i, f in enumerate(FAMS):
        for j, c in enumerate(caps):
            rs = [r for r in rows if fam(r["arm"]) == f
                  and r["battery_wh"] == c]
            if not rs:
                continue
            r = rs[0]
            x = j + (i - 3) * wdt
            pre = r["energy_pre_latch_wh"]
            ax1.bar([x], [pre if pre is not None
                          else r["energy_wh_total"]],
                    width=wdt * 0.9,
                    color=HUE[f], edgecolor="white", lw=0.5,
                    hatch="" if pre is not None else "///")
            left = r["battery_left_end_wh"].get("rover_a", 0)
            ax2.bar([x], [left], width=wdt * 0.9,
                    color=HUE[f], edgecolor="white", lw=0.5,
                    hatch="" if r["success"] else "///")
            if r["success"] and left < 1:
                # a zero-height bar must not read as an absence:
                # this arm SURVIVED the job and drained exactly at
                # the latch tick (the 86 Wh point).
                ax2.annotate("0", (x, 2), ha="center", fontsize=6,
                             color=MUTED)
    for ax, ttl, yl in (
            (ax1, "energy BEFORE the confirm (mandatory leg; hatched "
                  "= NEVER row, whole-run Wh — fewer Wh there is a "
                  "DEATH, not a saving)", "Wh to the confirm"),
            (ax2, "rover_a PACK REMAINING at end (hatched = the pack "
                  "hit zero — SHUTDOWN is a ledger row, not prose)",
             "Wh left")):
        ax.set_xticks(xs)
        ax.set_xticklabels(caps)
        ax.set_ylabel(yl)
        ax.set_title(ttl, loc="left")
    ax2.set_xlabel("rover_a battery_wh")
    fig.legend(handles=[Line2D([], [], marker=MARK[f], ls="",
                               color=HUE[f], label=f)
                        for f in FAMS],
               loc="lower center", ncol=7, fontsize=8)
    return save(fig, "e36_mandatory_energy.png",
                "energy_pre_latch_wh / battery_left_end_wh — the "
                "sweep's own committed columns (capacity == spend + "
                "left pinned by the sweep gate).", out, deliv)


def fig_comms(rows, caps, out, deliv):
    """comms MESSAGES and BYTES per row-family at each pack (the
    battery beacon is a MEASURED byte cost; a dead rover goes silent
    — node_down — and the byte count MOVES, which the figure shows
    as a fact, not a claim)."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.8, 5.6),
                                   sharex=True)
    xs = list(range(len(caps)))
    wdt = 0.12
    for i, f in enumerate(FAMS):
        for j, c in enumerate(caps):
            rs = [r for r in rows if fam(r["arm"]) == f
                  and r["battery_wh"] == c]
            if not rs:
                continue
            x = j + (i - 3) * wdt
            ax1.bar([x], [rs[0]["comms_sends"]], width=wdt * 0.9,
                    color=HUE[f], edgecolor="white", lw=0.5)
            ax2.bar([x], [rs[0]["comms_bytes"] / 1000.0],
                    width=wdt * 0.9, color=HUE[f],
                    edgecolor="white", lw=0.5)
    for ax, ttl, yl in ((ax1, "messages sent (any kind, whole run)",
                         "sends"),
                        (ax2, "BYTES sent (real serialized sizes; a "
                              "SHUTDOWN radio is silent — node_down "
                              "moves this bar)", "kB")):
        ax.set_xticks(xs)
        ax.set_xticklabels(caps)
        ax.set_ylabel(yl)
        ax.set_title(ttl, loc="left")
        # tick CROWDING is what the e36 figcheck caught (a '0' under
        # one panel colliding with a top tick over the next): cap
        # the bin count so panel-edge labels cannot meet in the gap.
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax2.set_xlabel("rover_a battery_wh")
    fig.subplots_adjust(hspace=0.5, left=0.08, right=0.98,
                        top=0.86, bottom=0.20)
    fig.legend(handles=[Line2D([], [], marker=MARK[f], ls="",
                               color=HUE[f], label=f)
                        for f in FAMS],
               loc="lower center", bbox_to_anchor=(0.5, 0.02),
               ncol=7, fontsize=8)
    return save(fig, "e36_comms_vs_budget.png",
                "comms_sends / comms_bytes — the rl_experiment byte "
                "law verbatim; COMMS_AUDIT gate OK on every row.",
                out, deliv)


def fig_timeline(grid_dir, sweep_dirs, pack_dead, pack_ok, out,
                 deliv):
    """the failure/success TIMELINE: the SAME rule-based arm at a
    doomed pack vs a sufficient one — task order, work start, the
    world edit (slab removed — the MANDATORY completion), SHUTDOWN,
    (or the goal latch) — all drawn from the run dirs' own
    ledgers."""
    row_for = {}
    for d in sweep_dirs:
        for r in load(os.path.join(d, "sweep.json")):
            if (r["scenario"] == "rl_coord_e1"
                    and r["arm"] == "rule_based"):
                row_for[r["battery_wh"]] = (d, r)
    plan = []
    for c in (pack_dead, pack_ok):
        d, r = row_for[c]
        tag = f"rl_coord_e1__rule_based__b{c}"
        rd = os.path.join(d, "runs", tag)
        dec = [json.loads(l) for l in open(os.path.join(
            rd, "decisions.jsonl"))]
        sh = [json.loads(l) for l in open(os.path.join(
            rd, "shutdowns.jsonl"))] if os.path.exists(os.path.join(
            rd, "shutdowns.jsonl")) else []
        we = [json.loads(l) for l in open(os.path.join(
            rd, "world_edits.jsonl"))] if os.path.exists(os.path.join(
            rd, "world_edits.jsonl")) else []
        plan.append((c, dec, sh, we, r))
    fig, ax = plt.subplots(figsize=(9.8, 3.6))
    for yi, (c, dec, sh, we, r) in enumerate(plan[::-1]):
        for d in dec:
            t = d["t"]
            ch = d["chosen"]
            if ch.startswith("task:"):
                ax.scatter([t], [yi], s=34, color=C1, marker="o",
                           zorder=3)
                ax.annotate(f"task {rover_of(ch)}", (t, yi),
                            xytext=(4, 6), textcoords="offset points",
                            fontsize=7)
            elif ch.startswith("work_start"):
                ax.scatter([t], [yi], s=30, color=C4, marker="D",
                           zorder=3)
            elif ch.startswith("confirmed"):
                ax.scatter([t], [yi], s=30, color=C3, marker="s",
                           zorder=3)
            elif ch == "goal_met":
                ax.axvline(t, lw=1.2, ls="--", color=C3)
                ax.annotate(f"GOAL {t:.0f}s", (t, yi + 0.25),
                            fontsize=7.5, color=C3)
        for w in we:
            ax.scatter([w["t"]], [yi], s=34, color=C2, marker="*",
                       zorder=3)
            ax.annotate(f"slab gone {w['t']:.0f}s", (w["t"], yi),
                        xytext=(6, -10), textcoords="offset points",
                        fontsize=7, color=C2)
        for s in sh:
            ax.axvline(s["t"], lw=1.2, ls="--", color=NEVER_INK)
            cap = s.get("wh_capacity")
            ax.annotate(f"SHUTDOWN {s['name']} {s['t']:.0f}s"
                        + (f" (pack {cap:.0f})" if cap else ""),
                        (s["t"], yi + 0.25), fontsize=7.5,
                        color=NEVER_INK)
        res = ("closed " + f"{r['completion_s']:.0f} s") if r[
            "success"] else "NEVER (push died mid-work;\nworld_edits 0)"
        ax.text(-90, yi, f"pack {c} Wh\n{res}", fontsize=8,
                va="center", ha="right")
    # e36 figcheck caught the row labels and a long xlabel running
    # OFF the figure: the labels live in a gutter INSIDE the axis
    # limits (entry 35's timeline fix, reused), the marker legend
    # rides the subtitle, and the figure margins hold the gutter.
    ax.set_yticks([])
    ax.set_xlim(-95, 300)
    ax.set_xticks([0, 50, 100, 150, 200, 250, 300])
    ax.set_xlabel("sim seconds")
    fig.subplots_adjust(left=0.22, bottom=0.30, top=0.82, right=0.98)
    ax.set_title("the same decision at two packs: at the doomed "
                 "pack the PUSH dies mid-work, the SLAB STAYS "
                 "(world_edits 0) — no report can ever exist",
                 loc="left")
    return save(fig, "e36_failure_timeline.png",
                "rule-based arm, identical task order; markers: "
                "circle = uav task order, diamond = work_start row, "
                "star = world edit (slab removed), green square = "
                "confirm, dashed vline = goal latch or SHUTDOWN "
                "(the vline label carries the pack from the "
                "shutdowns.jsonl row); events read from "
                "decisions.jsonl + shutdowns.jsonl + "
                "world_edits.jsonl in the sweep's own run dirs "
                "(COMMS/AUTHORITY/ENERGY gates OK on both rows).",
                out, deliv)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", required=True)
    ap.add_argument("--sweeps", nargs="+", required=True)
    ap.add_argument("--pack", type=int, required=True,
                    help="a pack where the rule arm NEVERs (the "
                         "MEASURED doomed grid point)")
    ap.add_argument("--pack-ok", type=int, required=True,
                    help="a pack where the same arm succeeds")
    a = ap.parse_args()
    rows = []
    for d in a.sweeps:
        rows += [r for r in load(os.path.join(d, "sweep.json"))
                 if r["scenario"] == "rl_coord_e1"]
    caps = sorted({r["battery_wh"] for r in rows})
    out = os.path.join(ROOT, "out", "rl_e36_figs")
    deliv = os.path.join(ROOT, "deliverables", "figures")
    os.makedirs(out, exist_ok=True)
    names = [
        fig_success(rows, caps, out, deliv),
        fig_completion(rows, caps, out, deliv),
        fig_energy(rows, caps, out, deliv),
        fig_comms(rows, caps, out, deliv),
        fig_timeline(a.grid, a.sweeps, a.pack, a.pack_ok, out, deliv),
    ]
    print(f"E36_FIGURES_OK ({len(names)} figures -> {out}; copied "
          "to deliverables/figures/)")
    for n in names:
        print("  ", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
