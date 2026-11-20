"""authority.py as LAW (DESIGN §12.5 step 1, 2026-11-20): the map of
who may decide what became DATA — policies over the same six decision
classes. These tests pin the shipped map byte-for-byte (the s1/s2
digests measured exactly it), the authorized/unauthorized matrix per
policy, the comms law BY SIGNATURE (no Policy method even accepts
comms state), the delegation SPLIT (may_delegate answers permission,
never an executor), every config lie refusing loudly, and the loader
seam: the flat yaml form still resolves, policy: delegated re-runs to
an IDENTICAL digest (arms = configs, not physics), centralized RUNS
now — and honestly stalls on the shipped radios, the brains that seat
it landed 2026-11-20 — while maps seating a klass on an owner no
decision site implements still refuse before a single act."""
import inspect
import json
import os

import pytest
import yaml

import authority
from authority import (CENTRALIZED, CONTROL, DELEGABLE, DELEGATED,
                       DECISION_KLASSES, LEDGER_KLASS, TIERS, Policy,
                       divergences, resolve)
from rollout import Rollout
from run_mission import goal_met, load_scenario, run, scenario_path

# the map s1/s2 measured under — digests f9c1cde0…/056dce25… are pinned
# to EXACTLY these six values; authority.py must never drift from them.
SHIPPED = {"mission_goal": "c2", "assignment": "uav", "route": "agent",
           "discrimination": "agent", "confirm_accept": "c2",
           "work_action": "uav"}


def _mutated_yaml(base, mutate, tmp_path):
    raw = yaml.safe_load(open(scenario_path(base)))
    mutate(raw)
    p = tmp_path / "mut.yaml"
    with open(p, "w") as f:
        yaml.safe_dump(raw, f)
    return str(p)


# ------------------------------------------------------- the shipped map

def test_default_policy_is_the_shipped_map():
    p = resolve(None)
    assert p.name == "control"
    assert p.map == SHIPPED
    assert authority.BRAINS_IMPLEMENT is CONTROL
    assert authority.POLICIES["control"] is CONTROL


def test_flat_yaml_form_still_resolves():
    """the six-key block s1/s2 shipped remains valid — same map, named
    'yaml'; the trace format and the existing yamls stay untouched."""
    for name in ("s1_hier_control", "s2_confirm40"):
        raw = yaml.safe_load(open(scenario_path(name)))
        p = resolve(raw["authority"])
        assert p.map == SHIPPED and p.name == "yaml"


def test_delegated_arm_is_the_shipped_map_by_name():
    assert DELEGATED == CONTROL
    for form in ("delegated", {"policy": "delegated"}):
        p = resolve(form)
        assert p.name == "delegated" and p.map == SHIPPED
    assert divergences(DELEGATED) == {}


def test_centralized_differs_at_exactly_the_middleman_legs():
    assert divergences(CENTRALIZED) == {
        "assignment": ("c2", "uav"), "work_action": ("c2", "uav")}
    # route/discrimination CANNOT centralize: an eye where the camera
    # isn't, and wheels the tier-1 never physically turns.
    assert CENTRALIZED["route"] == "agent"
    assert CENTRALIZED["discrimination"] == "agent"


def test_ledger_klass_names_match_the_gate_trick():
    """check.py has scored `work` rows under the work_action key and
    `local_distinction` rows under discrimination since s2 — authority.py
    must know the same renaming or its holder() is fiction."""
    assert LEDGER_KLASS["work_action"] == "work"
    assert LEDGER_KLASS["discrimination"] == "local_distinction"
    assert LEDGER_KLASS["mission_goal"] == "mission_goal"
    assert LEDGER_KLASS["confirm_accept"] == "confirm_accept"
    assert LEDGER_KLASS["assignment"] == "assignment"
    assert LEDGER_KLASS["route"] is None      # a route is an action, not a row


# ------------------------------------------------ authorized / unauthorized

@pytest.mark.parametrize("name,kind,klass,allowed", [
    ("c2", "c2", "mission_goal", True),
    ("uav", "uav", "mission_goal", False),
    ("rover_b", "rover", "mission_goal", False),
    ("uav", "uav", "assignment", True),
    ("c2", "c2", "assignment", False),
    ("rover_b", "rover", "assignment", False),
    ("rover_b", "rover", "route", True),
    ("c2", "c2", "route", False),
    ("rover_b", "rover", "discrimination", True),
    ("uav", "uav", "discrimination", True),
    ("rover_b", "rover", "confirm_accept", False),
    ("uav", "uav", "confirm_accept", False),
    ("c2", "c2", "confirm_accept", True),
    ("uav", "uav", "work_action", True),
    ("rover_b", "rover", "work_action", False),
])
def test_control_holds_matrix(name, kind, klass, allowed):
    """the exact authority s1/s2 ran under: authorized decisions pass,
    unauthorized refuse — (agent name, fleet kind) vs the tier."""
    assert resolve(None).holds(name, kind, klass) is allowed


def test_centralized_moves_the_legs_it_moves():
    z = resolve({"policy": "centralized"})
    assert not z.holds("uav", "uav", "assignment")
    assert not z.holds("uav", "uav", "work_action")
    assert z.holds("c2", "c2", "assignment")
    assert z.holds("c2", "c2", "work_action")
    assert z.holds("rover_b", "rover", "route")
    assert z.holds("uav", "uav", "discrimination")   # unchanged by any policy


# --------------------------------------------------------- delegation split

def test_may_delegate_is_a_permission_never_an_executor():
    """authority answers "may this decision be passed down AT ALL" —
    WHO is capable is the future capability registry's question; this
    file must never answer it (the seam is the design)."""
    assert DELEGABLE == frozenset({"assignment", "work_action"})
    p = resolve(None)
    for klass in DECISION_KLASSES:
        assert p.may_delegate(klass) is (klass in DELEGABLE)
    # the vocabulary test: no method of Policy takes or can return an
    # executor candidate — parameter names only, by introspection.
    params = [q for m in (Policy.holder, Policy.map_at, Policy.holds,
                          Policy.may_delegate)
              for q in inspect.signature(m).parameters]
    assert not any(w in q for q in params
                   for w in ("candidate", "capable", "capability", "which",
                             "executor", "robot", "agent_list"))


# ---------------------------------------------------------------- adaptive

ADAPTIVE = {"policy": "adaptive", "base": "centralized", "grants": [
    {"name": "blind_window", "window_s": [120.0, 200.0],
     "grant": {"assignment": "uav"}}]}


def test_adaptive_windows_are_half_open_and_named_in_advance():
    a = resolve(ADAPTIVE)
    assert a.map_at(119.9)["assignment"] == "c2"
    assert a.map_at(120.0)["assignment"] == "uav"      # binds AT t0
    assert a.map_at(199.9)["assignment"] == "uav"
    assert a.map_at(200.0)["assignment"] == "c2"      # gone AT t1
    assert a.map == CENTRALIZED                       # base map intact


def test_adaptive_holds_follows_the_window_only():
    a = resolve(ADAPTIVE)
    assert not a.holds("uav", "uav", "assignment", t=119.0)
    assert a.holds("uav", "uav", "assignment", t=150.0)
    assert not a.holds("uav", "uav", "assignment", t=200.0)
    # a class NOT granted keeps its base holder inside the window:
    assert not a.holds("uav", "uav", "work_action", t=150.0)


def test_comms_law_holds_by_signature():
    """LOSING COMMS CHANGES WHAT YOU KNOW, NEVER WHAT YOU MAY DECIDE —
    enforced structurally: NO Policy method nor resolve() even accepts a
    comms/link/fault/uplink argument, and no grant row may name a
    trigger (refused below). There is nowhere to plug a cut in."""
    sig = {m.__name__: list(inspect.signature(m).parameters)
           for m in (Policy.holder, Policy.map_at, Policy.holds,
                     Policy.may_delegate, resolve)}
    for fname, params in sig.items():
        assert not any(w in q for q in params
                       for w in ("comms", "link", "fault", "uplink")), fname
    assert "t" in sig["map_at"]              # the ONLY extra input is time


# ---------------------------------------------------------------- refusals

@pytest.mark.parametrize("block,exc", [
    ({"policy": "emergent_swarm"}, NotImplementedError),   # no such policy
    ({"policy": "centralized", "assignment": "uav"},
     NotImplementedError),                                 # mixed forms
    ({**SHIPPED, "assignment": "vote"}, NotImplementedError),  # s3's mech
    ({"mission_goal": "c2"}, NotImplementedError),         # partial map
    ({**SHIPPED, "lunch_break": "c2"}, NotImplementedError),  # unknown key
    ({**SHIPPED, "discrimination": "c2"}, ValueError),     # the law: a lie
    ({"policy": "adaptive", "base": "centralized",
     "grants": [{"window_s": [1, 2], "grant": {"mission_goal": "uav"}}]},
     ValueError),                            # goals/eyes are not granted
    ({"policy": "adaptive", "base": "centralized",
     "grants": [{"window_s": [100, 200], "grant": {"assignment": "uav"}},
                {"window_s": [150, 250], "grant": {"assignment": "c2"}}]},
     ValueError),                            # one holder per instant
    ({"policy": "adaptive", "base": "centralized",
     "grants": [{"window_s": [200, 100], "grant": {"assignment": "uav"}}]},
     ValueError),                            # reversed window
    ({"policy": "adaptive", "base": "centralized",
     "grants": [{"window_s": [1, 2], "grant": {"assignment": "uav"},
                 "on_uplink_cut": True}]},
     NotImplementedError),   # a comms TRIGGER is forbidden — the hook itself
    ({"policy": "adaptive", "base": "centralized",
     "grants": [{"window_s": [1, 2], "grant": {"treachery": "uav"}}]},
     NotImplementedError),                   # not a decision class
])
def test_config_lies_refuse(block, exc):
    with pytest.raises(exc):
        resolve(block)


def test_every_tier_is_accepted_and_anything_else_refused():
    for tier in TIERS:
        assert resolve({**SHIPPED, "assignment": tier}
                       ).map["assignment"] == tier
    with pytest.raises(NotImplementedError):
        resolve({**SHIPPED, "assignment": "mesh_vote_majority"})


# ------------------------------------------------------------- loader seam

def test_loader_flat_form_still_names_yaml_and_carries_the_policy(tmp_path):
    out = str(tmp_path / "out")
    assert run("s1_hier_control", None, out) == 0
    js = json.load(open(os.path.join(out, "scenario.json")))
    assert js["scen"]["authority"] == SHIPPED
    assert js["scen"]["authority_policy"] == "yaml"


def test_loader_delegated_redigests_identical(tmp_path):
    """DESIGN §12.2 pinned end-to-end by pytest: arm 2 IS the shipped
    map — replacing s1's authority block with the NAME changes not one
    ledger byte (the arms are configs over ONE sim; the REAL-wreck
    version of this identity runs in the run_mission gate, item 38)."""
    base = Rollout(load_scenario(scenario_path("s1_hier_control"))).run()
    p = _mutated_yaml("s1_hier_control",
                      lambda r: r.__setitem__("authority",
                                              {"policy": "delegated"}),
                      tmp_path)
    scen = load_scenario(p)
    assert scen["authority_policy"] == "delegated"
    d = Rollout(scen).run()
    assert d.digest() == base.digest()
    assert d.audit_decisions() == []


def test_loader_runs_centralized_on_real_yaml_and_stalls_honestly(tmp_path):
    """the 2026-11-20 flip (DESIGN §12.5 step 2): centralized no longer
    refuses to RUN — it LOADS and EXECUTES. on s2's REAL radios (c2
    1500, rover 250 — the min-radius law) a c2<->rover link can NEVER
    form, so c2 holds no fix on any hand it is allowed to point: zero
    TASK sends, zero world edits, no goal (the run_mission gate's
    item, at pytest level). the ANSWER legs idle too — and honestly
    so: s2's marker is buried, no rover ever SAW it, so there is no
    QUERY to forward and nothing for c2 to answer even under its own
    map. knowledge legs precede authority legs; the digest still
    differs, proving the policy ran and the mission just waits.
    nothing is faked to make the stall look like success."""
    p = _mutated_yaml("s2_confirm40",
                      lambda r: r.__setitem__("authority",
                                              {"policy": "centralized"}),
                      tmp_path)
    scen = load_scenario(p)
    assert scen["authority_policy"] == "centralized"
    base = Rollout(load_scenario(scenario_path("s2_confirm40"))).run()
    d = Rollout(scen).run()
    assert not [e for e in d.net.ledger if e["ev"] == "send"
                and e["kind"] == "TASK"]
    assert not [x for x in d.decisions if x["klass"] == "assignment"
                and x["chosen"].startswith("task:")]
    assert not [x for x in d.decisions if x["agent"] == "c2"
                and x["klass"] == "assignment"]     # no task, no answer
    assert d.world_edits == []
    assert goal_met(d) == (None, None)
    assert d.digest() != base.digest()
    assert d.audit_decisions() == []


def test_loader_still_refuses_slots_no_brain_runs(tmp_path):
    """the refusal did not vanish — it MOVED. centralized runs now;
    what still refuses is any map seating a klass on a lawful-tier
    owner no decision site implements: work_action: "agent" is in
    TIERS (so resolve() is happy) but no brain seats the shovel on the
    robot itself — unimplemented() fires before a single act. the s3
    stub below refuses EARLIER (confirm_accept: "auto" isn't even a
    tier); these are the loader's two refusal points, pinned apart."""
    p = _mutated_yaml("s1_hier_control",
                      lambda r: r.__setitem__("authority",
                                              {**SHIPPED,
                                               "work_action": "agent"}),
                      tmp_path)
    with pytest.raises(NotImplementedError) as ei:
        load_scenario(p)
    msg = str(ei.value)
    assert "work_action" in msg and "agent" in msg


def test_s3_stub_still_refuses_honestly():
    """s3's planned authority block (confirm_accept: auto, work_action:
    agent, assignment: c2) names mechanisms no brain implements — the
    loader must STILL refuse it, now via authority.py, before any of
    its other knobs get a chance to half-run."""
    with pytest.raises(NotImplementedError):
        load_scenario(scenario_path("s3_uplink_cut"))
