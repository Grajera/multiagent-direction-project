"""tests/test_live_seam.py — §12.6 STAGE B: isaac pixels as an agent's
LIVE eyes (isaac/live_seam.py + the isaac_eye/isaac_feed knobs in
src/agent.py). Design entry 24.

What is at law here:
  * THE SEAM IS CLOSED, NOT SCRIPTED — the fed agent's belief/dwell
    answer to PIXEL VERDICTS ONLY: the feed-off control leaves the
    agent blind even where geometry is clear (load-bearing proof),
    and the Δ=+9 cell shifts the whole fed chain EXACTLY +9 s while
    the un-fed legs do not move. The gate (isaac/live_seam.py
    --self-check, synthetic stage) runs as a test, like every other
    isaac module's self-check.
  * THE SHIPPED GATES SCORE A LIVE RUN UNCHANGED — all five, on the
    REAL arm: DETERMINISM re-plays the live scenario from its
    scenario.json alone (the feed is scenario DATA), and CONFIRM_LAW
    re-judges every isaac-driven confirm against GEOMETRY: a forged
    positive painted onto a genuinely BLIND control frame dies there
    (measured: 41 occluded grid samples name the lie). The auditor
    fix rides too: the audit reads the EARLIEST landing of a per-flow
    mid (the entry-24 d10 exposure — the audit was wrong, not the
    world), and its teeth (never-landed / cite-before-landing) hold.
  * TWO-PROCESS HONESTY — the pose guard: a fed frame may only light a
    belief where THIS run's ledger says its agent stood at the frame's
    recorded pose; on the real arm the guard measures max 0.3 mm, and
    the live dirs' capture plans ride the manifest law (entry 24's
    live_eye_t overlay: response-witness samples where the sim reacts
    before the fed belief lands, controls demanded BEFORE the shove).
  * PINNED TRUTH UNTOUCHED — the d0 live run re-digests BYTE-EXACTLY
    to the shipped adaptive hash (a MEASUREMENT that pixel witness and
    law agreed at every act, never a replay mechanism), and the live
    capture plans are pinned in isaac/offline_batch.json (the four
    shipped entries unchanged).
  * ENTRY 26, THE TWO-CAMERA FAMILY — BOTH camera agents run on isaac
    pixels and the arm STILL re-digests byte-exactly (cam2_d0);
    withholding one eye produces ZERO belief rows for that agent with
    no LOS fallback, and with BOTH withheld the mission NEVER ends
    (load-bearing, not decoration); TWO-SOURCE verification (c2
    confirm_required=2 + uav relay_provenance) accepts only on TWO
    distinct landed reporters — the relayed rover REPORT names its
    original reporter, or the relay's own name steals the voice —
    blind one eye under that policy and the SAME world that closed at
    290 NEVER closes; a per-eye +10 s booking shifts that eye's chain
    and the goal EXACTLY +10; one injected GROUND-TRUTH uplink_cut
    over the accept window shifts the goal +20. The research context
    (question/hypothesis/IV/controlled/DV/expected failures) rides
    from isaac/offline_batch.json INTO each stamped scenario.json, so
    cards/index/package fill without one invented claim.
The GPU half stays the author's: these tests RUN the loop and read the
parent's ALREADY-RENDERED frames; they skip cleanly when the gitignored
out/ frames are not local.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))
import live_seam as lmod          # noqa: E402

PARENT = ROOT / "out" / "x1_adaptive_base_20261122_134046"
PARENT_ADAPTIVE_DIGEST = \
    "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef"

need_frames = pytest.mark.skipif(
    not (PARENT / "isaac" / "frames").exists(),
    reason="no local isaac frames for the pinned adaptive arm — the live "
           "seam's teeth read REAL PNG bytes; nothing to feed")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_live_seam_gate_self_check():
    """the CPU stage (synthetic parent frames + mini scenario) holds
    every seam law: arrival drives the belief clock, Δ shifts exactly,
    feed-off blinds, below_min_px lights nothing, holes/moved aims/
    stale poses/eye-without-the-law all REFUSE, forgery is content-
    reactive and self-labelled, the double run is byte-identical."""
    assert lmod._self_check() == 0


@need_frames
def test_d0_closes_the_real_loop_and_re_digests_the_pinned_arm(tmp_path):
    r = lmod.run_live(PARENT, 0.0, ("rover_b",), cell="d0",
                      out=tmp_path / "live_d0", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    # the pixel witness and the law agreed at EVERY act: byte-exact
    assert r["digest"] == PARENT_ADAPTIVE_DIGEST == r["parent_digest"]
    assert r["pose_max_m"] <= 1e-3                    # live poses == frame poses
    saw = [c for c in r["chain"] if c["kind"] == "decision"
           and c["chosen"] == "saw:crash_w"]
    conf = [c for c in r["chain"] if c["kind"] == "decision"
            and c["chosen"] == "confirmed:crash_w"]
    assert len(saw) == 1 and saw[0]["t"] == 245.0
    frame = (PARENT / "isaac" / "frames" / "rover_b"
             / "crash_w_t00245.00.png")
    assert saw[0]["lit_by_capture_t"] == 245.0
    assert saw[0]["lit_by_sha256"] == _sha(frame)     # the EXACT PNG bytes
    assert len(conf) == 1 and conf[0]["t"] == 285.0   # 40 s dwell rode pixels
    assert len(conf[0]["window_sha256s"]) == 5        # credited window frames
    # belief -> report -> relay -> acceptance, all cited, all measured
    sent = {(c["mid"], c["note"], c["t"]) for c in r["chain"]
            if c["kind"] == "report_sent"}
    assert ("m000138", "contact", 245.0) in sent      # SAME act as the sight
    assert ("m000158", "confirm", 285.0) in sent      # 40 s after it
    dl = {c["mid"]: c for c in r["chain"]
          if c["kind"] == "report_delivered"}
    assert dl["m000138"]["latency_s"] == 0.4
    assert any(x.startswith("uav forward")
               for x in dl["m000138"]["cited_by"])
    ms = {(c["chosen"], c["t"], tuple(c["cites"] or ()))
          for c in r["chain"] if c["kind"] == "mission_state"}
    assert ("accept:crash_w", 290.0, ("m000159",)) in ms
    assert ("goal_met", 290.0, ()) in ms
    assert any(c["kind"] == "world_edit" and c["t"] == 245.0
               and c["boxes_removed"] == 4 for c in r["chain"])
    # the provenance note names the exact frame in the run's own words
    notes = [json.loads(l) for l in
             (tmp_path / "live_d0" / "notes.jsonl").read_text().splitlines()
             if l.strip()]
    n = [x for x in notes if x["rule"] == "rover.isaac_pixel_sight"]
    assert len(n) == 1 and n[0]["frame_sha256"] == _sha(frame)
    # the live capture plan == the shipped plan (Δ=0 asks for nothing new)
    lm = json.loads((tmp_path / "live_d0" / "isaac_manifest.json").read_text())
    pm = json.loads((PARENT / "isaac_manifest.json").read_text())
    assert lm["digest"] == pm["digest"]


@need_frames
def test_d10_shifts_the_fed_leg_exactly_and_loses_the_goal_race(tmp_path):
    r = lmod.run_live(PARENT, 10.0, ("rover_b",), cell="d10",
                      out=tmp_path / "live_d10", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    assert r["digest"] != PARENT_ADAPTIVE_DIGEST      # only the fed chain moved
    saw = [c for c in r["chain"] if c["kind"] == "decision"
           and c["chosen"] == "saw:crash_w"]
    conf = [c for c in r["chain"] if c["kind"] == "decision"
            and c["chosen"] == "confirmed:crash_w"]
    # observation captured at 245 ARRIVES at 255; the whole fed chain
    # rides +10 — SIM seconds, the scenario-declared booking
    assert len(saw) == 1 and saw[0]["t"] == 255.0 and saw[0]["lit_by_capture_t"] == 245.0
    assert len(conf) == 1 and conf[0]["t"] == 295.0
    ms = {(c["chosen"], c["t"], tuple(c["cites"] or ()))
          for c in r["chain"] if c["kind"] == "mission_state"}
    # goal still 290 — but by the UAV's OWN un-fed chain (its own law
    # lit at 246); the isaac-fed rover chain lands at 295, AFTER the
    # mission ends, cited by nobody. honest: load-bearing for the
    # rover leg, not yet for this mission's end (stage B's next
    # experiments: eyes on the camera agents, severed chains)
    assert ("goal_met", 290.0, ()) in ms
    cited = [x for x in ms if x[0] == "accept:crash_w"]
    assert cited and cited[0][1] == 290.0
    mid = cited[0][2][0]
    assert mid != "m000159"                           # not the rover's chain
    # the audit fix's real exposure: per-flow mids collide; the CITED
    # mid must have LANDED at c2 before 290 (earliest-landing reading)
    deliv = [json.loads(l) for l in
             (tmp_path / "live_d10" / "comms.jsonl").read_text().splitlines()
             if '"ev": "deliver"' in l and f'"{mid}"' in l and '"to": "c2"' in l]
    assert deliv and min(e["t"] for e in deliv) < 290.0
    # the fed confirm REPORT still rode the comms law, to nobody's use
    assert any(c["kind"] == "report_sent" and c["note"] == "confirm"
               and c["t"] == 295.0 for c in r["chain"])


@need_frames
def test_feed_off_blinds_the_fed_agent_on_the_real_arm(tmp_path):
    r = lmod.run_live(PARENT, 0.0, ("rover_b",), cell="off", no_feed=True,
                      out=tmp_path / "live_off", quiet=True)
    assert r["feed_n"] == 0
    rows = [json.loads(l) for l in
            (tmp_path / "live_off" / "decisions.jsonl").read_text().splitlines()
            if l.strip()]
    mine = [d for d in rows if d["agent"] == "rover_b"
            and d["klass"] == "local_distinction"]
    assert not mine            # blind though the geometry is clear:
    # the isaac observation is LOAD-BEARING for that agent's whole
    # belief chain — nothing here is decor
    assert any(d["agent"] == "uav" and d["chosen"] == "saw:crash_w"
               for d in rows)     # un-fed legs ride on, by their own laws


@need_frames
def test_forged_positive_dies_at_the_shipped_confirm_law(tmp_path):
    """a forged 'detected' pasted onto a REAL control frame (195.42:
    the pinned pixels show NOTHING resolvable there, the debris pile
    still occludes the site) lights the belief — then the shipped
    CONFIRM_LAW re-runs site_visible across the credited window and
    REFUSES the confirm. pixels cannot lie about geometry."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b",), cell="forge",
                      out=tmp_path / "live_f",
                      forge=[{"agent": "rover_b", "t_capture": 195.42,
                              "verdict": "detected"}], quiet=True)
    assert r["rc"] == 1 and not r["gates_ok"]
    conf_line = [ln for ln in r["gate_lines"] if ln.startswith("CONFIRM_LAW")]
    assert conf_line and conf_line[0].startswith("CONFIRM_LAW_FAILED")
    assert "did not resolve crash_w" in conf_line[0]
    saw = [c for c in r["chain"] if c["kind"] == "decision"
           and c["chosen"] == "saw:crash_w"]
    assert len(saw) == 1 and saw[0]["t"] == 196.0    # believed the lie...
    assert saw[0]["lit_by_capture_t"] == 195.42      # ...at the named frame
    # and the dir self-declares its forgery in its own stamp
    stamp = json.loads((tmp_path / "live_f" / "scenario.json").read_text())
    assert stamp["scen"]["live_seam"]["forged"]


@need_frames
def test_live_capture_plans_are_pinned_and_name_the_new_witness(tmp_path):
    """config == on-disk law: the live dirs' capture plans match the
    digests isaac/offline_batch.json pins (the four shipped entries
    untouched), and the d10 plan carries the ONE frame the shipped
    batch never demanded — the post-decision witness at t=295 — plus a
    resolvable RESPONSE WITNESS at 245 (the shove seen from the live
    pose, before the fed belief lights at 255)."""
    pins = {e["arm"]: e for e in json.loads(
        (ROOT / "isaac" / "offline_batch.json").read_text())["dirs"]}
    assert len(pins) == 14 and all(
        e in pins for e in ("s2-control", "centralized", "delegated",
                            "adaptive", "live-seam-d0", "live-seam-d10"))
    r0 = lmod.run_live(PARENT, 0.0, ("rover_b",), cell="d0",
                       out=tmp_path / "live_d0", quiet=True)
    r1 = lmod.run_live(PARENT, 10.0, ("rover_b",), cell="d10",
                       out=tmp_path / "live_d10", quiet=True)
    assert r0["manifest_digest"] == pins["live-seam-d0"]["manifest_digest"]
    assert r1["manifest_digest"] == pins["live-seam-d10"]["manifest_digest"]
    m1 = json.loads((tmp_path / "live_d10" / "isaac_manifest.json").read_text())
    assert len(m1["captures"]) == pins["live-seam-d10"]["captures"]
    names = {c["agent"] + "/" + c["frame"] for c in m1["captures"]}
    par_names = {c["agent"] + "/" + c["frame"] for c in json.loads(
        (PARENT / "isaac_manifest.json").read_text())["captures"]}
    assert names - par_names == {"rover_b/crash_w_t00295.00.png"}
    wit = [c for c in m1["captures"] if "response witness" in c["why"]]
    assert len(wit) == 1 and wit[0]["t"] == 245.0 \
        and wit[0]["expect"] == "resolvable"


# ==== entry 26: the two-camera family + verification cells ====

def _rows(d: Path):
    return [json.loads(l) for l in
            (d / "decisions.jsonl").read_text().splitlines() if l.strip()]


@need_frames
def test_cam2_d0_two_isaac_eyes_re_digest_the_pinned_arm(tmp_path):
    """BOTH camera agents on isaac pixels — rover_b AND the uav — and
    the mission STILL re-digests the pinned adaptive arm byte-exactly:
    each belief lit by its OWN recorded PNG bytes (pose guard <= 1 mm
    for both stances), each 40 s dwell credited on the pixel lock,
    c2's accept citing the SAME relayed mid. Two independent isaac
    eyes replacing the sim's LOS algebra, zero ledger movement."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), cell="cam2_d0",
                      out=tmp_path / "live_cam2", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    assert r["digest"] == PARENT_ADAPTIVE_DIGEST      # byte-exact, TWO eyes
    assert r["feed_n"] == 22 and r["pose_max_m"] <= 1e-3
    rows = _rows(tmp_path / "live_cam2")
    for ag, t_saw, t_conf in (("rover_b", 245.0, 285.0), ("uav", 246.0, 286.0)):
        assert [d["t"] for d in rows if d["agent"] == ag
                and d["chosen"] == "saw:crash_w"] == [t_saw]
        assert [d["t"] for d in rows if d["agent"] == ag
                and d["chosen"] == "confirmed:crash_w"] == [t_conf]
    notes = [json.loads(l) for l in
             (tmp_path / "live_cam2" / "notes.jsonl").read_text()
             .splitlines() if l.strip()]
    rules = sorted({n["rule"] for n in notes if "isaac_pixel_sight" in n["rule"]})
    assert rules == ["rover.isaac_pixel_sight", "uav.isaac_pixel_sight"]
    # the uav note names the EXACT uav frame bytes
    fu = PARENT / "isaac" / "frames" / "uav" / "crash_w_t00246.00.png"
    nu = [n for n in notes if n["rule"] == "uav.isaac_pixel_sight"]
    assert len(nu) == 1 and nu[0]["frame_sha256"] == _sha(fu)


@need_frames
def test_blind_cells_knowledge_is_separate_and_the_both_cell_is_never(tmp_path):
    """withheld feeds, one per eye: the blind agent produces ZERO
    belief rows even where its own geometry resolves (no LOS fallback);
    each fed eye alone carries the mission (goal 290); with BOTH
    withheld the mission NEVER ends — the isaac observations are
    load-bearing, not decoration (rover_a's stance never resolves
    crash_w). digests differ from the pinned arm in every cell."""
    rb = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), blind=("uav",),
                       cell="cam2_blind_r", out=tmp_path / "b_r", quiet=True)
    ru = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), blind=("rover_b",),
                       cell="cam2_blind_u", out=tmp_path / "b_u", quiet=True)
    rboth = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"),
                          blind=("rover_b", "uav"), cell="cam2_blind_both",
                          out=tmp_path / "b_both", quiet=True)
    for r in (rb, ru, rboth):
        assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    d_r = _rows(tmp_path / "b_r")
    assert not [d for d in d_r if d["agent"] == "uav"
                and d["klass"] == "local_distinction"]
    assert [d["t"] for d in d_r if d["agent"] == "rover_b"
            and d["chosen"] == "confirmed:crash_w"] == [285.0]
    assert [d["t"] for d in d_r if d["chosen"] == "goal_met"] == [290.0]
    d_u = _rows(tmp_path / "b_u")
    assert not [d for d in d_u if d["agent"] == "rover_b"
                and d["klass"] == "local_distinction"]
    assert [d["t"] for d in d_u if d["chosen"] == "goal_met"] == [290.0]
    d_b = _rows(tmp_path / "b_both")
    assert not [d for d in d_b if d["chosen"].startswith(("saw:", "confirmed:"))
                and d["agent"] in ("rover_b", "uav")]
    assert not [d for d in d_b if d["chosen"] == "goal_met"]   # NEVER ends
    for r in (rb, ru, rboth):
        assert r["digest"] != PARENT_ADAPTIVE_DIGEST


@need_frames
def test_two_source_accept_cites_both_reporters_via_relay_provenance(tmp_path):
    """--verify 2 (c2.confirm_required=2 + relay_provenance armed):
    the single accept2 cites TWO landed mids — rover_b's confirm
    RELAYED with relayed_from naming rover_b (without that provenance
    the uav's relay name would steal the rover's voice and the count
    stalls at 1: uav.py's vc twin measures the stall) — beside the
    uav's own dwell confirm. Same timeline as one voice (goal 290):
    verification changes WHO must confirm, never WHEN the world is
    ready. c2.rule3_multi names required=2 + the counted confirmers."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                      cell="v2_d0", out=tmp_path / "v2", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    assert r["digest"] != PARENT_ADAPTIVE_DIGEST      # policy rows + relay bytes
    rows = _rows(tmp_path / "v2")
    acc = [d for d in rows if d["klass"] == "confirm_accept"]
    assert len(acc) == 1 and acc[0]["chosen"] == "accept2:crash_w"
    assert len(acc[0]["enabled_by"]) == 2
    assert [d["t"] for d in rows if d["chosen"] == "goal_met"] == [290.0]
    comms = [json.loads(l) for l in
             (tmp_path / "v2" / "comms.jsonl").read_text().splitlines()
             if l.strip()]
    prov = [e for e in comms if e.get("ev") == "send" and (e.get("payload")
            or {}).get("relayed_from") == "rover_b"]
    assert prov                                    # provenance on the relay
    notes = [json.loads(l) for l in
             (tmp_path / "v2" / "notes.jsonl").read_text().splitlines()
             if l.strip()]
    n = [x for x in notes if x["rule"] == "c2.rule3_multi"]
    assert len(n) == 1 and n[0]["required"] == 2 \
        and sorted(n[0]["confirmers"]) == ["rover_b", "uav"]


@need_frames
def test_two_source_policy_blind_eye_changes_the_mission_outcome(tmp_path):
    """THE headline causal cell: same fed world as cam2_blind_r (the
    uav confirms cleanly at 286) + the two-source POLICY -> one voice
    can never satisfy it: NO accept, NO goal_met, the mission NEVER
    ends. The 40 s dwell law untouched (the uav still earned 246->286);
    the verification POLICY converted a sensor loss into a mission
    failure."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                      blind=("rover_b",), cell="v2_blind_r",
                      out=tmp_path / "v2b", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    rows = _rows(tmp_path / "v2b")
    assert [d["t"] for d in rows if d["agent"] == "uav"
            and d["chosen"] == "confirmed:crash_w"] == [286.0]
    assert not [d for d in rows if d["klass"] == "confirm_accept"]
    assert not [d for d in rows if d["chosen"] == "goal_met"]
    # the uav's clean confirm still LANDED — the failure is the COUNT,
    # not the comms
    comms = [json.loads(l) for l in
             (tmp_path / "v2b" / "comms.jsonl").read_text().splitlines()
             if l.strip()]
    assert any(e.get("ev") == "deliver" and e.get("to") == "c2"
               and (e.get("payload") or {}).get("note") == "confirm"
               for e in comms)


@need_frames
def test_per_eye_delay_shifts_only_that_eye_and_the_goal(tmp_path):
    """--delay uav=10 (per-eye SIM-seconds booking): the uav chain
    shifts EXACTLY +10 (saw 256 conf 296) and the two-source goal
    moves 290 -> 300; rover_b's rows stay at 245/285 — a per-agent
    sensor booking, not a global pause."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                      delay={"uav": 10.0}, cell="v2_delay_u",
                      out=tmp_path / "v2d", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    rows = _rows(tmp_path / "v2d")
    assert [d["t"] for d in rows if d["agent"] == "uav"
            and d["chosen"] == "saw:crash_w"] == [256.0]
    assert [d["t"] for d in rows if d["agent"] == "uav"
            and d["chosen"] == "confirmed:crash_w"] == [296.0]
    assert [d["t"] for d in rows if d["agent"] == "rover_b"
            and d["chosen"] == "saw:crash_w"] == [245.0]
    acc = [d for d in rows if d["klass"] == "confirm_accept"]
    assert len(acc) == 1 and acc[0]["t"] == 300.0 and len(acc[0]["enabled_by"]) == 2
    assert [d["t"] for d in rows if d["chosen"] == "goal_met"] == [300.0]
    sc = json.loads((tmp_path / "v2d" / "scenario.json").read_text())["scen"]
    assert sc["isaac_sensor_latency_s"] == {"rover_b": 0.0, "uav": 10.0}


@need_frames
def test_injected_comms_fault_shifts_the_two_source_goal(tmp_path):
    """same eyes + policy as v2_d0, ONE injected scenario-declared
    GROUND-TRUTH fault (uplink_cut c2-uav [284,300)): both dwell
    windows still complete (conf 285/286) but both confirmations queue
    through the cut (measured +14.3 s) -> accept2 at 310, goal +20.
    The fault rides scenario.json as GROUND TRUTH; nothing scripted."""
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                      faults=[{"kind": "uplink_cut", "pair": ["c2", "uav"],
                               "at_s": 284.0, "until_s": 300.0}],
                      cell="v2_cut", out=tmp_path / "v2c", quiet=True)
    assert r["rc"] == 0 and r["gates_ok"], r["gate_lines"]
    rows = _rows(tmp_path / "v2c")
    assert [d["t"] for d in rows if d["chosen"] == "goal_met"] == [310.0]
    sc = json.loads((tmp_path / "v2c" / "scenario.json").read_text())["scen"]
    assert any(f["kind"] == "uplink_cut" for f in sc["faults"])
    assert sc["live_seam"]["injected_faults"]
    dl = [c for c in r["chain"] if c["kind"] == "report_delivered"
          and c["note"] == "confirm" and c["agent"] == "c2"]
    assert dl and max(c["latency_s"] for c in dl) > 14.0


@need_frames
def test_research_block_stamps_from_the_batch_config(tmp_path):
    """the experiment config in isaac/offline_batch.json rides INTO
    the scenario (cards/index/package fill automatically): the stamp
    fires when the planned dir matches an entry, and a redirected --out
    that matches nothing gets NO research block (the cards' honest
    UNKNOWN pair still prints — no block, no claim)."""
    pins = [e for e in json.loads(
        (ROOT / "isaac" / "offline_batch.json").read_text())["dirs"]
        if e.get("research")]
    assert len(pins) == 8
    ent = next(e for e in pins if e["dir"].endswith("v2_blind_r"))
    r = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                      blind=("rover_b",), cell="v2_blind_r",
                      out=tmp_path / "x1_adaptive_live_v2_blind_r",
                      quiet=True)
    sc = json.loads((tmp_path / "x1_adaptive_live_v2_blind_r" / "scenario.json")
                    .read_text())["scen"]
    assert sc["live_seam"]["research_stamped"]
    assert sc["research"] == ent["research"]
    r2 = lmod.run_live(PARENT, 0.0, ("rover_b", "uav"), verify=2,
                       blind=("rover_b",), cell="v2_blind_r",
                       out=tmp_path / "nowhere_match", quiet=True)
    sc2 = json.loads((tmp_path / "nowhere_match" / "scenario.json")
                     .read_text())["scen"]
    assert not sc2["live_seam"]["research_stamped"] and "research" not in sc2


def test_batch_pins_grew_to_the_cell_family_shipped_entries_untouched():
    """the six entry-24-era pins keep their exact digests; the eight
    entry-26 cells are pinned with research blocks; every live cell dir
    on disk carries a live manifest matching its pinned digest."""
    entries = json.loads(
        (ROOT / "isaac" / "offline_batch.json").read_text())["dirs"]
    by = {e["arm"]: e for e in entries}
    assert len(by) == 14
    for arm, dig in (("s2-control", "f4353f03e0d02eb9"),
                     ("centralized", "809627f55ae23e07"),
                     ("delegated", "9fc08928cb12fa75"),
                     ("adaptive", "9fc08928cb12fa75"),
                     ("live-seam-d0", "9fc08928cb12fa75"),
                     ("live-seam-d10", "d378383a93501951")):
        assert by[arm]["manifest_digest"].startswith(dig)
    for arm in ("live-cam2-d0", "live-cam2-blind-r", "live-cam2-blind-u",
                "live-cam2-blind-both", "live-cam2-v2-d0",
                "live-cam2-v2-blind-r", "live-cam2-v2-delay-u",
                "live-cam2-v2-cut"):
        e = by[arm]
        assert e["research"]["question"] and e["research"]["hypothesis"]
        d = ROOT / e["dir"]
        if (d / "isaac_manifest.json").exists():   # gitignored out/: skip when absent
            lm = json.loads((d / "isaac_manifest.json").read_text())
            assert lm["digest"] == e["manifest_digest"]
            assert len(lm["captures"]) == e["captures"]


def test_unconverged_render_ledger_refuses_the_cell(tmp_path, monkeypatch):
    """entry 27 follow-up (the author's law): a frame the renderer
    itself recorded WARM_NOT_CONVERGED is an evidence-quality
    UNRESOLVED capture — it must NEVER masquerade as a trustworthy
    positive OR negative Isaac observation. The live seam REFUSES the
    whole cell on it (the same loud path as a missing frame or a
    moved aim), so a stale render-state frame can never light — nor
    silently fail to light — a belief on the GPU's schedule. The
    ledger row here is SYNTHETIC (monkeypatched witness); the frames
    on disk stay honest."""
    real = lmod.iobs.derive_observation

    def fake(man_path, cap, marker_pos):
        o = real(man_path, cap, marker_pos)
        if cap["agent"] == "rover_b" and cap["t"] == 245.0:
            return dict(o, verdict=lmod.iobs.UNCONV,
                        note=("RENDER NOT CONVERGED — synthetic test "
                              "ledger row"))
        return o

    monkeypatch.setattr(lmod.iobs, "derive_observation", fake)
    r = lmod.run_live(PARENT, 0.0, ("rover_b",), cell="unconv",
                      out=tmp_path / "live_unconv", quiet=True)
    assert r["rc"] == 1 and "LIVE_SEAM_REFUSED" in r["refuse"]
    assert "NOT CONVERGED" in r["refuse"]
    assert not (tmp_path / "live_unconv" / "decisions.jsonl").exists()
