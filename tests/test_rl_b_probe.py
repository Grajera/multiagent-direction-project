#!/usr/bin/env python3
"""tests/test_rl_b_probe.py — entry 33 (DESIGN §12.9.11): the B-stage
observability vs representation audit, as EXECUTED pytest failure
modes (the tools/rl_b_probe.py gate pins these at gate level; here
they run inside the suite):

  * the obs-spy cannot move the sim (digest byte-identical);
  * the b observation carries NO hidden simulator truth — scanned
    field by field, not assumed;
  * at the pre-order crash_w decision the two hands are OBSERVABLE
    FIELD-FOR-FIELD IDENTICAL except distance while the executor's
    judge note says one is UNARMED: the observability gap executed;
  * stage a vs stage b present the SAME candidate feature multiset
    with the armedness truth on the opposite name — a single
    observation-only policy cannot be right about suitability on
    both before the reject (mirror executed);
  * the committed thetas' arithmetic reproduces every recorded
    choice (the margins in DESIGN are the ones that ran);
  * the b fork (single-hand [rover_b, wait] with rover_b already
    tasked) faces rl:2 and rl_sarsa:0 with an IDENTICAL state and
    OPPOSITE actions — representation proven sufficient, the gap is
    learned credit assignment;
  * rl:2's committed checkpoint HOLDS the fork and wins b at 60 s on
    the cheap site — the shipped 8-parameter class is NOT the
    bottleneck.

Zero retraining, zero sim-law edits, no GPU, no isaac, no dependence
on any out/ dir (runs are re-executed in-process from the committed
checkpoints + the committed scenarios)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import run_mission                  # noqa: E402
import rl_experiment                # noqa: E402
import rl_b_probe as probe          # noqa: E402

_CACHE = {}


def replay(scenario, arm):
    """one rollout of (scenario, arm) through the shipped loader, with
    the transparent obs spy (cached — each arm runs once per stage)."""
    key = (scenario, arm)
    if key not in _CACHE:
        scen = run_mission.load_scenario(
            run_mission.scenario_path(scenario))
        spec = rl_experiment.arm_spec(arm)
        if spec is not None:
            scen["fleet"]["uav"]["task_policy"] = spec
        else:
            scen["fleet"]["uav"].pop("task_policy", None)
        ro, rec = probe.spy_runs(scen)
        _CACHE[key] = (ro, rec)
    return _CACHE[key]


def dtable(scenario, arm):
    ro, rec = replay(scenario, arm)
    return probe.decision_table(ro, rec, probe.scorer_for(arm))


def test_spy_transparent_digest():
    scen = run_mission.load_scenario(run_mission.scenario_path("rl_coord_b"))
    scen["fleet"]["uav"]["task_policy"] = {"name": "rule_based"}
    plain = run_mission.Rollout(scen).run()
    spied, rec = probe.spy_runs(scen)
    assert len(rec) > 0
    assert spied.digest() == plain.digest(), \
        "capturing every obs must not move the sim by one byte"


def test_b_observation_has_no_hidden_field():
    for arm in ("rule_based", "weights", "rl_sarsa:0"):
        rec = replay("rl_coord_b", arm)[1]
        obs = [r["obs"] for r in rec]
        assert probe.scan_honesty(obs) == []
        for r in obs:
            assert set(r) <= probe.OBS_KEYS
            for c in r["candidates"]:
                assert set(c) == probe.CAND_KEYS


def test_pre_order_crash_w_hands_indistinguishable_except_distance():
    dt = dtable("rl_coord_b", "weights")
    row = probe.first_crash_w_multihand(dt)
    assert row is not None and row["t"] == 12.0
    cd = probe.cand_diff(row)
    assert set(cd["differing_keys"]) <= {"dist_m", "site_dist_m"}
    assert cd["identical_keys"] == ["already_tasked", "banned",
                                    "cap_declared", "fix_age_s", "grade"]
    # ...and the SAME run's executor-side judge note proves the pair
    # was never actually equivalent: armedness exists ONLY in the judge.
    jt = probe.judge_truth(replay("rl_coord_b", "weights")[0])
    a_un = [j for j in jt if j["verdict_why"] == "unarmed"
            and j["armed"] is None]
    b_ar = [j for j in jt if j["armed"] == "push_debris" and j["verdict_yes"]]
    assert a_un and b_ar, \
        "the distinguishing fact must live ONLY in the executor"


def test_stage_a_b_mirror_same_features_swapped_truth():
    rb = probe.first_crash_w_multihand(dtable("rl_coord_b", "weights"))
    ra = probe.first_crash_w_multihand(dtable("rl_coord_a", "weights"))
    feat = lambda r: sorted((c["dist_m"], c["site_dist_m"], c["fix_age_s"])
                            for c in r["candidates"])
    assert feat(rb) == feat(ra), \
        "the two stages offer the SAME observable candidate multiset"
    # every weights-family arm lands its first crash_w choice on the
    # SAME FEATURE ROW (104.4 / 156.2 m) on both stages — the NAME at
    # that row is rover_b on a (measured armed: judge accept with
    # armed 'push_debris') and rover_a on b (measured UNARMED: judge
    # reject why='unarmed', armed None). A single observation-only
    # policy CANNOT rank suitability correctly on both stages before
    # the reject: the truth is not in any observable field.
    near = lambda r: next(c for c in r["candidates"]
                          if c["rover"] == r["chosen"])
    assert (near(rb)["dist_m"], near(rb)["site_dist_m"]) == \
           (near(ra)["dist_m"], near(ra)["site_dist_m"]) == (104.4, 156.2)
    assert near(rb)["rover"] == "rover_a" and near(ra)["rover"] == "rover_b"
    ja = probe.judge_truth(replay("rl_coord_a", "weights")[0])
    jb = probe.judge_truth(replay("rl_coord_b", "weights")[0])
    assert any(j["rover"] == "rover_b" and j["armed"] == "push_debris"
               and j["verdict_yes"] for j in ja if j["cap"] == "push_debris")
    assert any(j["rover"] == "rover_a" and j["armed"] is None
               and j["verdict_why"] == "unarmed" for j in jb)


def test_committed_thetas_reproduce_recorded_choices():
    for arm in ("rl:2", "rl_sarsa:0"):
        for row in dtable("rl_coord_b", arm):
            sc = row["scores"]
            best, bv = "wait", sc["wait"]
            for c in row["candidates"]:
                if sc[c["rover"]] > bv:
                    best, bv = c["rover"], sc[c["rover"]]
            assert best == row["chosen"], \
                f"{arm} at t={row['t']} {row['site']}: recorded choice " \
                "must be strict-> argmax of the committed theta"


def test_b_fork_same_state_opposite_actions():
    f2 = probe.fork_row(dtable("rl_coord_b", "rl:2"))
    f0 = probe.fork_row(dtable("rl_coord_b", "rl_sarsa:0"))
    assert f2 and f0
    assert f2["legal"] == f0["legal"] == ["rover_b", "wait"]
    assert f2["already_tasked_of_only_hand"] is True
    assert f0["already_tasked_of_only_hand"] is True
    # identical observable state; the checkpoints' arithmetic alone
    # flips the action: rl:2 HOLDS, rl_sarsa:0 DIVERTS.
    assert f2["action"] == "HOLD" and f0["action"] == "TASK"
    assert f2["margin_task_minus_wait"] < 0.0 < f0["margin_task_minus_wait"]
    # the fork is one decision after the BAN: information the
    # observation DOES carry (already_tasked is a feature).
    cand = next(c for c in f2["candidates"] if c["rover"] in f2["legal"])
    assert cand["banned"] is False and cand["already_tasked"] is True


def test_rl2_hold_wins_b_on_the_cheap_site():
    ro, _ = replay("rl_coord_b", "rl:2")
    out = probe.outcome(ro)
    ag, t = run_mission.goal_met(ro)
    holds = [d for d in ro.decisions if d["agent"] == "uav"
             and d["chosen"] == "hold:crash_w"]
    assert out["accepted_site"] == "crash_y" and t == 60.0
    assert len(holds) >= 100
    # the hand rover_b leaves dwelling was the hand that SPAWNED on
    # crash_y — measured from the positions ledger, not the yaml.
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_b"))
    pos_y = next(s["pos"] for s in scen["sites"] if s["name"] == "crash_y")
    p = next(r for r in ro.positions if r["name"] == "rover_b"
             and r["t"] <= 0.11)
    assert (round(p["x"], 1), round(p["y"], 1)) == (round(pos_y[0], 1),
                                                    round(pos_y[1], 1))


def test_sarsa0_divert_loses_190_seconds():
    ro, _ = replay("rl_coord_b", "rl_sarsa:0")
    ag, t = run_mission.goal_met(ro)
    assert ag == "c2" and t == 270.0
    assert probe.outcome(ro)["accepted_site"] == "crash_w"
    # the divert chain: the ban row, then crash_w tasked to the hand
    # already dwelling on crash_y — every row is in the ledger.
    rej = [d for d in ro.decisions
           if d["chosen"] == "task_rejected:rover_a:crash_w"]
    div = [d for d in ro.decisions
           if d["chosen"] == "task:rover_b:crash_w"]
    assert rej and div and div[0]["t"] == rej[0]["t"] == 14.0


def test_inline_equals_rule_based_on_b():
    scen = run_mission.load_scenario(run_mission.scenario_path("rl_coord_b"))
    ro_in = run_mission.Rollout(scen).run()
    assert ro_in.digest() == replay("rl_coord_b", "rule_based")[0].digest()


def test_reject_round_trip_is_two_seconds_and_changes_nothing_for_the_rule():
    ro, _ = replay("rl_coord_b", "rule_based")
    rt = probe.comms_round_trip(ro, "rover_a", "crash_w")
    assert rt["answer_why"] == "unarmed"
    assert rt["round_trip_s"] == 2.0          # 12.00 -> 14.00 uav ban
    ag, t = run_mission.goal_met(ro)
    assert t == 80.0                          # rule STILL wins b: retry law absorbs it
    assert probe.outcome(ro)["accepted_site"] == "crash_y"
