#!/usr/bin/env python3
"""the x1 CHARTS (DESIGN §10: the planned offline charts — offline, PIL
only, no matplotlib — now EARNED by the rows the entry-14 sweep writes).

READS one sweep dir (default: the newest out/x1_sweep_*/): summary.json's
rows — NEVER re-simulates (the same law as x1_scoreboard: charts are a
VIEW of the ledgers, not a second measurement).

WRITES <sweep dir>/charts/:
  completion.png  goal_met_s per condition, 3 arms per group — a cell
                  that NEVER met the goal draws its bar to the mission
                  cap with an X: an honest unfinished, not a gap.
  latency.png     MEDIAN decision latency (the scoreboard's formula:
                  each tasking/track row minus the latest enabled_by
                  cite that LANDED on the decider — the wait a decision
                  paid on its own inputs).
  comms.png       comms OVERHEAD: tx bytes per cell.

`--check` regenerates from the newest dir and prints CHARTS_OK — the
CPU gate for this file (no GPU, no isaac).
"""
import glob
import json
import os
import sys

from PIL import Image, ImageDraw

ARMS = ("centralized", "delegated", "adaptive")
# palette VALIDATED with the dataviz skill's six-checks script (the
# repo house rule: "viz code must load the dataviz skill before the
# first chart"): lightness band, chroma floor, CVD separation (worst
# adjacent pair Delta-E 19.6 protan), normal-vision floor and >=3:1
# contrast vs this surface — ALL PASS (2026-11-23,
# validate_palette.js "#be503c,#4678be,#a8762a" --mode light).
# Fixed under the skill: the first amber FAILED contrast (2.28:1) ->
# #a8762a; the NEVER tag is neutral INK, never a series color (text
# wears text tokens); value labels on every bar = the visible-label
# relief the validator's contrast WARN obligates.
COLORS = {"centralized": (190, 80, 60), "delegated": (70, 120, 190),
          "adaptive": (168, 118, 42)}
SHORT = {"shipped": "ship", "clean_sky": "clean", "cut_only": "cut",
         "dead_a_only": "hand", "hello5": "h5", "hello30": "h30",
         "age15": "a15", "age60": "a60", "timeout10": "t10",
         "timeout40": "t40"}


def _rows(summary_path):
    return json.load(open(summary_path))["rows"]


def _bar_chart(rows, pick, title, ylab, cap=None, path=""):
    groups = [r for r in rows if r["arm"] == ARMS[0]]
    W, H, M = 160 * len(groups) + 120, 460, 60
    img = Image.new("RGB", (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    d.text((M, 16), title, fill=(20, 20, 20))
    vals = [pick(r) for r in rows]
    vmax = cap or max((v for v in vals if v is not None), default=1)
    plot_h, base = H - 2 * M, H - M
    d.text((10, base - plot_h - 6), str(vmax), fill=(80, 80, 80))
    d.text((10, base - 6), "0", fill=(80, 80, 80))
    d.text((W - 110, 40), ylab, fill=(80, 80, 80))
    # recessive grid: one top gridline + the baseline (marks-and-anatomy)
    d.line([(M, base - plot_h), (W - 40, base - plot_h)],
           fill=(222, 222, 219))
    d.line([(M, base), (W - 40, base)], fill=(170, 170, 167))
    bw = 34
    for gi, g in enumerate(groups):
        cond = g["condition"]
        x0 = M + gi * 160
        for ai, arm in enumerate(ARMS):
            r = next(x for x in rows if x["arm"] == arm
                     and x["condition"] == cond)
            v = pick(r)
            x = x0 + ai * (bw + 6)
            if v is None:                     # the honest unfinished bar
                h = plot_h
                d.rectangle([x, base - h, x + bw, base],
                            fill=(225, 225, 225), outline=(120, 120, 120))
                d.text((x + 8, base - h + 6), "NEVER", fill=(40, 40, 40))
                continue
            h = int(v / vmax * plot_h)
            d.rectangle([x, base - h, x + bw, base], fill=COLORS[arm])
            d.text((x + 4, base - h - 14), str(v), fill=(60, 60, 60))
        d.text((x0 + 30, base + 8), SHORT.get(cond, cond), fill=(40, 40, 40))
    lx = M
    for arm in ARMS:
        d.rectangle([lx, 20, lx + 14, 34], fill=COLORS[arm])
        d.text((lx + 20, 22), arm, fill=(40, 40, 40))
        lx += 110
    img.save(path)


def main():
    args = [a for a in sys.argv[1:]]
    check = "--check" in args
    if check:
        args.remove("--check")
    if args:
        d0 = args[0]
    else:
        dirs = sorted(glob.glob(os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "out", "x1_sweep_*")))
        d0 = dirs[-1]
    rows = _rows(os.path.join(d0, "summary.json"))
    cdir = os.path.join(d0, "charts")
    os.makedirs(cdir, exist_ok=True)
    _bar_chart(rows, lambda r: r["goal_met_s"],
               "x1 mission COMPLETION (sim seconds; NEVER = unfinished "
               "bar)", "goal_met_s",
               path=os.path.join(cdir, "completion.png"))
    _bar_chart(rows, lambda r: r["decision_latency_s"]["med"],
               "x1 MEDIAN decision latency (s since its own latest "
               "landed input)", "latency s",
               path=os.path.join(cdir, "latency.png"))
    _bar_chart(rows, lambda r: r["tx_bytes"],
               "x1 comms OVERHEAD (tx bytes, whole mission)", "tx bytes",
               path=os.path.join(cdir, "comms.png"))
    if check:
        for n in ("completion", "latency", "comms"):
            p = os.path.join(cdir, f"{n}.png")
            if not (os.path.exists(p) and os.path.getsize(p) > 1000):
                print(f"FAIL: {p} missing/tiny")
                return 1
        print(f"CHARTS_OK ({len(rows)} rows -> charts/)")
        return 0
    print(f"wrote {cdir}/ (completion, latency, comms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
