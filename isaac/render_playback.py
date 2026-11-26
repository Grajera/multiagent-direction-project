"""isaac/render_playback.py — the Isaac side: render ONLY the evidence
frames the manifest demands ("renders claims, not movies").

AUTHOR-RUN ONLY: isaaclab venv, headless, in a Strata-down window —
isaac/run.sh is the launcher, and the EULA acceptance lives there, in
the file the human who owns the machine set. Never launched from chat.

pxr/isaacsim/rep imports live INSIDE main() on purpose: the CPU gates
(isaac/manifest.py, isaac/pixel_audit.py) must run on the system
python3, where `import isaacsim` bootstraps the Kit kernel and prompts
for the EULA ("Unable to bootstrap inner kit kernel: EULA not
accepted"). This file must py_compile anywhere; it EXECUTES only in
the venv — EXCEPT `--law-check`, the CPU guard (venv python, pxr ONLY:
in-memory stage, no isaacsim import, no Kit kernel, no GPU, no Isaac
launch) that EXECUTES law_world and MEASURES the real cube corners;
the 2026-11-23 batch audit — the FIRST audit ever of the PINNED
offline-batch frames — caught a reversed op order no text read
could see, and the guard grew to meet it.

the mechanics are copied from the baseline's run_three_agents.py —
proven through the camera era, trap-for-trap:
  * SimulationApp({"headless": ...}) BEFORE any other isaacsim import;
  * the map opens into the KIT SESSION STAGE:
    omni.usd.get_context().open_stage(path) then ctx.get_stage() —
    baseline verbatim. Usd.Stage.Open builds a DISCONNECTED stage that
    accepts every pxr edit silently yet is invisible to Replicator and
    RTX: the first strata-down run proved it — markers/materials/cams
    all "defined" without a peep, then render_product died with
    "Encountered invalid prim path /EvidenceCams/uav" because
    Replicator only sees the session stage;
  * render products + the "rgb" annotator, and per-frame
    rep.orchestrator.step() — NOT app.update (Replicator 1.13 fills
    get_data only on orchestrator steps); capture AFTER the step;
  * look_at_orient: camera local -Z along the aim vector, up hint Z
    unless degenerate, Shepperd matrix->quat (USD 0.26.8 has no
    Quatf(Matrix3d));
  * Xform AddTranslateOp BEFORE AddOrientOp — pxr POST-multiplies ops
    in listed order (M = M1*M2*...), so the LAST-listed op acts on the
    local point FIRST: [Translate, Orient] rotates about the origin,
    then moves (orient-first drags the offsets);
  * UsdPreviewSurface emissive material — RTX path tracing IGNORES
    UsdGeom displayColor, so the marker's chroma must be a real
    material (pixel_audit thresholds exactly this). the shader prim
    is a CHILD of the material (path + "/shader", baseline verbatim):
    USD prim NAMES cannot contain dots, and "path.Shader" died in the
    FIRST strata-down run 2026-11-20 with "Path must be a prim
    path" — the dot-sibling looked plausible and is NOT;
  * ensure_light (a bare stage is pitch black);
  * seed the FIRST capture's pose before the black-frame probe —
    unseeded prims sit at (0,0,0) and the probe sees false black;
  * the stage must BE the ledger's world, not a pretty one, and ADDING
    the law's solids is not enough — they have to REPLACE the scenery's.
    the first full audit (2026-11-20) failed 12 of 22 even with
    /Occluders/BoxNNNN cubes present: pixel forensics showed the
    marker was NEVER rendered — the map's own props swallowed it
    (Pad_H6's slab sits right over the marker) and rust-colored rocks
    leaked chroma blobs through mesh gaps on every control. the law's
    AABBs are per-prim approximations of exactly those props — the
    cache was built by traversing the map, so obs_name IS the prim
    path (e.g. /root/World_v1/RuralNE/Pads/Pad_H6). the render does a
    1:1 SWAP: hide every obs_name prim MakeInvisible, stand the law's
    unit cube in its AABB ([Translate, Scale] — the composition law
    above; the 2026-11-23 batch audit, FIRST ever on the pinned
    offline-batch frames, caught the shipped order REVERSED:
    [Scale, Translate] applies TRANSLATE first, so the center gets
    SCALED and every cube lands at center×size, ~10x off-map; only
    EXECUTING the composition sees it — --law-check), print any
    unresolvable name.
    world_edits.jsonl shoves then clear their boxes from their own t
    on: edit t belongs to the CLEAR side (uav.py's self-check pins
    every saw to t_edit EXACTLY). after the swap there is ONE world:
    terrain + law cubes + marker, and pixels can actually agree.
  * law_world() and law_visible() are MODULE-LEVEL on purpose (pxr
    types passed IN as arguments — the file still py_compiles
    anywhere): isaac/visual_playback.py (the VISIBLE level-2 mode,
    launched by isaac/visual.sh) builds its stage by calling THESE
    SAME two functions, plus look_at_orient + preview_material below.
    ONE stage law — the playback window and the evidence renders
    cannot drift into two worlds pretending to match. The offline
    batch path through main() is behavior-identical to before the
    split: same calls, same order, evidence digests untouched.
  * ONE CAPTURE = ONE CONVERGED VIEW (2026-11-26, live batch
    isaac_batch_20261126_135853 — the defect that forced this law):
    the shipped loop stepped the orchestrator ONCE per capture, and
    Replicator/RTX carry state ACROSS steps (accumulation buffer,
    denoiser reprojection history, exposure adaptation), so the
    FIRST step at a fresh pose ships a stale-state frame. THE
    EVIDENCE, MEASURED: the three cam2 cells (cam2_d0 / v2_d0 /
    v2_cut) share ONE manifest digest 414f5168… — byte-identical
    inputs — yet rendered different pixels: uav@246 measured blob
    0 (cam2_d0) / 27 (v2_d0) / 16 (v2_cut); in cam2_d0 that
    capture sits at list index 5 — the uav camera's FIRST step at
    its pose after 30+ probe steps at its UNSEEDED (0,0,0) seat —
    the marker core blown to (255,239,234) with only 35 chroma px
    in the 48 px center window against 100-269 in its converged
    neighbors (t=245 blob 19, t=256 blob 26, SAME pose). The
    audit called the frame blind (PIXEL_AUDIT_FAILED 1 of 23) and
    the batch cross-arm probe caught the flip. The fix is
    RENDERER-side, per pixel_audit's own law ("if pixels and ledger
    disagree, fix the RENDERER, never the thresholds"): (a) EVERY
    camera seeds its OWN first capture pose before the probe (no
    camera warms up on a view of the origin it never demanded);
    (b) every capture steps to CONVERGENCE via
    warm_to_convergence — consecutive denoised frames within
    WARM_TOL, capped at WARM_MAX_STEPS, a view that never settles
    prints WARM_NOT_CONVERGED LOUD and still ships its LAST frame
    (never a stale one). The warm law is pure python (step/fetch
    injected), so --law-check EXECUTES it on the CPU (LAW_CHECK
    8 -> 11). Pixels are STILL not byte-identical across runs
    (per-run RTX sampling RNG) — convergence makes the VERDICT
    stable, which is what the audit demands; the cross-arm probe
    measures the residual blob spread and REFUSES verdict flips
    on identical capture lists. Every capture's convergence state
    ALSO lands in the renderer's OWN evidence-quality ledger,
    isaac/render_convergence.jsonl (header law + per-capture rows,
    flushed as frames land): WARM_NOT_CONVERGED is not a log line,
    it is an evidence-quality FACT — pixel_audit, isaac_observations,
    live_seam and batch_check REFUSE such a capture explicitly; a
    stale-state frame can NEVER masquerade as a trustworthy positive
    or negative Isaac observation. Dirs rendered before this ledger
    existed (no sidecar) are DOCUMENTED as pre-warm-law renders,
    never silently trusted nor silently condemned.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def look_at_orient(dx, dy, dz, Gf):
    """quaternion pointing a camera's local -Z along (dx,dy,dz) — the
    baseline's, incl. the hand-rolled Shepperd extraction."""
    v = np.array([dx, dy, dz], dtype=float)
    n = float(np.linalg.norm(v))
    if n < 1e-9:
        v, n = np.array([0.0, 0.0, -1.0]), 1.0
    zc = -v / n                                  # cam +Z points AWAY
    up = np.array([0.0, 0.0, 1.0])
    if abs(float(np.dot(up, zc))) > 0.999:       # straight up/down
        up = np.array([1.0, 0.0, 0.0])
    xc = np.cross(up, zc)
    xc /= np.linalg.norm(xc)
    yc = np.cross(zc, xc)
    m = np.vstack([xc, yc, zc]).T                # cols = cam axes in world
    tr = m[0, 0] + m[1, 1] + m[2, 2]
    if tr > 0.0:
        s = math.sqrt(tr + 1.0) * 2.0
        qw, qx, qy, qz = (0.25 * s, (m[2, 1] - m[1, 2]) / s,
                          (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s)
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2.0
        qw, qx, qy, qz = ((m[2, 1] - m[1, 2]) / s, 0.25 * s,
                          (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s)
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2.0
        qw, qx, qy, qz = ((m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s,
                          0.25 * s, (m[1, 2] + m[2, 1]) / s)
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2.0
        qw, qx, qy, qz = ((m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s,
                          (m[1, 2] + m[2, 1]) / s, 0.25 * s)
    return Gf.Quatf(float(qw), float(qx), float(qy), float(qz))


def preview_material(UsdShade, Sdf, Gf, stage, path, color01,
                     emissive=0.0, opacity=None):
    """baseline's material maker — the only way RTX gives a color."""
    mat = UsdShade.Material.Define(stage, path)
    sh = UsdShade.Shader.Define(stage, path + "/shader")
    sh.CreateIdAttr("UsdPreviewSurface")
    sh.CreateInput("diffuseColor",
                   Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*color01))
    sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.35)
    if emissive:
        e = [min(12.0, c * emissive) for c in color01]
        sh.CreateInput("emissiveColor",
                       Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*e))
    if opacity is not None:
        sh.CreateInput("opacity", Sdf.ValueTypeNames.Float).Set(float(opacity))
    mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
    return mat


def law_world(stage, man, UsdGeom, UsdLux, UsdShade, Sdf, Gf):
    """THE stage law, in one place: units, the fill light (a bare stage
    is pitch black), one emissive cube per marker (the loader's z is
    already on the manifest — the loader is the law), and the trap-4
    1:1 occluder SWAP: hide the map prim each geom_npz AABB was
    measured from, stand the law's cube in its AABB (TRANSLATE listed
    FIRST, scale second — pxr post-multiplies, so the last-listed op
    acts first: the unit cube is scaled IN PLACE, then moved;
    reversed, the translate acts first and the scale multiplies the
    center — the box lands center×size off-map), and the
    world_edits shoves clear their boxes from their own t (the CLEAR
    side). returns (oc_prims {i: prim}, removed_at {i: earliest t}).
    pxr types are PASSED IN so this module stays importable by system
    python3 (no pxr there); isaac/visual_playback.py calls THIS and
    gets byte-for-byte the same world the evidence frames were
    rendered into. call sites in main() are the pre-split sequence,
    verbatim — the offline batch and its pinned digests are untouched
    by construction, not by trust."""
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)

    lights = [p for p in stage.Traverse()
              if p.GetTypeName().endswith("Light")]
    if not lights:                                # bare stage = pitch black
        UsdLux.DistantLight.Define(stage, "/EvidenceLights/Fill")

    mat = preview_material(UsdShade, Sdf, Gf, stage, "/Markers/MarkerMat",
                           man["marker_material"]["color01"],
                           man["marker_material"]["emissive"])
    for m in man["markers"]:
        cube = UsdGeom.Cube.Define(stage, f"/Markers/{m['name']}")
        cube.GetSizeAttr().Set(float(m["size_m"]))
        xf = UsdGeom.Xformable(cube)
        xf.AddTranslateOp().Set(Gf.Vec3f(*m["pos"]))
        mat_api = UsdShade.MaterialBindingAPI.Apply(cube.GetPrim())
        mat_api.Bind(mat)

    oc_prims, hidden, missing = {}, 0, []         # the LAW's world is a
    if man["occluders"]:                          # SWAP, not an addition:
        oc_mat = preview_material(UsdShade, Sdf, Gf, stage,      # every
                                  "/Occluders/OccluderMat",      # geom_npz
                                  [0.30, 0.28, 0.26], 0.0)       # AABB gets
        for oc in man["occluders"]:                              # a cube,
            lo, hi = Gf.Vec3d(*oc["lo"]), Gf.Vec3d(*oc["hi"])   # and the
            cube = UsdGeom.Cube.Define(stage, f"/Occluders/Box{oc['i']:04d}")
            cube.GetSizeAttr().Set(1.0)
            xf = UsdGeom.Xformable(cube)
            xf.AddTranslateOp().Set(Gf.Vec3f(*((hi + lo) * 0.5)))
            xf.AddScaleOp().Set(Gf.Vec3f(*(hi - lo)))  # LISTED first =
            # applied LAST: scale in place, then move. reversed, the
            # translate acts first and the scale then multiplies the
            # center — every cube lands center×size off-map; the
            # 2026-11-23 batch audit died on exactly this (its
            # trap-4-era fix shipped this order un-executed) and
            # --law-check now EXECUTES this composition.
            UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(oc_mat)
            oc_prims[oc["i"]] = cube.GetPrim()
            mp = stage.GetPrimAtPath(oc["name"])  # obs_name IS the prim
            if mp.IsValid():                      # path of the mesh this
                UsdGeom.Imageable(mp).MakeInvisible()   # AABB was measured
                hidden += 1                       # from — hide the mesh,
            else:                                 # keep only the law
                missing.append(oc["name"])
        print(f"law swap: {hidden} map prims hidden behind "
              f"{len(oc_prims)} cubes; {len(missing)} names unresolvable")
        for nm in missing[:5]:                    # silent scenery = lying
            print(f"  unresolved: {nm}")          # stage; make it shout
    removed_at = {}
    for e in man["edits"]:                        # shove times per box
        for bi in e["boxes"]:                     # (min wins if a box is
            removed_at[bi] = min(removed_at.get(bi, math.inf), float(e["t"]))
    return oc_prims, removed_at


def law_visible(t, oc_prims, removed_at, UsdGeom):
    """A box STANDS (visible) until a ledgered edit clears it, and
    the edit's OWN t is already the clear side — the ledgers land
    the saw at t_edit, so a view AT t_edit must see through. (first
    paste's trap: the condition read backward — boxes hidden while
    standing, popping up after the shove; invisible either way
    because the map mesh outranked them, see the swap above.)
    module-level so the VISIBLE mode (visual_playback) and this
    renderer share the ONE clear-at-t law; capture lists are NOT in
    time order, so this runs per frame right before its render."""
    for bi, prim in oc_prims.items():
        img = UsdGeom.Imageable(prim)
        if removed_at.get(bi, math.inf) <= t:
            img.MakeInvisible()
        else:
            img.MakeVisible()


# the capture warm law (see the header's ONE CAPTURE = ONE CONVERGED
# VIEW): WARM_TOL is the mean abs channel difference between two
# CONSECUTIVE denoised frames that reads as "this view has settled";
# WARM_MAX_STEPS caps the search so a pathological view is honest
# (printed NOT-CONVERGED) instead of silent. 0.05 on a 0..255 scale
# is ~12.8k differing units over a 1920x1920x3 frame — settled
# denoised RTX frames sit at ~0; a pose jump sits at tens.
WARM_TOL = 0.05
WARM_MAX_STEPS = 12


def warm_to_convergence(step, fetch, max_steps=WARM_MAX_STEPS,
                        tol=WARM_TOL):
    """THE capture law: step until two consecutive frames agree within
    tol, and hand back the LAST one — NEVER the first step at a fresh
    pose (that frame carries the previous view's accumulation/
    denoise/exposure state; the 2026-11-26 batch measured it flipping
    a verdict on a byte-identical manifest). Pure python: step() and
    fetch() are injected — main() wires them to rep.orchestrator.step
    and the rgb annotator, --law-check and pytest wire them to
    synthetic sequences, so this law EXECUTES on the CPU (lesson 19,
    the TRANSFORM, now applied to render STATE). Returns
    (arr, steps_taken, converged)."""
    prev = None
    arr = None
    steps = 0
    for _ in range(max_steps):
        step()
        arr = fetch()
        steps += 1
        if prev is not None and np.abs(
                np.asarray(arr)[..., :3].astype(np.int16)
                - np.asarray(prev)[..., :3].astype(np.int16)).mean() <= tol:
            return arr, steps, True
        prev = arr
    return arr, steps, False


def _law_check() -> int:
    """EXECUTED stage-law guard (venv python; pxr only — IN-MEMORY
    stage, no isaacsim import, no Kit kernel, no GPU, no Isaac launch):
    `<venv python> -I isaac/render_playback.py --law-check`.
    the 2026-11-23 batch audit — the FIRST ever on the pinned
    offline-batch frames — failed EVERY pre-clear pixel control it
    demanded (s2 11/22, centralized 11/22, delegated 8/22, adaptive
    9/22), and the cause was a composition fact no text read can
    see: ops LISTED [Scale, Translate] post-multiply, so the TRANSLATE
    acts FIRST and the scale then multiplies the center — all 778 law
    cubes landed at center×size, ~10x off-map, in front of no camera
    at all. the installed-API lesson rhymes a fifth time (9 NAMES,
    10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM): run
    the construction, measure the corner. this calls
    the SHIPPED law_world/law_visible on a mini-manifest and asserts
    the REAL local-transform corners, visibility tokens and shove
    times — and EXECUTES the capture warm law (the 2026-11-26 live-
    batch defect: one step per capture shipped stale RTX state, and
    identical manifest digests rendered different pixels) on
    SYNTHETIC frame sequences: warm_to_convergence is pure python, so
    the CPU guard runs the SHIPPED function, no Kit needed.
    the expected "0 map prims hidden … 2 names unresolvable"
    print IS the honest in-memory stage: no map here, cubes only."""
    from pxr import Usd, UsdGeom, UsdLux, UsdShade, Sdf, Gf
    stage = Usd.Stage.CreateInMemory()
    man = {
        "marker_material": {"color01": [0.85, 0.12, 0.10], "emissive": 6.0},
        "markers": [{"name": "crash_w", "size_m": 1.2,
                     "pos": (75.0, 275.0, 32.36388931274414)}],
        "occluders": [
            {"i": 537, "name": "/Map/Absent/House_6",
             "lo": (69.0, 270.0, 33.0), "hi": (81.0, 280.0, 38.0)},
            {"i": 538, "name": "/Map/Absent/House_6_Roof",
             "lo": (68.0, 270.0, 38.0), "hi": (82.0, 280.0, 41.0)}],
        "edits": [{"t": 245.0, "boxes": [537]},       # LATER listed
                  {"t": 240.0, "boxes": [537]}],      # first: min wins
    }
    fails = []

    def say(cond, what):
        print(("  ok   " if cond else "  FAIL ") + what)
        if not cond:
            fails.append(what)

    def corners(path, half):                   # the MESH's real local
        M = UsdGeom.Xformable(stage.GetPrimAtPath(
            path)).GetLocalTransformation()    # corners (±size/2 — the
        return [M.Transform(Gf.Vec3d(x, y, z)) # size attr is geometry,
                for x in (-half, half)         # NOT part of the xform:
                for y in (-half, half)         # occluders are unit cubes
                for z in (-half, half)]        # (half .5), marker 1.2 m

    def fits(path, lo, hi, half=0.5, eps=1e-6):  # mesh corners onto
        p = corners(path, half)                  # the manifest AABB
        mn = Gf.Vec3d(*[min(q[i] for q in p) for i in range(3)])
        mx = Gf.Vec3d(*[max(q[i] for q in p) for i in range(3)])
        return all(abs(mn[i] - lo[i]) <= eps and abs(mx[i] - hi[i]) <= eps
                   for i in range(3))

    def vis(path):
        return str(UsdGeom.Imageable(stage.GetPrimAtPath(path))
                   .GetVisibilityAttr().Get())

    oc_prims, removed_at = law_world(stage, man, UsdGeom, UsdLux,
                                     UsdShade, Sdf, Gf)
    say(len(oc_prims) == 2 and all(p.IsValid() for p in oc_prims.values()),
        "law_world defines BOTH occluder cubes on the stage")
    say(fits("/Occluders/Box0537", (69.0, 270.0, 33.0), (81.0, 280.0, 38.0)),
        "Box0537's REAL local transform maps the unit cube exactly onto "
        "its AABB — the shipped bug order [Scale, Translate] put the "
        "corners at center×size, ~10x off-map")
    say(fits("/Occluders/Box0538", (68.0, 270.0, 38.0), (82.0, 280.0, 41.0)),
        "Box0538 (Roof slab) corners on its AABB too")
    # eps 1e-4 ONLY here: the translate goes in as Gf.Vec3f — FLOAT32 —
    # so the real z 32.36388931274414 lands at ~32.3638878 (2e-6 off);
    # a flung or mis-scaled box misses by METRES, so the tooth stands.
    say(fits("/Markers/crash_w", (74.4, 274.4, 31.76388931274414),
             (75.6, 275.6, 32.96388931274414), half=0.6, eps=1e-4),
        "marker cube lands at its manifest pos, size_m exact")
    say(removed_at.get(537) == 240.0 and 538 not in removed_at,
        "shove law: the EARLIEST edit t wins per box (240, not 245)")
    law_visible(239.999, oc_prims, removed_at, UsdGeom)
    say(vis("/Occluders/Box0537") != "invisible"
        and vis("/Occluders/Box0538") != "invisible",
        "both boxes STAND at t<240 (pre-clear controls must be occluded)")
    law_visible(240.0, oc_prims, removed_at, UsdGeom)
    say(vis("/Occluders/Box0537") == "invisible"
        and vis("/Occluders/Box0538") != "invisible",
        "the shove's OWN t is the CLEAR side: 537 gone at 240.0, "
        "unedited 538 stands")
    law_visible(260.0, oc_prims, removed_at, UsdGeom)
    say(vis("/Occluders/Box0537") == "invisible"
        and vis("/Markers/crash_w") != "invisible",
        "clear persists past the shove; law_visible never touches markers")

    # the capture warm law EXECUTED (the 2026-11-26 defect, CPU-side):
    def fr(v):
        return np.full((4, 4, 3), v, dtype=np.uint8)
    seq = [fr(10), fr(60), fr(62), fr(62)]        # pose jump, then settle
    it = iter(seq)
    arr, steps, conv = warm_to_convergence(lambda: None, lambda: next(it))
    say(conv and steps == 4 and int(arr[0, 0, 0]) == 62,
        "warm law: the shipped frame is the CONVERGED last one (4 steps: "
        "the 10->60 pose jump and 60->62 settle each keep the loop alive; "
        "the 62->62 agreement closes it) — never the fresh-pose frame")
    seq2 = [fr(v) for v in (0, 200) * WARM_MAX_STEPS]   # never settles
    it2 = iter(seq2)
    arr2, steps2, conv2 = warm_to_convergence(lambda: None, lambda: next(it2))
    say(not conv2 and steps2 == WARM_MAX_STEPS
        and int(arr2[0, 0, 0]) == int(seq2[WARM_MAX_STEPS - 1][0, 0, 0]),
        "warm law: a view that never converges says NOT-CONVERGED at the "
        "cap (never silent) and still ships its LAST frame, not a stale one")
    seq3 = [fr(77), fr(77)]                       # already stable
    it3 = iter(seq3)
    arr3, steps3, conv3 = warm_to_convergence(lambda: None, lambda: next(it3))
    say(conv3 and steps3 == 2,
        "warm law: a settled view closes after 2 steps (convergence is "
        "measured per capture, not assumed)")
    if fails:
        print(f"LAW_CHECK FAILED ({len(fails)}/11)")
        return 1
    print("LAW_CHECK_OK 11")
    return 0


def main() -> int:
    if "--law-check" in sys.argv:            # CPU guard BEFORE argparse:
        return _law_check()                  # no out_dir, no Kit touched
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--gui", action="store_true")
    args = ap.parse_args()
    man_path = Path(args.out_dir) / "isaac_manifest.json"
    if not man_path.exists():
        print(f"no manifest at {man_path} — run: "
              f"python3 -I isaac/manifest.py {args.out_dir}")
        return 1
    man = json.loads(man_path.read_text())
    if not man["captures"]:
        print("manifest has zero captures; nothing to render")
        return 1

    from isaacsim import SimulationApp            # EULA gate: venv only
    app = SimulationApp({"headless": not args.gui})
    import omni.usd                               # the SESSION stage API
    from pxr import UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import omni.replicator.core as rep

    ctx = omni.usd.get_context()                  # NOT Usd.Stage.Open —
    if not ctx.open_stage(man["world"]["usd"]):   # a disconnected stage
        print(f"open_stage failed: {man['world']['usd']}")
        app.close()
        return 1
    stage = ctx.get_stage()
    if stage is None:
        print("session stage is None after open_stage")
        app.close()
        return 1
    print(f"stage loaded: {sum(1 for _ in stage.Traverse())} traversed prims")
    # the whole law's-world build is ONE shared call (see law_world:
    # units, fill light, marker cubes, trap-4 SWAP) — the exact
    # sequence that lived here before the split, moved verbatim.
    oc_prims, removed_at = law_world(stage, man, UsdGeom, UsdLux,
                                     UsdShade, Sdf, Gf)

    cams, anns, ops = {}, {}, {}
    for a, av in man["agents"].items():
        rig = av["rig"]
        cam = UsdGeom.Camera.Define(stage, f"/EvidenceCams/{a}")
        cam.GetFocalLengthAttr().Set(float(rig["focal_mm"]))
        cam.GetHorizontalApertureAttr().Set(float(rig["apw_mm"]))
        cam.GetVerticalApertureAttr().Set(float(rig["apw_mm"]))  # square rig
        cam.GetClippingRangeAttr().Set(Gf.Vec2f(0.5, 3000.0))
        xf = UsdGeom.Xformable(cam)
        ops[a] = (xf.AddTranslateOp(), xf.AddOrientOp())
        res = int(rig["res_x"])
        rp = rep.create.render_product(str(cam.GetPath()), (res, res))
        ann = rep.AnnotatorRegistry.get_annotator("rgb")
        ann.attach([rp])
        cams[a], anns[a] = cam, ann
    print(f"stage after build: {sum(1 for _ in stage.Traverse())} "
          "traversed prims")                                # vs "loaded"

    def put(agent, t, pose, aim):
        tr, ornt = ops[agent]
        tr.Set(Gf.Vec3f(*pose))                   # translate BEFORE orient
        ornt.Set(look_at_orient(aim[0] - pose[0], aim[1] - pose[1],
                                aim[2] - pose[2], Gf))

    # seed EVERY camera's first capture pose BEFORE probing (baseline
    # trap #4: unseeded prims sit at (0,0,0) -> false black RENDER_FAIL).
    # 2026-11-26 sharpened this law: an UNSEEDED camera also accumulated
    # 30+ probe steps of view-of-origin state, then shipped its very
    # first capture from that stale state — cam2_d0's uav@246 (blob 0
    # where its converged neighbors measure 19/26). Seed all, then probe.
    c0 = man["captures"][0]
    _first = {}
    for c in man["captures"]:
        _first.setdefault(c["agent"], c)
    for a, c in _first.items():
        put(a, c["t"], c["pose"], c["aim_at"])
    law_visible(c0["t"], oc_prims, removed_at,    # probe must see the
                UsdGeom)                          # law's world at c0's t
    probe_ok = False                              # law's world at c0's t
    for _ in range(30):
        rep.orchestrator.step()
        d = anns[c0["agent"]].get_data(do_array_copy=True)
        if d is not None and float(np.asarray(d).mean()) > 2.0:
            probe_ok = True
            break
    if not probe_ok:
        print("RENDER_FAIL: every probe frame is black — lights/geometry "
              "question, not a capture bug")
        app.close()
        return 1

    fdir = man_path.parent / "isaac" / "frames"
    # the renderer's OWN evidence-quality ledger (entry 27): every
    # capture's convergence state, written AS the frames land, so a
    # WARM_NOT_CONVERGED frame can never downstream masquerade as a
    # trustworthy positive or negative observation — pixel_audit,
    # isaac_observations and batch_check all REFUSE it explicitly.
    conv_fp = man_path.parent / "isaac" / "render_convergence.jsonl"
    conv_fp.parent.mkdir(parents=True, exist_ok=True)
    conv_f = open(conv_fp, "w")
    conv_f.write(json.dumps(
        {"kind": "header", "law": "warm_to_convergence",
         "tol": WARM_TOL, "max_steps": WARM_MAX_STEPS,
         "digest": man["digest"]}) + "\n")
    n = 0
    for c in man["captures"]:
        put(c["agent"], c["t"], c["pose"], c["aim_at"])
        law_visible(c["t"], oc_prims, removed_at,  # per capture: the frame
                    UsdGeom)                       # must hold its OWN t's
                                                   # world (edits included)
        arr, wsteps, conv = warm_to_convergence(   # ONE CAPTURE = ONE
            rep.orchestrator.step,                 # CONVERGED VIEW: the
            lambda a=c["agent"]: np.asarray(       # first step at a fresh
                anns[a].get_data(do_array_copy=True)))  # pose ships stale
        if not conv:                               # RTX state (2026-11-26
            print(f"  WARM_NOT_CONVERGED {c['agent']}/{c['frame']} after "
                  f"{wsteps} steps — the LAST frame ships anyway; the "
                  "audit re-measures it, never trusts it")
        arr = np.asarray(arr)
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        out = fdir / c["agent"] / c["frame"]
        out.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.ascontiguousarray(arr[..., :3])).save(out)
        conv_f.write(json.dumps(
            {"kind": "capture", "agent": c["agent"], "frame": c["frame"],
             "t": c["t"], "site": c["site"], "steps": wsteps,
             "converged": bool(conv)}) + "\n")
        conv_f.flush()
        n += 1
        print(f"frame {c['agent']}/{c['frame']}  t={c['t']:7.2f}  "
              f"{c['site']:<8} {c['expect']}  warm={wsteps}"
              f"{' CONV' if conv else ' NOT-CONVERGED'}")
    conv_f.close()
    print(f"ISAAC_RENDER_DONE ({n} frames -> {fdir}) "
          f"manifest digest {man['digest'][:16]}…")
    app.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
