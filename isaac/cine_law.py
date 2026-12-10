"""isaac/cine_law.py — the REVIEW-CAMERA + MISSION-HUD law for level-2
playback recordings (entry 41b: the final visual correction the author
asked for after watching the 2026-12-01 offscreen mp4s).

what the author saw and rejected (the brief, 2026-12-01): "the camera is
fixed far overhead. most of the footage shows terrain, while the robots
are tiny markers. the main video has enormous yellow debug text
obscuring the scene… we cannot visually follow rover assignment,
movement, debris clearing, discovery, or confirmation." the entry-41
recordings were RIGHT about everything the ledgers claim and WRONG about
being watchable — a fixed overhead fit (z ~ 600 m over a ~440 m cluster)
plus the full 4-line technical caption burned at width//40 px.

this file is the CPU LAW for the fix; isaac/visual_playback.py remains
the ONLY renderer (one law, one window — the reuse law the whole isaac/
tree obeys). `--cine` mode: the review camera CUTS between segments an
event law selects, the agents are recognizable robot shapes with
heading, and what burns into the frame is a MINIMAL mission HUD, while
the FULL technical caption law keeps riding events.jsonl beside every
frame (the entry-41 auditor, tools/e41_hud_audit.py, re-derives THAT
text at the stored t and must stay byte-green — the presentation HUD is
an ADDED burn, never a replacement of the audit record: "keep the
complete technical audit information in logs" is the author's law).

the honesty laws this law exists to keep:
  * THE CAMERA MOVES; THE ROBOTS DO NOT. every camera position is
    computed from RECORDED poses (replay_law.pose_at — the nearest-row
    law, NO interpolation between rows) and RECORDED events
    (observe.key_events through replay_law.key_events — the same index
    the event screenshots ride). no pose is invented, no robot is
    re-aimed at a marker for the camera's benefit (the entry-14 law
    stays whole: re-staging a look belongs to evidence frames, where
    the aim IS the claim; a review cam following where the rows say an
    agent WENT shows exactly that). every cut starts AT a key_event
    time and its meta row names the event that started it: the edit
    itself is auditable.
  * the burned HUD prints ONLY fields the ledgers already hold, in the
    words replay_law already prints (engine_note, objective_line,
    net_line, status_line, key_events); a field with no row prints an
    honest fallback, never a guess. the PLAYBACK + engine attribution
    is LINE 1 of the burned HUD — the honesty line may get SMALLER, it
    may never be absent. (PRESENT-1, entry 41: "a label claimed in
    code but not in pixels" is the bug class; tests/test_e41b_cine.py
    renders this HUD onto a synthetic frame and reads the PIXELS for
    the PLAYBACK line, and pins the center of the frame UNTOUCHED.)
  * segment switches are merged and tiny cuts suppressed so the
    LEDGER's story beats drive the edit, not event spam: a candidate
    segment shorter than MIN_SEG_S is dropped and the previous shot
    persists — but the event rows still narrate (the bottom band and
    events.jsonl carry EVERY crossed row, however the camera behaves).

run `python3 -I isaac/cine_law.py --self-check` for the CPU teeth (the
segment plan against the REAL v2_cut ledger, camera + projection math
against hand-checkable cases, the HUD line laws, and a PIXEL pass that
proves the honesty line is IN the burned image and the frame center is
clear). venv python + `isaac/visual_playback.py --gfx-check` is the
venv half: it constructs every new prim (robot bodies, cine cam) on an
in-memory stage with the INSTALLED pxr, no Isaac launch — the
transform-construction law.
"""
from __future__ import annotations

import math

# the edit law (every number below rides meta.json WITH the plan; all
# are PRESENTATION constants — no ledger holds a camera):
MIN_SEG_S = 5.0          # a candidate shot shorter than this is dropped:
                         # comms-flap rows every few seconds must not
                         # strobe the edit; the ROWS still narrate
WIDE_FOCAL, WIDE_APW_H = 24.0, 36.0    # hFOV = 2*atan(18/24) = 73.7 deg
FOLLOW_FOCAL, FOLLOW_APW_H = 30.0, 36.0
SITE_FOCAL, SITE_APW_H = 30.0, 36.0
SITE_AZ_DEG = -135.0     # the site shot's BASE bearing (round three:
                         # candidate ZERO of diag_law's search ladder,
                         # not the fixed answer — 41b's 26 m/-135 deg/
                         # +7 m placement stared into House_6's flank
                         # at maxdim_frac 0.635 and every check said
                         # green; the geography of the cut stays, the
                         # placement now SEARCHES around it)
# ENTRY 41c ROUND THREE (the author's 2026-12-02 pixel review): the
# 41b FIXED-standoff camera laws (FOLLOW_STANDOFF 22/30 m, SITE_DIST
# 26 m, WIDE_ELEV fit-with-cos-bug) are REPLACED WHOLE by
# isaac/diag_law.place_closeup / place_wide — aperture-solved distance
# into a fill BAND + a deterministic clear-bearing/terrain search,
# verified by the same projected-bounds arithmetic the verdict rides.
# The rejected batch is the proof: maxdim_frac 0.153/0.134 close-ups
# and an overflowing wide (onframe 0.65) ALL with green framing_ok.
# One camera law, not two: this file keeps the OPTICS + the segment/
# HUD/tag laws; diag_law owns the PLACEMENT law. The spellings
# FOLLOW_STANDOFF/SITE_DIST/SITE_LIFT/WIDE_ELEV_DEG are pinned ABSENT
# below — a re-introduced fixed standoff is the rejected law wearing
# a new hat.

# the wreckage paint law (DATA) — ROUND FOUR moved it HERE: this one
# tuple is read by THREE code ends and was the whole 15:51 crash-site
# mismatch when it was only read by one. visual_playback.build_wreckage
# ALIASES it and paints the placements diag_law.wreckage_placements
# computes; site_nominal_box unions THOSE AABBs; --gfx-check EXECUTES
# the production builder on an in-memory stage and measures every beam
# geo against THOSE boxes (NOMINAL_MEASURE_TOL_M) — three ends, one
# law, replayable from the ledgers. Round three built the beams buried
# at 0.72 of the slab height INSIDE the pile union (z 36.4-38.9 under
# a stack running to 41.4) while the ledger-side box never saw them at
# all — "a large dark structure instead of recognizable wreckage" + a
# recheck FAIL from ONE missing reader (author's item 1).
# length as a FRACTION of the pile's own footprint span, fractional
# offset from the pile center, tilt in DEGREES about local Z then
# local X, hue from the ledger-pinned pair. Four beams + one thicker
# hull chunk — long, straight, TILTED: no building in this map is a
# tilted thin beam, which is the whole distinguishability claim;
# nothing here is a robot, an action or an observation (the brief's
# hard limit — decoration only, the pile semantics from the edits stay
# exactly what they were).
CINE_WRECKAGE_BEAMS = (
    ("beam_a", 0.80, 0.50, (-0.18, -0.25),  24.0, 14.0, "rust"),
    ("beam_b", 0.70, 0.45, (0.22, 0.30),  -32.0, 22.0, "steel"),
    ("beam_c", 0.60, 0.50, (0.05, -0.35),  75.0, 10.0, "rust"),
    ("beam_d", 0.55, 0.40, (-0.30, 0.28), 140.0, 18.0, "steel"),
    ("chunk_a", 0.50, 1.10, (0.10, 0.05),  55.0,  0.0, "rust"),
)

# HUD text law: short rows at the EDGES of frame only (the author's
# readability law, entry 24: "text belongs at the edges, the picture
# belongs in the middle"). the numbers are TEXT limits; the burn sizes
# the font to the frame, never the other way round.
HUD_TOP_ROWS = 3         # top strip: honesty+engine / mission / task+net
HUD_BAND_MAX = 3         # bottom band: newest events / outcome
HUD_MAX_COLS = 86
# row 1 is the honesty line: it gets a WIDER text budget than the rest
# (the burn WRAPS it if needed — a wrapped honesty line is still in the
# frame, a clipped one is not: the 2026-11-24 caption law keeps its
# teeth here).
HUD_HONESTY_COLS = 104


def apw_v(apw_h: float, res) -> float:
    """the vertical aperture that matches the render aspect (RTX maps
    each aperture attr to its own axis; a square aperture on a 16:9
    product stretches the image — the eye rigs got away with square
    because their products ARE square)."""
    return float(apw_h) * res[1] / res[0]


# ---------------------------------------------------------------- segments
def _site_of(text: str):
    """the site a key_event text names = its LAST colon field (the law
    replay_law._task_link learned: a `:stale` suffix rides AFTER the
    site, never before; p[1] would read KIND as site)."""
    p = str(text).split(":")
    return p[-1] if len(p) >= 3 else None


def _endpoints(agent_field):
    """a key_event 'agent' field naming a PAIR ("c2-uav") -> [c2, uav];
    ONE agent -> [that]; a component LIST (partition rows) -> its
    members. the row's OWN field, never a guess."""
    s = str(agent_field)
    if s.startswith("["):                       # partition list rows
        try:
            import ast
            parts = ast.literal_eval(s)
            out = []
            for x in (parts if isinstance(parts, list) else [parts]):
                out += [str(y) for y in x] if isinstance(x, list) \
                    else [str(x)]
            return out
        except (ValueError, SyntaxError):
            return []
    return [a for a in s.split("-") if a]


def segment_plan(key_events, cam_agents, t0: float, t_end: float):
    """the edit plan, DERIVED from the key-event index (observe.
    key_events). rows [{t0,t1,mode,subject,why}], mode in
    {"wide","follow","site"}:

      wide   an angled aerial fit of the WHOLE mission cluster — the
             establishing shot and the closing outcome shot.
      follow a closer rover-level / uav-level shot standing BEHIND the
             agent the ledger's moment names (subject = an agent).
      site   a closer shot of a TASK SITE named by the row (subject =
             the scenario's own site/marker name) — the debris pile,
             the clearing and the discovery all happen at one.

    kind -> shot (the story beats the author asked to follow: comms
    loss, tasking failure, reassignment, approach, debris work,
    discovery, confirmation, outcome):
      first authority_change / mission_complete -> wide
      task_issued / task_retry / task_timed_out / task_accepted, and
      fault rows naming ONE agent (node_down) -> follow the AGENT the
      row names or tasks (a task aimed at a DEAD node keeps the camera
      ON that dead node — the failure is visible, not narrated away)
      work_started / debris_cleared / discovery / sight / work_done /
      confirmed -> site (the row's own site field)
      comms_cut / comms_restore / partition / fault on a pair / order
      -> follow a CAM agent among the row's endpoints, PREFERRING
      whoever is already in shot (stay on the agent whose link just
      changed); rows naming no cam agent keep the current shot.
    SITE SHOTS ARE STICKY: once the camera commits to the site where
    work is happening, rows about that SAME site do not yank the view
    away mid-work (the author must SEE the clearing and the
    discovery); a genuinely different subject cuts. LATER authority
    changes do not cut away either (the 2026-11 run's uav->c2 edge at
    t=235 rode the middle of the debris-clearing shot).
    """
    cams = set(cam_agents)
    segs = []
    cur = {"t": t0, "mode": "wide", "subject": None,
           "why": "mission start (no row crossed yet)"}
    first_authority = True
    for ev in sorted(key_events, key=lambda e: float(e["t"])):
        t, kind = float(ev["t"]), str(ev.get("kind", ""))
        text, who = str(ev.get("text", "")), str(ev.get("agent", ""))
        mode = subj = None
        if kind == "authority_change":
            if first_authority:                 # the opening handover
                mode, subj = "wide", None       # belongs to the wide
            first_authority = False
        elif kind == "mission_complete":
            mode, subj = "wide", None
        elif kind in ("work_started", "debris_cleared", "discovery",
                      "sight", "work_done", "confirmed"):
            s = _site_of(text)
            if s:
                mode, subj = "site", s
        elif kind in ("task_issued", "task_retry", "task_timed_out",
                      "task_accepted") or (kind == "fault"
                                           and "-" not in who):
            if kind == "fault":
                cand = [a for a in _endpoints(who) if a in cams]
                if cand:
                    mode, subj = "follow", cand[0]
            else:                               # the HAND the order was
                p = text.split(":")             # GIVEN TO, never the
                if len(p) >= 3 and p[1] in cams:  # issuer — tasking a
                    mode, subj = "follow", p[1]   # dead node shows the
        if mode is None:                        # dead node
            eps = _endpoints(who)               # comms rows, order rows,
            stay = next((a for a in eps if a == cur["subject"]), None)
            far = next((a for a in eps if a in cams), None)
            if stay or far:
                mode, subj = "follow", stay or far
        if mode is None or (mode, subj) == (cur["mode"], cur["subject"]):
            continue                            # no new shot; the row
                                                # still narrates (band +
                                                # events.jsonl), the
                                                # camera simply holds
        if t <= cur["t"]:
            # mission-start BOOKKEEPING rows (every link_up, the opening
            # partition) cross at t0 itself: they narrate (band +
            # sidecar) but must not open a ZERO-WIDTH shot — the
            # establishing wide runs until the mission's first real
            # beat. the same-instant rule is general, not a t0 hack.
            continue
        if cur["mode"] == "site" and kind != "mission_complete":
            # stickiness: rows naming the SAME site (or its working
            # hand, e.g. a re-task of the rover already pushing at the
            # site) keep the site shot; a different site cuts.
            named = _site_of(text)
            if mode == "site" and subj == cur["subject"]:
                continue
            if mode == "follow" and named in (None, cur["subject"]):
                continue
        segs.append({"t0": cur["t"], "t1": t, "mode": cur["mode"],
                     "subject": cur["subject"], "why": cur["why"]})
        cur = {"t": t, "mode": mode, "subject": subj,
               "why": f"{kind} @ t={t:g} — {text[:70]}"}
    segs.append({"t0": cur["t"], "t1": t_end, "mode": cur["mode"],
                 "subject": cur["subject"], "why": cur["why"]})
    # the MIN-CUT law: a candidate shorter than MIN_SEG_S is dropped and
    # the previous shot's window EXTENDS over it (the row still
    # narrates). wide establishing/outcome shots are never dropped.
    out = []
    for s in segs:
        if (out and s["mode"] != "wide"
                and s["t1"] - s["t0"] < MIN_SEG_S):
            out[-1]["t1"] = s["t1"]
            continue
        out.append(s)
    return out


def segment_at(plan, t: float):
    for s in plan:
        if s["t0"] <= t < s["t1"]:
            return s
    return plan[-1] if plan else None


# ------------------------------------------------- record cadence (8T)
# ENTRY 8T (author-approved 8S diagnosis): --cine-dt as a MINIMUM
# spacing lost the density argument to the renderer. The 2026-12-06
# 105950 recording asked for 0.5 sim s over [39,219] and got 45
# frames: each loop iteration advances t by speed x REAL dt (clamped
# at MAX_FRAME_DT), so spacing = 10 x (0.2..1.7 s wall) = 2.0..5.0 s
# — the floor NEVER binds at any real render cost. Unattended
# --offscreen --record --cine has NO viewer, and LEVEL-2 playback is
# scripted pose rows (pose_at nearest-row, NO interpolation), so the
# RECORDER may drive the clock: t rides an exact SIM grid anchored on
# the interval start, one frame per step, the interval endpoint
# always captured (a non-divisible interval caps its LAST step at the
# endpoint — included, never overshot, never invented). The
# wall-clock advance stays EXACTLY as-is wherever a human watches.
# The grid is anchored (t_lo + n x dt), never accumulated (t += dt),
# so no FP drift can ever walk the spacing. CPU arithmetic, pinned
# EXECUTED here, in visual_playback --self-check, and in
# tests/test_e8t_cine_grid.py.
def cine_grid_times(t_lo, t_hi, dt):
    """The EXACT sim-time sequence one unattended --cine record pass
    must film: [t_lo, t_lo+dt, ... , t_hi] (endpoint included; the
    final step caps at t_hi when dt does not divide the interval).
    REFUSES loudly on a non-positive/non-finite step or a reversed
    window — a silent zero-step would hang the loop, and the brief's
    frame count is the law, so the inputs get checked HERE."""
    if dt is None or not float(dt) == float(dt) or not float(dt) > 0.0:
        raise ValueError(f"--cine-dt wants a finite POSITIVE sim step, "
                         f"got {dt!r}")
    dt = float(dt)
    t_lo, t_hi = float(t_lo), float(t_hi)
    if not (t_hi >= t_lo):
        raise ValueError(f"cine grid window needs t_hi >= t_lo, got "
                         f"{t_lo!r}..{t_hi!r}")
    ts, n = [], 0
    while True:
        t = min(t_hi, t_lo + n * dt)
        ts.append(t)
        if t >= t_hi:
            return ts
        n += 1


def cine_grid_next(t_lo, dt, n, t_hi):
    """One grid point (the loop drives this per CAPTURED frame — the
    sequence is IDENTICAL to cine_grid_times by construction: both
    compute t_lo + n x dt capped at t_hi; the self-check EXECUTES
    that equality, it is never assumed)."""
    return min(float(t_hi), float(t_lo) + int(n) * float(dt))


def cine_first_event_i(key_ev, t_lo):
    """ENTRY 8T requirement 7: with an interval, the event INDEX must
    start INSIDE the window. The 8S recording started t at 39.0 with
    ev_i=0, so its first crossing batch replayed the 26 pre-interval
    key events (t=0.1..37.x) as one shared still "at" 39.0 — rows
    naming moments that did not happen at the capture time. This
    returns the first index with t >= t_lo (an event exactly AT the
    interval start is IN: it rides the first frame, honestly). The
    FULL key-event index still rides events.jsonl (law unchanged) —
    only this playback's narration/shots start where the window
    starts."""
    i = 0
    lo = float(t_lo)
    while i < len(key_ev) and float(key_ev[i]["t"]) < lo:
        i += 1
    return i


# ---------------------------------------------------------------- cameras
# (entry 41c round three DELETED HERE, whole: fit_wide / wide_cam /
# follow_cam / site_cam. their job — WHERE the camera stands — moved to
# isaac/diag_law.place_closeup / place_wide / camera_for_shot, the
# placement laws named in the constants comment above: aperture-solved
# fill band, deterministic bearing ladder, terrain-raised lens,
# measured-visibility search. the behind-the-derived-heading law
# SURVIVES as the follow BASE bearing (camera_for_shot passes pose
# yaw+180 as candidate zero) — the camera still shows where the agent
# WENT and never re-stages a look (the entry-14 law stays whole);
# fixed metres became SOLVED metres. the pin that keeps the grave
# dug lives in _self_check: these four names may never reappear as
# CALLABLES in this file, and the window's call sites are pinned to
# the new law by visual_playback --self-check.)


# ------------------------------------------------------------- projection
def cam_basis(pos, look):
    """the camera axes IN WORLD COORDS, built exactly the way
    render_playback.look_at_orient builds the USD quaternion (cam -Z
    along look-pos, world-Z up hint, swapped up near vertical) — ONE
    math, so a projected name tag can never disagree with the rendered
    pixels by a convention slip. returns (right, image_up, cam_plus_z)."""
    vx, vy, vz = look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    if n < 1e-9:
        vx, vy, vz, n = 0.0, 0.0, -1.0, 1.0
    fx, fy, fz = vx / n, vy / n, vz / n              # forward = cam -Z
    zcx, zcy, zcz = -fx, -fy, -fz                    # cam +Z points AWAY
    up = (1.0, 0.0, 0.0) if abs(zcz) > 0.999 else (0.0, 0.0, 1.0)
    xr = (up[1] * zcz - up[2] * zcy, up[2] * zcx - up[0] * zcz,
          up[0] * zcy - up[1] * zcx)                 # up x zc
    nn = math.sqrt(sum(c * c for c in xr))
    xr = [c / nn for c in xr]
    yr = (zcy * xr[2] - zcz * xr[1], zcz * xr[0] - zcx * xr[2],
          zcx * xr[1] - zcy * xr[0])                 # zc x xr = image up
    return xr, yr, (zcx, zcy, zcz)


def project(pt, pos, look, optics, res):
    """world point -> (px, py, depth) for OUR OWN optics — optics =
    (focal_mm, apw_h, apw_v) exactly as the renderer sets them on the
    cine camera, res = (w,h). None when the point is BEHIND the camera
    (a name tag must never mirror into frame from behind)."""
    focal, apw_h, apw_v2 = optics
    xr, yr, zc = cam_basis(pos, look)
    vx, vy, vz = pt[0] - pos[0], pt[1] - pos[1], pt[2] - pos[2]
    depth = -(vx * zc[0] + vy * zc[1] + vz * zc[2])   # ahead distance
    if depth <= 0.5:
        return None
    px = res[0] / 2 + (res[0] / apw_h) * focal * (vx * xr[0] + vy * xr[1]
                                                 + vz * xr[2]) / depth
    py = res[1] / 2 - (res[1] / apw_v2) * focal * (vx * yr[0] + vy * yr[1]
                                                  + vz * yr[2]) / depth
    return px, py, depth


# -------------------------------------------------------------------- HUD
def _fit(s: str, n: int) -> str:
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def engine_short(engine_note: str) -> str:
    """the engine field verbatim when it fits, else its leading claim —
    attribution may be SHORTENED, never dropped or reworded into
    something the ledgers do not say. ROUND THREE: the burned HUD row
    1 reads "engine: {engine_short(...)}" — and EVERY replay_law
    engine_note tier ALREADY starts with its own "engine…:" prefix
    ("engine: Rule-Based…", "engine: run-dir name …", "engine (grid
    row …): ", "engine (scenario block, verbatim): "). The 2026-12-02
    review caught the doubled label IN THE PIXELS ("remove duplicated
    labels such as 'engine: engine:'"). The note's OWN prefix is
    stripped here — the burned row's prefix supplies it once, the
    attribution itself survives verbatim (the honesty law is about
    WHAT decided, not about the word 'engine' appearing twice)."""
    import re
    e = " ".join(str(engine_note).split())
    m = re.match(r"(?i)^engine(\s*\([^)]*\))?\s*:", e)
    if m:
        e = e[m.end():].strip()
    for cut in (" (", " | ", " — "):
        if cut in e:
            head = e.split(cut, 1)[0]
            if len(head) >= 12:
                return _fit(head, 60)
    return _fit(e, 60)


def task_desc(tasks) -> str:
    """ONE current-task line from state_at(t)["tasks"] (the same chain
    dict the full HUD prints): the MOST RECENT issued task wins, and its
    state is whatever the chain rows say — sent / delivered / answered /
    working / done / timed out. no chain -> the honest no-row fallback."""
    if not tasks:
        return "no task row on record at this t"
    tk = max(tasks, key=lambda d: d["t_issue"])
    st = "sent"
    if tk.get("work") and tk["work"].get("done"):
        st = f"work DONE @ t={tk['work']['done']:g}"
    elif tk.get("work") and tk["work"].get("start"):
        st = f"working since t={tk['work']['start']:g}"
    else:
        kinds = [str(r.get("chosen", "")).split(":")[0]
                 for r in tk.get("track_rows", [])]
        if "task_timed_out" in kinds:
            st = "TIMED OUT"
        elif tk.get("answer_yes") is True:
            st = "accepted"
        elif tk.get("answer_yes") is False:
            st = "rejected (refusal)"
        elif tk.get("answered_at") is not None:
            st = "answered"
        elif tk.get("delivered_at") is not None:
            st = "delivered, no answer on record"
    return f"{tk['issuer']} -> {tk['hand']} @ {tk['site']}: {st}"


def objective_short(objective):
    """ROUND FOUR (author's item 6: "Remove clipped or unnecessary
    text. Keep only concise mission information."): replay_law's
    objective_line is 'objective: GOAL at SITE | confirm_required=N
    (verification POLICY the run uses)' (spelling cited from a real
    probe — dbg3.py — not remembered); the 15:51 HUD row truncated
    that at column 86 with an ellipsis mid-word. This function
    SELECTS clauses on the ledger's OWN ' | ' delimiter — keeps the
    goal clause, drops the confirm_required policy clause and the
    redundant 'objective: ' label (the HUD row says 'goal:') — it
    rewrites nothing, and the FULL line still rides the events.jsonl
    technical caption (the 4x110 HUD_AUDIT chain, byte-unmoved):
    concision in the picture never costs audit completeness
    anywhere."""
    s = str(objective).split(" | ")[0]
    return s[len("objective: "):] if s.startswith("objective: ") else s


def net_short(net):
    """(net_full, net_min) — the two spellings hud_texts picks by
    width. replay_law's net_line is 'net: links a-b, b-c | last msg:
    KIND f->t @ T' (spelling cited from a REAL probe, dbg3.py); the
    full form keeps BOTH clauses ('net: 2 links | last msg: ...' —
    the links COUNTED, the list itself is what the overview and the
    contact sheet show in pixels anyway), the compact form drops the
    link clause and keeps the newest message. Clause selection on
    the ledger's own delimiters, never a rewrite; an unparseable net
    string falls back VERBATIM on both levels (the _fit cap still
    guards the burn, and a parse that guesses wrong would be the
    constructed-string family again — so no parsing happens in that
    case)."""
    s = str(net)
    parts = s.split(" | ")
    link_seg = next((p for p in parts if "links " in p), None)
    msg_seg = next((p for p in parts if p.startswith("last msg")), None)
    if msg_seg is None:
        return s, s
    if link_seg is None:
        return "net: " + msg_seg, "net: " + msg_seg
    links = [x.strip() for x in
             link_seg.split("links", 1)[1].split(",") if x.strip()]
    return (f"net: {len(links)} links | {msg_seg}",
            "net: " + msg_seg)


def hud_texts(t, t_end, run_label, engine_note, objective, status,
              net, tasks, events_by_t):
    """the MINIMAL presentation HUD — ROUND FOUR (author's item 6:
    "Remove clipped or unnecessary text. Keep only concise mission
    information."). every argument is a string/rows replay_law
    already produced — this function adds NO fact of its own, it
    only LAYS OUT what the ledgers say, and its concision is CLAUSE
    SELECTION on the ledger's own ' | ' delimiters (objective_short
    / net_short), never a paraphrase. What changed on the author's
    review of the 15:51 pixels: row 2 ('... at crash...') and row 3
    ('... last msg...') CLIPPED at column 86 with an ellipsis — the
    clipped clause is now dropped whole before the fit ever needs
    one; and the band's running filler line — 'status: running at
    t=83.5 of 400.0 (mission still running at this frame)' — said
    the same thing twice with t already in row 2, so WHILE THE
    LEDGERS ARE STILL MOVING THE BAND IS THE TWO NEWEST EVENTS AND
    NOTHING ELSE; the outcome line appears exactly when a ledger
    holds one.

    ROUND FOUR also killed a phantom condition HERE (dead-literal
    family, third cousin): the terminal branch tested s.startswith
    ("SUCCESS") against replay_law's ACTUAL spelling 'status:
    SUCCESS (...)' (probe, not memory) — the branch NEVER fired, so
    even a goal_met ledger printed '(mission still running at this
    frame)' under its own SUCCESS line, and the old tooth was too
    loose to see it ('SUCCESS' inside band[-1] passed either way).
    The match now strips the 'status: ' prefix first and the teeth
    pin BOTH directions exactly. returns {"top": [<=3 rows],
    "band": [<=3 rows]}."""
    top = [
        _fit(f"PLAYBACK — isaac-rendered replay of RECORDED decisions "
             f"(NOT live control) | engine: {engine_short(engine_note)}",
             HUD_HONESTY_COLS),
        _fit(f"{run_label} | t={t:.1f}/{t_end:.0f} s | goal: "
             f"{objective_short(objective)}", HUD_MAX_COLS),
    ]
    task = task_desc(tasks)
    net_full, net_min = net_short(net)
    row3 = f"task: {task} | {net_full}"
    if len(row3) > HUD_MAX_COLS:
        # width picks the SPACING, never the facts: the link LIST
        # clause is what goes first (positions ride the picture),
        # the newest message stays.
        row3 = f"task: {task} | {net_min}"
    if len(row3) > HUD_MAX_COLS:
        # THIRD rung of the same ladder: even the compacted net
        # cannot share the row, so the NET clause leaves WHOLE. It
        # is auxiliary (its facts ride the audited caption and the
        # recheck); the task state is the mission information that
        # stays. A chopped "… ORDER" is exactly the clipped text
        # the author's item 6 removed — the 15:51 pixels proved
        # clipping happens here at real task widths (t=112/205),
        # so this rung rides with the law it justifies.
        row3 = f"task: {task}"
    top.append(_fit(row3, HUD_MAX_COLS))
    band = []
    for e in events_by_t[-2:]:
        # band rows ride the same no-clip ladder: whole text, else
        # the FIRST clause (the ledger's own " | " delimiter), else
        # t + kind alone — a row that says WHICH moment and WHICH
        # kind beats a row chopped mid-clause with an ellipsis.
        pref = f"t={float(e['t']):g}  {e['kind']}: "
        _txt = " ".join(str(e["text"]).split())
        row = pref + _txt
        if len(row) > HUD_MAX_COLS and " | " in _txt:
            row = pref + _txt.split(" | ", 1)[0]
        if len(row) > HUD_MAX_COLS:
            row = pref.rstrip()
        band.append(row)
    s = str(status)
    s2 = s[len("status: "):] if s.startswith("status: ") else s
    if any(s2.startswith(k) for k in ("SUCCESS", "FAILED", "NEVER-ENDED")):
        band.append(_fit(s, HUD_MAX_COLS))
    # else: NO status row — "running" is the absence of an outcome,
    # and t already rides row 2 (round four; the filler died with its
    # phantom branch, not hidden by it).
    return {"top": top[:HUD_TOP_ROWS], "band": band[:HUD_BAND_MAX]}


def hover_hud(t, t_end, agent, engine_note):
    """ASSET 8W minimal HUD (author: "Use minimal on-screen text:
    controller, robot name, and simulated time"). Row 1 is the
    PLAYBACK honesty line — the SAME engine_short + PLAYBACK wording
    as hud_texts row 1, because the honesty line may never be absent
    from pixels (entry 24 law, honored here, not excepted). Rows 2-3
    are the mode's ENTIRE text budget: the followed robot's name and
    the sim time. NO task/net rows, NO event band — those facts ride
    events.jsonl (the auditor's target), not the frame. returns the
    same {"top": [...], "band": [...]} shape burn_hud consumes."""
    top = [
        _fit(f"PLAYBACK — isaac-rendered replay of RECORDED decisions "
             f"(NOT live control) | engine: {engine_short(engine_note)}",
             HUD_HONESTY_COLS),
        _fit(f"HOVER-FOLLOW — {agent}", HUD_MAX_COLS),
        _fit(f"t = {t:.1f} / {t_end:g} s (sim)", HUD_MAX_COLS),
    ]
    return {"top": top, "band": []}


# ------------------------------------------------------------------ burn
_FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
          "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf")


def _font(size):
    from PIL import ImageFont
    for p in _FONTS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _darken(im, box, keep=0.38):
    """a SLIM translucent strip, not a solid black band: the frame keeps
    showing through behind the text (the "debug overlay obscuring the
    scene" complaint was partly the SOLID band; the honesty line stays,
    the black paint goes)."""
    import numpy as np
    from PIL import Image
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(im.width, x1), min(im.height, y1)
    if x1 <= x0 or y1 <= y0:
        return
    # crop COPIES — np.asarray(im) is a read-only view, and a law that
    # mutates must mutate through the PIL image (paste), not the view.
    reg = np.asarray(im.crop((x0, y0, x1, y1)),
                     dtype=np.float64)[:, :, :3] * keep
    im.paste(Image.fromarray(reg.astype(np.uint8)), (x0, y0))


def burn_hud(im, hud):
    """burn the minimal mission HUD: 3 slim rows top-left, the event +
    outcome band bottom-left. font scales with the frame; rows already
    fit the width by the hud_texts law, and any leftover is WRAPPED
    (a line that runs off-frame is a line the viewer never sees — the
    2026-11-24 law keeps its teeth here).

    ROUND THREE (2026-12-02 review): "Make the HUD smaller". The 41b
    sizes (w//60, w//64) at 1280 px burned 21 px glyphs — readable at
    the author's zoom, LOUD on the contact sheet and beside close-up
    geometry. The divisors drop (w//84, w//96): every row, the
    honesty law, the wrap law and the edge-band law are UNMOVED —
    smaller is a SIZE law, and _self_check measures the burned strip
    SHRINKING against the 41b arithmetic (pixels, not prose: a size
    claim pinned only in comments is the PRESENT-1 family)."""
    from PIL import ImageDraw
    w = im.width
    f = _font(max(14, w // 84))
    fb = _font(max(13, w // 96))
    pad, lh = 6, max(14, w // 84) + 5
    lbh = max(13, w // 96) + 5
    maxw = w - 2 * pad

    def wrap(lines, font):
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
        return rows

    top = wrap(hud["top"], f)
    band = wrap(hud["band"], fb)
    _darken(im, (0, 0, w, len(top) * lh + 2 * pad))
    _darken(im, (0, im.height - (len(band) * lbh + 2 * pad) - 1,
                 w, im.height))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(top):
        d.text((pad, pad + i * lh), ln,
               fill=(255, 214, 120) if i == 0 else (235, 235, 235), font=f)
    y0 = im.height - (len(band) * lbh + 2 * pad)
    for i, ln in enumerate(band):
        d.text((pad, y0 + pad + i * lbh), ln, fill=(150, 230, 150), font=fb)


def draw_tags(im, tags):
    """agent name tags at PROJECTED positions (project() did the math;
    tags = [(px, py, label, (r,g,b) 0-1)]). a dot of the agent's OWN
    palette color + its name: "which robot is which" is answered in the
    frame, not only in the console legend (the first stream sessions
    asked exactly that). ROUND THREE: the review's "clipped labels" —
    a label placed ABOVE a near-top dot lands off-frame (PIL clips
    silently, the tag's whole point vanishes): when the label would
    start above the top edge it is placed BELOW the dot instead. And
    the font shrinks one notch with the HUD (w//72 -> w//96): close-up
    frames (round three fills 30-62%) put a 18 px label right over the
    robot it names."""
    from PIL import ImageDraw
    if not tags:
        return
    size = max(12, im.width // 96)
    font = _font(size)
    d = ImageDraw.Draw(im)
    for px, py, label, col in tags:
        cx, cy = int(px), int(py)
        r = max(3, size // 4)
        rgb = tuple(int(round(c * 255)) for c in col)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb,
                  outline=(0, 0, 0))
        txt = str(label)
        ty = cy - r - size - 3
        if ty < 2:                        # near the top edge: read the
            ty = cy + r + 3               # name BELOW the dot, never
        ty = min(ty, im.height - size - 2)  # clip it away
        d.text((cx + 1, ty + 1), txt, fill=(0, 0, 0), font=font)
        d.text((cx - 1, ty + 1), txt, fill=(0, 0, 0), font=font)
        d.text((cx, ty), txt, fill=(245, 245, 245), font=font)


# ------------------------------------------------------------ self-check
def _self_check() -> int:
    ok = []

    def say(c, m):
        ok.append((bool(c), m))

    # ---- ENTRY 8T: the RECORD CADENCE GRID, EXECUTED (the 8S brief's
    # own numbers — a law that was promised in a banner and never run
    # is exactly what produced 45 frames instead of 361).
    _g = cine_grid_times(39.0, 219.0, 0.5)
    say(len(_g) == 361 and _g[0] == 39.0 and _g[-1] == 219.0
        and all(round(_g[i + 1] - _g[i], 9) == 0.5
                for i in range(len(_g) - 1)),
        "the brief's interval 39:219 at dt 0.5 films EXACTLY 361 "
        "frames, spacing exact, BOTH endpoints — count and spacing "
        "are computed, not hoped")
    say(_g == [cine_grid_next(39.0, 0.5, n, 219.0)
               for n in range(len(_g))],
        "the loop's one-step form cine_grid_next and the whole-grid "
        "form agree point for point (the session drives ONE law; the "
        "self-check compares the spellings, never assumes them)")
    _nd = cine_grid_times(39.0, 219.2, 0.5)
    say(len(_nd) == 362 and _nd[-1] == 219.2
        and round(_nd[-1] - _nd[-2], 9) == 0.2,
        "a NON-DIVISIBLE interval caps its last step at the endpoint: "
        "the endpoint is filmed, never overshot, never invented")
    say(cine_grid_times(40.0, 41.0, 5.0) == [40.0, 41.0]
        and cine_grid_times(50.0, 50.0, 0.5) == [50.0],
        "dt WIDER than the window still films start + endpoint; a "
        "zero-width window films its one frame — no empty recordings")
    _bad = 0
    for _dt in (0.0, -0.5, float("nan")):
        try:
            cine_grid_times(0.0, 10.0, _dt)
        except ValueError:
            _bad += 1
    say(_bad == 3,
        "dt <= 0 / NaN REFUSE loudly (a silent zero step would hang "
        "the record loop — the inputs are checked, not trusted)")
    _kev = [{"t": 0.1}, {"t": 20.0}, {"t": 38.9}, {"t": 39.0},
            {"t": 44.0}]
    say(cine_first_event_i(_kev, 39.0) == 3
        and cine_first_event_i(_kev, 0.0) == 0
        and cine_first_event_i([], 39.0) == 0,
        "the event index starts INSIDE the interval (the 8S phantom "
        "batch of 26 pre-window shots dies HERE); an event exactly AT "
        "the interval start is IN (t >= t_lo)")

    # ---- the segment plan against a SYNTHETIC index that mirrors the
    # real v2_cut beats (authored by hand from the run's key_events —
    # and pinned against the REAL ledger below when the dir exists).
    ev = [
        {"t": 0.1, "kind": "partition", "agent": "['c2','uav']",
         "text": "partition"},
        {"t": 10.0, "kind": "authority_change", "agent": "uav",
         "text": "assignment: c2 -> uav"},
        {"t": 10.0, "kind": "comms_cut", "agent": "c2-uav",
         "text": "link_down c2-uav"},
        {"t": 10.0, "kind": "order", "agent": "c2",
         "text": "order:locate_and_confirm_crash"},
        {"t": 75.0, "kind": "fault", "agent": "rover_a",
         "text": "GROUND TRUTH node_down rover_a at t=75 (permanent)"},
        {"t": 90.0, "kind": "comms_restore", "agent": "c2-uav",
         "text": "link_up c2-uav"},
        {"t": 92.0, "kind": "task_issued", "agent": "uav",
         "text": "task:rover_a:crash_w"},
        {"t": 132.0, "kind": "task_issued", "agent": "uav",
         "text": "task:rover_b:crash_w"},
        {"t": 133.0, "kind": "task_accepted", "agent": "rover_b",
         "text": "accept_task:push_debris:crash_w"},
        {"t": 205.0, "kind": "work_started", "agent": "rover_b",
         "text": "work_start:push_debris:crash_w"},
        {"t": 235.0, "kind": "authority_change", "agent": "c2",
         "text": "assignment: uav -> c2"},
        {"t": 240.0, "kind": "task_issued", "agent": "c2",
         "text": "task:rover_b:crash_w"},
        {"t": 245.0, "kind": "debris_cleared", "agent": "rover_b",
         "text": "world_edits cleared boxes [537] site=crash_w"},
        {"t": 284.0, "kind": "comms_cut", "agent": "c2-uav",
         "text": "link_down c2-uav"},
        {"t": 285.0, "kind": "confirmed", "agent": "rover_b",
         "text": "confirmed:crash_w"},
        {"t": 310.0, "kind": "mission_complete", "agent": "c2",
         "text": "goal_met"},
    ]
    plan = segment_plan(ev, ["rover_a", "rover_b", "uav"], 0.1, 400.0)
    beats = [(round(s["t0"], 1), s["mode"], s["subject"]) for s in plan]
    say(beats[0] == (0.1, "wide", None),
        f"plan opens WIDE: {beats[0]}")
    say((10.0, "follow", "uav") in beats,
        "the comms loss at t=10 puts the camera on the UAV (the moving "
        "endpoint) — the cut is VISIBLE: " + str(beats))
    say((75.0, "follow", "rover_a") in beats,
        "node_down rover_a keeps the camera ON the dead node — the "
        "tasking failure is watchable, not narrated away")
    say((90.0, "follow", "uav") not in beats,
        "the t=90 restore seg (2 s) is DROPPED by the MIN-CUT law — "
        "rover_a persists through the tasking-failure stretch")
    say((132.0, "follow", "rover_b") in beats,
        "the reassignment cuts to rover_b")
    say((205.0, "site", "crash_w") in beats,
        "work_started cuts to the SITE — debris clearing watchable")
    say((235.0, "wide", None) not in beats
        and (240.0, "follow", "rover_b") not in beats,
        "the mid-work authority edge + the same-hand re-task do NOT "
        "yank the camera off the site shot (stickiness)")
    say((245.0, "site", "crash_w") not in beats
        and (285.0, "site", "crash_w") not in beats,
        "debris_cleared and confirmed at the SAME site do not re-cut — "
        "the camera HOLDS the site shot through the work")
    say(beats[-1][1:] == ("wide", None) and beats[-1][0] == 310.0,
        "the outcome cuts back to the WIDE cluster shot")
    say(all(s["t1"] > s["t0"] for s in plan)
        and plan[0]["t0"] == 0.1 and plan[-1]["t1"] == 400.0,
        "segments tile the timeline exactly, once each")
    say(all("why" in s and s["why"] for s in plan[1:]),
        "every cut names the LEDGER ROW that started it — the edit is "
        "auditable from meta alone")

    # plan against the REAL ledger when the dir is present (the pin the
    # synthetic cannot be: real key_events rows through the real law)
    import os
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    real = "out/x1_adaptive_live_v2_cut"
    if os.path.isdir(real):
        import replay_law
        m = replay_law.Mission(real)
        rp = segment_plan(m.key_events(), m.cam_agents(), m.t0, m.t_end)
        rb = [(round(s["t0"], 1), s["mode"], s["subject"]) for s in rp]
        say((132.0, "follow", "rover_b") in rb
            and (205.0, "site", "crash_w") in rb
            and rb[-1][1] == "wide",
            "REAL v2_cut ledger yields the same beats: " + str(rb[:3])
            + "…")
        seg = segment_at(rp, 220.0)
        say(seg["mode"] == "site" and seg["subject"] == "crash_w",
            f"at t=220 the camera is AT the site ({seg['why']})")

    # ---- THE TOMBSTONE (round three): the 41b fixed-standoff camera
    # laws are DELETED from this file — and a deleted law that can be
    # re-introduced is not deleted. WHERE the camera stands is now
    # isaac/diag_law.place_closeup / place_wide / camera_for_shot:
    # aperture-solved fill band + deterministic bearing/terrain search
    # (executed teeth THERE, including placement against the REAL
    # v2_cut ledgers). Pinned HERE: no def, no constant
    # re-declaration — and the follow law's SURVIVING half (the
    # camera stands behind the agent's DERIVED heading, entry-14:
    # shows where the agent WENT, never re-aims a look) rides as
    # camera_for_shot's base_az = yaw + 180, verified arithmetically.
    _src = open(__file__, encoding="utf-8").read()
    # tokens ASSEMBLED APART: this file's own comments name the dead
    # laws in the sentences forbidding them, so literal absence checks
    # here would be self-satisfied quotes (the PARTS lesson,
    # entry-41's post-mortem — and it bit THIS pin the first time it
    # ran; that incident is the tooth).
    _dead_defs = ["def " + n + "(" for n in
                  ("fit" + "_wide", "wide" + "_cam", "follow" +
                   "_cam", "site" + "_cam")]
    _dead_consts = ["FOLLOW_" + "STANDOFF =", "SITE_" + "DIST,",
                    "WIDE_" + "ELEV_" + "DEG =", "FOLLOW_" + "EYE_" +
                    "M ="]
    say(not any(tok in _src for tok in _dead_defs + _dead_consts),
        "the fixed-standoff laws stay DEAD: no def of the four, no "
        "re-declared constant (names assembled apart HERE so the "
        "comment that forbids them cannot satisfy this pin)")
    _yaw, _d = 90.0, 30.0                     # heading +Y
    say(abs(_d * math.cos(math.radians(_yaw + 180.0))
            + _d * math.cos(math.radians(_yaw))) < 1e-9
        and abs(_d * math.sin(math.radians(_yaw + 180.0))
                + _d * math.sin(math.radians(_yaw))) < 1e-9,
        "follow BASE bearing = derived heading + 180 exactly: the "
        "camera is behind the yaw stream (candidate zero), the "
        "ladder searches from there — never a re-aimed robot")

    # ---- engine attribution: the doubled-label teeth (the author
    # read 'engine: engine:' IN THE 2026-12-02 PIXELS). ALL FOUR
    # replay_law engine_note tiers take this path; the attribution
    # survives verbatim, the burned row's prefix supplies 'engine:'
    # ONCE. The tier spellings below mirror replay_law's own law
    # exactly (the last pin reads replay_law's SOURCE to prove the
    # prefix is real, not a strawman).
    _tiers = {
        "scenario block":
            "engine (scenario block, verbatim): Rule-Based Baseline",
        "grid row":
            "engine (grid row 'ppo_bc:0'): PPO ppo_bc seed 0",
        "run-dir name":
            "engine: run-dir name 'x1__ppo_bc:0' (the grid tool's "
            "arm stamp)",
        "presentation default":
            "engine: Rule-Based Baseline (deterministic python — no "
            "LLM, no RL)"}
    for tier, note in _tiers.items():
        s = engine_short(note)
        row = (f"PLAYBACK — isaac-rendered replay of RECORDED "
               f"decisions (NOT live control) | engine: {s}")
        say("engine: engine" not in row.lower() and s
            and s not in ("", "?", "(None)") and "PLAYBACK" in row,
            f"{tier}: burned row reads the word ONCE, attribution "
            f"survives: ...{row[-64:]}")
    import replay_law as _rl
    _rlsrc = open(_rl.__file__, encoding="utf-8").read()
    say("engine: \"" in _rlsrc and "engine (scenario block" in
        _rlsrc and "engine (grid row" in _rlsrc
        and "engine: run-dir name" in _rlsrc,
        "all FOUR replay_law engine_note tiers really do carry their "
        "own prefix (read from its source, not a strawman): the fix "
        "strips the note\'s prefix where the burned row adds one")

    # projection basics
    pos, look = (0.0, 0.0, 10.0), (0.0, 20.0, 5.0)
    o = (30.0, 36.0, apw_v(36.0, (1280, 720)))
    say(project((0.0, -5.0, 10.0), pos, look, o, (1280, 720)) is None,
        "a point BEHIND the cam never projects (no mirrored tags)")
    say(abs(project((0.0, 20.0, 5.0), pos, look, o, (1280, 720))[0]
              - 640) < 1e-6, "the look-at point projects dead-center")
    say(project((10.0, 20.0, 5.0), pos, look, o, (1280, 720))[0] > 640,
        "a point to the RIGHT of the view projects right of center")
    say(project((0.0, 20.0, 15.0), pos, look, o, (1280, 720))[1] < 360,
        "a point ABOVE the view axis projects ABOVE center (py grows down)")

    # ---- HUD text laws
    hud = hud_texts(
        t=140.0, t_end=400.0, run_label="x1_adaptive_live_v2_cut",
        engine_note="Rule-Based Baseline (deterministic python — no LLM,"
                    " no RL)",
        objective="objective: confirm crash_w | confirm_required=2",
        status="status: running at t=140.0 of 400", net="net: 3 links up",
        tasks=[{"t_issue": 92.0, "issuer": "uav", "hand": "rover_a",
                "site": "crash_w", "mid": "m1", "delivered_at": None,
                "answered_at": None, "answer_yes": None, "work": None,
                "track_rows": [{"chosen": "task_timed_out:rover_a:crash_w"}]}],
        events_by_t=[{"t": 132.0, "kind": "task_issued",
                      "text": "task:rover_b:crash_w"}])
    say("PLAYBACK" in hud["top"][0] and "Rule-Based" in hud["top"][0],
        "HUD row 1 carries the PLAYBACK honesty AND the engine")
    say(len(hud["top"][0]) <= HUD_HONESTY_COLS
        and all(len(r) <= HUD_MAX_COLS for r in hud["top"][1:]
                + hud["band"]),
        "every HUD row fits ITS width law (row 1 wider but bounded; "
        "the burn wraps anything left — no off-edge honesty line)")
    say("TIMED OUT" in hud["top"][2],
        "the tasking failure reads as TIMED OUT from the chain rows")
    say(hud["band"][0].startswith("t=132"),
        "the newest recorded event rides the bottom band, verbatim")
    # ROUND FOUR band law, pinned BOTH directions (the author's item
    # 6 removed the running filler; the phantom startswith made the
    # terminal line unreachable — one tooth per direction now, and
    # EXACT, not "X in string"):
    say(len(hud["band"]) == 1 and hud["band"][-1].startswith("t=132")
        and all("still running" not in r for r in hud["top"]
                + hud["band"]),
        "a STILL-RUNNING ledger prints its two newest events and NO "
        "status row — the '(mission still running at this frame)' "
        "filler said row 2's t twice and is gone; no premature "
        "outcome claim either way")
    hud2 = hud_texts(140.0, 400.0, "r", "e", "o", "status: SUCCESS "
                     "(goal_met @ 310.0 s)", "n", [], [])
    say(hud2["band"] == ["status: SUCCESS (goal_met @ 310.0 s)"],
        "a TERMINAL ledger prints its outcome line EXACTLY — the "
        "round-three branch could never reach this line (its "
        "startswith('SUCCESS') test ran against replay_law's real "
        "'status: SUCCESS' spelling, so every SUCCESS frame got the "
        "contradicting 'still running' filler appended; a loose "
        "'SUCCESS in band[-1]' tooth hid that — exact equality is "
        "the fix)")
    hud3 = hud_texts(140.0, 400.0, "r", "e", "o", "status: FAILED "
                     "(t_end @ 400.0 s)", "n", [], [])
    say(hud3["band"] == ["status: FAILED (t_end @ 400.0 s)"],
        "FAILED matches the terminal law too (the other two "
        "spellings ride the same prefix-strip, not three separate "
        "if-arms)")
    say(objective_short("objective: confirm crash_w "
                        "| confirm_required=2") == "confirm crash_w"
        and objective_short("objective: locate_and_confirm_crash at "
                            "crash_w | confirm_required=2 "
                            "(verification POLICY the run uses)")
        == "locate_and_confirm_crash at crash_w",
        "objective_short SELECTS clauses on the ledger's own ' | ' "
        "delimiter (real v2_cut spelling from a probe, cited): goal "
        "clause kept whole, confirm_required POLICY clause dropped "
        "from the HUD — the full line still rides the audited "
        "events.jsonl caption; and 'goal:' in row 2 of the fixture "
        "hud above shows the label change")
    say("goal: confirm crash_w" in hud["top"][1]
        and "confirm_required" not in hud["top"][1]
        and all("…" not in r for r in hud["top"] + hud["band"]),
        "the fixture rows carry NO ellipsis and NO dropped-clause "
        "debris — concision happens BEFORE the fit needs to clip, "
        "not by chopping mid-word at column 86 like the 15:51 "
        "pixels ('... at crash…', '... last msg…')")
    _nf, _nm = net_short("net: links c2-rover_b, rover_b-uav | last "
                         "msg: none (non-HELLO) by t")
    say(_nf == "net: 2 links | last msg: none (non-HELLO) by t"
        and _nm == "net: last msg: none (non-HELLO) by t"
        and net_short("net: 3 links up")
        == ("net: 3 links up", "net: 3 links up"),
        "net_short ladder: links COUNTED with the newest message "
        "first, message-only compact, and an unparseable net string "
        "falls back VERBATIM both levels (parse-or-verbatim, never "
        "parse-or-guess)")
    say(task_desc([]).startswith("no task row"),
        "no task row -> honest fallback, never a blank or a guess")
    # row 3's THIRD rung (the 15:51 t=112/205 pixels clipped HERE —
    # "…ORDER…" and "…ANSWER rover_b->…" — with the real task width
    # even net_min overflowed, so the net clause leaves whole):
    _wide_net = ("net: links c2-rover_b, rover_b-uav, c2-uav, "
                 "rover_a-uav, rover_b-uav2 | last msg: ORDER "
                 "rover_a->uav carry payload to crash_w now")
    hud4 = hud_texts(112.0, 400.0, "r", "e",
                     "objective: x", "status: running", _wide_net,
                     [{"t_issue": 92.0, "issuer": "uav",
                       "hand": "rover_a", "site": "crash_w",
                       "mid": "m1", "delivered_at": 100.0,
                       "answered_at": None, "answer_yes": None,
                       "work": None, "track_rows": []}], [])
    say(hud4["top"][2] == "task: uav -> rover_a @ crash_w: "
        "delivered, no answer on record"
        and not hud4["top"][2].endswith("…")
        and "net:" not in hud4["top"][2],
        "row 3's third rung drops the AUXILIARY net clause whole — "
        "never the mission task, never a chopped '… ORDER' — the "
        "net facts still ride the audited caption; the ladder is "
        "full -> compact -> task-only, all whole rows")
    # the band ladder (whole -> first clause -> t+kind), pinned in
    # order so no band row can EVER reach an ellipsis:
    hud5 = hud_texts(5.0, 400.0, "r", "e", "o", "status: running",
                     "n", [],
                     [{"t": 5.0, "kind": "partition",
                       "text": "partition ['a', 'b'] | plus a second "
                               "clause long enough " * 4},
                      {"t": 5.5, "kind": "fault",
                       "text": "GROUND TRUTH uplink_cut c2-uav at t"
                               " until t plus more prose that keeps "
                               "going on and on past eighty-six cols"}])
    say(hud5["band"][0] == "t=5  partition: partition ['a', 'b']"
        and hud5["band"][1] == "t=5.5  fault:",
        "band rows ladder the same way: whole text, else the FIRST "
        "clause on the ledger's own delimiter, else t + kind alone — "
        "'which moment, which kind' survives, a mid-clause cut never "
        "does; zero ellipses are reachable in this function by "
        "construction")
    say(all("…" not in r for r in hud4["top"][1:] + hud4["band"]
            + hud5["top"][1:] + hud5["band"]),
        "no HUD row at the second-and-below widths can carry an "
        "ellipsis ANYMORE — the widths were chosen so concision "
        "happens BEFORE _fit must clip (row 1 keeps its honesty "
        "budget and its own last-resort marker)")

    # ---- THE PIXEL PASS (PRESENT-1's teeth): burn onto a synthetic
    # frame and READ the pixels — the honesty line must be IN the
    # image, and the frame CENTER must stay clear.
    import numpy as np
    from PIL import Image
    im = Image.fromarray(np.full((720, 1280, 3), 90, dtype=np.uint8))
    burn_hud(im, hud)
    a = np.asarray(im)
    strip = a[0:120]                      # the top strip area
    say(strip.min() < 60 and strip.max() > 180,
        "the top strip shows BOTH a darkened band AND bright glyph ink "
        "(a label claimed in code but absent from pixels is PRESENT-1)")
    center = a[300:430, 300:980]
    say(int(np.abs(center.astype(int) - 90).max()) == 0,
        "the frame CENTER is pixel-for-pixel UNTOUCHED by the HUD "
        "(text belongs at the edges — the author's readability law)")
    band = a[720 - 150:720]
    say(band.min() < 60 and band.max() > 140,
        "the bottom event band is in the pixels too")
    im2 = Image.fromarray(np.full((720, 1280, 3), 90, dtype=np.uint8))
    draw_tags(im2, [(640, 360, "rover_b", (0.9, 0.75, 0.2)),
                    (1400, 10, "off-frame", (0.2, 0.7, 0.9))])
    a2 = np.asarray(im2)
    ink = int((np.abs(a2[330:358, 560:720].astype(int) - 90) > 40).sum())
    say(ink > 300, "a name tag draws visible glyph ink at its projected "
                   "position")
    say(int(np.abs(a2[:, 1100:].astype(int) - 90).max()) == 0,
        "draw_tags draws NOTHING where no tag was projected")
    # ROUND THREE pixel teeth #1 — "make the HUD smaller" is a SIZE
    # law, so its teeth are the burned strip's MEASURED height: the
    # 41b top strip for 3 rows at 1280 px was 3*(max(15,1280//60)+6)
    # + 2*8 = 97 px of paint; the round-three strip must be strictly
    # shorter (and still present — an empty strip would "shrink" too,
    # which is the PRESENT-1 trap: shrink-to-nothing is not the law).
    top_h, bright_run = 0, 0
    for rr in range(a.shape[0]):
        dark = (a[rr, :300].astype(int) < 70).mean() > 0.5
        if dark:
            top_h, bright_run = rr, 0
        else:
            bright_run += 1
            if bright_run >= 6 and top_h > 0:
                break
    top_h += 1
    old_h = 3 * (max(15, 1280 // 60) + 6) + 2 * 8
    say(0 < top_h < old_h - 10,
        f"the burned top strip measures {top_h + 1} px — SMALLER "
        f"than 41b's {old_h} (measured IN pixels: the review asked "
        "for less paint, and shrink-to-nothing would also 'pass' — "
        "so the strip's ink teeth above stay required)")
    # ROUND THREE pixel teeth #2 — the CLIPPED-LABEL guard: a tag 6 px
    # under the top edge must read BELOW its dot (the 41b law placed
    # it above, off-frame, PIL clipped silently — the author's
    # "clipped labels" complaint, caught in pixels not prose).
    im3 = Image.fromarray(np.full((720, 1280, 3), 90, dtype=np.uint8))
    draw_tags(im3, [(640, 6, "rover_b", (0.9, 0.75, 0.2))])
    a3 = np.asarray(im3)
    below = int((np.abs(a3[14:36, 540:780].astype(int) - 90)
                 > 40).sum())
    above_clean = int(np.abs(a3[0:5, 480:600].astype(int) - 90).max())
    say(below > 300 and above_clean == 0,
        "top-edge tag: ink BELOW the dot (guard engaged), NOTHING "
        "painted above — a label clipped off-frame never existed")

    # ---- ASSET 8W: the hover-follow minimal HUD (the author named
    # the text budget: controller, robot name, simulated time).
    h = hover_hud(43.2, 300.0, "rover_a", "rule_based (python rules)")
    say(len(h["top"]) == 3 and not h["band"]
        and h["top"][0].startswith("PLAYBACK") and "rover_a" in h["top"][1]
        and "43.2" in h["top"][2],
        "hover_hud: EXACTLY controller + robot + sim time (+ the "
        "never-absent PLAYBACK honesty row), empty band — minimal "
        "text is a LAW, not a font-size opinion")
    say(all(len(r) <= HUD_HONESTY_COLS for r in h["top"]),
        "hover_hud rows fit the no-clip width ladder like hud_texts "
        "(a clipped row is text the viewer never sees)")

    bad = [m for c, m in ok if not c]
    print(("CINE_LAW_SELFCHECK_OK (%d)" % len(ok)) if not bad
          else "CINE_LAW_SELFCHECK_FAILED:")
    for m in bad:
        print("  FAIL:", m)
    for c, m in ok:
        print(("  ok  " if c else "  XX  ") + m)
    return 0 if not bad else 1


if __name__ == "__main__":
    import sys
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    print("cine law: run with --self-check (CPU), or import from "
          "isaac/visual_playback.py --cine")
    sys.exit(0)
