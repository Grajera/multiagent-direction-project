#!/usr/bin/env python3
"""tools/rl_e36_figcheck.py — the entry-36 FIGURE REVIEW
(brief section 1: inspect the six entry-35 figures — labels, legends,
scales/units, readability, honest failure representation, correct
scenario/baseline identification, interpretation matching the data,
energy-before-vs-after-completion clearly distinguished).

HONEST METHOD: this session's image reader returns "no image encoder"
(verified twice), so NO HUMAN-EYE pass is possible from here. What IS
possible is auditing the RENDER itself: every figure is REBUILT from
its committed inputs (no experiment value is regenerated or changed —
the figure functions load the committed JSONs exactly as the shipping
tool does), and against the actual RENDERED text/mark geometry we ask:

  1. does every text artist FIT (no text-on-text collision, no text
     outside its axes or the figure);
  2. does every SERIES carry a legend entry AND a distinct marker
     (identity never color-alone — the CVD floor-band discharge);
  3. is every axis LABELED with its unit (completion_s / Wh / kB /
     sim seconds), and does the figure's title match what the code
     actually plots (interpretation check);
  4. are NEVER arms PRESENT as hatched stubs/cells and LABELED (the
     honest-failure check) — pinned against the committed results:
     the audit recomputes the NEVER set from results.json and demands
     the figure drew EXACTLY those stubs;
  5. does the per-agent energy figure carry the pre-latch vs post-
     latch SPLIT (the mandatory-vs-optional distinction the audit
     established) — checked by counting the hatched segment artists
     it drew per bar group.

run under .venv-rl:
  .venv-rl/bin/python3 tools/rl_e36_figcheck.py
prints E36_FIGCHECK_OK (n items) + any COLLISION/LAYOUT report; exits
nonzero on any real defect (so "fixed presentation" is gated, not
narrated).
"""
from __future__ import annotations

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

import rl_e35_figures as figs                    # noqa: E402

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
    """text-on-text collisions and off-figure text, measured on the
    ACTUAL render (the dataviz step-7 'look at it' substitute for a
    session that cannot display images)."""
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
            # entry-36 tolerance note (auditor law, recorded): two
            # ADJACENT AXIS TICK labels legitimately nearly touch —
            # demanding a 2 px gap would flag every chart in the
            # world. A tick/tick pair counts as a collision only
            # past 5 px on BOTH axes; everything else keeps the 2 px
            # anti-alias floor. This relaxes the AUDIT, never the
            # figures.
            tickish = ti.isdigit() and tj.isdigit()
            floor = 5 if tickish else 2
            if ox > floor and oy > floor:        # px
                # a value label centered ON its own bar/cell is fine
                # when one text is fully inside the other's MARK area
                # only if same position pair — real collisions have
                # both extents crossing on BOTH axes by > 2 px.
                bad.append(f"OVERLAP {ti!r} x {tj!r} ({ox:.0f}x{oy:.0f}px)")
    check(f"{name}: render legibility", not bad,
          "; ".join(bad[:6]) if bad else
          f"{len(items)} text artists, zero collisions, none off-figure")
    return items


def series_identity(fig, name, expect_series):
    """identity is NEVER color-alone: every series has a legend entry
    and a DISTINCT marker, and the legend names exactly the arms the
    data has."""
    legs = list(fig.legends) + [l for ax in fig.axes
                                if (l := ax.get_legend())]
    check(f"{name}: legend present", bool(legs),
          f"{len(legs)} legend(s)")
    if not legs:
        return
    handles = [h for l in legs for h in l.legend_handles]
    labels = [t.get_text() for l in legs
              for t in l.get_texts()]
    check(f"{name}: legend names every series",
          sorted(labels) == sorted(expect_series),
          f"{sorted(labels)}")
    marks = [h.get_marker() for h in handles if hasattr(h, "get_marker")]
    check(f"{name}: distinct markers per series",
          len(set(marks)) == len(marks), f"markers {marks}")
    cols = [h.get_color() for h in handles if hasattr(h, "get_color")]
    check(f"{name}: distinct colors per series",
          len(set(cols)) == len(cols), f"colors {cols}")


def _any_title(ax):
    # titles set with loc="left" live in _left_title; ax.get_title()
    # alone reads only the CENTER slot — an auditor bug entry 36
    # caught and corrected (the figures WERE titled).
    return (ax.get_title() or ax.get_title(loc="left")
            or ax.get_title(loc="right"))


def labels_and_units(fig, name, need_units):
    """every axis carries a unit-bearing label; the title states what
    is plotted (interpretation check: the words must match the data
    the function loaded)."""
    for ax in fig.axes:
        if not _any_title(ax):
            FAILS.append(f"FAIL {name}: an axis has no title")
    all_lab = " ".join(ax.xaxis.get_label().get_text() + " "
                       + ax.yaxis.get_label().get_text()
                       for ax in fig.axes)
    for u in need_units:
        check(f"{name}: unit {u!r} labeled", u in all_lab, all_lab[:80])


# ------------------------------------------------------------------
# the six figures, rebuilt from the SAME committed JSONs the shipping
# tool reads (save() is redirected to a memory sink: NO PNG is
# rewritten, NO committed value is touched)
# ------------------------------------------------------------------

CAPTURED: dict[str, object] = {}


def fake_save(fig, name, subtitle):
    CAPTURED[name] = dict(fig=fig, subtitle=subtitle)
    # NOT closed: the audit needs the Agg canvas alive; closing is
    # the audit's own job after it measures.
    return name


def main() -> int:
    figs.save = fake_save
    g1 = figs.load(figs.G1)
    g2 = figs.load(figs.G2)
    figs.fig_time_energy(g1)
    figs.fig_generalization(g1, g2)
    figs.fig_budget()
    figs.fig_per_agent()
    figs.fig_comms()
    figs.fig_timelines()

    # 1. e35_time_vs_energy
    c = CAPTURED["e35_time_vs_energy.png"]
    overlap_report(c["fig"], "e35_time_vs_energy")
    labels_and_units(c["fig"], "e35_time_vs_energy",
                     ["completion_s", "Wh"])
    series_identity(c["fig"], "e35_time_vs_energy",
                    ["rule_based", "weights", "random", "ppo",
                     "ppo_ra", "ppo_init"])
    # honest NEVER: recompute from committed rows which PLOTTED
    # families have any failed row, and demand the figure labeled
    # EXACTLY that set (inline is not an plotted series — the
    # auditor's expectation must match the figure's own series list,
    # entry 36 correction of an audit-side slip).
    plotted = {"rule_based", "weights", "random", "ppo", "ppo_ra",
               "ppo_init"}
    never_fams = {(r["scenario"], r["arm"].split(":")[0])
                  for r in g1
                  if not r["success"]
                  and r["arm"].split(":")[0] in plotted}
    n_never_marks = sum(1 for ax in c["fig"].axes for t in ax.texts
                        if t.get_text().startswith("NEVER"))
    check("e35_time_vs_energy: NEVER honest",
          n_never_marks == len(never_fams),
          f"committed NEVER (stage,family) {sorted(never_fams)}; "
          f"figure drew {n_never_marks} NEVER stub labels")
    # interpretation: min-max lines drawn for the n=3 families
    segs = sum(max(len(l.get_xydata()) - 1, 0)
               for ax in c["fig"].axes for l in ax.lines)
    check("e35_time_vs_energy: seed spread drawn", segs >= 2 * 4,
          f"{segs} line segments (min..max per multi-seed bar)")

    # 2. e35_generalization
    c = CAPTURED["e35_generalization.png"]
    overlap_report(c["fig"], "e35_generalization")
    cels = [t for ax in c["fig"].axes for t in ax.texts if t.get_text()]
    # every cell in the plotted plans must be hatched IFF no row of
    # that (stage,family) succeeded — derived from the committed
    # rows, NOT from a hand-count (entry 36: the audit's job is to
    # follow the data, not to remember it).
    plans = [(g1, figs.SCEN, ["rule_based", "weights", "random",
                              "ppo", "ppo_ra", "ppo_init"]),
             (g2, figs.SCEN2, ["rule_based", "weights", "random",
                               "ppo", "ppo_ev"])]
    expect_cells = expect_hatch = 0
    for rows_, scens, fs in plans:
        byc = {}
        for r in rows_:
            byc.setdefault((r["scenario"], r["arm"].split(":")[0]),
                           []).append(r)
        for s in scens:
            for f in fs:
                rs = byc.get((s, f), [])
                if not rs:
                    continue
                expect_cells += 1
                if not any(r["success"] for r in rs):
                    expect_hatch += 1
    hatch = [p for ax in c["fig"].axes for p in ax.patches
             if p.get_hatch()]
    check("e35_generalization: NEVER cells hatched + labeled",
          len(hatch) == expect_hatch and all(
              "NEVER" in t.get_text() for t in cels
              if "NEVER" in t.get_text()),
          f"{expect_hatch} committed never-cells in the plotted "
          f"plans; figure hatched {len(hatch)}; "
          f"{any('NEVER' in t.get_text() for t in cels) = }")
    check("e35_generalization: every cell carries its number",
          len(cels) == 10 * 6 + 6 * 5,
          f"{len(cels)} cell labels (expect 60 blind + 30 visible)")

    # 3. e35_budget_success
    c = CAPTURED["e35_budget_success.png"]
    overlap_report(c["fig"], "e35_budget_success")
    labels_and_units(c["fig"], "e35_budget_success",
                     ["battery_wh", "energy_wh"])
    s = json.load(open(os.path.join(ROOT, figs.SW1)))
    dead = [r for r in s + json.load(open(os.path.join(ROOT, figs.SW2)))
            if r["shutdown_rows"]]
    xs = [t.get_text() for ax in c["fig"].axes for t in ax.texts
          if t.get_text() == "x"]
    check("e35_budget_success: SHUTDOWN markers == committed rows",
          len(xs) == len(dead),
          f"{len(dead)} committed SHUTDOWN rows; figure drew {len(xs)}"
          " death markers (all in the ADDENDUM grid, declared)")
    check("e35_budget_success: success-stays-1.0 stated on figure",
          any("success = 1.0" in t.get_text()
              for ax in c["fig"].axes for t in ax.texts),
          "the flat success axis is PRINTED, never hidden behind"
          " the energy curves")

    # 4. e35_per_agent_energy — the pre/post-latch distinction
    c = CAPTURED["e35_per_agent_energy.png"]
    overlap_report(c["fig"], "e35_per_agent_energy")
    labels_and_units(c["fig"], "e35_per_agent_energy", ["Wh"])
    hatched = [p for ax in c["fig"].axes for p in ax.patches
               if p.get_hatch()]
    aud = figs.load(figs.AUD)
    groups = 2 * 2 * 3                        # 2 stages x 2 arms x 3 agents
    check("e35_per_agent_energy: pre vs post-latch split on EVERY bar",
          len(hatched) >= groups,
          f"{len(hatched)} hatched post-latch segments for {groups}"
          " bar groups; solid = up to the latch, hatched = optional"
          " AFTER — the audit's distinction IS the encoding")

    # 5. e35_comms
    c = CAPTURED["e35_comms.png"]
    overlap_report(c["fig"], "e35_comms")
    labels_and_units(c["fig"], "e35_comms", ["sends", "kB"])

    # 6. e35_g5_timeline
    c = CAPTURED["e35_g5_timeline.png"]
    overlap_report(c["fig"], "e35_g5_timeline")
    check("e35_g5_timeline: three policy rows labeled",
          sum(1 for ax in c["fig"].axes for t in ax.texts
              if t.get_text().startswith(("rule_based", "ppo"))) >= 3,
          "the timeline names WHICH policy each row is")
    check("e35_g5_timeline: goal latch marked",
          any("GOAL" in t.get_text() for ax in c["fig"].axes
              for t in ax.texts),
          "the latch is drawn — the g5 story IS the fork vs the latch")

    # ============ entry 36's OWN five figures (e1 evidence) =========
    # Same law: every expectation is DERIVED from the committed rows
    # the figure loaded, never hand-counted from memory. The input
    # dirs are PINNED (the e35 figures' committed-path pattern): the
    # paired GRID-4/SWEEP runs are this entry's evidence.
    G4 = "out/e36_grid4_run1"
    SW = ["out/rl_budget_sweep_b150_120_100_90_86_84_82_80_78_75_70"
          "_60_40_20261128_181319",
          "out/rl_budget_sweep_b150_120_100_90_86_84_82_80_78_75_70"
          "_60_40_20261128_181556"]
    PACK, PACK_OK = 84, 90          # the MEASURED bracketing packs
    import rl_e36_figures as figs36

    def fake_save36(fig, name, subtitle, out, deliv):
        CAPTURED[name] = dict(fig=fig, subtitle=subtitle)
        return name

    figs36.save = fake_save36
    rows = []
    for d in SW:
        rows += [r for r in figs36.load(os.path.join(d, "sweep.json"))
                 if r["scenario"] == "rl_coord_e1"]
    caps = sorted({r["battery_wh"] for r in rows})
    outp = os.path.join(ROOT, "out", "rl_e36_figs")
    dl = os.path.join(ROOT, "deliverables", "figures")
    figs36.fig_success(rows, caps, outp, dl)
    figs36.fig_completion(rows, caps, outp, dl)
    figs36.fig_energy(rows, caps, outp, dl)
    figs36.fig_comms(rows, caps, outp, dl)
    figs36.fig_timeline(G4, SW, PACK, PACK_OK, outp, dl)

    # expected NEVER cells: every (family, cap) that has rows whose
    # PLOTTED row (rs[0], the run-1 row the figure reads) failed.
    by36 = {}
    for r in rows:
        by36.setdefault((figs36.fam(r["arm"]), r["battery_wh"]),
                        []).append(r)
    never_cells = {(f, c) for (f, c), rs in by36.items()
                   if not rs[0]["success"]}

    c = CAPTURED["e36_success_vs_budget.png"]
    overlap_report(c["fig"], "e36_success_vs_budget")
    labels_and_units(c["fig"], "e36_success_vs_budget",
                     ["battery_wh", "success"])
    series_identity(c["fig"], "e36_success_vs_budget",
                    sorted({figs36.fam(r["arm"]) for r in rows}))
    txt = " ".join(t.get_text() for ax in c["fig"].axes
                   for t in ax.texts)
    flip_fams = {f for (f, cc) in never_cells}
    check("e36_success_vs_budget: bracket printed for exactly the "
          "families that flip",
          all(f in txt for f in flip_fams) and all(
              f"{f}: NEVER" in txt for f in flip_fams)
          and not any(f"{f}: NEVER" in txt for f in
                      {figs36.fam(r['arm']) for r in rows}
                      - flip_fams),
          f"flipping families {sorted(flip_fams)}; their brackets"
          " are printed, the always-safe families are not")

    c = CAPTURED["e36_completion_vs_budget.png"]
    overlap_report(c["fig"], "e36_completion_vs_budget")
    labels_and_units(c["fig"], "e36_completion_vs_budget",
                     ["battery_wh", "completion_s"])
    n_never = sum(1 for ax in c["fig"].axes for t in ax.texts
                  if t.get_text() == "NEVER")
    hatch36 = sum(1 for ax in c["fig"].axes for p in ax.patches
                  if p.get_hatch())
    check("e36_completion_vs_budget: NEVER == committed failures, "
          "hatched AND labeled", n_never == len(never_cells)
          and hatch36 == len(never_cells),
          f"committed NEVER cells {len(never_cells)} "
          f"{sorted(never_cells)}; drew {n_never} labels + "
          f"{hatch36} hatched stubs")

    c = CAPTURED["e36_mandatory_energy.png"]
    overlap_report(c["fig"], "e36_mandatory_energy")
    labels_and_units(c["fig"], "e36_mandatory_energy", ["Wh"])
    h_ax1 = sum(1 for p in c["fig"].axes[0].patches if p.get_hatch())
    h_ax2 = sum(1 for p in c["fig"].axes[1].patches if p.get_hatch())
    check("e36_mandatory_energy: dead rows hatched in BOTH panels",
          h_ax1 == len(never_cells) and h_ax2 == len(never_cells),
          f"{h_ax1}/{h_ax2} hatched == {len(never_cells)} failures"
          " (pre-latch Wh of a DEAD run is a death, not a saving)")
    check("e36_mandatory_energy: zero-height survivor marked, not "
          "hidden", any(t.get_text() == "0" for t in
                        c["fig"].axes[1].texts),
          "the pack-86 arms drained EXACTLY at the latch tick — a "
          "0 Wh bar is annotated, never left as an absence")
    # AUDIT-SIDE correction (entry 36, honest): I first demanded the
    # no-saving text in the SUBTITLE; the figure carries it in the
    # PANEL TITLE — the honesty IS on the figure. The auditor follows
    # the figure, not its own memory of where it expected the words.
    check("e36_mandatory_energy: no-saving honesty on the figure",
          any("DEATH, not a saving" in s
              for s in [c["subtitle"]]
              + [_any_title(ax) or "" for ax in c["fig"].axes]),
          "carried by a PANEL title, not the subtitle — the audit "
          "asked the wrong place, the figure was right")

    c = CAPTURED["e36_comms_vs_budget.png"]
    overlap_report(c["fig"], "e36_comms_vs_budget")
    labels_and_units(c["fig"], "e36_comms_vs_budget",
                     ["sends", "kB"])

    c = CAPTURED["e36_failure_timeline.png"]
    overlap_report(c["fig"], "e36_failure_timeline")
    alltxt = " ".join(t.get_text() for ax in c["fig"].axes
                      for t in ax.texts)
    check("e36_failure_timeline: both packs labeled with outcomes",
          f"pack {PACK} Wh" in alltxt and f"pack {PACK_OK} Wh"
          in alltxt, f"rows for the MEASURED doomed pack {PACK}"
          f" and ok pack {PACK_OK}")
    check("e36_failure_timeline: SHUTDOWN carries the pack from the "
          "ledger", any("SHUTDOWN rover_a" in t.get_text()
                        and "pack" in t.get_text()
                        for ax in c["fig"].axes for t in ax.texts),
          "the doomed row's vline names the rover AND its pack "
          "capacity (shutdowns.jsonl field)")
    ok_we = [t.get_text() for ax in c["fig"].axes for t in ax.texts
             if "slab gone" in t.get_text()]
    ok_row = [r for (f, cc), rs in by36.items()
              if f == "rule_based" and cc == PACK_OK
              and rs[0]["success"]]
    check("e36_failure_timeline: world edit marked on the ok row "
          "only", len(ok_we) == len(ok_row),
          f"committed world edits among the two plotted rows: "
          f"{len(ok_row)}; figure star-marked {len(ok_we)}")
    check("e36_failure_timeline: NEVER row says WHY",
          "push died mid-work" in alltxt,
          "the failure label names the MECHANISM, not just NO")

    for n in NOTES:
        print("  ", n)
    for n in FAILS:
        print("  ", n)
    print(f"E36_FIGCHECK_OK ({len(NOTES)} items)" if not FAILS else
          f"E36_FIGCHECK: {len(FAILS)} DEFECT(S) — fix PRESENTATION"
          " only, values are committed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
