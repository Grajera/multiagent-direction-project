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
  * ONE CAPTURE = ONE VIEW WHOSE VERDICT HAS SETTLED (entry 27
    shipped the warm loop after the defect in live batch
    isaac_batch_20261126_135853: ONE orchestrator step per capture
    let Replicator/RTX carry state ACROSS steps — accumulation
    buffer, denoiser reprojection history, exposure adaptation — so
    the FIRST step at a fresh pose ships a stale-state frame. THE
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
    the batch cross-arm probe caught the flip. The fix was
    RENDERER-side, per pixel_audit's own law ("if pixels and ledger
    disagree, fix the RENDERER, never the thresholds"): (a) EVERY
    camera seeds its OWN first capture pose before the probe (no
    camera warms up on a view of the origin it never demanded);
    (b) every capture steps via warm_to_convergence until it stops,
    LOUD at the cap (WARM_NOT_CONVERGED), never shipping a stale
    first frame. Entry 27's refusal chain stays EXACTLY as shipped:
    every capture's convergence state lands in the renderer's OWN
    evidence-quality ledger isaac/render_convergence.jsonl (header
    law + per-capture rows, flushed as frames land); pixel_audit,
    isaac_observations, live_seam and batch_check REFUSE an
    unconverged capture explicitly — WARM_NOT_CONVERGED is not a
    log line, it is an evidence-quality FACT; and dirs rendered
    before the ledger existed (no sidecar) are DOCUMENTED as
    pre-warm-law renders, never silently trusted nor condemned.
  * THE STOPPING TEST WAS WRONG, AND THE BATCH PROVED IT (entry 28,
    2026-11-26, CPU forensics on live batch
    isaac_batch_20261126_175638 — the run THROUGH the warm law):
    entry 27's gate was "two consecutive denoised frames within
    WARM_TOL 0.05 mean-abs on the 0..255 scale". Measured on that
    batch's OWN PNGs, that threshold sits 5x-3000x BELOW the
    renderer's noise floor: the SMALLEST mean-abs pixel diff
    between ANY two separate renders of ONE byte-identical capture
    plan (23 pose-matched twin pairs across cam2_d0/v2_cut, both
    digest 414f5168…) was 0.267 — the mean 1.29 — and v2_d0, the
    SAME digest, sat 66.8 mean units off (cross-render exposure
    alone doubles brightness: mean_px 71 vs 128 on identical
    frames). Raw pixels NEVER settle, so 170 of 173 captures hit
    the 12-step cap UNCONVERGED and every consumer refused its own
    evidence. The law's ONLY three accepts closed at 3-5 steps —
    the signature of two byte-IDENTICAL fetches (mean-abs exactly
    0): the entry-27 law refused every fresh frame and accepted
    only possible duplicate/stale-buffer reads. Its signal was
    INVERTED, not mis-tuned — and retuning a threshold cannot fix
    a test that measures the wrong quantity. Meanwhile the STEPS
    did their job: that same cross-arm probe now measures uav@246
    as 37 / 30 / 37 (was 0 / 27 / 16) with ZERO verdict flips —
    blob sizes jitter, verdicts hold, exactly the entry-19/23
    tolerance. Entry 28 therefore replaced the STOPPING TEST, not
    the loop: convergence now means what pixel_audit and
    isaac_observations will later judge — the MARKER VERDICT (the
    shipped pixel_audit law: centered chroma blob >= min_px at the
    principal point) agreeing across CONSECUTIVE FRESH frames
    (content sha256 differs: two byte-identical consecutive reads
    are ONE observation, not two, and "fresh or stale/async
    buffer?" is exactly the question this file exists to catch —
    now ANSWERED by the recorded hashes, never assumed). Every
    step's evidence (mean-abs diff, sha8, blob px, fresh?) rides
    the ledger row, so the next investigation starts from
    measurements, not from a flag. WARM_MAX_STEPS 12 -> 32 (12 was
    never measured; the black-frame probe precedent at a fresh
    seat is 30 steps, measured), and --probe prints the REAL
    steps-to-close for THREE representative captures (a blind
    control, a rover positive, uav@246), dumping every step frame
    to out/render_probe_<dir>/ — NEVER into a pinned dir. A view
    that never settles STILL prints WARM_NOT_CONVERGED LOUD and
    STILL ships its LAST frame; the refusal chain is untouched.
    Pixels remain NOT byte-identical across runs (per-run RTX
    sampling RNG + exposure adaptation) — the VERDICT is what this
    law buys, and the cross-arm probe (identical capture lists =>
    REFUSE verdict flips, blob jitter REPORTED) is the standing
    class guard.
  * A DEAD FEED IS NAMED, WOKEN ONCE, THEN REFUSED HONESTLY (entry
    29, 2026-11-26, CPU forensics on live batch
    isaac_batch_20261126_192426 — the ten live dirs through the
    entry-28 law): the cross-arm probes held ZERO verdict flips, but
    rover_b/crash_w_t00243.00.png came back UNRESOLVED in exactly
    THREE dirs (cam2_d0 / cam2_blind_u / v2_cut). The ledger NAMED
    it verdict_never_agreed at the 32-step cap; its OWN numbers
    named something else: sha8 771fa16b repeated for 30 CONSECUTIVE
    steps (fresh False every one), and the shipped PNGs are
    byte-IDENTICAL across the three SEPARATE render sessions —
    mean 0.000, min 0, max 0, uniq 1: an ALL-ZERO, never-WRITTEN
    annotator buffer, NOT a dark world (the twins' same capture,
    same pose, same digest, renders lit terrain mean 12.2 std 5.6
    uniq 33-35). A render product had DIED at this capture, and
    stepping a dead product does not revive it — 30 reads said so.
    Cross-run proof it is NOT world content: the SAME dir solo-
    re-rendered 26 minutes earlier (batch 191811) audited CLEAN,
    and the capture is a manifest-DECLARED negative control
    ("sim never resolved crash_w for rover_b before t=245.0") that
    measures blob 0 EVERYWHERE it has ever been painted (four twin
    dirs CONVERGED fresh at 3 steps with blob 0; the frozen frame
    measures 0; rover@245 measures 146/147 DETECTED exactly after
    the edit) — so the observation is legitimately NOT-DETECTED and
    NO decision row, goal time (290/290/290/290/290/290/300/310) or
    research claim rides it. The GUARD, not the world, had TWO
    boundary defects: its reason classifier recognized only "all
    reads but the first identical" and MISSED a frozen TAIL, so a
    capture whose verdict AGREED 30 times was blamed as
    verdict-never-agreeing while the FEED had died; and it re-read
    the dead buffer 26 more times. Entry 29 fixes exactly that:
    identical reads counted as a TRAILING RUN; WARM_DEAD_FEED_READS
    4 — at 4 the loop asks main() ONCE to recreate render_product +
    rgb annotator on the SAME camera prim (WARM_FEED_REBUILT /
    WARM_FEED_REBUILD_FAILED printed LOUD; the wake attempt rides
    the per-step rows as feed_rebuilt); a dead feed with the budget
    spent ends EARLY, named consecutive_identical_reads — never the
    cap, never the wrong name. The REFUSAL law is UNTOUCHED: dead
    feed or not, an unconverged capture is still UNRESOLVED to
    every consumer and still ships its last frame. And --probe
    gained --probe-capture AGENT/FRAME: the AUTHOR's GPU
    measurement of ONE named capture (the 192426 shape) in one
    short window — a targeted test, not another ten-dir batch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixel_audit as pa        # noqa: E402 — THE marker law, CPU-safe
# (numpy+PIL+stdlib only — same reuse isaac/isaac_observations.py does):
# the warm law's stopping test measures EXACTLY what pixel_audit and
# isaac_observations will later judge, so a capture that converges
# here can never flip there over a fact this loop could not see.
# (entry 28: "one marker law" applied to render STATE.)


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

    if man["world"].get("empty"):   # EMPTY-GROUND world: the ledger's
        plane = UsdGeom.Plane.Define(stage, "/Ground")   # ground IS a flat
        gmat = preview_material(UsdShade, Sdf, Gf, stage,   # z=0 plane —
                                "/Ground/GroundMat",        # World.empty's
                                [0.55, 0.55, 0.55], 0.0)    # heightfield is
        UsdShade.MaterialBindingAPI.Apply(                  # zeros everywhere
            plane.GetPrim()).Bind(gmat)                     # over bounds_m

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

    oc_prims, hidden, missing, planted = {}, 0, [], 0   # the LAW's world
    if man["occluders"]:                          # is a SWAP, not an addition:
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
            if oc.get("planted"):     # planted_i (scenario-declared):
                planted += 1          # the cube IS the prop — there is
                continue              # no map mesh to hide behind it
            mp = stage.GetPrimAtPath(oc["name"])  # obs_name IS the prim
            if mp.IsValid():                      # path of the mesh this
                UsdGeom.Imageable(mp).MakeInvisible()   # AABB was measured
                hidden += 1                       # from — hide the mesh,
            else:                                 # keep only the law
                missing.append(oc["name"])
        print(f"law swap: {hidden} map prims hidden behind "
              f"{len(oc_prims)} cubes; {planted} planted cubes (no mesh "
              f"to hide); {len(missing)} names unresolvable")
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


# the capture warm law (see the header's ONE CAPTURE = ONE VIEW WHOSE
# VERDICT HAS SETTLED + THE STOPPING TEST WAS WRONG). ENTRY 28 retired
# WARM_TOL 0.05 entirely — not loosened, RETIRED: the 175638 batch
# measured the renderer's real noise floor (min twin MAD 0.267, mean
# 1.29, cross-render exposure drift doubling frame brightness), and
# 0.05 sat 5x-3000x BELOW it. Raw-pixel agreement is not a property
# RTX was ever promised; only the VERDICT axis the consumers judge is
# stable. The stopping test is therefore the SHIPPED pixel_audit
# marker law itself: consecutive FRESH frames (content sha256
# differs — identical consecutive reads are ONE observation, not two,
# and the batch's only three "converged" rows at 3-5 steps are that
# exact signature) that AGREE on (centered marker blob >= min_px).
# WARM_AGREE_PAIRS+1 frames must close the loop (entry-27's lag was
# a stale FIRST frame; one agreeing pair cannot prove the view is
# past it — --probe measures the real depth of that lag).
# WARM_MAX_STEPS 12 -> 32: 12 was never measured; the measured
# precedent at a fresh seat is the 30-step black-frame probe, and
# the probe now prints the REAL steps-to-close per capture.
# ENTRY 29 (batch 192426) added the DEAD-FEED law: identical reads
# are counted as a TRAILING run — a feed that stops changing is not
# "slow verdict", it is a render product that STOPPED WRITING (the
# 192426 ledgers measured 30 identical all-zero reads in a row: a
# never-written buffer). At WARM_DEAD_FEED_READS the loop asks the
# renderer to recreate the product ONCE (on_dead_feed -> True = the
# chain restarts on a fresh product); with the budget spent it stops
# EARLY, named consecutive_identical_reads. No dead buffer ever
# gets 32 reads, and the reason never blames the verdict for what
# the feed did.
WARM_AGREE_PAIRS = 2
WARM_MAX_STEPS = 32
WARM_DEAD_FEED_READS = 4


def warm_to_convergence(step, fetch, min_px, max_steps=WARM_MAX_STEPS,
                        agree_pairs=WARM_AGREE_PAIRS, on_step=None,
                        on_dead_feed=None, max_rebuilds=1):
    """THE capture law: step until agree_pairs CONSECUTIVE FRESH
    frames agree on the marker verdict at min_px, and hand back the
    LAST one — NEVER the first step at a fresh pose (entry 27's
    stale-state frame measured blob 0 where its settled neighbors
    measure 37/30/37). Pure python: step() and fetch() are injected
    — main() wires them to rep.orchestrator.step and the rgb
    annotator; --law-check, pytest and --probe wire synthetic
    sequences and frame dumps, so this law EXECUTES on the CPU
    (lesson 19, the TRANSFORM, now applied to render STATE; entry
    28's rhyme: the WITNESS measured the wrong axis — pixels never
    settle, only verdicts do). The marker measure is the SHIPPED
    pixel_audit law (centered chroma blob at the principal point),
    so convergence is decided on exactly the quantity pixel_audit
    and isaac_observations will later score. EVERY step is RECORDED
    {step, sha8, mad, blob_px, fresh} — the verdict's per-step
    evidence rides the ledger, so the next investigation is data,
    not assumption. on_step(n, arr) (optional) dumps each step's
    frame for --probe. THE DEAD-FEED LAW (entry 29, batch 192426):
    WARM_DEAD_FEED_READS CONSECUTIVE identical reads mean the feed
    itself DIED (measured: 30 identical all-zero reads — a render
    product that stopped writing, byte-identical even ACROSS render
    sessions); stepping a dead product further buys nothing. At the
    threshold the loop calls on_dead_feed() ONCE (max_rebuilds):
    True = the renderer recreated the product/annotator on the same
    camera prim — the chain restarts and a feed_rebuilt row rides
    the evidence; False or absent = the loop returns EARLY, named
    consecutive_identical_reads. The reason classifier counts the
    TRAILING identical run, not the whole-run count: a frozen tail
    is named for what it is (the 192426 rows blamed
    "verdict_never_agreed" while the verdict AGREED 30 times and
    the FEED had died). Returns (arr, steps_taken, converged, diag,
    reason): settled / verdict_never_agreed /
    consecutive_identical_reads / no_frame."""
    if min_px is None:
        raise ValueError("warm law needs the capture's min_px — the "
                         "verdict law is (marker blob >= min_px)")

    def marker_px(a):
        a = np.asarray(a)
        h, w = a.shape[0], a.shape[1]
        return int(pa.centered_marker(
            a, center=((w - 1) / 2.0, (h - 1) / 2.0))[0])

    prev = None
    prev_sha = None
    prev_blob = None
    arr = None
    steps = 0
    pairs = 0
    dead = 0                                # TRAILING identical reads
    rebuilds = 0
    diag = []
    for _ in range(max_steps):
        step()
        steps += 1
        raw = fetch()
        if raw is None:                      # a step with NO completed
            diag.append({"step": steps, "sha8": None, "mad": None,
                         "blob_px": None, "fresh": None,
                         "no_frame": True})  # frame breaks the chain:
            prev = prev_sha = prev_blob = None   # no agreement may
            arr = None                       # ride across a gap
            dead = 0
            continue
        arr = np.asarray(raw)
        mad = None
        if prev is not None and prev.shape == arr.shape:
            mad = float(np.abs(arr[..., :3].astype(np.int16)
                               - prev[..., :3].astype(np.int16)).mean())
        sha = hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()
        fresh = prev_sha is None or sha != prev_sha
        dead = 0 if fresh else dead + 1
        blob = marker_px(arr)
        diag.append({"step": steps, "sha8": sha[:8],
                     "mad": None if mad is None else round(mad, 4),
                     "blob_px": blob,
                     "fresh": None if prev_sha is None else bool(fresh)})
        if on_step is not None:
            on_step(steps, arr)
        # a PAIR counts only when it is FRESH (two hashes, two
        # observations) AND the verdict agrees — the pairs must be
        # CONSECUTIVE, so any break resets the run:
        if prev_sha is not None and fresh \
                and (blob >= min_px) == (prev_blob >= min_px):
            pairs += 1
            if pairs >= agree_pairs:
                return arr, steps, True, diag, "settled"
        else:
            pairs = 0
        # THE DEAD FEED (entry 29): the buffer is not moving — either
        # the renderer wakes the product once, or the loop stops LOUD
        # now instead of re-reading one dead buffer to the cap:
        if dead >= WARM_DEAD_FEED_READS:
            rebuilt = False
            if on_dead_feed is not None and rebuilds < max_rebuilds:
                rebuilds += 1
                try:
                    rebuilt = bool(on_dead_feed())
                except Exception as e:       # a broken recovery is a
                    print(f"  WARM_FEED_REBUILD_FAILED: {e}")   # loud
                    rebuilt = False          # fact, never silence
            if rebuilt:
                diag.append({"step": steps, "sha8": None, "mad": None,
                             "blob_px": None, "fresh": None,
                             "feed_rebuilt": True})
                prev = prev_sha = prev_blob = None
                pairs = 0
                dead = 0
                continue
            return arr, steps, False, diag, "consecutive_identical_reads"
        prev, prev_sha, prev_blob = arr, sha, blob
    if arr is None:
        reason = "no_frame"
    elif dead >= 2:
        reason = "consecutive_identical_reads"
    else:
        reason = "verdict_never_agreed"
    return arr, steps, False, diag, reason


def _ledger_header(man):
    """the render_convergence.jsonl header row: the law, its ACTUAL
    criterion (entry 28 replaced the retired raw-pixel tol with the
    shipped marker-verdict law + freshness), the numbers it runs with,
    and the manifest digest the plan rode."""
    return {"kind": "header", "law": "warm_to_convergence",
            "criterion": ("marker verdict (pixel_audit centered blob "
                          ">= min_px) agrees across consecutive FRESH "
                          "frames; identical consecutive reads never "
                          "count — a feed frozen that long is DEAD "
                          "(stopped writing), the renderer gets ONE "
                          "product rebuild, then the loop stops LOUD"),
            "agree_pairs": WARM_AGREE_PAIRS,
            "dead_feed_reads": WARM_DEAD_FEED_READS,
            "max_steps": WARM_MAX_STEPS, "digest": man["digest"]}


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
    the expected "law swap: 0 map prims hidden behind 2 cubes; 0
    planted cubes (no mesh to hide); 2 names unresolvable" print IS the
    honest in-memory stage: no map here, cubes only.
    A SECOND fixture (stage-b law, entry 8C) EXECUTES the empty-ground
    branch: world {usd: None, empty: True} + one planted_i occluder —
    the flat /Ground plane is defined, the planted slab gets its law
    cube and NO mesh-hide, and the edit law clears it at its own t."""
    from pxr import Usd, UsdGeom, UsdLux, UsdShade, Sdf, Gf
    stage = Usd.Stage.CreateInMemory()
    man = {
        "world": {"usd": "out/fixture/stage.usd",      # the shipped
                  "bounds_m": [-500.0, -500.0,         # manifest shape
                               500.0, 500.0]},          # always carries
                                                       # world; the
                                                       # fixture mirrors
                                                       # it (no empty ->
                                                       # NO ground plane)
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

    # ---- the EMPTY-GROUND fixture (stage-b law, entry 8C) -------------
    # a world with NO terrain assets declared must still build a TRUTHFUL
    # stage: a flat z=0 plane (World.empty IS a zero heightfield), the
    # scenario-declared planted slab as its law cube, and NOTHING else —
    # never the composed terrain USD the ledger never ran on. this is
    # pxr-only (no Kit, no GPU), so the stage SELECTION law is CPU-
    # verified here; what stays GPU-deferred is the camera actually
    # PAINTING this stage (render_product / warm law).
    stage2 = Usd.Stage.CreateInMemory()
    man2 = {
        "world": {"usd": None, "empty": True,
                  "bounds_m": [-500.0, -500.0, 500.0, 500.0]},
        "marker_material": {"color01": [0.85, 0.12, 0.10], "emissive": 6.0},
        "markers": [{"name": "crash_w", "size_m": 1.2,
                     "pos": (0.0, 0.0, 0.6)}],
        "occluders": [{"i": 0, "name": "planted_0", "planted": True,
                       "lo": (-10.0, -10.0, 0.0), "hi": (10.0, 10.0, 3.0)}],
        "edits": [{"t": 125.0, "boxes": [0]}],
    }
    oc2, rem2 = law_world(stage2, man2, UsdGeom, UsdLux,
                          UsdShade, Sdf, Gf)

    def fits2(path, lo, hi, eps=1e-6):         # corners measured on
        M = UsdGeom.Xformable(                 # the SECOND stage
            stage2.GetPrimAtPath(path)).GetLocalTransformation()
        p = [M.Transform(Gf.Vec3d(x, y, z))
             for x in (-0.5, 0.5) for y in (-0.5, 0.5)
             for z in (-0.5, 0.5)]
        mn = Gf.Vec3d(*[min(q[i] for q in p) for i in range(3)])
        mx = Gf.Vec3d(*[max(q[i] for q in p) for i in range(3)])
        return all(abs(mn[i] - lo[i]) <= eps and abs(mx[i] - hi[i]) <= eps
                   for i in range(3))

    def vis2(path):
        return str(UsdGeom.Imageable(stage2.GetPrimAtPath(path))
                   .GetVisibilityAttr().Get())

    gp = stage2.GetPrimAtPath("/Ground")
    say(gp.IsValid() and gp.GetTypeName() == "Plane",
        "empty-ground world: law_world DEFINES a flat /Ground Plane — "
        "no terrain USD is opened for a world that declared none")
    say(not stage.GetPrimAtPath("/Ground").IsValid(),
        "the usd-stage fixture gets NO ground plane — the plane is for "
        "empty worlds ONLY, the x1 stage path never grows a second ground")
    say(fits2("/Occluders/Box0000", (-10.0, -10.0, 0.0),
              (10.0, 10.0, 3.0)),
        "the PLANTED slab gets its law cube on its exact AABB — the "
        "one scenario-declared obstacle survives the empty-world path")
    say(0 in oc2 and rem2.get(0) == 125.0,
        "planted box rides oc_prims AND the edit law (removed_at from "
        "world_edits) — same currency as geom AABBs, no special case")
    law_visible(124.999, oc2, rem2, UsdGeom)
    say(vis2("/Occluders/Box0000") != "invisible",
        "planted slab STANDS before the shove")
    law_visible(125.0, oc2, rem2, UsdGeom)
    say(vis2("/Occluders/Box0000") == "invisible",
        "planted slab clears at the edit's OWN t — the clear law is "
        "one law for planted and geom boxes alike")

    # the capture warm law EXECUTED (CPU-side). ENTRY 28's probes are
    # the REAL 175638 failure modes, not the old raw-pixel story: the
    # frames carry the SHIPPED marker law itself (6x6 gray field; a
    # centered 2-px red square reads blob 2 == detected at min_px 2;
    # no square reads blob 0), so the guard runs the same function on
    # the same quantity the audit measures.
    MINPX = 2.0

    def fr(v, side=0):
        im = np.full((6, 6, 3), v, dtype=np.uint8)
        if side:
            im[2:2 + side, 2:2 + side] = (240, 40, 30)   # pixel_audit
        return im                                        # chroma law

    # (1) THE REGRESSION — the actual 175638 over-rejection: raw
    #     pixels NEVER agree (background alternates 100/110: mad
    #     8.89, 177x the retired 0.05 gate that refused 170/173 real
    #     captures) while the marker VERDICT is rock steady. The
    #     shipped law must CLOSE, on the axis the consumer judges.
    it = iter([fr(100, 2), fr(110, 2), fr(100, 2)])
    arrW, stW, cvW, dgW, whyW = warm_to_convergence(
        lambda: None, lambda: next(it), MINPX)
    say(cvW and stW == 3 and whyW == "settled"
        and all(d["blob_px"] == 2 for d in dgW)
        and all(d["mad"] is not None and d["mad"] > 0.05
                for d in dgW[1:]),
        "warm law (entry 28): raw pixels never settle (mad 8.89 >> the "
        "retired 0.05 gate) but the marker verdict does -> CONVERGED at "
        "3 frames — the 175638 over-rejection can never return")
    # (2) FRESHNESS: two byte-IDENTICAL consecutive fetches are ONE
    #     observation, not two (the signature of the only three
    #     "converged" rows the 175638 batch ever produced):
    it2 = iter([fr(70, 2)] * 2 + [fr(71, 2)])
    arrX, stX, cvX, dgX, whyX = warm_to_convergence(
        lambda: None, lambda: next(it2), MINPX, max_steps=3)
    say(not cvX and stX == 3 and whyX == "verdict_never_agreed"
        and dgX[1]["fresh"] is False and dgX[1]["sha8"] == dgX[0]["sha8"]
        and dgX[2]["fresh"] is True,
        "warm law: identical consecutive fetches never count as "
        "agreement (fresh=False, sha8 recorded) — a stale/async buffer "
        "can never certify itself, and the later fresh frames keep their "
        "own pair-count going")
    # (3) every read identical: named LOUD, never a false CONVERGED:
    it3 = iter([fr(70, 2)] * 3)
    arrY, stY, cvY, dgY, whyY = warm_to_convergence(
        lambda: None, lambda: next(it3), MINPX, max_steps=3)
    say(not cvY and whyY == "consecutive_identical_reads"
        and arrY is not None and int(arrY[2, 2, 0]) == 240,
        "warm law: a feed that repeats the SAME bytes at every step is "
        "NOT-CONVERGED with the reason NAMED (consecutive_identical_"
        "reads) and still ships its last frame")
    # (4) entry 27's defect SHAPE: a stale first read claims BLIND
    #     where the settled view says PRESENT:
    it4 = iter([fr(100, 0), fr(101, 2), fr(102, 2), fr(103, 2)])
    arrZ, stZ, cvZ, dgZ, whyZ = warm_to_convergence(
        lambda: None, lambda: next(it4), MINPX)
    say(cvZ and stZ == 4 and [d["blob_px"] for d in dgZ] == [0, 2, 2, 2]
        and int(arrZ[0, 0, 0]) == 103,
        "warm law: a stale FALSE-BLIND first frame never ships — the "
        "verdict disagreement keeps the loop alive until the shipped "
        "frame is the settled one (uav@246: blob 0 -> 37/30/37)")
    # (5) verdict oscillates forever: LOUD at the cap, last frame out:
    it5 = iter([fr(100, 0), fr(101, 2)] * WARM_MAX_STEPS)
    arrC, st5, cv5, dg5, why5 = warm_to_convergence(
        lambda: None, lambda: next(it5), MINPX)
    say(not cv5 and st5 == WARM_MAX_STEPS and why5 == "verdict_never_agreed"
        and len(dg5) == WARM_MAX_STEPS,
        "warm law: a view whose VERDICT never agrees says NOT-CONVERGED "
        "at the cap (never silent) with per-step rows recorded, and ships "
        "its LAST frame for the audit to re-measure")
    # (6) entry 29's EXACT 192426 failure shape — the render product
    #     DIED (real frame, then the all-zero never-written buffer
    #     forever). The old law spun to the cap and blamed the VERDICT
    #     (which agreed 30 times: blob 0 throughout); the shipped law
    #     stops at the dead-feed threshold and NAMED the feed:
    it6 = iter([fr(20, 0)] + [fr(0, 0)] * WARM_MAX_STEPS)
    arr6, st6, cv6, dg6, why6 = warm_to_convergence(
        lambda: None, lambda: next(it6), MINPX)
    say(not cv6 and why6 == "consecutive_identical_reads"
        and st6 == 2 + WARM_DEAD_FEED_READS and st6 < WARM_MAX_STEPS
        and sum(1 for d in dg6 if d["fresh"] is False)
        == WARM_DEAD_FEED_READS
        and all(d["blob_px"] == 0 for d in dg6) and arr6 is not None,
        "warm law (entry 29): a feed frozen on identical reads is NAMED "
        "for what died (the feed, not the verdict — 192426's rows read "
        "verdict_never_agreed while blob 0 agreed 30x) and stops EARLY "
        "at WARM_DEAD_FEED_READS, never 26 more reads of a dead buffer")
    # (7) the renderer WAKES the product once (main() recreates
    #     render_product + rgb annotator on the same camera prim): the
    #     capture LIVES, the wake rides the per-step evidence, and a
    #     rebuild that ALSO dies gets the LOUD refusal, never a loop:
    it7 = iter([fr(20, 0)] + [fr(0, 0)] * 5
               + [fr(101, 2), fr(102, 2), fr(103, 2)])
    calls7 = []
    arr7, st7, cv7, dg7, why7 = warm_to_convergence(
        lambda: None, lambda: next(it7), MINPX,
        on_dead_feed=lambda: (calls7.append(1), True)[1])
    say(cv7 and why7 == "settled" and st7 == 9 and len(calls7) == 1
        and any(d.get("feed_rebuilt") for d in dg7)
        and int(arr7[0, 0, 0]) == 103,
        "warm law: at a dead feed the renderer's ONE rebuild (new "
        "render product on the SAME camera prim) revives the capture — "
        "the wake attempt rides the ledger as feed_rebuilt and the "
        "shipped frame is the settled fresh one")
    it8 = iter([fr(20, 0)] + [fr(0, 0)] * (2 * WARM_DEAD_FEED_READS + 8))
    calls8 = []
    arr8, st8, cv8, dg8, why8 = warm_to_convergence(
        lambda: None, lambda: next(it8), MINPX,
        on_dead_feed=lambda: (calls8.append(1), True)[1])
    say(not cv8 and why8 == "consecutive_identical_reads"
        and len(calls8) == 1,
        "warm law: the rebuild budget is ONE — a product that dies "
        "AGAIN ends in the named refusal, never an infinite wake loop, "
        "never the silent cap")
    if fails:
        print(f"LAW_CHECK FAILED ({len(fails)}/22)")
        return 1
    print("LAW_CHECK_OK 22")
    return 0


def main() -> int:
    if "--law-check" in sys.argv:            # CPU guard BEFORE argparse:
        return _law_check()                  # no out_dir, no Kit touched
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--gui", action="store_true")
    ap.add_argument("--probe", action="store_true",
                    help="targeted GPU measurement (AUTHOR-RUN, like "
                         "everything here) of THREE representative "
                         "captures through the shipped warm law, EVERY "
                         "step dumped; writes ONLY out/render_probe_"
                         "<dir>/, never the pinned dir")
    ap.add_argument("--probe-capture", action="append", default=[],
                    metavar="AGENT/FRAME",
                    help="with --probe (entry 29): measure ONLY the "
                         "named capture(s) — the targeted single-"
                         "capture test, so one flaky capture never "
                         "owes a whole ten-dir batch again. A name "
                         "not in the manifest is a LOUD error")
    args = ap.parse_args()
    man_path = Path(args.out_dir) / "isaac_manifest.json"
    if not man_path.exists():
        print(f"no manifest at {man_path} — run: "
              f"python3 -I isaac/manifest.py {args.out_dir}")
        return 1
    man = json.loads(man_path.read_text())
    if not man["captures"]:
        # zero captures demanded — an honest NO-OP that EXITS 0. Entry
        # 28 fixed the old rc 1: the zero-capture control
        # out/x1_adaptive_live_cam2_blind_both renders EXACTLY what its
        # manifest demands (nothing) and was being reported as a failed
        # render in every batch summary because of this line. The
        # evidence-quality ledger still OPENS — header with ZERO rows:
        # "nothing had to converge" is a FACT a consumer can read, not
        # an absent sidecar misread as a pre-warm-law render.
        conv_fp = man_path.parent / "isaac" / "render_convergence.jsonl"
        conv_fp.parent.mkdir(parents=True, exist_ok=True)
        conv_fp.write_text(json.dumps(_ledger_header(man)) + "\n")
        print("manifest has zero captures; nothing to render — honest "
              "no-op (ledger header written, zero capture rows)")
        return 0

    from isaacsim import SimulationApp            # EULA gate: venv only
    app = SimulationApp({"headless": not args.gui})
    import omni.usd                               # the SESSION stage API
    from pxr import UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import omni.replicator.core as rep

    ctx = omni.usd.get_context()                  # NOT Usd.Stage.Open —
    if man["world"].get("usd"):                   # a disconnected stage
        if not ctx.open_stage(man["world"]["usd"]):
            print(f"open_stage failed: {man['world']['usd']}")
            app.close()
            return 1
    elif man["world"].get("empty"):
        ctx.new_stage()      # EMPTY-GROUND world (stage-b law: flat
        print("stage: empty session stage — ground plane rides "   # ground +
              "law_world (no map is depicted for a world that has none)")
    else:
        print("manifest world declares neither usd nor empty — refuse")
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

    cams, anns, ops, rps, sizes = {}, {}, {}, {}, {}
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
        rps[a], sizes[a] = rp, (res, res)   # entry 29: the warm law's
        # dead-feed recovery needs the handles to recreate a product.
    print(f"stage after build: {sum(1 for _ in stage.Traverse())} "
          "traversed prims")                                # vs "loaded"

    def put(agent, t, pose, aim):
        tr, ornt = ops[agent]
        tr.Set(Gf.Vec3f(*pose))                   # translate BEFORE orient
        ornt.Set(look_at_orient(aim[0] - pose[0], aim[1] - pose[1],
                                aim[2] - pose[2], Gf))

    def rebuild_product(agent):
        """entry 29's ONE wake attempt for a DEAD feed (see warm law):
        the 192426 ledger measured a render product that STOPPED
        WRITING (30 identical all-zero reads, byte-identical across
        three render sessions). Stepping it more cannot help; the
        product itself gets recreated — SAME camera prim, SAME pose
        (the USD ops live on the prim, untouched), SAME law_visible
        state — new render_product + fresh rgb annotator. Returns
        True only when the new handles are actually attached; a
        failure is printed LOUD and the warm law takes its honest
        refusal path."""
        try:
            old = rps.get(agent)
            if old is not None:
                try:
                    anns[agent].detach([old])
                except Exception:                 # the old handles may
                    pass                          # already be dead —
                try:                              # detaching a corpse
                    old.close()                   # must not mask the
                except Exception:                 # rebuild attempt
                    pass
            rp = rep.create.render_product(str(cams[agent].GetPath()),
                                           sizes[agent])
            ann = rep.AnnotatorRegistry.get_annotator("rgb")
            ann.attach([rp])
            anns[agent], rps[agent] = ann, rp
            print(f"  WARM_FEED_REBUILT {agent}: render product + rgb "
                  "annotator recreated on the same camera prim — the "
                  "warm law resumes on fresh handles")
            return True
        except Exception as e:
            print(f"  WARM_FEED_REBUILD_FAILED {agent}: {e} — the warm "
                  "law stops LOUD; the refusal chain owns the capture")
            return False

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

    if args.probe:
        # --probe: THE targeted GPU measurement of entry 28 — NOT
        # evidence. THREE representative captures (a blind control,
        # a rover positive, uav@246) stepped through the SHIPPED warm
        # law with EVERY step dumped: the step's frame PNG + the
        # per-step {sha8, mad, blob_px, fresh} row it measured. This
        # answers, on real bytes, the three open questions the
        # 175638 forensics could not: how many steps a fresh pose
        # needs before the VERDICT settles (is WARM_MAX_STEPS 32 the
        # right cap? the 30-step black-frame probe is the only prior
        # measurement), whether consecutive fetches are FRESH (two
        # equal sha8 = stale/async buffer — question 3 of the
        # investigation, now measured instead of assumed), and how
        # far blob_px wanders at a FIXED pose under RTX noise.
        # NOTHING is written into the pinned dir: probe frames and
        # rows land in out/render_probe_<dir>/ and the audit never
        # sees them. --probe-capture AGENT/FRAME (entry 29, the
        # author's order): measure ONE named capture — the 192426
        # dead-feed shape (rover_b/crash_w_t00243.00.png) gets a
        # targeted GPU test WITHOUT demanding a whole new batch.
        pdir = (Path(args.out_dir).parent
                / f"render_probe_{Path(args.out_dir).name}")
        pdir.mkdir(parents=True, exist_ok=True)
        picks = []
        if args.probe_capture:               # entry 29: TARGETED — the
            miss = []                        # author measures ONE named
            for spec in args.probe_capture:  # capture (agent/frame,
                ag, _, frm = spec.partition("/")
                want = next((c for c in man["captures"]
                             if c["agent"] == ag and c["frame"] == frm),
                            None)
                if want is None:
                    miss.append(spec)
                elif not any(want is q for q in picks):
                    picks.append(want)
            if miss:                         # a typoed name must not
                print(f"PROBE_ERROR not in the capture plan: "
                      f"{' '.join(miss)} — spell agent/frame exactly; "
                      "silent skipping would probe the wrong question")
                app.close()
                return 1
        else:
            for want in (
                    next((c for c in man["captures"]
                          if c["expect"] != "resolvable"), None),
                    next((c for c in man["captures"]
                          if c["expect"] == "resolvable"
                          and "rover" in c["agent"]), None),
                    next((c for c in man["captures"]
                          if c["expect"] == "resolvable"
                          and "uav" in c["agent"]
                          and abs(float(c["t"]) - 246.0) < 1e-9), None),
                    next((c for c in reversed(man["captures"])
                          if c["expect"] == "resolvable"
                          and "uav" in c["agent"]), None)):
                if want is not None and not any(want is q for q in picks):
                    picks.append(want)
        print(f"WARM_PROBE ({'TARGETED ' if args.probe_capture else ''}"
              f"{len(picks)} captures through the shipped "
              "warm law, every step dumped; no pinned-dir writes)")
        pf = open(pdir / "warm_probe.jsonl", "w")
        pf.write(json.dumps(_ledger_header(man)) + "\n")
        for c in picks:
            put(c["agent"], c["t"], c["pose"], c["aim_at"])
            law_visible(c["t"], oc_prims, removed_at, UsdGeom)

            def dump(i, a, c=c):
                fd = pdir / "frames" / c["agent"]
                fd.mkdir(parents=True, exist_ok=True)
                Image.fromarray(np.ascontiguousarray(
                    np.asarray(a)[..., :3])).save(
                    fd / f"step{i:02d}_{c['frame']}")

            arrP, wp, cvp, dgp, whyp = warm_to_convergence(
                rep.orchestrator.step,
                lambda a=c["agent"]: anns[a].get_data(do_array_copy=True),
                float(c["min_px"]), on_step=dump,
                on_dead_feed=lambda a=c["agent"]: rebuild_product(a))
            print(f"PROBE {c['agent']}/{c['frame']} expect={c['expect']} "
                  f"min_px={c['min_px']} steps={wp} "
                  f"{'CONV' if cvp else 'NOT-CONVERGED'} ({whyp})")
            for d in dgp:
                print(f"   step {d['step']:2d}  sha8={d['sha8']}  "
                      f"mad={d['mad']}  blob={d['blob_px']}  "
                      f"fresh={d['fresh']}")
            pf.write(json.dumps(
                {"kind": "probe", "agent": c["agent"],
                 "frame": c["frame"], "t": c["t"], "site": c["site"],
                 "min_px": c["min_px"], "steps": wp,
                 "converged": bool(cvp), "reason": whyp,
                 "measures": dgp}) + "\n")
            pf.flush()
        pf.close()
        print(f"WARM_PROBE_DONE ({len(picks)} captures; per-step frames "
              f"+ rows -> {pdir}; NOTHING written to {args.out_dir})")
        app.close()
        return 0

    fdir = man_path.parent / "isaac" / "frames"
    # the renderer's OWN evidence-quality ledger (entry 27, re-tooled
    # by entry 28): every capture's convergence state AND every step's
    # measurement, written AS the frames land, so a WARM_NOT_CONVERGED
    # frame can never downstream masquerade as a trustworthy positive
    # or negative observation — pixel_audit, isaac_observations,
    # live_seam and batch_check all REFUSE it explicitly, and the
    # next investigation reads measurements, not a bare flag.
    conv_fp = man_path.parent / "isaac" / "render_convergence.jsonl"
    conv_fp.parent.mkdir(parents=True, exist_ok=True)
    conv_f = open(conv_fp, "w")
    conv_f.write(json.dumps(_ledger_header(man)) + "\n")
    n = 0
    for c in man["captures"]:
        put(c["agent"], c["t"], c["pose"], c["aim_at"])
        law_visible(c["t"], oc_prims, removed_at,  # per capture: the frame
                    UsdGeom)                       # must hold its OWN t's
                                                   # world (edits included)
        arr, wsteps, conv, diag, why = warm_to_convergence(
            rep.orchestrator.step,                 # ONE CAPTURE = ONE
            lambda a=c["agent"]:                   # VIEW WHOSE VERDICT
                anns[a].get_data(do_array_copy=True),   # HAS SETTLED:
            float(c["min_px"]),                    # consecutive FRESH
            on_dead_feed=lambda a=c["agent"]:      # frames agree on a
                rebuild_product(a))                # DEAD feed gets ONE
                                                   # product rebuild —
                                                   # then the refusal
        if not conv:                               # frames agree on the
            print(f"  WARM_NOT_CONVERGED {c['agent']}/{c['frame']} after "
                  f"{wsteps} steps ({why}) — the LAST frame ships "
                  "anyway; the audit re-measures it, never trusts it")
        if any(d["fresh"] is False for d in diag):
            print(f"  WARN {c['agent']}/{c['frame']}: identical "
                  "consecutive fetches — buffer freshness questioned; "
                  "the per-step sha8 is in the ledger row")
        final_blob = diag[-1]["blob_px"] if diag else None
        if arr is not None:
            arr = np.asarray(arr)
            if arr.dtype != np.uint8:
                arr = np.clip(arr, 0, 255).astype(np.uint8)
            out = fdir / c["agent"] / c["frame"]
            out.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.ascontiguousarray(arr[..., :3])).save(out)
        conv_f.write(json.dumps(
            {"kind": "capture", "agent": c["agent"], "frame": c["frame"],
             "t": c["t"], "site": c["site"], "steps": wsteps,
             "converged": bool(conv), "reason": why,
             "min_px": float(c["min_px"]), "blob_px": final_blob,
             "measures": diag}) + "\n")
        conv_f.flush()
        n += 1
        print(f"frame {c['agent']}/{c['frame']}  t={c['t']:7.2f}  "
              f"{c['site']:<8} {c['expect']}  warm={wsteps}"
              f"{' CONV' if conv else ' NOT-CONVERGED'}"
              + (f" blob={final_blob}px" if final_blob is not None
                 else " (no frame fetched)"))
    conv_f.close()
    print(f"ISAAC_RENDER_DONE ({n} frames -> {fdir}) "
          f"manifest digest {man['digest'][:16]}…")
    app.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
