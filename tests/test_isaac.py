"""tests/test_isaac.py — gates for the isaac bridge.

The renderer itself (isaac/render_playback.py) is AUTHOR-RUN in a
Strata-down window; no pxr may execute in the suite (importing
isaacsim prompts the EULA). What these tests DO hold to law:
  * manifest: ledger saw:/confirmed: pairs become capture demands —
    exact 10 s grids across each credited window, controls strictly
    before the sim's first saw, marker z IS the loader's ground+0.6,
    digest stable across builds;
  * pixel_audit: the full verdict matrix (blob vs claim vs missing
    frame), and an end-to-end audit() that passes on honest frames and
    FAILS the day a tampered frame contradicts the ledger;
  * render_playback: compiles anywhere (imports inside main() keep it
    pxr-free at module level); run.sh keeps the author-side EULA in
    the launcher and nowhere else;
  * the OFFLINE BATCH (the GPU-session workflow): the config pins the
    prepped manifests (digest + capture count per dir); the driver's
    mechanics refuse drift, keep going past failures, record timeouts
    and missing frames, and flip the exit code honestly; the checker
    fails forged pixels, missing frames and env drift; the x1 arms
    share ONE render environment (the equivalence proof); the launcher
    carries no set -e on purpose (one dead render must not strand the
    batch) and the EULA stays author-side there too.
  * the VISUAL MODE (level 2 made visible — isaac/visual_playback.py +
    visual.sh, added 2026-11-22): the replay law (isaac/replay_law.py)
    builds HUD state ONLY from the ledgers/manifest — task chains are
    msg-cite/window bound, missing links say NONE, HUD text is
    deterministic, and on the REAL pinned x1 dirs it reproduces the
    measured story (who issued, who delivered, YES/NO/timed-out, the
    shove clears, the goal t, the authority seat at each t); the
    window file reuses render_playback's stage law by IMPORT (no
    redefined camera/material math), carries its honesty line in code,
    preflights before any GPU boot, and its launcher keeps the EULA
    author-side. The painting itself stays AUTHOR-run in the venv.
    The first REAL visual run (2026-11-22) died on UI API drift, not
    physics — Label has no model path, the old app-window getter and
    keyboard-interface pair are gone, so the pins now hold the window
    to the INSTALLED shapes (Label.text; get_default_app_window +
    carb.input.subscribe_to_keyboard_events; ONE close call in main()
    on every path) and --ui-check re-reads the venv's shipped
    declarations CPU-side BEFORE any GPU cycle. The SECOND run booted
    clean and died on the LIFECYCLE: this build's update call returns
    None, and testing it for truthiness broke the loop on the first
    frame — so the pins now also hold the loop open (statement-only
    update, is_running-only, STAYS OPEN at the end, dt clamp, COMPLETE
    vs NOT COMPLETE in the exit line). The THIRD need was SSH: the
    author can never SEE the window over SSH, so --stream enables the
    livestream stack THIS wheel ships (omni.kit.livestream .app/.core/
    .webrtc — the ext owns the framebuffer capture; HUD + cams ride it)
    and --stream-check proves CPU-side that the shipped binary really
    carries the client_connected/client_disconnected events, the
    keycode→KeyboardInput translation, and the carb call shapes the
    window speaks — streamed keys are the SAME bindings, playback
    starts PAUSED until a client connects, and NOTHING physics-side
    changes. Then the CLIENT CONNECTED and the first frames died on
    OUR OWN transform code — a Gf.Quatf(axis, angle) ctor these
    bindings DO NOT have — so --gfx-check (venv python, pxr only, NO
    Isaac launch, strata up) CONSTRUCTS every Gf/UsdGeom/UsdShade
    call the view fixes make on an in-memory Usd stage: reading
    shipped text was not enough; the transforms must be EXECUTED
    against the installed bindings.
"""
import json
import py_compile
import re
import subprocess
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT / "isaac"))
import manifest as imod          # noqa: E402
import pixel_audit as pmod       # noqa: E402
import offline_batch as obmod    # noqa: E402
import batch_check as bcmod      # noqa: E402
import replay_law as rlmod       # noqa: E402
import visual_playback as vpmod  # noqa: E402  (module level is CPU-safe)
import render_playback as rpmod  # noqa: E402  (pxr/isaacsim live in main())


def _mini_out(tmp_path):
    """a synthetic out dir with the REAL asset paths (the World cache
    exists on disk — that is what a manifest is FOR)."""
    yc = tmp_path / "mini.yaml"
    yc.write_text(f"""
world:
  terrain_heights_npy: {imod.World.__init__.__defaults__[0]}
  geom_npz: {imod.World.__init__.__defaults__[1]}
  bounds_m: [-500, -500, 500, 500]
fleet:
  c2: {{pos: [0, 0], tempo_s: 10}}
  rover_b:
    start: [130.0, 105.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
  uav:
    start: [75.0, 250.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
    od = tmp_path / "out"
    od.mkdir()
    (od / "scenario.json").write_text(
        json.dumps({"scen": "mini", "source_path": str(yc)}))
    rows = []
    for i in range(170):                       # rover drives (130,105)->(75,275)
        f = min(1.0, i / 70.0)
        rows.append({"name": "rover_b", "t": 0.5 * i,
                     "x": 130.0 - 55.0 * f, "y": 105.0 + 170.0 * f,
                     "z": 39.96})
    for i in range(170):                       # uav HOVERS, never moves
        rows.append({"name": "uav", "t": 0.5 * i,
                     "x": 75.0, "y": 250.0, "z": 90.0})
    (od / "positions.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows))
    dec = [{"agent": "c2", "chosen": "order:go", "t": 10.0},
           {"agent": "rover_b", "chosen": "saw:crash_w", "t": 125.0},
           {"agent": "rover_b", "chosen": "confirmed:crash_w", "t": 165.0},
           {"agent": "uav", "chosen": "saw:crash_w", "t": 126.0},
           {"agent": "uav", "chosen": "confirmed:crash_w", "t": 166.0}]
    (od / "decisions.jsonl").write_text(
        "\n".join(json.dumps(d) for d in dec))
    return od


def test_claims_become_captures(tmp_path):
    m = imod.build(_mini_out(tmp_path))
    for agent, ts in (("rover_b", 125.0), ("uav", 126.0)):
        res = [c for c in m["captures"]
               if c["agent"] == agent and c["expect"] == "resolvable"]
        assert [c["t"] for c in res] == [ts, ts + 10, ts + 20, ts + 30,
                                         ts + 40]
        ctrl = [c for c in m["captures"]
                if c["agent"] == agent and c["expect"] == "not_resolvable"]
        assert 2 <= len(ctrl) <= imod.CONTROL_MAX
        assert all(c["t"] < ts for c in ctrl)
    assert not [c for c in m["captures"] if c["agent"] == "c2"]  # no eye


def test_marker_law_and_digest(tmp_path):
    od = _mini_out(tmp_path)
    m1, m2 = imod.build(od), imod.build(od)
    assert m1["digest"] == m2["digest"]
    mk = m1["markers"][0]
    w = imod.World()
    assert abs(mk["pos"][2] - (w.ground_at(75.0, 275.0) + 0.6)) < 1e-9
    assert mk["size_m"] == 1.2
    assert Path(m1["world"]["usd"]).exists()


def test_empty_ground_world_stage_b(tmp_path):
    """stage-b-style world: {empty: true, boxes: [one slab]} — the
    loader's law (World.empty + planted boxes) mirrored by the manifest.
    Truth demanded: NO map stage, the ONE slab is the ONLY occluder,
    marker z = flat-ground 0.6, edits score against the planted count,
    and the EVIDENCE law (capture plan) is untouched by the stage."""
    od = _mini_out(tmp_path)                      # same agents/sites/
    yc = tmp_path / "empty.yaml"                  # ledgers, EMPTY world
    yc.write_text("""
world:
  empty: true
  boxes:
    - [[-10.0, -10.0, 0.0], [10.0, 10.0, 3.0]]
fleet:
  c2: {pos: [0, 0], tempo_s: 10}
  rover_b:
    start: [130.0, 105.0]
    camera: {focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
  uav:
    start: [75.0, 250.0]
    camera: {focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
    legacy = imod.build(od)                       # terrain-shape build
    od2 = tmp_path / "out_empty"
    od2.mkdir()
    (od2 / "scenario.json").write_text(
        json.dumps({"scen": "mini", "source_path": str(yc)}))
    for f in ("positions.jsonl", "decisions.jsonl"):
        (od2 / f).write_text((tmp_path / "out" / f).read_text())
    m = imod.build(od2)
    assert m["digest"] == imod.build(od2)["digest"]
    assert m["world"]["usd"] is None and m["world"]["empty"] is True
    assert m["world"]["bounds_m"] == [-500.0, -500.0, 500.0, 500.0]
    assert len(m["occluders"]) == 1
    oc = m["occluders"][0]
    assert (oc["name"], oc["planted"], oc["lo"], oc["hi"]) == (
        "planted_0", True, [-10.0, -10.0, 0.0], [10.0, 10.0, 3.0])
    assert abs(m["markers"][0]["pos"][2] - 0.6) < 1e-9
    assert [(c["t"], c["expect"]) for c in m["captures"]] == \
           [(c["t"], c["expect"]) for c in legacy["captures"]]
    (od2 / "world_edits.jsonl").write_text(json.dumps(
        {"agent": "rover_b", "boxes": [0], "kind": "push_debris",
         "site": "crash_w", "t": 125.0}) + "\n")
    assert imod.build(od2)["edits"] == [{"t": 125.0, "boxes": [0]}]
    (od2 / "world_edits.jsonl").write_text(json.dumps(
        {"agent": "rover_b", "boxes": [1], "kind": "push_debris",
         "site": "crash_w", "t": 125.0}) + "\n")
    try:
        imod.build(od2)
        raise AssertionError("edit citing a second box must REFUSE")
    except ValueError:
        pass


def test_cine_world_loader_mirror_empty_and_map():
    """ENTRY 8G: the --cine ground/world must be the LOADER's world
    through ONE function (visual_playback.cine_world -> manifest.
    _world_and_stage) for BOTH stage shapes: the empty stage-b
    scenario gets the sim's OWN World.empty() + the planted slab (flat
    z=0 ground, 1e9 off-grid); a map scenario gets the unchanged 41b
    World(terrain, geom); a scenario declaring NEITHER REFUSES — the
    --cine refuse law, moved to the loader call, never removed."""
    w = vpmod.cine_world({"world": {"empty": True, "boxes": [
        [[-10.0, -10.0, 0.0], [10.0, 10.0, 3.0]]]}})
    assert list(w.name) == ["planted_0"]
    assert [float(v) for v in w.lo[0]] == [-10.0, -10.0, 0.0]
    assert [float(v) for v in w.hi[0]] == [10.0, 10.0, 3.0]
    assert w.ground_at(0.0, 0.0) == 0.0
    assert w.ground_at(-500.0, 500.0) == 0.0        # grid corners ride it
    assert w.ground_at(1.0e6, 0.0) >= 1e8           # 1e9 outside: sim law
    # the map path stays BIT-IDENTICAL: the pinned x1 scenario world
    import yaml
    cfg = yaml.safe_load(
        (ROOT / "scenarios" / "x1_centralized.yaml").read_text())
    wm = vpmod.cine_world(cfg)
    g = wm.ground_at(90.0, 235.0)                   # a recorded x1 park
    assert abs(g) < 100.0 and len(wm.lo) >= 700     # real terrain + props
    try:
        vpmod.cine_world({"world": {}})
        raise AssertionError("a world declaring NEITHER terrain nor "
                             "empty must REFUSE at startup")
    except KeyError:
        pass


def test_yaw_is_motion_not_myth(tmp_path):
    m = imod.build(_mini_out(tmp_path))
    import math
    y_move = round(math.degrees(math.atan2(170.0, -55.0)), 3)  # poses round to 3
    rstream = m["poses"]["rover_b"]
    assert rstream[0][4] == 0.0                        # no motion yet
    assert rstream[40][4] == y_move                    # yaw = atan2(drive)
    assert rstream[-1][4] == y_move                    # carried across stop
    assert all(r[4] == 0.0 for r in m["poses"]["uav"])  # hovers: no invented yaw


def _paint(fp, blob_side):
    fp.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (48, 48), (90, 120, 140))
    if blob_side > 0:
        px = im.load()
        for y in range(24 - blob_side // 2, 24 + blob_side // 2 + 1):
            for x in range(24 - blob_side // 2, 24 + blob_side // 2 + 1):
                px[x, y] = (240, 40, 30)
    im.save(fp)


def test_audit_passes_honest_then_fails_tampered(tmp_path):
    od = _mini_out(tmp_path)
    m = imod.build(od)
    (od / "isaac_manifest.json").write_text(json.dumps(m))
    froot = od / "isaac" / "frames"
    for c in m["captures"]:            # HONEST frames: pixels agree
        _paint(froot / c["agent"] / c["frame"],
               6 if c["expect"] == "resolvable" else 0)
    assert pmod.audit(od) == 0
    ctrl = [c for c in m["captures"] if c["expect"] == "not_resolvable"][0]
    _paint(froot / ctrl["agent"] / ctrl["frame"], 9)   # the lie: blob on a
    assert pmod.audit(od) == 1                          # control frame
    (froot / ctrl["agent"] / ctrl["frame"]).unlink()   # and a skipped frame
    assert pmod.audit(od) == 1


def test_render_playback_compiles_without_pxr():
    py_compile.compile(str(ROOT / "isaac" / "render_playback.py"),
                       doraise=True)


def test_capture_warm_law_executes():
    """TWO stacked defects, both EXECUTED on the SHIPPED function —
    no venv, no GPU, no Kit (--law-check runs the same probes under
    the venv guard, LAW_CHECK_OK 16).

    (entry 27, batch 20261126_135853) ONE orchestrator step per
    capture shipped RTX STATE, not the view: three cells share digest
    414f5168… (byte-identical inputs) yet rendered uav@246 as blob
    0 / 27 / 16 — the failing frame was that camera's FIRST step at
    its pose.

    (entry 28, batch 20261126_175638) entry 27's STOPPING TEST — two
    consecutive denoised frames within 0.05 mean-abs on 0..255 — sat
    5x-3000x BELOW the measured RTX noise floor (min cross-render
    twin MAD 0.267, mean 1.29; cross-render exposure alone doubles
    frame brightness): 170/173 captures hit the cap UNCONVERGED, and
    the ONLY three accepts closed at 3-5 steps — byte-IDENTICAL
    fetches, i.e. the law accepted possible stale/duplicate buffer
    reads and refused every fresh one. The law now stops on the axis
    the CONSUMER judges: consecutive FRESH frames (content sha256
    differs) agreeing on the shipped pixel_audit marker verdict
    (centered blob >= min_px). Synthetic frames below carry the real
    marker law: 6x6 gray field; a centered 2-px red square reads
    blob 2 == detected at min_px 2."""
    MINPX = 2.0

    def fr(v, side=0):
        im = np.full((6, 6, 3), v, dtype=np.uint8)
        if side:
            im[2:2 + side, 2:2 + side] = (240, 40, 30)   # pixel_audit
        return im                                        # chroma law

    # REGRESSION against the 175638 over-rejection: raw pixels NEVER
    # agree (mad 8.89 — 177x the retired gate) while the VERDICT is
    # steady. The shipped law CLOSES. If someone re-adds a raw-pixel
    # threshold, this test burns.
    it = iter([fr(100, 2), fr(110, 2), fr(100, 2)])
    arr, st, cv, dg, why = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it), MINPX)
    assert cv and st == 3 and why == "settled"
    assert all(d["blob_px"] == 2 for d in dg)
    assert all(d["mad"] is not None and d["mad"] > 0.05 for d in dg[1:])

    # FRESHNESS: identical consecutive bytes are ONE observation, not
    # two — the exact signature of the batch's only three "converged"
    # rows. A duplicate pair never closes the loop; later fresh
    # frames keep their own run going.
    it2 = iter([fr(70, 2), fr(70, 2), fr(71, 2)])
    arr2, st2, cv2, dg2, why2 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it2), MINPX, max_steps=3)
    assert not cv2 and st2 == 3 and why2 == "verdict_never_agreed"
    assert dg2[1]["fresh"] is False and dg2[1]["sha8"] == dg2[0]["sha8"]
    assert dg2[2]["fresh"] is True

    # a feed repeating the SAME bytes forever is NOT-CONVERGED with
    # the reason NAMED — never a false settled:
    it3 = iter([fr(70, 2)] * 3)
    arr3, st3, cv3, dg3, why3 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it3), MINPX, max_steps=3)
    assert not cv3 and why3 == "consecutive_identical_reads"
    assert int(arr3[2, 2, 0]) == 240               # still ships its frame

    # entry 27's defect SHAPE: a stale FALSE-BLIND first read where
    # the settled view says PRESENT — the loop outlives it and ships
    # the settled frame:
    it4 = iter([fr(100, 0), fr(101, 2), fr(102, 2), fr(103, 2)])
    arr4, st4, cv4, dg4, why4 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it4), MINPX)
    assert cv4 and st4 == 4 and why4 == "settled"
    assert [d["blob_px"] for d in dg4] == [0, 2, 2, 2]
    assert int(arr4[0, 0, 0]) == 103               # the settled one

    # a verdict that oscillates: LOUD at the cap, per-step rows for
    # every step, LAST frame shipped for the audit to re-measure:
    it5 = iter([fr(100, 0), fr(101, 2)] * rpmod.WARM_MAX_STEPS)
    arr5, st5, cv5, dg5, why5 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it5), MINPX)
    assert not cv5 and st5 == rpmod.WARM_MAX_STEPS
    assert why5 == "verdict_never_agreed" and len(dg5) == rpmod.WARM_MAX_STEPS

    # every step is RECORDED (mad, sha8, blob, fresh): the verdict's
    # per-step evidence rides the ledger — the 175638 investigation
    # started with a flag and no numbers; it never will again:
    assert set(dg[0]) >= {"step", "sha8", "mad", "blob_px", "fresh"}
    assert rpmod.WARM_MAX_STEPS == 32 and rpmod.WARM_AGREE_PAIRS == 2


def test_dead_render_feed_is_named_woken_once_then_refused():
    """entry 29 — batch isaac_batch_20261126_192426, EXECUTED failure
    shape (no venv, no GPU): rover_b/crash_w_t00243.00.png came back
    UNRESOLVED in three dirs; the ledger NAMED it verdict_never_agreed
    at the cap while its OWN numbers said the FEED had died — sha8
    771fa16b for 30 CONSECUTIVE steps (fresh False), blob 0 agreeing
    the whole time, and the shipped PNGs byte-IDENTICAL across three
    separate render sessions (mean 0.000, uniq 1: an all-zero never-
    written annotator buffer, not a dark world — the twins render the
    same pose lit, mean 12.2 uniq 33-35). Three laws pinned:

    (1) a frozen TAIL of identical reads is NAMED for what died — the
        old classifier required "every read but the first identical"
        and mislabeled a dead feed as a verdict problem;
    (2) a dead feed stops EARLY at WARM_DEAD_FEED_READS — 26 further
        reads of a dead buffer bought nothing and burned GPU steps;
    (3) the renderer gets exactly ONE rebuild (main() recreates
        render_product + rgb annotator on the SAME camera prim) — the
        wake attempt rides the ledger as feed_rebuilt; if the feed
        dies again the loop refuses LOUD, never a wake loop."""
    MINPX = 2.0

    def fr(v, side=0):
        im = np.full((6, 6, 3), v, dtype=np.uint8)
        if side:
            im[2:2 + side, 2:2 + side] = (240, 40, 30)   # pixel_audit
        return im                                        # chroma law

    # (1)+(2) the 192426 shape with no recovery wired: real frame,
    # fresh all-zero frame, then the SAME dead buffer forever —
    # NAMED consecutive_identical_reads, stopped at the threshold,
    # not the cap; the last frame still ships for the audit:
    it = iter([fr(20)] + [fr(0)] * rpmod.WARM_MAX_STEPS)
    a1, s1, c1, d1, w1 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it), MINPX)
    assert not c1 and w1 == "consecutive_identical_reads"
    assert s1 == 2 + rpmod.WARM_DEAD_FEED_READS < rpmod.WARM_MAX_STEPS
    assert sum(1 for d in d1 if d["fresh"] is False) \
        == rpmod.WARM_DEAD_FEED_READS
    assert all(d["blob_px"] == 0 for d in d1)   # the verdict AGREED —
    assert a1 is not None                       # the FEED died
    assert rpmod.WARM_DEAD_FEED_READS == 4

    # (3) rebuild wired and successful: the capture LIVES, the wake
    #     rides the per-step rows, and the shipped frame is the fresh
    #     settled one — never the corpse from the dead buffer:
    seq2 = [fr(20)] + [fr(0)] * 5 + [fr(101, 2), fr(102, 2), fr(103, 2)]
    it2 = iter(seq2)
    calls = []
    a2, s2, c2, d2, w2 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it2), MINPX,
        on_dead_feed=lambda: (calls.append(1), True)[1])
    assert c2 and w2 == "settled" and s2 == 9 and len(calls) == 1
    assert any(d.get("feed_rebuilt") for d in d2)
    assert int(a2[0, 0, 0]) == 103

    # (3b) the rebuild budget is ONE: a product that dies AGAIN ends
    #      in the named refusal, never an infinite wake loop:
    seq3 = [fr(20)] + [fr(0)] * (2 * rpmod.WARM_DEAD_FEED_READS + 8)
    it3 = iter(seq3)
    calls3 = []
    a3, s3, c3, d3, w3 = rpmod.warm_to_convergence(
        lambda: None, lambda: next(it3), MINPX,
        on_dead_feed=lambda: (calls3.append(1), True)[1])
    assert not c3 and w3 == "consecutive_identical_reads"
    assert len(calls3) == 1


def test_zero_capture_control_is_an_honest_noop(tmp_path):
    """entry 28's packager crash traced back to the RENDERER too: a
    manifest demanding ZERO captures (the blind_both control) exited
    rc 1 ("nothing to render" read as failure in every batch
    summary). It is a SUCCESS that renders exactly what was asked —
    nothing — and its evidence-quality ledger OPENS: header with the
    law, ZERO capture rows. This EXECUTES the shipped script under
    plain python3: the zero-capture branch returns BEFORE the
    isaacsim import, so no Kit kernel and no EULA is touched."""
    d = tmp_path / "out" / "x1_zero_control"
    d.mkdir(parents=True)
    (d / "isaac_manifest.json").write_text(json.dumps(
        {"digest": "zero-digest", "captures": []}))
    r = subprocess.run([sys.executable, str(ROOT / "isaac"
                                            / "render_playback.py"),
                        str(d)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    lc = (d / "isaac" / "render_convergence.jsonl").read_text()
    hdr = json.loads(lc.splitlines()[0])
    assert hdr["kind"] == "header" and hdr["digest"] == "zero-digest"
    assert "FRESH" in hdr["criterion"] and hdr["max_steps"] == 32
    assert hdr["dead_feed_reads"] == 4     # entry 29: the dead-feed
    # law is part of the criterion the header states, not a hidden knob
    assert "kind\": \"capture" not in lc          # zero capture rows
    assert not (d / "isaac" / "frames").exists()  # nothing was painted


BAD_TOP = (r"^import pxr\b", r"^from pxr\b", r"^import isaacsim\b",
           r"^from isaacsim\b", r"^import omni\b", r"^from omni\b",
           r"^import rep\b", r"^from rep\b")
# word boundaries on purpose (2026-11-22): the old startswith() list false-
# flagged isaac/visual_playback.py's legitimate module-level
# `import replay_law` / `import render_playback` (both start "import rep").
# the pin is about the KIT modules (pxr/isaacsim/omni/rep-alias), and \b
# keeps that meaning without banning sibling-module reuse — which IS the
# reuse law: the window must IMPORT render_playback, never re-fake it.


def _top_level_imports(src):
    """import lines at column 0 — module scope, i.e. what system python3
    would execute on a bare import (pxr inside main() is indented)."""
    return [ln for ln in src.splitlines()
            if any(re.match(p, ln) for p in BAD_TOP)]


def test_launcher_keeps_the_eula_author_side():
    txt = (ROOT / "isaac" / "run.sh").read_text()
    assert "OMNI_KIT_ACCEPT_EULA=YES" in txt and "set -euo pipefail" in txt
    assert "isaaclab" in txt
    for f in ("manifest.py", "pixel_audit.py"):
        assert not _top_level_imports((ROOT / "isaac" / f).read_text()), f
    rp = (ROOT / "isaac" / "render_playback.py").read_text()
    assert not _top_level_imports(rp)                  # nothing at module level
    assert "\n    from pxr import" in rp               # all inside main()
    assert "\n    from isaacsim import" in rp
    assert "\n    import omni.replicator.core as rep" in rp


# ------------------------------------------------------- the offline batch

def test_unconverged_frame_is_never_a_trustworthy_observation():
    """entry 27 follow-up (the author's law): a capture the renderer
    itself recorded WARM_NOT_CONVERGED must be an EXPLICIT evidence-
    quality failure / UNRESOLVED capture in every validation result —
    never silently a positive, never silently a negative. Behavior
    teeth live in the three CPU self-checks EXECUTED here (pixel_audit
    scores the ledger BEFORE pixels; isaac_observations REFUSES the
    frame pre-pixel and skips it in brackets/candidates; batch_check
    names it per dir and flips the exit); the structural pins keep the
    renderer writing the ledger and live_seam refusing on it."""
    import isaac_observations as iomod
    assert pmod._self_check() == 0        # UNRESOLVED gate + sidecar
    assert iomod._self_check() == 0       # render_unconverged verdict
    assert bcmod._self_check() == 0       # per-dir unconverged report
    rp = (ROOT / "isaac" / "render_playback.py").read_text()
    assert "render_convergence.jsonl" in rp and "WARM_NOT_CONVERGED" in rp
    ls = (ROOT / "isaac" / "live_seam.py").read_text()
    assert "iobs.UNCONV" in ls             # the seam REFUSES it too


def test_offline_batch_mechanics_self_check():
    # preflight REFUSES a drifted manifest and renders nothing; a crash
    # and a hang are RECORDED without stranding the batch; a hung
    # renderer is killed at timeout_s; exit flips 1 on any failure and
    # 0 only when every demanded frame exists. stub renderer, CPU only.
    assert obmod._self_check() == 0


def test_batch_check_verdicts_self_check():
    # honest synthetic batch passes; a forged control blob, a deleted
    # frame and an env-section drift between x1 arms are all CAUGHT —
    # including by the cross-arm probe on identical capture lists.
    assert bcmod._self_check() == 0


def test_offline_batch_config_pins_the_prepped_manifests():
    # the batch config is PINNED truth: if this fails, PREP is stale —
    # re-prep CPU-side (python3 -I isaac/manifest.py <dir>) and
    # re-commit the config. no silent GPU render of a drifted manifest.
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    assert Path(cfg["venv_python"]).exists()      # run.sh hardcodes the same
    assert cfg["dirs"], "empty batch"
    for e in cfg["dirs"]:
        man = json.loads((ROOT / e["dir"] /
                          "isaac_manifest.json").read_text())
        assert man["digest"] == e["manifest_digest"], e["dir"]
        assert len(man["captures"]) == e["captures"], e["dir"]


def test_offline_launcher_keeps_the_batch_alive():
    txt = (ROOT / "isaac" / "offline_batch.sh").read_text()
    assert "set -uo pipefail" in txt, "the batch MUST survive a failed " \
        "render — deliberately no set -e"
    assert "\nset -e" not in txt and "set -euo" not in txt
    assert "OMNI_KIT_ACCEPT_EULA=YES" in txt      # EULA author-side, here
    assert "isaac/offline_batch.py" in txt
    for f in ("offline_batch.py", "batch_check.py"):
        assert not _top_level_imports((ROOT / "isaac" / f).read_text()), f


def test_x1_arms_share_ONE_render_environment():
    # the equivalence proof BEFORE trusting any cross-arm comparison:
    # the three arms' manifests agree byte-for-byte on the rendered
    # world (same map, same occluders, same rigs, same marker), clear
    # the SAME edit boxes, and differ ONLY in the shove's t — which is
    # exactly the policy doing its job (centralized 133 s vs 245 s).
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    arms = [e for e in cfg["dirs"] if str(e["arm"]) in
            ("centralized", "delegated", "adaptive")]
    assert len(arms) == 3
    ms = [json.loads((ROOT / e["dir"] / "isaac_manifest.json").read_text())
          for e in arms]
    assert len({bcmod.env_key(m) for m in ms}) == 1
    boxes = {tuple(tuple(x["boxes"]) for x in m["edits"]) for m in ms}
    assert len(boxes) == 1
    ts = {tuple(x["t"] for x in m["edits"]) for m in ms}
    assert len(ts) == 2, "the arms must NOT script identical shove times"


def test_position_law_regression_on_the_real_batch_frames():
    # THE REGRESSION for the 2026-11-23 batch-2 diagnosis (all 26 audit
    # "failures" were the map's rust rocks the trap-4 swap does not hide
    # — the physics agreed everywhere; the OLD whole-frame law was
    # measuring scenery). reproduced on PINNED real frames (out/ is
    # gitignored — skip cleanly when the batch frames are not local):
    #   * delegated uav t=100.66: whole-frame blob 45 px = the PHANTOM
    #     marker (rust RGB ~(210,136,123), ~510 px off center), while the
    #     center window where the marker MUST project (every capture
    #     aims_at the marker, premise asserted below) measures 0 — the
    #     occlusion is real in pixels; center pixel is grey law cube.
    #   * delegated rover_b t=245 (resolvable, post-clear): the centered
    #     blob is 144 px — the fix never blinds the audit to a REAL
    #     marker (the blown emissive core fails the mask, so only the
    #     bbox-overlaps-center rule counts it: components, not pixels).
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    dep = ROOT / next(e["dir"] for e in cfg["dirs"]
                      if str(e["arm"]) == "delegated")
    froot = dep / "isaac" / "frames"
    if not froot.exists():
        pytest.skip("no local batch frames — the position law's teeth "
                    "stay pinned by pixel_audit's and the mini-dir tests")
    man_path = dep / "isaac_manifest.json"
    man = json.loads(man_path.read_text())
    mpos = {m["name"]: m["pos"] for m in man["markers"]}
    for c in man["captures"]:            # THE CENTER-PROJECTION PREMISE
        assert all(abs(float(a) - float(m)) < 1e-6
                   for a, m in zip(c["aim_at"], mpos[c["site"]])), c
    # if the premise ever moves, the auditor must FAIL LOUDLY, not retune:
    moved = dict(man["captures"][0], aim_at=[9.0, 9.0, 9.0])
    ok, line = pmod.audit_capture(man_path, moved, mpos[moved["site"]])
    assert not ok and "AUDIT PREMISE MOVED" in line

    def grab(agent, t):
        cap = [c for c in man["captures"]
               if c["agent"] == agent and abs(c["t"] - t) < 1e-6][0]
        arr = np.asarray(Image.open(froot / agent / cap["frame"]).convert(
            "RGB"))
        return cap, arr

    cap, arr = grab("uav", 100.66)
    assert cap["expect"] == "not_resolvable"
    H, W = arr.shape[:2]
    cen = ((W - 1) / 2.0, (H - 1) / 2.0)
    assert pmod.blob_maxdim(arr) == 45, "the phantom rust marker, pinned"
    assert pmod.blob_maxdim(arr, center=cen) == 0, "the marker is genuinely "  \
        "hidden in pixels — the control AGREES under the position law"
    assert arr[(H - 1) // 2, (W - 1) // 2][1] > 160, "center sits on the "  \
        "grey law cube / terrain, not on a red marker"
    ok, line = pmod.audit_capture(man_path, cap, mpos[cap["site"]])
    assert ok, line

    cap, arr = grab("rover_b", 245.0)
    assert cap["expect"] == "resolvable"
    H, W = arr.shape[:2]
    assert pmod.blob_maxdim(arr, center=((W - 1) / 2.0, (H - 1) / 2.0)) == 144
    ok, line = pmod.audit_capture(man_path, cap, mpos[cap["site"]])
    assert ok, line


# ------------------------------------------------- the replay law (CPU)

def test_replay_law_self_check():
    # HUD state comes ONLY from the ledgers: chains bound by msg cites
    # and handoff windows, missing links say NONE, no future event shown
    # early, grant windows seat per map_at, HUD deterministic, and the
    # honesty line rides the HUD text itself. synthetic dir, REAL cache.
    assert rlmod._self_check() == 0


def test_replay_reads_the_real_x1_dirs():
    # the HUD on the PINNED real dirs must reproduce the story the
    # scoreboard printed (SCENARIOS x1 / PROGRESS) — the window shows
    # exactly what was ledged, and this pins that against real traces.
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    dirs = {e["arm"]: ROOT / e["dir"] for e in cfg["dirs"]}

    cen = rlmod.Mission(dirs["centralized"])
    st = cen.state_at(250.0)
    assert cen.policy.name == "centralized"
    assert [tk["issuer"] for tk in st["tasks"]] == ["c2"]
    tk = st["tasks"][0]
    assert tk["t_issue"] == 20.0 and tk["mid"] == "m000020"
    assert tk["answer_yes"] is True and tk["delivered_at"] == 20.7
    assert st["goal"] == 180.0 and st["edits_cleared"] == [133.0]
    assert cen.policy.map_at(20.0)["assignment"] == "c2"
    hud = "\n".join(cen.hud_lines(250.0))
    assert "radio dead: rover_a since t=75.0" in hud        # fault shown
    assert "work DONE" in hud and "goal: MET @ 180.0" in hud

    adp = rlmod.Mission(dirs["adaptive"])
    assert adp.policy.map_at(20.0)["assignment"] == "uav"   # window active
    assert adp.policy.map_at(240.0)["assignment"] == "c2"   # re-seated
    st = adp.state_at(250.0)
    chains = {(tk["issuer"], tk["t_issue"]) for tk in st["tasks"]}
    assert chains == {("uav", 92.0), ("uav", 132.0), ("c2", 240.0)}
    doomed = [tk for tk in st["tasks"] if tk["hand"] == "rover_a"][0]
    assert doomed["answer_yes"] is None                      # ANSWER never
    assert [d["chosen"] for d in doomed["track_rows"]][-1] \
        == "task_timed_out:rover_a:crash_w"                  # the law rescued
    assert adp.state_at(300.0)["goal"] == 290.0
    hud = "\n".join(adp.hud_lines(250.0))
    assert "TIMED OUT" in hud and "PLAYBACK" in hud

    # the re-seat's own artifact: c2's 240 task is delivered ONLY after
    # the shove cleared the occluder hiding the parked rover's radio.
    tk240 = [tk for tk in adp.state_at(250.0)["tasks"]
             if tk["t_issue"] == 240.0][0]
    assert tk240["delivered_at"] > 245.0
    # handoff windowing on real data: the uav@132 chain must NOT carry
    # the c2@240 chain's cite-cited work rows.
    tk132 = [tk for tk in adp.state_at(260.0)["tasks"]
             if tk["t_issue"] == 132.0][0]
    if tk132["work"]:
        assert tk132["work"]["start"] < 240.0


def test_card_and_event_index_on_the_pinned_dirs():
    """entry 20: what M RESEARCH MODE paints and what the window's
    automatic EVENT SCREENSHOTS fire on ride the same observe laws —
    pinned HERE against the real batch dirs the GPU sessions rendered
    and replayed: the re-seat at 235 (ground-labeled), the shove at
    245 clearing the occluder, goal at 290. The card's honesty labels
    ride the window path too (cam = WINDOW state; next action = a
    LEDGER FUTURE; no PLAYBACK line inside the card — that law lives
    in the caption)."""
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    dirs = {e["arm"]: ROOT / e["dir"] for e in cfg["dirs"]}
    adp = rlmod.Mission(dirs["adaptive"])
    card = adp.card_lines("rover_b", 250.0, cam="rover_b_eye")
    assert any("model runs in this sim" in ln for ln in card)
    # entry 23: the window's M overlay paints the SECTIONED card —
    # readable structure at streaming resolutions, same observe law:
    assert any(ln.startswith("== MISSION") for ln in card)
    assert any(ln.startswith("mission") and "no goal_met" in ln
               for ln in card)                  # goal@290, card@t=250
    assert any("WINDOW state" in ln for ln in card)
    assert any(ln.startswith("next recd") and "LEDGER FUTURE" in ln
               for ln in card)
    assert any("Wh left" in ln for ln in card)
    assert not any("PLAYBACK" in ln for ln in card)
    ev = adp.key_events()
    assert ev == sorted(ev, key=lambda e: e["t"])
    ac = [e for e in ev if e["kind"] == "authority_change"
          and e["t"] == 235.0]
    assert len(ac) == 2 and all("uav -> c2" in e["text"] and
                                "GROUND TRUTH" in e["text"] for e in ac)
    assert [e["t"] for e in ev if e["kind"] == "debris_cleared"] == [245.0]
    assert [(e["t"], e["agent"]) for e in ev
            if e["kind"] == "mission_complete"] == [(290.0, "c2")]
    # deterministic across fresh loads — the window may rebuild:
    assert rlmod.Mission(dirs["adaptive"]).key_events() == ev


def test_visual_playback_compiles_and_holds_its_laws():
    # compiles on system python3 (paints only in the venv); NO forbidden
    # module-level imports; its own CPU self-check pins the reuse of
    # render_playback (law_world/law_visible/look_at_orient/
    # preview_material IMPORTED, never redefined) and the honesty text.
    py_compile.compile(str(ROOT / "isaac" / "visual_playback.py"),
                       doraise=True)
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    assert not _top_level_imports(src)
    assert vpmod._self_check() == 0
    # the VIEW laws from the first STREAM sessions (all-black rover
    # views = the eye cam sits inside its own single-sided sphere;
    # useless overhead = framed the 1000 m stage, not the ~350 m
    # action): own paint hidden in own eye view, action-box fit, F
    # follow on the SAME scripted ops, beacons + amber pile.
    assert "own_vis" in src and ("follow" + "_i") in src
    assert ("/Beacon" + "s/") in src and ("Debris" + "Mat") in src


def test_visual_and_batch_share_ONE_stage_law():
    # the user's reuse demand, pinned structurally: the window file and
    # the batch renderer call the SAME law_world/law_visible, and the
    # renderer's offline path keeps its exact pre-split sequence.
    rp = (ROOT / "isaac" / "render_playback.py").read_text()
    vp = (ROOT / "isaac" / "visual_playback.py").read_text()
    assert "def law_world(" in rp and "def law_visible(" in rp
    # main() keeps ONE call into the shared law (indented call site,
    # distinct from the module-level def):
    assert "\n    oc_prims, removed_at = law_world(stage, man," in rp
    assert "rpmod.law_world(" in vp and "rpmod.law_visible(" in vp
    # session stage law: the WINDOW takes its stage from the omni
    # context (opening the snapshot file AS the session stage would
    # bypass the PREP hides — the old trap class). ROUND THREE moved
    # the pin's SCOPE, not the law: the --gfx-check preflight opens
    # the composed map READ-ONLY on purpose, to execute the scan
    # probe on the REAL production input (eight green preflights
    # certifying a lookalike is the lesson already paid at GPU cost
    # — "the check must run on the production path/input"). The
    # forbid covers everything BEFORE _gfx_check; the preflight
    # MUST contain exactly one such open or the probe is a claim:
    sess, gfx = vp.split("def _gfx_check", 1)
    assert "Usd.Stage.Open(" not in sess                   # session law
    assert gfx.count("Usd.Stage.Open(") == 1               # probe exists
    assert "omni.usd.get_context" in sess                  # (docstring may
                                                           #  name the trap)


def test_visual_launcher_is_author_side():
    txt = (ROOT / "isaac" / "visual.sh").read_text()
    assert "OMNI_KIT_ACCEPT_EULA=YES" in txt              # EULA author-side
    assert "isaac/visual_playback.py" in txt
    assert "NEVER from chat" in txt and "Strata-down" in txt
    assert "isaaclab" in txt                              # same venv as run.sh


def test_visual_ui_compat_probe_reads_the_installed_build():
    # the FIRST real visual session (2026-11-22) booted fine and DIED on
    # API drift: omni.ui Label has no model-attribute path (text is a
    # property) and omni.appwindow's old module getter/interface pair is
    # gone in Isaac Sim 6.2. --ui-check is the CPU guard: it reads the
    # VENV's OWN shipped declarations (python_api.md, carb/input.pyi,
    # omni.ui _ui.pyi) — names only, no kernel, no GPU — so the next
    # drift fails HERE, strata up, before an author burns a window.
    # (it also states the asset_converter/asset_importer startup noise
    # verdict: the wheel's bundled libassimp wants libxml2.so.2 while
    # wheel+system ship .so.16; NOT on any playback path; the pinned
    # offline batch logs carry those same errors WITH all gates green.)
    sh = (ROOT / "isaac" / "visual.sh").read_text()
    venv = [ln.split("=", 1)[1].strip() for ln in sh.splitlines()
            if ln.startswith("VENV=")]
    if not (venv and Path(venv[0]).is_dir()):
        pytest.skip("no isaacsim venv on this box — the probe is about "
                    "the installed build")
    assert vpmod._ui_check() == 0
    # and the window file itself must speak ONLY the installed shapes:
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    assert ("lab" + ".text = lines") in src               # Label.text law
    assert ("KEY_RELEAS" + "ED") not in src               # no dead enums
    # entry-41c ROUND TWO law: ONE close, main's, AND it carries rc.
    # This installed build defaults fast_shutdown=True and its own
    # source says the fast-shutdown teardown "exits the process with
    # status 0" INSIDE the close call — the interpreter dies there,
    # sys.exit never runs, and the bare close() this pin used to
    # require is EXACTLY the bug that turned the author's 23:17
    # --diag crash (rc=1 set in main's except) into ISAAC_PROCESS_RC=0
    # (brief item 7; the exit law is probed against the installed
    # source by visual_playback --self-check itself):
    assert src.count("app." + "close(") == 1
    assert ("app.close(exit_" + "code=rc)") in src
    assert ("app." + "close()") not in src               # bare form gone
    # the LIFECYCLE law (second real window, 2026-11-22): this build's
    # SimulationApp.update() returns None — a truth test on it ended the
    # loop on the FIRST frame; the window is a STATEMENT, the loop lives
    # on is_running, the end keeps the window OPEN, and an early exit
    # nobody asked for returns 1:
    assert ("if not app.up" + "date()") not in src
    assert "STAYS OPEN" in src and "MAX_FRAME_DT" in src


def test_visual_stream_probe_reads_the_installed_build():
    # --stream (2026-11-22, SSH eyes) rides the INSTALLED streaming
    # stack, and --stream-check is its --ui-check: reads the venv's own
    # shipped declarations (livestream 10.x exts, the webrtc plugin's
    # connect events + keycode→KeyboardInput mapping, carb.events /
    # carb.input call shapes, the launcher's --no-window SSH law). It
    # also re-runs on the binaries — no kernel, no GPU.
    sh = (ROOT / "isaac" / "visual.sh").read_text()
    venv = [ln.split("=", 1)[1].strip() for ln in sh.splitlines()
            if ln.startswith("VENV=")]
    if not (venv and Path(venv[0]).is_dir()):
        pytest.skip("no isaacsim venv on this box — the probe is about "
                    "the installed build")
    assert vpmod._stream_check() == 0
    # the window must SPEAK the streaming law, not rebuild it:
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    assert "omni.kit.livestream" + ".app" in src       # the ext we enable
    assert ("Serv" + "er(") not in src                  # we never build one
    assert ("stream_vi" + "deo") not in src             # nor feed frames
    assert "client_connected" in src                   # detection events
    assert "subscribe_to_input_" + "events" in src      # streamed-key law
    assert "stream_" + "wait" in src                    # paused-until-connect


def test_visual_gfx_probe_constructs_transforms_with_installed_pxr():
    # the first STREAM session that got a client to connect died at
    # apply()'s FIRST frame on a Boost.Python.ArgumentError — these
    # bindings have NO Gf.Quatf(axis, angle) ctor. --ui-check/--stream-
    # check read shipped TEXT; that class of bug needs EXECUTION:
    # --gfx-check runs under the VENV python (pxr is a plain package
    # there — no Kit kernel, no GPU, no Isaac launch, so strata can
    # stay UP) and CONSTRUCTS every transform the view fixes make on
    # an in-memory Usd stage: the cone heading law verified
    # numerically at four yaws (degrees in, LEFT rotation first, the
    # double-quat orient rejection), marker prims + attrs, the
    # overhead's explicit 24/24 optics + clip ranges, the shared
    # look_at_orient quat, materials incl. the opacity knob, and the
    # own_vis visibility round-trip.
    sh = (ROOT / "isaac" / "visual.sh").read_text()
    venv = [ln.split("=", 1)[1].strip() for ln in sh.splitlines()
            if ln.startswith("VENV=")]
    if not (venv and Path(venv[0]).is_dir()):
        pytest.skip("no isaacsim venv on this box — the probe is about "
                    "the installed bindings")
    r = subprocess.run([str(Path(venv[0]) / "bin" / "python"),
                        "isaac/visual_playback.py", "--gfx-check"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "VIEW_GFX_" + "CHECK_OK" in r.stdout
    # the window file must never RESURRECT the crashing ctor (split so
    # this test line cannot be the match):
    src = (ROOT / "isaac" / "visual_playback.py").read_text()
    window = src[:src.find("def _gfx" + "_check")]
    assert ("Gf.Quatf(Gf.Vec3" + "d") not in window
    # and heading quats ride the ONE law, degrees end to end:
    assert ("def cone_orient" + "(") in src
    assert ("cone_orient(p[3]" + ", Gf)") in src


def test_render_law_check_builds_the_law_world_with_installed_pxr():
    # the 2026-11-23 batch audit — the FIRST ever on the pinned
    # offline-batch frames — failed EVERY pre-clear pixel control it
    # demanded (11/22, 11/22, 8/22, 9/22), and no text guard saw why:
    # law_world
    # LISTED occluder ops [Scale, Translate] — pxr post-multiplies, so
    # the TRANSLATE acts first and the scale then multiplies the
    # center: all 778 law cubes landed at center×size, ~10x off-map
    # (the fifth installed-API rhyme: 9 NAMES, 10 RETURNS, 13 OUR
    # CALLS, 18 the CALLBACK, 19 the TRANSFORM — measure the corner).
    # --law-check EXECUTES the shipped law_world/law_visible on an
    # in-memory stage under the venv python (pxr is a plain package
    # there — no Kit kernel, no GPU, no Isaac launch, so strata can
    # stay UP) and measures REAL local-transform corners, visibility
    # tokens and shove times. red-verified live: re-injecting the bug
    # order fails exactly the two occluder-corner checks (2/13 since
    # entry 28's five warm-verdict probes joined the guard).
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    vp = Path(cfg["venv_python"])                # the SAME python the
    if not vp.exists():                           # batch renders with
        pytest.skip("no isaacsim venv on this box — the probe is about "
                    "the installed bindings")
    r = subprocess.run([str(vp), "isaac/render_playback.py", "--law-check"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "LAW_CHECK" + "_OK 22" in r.stdout   # entry 29: 13 -> 16;
    # entry 8C: 16 -> 22 (six EMPTY-GROUND/planted probes: flat /Ground
    # defined for world.empty, NO plane on the usd path, planted slab
    # cube on its exact AABB, planted rides oc_prims + edit law,
    # stand-before/clear-at own t). the PARTS spelling kept (lesson 20
    # the LABEL): the dead-feed
    # wake law is GUARDED under the batch's own venv python too
    # and the ORDER pin, always-on even without the venv: in the
    # occluder block, translate must be LISTED before scale
    # (listed-first = applied LAST: scale in place, then move):
    rp = (ROOT / "isaac" / "render_playback.py").read_text()
    blk = rp[rp.find('for oc in man["occluders"]'):
              rp.find('oc_mat)', rp.find('for oc in man["occluders"]'))]
    assert "AddTranslateOp" in blk and "AddScaleOp" in blk
    assert blk.find("AddTranslateOp") < blk.find("AddScaleOp"), (
        "occluder ops reverted to [Scale, Translate] — the cube's "
        "center gets SCALED and every box lands center×size off-map")


def test_stage_a_observations_on_the_pinned_real_frames():
    """DESIGN §12.6 STAGE A on the PINNED real frames (out/ is
    gitignored — skip cleanly when the batch frames are not local, same
    law as the entry-21 regression). isaac/isaac_observations.py turns
    pixels into ASSOCIATED observations (the verdict reads pixels ONLY;
    cap["expect"]/px_pred never touch it), compares them with the
    recorded saw/REPORT rows, and leaves the six ledgers +
    scenario.json + isaac_manifest.json byte-frozen.

    Pinned truth, measured 2026-11-23 on the 193341-batch frames of the
    adaptive arm: 22 observations — 10 detected / 12 not_detected; 22
    AGREE; rover_b t=245 blob 145 px (entry 21's frame, real marker);
    uav t=100.66 blob 0 (the rust phantom STAYS scenery under the
    observer too); the pixel bracket (243.0, 245.0] CONTAINS the sim's
    flip t=245; first positive == sim saw for BOTH camera agents; 10
    REPORT-shaped candidates, each costed at exactly comms.py's byte
    formula, all unrouted."""
    import hashlib
    arm = ROOT / "out" / "x1_adaptive_base_20261122_134046"
    frames = arm / "isaac" / "frames"
    if not (frames / "rover_b" / "crash_w_t00245.00.png").exists():
        pytest.skip("no local batch frames — stage A's real-frame teeth "
                    "stay pinned by the tool's synthetic self-check")
    frozen = {n: hashlib.sha256((arm / n).read_bytes()).hexdigest()
              for n in ("positions.jsonl", "energy.jsonl",
                        "decisions.jsonl", "shutdowns.jsonl",
                        "comms.jsonl", "world_edits.jsonl",
                        "scenario.json", "isaac_manifest.json")}
    r = subprocess.run([sys.executable, "-I",
                        "isaac/isaac_observations.py", str(arm)],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ISAAC_DETECTIONS" + "_OK (22/22" in r.stdout
    assert "counts: detected 10  not_detected 12" in r.stdout
    obs = [json.loads(l) for l in (arm / "isaac" / "observations.jsonl")
           .read_text().splitlines()]
    assert len(obs) == 22
    by = {(o["agent"], o["t"]): o for o in obs}
    r245 = by[("rover_b", 245.0)]
    assert r245["verdict"] == "detected" and r245["blob_px"] == 145
    assert r245["frame_sha256"] == hashlib.sha256(
        (frames / "rover_b" / r245["source_frame"].rsplit("/", 1)[1])
        .read_bytes()).hexdigest(), "the sha must pin the EXACT bytes"
    u100 = by[("uav", 100.66)]
    assert u100["verdict"] == "not_detected" and u100["blob_px"] == 0
    for o in obs:            # EVERY observation carries its association:
        assert o["agent"] and o["site"] and o["t"] is not None
        assert o["pose"] is not None and o["aim_at"] is not None
        assert o["source_frame"] and o["frame_sha256"]
    cmp = [json.loads(l) for l in
           (arm / "isaac" / "observation_compare.jsonl")
           .read_text().splitlines()]
    caps = [x for x in cmp if x["kind"] == "capture"]
    assert len(caps) == 22 and all(x["agreement"] == "AGREE" for x in caps)
    pairs = {x["agent"]: x for x in cmp if x["kind"] == "pair"}
    assert set(pairs) == {"rover_b", "uav"}
    for p in pairs.values():
        assert p["first_positive_minus_saw"] == 0.0
        assert any("CONTAINS the sim's flip t=245" in n
                   for n in p["notes"]), p["notes"]
    assert pairs["rover_b"]["isaac_last_nonpositive_t"] == 243.0
    cands = [json.loads(l) for l in
             (arm / "isaac" / "observation_candidates.jsonl")
             .read_text().splitlines()]
    assert len(cands) == 10 and all(c["to"] is None and c["mid"] is None
                                    for c in cands), "seam shape, unrouted"
    for c in cands:
        assert c["bytes"] == len(json.dumps(c["payload"],
                                            sort_keys=True))
    assert {n: hashlib.sha256((arm / n).read_bytes()).hexdigest()
            for n in frozen} == frozen, "stage A writes ONLY into isaac/"
