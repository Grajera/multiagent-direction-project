"""tests/test_e8w_follow.py — ASSET 8W (author brief 2026-12-06): the
opt-in CONTINUOUS HOVER-FOLLOW camera for isaac/visual_playback.py
(--follow-agent). The author's verdict on the 8V video — "jittery,
confusing cuts, robots too small" — is answered by laws, and every
law below is EXECUTED here, on the CPU, with no Isaac, no GPU, no
render:

  * isaac/follow_law.hover_track: the candidate walk (continuity-
    first ladders seeded by the previous tick's own winning
    (md, elev) state — the first draft seeded the HORIZONTAL standoff
    and drifted to a different passing state each tick: 5 m camera
    steps measured, caught by this module's own tooth, fixed), the
    CAMERA-side EMA smoothing (with teeth: camera steps smaller than
    the subject's own steps), the refusal shape (enclosure -> zero
    rows, every tick named, NO wide fallback anywhere in the law),
    pose_at queried at EXACTLY the grid times, determinism.
  * cine_law.hover_hud: minimal burned text (honesty row + agent +
    sim t, empty band).
  * THE REAL STAGE: replay of hover_track over the PRODUCTION
    stage-scan cache (out/e8r/scan_rule_based.json, 7799 visible rows
    — the 2026-12-05 window's own print) + the manifest loader
    mirror terrain, over the brief's nominal interval [39.3,45.8]:
    MEASURED, the last two ticks (45.55, 45.80) have NO full-pass
    candidate at ALL (a 36-azimuth x 10-distance x 9-elevation sweep
    finds zero — rover_a drives into the transition-tree stand);
    the certified clean continuous path is [39.3,45.3] (25 ticks,
    all six checks). That tree refusal is a FINDING, pinned here so
    it can never quietly become a pass.
  * the window's refusal laws EXECUTED through main(): follow+cine
    combination, knobs-without-mode, unparseable interval, subject
    not in the fleet, interval outside the recorded span — every one
    returns BEFORE the GPU exists.

Law 13: EXECUTE our calls — counts computed, never quoted from prose.
"""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))

import cine_law                                  # noqa: E402
import diag_law                                  # noqa: E402
import follow_law                                # noqa: E402
import visual_playback as vpmod                  # noqa: E402

VP_SRC = (ROOT / "isaac" / "visual_playback.py").read_text()
RUN = ROOT / "out" / "rl_experiment_e8l_w1" / "runs" / "rl_coord_b_w1"
SCAN_CACHE = ROOT / "out" / "e8r" / "scan_rule_based.json"

OPT = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
       cine_law.apw_v(cine_law.FOLLOW_APW_H, (1280, 720)))
RES = (1280, 720)


# ---------------------------------------------------- pure-law fixtures
def _walk(ag, t):
    return (0.6 * t, 0.0, 0.0, 0.0, "drive", None)


def _jit(ag, t):
    i = int(round(t * 4))
    jx = 0.25 if i % 2 else -0.25
    return (0.6 * t + jx, 0.0, 0.0, 0.0, "drive", None)


GRID = [i * 0.25 for i in range(9)]
FLAT = lambda x, y: 0.0                          # noqa: E731


def test_clean_walk_full_pass_in_band():
    rows, fails = follow_law.hover_track("a", _walk, "ground_push",
                                         GRID, OPT, RES, ground=FLAT,
                                         blockers=[])
    assert not fails and len(rows) == len(GRID)
    assert all(r["failed"] == [] for r in rows)
    lo, hi, _ = diag_law.band_for("follow")
    assert all(lo - 1e-9 <= r["px"]["maxdim_frac"] <= hi + 1e-9
               for r in rows)
    assert all(r["pos"][0] < r["sm_center"][0] and r["az_off_deg"] == 0
               for r in rows)          # behind the motion, no wandering
    assert all(r["visibility"]["ok"] for r in rows)


def test_continuity_state_is_carried_not_re_anchored():
    """The fix for the measured 5 m drift: the walk LEADS with the
    previous tick's own winning (md, elev) — so on clear ground that
    state NEVER moves, and the camera's whole motion is the EMA
    center tracking."""
    rows, fails = follow_law.hover_track("a", _walk, "ground_push",
                                         GRID, OPT, RES, ground=FLAT,
                                         blockers=[])
    assert not fails
    assert all(r["md"] == rows[0]["md"] and
               r["elev_off"] == rows[0]["elev_off"] for r in rows)
    steps = [math.dist(rows[i]["pos"], rows[i - 1]["pos"])
             for i in range(1, len(rows))]
    assert max(steps) < 0.4, steps       # pure EMA tracking, no hops


def test_smoothing_has_teeth():
    """rows jitter +-0.25 m (subject step 0.65 m); the CAMERA's steps
    must stay SMALLER — 'jittery' is answered by the EMA, measured."""
    rows, fails = follow_law.hover_track("a", _jit, "ground_push",
                                         GRID, OPT, RES, ground=FLAT,
                                         blockers=[])
    assert not fails
    jx = [_jit(None, g)[0] for g in GRID]
    subj = max(abs(jx[i] - jx[i - 1]) for i in range(1, len(jx)))
    cam = max(math.dist(rows[i]["pos"], rows[i - 1]["pos"])
              for i in range(1, len(rows)))
    assert cam < subj - 1e-6


def test_tree_wall_forces_a_swing_not_a_fallback():
    wall = [{"path": "/Tree/wall_01",
             "lo": [-13.0, -4.0, 0.0], "hi": [-9.0, 4.0, 25.0]}]
    rows, fails = follow_law.hover_track("a", _walk, "ground_push",
                                         GRID, OPT, RES, ground=FLAT,
                                         blockers=wall)
    assert not fails and len(rows) == len(GRID)
    assert max(abs(r["az_off_deg"]) for r in rows) >= 34.0
    assert all(r["visibility"]["ok"] and not r["visibility"]["hits"]
               for r in rows)


def test_enclosure_refuses_every_tick_by_name():
    box = [{"path": "/Tree/canopy", "lo": [-30.0, -30.0, 1.0],
            "hi": [40.0, 30.0, 30.0]}]
    rows, fails = follow_law.hover_track("a", _walk, "ground_push",
                                         GRID, OPT, RES, ground=FLAT,
                                         blockers=box)
    assert not rows and len(fails) == len(GRID)
    assert all({"cam_clear", "visibility"} & set(x["failed"])
               for x in fails)


def test_pose_at_sees_exactly_the_grid():
    seen = []
    follow_law.hover_track(
        "a", lambda ag, tt: (seen.append(tt), _walk(ag, tt))[1],
        "ground_push", GRID, OPT, RES, ground=FLAT, blockers=[])
    assert seen == GRID


def test_dead_interval_fails_loud_not_frozen():
    rows, fails = follow_law.hover_track("a", lambda ag, tt: None,
                                         "ground_push", GRID, OPT,
                                         RES, ground=FLAT,
                                         blockers=[])
    assert not rows
    assert all(x["failed"] == ["no_recorded_pose"] for x in fails)


def test_two_runs_identical_rows():
    wall = [{"path": "/Tree/wall_01",
             "lo": [-13.0, -4.0, 0.0], "hi": [-9.0, 4.0, 25.0]}]
    a, _ = follow_law.hover_track("a", _walk, "ground_push", GRID,
                                  OPT, RES, ground=FLAT,
                                  blockers=wall)
    b, _ = follow_law.hover_track("a", _walk, "ground_push", GRID,
                                  OPT, RES, ground=FLAT,
                                  blockers=wall)
    assert json.dumps(a, sort_keys=True) == json.dumps(b,
                                                       sort_keys=True)


def test_hover_hud_is_the_minimum():
    h = cine_law.hover_hud(41.0, 300.0, "rover_a",
                           "rule-based baseline (python rules)")
    assert len(h["top"]) == 3 and h["band"] == []
    assert "PLAYBACK" in h["top"][0]
    assert "rover_a" in h["top"][1]
    assert h["top"][2].startswith("t = 41.0")
    assert all(len(x) <= cine_law.HUD_MAX_COLS for x in h["top"][1:])


def test_one_shared_standoff_solver():
    assert callable(getattr(diag_law, "solve_d0", None))
    dg = (ROOT / "isaac" / "diag_law.py").read_text()
    fl = (ROOT / "isaac" / "follow_law.py").read_text()
    assert "= solve_d0(center, box, base_az_deg" in dg   # place_closeup
    assert "diag_law.solve_d0(center, bx, base_az" in fl  # hover_track


# ---------------------------------------------------- window wiring pins
def test_follow_mode_wiring_pinned():
    assert "import follow_law" in VP_SRC
    assert 'add_argument("--follow-agent"' in VP_SRC
    assert 'add_argument("--follow-interval"' in VP_SRC
    assert 'add_argument("--follow-dt"' in VP_SRC
    assert "follow_law.hover_track(" in VP_SRC
    assert 'cams["follow"] = "/PlaybackCams/follow"' in VP_SRC
    assert VP_SRC.count("FOLLOW PATH REFUSED") == 2   # both refusal paths
    assert 'open(rec_dir / "follow_track.jsonl", "w")' in VP_SRC
    assert "follow_by_t.get(round(t, 9))" in VP_SRC   # per-frame LOOKUP
    assert "grid_dt = args.follow_dt if follow else args.cine_dt" in VP_SRC
    assert "hud = (cine_law.hover_hud(" in VP_SRC
    # the follow view's render product renders at the SAME cine_res
    # the placements were checked at (the eye-rig branch would
    # IndexError on a colon-less view name):
    assert 'view_key in ("cine", "follow")' in VP_SRC
    # the follow session's meta law + the mode's own sidecar block:
    assert '"follow": ({' in VP_SRC


def test_follow_refusals_execute_before_any_gpu(monkeypatch, capsys):
    """main() is CALLED (law 13) on the refusal paths only — every one
    returns before an out_dir is even opened or a SimulationApp could
    exist."""
    def run(*argv):
        monkeypatch.setattr(sys, "argv",
                            ["visual_playback.py", *argv])
        return vpmod.main()

    assert run("out", "--cine", "--follow-agent", "rover_a",
               "--follow-interval", "1:2") == 2
    assert "cannot combine" in capsys.readouterr().out
    assert run("out", "--follow-dt", "0.5") == 2
    assert "require --follow-agent" in capsys.readouterr().out
    assert run("out", "--follow-agent", "rover_a") == 2
    assert "requires --follow-interval" in capsys.readouterr().out
    assert run("out", "--follow-agent", "rover_a",
               "--follow-interval", "45-39") == 2
    assert "REFUSED" in capsys.readouterr().out


def test_follow_subject_and_span_refused_on_the_real_ledgers(monkeypatch,
                                                             capsys):
    """ON THE REAL rule_based run dir (the subject law and the span
    law are MEASURED, not argued): a non-fleet agent and an interval
    outside the recorded mission both return BEFORE the GPU — and the
    certified clean interval does NOT hit those refusals (it reaches
    the GPU gate, which a CPU test never invokes; so assert only that
    THESE two return 1)."""
    def run(*argv):
        monkeypatch.setattr(sys, "argv",
                            ["visual_playback.py", *argv])
        return vpmod.main()

    assert run(str(RUN / "rule_based"), "--follow-agent", "nobody",
               "--follow-interval", "39.3:45.3") == 1
    out = capsys.readouterr().out
    assert "not in the ledger fleet" in out
    assert run(str(RUN / "rule_based"), "--follow-agent", "rover_a",
               "--follow-interval", "1000:1010") == 1
    out = capsys.readouterr().out
    assert "outside the mission span" in out


# ------------------------------------------------- the REAL stage facts
_HAS_EVIDENCE = SCAN_CACHE.exists() and (RUN / "rule_based").exists()


@pytest.mark.skipif(not _HAS_EVIDENCE,
                    reason="out/e8r scan cache or the pinned w1 run "
                           "absent — the production visibility replay "
                           "needs them (build via tools/e8r_certify.py "
                           "on the isaac venv, pxr only)")
def test_the_real_trees_refuse_the_briefs_interval_tail():
    """THE finding this entry exists to report, pinned as arithmetic:
    over the brief's nominal [39.3,45.8] at 0.25 s, ticks 45.55 and
    45.80 have NO full-pass hover candidate on the PRODUCTION stage
    scan (visibility only — rover_a drives into the transition-tree
    stand), while every tick of [39.3,45.3] passes. A future law
    tweak that quietly 'passes' the tail must trip this pin or
    consciously rewrite it with new measured evidence."""
    import manifest as manmod
    import replay_law
    m = replay_law.Mission(RUN / "rule_based")
    scen = m.scen
    kinds = {n: scen["fleet"][n].get("kind", "scripted")
             for n in scen["fleet"]}
    tools = {a: diag_law.ground_tag(f)
             for a, f in scen["fleet"].items()}
    wld, _ = manmod._world_and_stage(scen)
    scan = json.loads(SCAN_CACHE.read_text())
    assert len(scan) == 7799          # the 2026-12-05 window receipt
    kind = diag_law.body_kind(kinds, tools, "rover_a")

    g1 = cine_law.cine_grid_times(39.3, 45.3, 0.25)
    rows1, fails1 = follow_law.hover_track(
        "rover_a", m.pose_at, kind, g1, OPT, RES,
        ground=wld.ground_at, blockers=scan)
    assert not fails1 and len(rows1) == 25
    assert all(r["failed"] == [] for r in rows1)
    st = follow_law.track_stats(rows1)
    lo, hi, _ = diag_law.band_for("follow")
    assert lo <= st["frac_min"] and st["frac_max"] <= hi

    g2 = cine_law.cine_grid_times(39.3, 45.8, 0.25)
    rows2, fails2 = follow_law.hover_track(
        "rover_a", m.pose_at, kind, g2, OPT, RES,
        ground=wld.ground_at, blockers=scan)
    assert [round(x["t"], 2) for x in fails2] == [45.55, 45.80]
    assert all(x["failed"] == ["visibility"] for x in fails2)
    assert all(any("TransitionTrees" in h for h in
                   x["visibility"]["hits"]) for x in fails2)

    # the robot really moves in the certified window (positions rows):
    rs = [r for r in m.pos["rover_a"] if 39.3 <= r["t"] <= 45.3]
    net = math.dist((rs[0]["x"], rs[0]["y"]),
                    (rs[-1]["x"], rs[-1]["y"]))
    assert net >= 15.0                 # measured ~16 m of driving
