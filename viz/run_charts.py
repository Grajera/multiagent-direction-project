#!/usr/bin/env python3
"""PER-RUN RESEARCH CHARTS (DESIGN §12.5 entry 20; the user's priority
3: "charts only where measurements support them").

Reads ONE run dir and writes <run>/package/charts/*.png. Like
viz/x1_charts.py, this is a VIEW, never a second measurement: every
point comes from check.load_run + observe.Trace — the same laws the
audit, the HUD and the package summary use. A chart with no supporting
rows is SKIPPED with a printed reason instead of drawn from hope.

Charts (built only where the data exists):
  energy_wh_left.png   battery Wh-left series per agent (position
                       rows' own wh_left column — the capped honest
                       energy law already baked in)
  comms_tx.png         cumulative transmitted BYTES per agent (send
                       rows) + x marks at dropped sends (measured,
                       with the drop reasons in the legend line)
  timeline.png         the observe.key_events index on agent lanes —
                       discoveries, task/work rows, confirmations;
                       measured link cuts/restores on their own lane;
                       scenario-declared FAULTS and AUTHORITY EDGES on
                       a lane labeled GROUND TRUTH, with edges drawn
                       as dashed verticals — so a picture never blurs
                       "the world changed" with "the agent decided"
  authority_steps.png  the seat of each declared grant window over
                       time (half-open edges) — skipped when a policy
                       has no declared windows (the static map is in
                       summary.txt)

PALETTE: the dataviz skill's default light-mode categorical slots 1-3,
validated ALL-PAIRS (line series share one axis, so adjacency is not
enough) before writing a pixel:
  validate_palette.js "#2a78d6,#eb6834,#1baf7a" --mode light --pairs all
  -> all checks pass; worst CVD pair deltaE 9.2, worst normal 24.0;
  aqua sits at 2.74:1 contrast -> the RELIEF RULE ships with these
  charts: every series is direct-labeled by name and summary.txt is
  the table view. Series cap is THREE (the validated all-pairs trio);
  a fourth series is a loud FAIL, never a cycled hue. Colors follow
  entities, assigned by sorted name within each chart.

Marks: 2px lines, >=8px markers, recessive grid, legend whenever a
chart has >=2 series, text in ink tokens never series color, light
surface #fcfcfb (package PNGs are for papers/notes — one surface,
chosen, like viz/x1_charts.py).

Usage:
  python3 viz/run_charts.py <run_dir> [--into DIR]   (default DIR =
  <run>/package/charts)                                            """
import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import check
from observe import Trace

# the validated trio (see docstring; run the validator line before
# touching these hexes) + ink/surface tokens:
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e0dfdc"


def _font(sz, bold=False):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
         % ("-Bold" if bold else ""))
    try:
        return ImageFont.truetype(p, sz)
    except OSError:          # honest fallback, sized small but legible
        return ImageFont.load_default()


def _hex(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _slots(names):
    """categorical identity: sorted name -> fixed slot; > 3 is a loud
    FAIL (the validated all-pairs trio is the cap; past three, facet
    or fold to Other — never a cycled hue)."""
    ns = sorted(set(names))
    if len(ns) > 3:
        raise SystemExit(
            f"FAIL: series cap — {ns} is {len(ns)} series; the "
            "validated all-pairs palette carries THREE. Facet the "
            "chart or fold to Other; do NOT cycle a 4th hue.")
    return {n: SERIES[i] for i, n in enumerate(ns)}


def _fmt(v):
    return f"{v:g}"


class Plot:
    def __init__(self, w, h, title, sub, x0, x1, y0, y1, ylabel):
        self.im = Image.new("RGB", (w, h), _hex(SURFACE))
        self.d = ImageDraw.Draw(self.im)
        self.f, fb = _font(15), _font(15, True)
        self.fl, fbs = _font(12), _font(13, True)
        self.L, self.R, self.T, self.B = 78, w - 150, 64, h - 58
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.d.text((16, 12), title, font=fb, fill=_hex(INK))
        self.d.text((16, 36), sub, font=self.fl, fill=_hex(INK2))
        self.d.text((16, h - 34), "sim time t (s)", font=self.fl,
                    fill=_hex(INK2))
        self.d.text((12, self.T - 4), ylabel, font=self.fl,
                    fill=_hex(INK2))

    def X(self, t):
        return self.L + (t - self.x0) / (self.x1 - self.x0) * \
            (self.R - self.L)

    def Y(self, v):
        return self.B - (v - self.y0) / (self.y1 - self.y0) * \
            (self.B - self.T)

    def grid(self, yticks, xt):
        for v in yticks:
            y = self.Y(v)
            self.d.line([(self.L, y), (self.R, y)], fill=_hex(GRID),
                        width=1)
            self.d.text((self.L - 8 - 7 * len(_fmt(v)), y - 8), _fmt(v),
                        font=self.fl, fill=_hex(INK2))
        step = 10 ** math.floor(math.log10(xt / 6)) if xt else 1
        step = max(step, 10) if xt >= 60 else max(step, 1)
        for v in range(0, int(xt) + 1, step):
            x = self.X(v)
            self.d.line([(x, self.B), (x, self.B + 5)],
                        fill=_hex(INK2), width=1)
            self.d.text((x - 8, self.B + 8), _fmt(v), font=self.fl,
                        fill=_hex(INK2))
        self.d.line([(self.L, self.B), (self.R, self.B)],
                    fill=_hex(INK2), width=1)

    def poly(self, pts, col, w=2):
        """2px data line (mark spec); PIL 'curve' keeps long series
        smooth; chunk to keep point counts sane."""
        col = _hex(col)
        pts = [(self.X(t), self.Y(v)) for t, v in pts]
        for i in range(len(pts) - 1):
            self.d.line([pts[i], pts[i + 1]], fill=col, width=w)

    def label(self, x, y, s, col=None, anchor="la", small=False):
        self.d.text((x, y), s, font=self.fl if small else self.f,
                    fill=_hex(col or INK))

    def legend(self, entries):
        x, y = self.R + 12, self.T
        for col, s in entries:
            self.d.rounded_rectangle([x, y, x + 14, y + 14], 4,
                                     fill=_hex(col) if col else None,
                                     outline=_hex(INK2) if col is None
                                     else None)
            self.d.text((x + 20, y), s, font=self.fl, fill=_hex(INK))
            y += 22

    def save(self, path):
        self.im.save(path)


def _down(pts, n=900):
    if len(pts) <= n:
        return pts
    st = len(pts) / n
    return [pts[int(i * st)] for i in range(n)]


def chart_energy(run_dir, tr, t_end, out):
    ser = {}
    for n in tr.names:
        pts = [(p["t"], p["wh_left"]) for p in tr.positions
               if p["name"] == n and p.get("wh_left") is not None]
        if pts:
            ser[n] = pts
    if len(ser) < 1:
        return "energy_wh_left: SKIPPED — no battery rows in the " \
               "ledgers (off-map agents carry none)"
    c = max(max(v for _, v in p) for p in ser.values())
    hi = int(math.ceil(c / 50.0) * 50)
    p = Plot(1400, 520, "Battery, Wh left — position rows' own "
             "wh_left column", "capped honest energy law; 0 baseline; "
             "no interpolation between rows", 0, t_end, 0, hi, "Wh")
    p.grid([v for v in range(0, hi + 1, hi // 5)], t_end)
    m = _slots(ser)
    for n, pts in ser.items():
        p.poly(_down(pts), m[n])
        p.label(p.R + 8, p.Y(pts[-1][1]) - 8, f"{n} {_fmt(pts[-1][1])}")
    p.legend([(m[n], n) for n in sorted(ser)])
    p.save(os.path.join(out, "energy_wh_left.png"))
    return f"energy_wh_left.png ({len(ser)} series)"


def chart_comms(run_dir, tr, t_end, out):
    """Fleet cumulative bytes by FLOW direction — three series, the
    all-pairs cap honored. Per-agent tx/rx/drops ride in summary.txt
    (the table view); a per-sender chart here would need FOUR hues and
    the validated trio carries three."""
    def cum(rows, tkey):
        """cumulative BYTES stamped at the flow's own clock: sends at
        t_sent, drops at t_sent (the instant the radio lost them),
        deliveries at landing t."""
        pts, tot = [], 0
        for e in sorted(rows, key=lambda x: x[tkey]):
            tot += e.get("bytes", 0)
            pts.append((e[tkey], tot))
        return pts
    ser = {"sent": cum(tr.sends, "t_sent"),
           "delivered": cum([e for e in tr.comms
                             if e.get("ev") == "deliver"], "t"),
           "dropped": cum(tr.drops, "t_sent")}
    ser = {k: v for k, v in ser.items() if v}
    if not ser:
        return "comms_tx: SKIPPED — no comms rows"
    hi = max(v for p in ser.values() for _, v in p)
    hi = int(math.ceil(hi / 1000.0) * 1000) or 1000
    p = Plot(1400, 520, "Fleet cumulative bytes by flow — comms rows "
             "(send / deliver / drop)",
             "measured bytes on every row; per-agent tallies are in "
             "summary.txt (the table view); x marks = drop rows",
             0, t_end, 0, hi, "bytes")
    p.grid([v for v in range(0, hi + 1, max(hi // 5, 1))], t_end)
    m = _slots(ser)
    for n, pts in ser.items():
        p.poly(_down(pts), m[n])
        if n == "dropped":               # >=8px marks with a surface
            for t, v in pts:             # ring so overlaps stay open
                x, y = p.X(t), p.Y(v)
                p.d.line([(x - 4, y - 4), (x + 4, y + 4)],
                         fill=_hex(m[n]), width=2)
                p.d.line([(x - 4, y + 4), (x + 4, y - 4)],
                         fill=_hex(m[n]), width=2)
        p.label(p.R + 8, p.Y(pts[-1][1]) - 8,
                f"{n} {_fmt(pts[-1][1])} B")
    p.legend([(m[n], n) for n in sorted(ser)])
    p.save(os.path.join(out, "comms_tx.png"))
    return f"comms_tx.png ({len(ser)} series, {len(tr.drops)} drop " \
           "marks)"


_MARK = {"sight": "circle", "confirmed": "diamond",
         "mission_complete": "diamond", "order": "diamond",
         "task_issued": "square", "task_accepted": "square",
         "task_rejected": "square", "task_retry": "square",
         "task_timed_out": "square", "task_released": "square",
         "work_refused": "triangle", "work_started": "triangle",
         "work_done": "triangle", "shutdown": "triangle"}


def _mark(d, shape, x, y, r, fill):
    if shape == "circle":
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill,
                  outline=_hex(SURFACE))
    elif shape == "square":
        d.rounded_rectangle([x - r, y - r, x + r, y + r], 3, fill=fill,
                            outline=_hex(SURFACE))
    elif shape == "triangle":
        d.polygon([(x, y - r), (x - r, y + r), (x + r, y + r)],
                  fill=fill, outline=_hex(SURFACE))
    else:
        d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)],
                  fill=fill, outline=_hex(SURFACE))


def chart_timeline(run_dir, tr, t_end, out):
    ev = tr.key_events()
    if not ev:
        return "timeline: SKIPPED — the key-events index is empty"
    agent_lanes = tr.names
    link_lane = "LINKS (measured)"
    ground_lane = "GROUND TRUTH (scenario-declared)"
    lanes = agent_lanes + [link_lane, ground_lane]
    h = 96 + 62 * len(lanes)
    p = Plot(1400, h, "Key events — the observe.key_events index "
             "(same law as the window's event screenshots)",
             "shape = event family (circle sight | square task | "
             "triangle work | diamond order/confirm/complete); "
             "dashed verticals = authority window edges",
             0, t_end, -0.6, len(lanes) - 0.4, "")
    p.grid([], t_end)     # x ticks only; lane labels carry the y axis
    # the trio can only color THREE series, and the lanes carry FOUR
    # agents — so hue colors the battery agents and c2 wears ink:
    # the LANE + shape carry identity, never color alone.
    batt = {p2["name"] for p2 in tr.positions
            if p2.get("wh_left") is not None}
    m = _slots([n for n in agent_lanes if n in batt])
    for i, n in enumerate(lanes):
        y = p.Y(i)
        p.d.text((12, y - 8), n, font=p.fl,
                 fill=_hex(INK2 if i >= len(agent_lanes) else INK))
    for e in ev:
        if e["kind"] in ("authority_change",):
            x = p.X(e["t"])          # dashed vertical + label
            y0 = p.T
            while y0 < p.B:
                p.d.line([(x, y0), (x, min(y0 + 6, p.B))],
                         fill=_hex(INK2), width=2)
                y0 += 11
            p.d.text((x + 3, p.T + 2), f"t={_fmt(e['t'])}",
                     font=p.fl, fill=_hex(INK2))
            continue
        if e["kind"] in ("fault",):
            lane = ground_lane
            col, shape = INK2, "square"
        elif e["kind"] in ("comms_cut", "comms_restore", "partition"):
            lane = link_lane
            col, shape = (INK2, "triangle" if e["kind"] != "partition"
                          else "diamond")
        else:
            lane = e["agent"] if e["agent"] in agent_lanes else None
            if lane is None:
                continue
            col, shape = m.get(lane, INK2), _MARK.get(e["kind"],
                                                      "circle")
        x, y = p.X(e["t"]), p.Y(lanes.index(lane))
        r = 10 if e["kind"] == "mission_complete" else 7
        _mark(p.d, shape, x, y, r, _hex(col))
    p.legend([(INK2, "dashed = authority edge (GROUND)"),
              (INK2, "lane GROUND = declared fault"),
              (INK2, "lane LINKS = measured link rows"),
              (INK2, "c2 markers wear ink (lane carries identity)")])
    p.save(os.path.join(out, "timeline.png"))
    return f"timeline.png ({len(ev)} events, {len(lanes)} lanes)"


def chart_authority(run_dir, tr, t_end, out):
    grants = tr.scen.get("authority_grants") or []
    if not grants:
        return "authority_steps: SKIPPED — no declared grant windows " \
               "(static map is printed in summary.txt)"
    klasses = sorted({g[2] for g in grants})
    edges = sorted({g[0] for g in grants} | {g[1] for g in grants})
    p = Plot(1400, 460, "Authority seat per declared grant window — "
             "half-open [t0, t1)", "replayed from the scenario's own "
             "map (GROUND TRUTH), exactly the map_at the audit "
             "replays", 0, t_end, -0.5, len(klasses) - 0.5, "")
    m = _slots({tr.policy.map_at(e - 1e-9).get(k) or "none"
                for k in klasses for e in edges} |
               {tr.policy.map_at(e).get(k) or "none"
                for k in klasses for e in edges})
    for i, k in enumerate(klasses):
        y = p.Y(i)
        p.d.text((12, y - 8), k, font=p.fl, fill=_hex(INK))
        xs = [0.0] + edges + [t_end]
        for a, b in zip(xs, xs[1:]):
            seat = tr.policy.map_at((a + b) / 2 if b > a else b + 1e-9)
            p.d.line([(p.X(a), y), (p.X(b), y)],
                     fill=_hex(m.get(seat.get(k) or "none", INK2)),
                     width=3)
        for e in edges:                    # half-open step: closed at
            x = p.X(e)                     # t0, OPEN at t1
            seat_now = tr.policy.map_at(e)
            p.d.ellipse([x - 4, y - 4, x + 4, y + 4],
                        fill=_hex(SURFACE), width=2,
                        outline=_hex(m.get(seat_now.get(k) or "none",
                                           INK2)))
    p.legend([(m[t], f"seat: {t}") for t in sorted(set(m))])
    p.save(os.path.join(out, "authority_steps.png"))
    return f"authority_steps.png ({len(klasses)} klasses)"


def build(run_dir, out):
    os.makedirs(out, exist_ok=True)
    d = check.load_run(run_dir)
    tr = Trace.load(run_dir)
    t_end = max((p["t"] for p in tr.positions), default=0.0)
    return [f(run_dir, tr, t_end, out) for f in
            (chart_energy, chart_comms, chart_timeline,
             chart_authority)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--into", default=None)
    args = ap.parse_args()
    out = args.into or os.path.join(args.run_dir.rstrip("/"),
                                    "package", "charts")
    try:
        lines = build(args.run_dir, out)
    except SystemExit as e:      # the series-cap FAIL, printed once
        print(e)
        return 1
    for l in lines:
        print("  " + l)
    print(f"RUN_CHARTS_OK ({len(lines)} charts -> {out})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
