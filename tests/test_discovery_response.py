"""discovery response as BEHAVIOR (DESIGN §12.5 step 4, 2026-11-21):
an unexpected discovery reaching an agent mid-mission produces a NEW
tasking decision graded by the stale-fix law — current / outdated /
insufficient — with the RESPOND choice separate from the WHO (authority
seats the tasker, capability+availability pick the hand), a redirect
rule for a hand already working, and time_to_first_command measured
including the no-command arms. One stage builder, uav._s4_twin(): a
rover SEES crash_y and only radio carries the fact; c2 is uplink-cut;
dispatch can only fire once the queued ORDER lands, by which time the
freshest HELLO fix has aged past max_fix_age_s. Every test reads
TRACES (rows, cites, payloads, joules), never config labels.

The four arms are the directive's "evaluate the discovery" branches,
measured: knob set -> the OUTDATED fix is tasked with the age riding
the payload (task:...:stale + stale_s); knob off -> the task WAITS
(one none_fix row) until a fresh fix arrives, then tasks clean;
never-heard hand -> one none_eligible row and NO order on the air;
busy hand -> an honest busy NO, the requester bans and re-picks onto
the other rover the SAME tick (causality in the cites, not the
clock). And scenarios/s4_adhoc_tasking.yaml runs the same laws on the
REAL map, where the marker is 210 m from one rover's lens and 455 m —
unresolvable px 1.93 — from the UAV's home."""
import c2                      # noqa: F401  registers AGENT_KINDS["c2"]
import uav                     # noqa: F401  registers AGENT_KINDS["uav"]
from uav import _s4_twin, time_to_first_command
from rollout import Rollout
from run_mission import goal_met, load_scenario, scenario_path


def _tasks(r, to=None, site="crash_y"):
    return [e for e in r.net.ledger if e["ev"] == "send"
            and e["kind"] == "TASK"
            and (e.get("payload") or {}).get("site") == site
            and (to is None or e["to"] == to)]


def _delivered(r, kind, to, frm=None):
    return [e for e in r.net.ledger if e["ev"] == "deliver"
            and e["kind"] == kind and e["to"] == to
            and (frm is None or e["frm"] == frm)]


def _rows(r, agent, prefix):
    return [d for d in r.decisions if d["agent"] == agent
            and d["chosen"].startswith(prefix)]


def _ttf(r, site="crash_y"):
    return next(x for x in time_to_first_command(r) if x["site"] == site)


def test_radio_first_discovery_tasks_the_outdated_fix_flagged():
    """the directive's core branch, arm A (stale_task_ok_s 60): the
    discovery arrives OVER THE RADIO (contact REPORT delivered to the UAV
    before its own eye ever resolves the site — the saw row trails the
    first TASK), so recognition is a fact about the network, not a
    pixel. When the ORDER finally lands (post-cut) the freshest fix is
    OUTDATED: the decision row carries the :stale suffix and the TASK
    payload carries the age itself — 30 < stale_s <= the UAV's own knob,
    cap survey, work_ok False (a look, not a joule). the accepting hand
    cites the delivered TASK; the requester tracks the accept; one
    confirm ends it; zero none_ rows — there WAS an eligible answer."""
    a = Rollout(_s4_twin()).run()
    tk = _tasks(a)
    assert tk, "the discovery produced no tasking at all"
    assert tk[0]["t_sent"] < min(d["t"] for d in _rows(a, "uav", "saw:"))
    rep = _delivered(a, "REPORT", "uav", "rover_a")
    assert rep and rep[0]["t"] < tk[0]["t_sent"]        # radio FIRST
    st = _rows(a, "uav", "task:rover_a:crash_y:stale")
    assert len(st) == 1
    p = tk[0]["payload"]
    assert 30.0 < p["stale_s"] <= 60.0                   # age in its OWN window
    assert p["cap"] == "survey" and p["work_ok"] is False
    assert _rows(a, "uav", "none_") == []
    tw = _delivered(a, "TASK", "rover_a")
    acc = _rows(a, "rover_a", "accept_task:")
    assert acc and acc[0]["enabled_by"] == [tw[0]["mid"]]
    assert _rows(a, "uav", "task_accepted:")
    assert len(_rows(a, "rover_a", "confirmed:crash_y")) == 1
    assert goal_met(a)[1] is not None and a.audit_decisions() == []


def test_no_knob_no_doomed_order_the_task_waits_then_rides_a_fresh_fix():
    """the insufficient-information arm, arm B (stale_task_ok_s unset):
    the fix is outdated and the scenario does NOT allow tasking one —
    the UAV rows exactly ONE none_fix wait (not every tick) and puts NO
    doomed order on the air early. when the next HELLO refreshes the fix
    the same law tasks cleanly: a plain task:... row, NO stale_s in the
    payload, and it lands LATER than arm A did. waiting is an outcome,
    recorded once, not a silent degradation."""
    b = Rollout(_s4_twin(stale_task_ok_s=None)).run()
    nf = _rows(b, "uav", "none_fix:")
    assert len(nf) == 1 and nf[0]["chosen"] == "none_fix:crash_y"
    tk = _tasks(b)
    assert tk and not [e for e in tk if "stale_s" in (e.get("payload") or {})]
    assert tk[0]["t_sent"] > _tasks(Rollout(_s4_twin()).run())[0]["t_sent"]
    assert len(_rows(b, "uav", "task:rover_a:crash_y:stale")) == 0
    assert _rows(b, "uav", "task:rover_a:crash_y")
    assert len(_rows(b, "rover_a", "confirmed:crash_y")) == 1
    assert goal_met(b)[1] is not None and b.audit_decisions() == []


def test_never_heard_hand_no_order_invented():
    """the insufficient-info failure case, arm C (hello_s 0: fixes never
    land): the dispatcher has NO fix at all — none_heard/none_eligible,
    rowed exactly ONCE, and ZERO TASKs for the discovery ride the air.
    an order to a robot whose existence the radio never proved would be
    fiction, not degradation; the step-2 wait law holds here too — no
    tier self-grants a task across silence."""
    c = Rollout(_s4_twin(hello_s=0.0)).run()
    assert _tasks(c) == []
    ne = _rows(c, "uav", "none_")
    assert len(ne) == 1 and ne[0]["chosen"] == "none_eligible:crash_y"
    assert not _rows(c, "rover_a", "confirmed:crash_y")
    assert c.audit_decisions() == []


def test_busy_hand_answers_no_and_the_requester_redirects():
    """requirement 5 (a robot already working gets a CLEAR redirect
    rule), arm D (no cap; rover_b is mid-crash_w-work when the nearest-
    first law picks it): rover_b answers an honest NO why "busy", q_mid
    pinning the delivered TASK. the requester's redirect law is ITS OWN:
    task_rejected cites that delivered NO, the ban rides the reject row,
    and the re-pick onto rover_a rides the SAME tick — causality lives
    in the enabled_by cites, not the clock. rover_b never complies a
    job it refused; rover_a confirms the find."""
    d = Rollout(_s4_twin(mission_s=240.0, cap=None, survey_a=False,
                         hello_s=5.0, cut_c2_uav=None, cut_a=90.0,
                         stale_task_ok_s=None)).run()
    rb = _tasks(d, to="rover_b")
    assert len(rb) == 1
    rej = _rows(d, "rover_b", "reject_task:busy")
    assert len(rej) == 1
    ans = [e for e in _delivered(d, "ANSWER", "uav")
           if (e.get("payload") or {}).get("why") == "busy"]
    assert len(ans) == 1
    assert (ans[0]["payload"] or {})["yes"] is False
    assert ans[0]["payload"]["q_mid"] == rb[0]["mid"]
    tr = _rows(d, "uav", "task_rejected:rover_b:crash_y")
    assert len(tr) == 1 and tr[0]["enabled_by"] == [ans[0]["mid"]]
    ra = _tasks(d, to="rover_a")
    assert ra and ra[0]["t_sent"] >= tr[0]["t"]          # same tick: cites carry it
    assert len(_rows(d, "rover_a", "confirmed:crash_y")) == 1
    assert not _rows(d, "rover_b", "comply:crash_y")
    assert not _rows(d, "rover_b", "confirmed:crash_y")
    assert goal_met(d)[1] is not None and d.audit_decisions() == []


def test_time_to_first_command_measured_including_the_waits():
    """requirement 7, one scoreboard over the same arms: A commands fast
    ON a stale fix (ttf smallest, stale 32.0 recorded); B waits once and
    commands LATER (ttf larger, wait row named); C never commands at
    all — command_s None, ttf_s None, the wait row is the record of WHY.
    'no command' is a measured outcome, not a missing row."""
    ttf = {}
    for tag, kw in [("A", {}), ("B", dict(stale_task_ok_s=None)),
                    ("C", dict(hello_s=0.0))]:
        ttf[tag] = _ttf(Rollout(_s4_twin(**kw)).run())
    a, b, c = ttf["A"], ttf["B"], ttf["C"]
    assert a["command_s"] is not None and a["stale"] == 32.0
    assert a["wait"] is None and a["ttf_s"] is not None
    assert b["command_s"] is not None and b["wait"] == "none_fix"
    assert b["ttf_s"] > a["ttf_s"]                       # waiting costs time
    assert c["command_s"] is None and c["ttf_s"] is None
    assert c["wait"] == "none_eligible"
    assert a["contact_s"] is not None                    # contact clock ran anyway


def test_real_map_scenario_radio_first_stale_tasking_end_to_end():
    """the SHIPPED s4 yaml on the REAL map: rover_a is 210.7 m from
    crash_y (px 2.09, LOS clear) and SEES it at t~1; c2 cannot hear the
    rover at all (LOS blocked by the map's own occluders) and its
    uplink to the UAV is cut until t=110 — so the contact REPORT reaches
    c2 only as the relay queue unblocks (t>=110). the UAV is blind from
    home BY PINHOLE (px 1.93): the discovery is radio-only until it
    chases into resolution range. the mission then completes through
    the stale-flagged survey tasking — accept, walk, 40 s lock, confirm,
    relay, c2 accept — with ZERO world edits and ZERO joules (work_ok
    False ordered a look). deterministic: the same scenario file
    double-runs to one digest."""
    sc = load_scenario(scenario_path("s4_adhoc_tasking"))
    r = Rollout(sc).run()
    r2 = Rollout(load_scenario(scenario_path("s4_adhoc_tasking"))).run()
    assert r2.digest() == r.digest()                   # the file is a law, not dice
    tk = _tasks(r)
    assert len(tk) == 1
    p = tk[0]["payload"]
    assert p["cap"] == "survey" and p["work_ok"] is False
    assert 30.0 < p["stale_s"] <= 60.0
    assert _rows(r, "uav", "task:rover_a:crash_y:stale")
    saw_uav = [d for d in _rows(r, "uav", "saw:")
               if d["chosen"] == "saw:crash_y"]
    assert saw_uav and saw_uav[0]["t"] > tk[0]["t_sent"]
    rep_uav = _delivered(r, "REPORT", "uav", "rover_a")
    assert rep_uav and rep_uav[0]["t"] < tk[0]["t_sent"]  # radio-first, real map
    ord_ = _delivered(r, "ORDER", "uav", "c2")
    assert ord_ and all(e["t"] >= 110.0 for e in _delivered(r, "REPORT", "c2"))
    assert ord_[0]["t"] >= 110.0
    t = _ttf(r)
    assert t["contact_s"] is not None and t["contact_s"] < 2.0
    assert t["command_s"] == tk[0]["t_sent"] and t["stale"] == p["stale_s"]
    assert len(r.world_edits) == 0
    assert not _rows(r, "rover_a", "work_start:")
    assert goal_met(r)[1] is not None and r.audit_decisions() == []
