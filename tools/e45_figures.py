#!/usr/bin/env python3
"""tools/e45_figures.py — entry-45 figure render (DESIGN §12.13).
Static matplotlib PNGs for deliverables/entry45_sar/figures/, built
ONLY from the committed grid results.json + notes.jsonl picks — no
simulation, no invented numbers.

Form choices (dataviz method, house palette):
  * F1 small multiples (one row per twin): completion time is one
    axis; the two LEARNED families carry the house categorical hues
    (ppo = C1 #2a78d6, ppo_bc = C2 #eb6834 — the validated adjacent
    pair, CVD DeltaE 27.6 normal / 16.5 deutan-class worst leg);
    the LAWS (inline/rule/feas/fixed_a/fixed_b) are drawn in INK
    with distinct markers — they are references, not series, so the
    categorical count stays at 2 and is never cycled. A failed
    rollout is ALWAYS a dark X at the mission bound with the word
    NEVER: identity never rides color alone.
  * F2 the pick matrix: 60 cells (2 families x 10 seeds x 3 twins),
    letter-labeled (a/b) so the pick reads without color; fill tints
    carry the house hues; a thick dark border + inner X marks the
    seeds whose hand died. Green (C3) is NOT used for series here —
    its 2.8:1 contrast WARN against white is respected by always
    shipping the table view (tables.md) next to the figure.
Both figures: white face, INK text, recessive grid, dpi 150,
deterministic: byte-identical sha256 across re-renders (the entry-44
render law; re-verified by the caller, E45_FIGURES_OK).

run (the venv holds matplotlib — NEVER -I, NEVER system python3):
  CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e45_figures.py
"""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "deliverables", "entry45_sar", "figures")

C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID = "#1a1a18", "#6b6a66", "#e8e6e1"

SCENS = ["rl_coord_e45", "rl_coord_e45_la", "rl_coord_e45_lb"]
TITLE_S = {"rl_coord_e45": "parent  150/150",
           "rl_coord_e45_la": "twin la  65/150  (near hand LOW)",
           "rl_coord_e45_lb": "twin lb  150/65  (far hand LOW)"}


def load():
    rows = json.load(open(os.path.join(ROOT, "out", "e45_g1_run1",
                                       "results.json")))
    R = {(r["scenario"], r["arm"]): r for r in rows}
    picks = {}
    for (s, arm) in R:
        if not arm.startswith("ppo"):
            continue
        p = os.path.join(ROOT, "out", "e45_g1_run1", "runs", s,
                         arm.replace(":", "_"), "notes.jsonl")
        for ln in open(p):
            r = json.loads(ln)
            if (r.get("klass") == "assignment" and r.get("agent") == "uav"
                    and r.get("site") == "crash_n" and "considered" in r):
                toks = (r.get("chosen") or "").split(":")
                picks[(s, arm)] = toks[1] if toks and toks[0] == "task" \
                    else toks[0]
                break
    return R, picks


def f1(R):
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.6), dpi=150)
    fig.patch.set_facecolor("white")
    for ax, s in zip(axes, SCENS):
        ax.set_facecolor("white")
        for spine in ax.spines.values():
            spine.set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=8)
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_ylim(0, 330)
        ax.set_title(TITLE_S[s], fontsize=9, color=INK)
        # laws: INK reference markers
        x = 0
        for arm, mk, lab in (("inline", "o", "inline"),
                             ("rule_based", "s", "rule"),
                             ("feas", "^", "feas"),
                             ("fixed_a", "D", "fixed_a"),
                             ("fixed_b", "v", "fixed_b")):
            r = R[(s, arm)]
            if r["success"]:
                ax.plot(x, r["completion_s"], marker=mk, ms=8, ls="none",
                        color=INK, mec="white", mew=1)
                ax.annotate(f"{r['completion_s']:g}", (x, r["completion_s"]),
                            (x - .35, r["completion_s"] + 14), fontsize=7,
                            color=INK)
            else:
                ax.plot(x, 310, marker="x", ms=11, ls="none", color=INK,
                        mew=2.5)
                ax.annotate("NEVER", (x, 310), (x - .35, 318), fontsize=7,
                            color=INK)
        # learned families: house hues, seed jittered columns
        for off, fam, col, lab in ((2, "ppo", C1, "ppo (blind)"),
                                   (3, "ppo_bc", C2, "ppo_bc (battery)")):
            for k in range(10):
                r = R[(s, f"{fam}:{k}")]
                y = r["completion_s"] if r["success"] else 310
                mk = "o" if r["success"] else "x"
                jx = off + (k - 4.5) * 0.045   # FIXED per-seed jitter:
                # the 10 training seeds spread left-to-right so a full
                # column reads as ten marks, never one hidden stack
                ax.plot(jx, y, marker=mk, ms=9 if r["success"] else 10,
                        ls="none", color=col, mec=INK if not r["success"]
                        else "white", mew=2 if not r["success"] else 1,
                        alpha=1.0)
        # y jitter legend for the seed stack: explain once
        ax.set_xticks([0, 1, 2, 3])
        ax.set_xticklabels(["law", "law", "ppo", "ppo_bc"], fontsize=8,
                           color=MUTED)
    axes[0].set_ylabel("completion s (X at bound = NEVER)", fontsize=8,
                       color=INK)
    handles = [
        plt.Line2D([], [], marker="o", ls="none", ms=8, color=INK,
                   label="inline"),
        plt.Line2D([], [], marker="s", ls="none", ms=8, color=INK,
                   label="rule_based"),
        plt.Line2D([], [], marker="^", ls="none", ms=8, color=INK,
                   label="feas"),
        plt.Line2D([], [], marker="D", ls="none", ms=8, color=INK,
                   label="fixed_a"),
        plt.Line2D([], [], marker="v", ls="none", ms=8, color=INK,
                   label="fixed_b"),
        plt.Line2D([], [], marker="o", ls="none", ms=9, color=C1,
                   label="ppo (blind), seeds 0-9"),
        plt.Line2D([], [], marker="o", ls="none", ms=9, color=C2,
                   label="ppo_bc (battery), seeds 0-9"),
        plt.Line2D([], [], marker="x", ls="none", ms=10, color="black",
                   mew=2.5, label="NEVER (dead hand, slab intact)"),
    ]
    axes[0].legend(handles=handles, fontsize=7, loc="lower left",
                   frameon=False, labelcolor=INK)
    fig.suptitle("E45-1 the choice IS the consequence: two hands, two "
                 "packs, same map (run-1 rows; 10 seeds spread in a "
                 "fixed column)",
                 fontsize=10, color=INK)
    fig.tight_layout()
    p = os.path.join(OUT, "e45_1_choice_consequence.png")
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    return p


def f2(picks, R):
    fig, ax = plt.subplots(figsize=(4.6, 9.6), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    cells = []
    for fam in ("ppo", "ppo_bc"):
        for s in SCENS:
            for k in range(10):
                cells.append((fam, s, k))
    for i, (fam, s, k) in enumerate(cells):
        y = len(cells) - i - 0.5
        x = SCENS.index(s) + 0.5
        pick = picks.get((s, f"{fam}:{k}"), "?")
        r = R[(s, f"{fam}:{k}")]
        died = r["shutdown_rows"] > 0
        col = C1 if pick == "rover_a" else (C2 if pick == "rover_b" else GRID)
        ax.add_patch(plt.Rectangle((x - 0.46, y - 0.46), 0.92, 0.92,
                                   facecolor=col, edgecolor="white", lw=1.2))
        ax.text(x, y, "a" if pick == "rover_a" else
                ("b" if pick == "rover_b" else "?"),
                ha="center", va="center", fontsize=9, color="white",
                fontweight="bold")
        if died:
            ax.add_patch(plt.Rectangle((x - 0.46, y - 0.46), 0.92, 0.92,
                                       facecolor="none", edgecolor=INK,
                                       lw=2.5))
            ax.plot([x - 0.3, x + 0.3], [y - 0.3, y + 0.3], color=INK,
                    lw=2, solid_capstyle="round")
            ax.plot([x - 0.3, x + 0.3], [y + 0.3, y - 0.3], color=INK,
                    lw=2, solid_capstyle="round")
    for i, (fam, s, k) in enumerate(cells):
        if k == 0:
            ax.text(-0.15, len(cells) - i - 0.5, f"{fam}  {s}",
                    ha="right", va="center", fontsize=7.5, color=INK)
    ax.set_xticks([0.5, 1.5, 2.5])
    ax.set_xticklabels([TITLE_S[s] for s in SCENS], fontsize=7.5,
                       color=MUTED)
    ax.set_xlim(-0.1, 3)
    ax.set_ylim(0, len(cells))
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=7)
    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=C1, edgecolor="none",
                      label="picked rover_a (near hand)"),
        plt.Rectangle((0, 0), 1, 1, facecolor=C2, edgecolor="none",
                      label="picked rover_b (far hand)"),
        plt.Line2D([], [], marker="s", ls="none", ms=10, mfc="none",
                   mec=INK, mew=2.5, color="none",
                   label="that hand DIED on this twin"),
    ]
    ax.legend(handles=handles, fontsize=7, loc="lower center",
              frameon=False, labelcolor=INK)
    ax.set_title("E45-2 first crash_n pick per seed: blind ppo is "
                 "invariant (all a); ppo_bc flips with the 65 Wh pack",
                 fontsize=9, color=INK)
    fig.tight_layout()
    p = os.path.join(OUT, "e45_2_pick_matrix.png")
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    R, picks = load()
    p1 = f1(R)
    p2 = f2(picks, R)
    print("E45_FIGURES_RENDERS_OK")
    print(p1)
    print(p2)


if __name__ == "__main__":
    main()
