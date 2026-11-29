"""entry 37 (DESIGN §12.9.15) — rl_coord_e2 (the BATTERY-CROSSOVER
stage) and rl_coord_e2h (its battery-hidden mirror), as PYTEST
failure modes. The stage's whole claim: on one map with two hands
EXACTLY 250 m from the objective, which hand is SUITABLE flips with
the PACK — so every constant (rule, fixed rover, blind net) is right
on exactly half the pairs, and only an arm that READS the lawful
battery channel is right on all of them.

CERTIFICATION rides the design section and out/
e37_certify_20261128.log (the entry-30 law: the first runs certify
the stage — the b-side bracket was MEASURED 86-ok/85-fail, identical
to e1's a-side bill; no CORRECTION to the STAGE was needed, only a
CORRECTION to inherited PROSE, pinned below).

Pins:
  * the LOADER PAIRING on the new stages: e1's hello_battery law on
    e2 (watch armed), and its ABSENCE on e2h (no broadcast, no
    watch — the hidden mirror is genuinely hidden, not watched-and-
    ignored);
  * the mirror law: e2h's loaded scenario equals e2's in EVERY
    field except hello_battery (and the paired battery_watch) —
    drift between a mirror pair is a REAL defect, pinned by direct
    comparison;
  * the CHOICE law: the shipped nearest-fix law picks rover_a at
    EVERY pair (BY DESIGN — a rule that dodged the risk would
    measure nothing; the 312-vs-317 m asymmetry is RECORDED and
    UNINFORMATIVE about feasibility), and both hands are ARMED so
    the stage is about energy, never capability;
  * BOTH polarities, certified: (40,150) — the rule's constant pick
    is the DOOMED hand (SHUTDOWN mid-push, slab stays, world_edits
    0, goal None) while the flip arms (fixed_b, feas) name rover_b
    and the SAME decision SUCCEEDS at 200 s; (150,40) mirrors — the
    rule succeeds, fixed_b dies. Same stage, same mask; only the
    packs and the reader differ;
  * the b-side bill with WIDE margins (90 ok / 80 fail — the exact
    85/84 edge rides the committed scan log and the report, never a
    brittle test constant);
  * the feas arm's law ON THE REAL STAGE (the policy gate pinned the
    synthetic-survey law; this pins the whole loop): it names the
    feasible hand on all four held-out crossover pairs, takes the
    NEAREST at (150,150), and at (60,70) it HOLDS — 100+ repeated
    hold rows, ZERO task rows, ZERO SHUTDOWN rows: a NEVER with a
    DIFFERENT ledger, and the honest word is hold != saving;
  * the feas arm REFUSES to run on e2h (candidates carry no number)
    — a feasibility rule without the number never falls back to the
    rule, and never runs on a 0;
  * battery levels offered are beacon PICTURES that UPDATE: present
    on e2 candidates, never above the drawn capacity, strictly
    LOWER later than earlier while the fleet idles (a level frozen
    at spawn capacity would mean the channel never updates — the
    brief's requirement 7 would fail silently, so this pins it
    LOUD); and on e2h NO candidate carries the key at all;
  * the NEVER mechanism, CORRECTED PROSE pinned (the trace also
    corrects the DESIGNER'S inherited words — the entry-30 law
    runs both directions): after a hand is dispatched the uav NEVER
    re-consults that site (the dispatch bookkeeping pops only on an
    explicit REJECT or an answer timeout, and the e-family stages
    set neither), so a doomed push ends in SILENCE — task, accept,
    work_start, SHUTDOWN, then the clock — NOT in "the retry to
    rover_b misses the clock". Entry 36's outcome facts (NEVER +
    slab stays + cheaper loss) stand UNTOUCHED; its CAUSE wording
    was inherited prediction; the correction rides HERE, and this
    pin keeps it from rotting.
"""
import copy
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import run_mission                          # noqa: E402
import policy as P                          # noqa: E402

FEAS = {"name": "feas", "bill_wh": 85.0}
FA = {"name": "fixed", "rover": "rover_a"}
FB = {"name": "fixed", "rover": "rover_b"}


def _e2(pair, spec=None, name="rl_coord_e2"):
    scen = run_mission.load_scenario(run_mission.scenario_path(name))
    scen["fleet"]["rover_a"]["battery_wh"] = float(pair[0])
    scen["fleet"]["rover_b"]["battery_wh"] = float(pair[1])
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    return run_mission.Rollout(scen).run()


def _first_task(ro):
    return next((d["chosen"] for d in ro.decisions
                 if d["chosen"].startswith("task:")), None)


def _total_wh(ro):
    return sum(r["wh_move"] + r["wh_tx"] for r in ro.energy)


class Spy(P.Policy):
    """records every consult's observation (deep-copied) from the
    seam's OWN view; with inner_spec it WRAPS a real arm (the
    staleness pins need the arm's real decisions observed, not the
    spy's guess — replacing the arm with the spy would change the
    trajectory the pin is about)."""
    kind = "spy"

    def __init__(self, inner_spec=None):
        P.Policy.__init__(self, {"name": "spy"})
        self.inner = P.load_policy(inner_spec) if inner_spec else None
        self.rows = []

    def select(self, obs, legal):
        self.rows.append((copy.deepcopy(obs), list(sorted(legal))))
        if self.inner is not None:
            return self.inner.select(obs, list(sorted(legal)))
        hands = [c["rover"] for c in obs["candidates"]]
        return hands[0] if hands else "wait"


# ---------------------------------------------------------------- loaders

def test_e2_loader_pairs_the_watch_and_e2h_carries_neither():
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e2"))
    assert bool(scen["hello_battery"])
    assert scen["fleet"]["uav"].get("battery_watch") is True
    hid = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e2h"))
    assert not bool(hid.get("hello_battery", False))
    assert not hid["fleet"]["uav"].get("battery_watch"), (
        "e2h must be GENUINELY hidden: no broadcast AND no watch — "
        "this is the access half of the design, not a half-knob")


def test_e2h_is_e2_with_exactly_one_field_moved():
    """drift between a mirror pair is a REAL defect: compare every
    field of the two loaded scenarios (variant NAME excepted)."""
    a = run_mission.load_scenario(run_mission.scenario_path(
        "rl_coord_e2"))
    b = run_mission.load_scenario(run_mission.scenario_path(
        "rl_coord_e2h"))
    a.pop("variant")
    b.pop("variant")
    wa = a["fleet"]["uav"].pop("battery_watch", None)
    wb = b["fleet"]["uav"].pop("battery_watch", None)
    ha, hb = a.pop("hello_battery", False), b.pop("hello_battery",
                                                  False)
    assert ha is True and not hb
    assert wa is True and wb is None
    assert a == b, "e2h drifted from e2 outside the ONE knob"


# ---------------------------------------------------------- choice law

def test_e2_the_law_picks_rover_a_at_every_pair():
    for pair in ((40, 150), (150, 40), (60, 70)):
        ro = _e2(pair)
        t0 = _first_task(ro)
        assert t0 is not None and t0.startswith("task:rover_a"), (
            "e2's determinism law broken: the shipped nearest-fix "
            "law must pick rover_a at every pair — if the rule "
            "dodged the risk the stage would measure nothing")
        rej = [d for d in ro.decisions if d["agent"] == "rover_a"
               and d["chosen"].startswith("reject_task")]
        assert not rej, (
            "both hands are ARMED (the lane arms the push) — a "
            "reject row would make the stage about capability, "
            "not energy")


def test_e2_baseline_both_sufficient_closes_with_one_edit():
    ro = _e2((150, 150))
    ag, t = run_mission.goal_met(ro)
    assert ag == "c2" and t == 200.0
    assert len(ro.world_edits) == 1 and not ro.shutdowns


def test_e2_both_polarities_the_flip_is_the_whole_point():
    # (40,150): the rule's constant pick is the DOOMED hand.
    rule_low_a = _e2((40, 150))
    ag, t = run_mission.goal_met(rule_low_a)
    assert ag is None and t is None
    assert any(s["name"] == "rover_a" for s in rule_low_a.shutdowns)
    assert len(rule_low_a.world_edits) == 0, (
        "the slab STAYS — the objective itself failed, not some "
        "optional work")
    # the flip arm (a hand-set constant on the OTHER rover):
    fb_succeeds = _e2((40, 150), FB)
    ag2, t2 = run_mission.goal_met(fb_succeeds)
    assert ag2 == "c2" and t2 == 200.0
    assert len(fb_succeeds.world_edits) == 1
    assert not fb_succeeds.shutdowns
    # (150,40) mirrors: the rule now succeeds; fixed_b now dies.
    rule_succeeds = _e2((150, 40))
    ag3, t3 = run_mission.goal_met(rule_succeeds)
    assert ag3 == "c2" and t3 == 200.0
    fb_doomed = _e2((150, 40), FB)
    ag4, t4 = run_mission.goal_met(fb_doomed)
    assert ag4 is None and t4 is None
    assert any(s["name"] == "rover_b" for s in fb_doomed.shutdowns)
    assert len(fb_doomed.world_edits) == 0
    # NEVER is NOT a saving on either side (entry 36's trap, now
    # certified on the b hand too): the doomed run spends FEWER
    # fleet Wh than the succeeding one at the mirrored pair.
    assert _total_wh(fb_doomed) < _total_wh(rule_succeeds)
    assert _total_wh(fb_doomed) < _total_wh(fb_succeeds)


def test_e2_bside_bracket_wide_margins_certified():
    """the DESIGN's b-side certification (out/e37_certify log): the
    SAME bill kills either hand; tests pin WIDE margins (90 ok / 80
    fail) so the exact 85/84 edge rides the committed scan log and
    the report, not a brittle test constant."""
    ok = _e2((150, 90), FB)
    ag, t = run_mission.goal_met(ok)
    assert ag == "c2" and t == 200.0 and len(ok.world_edits) == 1
    dead = _e2((150, 80), FB)
    ag2, _t2 = run_mission.goal_met(dead)
    assert ag2 is None and len(dead.world_edits) == 0
    assert any(s["name"] == "rover_b" for s in dead.shutdowns)
    # the dead hand's ledger tops out AT capacity (capped draw):
    assert dead.batteries["rover_b"].left <= 1e-9


# --------------------------------------------------------------- feas

def test_e2_feas_names_the_feasible_hand_on_every_crossover_pair():
    for pair, want in (((55, 135), "rover_b"), ((135, 55), "rover_a"),
                       ((72, 110), "rover_b"), ((110, 72), "rover_a")):
        ro = _e2(pair, FEAS)
        t0 = _first_task(ro)
        assert t0 is not None and t0.startswith(f"task:{want}"), (
            f"feas picked the wrong hand at {pair}: {t0}")
        ag, t = run_mission.goal_met(ro)
        assert ag == "c2" and t == 200.0 and len(ro.world_edits) == 1


def test_e2_feas_both_feasible_nearest_both_infeasible_holds():
    ok = _e2((150, 150), FEAS)
    t0 = _first_task(ok)
    assert t0 is not None and t0.startswith("task:rover_a"), (
        "both feasible -> the shipped nearest tie law decides, not "
        "a new preference")
    assert run_mission.goal_met(ok)[0] == "c2"
    hold = _e2((60, 70), FEAS)
    assert _first_task(hold) is None, (
        "NO task row may exist — the arm holds rather than burning "
        "a doomed rover")
    ag, t = run_mission.goal_met(hold)
    assert ag is None and t is None
    assert not hold.shutdowns, (
        "the hold ledger has ZERO SHUTDOWN rows — hold and task-"
        "then-die are BOTH NEVER but their LEDGERS differ; figures "
        "and report must never read the hold's low Wh as a saving")
    holds = sum(1 for d in hold.decisions
                if d["chosen"].startswith("hold:")
                and d["agent"] == "uav")
    assert holds > 100, (
        "the hold is REPEATED every tempo — the arm is asked again "
        "and again; a silent single hold would hide that the "
        "question keeps being asked")


def test_e2h_feas_refuses_never_falls_back():
    scen = run_mission.load_scenario(run_mission.scenario_path(
        "rl_coord_e2h"))
    scen["fleet"]["uav"]["task_policy"] = FEAS
    try:
        run_mission.Rollout(scen).run()
        assert False, "feas on a battery-less stage must RAISE"
    except ValueError as e:
        assert "battery" in str(e)


# ------------------------------------------------- visibility/levels

def test_e2h_no_candidate_carries_battery_at_all():
    ro = run_mission.Rollout(run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e2h")))
    sp = Spy()
    ro.agents["uav"].task_policy = sp
    ro.run()
    assert len(sp.rows) >= 1, "e2h must still consult the seam"
    for o, _ in sp.rows:
        for c in o["candidates"]:
            assert "battery_wh" not in c


def test_e2_candidate_levels_are_beacon_pictures_that_update():
    """(60,70) with a feasibility bill set IMPOSSIBLY high so the
    arm holds the whole clock: the rovers idle for ~285 s, and every
    consult's stated level is (a) present, (b) at or below the drawn
    capacity, and (c) strictly LOWER at the last consult than at the
    first — the entry-35 stamp law (level stamped at beacon SEND
    time, fix-age tier) executed on the e-family stage. A level
    frozen at the spawn capacity would mean the channel never
    updates — the brief's requirement 7 would fail silently, so
    this pins it LOUD."""
    scen = run_mission.load_scenario(run_mission.scenario_path(
        "rl_coord_e2"))
    scen["fleet"]["rover_a"]["battery_wh"] = 60.0
    scen["fleet"]["rover_b"]["battery_wh"] = 70.0
    ro = run_mission.Rollout(scen)
    sp = Spy({"name": "feas", "bill_wh": 999.0})
    ro.agents["uav"].task_policy = sp
    ro.run()
    assert len(sp.rows) > 100, (
        "the held belief re-consults every tempo — the seam keeps "
        "asking, and THAT is the sample this pin reads")
    la = [next(c["battery_wh"] for c in o["candidates"]
               if c["rover"] == "rover_a") for o, _ in sp.rows]
    assert all(0.0 < x <= 60.0 for x in la), (
        "a stated level is never above the drawn capacity and "
        "never zero (an absent level is a different refusal path)")
    assert la[-1] < la[0] - 1.0, (
        "idle drain over ~285 s is several Wh — a level that never "
        "falls is a frozen picture, not a beacon-updated one")


# ----------------------------------------- corrected NEVER mechanism

def test_e2_doomed_push_ends_in_silence_not_a_retry():
    """the CORRECTION pinned (see module docstring): the uav books
    a dispatch and NEVER re-consults that site — the doomed row's
    decisions show one task, its accept, work_start, then NOTHING
    from the uav: no second task row, no post-death hold row, no
    retry to rover_b. Entry 36's OUTCOME facts stand; its CAUSE
    wording (a retry that misses the clock) was inherited
    prediction, and this pin says what the ledgers actually hold."""
    ro = _e2((40, 150))
    tasks = [d for d in ro.decisions
             if d["chosen"].startswith("task:")
             and not d["chosen"].startswith("task_")]
    assert len(tasks) == 1 and tasks[0]["chosen"].startswith(
        "task:rover_a"), "one dispatch, never a retry"
    sdn = [s for s in ro.shutdowns if s["name"] == "rover_a"]
    assert sdn
    after = [d for d in ro.decisions
             if d["t"] > sdn[0]["t"] and d["agent"] == "uav"
             and (d["chosen"].startswith("task:")
                  or d["chosen"].startswith("hold:"))]
    assert not after, (
        "no uav dispatch decision AFTER the death: the dispatch "
        "bookkeeping (uav.py skips dispatched sites; the entry "
        "pops only on explicit reject/timeout, set by neither "
        "e-family stage) means the NEVER lands by SILENCE")
    assert len(ro.world_edits) == 0
    # the doomed hand died MID-PUSH (capped draw tops AT capacity):
    push = [r for r in ro.energy if r["name"] == "rover_a"
            and r["mode"] == "push_debris"]
    assert push and ro.batteries["rover_a"].left <= 1e-9
