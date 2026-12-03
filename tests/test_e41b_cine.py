"""tests/test_e41b_cine.py — entry 41b (the author's FINAL visual
correction): the cinematic review law, the minimal mission HUD, the
name-tag projection, and the SHORT cards. CPU-only, strata up, no GPU,
no Isaac boot — the venv-side half of the same laws is
`isaac/visual_playback.py --gfx-check` (pxr only, item 7 EXECUTES the
quaternion/basis mirror), and the pixels themselves wait for the
author's one targeted --cine window.

the laws these tests hold, from the author's brief:
  * "Camera changes must use existing recorded poses and events. Do
    not generate false robot movement or fake work." -> the plan is
    DERIVED from the real v2_cut key-event index and every segment
    names its row.
  * "Preserve accurate attribution: the existing v2_cut run is
    rule-based and is Isaac-rendered replay, not live PPO or LLM
    control." -> row 1 of the burned HUD (rendered, then READ BACK
    from pixels) carries PLAYBACK + the rule-based engine.
  * "Keep the complete technical audit information in logs." -> the
    4-line technical caption law is byte-UNMOVED in the sidecar; the
    burned HUD rides beside it as hud_burned, and the encoder's
    readers must tolerate the extra keys.
  * "Avoid oversized title cards, long black screens of text" -> the
    compact cards are the SAME cited lines, filtered — and they carry
    the CARD_NOTE at index 1 (PRESENT-1's exact bug class, so a pair
    render that MUST differ in BYTES pins it).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))

import cine_law                                # noqa: E402
import encode_video                            # noqa: E402
import presentation                            # noqa: E402
import replay_law                              # noqa: E402

REAL = ROOT / "out" / "x1_adaptive_live_v2_cut"


# ---------------------------------------------------------------- law
def test_cine_law_self_check_executes():
    """the module's own teeth run EXECUTED, not just imported."""
    r = subprocess.run([sys.executable, "-I",
                        str(ROOT / "isaac" / "cine_law.py"),
                        "--self-check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "CINE_LAW_SELFCHECK_OK" in r.stdout


def test_plan_on_the_real_v2_cut_ledger_is_the_story_the_brief_asks_for():
    """THE honesty test: the edit plan for the run the video is made
    from comes out of the run's OWN key_events, and the beats match
    the brief's moment list — comm loss, tasking failure,
    reassignment, approach, debris work, discovery, confirmation,
    outcome — with NO hand-placed camera moment."""
    m = replay_law.Mission(str(REAL))
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    at = {round(s["t0"], 1): (s["mode"], s["subject"]) for s in plan}

    def governing(t):
        s = cine_law.segment_at(plan, t)
        return (s["mode"], s["subject"])

    assert plan[0]["mode"] == "wide" and plan[-1]["mode"] == "wide"
    # comm loss at 10 (c2-uav): camera on the moving cam-agent endpoint
    assert governing(10.0) == ("follow", "uav")
    # tasking failure: the camera sits ON the dead node rover_a while
    # the uav tasks/retries/times out on it (92..132)
    assert governing(100.0) == ("follow", "rover_a")
    # reassignment at 132 -> rover_b; approach follows rover_b until
    # work starts at 205
    assert governing(150.0) == ("follow", "rover_b")
    # debris clearing / clearing / discovery / confirmation: the SITE
    # shot holds from work_started (205) through confirmed (286) —
    # the mid-work authority edge (235) and same-hand re-task (240)
    # do NOT yank the view away
    for t in (210.0, 244.0, 246.0, 250.0, 290.0):
        assert governing(t) == ("site", "crash_w"), t
    # outcome -> wide again
    assert governing(330.0) == ("wide", None)
    assert at and plan[0]["t0"] == m.t0 and plan[-1]["t1"] == m.t_end
    # tiles: contiguous, non-overlapping, every cut names a LEDGER row
    assert plan[0]["why"] == "mission start (no row crossed yet)"
    for a, s in zip(plan, plan[1:]):
        assert s["t0"] == a["t1"]                 # contiguous tiling
        assert s["why"] and " @ t=" in s["why"], s["why"]
    assert all(s["mode"] in ("wide", "follow", "site") for s in plan)


def test_camera_positions_are_pure_functions_of_recorded_rows():
    """ROUND THREE rewrote this pin WITH the law. The fixed-standoff
    helpers (follow_cam/site_cam/FOLLOW_STANDOFF/SITE_LIFT) died with
    the rejected 13-15%-dot batch — every camera is now the placement
    LADDER's winner (the laws they left are pinned ABSENT in
    cine_law). What still deserves guarding is the original claim:
    NO INVENTED POSE ANYWHERE. The follow camera looks at the center
    of the NOMINAL box hung off a pose_at ROW; the site box comes
    from the MANIFEST marker + the run's own EDIT rows (marker+pile
    before the clear, marker ALONE after — the edit law read, not a
    fixed size); and the whole call is a pure function — same rows,
    same winner."""
    import diag_law
    m = replay_law.Mission(str(REAL))
    kinds = {n: m.scen["fleet"][n].get("kind", "scripted")
             for n in m.scen["fleet"]}
    tools = {a: diag_law.ground_tag(f)
             for a, f in m.scen["fleet"].items()}
    p = m.pose_at("rover_b", 150.0)
    bx = diag_law.nominal_box(p, diag_law.body_kind(kinds, tools,
                                                   "rover_b"))
    cen = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
    call = lambda: diag_law.place_closeup(  # noqa: E731
        cen, bx, p[3] + 180.0,
        (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
         cine_law.apw_v(cine_law.FOLLOW_APW_H, (1280, 720))),
        (1280, 720), mode="follow")
    cand = call()
    assert abs(cand["look"][0] - cen[0]) < 1e-9 \
        and abs(cand["look"][1] - cen[1]) < 1e-9, \
        "the follow look is the pose ROW's nominal center — nothing invented"
    cand2 = call()
    assert cand["pos"] == cand2["pos"] and cand["cand"] == cand2["cand"], \
        "pure function: the same rows give the same winner (the " \
        "window and the CPU recheck must agree, and they can only if " \
        "the law has no hidden state)"
    mk = {mk["name"]: mk["pos"] for mk in
          json.loads((REAL / "isaac_manifest.json").read_text())
          ["markers"]}
    sbx = diag_law.site_nominal_box(m, "crash_w", 205.0)
    assert sbx is not None
    assert sbx[0][0] <= mk["crash_w"][0] <= sbx[1][0] \
        and sbx[0][1] <= mk["crash_w"][1] <= sbx[1][1], \
        "the site box brackets the MANIFEST marker — no invented site"
    # the pile is EDIT state, not a constant: at t=205 (work_started,
    # before the t=245 clear) marker+pile; at 260 (after) the marker
    # alone — the box must shrink when the rows say the debris is gone:
    sbx2 = diag_law.site_nominal_box(m, "crash_w", 260.0)
    span_before = sbx[1][0] - sbx[0][0]
    span_after = sbx2[1][0] - sbx2[0][0]
    assert span_after < span_before, \
        "site_nominal_box outlived its own edit — a hand-fixed box " \
        "would frame debris the ledgers say is gone"


def test_hud_texts_on_the_real_run_keep_attribution_and_honesty():
    """the brief: mission name + sim time, actual decision engine,
    current task, comms status, short event notification, outcome —
    and the rule-based/playback attribution the run REQUIRES. every
    field harvested from replay_law; the layout law adds no fact."""
    m = replay_law.Mission(str(REAL))
    t = 150.0
    st = m.state_at(t)
    evs = [e for e in m.key_events() if e["t"] <= t][-2:]
    hud = cine_law.hud_texts(t, m.t_end, "x1_adaptive_live_v2_cut",
                             m.engine_note(), m.objective_line(),
                             m.status_line(st), m.net_line(t),
                             st["tasks"], evs)
    assert "PLAYBACK" in hud["top"][0]
    assert "Rule-Based" in hud["top"][0]        # the v2_cut truth
    assert "t=150.0" in hud["top"][1] and "x1_adaptive_live_v2_cut" \
        in hud["top"][1]
    assert hud["top"][2].startswith("task:")
    # ROUND FOUR band law on the REAL run (author's item 6): while
    # the ledgers are still moving, the band is the TWO newest
    # events and NOTHING else — the old filler said row 2's t twice,
    # and the terminal branch it guarded was dead code anyway
    # (startswith('SUCCESS') vs replay_law's 'status: SUCCESS'):
    assert evs and not any(b.startswith("status:")
                           for b in hud["band"]), \
        "no status row while the mission runs"
    assert hud["band"][-1].startswith("t="), \
        "the newest event rides the last band row on the real run"
    # the author's ellipsis complaint, on the real strings (15:51
    # pixels: '... at crash…' / '... last msg…'): clause selection
    # happens BEFORE any fit clips, on EVERY row at EVERY reviewed
    # shot time — zero '…' anywhere:
    assert all("…" not in r for r in hud["top"] + hud["band"]), \
        "a real-ledger HUD row is never chopped mid-clause"
    for tt in (0.1, 42.55, 83.55, 112.0, 205.0, 310.0):
        stt = m.state_at(tt)
        hv = cine_law.hud_texts(tt, m.t_end, "x1_adaptive_live_v2_cut",
                                m.engine_note(), m.objective_line(),
                                m.status_line(stt), m.net_line(tt),
                                stt["tasks"],
                                [e for e in m.key_events()
                                 if e["t"] <= tt][-2:])
        assert all("…" not in r for r in hv["top"] + hv["band"]), \
            f"no ellipsis at shot time t={tt}"
        assert "goal: locate_and_confirm_crash at crash_w" \
            in hv["top"][1], f"the objective clause survives whole " \
                             f"at t={tt} (policy clause dropped)"
    # after goal_met the outcome line rides the band — EXACTLY now,
    # never with the contradicting filler appended to it:
    st2 = m.state_at(320.0)
    hud2 = cine_law.hud_texts(320.0, m.t_end, "x1_adaptive_live_v2_cut",
                              m.engine_note(), m.objective_line(),
                              m.status_line(st2), m.net_line(320.0),
                              st2["tasks"], [])
    assert hud2["band"] and hud2["band"][-1].startswith(
        "status: SUCCESS"), "the terminal line rides the band whole"
    assert all("still running" not in r for r in hud2["top"]
               + hud2["band"]), (
        "a goal_met ledger must never say 'still running' (the "
        "round-three dead branch did exactly that, and the loose "
        "tooth passed anyway)")
    assert all(len(r) <= cine_law.HUD_HONESTY_COLS
               and (len(r) <= cine_law.HUD_MAX_COLS or i == 0)
               for i, r in enumerate(
                   hud["top"] + hud["band"]))  # row 1 gets the wider
                                               # honesty budget; every
                                               # other row the normal one


def test_burned_hud_is_IN_the_pixels_and_the_center_stays_clear():
    """PRESENT-1's teeth on the NEW burn: claimed text must be READ
    BACK from the rendered image; and the author's readability law —
    text belongs at the EDGES, the picture owns the middle."""
    m = replay_law.Mission(str(REAL))
    st = m.state_at(246.0)
    evs = [e for e in m.key_events() if e["t"] <= 246.0][-2:]
    hud = cine_law.hud_texts(246.0, m.t_end, "x1_adaptive_live_v2_cut",
                             m.engine_note(), m.objective_line(),
                             m.status_line(st), m.net_line(246.0),
                             st["tasks"], evs)
    im = Image.fromarray(np.full((720, 1280, 3), 90, dtype=np.uint8))
    cine_law.burn_hud(im, hud)
    a = np.asarray(im)
    strip = a[0:130]
    assert strip.min() < 60 and strip.max() > 180      # band + glyph ink
    center = a[280:450, 280:1000]
    assert int(np.abs(center.astype(int) - 90).max()) == 0
    band = a[720 - 160:720]
    assert band.min() < 60 and band.max() > 140
    # the honesty line's ink specifically lives in the top strip: the
    # first row is drawn first — its band is the first ~lh rows; the
    # strip.min/max test above would pass on ink ALONE, so read the
    # amber honesty-row channel signature: row 0 is amber, rows 1-2
    # near-white. amber = R noticeably > B.
    rows = a[0:130]
    amber = int(((rows[:, :, 0].astype(int) - rows[:, :, 2].astype(int))
                 > 60).sum())
    assert amber > 500, "the amber PLAYBACK row must be IN the image"
    # name tags draw ink at projected positions, nothing elsewhere
    im2 = Image.fromarray(np.full((720, 1280, 3), 90, dtype=np.uint8))
    cine_law.draw_tags(im2, [(300, 300, "rover_b", (0.9, 0.75, 0.2))])
    a2 = np.asarray(im2)
    assert int((np.abs(a2[270:305, 240:380].astype(int) - 90)
                > 40).sum()) > 200
    assert int(np.abs(a2[:, 500:].astype(int) - 90).max()) == 0


# ------------------------------------------------- audit-chain invariance
def test_sidecar_readers_tolerate_the_new_cine_keys(tmp_path):
    """the auditor's byte target (the 4-line 'caption' law) may not
    move; readers must IGNORE the added hud_burned/seg keys, not
    crash on them — and 'caption' must survive verbatim."""
    rec = tmp_path / "rec"
    rec.mkdir()
    Image.new("RGB", (8, 6), (1, 2, 3)).save(rec / "frame_00000_cine.png")
    Image.new("RGB", (8, 6), (4, 5, 6)).save(rec / "frame_00001_cine.png")
    rows = [
        {"kind": "frame", "frame": "frame_00000_cine.png", "t": 0.1,
         "wall": 1000.0, "view": "cine", "caption": ["L1", "L2", "L3",
                                                     "L4"],
         "hud_burned": {"top": ["PLAYBACK — ... | engine: Rule-Based"],
                        "band": ["status: running"]},
         "seg": {"mode": "wide", "subject": None,
                 "why": "mission start (no row crossed yet)"}},
        {"kind": "frame", "frame": "frame_00001_cine.png", "t": 0.6,
         "wall": 1000.5, "view": "cine", "caption": ["L1", "L2", "L3",
                                                     "L4"],
         "hud_burned": {"top": ["PLAYBACK — ... | engine: Rule-Based"],
                        "band": ["t=10 comms_cut: link_down c2-uav"]},
         "seg": {"mode": "follow", "subject": "uav",
                 "why": "comms_cut @ t=10 — link_down c2-uav"}},
        {"kind": "key_event", "t": 10.0, "event_kind": "comms_cut",
         "kind": "key_event", "agent": "c2-uav",
         "text": "link_down c2-uav"},
    ]
    (rec / "events.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    frames, key_ev, meta = encode_video.read_recording(rec)
    assert [f["t"] for f in frames] == [0.1, 0.6]
    assert frames[0]["caption"] == ["L1", "L2", "L3", "L4"]  # untouched
    assert frames[0]["hud_burned"]["top"][0].startswith("PLAYBACK")
    assert key_ev and key_ev[0]["event_kind"] == "comms_cut"


# ---------------------------------------------------------- compact cards
def test_compact_cards_carry_only_cited_lines_and_keeps_the_note_row():
    """--compact-cards: SHORT (the brief), but every surviving line is
    one intro_lines/summary_lines already cites, CARD_NOTE stays at
    index 1 (render_card greys it exactly there — PRESENT-1's bug),
    and the engine + PLAYBACK attribution never leave the card."""
    intro, outro = (presentation.compact_cards(str(REAL))["intro"],
                    presentation.compact_cards(str(REAL))["outro"])
    assert intro[0].startswith("==") and intro[1] == presentation.CARD_NOTE
    assert outro[1] == presentation.CARD_NOTE
    assert len(intro) <= 9 and len(outro) <= 11   # "few lines" law
    joined = "\n".join(intro + outro)
    assert "x1_adaptive_live_v2_cut" in joined
    assert "Rule-Based Baseline" in joined        # attribution kept
    assert "NOT live control" in joined           # playback law kept
    out_j = "\n".join(outro)
    assert "outcome   : " in out_j                # the cited outcome
    assert "goal REACHED" in out_j                # v2_cut truth (310)
    # every kept content line exists VERBATIM in the full builder's
    # output (compact FILTERS citations; it does not author lines) —
    # except the two attribution rows this layer adds, which must be
    # the exact law strings below:
    full_i = presentation.intro_lines(str(REAL))
    full_o = presentation.summary_lines(str(REAL))
    for ln in intro[2:]:
        if ln.startswith(("engine   :", "playback :")):
            continue
        assert ln in full_i, ln
    for ln in outro[2:]:
        if ln.startswith(("engine   :", "playback :")):
            continue
        assert ln in full_o, ln
    assert any(ln.startswith("playback : isaac-rendered REPLAY")
               for ln in intro + outro)


def test_compact_card_pixels_keep_the_not_footage_note_bytes():
    """PRESENT-1's pair-renders-must-differ law, applied to the NEW
    card shape: a compact card rendered WITH the CARD_NOTE and one
    WITHOUT must differ in BYTES — if they match, the note is once
    again claimed-but-not-drawn."""
    cc = presentation.compact_cards(str(REAL))
    a = presentation.render_card(cc["intro"], (1280, 720),
                                 "/tmp/e41b_intro_with_note.png")
    no_note = [cc["intro"][0]] + [ln for ln in cc["intro"][2:]]
    b = presentation.render_card(no_note, (1280, 720),
                                 "/tmp/e41b_intro_without_note.png")
    pa = np.asarray(Image.open(a))
    pb = np.asarray(Image.open(b))
    assert pa.shape == pb.shape
    assert int((pa != pb).sum()) > 0, ("the CARD_NOTE changed nothing "
                                       "in the pixels — the PRESENT-1 "
                                       "class is back")


def test_encode_compact_flag_is_plumbed_and_pinned():
    src = (ROOT / "isaac" / "encode_video.py").read_text()
    assert "--compact-cards" in src
    assert src.count("compact=args.compact_cards") == 2   # both copies
    assert "presentation.compact_cards(" in src
    vpsrc = (ROOT / "isaac" / "visual_playback.py").read_text()
    # the entry-41 audit chain: technical caption field unmoved, HUD
    # rides beside it, cine law module imported
    assert '"view": vkey, "caption": cap' in vpsrc
    assert '"hud_burned"' in vpsrc and "import cine_law" in vpsrc
    # honesty law for the WINDOW file's own static gate
    r = subprocess.run([sys.executable, str(ROOT / "isaac"
                                            / "visual_playback.py"),
                        "--self-check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-800:]
    assert "VISUAL_PLAYBACK_CHECK_OK" in r.stdout
