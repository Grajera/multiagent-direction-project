#!/usr/bin/env python3
"""x1_scoreboard.py — the x1 comparison table, READ FROM THE DUMPS.

No re-run, no re-simulation: run_mission.py wrote the arm out dirs,
check.py grades each one, and this tool only AGGREGATES the seven x1
metrics (DESIGN §12) from the ledgers, so the numbers here can never
disagree with what check.py audited. Default = the latest
out/x1_<arm>_base_* per arm; pass dirs explicitly to pin a capture.

usage:  python3 -I tools/x1_scoreboard.py [out_dir ...]

metrics (the ones the x1 directive asked for — failures and timeouts
are COUNTED, never hidden):
  completion            mission_goal/goal_met latch t, or STALL(None)
  first_command         t of the arm's first task: decision (any tier)
  decision_latency      task-row t minus when its enabled_by cites LANDED
                        on the deciding agent (deliver rows; max over
                        cites = when ALL the cited evidence was in hand).
                        NOTE: comms.py lets a HELLO beacon reuse the mid
                        of the point-send before it (a known quirk), so
                        a cite lookup can match both rows — the scoreboard
                        takes the LATEST matching delivery, the honest
                        worst case for "was the evidence in hand".
  comms_overhead        msg sends / deliveries / total bytes
  task_outcomes         task: issues, accepted, rejected, retries,
                        timed_out, wait rows (none_eligible/none_fix)
  energy Wh             per agent: used = battery - wh_left(last row);
                        rows are per-tick deltas, so the idle+move and
                        tx shares are SUMS over the agent's rows
  authority_compliance  check.py's gate verdicts for that dir, verbatim
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "src"))

import check  # the same gates the auditors run; verdicts are READ, not redone

ARMS = ("centralized", "delegated", "adaptive")
PREFIXES = ("task:", "task_retry:", "task_timed_out:", "task_accepted",
            "task_rejected", "none_eligible", "none_fix")


def rows(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def collect(d):
    dec = rows(os.path.join(d, "decisions.jsonl"))
    net = rows(os.path.join(d, "comms.jsonl"))
    en = rows(os.path.join(d, "energy.jsonl"))
    ed = rows(os.path.join(d, "world_edits.jsonl"))
    scen = json.load(open(os.path.join(d, "scenario.json")))["scen"]

    goal = [r["t"] for r in dec if r["klass"] == "mission_goal"
            and r["chosen"] == "goal_met"]
    tasks = [r for r in dec if r["chosen"].startswith("task:")]

    # deliver index: what LANDED on each agent, by mid (kind-blind — the
    # mid-quirk above; latest match = honest worst case for the cite)
    deliv = {}
    for e in net:
        if e["ev"] == "deliver":
            deliv.setdefault((e["to"], e["mid"]), []).append(e["t"])

    lats = []
    for r in tasks:
        ts = [max(deliv[(r["agent"], m)]) for m in (r["enabled_by"] or [])
              if (r["agent"], m) in deliv]
        if ts:
            lats.append(r["t"] - max(ts))

    counts = {p: sum(1 for r in dec if r["chosen"].startswith(p))
              for p in PREFIXES}
    sends = [e for e in net if e["ev"] == "send"]
    dels = [e for e in net if e["ev"] == "deliver"]

    # energy rows carry PER-TICK deltas (idle draw rides wh_move too), so
    # shares are SUMS over an agent's rows; used = battery - last wh_left.
    last, tot = {}, {}
    for e in en:
        last[e["name"]] = e
        s = tot.setdefault(e["name"], [0.0, 0.0, 0])
        s[0] += e["wh_move"]
        s[1] += e["wh_tx"]
        s[2] += e["tx_n"]
    energy = {}
    for n in ("c2", "uav", "rover_a", "rover_b"):
        batt = scen["fleet"].get(n, {}).get("battery_wh")
        if n not in last or batt is None:
            continue                  # unpowered/absent agent: no claim
        energy[n] = dict(used=batt - last[n]["wh_left"],
                         base=tot[n][0], tx=tot[n][1], tx_n=tot[n][2],
                         wh_left=last[n]["wh_left"],
                         capped=last[n]["capped"])

    ok, verdict = check.score(d, quiet=True)
    return dict(dir=d, goal=goal[0] if goal else None,
                first_cmd=min((r["t"] for r in tasks), default=None),
                lats=lats, sends=len(sends), dels=len(dels),
                bytes=sum(e.get("bytes", 0) for e in sends),
                counts=counts, world_edits=len(ed), energy=energy,
                check_ok=ok, verdict=verdict)


def main():
    dirs = sys.argv[1:]
    if not dirs:
        for a in ARMS:
            dirs.append(max(glob.glob(f"out/x1_{a}_base_*")))
    got = [collect(d) for d in dirs]
    names = [os.path.basename(d).split("_base_")[0][3:] for d in dirs]

    def line(label, vals):
        print(f"{label:26s}" + "".join(f"{v:>28s}" for v in vals))

    print(f"{'metric':26s}" + "".join(f"{n:>28s}" for n in names))
    line("mission_completion_t", [f"{g['goal']:.1f}" if g["goal"]
                                  is not None else "STALL(None)"
                                  for g in got])
    line("first_command_t", [f"{g['first_cmd']:.1f}" if g["first_cmd"]
                             is not None else "-" for g in got])
    line("latency_s min/med/max", [(f"{min(g['lats']):.1f}/"
                                    f"{sorted(g['lats'])[len(g['lats']) // 2]:.1f}/"
                                    f"{max(g['lats']):.1f}") if g["lats"]
                                   else "-" for g in got])
    line("comms sends/delivers", [f"{g['sends']}/{g['dels']}" for g in got])
    line("comms bytes", [str(g["bytes"]) for g in got])
    for p in PREFIXES:
        line(p, [str(g["counts"][p]) for g in got])
    line("world_edits", [str(g["world_edits"]) for g in got])
    for n in ("c2", "uav", "rover_a", "rover_b"):
        line(f"energy Wh used {n}",
             [(f"{g['energy'][n]['used']:.1f} (idle/mv {g['energy'][n]['base']:.1f}"
               f" tx {g['energy'][n]['tx']:.2f})") if n in g["energy"]
              else "-" for g in got])
    for g in got:
        print(f"\n{g['dir']}: check.py -> "
              f"{'ALL GATES OK' if g['check_ok'] else 'GATES FAILED'}")
        for v in g["verdict"]:
            print("   ", v)


if __name__ == "__main__":
    main()
