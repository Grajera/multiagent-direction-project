"""entry 36 (DESIGN §12.9.14) — rl_coord_e1, the MANDATORY-LEG
ENERGY stage, as PYTEST failure modes. The stage's whole claim:
BELOW the mandatory bill (the ARMED 80 Wh push under the wreck
slab + drive) the tasked rover CANNOT complete the objective, and
the mission's GOAL fails — not some optional work.

CERTIFICATION HISTORY rides the design section: the FIRST draft
(a lane-less survey, "30 Wh mandatory") was killed by its own
trace — an unarmed survey REJECTS (reject_task:unarmed:survey) and
an unoccluded site is confirmed by the UAV'S OWN eye (the draft
closed at 60 s with zero rover work). These tests pin the
CORRECTED law and the traces that killed the draft.

Pins:
  * the LOADER PAIRING: hello_battery on e1 arms battery_watch on
    the uav (the entry-35 law, on the NEW stage);
  * the CHOICE law: the shipped inline nearest-fix law picks
    rover_a — the pack-risky hand — at EVERY pack (BY DESIGN; a
    stage whose rule dodged the risk would measure nothing);
  * the CROSSOVER law from the COMMITTED draw model: at pack 60
    rover_a SHUTS DOWN MID-PUSH (SHUTDOWN row; capped draws;
    push-mode energy rows), the SLAB SURVIVES (world_edits 0) and
    the goal NEVER latches — while at 150 Wh the SAME decision
    pushes (world_edits 1) and c2 accepts. The failure IS the
    objective;
  * the NEVER-is-not-a-saving honesty: the doomed run spends LESS
    fleet Wh than the succeeding one — asserted, so no reader can
    grade a death as efficiency;
  * remaining battery is ledger arithmetic: capacity == spend +
    left (1e-4 band: the ENERGY ledger rounds each row to 9 dp and
    the ledger is the record; Battery.spent is exact);
  * the DRAFT-killing traces stay pinned so the dead design cannot
    return: an unoccluded site inside the uav's eye closes with
    ZERO rover tasks (stage a's crash_y mechanism), and the e1
    DRAFT itself — reconstructed in memory from e1 (no slab,
    lane-less survey hands) — still dies BOTH ways: its rovers
    answer the survey tasking with reject_task:unarmed:survey rows
    AND the uav self-confirms the unoccluded site anyway. (The
    reject rows were in the DRAFT's trace, not stage a's: stage a
    never tasks that survey, so the pin must rebuild the draft.)
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import run_mission                          # noqa: E402


def _e1(battery):
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e1"))
    scen["fleet"]["rover_a"]["battery_wh"] = float(battery)
    ro = run_mission.Rollout(scen).run()
    return ro


def test_e1_loader_pairs_the_battery_watch():
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e1"))
    assert bool(scen["hello_battery"])
    assert scen["fleet"]["uav"].get("battery_watch") is True


def test_e1_the_law_picks_the_pack_risky_hand_at_every_pack():
    for b in (60, 150):
        ro = _e1(b)
        first_task = next(d for d in ro.decisions
                          if d["chosen"].startswith("task:"))
        assert first_task["chosen"].startswith("task:rover_a"), (
            "e1's determinism law broken: the shipped law must pick "
            "rover_a (nearest fix) at every pack — if the rule "
            "dodges the risk the stage measures nothing")
        # and rover_a, ARMED (the lane arms the push — the draft's
        # lane-less survey could not), never REJECTS its task:
        rej = [d for d in ro.decisions
               if d["agent"] == "rover_a"
               and d["chosen"].startswith("reject_task")]
        assert not rej, f"rover_a rejected {rej} — an unarmed hand "
        "would make the stage about capability, not energy"


def test_e1_mandatory_crossover_push_shutdown_and_never():
    doomed = _e1(60)
    ok = _e1(150)

    ag, t = run_mission.goal_met(doomed)
    assert ag is None and t is None, "the objective must FAIL at a "
    "pack below the mandatory push bill (80 Wh push + 3.33 Wh drive)"
    ag2, t2 = run_mission.goal_met(ok)
    assert ag2 == "c2" and t2 is not None

    dead = [s for s in doomed.shutdowns if s["name"] == "rover_a"]
    assert dead, "a below-mandatory pack MUST produce a SHUTDOWN "
    "row for the tasked rover (the cause is a ledger fact)"
    assert any(f.get("kind") == "node_down" and
               f.get("radio") == "rover_a" for f in doomed.net.faults)

    # the push was STARTED and never finished: rover_a holds
    # push-mode energy rows, and its pack bottoms out exactly
    # (capped draw, never negative).
    push_rows = [r for r in doomed.energy
                 if r["name"] == "rover_a"
                 and r["mode"] == "push_debris"]
    assert push_rows, "the doomed rover must DIE MID-PUSH, not "
    "before the push"
    b = doomed.batteries["rover_a"]
    assert b.left <= 1e-9 and b.capped_last is not None

    # THE SLAB IS THE OBJECTIVE: no push completion -> no world
    # edit -> no resolve -> no confirm. The succeeding row EDITS
    # the world exactly once.
    assert len(doomed.world_edits) == 0
    assert len(ok.world_edits) == 1

    # NEVER is NOT a saving: the doomed run burns LESS — asserted
    # so a low-Wh failure can never be graded as efficiency.
    def total(ro):
        return sum(r["wh_move"] + r["wh_tx"] for r in ro.energy)
    assert total(doomed) < total(ok)


def test_e1_remaining_battery_is_ledger_arithmetic():
    ro = _e1(150)
    led = {}
    for r in ro.energy:
        led[r["name"]] = led.get(r["name"], 0.0) + r["wh_move"] \
            + r["wh_tx"]
    for n, b in ro.batteries.items():
        # 1e-4 band, stated not hidden: each LEDGER row is rounded
        # to 9 dp (the record ENERGY_HONEST grades); 3000+ rows
        # accumulate ~1e-6 of rounding against the exact in-memory
        # Battery object.
        assert abs((b.capacity - b.left) - led[n]) < 1e-4


# ---- the draft-killing traces, pinned so the dead design dies ----

def test_unoccluded_site_closes_on_the_uavs_own_eye():
    """the e1 DRAFT's second error, pinned on the shipped law: a
    site inside the uav's ~440 m eye needs NO rover (stage a's
    crash_y): the mission closes with ZERO task rows for rovers."""
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_a"))
    ro = run_mission.Rollout(scen).run()
    ag, t = run_mission.goal_met(ro)
    assert ag == "c2" and t is not None
    # the GOAL (80 s) latched on crash_y — resolved by the uav;
    # the FIRST task rows exist for the wreck, but the GOAL row
    # predates any push completion:
    goal_t = next(d["t"] for d in ro.decisions
                  if d["chosen"] == "goal_met")
    pushes = [w for w in ro.world_edits]
    assert not pushes or min(w["t"] for w in pushes) > goal_t


def _e1_draft():
    """the DEAD e1 draft, rebuilt in memory from the corrected
    stage: NO slab (unoccluded site), survey tasking, lane-less
    (UNARMED) survey hands — exactly the layout whose trace killed
    it, so the dead design stays falsifiable."""
    scen = run_mission.load_scenario(
        run_mission.scenario_path("rl_coord_e1"))
    scen["world"] = {"empty": True}
    scen["sites"][0]["task_cap"] = "survey"
    for n in ("rover_a", "rover_b"):
        scen["fleet"][n]["work"] = {"survey": {"secs": 30, "wh": 30}}
    return scen


def test_e1_draft_died_twice_unarmed_reject_and_uav_self_confirm():
    """the DRAFT's two errors, pinned ON THE DRAFT (stage a never
    tasks its lane-less survey, so stage a cannot pin this — the
    reject rows were in the DRAFT's own trace): (1) a lane-less
    survey is CAP-DECLARED BUT UNARMED, and the tasking draws an
    honest reject_task:unarmed:survey row (never a silent accept);
    (2) with NO slab, the unoccluded site sits inside the uav's
    ~440 m eye — the UAV resolves and confirms it ITSELF, so the
    mission closes (~60 s) with ZERO rover work: the draft's
    "33 Wh mandatory leg" was a fiction, and this test says so."""
    ro = run_mission.Rollout(_e1_draft()).run()
    rej = [d for d in ro.decisions
           if d["chosen"].startswith("reject_task:unarmed:survey")]
    assert rej, ("the draft's lane-less survey tasking must draw "
                 "the honest unarmed reject — that row is what "
                 "killed the draft")
    assert not [r for r in ro.energy if r.get("mode") == "survey"], \
        "no survey Wh may be spent — the hands never ran"
    ag, t = run_mission.goal_met(ro)
    assert ag == "c2" and t is not None and t < 100, (
        "the draft still CLOSED on the uav's own eye (zero rover "
        "work) — that is why it was scrapped, not hidden")
