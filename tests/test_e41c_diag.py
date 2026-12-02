"""tests/test_e41c_diag.py — entry 41c (the pre-final-video diagnostic
gate): five labeled stills, mechanical verification only, human visual
inspection PENDING, NO final video. CPU-only, strata up, no GPU, no
Isaac — the venv-side half of the camera/binding laws is
`isaac/visual_playback.py --gfx-check` (21 items on the installed pxr),
and the stills themselves wait for the author's guarded
tools/e41c_diag_window.sh window.

the laws these tests hold, from the author's 2026-12-01 brief:
  * "Do not claim visual verification based on rendering, checksums,
    or metadata." -> every 41c artifact marks HUMAN VISUAL INSPECTION:
    PENDING (print, meta.json, report.md, sheet banner), and luma is
    REPORTED with no verdict anywhere.
  * "Verify ... programmatically / calculate projected object sizes"
    -> the five shots and their cameras come from the run's OWN
    key_events through the three-law chain (replay_law -> cine_law ->
    diag_law); the px law (>= 8% of the long edge) is arithmetic.
  * "camera rover ... push/pull rover" -> labels ride the plan's
    ground-cut ORDER (this x1 fleet holds no such CLASS — the fleet
    roles print in-session and the why-rows name the ledger rows).
  * "Stop before generating another final video." -> the window
    script contains NO encode call; the guard refusal EXECUTES in
    these tests without touching anything.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))

import diag_law                                    # noqa: E402
import presentation                                # noqa: E402
import replay_law                                  # noqa: E402

REAL = ROOT / "out" / "x1_adaptive_live_v2_cut"


def _load(name):
    p = ROOT / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, str(p))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _run(*argv):
    return subprocess.run(list(argv), capture_output=True, text=True)


# ------------------------------------------------- executed tool gates
def test_diag_law_self_check_executes():
    r = _run(sys.executable, "-I", str(ROOT / "isaac" / "diag_law.py"),
             "--self-check")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "DIAG_LAW_SELFCHECK_OK" in r.stdout


def test_recheck_self_check_executes_with_perturbation_teeth():
    r = _run(sys.executable, "-I", str(ROOT / "tools"
                                       / "e41_diag_report.py"),
             "--self-check")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "DIAG_RECHECK_SELFCHECK_OK" in r.stdout


def test_contact_sheet_self_check_executes_with_byte_pair_teeth():
    r = _run(sys.executable, "-I", str(ROOT / "tools"
                                       / "e41_diag_contact_sheet.py"),
             "--self-check")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "CONTACT_SHEET_SELFCHECK_OK" in r.stdout


# ------------------------------------------------------ real ledgers
def test_the_five_requested_views_are_ledger_backed_on_v2_cut():
    """the shot law on the REAL run: five shots, no refusals, subjects
    [None, uav, rover_b, rover_a, crash_w] — the ORDER is the plan's
    (rover_b's partition recut precedes rover_a's dead-radio tasking;
    my early draft assumed the opposite and the rows overruled it)."""
    m = replay_law.Mission(REAL)
    kinds = {n: m.scen["fleet"][n].get("kind", "scripted")
             for n in m.scen["fleet"]}
    import cine_law
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    p5 = diag_law.shot_plan(plan, kinds, m.t0)
    assert [s["shot_id"] for s in p5] == list(diag_law.SHOT_ORDER)
    assert all("refused" not in s for s in p5)
    assert [s["subject"] for s in p5] == [None, "uav", "rover_b",
                                          "rover_a", "crash_w"]
    for s in p5:
        assert s["why"], f"{s['shot_id']}: every shot names its row"


def test_minimum_subject_law_is_arithmetic_not_taste():
    m = replay_law.Mission(REAL)
    kinds = {n: m.scen["fleet"][n].get("kind", "scripted")
             for n in m.scen["fleet"]}
    import cine_law
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    for s in diag_law.shot_plan(plan, kinds, m.t0):
        cam = diag_law.camera_for_shot(s, m, kinds, (1280, 720))
        # approximate subject box AT the pose (stage boxes measure
        # real prims in-session; the law chain is identical):
        p = m.pose_at(s["subject"], s["t"]) if s["mode"] == "follow" \
            else None
        if p is None:
            continue
        box = diag_law.aabb_corners((p[0] - 1.5, p[1] - 1.5, p[2]),
                                    (p[0] + 1.5, p[1] + 1.5,
                                     p[2] + 3.0))
        px = diag_law.project_bbox_px(box, cam[0], cam[1],
                                      (cam[2], cam[3], cam[4]),
                                      (1280, 720))
        assert diag_law.framing_ok(px, (1280, 720)), (
            f"{s['shot_id']}: subject spans only "
            f"{100 * px['maxdim_frac']:.1f}% of the long edge — the "
            "tiny-dot the author rejected must FAIL at plan time, "
            "not after a GPU minute")


def test_frustum_law_front_of_cam_not_in_frame():
    """entry 41c redefinition, pinned in pytest too: the union AABB
    of a multi-object wide shot overruns the frame with EMPTY-SPACE
    corners; that is not a mechanical failure. Behind-cam still
    hard-fails."""
    wide = diag_law.project_bbox_px(
        diag_law.aabb_corners((-400.0, 50.0, -50.0),
                              (400.0, 450.0, 50.0)),
        (0.0, 0.0, 5.0), (0.0, 300.0, 5.0),
        (8.0, 20.955, 20.955 * 720 / 1280), (1280, 720))
    assert wide["frustum_ok"] is True and wide["corners_behind"] == 0
    assert wide["maxdim_frac"] > 1.0 and wide["onframe_frac"] < 1.0
    behind = diag_law.project_bbox_px(
        diag_law.aabb_corners((-1.0, -1.0, 8.0), (1.0, 1.0, 9.0)),
        (0.0, 0.0, 0.0), (0.0, 0.0, -1.0),
        (8.0, 20.955, 20.955 * 720 / 1280), (1280, 720))
    assert behind["frustum_ok"] is False
    assert behind["corners_behind"] == 8 and behind["bbox"] is None


# ------------------------------------------------ window guard, EXECUTED
def test_diag_window_guard_refuses_and_touches_nothing():
    """same executed-teeth law as the 41b window: the refusal is
    RUN, not read. The guard fires before any kill; the refusal log
    the script wrote is READ as evidence, then removed — a test that
    litters out/ with a new window dir every pytest run teaches
    people to ignore out/, and out/ is where the real evidence
    lives."""
    import glob
    import shutil
    before = set(glob.glob(str(ROOT / "out"
                               / "e41c_diag_window_*")))
    r = _run(str(ROOT / "tools" / "e41c_diag_window.sh"))
    assert r.returncode == 1
    assert "REFUSED: E41C_AUTHOR_WINDOW=yes is not set" in r.stdout
    new = [d for d in glob.glob(str(ROOT / "out"
                                    / "e41c_diag_window_*"))
           if d not in before]
    try:
        assert len(new) == 1, "the window refused but wrote no " \
                              "single-writer log — the refusal " \
                              "itself must be evidence"
        assert "REFUSED" in (Path(new[0]) / "window.log").read_text()
    finally:
        for d in new:
            shutil.rmtree(d, ignore_errors=True)


def test_diag_window_has_no_final_video_path_and_keeps_strata_law():
    src = (ROOT / "tools" / "e41c_diag_window.sh").read_text()
    # the INVOKABLE spelling must be absent; the script may say out
    # loud, in prose, that no such call exists (that sentence is the
    # point — pinning prose-absence would forbid the honesty line):
    assert "encode_video.py" not in src
    assert "E41C_AUTHOR_WINDOW" in src
    assert "trap 'say \"WINDOW ABORTED" in src
    assert "STRATA_VERIFIED_UP" in src
    assert "--diag" in src
    # brief item 8, structural: the ONLY visual invocation is --diag:
    assert "visual.sh out/x1_adaptive_live_v2_cut --diag" in src


# ------------------------------------------------- cross-tool pins
def test_font_law_matches_the_video_cards():
    """same PRIMARY font as the burned cards (one house type across
    the documents the author uploads); the fallback lists may differ
    deliberately — presentation's second entry is a legacy path that
    does not exist on this box, while the sheet's second entry
    (regular DejaVuSans) does — but BOTH lists may only contain
    dejavu faces, so no second font FAMILY can creep in."""
    cs = _load("e41_diag_contact_sheet")
    assert cs.FONTS[0] == presentation._CARD_FONTS[0]
    assert all("dejavu" in p.lower() for p in cs.FONTS)
    assert all("dejavu" in p.lower() for p in presentation._CARD_FONTS)


def test_sheet_and_recheck_chain_on_one_fixture_dir(tmp_path):
    """integration: the recheck's fixture (REAL v2_cut ledgers) feeds
    the sheet — 5 labeled tiles whose sidecar hashes equal the
    report's png hashes, PENDING banner included, and report.md's
    PENDING line survives into the deliverable chain."""
    rc = _load("e41_diag_report")
    cs = _load("e41_diag_contact_sheet")
    d = rc._fixture_diag(tmp_path)
    assert rc.recheck_diag_dir(d) is not None
    # the recheck NEVER decodes pixels, so its fixture pngs are plain
    # bytes; the SHEET decodes (it composes the actual image), so the
    # chain test swaps in REAL 1280x720 PNGs and re-hashes the report
    # exactly as a real capture would have — the cross-hash pin below
    # then compares real bytes through both tools.
    import hashlib
    from PIL import Image
    rep = json.loads((d / "report.json").read_text())
    for s in rep["shots"]:
        if "refused" in s or not s.get("rendered"):
            continue
        pth = d / s["png"]
        Image.new("RGB", (1280, 720), (60, 90, 120)).save(pth)
        s["png_sha256"] = hashlib.sha256(pth.read_bytes()).hexdigest()
        s["png_bytes"] = pth.stat().st_size
    (d / "report.json").write_text(json.dumps(rep))
    (d / "meta.json").write_text(json.dumps(rep["meta"], indent=2))
    assert rc.recheck_diag_dir(d) is not None, "re-hash left the " \
        "report bound to the swapped bytes"
    out = tmp_path / "contact_sheet.png"
    side = cs.build_sheet(d, out)
    assert out.is_file() and side["labels"] is True
    ok_png = [s for s in rep["shots"]
              if "refused" not in s and s.get("rendered")]
    assert [t["sha256"] for t in side["tiles"] if t.get("png")] == \
        [s["png_sha256"] for s in ok_png]
    assert "PENDING" in side["banner"]
    assert "HUMAN VISUAL INSPECTION: PENDING" in \
        (d / "report.md").read_text()


def test_never_bound_lint_covers_every_41c_production_path():
    """the class entry 41c caught TWICE in one session (tags in
    --diag's row-writing block; math in the recheck fixture) stays
    caught for every 41c function that runs after the GPU is paid
    for."""
    vp_src = (ROOT / "isaac" / "visual_playback.py").read_text()
    bad = diag_law.lint_never_bound(vp_src, ["_diag"])
    assert not {k: v for k, v in bad.items() if v}, bad
    for tool, funcs in (("e41_diag_report",
                         ["recheck_diag_dir", "_fixture_diag"]),
                        ("e41_diag_contact_sheet",
                         ["build_sheet", "caption_lines"])):
        bad = diag_law.lint_never_bound(
            (ROOT / "tools" / f"{tool}.py").read_text(), funcs)
        assert not {k: v for k, v in bad.items() if v}, (tool, bad)
