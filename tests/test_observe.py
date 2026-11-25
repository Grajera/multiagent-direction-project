"""entry 14 — the KNOWLEDGE layer's non-negotiables (DESIGN §12.5).

THE LAW UNDER TEST: instrumentation observes, it never acts. Every x1
digest stays byte-identical with the instrument knob ON — the notes
ledger is a seventh FILE that digest() cannot see. On top of that,
observe.py's answers must be LEDGERED facts: it answers the seven
research questions from rows (decision cites, delivered comms, note
candidates, scenario ground truth labeled as such) and answers
UNKNOWN where nothing was recorded — never an invented thought.

The strongest single assertion in this file: instrumented x1 arms
re-digest EXACTLY the shipped pinned hashes. If instrumentation ever
touches a decision, this dies first.
"""
import c2                      # noqa: F401  registers AGENT_KINDS["c2"]
import uav                     # noqa: F401  registers AGENT_KINDS["uav"]
import observe
from rollout import Rollout
from run_mission import load_scenario, scenario_path

ARMS = ("centralized", "delegated", "adaptive")

# the shipped hashes (tests/test_x1.py owns the same trio — a
# disagreement between the two files IS the alarm)
PINNED = {
    "centralized":
        "2d091e6918e2c1622a738932834a5465accd9e79f085d9444b212cd9182b5f25",
    "delegated":
        "87173d8e68a8d3bf2a8023d3e63001cb518255dbe3e60dc4d0b3f0cbf7aeccd4",
    "adaptive":
        "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef",
}

_CACHE: dict = {}


def _instr(arm):
    key = ("instr", arm)
    if key not in _CACHE:
        scen = load_scenario(scenario_path(f"x1_{arm}"))
        _CACHE[key] = Rollout(dict(scen, instrument=True)).run()
    return _CACHE[key]


def _plain(arm):
    key = ("plain", arm)
    if key not in _CACHE:
        _CACHE[key] = Rollout(load_scenario(scenario_path(f"x1_{arm}"))).run()
    return _CACHE[key]


def test_instrumentation_never_moves_a_pinned_digest():
    for arm in ARMS:
        assert _instr(arm).digest() == PINNED[arm], arm
        assert _plain(arm).digest() == _instr(arm).digest(), arm
    # and the notes were really WRITTEN (a knob that records nothing is
    # a fake observation): delegated/adaptive task legs carry notes.
    assert _instr("delegated").notes and _instr("adaptive").notes


def test_s1_baseline_too_knob_on_equals_knob_off():
    s1 = load_scenario(scenario_path("s1_hier_control"))
    a = Rollout(dict(s1, instrument=True)).run()
    b = Rollout(s1).run()
    assert a.digest() == b.digest()
    assert not b.notes            # a shipped run grows NOTHING
    assert a.notes                # s1's uav/c2/rover rule legs DID note


def test_notes_name_the_rule_sites_that_actually_decide():
    rules = {n["rule"] for n in _instr("delegated").notes}
    assert "uav._pick_rover" in rules            # the hand-pick law
    assert "rover.capability.judge" in rules     # the CAN-EXECUTE answer
    assert "rover.work_authority_check" in rules  # work obeys an order, not a hope


def test_delegation_question_answers_from_note_candidates():
    """Q1+Q2 (why rover_b and not rover_a): the note beside the t=132
    task row carries BOTH candidates with the measurements that
    decided it — fix age, grade, distance — and they agree with the
    comms ledger (the age equals t - the stamped_s of the HELLO that
    landed)."""
    tr = observe.Trace.build(_instr("delegated"))
    tasks = [d for d in tr.decisions if d["agent"] == "uav"
             and d["chosen"].startswith("task:")]
    assert len(tasks) >= 2                       # rover_a at 92, rover_b later
    pick2 = [n for n in tr.notes if n["rule"] == "uav._pick_rover"
             and "rover_b" in n["chosen"]][0]
    cs = {c["rover"]: c for c in pick2["considered"]}
    assert cs["rover_a"]["grade"] == "outdated_refused"
    assert cs["rover_a"]["banned"] is True
    assert cs["rover_b"]["grade"] == "current"
    # the candidate measurements are LEDGER facts: each fix_age_s must
    # equal t minus the stamp of the LAST HELLO that landed before the
    # decision — cross-checked against the comms rows, not trusted.
    for rover, c in cs.items():
        hellos = [e for e in tr.comms if e.get("ev") == "deliver"
                  and e["kind"] == "HELLO" and e["frm"] == rover
                  and e["to"] == "uav" and e["t"] <= pick2["t"]]
        if c["fix_age_s"] is not None and hellos:
            last = max(hellos, key=lambda e: e["t"])
            assert abs(pick2["t"] - last["payload"]["stamped_s"]
                       - c["fix_age_s"]) < 0.01


def test_ground_truth_stays_labeled_not_agent_knowledge():
    """Q3: the answer about the cut uplink separates (a) what the LEDGER
    shows the agent could have known (link_down rows, last msg heard)
    from (b) the scenario's authored faults — labeled, never merged."""
    tr = observe.Trace.build(_instr("delegated"))
    lines = tr.q_did_it_know_the_link_was_down("uav", 100.0)
    gt = [ln for ln in lines if "GROUND TRUTH" in ln]
    assert gt and "NOT necessarily" in gt[0]
    assert "uplink_cut" in gt[0]
    body = [ln for ln in lines if "GROUND TRUTH" not in ln]
    assert any("heard" in ln for ln in body)


def test_rejections_stale_and_waits_answer_or_say_unknown():
    tr = observe.Trace.build(_instr("delegated"))
    rej = tr.q_why_was_a_task_rejected()
    assert rej                                            # never an empty shrug
    assert all(observe.UNKNOWN in ln or "reason recorded" in ln
               or "basis" in ln for ln in rej)
    # every actual rejection row's note carries WHY — checked against
    # the decisions, not trusted from the notes alone:
    for d in tr.decisions:
        if d["chosen"].startswith(("reject_task", "task_rejected",
                                   "refused_work")):
            assert tr.note_for(d), d["chosen"]
    st = tr.q_acted_on_stale()
    assert any(observe.UNKNOWN in ln or ":stale" in ln or "grade" in ln
               for ln in st)
    w = tr.q_what_caught_the_delay("uav")
    assert w and all("basis=" in ln or observe.UNKNOWN in ln for ln in w)


def test_chain_to_the_result_walks_real_cites():
    tr = observe.Trace.build(_instr("delegated"))
    chain = tr.q_chain_to_the_result()
    assert chain
    # the goal row on this arm: c2 accepted at t=290 — and every hop's
    # mid really DELIVERED (or is labeled as the mid-reuse quirk):
    body = "\n".join(chain)
    assert "confirm_accept" in body or "accept:" in body
    for hop in [ln for ln in body.splitlines() if "rode" in ln]:
        assert "landed t=" in hop


def test_panel_unknowns_are_honest_and_authority_comes_from_the_dump():
    tr = observe.Trace.build(_instr("centralized"))
    # the UAV under CENTRALIZED never gets assignment authority — its
    # tasking leg OFF is an AUTHORITY fact (map data), and the panel
    # says so; the uav also has no ORDER knowledge until ~90.2 on this
    # map, so at t=12 the objective line must be an honest unknown.
    p12 = tr.panel("uav", 12.0)
    assert any(observe.UNKNOWN in ln and "ORDER" in ln for ln in p12)
    auth = [ln for ln in tr.panel("uav", 120.0) if "assignment" in ln]
    assert any("not held" in ln for ln in auth)   # centralized seats it on c2
    a2 = [ln for ln in tr.panel("c2", 120.0) if "assignment" in ln]
    assert any("HELD" in ln for ln in a2)


def test_questions_answered_by_the_sweep_conditions_are_distinct():
    """the sweep's whole point: same map, different COMMS condition,
    different ledger story — and the answers differ because the ROWS
    differ (no labels invented). delegated/clean_sky vs shipped: the
    fix view at the same t shows no cut."""
    import glob
    import json
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # newest sweep dir that ACTUALLY has the condition cells (--quick
    # runs write a 3-cell dir that must not be picked for this test)
    cells = sorted(glob.glob(os.path.join(root, "out", "x1_sweep_*",
                                          "delegated_clean_sky")))
    if not cells:
        import pytest
        pytest.skip("run the FULL tools/x1_sweep.py first")
    d = os.path.dirname(cells[-1])
    tl = observe.Trace.load(os.path.join(d, "delegated_clean_sky"))
    ts = observe.Trace.load(os.path.join(d, "delegated_shipped"))
    assert tl.scen["faults"] == [] and ts.scen["faults"]
    # rows differ (digest lives on the Rollout, not the read layer):
    sig = lambda t: json.dumps([t.decisions, t.comms])
    assert sig(tl) != sig(ts)
    # the cut's own signature: c2<->uav msgs DROPPED inside [10,90).
    # clean sky never has one; shipped does — the ledger, not a label.
    def cut_drops(tr):
        return [e for e in tr.drops if e["t_sent"] < 90.0
                and {e["frm"], e["to"]} >= {"c2", "uav"}
                or e["t_sent"] < 90.0 and e["to"] is None
                and e["frm"] in ("c2", "uav")]
    assert cut_drops(ts) and not cut_drops(tl)


def test_key_events_energy_split_and_card_on_adaptive():
    """entry 20's three new laws, on a REAL adaptive run built through
    the shipped path (instrumented): the event index is sorted,
    ground-labeled and pinned to the shipped story; the energy split
    is measured billing from energy.jsonl (and honest None for the
    battery-free c2); the research card keeps its honesty labels."""
    tr = observe.Trace.build(_instr("adaptive"))
    ev = tr.key_events()
    kinds = {e["kind"] for e in ev}
    assert {"authority_change", "fault", "comms_cut", "debris_cleared",
            "sight", "confirmed", "mission_complete", "discovery",
            "task_issued", "task_accepted", "work_started"} <= kinds, kinds
    assert ev == sorted(ev, key=lambda e: e["t"])
    assert len([e for e in ev if e["kind"] == "authority_change"
                and e["t"] == 235.0]) == 2
    assert [e["t"] for e in ev if e["kind"] == "debris_cleared"] == [245.0]
    mc = [e for e in ev if e["kind"] == "mission_complete"]
    assert [(e["t"], e["agent"]) for e in mc] == [(290.0, "c2")]
    # the measured split that feeds summary.txt (observe's own gate
    # pins it too; a pytest-level pin means it cannot drift silently):
    assert tr.energy_split("rover_b") == (83.585, 1.82, 85.405)
    assert tr.energy_split("c2") == (None, None, None)
    tall = tr.comms_tally("rover_b", 400.0)
    assert tall["tx_bytes"] > 0 and tall["rx_bytes"] > 0
    assert tall["drop_n"] > 0 and tall["last_delivered"] is not None
    card = tr.research_card("rover_b", 250.0, cam="eye:rover_b")
    assert any("model runs in this sim" in ln for ln in card)
    assert any("WINDOW state" in ln for ln in card)
    assert any(ln.startswith("next recd") and "LEDGER FUTURE" in ln
               for ln in card)
    # the research checklist asks for PROCESSING data too; no ledger
    # measures it, so the card must SAY so with its reason (the UNKNOWN
    # law), never leave the field silently absent:
    assert any(ln.startswith("processing")
               and "unknown (not in ledger)" in ln
               and "no CPU/processing-cost row" in ln for ln in card)
    why_ln = [ln for ln in card if ln.startswith("why")]
    assert len(why_ln) == 1 and ("recorded by rule" in why_ln[0]
                                 or "unknown (not in ledger)"
                                 in why_ln[0])
    # entry 23: the card is ORGANIZED into the author's field list —
    # headers add no facts, and the mission line reads the ledger:
    secs = ("== MISSION ==", "== SELECTED AGENT ==", "== CURRENT ACTION ==",
            "== AUTHORITY ==", "== OBSERVATIONS ==", "== DECISIONS ==",
            "== COMMS ==", "== ENERGY & DATA ==", "== RECENT EVENTS ==")
    assert all(s in card for s in secs), [s for s in secs if s not in card]
    assert [card.index(s) for s in secs] == sorted(
        card.index(s) for s in secs)
    ml = [ln for ln in card if ln.startswith("mission")]
    assert len(ml) == 1 and "no goal_met decision row by t" in ml[0]  # t=250 < goal 290
