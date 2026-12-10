"""tests/test_e41c_diag.py — entry 41c (the pre-final-video diagnostic
gate): five labeled stills, mechanical verification only, human visual
inspection PENDING, NO final video. CPU-only, strata up, no GPU, no
Isaac — the venv-side half of the camera/binding laws is
`isaac/visual_playback.py --gfx-check` (28 items on the installed pxr;
item 11 EXECUTES the production body builder — see the post-mortem
tests below), and the stills themselves wait for the author's guarded
tools/e41c_diag_window.sh window.

the post-mortem law (the author's 2026-12-01 failed window): the five
stills never existed because a --cine rotor prim NAME interpolated
floats ("rotor_-1.6_-1.6"), an ILL-FORMED SdfPath that pxr collapses
to the EMPTY path — Define died with 'Path must be an absolute path:
<>' after all eight CPU preflights passed. The tests below pin the
name law, the production-path execution and the launcher's exit-code
law (the author's item 7: no shell pipeline or cleanup command may
convert a dead Isaac process into success).

the ROUND-TWO law (the author's 2026-12-01 23:17 retry): eight green
preflights, Strata down, Isaac up, still #1 RENDERED — then the per-
shot summary died KeyError on a dict field name the tally loop
CONCATENATED at the call site ("assoc" + "_ok"), a key the schema
never builds (the field is association_ok), and the process STILL
exited 0 because the installed SimulationApp's fast-shutdown teardown
terminates the process inside close() with status 0 unless handed
exit_code=rc. The laws: check-field names as ONE diag_law constant
whose verdict/tally arithmetic is EXECUTED here CPU-side; an absent
or invalid check NAMED and failed, never defaulted; the rc carried
through close + sys.exit; and the window completing ONLY on five
stills + every artifact.

the laws these tests hold, from the author's 2026-12-01 brief:
  * "Do not claim visual verification based on rendering, checksums,
    or metadata." -> every 41c artifact marks HUMAN VISUAL INSPECTION:
    PENDING (print, meta.json, report.md, sheet banner), and luma is
    REPORTED with no verdict anywhere.
  * "Verify ... programmatically / calculate projected object sizes"
    -> the five shots and their cameras come from the run's OWN
    key_events through the three-law chain (replay_law -> cine_law ->
    diag_law); the px size law is arithmetic — it started as ">= 8%
    of the long edge", the author's pixels convicted THAT as too
    small AND on the wrong axis, and it is now the PER-AXIS band
    [30%, 62%] (max of w/res_w, h/res_h) with wide bisected to 92%.
  * "camera rover ... push/pull rover" -> labels ride the plan's
    ground-cut ORDER (this x1 fleet holds no such CLASS — the fleet
    roles print in-session and the why-rows name the ledger rows).
  * "Stop before generating another final video." -> the window
    script contains NO encode call; the guard refusal EXECUTES in
    these tests without touching anything.
"""
import ast
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT))   # `from src.world import World` — the
                                # SAME sampler the placement laws and
                                # the recheck ride (one spelling; and
                                # under `python3 -I -m pytest` the CWD
                                # is NOT on the path, so a test that
                                # needs the sim's OWN terrain must
                                # name it)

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
    """ROUND THREE moved this pin WITH the law, ROUND FOUR keeps it
    riding (per-axis framing, the 0.35 target, the sun-side walk and
    the CLOSE_ELEV_DEG pair all run through camera_for_shot HERE).
    The old draft framed a hand-approximated 3 m cube while
    camera_for_shot framed the NOMINAL box the paint law builds —
    when the band floor rose to 30% the mismatch made the honest
    ladder read 25.6% and the TEST, not the law, was wrong (the
    fixture-that-is-not-production lesson wearing pytest clothes).
    Now: place with the sim's OWN terrain, frame the SAME nominal box
    the builder bounds, and score the FULL per-axis band [30%, 62%] —
    the author's one review rejected BOTH edges (13-15% dots AND the
    63.5% too-close pile), so the pin carries both edges too."""
    m = replay_law.Mission(REAL)
    kinds = {n: m.scen["fleet"][n].get("kind", "scripted")
             for n in m.scen["fleet"]}
    tools = {a: diag_law.ground_tag(f)
             for a, f in m.scen["fleet"].items()}
    from src.world import World
    ground = World(m.man["world"]["terrain_npy"],
                   m.man["world"]["geom_npz"]).ground_at
    import cine_law
    plan = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                 m.t0, m.t_end)
    import cine_law as _cl
    for s in diag_law.shot_plan(plan, kinds, m.t0):
        if s["mode"] not in ("follow", "site"):
            continue
        p = m.pose_at(s["subject"], s["t"]) if s["mode"] == "follow" \
            else None
        if p is None:
            continue
        cam = diag_law.camera_for_shot(s, m, kinds, (1280, 720),
                                       roles=tools, ground=ground,
                                       blockers=[])
        # ENTRY 8N: no fallback on THIS set (blockers=[] is the
        # CPU set; the teeth below prove the close-up law ANSWERS,
        # so the returned optics must be the mode's own, not the
        # wide fallback's):
        _foc = (_cl.FOLLOW_FOCAL if s["mode"] == "follow"
                else _cl.SITE_FOCAL)
        assert abs(cam[2] - _foc) < 1e-9, (
            f"{s['shot_id']}: camera_for_shot returned WIDE optics on "
            "a clean-blocker CPU set — the close-up ladder failed "
            "where it must place, or the fallback fired unbidden")
        bx = diag_law.nominal_box(
            p, diag_law.body_kind(kinds, tools, s["subject"]))
        px = diag_law.project_bbox_px(diag_law.aabb_corners(*bx),
                                      cam[0], cam[1],
                                      (cam[2], cam[3], cam[4]),
                                      (1280, 720))
        _lo, _hi, _tgt = diag_law.band_for(s["mode"])
        assert diag_law.framing_ok(px, (1280, 720), _lo,
                                   max_dim_frac=_hi), (
            f"{s['shot_id']}: subject spans "
            f"{100 * px['maxdim_frac']:.1f}% across its fullest axis "
            f"(per-axis) — OUTSIDE the {s['mode']} band "
            f"[{100 * _lo:g}%, {100 * _hi:g}%] (ENTRY 8N: follow "
            "places MEDIUM with terrain around it; site keeps the "
            "close-up band; BOTH edges were author-rejected in some "
            "review — the verdict is arithmetic at plan time, "
            "not after a GPU minute)")
        assert diag_law.centered_ok(px, (1280, 720)), (
            f"{s['shot_id']}: the framed subject parks off-center "
            "under the placement law — the band law alone is not "
            "framing, the CENTER law is the other half")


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
    # build_cine_bodies + ground_ring joined the list in the
    # post-mortem: the block that CRASHED the author's window runs
    # ONLY inside the guarded window, so it must be linted statically
    # AND executed on pxr at preflight (gfx item 11).
    bad = diag_law.lint_never_bound(vp_src, ["_diag",
                                             "build_cine_bodies",
                                             "ground_ring"])
    assert not {k: v for k, v in bad.items() if v}, bad
    for tool, funcs in (("e41_diag_report",
                         ["recheck_diag_dir", "_fixture_diag"]),
                        ("e41_diag_contact_sheet",
                         ["build_sheet", "caption_lines"])):
        bad = diag_law.lint_never_bound(
            (ROOT / "tools" / f"{tool}.py").read_text(), funcs)
        assert not {k: v for k, v in bad.items() if v}, (tool, bad)


# ---------------- entry 41c post-mortem: the crash, pinned CPU-side
def test_prim_names_obey_the_sdfpath_law_and_the_crash_spelling_stays_out():
    """THE regression for the failed 2026-12-01 window (the author's
    items 5/6): a --cine rotor prim NAME interpolated float
    coordinates — "rotor_-1.6_-1.6" — an ill-formed SdfPath segment
    ('.' is a separator; a segment may not start with '-' or a digit),
    which pxr collapses to the EMPTY path so Define dies with 'Path
    must be an absolute path: <>'. No pxr needed here: the segment
    law, the ONE part-name constant builder/association/gfx share, and
    the absence of the buggy spelling are all checkable in system
    python; the EXECUTED pxr half is --gfx-check item 11 (it CALLS
    the production builder) and test_isaac's executed gfx gate runs
    it."""
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    # the buggy f-string spelling, built apart so this test cannot
    # self-satisfy its own absence pin (the repo's PARTS lesson):
    bad_name = "rotor_" + "{s" + "x}_" + "{sy}"
    assert bad_name not in src
    # the SdfPath law itself (pure CPU — the system pytest pins the
    # class even on a box with no pxr at all). val is the f-string's
    # EVALUATED result, assembled apart so nothing here self-matches
    # the absence pin above:
    val = "rotor_" + "-1" + ".6_" + "-1" + ".6"
    assert diag_law.illegal_path_segments(val) == [val]
    assert diag_law.illegal_path_segments("/PlaybackAgents/uav/"
                                          + val) == [val]
    for good in ("rotor_0", "body", "arm_x", "nose", "skirt_l",
                 "shelter", "mast", "Mat_gfx_uav",
                 "/PlaybackAgents/uav/rotor_0"):
        assert diag_law.illegal_path_segments(good) == [], good
    # ONE name law, executed as WRITTEN (compile+exec the module's
    # own assignments — CINE_PARTS references CINE_ROTORS, so a
    # literal_eval of the BinOp would lie):
    ns = {}
    for nd in ast.parse(src).body:
        if isinstance(nd, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in
                ("CINE_ROTORS", "CINE_ROTOR_XY", "CINE_PARTS",
                 "CINE_GROUND_BASE", "CINE_GROUND_TOOLS",
                 "CINE_WHEELS")
                for t in nd.targets):
            exec(compile(ast.Module(body=[nd], type_ignores=[]),
                         "<consts>", "exec"), ns)
    # (exec hands every namespace __builtins__ — the named consts are
    # what we asked for, the gift is the interpreter's)
    assert set(ns) - {"__builtins__"} == {"CINE_ROTORS",
                                          "CINE_ROTOR_XY",
                                          "CINE_PARTS",
                                          "CINE_GROUND_BASE",
                                          "CINE_GROUND_TOOLS",
                                          "CINE_WHEELS"}
    for nm in (n for grp in ns["CINE_PARTS"].values() for n in grp):
        assert diag_law.illegal_path_segments(nm) == [], nm
    # ROUND THREE parts law: the GROUND rovers' names ride the same
    # law (base + eye/push tools) — the builder Defines exactly
    # these, so every spelling must clear the SdfPath law too:
    for nm in list(ns["CINE_GROUND_BASE"]) + [
            n for tools_l in ns["CINE_GROUND_TOOLS"].values()
            for n in tools_l]:
        assert diag_law.illegal_path_segments(nm) == [], nm
    # uav = base parts THEN rotors (the nose/gimbal round-three
    # addition moved the slice — a pin frozen at [4:] would convict
    # the honest law change; the ROTOR tail law itself is unchanged):
    assert ns["CINE_PARTS"]["uav"][5:] == ns["CINE_ROTORS"]
    assert ns["CINE_PARTS"]["uav"][:5] == ("body", "arm_x", "arm_y",
                                           "nose", "gimbal")
    assert len(ns["CINE_ROTOR_XY"]) == 4 == len(ns["CINE_ROTORS"])
    # ROUND THREE moved the NUMBERS with the brief ("simple blue
    # disk" -> recognizable quadrotor: discs r1.35 at +-1.8); the
    # NAME/order law is UNMOVED (index names, four entries, fixed
    # order). The pin carries the current layout as DATA — --gfx-
    # check re-measured the BUILT bodies against CINE_NOMINAL_BOX
    # after the growth, so this tuple and the camera law cannot
    # silently disagree on how wide the uav actually is:
    assert ns["CINE_ROTOR_XY"] == ((-1.8, -1.8), (-1.8, 1.8),
                                   (1.8, -1.8), (1.8, 1.8)), \
        "rotor layout is ONE data tuple read by builder + nominal " \
        "box + this pin (round-three growth, name law unmoved)"
    # the production path is ONE function both the window and the
    # preflight call; the association check reads the same constant:
    assert src.count("def build_cine_bodies(") == 1
    ss = src.find("def _session(")
    gs = src.find("def _gfx_check")
    assert 0 < ss < gs
    assert "ops, mops, marker_prims = build_cine_bodies(" \
        in src[ss:gs]
    assert "ops2, mops2, mk2 = build_cine_bodies(" in src[gs:]
    ds = src.find("def _diag(")
    assert ss < ds < gs
    # ROUND THREE moved the pin with the role law: expected parts
    # come from body_kind -> (CINE_PARTS for uav/c2 | ground_parts
    # for rovers), the SAME mapping the builder and the camera
    # share — a pin frozen on the old both-kinds-one-tuple spelling
    # would have PASSED the drift back:
    assert 'need = (list(CINE_PARTS[kk2])' in src[ds:gs]
    assert 'else list(ground_parts(tools.get(a2)))' in src[ds:gs]
    assert 'kk2 = diag_law.body_kind(kinds, tools, a2)' in src[ds:gs]


def test_window_launcher_cannot_rename_a_dead_isaac_as_success():
    """the author's item 7, pinned static AND executed (bash -n). The
    failed 2026-12-01 attempt ran
        ./isaac/visual.sh ... --diag 2>&1 | tee log || say "…"
    — a PIPELINE whose exit belongs to TEE, and an `|| say` that
    CONTINUED the script after a dead Isaac process: the window then
    fell into the "no diag dir" branch and said "ending" only by
    luck. Now the Isaac rc is captured outside any pipe, echoed into
    the log, and a nonzero rc ENDS the window; every later step must
    show its OWN rc=0 AND its named verdict token; the copy is
    cmp-verified; WINDOW COMPLETE prints only after them all."""
    p = ROOT / "tools" / "e41c_diag_window.sh"
    src = p.read_text()
    assert subprocess.run(["bash", "-n", str(p)]).returncode == 0, \
        "the launcher must PARSE (a syntax rot is caught here, not " \
        "when the author's GPU window is already open)"
    assert "ISAAC_PROCESS_RC" in src
    assert "VIS_RC=$?" in src
    assert 'if [ "$VIS_RC" -ne 0 ]' in src
    # the swallow pattern, assembled apart so this file cannot
    # self-satisfy the pin:
    swallow = '|| say "visual --diag ' + "exited"
    assert swallow not in src
    # no pipe may sit on the Isaac invocation (anchored at the LINE
    # START so the header comments describing the old bug — which
    # quote it honestly — cannot anchor this pin):
    i = src.index("\n./isaac/visual.sh out/x1_adaptive_live_v2_cut"
                  " --diag")
    block = src[i:src.index("2>&1", i)]
    assert "|" not in block, block
    # every post-CPU step is rc- AND verdict-token-gated:
    assert "run_step() {" in src and "RC=$?" in src
    for gated in ("run_step recheck DIAG_RECHECK_OK",
                  "run_step hud_audit HUD_AUDIT_OK",
                  "run_step contact_sheet CONTACT_SHEET_OK"):
        assert gated in src, gated
    assert "cmp -s" in src                       # copy verified
    assert "NSHOTS" in src                       # zero stills = FAIL
    assert src.rindex("WINDOW COMPLETE") > src.rindex(
        "run_step contact_sheet"), \
        "COMPLETE must come AFTER every gate, never beside them " \
        "(rindex: the header comments describe the law too)"


# ------- entry 41c ROUND TWO: the assoc KeyError + the exit-code 0
def test_assoc_keyerror_shape_is_named_not_defaulted():
    """THE CPU regression for the author's SECOND failed 2026-12-01
    window (brief items 2/4/5/6): visual_playback.py:2124 raised
    KeyError on the name the tally loop CONCATENATED ("assoc" +
    "_ok"), while the entry schema builds that field exactly once as
    association_ok — a SCHEMA mismatch: the read was a phantom key no
    dict in the repo ever constructed (initialization order was fine:
    the field is set for every rendered shot before the tally runs).
    The crash could only fire INSIDE the GPU window — attempt one
    died before any render, so that line had NEVER executed in any
    run ever. The fix moved the names (RENDERED_CHECK_KEYS) and the
    verdict/tally arithmetic into diag_law, where THIS test executes
    the exact crashed shape with zero GPU: the phantom present, the
    real field absent — NAMED missing, verdict explicitly failed,
    tally counts nothing. No assoc_ok=True, no hiding default."""
    entry = {"camera_pos_matches_law": True, "optics_match_law": True,
             "orient_aims_target_deg": 0.0,
             "projection_matrix_agrees_px": 0.0, "centered_ok": True,
             "framing_ok": True, "clip_ok": True, "frustum_ok": True,
             "occlusion_ok": True, "association_ok": True}
    assert diag_law.rendered_verdict_ok(entry)
    assert diag_law.tally_rendered_checks(entry) == {
        n: 1 for n, _ in diag_law.RENDERED_CHECK_KEYS}
    broken = {k: v for k, v in entry.items() if k != "association_ok"}
    broken["assoc" + "_" + "ok"] = True    # the phantom spelling,
    # assembled apart: nothing in this file may hold the joined form
    assert diag_law.missing_rendered_checks(broken) == \
        ["association_ok"]
    assert not diag_law.rendered_verdict_ok(broken)
    assert diag_law.tally_rendered_checks(broken)["assoc"] == 0
    # invalid (None: the check itself died mid-shot) == absent:
    nulled = {**entry, "association_ok": None}
    assert diag_law.missing_rendered_checks(nulled) == \
        ["association_ok"]
    assert not diag_law.rendered_verdict_ok(nulled)
    assert diag_law.tally_rendered_checks(nulled)["assoc"] == 0
    # the law keys are EXACTLY the fields the window builder writes:
    assert [k for _, k in diag_law.RENDERED_CHECK_KEYS] == [
        "framing_ok", "clip_ok", "frustum_ok", "occlusion_ok",
        "association_ok"]


def test_diag_summary_and_exit_code_laws_pinned_static():
    """the round-two fix's OTHER half lives in lines that run ONLY
    with pxr+GPU, so the SPELLINGS are pinned CPU-side here (the
    arithmetic half is executed by the test above + the diag_law
    gate). Plus the exit law (brief item 7): the author saw
    ISAAC_PROCESS_RC=0 while the session printed
    VISUAL_SESSION_FAILED — this installed build defaults
    fast_shutdown=True and its close() terminates the interpreter
    inside Kit teardown, leaving the process status at that call's
    exit_code argument (default 0), so main()'s rc=1 was never
    exported and sys.exit never ran. main must pass rc through the
    close call, keep sys.exit(main()), and the installed build must
    REALLY expose the argument — read from the venv file, NEVER
    imported (no kit boot, no GPU)."""
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    # the crashed read and the phantom field, assembled apart (the
    # repo's PARTS law: a pin that spells its own forbidden word can
    # never fail on its absence):
    crash_read = "entry[" + 'k + "_ok"' + "]"
    phantom = "assoc" + "_" + "ok"
    assert crash_read not in src
    assert '"' + phantom + '"' not in src
    assert "'" + phantom + "'" not in src
    # the summary rides the ONE diag_law law; a zero plan is refused:
    for need in ("[name for name, _ in diag_law.RENDERED_CHECK_KEYS]",
                 "missing = diag_law.missing_rendered_checks(",
                 "v_ok = diag_law.rendered_verdict_ok(",
                 "for k, inc in diag_law.tally_rendered_checks(",
                 "if not n_planned:",
                 "entry.get('association_ok') is True"):
        assert need in src, need
    # the exit law, as CODE: ONE close call carrying rc, and the
    # entry point still exits on main()'s rc:
    assert src.count("app.close(") == 1
    assert "app.close(exit_code=rc)" in src
    assert "sys.exit(main())" in src
    # the installed build really is the one whose source this law
    # quotes (the SAME venv single-source law as --ui-check):
    sh = (ROOT / "isaac" / "visual.sh").read_text()
    venv = Path([ln for ln in sh.splitlines()
                 if ln.startswith("VENV=")][0].split("=", 1)[1].strip())
    satxt = (venv / "lib/python3.12/site-packages/isaacsim/exts/"
             "isaacsim.simulation_app/isaacsim/simulation_app/"
             "simulation_app.py").read_text()
    assert "def close(self, wait_for_replicator" in satxt
    assert "exit_code" in satxt
    assert "exits the process with status 0" in satxt


def test_window_completes_only_on_five_stills_and_every_artifact():
    """brief items 8/9, pinned STATIC (the executed guard test covers
    only the refusal path). The 23:17 attempt exited the python with
    0, wrote a dir holding ONE orphan png, and the script's old gates
    would have passed 'at least one still'. Now: all four evidence
    files required, the sheet files must be non-empty, and EXACTLY
    five still PNGs before WINDOW COMPLETE can print (a partial
    batch is an honest state, not this window's success)."""
    src = (ROOT / "tools" / "e41c_diag_window.sh").read_text()
    assert ("for f in report.json report.md meta.json "
            "events.jsonl") in src
    assert "for f in contact_sheet.png contact_sheet.meta.json" in src
    assert '-s "$DEST/$f"' in src          # token != artifact
    assert 'NSHOTS" -ne 5' in src          # FIVE, not "at least one"
    assert 'NSHOTS" -lt 1' not in src      # the old soft gate is GONE
    assert src.rindex("WINDOW COMPLETE") > src.rindex('"$NSHOTS" -ne 5')
