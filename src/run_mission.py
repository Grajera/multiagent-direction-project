"""run_mission.py — THE yaml loader: scenarios/*.yaml -> the scenario
dict Rollout eats, run it, dump the five ledgers + scenario.json,
print the summary.
The yaml knob names (SCENARIOS.md) are the contract; this module is
the ONLY place that translates them.

mapping rules (each is a law, tested by the gate + pytest):
  world:      passed through — Rollout/World already speak these keys;
              bounds_m, when stated, must equal the real grid (+-500).
  fleet.kind  must be registered in AGENT_KINDS (agent/uav/c2 imported
              here = registration). an unregistered kind is a typo or a
              not-yet-built brain (hider) -> loud error, never the
              Scripted fallback: a mission silently run by stand-ins
              is a lie.
  c2.uplink   radio fields (r_m/bitrate_bps/latency_s/hello_s) merge
              into spec["radio"] (comms reads that); "to" stays in
              uplink (c2.py reads uplink.to). radio wins on overlap.
  confirm     lock_secs -> lock_secs, law -> lock_law, injected onto
              every rover and uav spec UNLESS the spec states its own.
  authority   must equal the control map the brains implement
              (mission_goal c2 / assignment uav / route agent /
              discrimination agent / confirm_accept c2 / work_action
              uav). ANY divergence (s3's vote/explore variants) is
              authority.py's job and raises honestly.
  seed        must be null (zero-RNG religion; a seed = a future law).
  need        confirm.need must be "one" (two_agents lands with
              authority.py).
  sites       pos 2-D -> Rollout stands the marker at ground+0.6;
              beacon: true is NOT implemented (discovery is HELLO +
              own pixels — a site beacon would skip that law).
  work        passed through, inert in v1 (nothing pushes yet; s2
              makes it matter).

determinism: seedless, dict-ordered, no clocks inside the sim. two
runs of the same yaml digest identical — the gate PROVES it on the
REAL s1 yaml end-to-end.

run `python3 -I src/run_mission.py` (no args) for
RUN_MISSION_CHECK_OK / _FAILED; with --scenario NAME it runs a mission.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml

import agent as _agent_mod      # import = AGENT_KINDS registration
import uav as _uav_mod
import c2 as _c2_mod
from rollout import AGENT_KINDS, Rollout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REAL_BOUNDS = [-500, -500, 500, 500]      # world_v1 grid: X0 -500, 201x5 m
CONTROL_AUTHORITY = {                     # the map the brains implement today
    "mission_goal": "c2",
    "assignment": "uav",
    "route": "agent",
    "discrimination": "agent",            # the law — never movable
    "confirm_accept": "c2",
    "work_action": "uav",
}


def scenario_path(name: str) -> str:
    p = os.path.join(ROOT, "scenarios", f"{name}.yaml")
    if not os.path.exists(p):
        raise FileNotFoundError(
            f"no scenario {name!r}: expected {p} (see SCENARIOS.md)")
    return p


def load_scenario(path: str) -> dict:
    """yaml text -> the scenario dict Rollout's docstring promises.
    Raises NotImplementedError (never silently ignores) for knobs whose
    law has no code yet — an honest error beats a fake run."""
    with open(path) as f:
        raw = yaml.safe_load(f)

    if raw.get("seed") is not None:
        raise NotImplementedError(
            "seed: only null is implemented — the sim is zero-RNG by law; "
            "a seed becomes lawful when there is randomness to order")

    auth = raw.get("authority", CONTROL_AUTHORITY)
    if auth != CONTROL_AUTHORITY:
        diff = {k: (auth.get(k), CONTROL_AUTHORITY.get(k))
                for k in set(auth) | set(CONTROL_AUTHORITY)
                if auth.get(k) != CONTROL_AUTHORITY.get(k)}
        raise NotImplementedError(
            f"authority map diverges from the implemented control map "
            f"(yaml -> control): {diff} — authority-map variants land "
            f"with authority.py (s3)")

    conf = raw.get("confirm", {})
    if conf.get("need", "one") != "one":
        raise NotImplementedError(
            f"confirm.need={conf.get('need')!r}: only 'one' is implemented; "
            f"two_agents lands with authority.py")
    if conf.get("law", "continuous") not in ("continuous", "cumulative"):
        raise ValueError(f"confirm.law must be continuous|cumulative, "
                         f"got {conf.get('law')!r}")

    world = dict(raw.get("world", {}))
    if world.get("bounds_m") is not None and list(world["bounds_m"]) != REAL_BOUNDS:
        raise ValueError(
            f"world.bounds_m {world['bounds_m']} != the real world_v1 grid "
            f"{REAL_BOUNDS} (X0=-500, CELL=5, N=201)")

    sites = [dict(s) for s in raw.get("sites", ())]
    for s in sites:
        if s.get("beacon"):
            raise NotImplementedError(
                f"sites[{s.get('name')}].beacon=true: site beacons are not "
                f"implemented — a site that announces itself would skip the "
                f"discovery law (HELLO fixes + own pixels)")

    fleet = {}
    for name, spec in raw["fleet"].items():
        spec = dict(spec)
        kind = spec.get("kind") or ("c2" if name == "c2" else
                                    "uav" if name == "uav" else "rover")
        if kind not in AGENT_KINDS:
            raise NotImplementedError(
                f"fleet.{name}.kind={kind!r} has no brain registered "
                f"(known: {sorted(AGENT_KINDS)}). hider.py/work.py land "
                f"with s5 — an unregistered kind must never fall through "
                f"to Scripted in a real mission")
        spec["kind"] = kind

        if kind == "c2":                      # uplink block carries the radio
            up = dict(spec.get("uplink", {}))
            rd = dict(spec.get("radio", {}))
            for k in ("r_m", "bitrate_bps", "latency_s", "hello_s"):
                if k in up:
                    rd[k] = up[k]            # uplink states the tier-1 link
            spec["radio"] = rd

        if kind in ("rover", "uav"):         # the 40 s law is scenario-level
            if "lock_secs" not in spec and "lock_secs" in conf:
                spec["lock_secs"] = conf["lock_secs"]
            if "lock_law" not in spec and "law" in conf:
                spec["lock_law"] = conf["law"]

        fleet[name] = spec

    scen = {
        "scenario": raw.get("scenario"),
        "variant": raw.get("variant", "base"),
        "mission_s": raw["mission_s"],
        "dt_s": raw["dt_s"],
        "world": world,
        "fleet": fleet,
        "sites": sites,
        "faults": list(raw.get("faults", ())),
        # Rollout ignores it, but the trace must carry the map that was in
        # force: check.py's AUTHORITY_OK gate scores against THIS, later
        # against whatever map a variant chose.
        "authority": auth,
    }
    return scen


# ------------------------------------------------------------------ summary

def goal_met(ro: Rollout):
    """(agent_name, decision_t) of the mission_goal/goal_met latch, or
    (None, None)."""
    for d in ro.decisions:
        if d["klass"] == "mission_goal" and d["chosen"] == "goal_met":
            return d["agent"], d["t"]
    return None, None


def print_summary(ro: Rollout, outdir: str | None = None):
    gm_agent, gm_t = goal_met(ro)
    audit = ro.audit_decisions()
    print(f"digest      {ro.digest()}")
    print(f"mission     {ro.scen['scenario']} variant {ro.scen['variant']} "
          f"({ro.mission_s:g} s, dt {ro.dt:g})")
    print(f"goal_met    {'YES' if gm_t is not None else 'NO'}"
          + (f" accepted by {gm_agent} at t={gm_t:g}" if gm_t is not None else ""))
    print(f"audit       {'clean' if not audit else f'{len(audit)} VIOLATIONS'}"
          + (f"  {audit[:3]}" if audit else ""))
    klasses: dict[str, int] = {}
    for d in ro.decisions:
        klasses[d["klass"]] = klasses.get(d["klass"], 0) + 1
    print(f"decisions   {len(ro.decisions)}  "
          + "  ".join(f"{k}={v}" for k, v in sorted(klasses.items())))
    for n in sorted(ro.batteries):
        b = ro.batteries[n]
        print(f"energy      {n:8s} left {b.left:8.2f} / {b.capacity:.0f} Wh"
              f"  spent " + " ".join(f"{k}:{v:.2f}"
                                     for k, v in sorted(b.spent.items())))
    parts = [e for e in ro.net.ledger if e["ev"] == "partition"]
    downs = [e for e in ro.net.ledger if e["ev"] == "fault"
             and (e.get("kind") or "").startswith("node_down")]
    print(f"comms       {len(ro.net.ledger)} ledger rows, "
          f"{len(parts)} partition events, {len(downs)} node_down faults")
    if outdir:
        print(f"out         {outdir}/  (5 .jsonl ledgers + scenario.json — "
              f"self-contained: `python3 -I src/check.py {outdir}` scores it)")


# --------------------------------------------------------------------- CLI

def run(scenario: str, variant: str | None, outdir: str | None) -> int:
    scen = load_scenario(scenario_path(scenario))
    if variant:
        scen["variant"] = variant
    stamp = time.strftime("%Y%m%d_%H%M%S")
    if outdir is None:
        outdir = os.path.join(ROOT, "out",
                              f"{scenario}_{scen['variant']}_{stamp}")
    ro = Rollout(scen).run()
    ro.dump(outdir)
    # the trace must be SELF-CONTAINED: check.py re-runs and re-scores
    # from this dir alone — no cli args, no hunting for the yaml.
    with open(os.path.join(outdir, "scenario.json"), "w") as f:
        json.dump({"source_path": scenario_path(scenario), "scen": scen},
                  f, sort_keys=True, indent=1)
    print_summary(ro, outdir)
    return 0 if not ro.audit_decisions() else 1


# ------------------------------------------------------------------- gate

def _check() -> int:
    """the loader gate loads the REAL s1 yaml — not a dict copy of it —
    runs the whole hierarchy on the REAL map, and demands the replay
    digest match, a clean audit, the accept, and every mapping rule."""
    ok: list[str] = []
    fail: list[str] = []

    def cond(msg, b):
        (ok if b else fail).append(msg)

    scen = load_scenario(scenario_path("s1_hier_control"))

    # mapping laws, on the REAL file:
    c2spec = scen["fleet"]["c2"]
    cond("c2 uplink radio merged (r 1500, 4800 bps, 0.5 s lat)",
         (c2spec["radio"]["r_m"], c2spec["radio"]["bitrate_bps"],
          c2spec["radio"]["latency_s"]) == (1500, 4800, 0.5))
    cond("c2 uplink.to kept for the brain", c2spec["uplink"]["to"] == "uav")
    cond("confirm block injected on uav+rovers (40 s continuous)",
         all(scen["fleet"][n].get("lock_secs") == 40
             and scen["fleet"][n].get("lock_law") == "continuous"
             for n in ("uav", "rover_a", "rover_b")))
    cond("uav hovers (move_mode: hover -> spawn z = ground+80)",
         scen["fleet"]["uav"].get("move_mode") == "hover")
    cond("uav fix window from yaml (max_fix_age_s 30)",
         scen["fleet"]["uav"].get("max_fix_age_s") == 30)
    cond("work blocks passed through inert",
         "work" in scen["fleet"]["rover_a"] and "work" in scen["fleet"]["rover_b"])
    cond("c2 carries the goal text", c2spec.get("goal") == "locate_and_confirm_crash")

    # honest refusals for knobs with no law yet: mutate the RAW yaml,
    # reload, demand NotImplementedError.
    def refuses2(label, yaml_mutate):
        import tempfile
        with open(scenario_path("s1_hier_control")) as f:
            raw = yaml.safe_load(f)
        yaml_mutate(raw)
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as g:
            yaml.safe_dump(raw, g)
            p = g.name
        try:
            load_scenario(p)
            cond(label, False)
        except NotImplementedError:
            cond(label, True)
        finally:
            os.unlink(p)

    refuses2("authority divergence (assignment: vote) -> NotImplementedError",
             lambda r: r["authority"].__setitem__("assignment", "vote"))
    refuses2("seed: 7 -> NotImplementedError", lambda r: r.__setitem__("seed", 7))
    refuses2("confirm.need: two_agents -> NotImplementedError",
             lambda r: r["confirm"].__setitem__("need", "two_agents"))
    refuses2("site beacon: true -> NotImplementedError",
             lambda r: r["sites"][0].__setitem__("beacon", True))
    refuses2("unregistered kind (hider) -> NotImplementedError",
             lambda r: r["fleet"]["rover_a"].__setitem__("kind", "hider"))

    # the full mission, twice, on the real map and the real file:
    a = Rollout(scen).run()
    b = Rollout(load_scenario(scenario_path("s1_hier_control"))).run()
    cond("double-run digest identical (DETERMINISM over the real s1)",
         a.digest() == b.digest())
    cond("decision audit clean (every cite landed)",
         a.audit_decisions() == [])
    gm_ag, gm_t = goal_met(a)
    cond("goal_met accepted (the whole chain completed)",
         gm_t is not None and gm_ag == "c2")
    kl = {d["klass"] for d in a.decisions}
    cond("every decision klass of the chain present "
         "(mission_goal/assignment/local_distinction/confirm_accept)",
         {"mission_goal", "assignment", "local_distinction",
          "confirm_accept"} <= kl)
    ch = {d["chosen"] for d in a.decisions}
    has = lambda pre: any(c.startswith(pre) for c in ch)
    cond("the chain markers ran: order -> accept_order -> task -> "
         "confirmed -> accept",
         all(has(p) for p in ("order:", "accept_order:", "task:",
                              "confirmed:", "accept:")))
    # s1 geometry is the discovery law in yaml-land: rover_a sits 394 m
    # off the uav's start and 426 m from its park over the site — always
    # beyond the min(450,250) m link, so its HELLO is NEVER heard and it
    # can never lawfully be tasked; rover_b (194 m) is heard and tasked.
    tasks = [e for e in a.net.ledger if e["ev"] == "send"
             and e["kind"] == "TASK"]
    cond("rover_a never heard, never tasked (discovery law, yaml land)",
         not [e for e in tasks if e["to"] == "rover_a"])
    cond("rover_b heard (194 m) and tasked",
         bool([e for e in tasks if e["to"] == "rover_b"]))

    if fail:
        print("RUN_MISSION_CHECK_FAILED")
        for m in fail:
            print("  FAIL", m)
        return 1
    print(f"RUN_MISSION_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="run a scenario from scenarios/*.yaml (CPU-only)")
    ap.add_argument("--scenario", help="scenario name, e.g. s1_hier_control "
                                       "(no args = run the self-check gate)")
    ap.add_argument("--variant", help="override the yaml 'variant:' label")
    ap.add_argument("--out", help="output dir (default out/<name>_<variant>_<stamp>/)")
    a = ap.parse_args()
    if a.scenario is None:
        sys.exit(_check())
    sys.exit(run(a.scenario, a.variant, a.out))
