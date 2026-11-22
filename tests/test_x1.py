"""x1 — the first research comparison: THREE AUTHORITY ARMS ON ONE MAP
(DESIGN §12: hierarchical autonomy under comms constraints). The files
in scenarios/ are byte-identical except the authority: block (pinned
here on the PARSED dicts — same world, same fleet, same objective, the
same two faults). What each arm does is a consequence of WHERE the map
seats assignment — never of a scripted branch. Every test reads TRACES
(rows, deliveries, joules), never labels.

Measured on the real map (all three double-run byte-identical, digests
pairwise DISTINCT — 2026-11-22):
  centralized  goal t=180 — c2 holds a direct HELLO fix on rover_b
               (487.8 m, LOS clear) and tasks it at t=20, 70 s before
               the uplink-cut ORDER even reaches the UAV; the UAV issues
               ZERO tasking rows (authority, not ability — its relay
               law still runs); one honest none_eligible wait at t=10.
  delegated    goal t=290 — the low tier is starved until ~90.2, then
               picks rover_a (NEAREST, fix CURRENT at age 22 — its
               radio DIED at t=75, invisible to the tasker): the TASK
               never lands. The ANSWER-timeout law is what saves the
               arm: retry t=112, timed_out t=132, ban + the SAME step
               tasks rover_b. STRIP the knob (test 5) and the task
               pends forever — goal_met None, pinned as a stall.
  adaptive     goal t=290 — the uav chain runs as in delegated; the
               window [10,235) hands assignment BACK to c2 at 235, and
               c2 re-tasks rover_b at t=240 — mid-push. The map, not a
               busy-flag, resolves the collision: the pile that hid the
               marker also hid the parked rover's radio, so c2's TASK
               is DELIVERED ONLY at t=245.6, after the push it reopens
               the LOS; rover_b accepts (t=246) and does ZERO extra
               work (the site is already clear: one work_start, one
               world edit, energy unchanged vs delegated).
"""
import copy

import c2                      # noqa: F401  registers AGENT_KINDS["c2"]
import uav                     # noqa: F401  registers AGENT_KINDS["uav"]
from rollout import Rollout
from run_mission import goal_met, load_scenario, scenario_path

ARMS = ("centralized", "delegated", "adaptive")
_CACHE: dict = {}


def _run(arm, mutate=None):
    """one Rollout per arm per mutation, reused across tests (the maps
    are deterministic — zero RNG — so caching is the same law as
    re-running)."""
    key = (arm, getattr(mutate, "__name__", None))
    if key not in _CACHE:
        raw = load_scenario(scenario_path(f"x1_{arm}"))
        if mutate is not None:
            raw = mutate(raw)
        _CACHE[key] = Rollout(raw).run()
    return _CACHE[key]


def _no_knob(raw):
    raw = copy.deepcopy(raw)
    assert raw["fleet"]["uav"].pop("answer_timeout_s") == 20.0
    return raw


def _rows(r, agent, prefix):
    return [d for d in r.decisions if d["agent"] == agent
            and d["chosen"].startswith(prefix)]


def _sends(r, kind, to, frm=None):
    return [e for e in r.net.ledger if e["ev"] == "send"
            and e["kind"] == kind and e["to"] == to
            and (frm is None or e["frm"] == frm)]


def _delivered(r, kind, mids):
    """ledger rows for msgs of `kind` that LANDED (send rows freeze
    t_delivered at None — the delivery time lives on the deliver event).
    kind-aware on purpose: comms.py mints point-send mids PRE-increment
    (:144) but HELLO beacons take the CURRENT counter then bump it
    (:214-217), so a HELLO right after a point send REUSES its mid — a
    known quirk, present in every shipped run's ledger (pinned inside the
    s1/s2/s4 digests; fixing it means re-baselining those, so it rides on
    the loose-end list, not hidden). Two point-sends never collide."""
    return [e for e in r.net.ledger if e["ev"] == "deliver"
            and e["kind"] == kind and e["mid"] in mids]


# ---- the arms are ONE body -------------------------------------------------

def test_arms_differ_only_in_the_authority_block():
    """load_scenario RESOLVES the block into authority / authority_policy /
    authority_grants — the pins below are on that RESOLVED data: the same
    world+fleet+faults in every arm, and the policy data really does seat
    the delegs on different owners (centralized: c2 for ALL t; delegated
    == the CONTROL copy: uav; adaptive: base c2 with ONE window grant
    [10,235) moving both delegs to uav — a TIME window, comms never
    grants, authority.py law)."""
    keys = ("scenario", "authority", "authority_policy", "authority_grants")
    raws = {a: load_scenario(scenario_path(f"x1_{a}")) for a in ARMS}
    base = {k: v for k, v in raws["delegated"].items() if k not in keys}
    for a in ARMS:
        body = {k: v for k, v in raws[a].items() if k not in keys}
        assert body == base, f"x1_{a}: body drifted from x1_delegated"
    want = {"centralized": ("c2", "c2", []),
            "delegated": ("uav", "uav", []),
            "adaptive": ("c2", "c2", [[10.0, 235.0, "assignment", "uav"],
                                      [10.0, 235.0, "work_action", "uav"]])}
    for a in ARMS:
        r = raws[a]
        assert r["authority_policy"] == a
        assert (r["authority"]["assignment"], r["authority"]["work_action"],
                r["authority_grants"]) == want[a]


# ---- arm 1: centralized ------------------------------------------------------

def test_centralized_c2_tasks_the_rover_it_can_see_the_uav_tasks_nothing():
    r = _run("centralized")
    ct = _rows(r, "c2", "task:")
    assert [d["chosen"] for d in ct] == ["task:rover_b:crash_w"]
    assert ct[0]["t"] == 20.0                     # first task 70 s EARLIER
                                                  # than the delegated arm's
    # c2's t=10 step had no fix yet: ONE honest wait row, no doomed order
    waits = _rows(r, "c2", "none_eligible")
    assert [d["chosen"] for d in waits] == ["none_eligible:crash_w"]
    # the UAV never holds assignment there: it accepts + relays, but
    # issues ZERO task:/retry/timed_out rows (its relay law still runs)
    for pfx in ("task:", "task_retry:", "task_timed_out:"):
        assert _rows(r, "uav", pfx) == []
    assert _rows(r, "uav", "accept_order") and _rows(r, "uav", "forward:")
    # rover_a is c2-invisible (374 m + occlusion): never tasked at all
    assert _sends(r, "TASK", "rover_a") == []
    assert goal_met(r)[1] == 180.0                # measured
    assert r.audit_decisions() == []


# ---- arm 2: delegated, and the timeout law that rescues it -------------------

def test_delegated_timeout_law_rescues_the_starved_tier():
    r = _run("delegated")
    # the ORDER lands ~90.2 (queued at 10 behind the cut); dispatch fires
    # at the UAV's next step t=92 and picks the NEAREST hand — whose fix
    # was CURRENT (last HELLO 70, age 22) when its radio died at 75.
    t0 = _rows(r, "uav", "task:rover_a")
    assert [d["t"] for d in t0] == [92.0]
    tk = _sends(r, "TASK", "rover_a")
    assert len(tk) == 2 and _delivered(r, "TASK", {e["mid"] for e in tk}) == []
    assert tk[0]["payload"] == tk[1]["payload"]   # identical payload, fresh
    assert tk[0]["mid"] != tk[1]["mid"]           # mid (ctx.send mints one)
    # one retry with the IDENTICAL payload (same mid), then the honest
    # timeout: ban + re-pick the SAME step — no doomed second job.
    rt = _rows(r, "uav", "task_retry:")
    assert [d["t"] for d in rt] == [112.0]
    to = _rows(r, "uav", "task_timed_out:")
    assert [d["t"] for d in to] == [132.0]
    rb = _rows(r, "uav", "task:rover_b")
    assert [d["t"] for d in rb] == [132.0]        # SAME step as the timeout
    assert _rows(r, "uav", "task_accepted:rover_b")
    assert goal_met(r)[1] == 290.0
    assert r.audit_decisions() == []


def test_knob_stripped_the_task_pends_forever_the_stall_is_pinned():
    """the CONTRAST that proves the timeout is what saves the arm: same
    map, same faults, ONE fleet key removed. No retry, no timeout, no
    re-pick — the dispatch stays pending and the mission never ends.
    This is pinned as a stall, not hidden (house rule)."""
    r = _run("delegated", _no_knob)
    assert _rows(r, "uav", "task_retry:") == []
    assert _rows(r, "uav", "task_timed_out:") == []
    assert _rows(r, "uav", "task:rover_b") == []
    tk = _sends(r, "TASK", "rover_a")
    assert len(tk) == 1 and _delivered(r, "TASK", {e["mid"] for e in tk}) == []
    assert goal_met(r)[1] is None                 # the stall, honestly
    assert r.audit_decisions() == []              # stalled, never unlawful


# ---- arm 3: adaptive — the window hands authority back mid-drive --------------

def test_adaptive_window_reseats_c2_and_the_map_absorbs_the_collision():
    r = _run("adaptive")
    # the low-tier chain runs while the window holds...
    assert [d["t"] for d in _rows(r, "uav", "task:rover_a")] == [92.0]
    assert [d["t"] for d in _rows(r, "uav", "task_retry:")] == [112.0]
    assert [d["t"] for d in _rows(r, "uav", "task_timed_out:")] == [132.0]
    assert [d["t"] for d in _rows(r, "uav", "task:rover_b")] == [132.0]
    # ...and when it CLOSES (235), c2's own step at 240 re-tasks the hand
    # the UAV is already driving: authority moved back, so c2 DECIDES.
    ct = _rows(r, "c2", "task:")
    assert [d["t"] for d in ct] == [240.0]
    # The pile hid the marker AND the parked rover's radio: c2's TASK is
    # DELIVERED only AFTER the push reopens the LOS (edit t=245) — it
    # queued from t=240, a 5.6 s ride, and rover_b was still mid-work.
    c2tk = _sends(r, "TASK", "rover_b", frm="c2")
    assert len(c2tk) == 1
    dl = _delivered(r, "TASK", {c2tk[0]["mid"]})
    assert len(dl) == 1 and dl[0]["t"] >= 245.0
    # rover_b accepts the late order (free at 246) but does ZERO extra
    # work: one push, one edit, one work_start total in the arm.
    assert len(_rows(r, "rover_b", "work_start:")) == 1
    assert len(r.world_edits) == 1
    # the mission the window started still completes — same t as delegated
    assert goal_met(r)[1] == 290.0
    assert r.audit_decisions() == []


# ---- reproducibility: the headline numbers of the experiment ------------------

def test_three_arms_pairwise_distinct_and_reproducible():
    d = {a: _run(a).digest() for a in ARMS}
    assert len(set(d.values())) == 3
    again = Rollout(load_scenario(scenario_path("x1_adaptive"))).run()
    assert again.digest() == d["adaptive"]         # the file is a law, not dice
    # the pinned digests (2026-11-22, double-run identical in RUN.md):
    assert d["centralized"] == \
        "2d091e6918e2c1622a738932834a5465accd9e79f085d9444b212cd9182b5f25"
    assert d["delegated"] == \
        "87173d8e68a8d3bf2a8023d3e63001cb518255dbe3e60dc4d0b3f0cbf7aeccd4"
    assert d["adaptive"] == \
        "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef"
