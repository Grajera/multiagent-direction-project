"""capability-based delegation as BEHAVIOR (DESIGN §12.5 step 3,
2026-11-20): the directive's example made trace — the UAV finds debris
it cannot move, asks a hand DECLARED for the job, gets an honest
accept or reject, and tracks completion. ONE stage builder,
uav._deleg_wreck(): the mini-s2 wreck with crash_w tagged
task_cap=push_debris and rover_a parked NEARER the hovering UAV than
rover_b — shipped nearest-first would task rover_a, cap-aware pick
must skip it. Every test reads TRACES (who was tasked, who accepted,
joules and shoves), never config labels.

capability and authority stay separate lines here on purpose: test_
capability_is_not_authority shows a rover ACCEPTING work it can do
(capability) and then REFUSING to move the world because the map at
the park instant did not seat its ISSUER on work_action (authority) —
both rows live in one trace, and nothing shoves.

Stalls are pinned, never papered over: no eligible hand — whether
because nobody DECLARES the cap or because the capable hand is out of
radio reach — means the task WAITS (one none_eligible row, no fallback
order silently invented), exactly the step-2 law the authority tests
established."""
import copy

import authority as A
import c2                      # noqa: F401  registers AGENT_KINDS["c2"]
import uav                     # noqa: F401  registers AGENT_KINDS["uav"]
from c2 import _wrecktwin
from uav import _deleg_wreck
from rollout import Rollout
from run_mission import goal_met

ZEN = {"authority_policy": "centralized", "authority": dict(A.CENTRALIZED)}


def _tasks(r, frm=None):
    return [e for e in r.net.ledger if e["ev"] == "send"
            and e["kind"] == "TASK" and (frm is None or e["frm"] == frm)]


def _delivered(r, kind, to, frm=None):
    return [e for e in r.net.ledger if e["ev"] == "deliver"
            and e["kind"] == kind and e["to"] == to
            and (frm is None or e["frm"] == frm)]


def _rows(r, agent, prefix):
    return [d for d in r.decisions if d["agent"] == agent
            and d["chosen"].startswith(prefix)]


def test_far_declaring_hand_beats_near_silent_one():
    """requirement 5 + the directive's example arc, end to end: rover_a
    is NEARER (54 m vs 140 m to the hovering UAV) and has a lawful fix —
    its HELLO landed — so nearest-first WOULD have tasked it; it declares
    nothing, so the first cap-bearing TASK goes to rover_b (140 m). the
    handshake is citable both ways: rover_b's accept_task row cites the
    delivered TASK, the ANSWER cites that TASK's mid, and the UAV's
    task_accepted row cites an ANSWER delivered to it. then the normal
    chain finishes the mission: drive, park, shove, confirm."""
    dl = Rollout(_deleg_wreck()).run()
    assert _delivered(dl, "HELLO", "uav", "rover_a")     # lawful fix existed
    ts = _tasks(dl)
    assert ts and all(e["to"] == "rover_b" and e["frm"] == "uav"
                      for e in ts)
    assert all((e.get("payload") or {}).get("cap") == "push_debris"
               for e in ts)                              # cap rode the air
    acc = _rows(dl, "rover_b", "accept_task:")
    assert acc and acc[0]["chosen"] == "accept_task:push_debris:crash_w"
    tw = _delivered(dl, "TASK", "rover_b")
    assert acc[0]["enabled_by"] == [tw[0]["mid"]]        # cites the TASK
    ans = [e for e in dl.net.ledger if e["ev"] == "send"
           and e["kind"] == "ANSWER" and e["frm"] == "rover_b"]
    assert len(ans) == 1
    assert (ans[0].get("payload") or {})["q_mid"] == tw[0]["mid"]
    assert (ans[0].get("payload") or {})["yes"] is True
    ta = _rows(dl, "uav", "task_accepted:")
    assert ta and ta[0]["chosen"] == "task_accepted:rover_b:crash_w"
    assert ta[0]["enabled_by"][0] in {e["mid"] for e in _delivered(
        dl, "ANSWER", "uav")}                            # tracking is citable
    assert _rows(dl, "rover_a", "comply:") == []         # never tasked
    assert len(dl.world_edits) == 1 and goal_met(dl)[1] is not None
    assert dl.audit_decisions() == []


def test_declared_unarmed_hand_rejects_and_the_requester_retries():
    """requirement 4 + 6: rover_a now DECLARES push_debris (raw work
    block) but has nothing ARMED (no work_action) — armedness is the
    executor's availability fact, so it gets asked and says an honest
    NO ("unarmed", citing the delivered TASK). the requester's retry law
    moves the TASK: the UAV bans rover_a (ineligible set), rows
    task_rejected, and re-picks — the second TASK lands on rover_b, who
    accepts and does the work. rover_a never obeys a job it refused."""
    dl = Rollout(_deleg_wreck(declare_a=True)).run()
    ts = _tasks(dl)
    assert ts[0]["to"] == "rover_a"                      # declared, so asked
    assert len(ts) >= 2 and ts[1]["to"] == "rover_b"
    assert ts[1]["t_sent"] > ts[0]["t_sent"]             # retry, not rewrite
    rej = _rows(dl, "rover_a", "reject_task:")
    assert rej and rej[0]["chosen"] == \
        "reject_task:unarmed:push_debris:crash_w"
    ans = [e for e in dl.net.ledger if e["ev"] == "send"
           and e["kind"] == "ANSWER" and e["frm"] == "rover_a"]
    assert len(ans) == 1 and (ans[0].get("payload") or {})["yes"] is False
    assert (ans[0].get("payload") or {}).get("why") == "unarmed"
    tr = _rows(dl, "uav", "task_rejected:")
    assert tr and tr[0]["chosen"] == "task_rejected:rover_a:crash_w"
    assert _rows(dl, "rover_a", "comply:") == []
    assert _rows(dl, "rover_a", "work_start:") == []
    assert _rows(dl, "rover_b", "work_start:push_debris")
    assert len(dl.world_edits) == 1 and goal_met(dl)[1] is not None
    assert dl.audit_decisions() == []


def test_nobody_declares_the_cap_so_the_task_waits():
    """requirement 6, first failure case: strip rover_b's arm (its
    capset goes empty — rover_a declares nothing either) and the
    dispatcher has NO eligible hand. it does not order a doomed shove:
    zero TASKs on the air, exactly ONE none_eligible row for the site
    (the wait is rowed once, not spammed every tick), nothing works,
    nothing is shoved, the mission never finishes, audit clean."""
    tw = copy.deepcopy(_deleg_wreck())
    tw["fleet"]["rover_b"].pop("work_action")
    dl = Rollout(tw).run()
    assert _tasks(dl) == []
    ne = _rows(dl, "uav", "none_eligible:")
    assert len(ne) == 1 and ne[0]["chosen"] == "none_eligible:crash_w"
    assert not _rows(dl, "rover_a", "reject_task:")      # never even asked
    assert not _rows(dl, "rover_b", "comply:")
    assert dl.world_edits == []
    assert goal_met(dl) == (None, None)
    assert dl.audit_decisions() == []


def test_capable_but_unreachable_hand_also_waits():
    """requirement 6, lost-comms case: rover_b is still armed for
    push_debris, but its radio drops to r_m 100 — 140 m from the UAV,
    so under the min-radius link law no HELLO ever lands and no TASK
    could be delivered anyway. the capable hand EXISTS and is invisible
    to the requester; the honest answer is the same wait (one
    none_eligible row), not a phantom order to a robot the radio can't
    reach. comms constrain WHO YOU CAN ASK, never what you MAY decide —
    no tier self-grants around the silence (the step-2 law, holding)."""
    tw = copy.deepcopy(_deleg_wreck())
    tw["fleet"]["rover_b"]["radio"] = {"r_m": 100, "hello_s": 5}
    dl = Rollout(tw).run()
    assert _tasks(dl) == []
    ne = _rows(dl, "uav", "none_eligible:")
    assert len(ne) == 1 and ne[0]["chosen"] == "none_eligible:crash_w"
    assert dl.world_edits == [] and goal_met(dl) == (None, None)
    assert not [d for d in dl.decisions if ":granted" in d["chosen"]]
    assert dl.audit_decisions() == []


def test_capability_is_not_authority():
    """requirement 3, one trace, both rows: under CONTROL the UAV's
    TASK legitimately stamps work_ok True (assignment AND work_action
    seat it) — and a grant window then moves work_action to c2 from
    t=30, BEFORE the rover ever reaches the marker (dispatch measured
    t<30, the 152 m drive parks it at t~74). rover_b — declared, armed,
    free — ACCEPTS the capped TASK (capability says yes, and nothing
    about the window changes what it CAN do), drives, parks, then at
    the joule instant asks the map: the ISSUER no longer seats
    work_action, so it REFUSES to shove exactly once, citing the
    delivered TASK. no shove, no work_start, no edit, mission waits —
    capable and permitted are different questions with different
    answers, and the window (a step-2 instrument) proves the rover
    obeys the MAP at the instant, not the flag that rode the radio."""
    tw = copy.deepcopy(_deleg_wreck())
    tw["authority"] = dict(A.CONTROL)
    tw["authority_grants"] = [[30.0, 1e9, "work_action", "c2"]]
    dl = Rollout(tw).run()
    ts = _tasks(dl)
    assert ts and ts[0]["t_sent"] < 30.0                  # flag stamped TRUE
    assert (ts[0].get("payload") or {})["work_ok"] is True  # under the live map
    acc = _rows(dl, "rover_b", "accept_task:")
    assert acc and acc[0]["chosen"] == "accept_task:push_debris:crash_w"
    ref = _rows(dl, "rover_b", "refused_work_ok:")
    assert len(ref) == 1                                 # once, not spammed
    tw_rows = _delivered(dl, "TASK", "rover_b")
    assert tw_rows and ref[0]["enabled_by"] == [tw_rows[0]["mid"]]
    assert dl.world_edits == []
    assert not _rows(dl, "rover_b", "work_start:")
    assert goal_met(dl) == (None, None)
    assert dl.audit_decisions() == []


def test_centralized_arm_delegates_by_capability_too():
    """the capability law rides the authority knob, not one map: run
    the same _wrecktwin stage (already capability-tagged, rover_a at
    r_m 1500 INSIDE c2's own ring, nearer the site than rover_b) under
    CENTRALIZED, where c2 issues the TASKs from its own HELLO fixes.
    c2 must still skip the nearer silent rover — its fix on rover_a is
    delivered and lawful, so the skip is capability, not comms — task
    rover_b with the cap on the payload, and track the accept ANSWER
    landing back at c2. same physics as the step-2 zen arm, one more
    law in the selection."""
    zen = Rollout(_wrecktwin() | ZEN).run()
    ts = _tasks(zen, frm="c2")
    assert ts and all(e["to"] == "rover_b" and
                      (e.get("payload") or {}).get("cap") == "push_debris"
                      for e in ts)
    assert _delivered(zen, "HELLO", "c2", "rover_a")     # fix existed
    assert not [e for e in _tasks(zen) if e["to"] == "rover_a"]  # skipped ON PURPOSE
    tw = _delivered(zen, "TASK", "rover_b")
    acc = _rows(zen, "rover_b", "accept_task:")
    assert acc and acc[0]["enabled_by"] == [tw[0]["mid"]]
    assert _delivered(zen, "ANSWER", "c2", "rover_b")
    assert _rows(zen, "c2", "task_accepted:")
    assert len(zen.world_edits) == 1 and goal_met(zen)[1] is not None
    assert zen.audit_decisions() == []


def test_delegation_stages_replay_byte_identical():
    """zero-RNG law survives the capability knob: every delegation arm
    double-runs to the same digest, and the arms produce DIFFERENT
    digests — the cap tag and the declarations move behavior, not
    decor."""
    scen = (_deleg_wreck(), _deleg_wreck(declare_a=True), _wrecktwin() | ZEN)
    for s in scen:
        assert Rollout(s).run().digest() == Rollout(s).run().digest()
    digs = [Rollout(s).run().digest() for s in scen]
    assert len(set(digs)) == 3
