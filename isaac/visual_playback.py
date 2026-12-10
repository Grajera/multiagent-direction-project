"""isaac/visual_playback.py — LEVEL 2 PLAYBACK, MADE VISIBLE + PAUSABLE.

the user asked (2026-11-22): "I want to be able to watch our Isaac Sim
experiments in real time … A live 3D overview … camera views from the
individual agents … basic information showing which agent is acting,
what task it has, and who authorized it … pause, resume, and inspect …
an option to record." AND the honesty line, kept verbatim in this
file's every print: "We currently have a playback bridge, so start by
making that visible and interactive. Don't describe it as live agent
decision-making until the policies are actually running against Isaac
Sim observations."

so this file is LEVEL 2, and says so on screen. what it is:
    isaac/visual.sh out/<dir>  (AUTHOR-run, isaaclab venv, GUI window,
    strata-down; NEVER launched from chat — the EULA lives in
    visual.sh, the human's own launcher, same law as run.sh and
    offline_batch.sh.)
the headless batch mode for automated validation is the OTHER
execution mode and is untouched: isaac/offline_batch.sh. Both run
with no Claude and no local model anywhere in the loop.

what the window actually shows (and does NOT):
  * SEE: the SAME law's world the evidence frames were rendered into —
    stage open via the KIT SESSION stage (a Usd.Stage.Open'd stage is
    DISCONNECTED and Replicator/RTX cannot see it — baseline trap #2,
    inherited whole), markers + the trap-4 occluder SWAP + timed
    clears, every fleet body moving on the RECORDED positions.jsonl
    rows, and agent-pov cams looking ALONG THE MOTION (yaw is derived
    from motion — the ledgers hold no heading; the view shows where
    the agent WENT, and deliberately never re-stages a look at the
    marker: the marker-aim belongs to EVIDENCE frames, where the aim
    IS the claim).
  * SEE (HUD): t, mission clock, active faults, per agent mode +
    battery + last decision row, and the task chains: issuer tier,
    delivery, YES/NO, work start/done, plus the authority map IN
    FORCE at each decision's t (the run's own dumped map + declared
    grant windows — the same keys check.py scores). The HUD text is
    built by isaac/replay_law.py (CPU law) — overlay, console ticker
    and burned recording captions all print THAT text, one law.
  * DO NOT see: live decision-making. The brains decided headless
    BEFORE this window; the ledgers replay here. LEVEL 3 (isaac feeds
    observations, the agents decide) is NOT BUILT and nothing in this
    window pretends otherwise — the header line of every HUD render
    (including every recorded frame) shouts PLAYBACK.
  * NOT a validation instrument: the evidence frames + pixel_audit
    are the validation (isaac/offline_batch.sh -> batch_check.py).
    This window is for WATCHING.

the reuse law (no rebuild): the stage build is
render_playback.law_world / law_visible (SAME functions the offline
batch renderer runs — one stage law, not two pretending to match);
camera math is render_playback.look_at_orient + preview_material;
mission truth is isaac/replay_law.Mission. THIS file adds only the
window: viewport, input, overlay, bodies, recording.

the UI COMPAT law — learned the hard way, first real window run
2026-11-22: the app booted, the CPU preflight held, and the geometry
was RIGHT ("law swap: 778 map prims hidden behind 778 cubes; 0 names
unresolvable") — then the session died on API drift in the installed
Isaac Sim 6.2 build, not on any physics or story law. pinned here so
they never come back:
  * omni.ui 3.3.10: Label text is a PROPERTY (lab.text); the old
    model-attribute path does not exist in this build (that is the
    AttributeError that killed the first run). word_wrap is the
    documented kwarg.
  * omni.appwindow 1.2.2 dropped its module-level app-window getter
    and the per-window keyboard-interface pair. the law this build
    ships — pinned against the code NVIDIA ships IN this venv
    (isaacsim.robot.policy.examples interactive sample + isaaclab's
    own keyboard device) and against the stubs --ui-check reads:
    get_default_app_window().get_keyboard() +
    carb.input.acquire_input_interface().subscribe_to_keyboard_events().
    Event kinds are KEY_PRESS / KEY_REPEAT / KEY_RELEASE (the old
    pressed/released pair does NOT exist); KEY_REPEAT is autorepeat
    as its OWN kind, so ignoring it IS the autorepeat kill — the old
    held-set hack is gone.
  * ONE close call, owned by main(), on EVERY exit — clean end,
    refused preflight path, or a crash anywhere inside _session (the
    traceback prints, the GPU is released, the exit code is 1, and a
    crashed recording carries clean_exit:false in its meta — partial,
    never a claim). An exception must never strand the GPU while the
    author waits to put the model back.
  * the LIFECYCLE law, learned on the second real window (2026-11-22):
    this build's SimulationApp.update() returns None (pinned in the
    installed source — exts/isaacsim.simulation_app .../simulation_app.py,
    "def update(self) -> None"). The loop tested the TRUTHINESS of the
    update call — `not None` is True — so the loop died on the FIRST
    rendered frame: one HUD line, ~10 real s (startup + warmup),
    silent clean exit. The law now: the update call is a STATEMENT;
    the loop lives on app.is_running() alone; NOTHING auto-closes at
    the end of the
    timeline — the window stays open at the final frame until Q/Esc or
    the window X, and the console says so (ETA at start, a t-heartbeat
    while playing, PLAYBACK_ENDED with the wall clock, SESSION_ENDED
    naming the exit reason and whether playback COMPLETED or not).
    And the CLOCK honesty law: one frame's sim-time advance is capped
    at MAX_FRAME_DT real s x speed — the GUI's first-frame warmup can
    freeze the wall clock for ~10 s, and unrendered wall time must
    never buy playback time (that would teleport the whole mission
    past frames the viewer never saw).
  * the asset_converter / asset_importer startup ERRORS are NOT
    ours and NOT this window's: they sit in the PINNED offline-batch
    logs (2026-11-22, every gate OK) too. cause: this wheel's
    bundled libassimp wants libxml2.so.2, while the wheel and the
    system ship libxml2.so.16 — an NVIDIA packaging mismatch. the
    extension converts FBX/CAD/etc for import; we only ever open
    USD maps, so it is on NO playback path. per the author's law the
    system libraries are NOT touched without a decision — the noise
    stays, documented, harmless.

the STREAM law (--stream, added 2026-11-22 for the SSH case — the
author reaches the PhD box over SSH and can NEVER see a local window;
the NVIDIA Isaac Sim Streaming Client is the remote eyes):
  * we do NOT build a streaming path. the stack THIS install ships —
    omni.kit.livestream.app (+ .core + .webrtc, the kit-110 livestream
    10.x family) — gets ENABLED, and it captures the PRESENTED
    APPLICATION FRAMEBUFFER (PostPresentBuffer law, read from its
    shipped docs): the viewport (overhead + agent cams, C switches
    them) and the omni.ui HUD ride ONE picture for free — no second
    capture, nothing to drift. settings go into carb BEFORE enabling:
    its startup builds the server from
    exts/omni.kit.livestream.app/primaryStream/* (streamType=webrtc,
    signalPort 49100 TCP / streamPort 47998 UDP, both overridable; on
    a collision kit takes the next free port and says so in ITS log —
    we print the requested pair).
  * keyboard THROUGH the stream: the webrtc binary's InputHandler maps
    client keycodes to carb::input::KeyboardInput and injects them via
    carb.input — so this window subscribes DEVICE-AGNOSTIC
    (subscribe_to_input_events + a DeviceType.KEYBOARD filter) and the
    SAME bindings answer BOTH the local window and the streaming
    client. entry 9's app-window keyboard law stays as the fallback
    if that call ever drifts.
  * connection detection IS supported (proven by --stream-check): the
    webrtc plugin publishes the carb events omni.kit.livestream.
    client_connected / client_disconnected. Under --stream playback
    starts PAUSED and RESUMES at the first connect (SPACE also
    resumes; --stream-nowait opts out; a disconnect only PRINTS — the
    mission state stays, reconnecting just watches).
  * headless SSH honesty: the shipped SimulationApp adds --no-window
    when DISPLAY is absent, and an offscreen present is STILL a
    present — exactly what the ext captures. --stream changes NOTHING
    about the clock law, the loop law, or the ledgers: the story is
    the same story whether watched locally or over the wire.
  * if the ext cannot be enabled, the window says STREAM_UNAVAILABLE
    loudly and keeps playing LOCALLY — degraded, never silent.

the VIEW laws — learned from the FIRST STREAM SESSIONS
(2026-11-22: the client CONNECTED fine but "the rover cameras show
black screens, and the overhead camera doesn't give a useful view"):
  * EYE-BLACK cause, found by inspecting our own transforms (not the
    platform): each eye cam's translate is set to the SAME pose as
    the agent's BODY sphere — the camera sits AT the center of a
    single-sided sphere, and inside a closed surface with backface
    culling, RTX renders EXACTLY black. No terrain, clip or binding
    bug was needed — the window's own paint occluded the view. The
    law now (own_vis): in an agent's OWN eye view its own marker
    paint is hidden; every other marker stays. Markers are PAINT on
    the recorded rows — physics and the ledgers never see them.
  * OVERHEAD framing: fit THE ACTION (every recorded agent position
    + every marker), not the stage's ±500 m bounds — on x1 the action
    cluster is ~350 m inside a 1000 m map, so bounds-centered
    overhead showed mostly empty terrain with the mission in one
    corner. The overhead cam gets an explicit 24 mm / 24 mm aperture
    (square, 53°) and a computed fit height over the action box.
  * FOLLOW: F cycles the overhead cam into tracking one agent
    (overhead -> rover_a -> ... -> off) — the overhead Xform ops are
    already scripted, so follow is a Set() per frame on the SAME
    ops C/set_view already drive. No new camera framework.
  * SEEING WHO: every agent a DISTINCT palette color (the first
    sessions painted both rovers the same green), each with a yaw
    CONE (apex points where the ledgers say it faces) and a ground
    RING — readable from overhead. The startup console prints the
    color legend next to the agent list.
  * SEEING THE CRASH SITE + the shove: a green beacon column at each
    task site (round three muted it from a 90 m emissive-6.0 pillar
    to 60 m / emissive 2.5 / opacity 0.40 — the author's close-ups
    were washing out in the glow the pillar itself cast)
    column at every task site (from the scenario's own task_cap
    sites — crash_w on x1), and THE EDIT BOXES specifically painted
    amber among the grey law rocks: the pile is findable, and its
    disappearance at the ledger's t is the observable moment (the
    loop also prints one [edit] line per cleared box-time). All of
    it is window-side paint: law_world, the evidence renders and the
    pinned digests are UNTOUCHED.
  * the TRANSFORM-CONSTRUCTION law, learned when the SECOND stream
    session (2026-11-22) died at apply()'s FIRST frame with
    "Boost.Python.ArgumentError: Quatf.__init__(Quatf, Vec3d, float)":
    I had written the cone heading as an axis-angle Gf.Quatf — a
    constructor these bindings DO NOT HAVE. Two traps, both measured
    against the installed pxr instead of trusted from memory: the
    axis-angle tool here is Gf.Rotation(axis, DEGREES) (the yaw
    stream is already degrees — no radians conversion anywhere), and
    Rotation.GetQuaternion() returns the DOUBLE quaternion that
    UsdGeom's orient op REJECTS ("expected 'GfQuatf'"), so
    cone_orient() converts explicitly to Gf.Quatf. Every OTHER new
    transform (camera optics + clip ranges, marker prims, the
    materials, visibility ops) was probed the same way and is clean.
    That probe is now a GATE: --gfx-check (venv python, pxr only, NO
    Isaac launch, runs with strata UP) CONSTRUCTS all of them on an
    in-memory Usd stage — so the next author session is never the
    place an API typo is found.

input (printed at startup): SPACE pause/resume · C next camera
(overhead -> each agent's eyes) · F follow (overhead tracks an agent)
· TAB cycle the FOCUS agent (the knowledge panel prints on switch) ·
V clean view (hide the overlay; burned recording captions still carry
the PLAYBACK line — the honesty law is unaffected) ·
, / . step one ledger row back/fwd ·
[ / ] jump -10/+10 sim s · - / = half / double speed · R toggle
recording (burned HUD captions, PNG sequence + events sidecar) ·
I inspect (state dump + the focus agent's knowledge panel now) ·
L mission log to t (merged feed) ·
M RESEARCH MODE (entry 20): the overlay text becomes the FOCUS agent's
labeled research card — id/type, policy (honestly: rule-based brains,
no model to version), current goal/task/action and the RECORDED next
decision labeled a ledger future, authority + order sources,
observations with fix ages/grades, the candidates+reason the seventh
ledger recorded (UNKNOWN if the run was never instrumented), energy
billed/left, tx/rx/drops with MEASURED bytes, partners/links/measured
latency, recent events; every line cites a row or says UNKNOWN (law:
src/observe.py research_card via replay_law — the window only paints).
V clean view hides the overlay entirely (the clean CAMERA mode the
author asked for); M is the detailed RESEARCH mode; the mission HUD is
the default between them.
Q quit. The viewport is an ordinary
isaac viewport: drag to orbit / wheel zoom while paused or playing.

recording: PNG sequence + burned caption per frame ->
<out>/isaac/visual_recording/<stamp>/ + meta.json (digest of the
manifest it replayed, args, frame count, stage_lighting mode, and the
EXACT encode command) + events.jsonl (every frame row carries BOTH
clocks: sim t AND the wall time it was really captured — the encoder's
honest evidence that frames ride the viewer's tempo, not the world's).
THE PLAYABLE VIDEO IS AN OFFLINE STEP: isaac/encode_video.py packs the
stills into H.264 mp4 + a frame->sim-time sidecar on CPU, strata up —
the 2026-11-24 session finally proved that end to end after the author
asked, twice, why there was no mp4. Event screenshots (entry 20, made
useful 2026-11-24): ONE shot per crossing batch from the EVENT AGENT'S
own eye cam when it has one (raw view — never re-aimed), twins sharing
the picture with their own sidecar rows, names carrying agent + camera
+ sim t + event. Entry 24: every event STILL also burns a BOTTOM
callout band carrying the RECORDED event text (isaac/presentation.
event_callout — key_events text only, never invented agent reasoning):
a screenshot then explains itself — what happened, when the ledger
row says, at which instant. The top caption band + bottom callout
band leave the CAMERA CENTER clear (the author's readability law).
--present-light N adds a labeled dome light in the
WINDOW ONLY as a readable presentation aid (0 = RAW, the map's own
sun+dome — measured: even the pinned evidence blind controls are luma
4-13 in shadow; dark agent POVs are the WORLD, not an exposure bug).
A frame is only saved after rep.orchestrator.step() filled its rgb
annotator (Replicator 1.13 law, inherited: app.update() never fills
get_data).

ASSET 8W (author brief 2026-12-06, the verdict on the 8V video:
"jittery, confusing cuts, robots too small") — --follow-agent AGENT
--follow-interval T0:T1 [--follow-dt 0.25] is an OPT-IN CONTINUOUS
HOVER-FOLLOW camera, and it is the ONLY recorded view in that mode:
the event-cut plan (segment_plan, wide/site/follow CUTS, the wide
fallback) is NOT built there. ONE camera (/PlaybackCams/follow, the
8N MEDIUM-distance follow optics), ONE subject, ONE path over the
interval at a fixed sim grid (the 8T grid law — count known before
the loop). The whole track is computed BEFORE the first render by
isaac/follow_law.hover_track: the lens hovers above-and-behind the
EMA of the RECORDED motion bearing at an aperture-solved standoff
(diag_law.solve_d0, shared with the event-cut law), and EVERY
candidate passes the SAME six shipped 8N checks (frustum / clip /
follow band 26-42% — "too small" cannot return / centered /
cam_clear / 9-ray rayset over the stage scan + 2 m terrain).
Smoothing moves the CAMERA only; the robot rides pose_at rows at
exactly the grid times (nearest row, never interpolated, never a
sample between them), and every check runs against the REAL box.
If ANY tick has no full-pass candidate the session prints FOLLOW
PATH REFUSED with the failed check names + actual blocker paths and
exits 1 BEFORE rendering — NO silent wide overview (the brief's
explicit-report law; a distant fallback simply does not exist in
this mode). Burned text is minimal (cine_law.hover_hud: honesty
line + controller note, agent, sim t — nothing else); follow_track.
.jsonl rides the recording with every placement row, and meta.json
names the mode + its laws. The interval must touch the mission span
and the agent must be in the manifest — refused before the GPU.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
import cine_law                        # noqa: E402  entry 41b CPU law:
                                        # review-camera segments + the
                                        # minimal mission HUD + tag
                                        # projection (stdlib+PIL only)
import diag_law                        # noqa: E402  entry 41c CPU law:
                                        # the five diagnostic stills
                                        # (the author's pre-final-video
                                        # gate) — shot selection from
                                        # the SAME event plan, framing
                                        # / clip / occlusion / report
                                        # laws (stdlib only)
import follow_law                      # noqa: E402  ASSET 8W CPU law:
                                        # the hover-follow CONTINUOUS
                                        # camera — one subject, one
                                        # path, no event cuts; the
                                        # shipped 8N checks decide every
                                        # tick; no usable path = a
                                        # LOUD refusal, never a
                                        # distant fallback (stdlib only)
import presentation                    # noqa: E402  entry 24 text laws:
                                        # event_callout only for the shot
                                        # band (PIL+stdlib, venv-safe)
import replay_law                      # noqa: E402  CPU law — no pxr, safe anywhere
import render_playback as rpmod        # noqa: E402  THE stage law, reused whole
import manifest as manmod              # noqa: E402  the loader mirror
                                       # (_world_and_stage) reused whole:
                                       # the --cine world law is the ONE
                                       # function that built the manifest
# (render_playback's module level is stdlib+numpy+PIL only — its pxr/omni/
# isaacsim imports live inside ITS main(), so importing it here keeps this
# file importable by system python3 too; the reuse is therefore pinned, not
# promised.)

HONEST = ("*** PLAYBACK (level 2) — decisions were made headless BEFORE "
          "this window; the agents in THIS window are NOT deciding in "
          "isaac. level 3 (isaac feeds observations) is NOT BUILT. ***")

BODY_COLOR = {"c2": ((0.55, 0.55, 0.60), "grey"),
              "uav": ((0.20, 0.70, 0.90), "cyan")}
# DISTINCT palette per agent — the first stream sessions painted BOTH
# rovers the same green ("are they the same robot?"). Names ride the
# startup legend so the console can answer "which color is rover_a".
AGENT_PALETTE = [((0.90, 0.75, 0.20), "gold"), ((0.35, 0.75, 0.35), "green"),
                 ((0.70, 0.45, 0.75), "violet"), ((0.60, 0.70, 0.30), "olive")]


def agent_colors(mission):
    """ONE color law for the window (console legend + the paint agree)."""
    out, pi = {}, 0
    for a in mission.agents():
        kind = mission.scen["fleet"][a].get("kind", "scripted")
        if kind in BODY_COLOR:
            out[a] = BODY_COLOR[kind]
        else:
            out[a] = AGENT_PALETTE[pi % len(AGENT_PALETTE)]
            pi += 1
    return out


def cone_orient(yaw_deg, Gf):
    """heading quaternion for the cone markers (apex axis = USD +Z).

    THE INSTALLED-BINDING LAW, proven by --gfx-check (this is the call
    that crashed the 2026-11-22 stream session at apply()'s FIRST
    frame): these python bindings have NO Gf.Quatf(axis, angle) ctor
    (Boost.Python.ArgumentError), the shipped axis-angle tool is
    Gf.Rotation(axis, DEGREES) — and Rotation.GetQuaternion() returns
    the DOUBLE quaternion, which UsdGeom's orient op REJECTS
    ("expected 'GfQuatf'"), so convert via Quatf(real, Vec3f(imag)).
    pxr's Rotation operator* applies the LEFT rotation first to a
    vector (VERIFIED, not assumed): Ry(+90) takes the cone's +Z to
    +X, then Rz(yaw_deg) puts it on the derived heading — checked at
    yaw 0/90/137.5/-60 against (cos, sin, 0) in --gfx-check. The yaw
    arrives in DEGREES (manifest._yaw_stream law), exactly as
    Gf.Rotation wants — no math.radians here; the eye cams consume
    the SAME yaw stream through look_at_orient's own trig."""
    rot = (Gf.Rotation(Gf.Vec3d(0, 1, 0), 90.0)
           * Gf.Rotation(Gf.Vec3d(0, 0, 1), float(yaw_deg)))
    q = rot.GetQuaternion()
    return Gf.Quatf(q.GetReal(), Gf.Vec3f(*q.GetImaginary()))


def heading_orient(yaw_deg, Gf):
    """UPRIGHT heading spin for the COMPOUND --cine robot bodies
    (entry 41c CORRECTION to entry 41b's body law, caught by
    --gfx-check item 8 EXECUTING the bound math against the
    installed build before any --cine pixel ever existed): a robot's
    local +Z is UP and its children (cabin over chassis, mast over
    shelter) sit on that axis — only a spin about the WORLD Z axis
    may drive the heading, or cone_orient's +Z->heading quaternion
    TOPPLES the body (measured: with cone_orient the rotor's local
    z=0.45 lands ~1.6 m BELOW the body origin; a rover on its side
    in the final video is exactly what the author's ChatGPT
    inspection would reject, and it would have cost a GPU session
    plus a re-render to find it there). The MARKER cone keeps
    cone_orient — its apex IS local +Z, pointing it AT the heading
    is the whole point — and the compound body's nose child carries
    its OWN local Ry(90) orient to bring its apex onto body-local
    +X; the body's Rz(yaw) then carries nose and blade onto the
    derived heading while everything stays upright."""
    q = Gf.Rotation(Gf.Vec3d(0, 0, 1), float(yaw_deg)).GetQuaternion()
    return Gf.Quatf(q.GetReal(), Gf.Vec3f(*q.GetImaginary()))


_GEOM_TYPES = ("Cube", "Cylinder", "Cone", "Sphere")


def measured_world_aabb(stage, cache, path, UsdGeom, Gf, tcode):
    """entry 41c — THE honest bounding-box measurement, and the two
    traps --gfx-check item 8 found by EXECUTION against the
    installed build (before any --cine pixel existed):
      * BBoxCache.ComputeWorldBound called on a CHILD GEOMETRY prim
        returns its LOCAL range — the prim's own xformOps and every
        ancestor's NOT applied — while the same call on an Xform
        group composes the whole subtree. ONE call, TWO behaviors:
        the trap that would have had --diag measure a law cube at
        (±0.5,±0.5,±0.5) and call it the crash site's bounding box.
      * GfBBox3D has NO IsValid() in this build — an empty result is
        an INVERTED range (min > max), and that test is the honest
        emptiness check.
    The one path that is honest for EVERY prim: ComputeLocalBound
    (geometry attrs) × ComputeLocalToWorldTransform (probed to
    include the prim's own ops AND all ancestors), corners composed
    row-VECTOR (p' = p * M — the convention the matrix mirror law
    proves dead-center in --gfx-check item 9). The result is the
    ALIGNED box over the 8 transformed corners — an over-
    approximation of a rotated box, honest for framing (a subject
    that fits inside it only fits harder in reality). Returns
    (lo, hi, found_paths) / (None, None, []) — a phantom prim can
    never contribute to a subject box. --gfx-check item 8 EXECUTES
    this helper's exact call sequence; --diag calls THIS function."""
    lo, hi, found = [1e18] * 3, [-1e18] * 3, []
    root = stage.GetPrimAtPath(path)
    if not root.IsValid():
        return None, None, []
    stack = [root]
    while stack:
        pr = stack.pop()
        stack.extend(pr.GetChildren())
        if pr.GetTypeName() not in _GEOM_TYPES:
            continue                          # Xform groups compose
                                              # through their leaves
        r = cache.ComputeLocalBound(pr).GetRange()
        mn, mx = r.GetMin(), r.GetMax()
        if not (mx[0] > mn[0] and mx[1] > mn[1] and mx[2] > mn[2]):
            continue                          # inverted = empty
        M = UsdGeom.Xformable(pr).ComputeLocalToWorldTransform(tcode)
        for x in (mn[0], mx[0]):
            for y in (mn[1], mx[1]):
                for z in (mn[2], mx[2]):
                    # (probed against THIS build: Gf.Vec3d * Gf.Matrix4d
                    # does NOT exist and NEITHER operand order accepts
                    # Vec3d — the only supported product is
                    # Gf.Vec4d * Matrix4d (row-vector), which returns
                    # the exact hand-computed world point: rotor local
                    # origin -> (72.85,253.71,40.45) under body
                    # (75,253,40)+Rz(116.6 deg). The ctor law stays
                    # honest: installed shapes are probed, not typed
                    # from memory.)
                    w = Gf.Vec4d(x, y, z, 1.0) * M
                    for k in range(3):
                        lo[k] = min(lo[k], float(w[k]))
                        hi[k] = max(hi[k], float(w[k]))
        found.append(str(pr.GetPath()))
    return (None, None, []) if not found else (lo, hi, found)


def _safe(s):
    """filenames the author can actually grep: partition events name a
    COMPONENT LIST ("['c2', 'uav'],['rover_b']") — brackets, quotes and
    spaces in a filename are a grep trap. Anything not [A-Za-z0-9._-]
    collapses to _ (c2_uav_rover_b), never dropped: WHO is in the name
    must survive the rewrite."""
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")


def own_vis(marker_prims, UsdGeom, hide_for):
    """THE eye-black fix: an agent's own marker paint (sphere/cone/
    ring) is hidden in ITS OWN eye view. The camera sits at the body
    center; a single-sided sphere from the INSIDE renders exactly
    black (backface culling) — that, not terrain or clips, is what
    made every rover view a black screen in the first stream
    sessions. Every OTHER agent's markers always stay visible."""
    for a, prims in marker_prims.items():
        for pr in prims:
            img = UsdGeom.Imageable(pr)
            if a == hide_for:
                img.MakeInvisible()
            else:
                img.MakeVisible()

# keys the window binds — _ui_check asserts every one EXISTS in the
# installed build's KeyboardInput enum, so a key that silently stopped
# existing (or an enum rename) is caught CPU-side.
BOUND_KEYS = ("SPACE", "C", "F", "TAB", "V", "COMMA", "PERIOD",
              "LEFT_BRACKET", "RIGHT_BRACKET", "MINUS", "EQUAL", "R",
              "I", "L", "M", "Q",
              "ESCAPE")

# --stream rides the stack THIS 6.2 install ships (--stream-check
# proves the names below EXIST in it): the app ext OWNS the framebuffer
# capture, the webrtc ext publishes the connect/disconnect carb events.
LIVESTREAM_EXT = "omni.kit.livestream.app"
STREAM_CONNECTED = "omni.kit.livestream.client_connected"
STREAM_DISCONNECTED = "omni.kit.livestream.client_disconnected"

# the clock honesty law: at most this many REAL seconds may buy playback
# time in ONE frame (x speed). the GUI's first update of the app warms
# up RTX for seconds on end — unclamped, a 10 s freeze at 40x would
# teleport a 400 s mission to its end in ONE iteration, past every
# frame the viewer never saw. (second real window, 2026-11-22.)
MAX_FRAME_DT = 0.5


def _caption(lines):
    """first 4 HUD lines, burned top-left of every RECORDED frame — so
    a clip can never be mistaken for live control even offline."""
    return [ln[:110] for ln in lines[:4]]


_CAP_FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf")


def _cap_font(size):
    for p in _CAP_FONTS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    try:                       # Pillow >= 10.1: scalable built-in
        return ImageFont.load_default(size=size)
    except TypeError:          # older Pillow: the bitmap default
        return ImageFont.load_default()


def _burn_caption(im, cap):
    """THE burned-caption law, ONE helper called by BOTH capture paths.
    the 2026-11-24 GPU session owned the flaw: a PIL default bitmap
    font at fixed 16 px on a 640 px frame put the 108-char honesty
    line off the edge in unreadable 6 px glyphs ("tiny yellow text
    crowded into the upper-left corner"). The law now: size scales
    with the frame (width // 40), and any line too wide for the frame
    WRAPS to extra display rows — a caption that runs off-frame is a
    caption the viewer never sees, and the PLAYBACK line is exactly
    the line that must never be clipped. The 4-row CAPTION LAW above
    is unchanged (first 4 HUD lines, 110 cols) — only its RENDERING
    got readable."""
    size = max(12, im.width // 40)
    font = _cap_font(size)
    pad, lh = 6, size + 5
    maxw = im.width - 2 * pad
    rows = []
    for ln in cap:
        cur = ""
        for word in ln.split(" "):
            trial = (cur + " " + word).strip()
            if font.getlength(trial) > maxw and cur:
                rows.append(cur)
                cur = word
            else:
                cur = trial
        rows.append(cur)
    rows = rows[:6]                       # bounded band, honest law intact
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, len(rows) * lh + 2 * pad], fill=(0, 0, 0))
    for i, ln in enumerate(rows):
        d.text((pad, pad + i * lh), ln, fill=(255, 235, 80), font=font)


def _burn_callout(im, lines):
    """entry 24 — the event shot's BOTTOM band: the RECORDED event
    text (presentation.event_callout law), sized like the caption
    helper, wrapped, max 3 rows, painted over a black band at the
    BOTTOM edge. The top band carries the caption; the bottom carries
    the callout — the camera CENTER (where the marker projects, where
    a discovery is) stays uncovered: text belongs at the edges, the
    picture belongs in the middle. The window adds ZERO facts here:
    every word traces to a ledger row via key_events."""
    if not lines:
        return
    size = max(12, im.width // 45)
    font = _cap_font(size)
    pad, lh = 6, size + 5
    maxw = im.width - 2 * pad
    rows = []
    for ln in lines:
        cur = ""
        for word in ln.split(" "):
            trial = (cur + " " + word).strip()
            if font.getlength(trial) > maxw and cur:
                rows.append(cur)
                cur = word
            else:
                cur = trial
        rows.append(cur)
    rows = rows[:3]                       # SHORT by law: the explanation
    #                                         belongs to the index/card,
    #                                         the still gets ONE moment
    band = len(rows) * lh + 2 * pad
    d = ImageDraw.Draw(im)
    d.rectangle([0, im.height - band, im.width, im.height], fill=(0, 0, 0))
    for i, ln in enumerate(rows):
        d.text((pad, im.height - band + pad + i * lh), ln,
               fill=(150, 230, 150), font=font)


# ---- entry 41b/41c ONE part-NAME law, shared by the builder below,
# --diag's association check and --gfx-check's executed probe. THE
# BUG this replaces: the 41b block interpolated the LOOP COORDS into
# prim names — "rotor_" joined with sx,sy -> "rotor_-1.6_-1.6" — and
# in SdfPath
# a '.' is a SEPARATOR while a segment may not START with '-' or a
# digit, so pxr SILENTLY collapsed the path to EMPTY and the author's
# 2026-12-01 GPU window died at Define with 'Path must be an absolute
# path: <>' (out/e41c_diag_window_20261201_215934/visual_diag.log).
# NAMES are identifiers; geometry rides the xform ops (the rename fix
# kept 41b's rotor positions byte-identical — ROUND THREE then CHANGED
# the geometry on purpose: the author saw a "simple blue disk", so the
# discs grew to r1.35 at +-1.8 (brief item: recognizable quadrotor
# arms/rotors). NAME law unmoved; size law moved WITH the brief, and
# --gfx-check re-MEASURED the built bodies against CINE_NOMINAL_BOX
# after the growth — a grown body inside an un-grown nominal box would
# have framed a box the geometry does not have).
# If a builder literal and this tuple ever drift, --gfx-check item 11
# BUILDS the production bodies and asserts children == these names,
# so the drift FAILS the CPU preflight: the check runs ON the
# production path, not on a lookalike fixture.
CINE_ROTORS = ("rotor_0", "rotor_1", "rotor_2", "rotor_3")
CINE_ROTOR_XY = ((-1.8, -1.8), (-1.8, 1.8),      # ROUND THREE (the
                 (1.8, -1.8), (1.8, 1.8))         # author saw a
#                                                 # "simple blue disk":
CINE_ROTOR_R = 1.35                              # discs r1.35 at +-1.8,
                                                 # 4.3 m tip-to-tip)
CINE_WHEELS = ("wheel_0", "wheel_1", "wheel_2", "wheel_3")
CINE_WHEEL_XY = ((-1.35, -1.5), (-1.35, 1.5),    # index names again —
                 (1.35, -1.5), (1.35, 1.5))       # geometry on the ops,
                                                 # NEVER coords in a
                                                 # prim NAME (the 41b
                                                 # empty-path crash law)
# The brief (2026-12-02): "camera rover with wheels and a visible
# camera; push/pull rover with wheels and a front blade". The tools
# are NOT decoration chosen per shot — they ride the FLEET LEDGER via
# diag_law.ground_tag (isaac_eye -> eye rover -> mast+cam_head;
# work_action -> push rover -> blade), so the paint law, the camera
# nominal box, _diag's association check and --gfx-check cannot
# drift from WHO the rows say each rover is.
CINE_GROUND_BASE = ("chassis", "cabin") + CINE_WHEELS
CINE_GROUND_TOOLS = {"push": ("blade",),
                     "eye": ("mast", "cam_head")}
CINE_PARTS = {"uav": ("body", "arm_x", "arm_y", "nose", "gimbal")
              + CINE_ROTORS,
              "c2": ("shelter", "mast")}


def ground_parts(tag):
    """ONE expected-children law for ground rovers (kind "rover"):
    base + role tools. The builder Defines exactly these, _diag's
    association expects ground_parts(ground_tag(fleet entry)), and
    --gfx-check builds BOTH roles and asserts children == this for
    each — one constant chain, no per-site hand-lists (the 23:17
    crash was a hand-listed name that existed nowhere; PRESENT-1 was
    a claim in code absent from the output; this is the 3-D pair of
    teeth against both)."""
    return CINE_GROUND_BASE + tuple(CINE_GROUND_TOOLS.get(tag, ()))


def wheel_orient(Gf):
    """wheel axle law: a USD Cylinder's axis is local +Z; a rover's
    wheels turn about local Y, so the prim carries ONE Rx(+90) orient
    (its own, NOT heading_orient — the heading spin belongs to the
    body Xform above it, and a wheel that inherits cone_orient's
    +Z->heading law lies on its side). Same installed-binding path
    as cone_orient: Gf.Rotation(axis, DEGREES) then
    Quatf(real, Vec3f(imag)) — the double quaternion is REJECTED by
    the orient op (entry 41c, measured). --gfx-check item 12
    EXECUTES the built wheel's transformed AABB (thin in Y, round in
    X/Z) so the axle law is pinned by measurement, not comment."""
    q = Gf.Rotation(Gf.Vec3d(1, 0, 0), 90.0).GetQuaternion()
    return Gf.Quatf(q.GetReal(), Gf.Vec3f(*q.GetImaginary()))


def ground_ring(stage, a, mat, UsdGeom, UsdShade):
    """the overhead-readable ring, OUTSIDE the heading Xform (a ring
    does not yaw). entry 41c post-mortem: moved from a _session closure
    to module level so the production body builder AND --gfx-check call
    the SAME function — the 41b gfx fixture named a plain "rotor", so
    the production naming was NEVER executed anywhere before the
    author's window paid a GPU session for it (a check must run on the
    production path or it certifies a fiction)."""
    ring = UsdGeom.Cylinder.Define(stage, f"/PlaybackAgents/{a}_ring")
    ring.GetRadiusAttr().Set(4.5)
    ring.GetHeightAttr().Set(0.4)
    UsdShade.MaterialBindingAPI.Apply(ring.GetPrim()).Bind(mat)
    return ring.GetPrim(), UsdGeom.Xformable(ring).AddTranslateOp()


def build_cine_bodies(stage, agents, kinds, colors, rpmod,
                      UsdGeom, UsdShade, Sdf, Gf, tools=None):
    """entry 41b's --cine RECOGNIZABLE BODIES, extracted into ONE
    production function. WHY (the author's failed 2026-12-01 window):
    the in-line version of this block died at its FIRST rotor Define —
    a float-interpolated prim name collapsed to the empty SdfPath and
    Isaac raised 'Path must be an absolute path: <>' before ONE
    diagnostic still existed. The design law of the block is UNCHANGED
    — no asset download, no robotics modeling: simple GEOMETRIC robots
    at real scale, each on ONE heading Xform so the shape turns with
    the derived yaw the eye cams already ride (visible heading), plus
    the existing ring for overhead reads and the name tag burned by
    the projection law. still PAINT only: positions.jsonl drives every
    part; physics, the ledgers and the evidence path never see them
    (the window-side law from entry 12 stays whole). Returns (ops,
    mops, marker_prims) exactly as _session's driver consumes them —
    and --gfx-check CALLS this function on an in-memory stage with the
    installed pxr, so production naming AND landing execute at CPU
    preflight, strata up, at ZERO GPU cost.

    ROUND THREE (the author's 2026-12-02 pixel review): the uav grew a
    gimbal sphere under the nose and wider arm/rotor discs (the "blue
    disk" at 15% fill read as nothing recognizable); ground rovers got
    REAL WHEELS (cylinders on the axle law) and their TOOL per the
    fleet ledger: blade for the push rover, mast+cam_head for the eye
    rover — CINE_GROUND_TOOLS via tools= (a->ground_tag). AND a dead
    center bug the executed AABB gate caught: box_part listed
    [scale, translate] under a comment claiming that composes "scaled
    first, then offset" — the OPPOSITE of the T*R*S law --gfx-check
    item 8 measured in 41c. The offset got scaled: the 41b chassis
    floated 0.42 m over its origin and the cabin sank into it. No
    pixel had ever shown a correctly-placed rover; the landing is now
    pinned by measurement (built world-AABB vs the nominal box,
    +-0.25 m, EXECUTED) in the same preflight that names the parts."""
    ops, mops, marker_prims = {}, {}, {}
    dark = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                  "/PlaybackAgents/Mat_rotors",
                                  (0.15, 0.15, 0.17))
    # ROUND THREE materials law: the author convicted "excessive
    # emissive/glowing materials". preview_material's default is
    # emissive 0.0 — NOTHING here opts out of it any more. tool
    # orange and dark slate are diffuse colors (the blade reads as a
    # TOOL because of shape + hue, never because it shines).
    toolm = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                   "/PlaybackAgents/Mat_tool",
                                   (0.72, 0.33, 0.10))
    cabinm = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                    "/PlaybackAgents/Mat_cabin",
                                    (0.30, 0.32, 0.38))

    def _legal(path):
        """the crash law, applied AT the call: an ill-formed segment
        does not error at the f-string — pxr collapses it to the EMPTY
        path and Define dies several frames away from the cause, so
        the guard names the LAW where the path is built."""
        badp = diag_law.illegal_path_segments(path)
        if badp:
            raise ValueError(
                f"ILL-FORMED prim path {path!r}: segments {badp} "
                "violate SdfPath rules ('.' is a separator; a segment "
                "may not start with '-' or a digit). Prim NAMES come "
                "from CINE_PARTS/CINE_ROTORS; geometry rides the "
                "xform ops. This exact bug killed the author's "
                "2026-12-01 --diag window at Define after EVERY CPU "
                "preflight passed — the fix lives HERE, and --gfx-"
                "check item 11 executes THIS function CPU-side.")
        return path

    def part(geom_cls, path, **dims):
        g = geom_cls.Define(stage, _legal(path))
        for at, v in dims.items():
            getattr(g, f"Get{at}Attr")().Set(float(v))
        return g

    def box_part(path, sx, sy, sz, ox, oy, oz):
        # UNIT cube + ops — THE LANDING LAW, corrected round three by
        # measurement: pxr composes xformOps as M = Op0 * Op1 * ...
        # with the LEFTMOST op OUTERMOST (a local point meets the
        # LAST-listed op first — the standard T*R*S convention, the
        # same composition --gfx-check item 8 EXECUTED in 41c when it
        # proved cone_orient topples the body: rotor local z=0.45
        # landed 1.6 m below its origin through exactly this math).
        # The old code listed [scale, translate] and its comment
        # asserted that scaled-then-offset — backwards: the offset
        # got SCALED, the 41b chassis floated 0.42 m above its own
        # origin and the cabin sank into the chassis. Nothing measured
        # landing, so the author's review saw a "glowing box" instead
        # of a rover. [translate, scale] NOW: the unit cube lands AT
        # (ox,oy,oz) with size (sx,sy,sz) in the BODY's local frame
        # (the parent Xform's heading rotates the whole robot, blade
        # included) — and --gfx-check item 12 asserts the built
        # subtree's WORLD AABB against the nominal box (+-0.25 m),
        # executed, so this class of drift now dies at preflight.
        c = UsdGeom.Cube.Define(stage, _legal(path))
        c.GetSizeAttr().Set(1.0)
        xf = UsdGeom.Xformable(c)
        xf.AddTranslateOp().Set(Gf.Vec3f(ox, oy, oz))
        xf.AddScaleOp().Set(Gf.Vec3f(sx, sy, sz))
        return c.GetPrim()

    for a in agents:
        col = colors[a][0]
        mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                     f"/PlaybackAgents/Mat_{a}", col)
        body = UsdGeom.Xform.Define(stage, f"/PlaybackAgents/{a}")
        btr, bor = body.AddTranslateOp(), body.AddOrientOp()
        k = kinds.get(a)
        prims = []
        if k == "uav":
            # quadrotor silhouette (round three: bigger discs,
            # longer arms, a gimbal sphere — "simple blue disk" at
            # 15% of frame was the author's words; at the new 42%
            # placement the SAME silhouette finally reads): central
            # body + two crossing arms + four dark rotor discs +
            # nose cone + gimbal ball under the nose.
            prims.append(part(UsdGeom.Cylinder,
                              f"/PlaybackAgents/{a}/body",
                              Radius=0.95, Height=1.1).GetPrim())
            prims.append(box_part(f"/PlaybackAgents/{a}/arm_x",
                                  3.6, 0.45, 0.3, 0, 0, 0))
            prims.append(box_part(f"/PlaybackAgents/{a}/arm_y",
                                  0.45, 3.6, 0.3, 0, 0, 0))
            # NAMES index-based (CINE_ROTORS), POSITIONS on the ops:
            # the 41b spelling put the floats in the NAME and the
            # empty-path crash in the window. Round three widens the
            # disc radius/spacing (CINE_ROTOR_R, CINE_ROTOR_XY) as
            # DATA — the nominal box in diag_law.CINE_NOMINAL_BOX
            # re-derives from THESE numbers, and --gfx-check item 12
            # measures the built children against that box.
            for nm, (sx, sy) in zip(CINE_ROTORS, CINE_ROTOR_XY):
                rp = part(UsdGeom.Cylinder,
                          f"/PlaybackAgents/{a}/{nm}",
                          Radius=CINE_ROTOR_R, Height=0.05)
                UsdGeom.Xformable(rp).AddTranslateOp().Set(
                    Gf.Vec3f(sx, sy, 0.45))
                UsdShade.MaterialBindingAPI.Apply(
                    rp.GetPrim()).Bind(dark)
                prims.append(rp.GetPrim())
            UsdShade.MaterialBindingAPI.Apply(
                stage.GetPrimAtPath(f"/PlaybackAgents/{a}/body")
            ).Bind(mat)
            for nm in ("arm_x", "arm_y"):
                UsdShade.MaterialBindingAPI.Apply(
                    stage.GetPrimAtPath(f"/PlaybackAgents/{a}/{nm}"
                                        )).Bind(mat)
            cone = part(UsdGeom.Cone, f"/PlaybackAgents/{a}/nose",
                        Radius=0.6, Height=2.4)
            UsdGeom.Xformable(cone).AddTranslateOp().Set(
                Gf.Vec3f(1.8, 0.0, 0.0))    # nose ALONG local +X =
            prims.append(cone.GetPrim())    # heading (body yaw ops
            # carry it). The cone's apex is its LOCAL +Z — a
            # LOCAL Ry(90) brings it onto body +X (cone_orient(0)
            # IS that Ry(90), the entry-9 marker law reused not
            # reinvented), so the nose points where the UPRIGHT
            # body faces (heading_orient keeps +Z up — entry 41c):
            UsdGeom.Xformable(cone).AddOrientOp().Set(
                cone_orient(0.0, Gf))
            UsdShade.MaterialBindingAPI.Apply(
                cone.GetPrim()).Bind(mat)
            # the GIMBAL: a dark sphere under the nose — the sensor
            # the ledger credits (camera rows) made VISIBLE, the
            # brief's "a visible camera" for aerial platforms too.
            gim = part(UsdGeom.Sphere, f"/PlaybackAgents/{a}/gimbal",
                       Radius=0.4)
            UsdGeom.Xformable(gim).AddTranslateOp().Set(
                Gf.Vec3f(1.0, 0.0, -0.8))
            UsdShade.MaterialBindingAPI.Apply(
                gim.GetPrim()).Bind(dark)
            prims.append(gim.GetPrim())
        elif k == "c2":
            # a command POST: a low shelter + mast (fixed node —
            # the camera never needs to follow it, but the frame
            # must say which marker is C2)
            prims.append(box_part(f"/PlaybackAgents/{a}/shelter",
                                  6.0, 6.0, 2.6, 0, 0, 1.3))
            prims.append(part(UsdGeom.Cylinder,
                              f"/PlaybackAgents/{a}/mast",
                              Radius=0.25, Height=7.0).GetPrim())
            UsdGeom.Xformable(stage.GetPrimAtPath(
                f"/PlaybackAgents/{a}/mast")).AddTranslateOp().Set(
                Gf.Vec3f(2.2, 2.2, 4.0))
            UsdShade.MaterialBindingAPI.Apply(
                stage.GetPrimAtPath(f"/PlaybackAgents/{a}/shelter")
            ).Bind(mat)
            UsdShade.MaterialBindingAPI.Apply(
                stage.GetPrimAtPath(f"/PlaybackAgents/{a}/mast")
            ).Bind(mat)
        else:
            # GROUND ROVER (round three): chassis + cabin + FOUR
            # WHEELS (real cylinders on the axle law — the author:
            # "wheels and a visible camera / wheels and a front
            # blade"; the 41b "skirt boxes" read as one glowing
            # block) + the TOOL the FLEET LEDGER says this rover is
            # (tools[a] = diag_law.ground_tag(fleet entry):
            # blade for the push rover, mast + cam_head for the eye
            # rover whose captures the ledger credits).
            tag = (tools or {}).get(a)
            prims.append(box_part(f"/PlaybackAgents/{a}/chassis",
                                  3.6, 2.6, 1.4, 0, 0, 0.9))
            prims.append(box_part(f"/PlaybackAgents/{a}/cabin",
                                  1.8, 1.6, 1.1, -0.4, 0, 2.05))
            for nm, (wx, wy) in zip(CINE_WHEELS, CINE_WHEEL_XY):
                wp = part(UsdGeom.Cylinder,
                          f"/PlaybackAgents/{a}/{nm}",
                          Radius=0.6, Height=0.4)
                # ops listed [translate, orient] = M = T*O: the
                # cylinder's axle turns about local Y FIRST, then
                # the wheel is placed (the landing law above)
                xf = UsdGeom.Xformable(wp)
                xf.AddTranslateOp().Set(Gf.Vec3f(wx, wy, 0.6))
                xf.AddOrientOp().Set(wheel_orient(Gf))
                UsdShade.MaterialBindingAPI.Apply(
                    wp.GetPrim()).Bind(dark)
                prims.append(wp.GetPrim())
            if "blade" in ground_parts(tag):
                prims.append(box_part(f"/PlaybackAgents/{a}/blade",
                                      0.5, 3.0, 1.6, 2.45, 0, 1.0))
                UsdShade.MaterialBindingAPI.Apply(
                    stage.GetPrimAtPath(
                        f"/PlaybackAgents/{a}/blade")).Bind(toolm)
            if "mast" in ground_parts(tag):
                mp = part(UsdGeom.Cylinder,
                          f"/PlaybackAgents/{a}/mast",
                          Radius=0.12, Height=1.6)
                UsdGeom.Xformable(mp).AddTranslateOp().Set(
                    Gf.Vec3f(0.6, 0.0, 3.0))
                UsdShade.MaterialBindingAPI.Apply(
                    mp.GetPrim()).Bind(mat)
                prims.append(mp.GetPrim())
                ch = box_part(f"/PlaybackAgents/{a}/cam_head",
                              0.5, 0.5, 0.5, 0.9, 0.0, 3.9)
                UsdShade.MaterialBindingAPI.Apply(ch).Bind(dark)
                prims.append(ch)
            for pth in ("chassis",):
                UsdShade.MaterialBindingAPI.Apply(
                    stage.GetPrimAtPath(
                        f"/PlaybackAgents/{a}/{pth}")).Bind(mat)
            UsdShade.MaterialBindingAPI.Apply(
                stage.GetPrimAtPath(
                    f"/PlaybackAgents/{a}/cabin")).Bind(cabinm)
        ring_pr, ring_tr = ground_ring(stage, a, mat, UsdGeom, UsdShade)
        ops[a] = (btr, bor)
        mops[a] = (None, None, ring_tr)
        # hiding the BODY Xform hides its whole subtree (UsdGeom
        # imageable inheritance) — the eye-black law keeps working
        # for compound bodies without naming every screw
        marker_prims[a] = [body.GetPrim(), ring_pr]
    print("agents: CINE bodies — uav=quadrotor (arms+discs+gimbal), "
          "rovers=chassis+cabin+WHEELS+ledger TOOL (blade/mast+head), "
          "c2=post+mast; scale ~real metres, NON-emissive materials, "
          "heading on the derived-yaw law, name tags burned by the "
          "projection law", flush=True)
    return ops, mops, marker_prims


# the wreckage tuples MOVED to isaac/cine_law.py in ROUND FOUR (the
# author's item 1): one tuple read by builder + diag_law.
# wreckage_placements + the gfx measure; this name is now an ALIAS so
# every existing reader (part-name law, --self-check counts, the
# builder) resolves the IDENTICAL data. The pin below keeps the old
# DEFINITION spelling from creeping back — two tuples, one law, is
# exactly the drift the 15:51 mismatch was made of.
CINE_WRECKAGE_BEAMS = cine_law.CINE_WRECKAGE_BEAMS


def build_wreckage(stage, man, rpmod, UsdGeom, UsdShade, Sdf, Gf):
    """round three, the brief's demand to VISUALLY DISTINGUISH crash-
    site evidence from ordinary buildings or debris: pile boxes of
    the manifest's OWN edits get a scattering of long tilted beams +
    one hull chunk (footprint read from the ledger — never from an
    invented pose or action). Muted rust/steel hues, NON-emissive:
    the 05 still's 'huge glowing yellow object' was the pile material
    itself (0.95,0.60,0.10 at emissive 2.0) — see the deb_mat note in
    _session. Window-side only: the evidence renderers never see
    these prims.

    ROUND FOUR (author's item 1, the CONFIRMED nominal-vs-measured
    mismatch): the builder no longer computes its own positions.
    Every center/rotation/size comes from diag_law.wreckage_placements
    — the SAME function site_nominal_box unions and --gfx-check item
    14 EXECUTES on an in-memory stage and measures built geo against
    the law boxes. Round three's buried placement (ztop = lo+0.72*sz,
    beams z 36.4-38.9 UNDER a slab stack running to 41.4) is gone:
    the law rests each beam's rotated-box bottom on the pile's TOP
    face, which is why the 15:51 still read as one large dark
    structure instead of wreckage. The pile keeps its clear-at-t
    semantics UNMOVED (law_visible untouched); the beams now FOLLOW
    that same law (the returned clear_t drives apply() — beams of a
    cleared pile must not float over an overview that postdates the
    shove). Returns {site: {"prim": group_path, "clear_t": t}} — the
    site shot adds the group to its SUBJECT set (crash content, never
    a blocker of its own shot)."""
    out = {}
    for e in man["edits"]:
        u = diag_law.pile_union(man, e)
        if u is None:
            continue
        lo, hi = u
        site = diag_law.edit_site(man, e)
        if site is None:
            continue
        rust = rpmod.preview_material(
            UsdShade, Sdf, Gf, stage, f"/Wreckage/Mat_rust_{site}",
            (0.42, 0.28, 0.24))
        steel = rpmod.preview_material(
            UsdShade, Sdf, Gf, stage, f"/Wreckage/Mat_steel_{site}",
            (0.36, 0.37, 0.40))
        mats = {"rust": rust, "steel": steel}
        gpath = f"/Wreckage/{site}"
        badp = diag_law.illegal_path_segments(gpath)
        if badp:
            raise ValueError(f"ILL-FORMED wreckage path {gpath!r}: "
                             f"segments {badp} (the 41b empty-path "
                             "law, applied AT the call)")
        UsdGeom.Scope.Define(stage, gpath)
        for wp in diag_law.wreckage_placements(lo, hi):
            badb = diag_law.illegal_path_segments(wp["name"])
            if badb:
                raise ValueError(f"ILL-FORMED beam name {wp['name']!r}: "
                                 f"segments {badb} (the law's own names "
                                 "must satisfy the 41b path law)")
            grp = UsdGeom.Xform.Define(stage, f"{gpath}/{wp['name']}")
            UsdGeom.Xformable(grp).AddTranslateOp().Set(
                Gf.Vec3f(*wp["center"]))
            rot = (Gf.Rotation(Gf.Vec3d(0, 0, 1), wp["rz_deg"])
                   * Gf.Rotation(Gf.Vec3d(1, 0, 0), wp["rx_deg"]))
            q = rot.GetQuaternion()
            UsdGeom.Xformable(grp).AddOrientOp().Set(
                Gf.Quatf(q.GetReal(), Gf.Vec3f(*q.GetImaginary())))
            cube = UsdGeom.Cube.Define(stage,
                                       f"{gpath}/{wp['name']}/geo")
            cube.GetSizeAttr().Set(1.0)
            UsdGeom.Xformable(cube).AddScaleOp().Set(
                Gf.Vec3f(*wp["size"]))
            UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(
                mats[wp["hue"]])
        clear_t = min(float(e2["t"]) for e2 in man["edits"]
                      if diag_law.edit_site(man, e2) == site)
        out[site] = {"prim": gpath, "clear_t": clear_t}
    if out:
        print(f"wreckage paint: {sum(len(CINE_WRECKAGE_BEAMS) for _ in out)} "
              f"long tilted beams + hull chunk(s) at "
              f"{sorted(out)} — ledger pile footprints, muted NON-"
              f"emissive rust/steel, semantics UNMOVED (paint only)",
              flush=True)
    return out


def scan_visible_blockers(stage, Usd, UsdGeom, Gf):
    """THE visibility set, STAGE-scanned (round three): the rejected
    batch tested occlusion against the 778 geom_npz boxes and printed
    `hits: []` for every close-up — an HONEST test against the WRONG
    SET. The composed USD carries roofs/pads/piles/benches that
    geom_npz never measured — and the corridor probe EXECUTED with
    THIS row builder on the real map names what was actually there:
    Church_Roof 2.5 m from the rejected 04 ray, the pile's own
    House_6 boxes on 05 (subject content), NOTHING within 6 m of the
    03 ray (out/e41c3_probes/veg_honest.log). The author's "tree
    branches" over 03 is NOT reproducible from stage geometry — the
    round-two probe that claimed branch boxes on all four rays
    CRASHES on this build's BBoxCache ctor before printing a number
    (veg_rerun.log), and RuralNE holds no trees at all (veg_names
    .log); those claims are stricken and the branch observation
    stays HUMAN-PENDING, never asserted as arithmetic. The scan
    tests the WORLD, not the story. The diagnostic must measure
    what a CAMERA sees: traverse the stage's imageables, world-range
    them with the render+default BBoxCache (the measured-path
    purposes of measured_world_aabb / item 8), skip what the window
    itself HID (law_world hides the map-measured prims — they are
    represented by their /Occluders cubes instead) and the
    non-blocking machinery in diag_law.VIS_SKIP_PATH_PREFIXES (ONE
    skip law, shared with the recheck), skip invisible prims
    (effective visibility — inheritance resolved), and return rows
    {path, lo, hi}. This row list rides report.json meta, so the CPU
    recheck replays the EXACT rayset — the window's visibility
    verdict stops being a claim and becomes arithmetic the auditor
    can run without a stage (round-two lesson: the check must run on
    the production set or it certifies a fiction)."""
    # THE ctor's FIRST argument is a UsdTimeCode, NOT a TfToken — my
    # first draft passed UsdGeom.Tokens.default_ and the installed
    # build rejected it (Boost.ArgumentError, caught by THIS probe
    # BEFORE any preflight or window ever ran this function: the
    # phantom-API class, my own fresh code, caught by executing it).
    cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(),
                              [UsdGeom.Tokens.default_,
                               UsdGeom.Tokens.render],
                              useExtentsHint=True)
    rows, hidden, skipped = [], 0, 0
    # ENTRY 8N: INSTANCE PROXIES. The author's world_v1 review named
    # tree BRANCHES blocking follow shots, and the scan had NO
    # ARITHMETIC about them: vegetation in the composed USD rides
    # USD instance proxies, and a bare stage.Traverse() never
    # descends into a proxy — the branch geometry was simply not in
    # the set the rays tested ("an HONEST test against the WRONG
    # SET", the same failure mode this function was built to end,
    # one level deeper). Usd.TraverseInstanceProxies() visits the
    # proxies' LEAF geometry under each instance path (per-instance
    # boxes, exactly what a ray hits); a build without the symbol
    # falls back to the bare walk and SAYS SO in the scan line — a
    # silently-degraded visibility set is the fiction this whole
    # function exists to prevent.
    _prox = getattr(Usd, "TraverseInstanceProxies", None)
    _walk = (stage.Traverse(_prox()) if _prox is not None
             else stage.Traverse())
    if _prox is None:
        print("visibility scan: WARNING — this build has no "
              "Usd.TraverseInstanceProxies; instanced vegetation is "
              "NOT in the tested set (stated, never silent)",
              flush=True)
    for prim in _walk:
        # ONLY leaf geometry types get a row: the measured_world_aabb
        # trap is live HERE too — ComputeWorldBound on a geometry prim
        # with its own xformOps returns the LOCAL range (ancestor
        # ops NOT composed), while on an Xform/Scope group it
        # composes the whole subtree. So: skip groups (a group's own
        # "row" would be a union box double-counting its children),
        # and for every leaf compose honestly — the PROVEN composition
        # of measured_world_aabb verbatim: ComputeLocalBound x
        # UsdGeom.Xformable(prim).ComputeLocalToWorldTransform,
        # corners row-vector as Gf.Vec4d * M (BBoxCache carries no
        # GetLocalToWorldTransform in this build — the fourth
        # phantom-API AttributeError this function grew when it was
        # finally EXECUTED on the real composed USD — and Vec3d x
        # Matrix4d does not exist either, both notes ride the helper
        # item 8 measured). ComputeEffectiveVisibility
        # resolves law_world's hides even when set on an ANCESTOR
        # (this build has NO GetVisibilityInherited — the spelling
        # AttributeError'd when the scan function was EXECUTED on the
        # real composed USD, one probe run before any preflight ever
        # saw it: phantom-API class, my own fresh code again).
        if prim.GetTypeName() not in _GEOM_TYPES + ("Mesh",):
            continue
        pth = str(prim.GetPath())
        if pth.startswith(diag_law.VIS_SKIP_PATH_PREFIXES):
            skipped += 1
            continue
        img = UsdGeom.Imageable(prim)
        if img.ComputeEffectiveVisibility() == UsdGeom.Tokens.invisible:
            hidden += 1
            continue
        rng = cache.ComputeLocalBound(prim).GetRange()
        mn, mx = rng.GetMin(), rng.GetMax()
        if not (mx[0] > mn[0] and mx[1] > mn[1] and mx[2] > mn[2]):
            continue        # GfBBox3D has no IsValid here: an empty
                            # result is an INVERTED range (helper law)
        M = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(
            Usd.TimeCode.Default())
        lo, hi = [1e18] * 3, [-1e18] * 3
        for cx_ in (mn[0], mx[0]):
            for cy_ in (mn[1], mx[1]):
                for cz_ in (mn[2], mx[2]):
                    pw = Gf.Vec4d(cx_, cy_, cz_, 1.0) * M
                    for k in range(3):
                        lo[k] = min(lo[k], float(pw[k]))
                        hi[k] = max(hi[k], float(pw[k]))
        if not (all(v > -600.0 for v in lo)
                and all(v < 600.0 for v in hi)):
            continue
        rows.append({"path": pth, "lo": lo, "hi": hi})
    print(f"visibility scan: {len(rows)} VISIBLE prims (skipped "
          f"{skipped} machinery-prefixed, {hidden} hidden-by-law; "
          f"traversal {'WITH' if _prox is not None else 'WITHOUT'} "
          "instance proxies) — "
          "the set the rayset tests, stored in report.json",
          flush=True)
    return rows


def cine_world(scen):
    """THE --cine ground/world source for BOTH ends (the window's
    _session and --gfx-check item 15): ONE call to isaac/manifest.py's
    own loader mirror _world_and_stage — the SAME function that BUILT
    the manifest's world/occluder blocks from the same resolved
    scenario — so the camera ground laws stand on exactly the world the
    ledgers were scored on. Map scenarios (x1/s1/s2): the UNCHANGED 41b
    World(terrain_heights_npy, geom_npz). Empty scenarios (stage-b,
    entry 8G): World.empty() + the scenario's PLANTED boxes — rollout's
    planting law, mirrored by the manifest and reused here, never
    re-typed: the flat test grid the rl_coord runs actually ran on,
    slab included. A scenario declaring NEITHER terrain NOR empty
    raises HERE: the --cine session REFUSES to start rather than place
    cameras with a silently-skipped terrain check (the round-three law
    UNCHANGED — only its point moved to this one loader call)."""
    w, _usd = manmod._world_and_stage(scen)
    return w


def _session(app, mission, args) -> int:
    """the window itself. main() OWNS the app lifecycle and the ONE
    shutdown law; _session owns the session and lets ANY exception
    (stage, viewport, overlay, annotator, loop) propagate up to it —
    a crash can never strand the GPU. the recording meta rides even a
    crashed session (frames counted truthfully, clean_exit False)."""
    import omni.usd
    from pxr import Usd, UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import omni.replicator.core as rep

    rec_dir = None                                   # for the finally:
    state = None                                     #   these exist no
    input_if = keyboard = kb_sub = any_sub = None    #   matter where we died
    ev_subs, stream_ok = [], False
    # ASSET 8W: the hover-follow mode's state (computed after the
    # stage scan, BEFORE the loop — a refusal must not burn a single
    # render cycle, and an accepted track is LOOKED UP per frame, so
    # the pixels obey exactly the plan the CPU cert replays).
    follow = getattr(args, "follow_agent", None)
    follow_rows, follow_grid, follow_by_t = [], [], {}
    follow_ops = None

    ctx = omni.usd.get_context()                  # NOT Usd.Stage.Open —
    if mission.man["world"].get("usd"):           # a disconnected
        if not ctx.open_stage(mission.man["world"]["usd"]):  # stage is
            print("open_stage failed; nothing rendered")     # invisible to
            return 1                                       # RTX/Replicator
    elif mission.man["world"].get("empty"):
        ctx.new_stage()      # EMPTY-GROUND world (stage-b law): ground
        print("stage: empty session stage — ground plane rides "  # plane rides
              "law_world")                                       # law_world
    else:
        print("manifest world declares neither usd nor empty; "
              "nothing rendered")
        return 1
    stage = ctx.get_stage()
    oc_prims, removed_at = rpmod.law_world(stage, mission.man, UsdGeom,
                                           UsdLux, UsdShade, Sdf, Gf)

    # ---- PRESENTATION LIGHT (--present-light, DEFAULT 0 = RAW): the
    # 2026-11-24 GPU session's dark-frame complaint, MEASURED before
    # any code: the map ships its own lighting (regions/lighting.usda —
    # sun DistantLight 4000 lux + DomeLight sky 1000 lux), law_world
    # adds nothing because lights exist, and the PINNED evidence frames
    # themselves measure mean-luma 4.2-13.5 on the pre-clear blind
    # controls — shadowed law-cube walls under a top-down sun ARE that
    # dark in the world the pixel audit certified. frame_00330 (luma
    # 21.7) was rover_a PARKED at (90,235) facing +X (yaw law), the
    # marker 110.6 deg off its view axis, looking down a shadowed
    # street: a VALID agent perspective, not an exposure bug. So the
    # raw view stays the DEFAULT and is what the evidence was measured
    # under; --present-light N adds ONE dome light WINDOW-side as a
    # labeled viewer aid for readable PRESENTATION recordings only.
    # Geometry, optics, occlusion and the evidence path are untouched
    # by construction (this stage edit never runs in offline_batch);
    # the recording's meta.json carries the lighting mode, so a bright
    # recording can never pretend to be raw evidence.
    light_note = ("raw — the map's OWN lighting (sun 4000 lux + dome "
                  "sky 1000 lux); the lighting the evidence frames "
                  "were measured under")
    if args.present_light > 0:
        dl = UsdLux.DomeLight.Define(stage, "/PresentationAmbient")
        dl.GetIntensityAttr().Set(float(args.present_light))
        light_note = (f"PRESENTATION ambient {args.present_light:g} lux "
                      "dome added WINDOW-side as a viewer aid — NOT the "
                      "evidence lighting; camera geometry/optics and the "
                      "evidence renders are untouched")
        print(f"PRESENTATION LIGHT ON: {light_note}", flush=True)

    # ---- bodies + markers: every fleet member as a DISTINCT-colored
    # sphere + a yaw CONE (apex along the derived heading — the same
    # yaw stream the eye cams use; the ledgers hold no heading) + a
    # ground RING, so agents read apart from overhead and face the way
    # the rows say. markers/occluder cubes already exist (law_world).
    # no new physics: these prims are PAINT; positions.jsonl drives
    # them, and own_vis hides the VIEWER's own set inside its eye view
    # (the camera sits at the body center — a single-sided sphere from
    # the inside is EXACTLY the black screen of the first stream
    # sessions; see the VIEW laws header).
    ops, mops, marker_prims = {}, {}, {}
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
    colors = agent_colors(mission)

    # ROUND THREE: the rovers' TOOLS ride the FLEET LEDGER through the
    # ONE role law (diag_law.ground_tag: isaac_eye -> eye rover ->
    # mast+cam_head, work_action -> push rover -> blade). paint
    # (build_cine_bodies tools=), camera nominal (body_kind/
    # CINE_NOMINAL_BOX), _diag association and --gfx-check all read
    # the same tags — no per-shot hand-decorated rover, and the part
    # names cannot drift from who the rows say each rover IS.
    tools = {a2: diag_law.ground_tag(f)
             for a2, f in mission.scen["fleet"].items()}
    print("fleet role tags (ground_tag over the scenario fleet "
          "blocks):", flush=True)
    for a2, tg in sorted(tools.items()):
        if (kinds.get(a2) or "") in ("uav", "c2"):
            continue
        print(f"  {a2:<8} -> {tg or 'base'}: base+wheels+"
              f"{'+' + '+'.join(CINE_GROUND_TOOLS[tg]) if tg in CINE_GROUND_TOOLS else 'NO TOOL'}",
              flush=True)

    if args.cine or follow:
        # ---- entry 41b RECOGNIZABLE BODIES (--cine), NOW BUILT BY
        # build_cine_bodies ABOVE (module level). WHY the extraction is
        # not cosmetics: the author's 2026-12-01 GPU window died INSIDE
        # the in-line version of this block — a rotor prim named
        # "rotor_-1.6_-1.6" (floats interpolated into an SdfPath name)
        # collapsed to the EMPTY path and Define raised 'Path must be
        # an absolute path: <>' before one diagnostic still existed
        # (visual_diag.log). The naming had NEVER been executed by any
        # preflight because the old --gfx fixture named a plain
        # "rotor". As ONE function, --gfx-check item 11 can CALL the
        # production builder on an in-memory stage with the installed
        # pxr: the class now dies CPU-side, strata up, for free.
        # ROUND THREE GREW the geometry on the author's review
        # (gimbal, wider discs, wheels, ledger tools) and FIXED the
        # box_part landing (the offset-scaled chassis/cabin — see the
        # builder docstring); heading ops and the driver contract are
        # UNCHANGED. --gfx-check item 12 now measures the BUILT
        # world-AABB per kind against diag_law.CINE_NOMINAL_BOX, so
        # the camera law and the paint law provably agree BEFORE the
        # author's GPU minute.
        ops, mops, marker_prims = build_cine_bodies(
            stage, mission.agents(), kinds, colors, rpmod,
            UsdGeom, UsdShade, Sdf, Gf, tools=tools)
    else:
        for a in mission.agents():
            col = colors[a][0]
            mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                         f"/PlaybackAgents/Mat_{a}", col)
            sph = UsdGeom.Sphere.Define(stage, f"/PlaybackAgents/{a}")
            sph.GetRadiusAttr().Set(2.0 if kinds.get(a) != "c2" else 4.0)
            UsdShade.MaterialBindingAPI.Apply(sph.GetPrim()).Bind(mat)
            ops[a] = UsdGeom.Xformable(sph).AddTranslateOp()
            cone = UsdGeom.Cone.Define(stage, f"/PlaybackAgents/{a}_cone")
            cone.GetRadiusAttr().Set(1.1)
            cone.GetHeightAttr().Set(5.0)
            UsdShade.MaterialBindingAPI.Apply(cone.GetPrim()).Bind(mat)
            cxf = UsdGeom.Xformable(cone)
            ctr, orn = cxf.AddTranslateOp(), cxf.AddOrientOp()
            ring = UsdGeom.Cylinder.Define(stage,
                                           f"/PlaybackAgents/{a}_ring")
            ring.GetRadiusAttr().Set(4.5)
            ring.GetHeightAttr().Set(0.4)
            UsdShade.MaterialBindingAPI.Apply(ring.GetPrim()).Bind(mat)
            rtr = UsdGeom.Xformable(ring).AddTranslateOp()
            mops[a] = (ctr, orn, rtr)
            marker_prims[a] = [sph.GetPrim(), cone.GetPrim(),
                               ring.GetPrim()]
        print("agents: " + "   ".join(f"{a}={colors[a][1]}"
                                      for a in mission.agents())
              + "   (cone = derived heading, ring reads from overhead)",
              flush=True)

    # ---- cameras: overhead rig + one per EYE agent, same rig math as
    # the evidence cams (focal/aperture from the manifest — the sensing
    # law is the same one pixel_audit measures).
    cams, cops = {}, {}
    bx0, by0, bx1, by1 = mission.man["world"]["bounds_m"]
    # overhead frames THE ACTION, not the stage bounds (the first stream
    # sessions: "doesn't give me a useful view" — x1's map spans 1000 m
    # while its mission cluster is ~350 m, so a bounds-centered cam at
    # 1250 m showed mostly empty terrain with the story in one corner).
    # fit = every RECORDED position + every manifest marker; explicit
    # 24 mm focal + 24 mm square aperture (53° h/v) so the framing is
    # DETERMINISTIC — visible ground width at height h is ~h, hence the
    # 1.15 x extent fit height:
    ax = [r["x"] for rs in mission.pos.values() for r in rs]
    ay = [r["y"] for rs in mission.pos.values() for r in rs]
    az = [r["z"] for rs in mission.pos.values() for r in rs]
    for m in mission.man["markers"]:
        ax.append(m["pos"][0])
        ay.append(m["pos"][1])
        az.append(m["pos"][2])
    if not ax:                                       # degenerate story:
        ax = ay = az = [0.0]                         # honest center, no crash
    act_x0, act_x1 = min(ax), max(ax)
    act_y0, act_y1 = min(ay), max(ay)
    cx, cy = (act_x0 + act_x1) / 2, (act_y0 + act_y1) / 2
    fit_dim = max(act_x1 - act_x0, act_y1 - act_y0)
    fit_z = max(az) + max(1.15 * fit_dim, 150.0)
    oh = UsdGeom.Camera.Define(stage, "/PlaybackCams/overhead")
    oh.GetFocalLengthAttr().Set(24.0)
    oh.GetHorizontalApertureAttr().Set(24.0)
    oh.GetVerticalApertureAttr().Set(24.0)
    oh.GetClippingRangeAttr().Set(Gf.Vec2f(10.0, 1e6))
    xf = UsdGeom.Xformable(oh)
    ooh = (xf.AddTranslateOp(), xf.AddOrientOp())
    ooh[0].Set(Gf.Vec3f(cx, cy, fit_z))
    ooh[1].Set(rpmod.look_at_orient(0, 0, -1, Gf))   # straight down; the
    cams["overhead"] = "/PlaybackCams/overhead"      # up-hint fallback is
    print(f"overhead: frames {fit_dim:.0f} m of ACTION centered "
          f"({cx:.0f},{cy:.0f}) from z={fit_z:.0f} m — NOT the "
          f"{bx1 - bx0:.0f} m stage bounds; F follows one agent",
          flush=True)
                                                     # look_at_orient's law
    for a in mission.cam_agents():
        rig = mission.man["agents"][a]["rig"]
        cam = UsdGeom.Camera.Define(stage, f"/PlaybackCams/{a}")
        cam.GetFocalLengthAttr().Set(float(rig["focal_mm"]))
        cam.GetHorizontalApertureAttr().Set(float(rig["apw_mm"]))
        cam.GetVerticalApertureAttr().Set(float(rig["apw_mm"]))  # square rig
        cam.GetClippingRangeAttr().Set(Gf.Vec2f(0.5, 3000.0))
        xf = UsdGeom.Xformable(cam)
        cops[a] = (xf.AddTranslateOp(), xf.AddOrientOp())
        cams[f"eye:{a}"] = f"/PlaybackCams/{a}"

    # ---- entry 41b CINEMATIC REVIEW CAM (--cine). one extra camera,
    # driven per frame by isaac/cine_law from RECORDED poses + the
    # key-event index: an angled aerial establishing fit, closer
    # rover/uav-level follows behind the derived heading, and a closer
    # shot of the task site through the clearing/discovery/confirm
    # beats. THE CAMERA MOVES; THE ROBOTS DO NOT — every position comes
    # from pose_at() rows (nearest-row law, no invented interpolation)
    # and every cut starts at a key_event time the meta names. the
    # overhead/eye laws above are UNTOUCHED — without --cine this file
    # behaves exactly as the entry-41 recordings saw it.
    cine_res = (int(args.cine_res), int(round(args.cine_res * 9 / 16)))
    cine_plan, cine_ops, cine_prim = [], None, None
    WIDE = None
    # round three: the placement law's two verification sets, filled
    # for --cine OR --follow (8W: the hover-follow track certifies
    # against the SAME terrain + the SAME stage scan the --cine ladder
    # reads — one world under both camera laws; terrain imported once,
    # stage scanned once, AFTER every window prim exists)
    ground_fn, scan_rows, wreckage = None, [], {}
    wreck_imgs = []          # round four: (Imageable beam prim,
                             # clear_t) handles driving the beams'
                             # clear-at-t law in apply()
    if args.cine or follow:
        if args.cine:
            cam = UsdGeom.Camera.Define(stage, "/PlaybackCams/cine")
            cam.GetFocalLengthAttr().Set(cine_law.WIDE_FOCAL)
            cam.GetHorizontalApertureAttr().Set(cine_law.WIDE_APW_H)
            cam.GetVerticalApertureAttr().Set(
                cine_law.apw_v(cine_law.WIDE_APW_H, cine_res))
            cam.GetClippingRangeAttr().Set(Gf.Vec2f(0.5, 2.0e4))
            xf = UsdGeom.Xformable(cam)
            cine_ops = (xf.AddTranslateOp(), xf.AddOrientOp())
            cams["cine"] = "/PlaybackCams/cine"
            cine_prim = cam
        # ROUND THREE terrain set for the placement laws: the WORLD
        # arrives through cine_world() — the manifest's OWN loader
        # mirror, which IMPORTS (never reimplements) src/world.py's
        # World: its bilinear ground_at, 1e9-outside law and LOS
        # sampling are the sim's own; a re-implementation here would
        # be a second law to drift. If the scenario's world cannot
        # load — it declares NEITHER terrain NOR empty — this session
        # REFUSES to start a --cine run: placement claims a terrain
        # clearance check, and a silently-skipped check is the
        # phantom-claim class — the ONLY honest skip is the loud
        # one place_closeup stamps (terrain_skipped), which here
        # would misreport the whole batch, so we die at startup
        # instead. ENTRY 8G: the stage-b EMPTY grid is now a legal
        # --cine world — World.empty() + the scenario's planted slab
        # (the loader's planting law, mirrored from the pinned
        # manifest and re-checked below), the SAME flat test world the
        # stage-b ledgers ran on — NEVER world_v1 painted under a
        # flat-grid mission.
        _cine_wld = cine_world(mission.scen)
        ground_fn = _cine_wld.ground_at
        if mission.man["world"].get("empty"):
            _mir15 = {n: ([float(v) for v in lo], [float(v) for v in hi])
                      for n, lo, hi in zip(_cine_wld.name, _cine_wld.lo,
                                           _cine_wld.hi)}
            if (len(_mir15) != sum(1 for o in mission.man["occluders"]
                                   if o.get("planted"))
                    or any(_mir15.get(o["name"]) != (o["lo"], o["hi"])
                           for o in mission.man["occluders"]
                           if o.get("planted"))):
                raise ValueError(
                    "cine world mirror != the manifest's planted "
                    "geometry — the --cine camera would ground on a "
                    "world the ledgers never ran on")
            print(f"TERRAIN: EMPTY FLAT TEST GRID (stage-b law) — "
                  f"World.empty() over bounds "
                  f"{mission.man['world']['bounds_m']}, "
                  f"{len(_mir15)} planted obstacle(s) {sorted(_mir15)} "
                  "— mirror re-checked against the pinned manifest; "
                  "this footage depicts the stage-b TEST GRID, NOT "
                  "world_v1 terrain", flush=True)
        else:
            print(f"TERRAIN: src/world.py World over "
                  f"{mission.man['world']['terrain_npy']} — bilinear "
                  "ground_at, 1e9 off-grid (the sim's own LOS law)",
                  flush=True)
        if args.cine:
            # the WIDE start pose, BISECTED (place_wide): the 41b
            # fit_wide/wide_cam pair fit a 2-D radius then multiplied
            # coverage by cos(elev) — the rejected batch overflowed
            # (onframe_frac 0.65, framing_ok TRUE — the union-AABB
            # lesson again). The bisect lands at the CLOSEST pose whose
            # projected cluster fits WIDE_FIT_FRAC. ROUND FOUR (author's
            # item 2, "the robots are too small, and too much of the
            # frame is empty"): the box is diag_law.wide_box — the MOBILE
            # hands' nominal boxes + marker cubes, NOT cluster_lists'
            # union over every recorded row (the c2 node sits 300 m from
            # the hands, so the fit backed off to ~450 m and every rover
            # became a smudge); the bearing starts sun-side (SUN_AZ_DEG).
            # Same law the _diag row and the CPU recheck read.
            wbox = diag_law.wide_box(mission, kinds, tools, mission.t0)
            wcand = diag_law.place_wide(wbox, (
                cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
                cine_law.apw_v(cine_law.WIDE_APW_H, cine_res)),
                cine_res, az_deg=diag_law.SUN_AZ_DEG, ground=ground_fn)
            WIDE = (wcand["pos"], wcand["look"],
                    (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H))
            print(f"WIDE start: hands+markers box at t0 "
                  f"{[round(v, 1) for v in wbox[0]]} .. "
                  f"{[round(v, 1) for v in wbox[1]]} lands at "
                  f"{100 * wcand['px']['maxdim_frac']:.1f}% of the "
                  "frame "
                  f"(fit law <= {100 * diag_law.WIDE_FIT_FRAC:g}%); the "
                  "41b formula overflowed — replaced whole", flush=True)
            cine_plan = cine_law.segment_plan(mission.key_events(),
                                              mission.cam_agents(),
                                              mission.t0, mission.t_end)
            print(f"CINE: {len(cine_plan)} event-derived shots over "
                  f"{mission.t_end - mission.t0:.0f} sim s "
                  f"(cadence {args.cine_dt:g} SIM s/frame — an EXACT "
                  "GRID "
                  "step in the unattended --offscreen --record pass "
                  "(entry 8T: spacing and count are law); a MINIMUM "
                  "spacing under a human window (wall-clock honesty "
                  "law); "
                  "the honest WALL capture times still ride "
                  "events.jsonl):", flush=True)
            for s2 in cine_plan:
                print(f"  [{s2['t0']:6.1f} .. {s2['t1']:6.1f}] "
                      f"{s2['mode']:<6} {str(s2['subject'] or ''):<8} "
                      f"because: {s2['why']}", flush=True)
        else:
            # ASSET 8W follow camera prim. ONE extra camera, and it is
            # the ONLY moving cam this mode records: no segment plan,
            # no site shot, no wide fit — the event-cut apparatus
            # above is simply not built for --follow.
            fcam = UsdGeom.Camera.Define(stage, "/PlaybackCams/follow")
            fcam.GetFocalLengthAttr().Set(cine_law.FOLLOW_FOCAL)
            fcam.GetHorizontalApertureAttr().Set(cine_law.FOLLOW_APW_H)
            fcam.GetVerticalApertureAttr().Set(
                cine_law.apw_v(cine_law.FOLLOW_APW_H, cine_res))
            fcam.GetClippingRangeAttr().Set(
                Gf.Vec2f(follow_law.CLIP_NEAR, follow_law.CLIP_FAR))
            fxf = UsdGeom.Xformable(fcam)
            follow_ops = (fxf.AddTranslateOp(), fxf.AddOrientOp())
            cams["follow"] = "/PlaybackCams/follow"
            print(f"FOLLOW CAM: /PlaybackCams/follow — focal "
                  f"{cine_law.FOLLOW_FOCAL:g} mm / aperture "
                  f"{cine_law.FOLLOW_APW_H:g} mm (the 8N MEDIUM-"
                  f"distance follow optics), res {cine_res}, clip "
                  f"[{follow_law.CLIP_NEAR:g},{follow_law.CLIP_FAR:g}] "
                  "— placements computed by isaac/follow_law below "
                  "BEFORE the loop (refusal cannot burn a frame)",
                  flush=True)

    # ---- task-site BEACONS: 60 m translucent green columns at the
    # sites
    # the scenario ITSELF tasks at (task_cap) — crash_w on x1. The
    # column is unmistakable from the fitted overhead view, and the
    # whole physical claim of the mission happens at one. Positions
    # come from the manifest's own marker prims; a task site without a
    # marker says so out loud — never an invented position.
    mpos = {m["name"]: m["pos"] for m in mission.man["markers"]}
    # translucent (opacity is the shipped preview_material knob): a hand
    # WORKING at the site stands next to the column, and an eye cam
    # should never be blind inside an opaque tube. ROUND THREE muted
    # it (author: "reduce excessive emissive/glowing materials"): a
    # 90 m pillar at emissive 6.0 swamped the very
    # close-up it was supposed to orient — 60 m tall, emissive 2.5,
    # opacity 0.40 still reads unmistakable from overhead WITHOUT
    # turning the site shot into a green wash.
    bmat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                  "/Beacons/BeaconMat",
                                  (0.10, 0.85, 0.30), 2.5, opacity=0.40)
    for s in mission.scen.get("sites", []):
        if not s.get("task_cap"):
            continue
        sn = s["name"]
        pos = mpos.get(sn)
        if pos is None:
            print(f"NOTE: task site {sn!r} has no marker position in the "
                  "manifest — NO beacon (never an invented position)",
                  flush=True)
            continue
        cyl = UsdGeom.Cylinder.Define(stage, f"/Beacons/{sn}")
        cyl.GetRadiusAttr().Set(1.5)
        cyl.GetHeightAttr().Set(60.0)
        UsdGeom.Xformable(cyl).AddTranslateOp().Set(
            Gf.Vec3f(pos[0], pos[1], pos[2] + 30.0))
        UsdShade.MaterialBindingAPI.Apply(cyl.GetPrim()).Bind(bmat)
        print(f"BEACON: green 60 m column at task site {sn} "
              f"({pos[0]:.0f},{pos[1]:.0f}, ground z={pos[2]:.1f}) — "
              f"task_cap {s['task_cap']!r}", flush=True)

    # ---- THE pile, painted: exactly the boxes the ledger edits clear
    # ride AMBER among the grey law cubes — the debris find becomes
    # locatable BEFORE it happens, and its disappearance at the
    # edit's own t is the observable moment. window paint ONLY:
    # law_world, the evidence renders and every pinned digest are
    # untouched by construction (this binds materials on OUR prims).
    # ROUND THREE material law for the pile (the author's words, 05
    # still: "excessively close to a huge glowing yellow object" —
    # that object was THIS material: (0.95,0.60,0.10) at emissive
    # 2.0 on the House_6 pile boxes). The locatable-debris PURPOSE
    # is kept (these boxes are still painted differently from the
    # grey law cubes, still clear at the edit's own t), but muted to
    # a NON-emissive brown: the pile is distinguished by LEDGER
    # SEMANTICS + the new wreckage paint + association arithmetic,
    # not by glow. Emission was presentation paint on OUR prims all
    # along, so muting it moves no ledger, no digest, no evidence
    # law (law_visible / evidence renders untouched).
    deb_mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                     "/PlaybackAgents/DebrisMat",
                                     (0.30, 0.24, 0.20))
    deb = 0
    for e in mission.edits:
        for bi in e["boxes"]:
            pr = oc_prims.get(bi)
            if pr is not None:
                UsdShade.MaterialBindingAPI.Apply(pr).Bind(deb_mat)
                deb += 1
    print(f"DEBRIS: {deb} law boxes painted MUTED brown (round three: "
          "no emissive at all); they clear at t="
          + ", ".join(str(e["t"]) for e in mission.edits), flush=True)

    if args.cine or follow:
        # crash-site WRECKAGE paint (ledger pile footprints, muted
        # rust/steel beams) — see build_wreckage's docstring for the
        # brief limit it honors (paint only; no invented action or
        # observation; pile edit semantics UNMOVED). 8W: built for
        # --follow too — same stage, same paints, same clear-at-t law.
        wreckage = build_wreckage(stage, mission.man, rpmod,
                                  UsdGeom, UsdShade, Sdf, Gf)
        # round four: the beams belong to a pile that CLEARS at its
        # edit's t, so they must clear too — otherwise a post-clear
        # overview (the round-four overview rides t=310, long after
        # the 245 s shove) films beams floating over swept ground.
        # One Imageable handle per beam Xform under each group, with
        # the group's clear_t; apply() drives them with law_visible's
        # OWN comparison (ct <= t -> invisible), so the beams inherit
        # the pile's semantics rather than a second clear law.
        wreck_imgs = [
            (UsdGeom.Imageable(
                stage.GetPrimAtPath(f"{w['prim']}/{b[0]}")),
             w["clear_t"])
            for w in wreckage.values() for b in CINE_WRECKAGE_BEAMS]
        # ---- THE visibility set, scanned LAST so it sees every prim
        # this session has placed (agents, beacons, wreckage,
        # law_world's hides). The rayset — and the report — test
        # THIS list, not the 778-box manifest set that printed
        # `hits: []` against a world the executed scan shows is
        # bigger than the boxes (Church_Roof 2.5 m off the rejected
        # 04 ray; veg_honest.log — the corridor claims of the old
        # veg_forensics probe are stricken, it crashes before
        # printing: veg_rerun.log).
        scan_rows = scan_visible_blockers(stage, Usd, UsdGeom, Gf)
    follows = [None] + mission.agents()            # F cycles these

    views = list(cams)                             # overhead first
    if "cine" in cams:                             # --cine: the
        views = ["cine"] + [v for v in views       # recording rides
                            if v != "cine"]        # views[v_i] → cine
    if "follow" in cams:                           # ASSET 8W: same
        views = ["follow"] + [v for v in views     # law, one camera
                              if v != "follow"]    # earlier (the two
                                                   # modes are mutually
                                                   # exclusive in main)
    if args.view:
        key = f"eye:{args.view}"
        if key not in cams:
            print(f"--view {args.view!r} has no cam; views = "
                  f"{', '.join(views)} — starting overhead")
        else:
            views = [key] + [v for v in views if v != key]
    v_i = 0

    # ---- viewport. If this isaacsim's viewport utility moved, say so
    # and keep the window alive — the user can still pick the camera in
    # the UI; nothing here dies silently.
    try:
        import omni.kit.viewport.utility as vputil
        vp = vputil.get_active_viewport()
    except Exception as e:
        vp = None
        print(f"WARNING: viewport utility unavailable ({e}); pick "
              "/PlaybackCams/* manually in the UI to see the views")

    def set_view():
        # the eye-black law in ONE call: the viewer's own marker paint
        # hides in its eye view (own_vis); every other agent's paint
        # always shows. then the ordinary viewport switch.
        key = views[v_i]
        own_vis(marker_prims, UsdGeom,
                key.split(":", 1)[1] if key.startswith("eye:") else None)
        if vp is not None:
            try:
                vp.camera_path = cams[key]
            except Exception as e:
                print(f"WARNING: viewport camera switch failed: {e}")
    set_view()

    # ---- STREAM serve (--stream): enable the INSTALLED ext that owns
    # the framebuffer capture. settings FIRST — its startup builds the
    # server from them (grammar read off the shipped extension.toml /
    # docs, re-proven by --stream-check); capture/encoding is ALL its,
    # this file never touches a frame. HUD overlay + cams ride the one
    # presented picture automatically — that is the whole reason we
    # enable the ext instead of building anything.
    if args.stream:
        try:
            import carb.settings
            import omni.kit.app
            s = carb.settings.get_settings()
            base = "exts/omni.kit.livestream.app/primaryStream/"
            s.set(base + "streamType", "webrtc")
            s.set(base + "signalPort", int(args.stream_signal_port))
            s.set(base + "streamPort", int(args.stream_port))
            s.set(base + "allowDynamicResize", True)
            omni.kit.app.get_app().get_extension_manager() \
                .set_extension_enabled_immediate(LIVESTREAM_EXT, True)
            stream_ok = True
            print(f"STREAM: {LIVESTREAM_EXT} ENABLED — the WHOLE app "
                  "framebuffer (viewport + HUD) is served over WebRTC; "
                  f"signal TCP {args.stream_signal_port} / media UDP "
                  f"{args.stream_port} (kit moves the pair on a port "
                  "collision and says so in its own log).", flush=True)
        except Exception as e:
            print(f"WARNING: STREAM_UNAVAILABLE — {LIVESTREAM_EXT} could "
                  f"not be enabled ({e}); the window plays LOCALLY only "
                  "— degraded, never silent.", flush=True)

    # ---- keyboard acquisition — the ISAAC 6.2 LAW (the first visual
    # run died on the old shape, see the header's COMPAT section):
    # get_default_app_window().get_keyboard() + carb.input. here the
    # app-window keyboard is only the FALLBACK device (streamed keys
    # arrive on their own injected device — see the subscription
    # below); event kinds stay KEY_PRESS / KEY_REPEAT / KEY_RELEASE.
    try:
        import carb.input
        input_if = carb.input.acquire_input_interface()
    except Exception as e:
        print(f"WARNING: keyboard interface unavailable ({e}) — running "
              "unattended: the mission plays through at --speed and the "
              "console ticker still narrates")
    if input_if is not None:
        try:
            import omni.appwindow
            keyboard = omni.appwindow.get_default_app_window().get_keyboard()
        except Exception as e:
            print(f"NOTE: app-window keyboard unavailable ({e}) — local "
                  "keys are out (expected under --no-window); streamed "
                  "keys still ride the device-agnostic subscription")

    wait_first = args.stream and stream_ok and not args.stream_nowait
    # ENTRY 8N, requirement 7+8: the OPTIONAL PRESENTATION PLAYBACK
    # INTERVAL (--cine-interval T0:T1, validated/parsed once in main).
    # It moves ONLY where this window STARTS and where it STOPS.
    # Every ledger, the 300 s position rows, the frame->sim-t sidecar
    # law and the HUD's "t=…/{mission.t_end:g} s" denominator are
    # UNCHANGED — the interval is a window ON the mission, never a
    # cut of it. With NO interval the FULL mission plays: nothing
    # auto-cuts at t=60, so the rule arm's POST-GOAL rover work (the
    # 8L pair: comms restore at 62.6/128.4 s, the slab shove at
    # 219 s) stays showable — the author's requirement 8 in code.
    cine_iv = getattr(args, "cine_interval_pair", None)
    follow_iv = getattr(args, "follow_interval_pair", None)
    _iv = follow_iv if follow else cine_iv
    play_lo = (max(mission.t0, _iv[0]) if _iv else mission.t0)
    horizon = (min(mission.t_end, _iv[1]) if _iv else mission.t_end)
    if cine_iv is not None:
        print(f"CINE INTERVAL: this window plays t in "
              f"[{play_lo:g}, {horizon:g}] of the mission's "
              f"[{mission.t0:g}, {mission.t_end:g}] s — NOTHING is "
              "cut: every ledger, the sidecar and the HUD "
              "denominator keep the FULL span; only this playback's "
              "start/stop moves (seek [, ] and SPACE stay inside "
              "the interval).", flush=True)
    if follow:
        # ASSET 8W: the track is computed HERE — after the stage scan
        # (the blocker set trees are IN), before the loop, before a
        # single render cycle. Either the whole interval has a full-
        # pass candidate at EVERY grid tick (accepted: per-frame
        # placement is a LOOKUP of this plan, so what the pixels obey
        # is exactly what tools/e8w_certify.py and the sidecar replay),
        # or the recording is REFUSED with a named table. There is no
        # third branch: no wide fallback, no distant overview — the
        # brief's explicit-report law, in code.
        if not scan_rows:
            print("FOLLOW PATH REFUSED: the stage visibility scan "
                  "found ZERO blocker rows — certifying a continuous "
                  "path against an empty set would be a claim about a "
                  "world the rays never saw. Nothing was rendered.")
            return 1
        _fkind = diag_law.body_kind(kinds, tools, follow)
        _fo3 = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                cine_law.apw_v(cine_law.FOLLOW_APW_H, cine_res))
        follow_grid = cine_law.cine_grid_times(play_lo, horizon,
                                               args.follow_dt)
        _frows, _ffails = follow_law.hover_track(
            follow, mission.pose_at, _fkind, follow_grid, _fo3,
            cine_res, ground=ground_fn, blockers=scan_rows,
            near=follow_law.CLIP_NEAR, far=follow_law.CLIP_FAR)
        if _ffails:
            print(f"FOLLOW PATH REFUSED — no usable CONTINUOUS hover-"
                  f"follow path for {follow} over "
                  f"[{play_lo:g},{horizon:g}] at {args.follow_dt:g} s: "
                  f"{len(_ffails)} of {len(follow_grid)} grid ticks "
                  "have NO full-pass candidate (a continuous path "
                  "with jumps is not this mode — and it will NOT "
                  "quietly retreat to a distant overview):")
            for x in _ffails[:40]:
                _bl = ((x.get("visibility") or {}).get("hits")
                       or [])
                print(f"  t={x['t']:7.2f}  failed: "
                      f"{'+'.join(x['failed']):32} "
                      f"blockers: {', '.join(_bl[:3]) or '-'}",
                      flush=True)
            print("  The track and the blockers are REPORTED, per the "
                  "brief; adjust the interval (or accept that the "
                  "trees own it). Nothing was recorded; no GPU frame "
                  "was spent beyond the stage setup.", flush=True)
            return 1
        follow_rows = _frows
        follow_by_t = {round(r["t"], 9): r for r in follow_rows}
        _fs = follow_law.track_stats(follow_rows)
        print(f"FOLLOW TRACK: {follow} over "
              f"[{play_lo:g},{horizon:g}] — {_fs['n']} ticks ALL full-"
              f"pass (frustum/clip/follow-band/centered/cam_clear/"
              f"visibility): subject fill {_fs['frac_min']:.1%}.. "
              f"{_fs['frac_max']:.1%} of frame (8N band 26-42%), "
              f"standoff {_fs['dh_min']:.1f}..{_fs['dh_max']:.1f} m, "
              f"max per-step camera displacement "
              f"{_fs['cam_step_max']:.2f} m, max bearing step "
              f"{_fs['az_step_max']:.1f} deg "
              f"(continuity-first ladder — the 'jittery/cuts' the "
              "author named cannot return). Track sidecar "
              "follow_track.jsonl rides the recording.", flush=True)
    # ENTRY 8T (author-approved 8S diagnosis): in UNATTENDED
    # --offscreen --record --cine the RECORDER drives the clock on an
    # EXACT SIM grid (t = play_lo + n x --cine-dt, endpoint capped
    # IN). WHY this is honest, not a teleport: the wall-clock advance
    # (speed x dt, MAX_FRAME_DT clamp) is the VIEWER honesty law —
    # unrendered wall time must never buy playback time for a human
    # who never saw those frames. Offscreen with the recorder ON has
    # no viewer, and LEVEL-2 playback is scripted pose rows (pose_at
    # nearest-row, NO interpolation): nothing in the world depends on
    # wall time, so EVERY grid point is a frame the run really
    # renders. Interactive playback (any window, record OFF, or no
    # --cine) keeps the wall-clock law UNTOUCHED. The 8S recording
    # (45 frames instead of 361) is what the floor-gate + wall-driven
    # clock produced; density is now LAW, and the pass COUNTS its
    # own frames against the expected grid.
    grid_dt = args.follow_dt if follow else args.cine_dt
    cine_grid = bool((args.cine or follow) and args.offscreen
                     and args.record)
    _grid_exp = (len(cine_law.cine_grid_times(play_lo, horizon,
                                              grid_dt))
                 if cine_grid else None)
    if cine_grid:
        print(f"{'FOLLOW' if follow else 'CINE'} GRID: this UNATTENDED "
              f"record pass drives the "
              f"clock: t = {play_lo:g} + n x {grid_dt:g} sim s, "
              f"one frame per step, endpoint {horizon:g} included — "
              f"exactly {_grid_exp} cadence frames expected. The "
              "wall-clock tempo (speed / MAX_FRAME_DT) is the viewer "
              "honesty law and no longer moves the frame count here; "
              "real capture times still ride every row.", flush=True)
    _kev = mission.key_events()
    # ENTRY 8T, requirement 7: with an interval the event INDEX
    # starts INSIDE the window. The 8S pass started t at 39.0 with
    # ev_i=0, so its first crossing batch replayed 26 pre-interval
    # key events (t=0.1..37.x) as one shared still "at" 39.0 — rows
    # naming moments that did NOT happen at the capture time. They
    # stay in the FULL key-event index events.jsonl writes (law
    # unchanged); only this PLAYBACK's narration/shots start where
    # the window starts. An event exactly AT the interval start is IN.
    _evi0 = (cine_law.cine_first_event_i(_kev, play_lo)
             if cine_iv is not None else 0)
    if _evi0:
        print(f"CINE INTERVAL: {_evi0} key event(s) before t="
              f"{play_lo:g} sit OUTSIDE this window — not narrated, "
              "not shot; the FULL key-event index still rides "
              "events.jsonl unchanged.", flush=True)
    state = {"t": play_lo, "playing": not wait_first,
             "speed": args.speed,
             "rec": args.record, "ended_printed": False, "rec_n": 0,
             "last_rec": 0.0, "last_overlay": 0.0, "hud_sig": None,
             "quit_by_key": False, "stream_wait": wait_first,
             "follow_i": 0, "edits_printed": 0,
             # entry 14: WHO the viewer is inspecting (TAB cycles the
             # agents() list), and clean view (V hides the overlay —
             # the burned caption keeps the honesty line regardless).
             "focus_i": 0, "clean_view": False,
             # entry 20: RESEARCH MODE (M) — the overlay shows the FOCUS
             # agent's card instead of the mission HUD; and the EVENT
             # index the screenshots ride (law: observe.key_events,
             # reached through replay_law — the window never invents a
             # moment). The index is monotonic per session: scrubbing
             # back does NOT re-narrate or re-shoot a crossed moment.
             "research": False, "key_ev": _kev,
             "ev_i": _evi0, "ev_shots": 0,
             # entry 41b --cine: the SIM-cadence recorder and the live
             # cine-camera state (name-tag projection reads it).
             # entry 8T: grid_n counts CAPTURED grid steps in the
             # unattended record pass (the clock anchor is play_lo —
             # the grid is ANCHORED t_lo + n x dt, never accumulated).
             "last_rec_t": -1e9, "grid_n": 0, "cine_state": None,
             "cine_seg_id": None,
             "rec_caps": []}          # per-frame caption rows for the
                                      # recording events sidecar
    if state["stream_wait"]:
        print("STREAM: playback PAUSED until the Streaming Client "
              "connects (SPACE starts it anyway; --stream-nowait skips "
              "the wait).", flush=True)

    def next_row(t, fwd=True):
        cand = []
        for ts in mission.ts.values():
            for tt in (ts if fwd else reversed(ts)):
                if (tt > t) if fwd else (tt < t):
                    cand.append(tt)
                    break
        return (min(cand) if fwd else max(cand)) if cand else t

    def dump_hud():
        for ln in mission.hud_lines(state["t"]):
            print(ln)

    def focus_agent():
        return mission.agents()[state["focus_i"] % len(mission.agents())]

    def dump_log():
        print(f"--- mission log to t={state['t']:.1f} ---")
        for ln in mission.event_lines(state["t"]):
            print(ln)
        # entry 14: the MERGED timestamped feed (requirement 3): one
        # timeline of decisions + non-HELLO sends + link/drop events +
        # ledgered edits + shutdowns — HELLOs are keepalives and ride
        # the fix view instead (the law lives in src/observe.py).
        print(f"--- merged feed to t={state['t']:.1f} "
              "(decisions + comms + net; HELLOs ride the fix view) ---")
        for _, ln in mission.feed_lines(state["t"]):
            print("  " + ln)

    def inspect():
        st = mission.state_at(state["t"])
        print(f"--- inspect @ {state['t']:.1f} ---")
        dump_hud()
        # entry 14 (requirement 2): the FOCUS agent's knowledge panel —
        # beliefs with age/grade, task, authority seat, comms status,
        # recent decisions; anything the ledgers never recorded prints
        # UNKNOWN (observe.py law — no invented thoughts).
        who = focus_agent()
        print(f"--- knowledge panel: {who} @ t={state['t']:.1f} "
              "(PLAYBACK: recorded rows, not live thought) ---")
        for ln in mission.panel_lines(who, state["t"]):
            print("  " + ln)
        for tk in st["tasks"]:
            print(f"  chain {tk['hand']}->{tk['site']} mid={tk['mid']} "
                  f"sent={tk['msg']} delivered={tk['delivered_at']} "
                  f"answered={tk['answered_at']} yes={tk['answer_yes']} "
                  f"work={tk['work']} "
                  f"issuer@issue_t={mission.policy.map_at(tk['t_issue'])['assignment']}")

    def on_key(e):
        nonlocal v_i, rec_dir
        if e.type == carb.input.KeyboardEventType.KEY_REPEAT:
            return                          # autorepeat is its OWN kind:
                                            # ignoring it IS the kill
        if e.type != carb.input.KeyboardEventType.KEY_PRESS:
            return                          # releases/CHAR never act
        K = carb.input.KeyboardInput
        if e.input == K.SPACE:
            state["stream_wait"] = False   # a HUMAN pressed SPACE: the
                                           # connect-wait is moot either way
            if not state["playing"] and state["t"] >= horizon:
                # ENTRY 8N: AT the interval end (or the mission's own
                # final row, where horizon == t_end under no knob)
                # there is NO row after this to play. The advance
                # loop can never move t past horizon, and the stream
                # path already refuses exactly this resume
                # (on_client_connected) — a key that prints "[resume]"
                # and then plays NOTHING is a lie to the viewer, so
                # the key reports the edge instead. The session's own
                # completion block still owns the ending line.
                _lbl = "interval" if horizon < mission.t_end else "mission"
                print(f"[{_lbl} END] t={state['t']:.1f} — SPACE has "
                      "nothing to resume; [ or ] to seek back inside, "
                      "R to record")
            else:
                state["playing"] = not state["playing"]
                print(f"[pause] t={state['t']:.1f}"
                      if not state["playing"] else "[resume]")
        elif e.input == K.C:
            v_i = (v_i + 1) % len(views)
            set_view()
            print(f"[view] {views[v_i]}")
        elif e.input == K.F:
            state["follow_i"] = (state["follow_i"] + 1) % len(follows)
            who = follows[state["follow_i"]]
            if who is None:
                ooh[0].Set(Gf.Vec3f(cx, cy, fit_z))
                print("[follow] OFF — overhead frames the whole mission "
                      "again")
            else:
                if views[v_i] != "overhead":
                    v_i = views.index("overhead")
                    set_view()
                print(f"[follow] overhead now tracks {who} "
                      f"({colors[who][1]})")
        elif e.input == K.TAB:
            state["focus_i"] = (state["focus_i"] + 1) % len(mission.agents())
            who = focus_agent()
            print(f"[focus] {who} — I prints its knowledge panel at the "
                  "current t (TAB cycles: "
                  + ", ".join(mission.agents()) + ")")
        elif e.input == K.V:
            state["clean_view"] = not state["clean_view"]
            vis = not state["clean_view"]
            try:
                overlay.set_visible(vis)
            except Exception:
                try:
                    overlay.visible = vis
                except Exception:
                    pass
            if state["clean_view"]:
                print("[clean view] ON — overlay hidden; recordings "
                      "STILL burn the caption (honesty line included)")
            else:
                print("[clean view] OFF — overlay back on")
        elif e.input == K.M:
            # entry 20 RESEARCH MODE: the overlay text becomes the
            # FOCUS agent's card (every field labeled, UNKNOWN where
            # the ledgers never recorded — the law lives in observe,
            # this file only paints it). V still clean-cuts EVERYTHING;
            # the burned caption never changes.
            state["research"] = not state["research"]
            if state["research"]:
                who = focus_agent()
                # a card you cannot see is no card: if V had hidden
                # the overlay, M brings it back (clean view OFF).
                state["clean_view"] = False
                if overlay is not None:
                    try:
                        overlay.set_visible(True)
                    except Exception:
                        try:
                            overlay.visible = True
                        except Exception:
                            pass
                print(f"[research card] ON — overlay now shows {who}'s "
                      f"card at t={state['t']:.1f} (TAB cycles focus: "
                      + ", ".join(mission.agents()) + "; C cams; I "
                      "prints it to the console too; V clean-cuts all "
                      "overlays; M off returns the mission HUD)")
            else:
                print("[research card] OFF — mission HUD back")
        elif e.input == K.COMMA:
            # ENTRY 8N: manual seek stays INSIDE the presentation
            # interval when one is set (the interval is the window's
            # promise to the viewer); with no interval play_lo/
            # horizon are the mission's own edges — unchanged law.
            state["t"] = max(play_lo, min(horizon,
                                          next_row(state["t"],
                                                   fwd=False)))
        elif e.input == K.PERIOD:
            state["t"] = max(play_lo, min(horizon,
                                          next_row(state["t"],
                                                   fwd=True)))
        elif e.input == K.LEFT_BRACKET:
            state["t"] = max(play_lo, state["t"] - 10.0)
        elif e.input == K.RIGHT_BRACKET:
            state["t"] = min(horizon, state["t"] + 10.0)
        elif e.input == K.MINUS:
            state["speed"] = max(1.0, state["speed"] / 2)
            print(f"[speed] {state['speed']:.1f} sim s per real s")
        elif e.input in (getattr(K, "EQUAL", None), getattr(K, "EQUALS", None)):
            state["speed"] *= 2
            print(f"[speed] {state['speed']:.1f} sim s per real s")
        elif e.input == K.R:
            state["rec"] = not state["rec"]
            if state["rec"] and rec_dir is None:
                rec_dir = (Path(args.out_dir) / "isaac"
                           / "visual_recording" / time.strftime("%Y%m%d_%H%M%S"))
                rec_dir.mkdir(parents=True, exist_ok=True)
                print(f"[record ON -> {rec_dir}]")
            else:
                print(f"[record {'ON' if state['rec'] else 'OFF'}]")
        elif e.input == K.I:
            inspect()
        elif e.input == K.L:
            dump_log()
        elif e.input in (K.Q, K.ESCAPE):
            state["quit_by_key"] = True
            # THE SUPPORTED SHUTDOWN (the author's stream session: Q
            # crashed with AttributeError — this build's SimulationApp
            # has NO quit() method at all; its shipped surface is
            # close()/is_running()/is_exiting(), and NVIDIA's OWN
            # comment in simulation_app.py names post_quit() as the
            # way Kit's run loop stops before close()). Q stops the
            # LOOP only: is_running() flips False, the while exits
            # clean, and main() still owns the ONE close() call —
            # the shutdown law unchanged.
            try:
                import omni.kit.app
                omni.kit.app.get_app().post_quit()
            except Exception as ex:
                print(f"NOTE: omni.kit.app post_quit unavailable ({ex}) "
                      "— trying the carb quit flag")
                try:
                    # THE `as` FORM IS THE SCOPING LAW HERE, not style:
                    # a bare `import carb.app` inside THIS function binds
                    # `carb` as a LOCAL of on_key, so Python reads EVERY
                    # `carb` name in the function as that local — and
                    # the function's FIRST line (the KEY_REPEAT check)
                    # then raises UnboundLocalError on EVERY keystroke
                    # (the author's stream session, 2026-11-23: the Q
                    # fallback shadowed the whole keyboard; every text
                    # guard stayed green because the bug is a COMPILER
                    # scoping fact — only INVOKING the callback sees it;
                    # tests/test_visual_keyboard.py now invokes it).
                    import carb.app as _carb_app
                    _carb_app.set_should_quit(True)
                except Exception:
                    print("NOTE: no loop-stop flag available — Q set the "
                          "key flag; close the window (or the client) to "
                          "end the session — the ONE close() in main() "
                          "still owns teardown")

    # ---- subscribe DEVICE-AGNOSTIC: the webrtc ext's InputHandler maps
    # the client's keycodes to carb::input::KeyboardInput and injects
    # through carb.input (proven in the shipped binary by --stream-
    # check), so ONE subscription answers local window keys AND streamed
    # keys — same bindings, same KEY_REPEAT kill, no second keyboard law.
    # entry 9's app-window keyboard path below is the FALLBACK only.
    if input_if is not None:
        try:
            def on_input_event(ev):
                if ev.deviceType == carb.input.DeviceType.KEYBOARD:
                    on_key(ev.event)
            any_sub = input_if.subscribe_to_input_events(on_input_event)
        except Exception as e:
            print(f"NOTE: device-agnostic input subscription unavailable "
                  f"({e}) — falling back to the app-window keyboard law")
        if any_sub is None and keyboard is not None:
            try:
                kb_sub = input_if.subscribe_to_keyboard_events(keyboard,
                                                               on_key)
            except Exception as e:
                print(f"WARNING: keyboard subscription failed ({e}) — "
                      "running unattended (console ticker narrates)")

    # ---- connect gate: the webrtc plugin publishes these two carb
    # events (their NAMES exist in the shipped binary, proven by
    # --stream-check); carb.events.type_from_string + by-type pop is the
    # shipped subscription shape. detection unavailable => don't wait —
    # the mission never hangs on a feature we could not confirm.
    if stream_ok:
        try:
            import carb.events
            ev_stream = carb.events.get_events_interface() \
                            .create_event_stream()

            def on_client_connected(e):
                print("[stream] client CONNECTED — keys/cams/HUD ride "
                      "the controls printed above", flush=True)
                if state["stream_wait"]:
                    state["stream_wait"] = False
                    state["playing"] = state["t"] < horizon
                    print(f"[stream] playing from t={state['t']:.1f}",
                          flush=True)

            def on_client_disconnected(e):
                print("[stream] client DISCONNECTED — mission state "
                      "kept; reconnect to keep watching (Q still quits)",
                      flush=True)

            for ev_name, fn in ((STREAM_CONNECTED, on_client_connected),
                                (STREAM_DISCONNECTED,
                                 on_client_disconnected)):
                ev_subs.append(
                    ev_stream.create_subscription_to_pop_by_type(
                        carb.events.type_from_string(ev_name), fn))
        except Exception as e:
            print(f"NOTE: stream connect detection unavailable ({e}) — "
                  "not waiting for a client", flush=True)
            if state["stream_wait"]:
                state["stream_wait"] = False
                state["playing"] = True

    # ---- overlay (omni.ui 3.3.10 — text is a PROPERTY on Label; the
    # first visual run died on the old model-attribute path, see the
    # header's COMPAT section. word_wrap is the shipped kwarg).
    overlay = labels = None
    if not args.no_hud_window:
        try:
            import omni.ui as ui
            # 40 labels + a roomier window: the mission HUD fits ~14,
            # the RESEARCH CARD runs ~30 labeled lines + 8 SECTION
            # headers (entry 23) — one overlay, two texts, still ONE
            # picture for --stream. the 2026-11-24 GPU session ruled
            # 13 px in a 640 px window "difficult to read" at typical
            # Streaming Client resolutions: font size is now an author
            # knob (--hud-font, default 17) and the window grows to
            # match; the card's own section headers organize it, the
            # word_wrap law keeps long UNKNOWN-with-reason lines inside.
            overlay = ui.Window("LEVEL 2 PLAYBACK — not live isaac control",
                                width=780, height=660, visible=True)
            with overlay.frame:
                with ui.VStack(spacing=2):
                    labels = [ui.Label("", word_wrap=True,
                                       style={"font_size": args.hud_font})
                              for _ in range(40)]
        except Exception as e:
            print(f"NOTE: omni.ui overlay unavailable ({e}) — the HUD "
                  "still narrates the console and is burned into "
                  "recordings")

    # ---- recording machinery: rp+annotator per view, made lazily,
    # driven ONLY by rep.orchestrator.step (the proven fill law).
    rps, anns = {}, {}

    def ensure_rp(view_key):
        if view_key in rps:
            return
        res = (cine_res if view_key in ("cine", "follow") else
               (1280, 720) if view_key == "overhead" else
               (min(int(mission.man["agents"][
                        view_key.split(":")[1]]
                        ["rig"]["res_x"]), args.rec_res),) * 2)
        # ASSET 8W: the follow cam renders at cine_res — the EXACT
        # res the follow_law placements were checked at (the session
        # computed optics + bands + projections against cine_res at
        # setup; a render product at a different res keeps the 16:9
        # aspect but the pixels must match the checked geometry
        # exactly, so the SAME tuple rides both sides of the law).
        rps[view_key] = rep.create.render_product(cams[view_key], res)
        ann = rep.AnnotatorRegistry.get_annotator("rgb")
        ann.attach([rps[view_key]])
        anns[view_key] = ann

    def rec_step():
        vkey = views[v_i]
        ensure_rp(vkey)
        rep.orchestrator.step()
        arr = anns[vkey].get_data(do_array_copy=True)
        if arr is None:
            print("RECORD: annotator gave no frame — skipping this one "
                  "(never silent, never a black stand-in)")
            return
        arr = np.asarray(arr)
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        im = Image.fromarray(np.ascontiguousarray(arr[..., :3]))
        cap = _caption(mission.hud_lines(state["t"]))
        # ASSET 8W: the follow mode burns the MINIMAL hover HUD
        # (honesty line + controller + robot + sim time — the author's
        # exact text budget) and NO name tags (the followed robot is
        # named in the HUD row; painting every agent's label is the
        # event-cut mode's "which robot is which" apparatus, and 8W
        # asked for minimal text). The full technical caption still
        # rides the sidecar row below (auditor's byte target UNMOVED).
        hud = (cine_law.hover_hud(state["t"], mission.t_end, follow,
                                  mission.engine_note())
               if follow else
               (_cine_hud(state["t"]) if args.cine else None))
        if hud is not None:
            # --cine burns the MINIMAL mission HUD (edges only, slim
            # translucent strips) instead of the 4-line technical
            # caption — but `cap` above STILL rides every sidecar row
            # (the entry-41 auditor re-derives it at the stored t and
            # compares byte-for-byte: the complete technical audit
            # stays in the LOGS, exactly as the author's brief demands;
            # the honesty line stays IN the pixels, in row 1).
            cine_law.burn_hud(im, hud)
            if args.cine:
                cine_law.draw_tags(im, _cine_tags(state["t"]))
        else:
            _burn_caption(im, cap)  # ONE readable rendering law, BOTH
                                    # capture paths (self-check counts 2)
        name = f"frame_{state['rec_n']:05d}_{vkey.replace(':', '_')}.png"
        im.save(rec_dir / name)
        # requirement 6: the recording keeps the EVENT record beside
        # the video — this frame's sim time, view and exact caption,
        # so any later ffmpeg copy can be read against the same rows.
        # the row carries BOTH clocks: t is the sim time (the time law,
        # entry 18) and wall is when the frame was REALLY captured (new,
        # 2026-11-24 — the encoder's honest evidence that frames ride
        # the viewer's tempo: at --speed 40 one frame is ~8 sim s apart,
        # at --speed 5 ~1 s; pause/seek spacing all measurable from wall)
        row = {"frame": name, "t": round(state["t"], 3),
               "wall": round(time.time(), 3),
               "view": vkey, "caption": cap}
        if hud is not None:
            # the BURNED presentation text rides the row too (named
            # separately — the auditor compares "caption", the
            # technical law; nothing it reads moved):
            row["hud_burned"] = hud
            _cs = state.get("cine_state")
            if _cs:
                row["seg"] = {"mode": _cs[3]["mode"],
                              "subject": _cs[3]["subject"],
                              "why": _cs[3]["why"]}
            _fr = state.get("follow_row")
            if follow and _fr is not None:
                # the track row this frame OBEYED rides the sidecar
                # (camera pos, standoff, bearing, the six shipped
                # check names) — an auditor reads the pixels AND the
                # arithmetic they came from, per frame.
                row["follow"] = {
                    "mode": "hover-follow", "subject": follow,
                    "cam": [round(v, 3) for v in _fr["pos"]],
                    "dh_m": round(_fr["dh_m"], 3),
                    "az_deg": round(_fr["az_deg"], 2),
                    "elev_deg": _fr["elev_deg"],
                    "maxdim_frac": _fr["px"]["maxdim_frac"],
                    "checks": _fr["checks"]}
        state["rec_caps"].append(row)
        state["rec_n"] += 1

    def _view_agent(vkey):
        return vkey.split(":", 1)[1] if vkey.startswith("eye:") else None

    def capture_event(batch):
        """entry 20; made USEFUL 2026-11-24. an automatic SCREENSHOT of
        an important moment, taken the frame the clock crosses its row
        (the index is observe.key_events — the same law the package's
        events.jsonl writes). Three flaws the author's first full
        recording exposed, fixed HERE:
          * WRONG CAMERA for the event: the shot rode whatever view the
            VIEWER held — the rover_b discovery shot was taken from the
            viewer's rover_a eye, showing a dark street 43 m from the
            site instead of the discovery. The shot now switches to the
            EVENT AGENT'S OWN eye cam when the event names an agent
            that has one (raw view, NOT re-aimed — the entry-14 law
            that the window never restages a marker look stays whole;
            the agent's own view at its own crossing t is exactly what
            its rows say it faced). Events with no camera owner (c2,
            link rows, faults on non-cam agents) ride the current view.
          * DUPLICATE stills: events crossing in ONE clock iteration
            produced pixel-identical shots (15 such twins on disk —
            e.g. two comms_restore rows at t=194.9 naming different
            PAIRS). ONE shot per crossing batch now; every event in the
            batch still gets its OWN sidecar row (kind frame +
            event_*), twins pointing at the SAME picture with
            shares_shot:true — the information is in the rows, the
            duplicate bytes add none.
          * UNGREPABLE names: partition events named component LISTS;
            _safe() collapses the punctuation and the VIEW now rides
            the name (author's list: agent, camera, sim time, event).
        The caption law is unchanged (first 4 HUD lines AT the crossing
        t, so caption and picture agree); the sidecar row still carries
        the ROW's t (row_t) beside the frame's t — the pause-the-video-
        to-the-ledger-row sync. own_vis is applied FOR THE SHOT'S VIEW
        (a cam at its own body center inside its own single-sided
        sphere renders EXACTLY black — the eye-black law) and restored
        to the viewer's view after."""
        prim = batch[0]
        vkey = (f"eye:{prim['agent']}" if f"eye:{prim['agent']}" in cams
                else views[v_i])
        ensure_rp(vkey)
        own_vis(marker_prims, UsdGeom, _view_agent(vkey))
        rep.orchestrator.step()
        try:
            arr = anns[vkey].get_data(do_array_copy=True)
        finally:
            # the viewer's own-view paint law is RESTORED no matter how
            # the shot ended — an event shot must not leave the VIEWER's
            # overhead view with its own agent hidden (or not)
            own_vis(marker_prims, UsdGeom, _view_agent(views[v_i]))
        if arr is None:
            print(f"RECORD: event shot {prim['kind']}@{prim['t']:g} "
                  "skipped (annotator gave no frame) — never silent, "
                  "never a black stand-in", flush=True)
            return
        arr = np.asarray(arr)
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        im = Image.fromarray(np.ascontiguousarray(arr[..., :3]))
        cap = _caption(mission.hud_lines(state["t"]))
        if args.cine:
            # --cine: the minimal HUD rides the still too; the bottom
            # HUD BAND already carries these crossed rows verbatim, so
            # the separate callout band would paint the SAME words
            # twice at the same edge — no second band.
            hud = _cine_hud(state["t"])
            cine_law.burn_hud(im, hud)
        else:
            _burn_caption(im, cap)  # ONE readable rendering law, BOTH
                                    # capture paths (self-check counts 2)
            _burn_callout(im,
                          [presentation.event_callout(e)
                           for e in batch[:2]]
                          + ([f"+ {len(batch) - 2} more recorded events "
                             "share this instant — see the sidecar rows"]
                             if len(batch) > 2 else []))
        evdir = rec_dir / "events"
        evdir.mkdir(parents=True, exist_ok=True)
        base = (f"event_{_safe(prim['kind'])}_t{prim['t']:08.1f}_"
                f"{_safe(prim['agent'])}_{_safe(vkey)}")
        name = base + ".png"
        dup = 2
        while (evdir / name).exists():
            name = f"{base}_{dup}.png"
            dup += 1
        im.save(evdir / name)
        state["ev_shots"] += 1
        for j, evd in enumerate(batch):
            row = {"frame": f"events/{name}",
                   "t": round(state["t"], 3),
                   "row_t": evd["t"], "view": vkey,
                   "event_kind": evd["kind"],
                   "event_agent": evd["agent"],
                   "event_text": evd["text"],
                   "caption": cap}
            if args.cine:
                row["hud_burned"] = hud
            if j:
                row["shares_shot"] = True   # same instant, same picture,
            state["rec_caps"].append(row)   # its own LEDGER row

    if state["rec"]:
        rec_dir = (Path(args.out_dir) / "isaac" / "visual_recording" /
                   time.strftime("%Y%m%d_%H%M%S"))
        rec_dir.mkdir(parents=True, exist_ok=True)

    # ---- the loop. apply() sets prims from the LEDGERS at t
    # (nearest-row law, no invented interpolation); law_visible keeps
    # the shove clears honest; the console ticker prints HUD on change.
    def apply():
        t = state["t"]
        rpmod.law_visible(t, oc_prims, removed_at, UsdGeom)
        # the painted beams clear with their pile: the SAME tie as
        # law_visible's `removed_at <= t` (a view AT the clear
        # instant sees through), applied to the wreck group's beam
        # Xforms — round four, because the group is a Scope (not
        # imageable) the handles ride each child, and because an
        # overview that postdates the shove must not film floating
        # wreckage (wreck_imgs is [] without --cine: no-op there).
        for _img, _ct in wreck_imgs:
            if _ct <= t:
                _img.MakeInvisible()
            else:
                _img.MakeVisible()
        for a in mission.agents():
            p = mission.pose_at(a, t)
            if p:
                if args.cine or follow:
                    # compound body: ONE heading Xform carries every
                    # part (the blade/arms/nose turn with the derived
                    # yaw — visible heading is part of the brief).
                    # heading_orient = UPRIGHT spin about world Z —
                    # cone_orient here would TOPPLE the robot (entry
                    # 41c fix, caught by --gfx-check EXECUTING the
                    # bound math before any --cine pixel existed;
                    # the upright assertion in item 8 keeps it fixed)
                    btr, bor = ops[a]
                    btr.Set(Gf.Vec3f(p[0], p[1], p[2]))
                    bor.Set(heading_orient(p[3], Gf))
                    mops[a][2].Set(Gf.Vec3f(p[0], p[1], p[2] - 2.1))
                    continue
                ops[a].Set(Gf.Vec3f(p[0], p[1], p[2]))
                ctr, orn, rtr = mops[a]
                ctr.Set(Gf.Vec3f(p[0], p[1], p[2]))
                # the SAME derived yaw the eye cams ride (one heading
                # law), through the installed-binding-safe cone law:
                orn.Set(cone_orient(p[3], Gf))
                rtr.Set(Gf.Vec3f(p[0], p[1], p[2] - 2.1))
        who = follows[state["follow_i"]]
        if who and views[v_i] == "overhead":       # F-follow: the SAME
            p = mission.pose_at(who, t)            # scripted overhead ops
            if p:                                  # C/set_view already
                ooh[0].Set(Gf.Vec3f(p[0], p[1], fit_z))   # drive — no new
        for a in mission.cam_agents():             # camera machinery
            p = mission.pose_at(a, t)
            if p:
                yaw = math.radians(p[3])
                tr, orn = cops[a]
                tr.Set(Gf.Vec3f(p[0], p[1], p[2]))       # translate BEFORE
                orn.Set(rpmod.look_at_orient(            # orient (pxr
                    math.cos(yaw), math.sin(yaw), 0.0,   # composes ops in
                    Gf))                                 # listed order)
        if args.cine and cine_ops is not None and cine_plan:
            # ROUND THREE: the review cam is PLACED by the verified
            # ladder (diag_law.place_closeup / place_wide), not
            # offset by fixed standoffs. Inputs are still ONLY the
            # pose rows, the manifest marker/pile boxes and the
            # session's own scan+terrain — the 41b reading (behind
            # the agent on its derived heading; the named site
            # bearing) survives as candidate ZERO of a search whose
            # every step is checked (frustum, clip, the mode's
            # framing band, center, cam_clear lens-vs-geometry,
            # 9-ray visibility vs the STAGE scan + 2 m
            # terrain samples). A missing pose/site still falls back
            # to WIDE honestly (the shot degrades, it never lies).
            seg = cine_law.segment_at(cine_plan, t)
            cand, opt = _cine_place(seg, t)
            # ENTRY 8N, requirement 5 (author: rover follow shots
            # "completely blocked", "cameras intersect geometry"):
            # a close-up candidate whose check set is NOT empty used
            # to be FILMED AS-IS — the partial "best" shot straight
            # through the branch. Now the segment falls back to the
            # SAFE WIDER camera (diag_law.wide_fallback_cand, the
            # same fit an overview gets, re-fit at this instant),
            # and the WHY (the failed check names + the close-up
            # inputs that failed) rides the record: the fallback is
            # a LAWFUL choice the recheck replays, not a hide. The
            # console speaks ONCE per segment, not per frame.
            fb = diag_law.wide_fallback_needed(cand, seg["mode"])
            if fb is not None:
                wc = diag_law.wide_fallback_cand(t, mission, kinds,
                                                 cine_res, tools,
                                                 ground_fn)
                wc["fallback_of"] = {"mode": seg["mode"],
                                     "failed": fb,
                                     "closeup_pos":
                                         list(cand["pos"])}
                if cand.get("inputs") is not None:
                    wc["inputs"]["fallback_of"] = cand["inputs"]
                if state.get("cine_fb_shown") != (id(seg),
                                                  tuple(fb)):
                    state["cine_fb_shown"] = (id(seg), tuple(fb))
                    print(f"CINE FALLBACK t={t:6.1f} "
                          f"{seg['mode']} seg: NO clear close-up "
                          f"angle ({'+'.join(fb)}) -> SAFE WIDER "
                          "camera (the close-up candidate is "
                          "recorded, never filmed through)",
                          flush=True)
                cand, opt = wc, tuple(wc["inputs"]["optics"])
            if cand is None:
                pos, look = WIDE[0], WIDE[1]
                foc, aph = WIDE[2][0], WIDE[2][1]
                opt = (foc, aph, cine_law.apw_v(aph, cine_res))
            else:
                pos, look = cand["pos"], cand["look"]
                foc, aph = opt[0], opt[1]
            if state["cine_seg_id"] != id(seg):   # optics move ONLY at
                state["cine_seg_id"] = id(seg)    # a cut (attr churn
                cine_prim.GetFocalLengthAttr().Set(float(foc))   # stays
                cine_prim.GetHorizontalApertureAttr().Set(float(aph))
                cine_prim.GetVerticalApertureAttr().Set(opt[2])  # per-cut)
            cine_ops[0].Set(Gf.Vec3f(pos[0], pos[1], pos[2]))
            cine_ops[1].Set(rpmod.look_at_orient(look[0] - pos[0],
                                                 look[1] - pos[1],
                                                 look[2] - pos[2], Gf))
            state["cine_state"] = (pos, look, opt, seg)
            # the CHOSEN candidate + its inputs ride the state so
            # _diag verifies (and report.json carries) the exact
            # search the pixels obeyed — the recheck replays THAT,
            # one law, N measurements, no drift.
            state["cine_cand"] = cand
        if follow and follow_by_t:
            # ASSET 8W LOOKUP law: in the grid pass t IS a grid point
            # (both sides compute min(hi, lo + n x dt) with identical
            # float arithmetic), so every frame obeys the PRE-
            # COMPUTED track row — the same rows follow_track.jsonl
            # carries and tools/e8w_certify.py re-derives. A human
            # window may hold t off-grid; then the nearest row is
            # ridden, LOUD once. No per-frame placement happens here:
            # the placement pass already RAN and passed at setup.
            r = follow_by_t.get(round(t, 9))
            if r is None and follow_rows:
                r = min(follow_rows, key=lambda q: abs(q["t"] - t))
                if not state.get("follow_nearest_said"):
                    state["follow_nearest_said"] = True
                    print("NOTE: t off the follow grid (interactive "
                          "window) — riding the nearest track row; "
                          "the unattended grid pass hits rows exactly",
                          flush=True)
            if r is not None:
                follow_ops[0].Set(Gf.Vec3f(r["pos"][0], r["pos"][1],
                                           r["pos"][2]))
                follow_ops[1].Set(rpmod.look_at_orient(
                    r["look"][0] - r["pos"][0],
                    r["look"][1] - r["pos"][1],
                    r["look"][2] - r["pos"][2], Gf))
                state["follow_row"] = r

    def _cine_place(seg, t):
        """ONE placement seam for the cine cam (see apply()). The
        ladder runs WHOLE per apply(): ~56 candidates x 9 rays x the
        scan set of pure-Python rejects — --diag pays it FIVE times
        (noise), the final-video pass pays it per frame. Honest cost
        note, not a silent bloat and not premature perf machinery:
        if the video pass needs a fast path, the seam is HERE — re-
        validate the previous frame's (di, ai) with ONE rayset_clear
        before falling into the full ladder — and it must keep the
        determinism teeth (same geometry -> same winner)."""
        if seg["mode"] == "follow":
            p = mission.pose_at(seg["subject"], t)
            if p is None:
                return None, None
            bx = diag_law.nominal_box(
                p, diag_law.body_kind(kinds, tools, seg["subject"]))
            center = tuple((bx[0][k] + bx[1][k]) / 2.0
                           for k in range(3))
            opt = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                   cine_law.apw_v(cine_law.FOLLOW_APW_H, cine_res))
            base_az = p[3] + 180.0        # behind the agent on its
                                          # OWN derived heading: the
                                          # 41b reading kept as the
                                          # ladder's ORIGIN — but
                                          # round four orders the
                                          # walk sun-side (author's
                                          # item 4: "adjusting the
                                          # camera angle and avoiding
                                          # foliage and excessive
                                          # shadow"; the 15:51
                                          # camera_rover luma was
                                          # 22.4, the darkest still
                                          # of the batch)
            cand = diag_law.place_closeup(
                center, bx, base_az, opt, cine_res, mode="follow",
                ground=ground_fn, blockers=scan_rows,
                sun_az_deg=diag_law.SUN_AZ_DEG)
            cand["inputs"] = {"mode": "follow",
                              "base_az_deg": base_az,
                              "sun_az_deg": diag_law.SUN_AZ_DEG,
                              "box": [list(bx[0]), list(bx[1])],
                              "optics": list(opt)}
            return cand, opt
        if seg["mode"] == "site" and seg["subject"] in mpos:
            # the SAME nominal subject box the law module defines
            # (marker + pile boxes STILL PRESENT at t — the edit law
            # read, not a fixed size): _diag measures the real prims
            # and the recheck replays from the stored box; three
            # ends, one site_nominal_box.
            bx = diag_law.site_nominal_box(mission, seg["subject"], t)
            if bx is None:
                return None, None
            center = tuple((bx[0][k] + bx[1][k]) / 2.0
                           for k in range(3))
            opt = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
                   cine_law.apw_v(cine_law.SITE_APW_H, cine_res))
            cand = diag_law.place_closeup(
                center, bx, cine_law.SITE_AZ_DEG, opt, cine_res,
                mode="site", ground=ground_fn, blockers=scan_rows,
                sun_az_deg=diag_law.SUN_AZ_DEG)
            cand["inputs"] = {"mode": "site",
                              "base_az_deg": cine_law.SITE_AZ_DEG,
                              "sun_az_deg": diag_law.SUN_AZ_DEG,
                              "box": [list(bx[0]), list(bx[1])],
                              "optics": list(opt)}
            return cand, opt
        # wide segment: the bisected fit, terrain-checked. The scan
        # set is NOT consulted for the wide law — a whole-cluster
        # overview is never "blocked by one tree" the way a 30 m
        # close-up was, and place_wide's own check is the fit. This
        # sentence is the honest statement of that limit in the
        # production path (the report's overview row shows fit +
        # onframe_frac; no overview visibility claim is made).
        # ROUND FOUR (author's item 2): the box is wide_box — mobile
        # hands + markers AT THE SHOT'S t (cluster_lists put the c2
        # node 300 m from the hands and the fit framed an empty map);
        # the base bearing is sun-side, and inputs RECORD it so the
        # recheck replays the identical bisect (item 1's lesson: the
        # two ends must read ONE box law or the measured-vs-nominal
        # pin can never be trusted, and the wide exemption died).
        wbox = diag_law.wide_box(mission, kinds, tools, t)
        opt = (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
               cine_law.apw_v(cine_law.WIDE_APW_H, cine_res))
        cand = diag_law.place_wide(wbox, opt, cine_res,
                                   az_deg=diag_law.SUN_AZ_DEG,
                                   ground=ground_fn)
        cand["inputs"] = {"mode": "wide",
                          "base_az_deg": diag_law.SUN_AZ_DEG,
                          "box": [list(wbox[0]), list(wbox[1])],
                          "optics": list(opt)}
        return cand, opt

    def _cine_hud(t):
        """the minimal mission HUD, harvested ENTIRELY from replay_law's
        own cited strings (engine_note / objective_line / status_line /
        net_line / state_at tasks / the crossed key-event rows). the
        window adds NO fact of its own; cine_law only LAYS OUT what the
        ledgers already say."""
        st = mission.state_at(t)
        evs = [e for e in state["key_ev"] if e["t"] <= t][-2:]
        return cine_law.hud_texts(
            t, mission.t_end, Path(args.out_dir).name,
            mission.engine_note(), mission.objective_line(),
            mission.status_line(st), mission.net_line(t),
            st["tasks"], evs)

    def _cine_tags(t):
        """agent name tags at the SAME camera basis the USD orient
        quaternion was built from (cine_law.cam_basis mirrors
        look_at_orient) — a tag that disagrees with the rendered pixels
        by a convention slip is exactly the PRESENT-1 class."""
        cs = state.get("cine_state")
        if not cs:
            return []
        pos, look, opt, _seg = cs
        out = []
        for a in mission.agents():
            p = mission.pose_at(a, t)
            if not p:
                continue
            # tag rides the TOP of that agent's OWN nominal box +
            # 0.8 m (round three: one source again — a hand-picked
            # 3.4/3.2 sat a metre below the eye rover's cam_head
            # and a metre above nothing in particular on the uav)
            kk = diag_law.body_kind(kinds, tools, a)
            lift = diag_law.CINE_NOMINAL_BOX[kk][1][2] + 0.8
            q = cine_law.project((p[0], p[1], p[2] + lift), pos, look,
                                 opt, cine_res)
            if q and (cine_res[0] * 0.02 < q[0] < cine_res[0] * 0.98
                      and cine_res[1] * 0.04 < q[1] < cine_res[1] * 0.93):
                out.append((q[0], q[1], a, colors[a][0]))
        return out

    def _diag() -> int:
        """entry 41c — FIVE DIAGNOSTIC STILLS (the author's visual-
        workflow correction, 2026-12-01, verbatim brief): "Generate
        five Isaac Sim diagnostic screenshots: full-scene overview,
        UAV close-up, camera rover close-up, push/pull rover close-up,
        and crash-site close-up… Verify camera positions, orientation,
        targets, projection matrices, clipping planes, object bounding
        boxes, and viewport visibility programmatically… Calculate
        projected object sizes in pixels. Verify that the intended
        subject occupies a meaningful portion of the frame rather than
        appearing as a tiny dot… Verify that the rendered robot assets
        exist and are associated with the intended simulation
        agents… Explicitly mark human visual inspection as PENDING.
        Stop before generating another final video."

        the laws this path keeps (isaac/diag_law.py header is the full
        statement):
          * every still is ONE STATE of the --cine REVIEW camera at a
            time that camera's own event plan derives — the same
            camera the final video will ride. No sixth camera, no
            re-aimed robot, no pose off the rows. A requested view
            the ledger cannot back is REFUSED with a reason, never
            invented.
          * every claim is a NUMBER measured from the stage AFTER
            rendering: ops-vs-law camera agreement (the law being
            ROUND THREE's placement search — the chosen candidate +
            its inputs ride the report, so the CPU recheck replays
            the identical ladder), orient error vs the law's target,
            the live prim's GfCamera PROJECTION MATRIX vs
            cine_law.project (<= 2 px on sampled corners — the
            --gfx-check mirror law executed on the REAL cam), clip
            range vs every AABB corner's depth, real measured AABBs
            projected to pixels against the 30-62% CLOSE-UP BAND /
            the <=92% WIDE FIT (both edges were rejected by human
            eye: 13-15% dots AND the 63.5% too-close pile), plus
            the center band; VISIBILITY as 9 rays (subject center +
            all 8 measured corners) vs the STAGE-SCANNED visible set
            + terrain sampled at 2 m — NOT the 778-box manifest set
            that printed `hits: []` against a world the executed
            scan shows is bigger than the boxes (veg_honest.log
            named Church_Roof 2.5 m off the rejected 04 ray; the
            old branch-box claims are stricken — that probe crashes
            before printing: veg_rerun.log), the row list
            committed into meta so the recheck replays it; and
            asset<->agent association (prim + EXACT-children==law +
            material relationship + the body xform EQUALS that
            agent's own positions.jsonl row at the shot t).
          * NOTHING here judges pixels. Luma is REPORTED without a
            verdict; the stills, report.json/md and this print all
            carry the PENDING line; NO video is produced (brief
            item 8). The technical caption law rides every sidecar
            row UNMOVED, so tools/e41_hud_audit.py can audit the
            diag dir exactly like a recording dir.
        """
        import hashlib
        from pxr import Usd
        res = cine_res
        plan5 = diag_law.shot_plan(cine_plan, kinds, mission.t0)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        diag_dir = Path(args.out_dir) / diag_law.DIAG_SUBDIR / stamp
        diag_dir.mkdir(parents=True, exist_ok=True)
        cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(),
                                  [UsdGeom.Tokens.default_])

        def _aabb_of(paths):
            """union world AABB of REAL stage prims — measured via
            measured_world_aabb (the one honest path this build
            offers; the naive ComputeWorldBound trap is documented
            on that function and pinned by --gfx-check item 8)."""
            lo, hi, found = [1e18] * 3, [-1e18] * 3, []
            for pp in paths:
                l2, h2, f2 = measured_world_aabb(stage, cache, pp,
                                                 UsdGeom, Gf,
                                                 Usd.TimeCode.Default())
                found += f2
                if l2 is None:
                    continue
                for k in range(3):
                    lo[k] = min(lo[k], l2[k])
                    hi[k] = max(hi[k], h2[k])
            return (None if not found else (lo, hi)), found

        # the fleet-role table: the brief asks for a "camera rover"
        # and a "push/pull rover" close-up; the scenario's own blocks
        # give BOTH rovers a camera rig AND push_debris, but the
        # isaac_eye FLAG (whose captures the ledger credits) is the
        # ledger's own eye/push distinction — round three reads it
        # through ground_tag and the rovers are PAINTED accordingly
        # (eye rover: mast+cam_head; work rover: blade). The author's
        # labels still ride the event plan's ground-cut ORDER
        # (diag_law.AUTHOR_LABELS); this printed table names the
        # coincidence honestly instead of pretending the label
        # derives from the tool — the rows, not my labels, say who
        # is who.
        roles = {}
        for a2, f in mission.scen["fleet"].items():
            roles[a2] = {"kind": str(f.get("kind", "scripted")),
                         "camera_rig": "camera" in f,
                         "isaac_eye": bool(f.get("isaac_eye")),
                         "work": sorted((f.get("work") or {}).keys()),
                         "tool_tag": (diag_law.ground_tag(f)
                                      if f.get("kind") not in ("uav",
                                                               "c2")
                                      else None)}
        print("DIAG fleet roles (author labels ride cut order; tools "
              "ride the ledger flags; the scenario blocks are the "
              "truth):", flush=True)
        for a2, r2 in roles.items():
            print(f"  {a2:<8} kind={r2['kind']:<9} camera_rig="
                  f"{r2['camera_rig']}  isaac_eye={r2['isaac_eye']}  "
                  f"work={r2['work']}  tool={r2['tool_tag']}",
                  flush=True)
        for s in plan5:
            if "refused" in s:
                print(f"DIAG shot {s['shot_id']:<12} REFUSED: "
                      f"{s['refused']}", flush=True)
            else:
                print(f"DIAG shot {s['shot_id']:<12} {s['mode']:<6} "
                      f"{str(s['subject'] or ''):<8} t={s['t']:7.2f} "
                      f"because: {s['why']}", flush=True)

        near = float(cine_prim.GetClippingRangeAttr().Get()[0])
        far = float(cine_prim.GetClippingRangeAttr().Get()[1])
        shots_out, ev_rows = [], []
        n_rendered = 0
        n_planned = sum(1 for s in plan5 if "refused" not in s)
        if not n_planned:
            # zero renderable planned shots can never satisfy "five
            # diagnostic stills": n_rendered == n_planned == 0 would
            # otherwise read as success ALL THE WAY to meta and a
            # naive dir-check. Refuse loudly instead (the window
            # script's artifact gates are the second net).
            print("DIAG REFUSES: the event plan yields ZERO renderable "
                  "shots — no stills can succeed; this session ends "
                  "nonzero", flush=True)
            return 1
        worst_matrix_px = 0.0
        # the tally names ride the ONE diag_law schema constant — a
        # hand-listed tuple here was HALF of the 23:17 window crash
        # (the summary then CONCATENATED "assoc" + "_ok" at the call
        # site: a key no dict in the repo ever built; the field is
        # association_ok):
        counts = dict.fromkeys(
            [name for name, _ in diag_law.RENDERED_CHECK_KEYS]
            + ["centered"], 0)
        n_checked = 0
        for i, s in enumerate(plan5):
            entry = {"shot_id": s["shot_id"],
                     "author_label": s["author_label"], "t": s.get("t"),
                     "mode": s.get("mode"), "subject": s.get("subject")}
            if "refused" in s:
                entry["refused"] = s["refused"]
                shots_out.append(entry)
                continue
            entry["why"] = s["why"]
            state["t"] = float(s["t"])
            apply()                       # the SAME per-frame law the
                                          # recording loop runs: poses,
                                          # timed clears, the cine cam
                                          # from segment_at
            ensure_rp("cine")
            rep.orchestrator.step()       # the proven fill law —
                                          # get_data never fills
                                          # without it
            arr = anns["cine"].get_data(do_array_copy=True)
            if arr is None:
                entry["rendered"] = False
                entry["verdict"] = ("NOT RENDERED — annotator gave no "
                                    "frame (never silent, never a "
                                    "black stand-in)")
                shots_out.append(entry)
                print(f"DIAG shot {s['shot_id']}: annotator gave NO "
                      "frame", flush=True)
                continue
            arr = np.asarray(arr)
            if arr.dtype != np.uint8:
                arr = np.clip(arr, 0, 255).astype(np.uint8)
            im = Image.fromarray(np.ascontiguousarray(arr[..., :3]))
            cap = _caption(mission.hud_lines(state["t"]))
            hud = _cine_hud(state["t"])
            cine_law.burn_hud(im, hud)    # the final video's text
            tags = _cine_tags(state["t"])  # language: the row counts
            cine_law.draw_tags(im, tags)   # what was actually burned
            name = f"{i + 1:02d}_{s['shot_id']}.png"
            im.save(diag_dir / name)     # — the stills ChatGPT will
                                         #   actually read
            png = diag_dir / name
            entry.update({"rendered": True, "png": name,
                          "png_sha256": hashlib.sha256(
                              png.read_bytes()).hexdigest(),
                          "png_bytes": png.stat().st_size})
            n_rendered += 1

            # --- camera ops vs the law (the pixels obey these ops).
            # ROUND THREE: replay the PLACEMENT through the same
            # entry points the window used (roles/ground/blockers —
            # camera_for_shot's wrapper around place_*), so the
            # comparison is "ops vs the law's search", and the
            # CHOSEN candidate + its inputs ride the report so the
            # CPU recheck replays the identical ladder on the stored
            # scan set without touching a stage.
            _lawret = diag_law.camera_for_shot(s, mission, kinds, res,
                                               roles=tools,
                                               ground=ground_fn,
                                               blockers=scan_rows,
                                               return_placement=True)
            if _lawret is None:
                # no pose row / no site box at the shot's t: the law
                # cannot place a camera AT ALL — name it, score
                # nothing (an absent placement is never defaulted
                # to an OK verdict).
                entry["verdict"] = ("NO CAMERA THE LAW CAN PLACE — "
                                    "the subject's pose/site box "
                                    "exists at no row of the shot's "
                                    "t")
                shots_out.append(entry)
                print(f"DIAG shot {s['shot_id']}: NO LAW CAMERA",
                      flush=True)
                continue
            law, _cand_law, fb = _lawret
            # ENTRY 8N: an INDEPENDENT re-derivation of the fallback
            # decision (camera_for_shot applies the same
            # wide_fallback_needed law the window did). fb != None
            # means this close-up look films the SAFE WIDER camera —
            # and then the shot is SCORED AS A WIDE SHOT (its subject
            # is the cluster the wide was fit to, its framing edge
            # is the fit law, centered is not applicable). A still
            # that quietly kept the close-up band while filming wide
            # would convict its own correct fallback.
            entry["wide_fallback"] = list(fb) if fb is not None \
                else None
            _fscore = "wide" if fb is not None else s["mode"]
            pl = state.get("cine_cand")
            if pl is not None:
                entry["placement"] = {
                    "chosen": {k: pl.get(k) for k in (
                        "pos", "look", "az_deg", "dh_m", "cand",
                        "lift_m", "elev_deg", "checks", "failed",
                        "visibility_skipped", "terrain_skipped")},
                    "visibility": pl.get("visibility"),
                    "inputs": pl.get("inputs"),
                    "fallback_of": pl.get("fallback_of"),
                    "px": {"maxdim_frac": pl["px"]["maxdim_frac"]},
                }
            cpos = tuple(float(v) for v in cine_ops[0].Get())
            cq = cine_ops[1].Get()
            foc = float(cine_prim.GetFocalLengthAttr().Get())
            aph = float(cine_prim.GetHorizontalApertureAttr().Get())
            apv = float(cine_prim.GetVerticalApertureAttr().Get())
            entry["camera"] = {"pos": list(cpos), "look": list(law[1]),
                               "focal_mm": foc, "apw_h_mm": aph,
                               "apw_v_mm": apv, "clip_near": near,
                               "clip_far": far}
            pos_err = max(abs(a - b) for a, b in zip(cpos, law[0]))
            entry["camera_pos_err_m"] = pos_err
            entry["camera_pos_matches_law"] = pos_err < 1e-2
            entry["optics_match_law"] = (abs(foc - law[2]) < 1e-3
                                         and abs(aph - law[3]) < 1e-3
                                         and abs(apv - law[4]) < 1e-6)
            ldir = [law[1][k] - cpos[k] for k in range(3)]
            ln = math.sqrt(sum(v * v for v in ldir))
            fdir = Gf.Rotation(cq).TransformDir(Gf.Vec3f(0, 0, -1))
            dot = sum(fdir[k] * ldir[k] / ln for k in range(3))
            entry["orient_aims_target_deg"] = math.degrees(
                math.acos(max(-1.0, min(1.0, dot))))
            entry["target"] = list(law[1])

            # --- the live prim's OWN matrices vs the tag law.
            # GetCamera hands the camera's OWN frustum; that
            # frustum's view matrix ALREADY composes world->view from
            # the prim's xform (USD's -Z-forward convention
            # included), so the mirror is row-vector p * V * P — the
            # composition law learned by EXECUTION, not memory. This
            # exact path is what --gfx-check item 9 EXECUTED on the
            # installed bindings BEFORE any GPU minute (measured
            # agreement with the law: 0.000 px). It is NOT the first
            # guess: this build exposes no matrix getter on the
            # camera and no world->local getter on Xformable — both
            # phantom spellings AttributeError'd during probing and
            # are pinned ABSENT by the static gate below.
            gc = cine_prim.GetCamera(Usd.TimeCode.Default())
            frustum = gc.frustum
            view = frustum.ComputeViewMatrix()
            proj = frustum.ComputeProjectionMatrix()

            def px_via_matrix(pt):
                c = Gf.Vec4d(pt[0], pt[1], pt[2], 1.0) * view * proj
                if c[3] <= 1e-9:
                    return None   # BEHIND the cam plane: px would lie
                return (0.5 * (c[0] / c[3] + 1.0) * res[0],
                        0.5 * (1.0 - c[1] / c[3]) * res[1])

            # --- subject: the REAL crash content (marker + pile) for
            # a site shot; the body for a follow; the whole cluster +
            # markers for the overview. A close-up of a SUBJECT that
            # fills 5% of the frame but is not the subject is a lie —
            # the subject set, not the biggest blob, is what gets
            # framed, and the report names every prim measured.
            present = [bi for e in mission.edits
                       if float(s["t"]) < float(e["t"])
                       for bi in e["boxes"]]
            pile_paths = [str(oc_prims[bi].GetPath())
                          for bi in present if bi in oc_prims]
            if fb is not None:
                pass            # the WIDE set below: a fallback
                                # still frames the cluster the wide
                                # fit was solved for — scoring the
                                # lone agent box against the wide
                                # pose would convict the law's own
                                # correct fallback (the same mode-
                                # string slip the stale 'overview'
                                # literal once committed)
            elif s["mode"] == "follow":
                spaths = [f"/PlaybackAgents/{s['subject']}"]
            elif s["mode"] == "site":
                # wreckage included: the beams are crash-site
                # CONTENT (subject set), never scenery blocking their
                # own shot — the exclusion law applied deliberately,
                # and the report names them in subject_prims. ROUND
                # FOUR: the group values carry {prim, clear_t}, and
                # the site's box is the SAME site_nominal_box that
                # unioned the beam AABBs the camera was placed
                # against — measured vs nominal is ONE law on both
                # ends now (the 15:51 recheck FAIL was the two ends
                # reading different boxes).
                spaths = ([f"/Markers/{s['subject']}"] + pile_paths
                          + [w["prim"] for sit, w in wreckage.items()
                             if sit == s["subject"]])
            else:
                # ROUND FOUR (author's item 2): the overview's
                # measured subject set is the SAME set wide_box
                # placed against — mobile hands + markers, NOT every
                # agent (the c2 node 300 m off would put the measured
                # AABB back outside the nominal box the camera law
                # aimed at). Association still certifies EVERY hand
                # incl. c2 below — framing set and association set
                # are different claims, and the report prints both.
                spaths = ([f"/PlaybackAgents/{a2}"
                           for a2 in diag_law.wide_subject_agents(
                               mission, kinds)]
                          + [f"/Markers/{m['name']}"
                             for m in mission.man["markers"]])
            box, found = _aabb_of(spaths)
            entry["subject_prims"] = found
            entry["subject_aabb_world"] = (
                None if box is None else
                {"lo": list(box[0]), "hi": list(box[1])})
            if box is None:
                entry["verdict"] = ("NO VALID SUBJECT PRIM — the "
                                    "diagnostic refuses to score a "
                                    "phantom: " + ", ".join(map(str,
                                                                spaths)))
                shots_out.append(entry)
                print(f"DIAG shot {s['shot_id']}: SUBJECT PRIMS NOT "
                      "FOUND", flush=True)
                continue
            corners = diag_law.aabb_corners(box[0], box[1])
            opt = (foc, aph, apv)
            px = diag_law.project_bbox_px(corners, cpos, law[1], opt,
                                          res)
            entry["subject_px"] = px
            # ROUND THREE framing = the BAND, mode-aware through the
            # ONE function (ROUND FIVE 8N: band_for(mode) — follow
            # [26,42]% MEDIUM-distance, site [30,62]%; a WIDE-
            # FALLBACK still scores at the wide edge, _fscore):
            # close-ups must land inside their mode's band
            # (per-axis of the matched frame edge; both edges were
            # rejected in the
            # author's review — 13-15% dots AND the 63.5% too-close
            # pile); the overview must FIT <= WIDE_FIT_FRAC (the 41b
            # overflow at 135%/0.65-onframe is what convicts). The
            # PLAN's mode string is "wide" for the overview shot —
            # a compare against "overview" here would silently score
            # the wide shot against the close-up ceiling (the same
            # mode-string slip the law's own self-check pins).
            entry["framing_ok"] = diag_law.framing_ok(
                px, res,
                max_dim_frac=(diag_law.band_for(_fscore)[1]
                              if _fscore in ("follow", "site")
                              else diag_law.WIDE_FIT_FRAC))
            entry["centered_ok"] = (None if _fscore == "wide"
                                    else diag_law.centered_ok(px, res))
            entry["clip_ok"] = diag_law.clip_ok(px, near, far)
            entry["frustum_ok"] = px["frustum_ok"]

            mdiffs = []
            agree_pts = 0
            bcen = tuple((a + b) / 2.0 for a, b in zip(box[0], box[1]))
            mpts = corners[:3] + [law[1], bcen]
            for c in mpts:
                a_, b_ = px_via_matrix(c), cine_law.project(
                    c, cpos, law[1], opt, res)
                if (a_ is None) == (b_ is None):
                    agree_pts += 1   # BOTH say unprojectable (behind)
                if a_ is not None and b_ is not None:
                    mdiffs.append(max(abs(a_[0] - b_[0]),
                                      abs(a_[1] - b_[1])))
            entry["projection_matrix_agrees_px"] = (
                max(mdiffs) if mdiffs else None)
            entry["projection_matrix_checked_pts"] = len(mdiffs)
            entry["projection_behind_agree_pts"] = (
                f"{agree_pts}/{len(mpts)}")

            # --- viewport visibility, ROUND THREE (brief item 2,
            # "not merely target-point projection"): NINE rays — the
            # subject center AND all 8 measured AABB corners — vs
            # the STAGE-SCANNED visible set (the 778-box law set was
            # an honest test of the wrong boxes: the executed corridor
            # scan named map roofs/pads the boxes never measured and,
            # honestly, NOTHING on the 03 ray the author read as
            # branches — veg_honest.log; the look stays HUMAN-PENDING
            # and is never asserted as arithmetic here), with the
            # subject's own box skipped
            # as CONTENT (the site pile/wreckage occluding the
            # marker IS the mission's physical claim) and the terrain
            # height field SAMPLED at 2 m (src/world.py's own
            # law — relief is no longer a stated-only limit). The
            # recheck replays THIS row set (stored in meta), not a
            # re-scan: identical arithmetic, no stage, no drift.
            bcen3 = tuple((a + b) / 2.0 for a, b in zip(box[0],
                                                        box[1]))
            oc = diag_law.rayset_clear(cpos, [bcen3] + corners,
                                       scan_rows, box[0], box[1],
                                       ground_fn)
            # ONE provenance constant (diag_law) — rayset_clear
            # already carries it; the window does not re-word the
            # law it is reporting (a paragraph restated per call
            # site drifts; the recheck compares every copy against
            # the constant):
            oc["limits"] = diag_law.OCCLUSION_LIMITS_NOTE
            oc["subject_content_skipped"] = True
            entry["occlusion"] = oc
            entry["occlusion_ok"] = oc["ok"]

            # --- asset <-> agent association (brief item 4): the
            # body Xform exists under /PlaybackAgents/<agent>, holds
            # the expected parts, is MATERIAL-bound, and its ops
            # equal that agent's own positions.jsonl row at the shot
            # t (plus the derived-yaw heading). "a robot asset that
            # exists but rides someone else's rows" is the PRESENT-1
            # class in 3-D: claimed in code, absent from the
            # association — caught by arithmetic, not by eyes.
            assoc = {"checked_agents": [], "all_ok": True}
            ags = ([s["subject"]] if s["mode"] == "follow"
                   else (mission.agents()
                         if s["mode"] == "wide" else []))
            for a2 in ags:
                body = stage.GetPrimAtPath(f"/PlaybackAgents/{a2}")
                kidnames = sorted(c.GetName() for c in body.GetChildren())
                kk = kinds.get(a2)
                # ONE name law: the expected parts come from the SAME
                # CINE_PARTS tuple build_cine_bodies built from (and
                # which --gfx-check asserts the built children EQUAL,
                # executed on the installed pxr) — "expected_parts" in
                # report.json and the prims actually on the stage
                # cannot silently drift apart (PRESENT-1's 3-D cousin:
                # claimed in code, absent from the thing measured).
                # ROUND THREE expected-children law: body_kind maps
                # (fleet kind, ground_tag) to the parts tuple —
                # CINE_PARTS for uav/c2, ground_parts(tag) (base +
                # wheels + the LEDGER'S tool) for rovers. The ring
                # lives OUTSIDE the body Xform (sibling), so the
                # check is exact equality: an extra prim or a lost
                # wheel changes what the association certifies, and
                # "expected == found, exactly" is the association
                # form of --gfx-check's children==law pin.
                kk2 = diag_law.body_kind(kinds, tools, a2)
                need = (list(CINE_PARTS[kk2]) if kk2 in CINE_PARTS
                        else list(ground_parts(tools.get(a2))))
                rotors = (sum(1 for kn in kidnames
                              if kn.startswith("rotor_"))
                          if kk == "uav" else None)
                parts_ok = (kidnames == sorted(need)) and \
                    (rotors == 4 if kk == "uav" else True)
                bound_ok = True
                for n2 in need:
                    pr2 = stage.GetPrimAtPath(
                        f"/PlaybackAgents/{a2}/{n2}")
                    rel = (pr2.GetRelationship("material:" + "binding")
                           if pr2.IsValid() else None)
                    if rel is None or not rel.IsDefined():
                        bound_ok = False
                prow = mission.pose_at(a2, state["t"])
                tr = ops[a2][0].Get()
                pose_err = (max(abs(float(tr[k]) - prow[k])
                                for k in range(3)) if prow else None)
                # the association heading check compares against the
                # SAME law the body was actually driven by —
                # heading_orient (upright spin; cone_orient would be
                # the toppling law and the ops would not match it):
                q_exp = heading_orient(prow[3], Gf) if prow else None
                q_get = ops[a2][1].Get()
                head_ok = (q_exp is not None and max(
                    abs(q_get.GetReal() - q_exp.GetReal()),
                    *[abs(x - y) for x, y in zip(q_get.GetImaginary(),
                                                 q_exp.GetImaginary())]
                ) < 1e-3)
                okA = (body.IsValid() and parts_ok and bound_ok
                       and pose_err is not None and pose_err < 1e-4
                       and head_ok)
                assoc["checked_agents"].append(
                    {"agent": a2, "prim_exists": body.IsValid(),
                     "expected_parts": need, "parts_found": kidnames,
                     "parts_ok": parts_ok, "rotors_found": rotors,
                     "material_bound": bound_ok,
                     "pose_matches_own_rows_m": pose_err,
                     "heading_matches_derived_yaw": head_ok,
                     "ok": okA})
                if not okA:
                    assoc["all_ok"] = False
            if s["mode"] == "site":
                beacon = stage.GetPrimAtPath(f"/Beacons/{s['subject']}")
                assoc["beacon_present"] = beacon.IsValid()
                # WHO is at the site at the shot t, from the ROWS
                # (reported data, not a pixel claim):
                hands = []
                for a2 in mission.cam_agents():
                    p2 = mission.pose_at(a2, state["t"])
                    if p2 is None:
                        continue
                    for m in mission.man["markers"]:
                        if m["name"] != s["subject"]:
                            continue
                        d = math.hypot(p2[0] - m["pos"][0],
                                       p2[1] - m["pos"][1])
                        if d < 25.0:
                            hands.append(f"{a2} @ {d:.0f} m")
                assoc["hands_at_site_from_rows"] = hands
                marker_ok = any("/Markers/" in p for p in found)
                assoc["all_ok"] = assoc["all_ok"] and marker_ok and \
                    bool(found)
            entry["association"] = assoc
            entry["association_ok"] = bool(assoc["all_ok"])

            rgb = np.asarray(im)[:, :, :3]
            entry["luma"] = {"mean": float(rgb.mean()),
                             "nonblack_frac": float(
                                 (rgb.max(axis=2) > 8).mean())}
            # luma has NO verdict attached: raw evidence lighting was
            # MEASURED dark since entry 23 (blind controls luma
            # 4.2-13.5); whether a still is "dark but watchable" is
            # HUMAN work (PENDING) — the number only says the
            # renderer painted SOMETHING.

            # THE SCHEMA GATE (round two of the author's 2026-12-01
            # window): a check field that is absent or non-bool is
            # NAMED in checks_missing and FAILS the verdict chain
            # explicitly — never defaulted True (brief item 4), never
            # a bare KeyError that kills the summary AFTER the still
            # was saved and BEFORE report/meta existed (brief item 5:
            # an absent/invalid association yields a failed verdict,
            # and the evidence of every OTHER shot survives). The
            # chain itself lives in diag_law, executed CPU-side by
            # diag_law --self-check and the pytest — the window's
            # verdict and the auditor's re-derivation now ride the
            # SAME function, so they cannot drift.
            missing = diag_law.missing_rendered_checks(entry)
            if missing:
                entry["checks_missing"] = missing
            v_ok = diag_law.rendered_verdict_ok(entry)
            entry["verdict"] = "MECHANICALLY-OK" if v_ok else \
                "SEE-CHECKS — one or more mechanical checks failed; " \
                "the still exists for the HUMAN to inspect anyway"
            if v_ok:
                n_checked += 1
            # per-check tallies ride EACH check, not the all-pass —
            # a report that only counts whole-pass stills hides WHICH
            # check is failing on a mixed batch. Names AND increments
            # come from diag_law's constant+function: building a key
            # by string math at the call site is the exact spelling
            # that KeyError-crashed this summary line inside the
            # window (pinned absent by _self_check; the arithmetic is
            # pinned EXECUTED by diag_law --self-check + pytest).
            for k, inc in diag_law.tally_rendered_checks(entry).items():
                counts[k] += inc
            if entry.get("centered_ok") is True:
                counts["centered"] += 1
            worst_matrix_px = max(worst_matrix_px,
                                  entry["projection_matrix_agrees_px"]
                                  or 0.0)
            miss_txt = (f"MISSING-CHECKS {','.join(missing)} "
                        if missing else "")
            print(f"DIAG {name}: pos_err={pos_err:.1e} m orient_err="
                  f"{entry['orient_aims_target_deg']:.4f} deg "
                  f"matrix-vs-law={entry['projection_matrix_agrees_px']} px "
                  f"| subject {len(found)} prims -> {px['px_w']:.0f}x"
                  f"{px['px_h']:.0f} px "
                  f"({100 * px['maxdim_frac']:.1f}% of long edge) "
                  # every OK/FAIL demands True through get(): an
                  # absent check prints FAIL (explicit, brief item 5),
                  # never crashes the summary mid-window, and never
                  # prints OK by ducking the question.
                  f"framing={'OK' if entry.get('framing_ok') is True else 'FAIL'} "
                  f"clip={'OK' if entry.get('clip_ok') is True else 'FAIL'} "
                  f"frustum={'OK' if entry.get('frustum_ok') is True else 'FAIL'} "
                  f"occl={'OK' if entry.get('occlusion_ok') is True else 'FAIL'} "
                  f"assoc={'OK' if entry.get('association_ok') is True else 'FAIL'} "
                  f"{miss_txt}| luma mean {entry['luma']['mean']:.1f} "
                  f"nonblack {100 * entry['luma']['nonblack_frac']:.0f}% "
                  f"-> {entry['verdict']}", flush=True)
            ev_rows.append({"kind": "diag_frame", "frame": name,
                            "t": round(float(s["t"]), 3),
                            "wall": round(time.time(), 3),
                            "view": "cine", "caption": cap,
                            "hud_burned": hud, "shot": s["shot_id"],
                            "tags_burned": len(tags),
                            "verdict": entry["verdict"]})
            shots_out.append(entry)

        for e in mission.key_events():
            # observe.key_events rows are {t, kind, agent, text} —
            # kind IS the event type (task_issued, debris_cleared...),
            # so stamping "kind": "key_event" OVER it (first draft)
            # would have destroyed the very index these rows exist to
            # carry. The row-kind and the event-kind ride separately.
            ev_rows.append({"kind": "key_event",
                            "event_kind": e["kind"],
                            **{k: v for k, v in e.items()
                               if k != "kind"}})
        with open(diag_dir / "events.jsonl", "w") as f:
            for r in ev_rows:
                f.write(json.dumps(r) + "\n")
        all_ok = all(e.get("verdict") == "MECHANICALLY-OK"
                     for e in shots_out if "refused" not in e)
        meta = {
            "mode": "diag", "run": Path(args.out_dir).name,
            "out_dir": args.out_dir,
            "manifest_digest": mission.man["digest"],
            "clean_exit": n_rendered == n_planned,
            "stills_planned": n_planned, "stills_rendered": n_rendered,
            "stills_mechanically_ok": n_checked, "all_mech_ok": all_ok,
            "cine_res": list(res), "clip_range": [near, far],
            # ENTRY 8N: the banner bug the author caught in the 8L
            # pair — BOTH runs' meta said "Rule-Based Baseline"
            # because this line hardcoded presentation.ENGINE_LABEL,
            # the module DEFAULT, instead of reading the replay_law
            # provenance tiers the HUD already reads. One source:
            # mission.engine_note() (scenario block -> grid row ->
            # run-dir name -> default), stamped in meta AND pixels.
            "decision_engine": mission.engine_note(),
            "engines": presentation.engine_fields(mission.scen),
            "lighting": light_note,
            "law_files": ["isaac/diag_law.py", "isaac/cine_law.py",
                          "isaac/replay_law.py",
                          "isaac/visual_playback.py --diag"],
            "min_subject_maxdim_frac": diag_law.MIN_SUBJECT_MAXDIM_FRAC,
            # ROUND THREE law constants + the two verification sets
            # the placement rode. The scan rows and terrain paths
            # are NOT decoration: the CPU recheck replays the exact
            # rayset and the exact ground_at sampler from THESE
            # committed values — the window's visibility verdict
            # becomes auditable arithmetic, no stage, no GPU, and
            # "the auditor tested a different set" stops being
            # possible (the 41d fixture lesson, paid at GPU cost
            # once already).
            "close_frac_hi": diag_law.CLOSE_FRAC_HI,
            "close_target_frac": diag_law.CLOSE_TARGET_FRAC,
            # ENTRY 8N: the FOLLOW band is its own edges (MEDIUM
            # distance, terrain around the hand) and the lens gets
            # its own clearance law — both ride meta so the CPU
            # recheck re-scores with the SAME numbers the window
            # used (one law, both ends, as every other constant
            # here already does).
            "follow_min_frac": diag_law.FOLLOW_MIN_FRAC,
            "follow_frac_hi": diag_law.FOLLOW_FRAC_HI,
            "follow_target_frac": diag_law.FOLLOW_TARGET_FRAC,
            "cam_clear_m": diag_law.CAM_CLEAR_M,
            "robot_clear_m": diag_law.ROBOT_CLEAR_M,
            "wide_fit_frac": diag_law.WIDE_FIT_FRAC,
            "cam_above_ground_m": diag_law.CAM_ABOVE_GROUND_M,
            "center_band_frac": diag_law.CENTER_BAND_FRAC,
            # ROUND FOUR: the era TAG is the recheck's first gate
            # (an auditor pointed at a round-two/three batch must
            # name the era, not print a mystery failure), and the
            # elevations + sun bearing ride the report so the
            # recheck replays the sun-ordered walk bit-exact.
            "laws_era": diag_law.LAWS_ERA,
            # ENTRY 8N: the two new placement laws, STATED so the
            # recheck (and a human) know what the numbers MEAN:
            # every close-up row that fell back carries
            # placement.wide_fallback + placement.fallback_of; the
            # scan set descends instance proxies when the build
            # offers the symbol (the print line says which walk
            # ran).
            "wide_fallback_law": "a follow/site candidate with any "
                                 "failed check films the safe "
                                 "WIDER camera (place_wide at that "
                                 "instant); the failed close-up and "
                                 "its check names ride the row — "
                                 "never filmed through, never "
                                 "silently replaced",
            "scan_law": "stage imageables, LEAF geometry only, "
                        "descended THROUGH instance proxies when "
                        "Usd.TraverseInstanceProxies exists (8N: "
                        "instanced vegetation was invisible to a "
                        "bare Traverse), skips hidden + machinery "
                        "prefixes, clipped to +-600 m",
            "close_elev_deg": dict(diag_law.CLOSE_ELEV_DEG),
            "sun_az_deg": diag_law.SUN_AZ_DEG,
            "sun_elev_deg": diag_law.SUN_ELEV_DEG,
            "az_cands": list(diag_law.AZ_CANDS),
            "dist_cands": list(diag_law.DIST_CANDS),
            "terrain_npy": mission.man["world"].get("terrain_npy"),
            "terrain_geom_npz": mission.man["world"].get("geom_npz"),
            # entry 8G: the world the STILL was placed on, named (an
            # empty-grid report carries null terrain — never a
            # phantom path), so the recheck can replay the same
            # ground law without guessing the scenario.
            "world_mode": ("EMPTY flat test grid (stage-b law)"
                           if mission.man["world"].get("empty")
                           else "map stage"),
            "visibility_scan": scan_rows,
            "wreckage_prims": wreckage,
            "max_projection_matrix_disagree_px": worst_matrix_px,
            "occlusion_limits": diag_law.OCCLUSION_LIMITS_NOTE,
            "fleet_roles": roles, "shot_plan": plan5,
            "final_video": ("NOT RENDERED — brief item 8: the final "
                            "video WAITS for the author's human "
                            "inspection of these stills (author "
                            "uploads to ChatGPT; corrections first)"),
            "human_visual_inspection": "PENDING",
        }
        (diag_dir / "meta.json").write_text(json.dumps(meta, indent=2))
        diag_law.write_report(diag_dir, meta, shots_out)
        print(f"DIAG_STILLS {n_rendered}/{n_planned} -> {diag_dir}",
              flush=True)
        print(f"DIAG_MECHANICAL {n_checked}/{n_planned} stills pass "
              f"ALL checks (framing {counts['framing']}, centered "
              f"{counts['centered']}, clip {counts['clip']}, frustum "
              f"{counts['frustum']}, occlusion {counts['occlusion']}, "
              f"assoc {counts['assoc']}); worst projection-matrix "
              f"disagreement {worst_matrix_px:.2f} px", flush=True)
        print("HUMAN VISUAL INSPECTION: PENDING — this session has NO "
              "image encoder; every number above is mechanical and no "
              "claim here says any still LOOKS acceptable. Upload the "
              "stills + report.md + contact sheet (built CPU-side by "
              "tools/e41_diag_contact_sheet.py) for human/ChatGPT "
              "review; the FINAL VIDEO WAITS — this run produced NO "
              "video (brief item 8).", flush=True)
        return 0 if n_rendered == n_planned else 1

    if args.diag:
        return _diag()

    clean = False
    t_start = time.monotonic()
    clamp_said = False
    hb_10s = int(mission.t0 // 10)             # heartbeat: one line per 10 sim s
    try:
        last = time.monotonic()
        while app.is_running():
            now = time.monotonic()
            dt = now - last
            last = now
            if dt > MAX_FRAME_DT:              # the clock honesty law: wall
                if not clamp_said:             # time spent NOT rendering is
                    clamp_said = True          # never playback time
                    print(f"NOTE: one real frame took {dt:.1f} s (first-"
                          "frame warmup?) — sim time is clamped to "
                          f"{MAX_FRAME_DT:.1f} real s x speed per frame; "
                          "the timeline never teleports past unrendered "
                          "frames", flush=True)
                dt = MAX_FRAME_DT
            if cine_grid:
                # ENTRY 8T: the recorder drives the clock (banner +
                # law at setup). The advance fires ONLY once the
                # CURRENT grid point is filmed (last_rec_t >= t), so
                # one grid step == one captured frame; a capture the
                # annotator skipped still consumes its point exactly
                # once (the gate below always sets last_rec_t), so
                # the pass can never wedge on a bad frame and can
                # never double-shoot a good one.
                if (state["playing"] and state["t"] < horizon
                        and state["last_rec_t"] >= state["t"]):
                    state["grid_n"] += 1
                    state["t"] = cine_law.cine_grid_next(
                        play_lo, grid_dt, state["grid_n"], horizon)
            elif state["playing"] and state["t"] < horizon:
                state["t"] = min(horizon,
                                 state["t"] + state["speed"] * dt)
            apply()
            # console ticker: print the HUD when something the ledgers say
            # actually CHANGED (goal, task states, clears, agent modes).
            st = mission.state_at(state["t"])
            # the debris moment, SHOUTED once per ledgered edit time: the
            # amber pile is already findable at the green beacon; now it
            # VANISHES at the row's own t — name it as it happens.
            n_ed = len(st["edits_cleared"])
            if n_ed > state["edits_printed"]:
                state["edits_printed"] = n_ed
                print(f"[edit] t={st['t']:.1f} — DEBRIS CLEARED at the "
                      f"beacon ({n_ed} ledgered edit time(s) reached; "
                      "the amber law boxes are gone)", flush=True)
            sig = (st["goal"],
                   tuple((tk["hand"], tk["site"], tk["mid"], tk["delivered_at"],
                          tk["answer_yes"], tk["work"]) for tk in st["tasks"]),
                   tuple(st["edits_cleared"]),
                   tuple((a, (mission.pose_at(a, state["t"]) or ("",) * 5)[4])
                         for a in mission.agents()),
                   tuple(st["faults"]))
            if sig != state["hud_sig"]:
                state["hud_sig"] = sig
                dump_hud()
            # entry 20: the EVENT INDEX narrates the mission's key
            # moments as the clock crosses them — and with recording on,
            # each gets its own labeled still (discovery, tasking,
            # authority edge, comms loss, confirm, clear, goal…). One
            # law (observe.key_events through replay_law); the prints
            # and the shots name the ROW, and the index never fires for
            # a moment the ledgers do not hold.
            batch = []
            while (state["ev_i"] < len(state["key_ev"])
                   and state["key_ev"][state["ev_i"]]["t"]
                   <= state["t"]):
                evd = state["key_ev"][state["ev_i"]]
                state["ev_i"] += 1
                print(f"[event] t={evd['t']:7.1f} {evd['kind']:<17}"
                      f" {str(evd['agent']):<14} {evd['text']}",
                      flush=True)
                batch.append(evd)      # EVERY crossed event narrates;
            if (batch and state["rec"] and rec_dir is not None
                    and not follow):
                # ASSET 8W: no automatic event STILLS in hover-follow
                # mode — they switch cameras, which is precisely the
                # event-cut apparatus this mode exists to avoid. The
                # crossings still NARRATE and every row still rides
                # events.jsonl (the index law is untouched); only the
                # camera-throwing stills are off.
                capture_event(batch)   # ONE shot per crossing batch —
                                       # twins at one instant share the
                                       # picture, each keeps its row
            if (overlay is not None and labels
                    and now - state["last_overlay"] > 0.5):
                state["last_overlay"] = now
                # entry 20: ONE overlay, two texts — the mission HUD,
                # or (M on) the FOCUS agent's research card with its
                # OWN camera name riding labeled as viewer state. Both
                # texts come from replay_law -> observe; the window
                # adds no fact of its own either way.
                lines = (mission.card_lines(focus_agent(), state["t"],
                                            cam=views[v_i])
                         if state["research"]
                         else mission.hud_lines(state["t"]))
                for i, lab in enumerate(labels):
                    lab.text = lines[i] if i < len(lines) else ""
            # entry 41b --cine: a review video needs predictable
            # frame spacing (the encoder's honest law: sidecar
            # frame->sim-t is the map; --fps picks the watch speed),
            # while WALL capture times still ride every row exactly
            # as before. ENTRY 8T names what the floor-gate below
            # ACTUALLY is: for a HUMAN window --cine-dt is a MINIMUM
            # spacing and the frames ride the viewer's render tempo
            # (the 8S recording proved spacing = speed x wall-iter,
            # 2.0..5.0 s — the 0.5 floor never bound). In the
            # unattended GRID pass the clock itself steps --cine-dt,
            # so "a new grid point exists" IS the cadence: spacing
            # exact, endpoint included, count = law.
            due = (state["last_rec_t"] < state["t"] if cine_grid
                   else state["t"] - state["last_rec_t"] >= grid_dt
                   if (args.cine or follow)
                   else now - state["last_rec"] > 0.2)
            if (state["rec"] and rec_dir is not None and state["playing"]
                    and due):
                state["last_rec"] = now
                state["last_rec_t"] = state["t"]
                rec_step()
            # progress proof (request of the second real window): one compact
            # line every 10 SIM s while playing — the viewer can see the
            # clock advancing even when NO ledger row has changed.
            h = int(state["t"] // 10)
            if (state["playing"] and state["t"] < horizon
                    and h != hb_10s):
                hb_10s = h
                print(f"  t={state['t']:7.1f}/{mission.t_end:.1f}  "
                      f"{100.0 * state['t'] / mission.t_end:5.1f}%  wall "
                      f"{now - t_start:6.1f} s  at {state['speed']:.0f}x",
                      flush=True)
            if (state["t"] >= horizon and not state["ended_printed"]):
                state["ended_printed"] = True
                state["playing"] = False
                _iv_cut = horizon < mission.t_end
                _at = (f"t={horizon:.1f} (INTERVAL end — the "
                       f"mission's last row stays at "
                       f"t={mission.t_end:.1f}, RECORDED and "
                       "untouched: the interval stopped this "
                       "PLAYBACK, it cut NOTHING)"
                       if _iv_cut else
                       f"t={mission.t_end:.1f}, the last row")
                if args.offscreen:
                    # unattended law (entry 41): with no human at a
                    # keyboard, the loop ENDS at the final rendered
                    # frame — main() owns the ONE close call, the
                    # finally writes the recording meta (clean_exit),
                    # and a Strata stop-window never idles on a live
                    # loop that can never be Q'd.
                    print(f"PLAYBACK_ENDED — "
                          f"{'INTERVAL COMPLETE' if _iv_cut else 'mission complete'} "
                          f"at {_at}, wall {now - t_start:.1f} s); "
                          "OFFSCREEN session "
                          "ends now (frames recorded, meta clean_exit "
                          "true, frames counted truthfully).", flush=True)
                    break
                print(f"PLAYBACK_ENDED — "
                      f"{'INTERVAL COMPLETE' if _iv_cut else 'mission complete'} "
                      f"at {_at}, wall {now - t_start:.1f} s). The "
                      "window STAYS OPEN at the final frame: orbit "
                      "freely, C cams, , . [ ] scrub back into the story, "
                      "SPACE replays from there, TAB focus, M research "
                      "card, I panel, L feed, V clean view — Q quits "
                      "when the HUMAN is done.", flush=True)
            app.update()                       # 6.2 LIFECYCLE law: the update
                                               # call returns None — it is a
                                               # STATEMENT, never a truth test
                                               # (that killed the loop on the
                                               # FIRST frame, 2nd real window).
                                               # the loop lives on is_running.
        clean = True
    finally:
        # the session's OWN cleanup (main() owns the close): the
        # keyboard subscription goes first, then the recording truth —
        # BOTH ride a crash, so a partial recording is a LABELED partial
        # (clean_exit false), never a silent one.
        for sub in ev_subs:                 # stream event gate goes first,
            try:                            # then the input subscriptions,
                sub.unsubscribe()           #   then the keyboard fallback,
            except Exception:               #   then the recording truth
                pass
        if any_sub is not None:
            try:
                input_if.unsubscribe_to_input_events(any_sub)
            except Exception:
                pass
        if kb_sub is not None:
            try:
                input_if.unsubscribe_to_keyboard_events(keyboard, kb_sub)
            except Exception:
                pass                        # the ONE close call owns teardown
        if rec_dir is not None and state is not None and state["rec_n"]:
            # ENTRY 8T: a density law gets CHECKED, not promised —
            # the 8S pass ended green and silent with 45 of the 361
            # frames its own banner announced. The grid pass counts
            # its cadence frames against the computed expectation;
            # any gap SHOUTS (and the frame rows name every t that
            # was produced, so the gap is locatable from the sidecar
            # alone).
            if (cine_grid and _grid_exp is not None
                    and state["rec_n"] != _grid_exp):
                print(f"WARNING: CINE GRID filmed {state['rec_n']} "
                      f"cadence frames, expected {_grid_exp} — the "
                      "events.jsonl frame rows name every sim t the "
                      "pass produced", flush=True)
            # events sidecar (requirement 6): per-frame caption rows +
            # the mission's own merged feed — the video's record, in
            # the same ledgers' words (replay_law/observe, never a
            # second narration).
            feed = mission.feed_lines()
            with open(rec_dir / "events.jsonl", "w") as f:
                for fr in state["rec_caps"]:
                    f.write(json.dumps({"kind": "frame", **fr},
                                       sort_keys=True) + "\n")
                # entry 20: the full key-event index rides the video
                # too — every automatic shot names one of these rows,
                # and a viewer can pause the clip at any row's t and
                # find the matching frame (frames carry t, shots carry
                # row_t beside the frame's crossing t).
                for e in mission.key_events():
                    # THE MERGE LAW FIX (2026-11-24): entry 20 wrote
                    # {"kind": "key_event", **e} — and EVERY key event
                    # carries its own "kind", so **e OVERWROTE the label
                    # and the index rows arrived as kind "comms_restore"
                    # etc. The text pin inside --self-check saw the
                    # literal in the SOURCE while the runtime fact was
                    # false — the pin class this repo keeps being told
                    # about (13: EXECUTE our calls): the label now goes
                    # LAST, and the event's own kind rides event_kind.
                    f.write(json.dumps({**e, "kind": "key_event",
                                        "event_kind": e["kind"]},
                                       sort_keys=True) + "\n")
                for t_f, ln in feed:
                    f.write(json.dumps({"kind": "event", "t": t_f,
                                        "text": ln}, sort_keys=True) + "\n")
            tr = mission.trace()
            (rec_dir / "meta.json").write_text(json.dumps({
                "mode": "LEVEL-2 PLAYBACK (visual_playback.py) — NOT live "
                        "agent control (level 3 not built)",
                "out_dir": str(args.out_dir), "manifest_digest":
                    mission.man["digest"],
                "speed_start": args.speed, "frames": state["rec_n"],
                "event_shots": state.get("ev_shots", 0),
                "clean_exit": clean,
                "caption_law": "first 4 HUD lines from isaac/replay_law "
                               "burned top-left of every frame, DejaVu-"
                               "Bold sized to the frame and WRAPPED so "
                               "no honesty line can run off-edge",
                "stage_lighting": light_note,
                # ENTRY 8G: the environment the footage DEPICTS, named
                # in the meta like the lighting mode — an empty-grid
                # recording can never pretend to be world_v1 terrain,
                # and the mirror the --cine ground laws used (checked
                # at session start) is stated, not implied.
                "world": ({
                    "mode": "EMPTY flat test grid (stage-b law) — "
                            "World.empty() + planted occluders; this "
                            "footage depicts the stage-b TEST GRID "
                            "the ledgers ran on, NOT world_v1 terrain",
                    "empty": True,
                    "bounds_m": mission.man["world"]["bounds_m"],
                    "planted": [o["name"] for o
                                in mission.man["occluders"]
                                if o.get("planted")]
                } if mission.man["world"].get("empty") else {
                    "mode": "map stage",
                    "usd": mission.man["world"]["usd"],
                    "bounds_m": mission.man["world"]["bounds_m"],
                }),
                # entry 41b: the cinematic law rides the recording, in
                # full — every cut, its window, and the LEDGER ROW that
                # started it. the edit itself must be auditable.
                "cine": ({
                    "law": "THE CAMERA MOVES; THE ROBOTS DO NOT — the "
                           "review cam cuts between event-derived "
                           "segments (wide/follow/site) positioned ONLY "
                           "from positions.jsonl rows (pose_at nearest-"
                           "row law, no interpolation) and the "
                           "manifest's own marker positions; every cut "
                           "starts at a key_event time named in `plan`",
                    "cadence_s_sim_nominal": args.cine_dt,
                    # ENTRY 8T: the cadence law, STATED per mode (the
                    # 8S recording showed "nominal" was doing the
                    # work of a promise; now the mode and the exact
                    # expected frame COUNT ride the meta next to the
                    # interval they were computed from).
                    "cadence_law": (
                        "GRID (entry 8T): the unattended --offscreen "
                        "--record --cine pass drives t = interval "
                        "start + n x cadence, one frame per step, "
                        "endpoint capped IN — the cadence frame "
                        f"count is law (expected {_grid_exp}), not "
                        "render throughput; poses stay sampled "
                        "nearest-row, never interpolated"
                        if cine_grid else
                        "interactive FLOOR: --cine-dt is a MINIMUM "
                        "spacing — a human viewer's render tempo "
                        "moves the frame times (the wall-clock "
                        "honesty law), and every row keeps its real "
                        "capture time"),
                    # ENTRY 8N, requirement 7: an OPTIONAL playback
                    # interval, STATED. null = the full mission was
                    # played (nothing auto-cuts at 60 s); a pair =
                    # this window started/stopped there while every
                    # ledger and the sidecar kept the full span.
                    "interval": list(cine_iv) if cine_iv else None,
                    "interval_law": "a window ON the mission, never a "
                                    "cut of it: frames carry their "
                                    "TRUE sim t in the sidecar and "
                                    "the HUD denominator is the full "
                                    "mission; only playback start/stop "
                                    "moves",
                    "framing_bands": {
                        "follow": [diag_law.FOLLOW_MIN_FRAC,
                                   diag_law.FOLLOW_FRAC_HI],
                        "site": [diag_law.MIN_SUBJECT_MAXDIM_FRAC,
                                 diag_law.CLOSE_FRAC_HI]},
                    "fallback_law": "a follow/site candidate with ANY "
                                    "failed check (frustum/clip/"
                                    "framing/centered/cam_clear/"
                                    "visibility) does NOT film "
                                    "through the failure — the "
                                    "segment takes the SAFE WIDER "
                                    "camera (place_wide fit at that "
                                    "instant), the failed close-up "
                                    "and its check names recorded "
                                    "alongside",
                    "laws_era": diag_law.LAWS_ERA,
                    "visibility_scan_rows": len(scan_rows),
                    "res": list(cine_res),
                    "plan": [{k: s[k] for k in
                              ("t0", "t1", "mode", "subject", "why")}
                             for s in cine_plan],
                    "hud_law": "MINIMAL mission HUD burned at the frame "
                               "edges (row 1 = PLAYBACK + engine, never "
                               "absent); the FULL 4-line technical "
                               "caption law still rides every "
                               "events.jsonl row under 'caption' — the "
                               "auditor's byte target is UNCHANGED, and "
                               "the burned text rides beside it as "
                               "'hud_burned'",
                    "tag_law": "agent name tags projected with the SAME "
                               "basis look_at_orient builds (cine_law."
                               "cam_basis mirrors it) — tags agree with "
                               "the pixels or they are wrong loudly",
                    "bodies": "geometric robot shapes at ~real scale "
                              "(uav quadrotor / rover chassis+cabin+"
                              "blade / c2 post+mast) on a heading "
                              "Xform driven by the derived-yaw law; "
                              "PAINT only — positions.jsonl drives "
                              "them, physics and the evidence path "
                              "never see them",
                } if args.cine else {"mode": "OFF — fixed overhead fit "
                                  "+ 4-line technical caption "
                                  "(entry-41 law, unchanged)"}),
                # ASSET 8W: the hover-follow mode rides its own meta
                # block. The track was computed ONCE at session setup
                # (before any render), every frame is a lookup of it,
                # and follow_track.jsonl holds every row the pixels
                # obeyed — an auditor re-places the camera from the
                # recording alone, same law, same numbers.
                "follow": ({
                    "law": "ONE camera, ONE subject, ONE continuous "
                           "path — isaac/follow_law.hover_track: the "
                           "lens hovers above-and-behind the EMA of "
                           "the RECORDED motion bearing at an "
                           "aperture-solved standoff (diag_law."
                           "solve_d0, shared with the 8N event-cut "
                           "law); subject centers and bearings are "
                           "smoothed CAMERA-side only — every check "
                           "runs against the REAL pose_at box at t "
                           "(pose_at = nearest recorded row, NO "
                           "interpolation, queried at exactly the "
                           "grid times)",
                    "agent": follow,
                    "interval": [play_lo, horizon],
                    "cadence_s_sim": args.follow_dt,
                    "cadence_law": "GRID (entry 8T law, reused): t = "
                                   "interval start + n x cadence, "
                                   "endpoint capped IN — the tick "
                                   "count is law, and follow_track."
                                   "jsonl counts the SAME ticks the "
                                   "frames filmed",
                    "ticks": len(follow_grid),
                    "optics": {"focal_mm": cine_law.FOLLOW_FOCAL,
                               "apw_h_mm": cine_law.FOLLOW_APW_H,
                               "apw_v_mm": cine_law.apw_v(
                                   cine_law.FOLLOW_APW_H, cine_res)},
                    "framing_band": [diag_law.FOLLOW_MIN_FRAC,
                                     diag_law.FOLLOW_FRAC_HI],
                    "smoothing": {"pos_gain": follow_law.SMOOTH_POS_GAIN,
                                  "head_gain": follow_law.SMOOTH_HEAD_GAIN,
                                  "stationary_m": follow_law.STATIONARY_M},
                    "fallback_law": "NO fallback exists in this mode: "
                                    "every grid tick passed ALL SIX "
                                    "shipped checks (frustum/clip/"
                                    "follow-band/centered/cam_clear/"
                                    "visibility) BEFORE the loop ran; "
                                    "any failing tick had REFUSED the "
                                    "whole recording with a named "
                                    "table — a silent distant "
                                    "overview is not possible here",
                    "visibility_scan_rows": len(scan_rows),
                    "track": "follow_track.jsonl: one row per filmed "
                             "tick (pose row, subject box, smoothed "
                             "center, cam pos/look/az/elev/dh, px "
                             "projection, check results, rayset "
                             "receipt) + a stats row",
                } if follow else {
                    "mode": "OFF — no --follow-agent (event-cut or "
                            "fixed cameras; unchanged)"}),
                "encode": "python3 -I isaac/encode_video.py "
                          f"{rec_dir}   # CPU-side H.264 mp4 + frame->"
                          "sim-time sidecar (no GPU session needed)",
                "presentation": "python3 -I isaac/encode_" "video.py "
                                f"{rec_dir} --present   # ALSO writes "
                                "cards/ (title + closing research "
                                "cards) + video_presented.mp4 with "
                                "callout chapters — raw video.mp4 and "
                                "every evidence row stay untouched",
                "events": "events.jsonl: per-frame caption rows "
                          "(event shots carry row_t + the event text) "
                          "+ the full key-event index (observe.key_events "
                          "— the same rows the shots fire on) + the "
                          "merged mission feed (decisions + comms + "
                          "net; HELLOs ride the fix view)",
                # entry 26: every screenshot dir names its decision
                # ENGINE (machine-readable, same text law as the
                # cards/package): these agents are deterministic
                # python — NOT LLM, NOT RL; authority says WHO
                # decides, the engine fields say HOW; isaac eyes,
                # when this scenario ran with them, are recorded
                # pixel evidence feeding the rules, not models.
                # ENTRY 8N: mission.engine_note() — the SAME
                # provenance tiers the burned HUD reads (scenario
                # block -> grid results.json row -> run-dir name ->
                # module default). The hardcoded ENGINE_LABEL here
                # is what stamped "Rule-Based Baseline" onto the
                # 8L PPO recording's meta: the pixels said one
                # thing, the meta another, and the meta is what
                # auditors grep.
                "decision_engine": mission.engine_note(),
                "engines": presentation.engine_fields(tr.scen),
                "ledgers_at_record": {
                    "decisions": len(tr.decisions),
                    "notes_instrumented": len(tr.notes),
                    "world_edits": len(tr.edits),
                    "feed_events": len(feed)},
            }, indent=1))
            # ASSET 8W: the track the pixels obeyed, row for row (the
            # SAME rows tools/e8w_certify.py re-derives from the
            # ledgers + scan cache — window, cert and pytest replay
            # one law, so a disagreement would name itself).
            if follow and follow_rows:
                with open(rec_dir / "follow_track.jsonl", "w") as f:
                    for r in follow_rows:
                        f.write(json.dumps(r, sort_keys=True) + "\n")
                    f.write(json.dumps(
                        {"kind": "stats",
                         **follow_law.track_stats(follow_rows)},
                        sort_keys=True) + "\n")
            print(f"RECORDING: {state['rec_n']} frames + "
                  f"{state.get('ev_shots', 0)} event shots -> {rec_dir} "
                  f"(meta.json rides it, clean_exit={clean}). MAKE THE "
                  "PLAYABLE VIDEO ON CPU (strata up, no GPU session): "
                  f"python3 -I isaac/encode_video.py {rec_dir}",
                  flush=True)
        # the lifecycle truth line (second real window asked: did it
        # COMPLETE or exit early? the log must ANSWER, not shrug):
        wall = time.monotonic() - t_start
        why = ("quit by Q/Esc key" if state["quit_by_key"]
               else "window closed / kit quit was requested (window X or kit)")
        _lbl = ("INTERVAL COMPLETE" if (cine_iv is not None
                                        and state["ended_printed"])
                else "COMPLETE" if state["ended_printed"]
                else "NOT COMPLETE")
        print(f"SESSION_ENDED — t={state['t']:.1f}/{mission.t_end:.1f}  "
              f"playback {_lbl}  exit reason: {why}  wall {wall:.1f} s",
              flush=True)
    if clean and not (state["ended_printed"] or state["quit_by_key"]):
        return 1        # the loop ended early and NOBODY asked — that is
    return 0            # a failure, and the exit code says so


def parse_cine_interval(spec):
    """'T0:T1' -> (lo, hi) floats (ENTRY 8N, requirement 7: the
    OPTIONAL presentation playback interval). REFUSES loudly — a
    silently-mis-parsed interval would cut the author's footage
    without saying so, the exact class this file's meta apparatus
    exists to prevent. The bounds against the mission span are
    checked in main() once the ledgers are open; this function is
    pure and CPU-testable."""
    if spec is None:
        return None
    parts = str(spec).split(":")
    if len(parts) != 2:
        raise ValueError(f"--cine-interval wants T0:T1, got {spec!r}")
    try:
        lo, hi = float(parts[0]), float(parts[1])
    except ValueError:
        raise ValueError(f"--cine-interval wants numbers at the "
                         f"colon: {spec!r}") from None
    if not (lo >= 0.0) or not (hi > lo):
        raise ValueError(f"--cine-interval {spec!r}: need 0 <= T0 "
                         "< T1")
    return (lo, hi)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--speed", type=float, default=40.0,
                    help="sim seconds per real second (default 40)")
    ap.add_argument("--view", default=None,
                    help="start on this agent's cam instead of overhead")
    ap.add_argument("--record", action="store_true",
                    help="start with recording ON (toggle also at R)")
    ap.add_argument("--rec-res", type=int, default=960,
                    help="recorded frame side (agent cams cap at this; "
                         "960 is the rover rigs' NATIVE res from the "
                         "manifest — the old 640 default undersampled "
                         "them and made the burned caption illegible)")
    ap.add_argument("--hud-font", type=int, default=17,
                    help="omni.ui overlay font size (13 was 'difficult "
                         "to read' in the 2026-11-24 stream session)")
    ap.add_argument("--present-light", type=int, default=0,
                    help="add this many lux of dome LIGHTING in the "
                         "WINDOW only, as a readable PRESENTATION aid "
                         "(0 = raw: the map's own sun 4000 + dome 1000, "
                         "the lighting the evidence frames were measured "
                         "under). Geometry/optics never move; the "
                         "recording's meta names the mode.")
    ap.add_argument("--no-hud-window", action="store_true",
                    help="skip the omni.ui overlay (console ticker only)")
    ap.add_argument("--stream", action="store_true",
                    help="serve the app framebuffer over WebRTC (the "
                         "NVIDIA Isaac Sim Streaming Client connects to "
                         "this box): viewport + HUD + the same controls, "
                         "for SSH sessions with no local display")
    ap.add_argument("--stream-signal-port", type=int, default=49100,
                    help="streaming signal TCP port (kit takes the next "
                         "free one on a collision)")
    ap.add_argument("--stream-port", type=int, default=47998,
                    help="streaming media UDP port (same collision rule)")
    ap.add_argument("--stream-nowait", action="store_true",
                    help="play immediately instead of starting paused "
                         "until a streaming client connects")
    ap.add_argument("--offscreen", action="store_true",
                    help="headless boot (headless:True): NO display is "
                    "needed — the overlay is skipped (its omni.ui "
                    "widgets have no window to live in) and the "
                    "recorder rides rep render products + "
                    "rep.orchestrator.step, the SAME fill law "
                    "render_playback proved. The session AUTO-EXITS at "
                    "the final frame (nobody is at a keyboard to press "
                    "Q); REVIEW footage only — evidence stays the "
                    "pinned offline batch (DESIGN 12.9.19)")
    ap.add_argument("--cine", action="store_true",
                    help="entry 41b CINEMATIC REVIEW mode (the author's "
                    "final visual correction): an event-derived review "
                    "cam (angled aerial establishing / closer rover-"
                    "level and uav-level follows / closer task-site "
                    "shot) driven ONLY by recorded poses + key_events; "
                    "recognizable geometric robot bodies with heading "
                    "and projected name tags; and the MINIMAL mission "
                    "HUD burned at the frame edges INSTEAD of the "
                    "enormous 4-line technical caption — the technical "
                    "caption keeps riding every events.jsonl row "
                    "unchanged (the auditor's target), and the honesty "
                    "line stays in pixels as HUD row 1. Implies "
                    "--record; pairs with --offscreen for the GPU "
                    "window.")
    ap.add_argument("--cine-dt", type=float, default=0.5,
                    help="SIM seconds between recorded frames in "
                    "--cine mode. ENTRY 8T: in the unattended "
                    "--offscreen --record pass this is an EXACT GRID "
                    "STEP — t = interval start + n x dt, endpoint "
                    "capped IN (the 39:219 @ 0.5 brief = 361 frames; "
                    "the count is computed at start and CHECKED at "
                    "session end). Under a human window it stays a "
                    "MINIMUM spacing on the wall clock. encode --fps "
                    "then sets the watch speed — 800 frames at 12.5 "
                    "fps = 64 s of video showing the 400 s mission "
                    "at ~6.2x, a STATED presentation acceleration; "
                    "every frame's real sim t rides the sidecar "
                    "either way)")
    ap.add_argument("--cine-res", type=int, default=1280,
                    help="--cine render width (16:9)")
    ap.add_argument("--cine-interval", type=str, default=None,
                    metavar="T0:T1",
                    help="ENTRY 8N (requirement 7): OPTIONAL "
                    "presentation interval T0:T1 (SIM seconds) for "
                    "the --cine window — it STARTS at T0 and STOPS at "
                    "T1. This is a window ON the mission, NOT a cut "
                    "of it: positions.jsonl, the frame->sim-t sidecar "
                    "and the HUD's t=.../<full span> denominator all "
                    "keep the FULL 300 s span; only this playback's "
                    "start/stop moves, and meta.json records the "
                    "interval honestly. NOTHING auto-cuts at t=60: "
                    "with no interval the FULL mission plays, so "
                    "post-goal rover work stays showable "
                    "(requirement 8). Example: --cine-interval 0:150")
    ap.add_argument("--follow-agent", default=None, metavar="AGENT",
                    help="ASSET 8W HOVER-FOLLOW mode (the author's "
                    "verdict on the 8V side-by-side: 'jittery, "
                    "confusing cuts, robots too small'): ONE camera "
                    "hovering above-and-behind ONE subject, tracking "
                    "it CONTINUOUSLY over --follow-interval. NO "
                    "event-cut plan in this mode (no segment_plan, "
                    "no cuts, and deliberately NO wide fallback: if "
                    "the trees leave no clear path the recording is "
                    "REFUSED with a named table, never replaced by a "
                    "distant overview). Every placement passes the "
                    "shipped 8N checks (isaac/follow_law). Implies "
                    "--record; pairs with --offscreen for the GPU "
                    "window; cannot combine with --cine/--diag.")
    ap.add_argument("--follow-interval", default=None, metavar="T0:T1",
                    help="REQUIRED with --follow-agent: the bounded "
                    "SIM-seconds window this hover-follow recording "
                    "covers (a window ON the mission, same 8N law as "
                    "--cine-interval: ledgers/sidecar/HUD denominator "
                    "keep the full span).")
    ap.add_argument("--follow-dt", type=float, default=0.25,
                    help="FIXED sim-time grid step for --follow-agent "
                    "(cine_law.cine_grid_times: t = T0 + n x dt, "
                    "endpoint capped IN — requirement 7: recorded "
                    "poses sampled on a fixed grid, never invented). "
                    "39.3:45.3 at 0.25 = 25 frames — MEASURED clean "
                    "(tools/e8w_certify.py, out/e8w/); the brief's "
                    "nominal 45.8 tail REFUSES at 45.55/45.80 — "
                    "rover_a drives INTO the transition-tree stand "
                    "there (follow_cert_..._39.3_45.8_dt0.25.json "
                    "keeps that refusal on record).")
    ap.add_argument("--diag", action="store_true",
                    help="entry 41c DIAGNOSTIC STILL mode (the author's "
                    "visual-workflow correction BEFORE any final "
                    "video): render FIVE stills — full-scene overview, "
                    "UAV close-up, the two ground-hand close-ups in "
                    "plan-cut order, crash-site close-up — each one a "
                    "STATE of the --cine review camera at a time its "
                    "event plan derives, and verify programmatically "
                    "IN-SESSION: camera position/orientation/target "
                    "read back from the stage ops against the law, "
                    "the USD PROJECTION MATRIX cross-checked against "
                    "the tag law, clip range vs subject depth, real "
                    "bounding boxes (BBoxCache) projected to PIXEL "
                    "sizes against the minimum-subject law, analytic "
                    "occlusion vs the manifest's occluder boxes, and "
                    "asset<->agent association (prim exists + material-"
                    "bound + its xform equals that agent's "
                    "positions.jsonl row). Writes "
                    "<out>/isaac/diag_shots/<stamp>/ with PNGs, "
                    "events.jsonl (technical caption law byte-"
                    "UNMOVED — the e41 auditor rides it), report.json"
                    " + report.md, and prints HUMAN VISUAL INSPECTION:"
                    " PENDING. NO video is produced (brief item 8).")
    args = ap.parse_args()
    if args.cine:
        args.record = True      # --cine exists to RECORD; R still
                                # toggles inside a live window
    if args.diag:
        # the diagnostic stills are STATES OF THE --cine REVIEW CAMERA
        # — verifying any other camera would verify one the final
        # video never rides. Five stills, not a mission recording: the
        # diag path writes its OWN dir + sidecar (no stray empty
        # visual_recording dir for the next auditor to refuse), and
        # a diagnostic never opens a window.
        args.cine = True
        args.offscreen = True
        args.record = False
    if args.offscreen:
        # no window means no omni.ui overlay, decided ONCE here so the
        # session code never guesses (the try/except around the overlay
        # stays as the belt; this is the suspenders).
        args.no_hud_window = True
    # ASSET 8W: the hover-follow mode is its OWN camera law — decided
    # BEFORE any mission/GPU work, and decided SHUT against the other
    # camera laws (two camera laws in one window = two truths about
    # the same pixels; the window refuses to pick one silently).
    args.follow_interval_pair = None
    if args.follow_agent:
        args.record = True          # like --cine: it exists to RECORD
        if args.cine or args.diag:
            print("REFUSED: --follow-agent cannot combine with --cine "
                  "or --diag — the hover-follow mode exists precisely "
                  "to NOT ride the event-cut plan. One camera law per "
                  "run; remove the other flag.")
            return 2
    elif args.follow_interval is not None or args.follow_dt != 0.25:
        print("REFUSED: --follow-interval/--follow-dt require "
              "--follow-agent (a knob that does nothing on the mode "
              "you chose is never silently accepted — same law as "
              "--cine-interval).")
        return 2
    # ENTRY 8N: the interval parses ONCE, refuses LOUDLY, and rides
    # the session as a parsed pair (the session never re-guesses a
    # string). --diag verifies the WHOLE event plan — an interval
    # that hid half of it would un-verify the verification.
    try:
        args.cine_interval_pair = parse_cine_interval(
            args.cine_interval)
    except ValueError as e:
        print(f"REFUSED: {e}")
        return 2
    if args.cine_interval_pair is not None:
        if args.diag:
            print("REFUSED: --cine-interval is a PLAYBACK knob; "
                  "--diag verifies the WHOLE event plan (five stills "
                  "drawn from the full mission) — an interval would "
                  "hide half of what the verification claims to "
                  "cover. Remove one of the two flags.")
            return 2
        if not args.cine:
            print("REFUSED: --cine-interval requires --cine (it "
                  "windows the review-cam PLAYBACK; the fixed "
                  "overhead law ignores it — a knob that does "
                  "nothing on the mode you chose is never silently "
                  "accepted).")
            return 2
    if args.follow_agent:
        # the interval is REQUIRED (8W scope law: one bounded
        # continuous path; an open-ended follow has no honest frame
        # count) and parses through the SAME pure law as
        # --cine-interval.
        try:
            args.follow_interval_pair = parse_cine_interval(
                args.follow_interval)
        except ValueError as e:
            print(f"REFUSED: {e}")
            return 2
        if args.follow_interval_pair is None:
            print("REFUSED: --follow-agent requires --follow-interval "
                  "T0:T1 — the hover-follow mode records ONE bounded "
                  "continuous path (the 8W scope); an open-ended "
                  "follow would promise a frame count it cannot "
                  "state.")
            return 2
    # ENTRY 8T: the cadence is a GRID STEP in the unattended record
    # pass — its frame COUNT is a computed promise — so a
    # non-positive/non-finite step has no honest answer and REFUSES
    # before any GPU cycle (cine_law.cine_grid_times refuses the same
    # inputs; this is the CPU-side gate BEFORE the mission opens).
    if args.cine or args.follow_agent:
        try:
            cine_law.cine_grid_times(
                0.0, 1.0, args.follow_dt if args.follow_agent
                else args.cine_dt)
        except ValueError as e:
            print(f"REFUSED: {e}")
            return 2

    # ---- CPU preflight BEFORE any GPU cycle: no manifest, no window.
    try:
        mission = replay_law.Mission(args.out_dir)
    except Exception as e:
        print(f"REFUSED, nothing opened: {e}")
        return 1
    if args.follow_agent:
        # the subject must be a LEDGER agent and the interval must
        # touch recorded rows — the hover-follow cam films a RECORDED
        # robot on recorded poses, never an invented one (refusal
        # BEFORE the GPU: no SimulationApp exists yet at this line).
        if args.follow_agent not in mission.agents():
            print(f"REFUSED, nothing opened: --follow-agent "
                  f"{args.follow_agent!r} is not in the ledger fleet "
                  f"{', '.join(mission.agents())}")
            return 1
        _flo, _fhi = args.follow_interval_pair
        if not (_fhi > mission.t0 and _flo < mission.t_end):
            print(f"REFUSED, nothing opened: --follow-interval "
                  f"[{_flo:g},{_fhi:g}] lies outside the mission span "
                  f"[{mission.t0:g},{mission.t_end:g}] — no recorded "
                  "rows to follow there")
            return 1
    print("=" * 78)
    print(f"ISAAC VISUAL MODE — level-2 PLAYBACK of {Path(args.out_dir).name}")
    print(HONEST)
    print(f"t_span {mission.t0}..{mission.t_end} s   agents "
          f"{', '.join(mission.agents())}   cams "
          f"{', '.join(mission.cam_agents())}   "
          f"manifest digest {mission.man['digest'][:16]}…")
    colr = agent_colors(mission)
    print("agents: " + "  ".join(f"{a}={colr[a][1]}"
                                 for a in mission.agents())
          + "   (task sites ride GREEN beacons; the debris pile is "
          "AMBER among the law rocks)")
    print("controls: SPACE pause | C next cam | F follow (overhead "
          "tracks one agent) | TAB focus agent | M research card "
          "(overlay shows the focus agent's labeled card) | V clean "
          "view (hides the overlay) | , . step row | [ ] seek +-10s "
          "| - = speed | R record (auto event screenshots ride it) | "
          "I inspect | L log | Q quit")
    if args.offscreen:
        print("OFFSCREEN (headless:True): no display, no overlay, no "
              "viewport, no human at a keyboard — the mission plays "
              "at --speed, the recorder rides rep render products "
              "(the proven render_playback fill law), and the session "
              "AUTO-EXITS at the final frame. This is REVIEW footage: "
              "the pinned offline batch remains the ONLY evidence "
              "maker.")
    else:
        print("viewport is a normal isaac viewport: drag orbit, "
              "wheel zoom.")
    if args.diag:
        print("DIAG mode (entry 41c, the author's pre-final-video "
              "gate): FIVE diagnostic stills, each ONE STATE of the "
              "--cine review camera at a time its OWN event plan "
              "derives (overview / uav-level / two ground-hand "
              "close-ups in cut order / task site). Every claim about "
              "a still is a NUMBER measured from the stage after "
              "rendering — camera ops vs law, orient error, the "
              "projection matrix vs the tag law, clip range vs "
              "subject depth, REAL bounding boxes projected to "
              "pixels vs the 8%-of-frame minimum-subject law, "
              "analytic occlusion vs the manifest's occluders, and "
              "asset<->agent association (ops equal that agent's own "
              "positions.jsonl row). NO video is produced and NO "
              "pixel is judged — HUMAN VISUAL INSPECTION: PENDING.")
    if args.cine:
        print("CINE review mode: the review cam CUTS between event-"
              "derived shots (wide/follow/site — every cut names its "
              "ledger row in meta), bodies are geometric robots with "
              "projected name tags, and the burned text is the MINIMAL "
              "mission HUD (the full technical caption still rides "
              "events.jsonl — the auditor's byte target does not "
              "move). Frames record on a SIM cadence "
              f"(--cine-dt {args.cine_dt:g} s)"
              + (" — GRID (entry 8T): the unattended recorder drives "
                 "the clock; spacing exact, endpoint included, frame "
                 "count computed here, not at the renderer."
                 if (args.cine and args.offscreen and args.record)
                 else " — a MINIMUM spacing on the interactive "
                      "wall clock: a viewer's render tempo moves the "
                      "frame times, and every row says so."))
        print("CINE 8N laws: follow shots place at MEDIUM distance "
              "(26-42% of the frame edge, terrain around the hand — "
              "site close-ups keep 30-62%); the LENS position is "
              "checked against tree/roof/robot boxes (cam_clear) and "
              "rays test the stage scan THROUGH instance proxies; a "
              "close-up with NO clear angle falls back to the SAFE "
              "WIDER camera instead of filming through the branch; "
              "the burned engine line AND meta read the same "
              "engine_note() provenance tiers.")
    if args.follow_agent:
        _flo, _fhi = args.follow_interval_pair
        print("HOVER-FOLLOW mode (ASSET 8W — the author's verdict on "
              "the 8V video: 'jittery, confusing cuts, robots too "
              f"small'): ONE camera, ONE subject ({args.follow_agent}), "
              "ONE continuous path over "
              f"t=[{max(mission.t0, _flo):g},{min(mission.t_end, _fhi):g}] "
              f"at {args.follow_dt:g} SIM s per frame "
              f"({len(cine_law.cine_grid_times(max(mission.t0, _flo), min(mission.t_end, _fhi), args.follow_dt))} "
              "frames expected, endpoint included — the SAME 8T grid "
              "law). The event-cut plan is NOT used in this mode: no "
              "segment_plan, no cuts, and deliberately NO wide "
              "fallback — if ANY grid tick has no clear candidate the "
              "whole recording is REFUSED with a named table, never "
              "silently replaced by a distant overview (the brief's "
              "explicit-report law). The lens hovers above-and-behind "
              "the EMA motion bearing at an aperture-solved standoff "
              "(diag_law.solve_d0 — one law with the event-cut "
              "ladder), and every shipped placement passes the "
              "shipped 8N checks: frustum/clip/FOLLOW band "
              "(26-42%, 'too small' cannot return)/centered/"
              "cam_clear + 9-ray rayset over the stage scan "
              "(instance-proxy trees) + 2 m terrain sampling. "
              "Smoothing (EMA center + EMA bearing) moves the CAMERA "
              "only; the robot rides pose_at rows at exactly the "
              "grid times. Burned text: honesty line + controller + "
              "robot + sim time — nothing else.", flush=True)
    span = mission.t_end - mission.t0
    print(f"at {args.speed:g}x the {span:.0f} sim s of mission finish in "
          f"~{span / args.speed:.1f} REAL s — and at the end "
          + ("the OFFSCREEN session ENDS on its own (clean_exit true)."
             if args.offscreen else
             "the window STAYS OPEN at the final frame until Q "
             "(or Esc, or window X)."))
    if (args.cine or args.follow_agent) and args.offscreen and args.record:
        if args.follow_agent:
            _glo = max(mission.t0, args.follow_interval_pair[0])
            _ghi = min(mission.t_end, args.follow_interval_pair[1])
            _gdt = args.follow_dt
            _tag = "FOLLOW GRID ETA (ASSET 8W — the frame count is " \
                   "law; follow_track.jsonl counts the SAME ticks)"
        else:
            _glo = (max(mission.t0, args.cine_interval_pair[0])
                    if args.cine_interval_pair else mission.t0)
            _ghi = (min(mission.t_end, args.cine_interval_pair[1])
                    if args.cine_interval_pair else mission.t_end)
            _gdt = args.cine_dt
            _tag = "CINE GRID ETA (entry 8T)"
        print(f"{_tag}: "
              f"{len(cine_law.cine_grid_times(_glo, _ghi, _gdt))}"
              f" cadence frames film t [{_glo:g}, {_ghi:g}] at "
              f"{_gdt:g} sim s per step — REAL time = frames "
              "x render cost; the speed line above describes "
              "interactive playback only.", flush=True)
    if args.stream:
        import socket
        ip = "?"
        try:
            so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            so.connect(("8.8.8.8", 1))      # routing lookup only: the
            ip = so.getsockname()[0]        #   UDP socket sends nothing
            so.close()
        except Exception:
            pass
        print(f"STREAM: point the NVIDIA Isaac Sim Streaming Client at "
              f"{ip} — signal TCP {args.stream_signal_port}, media UDP "
              f"{args.stream_port} (open both in the firewall; if the "
              "server is behind NAT set the client's address to the "
              "reachable one). EVERY control works from the client: "
              "SPACE/C/,/./[/]/-/=/R/I/L/Q are injected as real key "
              "events, and the HUD + every cam ride the streamed "
              "picture.")
        if not args.stream_nowait:
            print("STREAM: mission starts PAUSED and resumes the moment "
                  "the client connects.")
    print("=" * 78)

    from isaacsim import SimulationApp            # EULA gate: venv only
    # entry 41 (DESIGN 12.9.19): ONE expression chooses the mode —
    # --offscreen boots headless (no display needed; recorder rides
    # rep render products); the default stays the visible window.
    app = SimulationApp({"headless": args.offscreen})
    try:
        rc = _session(app, mission, args)
    except Exception:
        # the shutdown law, pinned by _self_check: main() holds the ONE
        # close call every path passes through — a crash must release
        # the GPU so the author can put the model back.
        import traceback
        traceback.print_exc()
        print("VISUAL_SESSION_FAILED — the window was closed on the error "
              "above; any recording left behind carries clean_exit:false "
              "in its meta — PARTIAL, never a claim")
        rc = 1
    # THE EXIT LAW (the author's 2026-12-01 23:17 --diag window, the
    # brief's item 7): this installed build's SimulationApp defaults
    # fast_shutdown=True, and its OWN source says a plain shutdown
    # under fast shutdown "exits the process with status 0" — the
    # interpreter is TERMINATED inside close(), so the sys.exit at the
    # bottom of this file never runs and the status the process ends
    # with is this call's exit_code argument (default 0). That is why
    # a session that printed VISUAL_SESSION_FAILED and set rc=1 above
    # still showed ISAAC_PROCESS_RC=0 at the window. Passing rc through
    # close is THIS build's documented API for preserving the caller's
    # exit status (its comment says "preserve the caller's exit status
    # instead"); keep the return+sys.exit for any non-fast-shutdown
    # path or older build. _self_check PROBES the installed source
    # (READ, not imported, strata up, zero GPU) for both halves of
    # this law, and the --diag window script additionally treats a
    # missing report.json/meta.json as failure even if some future
    # build renames success again (a success line is not an artifact).
    app.close(exit_code=rc)
    print("visual session done — put the model back when ready "
          "(tmux new -s strata -d ~/Strata/run-iq3_s.sh)")
    return rc


# ------------------------------------------------------------- self-check
# CPU STATIC laws for the window file. The painting itself (viewport,
# keyboard, RTX) is AUTHOR-run in the venv — same law as
# render_playback — but WHAT it may reuse, WHAT it must say, and WHICH
# API SHAPE it must speak are held here, where system python3 can check
# it with strata up. --ui-check below is the dynamic half of the same
# idea: it reads the venv's SHIPPED declarations instead of trusting
# this file's memory.

def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))
    src = Path(__file__).resolve().read_text()
    say(all(callable(getattr(rpmod, f, None)) for f in
            ("law_world", "law_visible", "look_at_orient",
             "preview_material", "main")),
        "render_playback exposes the whole reused surface (module-level "
        "import: the reuse is a dependency, not a copy-paste)")
    own_defs = [ln for ln in src.splitlines()
                if ln.lstrip().startswith("def ")
                and any(n in ln.split("(")[0]
                        for n in ("preview_material", "look_at_orient"))]
    say(not own_defs,
        "visual_playback defines NO material/camera math of its own — the "
        "renderer's proven laws or nothing")
    say("rpmod.law_world(" in src and "rpmod.law_visible(" in src,
        "the window builds the SAME law's world (trap-4 swap, timed "
        "clears) that the evidence renders use")
    say("PLAYBACK" in HONEST and "NOT BUILT" in HONEST,
        "the honesty line lives in the CODE (printed at startup and "
        "inside every HUD line), not only in the docs")
    say(_caption(["x" * 200, "b", "c", "d", "e"])
        == ["x" * 110, "b", "c", "d"],
        "burned caption: 4 lines x 110 cols — a recording can never "
        "escape saying PLAYBACK")
    say('sys.path.insert(0, str(ROOT / "isaac"))' in src
        and "import replay_law" in src,
        "mission truth comes from isaac/replay_law (CPU law), never from "
        "anything decided inside the window")
    def lit(*parts):
        return "".join(parts)     # a pin's literal is spelled in PARTS so
                                  # this file's own check lines never hold
                                  # the token the pin chases: a negative pin
                                  # that spells its own forbidden word can
                                  # never fail, and a positive one can
                                  # never survive a regression. (the first
                                  # draft of these three pins was exactly
                                  # this self-defeating shape.)
    say(lit("lab.te", "xt = lines") in src and lit("word_wrap=", "True") in src
        and "model" not in "".join(
            ln.split("#")[0] for ln in src.splitlines()
            if "lab" in ln and "." in ln),
        "HUD labels speak the installed omni.ui law (Label.text is a "
        "property; the model-attribute path killed the first visual run "
        "2026-11-22 — and any revived model line touching lab still "
        "trips the join)")
    say(lit("get_default_app_", "window") in src
        and lit("subscribe_to_keyboard_events(key", "board") in src
        and lit("KEY_PRESS", "ED") not in src
        and lit("KEY_RELEAS", "ED") not in src
        and lit("keyboard_", "interface") not in src
        and lit("omni.appwindow.get_ap", "p_window") not in src,
        "keyboard speaks the installed omni.appwindow/carb.input law "
        "(get_default_app_window + subscribe_to_keyboard_events) and "
        "NEVER the old pair that does not exist in this build and killed "
        "the first visual run")
    say(src.count(lit("app.clos", "e(")) == 1
        and lit("app.clos", "e(exit_code=rc)") in src
        and lit("VISUAL_SESSION_FA", "ILED") in src
        and lit("clean_ex", "it") in src,
        "ONE close call, in main(), on EVERY path — clean end, early "
        "return or crash — AND it hands rc across: this installed "
        "build's fast-shutdown teardown TERMINATES the interpreter "
        "inside the close call, leaving the process status at that "
        "call's exit_code argument (default 0), so main()'s rc=1 died "
        "unexported in the author's 23:17 crash (FAILED banner "
        "printed, ISAAC_PROCESS_RC=0, sys.exit at the bottom never "
        "ran). The installed source is probed two items below for "
        "both halves of this law. An exception can never strand the "
        "GPU, and a crashed recording says PARTIAL in its meta")
    _sap = _venv_sp(say) / "exts" / "isaacsim.simulation_app" / \
        "isaacsim" / "simulation_app" / "simulation_app.py"
    say(_sap.is_file(),
        f"the installed SimulationApp source is READABLE for the "
        f"exit-code probe ({_sap}) — the exit law above stands on the "
        "shipped build, read here (never imported), strata up, zero GPU")
    _satxt = _sap.read_text()
    say(lit("def close(self, wait_for", "_replicator") in _satxt
        and lit("exit_", "code") in _satxt
        and lit("exits the process with status 0", "") in _satxt,
        "the INSTALLED close() exposes an exit_code argument AND the "
        "shipped comments state the hazard verbatim ('app.shutdown() "
        "under fast shutdown exits the process with status 0') — our "
        "exit law is the build's own documented escape hatch, not a "
        "guess about NVIDIA's API (the phantom-API law, honored in "
        "reverse: probe the interface before the process depends on it)")
    upd = [ln for ln in src.splitlines()
           if ln.split("#")[0].strip() == lit("app.upda", "te()")]
    say(len(upd) == 1 and lit("if not app.up", "date()") not in src
        and src.count(lit("app.qui", "t()")) == 0
        and lit("post_qui", "t()") in src,
        "the 6.2 LIFECYCLE law: the update call appears EXACTLY ONCE, as a "
        "statement, and its truthiness is NEVER tested — this build's "
        "update call returns None, and `not None` ended the SECOND real "
        "window on its first rendered frame. the loop lives on "
        "is_running alone; the ONLY quit path is the Q/Esc key — and Q "
        "stops the LOOP via the kit app's post_quit() (a THIRD real "
        "session: Q hit AttributeError, this build's SimulationApp has NO "
        "quit() method — the shipped loop-stop NVIDIA's own comment names "
        "is post_quit; close() stays the ONE call in main(), never called "
        "from the key).")
    say(lit("MAX_FRAME", "_DT") in src and lit("dt = MAX_FRAME", "_DT") in src,
        "the clock honesty law: one frame's real dt is CLAMPED before it "
        "buys sim time — first-frame warmup freezes (seconds!) can never "
        "teleport the timeline past frames the viewer never saw")
    say(lit("SESS", "ION_ENDED") in src and lit("NOT COMPL", "ETE") in src
        and lit("STAYS OP", "EN") in src,
        "the console ANSWERS the lifecycle question: SESSION_ENDED names "
        "the exit reason and says playback COMPLETE or NOT COMPLETE; the "
        "end print promises STAYS OPEN; an unrequested early end exits 1")
    say(lit("omni.kit.livestream.app/primaryStream", "/") in src
        and lit("set_extension_enabled_immedi", "ate") in src,
        "--stream ENABLES the installed ext that owns the framebuffer "
        "capture and sets its primaryStream/... settings BEFORE enabling "
        "(its startup builds the server from exactly those); HUD + cams "
        "ride the one picture, nothing is rebuilt for streaming")
    say(lit("Serv", "er(") not in src and lit("stream_vi", "deo") not in src
        and lit("import omni.kit.livestr", "eam") not in src,
        "ONE picture law: this file never builds a stream server, never "
        "feeds it frames, never imports the streaming modules — the ext "
        "owns the capture, so the window and the stream cannot drift")
    say("omni.kit.livestream.client_connected" in src
        and "omni.kit.livestream.client_disconnected" in src
        and "type_from_string" in src,
        "the connect gate speaks the shipped detection: the webrtc ext's "
        "client_connected / client_disconnected carb events, subscribed "
        "by carb.events.type_from_string + by-type pop")
    say(lit("stream_", "wait") in src and lit("stream-", "nowait") in src,
        "--stream starts PAUSED until the client CONNECTS (the connect "
        "event or SPACE resumes; --stream-nowait opts out; and if "
        "detection is unavailable the wait is DROPPED, not hung)")
    say(lit("subscribe_to_input_", "events") in src
        and lit("DeviceType.KEY", "BOARD") in src,
        "streamed keys are REAL keyboard events: ONE device-agnostic "
        "subscription filtered to DeviceType.KEYBOARD answers local AND "
        "injected client keys (the webrtc InputHandler maps them to the "
        "same KeyboardInput enum); the app-window keyboard is fallback "
        "only")
    say(lit("def own_vis", "(") in src
        and lit("own_vis(marker_prims", ", UsdGeom") in src,
        "the EYE-BLACK law: the viewer's OWN marker paint is hidden in "
        "its eye view — the first stream sessions showed all-black rover "
        "views because each eye cam sits at its body sphere's center, "
        "and the INSIDE of a single-sided sphere renders exactly black")
    say(lit("fit", "_z") in src and lit("act_x0", ", act_x1") in src,
        "overhead frames the ACTION box (every recorded position + every "
        "marker) at an explicit 24/24-optics fit height — not the stage "
        "bounds (a 1000 m map with a 350 m story in one corner read as "
        "'empty terrain' to the author)")
    say(lit("follow", "_i") in src
        and lit("follows = [None]", " + mission.agents()") in src,
        "F cycles overhead-follow, agent by agent, driving the SAME "
        "scripted overhead Xform ops C/set_view use — the requested "
        "follow reuses existing camera controls, no second camera law")
    say(lit("/Beacon", "s/") in src and lit("task_", "cap") in src,
        "task sites ride emissive beacons, and WHICH sites is read from "
        "the scenario's OWN task_cap entries (a site with no manifest "
        "marker prints NONE — never an invented position): the crash "
        "site is findable from overhead")
    say(lit("Debris", "Mat") in src and lit("edits_", "printed") in src,
        "the debris event: exactly the edited boxes are painted amber "
        "among the law cubes, and the loop shouts ONE [edit] line per "
        "cleared ledger time — the shove is findable BEFORE it happens "
        "and announced as it happens")
    say(lit("Gf.Quatf(Gf.Vec3", "d") not in
        src[:src.find(lit("def _gfx", "_check"))],
        "the CRASH law (second stream session, 2026-11-22): NO axis-"
        "angle Gf.Quatf in the window code — these bindings have no "
        "such ctor (Boost.Python.ArgumentError killed apply()'s first "
        "frame). the probe INSIDE _gfx_check deliberately EXECUTES it "
        "to prove it is still rejected, so the ban is scoped to the "
        "window code")
    say(lit("def cone_orient", "(") in src
        and lit("cone_orient(p[3]", ", Gf)") in src,
        "ONE heading law for the cones: the marker loop calls "
        "cone_orient with the SAME degrees-yaw stream the eye cams "
        "ride, and cone_orient spells only ctor-verified installed "
        "calls (Rotation takes DEGREES and composes LEFT-first; "
        "Quatf(real, Vec3f(imag)) converts the double quat)")
    say(lit("def _gfx_ch", "eck") in src
        and lit("VIEW_GFX_CH", "ECK_OK") in src
        and lit("--gfx-", "check") in src
        and "SimulationApp" not in src[src.find(lit("def _gfx", "_check")):]
        and "isaacsim" not in src[src.find(lit("def _gfx", "_check")):]
        and "carb." not in src[src.find(lit("def _gfx", "_check")):],
        "the transform class-guard exists AND cannot launch Isaac: it "
        "is pxr-only on an in-memory stage (no SimulationApp, no "
        "isaacsim, no carb), runs under the venv python with strata "
        "UP, and CONSTRUCTS the exact Gf/UsdGeom/UsdShade calls the "
        "view fixes make — this class of crash is caught pre-session")
    # ---- entry 14: observability through the window.
    say(lit("e.input == K.TA", "B") in src
        and lit("e.input == K.", "V:") in src
        and lit("focus", "_i") in src and lit("clean_", "view") in src
        and '"TAB"' in src and '"V"' in src,
        "TAB cycles the focus agent and V toggles clean view; BOTH ride "
        "the same device-agnostic keyboard law and join BOUND_KEYS, so "
        "--ui-check validates their NAMES against the installed enum "
        "BEFORE any GPU session")
    say(lit("mission.panel_lin", "es(") in src
        and lit("mission.feed_lin", "es(") in src
        and lit("import obs", "rve") not in src,
        "the knowledge panel and merged feed are CALLED from the window "
        "but DERIVED in replay_law -> observe: the window never "
        "re-derives beliefs (one knowledge law, and the window stays a "
        "painter)")
    say(lit("overlay.set_vis", "ible") in src and lit("overlay.vis", "ible")
        in src,
        "clean view flips the OVERLAY visibility only (both installed "
        "spellings attempted; failure is caught, never a crash) — the "
        "burned caption law in rec_step is untouched, so a clean-view "
        "recording still shouts PLAYBACK")
    say(lit("events.", "jsonl") in src and lit("rec_", "caps") in src
        and lit("ledgers_at_re", "cord") in src,
        "the recording grows an events sidecar: every frame's exact "
        "caption row + the mission's own merged feed + ledger counts "
        "in meta.json — requirement 6: a future video carries its "
        "event record, in the ledgers' words, not a second narration")
    # ---- entry 20: research mode + automatic event screenshots.
    say(lit("e.input == K.M", ":") in src and lit('"M"', ",") in src
        and lit("state[\"resea", "rch\"]") in src,
        "M toggles RESEARCH MODE and its NAME joins BOUND_KEYS, so "
        "--ui-check validates the key against the installed enum "
        "BEFORE any GPU session; the state flag is what the overlay "
        "reads — the window decides nothing about the card's CONTENT")
    say(lit("mission.card_", "lines(focus_agent") in src
        and lit("if state[\"resea", "rch\"]") in src
        and lit("else mission.hud_lin", "es") in src,
        "ONE overlay, two texts: the mission HUD or the focus agent's "
        "research card, both fetched through replay_law -> observe — "
        "the window never authors a HUD fact in either mode, and the "
        "camera name rides labeled as viewer state")
    say(lit("mission.key_ev", "ents()") in src
        and lit("def capture_ev", "ent") in src
        and lit("row_t", "") in src and lit("key_ev", "ents()") in src,
        "the event law is REUSED, not re-narrated: state loads the "
        "observe.key_events index, crossing it narrates + fires "
        "capture_event, each shot's sidecar row carries the event ROW's "
        "t (row_t) beside the frame's crossing t — the pause-the-video-"
        "to-the-ledger-row sync, one law for shots and package alike")
    say(lit("event_sh", "ots") in src and lit("\"kind\": \"key_ev", "ent\"")
        in src,
        "a recording's meta counts its event SHOTS and events.jsonl "
        "carries the full key-event index beside the frame rows — a "
        "clip plus its index is enough to find the frame for any "
        "ledger moment")
    say(lit("cap = _caption(mission.hud_", "lines") in src
        and src.count(lit("cap = _caption(mission.hud_lines(state[",
                          "\"t\"]))")) == 3,
        "ALL THREE capture paths (routine frame, event shot, entry-41c "
        "diagnostic still) burn the SAME 4-line caption law from "
        "replay_law into their sidecar rows — a diagnostic frame "
        "carries the PLAYBACK honesty line exactly like every other "
        "recorded frame, and the entry-41 auditor rides the diag dir's "
        "events.jsonl unchanged (counted EXACTLY three times: the "
        "three capture sites, the pin itself never spells the joined "
        "call; entry 41c ADDED the third site deliberately)")
    # ---- entry 23: the recording becomes a RESEARCH VIDEO the author
    # can read (2026-11-24 GPU session: dark frame, tiny caption, no
    # mp4, twins in events/, key_event index rows unlabeled).
    say(lit("def _burn_caption", "(") in src
        and src.count(lit("_burn_caption(im, c", "ap")) == 3,
        # 3 = the def + EXACTLY two call sites. entry 41b --cine moved
        # both calls into an else (the minimal HUD replaces this burn
        # IN THE PIXELS there; the technical caption still rides every
        # sidecar row) — the count law is def+2 calls, not a whitespace
        # assumption (a pin that breaks on INDENTATION is testing the
        # formatter, not the law).
        "the burned caption is ONE helper called EXACTLY TWICE — sized "
        "to the frame (width//40), DejaVu-Bold, WRAPPED so the 108-char "
        "PLAYBACK line can never run off the edge (the author saw 'tiny "
        "yellow HUD text crowded into the upper-left corner' at 640 px; "
        "the honesty line the clip can never escape was the line that "
        "was clipping)")
    say(lit('default=', '960') in src
        and lit('--rec-res", type', '=int') in src,
        "recording default is the rover rigs' NATIVE 960 side (the old "
        "640 cap undersampled every agent cam for presentation and left "
        "the caption illegible — perception EVIDENCE stays the offline "
        "batch's own 960/1920 frames, untouched)")
    say(lit('"wall": round(time.', 'time()') in src,
        "every routine frame row carries BOTH clocks — sim t (the time "
        "law, entry 18) and the real wall stamp of capture — so the "
        "encoder can MEASURE the viewer's tempo (pauses, seeks, speed "
        "changes) instead of assuming one")
    say(lit("def capture_event(", "batch") in src
        and src.count(lit("capture_event(", "batch")) == 2,
        "event shots are BATCHED: the loop hands capture_event the "
        "whole crossing batch (def + call site counted twice) — one "
        "picture per instant, not a pile of pixel-identical twins (the "
        "20261123 session put 15 twins on disk); every event in the "
        "batch keeps its OWN sidecar row, twins sharing the shot file")
    say(lit("shares_", "shot") in src and lit("def _safe", "(") in src,
        "twins are HONEST duplicates (shares_shot rides their rows — the "
        "information lives in the ledger rows, the duplicate bytes add "
        "nothing) and event names survive grep (_safe collapses "
        "partition component-list punctuation; agent + camera + sim t "
        "+ event in every name)")
    say(lit("f\"eye:{prim['", "agent']}\"") in src
        and lit("if f\"eye:{prim['", "agent']}\" in cams") in src,
        "the event shot switches to the EVENT AGENT'S own eye cam when "
        "it has one (the 20261123 discovery shot was the VIEWER's "
        "rover_a view 43 m from the site — the wrong witness); raw view, "
        "NOT re-aimed: the entry-14 no-restaged-look law stays whole")
    say(src.count(lit("\n        own_vis(marker_prims, Usd", "Geom")) == 2
        and src.count(lit("\n            own_vis(marker_prims, Usd",
                          "Geom")) == 1,
        "the EYE-BLACK law guards the SHOT too: own_vis is applied for "
        "the shot's view, RESTORED for the viewer's view in a finally "
        "(3 call sites: set_view, shot, restore) — capturing from an "
        "agent's cam inside its own single-sided sphere without the "
        "hide renders exactly black, and an unrestored hide would leak "
        "the shot's choice into the viewer's next overhead frames")
    say(lit('{**e, "kind": "key_ev', 'ent"') in src
        and lit('"event_kind": e["kind"', "]") in src,
        "the sidecar's key-event rows wear their LABEL AFTER the merge: "
        "entry 20 wrote the label FIRST and **e — every event has its "
        "own kind — OVERWROTE it, so the on-disk index arrived as kind "
        "'comms_restore' etc.; the --self-check text pin was GREEN the "
        "whole time (it only ever sees SOURCE — lesson 13 rhymes: the "
        "runtime fact ships or sinks at EXECUTION). The label now "
        "follows **e and the event's own kind rides event_kind; "
        "encode_video reads both shapes off the 20261123 dirs")
    say(lit('"--present-light", type=int, default=', '0') in src
        and lit("args.present_light", " > 0") in src
        and lit("/Presentation", "Ambient") in src
        and lit("stage_lighti", "ng") in src,
        "presentation lighting is a GATED VIEWER AID, raw is the "
        "default: the dome light is added WINDOW-side only (never in "
        "law_world, never in offline_batch), geometry/optics never "
        "move, and meta.json NAMES the lighting mode — a bright "
        "recording can never pretend to be raw evidence. The author's "
        "dark frame measured TRUE for the evidence world too: pinned "
        "blind controls are luma 4.2-13.5 under the map's own "
        "sun+dome — dark shadowed POVs are physics, not exposure")
    say(src.count(lit("encode_", "video.py")) == 3,
        "the mp4 handoff is a NAMED STEP in three places (module law, "
        "meta.json's exact command, the end-of-session console print) "
        "— 'encode with ffmpeg later if wanted' was a wish; the "
        "2026-11-24 author session deserved the command, and the "
        "isaac/encode_" + "video.py tool is the CPU-side encoder "
        "(H.264 + frame->sim-time sidecar) that turns the PNG pile "
        "into a playable research video")
    say(lit('style={"font_size": args.hud_', "font}") in src
        and lit('"--hud-', 'font"') in src,
        "the overlay's font is an author knob (--hud-font, default 17 "
        "in a 780px window) — 13 px in a 640 px window was 'difficult "
        "to read' over the Streaming Client; V keeps its clean-cut "
        "meaning and the sectioned card (observe law) is what the "
        "larger text organizes")
    say(lit("def _burn_", "callout") in src
        and src.count(lit("_burn_callout(", "im,")) == 2,
        # def + ONE call site (entry 41b: the call now sits in the
        # non-cine else — in --cine mode the bottom HUD BAND already
        # carries the SAME crossed rows, and painting the same words
        # twice at the same edge is not information. whitespace is not
        # the law; def+1 call is.)
        "every event STILL burns a bottom callout band carrying the "
        "RECORDED event text (presentation.event_callout — key_events "
        "law): the screenshot explains itself — event, ledger t, "
        "meaning — WITHOUT one invented word of agent reasoning "
        "(entry 24). Called EXACTLY once, at the event-shot site: "
        "routine footage stays clean and the band never touches the "
        "isaac raw frames")
    say(lit("im.height - band", ",") in src
        and lit("_burn_caption(", "im, cap)") in src,
        "caption band TOP + callout band BOTTOM: the camera CENTER — "
        "where the marker projects, where a discovery IS — stays "
        "uncovered by text (the author's short-title/compact-overlay/"
        "center-clear readability law)")
    say(src.count(lit('"decision_eng',
                       'ine": mission.engine_note()')) == 2
        and lit('"engines": presentation.engine_',
                "fields(tr.scen)") in src,
        "every recording's meta.json names the DECISION ENGINE "
        "(entry 26): the label + per-agent engine_fields — no "
        "screenshot dir can be presented without its engine "
        "provenance (deterministic python, NOT LLM/RL; isaac eye "
        "pixels are evidence feeding the rules). ENTRY 8N: BOTH "
        "meta writers "
        "(recording + --diag) call mission.engine_note() — the SAME "
        "provenance tiers the burned HUD reads (scenario block -> "
        "grid results.json row -> run-dir name -> module default). "
        "The hardcoded module DEFAULT that used to live here stamped "
        "'Rule-Based Baseline' onto the 8L PPO recording: pixels and "
        "meta disagreed, and the meta is what auditors grep. TWO "
        "call sites, count-pinned — a third writer that hardcodes a "
        "label is this tooth's failure shape)")
    # ---- entry 41 (DESIGN 12.9.19): the OFFSCREEN mode.
    say(lit('"--offsc', 'reen"') in src
        and src.count(lit("SimulationAp", "p({")) == 1
        and lit('{"headless": args.offsc', 'reen}') in src,
        "OFFSCREEN is ONE expression at ONE app construction: the "
        "default stays the visible window, --offscreen boots headless "
        "(the recorder never needed a window — it rides rep render "
        "products + orchestrator.step, the fill law render_playback "
        "proved on the pinned batch) — no second boot path to rot")
    say(src.count(lit("args.no_hud_window = Tru", "e")) == 1
        and lit("if args.offscreen:", "\n") in src,
        "no-hud under offscreen is decided ONCE in main() (the overlay "
        "has no window to live in; the try/except NOTE path stays as "
        "the belt) — the session code never guesses what mode it is in")
    say(lit("OFFSCREEN session \"", "\n") in src
        and lit("ends now (frames recorded, meta clean_", "exit") in src,
        "the unattended END law: with no human to press Q, the "
        "offscreen loop STOPS at the final frame — main()'s ONE close "
        "call runs, the recording finally writes its meta (clean_exit "
        "true, frames counted), and a Strata stop-window never idles "
        "on a loop nobody can quit. The banner says REVIEW-only: the "
        "pinned offline batch remains the ONLY evidence maker")
    # ---- entry 41b --cine: the presentation may CHANGE; the AUDIT
    # chain may not. these pins hold the line the author's own brief
    # drew ("keep the complete technical audit information in logs",
    # "events faithfully match the original recorded simulation").
    say(lit("import cine_", "law") in src,
        "the cinematic/HUD/tag law lives in isaac/cine_law.py — a CPU "
        "module with its own --self-check — not inline where only a "
        "GPU session could read it")
    say(lit("cine_law.segment_plan(", "mission.key_events()") in src
        and lit("cine_law.segment_at(", "cine_plan") in src,
        "--cine cuts are DERIVED from the key-event index (the same "
        "observe.key_events law the event screenshots ride) — no "
        "hand-placed camera moments")
    say(lit('pose_at(seg["subject"]', ", t)") in src
        and lit("diag_law.site_nominal_box(", "mission") in src
        and lit("THE CAMERA MOVES; THE ROBOTS DO NOT") in src,
        "the review cam is positioned ONLY from recorded pose rows and "
        "manifest marker/pile boxes (site_nominal_box reads the pile "
        "from the manifest's OWN edits — round three: fixed standoffs "
        "replaced by the verified placement ladder, but the INPUTS "
        "are the same rows they always were), and the meta SAYS the "
        "law next to the plan it rode. (the pinned call CHANGED with "
        "the law: an earlier version of this pin named "
        "cine_law.site_cam — when a law moves, its pins move WITH it "
        "and say why; a pin that names a dead function is a fossil, "
        "not a gate)")
    say(src.count(lit('cine_law.burn_hud(', "im")) == 3
        and lit('"hud_burned"') in src
        and lit('"view": vkey, "caption": cap') in src,
        "the MINIMAL HUD burns at the frame edges in BOTH recording "
        "capture paths AND on every entry-41c diagnostic still (the "
        "stills the human/ChatGPT read must speak the FINAL video's "
        "text language, or the inspection judges a picture the video "
        "never shows), its text rides the sidecar as hud_burned — and "
        "the technical 'caption' field the entry-41 auditor compares "
        "byte-for-byte is UNMOVED in the same rows (counted EXACTLY "
        "three times: rec_step, capture_event, _diag)")
    say(lit("row[\"hud_burned\"] = hud") in src,
        "event stills in --cine carry the burned HUD rows too (a shot "
        "whose text no row records is an unanchored claim)")
    say(lit("cine_grid = bool((args.cine or follow)",
             " and args.offscreen") in src
        and lit("state[\"last_rec_t\"] < state[\"t\"] if cine_grid") in src
        and lit("= cine_law.cine_grid_next(", "\n") in src
        and lit("grid_dt = args.follow_dt if follow else args.cine_dt") in src
        and lit("state[\"t\"] - state[\"last_rec_t\"] >= grid_dt") in src
        and lit('"cadence_s_sim_nominal"') in src,
        "ENTRY 8T CADENCE LAW, BOTH MODES PINNED: the unattended "
        "--offscreen --record --cine pass films on the EXACT SIM grid "
        "(recorder-driven clock, one captured frame per grid step, "
        "cine_law.cine_grid_next drives the advance) while a human "
        "window keeps the wall-clock FLOOR law untouched — every row "
        "still carries its REAL wall capture time; the acceleration "
        "is named, never smuggled. (the old single pin certified only "
        "the floor — exactly the gap that filmed 45 of 361 frames "
        "green; the 8S diagnosis named the pin as part of the bug) "
        "ASSET 8W: --follow-agent REUSES this one grid law — the "
        "cadence var is grid_dt (follow_dt for the follow mode, "
        "cine_dt otherwise); a second cadence law for the follow "
        "mode is what this pin's grid_dt spellings refuse")
    _gx = cine_law.cine_grid_times(39.0, 219.0, 0.5)
    say(len(_gx) == 361 and _gx[0] == 39.0 and _gx[-1] == 219.0
        and all(round(_gx[i + 1] - _gx[i], 9) == 0.5
                for i in range(len(_gx) - 1))
        and _gx == [cine_law.cine_grid_next(39.0, 0.5, n, 219.0)
                    for n in range(361)],
        "EXECUTED (13: EXECUTE our calls): the 8S brief's numbers — "
        "39:219 @ 0.5 = 361 frames from 39.0 through 219.0, spacing "
        "exact, endpoint included — and the session's one-step form "
        "agrees with the whole-grid form point for point")
    say(lit("cine_law.cine_first_event_i(", "_kev") in src
        and lit("\"ev_i\": _evi0", ",") in src,
        "with an interval the event index starts INSIDE the window "
        "(the 8S phantom batch — 26 pre-interval rows and one shared "
        "still 'at' t=39.0 — cannot return; an event exactly AT the "
        "interval start still rides the first frame)")
    say(lit("if (cine_grid and _grid_exp is not None", "\n") in src
        and lit("cadence frames, expected {", "_grid_exp}") in src,
        "the density law is CHECKED at session end: a grid pass whose "
        "frame count misses its own computed expectation SHOUTS (the "
        "8S pass ended green and silent — that ends here)")
    _breg41 = src[src.find(lit("def build_cine", "_bodies")):
                  src.find("\ndef _session",
                           src.find(lit("def build_cine", "_bodies")))]
    say(lit("def heading_orient", "(") in src
        and lit("bor.Set(heading_orient(", "p[3]") in src
        and lit("AddOrientOp().Set(", "\n") in _breg41
        and lit("cone_orient(0.0, Gf)") in _breg41,
        "the UPRIGHT-heading law (entry 41c's correction to 41b, "
        "found CPU-side by --gfx-check item 8 BEFORE any --cine "
        "pixel): the compound robot body spins about WORLD Z only "
        "(heading_orient); the nose child keeps a LOCAL Ry(90). The "
        "41b draft drove the body with cone_orient — correct for a "
        "marker whose apex IS +Z, a TOPPLER for a body whose +Z is "
        "up: the probe measured the rotor landing 1.6 m UNDER the "
        "body origin. The lesson keeps rhyming exactly as written "
        "since the second stream session: item 7 proved the ops "
        "HELD the quaternion; item 8 measured where the geometry "
        "LANDED — a transform is a stage fact, and stage facts are "
        "visible only by construction. (the entry-41c post-mortem "
        "EXTRACTED this block to module level; this pin now checks "
        "the two calls INSIDE build_cine_bodies instead of ONE "
        "whitespace-coupled literal — a pin that bakes in INDENTATION "
        "breaks on a pure move, which is a fact about pins, not about "
        "the law)")
    say(lit("cine_law.draw_tags(", "im") in src
        and lit("cine_law.project(", "(p[0]") in src,
        "name tags are PROJECTED from the same camera basis the USD "
        "orient quaternion was built from — a tag that disagrees with "
        "the pixels is the PRESENT-1 class, and this is where it would "
        "live")
    # ---- entry 41c --diag: the author's pre-final-video gate. the
    # brief's own shape: five named stills, programmatic verification,
    # PENDING human inspection, and NOTHING that renders a video.
    say(lit("def _diag(", ")") in src
        and lit("if args.diag:", "\n") in src
        and lit("return ", "_diag()") in src,
        "--diag is ONE path inside the ONE session: it reuses the "
        "scene/camera/law machinery and the per-frame apply() whole "
        "instead of rebuilding them — the stills verify the SAME "
        "--cine camera the final video will ride (verifying another "
        "camera would verify a camera nobody ships)")
    say(lit("import diag_", "law") in src
        and lit("diag_law.shot_plan(", "cine_plan") in src
        and lit("diag_law.camera_for_shot(", "s, mission") in src,
        "the five shots and the expected camera state come from the "
        "CPU law isaac/diag_law.py, derived from the SAME event plan "
        "— the window never hand-picks photogenic moments, and the "
        "CPU recheck rides the SAME law against the stored numbers")
    say(lit("args.cine = True") in src
        and lit("args.offscreen = True") in src
        and src.count(lit("args.record = ", "False")) == 1,
        "--diag forces --cine + --offscreen + recording OFF: five "
        "stills of the review cam, not a mission recording — and no "
        "stray EMPTY visual_recording dir for the next auditor to "
        "refuse (the entry-41 audit already had to explain two of "
        "those)")
    say(lit("UsdGeom.BBoxCache(", "Usd") in src
        and lit("frustum.ComputeView", "Matrix()") in src
        and lit("frustum.ComputeProjection", "Matrix()") in src
        and lit("px_via_matrix(", "pt") in src
        and lit("oc = diag_law.rayset_clear(", "cpos") in src
        and lit("clip_ok(", "px, near") in src
        and lit("Get", "ProjectionMatrix") not in src
        and lit("ComputeWorldTo", "LocalTransform") not in src,
        "brief items 2+3 EXECUTE in-session against the INSTALLED "
        "build: REAL BBoxCache world bounds (not sizes I remember "
        "building), the live camera prim's OWN frustum matrices "
        "cross-checked against the tag law, clip range vs every AABB "
        "corner's depth, and — MOVED WITH THE LAW, round three: the "
        "pin used to demand the round-two single-ray occlusion_test; "
        "the shipped call is now diag_law.rayset_clear (9 rays, the "
        "STAGE-scanned set, terrain sampled at 2 m between cam and "
        "subject, buried subject points counted not tested). The old "
        "pin would have PASSED a regression back to the single-ray "
        "law it was written to guard — the pins-must-follow-the-law "
        "discipline cuts both ways. The two ABSENCE pins stay "
        "earned, not stylistic: my FIRST draft called the camera's "
        "matrix getter and Xformable's world-to-local getter — both "
        "AttributeError on this build (--gfx-check item 9 caught "
        "both before any GPU minute), the frustum path is the real "
        "one, and pinning the phantoms absent stops a future edit "
        "re-introducing an API that does not exist here")
    say(lit("GetRelationship(\"material:", "\" + \"binding\")") in src
        and lit("heading_orient(", "prow[3], Gf)") in src
        and lit("pose_at(a2, state[\"t\"]", ")") in src
        and lit("def measured_world_aabb", "(") in src
        and lit("measured_world_aabb(stage, cache,", " pp") in src,
        "asset<->agent association (brief item 4) is ARITHMETIC, not "
        "vibes: the expected parts exist under /PlaybackAgents/<agent>, "
        "carry the material:binding relationship, the body's xform ops "
        "equal THAT agent's own positions.jsonl row at the shot t, and "
        "the heading equals the UPRIGHT heading law the body was "
        "actually driven by; the subject boxes are measured through "
        "measured_world_aabb — the SAME function --gfx-check item 8 "
        "EXECUTES, never a probe-only lookalike that could drift from "
        "the production path. An asset riding someone else's rows is "
        "the 3-D PRESENT-1 class: a rendered robot whose association "
        "is a claim with no row behind it")
    say(lit("event_kind", "\": e[\"kind\"]") in src
        and src.count(lit("**{k: v for k, v in e", ".items()")) >= 1,
        "the diag events.jsonl carries key-event rows with the ROW-"
        "kind and the EVENT-kind separate (\"kind\": \"key_event\" "
        "stamped over observe's own kind — first draft — would have "
        "destroyed the index these rows exist to be; the CPU recheck "
        "reconstructs observe rows from the split spelling)")
    say(lit("HUMAN VISUAL INSPECTION: ", "PENDING") in src
        and lit("\"human_visual_inspection\": \"PEN", "DING\"") in src
        and lit("min_subject_maxdim_", "frac") in src,
        "the PENDING marking rides ALL THREE layers — the session "
        "print, meta.json and report.md — and the minimum-subject law "
        "(the anti-tiny-dot gate) names its threshold in meta so the "
        "recheck re-derives the same verdict from the stored numbers")
    say(lit("final_video", "\": (\"NOT RENDERED") in src
        and src.count(lit("encode_", "video.py")) == 3,
        "brief item 8 is STRUCTURAL, not a promise: the --diag path "
        "names final_video NOT RENDERED in meta, and the module still "
        "mentions the encoder in EXACTLY its three pre-entry-41c "
        "places (module law, recording meta, end-of-session print) — "
        "--diag adds NO fourth encode site, so there is no final-"
        "video button to press until the author's inspection lands")

    # never-bound-name lint, entry 41c teeth — the law itself lives in
    # diag_law.lint_never_bound (ONE law; its own teeth pinned in
    # diag_law's self-check). --diag's event-row bookkeeping FIRST
    # DRAFT referenced len(tags) while nothing in this file ever bound
    # tags — a NameError that would have died at GPU time, AFTER
    # saving the stills, at the very line writing the evidence rows,
    # past every preflight gate (the gates run --self-check/
    # --gfx-check; _diag itself only runs inside an Isaac session the
    # author guards). A renamed _diag FAILS LOUD inside the lint ("<
    # defined 0 times"), so the gate cannot be ducked by renaming the
    # gated path. Over-approximation, stated on the law: names bound
    # in scopes _diag cannot see still pass.
    unbound = diag_law.lint_never_bound(src, ["_diag"])["_diag"]
    say(not unbound,
        f"every name --diag LOADS is bound SOMEWHERE in this file "
        f"(never-bound found: {unbound or 'none'}) — the tags NameError "
        "was caught by READING the row-writing block this session; "
        "this item is why the NEXT never-bound name dies CPU-side in "
        "the preflight instead of at GPU time mid-window")
    unbound2 = diag_law.lint_never_bound(
        src, ["build_cine_bodies", "ground_ring"])
    say(all(not v for v in unbound2.values()),
        f"the EXTRACTED production body path is never-bound clean "
        f"({{k: v for k, v in unbound2.items() if v}}) — the lint that "
        "caught len(tags) now covers the very block that CRASHED the "
        "author's window: a preflight can only gate code that RUNS in "
        "the preflight, so the in-window builder is now BOTH linted "
        "statically AND executed on the installed pxr (item below)")
    # ---- entry 41c post-mortem law. The author's 2026-12-01 --diag
    # window died at visual_playback.py:697 -> part():657 with
    # 'Path must be an absolute path: <>': a rotor prim NAME
    # interpolated floats ("rotor_-1.6_-1.6" — '.' is an SdfPath
    # separator, a segment may not start with '-'), pxr collapsed the
    # path to EMPTY, and EVERY CPU preflight had already passed. The
    # static teeth here keep the class out of the file; --gfx-check
    # item 11 is the executed half (it CALLS the production builder).
    say(lit("rotor_{", "sx}") not in src,
        "the coordinate-interpolated prim-name f-string is ABSENT "
        "from this file — the exact 41b spelling that killed the "
        "window (lit() keeps this pin from self-matching)")
    _all_part_names = (list(CINE_PARTS["uav"]) + list(CINE_PARTS["c2"])
                       + list(CINE_GROUND_BASE) + list(CINE_WHEELS)
                       + [n2 for tv in CINE_GROUND_TOOLS.values()
                          for n2 in tv]
                       + [b[0] for b in CINE_WRECKAGE_BEAMS])
    say(all(not diag_law.illegal_path_segments(nm)
            for nm in _all_part_names),
        "every part/wheel/beam name in the part-name laws "
        f"({len(_all_part_names)} names: uav {len(CINE_PARTS['uav'])}, "
        f"c2 {len(CINE_PARTS['c2'])}, ground base {len(CINE_GROUND_BASE)} "
        f"+ tools, wreckage {len(CINE_WRECKAGE_BEAMS)}) is a legal "
        "SdfPath segment — rotors AND wheels are index-named, their "
        "(x,y) layouts ride the translate ops, NEVER coordinates in "
        "a NAME (the 41b empty-path law, still holding as new parts "
        "were added)")
    say(CINE_PARTS["uav"][-4:] == CINE_ROTORS
        and CINE_PARTS["uav"][:5] == ("body", "arm_x", "arm_y",
                                      "nose", "gimbal"),
        "the uav tuple carries EXACTLY the four rotor names --diag "
        "counts by prefix + the five silhouette parts (round three "
        "added the gimbal sphere — the credited camera made visible) "
        "— builder and association check read ONE tuple, drift "
        "impossible by data")
    say(ground_parts("eye") == CINE_GROUND_BASE + ("mast", "cam_head")
        and ground_parts("push") == CINE_GROUND_BASE + ("blade",)
        and ground_parts(None) == CINE_GROUND_BASE,
        "ground_parts is ONE expected-children law over the three "
        "ledger tags (eye/push/base): base+wheels for an unflagged "
        "rover, BLADE for the work rover, MAST+HEAD for the eye "
        "rover — the builder's if-arms, _diag's equality check and "
        "--gfx-check all consume this one function (the tools split "
        "is the brief's 'wheels and a visible camera / wheels and a "
        "front blade', the split KEY is the ledger's isaac_eye/"
        "work_action flags, not a shot label)")
    _bstart = src.find(lit("def build_cine", "_bodies"))
    _bregion = src[_bstart:src.find("\ndef _session", _bstart)]
    say(_bstart > 0 and _bregion
        and lit("zip(CINE_ROTORS", ", CINE_ROTOR_XY)") in _bregion
        and lit("zip(CINE_WHEELS", ", CINE_WHEEL_XY)") in _bregion
        and lit("Define(stage, _legal(", "path))") in _bregion
        and lit("UsdGeom.Cube.Define(stage, ", "_legal(path))")
        in _bregion
        and lit("illegal_path_segments(", "path)") in _bregion,
        "the builder zips CINE_ROTORS over the rotor layout and "
        "CINE_WHEELS over the wheel layout (round three: real wheel "
        "cylinders replaced the skirt boxes), and every Define passes "
        "THROUGH the legality guard — an ill-formed name now fails "
        "with the LAW NAMED at the call site, not as an empty-path "
        "error several frames from the cause")
    say(lit("xf.AddTranslateOp().Set(Gf.Vec3f(ox, oy, oz))") in
        _bregion
        and _bregion.find(lit("AddTranslateOp().Set(Gf.Vec3f(ox, "
                              "oy, oz))"))
        < _bregion.find(lit("AddScaleOp().Set(Gf.Vec3f(sx, sy, sz))")),
        "box_part lists [translate, scale] — the landing law FIXED "
        "round three: pxr composes leftmost-OUTERMOST (the T*R*S "
        "convention --gfx-check item 8 EXECUTED in 41c), so the OLD "
        "[scale, translate] order SCALED the offset: the 41b chassis "
        "floated 0.42 m above its origin and nothing had ever "
        "measured where a part LANDED. Order pinned statically here; "
        "built world-AABB vs the nominal box pinned by EXECUTION in "
        "item 12 — comment-laws die, measured-laws don't")
    _sstart = src.find(lit("def _session(", "app"))
    _gstart = src.find(lit("def _gfx", "_check"))
    say(0 < _bstart < _sstart < _gstart
        and lit("ops, mops, marker_prims = build_",
                "cine_bodies(") in src[_sstart:_gstart],
        "_session's --cine branch CALLS the module-level builder — "
        "one production path, not a copy the window runs and the "
        "gates don't")
    say(lit("ops2, mops2, mk2 = build_",
            "cine_bodies(") in src[_gstart:],
        "--gfx-check item 11 EXECUTES that same builder on an in-"
        "memory stage with the installed pxr: production naming now "
        "runs at CPU preflight, strata up, zero GPU (the 41b fixture "
        "named a plain 'rotor' and certified a fiction the author's "
        "window paid a session for)")
    _dstart = src.find(lit("def _diag(", ")"))
    say(_dstart > 0
        and lit("need = (list(CINE_", "PARTS[kk2]) if kk2 in CINE_")
        in src[_dstart:]
        and lit("else list(ground_parts(", "tools.get")
        in src[_dstart:]
        and lit("kidnames == sorted(", "need)") in src[_dstart:],
        "--diag's association check derives expected parts from the "
        "SAME body_kind/ground_parts/CINE_PARTS chain the builder "
        "Defines from, and compares children with EXACT equality "
        "(round three: 'subset' would have let a rover ship without "
        "its blade and still certify association — the association "
        "check must expect the WHOLE law. gfx items 11/12 assert "
        "their equality EXECUTED)")
    # ---- entry 41c ROUND TWO (the author's 2026-12-01 23:17 window):
    # eight green preflights, Strata down, Isaac up, the FIRST still
    # RENDERED — then the per-shot summary died KeyError on a field
    # name the tally loop CONCATENATED at the call site; the entry
    # schema names that field association_ok and no dict in the repo
    # ever built the concatenated one. The class is the phantom-API
    # family's dict cousin (constructed, not remembered), and it
    # lived in lines that run ONLY inside the GPU window — eight
    # preflights could not gate what they never executed. Fix: names
    # as ONE diag_law constant, verdict/tally arithmetic EXECUTED
    # CPU-side (diag_law --self-check + pytest), and these static
    # teeth keep the constructed spellings out of this file. The
    # EXIT half of the same window is pinned at the close item above.
    say(lit('entry[k + "_', 'ok"]') not in src,
        'the CONCATENATED tally read that raised the KeyError inside '
        'the window mid-summary is GONE from this file — check names '
        'come from diag_law.RENDERED_CHECK_KEYS as DATA, never from '
        'string math at the call site (lit() keeps this pin from '
        'self-matching: a negative pin that spells its own forbidden '
        'word can never fail)')
    say(lit('"assoc', '_ok"') not in src and lit("'assoc", "_ok'")
        not in src,
        'the phantom KEY spelling appears NOWHERE in this file in '
        'either quoting — the crashed name cannot return; the entry '
        'field is association_ok and the tally LABEL assoc rides the '
        'law constant, never a key of its own')
    _dend = src.find(lit("\n    if args.", "diag:"), _dstart)
    _dreg = src[_dstart:_dend]
    say(_dstart > 0 and _dend > _dstart
        and lit("[name for name, _ in diag_law.", "RENDERED_CHECK_KEYS]")
        in _dreg
        and lit("missing = diag_law.", "missing_rendered_checks(")
        in _dreg
        and lit("v_ok = diag_law.", "rendered_verdict_ok(") in _dreg
        and lit("for k, inc in diag_law.", "tally_rendered_checks(")
        in _dreg
        and lit("entry.get('assoc", "iation_ok') is True") in _dreg,
        "--diag's counts-init, missing-guard, verdict chain, per-check "
        "tally and summary print ALL ride the ONE diag_law constant — "
        "no check name is spelled twice in the window file, an absent "
        "field prints FAIL instead of crashing the summary, and the "
        "auditor re-derives verdicts through the SAME function")
    say(lit("if not n_", "planned:") in src,
        "--diag refuses ZERO renderable planned shots explicitly: "
        "n_rendered == n_planned == 0 must never read as success over "
        "an empty dir (the window's artifact gates are the second net, "
        "the return 1 here is the first)")

    # ---- ENTRY 41c ROUND THREE (the author's 2026-12-02 PIXEL review
    # of the first real --diag batch: five stills, EVERY mechanical
    # check green, five bad pictures — 15% dots, branch-choked views,
    # glowing pile, a doubled 'engine: engine:' HUD row). The laws
    # moved to diag_law (placement ladder / band / stage scan /
    # terrain rayset); these pins hold the WIRING in this window and
    # keep the convicted laws dead. The executed half runs in
    # --gfx-check items 12-14 against the REAL composed USD with the
    # installed pxr, zero GPU — because "the check must run on the
    # production path" is a lesson already paid for at GPU cost once.
    _sreg = src[_sstart:_gstart]
    say(lit("ground_fn, scan_rows, wreckage = None, [], {}")
        in _sreg,
        "the two verification sets the placement law tests against "
        "are pre-initialized next to WIDE — a --cine path that "
        "forgets to fill them reads None/[] through place_closeup's "
        "HONEST skip flags (visibility_skipped/terrain_skipped), "
        "never through a crash and never as a silent pass")
    say(lit("tools = {a2: diag_law.", "ground_tag(f)") in _sreg
        and lit("Gf, tools=", "tools)") in _sreg,
        "the role tags come from ground_tag over the FLEET blocks in "
        "_session, and the SAME dict is passed to build_cine_bodies "
        "(tools=) — one source for paint, association, nominal box "
        "and tags; no shot-label guesswork anywhere in the chain")
    say(lit("_cine_wld = cine_world(", "mission.scen)") in _sreg
        and lit("ground_fn = _cine_wld.", "ground_at") in _sreg
        and lit("w, _usd = manmod.", "_world_and_stage(scen)") in src,
        "the terrain sampler is src/world.py's OWN World.ground_at, "
        "reached through the manifest's loader mirror — cine_world -> "
        "_world_and_stage, the SAME function that built the "
        "manifest's world/occluder blocks (imported, not "
        "reimplemented — a second bilinear here would be a second "
        "law to drift; the sim's LOS/pixels laws ride the same "
        "function): map scenarios keep the unchanged 41b "
        "World(terrain, geom), stage-b scenarios ground the camera on "
        "World.empty() + the scenario's planted boxes (entry 8G) — "
        "and a --cine session whose scenario declares NEITHER terrain "
        "NOR empty REFUSES to start rather than place cameras with a "
        "silently-skipped terrain check")
    say(lit("scan_rows = scan_visible_blockers(", "stage") in _sreg
        and 0 < _sreg.find(lit("wreckage = build_", "wreckage("))
        < _sreg.find(lit("scan_rows = scan_visible_", "blockers(")),
        "the stage is scanned ONCE, AFTER every window prim exists "
        "(bodies, beacons, debris paint, wreckage, law_world's "
        "hides) — a scan run earlier would certify a stage that "
        "later grew occluders, which is the fixture-not-production "
        "class wearing a stopwatch")
    say(lit("wcand = diag_law.place_wide(", "wbox") in _sreg
        and lit("cine_law.fit_", "wide(") not in src
        and lit("cine_law.wide_", "cam(") not in src
        and lit("cine_law.follow_", "cam(") not in src
        and lit("cine_law.site_", "cam(") not in src
        and lit("diag_law.cluster_", "lists(") not in src,
        "the FIXED-standoff camera laws (fit_wide/wide_cam/"
        "follow_cam/site_cam) appear NOWHERE in this file — the "
        "batch that produced 13-15% subjects at green checks is "
        "convicted and buried; the WIDE start is the bisected fit "
        "and every close-up is the verified ladder. ROUND FOUR adds "
        "cluster_lists to the dead names (author's item 2: its union "
        "over every recorded row put c2 300 m from the hands and the "
        "fit framed an EMPTY map — wide_box replaced it whole). "
        "(forbidden spellings assembled in PARTS: a negative pin "
        "holding its own dead names in one piece can never fail — "
        "this file's own lit() law, fourth time it bites, honored)")
    say(lit("for _img, _ct in ", "wreck_imgs") in src
        and lit("_ct <= t", ":") in src
        and lit("w['prim']}/{b[0]}", '"') in _sreg
        and lit("wreckage = build_", "wreckage(") in _sreg
        and lit('out[site] = {"prim": gpath, "clear_t": ', "clear_t}")
        in src,
        "the beams' clear-at-t wiring exists at BOTH ends: the "
        "builder returns {site: {prim, clear_t}} and apply() drives "
        "the beam Imageables with law_visible's OWN tie (ct <= t -> "
        "invisible) — round four, the overview rides the OUTCOME cut "
        "t=310, long after the 245 s shove, and beams of a cleared "
        "pile must not float over it; a half-wired round (paint "
        "without clear, or clear without paint) is named here")
    say(lit("sun_az_deg=diag_law.", "SUN_AZ_DEG") in _sreg
        and lit('"sun_az_deg": diag_law.', "SUN_AZ_DEG") in _sreg
        and lit("az_deg=diag_law.", "SUN_AZ_DEG") in _sreg,
        "the sun-side ordering is WIRED, not just defined: both "
        "close-up calls pass sun_az_deg, the wide calls start their "
        "bearing sun-side, and every placement records sun_az_deg in "
        "inputs so the recheck replays the same ordering — the "
        "15:51 camera_rover luma (22.4, darkest still) is why the "
        "bearing walk starts on the lit side (author's item 4)")
    say(lit("cand, opt = _cine_place(", "seg, t)") in src
        and lit("state[", '"cine_cand"] = cand') in src,
        "apply() places through ONE seam and leaves the CHOSEN "
        "candidate in state for _diag — the pixels, the report and "
        "the recheck all trace to one placement call per cut")
    say(lit("oc = diag_law.rayset_clear(", "cpos") in _dreg
        and lit("diag_law.occlusion_", "test(") not in _dreg,
        "--diag scores visibility with the 9-RAY rayset (subject "
        "center + all 8 measured corners) against the stage scan + "
        "terrain — the brief's 'not merely target-point projection' "
        "— and the old single-ray occlusion_test is GONE from the "
        "window path (a center ray that sails between two branch "
        "boxes while the corners sit behind them is exactly what "
        "printed hits: [] last round)")
    say(lit("max_dim_frac=(diag_law.", "band_for(_fscore)") in _dreg
        and lit('entry["centered_ok"] = (None if _fscore == "',
                'wide"') in _dreg
        and lit('s["mode"] == "ove', 'rview') not in _dreg,
        "framing is scored as the BAND per mode through the ONE "
        "framing_ok + the ONE band lookup (diag_law.band_for: "
        "follow [26,42]%, site [30,62]%, overview <= "
        "WIDE_FIT_FRAC), and centered stays tri-state with the "
        "EFFECTIVE scoring mode _fscore — ENTRY 8N: a "
        "wide-FALLBACK close-up scores AT THE WIDE EDGE "
        "(_fscore='wide'), because scoring the law's own correct "
        "fallback against the close-up band would convict the safe "
        "answer; the stale 'overview' literal "
        "that would have scored the wide shot against the close-up "
        "ceiling is named absent (diag_law's self-check caught that "
        "slip CPU-side before this pin had to)")
    say(lit('+ [w["prim"] for sit, w in wreckage.', "items()")
        in _dreg
        and lit("entry[", '"placement"]') in _dreg
        and lit('"visibility_scan": ', "scan_rows") in _dreg,
        "the site shot claims the WRECKAGE as subject content (the "
        "beams are crash evidence, never blockers of their own "
        "shot — round four: the group values carry {prim,clear_t} "
        "and the site's measured group IS the box site_nominal_box "
        "placed against), every shot's CHOSEN candidate + inputs "
        "ride the report, and meta commits the FULL stage-scan row "
        "list — the recheck's replay has the same inputs the window "
        "used, no stage, no GPU, no drift")
    say(lit("for a2 in diag_law.", "wide_subject_agents") in _dreg
        and lit("for a2 in mission.agents(", ")") not in src,
        "the overview's MEASURED subject set is the SAME set "
        "wide_box placed against (mobile hands + markers) — the old "
        "all-agents comprehension is pinned ABSENT by its own "
        "spelling (the c2 body 300 m off would push the measured "
        "AABB outside the nominal box the un-exempted measured-vs-"
        "nominal pin now enforces for wide too); the ASSOCIATION "
        "loop still certifies every hand incl. c2 — framing set and "
        "association set are different claims, and the exact dead "
        "shape is named, not a substring the live association "
        "shares")
    # ---- ENTRY 8N laws pinned as WRITTEN shapes, both ends:
    say(lit("fb = diag_law.wide_fallback_needed(", "cand, seg")
        in src
        and lit("wide_fallback_cand(", "t, mission") in src
        and lit('entry["wide_fallback"] = ', "list(fb)") in _dreg,
        "the WIDE FALLBACK law is WIRED, not just defined: apply() "
        "refuses to film a failed close-up candidate (a branch-"
        "blocked rover used to be shot THROUGH the branch), takes "
        "the safe wider camera the recheck can replay, and _diag "
        "RECORDS the decision (failed names + fallback_of) so an "
        "auditor sees a law's choice, never an unexplained cut")
    say(lit('"TraverseInstancePro', 'xies"') in src
        and lit("_prox = getattr(Usd,", " ") in src,
        "the visibility scan descends USD INSTANCE PROXIES (8N: "
        "the author's tree branches ride proxies a bare "
        "stage.Traverse() never enters — the rays were testing a "
        "set that could not contain them); a build without the "
        "symbol prints that warning INSTEAD of silently scanning "
        "the wrong world")
    say(lit('cine_iv = getattr(args, "cine_interval', '_pair')
        in src
        and lit("_iv = follow_iv if follow else ", "cine_iv") in src
        and lit("horizon = (min(mission.t_end,", " _iv[1])") in src
        and lit('state = {"t": play_', 'lo') in src
        and lit("parse_cine_", "interval(") in src,
        "the PLAYBACK INTERVAL law: parsed ONCE in main() (refuses "
        "loudly, refuses with --diag, refuses without --cine), ONE "
        "horizon + play_lo computed in the session, and start/"
        "advance/seek/resume/end all read them — while meta, the "
        "sidecar and the HUD denominator keep the FULL mission "
        "span. A window ON the mission, never a cut of it "
        "(requirements 7+8: nothing auto-cuts at 60 s). ASSET 8W: "
        "--follow-interval selects the SAME one horizon law (_iv) — "
        "no second interval arithmetic for the follow mode")
    say(lit("(0.30, 0.24, 0.", "20))") in src
        and lit("(0.10, 0.85, 0.30), 2.", "5") in src
        and lit("(0.95, 0.60, ", "0.10)") not in src
        and lit(", 6.0, opacity=", "0.55") not in src
        and lit("cyl.GetHeightAttr().Set(", "60.0)") in _sreg,
        "the GLOW laws: the pile is muted brown NON-emissive (the "
        "05 still's 'huge glowing yellow object' was (0.95,0.60,0.10)"
        "at emissive 2.0 — that exact spelling is named ABSENT "
        "whole-file), the beacon drops to 60 m / emissive 2.5 / "
        "opacity 0.40 (the old 6.0/0.55 pair named absent too) — "
        "locatability rides the ledger semantics + wreckage shapes + "
        "association arithmetic, not emission")
    # ---- ASSET 8W: the hover-follow mode — pinned AND executed.
    say(lit("import follow_", "law") in src
        and lit("follow_law.hover_", "track(") in src
        and lit('"--follow-a', 'gent"') in src
        and lit('"--follow-i', 'nterval"') in src
        and lit('"--follow-', 'dt"') in src
        and lit('view_key in ("cine", "follow")') in src,
        "the hover-follow mode is a named opt-in (--follow-agent/"
        "--follow-interval/--follow-dt) whose PLACEMENT law lives in "
        "isaac/follow_law.py — a pure-CPU module with its own "
        "--self-check, called by the session, never inlined where "
        "only a GPU run could read it. The follow view's render "
        "product RENDERS at the SAME cine_res the placements were "
        "checked at (the eye-rig branch would have crashed on a "
        "colon-less view name — caught CPU-side, self-caught at "
        "wiring review)")
    say(src.count(lit("FOLLOW PATH REFU", "SED")) == 2
        and lit('open(rec_dir / "follow_track.jsonl", ', '"w")') in src
        and lit("follow_by_t.get(round(t, ", "9)") in src
        and lit("grid_dt = args.follow_dt if follow else args.cine_",
                "dt") in src,
        "the NO-FALLBACK law is WIRED, not described: TWO refusal "
        "prints (empty stage scan; a grid tick with no full-pass "
        "candidate) return 1 BEFORE the loop renders anything, and "
        "there is no third branch — per-frame placement is a LOOKUP "
        "of the precomputed track (the same rows follow_track.jsonl "
        "commits and tools/e8w_certify.py re-derives), and the grid "
        "advance/cadence read follow_dt, not a cine default")
    _w_res = (1280, 720)
    _w_opt = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
              cine_law.apw_v(cine_law.FOLLOW_APW_H, _w_res))
    _w_grid = [39.3 + 0.25 * i for i in range(5)]
    _w_walk = lambda ag, tt: (0.6 * tt, 0.0, 0.0, 0.0, "drive", None)
    _w_rows, _w_fails = follow_law.hover_track(
        "rover_a", _w_walk, "ground_push", _w_grid, _w_opt, _w_res,
        ground=lambda x, y: 0.0, blockers=[])
    say(not _w_fails and len(_w_rows) == len(_w_grid)
        and all(r["failed"] == [] for r in _w_rows),
        "EXECUTED here (stdlib only, no pxr, no GPU): the EXACT call "
        "the session makes finds a full-pass hover candidate at "
        "EVERY tick on clear ground — a refusal in a real run names "
        "real evidence, not a broken law")
    _w_rows2, _w_fails2 = follow_law.hover_track(
        "rover_a", _w_walk, "ground_push", _w_grid, _w_opt, _w_res,
        ground=lambda x, y: 0.0,
        blockers=[{"path": "/Tree/enclosure", "lo": [-40.0, -40.0, 1.0],
                   "hi": [60.0, 40.0, 60.0]}])
    say(not _w_rows2 and len(_w_fails2) == len(_w_grid)
        and all(x["failed"] for x in _w_fails2),
        "the refusal branch has a live shape: SAME law under a full "
        "canopy returns ZERO rows and a NAMED failure at every tick "
        "(cam_clear/visibility) — the distant-overview the author "
        "forbids is not hiding in a code path")
    _w_hud = cine_law.hover_hud(41.0, 300.0, "rover_a",
                                "rule-based baseline (python rules)")
    say(len(_w_hud["top"]) == 3 and _w_hud["band"] == []
        and "PLAYBACK" in _w_hud["top"][0]
        and "rover_a" in _w_hud["top"][1]
        and "t = 41.0" in _w_hud["top"][2]
        and all(len(x) <= cine_law.HUD_MAX_COLS
                for x in _w_hud["top"][1:]),
        "the burned text IS the brief's minimum: honesty row (never "
        "absent) + 'HOVER-FOLLOW — rover_a' + 't = 41.0 / 300 s "
        "(sim)' — controller, robot, simulated time; an empty band, "
        "no objective/status/objective rows the --cine HUD carries")
    _here = Path(__file__).resolve().parent
    _flsrc = (_here / "follow_law.py").read_text()
    _dgsrc = (_here / "diag_law.py").read_text()
    say(callable(getattr(diag_law, "solve_d0", None))
        and lit("diag_law.solve_d0(", "center") in _flsrc
        and lit("= solve_d0(", "center, box, base_az_deg") in _dgsrc,
        "the standoff solver is ONE function (diag_law.solve_d0, "
        "factored out of place_closeup — the one-law-N-measurements "
        "law): the event-cut ladder and the hover track solve the "
        "same pinhole standoff, and follow_law calls it through "
        "diag_law, never a second copy")
    print(f"VISUAL_PLAYBACK_CHECK_OK ({len(ok)} items)")
    return 0


# ------------------------------------------------------------ --ui-check
# CPU-only probe of the INSTALLED venv's own shipped API declarations
# (python_api.md + carb.input.pyi + omni.ui _ui.pyi). The first visual
# session (2026-11-22) died on API-SHAPE drift — the model-attribute
# HUD path and the old app-window getter are GONE in Isaac Sim 6.2 —
# and every stub it needed was readable on the CPU, strata up, WITHOUT
# booting any kernel. So this probe reads them BEFORE the GPU cycle.
# PASS means the NAMES this window calls exist in the installed build's
# declarations — it does NOT promise a window will paint.

def _venv_sp(say):
    """resolve the venv's isaacsim install for the CPU probes — ONE
    source (visual.sh's VENV=), no second hardcoded path to rot."""
    sh = (ROOT / "isaac" / "visual.sh").read_text()
    venv_line = [ln for ln in sh.splitlines() if ln.startswith("VENV=")]
    say(len(venv_line) == 1,
        "visual.sh names the venv on exactly one line (one source for "
        "the probe — no second hardcoded path to rot)")
    venv = Path(venv_line[0].split("=", 1)[1].strip())
    say(venv.is_dir(), f"venv present at {venv}")
    sps = sorted(venv.glob("lib/python*/site-packages"))
    say(sps, "site-packages found under the venv")
    sp = sps[0] / "isaacsim"
    say(sp.is_dir(), "isaacsim install present")
    ver = (sp / "VERSION")
    say(ver.is_file(), "isaacsim VERSION present")
    print(f"isaacsim version under probe: {ver.read_text().splitlines()[0]}")
    return sp


def _ui_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    sp = _venv_sp(say)

    # omni.appwindow — the 6.2 keyboard law must be the shape we speak.
    apis = sorted(sp.glob("extscache/omni.appwindow-*/config/python_api.md"))
    say(apis, "omni.appwindow ships a public-API declaration")
    atxt = apis[0].read_text()
    say("get_default_app_window" in atxt and "def get_keyboard" in atxt,
        "omni.appwindow exposes get_default_app_window() and "
        "get_keyboard() — the exact chain the window binds")

    # carb.input — event kinds and EVERY key the window binds.
    ci = None
    for cand in (sp / "kit/kernel/py/carb/input.pyi",):
        if cand.is_file():
            ci = cand
    say(ci is not None, "carb.input stub present in the kit kernel")
    itxt = ci.read_text()
    say(all(k in itxt for k in ("KEY_PRESS", "KEY_REPEAT", "KEY_RELEASE")),
        "KeyboardEventType ships KEY_PRESS / KEY_REPEAT / KEY_RELEASE "
        "(KEY_REPEAT as its own kind — the window's autorepeat kill)")
    say(("KEY_PRESS" + "ED") not in itxt and ("KEY_RELEAS" + "ED") not in itxt,
        "the OLD pressed/released kind pair is really gone — if a future "
        "build brings it back, this probe says so BEFORE a GPU session "
        "(kinds spelled in PARTS here too: the static _self_check pins "
        "forbid the full spellings ANYWHERE in this file — a pin that "
        "spells its own forbidden word is no pin)")
    miss = [k for k in BOUND_KEYS
            if f"'{k}': <KeyboardInput.{k}:" not in itxt]
    say(not miss, f"every key the window binds exists in KeyboardInput "
                  f"(missing: {miss})")

    # omni.ui — Label.text is a property setter; the model path is gone.
    uis = sorted(sp.glob("extscache/omni.ui-*/omni/ui/_ui.pyi"))
    say(uis, "omni.ui ships its _ui stub")
    utxt = uis[0].read_text()
    i = utxt.find("class Label(")
    say(i >= 0, "Label is declared in the omni.ui stub")
    block = utxt[i:i + 12000]
    nxt = block.find("\nclass ", 1)
    block = block[:nxt] if nxt > 0 else block
    say("def text(self, arg1: str)" in block,
        "Label.text has a str SETTER — the law the HUD update now speaks")
    say("def model" not in block,
        "Label has NO model member in this build — the exact drift that "
        "killed the first visual run, caught here on CPU")

    # viewport utility — soft shape the cam switch needs.
    say(any(sp.glob("extscache/omni.kit.viewport.utility*/omni/kit/viewport/"
                     "utility/__init__.py")),
        "omni.kit.viewport.utility ships (the viewport cam switch's home)")

    # the SHUTDOWN law (third real session): Q hit AttributeError —
    # SimulationApp has no quit(); the supported loop-stop is the kit
    # app's post_quit(), declared in the installed stub, and close()
    # stays SimulationApp's ONLY teardown entry.
    ki = sp / "kit/kernel/py/omni/kit/app/_app.pyi"
    say(ki.is_file(), "omni.kit.app stub present in the kit kernel")
    ktxt = ki.read_text()
    say("def post_quit(self" in ktxt,
        "omni.kit.app exposes post_quit() — the loop-stop Q now calls "
        "(NVIDIA's own comment in simulation_app.py names it: post_quit "
        "stops Kit's run loop before callers reach close())")
    sai = None
    for cand in sp.glob("exts/isaacsim.simulation_app/**/"
                        "simulation_app.py"):
        sai = cand
    say(sai is not None, "the installed simulation_app source is readable")
    satxt = sai.read_text()
    say("def quit(" not in satxt and "def close(" in satxt
        and "def is_running(" in satxt,
        "SimulationApp really has NO quit() in this build (close/is_running "
        "only) — the AttributeError the author hit is the build, not a "
        "typo; a revived quit() would say so HERE, before a session burns")

    print(f"UI_COMPAT_CHECK_OK ({len(ok)} items)")
    print("NOTE (not an item, pinned 2026-11-22): omni.kit.asset_converter "
          "and omni.kit.tool.asset_importer fail at EVERY startup on this "
          "install — the wheel's bundled libassimp wants libxml2.so.2 "
          "while the wheel and system ship libxml2.so.16 (NVIDIA packaging "
          "mismatch). They are on NO playback path (we open USD maps, never "
          "import FBX) and the PINNED offline-batch logs carry the same "
          "errors WITH every gate green — harmless noise; system libraries "
          "stay untouched unless the author decides otherwise.")
    return 0


# ------------------------------------------------------------ --stream-check
# CPU-only probe of the STREAMING layer of the INSTALLED build — same idea
# as --ui-check (read what NVIDIA SHIPS, strata up, no kernel, no GPU):
# the --stream flag speaks the grammar and the events of the livestream
# 10.x family this 6.2 wheel bundles, and the SSH (no local display) case
# rests on the shipped launcher's own --no-window law. PASS = the NAMES
# and mechanisms exist in this install; it does NOT promise the wire
# itself works (firewall/NAT are the author's).

def _stream_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    sp = _venv_sp(say)                       # 5 venv items, shared law
    xc = sp / "extscache"
    apps = sorted(xc.glob("omni.kit.livestream.app-*"))
    cores = sorted(xc.glob("omni.kit.livestream.core-*"))
    webs = sorted(xc.glob("omni.kit.livestream.webrtc-*"))
    say(apps and cores and webs,
        "omni.kit.livestream .app/.core/.webrtc ALL installed — the "
        "streaming stack this 6.2 wheel ships (kit-110 livestream 10.x; "
        "the old 5.x omni.kit.streamsdk family is NOT what lives here)")
    toml = (apps[0] / "config" / "extension.toml").read_text()
    say("[settings.exts.\"omni.kit.livestream.app\".primaryStream]" in toml
        and "streamType" in toml and "signalPort" in toml
        and "streamPort" in toml,
        "the app ext DECLARES the primaryStream settings the window sets "
        "(streamType/signalPort/streamPort) — its startup builds the "
        "server from exactly those")
    ovw = (apps[0] / "docs" / "Overview.md").read_text()
    say("entire application framebuffer" in ovw and "PostPresentBuffer"
        in ovw,
        "the ext captures the PRESENTED FRAMEBUFFER (its own docs) — why "
        "the HUD overlay + every cam ride the stream for free, and why "
        "an offscreen (--no-window, SSH) present still streams")
    say(not list(xc.glob("omni.kit.streamsdk*")),
        "no 5.x-era streamsdk leftovers shadow the 10.x family — one "
        "streaming stack in this install, not two pretending to match")
    plug = sorted(webs[0].glob("bin/*.plugin.so"))
    say(plug, "the webrtc native plugin ships")
    blob = plug[0].read_bytes()
    say(b"omni.kit.livestream.client" in blob,
        "client_connected / client_disconnected carb events exist IN the "
        "shipped binary — pause-until-connect detection is REAL here, "
        "not hoped for")
    say(b"NvstKeyCode" in blob,
        "the webrtc InputHandler maps client keycodes to "
        "carb::input::KeyboardInput in THIS build — streamed keys are "
        "genuine keyboard events, so ONE keyboard law answers both sides")
    bnd = (cores[0] / "omni" / "kit" / "livestream" / "core"
           / "_bindings.py")
    say(bnd.is_file() and "ovls_isClientConnected" in bnd.read_text(),
        "NVIDIA also ships an is_client_connected query in the core "
        "bindings — a second detection path exists if the events drift")
    itxt = (sp / "kit/kernel/py/carb/input.pyi").read_text()
    say("subscribe_to_input_events" in itxt and "KEYBOARD" in itxt,
        "carb.input exposes subscribe_to_input_events + DeviceType."
        "KEYBOARD — the device-agnostic keyboard shape the window now "
        "speaks (local AND injected client keys in one subscription)")
    etxt = (sp / "kit/kernel/py/carb/events/_events.pyi").read_text()
    say("type_from_string" in etxt
        and "create_subscription_to_pop_by_type" in etxt,
        "carb.events ships type_from_string + by-type pop subscriptions "
        "— the exact call shape the connect gate uses")
    sim = (sp / "exts/isaacsim.simulation_app/isaacsim/simulation_app/"
           "simulation_app.py").read_text()
    say("--no-window" in sim and "hide_ui" in sim,
        "the SHIPPED SimulationApp adds --no-window when no DISPLAY "
        "exists and documents hide_ui for live streaming — the SSH/"
        "headless streaming shape is the launcher's own, not invented")
    print(f"STREAM_COMPAT_CHECK_OK ({len(ok)} items)")
    return 0


# ------------------------------------------------------------ --gfx-check
# the TRANSFORM class-guard, added the day the second stream session
# died on its first apply() frame (Boost.Python.ArgumentError on a
# Gf.Quatf(axis, angle) ctor this build does not have). --ui-check and
# --stream-check READ shipped text; this one CONSTRUCTS: it executes
# the installed python bindings for real on an in-memory Usd stage —
# pxr only, NO Kit kernel, NO GPU, NO Isaac launch — so it runs under
# the VENV python with strata UP, and every Gf/UsdGeom/UsdShade call
# the VIEW fixes make is proven before the author's next session:
#     VENV/bin/python isaac/visual_playback.py --gfx-check

def _gfx_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))
    try:
        from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf
    except Exception as e:
        print(f"FAIL: pxr not importable ({e}) — run this with the "
              "isaaclab VENV python (pxr only; it never launches "
              "Isaac, so strata can stay up)")
        return 1

    # 1. the ctor that KILLED the session must still be a lie here.
    #    (if a future wheel starts accepting it that is platform
    #    drift to RE-READ, not our break — cone_orient avoids it
    #    either way — so this prints a NOTE, never a FAIL.)
    note = ""
    try:
        Gf.Quatf(Gf.Vec3d(0, 0, 1), 1.0)
        note = ("  NOTE: this build ACCEPTS the axis-angle ctor — "
                "cone_orient stays right, but re-read the law")
    except TypeError:      # Boost.Python.ArgumentError IS a TypeError
        pass
    say(True, "the crash ctor re-checked against THIS build: "
              "Gf.Quatf(axis, angle) rejected exactly as the GPU "
              "session saw it" + note)

    # 2. the CONE law, numerically: degrees in, LEFT rotation first,
    #    explicit Quatf convert — four yaws against (cos, sin, 0).
    for ydeg in (0.0, 90.0, 137.5, -60.0):
        q = cone_orient(ydeg, Gf)
        v = Gf.Rotation(q).TransformDir(Gf.Vec3d(0, 0, 1))
        say(abs(v[0] - math.cos(math.radians(ydeg))) < 1e-4
            and abs(v[1] - math.sin(math.radians(ydeg))) < 1e-4
            and abs(v[2]) < 1e-4,
            f"cone_orient({ydeg} deg) points the cone apex along the "
            "derived heading (Gf.Rotation wants DEGREES — the yaw "
            "stream is degrees; and pxr's operator* applies the LEFT "
            "rotation first: VERIFIED here, not assumed)")

    # 3. every NEW prim the view fixes paint, constructed and STORED:
    stage = Usd.Stage.CreateInMemory()
    cone = UsdGeom.Cone.Define(stage, "/GfxCheck/cone")
    cone.GetRadiusAttr().Set(1.1)
    cone.GetHeightAttr().Set(5.0)
    sph = UsdGeom.Sphere.Define(stage, "/GfxCheck/body")
    sph.GetRadiusAttr().Set(2.0)
    ring = UsdGeom.Cylinder.Define(stage, "/GfxCheck/ring")
    ring.GetRadiusAttr().Set(4.5)
    ring.GetHeightAttr().Set(0.4)
    beacon = UsdGeom.Cylinder.Define(stage, "/GfxCheck/beacon")
    beacon.GetRadiusAttr().Set(1.5)            # ROUND THREE: the
    beacon.GetHeightAttr().Set(60.0)           # fixture mirrors the
                                               # muted production
                                               # beacon (1.5 m r /
                                               # 60 m h, was 3.0/90
                                               # with an emissive-
                                               # 6.0 wash); a fixture
                                               # frozen at the shape
                                               # the review convicted
                                               # is drift waiting
    UsdGeom.Xformable(cone).AddTranslateOp().Set(
        Gf.Vec3f(-25.0, 190.0, 32.0))
    UsdGeom.Xformable(ring).AddTranslateOp().Set(Gf.Vec3f(1.0, 2.0, 30.0))
    say(abs(cone.GetRadiusAttr().Get() - 1.1) < 1e-6
        and abs(ring.GetHeightAttr().Get() - 0.4) < 1e-6
        and abs(beacon.GetHeightAttr().Get() - 60.0) < 1e-3,
        "cone/sphere/cylinder Defines, radius/height attrs and Vec3f "
        "translate ops construct AND store: every marker prim the "
        "view fixes paint exists in the installed bindings")

    # 4. the orient ops — including the SECOND trap the probe found:
    #    GetQuaternion()'s DOUBLE quaternion is REJECTED by this
    #    USD ("expected 'GfQuatf'"), so cone_orient's explicit
    #    convert is load-bearing. accepted someday = drift: NOTE.
    op = UsdGeom.Xformable(cone).AddOrientOp()
    q0 = cone_orient(137.5, Gf)
    op.Set(q0)
    rt = op.Get()
    dn = ""
    try:
        if UsdGeom.Xformable(ring).AddOrientOp().Set(
                Gf.Rotation(Gf.Vec3d(0, 0, 1), 90.0).GetQuaternion()):
            dn = ("  NOTE: this build also takes the DOUBLE quat — "
                  "the Quatf convert in cone_orient stays right")
    except Exception:
        pass
    say(max([abs(rt.GetReal() - q0.GetReal())]
            + [abs(a - b) for a, b in zip(rt.GetImaginary(),
                                          q0.GetImaginary())]) < 1e-6,
        "the orient op HOLDS cone_orient's GfQuatf (round-trip), and "
        "the double quat from GetQuaternion() is rejected by this "
        "build — the convert is load-bearing" + dn)

    # 5. the camera optics: explicit overhead 24/24/24 + both clip
    #    ranges + an orient from the SHARED look_at_orient law:
    oh = UsdGeom.Camera.Define(stage, "/GfxCheck/overhead")
    oh.GetFocalLengthAttr().Set(24.0)
    oh.GetHorizontalApertureAttr().Set(24.0)
    oh.GetVerticalApertureAttr().Set(24.0)
    oh.GetClippingRangeAttr().Set(Gf.Vec2f(10.0, 1e6))
    xf = UsdGeom.Xformable(oh)
    xf.AddTranslateOp().Set(Gf.Vec3f(287.5, 275.0, 620.0))
    oset = xf.AddOrientOp().Set(rpmod.look_at_orient(0.0, 0.0, -1.0, Gf))
    eye = UsdGeom.Camera.Define(stage, "/GfxCheck/eye")
    eye.GetClippingRangeAttr().Set(Gf.Vec2f(0.5, 3000.0))
    say(oset and abs(oh.GetFocalLengthAttr().Get() - 24.0) < 1e-6
        and oh.GetClippingRangeAttr().Get()[1] > 9e5
        and abs(eye.GetClippingRangeAttr().Get()[0] - 0.5) < 1e-6,
        "camera focal/aperture attrs, the Gf.Vec2f clip shape and the "
        "shared look_at_orient quaternion pass through real ops — the "
        "overhead's explicit 24 mm optics exist, no hidden default")

    # 6. the materials + the own_vis visibility law on REAL prims.
    #    ROUND THREE: the fixtures carry the PRODUCTION hues, not the
    #    ones the author's pixel review convicted ("excessive
    #    emissive/glowing materials": the pile was amber (0.95,0.60,
    #    0.10) at emissive 2.0 and the beacon an emissive-6.0 wash).
    #    A fixture still probing the convicted values while
    #    production moved on certifies a fiction (the 41b lesson —
    #    the _self_check negative pins now FORBID the old spellings
    #    anywhere in this file, this fixture included).
    mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                 "/GfxCheck/DebrisMat",
                                 (0.30, 0.24, 0.20))
    bmat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                  "/GfxCheck/BeaconMat",
                                  (0.10, 0.85, 0.30), 2.5,
                                  opacity=0.40)
    UsdShade.MaterialBindingAPI.Apply(beacon.GetPrim()).Bind(bmat)
    own_vis({"a": [sph.GetPrim()], "b": [cone.GetPrim()]}, UsdGeom, "a")
    hidden = UsdGeom.Imageable(sph.GetPrim()).GetVisibilityAttr().Get()
    shown = UsdGeom.Imageable(cone.GetPrim()).GetVisibilityAttr().Get()
    own_vis({"a": [sph.GetPrim()]}, UsdGeom, None)
    back = UsdGeom.Imageable(sph.GetPrim()).GetVisibilityAttr().Get()
    say(hidden == UsdGeom.Tokens.invisible
        and shown == UsdGeom.Tokens.inherited
        and back == UsdGeom.Tokens.inherited,
        "preview_material's opacity knob (the translucent beacon), "
        "MaterialBindingAPI.Apply/Bind, and the own_vis round-trip on "
        "REAL prims — and the probe logged one more binding fact: "
        "MakeInvisible stores 'invisible' but MakeVisible RESETS to "
        "'inherited' (visible by default), NOT a 'visible' token")

    # 7. the --present-light call (entry 23): the WINDOW-side dome the
    #    presentation aid defines, CONSTRUCTED against the installed
    #    UsdLux before the author's session ever runs it — lesson 19
    #    (the TRANSFORM): a stage fact is visible only by construction.
    try:
        from pxr import UsdLux
        dl = UsdLux.DomeLight.Define(stage, "/GfxCheck/PresentationAmbient")
        dl.GetIntensityAttr().Set(4000.0)
        say(abs(dl.GetIntensityAttr().Get() - 4000.0) < 1e-6
            and dl.GetPrim().GetTypeName() == "DomeLight",
            "--present-light's exact calls exist in THIS build: "
            "DomeLight.Define + intensity Set round-trip (4000 lux) — "
            "the presentation aid can no longer die at first touch in "
            "the GPU session")
    except ImportError:
        say(False, "pxr UsdLux importable in this venv (the window "
                   "imports it in _session — if THIS fails the window "
                   "dies too; construct, don't trust)")

    # 7. entry 41b --cine: the COMPOUND bodies (a heading Xform whose
    #    children scale/move in the local frame), the cine camera's
    #    per-cut optics + ops, and — the load-bearing one — the MIRROR
    #    law between the USD orient quaternion (what the PIXELS obey)
    #    and cine_law.cam_basis (what the name TAGS obey). a tag placed
    #    by one math while the pixels obey the other is the PRESENT-1
    #    class ("claimed in code, absent from pixels"), so this probe
    #    EXECUTES both against the INSTALLED bindings at a real
    #    v2_cut site pose, it does not trust either from memory.
    body = UsdGeom.Xform.Define(stage, "/GfxCheck/robot")
    btr, bor = body.AddTranslateOp(), body.AddOrientOp()
    chassis = UsdGeom.Cube.Define(stage, "/GfxCheck/robot/chassis")
    chassis.GetSizeAttr().Set(1.0)                  # UNIT cube + ops —
    cxf = UsdGeom.Xformable(chassis)                # the law_world
    # ops listed [translate, scale] — the fixture MIRRORS the fixed
    # production box_part (round three): the old [scale, translate]
    # list SCALED the offset, and this fixture carried the same
    # drift an entry after production was convicted for it. Item 12
    # measures the BUILT builder's landing; the order pin in
    # _self_check guards the spelling; this fixture stays honest to
    # the law it illustrates.
    cxf.AddTranslateOp().Set(Gf.Vec3f(0, 0, 0.8))
    cxf.AddScaleOp().Set(Gf.Vec3f(3.6, 2.6, 1.4))
    rotor = UsdGeom.Cylinder.Define(stage, "/GfxCheck/robot/rotor")
    rotor.GetRadiusAttr().Set(1.05)
    rotor.GetHeightAttr().Set(0.12)
    UsdGeom.Xformable(rotor).AddTranslateOp().Set(Gf.Vec3f(1.6, 1.6, 0.45))
    btr.Set(Gf.Vec3f(75.0, 253.0, 40.0))
    bor.Set(heading_orient(116.6, Gf))              # rover_b's derived
    cops_l = UsdGeom.Xformable(chassis).GetOrderedXformOps()
    say(len(cops_l) == 2
        and abs(UsdGeom.Xformable(body).GetOrderedXformOps()[0].Get()[1]
                - 253.0) < 1e-6
        and UsdGeom.Imageable(body.GetPrim()).GetVisibilityAttr().Get()
        == "inherited",
        "compound robot bodies construct: heading Xform + child "
        "scale/translate ops hold their values, and hiding the BODY "
        "prim covers its subtree (the eye-black law survives compound "
        "shapes without naming every part)")

    import cine_law
    import diag_law
    ccam = UsdGeom.Camera.Define(stage, "/GfxCheck/cine")
    # ROUND THREE: the fixed-standoff site camera is GONE (the
    # author's pixel review convicted its close-ups as 13-15% dots).
    # The mirror law below must run on the pose the SHIPPED law
    # actually places, so this fixture CALLS the production
    # placement law on the REAL v2_cut site box — marker CUBE plus
    # the pile boxes AND their ledger beams STILL PRESENT at t=205
    # (the edit law, read through site_nominal_box, never a
    # hand-fixed marker box; round four adds the beams — item 14
    # EXECUTES the production builder and measures every built beam
    # against the law boxes, so the camera and the paint cannot
    # disagree again the way the 15:51 recheck caught them doing).
    # The sun-side walk order is passed HERE because production
    # _cine_place passes it — a probe that skips a production
    # argument certifies a pose the window never makes. NO stage
    # scan / terrain HERE: the checks those inputs cannot make are
    # reported SKIPPED in the result (never silently true) — item
    # 13 runs the same laws with the real scan set and the real
    # height field.
    _root3 = Path(__file__).resolve().parents[1]
    _mis3 = replay_law.Mission(
        _root3 / "out" / "x1_adaptive_live_v2_cut")
    _sbx3 = diag_law.site_nominal_box(_mis3, "crash_w", 205.0)
    _cen3 = tuple((_sbx3[0][k] + _sbx3[1][k]) / 2.0
                  for k in range(3))
    _sopt3 = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
              cine_law.apw_v(cine_law.SITE_APW_H, (1280, 720)))
    _scand3 = diag_law.place_closeup(
        _cen3, _sbx3, cine_law.SITE_AZ_DEG, _sopt3, (1280, 720),
        mode="site", sun_az_deg=diag_law.SUN_AZ_DEG)
    say(not _scand3["failed"] and _scand3["visibility_skipped"]
        and _scand3["terrain_skipped"]
        and _scand3["checks"]["visibility"],
        "the placement ladder EXECUTES at preflight on the real "
        f"ledger site box: winner (di,ai)={_scand3['cand']}, fill "
        f"{100 * _scand3['px']['maxdim_frac']:.1f}% inside the band, "
        "every made check passes, the two input-dependent checks "
        "say SKIPPED (never silently true) — and the mirror law "
        "below now runs on the pose the NEW law actually places")
    cpos, clock = _scand3["pos"], _scand3["look"]
    cfoc, capw = cine_law.SITE_FOCAL, cine_law.SITE_APW_H
    ccam.GetFocalLengthAttr().Set(float(cfoc))
    ccam.GetHorizontalApertureAttr().Set(float(capw))
    ccam.GetVerticalApertureAttr().Set(
        cine_law.apw_v(capw, (1280, 720)))
    ccam.GetClippingRangeAttr().Set(Gf.Vec2f(0.5, 2.0e4))
    ctxf = UsdGeom.Xformable(ccam)
    cctr, corn = ctxf.AddTranslateOp(), ctxf.AddOrientOp()
    cctr.Set(Gf.Vec3f(cpos[0], cpos[1], cpos[2]))
    cq = rpmod.look_at_orient(clock[0] - cpos[0], clock[1] - cpos[1],
                              clock[2] - cpos[2], Gf)
    corn.Set(cq)
    rotq = Gf.Rotation(cq)
    bx, by, bz = cine_law.cam_basis(cpos, clock)
    d = lambda u, v: max(abs(a - b) for a, b in zip(u, v))
    err_f = d(rotq.TransformDir(Gf.Vec3f(0, 0, -1)),
              (-bz[0], -bz[1], -bz[2]))
    err_u = d(rotq.TransformDir(Gf.Vec3f(0, 1, 0)), (by[0], by[1], by[2]))
    err_r = d(rotq.TransformDir(Gf.Vec3f(1, 0, 0)), (bx[0], bx[1], bx[2]))
    say(max(err_f, err_u, err_r) < 1e-4,
        f"THE MIRROR LAW EXECUTED on the installed build: the USD "
        f"orient quaternion's -Z/+Y/+X axes agree with "
        f"cine_law.cam_basis to {max(err_f, err_u, err_r):.1e} — the "
        "burned name tags are projected through the SAME basis the "
        "pixels render through (a convention slip would mis-attach "
        "every label: PRESENT-1 territory, caught CPU-side, strata up)")
    say(abs(corn.Get().GetReal() - cq.GetReal()) < 1e-9
        and abs(ccam.GetVerticalApertureAttr().Get()
                - capw * 720 / 1280) < 1e-6,
        "the cine camera's per-cut optics (aspect-matched apertures — "
        "NOT the square rig aperture on a 16:9 product, which would "
        "stretch the image) and ops round-trip through the build")

    # 8. entry 41c --diag probes (the pre-final-video diagnostic
    #    stills the author's 2026-12-01 brief asks for). Same law as
    #    item 7: the EXACT calls --diag makes are CONSTRUCTED/EXECUTED
    #    against the installed bindings here, strata up, no Isaac
    #    launch — an API-shape typo must never cost a GPU minute.
    bcache = UsdGeom.BBoxCache(Usd.TimeCode.Default(),
                               [UsdGeom.Tokens.default_])
    # THE trap, EXECUTED so it stays pinned: in THIS build
    # ComputeWorldBound called on a CHILD GEOMETRY prim returns its
    # LOCAL range (the prim's own ops and all ancestors' NOT
    # applied), while the same call on an Xform group composes the
    # subtree. ONE call, two behaviors. --diag therefore measures
    # through measured_world_aabb (ComputeLocalBound x
    # ComputeLocalToWorldTransform — both probed here), never
    # through the naive one-liner, and this item EXECUTES the
    # helper --diag calls rather than a probe-only lookalike (the
    # entry-41 auditor's lesson: the check must run on the
    # production path or it certifies a fiction):
    naive_rng = bcache.ComputeWorldBound(
        stage.GetPrimAtPath("/GfxCheck/robot/rotor")).GetRange()
    say(abs(naive_rng.GetMax()[0] - 1.05) < 1e-3
        and abs(naive_rng.GetMin()[2] + 0.06) < 1e-3,
        "the NAIVE ComputeWorldBound on a child geometry prim reads "
        "as LOCAL (ops unapplied) in this build — pinned so "
        "--diag can never be 'simplified' back into measuring a "
        "law cube at +-0.5 and calling it a bounding box")
    b_lo, b_hi, b_found = measured_world_aabb(
        stage, bcache, "/GfxCheck/robot", UsdGeom, Gf,
        Usd.TimeCode.Default())
    say(len(b_found) == 2 and b_lo is not None
        and abs((b_lo[0] + b_hi[0]) / 2 - 75.0) < 3.0
        and abs((b_lo[1] + b_hi[1]) / 2 - 253.0) < 3.0
        and b_lo[2] > 40.0                       # UPRIGHT law: the
        and 1.0 < b_hi[2] - 40.0 < 2.0           # whole body stands
        and (b_hi[0] - b_lo[0]) < 8.0,           # on its origin
        "measured_world_aabb composes the compound body honestly: "
        "2 leaf geoms measured, the world box brackets the Xform "
        "translate (75,253,40) and stands ENTIRELY ABOVE it — "
        "UPRIGHT is MEASURED under heading_orient. entry 41b first "
        "drove the body with cone_orient, whose +Z->heading "
        "quaternion DROPS children below the origin: a toppled "
        "robot in the final video is exactly what this item grew "
        "teeth for. item 7 had proven the ops HELD the quaternion; "
        "item 8 measures where the GEOMETRY LANDED — construct-"
        "don't-trust, one lesson, new costume")
    r_lo, r_hi, r_found = measured_world_aabb(
        stage, bcache, "/GfxCheck/robot/rotor", UsdGeom, Gf,
        Usd.TimeCode.Default())
    _cx = (r_lo[0] + r_hi[0]) / 2.0
    _cy = (r_lo[1] + r_hi[1]) / 2.0
    _cz = (r_lo[2] + r_hi[2]) / 2.0
    say(len(r_found) == 1 and abs(_cx - 72.85) < 0.3
        and abs(_cy - 253.71) < 0.3 and abs(_cz - 40.45) < 0.3,
        "the helper lands a CHILD prim at the hand-computed world "
        "spot — body (75,253,40) + Rz(116.6 deg) x rotor local "
        "(1.6,1.6,0.45) = (72.85,253.71,40.45): own-ops + ancestors "
        "composition VERIFIED by arithmetic (the same Rz the "
        "association check reads back from the ops), not trusted")

    # 9. the projection-MIRROR through the FULL matrix path: the
    #    renderer obeys the camera prim's own matrices, the name tags
    #    (and the report's px sizes) obey cine_law.project — this
    #    probe runs BOTH on the site cam above and demands agreement,
    #    because a convention slip is exactly the class where the
    #    report would claim px sizes the renderer never drew.
    #    THE EXECUTED PATH — and the first guess was NOT this: this
    #    build's GfCamera has no matrix getter and Xformable has no
    #    world->local getter (both AttributeError'd while probing,
    #    both pinned ABSENT by the static gate). GetCamera hands the
    #    camera's OWN frustum, whose view matrix already composes the
    #    prim's world->view xform; composition stays row-VECTOR
    #    (p * V * P) and clip-w = the view-space forward depth, all
    #    EXECUTED below — the same three calls _diag makes.
    gc2 = ccam.GetCamera(Usd.TimeCode.Default())
    fr2 = gc2.frustum
    V = fr2.ComputeViewMatrix()
    P = fr2.ComputeProjectionMatrix()
    # nearFar is a Gf.Range1d here, NOT a Vec2f — GetMin/GetMax are
    # the accessors this build exposes (another construct-don't-trust
    # catch: the clippingRange ATTRIBUTE is a Vec2f, the frustum's
    # copy of it is a different type; subscripting AttributeError'd
    # the first time this line ran).
    say(abs(fr2.nearFar.GetMin() - 0.5) < 1e-6
        and abs(fr2.nearFar.GetMax() - 2.0e4) < 1e-6,
        "the frustum's OWN nearFar equals the clippingRange attr — "
        "--diag's clip-vs-corner-depth check reads the range the "
        "renderer will actually apply, not a copy of my constants")

    def _px_pt(pt):
        c = Gf.Vec4d(pt[0], pt[1], pt[2], 1.0) * V * P
        if c[3] <= 1e-9:
            return None       # BEHIND the cam plane: px would lie
        return (0.5 * (c[0] / c[3] + 1.0) * 1280,
                0.5 * (1.0 - c[1] / c[3]) * 720)

    tpx = _px_pt(clock)
    say(tpx is not None and abs(tpx[0] - 640) < 2.0
        and abs(tpx[1] - 360) < 2.0,
        "the GfCamera projection maps the camera's OWN look-at "
        f"target dead-center: px=({tpx[0]:.1f},{tpx[1]:.1f}) on "
        "1280x720 — USD's row-vector composition and the clip-w "
        "sign EXECUTED, not assumed")
    err_px = 0.0
    for pt in ((78.0, 278.0, 34.0), (72.0, 271.0, 30.5),
               (75.0, 275.0, 33.86)):
        a_ = _px_pt(pt)
        b_ = cine_law.project(pt, cpos, clock,
                              (cfoc, capw,
                               ccam.GetVerticalApertureAttr().Get()),
                              (1280, 720))
        if a_ is not None and b_ is not None:
            err_px = max(err_px, abs(a_[0] - b_[0]),
                         abs(a_[1] - b_[1]))
    say(err_px < 1.0,
        f"the matrix path and cine_law.project AGREE to {err_px:.2f} "
        "px on real site geometry — --diag's projection-matrix "
        "check (< 2 px) is an EXECUTABLE law; a bigger in-session "
        "disagreement would be a MEASURED failure, the tag/pixels "
        "mirror of item 7 one level up")
    pbeh = (2 * cpos[0] - clock[0], 2 * cpos[1] - clock[1],
            2 * cpos[2] - clock[2])
    cb = (Gf.Vec4d(*pbeh, 1.0) * V) * P
    say(cine_law.project(pbeh, cpos, clock,
                         (cfoc, capw,
                          ccam.GetVerticalApertureAttr().Get()),
                         (1280, 720)) is None and cb[3] < 0.0
        and _px_pt(pbeh) is None,
        "a point BEHIND the cam reads the SAME on all three paths: "
        "the tag law returns None, the matrix's clip-w goes NEGATIVE, "
        "and _px_pt REFUSES to divide by it (signed w, not abs: a "
        "negative w reflected into NDC would print plausible-looking "
        "garbage px) — the clip/frustum checks in --diag cannot then "
        "disagree "
        "with what the renderer is capable of drawing")

    # 10. asset-ASSOCIATION probe (brief item 4): --diag reads each
    #     part's material:binding RELATIONSHIP — bind through the
    #     same MaterialBindingAPI law_world uses, READ BACK through
    #     the shape the diagnostic uses. An unbound prim is paint-
    #     less in every viewer; "the robot exists" without the
    #     material claim would be the PRESENT-1 class one more level
    #     down (claimed in code, absent from what renders).
    UsdShade.MaterialBindingAPI.Apply(chassis.GetPrim()).Bind(mat)
    rel = chassis.GetPrim().GetRelationship("material:" + "binding")
    say(rel is not None and rel.IsDefined()
        and len(rel.GetTargets()) == 1,
        "the part's material:binding relationship ROUND-TRIPS "
        "(Bind -> IsDefined -> exactly 1 target): --diag's asset-"
        "existence check measures the bound material, not just a "
        "prim name that happened to Define without error")

    # 11. THE PRODUCTION BODY PATH, EXECUTED — the entry-41c post-
    #     mortem (the author's 2026-12-01 --diag window, out/
    #     e41c_diag_window_20261201_215934/visual_diag.log): the FIRST
    #     rotor Define of the --cine body block interpolated FLOATS
    #     into the prim NAME ("rotor_-1.6_-1.6"). That is ill-formed
    #     as an SdfPath ('.' is a separator; a segment may not start
    #     with '-'), pxr SILENTLY collapsed it to the EMPTY path, and
    #     Isaac died with 'Path must be an absolute path: <>' at
    #     visual_playback.py:697 -> part():657 — after ALL EIGHT CPU
    #     preflights passed, before one diagnostic still existed.
    #     WHY nothing caught it: item 8's fixture named a plain
    #     "rotor" — production naming was NEVER executed. A check on a
    #     lookalike fixture certifies a fiction (the entry-41 auditor's
    #     lesson, re-earned — this time at GPU-session cost). THE FIX
    #     EXECUTED HERE: build_cine_bodies is a function, and this
    #     item CALLS it on an in-memory stage.
    import diag_law
    st2 = Usd.Stage.CreateInMemory()
    # ROUND THREE: TWO rovers, because the parts are a ROLE law now
    # (diag_law.ground_tag from the fleet ledger -> ground_parts):
    # the EYE rover gets mast+cam_head, the PUSH rover gets the
    # blade. One fixture rover could not test both halves of the
    # role split --diag's association check reads.
    kinds2 = {"gfx_uav": "uav", "gfx_c2": "c2"}   # rovers: NO kind
    tools2 = {"gfx_eye": "eye", "gfx_push": "push"}
    colors2 = {k2: ((0.4, 0.8, 0.9), "x") for k2 in
               ("gfx_uav", "gfx_eye", "gfx_push", "gfx_c2")}
    ops2, mops2, mk2 = build_cine_bodies(
        st2, ("gfx_uav", "gfx_eye", "gfx_push", "gfx_c2"), kinds2,
        colors2, rpmod, UsdGeom, UsdShade, Sdf, Gf, tools=tools2)

    def _kids3(p3):
        pr3 = st2.GetPrimAtPath(p3)
        return sorted(c.GetName() for c in pr3.GetChildren())

    _sets3 = {"gfx_uav": CINE_PARTS["uav"], "gfx_c2": CINE_PARTS["c2"],
              "gfx_eye": ground_parts("eye"),
              "gfx_push": ground_parts("push")}
    say(all(_kids3(f"/PlaybackAgents/{a3}") == sorted(_sets3[a3])
            for a3 in _sets3),
        "THE production builder EXECUTED on the installed pxr: every "
        "agent's children EXACTLY equal the list the SAME laws "
        "(CINE_PARTS / ground_parts(ground_tag)) hand --diag's "
        "association check — the EYE rover has mast+cam_head and NO "
        "blade, the PUSH rover the blade and no mast: the ROLE came "
        "from the tools= ledger wiring, not from a shot label. Names "
        "ride zero coordinates (index-based rotors/wheels); a "
        "rename that drifts the builder from the association law "
        "FAILS this preflight, not the author's shot")
    _bound3 = 0
    _want3 = sum(len(v) for v in _sets3.values())
    for _a3, _grp in _sets3.items():
        for _nm in _grp:
            _p3 = st2.GetPrimAtPath(f"/PlaybackAgents/{_a3}/{_nm}")
            _r3 = (_p3.GetRelationship("material:" + "binding")
                   if _p3.IsValid() else None)
            if _p3.IsValid() and _r3 is not None and _r3.IsDefined():
                _bound3 += 1
    say(_bound3 == _want3,
        f"every part the production builder Defined is material-bound "
        f"({_bound3}/{_want3}) — the "
        "--diag association law's OTHER inputs (parts EXIST + BOUND) "
        "were true of the 41b fixture and are now true of production")
    ops2["gfx_uav"][0].Set(Gf.Vec3f(300.0, 240.0, 40.0))
    ops2["gfx_uav"][1].Set(heading_orient(35.0, Gf))
    say(len(UsdGeom.Xformable(
            st2.GetPrimAtPath("/PlaybackAgents/gfx_uav")
        ).GetOrderedXformOps()) == 2
        and abs(ops2["gfx_uav"][0].Get()[0] - 300.0) < 1e-6
        and abs(ops2["gfx_uav"][1].Get().GetReal()
                - heading_orient(35.0, Gf).GetReal()) < 1e-9
        and set(ops2) == set(mops2) == set(mk2)
        == {"gfx_uav", "gfx_eye", "gfx_push", "gfx_c2"}
        and all(len(mk2[k2]) == 2 for k2 in mk2),
        "the production ops/mops/marker_prims contract survives the "
        "extraction AND the role split: 2 body ops round-trip "
        "translate+heading_orient, all four agents carry driver "
        "handles, each marker set is body+ring — _session's driver "
        "could not ride a renamed op")
    say(all(st2.GetPrimAtPath(f"/PlaybackAgents/{k2}_ring").IsValid()
            for k2 in ("gfx_uav", "gfx_eye", "gfx_push", "gfx_c2")),
        "the ring sibling exists per agent — ground_ring is now ONE "
        "module-level function both this EXECUTED path and the window "
        "call (the closure version could only be 'tested' by a "
        "fixture, which is exactly what the 41b fiction was)")
    _bad3 = [p.GetPrimPath().pathString
             for p in Usd.PrimRange(st2.GetPrimAtPath("/PlaybackAgents"))
             if p.GetName() and diag_law.illegal_path_segments(
                 p.GetPrimPath().pathString)]
    say(not _bad3,
        f"EVERY prim path the production builder created passes "
        f"diag_law.illegal_path_segments (offenders: {_bad3 or 'none'}) "
        "— including the Mat_* material prims; the name law is applied "
        "to the whole produced subtree, not just to rotor_0..3")
    badp = Sdf.Path("/PlaybackAgents/uav/rotor_-1.6_-1.6")
    # `isEmpty` is a PROPERTY here and `IsAbsolutePath()` a METHOD —
    # my first draft wrote IsEmpty() (AttributeError, caught by the
    # executed gate) then isEmpty() (TypeError: 'bool' is not
    # callable, caught by the SAME gate one run later). Two CPU runs,
    # zero GPU: the same phantom-API class as the 41c GetProjection-
    # Matrix catch, one entry later — probe the interface before the
    # expensive resource pays for the typo.
    say(badp.isEmpty and not badp.IsAbsolutePath()
        and diag_law.illegal_path_segments(
            "/PlaybackAgents/uav/rotor_-1.6_-1.6")
        == ["rotor_-1.6_-1.6"],
        "THE CRASH LAW EXECUTED: the 41b spelling collapses to the "
        "EMPTY SdfPath at PARSE time (Tf warns 'Ill-formed SdfPath' — "
        "omni.usd mutes warnings, so the window saw only the empty-"
        "path error, frames away from the cause) AND diag_law's pure-"
        "CPU law names the same string illegal, so the system pytest "
        "pins the class WITHOUT pxr")
    raised3 = None
    try:
        UsdGeom.Cylinder.Define(st2, badp)
    except Exception as e:
        raised3 = str(e)
    say(raised3 is not None and "absolute path" in raised3,
        "Define on the collapsed path RAISES 'Path must be an "
        "absolute path: <>' — the author's exact window error, "
        "REPRODUCED CPU-side on the installed pxr in this preflight, "
        "no Isaac launch and zero GPU (item 10's lesson, final form: "
        "the check must run on the production path, and the path must "
        "run at preflight)")

    # 12. THE LANDING LAW, MEASURED (round three): the camera law
    #     places from diag_law.CINE_NOMINAL_BOX; if the BUILT body
    #     disagrees with that box the still frames AIR. box_part's
    #     op-order fix is real only if a measurement says so: the
    #     41b list [scale, translate] SCALED the offset (chassis
    #     floating 0.42 m, cabin sunk, NOTHING ever measured
    #     landing — the author's "glowing box" was a rover whose
    #     parts never met). YAW 0 for THIS pass (a yaw here would
    #     measure heading math instead of the LANDING) — and round
    #     four adds a yaw-116.6 pass AFTER it: the nominal box now
    #     ROTATES with the row's yaw, and that rotation must run
    #     against the installed pxr's own composition, not only
    #     against CPU teeth. This gate ALSO corrected the
    #     hand-written nominal table on its FIRST run (uav x-hi
    #     4.25 "nose apex" — the Ry(90) apex lands at 3.0, BEHIND
    #     the 3.15 rotor-disc edge; the old +-2.75 ground box vs
    #     measured 1.95 wheel edge / 1.15 eye mast): the numbers
    #     now in diag_law are measured footprints; this pin stays
    #     armed for the NEXT edit. Executed pxr, zero GPU.
    _poses12 = {"gfx_uav": (300.0, 240.0, 40.0, 0.0),
                "gfx_eye": (100.0, 100.0, 25.0, 0.0),
                "gfx_push": (150.0, 100.0, 25.0, 0.0),
                "gfx_c2": (200.0, 200.0, 10.0, 0.0)}
    _kk12 = {"gfx_uav": "uav", "gfx_c2": "c2",
             "gfx_eye": "ground_eye", "gfx_push": "ground_push"}
    for a12, _p12 in _poses12.items():
        ops2[a12][0].Set(Gf.Vec3f(*_p12[:3]))
        ops2[a12][1].Set(heading_orient(_p12[3], Gf))
    _devs12 = {}
    for a12, kk12 in _kk12.items():
        _lo12, _hi12, _f12 = measured_world_aabb(
            st2, bcache, f"/PlaybackAgents/{a12}", UsdGeom, Gf,
            Usd.TimeCode.Default())
        _nlo, _nhi = diag_law.nominal_box(_poses12[a12], kk12)
        _devs12[kk12] = round(max(
            max(abs(_lo12[k] - _nlo[k]), abs(_hi12[k] - _nhi[k]))
            for k in range(3)), 3)
    say(max(_devs12.values()) <= diag_law.NOMINAL_MEASURE_TOL_M,
        f"THE BUILT BODIES vs THE CAMERA'S NOMINAL BOX measured "
        f"with the SAME helper --diag uses (max side-deviation per "
        f"kind {_devs12}; tol {diag_law.NOMINAL_MEASURE_TOL_M} m): "
        "the box_part landing fix EXECUTED — under the old op order "
        "the chassis floated 0.22+ m over its origin and the cabin "
        "drift past tolerance, and the first hand-written table was "
        "1.1-1.6 m of phantom air (caught HERE, first run — the "
        "camera law places FROM the nominal, so a built box that "
        "disagrees frames air and the first creature to notice is "
        "the author's eye)")
    # ROUND FOUR addendum — the YAW-rotated nominal box, EXECUTED.
    # The round-four law rotates the nominal by the row's YAW (the
    # 15:51 rovers were photographed TURNED, and an axis-aligned box
    # aimed the camera at up to ~4.8 m of swung blade — framing a
    # footprint the painted body does not have at that heading). The
    # CPU teeth in diag_law pin the arithmetic; THIS measures the
    # same pair through the installed pxr's OWN composition: the
    # body driven by heading_orient(116.6) — the real v2_cut-class
    # heading item 8's rotor arithmetic already uses — against
    # diag_law.nominal_box at that yaw. A YAW-SIGN slip swings the
    # blade half a box (~4.5 m) and moves the offset center the
    # wrong way: nowhere inside tolerance. The old axis-aligned law
    # would deviate metres HERE — which is exactly why the old law
    # was the defect and this pin now carries the new one.
    _p12y = (150.0, 100.0, 25.0, 116.6)
    ops2["gfx_push"][0].Set(Gf.Vec3f(*_p12y[:3]))
    ops2["gfx_push"][1].Set(heading_orient(_p12y[3], Gf))
    _lo12y, _hi12y, _ = measured_world_aabb(
        st2, bcache, "/PlaybackAgents/gfx_push", UsdGeom, Gf,
        Usd.TimeCode.Default())
    _nlo12y, _nhi12y = diag_law.nominal_box(_p12y, "ground_push")
    _dev12y = round(max(
        max(abs(_lo12y[k] - _nlo12y[k]), abs(_hi12y[k] - _nhi12y[k]))
        for k in range(3)), 3)
    say(_dev12y <= diag_law.NOMINAL_MEASURE_TOL_M,
        f"yaw 116.6: BUILT world AABB vs the YAW-ROTATED nominal "
        f"deviate {_dev12y} m (tol {diag_law.NOMINAL_MEASURE_TOL_M}) "
        "— the rotation AND its sign verified by the stage's own "
        "composition, not by notebook arithmetic; then yaw returns "
        "to 0 for the landing pins below")
    for a12, _p12 in _poses12.items():
        ops2[a12][0].Set(Gf.Vec3f(*_p12[:3]))
        ops2[a12][1].Set(heading_orient(_p12[3], Gf))
    _clo12, _chi12, _cf12 = measured_world_aabb(
        st2, bcache, "/PlaybackAgents/gfx_push/chassis", UsdGeom,
        Gf, Usd.TimeCode.Default())
    _wlo12, _whi12, _wf12 = measured_world_aabb(
        st2, bcache, "/PlaybackAgents/gfx_push/wheel_0", UsdGeom,
        Gf, Usd.TimeCode.Default())
    say(abs(_clo12[2] - 25.2) < 0.02                    # 0.9 - 0.7
        and abs(_wlo12[0] - 148.05) < 0.02              # 150 - 1.35
        and abs(_whi12[0] - 149.25) < 0.02              #  -/+ 0.6
        and abs((_whi12[1] - _wlo12[1]) - 0.4) < 0.02   # thin in Y
        and abs((_whi12[2] - _wlo12[2]) - 1.2) < 0.02   # round X/Z
        and abs(_wlo12[2] - 25.0) < 0.02,               # ON plane
        "chassis BOTTOM sits at body+0.2 (offset 0.9 minus half-"
        "height 0.7 — the OLD op order gave body+0.42 and nothing "
        "ever measured it), and wheel_0 lands exactly where the "
        "axle law says: Rx(+90) lays the cylinder axis onto local Y "
        "(0.4 m thin), radius 0.6 spans X and Z, bottom ON the "
        "wheel plane — wheel_orient's docstring promised THIS "
        "measurement; here it is, executed")

    # 13. THE PRODUCTION PATH ON THE REAL COMPOSED USD, EXECUTED.
    #     Item 11 built bodies on an in-memory stage; this opens
    #     the SAME USD the window opens, runs the REAL scan (the
    #     row list the rayset tests — the manifest's 778 boxes were
    #     the round-two blind spot: the rejected batch's occlusion
    #     rows printed hits: [] while the RENDER showed scenery the
    #     law-box set never measured), then runs ALL FIVE
    #     production placements with that scan and the sim's OWN
    #     height field. venv pxr, READ-only, no Isaac, no GPU.
    #     THE scan also grew teeth the executed probe found: this
    #     function started life with THREE phantom APIs (BBoxCache
    #     ctor wants Usd.TimeCode.Default() not a TfToken; no
    #     GetVisibilityInherited — ComputeEffectiveVisibility; no
    #     BBoxCache.GetLocalToWorldTransform — Xformable's own
    #     ComputeLocalToWorldTransform, the item-8 proven pair).
    #     All AttributeError'd when the function was finally RUN —
    #     before any preflight or window ever saw it, which is
    #     exactly what running-it-first is for. And the terrain
    #     MESH is now in diag_law.VIS_SKIP_PATH_PREFIXES: as a
    #     whole-map AABB it "blocked" every ray in the executed
    #     probe — winner included — while the honest terrain law is
    #     the 2 m height-field sample.
    _man13 = json.loads((_root3 / "out" / "x1_adaptive_live_v2_cut"
                         / "isaac_manifest.json").read_text())
    _st13 = Usd.Stage.Open(_man13["world"]["usd"])
    _rows13 = scan_visible_blockers(_st13, Usd, UsdGeom, Gf)
    say(len(_rows13) > 1000
        and not any(r["path"].startswith(
            diag_law.VIS_SKIP_PATH_PREFIXES) for r in _rows13),
        f"the stage scan EXECUTED on the REAL composed USD: "
        f"{len(_rows13)} visible prims composed honestly (own ops + "
        "ancestors, the item-8 path), zero skip-prefix rows — "
        "ENTRY 8N: descended THROUGH instance proxies, so the "
        "instanced TransitionTrees the old bare Traverse() could "
        "not see are NOW in the set the rays test (the author's "
        "blocked-camera defect class was invisible here, not "
        "mis-decided), and the SAME rows the window commits "
        "into report meta for the CPU recheck to replay")
    sys.path.insert(0, str(_root3))
    from src.world import World as _World13   # the sim's OWN LOS/
    _w13 = _World13(_man13["world"]["terrain_npy"],      # height law
                    _man13["world"]["geom_npz"])
    _kinds13 = {a13: _mis3.scen["fleet"][a13].get(
        "kind", "scripted") for a13 in _mis3.scen["fleet"]}
    _tools13 = {a13: diag_law.ground_tag(f13)
                for a13, f13 in _mis3.scen["fleet"].items()}
    _cp13 = cine_law.segment_plan(_mis3.key_events(),
                                  _mis3.cam_agents(), _mis3.t0,
                                  _mis3.t_end)
    _plan13 = diag_law.shot_plan(_cp13, _kinds13, _mis3.t0)
    _res13 = (1280, 720)
    _ver13 = []
    for s13 in _plan13:
        if "refused" in s13:
            _ver13.append((s13.get("shot_id"), "refused",
                           ["refused"], 0.0))
            continue
        if s13["mode"] == "follow":
            p13 = _mis3.pose_at(s13["subject"], s13["t"])
            bx13 = diag_law.nominal_box(
                p13, diag_law.body_kind(_kinds13, _tools13,
                                        s13["subject"]))
            opt13 = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                     cine_law.apw_v(cine_law.FOLLOW_APW_H, _res13))
            cd13 = diag_law.place_closeup(
                tuple((bx13[0][k] + bx13[1][k]) / 2.0
                      for k in range(3)), bx13, p13[3] + 180.0,
                opt13, _res13, mode="follow", ground=_w13.ground_at,
                blockers=_rows13, sun_az_deg=diag_law.SUN_AZ_DEG)
        elif s13["mode"] == "site":
            bx13 = diag_law.site_nominal_box(_mis3, s13["subject"],
                                             s13["t"])
            opt13 = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
                     cine_law.apw_v(cine_law.SITE_APW_H, _res13))
            cd13 = diag_law.place_closeup(
                tuple((bx13[0][k] + bx13[1][k]) / 2.0
                      for k in range(3)), bx13,
                cine_law.SITE_AZ_DEG, opt13, _res13, mode="site",
                ground=_w13.ground_at, blockers=_rows13,
                sun_az_deg=diag_law.SUN_AZ_DEG)
        else:
            # ROUND FOUR (author's item 2): the wide box is the
            # production law's — MOBILE hands + markers at the
            # shot's t (cluster_lists is dead: c2 300 m off made
            # the fit frame an empty map) — and the bearing starts
            # sun-side. A probe that skipped either argument would
            # certify a placement the window no longer makes.
            bx13 = diag_law.wide_box(_mis3, _kinds13, _tools13,
                                     s13["t"])
            opt13 = (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
                     cine_law.apw_v(cine_law.WIDE_APW_H, _res13))
            cd13 = diag_law.place_wide(bx13, opt13, _res13,
                                       az_deg=diag_law.SUN_AZ_DEG,
                                       ground=_w13.ground_at)
        _ver13.append((s13["shot_id"], s13["mode"],
                       (cd13.get("failed", [])
                        if s13["mode"] != "wide" else
                        ([] if cd13["fit_ok"] else ["fit"])),
                       round(100 * cd13["px"]["maxdim_frac"], 1)))
    _tup13 = [(v[0], v[1], v[3], v[2]) for v in _ver13]
    # ENTRY 8N: "all five fully pass" was the RIGHT law against the
    # WRONG scan set. With instance proxies scanned, the REAL
    # TransitionTrees finally enter the rayset — and the v2_cut
    # camera_rover cut is convicted by pine/fir proxies (the exact
    # author defect class: "completely blocked … cameras intersect
    # geometry" — invisible to the old bare Traverse, green only
    # because the rays could not see the branches). The production
    # answer is no longer "shot through anyway": the segment falls
    # back to the SAFE WIDER camera, so THIS gate now requires, per
    # row: fully pass, OR the failed row's wide fallback FITS
    # (place_wide at that instant) — the fallback is a law with a
    # verdict, never an escape hatch, and the convicted rows are
    # NAMED in this line.
    _bad13 = [v for v in _tup13 if v[3]]
    _fb13 = []
    for _b13 in _bad13:
        _s13 = next(x for x in _plan13 if x["shot_id"] == _b13[0])
        _wc13 = diag_law.wide_fallback_cand(_s13["t"], _mis3,
                                            _kinds13, _res13,
                                            _tools13, _w13.ground_at)
        _fb13.append((_b13[0], tuple(_b13[3]),
                      _wc13["fit_ok"],
                      round(100 * _wc13["px"]["maxdim_frac"], 1)))
    say(len(_ver13) == 5
        and all(fit for (_s, _f, fit, _p) in _fb13),
        "FIVE production placements, audited against the REAL "
        "stage scan INCLUDING instance-proxy trees + the sim's own "
        "height field: every row either fully passes or its WIDE "
        "FALLBACK fits and is NAMED (fully-pass rows: "
        f"{[v[0] for v in _tup13 if not v[3]]}; fallback rows "
        f"(shot, failed checks, fit, fit%): {_fb13}). The rejected "
        "batch was green against the WRONG input set (the 778-box "
        "manifest set AND a scan blind to instanced vegetation); "
        "this gate runs the PRODUCTION set before any GPU minute — "
        "the 41d lesson, and the author's blocked-camera defect, "
        "finally executed whole")
    if _fb13:
        print(f"NOTE: {len(_fb13)} of five v2_cut close-ups have NO "
              "clear angle once instanced trees are scanned — the "
              "window will film the SAFE WIDER camera there (the "
              "preview author sees this as the fix, not a defect)",
              flush=True)
    _again13 = diag_law.place_closeup(
        tuple((bx13[0][k] + bx13[1][k]) / 2.0 for k in range(3)),
        bx13, cine_law.SITE_AZ_DEG, opt13, _res13, mode="site",
        ground=_w13.ground_at, blockers=_rows13,
        sun_az_deg=diag_law.SUN_AZ_DEG)
    say(_again13["pos"] == cd13["pos"]
        and _again13["cand"] == cd13["cand"],
        "determinism ON the real stage: the same inputs replay the "
        "same pose and the same ladder index — window and CPU "
        "recheck will agree by construction, not by luck")
    _phant13 = ("Get" + "Projection" + "Matrix",
                "Compute" + "WorldTo" + "LocalTransform")
    _gcam13 = ccam.GetCamera(Usd.TimeCode.Default())
    _xf13 = UsdGeom.Xformable(ccam)
    say(not any(hasattr(_gcam13, nm) for nm in _phant13)
        and not any(hasattr(_xf13, nm) for nm in _phant13)
        and hasattr(_xf13, "ComputeLocalToWorldTransform")
        and hasattr(UsdGeom.Imageable(st2.GetPrimAtPath(
            "/PlaybackAgents/gfx_push/wheel_0")),
            "ComputeEffectiveVisibility"),
        "the installed build PROBED, not remembered: the two dead "
        "APIs stay ABSENT from GfCamera/Xformable (the spellings "
        "are ASSEMBLED from parts here — the static pin forbids the "
        "literals and this probe must not satisfy its own ban: the "
        "PARTS lesson applied to executable code); the two APIs "
        "the scan composes through (ComputeLocalToWorldTransform, "
        "ComputeEffectiveVisibility) are proven PRESENT and were "
        "just run ~1700 times by the real-stage scan")

    # 14. THE WRECKAGE LAW, EXECUTED AT BOTH ENDS (round four, the
    #     author's item 1 — the CONFIRMED nominal-vs-measured
    #     mismatch). Round three read the beam law at ONE end only:
    #     build_wreckage painted beams while site_nominal_box framed
    #     the pile without them, and the recheck's measured-vs-
    #     nominal pin FAILED crash_site (its numbers were right; its
    #     stage had prims the law never saw). Round four makes
    #     diag_law.wreckage_placements the single source, and THIS
    #     item proves the ends agree ON A STAGE, CPU: (a) it CALLS
    #     the production builder — not a lookalike — with the REAL
    #     manifest; (b) it measures every built beam with the SAME
    #     measured_world_aabb --diag uses against the law's rotated-
    #     box AABBs (tol NOMINAL_MEASURE_TOL_M: the ops are float32,
    #     agreement is ~1e-3, and the tolerance is the honest
    #     number, not a fudge — a Gf-vs-pure-python convention slip
    #     would show metres, the way the yaw table corrections did);
    #     (c) it pins the returned {prim, clear_t} shape and PROBEDS
    #     the Imageable tie apply() drives — yet another pair of
    #     lines that run ONLY inside the guarded window, paid for in
    #     advance (the round-two KeyError lesson: a preflight cannot
    #     gate code it never runs).
    _wrk14 = build_wreckage(st2, _man13, rpmod, UsdGeom, UsdShade,
                            Sdf, Gf)
    _ed14 = _man13["edits"][0]
    _u14 = diag_law.pile_union(_man13, _ed14)
    _wps14 = diag_law.wreckage_placements(*_u14)
    _site14 = diag_law.edit_site(_man13, _ed14)
    say(len(_wrk14) == 1 and _site14 in _wrk14
        and _wrk14[_site14]["prim"] == f"/Wreckage/{_site14}"
        and _wrk14[_site14]["clear_t"] == float(_ed14["t"]),
        f"the builder returns the round-FOUR shape: site {_site14!r} "
        "with its group prim and clear_t = the ledger's OWN clear "
        "instant (the beams clear with their pile at the SAME tie "
        "law_visible uses; an overview riding the OUTCOME cut t=310 "
        "must not film floating wreckage), and the site resolves "
        "through edit_site — the ONE resolver builder and nominal "
        "box now share")
    _kids14 = sorted(c.GetName() for c in st2.GetPrimAtPath(
        f"/Wreckage/{_site14}").GetChildren())
    say(_kids14 == sorted(b[0] for b in CINE_WRECKAGE_BEAMS),
        "the built beam NAMES on the stage are exactly the law "
        "tuple's names (the rotor-name rhyme, third telling: names "
        "come from the data; coordinates ride the ops)")
    _devs14 = {}
    for wp14 in _wps14:
        _lo14, _hi14, _f14 = measured_world_aabb(
            st2, bcache, f"/Wreckage/{_site14}/{wp14['name']}/geo",
            UsdGeom, Gf, Usd.TimeCode.Default())
        _devs14[wp14["name"]] = round(max(
            max(abs(_lo14[k] - wp14["aabb_lo"][k]),
                abs(_hi14[k] - wp14["aabb_hi"][k]))
            for k in range(3)), 4)
    say(len(_devs14) == len(_wps14)
        and max(_devs14.values()) <= diag_law.NOMINAL_MEASURE_TOL_M,
        f"BUILT beams vs THE LAW's |M|-rule AABBs, measured on a "
        f"stage with the installed build ({_devs14}; tol "
        f"{diag_law.NOMINAL_MEASURE_TOL_M}): the pure-python "
        "rotation law and the Gf quaternion pair AGREE where the "
        "camera and the recheck will look — so the 15:51 nominal-"
        "vs-measured mismatch cannot return silently; the wide "
        "measured-vs-nominal EXEMPTION in the recheck died with the "
        "excuse that made it honest (two different boxes)")
    _crown14 = max(w["aabb_hi"][2] for w in _wps14)
    _mlo14, _mhi14, _mf14 = measured_world_aabb(
        st2, bcache, f"/Wreckage/{_site14}", UsdGeom, Gf,
        Usd.TimeCode.Default())
    say(_mhi14 is not None
        and abs(_mhi14[2] - _crown14) < diag_law.NOMINAL_MEASURE_TOL_M
        and _mhi14[2] > _u14[1][2],
        "the group's measured world-box CROWN sits above the pile "
        "top within tolerance — the crown-resting law EXECUTED: "
        "round three hung the beams at 0.72 of the slab height, "
        "INSIDE a 13.7 m stack ('a large dark structure instead of "
        "recognizable wreckage' — the author's pixels describing "
        "what the old arithmetic guaranteed)")
    _beam0_14 = f"/Wreckage/{_site14}/{CINE_WRECKAGE_BEAMS[0][0]}"
    _vis14 = UsdGeom.Imageable(st2.GetPrimAtPath(_beam0_14))
    _vis14.MakeInvisible()
    _off14 = (_vis14.ComputeEffectiveVisibility()
              == UsdGeom.Tokens.invisible)
    _vis14.MakeVisible()
    _on14 = (_vis14.ComputeEffectiveVisibility()
             == UsdGeom.Tokens.visible)
    # ComputeEffectiveVisibility returns a TOKEN, never a bool — the
    # draft here wrote `not effvis`, which is False for ANY token
    # ("invisible" is a non-empty string), so the tooth FAILED and
    # said so instead of passing on the shape it never checked; the
    # production scan (:1071) already compares the token and stays
    # right. And the group's imageability: my OWN round-three prose
    # claimed "the GROUP is a Scope — NOT imageable". Probed: FALSE
    # in this build — a Scope prim IS IsA(Imageable) == True (the
    # phantom-myth family, now caught by executing the claim instead
    # of repeating it). apply() rides the CHILDREN anyway (it needs
    # one MakeVisible/MakeInvisible pair per beam regardless of
    # where the attr lands) — the wiring is fine; the EXCUSE was
    # wrong, and the gate says so. IsA is the real predicate;
    # Prim.IsImageable does not exist (probed):
    say(_off14 and _on14
        and st2.GetPrimAtPath(_beam0_14).IsA(UsdGeom.Imageable)
        and st2.GetPrimAtPath(f"/Wreckage/{_site14}").IsA(
            UsdGeom.Imageable),
        "the apply() clear-at-t loop's API shape PROBED on the "
        "installed build BOTH WAYS (MakeInvisible -> TOKEN "
        "'invisible', MakeVisible -> TOKEN 'visible' — token "
        "compare, never truthiness): the beam Xform and the group "
        "Scope are BOTH IsA(Imageable) here (executed — the old "
        "'Scope is NOT imageable' comment was a myth, corrected in "
        "place), so the child-riding wiring can never be justified "
        "by a phantom type claim again")

    # 15. THE --cine WORLD LAW ON THE EMPTY (STAGE-B) GRID, EXECUTED
    #     (entry 8G). Item 13 executes the production placements on
    #     the REAL world_v1 stage; this executes the SAME production
    #     functions on the stage-b EMPTY grid the author's spectator
    #     window opens: the SAME loader mirror the window calls
    #     (cine_world -> manifest._world_and_stage), the SAME
    #     law_world/build_wreckage/scan_visible_blockers that build
    #     the session stage, the SAME placement ladders — the ONLY
    #     difference is the world under ground_fn. The planted slab
    #     rides the loader's planting law (the scenario's obstacle),
    #     never a hand-copied box; the map path's behavior is pinned
    #     bit-exact on the same call so 41b's stage-A --cine cannot
    #     have moved. venv pxr, in-memory stage, READ-only, no GPU.
    _mis15 = replay_law.Mission(
        _root3 / "out" / "rl_experiment_20261127_ppo_eval1"
        / "runs" / "rl_coord_b" / "rule_based")
    _w15 = cine_world(_mis15.scen)
    say(len(_w15.lo) == 1
        and _w15.name[0] == "planted_0"
        and [float(v) for v in _w15.lo[0]] == [-10.0, -10.0, 0.0]
        and [float(v) for v in _w15.hi[0]] == [10.0, 10.0, 3.0]
        and _w15.ground_at(0.0, 0.0) == 0.0
        and _w15.ground_at(490.0, -490.0) == 0.0
        and _w15.ground_at(600.0, 0.0) >= 1e8
        and [o["name"] for o in _mis15.man["occluders"]
             if o.get("planted")] == list(_w15.name),
        "cine_world on the stage-b scenario mirrors the loader law "
        "exactly: flat z=0 ground over the sim grid, 1e9 OUTSIDE it "
        "(the sim's own law, the placement ladder already honors), "
        "and the scenario's ONE planted slab is the only obstacle — "
        "identical to the manifest's planted occluder the renderers "
        "build")
    _wm15 = cine_world(_mis3.scen)
    say(_wm15.ground_at(90.0, 235.0) == _w13.ground_at(90.0, 235.0),
        "the UNCHANGED map path: on the x1 scenario cine_world "
        "returns the SAME World the 41b terrain load returned "
        "(bit-exact ground_at at a recorded rover pose) — world_v1 "
        "--cine behavior did not move an atom")
    from pxr import UsdLux
    _st15 = Usd.Stage.CreateInMemory()
    rpmod.law_world(_st15, _mis15.man, UsdGeom, UsdLux, UsdShade,
                    Sdf, Gf)
    _wrk15 = build_wreckage(_st15, _mis15.man, rpmod, UsdGeom,
                            UsdShade, Sdf, Gf)
    _rows15 = scan_visible_blockers(_st15, Usd, UsdGeom, Gf)
    say(len(_wrk15) == 1
        and any(r["path"].startswith("/Occluders/") for r in _rows15)
        and not any(r["path"] == "/Ground" for r in _rows15),
        "the session stage for an EMPTY-grid run BUILDS on the "
        "production law path: the planted slab is a real blocker row "
        "the rayset tests, the z=0 ground PLANE never enters the box "
        "set (terrain stays in its own 2 m height-field arithmetic — "
        "the same skip law the map scan runs), and the wreckage "
        "beams build ON the planted pile")
    _kinds15 = {a15: _mis15.scen["fleet"][a15].get(
        "kind", "scripted") for a15 in _mis15.scen["fleet"]}
    _tools15 = {a15: diag_law.ground_tag(f15)
                for a15, f15 in _mis15.scen["fleet"].items()}
    _cp15 = cine_law.segment_plan(_mis15.key_events(),
                                  _mis15.cam_agents(), _mis15.t0,
                                  _mis15.t_end)
    _plan15 = diag_law.shot_plan(_cp15, _kinds15, _mis15.t0)
    _res15 = (1280, 720)
    _ver15, _site15 = [], None
    _sitecd15 = None
    for s15 in _plan15:
        if "refused" in s15:
            _ver15.append((s15.get("shot_id"), "refused",
                           ["refused"], 0.0))
            continue
        if s15["mode"] == "follow":
            p15 = _mis15.pose_at(s15["subject"], s15["t"])
            bx15 = diag_law.nominal_box(
                p15, diag_law.body_kind(_kinds15, _tools15,
                                        s15["subject"]))
            opt15 = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                     cine_law.apw_v(cine_law.FOLLOW_APW_H, _res15))
            cd15 = diag_law.place_closeup(
                tuple((bx15[0][k] + bx15[1][k]) / 2.0
                      for k in range(3)), bx15, p15[3] + 180.0,
                opt15, _res15, mode="follow", ground=_w15.ground_at,
                blockers=_rows15, sun_az_deg=diag_law.SUN_AZ_DEG)
        elif s15["mode"] == "site":
            bx15 = diag_law.site_nominal_box(_mis15, s15["subject"],
                                             s15["t"])
            opt15 = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
                     cine_law.apw_v(cine_law.SITE_APW_H, _res15))
            cd15 = diag_law.place_closeup(
                tuple((bx15[0][k] + bx15[1][k]) / 2.0
                      for k in range(3)), bx15,
                cine_law.SITE_AZ_DEG, opt15, _res15, mode="site",
                ground=_w15.ground_at, blockers=_rows15,
                sun_az_deg=diag_law.SUN_AZ_DEG)
            _site15 = (tuple((bx15[0][k] + bx15[1][k]) / 2.0
                             for k in range(3)), bx15, opt15)
            _sitecd15 = cd15
        else:
            bx15 = diag_law.wide_box(_mis15, _kinds15, _tools15,
                                     s15["t"])
            opt15 = (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
                     cine_law.apw_v(cine_law.WIDE_APW_H, _res15))
            cd15 = diag_law.place_wide(bx15, opt15, _res15,
                                       az_deg=diag_law.SUN_AZ_DEG,
                                       ground=_w15.ground_at)
        _ver15.append((s15["shot_id"], s15["mode"],
                       (cd15.get("failed", [])
                        if s15["mode"] != "wide" else
                        ([] if cd15["fit_ok"] else ["fit"])),
                       round(100 * cd15["px"]["maxdim_frac"], 1)))
    _tup15 = [(v[0], v[1], v[3]) for v in _ver15]
    say(len(_ver15) >= 3 and all(not v[2] for v in _ver15),
        "ALL production --cine placements fully pass on the stage-b "
        f"EMPTY grid with the stage the window will build (shot/"
        f"mode/fill%: {_tup15}): the same ladders item 13 runs on "
        "world_v1, now executed CPU-side against the flat test grid "
        "the rl_coord ledgers ran on — the GPU window is not the "
        "first place this path ever runs")
    if _site15 is None:
        say(False, "the stage-b plan produced NO site shot — the "
            "site determinism pin has nothing to replay; that is a "
            "real gap in this fixture, never a silent skip")
    else:
        _again15 = diag_law.place_closeup(
            _site15[0], _site15[1], cine_law.SITE_AZ_DEG, _site15[2],
            _res15, mode="site", ground=_w15.ground_at,
            blockers=_rows15, sun_az_deg=diag_law.SUN_AZ_DEG)
        say(_again15["pos"] == _sitecd15["pos"]
            and _again15["cand"] == _sitecd15["cand"],
            "determinism on the EMPTY stage: the same inputs replay "
            "the same pose and the same ladder index — window and "
            "CPU recheck agree by construction, not by luck")

    print(f"VIEW_GFX_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    if "--ui-check" in sys.argv:
        sys.exit(_ui_check())
    if "--stream-check" in sys.argv:
        sys.exit(_stream_check())
    if "--gfx-check" in sys.argv:
        sys.exit(_gfx_check())
    sys.exit(main())
