"""the yaml loader as law: scenarios/*.yaml -> scenario dict, with the
mapping rules pinned (uplink radio merge, confirm-block injection) and
every not-yet-implemented knob raising honestly instead of running a
fake mission. the e2e tests load REAL yaml — a mini on an empty world,
and the real s1 through the CLI run() — because the loader's whole
job is that the file and the code agree."""
import json
import os

import pytest
import yaml

from rollout import Rollout
from run_mission import load_scenario, run, scenario_path


# ------------------------------------------------------------- mapping laws

@pytest.fixture(scope="module")
def s1():
    return load_scenario(scenario_path("s1_hier_control"))


def test_c2_uplink_radio_merged(s1):
    """tier-1's link lives in the uplink block; comms reads spec['radio'],
    c2.py reads uplink['to'] — the loader feeds BOTH."""
    c2 = s1["fleet"]["c2"]
    assert (c2["radio"]["r_m"], c2["radio"]["bitrate_bps"],
            c2["radio"]["latency_s"]) == (1500, 4800, 0.5)
    assert c2["uplink"]["to"] == "uav"


def test_confirm_block_injected_not_clobbered(tmp_path):
    raw = yaml.safe_load(open(scenario_path("s1_hier_control")))
    raw["fleet"]["rover_a"]["lock_secs"] = 10        # spec states its own
    p = tmp_path / "t.yaml"
    with open(p, "w") as f:
        yaml.safe_dump(raw, f)
    scen = load_scenario(str(p))
    assert scen["fleet"]["rover_a"]["lock_secs"] == 10
    assert scen["fleet"]["rover_b"]["lock_secs"] == 40   # injected
    assert scen["fleet"]["rover_b"]["lock_law"] == "continuous"
    assert "lock_secs" not in scen["fleet"]["c2"]       # c2 has no dwell


def test_spawn_and_goal_keys_pass_through(s1):
    assert s1["fleet"]["uav"]["move_mode"] == "hover"  # -> spawn ground+80
    assert s1["fleet"]["uav"]["max_fix_age_s"] == 30
    assert s1["fleet"]["c2"]["goal"] == "locate_and_confirm_crash"
    assert "work" in s1["fleet"]["rover_a"]            # inert in v1, kept


# ------------------------------------------------- honest refusals (tmp yaml)

def _mutate(raw, path, val):
    t = raw
    parts = path.split(".")
    for k in parts[:-1]:
        t = t[int(k)] if isinstance(t, list) else t[k]
    last = parts[-1]
    if isinstance(t, list):
        t[int(last)] = val
    else:
        t[last] = val


def _bad(tmp_path, path, val):
    raw = yaml.safe_load(open(scenario_path("s1_hier_control")))
    _mutate(raw, path, val)
    p = tmp_path / "bad.yaml"
    with open(p, "w") as f:
        yaml.safe_dump(raw, f)
    return str(p)


@pytest.mark.parametrize("path,val,exc", [
    ("authority.assignment", "vote", NotImplementedError),   # s3 not built
    ("seed", 7, NotImplementedError),                        # zero-RNG law
    ("confirm.need", "three", NotImplementedError),          # entry 26 built one/two only
    ("sites.0.beacon", True, NotImplementedError),           # skips discovery
    ("fleet.rover_a.kind", "hider", NotImplementedError),    # s5 not built
    ("world.bounds_m", [-900, -900, 900, 900], ValueError),  # real grid is 500
])
def test_unimplemented_knobs_refuse(tmp_path, path, val, exc):
    with pytest.raises(exc):
        load_scenario(_bad(tmp_path, path, val))


def test_confirm_need_two_agents_loads_and_arms_the_laws(tmp_path):
    """entry 26: `confirm.need: two_agents` is NO LONGER a refusal —
    the loader TRANSLATES the verification policy onto the shipped
    laws: c2.confirm_required=2 and relay_provenance armed on every
    uav (so the relay names its original reporter and c2's distinct-
    confirmer count can actually see two voices). The 40 s dwell knobs
    ride UNCHANGED — verification changes WHO must confirm, never how
    long each one looks."""
    scen = load_scenario(_bad(tmp_path, "confirm.need", "two_agents"))
    assert scen["fleet"]["c2"]["confirm_required"] == 2
    assert all(sp["relay_provenance"] for sp in scen["fleet"].values()
               if sp["kind"] == "uav")
    assert scen["fleet"]["rover_a"]["lock_secs"] == 40


# ----------------------------------------------------------- e2e from yaml

MINI_YAML = """
scenario: mini_yaml
variant: test
mission_s: 120
dt_s: 0.1
seed: null
world: {empty: true}
fleet:
  c2:
    pos: [-400, 150]
    tempo_s: 10
    goal: locate_and_confirm_crash
    uplink: {to: uav, r_m: 1500, bitrate_bps: 4800, latency_s: 0.5}
    battery_wh: null
    draw_w: {}
  uav:
    start: [-200, 150]
    z_m: 80
    speed_m_s: 15
    move_mode: hover
    tempo_s: 2
    battery_wh: 500
    draw_w: {idle: 20, hover: 140, drive: 90, tx_wh_per_msg: 0.05}
    radio: {r_m: 450, bitrate_bps: 9600, latency_s: 0.5, hello_s: 10}
    camera: {focal_mm: 8.0, res_x: 1920, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
  rover_a:
    start: [10, -40]
    z_m: 2
    speed_m_s: 2.5
    tempo_s: 1
    roe: 2
    battery_wh: 600
    draw_w: {idle: 15, drive: 120, tx_wh_per_msg: 0.02}
    radio: {r_m: 250, bitrate_bps: 9600, latency_s: 0.2, hello_s: 5}
    camera: {focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
  rover_b:
    start: [-180, 120]
    z_m: 2
    speed_m_s: 2.5
    tempo_s: 1
    roe: 2
    battery_wh: 600
    draw_w: {idle: 15, drive: 120, tx_wh_per_msg: 0.02}
    radio: {r_m: 250, bitrate_bps: 9600, latency_s: 0.2, hello_s: 0}
    camera: {focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
confirm: {lock_secs: 40, law: continuous, need: one}
sites:
  - {name: crash_x, kind: crash, pos: [0.0, 0.0], beacon: false}
faults: []
"""


def test_mini_yaml_end_to_end(tmp_path):
    """a whole mini-hierarchy written in yaml on an empty world: the
    loader->Rollout->brains chain completes, audits clean, replays
    identical, and the never-beaconing rover stays untaskable."""
    p = tmp_path / "mini.yaml"
    p.write_text(MINI_YAML)
    scen = load_scenario(str(p))
    a = Rollout(scen).run()
    b = Rollout(load_scenario(str(p))).run()
    assert a.digest() == b.digest()
    assert a.audit_decisions() == []
    gm = [d for d in a.decisions
          if d["klass"] == "mission_goal" and d["chosen"] == "goal_met"]
    assert len(gm) == 1 and gm[0]["agent"] == "c2"
    tasks = [e for e in a.net.ledger if e["ev"] == "send"
             and e["kind"] == "TASK"]
    assert tasks and all(e["to"] == "rover_a" for e in tasks)  # hello_s 0 law


def test_site_pos_lands_on_the_ground(s1):
    """2-D site pos -> ground+0.6 happens in Rollout, but the loader must
    hand it the 2-D pos untouched for that law to fire."""
    assert s1["sites"][0]["pos"] == [-150.0, 250.0]


def test_cli_run_dumps_six_ledgers(tmp_path):
    """the exact RUN.md command path: scenario name -> out dir with the
    SIX .jsonl ledgers, exit 0, goal_met printed. s1's world_edits.jsonl
    is written EMPTY (the world was never touched) — the file's presence
    is the contract, not its rows."""
    out = str(tmp_path / "run1")
    assert run("s1_hier_control", None, out) == 0
    for what in ("positions", "energy", "decisions", "comms"):
        rows = [json.loads(l) for l in open(os.path.join(out, what + ".jsonl"))]
        assert rows, f"{what}.jsonl empty"
    for what in ("shutdowns", "world_edits"):
        assert os.path.exists(os.path.join(out, what + ".jsonl"))


def test_cli_run_decision_ledger_rematches(tmp_path):
    out = str(tmp_path / "run2")
    assert run("s1_hier_control", None, out) == 0
    rows = [json.loads(l) for l in open(os.path.join(out, "decisions.jsonl"))]
    assert [d for d in rows if d["chosen"] == "goal_met"]
    assert [d for d in rows if d["klass"] == "confirm_accept"]
    assert all(d["comms"] for d in rows)     # every row snapshots its links


def test_cli_run_s2_ledgers_a_real_world_edit(tmp_path):
    """s2 through the same CLI path: the wreck push shows up in
    world_edits.jsonl (non-empty this time) and the mission ends goal_met."""
    out = str(tmp_path / "run3")
    assert run("s2_confirm40", None, out) == 0
    edits = [json.loads(l)
             for l in open(os.path.join(out, "world_edits.jsonl"))]
    assert len(edits) == 1 and edits[0]["kind"] == "push_debris"
    rows = [json.loads(l) for l in open(os.path.join(out, "decisions.jsonl"))]
    assert [d for d in rows if d["chosen"] == "goal_met"]


# ------------------------------------------------------- entry 35
# (DESIGN §12.9.13): hello_battery is a scenario TOP-LEVEL knob; the
# loader PAIRS it — a broadcast with no watcher is as much a half-
# knob as a watcher with no broadcast — and the knob's cost is REAL:
# g4b is g4 plus the beacon bytes, and the digest MOVES.

def test_hello_battery_loader_pairs_battery_watch():
    on = load_scenario(scenario_path("rl_coord_g4b"))
    assert on["hello_battery"] is True
    assert on["fleet"]["uav"].get("battery_watch") is True
    off = load_scenario(scenario_path("rl_coord_g4"))
    assert off["hello_battery"] is False
    assert not off["fleet"]["uav"].get("battery_watch")
    # knob OFF as an EXPLICIT false is byte-identical to knob absent:
    # the default is the shipped law, not a new default.
    a = Rollout(load_scenario(scenario_path("rl_coord_g4"))).run()
    b = Rollout(off).run()
    assert a.digest() == b.digest()


def test_hello_battery_broadcast_moves_the_digest_and_the_ledger():
    parent = Rollout(load_scenario(scenario_path("rl_coord_g4"))).run()
    kid = Rollout(load_scenario(scenario_path("rl_coord_g4b"))).run()
    assert parent.digest() != kid.digest(), \
        "the beacon bytes pay real airtime — ra digests differ BY DESIGN"
    beacons = [e for e in kid.net.ledger
               if e["ev"] == "send" and e["kind"] == "HELLO"]
    assert beacons and any("battery_wh" in e["payload"]
                           for e in beacons)
    assert all("battery_wh" not in e["payload"] for e in
               (x for x in parent.net.ledger
                if x["ev"] == "send" and x["kind"] == "HELLO"))
