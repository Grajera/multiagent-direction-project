"""check.py battery: all five gates pass a CLEAN s1 AND a CLEAN s2 trace
scored from their own dumps, and every gate CATCHES the tampering it
exists to catch — a gate that never fails is decor, not a gate."""
import json

import pytest

import check
import run_mission
from rollout import Rollout


def _dump_into(d, name):
    scen = run_mission.load_scenario(run_mission.scenario_path(name))
    ro = Rollout(scen).run()
    ro.dump(str(d))
    with open(d / "scenario.json", "w") as f:
        json.dump({"source_path": "test", "scen": scen}, f,
                  sort_keys=True, indent=1)
    return str(d)


@pytest.fixture(scope="module")
def trace(tmp_path_factory):
    return _dump_into(tmp_path_factory.mktemp("s1trace"), "s1_hier_control")


@pytest.fixture(scope="module")
def trace2(tmp_path_factory):
    return _dump_into(tmp_path_factory.mktemp("s2trace"), "s2_confirm40")


def clean(trace):
    return check.load_run(trace)


def test_all_five_gates_pass_a_clean_trace(trace):
    ok, lines = check.score(trace, quiet=True)
    assert ok, lines
    assert len(lines) == 5


def test_all_five_gates_pass_a_clean_s2_trace(trace2):
    """the wreck run is scored like anything else — including
    CONFIRM_LAW replaying the world_edits row for the post-push window."""
    ok, lines = check.score(trace2, quiet=True)
    assert ok, lines


def test_determinism_catches_an_edited_position_row(trace):
    d = clean(trace)
    d["positions"][100]["x"] += 1.0
    assert not check.check_determinism(d)[0]


def test_determinism_catches_a_dropped_shutdown_row(trace):
    d = clean(trace)
    if d["shutdowns"]:
        d["shutdowns"].pop()
    else:                                   # s1 batteries survive: fake one
        d["shutdowns"].append({"t": 1.0, "name": "uav", "ev": "SHUTDOWN",
                               "wh_capacity": 240.0})
    assert not check.check_determinism(d)[0]


def test_comms_catches_a_phantom_cite(trace):
    d = clean(trace)
    cited = [x for x in d["decisions"] if x["enabled_by"]]
    assert cited                            # s1 chain cites deliveries
    cited[0]["enabled_by"] = ["m999999"]    # never sent, never delivered
    assert not check.check_comms_audit(d)[0]


def test_comms_catches_a_late_cite(trace):
    """citing a msg that DID land — only AFTER the decision used it."""
    d = clean(trace)
    landed = [e for e in d["comms"] if e["ev"] == "deliver"]
    cited = [x for x in d["decisions"] if x["enabled_by"]]
    mid = [e["mid"] for e in landed if e["to"] == cited[0]["agent"]]
    cited[0]["enabled_by"] = [mid[-1]]
    cited[0]["t"] = min(cited[0]["t"],
                        [e["t"] for e in landed if e["mid"] == mid[-1]][0]) - 5
    assert not check.check_comms_audit(d)[0]


def test_authority_catches_owner_steal_and_basis_and_blind_sight(trace):
    d = clean(trace)
    for x in d["decisions"]:                # mission_goal is c2's klass
        if x["klass"] == "mission_goal":
            x["agent"] = "rover_a"
            break
    assert not check.check_authority(d)[0]

    d = clean(trace)
    d["decisions"][0]["basis"] = "whim"
    assert not check.check_authority(d)[0]

    d = clean(trace)
    ld = [x for x in d["decisions"] if x["klass"] == "local_distinction"]
    ld[0]["agent"] = "c2"                   # c2 has no camera in the yaml
    assert not check.check_authority(d)[0]


def test_confirm_law_catches_a_moved_eye(trace):
    """teleport the confirming agent outside resolve range during its
    own credited window — the pixels say NO, the gate must agree."""
    d = clean(trace)
    conf = [x for x in d["decisions"] if x["chosen"].startswith("confirmed:")]
    assert conf
    ag, tc = conf[0]["agent"], conf[0]["t"]
    spec = d["scen"]["fleet"][ag]
    lock, tempo = float(spec.get("lock_secs", 40)), float(spec["tempo_s"])
    moved = 0
    for p in d["positions"]:
        if p["name"] == ag and tc - lock <= p["t"] <= tc:
            p["x"] += 2000.0
            moved += 1
    assert moved > lock / tempo
    assert not check.check_confirm_law(d)[0]


def test_confirm_law_catches_a_fabricated_confirm(trace):
    """a confirmed: row at a t that no grid samples cover must not pass
    vacuously (no samples != every sample seen)."""
    d = clean(trace)
    conf = [x for x in d["decisions"] if x["chosen"].startswith("confirmed:")]
    conf[0]["t"] = 1200.0                   # past mission end
    assert not check.check_confirm_law(d)[0]


def test_energy_catches_broken_tx_and_negative_battery(trace):
    d = clean(trace)
    d["energy"][0]["wh_tx"] = 999.0
    assert not check.check_energy(d)[0]

    d = clean(trace)
    d["energy"][-1]["wh_left"] = -5.0
    assert not check.check_energy(d)[0]


def test_energy_catches_tx_inventing_sends(trace):
    """a consistent-looking row (balance intact) whose tx_n claims sends
    the comms ledger never recorded."""
    d = clean(trace)
    rows = [r for r in d["energy"] if r["tx_n"] > 0]
    r = rows[-1]
    rate = float(d["scen"]["fleet"][r["name"]]["draw_w"]["tx_wh_per_msg"])
    r["tx_n"] += 3
    r["wh_tx"] += 3 * rate                  # balance keeps holding...
    r["wh_left"] -= 3 * rate
    assert check.check_energy(d)[0] is False


def test_confirm_law_catches_s2s_stolen_world_edit(trace2):
    """delete the shove, keep its confirms: the credited window replays
    against the UN-pushed pile, geometry says NO, the gate must agree."""
    d = clean(trace2)
    assert d["world_edits"]
    d["world_edits"].clear()
    ok, msg = check.check_confirm_law(d)
    assert not ok, msg


def test_confirm_law_catches_an_edit_orphaned_from_its_decision(trace2):
    """the world changed but nobody DECIDED it — pair each edit to its
    work_done row or the dump is inventing spontaneous physics."""
    d = clean(trace2)
    e = d["world_edits"][0]
    d["decisions"] = [x for x in d["decisions"]
                      if x["chosen"] != f"work_done:{e['kind']}:{e['site']}"]
    ok, msg = check.check_confirm_law(d)
    assert not ok and "no paired" in msg.lower(), msg


def test_authority_catches_self_decided_work(trace2):
    """work permission rides the ORDER->TASK chain; flip the work_start
    basis to the rover's own wish and the map says NO."""
    d = clean(trace2)
    ws = [x for x in d["decisions"] if x["chosen"].startswith("work_start:")]
    assert ws
    ws[0]["basis"] = "own"
    ok, msg = check.check_authority(d)
    assert not ok, msg


def test_gate_self_check_green():
    """python3 -I src/check.py (no args): clean s1 + clean s2 + 8
    tamper catches (incl. stealing and orphaning s2's world edit, and
    forging either leg of a capped TASK handshake)."""
    assert check._check() == 0
