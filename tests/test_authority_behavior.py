"""authority as an EXECUTABLE variable (DESIGN §12.5 step 2,
2026-11-20): ONE stage, ONE builder, different maps — and the ledgers
show WHO acted, not just what the config declared. the acceptance line
from the directive: "run the same scenario with different authority
policies and observe genuine differences in which agent makes or
authorizes decisions." so every test here compares TRACES: which tier
sent the TASK, which tier decided task:, which joules got spent — and
refuses any arm that fakes behavior it has no lawful legs to run.
the scenario is c2._wrecktwin(): the mini-s2 wreck (slab buries the
marker, only a rover push resolves it) with rover_b's radio lifted to
r_m 1500 so it sits inside C2's own ring — that lift is the honest,
documented dependency (link law: min(r_m_a, r_m_b)); on the SHIPPED
s1/s2 radios the centralized arm stalls instead, and that stall is
pinned in test_authority.py + the run_mission gate, not hidden here."""
import copy

import c2                   # registers AGENT_KINDS["c2"]; ships _wrecktwin
import uav                  # noqa: F401  registers AGENT_KINDS["uav"]
import authority as A
from c2 import _wrecktwin
from rollout import Rollout
from run_mission import goal_met

ZEN = {"authority_policy": "centralized", "authority": dict(A.CENTRALIZED)}
ADA = {"authority_policy": "adaptive", "authority": dict(A.CENTRALIZED),
       "authority_grants": [[0.0, 15.0, "assignment", "uav"]]}


def _tasks(r):
    return [(e["t_sent"], e["frm"], e["to"]) for e in r.net.ledger
            if e["ev"] == "send" and e["kind"] == "TASK"]


def _task_rows(r):
    return [(d["t"], d["agent"], d["chosen"]) for d in r.decisions
            if d["klass"] == "assignment"
            and d["chosen"].startswith("task:")]


def test_centralized_moves_who_issues_the_order():
    """the directive's core: centralized is not a label. same geometry,
    same brains, only the map differs — and the ORDER moves tiers: the
    delegated arm's uav stops issuing TASKs (it no longer holds
    assignment), c2 starts issuing them from its own HELLO fix, and the
    rover obeys whoever the map seats. BOTH arms finish the mission:
    different authority FLOW, same physics."""
    ctl = Rollout(_wrecktwin()).run()
    zen = Rollout(_wrecktwin() | ZEN).run()
    assert _tasks(ctl) and all(e[1] == "uav" for e in _tasks(ctl))
    assert _tasks(zen) and all(e[1] == "c2" and e[2] == "rover_b"
                               for e in _tasks(zen))
    assert all(a == "uav" for _, a, _ in _task_rows(ctl))
    assert all(a == "c2" for _, a, _ in _task_rows(zen))
    # the shovel-side chain is intact on BOTH arms: the rover obeys,
    # parks, and its work cites a delivered order (issuer check passed
    # under both maps — c2 holds work_action on the centralized arm).
    for r in (ctl, zen):
        assert any(d["agent"] == "rover_b"
                   and d["chosen"].startswith("comply:")
                   for d in r.decisions)
        assert any(d["agent"] == "rover_b"
                   and d["chosen"].startswith("work_start:push_debris")
                   for d in r.decisions)
        assert len(r.world_edits) == 1
        assert goal_met(r)[1] is not None
        assert r.audit_decisions() == []
    assert zen.digest() != ctl.digest()


def test_adaptive_window_moves_the_issuer_midmission():
    """the grant window is not a report of the map, it is the map:
    assignment sits on uav inside [0, 15) and snaps back to c2 the
    instant the window closes — issued by the LIVE brains at runtime.
    measured: uav's task at t=12 (same instant as the pure delegated
    arm), c2's own task at t=20 — the re-issue is the honest artifact
    of the adaptive config (c2's `tasked` guard sees only its own
    orders), and check.py's seat(t) law scores both issuers lawful
    because each matched the map AT ITS OWN t."""
    ada = Rollout(_wrecktwin() | ADA).run()
    rows = _task_rows(ada)
    assert (12.0, "uav", "task:rover_b:crash_w") in rows
    late = [(t, a) for t, a, _ in rows if t >= 15.0]
    assert late and all(a == "c2" for _, a in late)
    for t, frm, _ in _tasks(ada):                    # sends match too
        assert frm == ("uav" if t < 15.0 else "c2")
    assert len(ada.world_edits) == 1                 # mission still done
    assert goal_met(ada)[1] is not None
    assert ada.audit_decisions() == []


def test_unreachable_hands_never_self_grant():
    """requirement 7, the honest way: rover_b's radio drops to r_m 10 —
    no link to uav OR c2 can ever form (min-radius law), so neither
    tier can point the hand that would need pointing. result on BOTH
    maps: no TASK is ever SENT (a tier with no fix issues no order —
    store-and-forward never fakes a delivered command), no work starts,
    no :granted is ever credited to itself, the pile is never pushed
    and the mission never finishes. note the rover does not even
    DRIVE: the marker is buried, so no eye has a belief, and roe-2
    leeway never invents a target from nothing — the stall is
    reachability, not authority, and no tier grants itself a shortcut
    around either. the task WAITS; no preauthorized fallback is built,
    and none is silently invented to make the run pretty."""
    def iso():
        tw = copy.deepcopy(_wrecktwin())
        tw["fleet"]["rover_b"]["radio"] = {"r_m": 10, "hello_s": 5}
        return tw
    for scen in (iso(), iso() | ZEN):
        r = Rollout(scen).run()
        assert _tasks(r) == []
        assert _task_rows(r) == []
        assert not [d for d in r.decisions
                    if d["klass"] == "work"
                    and d["chosen"].startswith("work_start")]
        assert not [d for d in r.decisions if ":granted" in d["chosen"]]
        assert r.world_edits == []
        assert goal_met(r) == (None, None)
        assert r.audit_decisions() == []
        # and the rover never even OBEYS — nothing was ever delivered
        assert not [d for d in r.decisions
                    if d["agent"] == "rover_b"
                    and d["chosen"].startswith("comply:")]


def test_three_maps_three_traces_and_every_arm_double_runs():
    """one geometry under three maps yields three distinct digests (the
    knob moves behavior, not decor), and each arm replays byte-identical
    — the zero-RNG law survives the authority knob."""
    digs = [Rollout(s).run().digest() for s in
            (_wrecktwin(), _wrecktwin() | ZEN, _wrecktwin() | ADA)]
    assert len(set(digs)) == 3
    for scen in (_wrecktwin(), _wrecktwin() | ZEN, _wrecktwin() | ADA):
        assert Rollout(scen).run().digest() == Rollout(scen).run().digest()
