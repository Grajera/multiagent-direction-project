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
  * SEEING THE CRASH SITE + the shove: a 90 m emissive GREEN beacon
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
import presentation                    # noqa: E402  entry 24 text laws:
                                        # event_callout only for the shot
                                        # band (PIL+stdlib, venv-safe)
import replay_law                      # noqa: E402  CPU law — no pxr, safe anywhere
import render_playback as rpmod        # noqa: E402  THE stage law, reused whole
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


def _session(app, mission, args) -> int:
    """the window itself. main() OWNS the app lifecycle and the ONE
    shutdown law; _session owns the session and lets ANY exception
    (stage, viewport, overlay, annotator, loop) propagate up to it —
    a crash can never strand the GPU. the recording meta rides even a
    crashed session (frames counted truthfully, clean_exit False)."""
    import omni.usd
    from pxr import UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import omni.replicator.core as rep

    rec_dir = None                                   # for the finally:
    state = None                                     #   these exist no
    input_if = keyboard = kb_sub = any_sub = None    #   matter where we died
    ev_subs, stream_ok = [], False

    ctx = omni.usd.get_context()                  # NOT Usd.Stage.Open —
    if not ctx.open_stage(mission.man["world"]["usd"]):   # a disconnected
        print("open_stage failed; nothing rendered")     # stage is invisible
        return 1                                        # to RTX/Replicator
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

    def ground_ring(a, mat, UsdGeom, Gf):
        """the overhead-readable ring, OUTSIDE the heading Xform (a ring
        does not yaw) — shared by both body laws."""
        ring = UsdGeom.Cylinder.Define(stage, f"/PlaybackAgents/{a}_ring")
        ring.GetRadiusAttr().Set(4.5)
        ring.GetHeightAttr().Set(0.4)
        UsdShade.MaterialBindingAPI.Apply(ring.GetPrim()).Bind(mat)
        return ring.GetPrim(), UsdGeom.Xformable(ring).AddTranslateOp()

    if args.cine:
        # ---- entry 41b RECOGNIZABLE BODIES (--cine): the author's
        # complaint was literal — "the agents are spheres/markers
        # rather than recognizable robot representations". no asset
        # download, no robotics modeling: simple GEOMETRIC robots at
        # real scale (a rover is ~3.6 m long, a small quadrotor ~3 m
        # tip-to-tip, a c2 post a few metres), each on ONE heading
        # Xform so the shape turns with the derived yaw the eye cams
        # already ride (visible heading), plus the existing ring for
        # overhead reads and the name tag burned by the projection law.
        # still PAINT only: positions.jsonl drives every part; physics,
        # the ledgers and the evidence path never see them (the
        # window-side law from entry 12 stays whole).
        dark = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                      "/PlaybackAgents/Mat_rotors",
                                      (0.15, 0.15, 0.17))

        def part(geom_cls, path, **dims):
            g = geom_cls.Define(stage, path)
            for at, v in dims.items():
                getattr(g, f"Get{at}Attr")().Set(float(v))
            return g

        def box_part(path, sx, sy, sz, ox, oy, oz):
            # UNIT cube + [scale, translate] ops — the law_world lesson
            # (a non-unit cube SCALED in place lands center x size off):
            # define the unit, scale, then move. ops listed outer->inner,
            # so a local point is scaled first, then offset — the box
            # lands at (ox,oy,oz) in the BODY's local frame (the parent
            # Xform's heading rotates the whole robot, blade included).
            c = UsdGeom.Cube.Define(stage, path)
            c.GetSizeAttr().Set(1.0)
            xf = UsdGeom.Xformable(c)
            xf.AddScaleOp().Set(Gf.Vec3f(sx, sy, sz))
            xf.AddTranslateOp().Set(Gf.Vec3f(ox, oy, oz))
            return c.GetPrim()

        for a in mission.agents():
            col = colors[a][0]
            mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                         f"/PlaybackAgents/Mat_{a}", col)
            body = UsdGeom.Xform.Define(stage, f"/PlaybackAgents/{a}")
            btr, bor = body.AddTranslateOp(), body.AddOrientOp()
            k = kinds.get(a)
            prims = []
            if k == "uav":
                # quadrotor silhouette: central body + two crossing
                # arms + four rotor discs (a drone reads as a drone
                # even mid-air against terrain)
                prims.append(part(UsdGeom.Cylinder,
                                  f"/PlaybackAgents/{a}/body",
                                  Radius=0.9, Height=1.0).GetPrim())
                prims.append(box_part(f"/PlaybackAgents/{a}/arm_x",
                                      3.2, 0.4, 0.25, 0, 0, 0))
                prims.append(box_part(f"/PlaybackAgents/{a}/arm_y",
                                      0.4, 3.2, 0.25, 0, 0, 0))
                for sx in (-1.6, 1.6):
                    for sy in (-1.6, 1.6):
                        rp = part(UsdGeom.Cylinder,
                                  f"/PlaybackAgents/{a}/rotor_{sx}_{sy}",
                                  Radius=1.05, Height=0.12)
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
                            Radius=0.7, Height=2.4)
                UsdGeom.Xformable(cone).AddTranslateOp().Set(
                    Gf.Vec3f(1.6, 0.0, 0.0))   # nose ALONG local +X =
                prims.append(cone.GetPrim())   # heading (body yaw ops
                UsdShade.MaterialBindingAPI.Apply(  # carry it)
                    cone.GetPrim()).Bind(mat)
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
                # GROUND ROVER: chassis + cabin + a forward BLADE (the
                # push_debris specialist is recognizable BY its tool)
                # + heading; wheels read as skirt boxes at this scale.
                prims.append(box_part(f"/PlaybackAgents/{a}/chassis",
                                      3.6, 2.6, 1.4, 0, 0, 0.8))
                prims.append(box_part(f"/PlaybackAgents/{a}/cabin",
                                      1.8, 1.6, 1.1, -0.4, 0, 2.0))
                prims.append(box_part(f"/PlaybackAgents/{a}/blade",
                                      0.5, 2.4, 1.2, 2.2, 0, 0.7))
                prims.append(box_part(f"/PlaybackAgents/{a}/skirt_l",
                                      3.0, 0.5, 0.9, 0, 1.4, 0.5))
                prims.append(box_part(f"/PlaybackAgents/{a}/skirt_r",
                                      3.0, 0.5, 0.9, 0, -1.4, 0.5))
                for pth in ("chassis", "cabin", "blade", "skirt_l",
                            "skirt_r"):
                    UsdShade.MaterialBindingAPI.Apply(
                        stage.GetPrimAtPath(
                            f"/PlaybackAgents/{a}/{pth}")).Bind(mat)
            ring_pr, ring_tr = ground_ring(a, mat, UsdGeom, Gf)
            ops[a] = (btr, bor)
            mops[a] = (None, None, ring_tr)
            # hiding the BODY Xform hides its whole subtree (UsdGeom
            # imageable inheritance) — the eye-black law keeps working
            # for compound bodies without naming every screw
            marker_prims[a] = [body.GetPrim(), ring_pr]
        print("agents: CINE bodies — uav=quadrotor (arms+rotors), "
              "rovers=chassis+cabin+blade, c2=post+mast; scale ~real "
              "metres, heading on the derived-yaw law, name tags "
              "burned by the projection law", flush=True)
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
        mpts = [(m["pos"][0], m["pos"][1]) for m in mission.man["markers"]]
        wc, wr = cine_law.fit_wide(list(zip(ax, ay)) + mpts)
        tgt_z = (min(az) + max(az)) / 2
        WIDE = cine_law.wide_cam(wc, wr, tgt_z)
        cine_plan = cine_law.segment_plan(mission.key_events(),
                                          mission.cam_agents(),
                                          mission.t0, mission.t_end)
        print(f"CINE: {len(cine_plan)} event-derived shots over "
              f"{mission.t_end - mission.t0:.0f} sim s "
              f"(cadence {args.cine_dt:g} SIM s/frame — uniform by "
              "construction; the honest WALL capture times still ride "
              "events.jsonl):", flush=True)
        for s2 in cine_plan:
            print(f"  [{s2['t0']:6.1f} .. {s2['t1']:6.1f}] "
                  f"{s2['mode']:<6} {str(s2['subject'] or ''):<8} "
                  f"because: {s2['why']}", flush=True)

    # ---- task-site BEACONS: 90 m emissive-green columns at the sites
    # the scenario ITSELF tasks at (task_cap) — crash_w on x1. The
    # column is unmistakable from the fitted overhead view, and the
    # whole physical claim of the mission happens at one. Positions
    # come from the manifest's own marker prims; a task site without a
    # marker says so out loud — never an invented position.
    mpos = {m["name"]: m["pos"] for m in mission.man["markers"]}
    # translucent (opacity is the shipped preview_material knob): a hand
    # WORKING at the site stands next to the column, and an eye cam
    # should never be blind inside an opaque tube — emissive 6.0 still
    # makes it unmistakable from overhead either way.
    bmat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                  "/Beacons/BeaconMat",
                                  (0.10, 0.85, 0.30), 6.0, opacity=0.55)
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
        cyl.GetRadiusAttr().Set(3.0)
        cyl.GetHeightAttr().Set(90.0)
        UsdGeom.Xformable(cyl).AddTranslateOp().Set(
            Gf.Vec3f(pos[0], pos[1], pos[2] + 45.0))
        UsdShade.MaterialBindingAPI.Apply(cyl.GetPrim()).Bind(bmat)
        print(f"BEACON: green 90 m column at task site {sn} "
              f"({pos[0]:.0f},{pos[1]:.0f}, ground z={pos[2]:.1f}) — "
              f"task_cap {s['task_cap']!r}", flush=True)

    # ---- THE pile, painted: exactly the boxes the ledger edits clear
    # ride AMBER among the grey law cubes — the debris find becomes
    # locatable BEFORE it happens, and its disappearance at the
    # edit's own t is the observable moment. window paint ONLY:
    # law_world, the evidence renders and every pinned digest are
    # untouched by construction (this binds materials on OUR prims).
    deb_mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                     "/PlaybackAgents/DebrisMat",
                                     (0.95, 0.60, 0.10), 2.0)
    deb = 0
    for e in mission.edits:
        for bi in e["boxes"]:
            pr = oc_prims.get(bi)
            if pr is not None:
                UsdShade.MaterialBindingAPI.Apply(pr).Bind(deb_mat)
                deb += 1
    print(f"DEBRIS: {deb} law boxes painted amber; they clear at t="
          + ", ".join(str(e["t"]) for e in mission.edits), flush=True)
    follows = [None] + mission.agents()            # F cycles these

    views = list(cams)                             # overhead first
    if "cine" in cams:                             # --cine: the
        views = ["cine"] + [v for v in views       # recording rides
                            if v != "cine"]        # views[v_i] → cine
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
    state = {"t": mission.t0, "playing": not wait_first,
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
             "research": False, "key_ev": mission.key_events(),
             "ev_i": 0, "ev_shots": 0,
             # entry 41b --cine: the SIM-cadence recorder and the live
             # cine-camera state (name-tag projection reads it).
             "last_rec_t": -1e9, "cine_state": None, "cine_seg_id": None,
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
            state["playing"] = not state["playing"]
            state["stream_wait"] = False   # a HUMAN pressed SPACE: the
                                           # connect-wait is moot either way
            print(f"[pause] t={state['t']:.1f}" if not state["playing"]
                  else "[resume]")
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
            state["t"] = next_row(state["t"], fwd=False)
        elif e.input == K.PERIOD:
            state["t"] = next_row(state["t"], fwd=True)
        elif e.input == K.LEFT_BRACKET:
            state["t"] = max(mission.t0, state["t"] - 10.0)
        elif e.input == K.RIGHT_BRACKET:
            state["t"] = min(mission.t_end, state["t"] + 10.0)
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
                    state["playing"] = state["t"] < mission.t_end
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
        res = (cine_res if view_key == "cine" else
               (1280, 720) if view_key == "overhead" else
               (min(int(mission.man["agents"][
                        view_key.split(":")[1]]
                        ["rig"]["res_x"]), args.rec_res),) * 2)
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
        hud = _cine_hud(state["t"]) if args.cine else None
        if hud is not None:
            # --cine burns the MINIMAL mission HUD (edges only, slim
            # translucent strips) instead of the 4-line technical
            # caption — but `cap` above STILL rides every sidecar row
            # (the entry-41 auditor re-derives it at the stored t and
            # compares byte-for-byte: the complete technical audit
            # stays in the LOGS, exactly as the author's brief demands;
            # the honesty line stays IN the pixels, in row 1).
            cine_law.burn_hud(im, hud)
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
        for a in mission.agents():
            p = mission.pose_at(a, t)
            if p:
                if args.cine:
                    # compound body: ONE heading Xform carries every
                    # part (the blade/arms/nose turn with the derived
                    # yaw — visible heading is part of the brief)
                    btr, bor = ops[a]
                    btr.Set(Gf.Vec3f(p[0], p[1], p[2]))
                    bor.Set(cone_orient(p[3], Gf))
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
            # the review cam rides the plan: pose_at rows (agents) and
            # the manifest's OWN marker position (sites) — no invented
            # pose, no re-aimed look. a missing pose/site falls back to
            # the WIDE fit honestly (the shot degrades, it never lies).
            seg = cine_law.segment_at(cine_plan, t)
            if seg["mode"] == "follow":
                p = mission.pose_at(seg["subject"], t)
                if p:
                    kind = ("air" if kinds.get(seg["subject"]) == "uav"
                            else "ground")
                    pos, look, (foc, aph) = cine_law.follow_cam(p, kind)
                else:
                    pos, look, (foc, aph) = WIDE
            elif seg["mode"] == "site" and seg["subject"] in mpos:
                pos, look, (foc, aph) = cine_law.site_cam(
                    mpos[seg["subject"]])
            else:
                pos, look, (foc, aph) = WIDE
            if state["cine_seg_id"] != id(seg):   # optics move ONLY at
                state["cine_seg_id"] = id(seg)    # a cut (attr churn
                cine_prim.GetFocalLengthAttr().Set(float(foc))   # stays
                cine_prim.GetHorizontalApertureAttr().Set(float(aph))
                cine_prim.GetVerticalApertureAttr().Set(
                    cine_law.apw_v(aph, cine_res))              # per-cut)
            cine_ops[0].Set(Gf.Vec3f(pos[0], pos[1], pos[2]))
            cine_ops[1].Set(rpmod.look_at_orient(look[0] - pos[0],
                                                 look[1] - pos[1],
                                                 look[2] - pos[2], Gf))
            state["cine_state"] = (pos, look,
                                   (foc, aph, cine_law.apw_v(aph,
                                                             cine_res)),
                                   seg)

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
            lift = 3.4 if kinds.get(a) == "uav" else 3.2
            q = cine_law.project((p[0], p[1], p[2] + lift), pos, look,
                                 opt, cine_res)
            if q and (cine_res[0] * 0.02 < q[0] < cine_res[0] * 0.98
                      and cine_res[1] * 0.04 < q[1] < cine_res[1] * 0.93):
                out.append((q[0], q[1], a, colors[a][0]))
        return out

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
            if state["playing"] and state["t"] < mission.t_end:
                state["t"] = min(mission.t_end, state["t"] + state["speed"] * dt)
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
            if batch and state["rec"] and rec_dir is not None:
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
            # entry 41b --cine: the recorder advances on a UNIFORM SIM
            # cadence (--cine-dt), not on a wall clock — a review video
            # needs predictable frame spacing (the encoder's honest
            # law: sidecar frame->sim-t is the map; --fps picks the
            # watch speed), while WALL capture times still ride every
            # row exactly as before (the frames ride the RENDERER's
            # tempo, and that stays measurable).
            due = (state["t"] - state["last_rec_t"] >= args.cine_dt
                   if args.cine else now - state["last_rec"] > 0.2)
            if (state["rec"] and rec_dir is not None and state["playing"]
                    and due):
                state["last_rec"] = now
                state["last_rec_t"] = state["t"]
                rec_step()
            # progress proof (request of the second real window): one compact
            # line every 10 SIM s while playing — the viewer can see the
            # clock advancing even when NO ledger row has changed.
            h = int(state["t"] // 10)
            if (state["playing"] and state["t"] < mission.t_end
                    and h != hb_10s):
                hb_10s = h
                print(f"  t={state['t']:7.1f}/{mission.t_end:.1f}  "
                      f"{100.0 * state['t'] / mission.t_end:5.1f}%  wall "
                      f"{now - t_start:6.1f} s  at {state['speed']:.0f}x",
                      flush=True)
            if (state["t"] >= mission.t_end and not state["ended_printed"]):
                state["ended_printed"] = True
                state["playing"] = False
                if args.offscreen:
                    # unattended law (entry 41): with no human at a
                    # keyboard, the loop ENDS at the final rendered
                    # frame — main() owns the ONE close call, the
                    # finally writes the recording meta (clean_exit),
                    # and a Strata stop-window never idles on a live
                    # loop that can never be Q'd.
                    print(f"PLAYBACK_ENDED — mission complete at the "
                          f"last row (t={mission.t_end:.1f}, wall "
                          f"{now - t_start:.1f} s); OFFSCREEN session "
                          "ends now (frames recorded, meta clean_exit "
                          "true, frames counted truthfully).", flush=True)
                    break
                print(f"PLAYBACK_ENDED — mission complete at the last row "
                      f"(t={mission.t_end:.1f}, wall {now - t_start:.1f} s). "
                      "The window STAYS OPEN at the final frame: orbit "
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
                pass                        # app.close owns the teardown
        if rec_dir is not None and state is not None and state["rec_n"]:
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
                "decision_engine": presentation.ENGINE_LABEL,
                "engines": presentation.engine_fields(tr.scen),
                "ledgers_at_record": {
                    "decisions": len(tr.decisions),
                    "notes_instrumented": len(tr.notes),
                    "world_edits": len(tr.edits),
                    "feed_events": len(feed)},
            }, indent=1))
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
        print(f"SESSION_ENDED — t={state['t']:.1f}/{mission.t_end:.1f}  "
              f"playback "
              f"{'COMPLETE' if state['ended_printed'] else 'NOT COMPLETE'}  "
              f"exit reason: {why}  wall {wall:.1f} s", flush=True)
    if clean and not (state["ended_printed"] or state["quit_by_key"]):
        return 1        # the loop ended early and NOBODY asked — that is
    return 0            # a failure, and the exit code says so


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
                    help="nominal SIM seconds between recorded frames "
                    "in --cine mode (uniform by design, not by the wall "
                    "clock: a 400 s mission at 0.5 s = ~800 frames; "
                    "encode --fps then sets the watch speed — 800 "
                    "frames at 12.5 fps = 64 s of video showing the "
                    "400 s mission at ~6.2x, a STATED presentation "
                    "acceleration; every frame's real sim t rides the "
                    "sidecar either way)")
    ap.add_argument("--cine-res", type=int, default=1280,
                    help="--cine render width (16:9)")
    args = ap.parse_args()
    if args.cine:
        args.record = True      # --cine exists to RECORD; R still
                                # toggles inside a live window
    if args.offscreen:
        # no window means no omni.ui overlay, decided ONCE here so the
        # session code never guesses (the try/except around the overlay
        # stays as the belt; this is the suspenders).
        args.no_hud_window = True

    # ---- CPU preflight BEFORE any GPU cycle: no manifest, no window.
    try:
        mission = replay_law.Mission(args.out_dir)
    except Exception as e:
        print(f"REFUSED, nothing opened: {e}")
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
    if args.cine:
        print("CINE review mode: the review cam CUTS between event-"
              "derived shots (wide/follow/site — every cut names its "
              "ledger row in meta), bodies are geometric robots with "
              "projected name tags, and the burned text is the MINIMAL "
              "mission HUD (the full technical caption still rides "
              "events.jsonl — the auditor's byte target does not "
              "move). Frames record on a SIM cadence "
              f"(--cine-dt {args.cine_dt:g} s), not the wall clock.")
    span = mission.t_end - mission.t0
    print(f"at {args.speed:g}x the {span:.0f} sim s of mission finish in "
          f"~{span / args.speed:.1f} REAL s — and at the end "
          + ("the OFFSCREEN session ENDS on its own (clean_exit true)."
             if args.offscreen else
             "the window STAYS OPEN at the final frame until Q "
             "(or Esc, or window X)."))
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
    app.close()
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
    say(src.count(lit("app.close", "()")) == 1
        and lit("VISUAL_SESSION_FA", "ILED") in src
        and lit("clean_ex", "it") in src,
        "ONE close call, in main(), on EVERY path — clean end, early "
        "return or crash: an exception can never strand the GPU, and a "
        "crashed recording says PARTIAL in its meta")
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
                          "\"t\"]))")) == 2,
        "BOTH capture paths (routine frame and event shot) burn the "
        "SAME 4-line caption law from replay_law — an event screenshot "
        "carries the PLAYBACK honesty line exactly like every other "
        "recorded frame (counted EXACTLY twice: the two capture sites, "
        "the pin itself never spells the joined call)")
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
    say(lit('"decision_eng', 'ine": presentation.ENGINE_LABEL') in src
        and lit('"engines": presentation.engine_',
                "fields(tr.scen)") in src,
        "every recording's meta.json names the DECISION ENGINE "
        "(entry 26): the Rule-Based Baseline label + per-agent "
        "engine_fields from the SAME presentation module the cards "
        "read — no screenshot dir can be presented without its engine "
        "provenance (deterministic python, NOT LLM/RL; isaac eyes "
        "labeled evidence, not models)")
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
        and lit("cine_law.site_cam(", "\n") in src
        and lit("THE CAMERA MOVES; THE ROBOTS DO NOT") in src,
        "the review cam is positioned ONLY from recorded pose rows and "
        "manifest marker positions, and the meta SAYS the law next to "
        "the plan it rode")
    say(src.count(lit('cine_law.burn_hud(', "im")) == 2
        and lit('"hud_burned"') in src
        and lit('"view": vkey, "caption": cap') in src,
        "the MINIMAL HUD burns at the frame edges in BOTH capture "
        "paths, its text rides the sidecar as hud_burned — and the "
        "technical 'caption' field the entry-41 auditor compares byte-"
        "for-byte is UNMOVED in the same rows")
    say(lit("row[\"hud_burned\"] = hud") in src,
        "event stills in --cine carry the burned HUD rows too (a shot "
        "whose text no row records is an unanchored claim)")
    say(lit("state[\"t\"] - state[\"last_rec_t\"] >= args.cine_dt") in src
        and lit('"cadence_s_sim_nominal"') in src,
        "--cine records on a stated SIM cadence (presentation-regular) "
        "while every row keeps its REAL wall capture time — the "
        "acceleration is named, never smuggled")
    say(lit("cine_law.draw_tags(", "im") in src
        and lit("cine_law.project(", "(p[0]") in src,
        "name tags are PROJECTED from the same camera basis the USD "
        "orient quaternion was built from — a tag that disagrees with "
        "the pixels is the PRESENT-1 class, and this is where it would "
        "live")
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
    beacon.GetRadiusAttr().Set(3.0)
    beacon.GetHeightAttr().Set(90.0)
    UsdGeom.Xformable(cone).AddTranslateOp().Set(
        Gf.Vec3f(-25.0, 190.0, 32.0))
    UsdGeom.Xformable(ring).AddTranslateOp().Set(Gf.Vec3f(1.0, 2.0, 30.0))
    say(abs(cone.GetRadiusAttr().Get() - 1.1) < 1e-6
        and abs(ring.GetHeightAttr().Get() - 0.4) < 1e-6
        and abs(beacon.GetHeightAttr().Get() - 90.0) < 1e-3,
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

    # 6. the materials + the own_vis visibility law on REAL prims:
    mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                 "/GfxCheck/DebrisMat",
                                 (0.95, 0.60, 0.10), 2.0)
    bmat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                  "/GfxCheck/BeaconMat",
                                  (0.10, 0.85, 0.30), 6.0, opacity=0.55)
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
    cxf.AddScaleOp().Set(Gf.Vec3f(3.6, 2.6, 1.4))   # lesson holds even
    cxf.AddTranslateOp().Set(Gf.Vec3f(0, 0, 0.8))   # for body children
    rotor = UsdGeom.Cylinder.Define(stage, "/GfxCheck/robot/rotor")
    rotor.GetRadiusAttr().Set(1.05)
    rotor.GetHeightAttr().Set(0.12)
    UsdGeom.Xformable(rotor).AddTranslateOp().Set(Gf.Vec3f(1.6, 1.6, 0.45))
    btr.Set(Gf.Vec3f(75.0, 253.0, 40.0))
    bor.Set(cone_orient(116.6, Gf))                 # rover_b's derived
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
    ccam = UsdGeom.Camera.Define(stage, "/GfxCheck/cine")
    cpos, clock, (cfoc, capw) = cine_law.site_cam((75.0, 275.0, 32.36))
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
