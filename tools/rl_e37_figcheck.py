#!/usr/bin/env python3
"""tools/rl_e37_figcheck.py — the entry-37 FIGURE REVIEW
(the entry-36 auditor, re-executed on the seven e37 figures).

HONEST METHOD (unchanged, stated not glossed): if this session's
image reader still has no encoder, NO human-eye pass is possible
from here; what IS possible is auditing the RENDER itself. Every
figure is REBUILT from the SAME committed inputs the shipping tool
reads — save() is redirected to a memory sink, NO PNG rewritten, NO
committed value touched — and against the actual text/mark geometry
we ask:

  1. does every text artist FIT (no text-on-text collision, nothing
     off-figure; the entry-36 auditor tolerance law: adjacent
     all-digit TICK labels need 5 px, everything else 2 px);
  2. does every CATEGORICAL figure carry a legend naming EXACTLY its
     series, with distinct markers AND distinct colors (identity
     never color-alone);
  3. does every axis carry its unit, and do titles/subtitles carry
     the committed provenance words ("committed", "entry 36");
  4. are NEVER/hold representations EXACTLY right — expectations
     DERIVED FROM THE COMMITTED ROWS, never hand-counted (the
     entry-36 auditor-bug lesson: the AUDITOR can be the bug):
     the hatch-cell count is recomputed from sweep.json rows;
     the timeline marker counts are recomputed from the run dirs'
     ledgers (task circles, accept carets, SHUTDOWN x's, world-edit
     stars) — the figure must draw EXACTLY those;
  5. the palette: every categorical hue drawn is one of the
     entry-35 VALIDATED hexes (validator evidence rides entry 35/36
     — the hues are REUSED, never re-stretched), and no two series
     inside one figure share a hue.

run under .venv-rl with the SAME args the figures tool got:
  .venv-rl/bin/python3 tools/rl_e37_figcheck.py --gridA ... --gridB \
      ... --gridC ... --old ...
prints E37_FIGCHECK_OK (n items); exits nonzero on any real defect.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import matplotlib                                # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                  # noqa: E402

import rl_e37_figures as figs                    # noqa: E402

FAILS: list[str] = []
NOTES: list[str] = []


def check(name, ok, msg):
    (NOTES if ok else FAILS).append(f"{'ok' if ok else 'FAIL'} {name}"
                                    + (f" — {msg}" if msg else ""))


def texts_and_bounds(fig):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    if not hasattr(fig.canvas, "get_renderer"):
        fig.set_canvas(FigureCanvasAgg(fig))
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    for ax in fig.axes:
        for t in (ax.texts + ax.get_xticklabels()
                  + ax.get_yticklabels()
                  + [ax.title, ax.xaxis.label, ax.yaxis.label]):
            if t is None or not t.get_text():
                continue
            out.append((t.get_text(), t.get_window_extent(r), ax))
        if ax.get_legend():
            for t in ax.get_legend().get_texts():
                out.append((t.get_text(), t.get_window_extent(r), ax))
    extras = list(fig.texts)
    for l in fig.legends:
        extras += l.get_texts()
    for t in extras:
        out.append((t.get_text(), t.get_window_extent(r), None))
    return out


def overlap_report(fig, name):
    items = texts_and_bounds(fig)
    bad = []
    fw, fh = fig.canvas.get_width_height()
    for i in range(len(items)):
        ti, bi, _ = items[i]
        if not (0 <= bi.x0 <= fw and 0 <= bi.x1 <= fw
                and 0 <= bi.y0 <= fh and 0 <= bi.y1 <= fh):
            bad.append(f"OFF-FIGURE {ti!r}")
        for j in range(i + 1, len(items)):
            tj, bj, _ = items[j]
            ox = min(bi.x1, bj.x1) - max(bi.x0, bj.x0)
            oy = min(bi.y1, bj.y1) - max(bi.y0, bj.y0)
            tickish = ti.isdigit() and tj.isdigit()
            floor = 5 if tickish else 2
            if ox > floor and oy > floor:
                bad.append(f"OVERLAP {ti!r} x {tj!r} "
                           f"({ox:.0f}x{oy:.0f}px)")
    check(f"{name}: render legibility", not bad,
          "; ".join(bad[:6]) if bad else
          f"{len(items)} text artists, zero collisions, none "
          "off-figure")


def _any_title(ax):
    # the entry-36 auditor correction: loc="left" titles live in
    # _left_title; get_title() alone reads only the CENTER slot.
    return (ax.get_title() or ax.get_title(loc="left")
            or ax.get_title(loc="right"))


def labels_and_units(fig, name, need_units):
    titled = [bool(_any_title(ax)) or bool(_any_title(ax))
              for ax in fig.axes]
    # multi-panel figures carry a suptitle instead of per-axis titles
    if not all(titled) and not fig.texts:
        FAILS.append(f"FAIL {name}: figure has neither axis titles "
                     "nor a suptitle")
    all_lab = " ".join(ax.xaxis.get_label().get_text() + " "
                       + ax.yaxis.get_label().get_text()
                       for ax in fig.axes)
    for u in need_units:
        check(f"{name}: unit {u!r} labeled", u in all_lab,
              all_lab[:90])


def series_identity(fig, name, expect_series, check_colors=True):
    # (entry-37 note: F6's SIX curve series are TWO hues x THREE
    # marker shapes — family hue + seed marker, each identity
    # carried on a separate channel, so that figure is audited for
    # distinct MARKERS and the hues are audited by the palette check
    # instead; the audit is adjusted, the figure is not.)
    legs = list(fig.legends) + [l for ax in fig.axes
                                if (l := ax.get_legend())]
    check(f"{name}: legend present", bool(legs), f"{len(legs)} "
          "legend(s)")
    if not legs:
        return
    handles = [h for l in legs for h in l.legend_handles]
    labels = [t.get_text() for l in legs for t in l.get_texts()]
    check(f"{name}: legend names every series",
          sorted(labels) == sorted(expect_series),
          f"got {sorted(labels)}")
    marks = [h.get_marker() for h in handles
             if hasattr(h, "get_marker")
             and h.get_marker() not in ("None", "")]
    check(f"{name}: distinct markers per series",
          len(set(marks)) == len(marks), f"markers {marks}")
    if check_colors:
        cols = [h.get_color() for h in handles
                if hasattr(h, "get_color")]
        cat = [c for c in cols if c in VALIDATED]
        check(f"{name}: distinct categorical colors per series",
              len(set(cat)) == len(cat), f"colors {cols}")


VALIDATED = [figs.C1, figs.C2, figs.C3, figs.C4, figs.C5,
             "#1a1a18", "#6b6a66", "#8c3a1d",      # INK MUTED NEVER
             "#fcfcfb", "#e8e6e1"]                 # SURFACE GRID ink


def _on_ramp(h, base):
    """is h on the single-hue SEQUENTIAL ramp SURFACE->base? the
    cell grids fill with the ramp (dataviz: magnitude = one hue);
    the audit verifies ramp MEMBERSHIP instead of a hex whitelist."""
    if h in VALIDATED:
        return True
    ca = [tuple(int(base[i:i + 2], 16) for i in (1, 3, 5)),
          tuple(int("#fcfcfb"[i:i + 2], 16) for i in (1, 3, 5))]
    hv = tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) \
        if h.startswith("#") else (0, 0, 0)
    v0 = [ca[1][k] - ca[0][k] for k in range(3)]
    n0 = sum(x * x for x in v0)
    if not n0:
        return False
    t = sum((hv[k] - ca[0][k]) * v0[k] for k in range(3)) / n0
    if not (0.0 <= t <= 1.0):
        return False
    proj = [ca[0][k] + t * v0[k] for k in range(3)]
    return all(abs(hv[k] - proj[k]) <= 2 for k in range(3))


def hues_in_axes(fig):
    """every categorical COLOR drawn (scatter/plot/bar) — must be a
    house validated hue."""
    hues = set()
    for ax in fig.axes:
        for coll in ax.collections:
            try:
                fc = coll.get_facecolor()
                for c in fc:
                    h = matplotlib.colors.to_hex(c[:3]).lower()
                    hues.add(h)
            except Exception:
                pass
        for ln in ax.lines:
            h = matplotlib.colors.to_hex(
                matplotlib.colors.to_rgba(ln.get_color())[:3])
            hues.add(h)
        for p in ax.patches:
            try:
                ec = p.get_edgecolor()
                fc = p.get_facecolor()
                for c in (ec, fc):
                    if c is not None and c[3] > 0:
                        hues.add(matplotlib.colors.to_hex(
                            c[:3]).lower())
            except Exception:
                pass
    return hues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gridA", nargs=2, required=True)
    ap.add_argument("--gridB", nargs=2, required=True)
    ap.add_argument("--gridC", nargs=2, required=True)
    ap.add_argument("--old", nargs="+", required=True)
    ap.add_argument("--ck", default=os.path.join(ROOT, "tools",
                                                 "checkpoints"))
    a = ap.parse_args()

    # rebuild ALL SEVEN figures in memory (save redirected — no PNG
    # is rewritten, no committed value touched)
    CAPTURED = {}

    def fake_save(fig, name, subtitle, out, deliv):
        # the auditor calls the figure module's OWN place_footer — a
        # prior draft MIRRORED the placement arithmetic here and
        # drifted from it (re-implemented placement is a second
        # source of truth — the entry-36 lesson). Same function =
        # the audit sees the render the file has. Writes/copies NO
        # PNG.
        import textwrap
        wrapped = "\n".join(textwrap.wrap(subtitle, 135))
        figs.place_footer(fig, wrapped)
        CAPTURED[name] = dict(fig=fig, subtitle=subtitle)
        return name

    figs.save = fake_save
    sys.argv = ["rl_e37_figures",
                "--gridA", a.gridA[0], a.gridA[1],
                "--gridB", a.gridB[0], a.gridB[1],
                "--gridC", a.gridC[0], a.gridC[1],
                "--old"] + list(a.old) + ["--ck", a.ck]
    rc = figs.main()
    check("figures tool rebuild ran clean", rc == 0, f"rc={rc}")
    check("exactly SEVEN figures rebuilt", len(CAPTURED) == 7,
          f"{sorted(CAPTURED)}")

    A = figs.load(os.path.join(a.gridA[0], "sweep.json"))
    B = figs.load(os.path.join(a.gridB[0], "sweep.json"))
    C = figs.load(os.path.join(a.gridC[0], "sweep.json"))

    def c(name):
        return CAPTURED[name]["fig"]

    def sub(name):
        return CAPTURED[name]["subtitle"]

    ramp_figs = {"e37_choice_grid.png": figs.C1,
                 "e37_success_grid.png": figs.C3}
    # the entry-36 auditor-bug lesson, re-applied to the AUDITOR:
    # provenance is a contract about the FIGURE (title + footer
    # together name where the numbers come from), not about one
    # string. Demand the token in EITHER the axis titles OR the
    # subtitle — never insist it live in the subtitle alone.
    prov = ("committed", "entry 36", "entry 30", "ledger", "sweep",
            "draws")
    for name in CAPTURED:
        txt = (sub(name) + " " + " ".join(
            (_any_title(ax) or "") for ax in c(name).axes))
        hit = [t for t in prov if t in txt.lower()]
        check(f"{name}: figure states its provenance (title or "
              "footer)",
              bool(hit), f"tokens {hit}; subtitle {sub(name)[:50]}")
        hues = {h.lower() for h in hues_in_axes(c(name))}
        if name in ramp_figs:
            bad_h = {h for h in hues if not _on_ramp(h, ramp_figs[name])}
        else:
            bad_h = hues - {h.lower() for h in VALIDATED}
        check(f"{name}: every drawn hue is house-validated (cell "
              "fills: single-hue ramp membership)",
              not bad_h, f"off-palette {bad_h}" if bad_h else "ok")

    # F1 choice-vs-pack --------------------------------------------------
    f1 = c("e37_choice_vs_pack.png")
    overlap_report(f1, "e37_choice_vs_pack")
    labels_and_units(f1, "e37_choice_vs_pack", ["Wh", "pack"])
    series_identity(f1, "e37_choice_vs_pack",
                    ["fixed_a", "fixed_b", "feas", "ppo_bh",
                     "ppo_bc", "old families (entry 36 rows)"])
    n_new_rows = len(B)
    drawn = sum(coll.get_offsets().shape[0] for ax in f1.axes
                for coll in ax.collections
                if hasattr(coll, "get_offsets"))
    check("e37_choice_vs_pack: one MARKER per committed new-arm row "
          "(expectation FROM the rows, never hand-counted)",
          drawn == n_new_rows, f"{drawn} markers vs {n_new_rows} "
          "GRID-B rows")

    # F2/F3 cell grids ---------------------------------------------------
    def cell_expect(rows, pred):
        # the SAME family list the figure itself uses (the figures
        # tool derives it the same way — the auditor recomputes, it
        # does not hand-count)
        fams = []
        for arm in ("rule_based", "weights", "random", "fixed_a",
                    "fixed_b", "feas", "ppo", "ppo_ra", "ppo_ev",
                    "ppo_init", "ppo_bh", "ppo_bc"):
            if any(figs.fam(r["arm"]) == arm for r in rows) \
                    and arm not in fams:
                fams.append(arm)
        pairs = figs.PAIRS_A
        want = 0
        for f in fams:
            for p in pairs:
                rr = [r for r in rows if figs.fam(r["arm"]) == f
                      and figs.pair_of(r) == p]
                if rr and pred(rr):
                    want += 1
        return want

    f2 = c("e37_choice_grid.png")
    overlap_report(f2, "e37_choice_grid")
    want_hold = cell_expect(A, lambda rr: not any(
        r["chosen_rover"] for r in rr))
    hatched2 = sum(1 for ax in f2.axes for p in ax.patches
                   if p.get_hatch() not in (None, ""))
    check("e37_choice_grid: hatched cells == families that named NO "
          "hand at every seed (recomputed from sweep.json)",
          hatched2 == want_hold, f"{hatched2} drawn vs {want_hold} "
          "expected")

    f3 = c("e37_success_grid.png")
    overlap_report(f3, "e37_success_grid")
    want_never = cell_expect(A, lambda rr: all(not r["success"]
                                               for r in rr))
    hatched3 = sum(1 for ax in f3.axes for p in ax.patches
                   if p.get_hatch() not in (None, ""))
    check("e37_success_grid: hatched cells == all-NEVER family x "
          "pair cells (recomputed from sweep.json rows)",
          hatched3 == want_never, f"{hatched3} drawn vs "
          f"{want_never} expected")

    # F4 energy/pack -----------------------------------------------------
    f4 = c("e37_energy_pack.png")
    overlap_report(f4, "e37_energy_pack")
    labels_and_units(f4, "e37_energy_pack", ["Wh", "latch"])
    never_cells = {}
    for r in A:
        never_cells[figs.fam(r["arm"])] = never_cells.get(
            figs.fam(r["arm"]), 0) + (0 if r["success"] else 1)
    shown = ["rule_based", "fixed_a", "fixed_b", "feas", "ppo_bh",
             "ppo_bc"]
    hatch_expected = sum(1 for f in shown if never_cells.get(f))
    # each family with NEVER rows gets ONE hatched overlay in EACH
    # of the two panels
    hatch_drawn = sum(1 for ax in f4.axes for p in ax.patches
                      if p.get_hatch() not in (None, ""))
    check("e37_energy_pack: hatched overlays == 2 panels x families "
          "with NEVER rows (counts FROM rows)",
          hatch_drawn == 2 * hatch_expected,
          f"{hatch_drawn} vs {2 * hatch_expected}")

    # F5 comms -----------------------------------------------------------
    f5 = c("e37_comms_cost.png")
    overlap_report(f5, "e37_comms_cost")
    labels_and_units(f5, "e37_comms_cost", ["bytes", "sends"])
    check("e37_comms_cost: no dual axes (two separate panels)",
          len(f5.axes) == 2, f"{len(f5.axes)} axes")

    # F6 training curves -------------------------------------------------
    f6 = c("e37_training.png")
    overlap_report(f6, "e37_training")
    labels_and_units(f6, "e37_training", ["ep_rew", "success",
                                          "episodes"])
    series_identity(f6, "e37_training",
                    ["ppo_bc (battery visible)", "ppo_bh (hidden)",
                     "seed 0", "seed 1", "seed 2"],
                    check_colors=False)
    # the KEY legend cannot carry 6 distinct colors by construction
    # (family hue x seed shape is a two-channel key), so the audit
    # verifies the PLOTTED lines instead: SIX curves, THREE per
    # family hue — the expectation derived from the six committed
    # checkpoints, not from the legend.
    hues6 = {}
    for ax in f6.axes:
        for ln in ax.lines:
            col = ln.get_color()
            if col in (figs.C1, figs.C2) and len(ln.get_xdata()) \
                    > 1:
                hues6[col] = hues6.get(col, 0) + 1
    # 3 seeds per family, each seed one curve PER PANEL (return +
    # success) = 6 curve artists per family hue across the two
    # panels — expectation FROM the six committed checkpoints.
    check("e37_training: 3 seeds x 2 panels = 6 curve artists per "
          "family hue (ppo_bc C1 + ppo_bh C2)",
          hues6.get(figs.C1, 0) == 6 and hues6.get(figs.C2, 0) == 6,
          str(hues6))

    # F7 timeline --------------------------------------------------------
    f7 = c("e37_timeline.png")
    overlap_report(f7, "e37_timeline")
    labels_and_units(f7, "e37_timeline", ["seconds"])
    exp_task = exp_sdn = exp_we = 0
    for p in ((55, 135), (135, 55)):
        for arm in ("rule_based", "feas", "ppo_bc:0"):
            r = next(x for x in A if x["arm"] == arm
                     and figs.pair_of(x) == p)
            if r["chosen_rover"]:
                exp_task += 1
            exp_sdn += r["shutdown_rows"]
            exp_we += r["world_edits"]
    got_task = got_sdn = got_we = 0
    # scatter() stores the marker as a PATH on the PathCollection —
    # PathCollection has NO get_marker (a prior e37-audit draft
    # assumed one and counted ZERO: the FIGURE was right, the
    # AUDIT was the bug — the entry-36 lesson, once more). Classify
    # each collection by comparing its path to the canonical
    # MarkerStyle paths.
    from matplotlib.markers import MarkerStyle
    import numpy as np
    targets = {k: MarkerStyle(k).get_path()
               for k in ("o", "x", "*", "^")}

    def classify(coll):
        try:
            p = coll.get_paths()[0]
        except IndexError:
            return None
        # scatter stores the marker path at HALF the canonical
        # MarkerStyle scale (radius 0.5 vs 1 — PROBED against the
        # committed matplotlib, not assumed): an exact-vertices
        # comparison counted ZERO on a figure that was RIGHT
        # (task 0/6) — the audit was again the bug, not the figure.
        # Compare SCALE-FREE: normalize each path by its own max
        # radius, then require equal vertex count, equal codes and
        # allclose vertices.
        def norm(v):
            m = np.abs(v).max()
            return v / m if m else v
        for k, tp in targets.items():
            if len(p.vertices) != len(tp.vertices) or \
                    not np.array_equal(p.codes, tp.codes):
                continue
            if np.allclose(norm(p.vertices), norm(tp.vertices)):
                return k
        return None
    for ax in f7.axes:
        for coll in ax.collections:
            k = classify(coll)
            n = coll.get_offsets().shape[0]
            if k == "o":
                got_task += n
            elif k == "x":
                got_sdn += n
            elif k == "*":
                got_we += n
    check("e37_timeline: task/SHUTDOWN/world-edit MARKERS == the "
          "committed ledger counts (circles/x/stars recomputed "
          "from sweep.json fields)",
          got_task == exp_task and got_sdn == exp_sdn
          and got_we == exp_we,
          f"task {got_task}/{exp_task} sdn {got_sdn}/{exp_sdn} "
          f"we {got_we}/{exp_we}")

    for n in NOTES:
        print(n)
    if FAILS:
        print("E37_FIGCHECK_FAILED")
        for m in FAILS:
            print("  FAIL", m)
        return 1
    print(f"E37_FIGCHECK_OK ({len(NOTES)} items)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
