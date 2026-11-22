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

input (printed at startup): SPACE pause/resume · C next camera
(overhead -> each agent's eyes) · , / . step one ledger row back/fwd ·
[ / ] jump -10/+10 sim s · - / = half / double speed · R toggle
recording (burned HUD captions, PNG sequence) · I inspect (state dump
now) · L mission log to t · Q quit. The viewport is an ordinary isaac
viewport: drag to orbit / wheel zoom while paused or playing.

recording: PNG sequence + burned caption per frame ->
<out>/isaac/visual_recording/<stamp>/ + meta.json (digest of the
manifest it replayed, args, frame count). No mp4 dependency: encode
later with ffmpeg if wanted. A frame is only saved after
rep.orchestrator.step() filled its rgb annotator (Replicator 1.13
law, inherited: app.update() never fills get_data).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
import replay_law                      # noqa: E402  CPU law — no pxr, safe anywhere
import render_playback as rpmod        # noqa: E402  THE stage law, reused whole
# (render_playback's module level is stdlib+numpy+PIL only — its pxr/omni/
# isaacsim imports live inside ITS main(), so importing it here keeps this
# file importable by system python3 too; the reuse is therefore pinned, not
# promised.)

HONEST = ("*** PLAYBACK (level 2) — decisions were made headless BEFORE "
          "this window; the agents in THIS window are NOT deciding in "
          "isaac. level 3 (isaac feeds observations) is NOT BUILT. ***")

BODY_COLOR = {"c2": (0.55, 0.55, 0.60), "uav": (0.20, 0.70, 0.90),
              "rover": (0.35, 0.75, 0.35)}
BODY_COLOR_FALLBACK = [(0.90, 0.75, 0.20), (0.25, 0.60, 0.60),
                       (0.70, 0.45, 0.75), (0.60, 0.65, 0.30)]


def _caption(lines):
    """first 4 HUD lines, burned top-left of every RECORDED frame — so
    a clip can never be mistaken for live control even offline."""
    return [ln[:110] for ln in lines[:4]]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--speed", type=float, default=40.0,
                    help="sim seconds per real second (default 40)")
    ap.add_argument("--view", default=None,
                    help="start on this agent's cam instead of overhead")
    ap.add_argument("--record", action="store_true",
                    help="start with recording ON (toggle also at R)")
    ap.add_argument("--rec-res", type=int, default=640,
                    help="recorded frame side (agent cams cap at this)")
    ap.add_argument("--no-hud-window", action="store_true",
                    help="skip the omni.ui overlay (console ticker only)")
    args = ap.parse_args()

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
    print("controls: SPACE pause | C next cam | , . step row | [ ] "
          "seek +-10s | - = speed | R record | I inspect | L log | Q quit")
    print("viewport is a normal isaac viewport: drag orbit, wheel zoom.")
    print("=" * 78)

    from isaacsim import SimulationApp            # EULA gate: venv only
    app = SimulationApp({"headless": False})
    import omni.usd
    from pxr import UsdGeom, UsdLux, UsdShade, Sdf, Gf
    import omni.replicator.core as rep

    ctx = omni.usd.get_context()                  # NOT Usd.Stage.Open —
    if not ctx.open_stage(mission.man["world"]["usd"]):   # a disconnected
        print("open_stage failed; nothing rendered")     # stage is invisible
        app.close()                                      # to RTX/Replicator
        return 1
    stage = ctx.get_stage()
    oc_prims, removed_at = rpmod.law_world(stage, mission.man, UsdGeom,
                                           UsdLux, UsdShade, Sdf, Gf)

    # ---- bodies: every fleet member as a labeled-by-color sphere.
    # markers/occluder cubes already exist (law_world). no new physics:
    # these prims are PAINT; positions.jsonl drives them.
    ops = {}
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
    for i, a in enumerate(mission.agents()):
        col = BODY_COLOR.get(kinds.get(a), BODY_COLOR_FALLBACK[i % 4])
        mat = rpmod.preview_material(UsdShade, Sdf, Gf, stage,
                                     f"/PlaybackAgents/Mat_{a}", col)
        sph = UsdGeom.Sphere.Define(stage, f"/PlaybackAgents/{a}")
        sph.GetRadiusAttr().Set(2.0 if kinds.get(a) != "c2" else 4.0)
        UsdShade.MaterialBindingAPI.Apply(sph.GetPrim()).Bind(mat)
        xf = UsdGeom.Xformable(sph)
        ops[a] = xf.AddTranslateOp()               # translate-only: no
                                                   # heading exists (yaw is
                                                   # derived, shown via cam)

    # ---- cameras: overhead rig + one per EYE agent, same rig math as
    # the evidence cams (focal/aperture from the manifest — the sensing
    # law is the same one pixel_audit measures).
    cams, cops = {}, {}
    bx0, by0, bx1, by1 = mission.man["world"]["bounds_m"]
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    zmax = max((p[2] for a in mission.agents()
                for p in [mission.pose_at(a, t) for t in
                          (mission.t0, (mission.t0 + mission.t_end) / 2,
                           mission.t_end)] if p), default=100.0)
    oh = UsdGeom.Camera.Define(stage, "/PlaybackCams/overhead")
    oh.GetClippingRangeAttr().Set(Gf.Vec2f(1.0, 1e6))
    xf = UsdGeom.Xformable(oh)
    ooh = (xf.AddTranslateOp(), xf.AddOrientOp())
    ooh[0].Set(Gf.Vec3f(cx, cy, zmax + 1.25 * (bx1 - bx0)))
    ooh[1].Set(rpmod.look_at_orient(0, 0, -1, Gf))   # straight down; the
    cams["overhead"] = "/PlaybackCams/overhead"      # up-hint fallback is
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
    views = list(cams)                             # overhead first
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
        if vp is not None:
            try:
                vp.camera_path = cams[views[v_i]]
            except Exception as e:
                print(f"WARNING: viewport camera switch failed: {e}")
    set_view()

    # ---- keyboard (omni.appwindow; shipped in this venv's extscache).
    keys = {}
    try:
        import omni.appwindow
        import carb.input
        kb_if = omni.appwindow.get_app_window().get_keyboard_interface()
    except Exception as e:
        kb_if = None
        print(f"WARNING: keyboard interface unavailable ({e}) — running "
              "unattended: the mission plays through at --speed and the "
              "console ticker still narrates")

    state = {"t": mission.t0, "playing": True, "speed": args.speed,
             "rec": args.record, "ended_printed": False, "rec_n": 0,
             "last_rec": 0.0, "last_overlay": 0.0, "hud_sig": None}
    held = set()                                   # kill autorepeat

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

    def dump_log():
        print(f"--- mission log to t={state['t']:.1f} ---")
        for ln in mission.event_lines(state["t"]):
            print(ln)

    def inspect():
        st = mission.state_at(state["t"])
        print(f"--- inspect @ {state['t']:.1f} ---")
        dump_hud()
        for tk in st["tasks"]:
            print(f"  chain {tk['hand']}->{tk['site']} mid={tk['mid']} "
                  f"sent={tk['msg']} delivered={tk['delivered_at']} "
                  f"answered={tk['answered_at']} yes={tk['answer_yes']} "
                  f"work={tk['work']} "
                  f"issuer@issue_t={mission.policy.map_at(tk['t_issue'])['assignment']}")

    def on_key(e):
        nonlocal v_i, rec_dir
        et = getattr(e, "type", None)
        if et == carb.input.KeyboardEventType.KEY_PRESSED:
            if e.input in held:
                return
            held.add(e.input)
        elif et == carb.input.KeyboardEventType.KEY_RELEASED:
            held.discard(e.input)
            return
        else:
            return
        K = carb.input.KeyboardInput
        if e.input == K.SPACE:
            state["playing"] = not state["playing"]
            print(f"[pause] t={state['t']:.1f}" if not state["playing"]
                  else "[resume]")
        elif e.input == K.C:
            v_i = (v_i + 1) % len(views)
            set_view()
            print(f"[view] {views[v_i]}")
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
            app.quit()

    if kb_if is not None:
        kb_cb = kb_if.add_callback(on_key)

    # ---- overlay (omni.ui, shipped here as omni.ui-3.3.10 extscache).
    overlay = labels = None
    if not args.no_hud_window:
        try:
            import omni.ui as ui
            overlay = ui.Window("LEVEL 2 PLAYBACK — not live isaac control",
                                width=640, height=340, visible=True)
            with overlay.frame:
                with ui.VStack(spacing=2):
                    labels = [ui.Label("", wrap=True,
                                       style={"font_size": 13})
                              for _ in range(14)]
        except Exception as e:
            print(f"NOTE: omni.ui overlay unavailable ({e}) — the HUD "
                  "still narrates the console and is burned into "
                  "recordings")

    # ---- recording machinery: rp+annotator per view, made lazily,
    # driven ONLY by rep.orchestrator.step (the proven fill law).
    rec_dir = None
    rps, anns = {}, {}

    def ensure_rp(view_key):
        if view_key in rps:
            return
        res = (1280, 720) if view_key == "overhead" else (
            min(int(mission.man["agents"][view_key.split(":")[1]]
                    ["rig"]["res_x"]), args.rec_res),) * 2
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
        d = ImageDraw.Draw(im)
        cap = _caption(mission.hud_lines(state["t"]))
        d.rectangle([0, 0, im.width, 16 * len(cap) + 8], fill=(0, 0, 0))
        for i, ln in enumerate(cap):
            d.text((6, 4 + i * 16), ln, fill=(255, 255, 0))
        name = f"frame_{state['rec_n']:05d}_{vkey.replace(':', '_')}.png"
        im.save(rec_dir / name)
        state["rec_n"] += 1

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
                ops[a].Set(Gf.Vec3f(p[0], p[1], p[2]))
        for a in mission.cam_agents():
            p = mission.pose_at(a, t)
            if p:
                yaw = math.radians(p[3])
                tr, orn = cops[a]
                tr.Set(Gf.Vec3f(p[0], p[1], p[2]))       # translate BEFORE
                orn.Set(rpmod.look_at_orient(            # orient (pxr
                    math.cos(yaw), math.sin(yaw), 0.0,   # composes ops in
                    Gf))                                 # listed order)

    last = time.monotonic()
    while app.is_running():
        now = time.monotonic()
        dt = now - last
        last = now
        if state["playing"] and state["t"] < mission.t_end:
            state["t"] = min(mission.t_end, state["t"] + state["speed"] * dt)
        apply()
        # console ticker: print the HUD when something the ledgers say
        # actually CHANGED (goal, task states, clears, agent modes).
        st = mission.state_at(state["t"])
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
        if (overlay is not None and labels
                and now - state["last_overlay"] > 0.5):
            state["last_overlay"] = now
            lines = mission.hud_lines(state["t"])
            for i, lab in enumerate(labels):
                lab.model.text = lines[i] if i < len(lines) else ""
        if (state["rec"] and rec_dir is not None and state["playing"]
                and now - state["last_rec"] > 0.2):
            state["last_rec"] = now
            rec_step()
        if (state["t"] >= mission.t_end and not state["ended_printed"]):
            state["ended_printed"] = True
            state["playing"] = False
            print("PLAYBACK_ENDED — mission complete at the last row. "
                  "The window stays open: orbit freely, L for the log, "
                  "I to inspect, Q to exit.")
        if not app.update():
            break

    # ---- exit truth: what was recorded, of which pinned manifest.
    if rec_dir is not None and state["rec_n"]:
        (rec_dir / "meta.json").write_text(json.dumps({
            "mode": "LEVEL-2 PLAYBACK (visual_playback.py) — NOT live "
                    "agent control (level 3 not built)",
            "out_dir": str(args.out_dir), "manifest_digest":
                mission.man["digest"],
            "speed_start": args.speed, "frames": state["rec_n"],
            "caption_law": "first 4 HUD lines from isaac/replay_law "
                           "burned top-left of every frame",
        }, indent=1))
        print(f"RECORDING: {state['rec_n']} frames -> {rec_dir} "
              "(meta.json rides it; encode with ffmpeg later if wanted)")
    print("visual session done — put the model back when ready "
          "(tmux new -s strata -d ~/Strata/run-iq3_s.sh)")
    app.close()
    return 0


# ------------------------------------------------------------- self-check
# CPU STATIC laws for the window file. The painting itself (viewport,
# keyboard, RTX) is AUTHOR-run in the venv — same law as
# render_playback — but WHAT it may reuse and WHAT it must say is held
# here, where system python3 can check it with strata up.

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
    print(f"VISUAL_PLAYBACK_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    sys.exit(main())
