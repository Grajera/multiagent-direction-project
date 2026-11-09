"""s2 — the WRECK scenario, tested from the yaml up: the loader's wreck
laws (footprint, double aerial_blind, derived work draws, target_site)
REFUSE a yaml that lies about the world; the run then does the whole
middle-man chain for real — ORDER names target_site, the UAV relays
work_ok without inventing either, rover_b's 400 work rows bill EXACTLY
80.0 Wh, the shove lands in world_edits BEFORE the world changes, and
both eyes open at t_edit. And the counterfactual: delete rover_b's work
block and nothing in the world ever moves — goal_met goes NO."""
import json

import pytest
import yaml

import run_mission
from rollout import Rollout


@pytest.fixture(scope="module")
def s2trace(tmp_path_factory):
    d = tmp_path_factory.mktemp("s2trace")
    scen = run_mission.load_scenario(
        run_mission.scenario_path("s2_confirm40"))
    ro = Rollout(scen).run()
    ro.dump(str(d))
    with open(d / "scenario.json", "w") as f:
        json.dump({"source_path": "test", "scen": scen}, f,
                  sort_keys=True, indent=1)
    return str(d)


def _s2_rows(d):
    import check
    return check.load_run(d)


# ------------------------------------------------------- loader laws in the yaml

def test_loader_derives_work_energy_and_arms_only_rover_b():
    scen = run_mission.load_scenario(
        run_mission.scenario_path("s2_confirm40"))
    rb = scen["fleet"]["rover_b"]
    # 80 Wh over 40 s DERIVES to exactly 7200 W — the yaml states human
    # units, the loader does the arithmetic, the ledger bills the result.
    assert rb["draw_w"]["push_debris"] == 7200.0
    assert rb["work_action"] == {"kind": "push_debris", "secs": 40.0,
                                 "lane_r_m": 12.0}
    ra = scen["fleet"]["rover_a"]
    assert "work_action" not in ra            # lane-less block stays inert
    assert ra["draw_w"]["push_debris"] == 7200.0   # derived but never armed
    assert scen["fleet"]["c2"]["target_site"] == "crash_w"


@pytest.fixture()
def s2_raw():
    return yaml.safe_load(open(run_mission.scenario_path("s2_confirm40")))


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


def _tampered(tmp_path, raw):
    p = tmp_path / "s2bad.yaml"
    with open(p, "w") as f:
        yaml.safe_dump(raw, f)
    return str(p)


def test_wreck_laws_refuse_a_lying_yaml(tmp_path, s2_raw):
    # unknown site knob -> honest refusal, never a silently-ignored key
    s2_raw["sites"][0]["buried"] = True
    with pytest.raises(NotImplementedError):
        run_mission.load_scenario(_tampered(tmp_path, s2_raw))

    # c2 may only name a site that EXISTS in the world
    raw = yaml.safe_load(open(run_mission.scenario_path("s2_confirm40")))
    raw["fleet"]["c2"]["target_site"] = "crash_q"
    with pytest.raises(ValueError):
        run_mission.load_scenario(_tampered(tmp_path, raw))

    # footprint that does not cover the marker -> the yaml lied
    raw = yaml.safe_load(open(run_mission.scenario_path("s2_confirm40")))
    raw["sites"][0]["wreck_footprint"] = [400.0, 400.0, 460.0, 460.0]
    with pytest.raises(ValueError):
        run_mission.load_scenario(_tampered(tmp_path, raw))

    # rover_only_lock:true on a spot an aerial camera CAN clear -> lied
    raw = yaml.safe_load(open(run_mission.scenario_path("s2_confirm40")))
    raw["sites"][0]["pos"] = [-150.0, 250.0]      # s1's OPEN crash_a
    raw["sites"][0]["wreck_footprint"] = [-157.0, 243.0, -143.0, 257.0]
    with pytest.raises(ValueError):
        run_mission.load_scenario(_tampered(tmp_path, raw))


# ------------------------------------------------------------- the run's story

def test_the_push_happens_once_paired_and_ledgered(s2trace):
    d = _s2_rows(s2trace)
    assert len(d["world_edits"]) == 1
    e = d["world_edits"][0]
    assert (e["agent"], e["site"], e["kind"]) == \
        ("rover_b", "crash_w", "push_debris")
    assert len(e["boxes"]) == 4              # House_6 + roof + chim + pad
    pair = [x for x in d["decisions"] if x["klass"] == "work"
            and x["chosen"] == f"work_done:{e['kind']}:{e['site']}"]
    assert len(pair) == 1 and abs(pair[0]["t"] - e["t"]) < 1e-6


def test_work_permission_rode_the_order_not_the_rovers_wish(s2trace):
    d = _s2_rows(s2trace)
    ws = [x for x in d["decisions"]
          if x["chosen"].startswith("work_start:")]
    assert ws and all(x["agent"] == "rover_b" and x["basis"] == "order"
                      and x["enabled_by"] for x in ws)


def test_energy_bills_the_push_exactly_80_wh(s2trace):
    d = _s2_rows(s2trace)
    rows = [r for r in d["energy"] if r["name"] == "rover_b"
            and r["mode"] == "push_debris"]
    assert len(rows) == 400                  # 40 s / 0.1 s dt
    tot = sum(r["wh_move"] for r in rows)
    assert abs(tot - 80.0) < 1e-6            # no free shovelling


def test_the_shove_opened_both_eyes_within_one_poll_each(s2trace):
    """the push reopens BOTH cameras on the real map — rover_b (tempo 1 s)
    resolves at the edit instant, the uav (tempo 2 s) at its very next
    poll: the edit lands between its polls, and the ledger says exactly
    that. Each then holds its own 40 s lock from its OWN saw — the
    confirm law credited twice, at its own tempo, not a shared clock."""
    d = _s2_rows(s2trace)
    t_ed = d["world_edits"][0]["t"]
    tempo = {a: float(s["tempo_s"]) for a, s in d["scen"]["fleet"].items()}
    saws = {x["agent"]: x["t"] for x in d["decisions"]
            if x["chosen"].startswith("saw:")}
    assert set(saws) == {"rover_b", "uav"}
    assert saws["rover_b"] == t_ed           # the shovel polls at the push
    assert t_ed < saws["uav"] <= t_ed + tempo["uav"]   # next poll, honestly
    cons = {x["agent"]: x["t"] for x in d["decisions"]
            if x["chosen"].startswith("confirmed:")}
    assert set(cons) == {"rover_b", "uav"}
    for a in cons:                           # the 40 s law, per eye
        assert cons[a] == saws[a] + 40.0
    gm = [x for x in d["decisions"] if x["chosen"] == "goal_met"]
    assert len(gm) == 1 and gm[0]["agent"] == "c2"


def test_no_work_block_means_nothing_moves(tmp_path, s2_raw):
    """THE counterfactual: keep every spawn, radio and ORDER identical,
    delete rover_b's work block — the mission runs, comms flow, and the
    world is never touched: zero world edits, zero confirms, goal NO."""
    del s2_raw["fleet"]["rover_b"]["work"]
    scen = run_mission.load_scenario(_tampered(tmp_path, s2_raw))
    ro = Rollout(scen).run()
    assert ro.world_edits == []
    assert not [x for x in ro.decisions if x["chosen"].startswith("confirmed:")]
    assert not [x for x in ro.decisions if x["chosen"] == "goal_met"]


def test_s2_double_run_digest_identical():
    a = Rollout(run_mission.load_scenario(
        run_mission.scenario_path("s2_confirm40"))).run()
    b = Rollout(run_mission.load_scenario(
        run_mission.scenario_path("s2_confirm40"))).run()
    assert a.digest() == b.digest()
