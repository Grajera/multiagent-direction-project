#!/usr/bin/env python3
"""tools/ppo_demo.py — the entry-34 class VIDEO: a side-by-side
replay of the SAME rl_coord_b stage under the rule-based baseline
(left) and the trained PPO arm (right), built ONLY from the two
rows' committed run dirs — positions.jsonl draws the paths,
decisions.jsonl draws the decision events, scenario.json draws the
sites and world boxes, world_edits.jsonl marks the goal latch. No
simulation is re-run, nothing is invented, and NO frame shows a
state the sim never recorded.

HONESTY (spec: "do not misrepresent replayed trajectories or
abstract sensors as physical autonomy"): the footer states on every
frame that this is a REPLAY of SIM LEDGERS with ABSTRACT sensors and
task abstractions — no rendering physics, no camera, no GPU, no
Isaac.

The demo story the audit (entry 33) predicts and the eval measures:
at the post-ban fork on stage b the legal set is [task, wait]; a
policy that DIVERTS onto the already_tasked hand closes the mission
at ~270 s, while one that HOLDS closes at ~60 s. The event layer
marks every uav POLICY decision — task (open ">" marker) vs HOLD
(open "o" marker) — at its recorded time, and the goal latch (the
world_edits row) appears when it lands.

run `.venv-rl/bin/python3 tools/ppo_demo.py
  --eval out/<ppo_eval_dir> [--ppo-seed 0] [--stage rl_coord_b]
  [--every 0.5] [--fps 30] [--out deliverables/ppo_b_hold_divert.mp4]`
(or --rule/--ppo to name the two row dirs explicitly). Prints
PPO_DEMO_OK + the mp4 path + per-panel event counts.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                        # noqa: E402
import matplotlib.animation as mplanimation            # noqa: E402
import imageio_ffmpeg                                  # noqa: E402

C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"   # validated trio
INK, MUTED, GRID = "#1a1a18", "#6b6a66", "#e8e6e1"
SURFACE = "#fcfcfb"
plt.rcParams.update({"figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})


def _rows(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def _load_run(run_dir):
    for need in ("positions.jsonl", "decisions.jsonl", "scenario.json"):
        if not os.path.exists(os.path.join(run_dir, need)):
            raise SystemExit(f"FATAL: {run_dir} has no {need} — the demo "
                             "reads ONLY committed run dirs")
    pos = _rows(os.path.join(run_dir, "positions.jsonl"))
    dec = _rows(os.path.join(run_dir, "decisions.jsonl"))
    deaths = _rows(os.path.join(run_dir, "shutdowns.jsonl")) \
        if os.path.exists(os.path.join(run_dir, "shutdowns.jsonl")) else []
    scen = json.load(open(os.path.join(run_dir, "scenario.json")))["scen"]
    edits = _rows(os.path.join(run_dir, "world_edits.jsonl")) \
        if os.path.exists(os.path.join(run_dir, "world_edits.jsonl")) else []
    label = None
    notes_p = os.path.join(run_dir, "notes.jsonl")
    if os.path.exists(notes_p):
        for n in _rows(notes_p):
            if "policy_id" in n:
                label = n["policy_id"]
                break
    posmap = {}
    for p in pos:
        posmap.setdefault(p["name"], []).append((p["t"], p["x"], p["y"]))
    return dict(dir=run_dir, pos=pos, posmap=posmap, dec=dec, scen=scen,
                edits=edits, deaths=deaths, label=label)


def _policy_events(dec):
    """the uav POLICY decisions only — task:<rover>:<site> and
    hold:<site> rows written by the consult path; every other ledger
    row is reflex, rover-local, or comms plumbing."""
    out = []
    for d in dec:
        if d["agent"] != "uav":
            continue
        c = d["chosen"]
        if c.startswith("task:") and not c.startswith("task_"):
            out.append((float(d["t"]), "task", c))
        elif c.startswith("hold:"):
            out.append((float(d["t"]), "hold", c))
    return out


class Panel:
    def __init__(self, ax, run, x0, x1, y0, y1):
        self.run = run
        self.ev = _policy_events(run["dec"])
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        # entry 41: boxes are optional decor — the live_seam/x1 worlds
        # carry terrain, not boxes; drawing nothing there is honest,
        # crashing on an absent decorative layer is not.
        for b in run["scen"]["world"].get("boxes", []):
            (bx0, by0, _), (bx1, by1, _) = b
            ax.add_patch(plt.Rectangle((bx0, by0), bx1 - bx0, by1 - by0,
                                       facecolor="#e8e6e1",
                                       edgecolor=GRID, lw=0.5, zorder=1))
        for s0 in run["scen"]["sites"]:
            ax.annotate(s0["name"], tuple(s0["pos"]), fontsize=7,
                        color=MUTED, ha="center", va="bottom", zorder=2)
        self.mark = {"uav": ("^", C1), "c2": ("s", MUTED),
                     "rover_a": ("o", C2), "rover_b": ("o", C3)}
        self.hist = {k: ax.plot([], [], lw=1.2, color=v[1],
                                alpha=0.45)[0]
                     for k, v in self.mark.items()}
        self.cur = {k: ax.plot([], [], marker=v[0], ls="", ms=9,
                               mfc=v[1], mec="white", mew=1.2,
                               zorder=4)[0]
                    for k, v in self.mark.items()}
        self.evs = {k: ax.plot([], [], marker=v, ls="", ms=12,
                               mfc="none",
                               mec=C2 if k == "hold" else C1,
                               mew=1.6, zorder=3)[0]
                    for k, v in (("hold", "o"), ("task", ">"))}
        # entry 41: SHUTDOWN ledger rows get VISIBLE — an X at the
        # dead hand's LAST recorded pose with its t and declared pack
        # capacity cited; a demo of a policy failure that cannot show
        # the failure is a demo of the wrong thing. Positions are the
        # posmap rows (never invented); absent file -> zero marks.
        self.death_marks = []
        for sh in run.get("deaths", []):
            rows = run["posmap"].get(sh["name"], [])
            prev = [(x, y) for (tt, x, y) in rows if tt <= float(sh["t"])]
            if not prev:
                continue
            mk = ax.plot([prev[-1][0]], [prev[-1][1]], marker="x", ls="",
                         ms=13, color="#a12622", mew=2.4, zorder=5)[0]
            tx = ax.text(prev[-1][0] + 6, prev[-1][1] - 14,
                         f"SHUTDOWN {sh['name']} t={float(sh['t']):.1f} "
                         f"cap {float(sh.get('wh_capacity', 0)):.0f} Wh",
                         fontsize=7, color="#a12622")
            mk.set_alpha(0.0)
            tx.set_alpha(0.0)
            self.death_marks.append((float(sh["t"]), mk, tx))
        # faults ride the SCENARIO's own declared rows: labeled
        # GROUND TRUTH (the world changed), never as an agent decision
        # (observe.key_events law, same split the timeline HUD prints).
        self.fault_lines = []
        for i, f in enumerate(run["scen"].get("faults", [])):
            kind = f.get("kind")
            who = (f"{f['pair'][0]}<->{f['pair'][1]}" if "pair" in f
                   else f.get("radio", "?"))
            at = float(f.get("at_s", 0.0))
            until = f"{float(f['until_s']):.1f}" if f.get("until_s") else "PERMANENT"
            tx = ax.text(x0 + 30, y1 - 20 * (1 + len(run.get("edits", [])) + i),
                         f"{kind} {who} at t={at:.1f} until {until} "
                         "(scenario-declared GROUND TRUTH)",
                         fontsize=7.5, color="#8a5a00")
            tx.set_visible(False)
            self.fault_lines.append((at, tx))
        self.latches = [ax.text(x0 + 30, y1 - 20 * (1 + i),
                                f"world edit (goal latch) at t="
                                f"{float(e['t']):.1f} s",
                                fontsize=7.5, color="#1b6a3f")
                        for i, e in enumerate(run["edits"])]
        for lt in self.latches:
            lt.set_visible(False)

    def draw(self, t):
        for name, rows in self.run["posmap"].items():
            pts = [(x, y) for (tt, x, y) in rows if tt <= t]
            if not pts:
                continue
            self.hist[name].set_data([p[0] for p in pts],
                                     [p[1] for p in pts])
            self.cur[name].set_data([pts[-1][0]], [pts[-1][1]])
        ex, ey = {"hold": [], "task": []}, {"hold": [], "task": []}
        urows = self.run["posmap"].get("uav", [])
        for (te, kind, _c) in self.ev:
            if te > t:
                continue
            prev = [(x, y) for (tt, x, y) in urows if tt <= te]
            if prev:
                ex[kind].append(prev[-1][0])
                ey[kind].append(prev[-1][1])
        for kind in ("hold", "task"):
            self.evs[kind].set_data(ex[kind], ey[kind])
        for lt, e in zip(self.latches, self.run["edits"]):
            lt.set_visible(float(e.get("t", 1e12)) <= t)
        for at, tx in self.fault_lines:
            tx.set_visible(at <= t)
        for te, mk, tx in self.death_marks:
            a = 1.0 if te <= t else 0.0
            mk.set_alpha(a)
            tx.set_alpha(a)
        n_h = sum(1 for e in self.ev if e[0] <= t and e[1] == "hold")
        n_t = sum(1 for e in self.ev if e[0] <= t and e[1] == "task")
        return n_t, n_h


def main() -> int:
    ap = argparse.ArgumentParser(description="ppo-vs-rule side-by-side "
                                 "replay video from committed ledgers")
    ap.add_argument("--eval", help="experiment run dir (picks the two "
                    "stage rows under runs/<stage>/…)")
    ap.add_argument("--rule", help="explicit rule_based row dir")
    ap.add_argument("--ppo", help="explicit ppo row dir")
    ap.add_argument("--ppo-seed", default="0")
    ap.add_argument("--stage", default="rl_coord_b")
    ap.add_argument("--every", type=float, default=0.5,
                    help="sample period in sim seconds")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--out", default=os.path.join(ROOT, "deliverables",
                                                  "ppo_b_hold_divert.mp4"))
    ap.add_argument("--label-left", default=None,
                    help="entry 41: honest arm title for the LEFT panel "
                         "(default keeps the classic 'rule-based "
                         "baseline' — but a feasibility-heuristic or "
                         "refuse-cell row must be NAMED as what the "
                         "grid row says it is, never relabeled as the "
                         "baseline it is not)")
    ap.add_argument("--label-right", default=None)
    a = ap.parse_args()
    if not (a.rule and a.ppo):
        if not a.eval:
            raise SystemExit("FATAL: give --eval, or both --rule and --ppo")
        a.rule = os.path.join(a.eval, "runs", a.stage, "rule_based")
        a.ppo = os.path.join(a.eval, "runs", a.stage, f"ppo_{a.ppo_seed}")
    L, R = _load_run(a.rule), _load_run(a.ppo)
    if L["scen"]["scenario"] != R["scen"]["scenario"]:
        raise SystemExit("FATAL: the two rows are different scenarios — "
                         "the demo compares SAME-stage runs only")
    scen = L["scen"]
    mission_s = float(scen["mission_s"])
    tend = min(max(p["t"] for p in L["pos"]),
               max(p["t"] for p in R["pos"]), mission_s)
    times = [round(float(t), 2) for t in numpy.arange(0.0,
                                                      tend + 1e-9,
                                                      a.every)]
    xs = [p["x"] for p in L["pos"]] + [p["x"] for p in R["pos"]]
    ys = [p["y"] for p in L["pos"]] + [p["y"] for p in R["pos"]]
    x0, x1 = min(xs) - 60, max(xs) + 60
    y0, y1 = min(ys) - 60, max(ys) + 60

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(11.0, 5.6))
    pL, pR = Panel(axL, L, x0, x1, y0, y1), Panel(axR, R, x0, x1, y0, y1)
    labL = a.label_left or "rule-based baseline"
    labR = a.label_right or "trained PPO arm"
    axL.set_title(f"{labL} — row " + os.path.basename(a.rule))
    axR.set_title(f"{labR} — row " + os.path.basename(a.ppo)
                  + (f"  [{R['label']}]" if R["label"] else ""))
    fig.suptitle(f"{scen['scenario']}: {labL} (left) vs {labR} "
                 f"(right) — the hold-or-divert fork, replayed from the "
                 f"sim's own ledgers", fontsize=11)
    fig.text(0.5, 0.012, "REPLAY of SIMULATOR LEDGERS (positions.jsonl / "
             "decisions.jsonl / world_edits.jsonl) — ABSTRACT sensors and "
             "task abstractions, not physical robots; no frame was "
             "generated beyond what the sim recorded",
             ha="center", fontsize=7.5, color=MUTED)
    txt = fig.text(0.5, 0.055, "", ha="center", fontsize=8.5)

    def update(i):
        t = times[i]
        lt, lh = pL.draw(t)
        rt, rh = pR.draw(t)
        txt.set_text(f"sim t = {t:6.1f} s   |   left: {lt} task / {lh} "
                     f"hold   |   right: {rt} task / {rh} hold")
        return []

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # mpl >=3.3 resolves ffmpeg off rcParams (imageio-ffmpeg bundles its
    # own binary — same one the repo's visual_playback tool uses):
    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
    writer = mplanimation.FFMpegWriter(fps=a.fps, codec="libx264",
                                       extra_args=["-pix_fmt", "yuv420p"])
    ani = mplanimation.FuncAnimation(fig, update, frames=len(times),
                                     interval=40)
    ani.save(a.out, writer=writer)
    evL, evR = pL.ev, pR.ev
    print(f"  rule row: {a.rule}")
    print(f"  ppo  row: {a.ppo}")
    print(f"  events: rule {len(evL)} policy decisions "
          f"({sum(1 for e in evL if e[1] == 'hold')} hold), "
          f"ppo {len(evR)} ({sum(1 for e in evR if e[1] == 'hold')} hold)")
    print(f"  frames {len(times)} @ {a.fps} fps (every {a.every} sim-s) "
          f"over t<={tend}")
    print(f"PPO_DEMO_OK -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
