#!/usr/bin/env python3
"""tools/rl_budget_sweep.py — the success-vs-energy-BUDGET curve
(entry 35, DESIGN §12.9.13 pre-declared grid): the resource axis
MEASURED, not narrated. CPU-ONLY; no pinned scenario touched — the
sweep mutates ONE number (fleet.rover_b.battery_wh) in a LOADED
scenario dict in memory, never on disk, and every row's dump carries
the scenario.json it actually ran (the honest record).

Grid (pre-declared in §12.9.13, fixed BEFORE any result was seen):
    stages  g4  (blind battery)   x arms [rule_based, weights,
            random:0, ppo:0, ppo_ra:0]
            g4b (hello_battery — the SAME stage with battery
                 broadcast: ppo_ev:0 rides this column ONLY; the
                 runner's half-knob guard refuses it on g4)
    rover_b battery_wh in {600, 300, 200, 140, 100}
Battery is the ONE factor: scenario text, mask, gates, authority,
arm checkpoints — all identical across the column. What the sweep
reports per row: success, completion_s, per-agent energy, SHUTDOWN
rows (a killed rover is a LEDGER fact, never prose), world_edits,
comms, digest, five gates. No success-vs-budget SHAPE is asserted
as a gate — the shape IS the research answer; the gate pins the
apparatus (every row's five gates; every row's scenario.json
carries exactly the requested battery; the grid count exact).

run (bare venv python — ppo arms import torch lazily):
  .venv-rl/bin/python3 tools/rl_budget_sweep.py
prints RL_BUDGET_SWEEP_OK and writes out/rl_budget_sweep_<stamp>/.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import run_mission                        # noqa: E402
import check                              # noqa: E402
import rl_experiment                      # noqa: E402

BUDGETS = [600, 300, 200, 140, 100]
COLUMNS = [("rl_coord_g4", ["rule_based", "weights", "random:0",
                            "ppo:0", "ppo_ra:0"]),
           ("rl_coord_g4b", ["rule_based", "weights", "random:0",
                             "ppo:0", "ppo_ra:0", "ppo_ev:0"])]
TARGET = "rover_b"


def sweep_row(base_name, arm, battery, out_root):
    src = run_mission.scenario_path(base_name)
    scen = run_mission.load_scenario(src)
    scen["fleet"][TARGET]["battery_wh"] = float(battery)
    spec = rl_experiment.arm_spec(arm)
    if spec is not None and spec.get("name") == "ppo":
        with open(spec["stats"]) as f:
            wants = bool(json.load(f).get("cand_extra"))
        if wants and not bool(scen.get("hello_battery")):
            raise ValueError(
                f"sweep row {base_name}/{arm}/b{battery}: "
                "battery-demanding net on a non-broadcast stage — "
                "pairing-law guard (same law as rl_experiment."
                "run_row)")
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    else:
        scen["fleet"]["uav"].pop("task_policy", None)
    ro = run_mission.Rollout(scen).run()
    tag = f"{base_name}__{arm.replace(':', '_')}__b{battery}"
    d = os.path.join(out_root, "runs", tag)
    ro.dump(d)
    with open(os.path.join(d, "scenario.json"), "w") as f:
        json.dump({"source_path": src, "scen": scen}, f,
                  sort_keys=True, indent=1)
    gates = {}
    dd = check.load_run(d)
    for name, fn in (("DETERMINISM", check.check_determinism),
                     ("COMMS_AUDIT_OK", check.check_comms_audit),
                     ("AUTHORITY_OK", check.check_authority),
                     ("CONFIRM_LAW_OK", check.check_confirm_law),
                     ("ENERGY_HONEST", check.check_energy)):
        k, msg = fn(dd)
        gates[name] = {"ok": bool(k), "msg": msg}
    ag, t = run_mission.goal_met(ro)
    energy = {}
    for r in ro.energy:
        energy[r["name"]] = round(energy.get(r["name"], 0.0)
                                  + r["wh_move"] + r["wh_tx"], 6)
    return {
        "scenario": base_name, "arm": arm, "battery_wh": battery,
        "success": t is not None, "goal_met_agent": ag,
        "completion_s": t,
        "energy_wh": energy,
        "energy_wh_total": round(sum(energy.values()), 6),
        "shutdown_rows": len(ro.shutdowns),
        "shutdown_agents": sorted({s["name"] for s in ro.shutdowns}),
        "world_edits": len(ro.world_edits),
        "comms_sends": sum(1 for e in ro.net.ledger
                           if e.get("ev") == "send"),
        "digest": ro.digest(),
        "gates_all_ok": all(g["ok"] for g in gates.values()),
        "gates": gates,
        "decision_engine": rl_experiment.engine_label(arm),
    }


def main() -> int:
    import argparse
    global BUDGETS
    ap = argparse.ArgumentParser(
        description="success-vs-energy-budget sweep "
                    "(pre-declared primary grid; the §12.9.13 "
                    "addendum grid passes --budgets 80,60,40)")
    ap.add_argument("--budgets", default=",".join(str(b)
                                                  for b in BUDGETS))
    a = ap.parse_args()
    BUDGETS = [int(s) for s in a.budgets.split(",") if s != ""]
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_root = os.path.join(ROOT, "out",
                            f"rl_budget_sweep_{'b' + '_'.join(map(str, BUDGETS))}_{stamp}")
    os.makedirs(out_root, exist_ok=True)
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    rows = []
    for base_name, arms in COLUMNS:
        for arm in arms:
            for b in BUDGETS:
                rows.append(sweep_row(base_name, arm, b, out_root))

    failed = [f"{r['scenario']}/{r['arm']}/b{r['battery_wh']}"
              for r in rows if not r["gates_all_ok"]]
    cond(f"apparatus law: all {len(rows)} sweep rows pass ALL FIVE "
         "gates (a battery-killed run is still a law-abiding run)",
         not failed)
    # the mutation is REAL and RECORDED: every dump's scenario.json
    # carries exactly the requested battery (read back from disk,
    # not from memory — the record must match the run).
    bad_batt = []
    for r in rows:
        tag = (f"{r['scenario']}__{r['arm'].replace(':', '_')}"
               f"__b{r['battery_wh']}")
        sc = json.load(open(os.path.join(out_root, "runs", tag,
                                         "scenario.json")))
        got = sc["scen"]["fleet"][TARGET]["battery_wh"]
        if float(got) != float(r["battery_wh"]):
            bad_batt.append(f"{tag} scenario.json says {got}")
    cond("BUDGET MUTATION IS REAL AND RECORDED: every row's dumped "
         f"scenario.json carries {TARGET}.battery_wh == the grid "
         "value that ran (one factor; never implied)", not bad_batt)
    expect = sum(len(arms) * len(BUDGETS) for _, arms in COLUMNS)
    cond(f"grid count exact: {len(rows)} rows == the pre-declared "
         f"{expect} (§12.9.13)", len(rows) == expect)

    # informational (NOT a gate — the SHAPE is the answer): where
    # do shutdowns start?
    lines = [f"budget sweep: {len(rows)} rows -> {out_root}",
             "",
             f"{'stage':<14} {'arm':<12} {'batt':>5} {'succ':<5} "
             f"{'done':>6} {'Wh':>8} {'dead':>5} {'edits':>6} "
             f"{'gates':>6}  digest"]
    for r in rows:
        done = f"{r['completion_s']:.1f}" if r["success"] else "NEVER"
        lines.append(
            f"{r['scenario']:<14} {r['arm']:<12} {r['battery_wh']:>5} "
            f"{('YES' if r['success'] else 'NO'):<5} {done:>6} "
            f"{r['energy_wh_total']:>8.2f} "
            f"{','.join(r['shutdown_agents']) or '-':>5} "
            f"{r['world_edits']:>6} "
            f"{('OK' if r['gates_all_ok'] else 'FAIL'):>6}  "
            f"{r['digest'][:12]}")
    txt = "\n".join(lines) + "\n"
    with open(os.path.join(out_root, "sweep.json"), "w") as f:
        json.dump(rows, f, sort_keys=True, indent=1)
    with open(os.path.join(out_root, "summary.txt"), "w") as f:
        f.write(txt)
    print(txt, end="")

    if bad:
        print("RL_BUDGET_SWEEP_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"RL_BUDGET_SWEEP_OK ({len(ok)} items) -> {out_root}")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    sys.exit(main())
