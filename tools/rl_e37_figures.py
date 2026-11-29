#!/usr/bin/env python3
"""tools/rl_e37_figures.py — the entry-37 FIGURES
(DESIGN §12.9.15 part 7; the brief's deliverable plots: battery
level vs SELECTED agent, choice per family per pair, success cells,
energy/remaining with dead rows hatched, the beacon's comms cost,
training curves bc vs bh, and the DECISION TIMELINE showing the
legitimate task-allocation CHANGE).

HOUSE LAW (unchanged since entry 35): NO figure shows a number that
is not in a COMMITTED file. Inputs are the three grid dirs (run 1;
run 2 is digest-identical — the report pins that), the ENTRY-36
committed e1 sweep dirs for the old-family CONTEXT rows (READ, not
re-run), the committed checkpoint curves, and the grid run dirs'
decisions/shutdowns/world_edits ledgers for the timeline.

Palette: the entry-35/36 VALIDATED set (dataviz validator: the 5
hues C1..C5 ALL PASS; subsets used per figure are re-listed in
tools/rl_e37_figcheck.py against the same evidence). Entity hues
are FIXED (color follows the entity, never its rank):
    ppo_bc C1 | ppo_bh C2 | feas C3 | fixed_a C4 | fixed_b C5 |
    rule_based/inline INK (house precedent) | old families as
    CONTEXT = MUTED (neutral gray, not a categorical slot) |
    random: C3 ONLY in the comms figure, which never contains feas
    (recorded so the shared hex cannot be read as one entity).
NEVER cells/stubs are HATCHED and LABELED, never dropped; value
labels on every cell/bar discharge the contrast WARN; distinct
markers + legends discharge the CVD floor band; NO dual axes
anywhere (two scales = two panels).

run under .venv-rl:
  .venv-rl/bin/python3 tools/rl_e37_figures.py \
      --gridA out/A1 out/A2 --gridB out/B1 out/B2 --gridC out/C1 \
      out/C2 --old out/<e36-13pack-dir> [more] \
      [--ck tools/checkpoints]
writes out/rl_e37_figs/*.png (+ copies to deliverables/figures/)
and prints E37_FIGURES_OK (n figures).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "viz"))

import matplotlib                                # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                  # noqa: E402
from matplotlib.patches import Rectangle         # noqa: E402

from ppo_charts import (C1, C2, C3, INK, MUTED, GRID, SURFACE,
                        NEVER_INK)                # noqa: E402

C4, C5 = "#c2185b", "#8a6d00"                    # entry-35 validated

HUE = {"ppo_bc": C1, "ppo_bh": C2, "feas": C3, "fixed_a": C4,
       "fixed_b": C5, "rule_based": INK, "inline": INK,
       "weights": MUTED, "random": C3, "ppo": C1, "ppo_ra": C2,
       "ppo_ev": C3, "ppo_init": MUTED}
# random carries C3 ONLY in the comms figure (which never contains
# feas); the cell/energy/curve/timeline figures never put random and
# feas, or a new family and an old family, in one CATEGORICAL slot —
# figcheck asserts within-figure hex uniqueness over these figures.
MARK = {"ppo_bc": "o", "ppo_bh": "s", "feas": "^", "fixed_a": "D",
        "fixed_b": "v", "rule_based": "o", "random": "x"}
ROVER_HUE = {"rover_a": C4, "rover_b": C5}       # timeline: the
# CHOSEN hand's hue (consistent with fixed_a/fixed_b: a constant
# IS a rover identity)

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

PAIRS_A = [(55, 135), (135, 55), (72, 110), (110, 72),
           (150, 150), (60, 70)]
PAIRS_C = [(55, 135), (135, 55), (60, 70)]


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


def fam(arm):
    return arm.split(":")[0]


def seed_of(arm):
    return int(arm.split(":")[1]) if ":" in arm else 0


def rover_of(chosen):
    if not chosen or not chosen.startswith("task:"):
        return None
    return chosen.split(":")[1]


def pair_of(r):
    return tuple(int(x) for x in r["battery_pair_wh"])


def place_footer(fig, wrapped):
    """Put the wrapped footer on the canvas, then MEASURE its
    clearance to every tick label and axis label and raise the axes
    band until nothing collides. The first two audit rounds proved a
    GUESSED band (0.09 + 0.030*nlines) collides with rotated family
    names and with xlabels; the band that fits is read off the
    render, never declared. ONE implementation: figcheck's
    redirected save() calls THIS, so the auditor can never drift
    from what the file actually has (the entry-36 lesson)."""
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
        fig.subplots_adjust(bottom=bottom)
    return ft


def save(fig, name, subtitle, out, deliv):
    import textwrap
    # the footer WRAPS (a single long line ran off the canvas — the
    # render-legibility audit flags OFF-FIGURE text; a wrapped
    # footer fits and stays honest).
    wrapped = "\n".join(textwrap.wrap(subtitle, 135))
    place_footer(fig, wrapped)
    path = os.path.join(out, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    import shutil
    shutil.copy(path, os.path.join(deliv, name))
    return name


def _lerp(a, b, u):
    ca = tuple(int(a[i:i + 2], 16) for i in (1, 3, 5))
    cb = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(
        int(round(ca[i] + (cb[i] - ca[i]) * u)) for i in range(3))


def _ramp(base, u):
    """sequential single hue, light -> the validated hue (the
    dataviz rule: magnitude is ONE hue, never a rainbow)."""
    return _lerp(SURFACE, base, u)


def _cellgrid(ax, rows, cols, vals, texts, hatch_cells, base_hue):
    for i in range(len(rows)):
        for j in range(len(cols)):
            v = vals[i][j]
            ax.add_patch(Rectangle(
                (j, len(rows) - 1 - i), 1, 1,
                facecolor=(_ramp(base_hue, v) if v is not None
                           else SURFACE),
                edgecolor=SURFACE, linewidth=2))
            if hatch_cells[i][j]:
                ax.add_patch(Rectangle(
                    (j, len(rows) - 1 - i), 1, 1,
                    facecolor="none", edgecolor=NEVER_INK,
                    hatch="///", linewidth=0.8))
            for k, tx in enumerate(texts[i][j]):
                ax.text(j + 0.5, len(rows) - 1 - i + 0.6 - k * 0.34,
                        tx, ha="center", va="center", fontsize=7,
                        color=INK)
    ax.set_xlim(0, len(cols))
    ax.set_ylim(0, len(rows))
    ax.set_xticks([j + 0.5 for j in range(len(cols))])
    ax.set_xticklabels(cols, fontsize=7.5)
    ax.set_yticks([i + 0.5 for i in range(len(rows))])
    ax.set_yticklabels([rows[len(rows) - 1 - i]
                        for i in range(len(rows))], fontsize=7.5)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gridA", nargs=2, required=True)
    ap.add_argument("--gridB", nargs=2, required=True)
    ap.add_argument("--gridC", nargs=2, required=True)
    ap.add_argument("--old", nargs="+", required=True,
                    help="entry-36 committed e1 sweep dirs (old "
                         "family context rows; READ, never re-run)")
    ap.add_argument("--ck", default=os.path.join(ROOT, "tools",
                                                 "checkpoints"))
    a = ap.parse_args()
    A = load(os.path.join(a.gridA[0], "sweep.json"))
    B = load(os.path.join(a.gridB[0], "sweep.json"))
    C = load(os.path.join(a.gridC[0], "sweep.json"))
    OLD = []
    for d in a.old:
        OLD += [r for r in load(os.path.join(d, "sweep.json"))
                if r["scenario"] == "rl_coord_e1"]

    out = os.path.join(ROOT, "out", "rl_e37_figs")
    deliv = os.path.join(ROOT, "deliverables", "figures")
    os.makedirs(out, exist_ok=True)
    made = []

    # ---------------------------------------------- F1: GRID-B
    # battery level (rover_a pack) vs SELECTED agent — the flip
    # target figure (§12.9.14b's pre-declared question).
    packs = sorted({r["battery_wh"] for r in B})
    xidx = {c: i for i, c in enumerate(packs)}
    YV = {"rover_a": 0, "rover_b": 1, None: -1}
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    new_fams = ["fixed_a", "fixed_b", "feas", "ppo_bh", "ppo_bc"]
    for r in B:
        f = fam(r["arm"])
        y = YV[rover_of(r["chosen_rover"])]
        x = xidx[r["battery_wh"]] + 0.22 * (seed_of(r["arm"]) - 1)
        ax.scatter(x, y, s=26, marker=MARK[f], color=HUE[f],
                   edgecolor=SURFACE, linewidths=1.0, zorder=3)
    old_fams = sorted({fam(r["arm"]) for r in OLD})
    seen = set()
    for f in old_fams:
        pts = sorted({(xidx[r["battery_wh"]],
                       YV[rover_of(r["chosen_rover"])])
                      for r in OLD if fam(r["arm"]) == f})
        if not pts or (f, tuple(pts)) in seen:
            continue
        seen.add((f, tuple(pts)))
        ax.plot([p[0] for p in pts], [p[1] for p in pts],
                color=MUTED, lw=1.2, ls="--", alpha=0.75, zorder=2)
    mid = (xidx[84] + xidx[86]) / 2
    ax.axvline(mid, color=NEVER_INK, lw=1.0, ls=":")
    ax.text(mid + 0.15, -1.42, "committed bill ~85\n(86 ok / 85 fail)",
            fontsize=7, color=NEVER_INK, va="bottom")
    ax.set_xticks(range(len(packs)))
    ax.set_xticklabels(packs, fontsize=7.5)
    ax.set_yticks([-1, 0, 1])
    ax.set_yticklabels(["hold", "rover_a", "rover_b"], fontsize=8)
    ax.set_ylabel("agent chosen (first task row)")
    ax.set_xlabel("rover_a pack (Wh) — entry 36's COMMITTED grid")
    ax.set_ylim(-1.8, 1.6)
    ax.set_title("GRID-B: does the CHOSEN hand flip at the cliff?\n"
                 "new arms colored; old families = gray dashed "
                 "constants (entry 36's measured fact)", fontsize=9)
    handles = [plt.Line2D([], [], marker=MARK[f], ls="", color=HUE[f],
                          label=f) for f in new_fams]
    handles.append(plt.Line2D([], [], ls="--", color=MUTED,
                              label="old families (entry 36 rows)"))
    ax.legend(handles=handles, fontsize=7.5, loc="center right")
    made.append(save(
        fig, "e37_choice_vs_pack.png",
        "one dot per (family, training seed, pack); x jitter by "
        "seed; hold = the arm named NEITHER hand; old-family rows "
        "READ from entry 36's committed sweeps (never re-run); "
        "the dotted line is the COMMITTED bill from §12.9.14b "
        "(86 ok / 85 fail), not a fit",
        out, deliv))

    # ------------------------------ F2/F3: GRID-A family x pair
    # choice-share cells and success cells (NEVER hatched + labeled)
    fams = []
    for arm in ("rule_based", "weights", "random", "fixed_a",
                "fixed_b", "feas", "ppo", "ppo_ra", "ppo_ev",
                "ppo_init", "ppo_bh", "ppo_bc"):
        if any(fam(r["arm"]) == arm for r in A) and arm not in fams:
            fams.append(arm)
    by = {}
    for r in A:
        by[(fam(r["arm"]), pair_of(r))] = by.get(
            (fam(r["arm"]), pair_of(r)), []) + [r]

    def _grid(vals_fn, texts_fn, hatch_fn, hue, name, title, sub,
              clabels):
        fig, ax = plt.subplots(figsize=(7.2, 4.6))
        vals = [[vals_fn(f, p) for p in PAIRS_A] for f in fams]
        texts = [[texts_fn(f, p) for p in PAIRS_A] for f in fams]
        hatch = [[hatch_fn(f, p) for p in PAIRS_A] for f in fams]
        _cellgrid(ax, fams, clabels, vals, texts, hatch, hue)
        ax.set_title(title)
        made.append(save(fig, name, sub, out, deliv))

    def _rows(f, p):
        return by.get((f, p), [])

    _grid(
        lambda f, p: (sum(1 for r in _rows(f, p)
                          if rover_of(r["chosen_rover"]) == "rover_b")
                      / len(_rows(f, p))) if _rows(f, p) else None,
        lambda f, p: [f"b {sum(1 for r in _rows(f, p) if rover_of(r['chosen_rover']) == 'rover_b')}"
                      f"/{len(_rows(f, p))}",
                      f"a {sum(1 for r in _rows(f, p) if rover_of(r['chosen_rover']) == 'rover_a')}"
                      f"/{len(_rows(f, p))}"] if _rows(f, p) else ["-"],
        lambda f, p: not any(r["chosen_rover"] for r in _rows(f, p))
        and bool(_rows(f, p)),
        C1, "e37_choice_grid.png",
        "GRID-A (e2): WHICH hand each family names, per pair",
        "cell numbers = seeds naming rover_b / naming rover_a of "
        "the seeds run (3 per family unless a constant arm); from "
        "the committed GRID-A sweep rows (run 1; run 2 is digest-"
        "identical); hatch = the family named NO hand at every "
        "seed — the hold, labeled, never dropped; depth = rover_b "
        "share",
        ["55/135", "135/ 55", "72/110", "110/ 72", "150/150",
         "60/ 70"])

    _grid(
        lambda f, p: sum(1 for r in _rows(f, p) if r["success"])
        / len(_rows(f, p)) if _rows(f, p) else None,
        lambda f, p: [f"{sum(1 for r in _rows(f, p) if r['success'])}"
                      f"/{len(_rows(f, p))}",
                      (f"{_rows(f, p)[0]['completion_s']:.0f}s"
                       if all(r["success"] for r in _rows(f, p))
                       and len({r["completion_s"]
                                for r in _rows(f, p)}) == 1 else
                       "NEVER" if all(not r["success"]
                                      for r in _rows(f, p)) else
                       "ok*" if all(r["success"]
                                    for r in _rows(f, p))
                       else "") if _rows(f, p) else ""]
        if _rows(f, p) else ["-"],
        lambda f, p: bool(_rows(f, p)) and all(
            not r["success"] for r in _rows(f, p)),
        C3, "e37_success_grid.png",
        "GRID-A (e2): success per family x pair",
        "cell 1 = seeds that closed / seeds run (committed GRID-A "
        "rows); cell 2 = the completion time ONLY when EVERY seed "
        "closed at the SAME time (never averaged; "
        "ok* = all closed at differing times; NEVER labeled when "
        "none closed); hatch = every seed failed — a NEVER is "
        "shown, not dropped",
        ["55/135", "135/ 55", "72/110", "110/ 72", "150/150",
         "60/ 70"])

    # ------------------------------ F4: mandatory energy + pack left
    show = ["rule_based", "fixed_a", "fixed_b", "feas", "ppo_bh",
            "ppo_bc"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    for k, (key, lab, unit) in enumerate(
            (("energy_pre_latch_wh", "MANDATORY pre-latch Wh", "Wh"),
             ("left_chosen", "chosen-hand pack LEFT at latch", "Wh"))):
        ax = axes[k]
        for i, f in enumerate(show):
            rs = [r for r in A if fam(r["arm"]) == f]
            ok = [r for r in rs if r["success"]]
            vals = []
            for r in ok:
                if key == "energy_pre_latch_wh":
                    vals.append(r["energy_pre_latch_wh"])
                else:
                    hand = rover_of(r["chosen_rover"])
                    left = (r.get("battery_left_at_latch_wh")
                            or {}).get(hand)
                    if left is not None:
                        vals.append(left)
            m = (sum(vals) / len(vals)) if vals else 0.0
            ax.bar(i, m, width=0.62, color=HUE[f],
                   edgecolor=SURFACE, linewidth=1.0)
            n_never = sum(1 for r in rs if not r["success"])
            if n_never:
                ax.bar(i, max(m, 0.5), width=0.62, facecolor="none",
                       edgecolor=NEVER_INK, hatch="///", lw=0.8)
            ax.text(i, m + 1.5, f"{m:.0f}", ha="center", fontsize=7,
                    color=INK)
            if n_never:
                ax.text(i, 2, f"{n_never} NEVER", ha="center",
                        fontsize=6.5, color=NEVER_INK)
        ax.set_xticks(range(len(show)))
        ax.set_xticklabels(show, fontsize=7.5, rotation=20)
        ax.set_xlim(-0.7, len(show) - 0.3)
        ax.set_ylabel(lab + f" ({unit})\nmean of SUCCEEDED rows",
                      fontsize=8)
    fig.suptitle("GRID-A (e2): mandatory leg + chosen-hand pack "
                 "left; hatched overlay counts NEVER rows\n(dead "
                 "work is never a saving)", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    fig.subplots_adjust(wspace=0.22)
    made.append(save(
        fig, "e37_energy_pack.png",
        "mean over seed x pair rows that SUCCEEDED (a NEVER has no "
        "pre-latch and no chosen hand — entry 36's documented "
        "None, never a zero); the hatch shows how many rows died "
        "at the same family",
        out, deliv))

    # ------------------------------ F5: the beacon's price
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    arms_c = ["inline", "random:0", "fixed_a", "fixed_b",
              "ppo_bh:0", "ppo_bh:1", "ppo_bh:2"]
    for k, key in enumerate(("comms_sends", "comms_bytes")):
        ax = axes[k]
        for j, p in enumerate(PAIRS_C):
            for q, arm in enumerate(arms_c):
                e2 = [r for r in A if r["arm"] == arm
                      and pair_of(r) == p]
                e2h = [r for r in C if r["arm"] == arm
                       and pair_of(r) == p]
                if not e2 or not e2h:
                    continue
                v2 = sum(r[key] for r in e2) / len(e2)
                vh = sum(r[key] for r in e2h) / len(e2h)
                x = j * (len(arms_c) + 1) + q
                ax.bar(x, vh, width=0.8, color=HUE[fam(arm)],
                       edgecolor=SURFACE, linewidth=0.8)
                ax.bar(x + 0.82, v2, width=0.8, facecolor="none",
                       edgecolor=HUE[fam(arm)], hatch="///", lw=0.8)
        ax.set_xticks([j * (len(arms_c) + 1) + (len(arms_c) - 1) / 2
                       for j in range(len(PAIRS_C))])
        ax.set_xticklabels([f"{p[0]}/{p[1]}" for p in PAIRS_C],
                           fontsize=7.5)
        ax.set_ylabel("mean per row" + (" (bytes)" if key.endswith(
            "bytes") else " (sends)"))
    h5 = [plt.Line2D([], [], marker="s", ls="", color=HUE[fam(x)],
                     label=fam(x))
          for x in ("inline", "random:0", "fixed_a", "fixed_b",
                    "ppo_bh:0")]
    h5 += [plt.Rectangle((0, 0), 1, 1, facecolor="none",
                         edgecolor=MUTED, hatch="///",
                         label="e2 (beacon ON)"),
           plt.Rectangle((0, 0), 1, 1, facecolor=MUTED,
                         label="e2h (OFF)")]
    axes[0].legend(handles=h5, fontsize=7, loc="upper left")
    fig.suptitle("GRID-C vs GRID-A: the channel's PRICE — solid = "
                 "e2h (no beacon), hatched = e2 (beacon ON),\n"
                 "same arm x pair (delta is REAL airtime, "
                 "measured)", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.88))
    fig.subplots_adjust(wspace=0.18)
    made.append(save(fig, "e37_comms_cost.png",
                     "bytes = the ledger's REAL serialized sizes "
                     "(entry 30's byte law); sends = send rows; "
                     "ppo_bh seeds stacked as bars per stage",
                     out, deliv))

    # ------------------------------ F6: training curves bc vs bh
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    for algo, hue in (("ppo_bc", C1), ("ppo_bh", C2)):
        for s in (0, 1, 2):
            dg = list(csv.DictReader(open(os.path.join(
                a.ck, f"{algo}_v1_s{s}.diagnostics.csv"))))
            xs = [float(x["time/episodes"]) for x in dg]
            ys = [float(x["rollout/ep_rew_mean"]) for x in dg]
            axes[0].plot(xs, ys, color=hue, lw=1.6,
                         marker=["o", "D", "^"][s], ms=4, alpha=0.85)
            eps = list(csv.DictReader(open(os.path.join(
                a.ck, f"{algo}_v1_s{s}.episodes.csv"))))
            W = 300
            ex, ey = [], []
            for i in range(W, len(eps) + 1, W):
                win = eps[max(0, i - W):i]
                ex.append(i)
                ey.append(sum(1 for e in win if e["success"]
                              == "True") / len(win))
            axes[1].plot(ex, ey, color=hue, lw=1.6,
                         marker=["o", "D", "^"][s], ms=4,
                         alpha=0.85)
    axes[0].set_ylabel("rollout ep_rew_mean (undiscounted return)")
    axes[0].set_xlabel("episodes collected")
    axes[1].set_ylabel("success fraction (window 300 episodes)")
    axes[1].set_xlabel("episodes collected")
    axes[0].set_title("training return")
    axes[1].set_title("training success (training-stage pairs only)")
    axes[1].axhline(0.5, color=MUTED, lw=0.8, ls=":")
    axes[1].text(5300, 0.54, "0.5 = half the draws guessed",
                 fontsize=7, color=MUTED, ha="right")
    # explicit axis frames (the render legibility audit flags auto
    # tick labels that drift outside the data range):
    for ax in axes:
        ax.set_xlim(-100, 5500)
        ax.set_xticks(range(0, 5501, 1000))
    axes[0].set_ylim(-16, 12)
    h6 = [plt.Line2D([], [], color=C1, lw=1.6, label="ppo_bc "
                                                     "(battery "
                                                     "visible)"),
          plt.Line2D([], [], color=C2, lw=1.6, label="ppo_bh "
                                                     "(hidden)"),
          plt.Line2D([], [], ls="", marker="o", color=INK,
                     label="seed 0"),
          plt.Line2D([], [], ls="", marker="D", color=INK,
                     label="seed 1"),
          plt.Line2D([], [], ls="", marker="^", color=INK,
                     label="seed 2")]
    axes[0].legend(handles=h6, fontsize=7, loc="lower right")
    # va="top" keeps the title's ASCENDERS inside the canvas (the
    # default baseline at y=0.98 put the top edge off-figure), and
    # the title WRAPS — one 139-char line measured 933 px wide on an
    # 860 px canvas (PROBED: x0 -36, x1 896 — the legibility audit
    # flagged OFF-FIGURE on the x-extent, not the y); rect leaves the
    # axes titles their own band clear below it.
    fig.suptitle("training curves from the COMMITTED .diagnostics/"
                 ".episodes CSVs (never re-derived):\nthe TRAINING "
                 "stage already separates visible from hidden",
                 fontsize=9.5, y=0.99, va="top")
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    made.append(save(fig, "e37_training.png",
                     "one line per trained seed; window success is "
                     "over TRAINING draws (the declared 12-pair "
                     "list), NEVER the held-out grid",
                     out, deliv))

    # ------------------------------ F7: the decision timeline
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 4.4), sharex=True)
    for ax, p in zip(axes, ((55, 135), (135, 55))):
        rows = [("rule_based", "rule_based"), ("feas", "feas"),
                ("ppo_bc:0", "ppo_bc s0")]
        for k, (arm, lab) in enumerate(rows):
            tag = (f"rl_coord_e2__{arm.replace(':', '_')}"
                   f"__b{p[0]}_{p[1]}")
            rd = os.path.join(ROOT, a.gridA[0], "runs", tag)
            dec = [json.loads(x) for x in
                   open(os.path.join(rd, "decisions.jsonl"))]
            sdn = [json.loads(x) for x in
                   open(os.path.join(rd, "shutdowns.jsonl"))]
            we = [json.loads(x) for x in
                  open(os.path.join(rd, "world_edits.jsonl"))]
            y = len(rows) - k
            task = [d for d in dec if d["chosen"].startswith("task:")]
            acc = [d for d in dec if d["chosen"].startswith(
                "accept_task")]
            ws = [d for d in dec if d["chosen"].startswith(
                "work_start")]
            ax.axhline(y, color=GRID, lw=1.2, zorder=1)
            if task:
                hand = task[0]["chosen"].split(":")[1]
                ax.scatter([task[0]["t"]], [y], s=40, zorder=4,
                           marker="o", color=ROVER_HUE[hand],
                           edgecolor=SURFACE, linewidths=1.2)
                if ws:
                    ax.plot([ws[0]["t"], ws[0]["t"] + 40], [y, y],
                            color=ROVER_HUE[hand], lw=5,
                            alpha=0.35, zorder=2)
            for d in acc:
                ax.scatter([d["t"]], [y], s=14, marker="^",
                           color=MUTED, zorder=4)
            for d in sdn:
                ax.scatter([d["t"]], [y], s=40, marker="x",
                           color=NEVER_INK, lw=1.8, zorder=5)
            for d in we:
                ax.scatter([d.get("t")], [y], s=22, marker="*",
                           color=INK, zorder=4)
            if task:
                ax.text(task[0]["t"] + 4, y + 0.12,
                        task[0]["chosen"].split(":")[1].replace(
                            "rover_", ""), fontsize=6.5,
                        color=ROVER_HUE[
                            task[0]["chosen"].split(":")[1]])
            ax.text(-14, y, lab, fontsize=7.5, ha="right", va=
                    "center")
        ptxt = (f"packs {p[0]}/{p[1]}: "
                f"{'rover_b' if p[1] > 85 else 'rover_a'} feasible")
        ax.text(302, len(rows) + 0.15, ptxt, fontsize=7,
                color=MUTED, ha="right")
        ax.set_yticks([])
        ax.set_ylim(0.3, len(rows) + 0.55)
        ax.set_xlim(-70, 315)
        ax.set_xticks([0, 50, 100, 150, 200, 250, 300])
    axes[1].set_xlabel("sim seconds (the 300 s mission clock)")
    axes[1].axvline(300, color=NEVER_INK, lw=0.8, ls=":")
    fig.suptitle("the LEGITIMATE task-allocation change: exchanged "
                 "packs -> the chosen hand FLIPS\nmarkers: o task "
                 "(hue = chosen rover), ^ accept, wide segment = "
                 "40 s push, x SHUTDOWN, * world edit", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.86))
    made.append(save(
        fig, "e37_timeline.png",
        "events from the run dirs' decisions/shutdowns/world_edits "
        "ledgers (committed); a hold row is ABSENT here because "
        "these two pairs each have a feasible hand",
        out, deliv))

    print(f"E37_FIGURES_OK ({len(made)} figures) -> {out}")
    for m in made:
        print("  ", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
