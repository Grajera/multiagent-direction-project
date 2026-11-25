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
    assert len(pins) == 6 and all(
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
