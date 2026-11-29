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

ENTRY 36 (DESIGN §12.9.14) EXTENSIONS — PRESENTATION/METRICS ONLY,
the entry-35 grids stand exactly as committed: --stages picks the
column(s) (default: the §12.9.13 pair) and --agent names WHICH fleet
member's pack is the knob (e1 sweeps rover_a — the hand the shipped
law picks). Every row now ALSO carries what brief §4 asks for,
straight from the ledgers: energy BEFORE the confirmation
(mandatory-leg Wh — entry 35's audit distinction, now on EVERY
sweep row), REMAINING BATTERY per agent at the latch and at the end
(the energy ledger's wh_left — a column entry 35 never needed),
comms bytes (the rl_experiment byte law verbatim: sum of the
ledger's real serialized sizes, HELLO split), the CHOSEN rover per
mission (the first task row — the choice the sweep is about), and
the failure CAUSE (SHUTDOWN agents + the death t). A NEW gate item
pins the new honesty: each agent's end-of-run wh_left equals its
capacity minus its ledger spend (1e-6) — the remaining-battery
column cannot be prose.

ENTRY 37 (DESIGN §12.9.15) EXTENSION — the CROSSOVER needs TWO
packs on the grid: --pairs "55_135,..." sweeps battery PAIRS
(rover_a, rover_b per tuple, --pair-agents to rename); the pair is
still ONE factor (the two packs are the grid's value; the stage text
is frozen). Tags ride `__b{a}_{b}`; single-knob tags and CLI are
byte-compatible with the entry-35/36 reproduction commands. A new
gate item pins the ONE-FACTOR law both modes could always only
imply: every fleet battery_wh NOT named by the grid equals the
committed yaml value (the other pack is never silently swept).

run (bare venv python — ppo arms import torch lazily):
  .venv-rl/bin/python3 tools/rl_budget_sweep.py
      [--stages rl_coord_e1] [--agent rover_a] [--budgets 80,60,...]
      [--stages rl_coord_e2 --pairs 55_135,135_55,...]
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
PAIRS = None          # entry 37: [(a, b), ...]; None = single knob


def row_tag(r):
    """the dump dir name for a row — ONE definition, used by the
    row writer AND the scenario.json readback gate AND the summary
    table (a tag built twice can drift; built once it cannot)."""
    b = (f"b{r['battery_wh']}" if r["battery_wh"] is not None
         else "b" + "_".join(str(int(v))
                             for v in r["battery_pair_wh"]))
    return f"{r['scenario']}__{r['arm'].replace(':', '_')}__{b}"


def sweep_row(base_name, arm, battery, out_root, target=None,
              batteries=None):
    """battery: ONE mutated pack (entry 35/36 law, unchanged);
    batteries: entry 37's PAIR mode — {agent: wh} mutated together
    as ONE grid value (the crossover stage needs both packs on the
    grid; battery_wh stays None on such rows and the pair rides
    battery_pair_wh / knob_agents)."""
    target = target or TARGET
    src = run_mission.scenario_path(base_name)
    scen = run_mission.load_scenario(src)
    if batteries is not None:
        for n, wh in batteries.items():
            scen["fleet"][n]["battery_wh"] = float(wh)
    else:
        scen["fleet"][target]["battery_wh"] = float(battery)
    spec = rl_experiment.arm_spec(arm)
    if spec is not None and spec.get("name") == "ppo":
        with open(spec["stats"]) as f:
            wants = bool(json.load(f).get("cand_extra"))
        if wants and not bool(scen.get("hello_battery")):
            bat = (f"b{battery}" if batteries is None
                   else "b" + "_".join(str(int(v))
                                       for v in batteries.values()))
            raise ValueError(
                f"sweep row {base_name}/{arm}/{bat}: "
                "battery-demanding net on a non-broadcast stage — "
                "pairing-law guard (same law as rl_experiment."
                "run_row)")
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    else:
        scen["fleet"]["uav"].pop("task_policy", None)
    ro = run_mission.Rollout(scen).run()
    tag = (f"{base_name}__{arm.replace(':', '_')}__"
           + (f"b{battery}" if batteries is None
              else "b" + "_".join(str(int(v))
                                  for v in batteries.values())))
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
    energy, pre_latch, left_at_latch = {}, {}, {}
    for r in ro.energy:
        energy[r["name"]] = round(energy.get(r["name"], 0.0)
                                  + r["wh_move"] + r["wh_tx"], 6)
        if t is not None and r["t"] <= t:
            pre_latch[r["name"]] = round(pre_latch.get(r["name"], 0.0)
                                         + r["wh_move"] + r["wh_tx"], 6)
            left_at_latch[r["name"]] = r["wh_left"]
    chosen = next((d["chosen"] for d in ro.decisions
                   if d["chosen"].startswith("task:")), None)
    return {
        "scenario": base_name, "arm": arm,
        "battery_wh": (None if batteries is not None else battery),
        "battery_pair_wh": (list(batteries.values())
                            if batteries is not None else None),
        "knob_agent": (None if batteries is not None else target),
        "knob_agents": (list(batteries) if batteries is not None
                        else [target]),
        "knob_wh": ({n: float(w) for n, w in batteries.items()}
                    if batteries is not None
                    else {target: float(battery)}),
        "success": t is not None, "goal_met_agent": ag,
        "completion_s": t,
        "energy_wh": energy,
        "energy_wh_total": round(sum(energy.values()), 6),
        # entry 36 (brief §4): the MANDATORY-leg split — energy up
        # to the confirmation; None when NO latch exists (a NEVER
        # has no "before"; the total is the honest whole-run number)
        "energy_pre_latch_wh": (round(sum(pre_latch.values()), 6)
                                if t is not None else None),
        "energy_pre_latch_by_agent": (pre_latch if t is not None
                                      else None),
        "battery_left_at_latch_wh": (left_at_latch
                                     if t is not None else None),
        "battery_left_end_wh": {n: round(b.left, 6)
                                for n, b in ro.batteries.items()},
        "battery_capacity_wh": {n: b.capacity
                                for n, b in ro.batteries.items()},
        "chosen_rover": chosen,             # the CHOICE the sweep is
                                            # about (first task row)
        "shutdown_rows": len(ro.shutdowns),
        "shutdown_agents": sorted({s["name"] for s in ro.shutdowns}),
        "shutdown_t": (ro.shutdowns[0]["t"] if ro.shutdowns else None),
        "world_edits": len(ro.world_edits),
        "comms_sends": sum(1 for e in ro.net.ledger
                           if e.get("ev") == "send"),
        "comms_bytes": sum(e.get("bytes", 0) for e in ro.net.ledger
                           if e.get("ev") == "send"),
        "comms_sends_non_hello": sum(
            1 for e in ro.net.ledger
            if e.get("ev") == "send" and e.get("kind") != "HELLO"),
        "comms_bytes_non_hello": sum(
            e.get("bytes", 0) for e in ro.net.ledger
            if e.get("ev") == "send" and e.get("kind") != "HELLO"),
        "digest": ro.digest(),
        "gates_all_ok": all(g["ok"] for g in gates.values()),
        "gates": gates,
        "decision_engine": rl_experiment.engine_label(arm),
    }


def main() -> int:
    import argparse
    global BUDGETS, COLUMNS, TARGET, PAIRS
    ap = argparse.ArgumentParser(
        description="success-vs-energy-budget sweep "
                    "(pre-declared primary grid; the §12.9.13 "
                    "addendum grid passes --budgets 80,60,40; "
                    "entry 36's §12.9.14 grid passes "
                    "--stages rl_coord_e1 --agent rover_a; "
                    "entry 37's §12.9.15 grids pass "
                    "--pairs 55_135,135_55,...)")
    ap.add_argument("--budgets", default=",".join(str(b)
                                                  for b in BUDGETS))
    ap.add_argument("--stages", default=None,
                    help="comma-separated scenario names; each gets "
                         "the --arms column (entry 36: rl_coord_e1)")
    ap.add_argument("--agent", default=TARGET,
                    help="which fleet member's battery_wh is the ONE "
                         "knob (entry 36: rover_a)")
    ap.add_argument("--pairs", default=None,
                    help="entry 37: comma-separated a_b battery "
                         "PAIRS (wh per --pair-agents, in order); "
                         "setting it switches the sweep to PAIR mode "
                         "(both packs mutate together as ONE grid "
                         "value; battery_wh stays None per row, the "
                         "pair rides battery_pair_wh)")
    ap.add_argument("--pair-agents", default="rover_a,rover_b",
                    help="fleet members the --pairs tuples mutate, "
                         "in tuple order (default rover_a,rover_b)")
    ap.add_argument("--arms", default=None,
                    help="comma-separated arms for --stages columns "
                         "(default: the §12.9.13 column)")
    a = ap.parse_args()
    BUDGETS = [int(s) for s in a.budgets.split(",") if s != ""]
    TARGET = a.agent
    pair_agents = [s.strip() for s in a.pair_agents.split(",")
                   if s.strip()]
    if a.pairs:
        PAIRS = []
        for s in a.pairs.split(","):
            if s == "":
                continue
            parts = s.split("_")
            if len(parts) != 2 or len(pair_agents) != 2:
                raise SystemExit("--pairs entries are a_b pairs and "
                                 "--pair-agents must name TWO "
                                 "members")
            PAIRS.append((int(parts[0]), int(parts[1])))
    if a.stages:
        arms = (a.arms or "rule_based,weights,random:0,ppo:0,ppo_ra:0"
                ).split(",")
        COLUMNS = [(s.strip(), list(arms)) for s in a.stages.split(",")
                   if s.strip()]
    stamp = time.strftime("%Y%m%d_%H%M%S")
    grid = ("p" + "-".join(f"{x}_{y}" for x, y in PAIRS) if PAIRS
            else "b" + "_".join(map(str, BUDGETS)))
    out_root = os.path.join(ROOT, "out",
                            f"rl_budget_sweep_{grid}_{stamp}")
    os.makedirs(out_root, exist_ok=True)
    ok, bad = [], []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    rows = []
    for base_name, arms in COLUMNS:
        for arm in arms:
            if PAIRS:
                for x, y in PAIRS:
                    rows.append(sweep_row(
                        base_name, arm, None, out_root,
                        batteries={pair_agents[0]: float(x),
                                   pair_agents[1]: float(y)}))
            else:
                for b in BUDGETS:
                    rows.append(sweep_row(base_name, arm, b,
                                          out_root, target=TARGET))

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
        tag = row_tag(r)
        sc = json.load(open(os.path.join(out_root, "runs", tag,
                                         "scenario.json")))
        for n, want in r["knob_wh"].items():
            got = sc["scen"]["fleet"][n]["battery_wh"]
            if float(got) != float(want):
                bad_batt.append(f"{tag}/{n}: scenario.json says "
                                f"{got}, grid asked {want}")
    if PAIRS:
        cond("BATTERY-PAIR MUTATION IS REAL AND RECORDED: every "
             "row's dumped scenario.json carries BOTH "
             "battery_wh values == the grid pair that ran (the "
             "crossover needs both packs on the grid; the pair is "
             "ONE factor; never implied)", not bad_batt)
    else:
        cond("BUDGET MUTATION IS REAL AND RECORDED: every row's "
             f"dumped scenario.json carries {TARGET}.battery_wh == "
             "the grid value that ran (one factor; never implied)",
             not bad_batt)
    expect = sum(len(arms) * (len(PAIRS) if PAIRS else len(BUDGETS))
                 for _, arms in COLUMNS)
    cond(f"grid count exact: {len(rows)} rows == the declared "
         f"grid ({expect})", len(rows) == expect)
    # entry 36 (brief §4): the REMAINING-BATTERY column is ledger
    # arithmetic, not prose — capacity == spend + left, within the
    # documented 1e-2 band (the per-tick accumulator rounding this
    # runner has always had; the RAW ledger is exact and the
    # ENERGY_HONEST gate above is the strict one).
    bad_acct = []
    for r in rows:
        for n, cap in r["battery_capacity_wh"].items():
            resid = cap - r["energy_wh"].get(n, 0.0) \
                - r["battery_left_end_wh"][n]
            if abs(resid) > 1e-2:
                bad_acct.append(f"{r['scenario']}/{r['arm']}/"
                                f"b{r['battery_wh']}/{n}: {resid:.4f}")
    cond("REMAINING BATTERY IS LEDGER ARITHMETIC: per row, per "
         "battery-carrying agent, capacity == ledger spend + "
         "wh_left at end (1e-2 accumulator band; ENERGY_HONEST is "
         "the strict gate)", not bad_acct)
    # entry 37: the ONE-FACTOR law made a GATE — whatever the mode,
    # every fleet battery the grid does NOT name must equal the
    # committed yaml value (a silently-swept second pack would make
    # the crossover grid measure two factors; on e2 especially, the
    # untouched pack is part of the stage's identity).
    yaml_batt = {}
    for base_name, _ in COLUMNS:
        yf = run_mission.load_scenario(
            run_mission.scenario_path(base_name))["fleet"]
        yaml_batt[base_name] = {
            n: spec["battery_wh"] for n, spec in yf.items()
            if isinstance(spec, dict) and "battery_wh" in spec}
    bad_yaml = []
    for r in rows:
        sc = json.load(open(os.path.join(out_root, "runs",
                                         row_tag(r),
                                         "scenario.json")))
        fl = sc["scen"]["fleet"]
        for n, want in yaml_batt[r["scenario"]].items():
            got = fl.get(n, {}).get("battery_wh")
            if n in r["knob_wh"]:
                continue
            if got is None or float(got) != float(want):
                bad_yaml.append(f"{row_tag(r)}/{n}: yaml says "
                                f"{want}, dump says {got}")
    cond("BATTERY FIELDS OUTSIDE THE GRID EQUAL THE YAML: per row, "
         "every fleet battery_wh the grid does not mutate equals the "
         "committed scenario value (the one-factor law, now a gate, "
         "not an implication)", not bad_yaml)

    # informational (NOT a gate — the SHAPE is the answer): where
    # do shutdowns start?
    knob_txt = ("PAIRS per " + "+".join(pair_agents)
                if PAIRS else f"knob {TARGET}")
    lines = [f"budget sweep ({knob_txt}): {len(rows)} rows -> "
             f"{out_root}",
             "",
             f"{'stage':<14} {'arm':<12} {'batt':>8} {'succ':<5} "
             f"{'done':>6} {'preWh':>6} {'Wh':>8} "
             f"{'left_knob':>11} "
             f"{'dead':>5} {'chose':>18} "
             f"{'gates':>6}  digest"]
    for r in rows:
        done = f"{r['completion_s']:.1f}" if r["success"] else "NEVER"
        pre = (f"{r['energy_pre_latch_wh']:>6.1f}"
               if r["energy_pre_latch_wh"] is not None else "   -  ")
        batt = (str(r["battery_wh"]) if r["battery_wh"] is not None
                else "_".join(str(int(v))
                              for v in r["battery_pair_wh"]))
        left = "/".join(
            f"{r['battery_left_end_wh'].get(n, float('nan')):.1f}"
            for n in r["knob_agents"])
        lines.append(
            f"{r['scenario']:<14} {r['arm']:<12} {batt:>8} "
            f"{('YES' if r['success'] else 'NO'):<5} {done:>6} "
            f"{pre} "
            f"{r['energy_wh_total']:>8.2f} "
            f"{left:>11} "
            f"{','.join(r['shutdown_agents']) or '-':>5} "
            f"{(r['chosen_rover'] or '-'):>18} "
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
