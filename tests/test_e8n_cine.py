"""tests/test_e8n_cine.py — ENTRY 8N (fix the world_v1 cinematic
replay cameras): the author's pixel review of the 8L pair named four
mechanical defects, and every law that answers them is CPU arithmetic
pinned HERE before any GPU window is ever bought again:

  1. the burned BANNER lied — the PPO arm said "Rule-Based Baseline"
     because replay_law.engine_note() only knew the OLD grid layout
     <grid>/runs/<scenario__arm>; the 8L layout is
     <grid>/runs/<scenario>/<arm>. Pinned on the REAL 8L dirs AND on
     the stage-b eval1 pair (the fix feeds both).
  2. follow shots FILLED the frame (uav close-ups) — the follow band
     is now its own MODE band [26,42]% (MEDIUM distance, terrain
     around the hand) through band_for(); site keeps [30,62]%.
  3. cameras INTERSECTED geometry and shot THROUGH branches — the
     lens position gets its own cam_clear check (subject box + every
     scan box, each inflated; subject-interior rows skipped exactly
     like the rayset's box_interior law), and a close-up candidate
     with ANY failed check falls back to the SAFE WIDER camera
     (wide_fallback_needed / wide_fallback_cand / camera_for_shot)
     instead of filming the best partial through the obstruction.
  4. the optional playback INTERVAL parser (--cine-interval T0:T1)
     refuses loudly; it windows PLAYBACK, never the data.

CPU-only: no Isaac, no GPU, no render. The stage-scan/pxr half of the
laws is --gfx-check's; this file owns the arithmetic."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "isaac"))

import diag_law                                # noqa: E402
import replay_law                              # noqa: E402
import cine_law                                # noqa: E402
import visual_playback as vpmod                # noqa: E402

E8L = ROOT / "out/rl_experiment_e8l_w1/runs/rl_coord_b_w1"
EVAL1 = ROOT / "out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b"


# ---------------------------------------------------------------- 1. banner
def test_engine_note_reads_the_nested_grid_layout():
    """THE defect, on the dirs the author watched: both 8L preview
    frames burned 'engine: Rule-Based Baseline'. engine_note() must
    now cite the grid's OWN results.json row for layout
    <grid>/runs/<scenario>/<arm>."""
    if not E8L.is_dir():
        import pytest
        pytest.skip("8L run dirs not on disk")
    ppo = replay_law.Mission(str(E8L / "ppo_0")).engine_note()
    rule = replay_law.Mission(str(E8L / "rule_based")).engine_note()
    assert ppo.startswith("engine (grid row 'ppo:0')") and \
        "Trained RL" in ppo, ppo
    assert rule.startswith("engine (grid row 'rule_based')") and \
        "Rule-Based" in rule, rule
    assert ppo != rule
    # the burned HUD line is the SHORT cut of the SAME note:
    # the burned HUD line is the cut of the SAME note (engine_short
    # keeps heads >= 12 chars, so the PPO row keeps "— PPO"):
    assert cine_law.engine_short(ppo) == "Trained RL — PPO"
    assert cine_law.engine_short(rule) == "Rule-Based Baseline"
    # the fix feeds the OLD layout too (regression the walk must
    # not break): stage-b eval1 pair, layout <grid>/runs/<scenario>/
    # <arm> as well — same law, same two rows.
    if EVAL1.is_dir():
        q = replay_law.Mission(str(EVAL1 / "ppo_0")).engine_note()
        w = replay_law.Mission(str(EVAL1 / "rule_based")).engine_note()
        assert "grid row" in q and "Trained RL" in q, q
        assert "grid row" in w and "Rule-Based" in w, w


# ---------------------------------------------------------------- 2. band
def test_follow_band_is_its_own_medium_distance_band():
    assert diag_law.band_for("follow") == (
        diag_law.FOLLOW_MIN_FRAC, diag_law.FOLLOW_FRAC_HI,
        diag_law.FOLLOW_TARGET_FRAC)
    assert diag_law.band_for("site") == (
        diag_law.MIN_SUBJECT_MAXDIM_FRAC, diag_law.CLOSE_FRAC_HI,
        diag_law.CLOSE_TARGET_FRAC)
    # the 8N numbers, as DATA (the author's "fills nearly the entire
    # frame" happened UNDER the old 62% follow ceiling):
    assert diag_law.FOLLOW_FRAC_HI < diag_law.CLOSE_FRAC_HI
    for bad in ("wide", "", "overview"):
        try:
            diag_law.band_for(bad)
            raise AssertionError(f"band_for({bad!r}) did not raise")
        except ValueError:
            pass


def test_follow_placement_lands_inside_the_follow_band():
    """the REAL v2_cut follow shots, CPU-side, no blockers: the
    corrected both-axes solve must LAND the subject inside
    [26,42]% — the exact complaint was a uav at ~48%+ with every
    other check green."""
    real = ROOT / "out/x1_adaptive_live_v2_cut"
    if not real.is_dir():
        import pytest
        pytest.skip("v2_cut run not on disk")
    m = replay_law.Mission(str(real))
    kinds = {a: m.scen["fleet"][a].get("kind", "scripted")
             for a in m.scen["fleet"]}
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    seen = 0
    for seg in plan:
        if seg["mode"] != "follow":
            continue
        t = (seg["t0"] + seg["t1"]) / 2.0
        p = m.pose_at(seg["subject"], t)
        if p is None:
            continue
        bx = diag_law.nominal_box(
            p, diag_law.body_kind(kinds, {}, seg["subject"]))
        cen = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
        cand = diag_law.place_closeup(
            cen, bx, p[3] + 180.0,
            (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
             cine_law.apw_v(cine_law.FOLLOW_APW_H, (1280, 720))),
            (1280, 720), mode="follow", blockers=[])
        lo, hi, _t = diag_law.band_for("follow")
        assert cand["failed"] == [], cand["failed"]
        assert lo <= cand["px"]["maxdim_frac"] <= hi, (
            f"{seg['subject']} at t={t}: "
            f"{100 * cand['px']['maxdim_frac']:.1f}% outside "
            f"[{100 * lo:g},{100 * hi:g}]")
        seen += 1
    assert seen >= 3, "the v2_cut plan must exercise the follow law"


# ------------------------------------------------------------- 3. clearance
def test_cam_clear_ok_both_directions_and_the_interior_law():
    subj = ((0.0, 0.0, 0.0), (2.0, 2.0, 2.0))
    wall = [{"path": "/Wall", "lo": (4.0, -5.0, -1.0),
             "hi": (6.0, 5.0, 5.0)}]
    # a lens INSIDE the wall (inflated by 2 m) fails:
    assert not diag_law.cam_clear_ok((5.0, 0.0, 2.0), subj, wall)
    # the same lens 5 m clear passes:
    assert diag_law.cam_clear_ok((12.0, 0.0, 2.0), subj, wall)
    # never inside the SUBJECT's own inflated box:
    assert not diag_law.cam_clear_ok((1.0, 1.0, 1.0), subj, [])
    # a subject-INTERIOR row is subject content, never a blocker —
    # box_interior's law, mirrored (the debris pile inside its own
    # shot's box):
    pile = [{"path": "/Occluders/pile", "lo": (0.5, 0.5, 0.5),
             "hi": (1.5, 1.5, 1.5)}]
    assert diag_law.cam_clear_ok((1.0, 1.0, 1.0), subj, pile) is False
    # ^ still False: THAT point is inside the SUBJECT box itself.
    # A lens just outside the subject box but inside the pile row's
    # inflated box, with the pile row's CENTER inside the subject,
    # is CLEAR (the interior skip):
    pile2 = [{"path": "/Occluders/pile", "lo": (1.6, 0.9, 0.9),
              "hi": (2.4, 1.1, 1.1)}]      # center (2.0,1.0,1.0)
    # center sits inside the subject box (eps .25) -> row skipped,
    # and the lens is OUTSIDE the subject's own inflated box:
    assert diag_law.cam_clear_ok((2.0, 1.0, 5.0), subj, pile2)
    # and a NON-interior row at the same spot is NOT skipped:
    pile3 = [{"path": "/Tree", "lo": (1.6, 0.9, 2.4),
              "hi": (2.4, 1.1, 3.6)}]      # center z 3.0, outside
    assert not diag_law.cam_clear_ok((2.0, 1.0, 5.0), subj, pile3)


def test_wide_fallback_law_pure():
    ok = {"failed": []}
    bad = {"failed": ["cam_clear", "visibility"]}
    assert diag_law.wide_fallback_needed(ok, "follow") is None
    assert diag_law.wide_fallback_needed(None, "follow") is None
    assert diag_law.wide_fallback_needed(bad, "follow") == \
        ["cam_clear", "visibility"]
    assert diag_law.wide_fallback_needed(bad, "wide") is None
    assert diag_law.wide_fallback_needed(bad, "site") == \
        ["cam_clear", "visibility"]


def test_camera_for_shot_falls_back_to_the_safe_wide_pose():
    """the author's blocked-rover class, EXECUTED: seal every close-up
    candidate position inside one big blocker row whose CENTER is far
    outside the subject (so box_interior's skip cannot save it) — the
    close-up ladder must fail cam_clear AND visibility at every one
    of the 56 candidates, and camera_for_shot must return the
    place_wide pose, stamped. The same call WITHOUT the wall returns
    the close-up pose (no unbidden fallback)."""
    real = ROOT / "out/x1_adaptive_live_v2_cut"
    if not real.is_dir():
        import pytest
        pytest.skip("v2_cut run not on disk")
    m = replay_law.Mission(str(real))
    kinds = {a: m.scen["fleet"][a].get("kind", "scripted")
             for a in m.scen["fleet"]}
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    shot = next(s for s in diag_law.shot_plan(plan, kinds, m.t0)
                if s["mode"] == "follow" and "refused" not in s)
    p = m.pose_at(shot["subject"], shot["t"])
    bx = diag_law.nominal_box(
        p, diag_law.body_kind(kinds, {}, shot["subject"]))
    cen = tuple((bx[0][k] + bx[1][k]) / 2.0 for k in range(3))
    # the wall: every ladder candidate sits within ~25 m horizontally
    # of the subject center and within ~0..30 m above it; the row's
    # CENTER is 12.5 m ABOVE the subject center -> it CANNOT be
    # subject-interior (box_interior's eps is 0.25), so neither the
    # lens check nor the rays can excuse it:
    wall = [{"path": "/Fake/CanopySlab",
             "lo": (cen[0] - 40.0, cen[1] - 40.0, cen[2] - 5.0),
             "hi": (cen[0] + 40.0, cen[1] + 40.0, cen[2] + 30.0)}]
    tup, cand, fb = diag_law.camera_for_shot(
        shot, m, kinds, (1280, 720), roles={}, blockers=wall,
        return_placement=True)
    assert fb is not None and "cam_clear" in fb and "visibility" in fb
    assert abs(tup[2] - cine_law.WIDE_FOCAL) < 1e-9, (
        "fallback must return the WIDE optics tuple")
    # and it must EQUAL the independent place_wide of wide_box:
    wbox = diag_law.wide_box(m, kinds, {}, shot["t"])
    wc = diag_law.place_wide(
        wbox, (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
               cine_law.apw_v(cine_law.WIDE_APW_H, (1280, 720))),
        (1280, 720), az_deg=diag_law.SUN_AZ_DEG, ground=None)
    assert all(abs(a - b) < 1e-9 for a, b in zip(tup[0], wc["pos"]))
    assert cand["failed"], "the recorded close-up cand must carry its " \
                           "failures — the WHY rides the record"
    # the clean set: NO fallback, close-up optics:
    tup2, _c2, fb2 = diag_law.camera_for_shot(
        shot, m, kinds, (1280, 720), roles={}, blockers=[],
        return_placement=True)
    assert fb2 is None
    assert abs(tup2[2] - cine_law.FOLLOW_FOCAL) < 1e-9


# --------------------------------------------------------------- 4. interval
def test_cine_interval_parser_refusals_and_accepts():
    assert vpmod.parse_cine_interval(None) is None
    assert vpmod.parse_cine_interval("0:150") == (0.0, 150.0)
    assert vpmod.parse_cine_interval("62.5:220") == (62.5, 220.0)
    for bad in ("abc", "0-150", "150", "1:2:3", "-5:10",
                "100:100", "200:100", "0:"):
        try:
            vpmod.parse_cine_interval(bad)
            raise AssertionError(f"parse_cine_interval({bad!r}) "
                                 "accepted a refused form")
        except ValueError:
            pass


def test_no_interval_means_the_full_mission():
    """requirement 8: NOTHING auto-cuts at 60 s. None (the absent
    knob) is the ONLY way to get "no interval", and '' — the shape a
    mistyped knob produces — REFUSES rather than silently meaning
    either everything or nothing. (The session half — ONE horizon,
    start/advance/seek/end all reading it, meta + HUD denominator
    keeping the full span — is pinned in the window's own
    --self-check interval pins.)"""
    assert vpmod.parse_cine_interval(None) is None
    try:
        vpmod.parse_cine_interval("")
        raise AssertionError("empty string accepted")
    except ValueError:
        pass
