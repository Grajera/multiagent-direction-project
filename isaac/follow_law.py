"""isaac/follow_law.py — ASSET 8W (author brief 2026-12-06): the
HOVER-FOLLOW continuous camera law, pure python (stdlib only), CPU.

the author's verdict on the 8V side-by-side video: "The footage is
jittery, the camera cuts are confusing, and the robots are too small."
This law answers the camera half: ONE camera, ONE subject, ONE
continuous path — no segment plan, no cuts, no event-derived
storytelling. The brief's requirements map to exact laws:

  * "hovering above and behind, continuously tracking": every tick
    places the lens by the SAME candidate family the shipped 8N
    close-up law uses (diag_law._candidate_pos: polar standoff +
    terrain-lift law), standing on the SUBJECT's own nominal box
    (diag_law.nominal_box — the same paint-law footprint the --cine
    camera frames, yaw-rotated), at the author-approved follow
    elevation (diag_law.CLOSE_ELEV_DEG["follow"]).
  * "position and orientation change smoothly": the camera's AIM
    rides an EMA of the sampled centers and its BEARING base rides
    an EMA of the recorded MOTION direction (raw per-row yaw is not
    used after the first tick — a parked-then-walking rover's row
    yaw jitters, the rejected footage proved what per-frame bearings
    do); the candidate ladder is ordered SMALL-FIRST around that
    base, AND the previous tick's OWN winning (distance multiplier,
    elevation offset) leads every later tick's walk — the follow
    band is narrow (26-42%), and a first draft that seeded the
    distance from the previous HORIZONTAL standoff (not the slant
    multiplier the band actually constrains) made the walk drift to
    a different passing (md, elev) each tick: measured 5 m camera
    steps against 0.65 m subject steps. Carrying the winner's own
    state is what makes continuity a LAW, not a hope (self-caught
    by this module's own smoothing tooth at its first run).
  * "sample the recorded positions on a fixed simulated-time grid,
    do not invent robot movement": the caller passes the 8T grid
    (cine_law.cine_grid_times) and a pose_at callable (replay_law
    nearest-row). THIS law queries pose_at at exactly the grid times
    — never between them — and never moves a robot: the smoothing
    moves the CAMERA, and every certification check runs against the
    REAL recorded subject box at that t, not the smoothed one.
  * "use the existing terrain and vegetation visibility checks":
    per candidate the EXACT six-check set of diag_law.place_closeup
    runs — frustum (project_bbox_px), clip (clip_ok), framing band
    (framing_ok at band_for("follow") — the 8N medium-distance law
    that fixes "robots too small"), centered (centered_ok), lens
    position (cam_clear_ok: never inside a scanned blocker or the
    subject's own shape) and the 9-ray corridor (rayset_clear over
    the stage scan — trees included via instance proxies — plus the
    src/world.py height field sampled at 2 m). NO mirrored math: the
    same functions, called.
  * "if no usable continuous camera path exists because of the
    trees, report that explicitly": hover_track returns (rows,
    fails). A tick with NO full-pass candidate appends the failed
    check names + the rayset's actual blocker paths. The CALLER
    refuses the whole recording on ANY fail — the follow mode has NO
    wide fallback (the wide fallback is the event-cut law; silently
    zooming out is exactly the "distant overview" the brief forbids).
  * the standoff is aperture-SOLVED once at the interval start and
    then carried for continuity (each later tick's walk LEADS with
    the previous tick's own winning (md, elev) state) — d0 comes
    from diag_law.solve_d0,
    factored out of place_closeup so ONE pinhole law feeds both ends
    (the one-law-N-measurements law of this repo).

determinism: pure python, fixed ladder order, EMA constants are
module data. Same rows + same scan + same terrain -> same track, at
the window, in tools/e8w_certify.py, and in tests/test_e8w_follow.py.

run `python3 -I isaac/follow_law.py --self-check` — stdlib only, no
pxr, no GPU: clean walk, tree-wall swing, full-enclosure REFUSAL,
determinism, and the smoothing teeth.
"""
from __future__ import annotations

import math

try:
    import diag_law
except ImportError:                                  # script run from
    import os                                        # repo root or
    import sys                                       # tools/: add the
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import diag_law

# ------------------------------------------------------------- the law
# PRESENTATION constants — no ledger holds a camera (same statement
# cine_law makes about its numbers). Everything here orders or smooths
# a SEARCH; what a candidate must PASS is diag_law's shipped checks,
# never a follow-mode variant of them.

HOVER_ELEV_DEG = None        # None = the shipped 8N follow elevation
                             # law, diag_law.CLOSE_ELEV_DEG["follow"]
                             # (30 deg): "moderately elevated, oblique
                             # angle showing the robot, ground, and
                             # surrounding environment" is that
                             # author-approved angle — NOT a new one.
ELEV_LADDER = (0.0, -7.0, 9.0, -14.0)   # deg offsets off the base
                                        # elevation; 0 = keep flying
                                        # the same angle (continuity
                                        # first, like az and d).
AZ_LADDER = (0.0, 10.0, -10.0, 20.0, -20.0, 34.0, -34.0, 50.0, -50.0,
             70.0, -70.0, 95.0, -95.0, 125.0, -125.0, 155.0, -155.0,
             180.0)
#   bearing offsets around the smoothed motion-bearing base. This is
#   the CONTINUITY ladder: small offsets first, so the lens keeps its
#   side and swings by whole reported steps only when a clear corridor
#   needs it. It is NOT diag_law.AZ_CANDS (that ladder's job is
#   sun-side event-cut placement; the follow law's job is "never jump
#   between viewpoints", requirement 4).
D_LADDER = (1.0, 0.88, 1.15, 0.75, 1.32, 1.55)
#   multipliers of the aperture-solved d0 (SLANT — what the framing
#   band actually constrains through depth); the per-tick walk leads
#   with the PREVIOUS tick's OWN winning multiplier, the rest ordered
#   by nearness to it (continuity), never re-anchored to 1.0.
SMOOTH_POS_GAIN = 0.5        # EMA gain of the camera aim center per
                             # grid tick (camera-side only; the robot
                             # rides its rows).
SMOOTH_HEAD_GAIN = 0.35      # EMA gain of the motion bearing.
STATIONARY_M = 0.03          # per-tick displacement under this holds
                             # the bearing (a parked rover's rows
                             # jitter at cm scale; holding the last
                             # real direction is what stops the
                             # "jittery" the author named).
CLIP_NEAR, CLIP_FAR = 0.5, 2.0e4     # the follow camera prim's own
                                     # clipping range — the pair the
                                     # --cine camera is given; clip_ok
                                     # checks candidates against THESE.


def _compact_px(px):
    return {"maxdim_frac": round(px["maxdim_frac"], 4),
            "onframe_frac": round(px["onframe_frac"], 4),
            "depth_min": (None if px["depth_min"] is None
                          else round(px["depth_min"], 3)),
            "depth_max": (None if px["depth_max"] is None
                          else round(px["depth_max"], 3)),
            "corners_behind": px["corners_behind"]}


def _compact_vis(vis):
    if vis is None:
        return None
    return {"ok": bool(vis["ok"]), "rays": vis["rays"],
            "buried": vis["buried"], "terrain_hits": vis["terrain_hits"],
            "tested": vis["tested"], "hits": list(vis["hits"])[:6]}


def hover_track(agent, pose_at, kind, grid_ts, optics, res,
                ground=None, blockers=None,
                near=CLIP_NEAR, far=CLIP_FAR):
    """ONE continuous hover-follow placement pass over grid_ts.

    agent      — the followed agent name (pose_at queries are exactly
                 (agent, t) for t in grid_ts — never invented samples).
    pose_at    — callable (agent, t) -> (x, y, z, yaw_deg, mode, wh)
                 (the caller passes replay_law.Mission.pose_at: the
                 nearest RECORDED row, no interpolation).
    kind       — diag_law.body_kind(...) of that agent (its paint-law
                 footprint key, same as the --cine camera frames).
    grid_ts    — the fixed sim-time grid (cine_law.cine_grid_times).
    optics/res — (focal_mm, apw_h, apw_v) + (w, h) EXACTLY as the
                 camera prim the session builds.
    ground     — callable (x, y) -> z (the scenario's OWN World, via
                 the manifest loader mirror; None stamps the skip).
    blockers   — the stage-scan rows [{path, lo, hi}] (trees via
                 instance proxies). None stamps the skip, exactly as
                 place_closeup does; a CALLER that needs a visibility
                 CERT (the session, e8w_certify) must pass the set.
    -> (rows, fails):
       rows[i] = {"t", "pose", "box", "sm_center", "heading_deg",
                  "pos", "look", "az_deg", "az_off_deg", "dh_m",
                  "elev_deg", "md", "elev_off", "lift_m", "px",
                  "checks", "failed", "visibility"}  — every row's
                  failed == [] (only full passes become rows;
                  md/elev_off are the carried continuity state).
       fails[i] = {"t", "reason"?, "failed", "best_pos", "az_deg",
                   "dh_m", "elev_deg", "px", "visibility", "checks"}
                   — the best PARTIAL at a tick with no full pass:
                   failed names + the rayset's blocker paths. The
                   caller REFUSES on any fail; this law never quietly
                   degrades (no wide fallback lives here).
    Deterministic: fixed ladders, fixed EMA, no dict-order dependence.
    """
    focal, apw_h, apw_v = optics
    optics3 = (float(focal), float(apw_h), float(apw_v))
    f_lo, f_hi, _f_target = diag_law.band_for("follow")
    elev0 = (HOVER_ELEV_DEG if HOVER_ELEV_DEG is not None
             else diag_law.CLOSE_ELEV_DEG["follow"])
    rows, fails = [], []
    sm = None                # smoothed aim center [x, y] (+ z per tick)
    heading = None           # smoothed motion unit vector
    raw_prev = None          # previous tick's ACTUAL box center (xy)
    d0 = None                # aperture-solved standoff (solved once)
    prev_md = None           # previous tick's WINNING slant multiplier
    prev_el = None           # previous tick's winning elev offset
    for t in grid_ts:
        p = pose_at(agent, t)
        if p is None:
            fails.append({"t": t, "failed": ["no_recorded_pose"],
                          "reason": ("pose_at returned no row at "
                                     f"t={t:g} — the interval leaves "
                                     "this agent's positions rows")})
            continue
        bx = diag_law.nominal_box(p, kind)
        lo, hi = bx
        center = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
        corners = diag_law.aabb_corners(lo, hi)
        pts = [center] + corners
        if sm is None:
            # first tick: seeded exactly like the shipped follow law —
            # behind the agent on its OWN derived yaw, standoff solved
            # by the shared pinhole law (diag_law.solve_d0).
            base_az = p[3] + 180.0
            sm = [center[0], center[1]]
            heading = (math.cos(math.radians(p[3])),
                       math.sin(math.radians(p[3])))
            d0 = diag_law.solve_d0(center, bx, base_az, optics3, res,
                                   "follow")
        else:
            dx = center[0] - raw_prev[0]
            dy = center[1] - raw_prev[1]
            mv = math.hypot(dx, dy)
            if mv >= STATIONARY_M:            # real motion updates
                ux, uy = dx / mv, dy / mv     # the bearing (EMA);
                hx = ((1.0 - SMOOTH_HEAD_GAIN) * heading[0]
                      + SMOOTH_HEAD_GAIN * ux)
                hy = ((1.0 - SMOOTH_HEAD_GAIN) * heading[1]
                      + SMOOTH_HEAD_GAIN * uy)
                hn = math.hypot(hx, hy) or 1.0
                heading = (hx / hn, hy / hn)
            for k in range(2):                # camera aim follows the
                sm[k] = ((1.0 - SMOOTH_POS_GAIN) * sm[k]
                         + SMOOTH_POS_GAIN * center[k])
            base_az = (math.degrees(math.atan2(heading[1], heading[0]))
                       + 180.0)               # hover ABOVE AND BEHIND
                                              # the smoothed motion
                                              # direction
        raw_prev = (center[0], center[1])
        cz = (lo[2] + hi[2]) / 2.0
        # per-tick walk: the PREVIOUS tick's own winning (md, elev)
        # state leads (continuity — the band is narrow and a walk
        # re-anchored to 1.0 every tick drifts to a different passing
        # state, which measured as 5 m camera steps), the ladders
        # then ordered by nearness to it.
        if prev_md is not None:
            dm = [prev_md] + sorted(
                D_LADDER, key=lambda m: (abs(m - prev_md),
                                         D_LADDER.index(m)))
            eloffs = ([prev_el] + sorted(
                ELEV_LADDER, key=lambda e: (abs(e - prev_el),
                                            ELEV_LADDER.index(e)))
                      if prev_el is not None else list(ELEV_LADDER))
        else:
            dm, eloffs = list(D_LADDER), list(ELEV_LADDER)
        best, best_key = None, None
        winner = None
        for ai, ao in enumerate(AZ_LADDER):
            az = base_az + ao
            for mi, md in enumerate(dm):
                for ei, ed in enumerate(eloffs):
                    elev = elev0 + ed
                    dh = d0 * md * math.cos(math.radians(elev))
                    pos, lift = diag_law._candidate_pos(
                        sm[0], sm[1], cz, az, dh, elev, ground)
                    look = (sm[0], sm[1], cz)
                    px = diag_law.project_bbox_px(corners, pos, look,
                                                  optics3, res)
                    checks = {
                        "frustum": bool(px["frustum_ok"]),
                        "clip": bool(diag_law.clip_ok(px, near, far)),
                        "framing": bool(diag_law.framing_ok(px, res,
                                                            f_lo,
                                                            f_hi)),
                        "centered": bool(diag_law.centered_ok(px, res)),
                        # the 8N lens-position law: never inside a
                        # scanned blocker (trees, roofs) nor the
                        # subject's own shape:
                        "cam_clear": bool(diag_law.cam_clear_ok(
                            pos, bx, blockers)),
                    }
                    vis = (diag_law.rayset_clear(pos, pts, blockers,
                                                 lo, hi, ground)
                           if blockers is not None else None)
                    checks["visibility"] = (vis["ok"]
                                            if vis is not None else True)
                    failed = sorted(k for k, v in checks.items()
                                    if not v)
                    cand = {"t": t,
                            "pose": [p[0], p[1], p[2], p[3],
                                     p[4] if len(p) > 4 else None],
                            "box": [list(lo), list(hi)],
                            "sm_center": [sm[0], sm[1], cz],
                            "heading_deg": (math.degrees(
                                math.atan2(heading[1], heading[0]))),
                            "pos": [pos[0], pos[1], pos[2]],
                            "look": [look[0], look[1], look[2]],
                            "az_deg": az, "az_off_deg": ao,
                            "dh_m": dh, "elev_deg": elev,
                            "md": md, "elev_off": ed,
                            "lift_m": lift,
                            "px": _compact_px(px), "checks": checks,
                            "failed": failed, "visibility":
                            _compact_vis(vis)}
                    if not failed:
                        winner = cand
                        break
                    key = (len(failed), ai, mi, ei)
                    if best is None or key < best_key:
                        best, best_key = cand, key
                if winner:
                    break
            if winner:
                break
        if winner is not None:
            # continuity carry: the NEXT tick's walk LEADS with this
            # tick's own winning (md, elev) state — the horizontal
            # dh is the outcome, not the knob (it mixes the cos(elev)
            # and would seed the ladder at the wrong slant).
            prev_md = winner["md"]
            prev_el = winner["elev_off"]
            rows.append(winner)
        else:
            best = best or {}
            fails.append({"t": t,
                          "failed": best.get("failed", ["no_candidate"]),
                          "best_pos": best.get("pos"),
                          "az_deg": best.get("az_deg"),
                          "dh_m": best.get("dh_m"),
                          "elev_deg": best.get("elev_deg"),
                          "px": best.get("px"),
                          "checks": best.get("checks"),
                          "visibility": best.get("visibility")})
    return rows, fails


def track_stats(rows):
    """honest summary numbers for the session/cert prints (computed,
    never quoted from prose)."""
    if not rows:
        return {"n": 0, "frac_min": None, "frac_max": None,
                "dh_min": None, "dh_max": None, "az_step_max": 0.0,
                "cam_step_max": 0.0}
    fr = [r["px"]["maxdim_frac"] for r in rows]
    dh = [r["dh_m"] for r in rows]
    azs = []
    for r in rows:
        a = r["az_deg"] % 360.0
        azs.append(a if a <= 180.0 else a - 360.0)
    step_az = max((abs(azs[i] - azs[i - 1]) for i in range(1, len(azs))),
                  default=0.0)
    step_c = max((math.dist(rows[i]["pos"], rows[i - 1]["pos"])
                  for i in range(1, len(rows))), default=0.0)
    return {"n": len(rows), "frac_min": round(min(fr), 4),
            "frac_max": round(max(fr), 4),
            "dh_min": round(min(dh), 3), "dh_max": round(max(dh), 3),
            "az_step_max": round(step_az, 2),
            "cam_step_max": round(step_c, 3)}


# ------------------------------------------------------------- self-check
def _self_check() -> int:
    ok, bad = [], []

    def say(c, m):
        (ok if c else bad).append(m)
        print(("  ok   " if c else "  FAIL ") + m)

    import json
    OPT = (30.0, 36.0, 20.25)          # focal/aperture family the cine
    RES = (1280, 720)                  # follow cam uses (square v here
                                       # is fine: laws read the tuple)
    G0 = lambda x, y: 0.0              # flat ground fixture
    # pose_at callables take (agent, t) — the replay_law.Mission.pose_at
    # shape the window passes; the fixtures wear it too, so the
    # self-check exercises the EXACT call signature, not a convenient
    # one (this was a real signature bug in the fixtures, self-caught
    # at first run: hover_track calls pose_at(agent, t) and the first
    # draft's lambdas took only t).
    walk = lambda ag, t: (0.6 * t, 0.0, 0.0, 0.0, "drive", None)
    grid = [i * 0.25 for i in range(9)]

    # (1) clean walk, no scenery: every tick FULL-pass, in the follow
    # band, camera BEHIND (-X side, az ~180), no refusal.
    r1, f1 = hover_track("a", walk, "ground_push", grid, OPT, RES,
                         ground=G0, blockers=[])
    say(not f1 and len(r1) == len(grid),
        "clean walk: every grid tick finds a full-pass hover candidate")
    say(all(r["failed"] == [] and
            0.26 - 1e-9 <= r["px"]["maxdim_frac"] <= 0.42 + 1e-9
            for r in r1),
        "every shipped frame sits in the 8N follow band (26-42% — the "
        "'robots too small' complaint cannot return in this mode)")
    say(all(r["pos"][0] < r["sm_center"][0] and
            abs(r["az_off_deg"]) < 1e-9 for r in r1),
        "unobstructed: the lens STAYS behind the smoothed motion "
        "bearing (az offset 0 every tick — no wandering)")
    say(all(r["pos"][2] >= G0(r["pos"][0], r["pos"][1])
            + diag_law.CAM_ABOVE_GROUND_M - 1e-9 for r in r1),
        "hover law: the lens sits CAM_ABOVE_GROUND_M above the terrain "
        "under IT (the shipped _candidate_pos lift, executed)")
    say(all(abs(r["look"][0] - r["sm_center"][0]) < 1e-12
            and abs(r["look"][1] - r["sm_center"][1]) < 1e-12
            for r in r1),
        "orientation rides the smoothed center: look == sm_center "
        "(pos and aim are the SAME smoothed state -> no camera jitter)")

    # (2) smoothness against row jitter: centers jitter +-0.25 m;
    # the camera's steps must be SMALLER than the subject's.
    def jit(ag, t):
        i = int(round(t * 4))          # grid step 0.25 -> i alternates
        jx = 0.25 if i % 2 else -0.25  # -> centers jitter +-0.25 m
        return (0.6 * t + jx, 0.0, 0.0, 0.0, "drive", None)
    r2, f2 = hover_track("a", jit, "ground_push", grid, OPT, RES,
                         ground=G0, blockers=[])
    jx = [jit(None, g)[0] for g in grid]
    jc = max(abs(jx[i] - jx[i - 1]) for i in range(1, len(jx)))
    cs = max(math.hypot(r2[i]["pos"][0] - r2[i - 1]["pos"][0],
                        r2[i]["pos"][1] - r2[i - 1]["pos"][1])
             for i in range(1, len(r2)))
    say(not f2 and cs < jc - 1e-6,
        "smoothing has teeth: with rows jittering +-0.25 m the camera "
        f"steps ({cs:.3f} m) stay SMALLER than the subject's own steps "
        f"({jc:.3f} m) — 'jittery' is answered by the EMA, not by hope")

    # (3) the tree wall: a trunk-to-canopy box row stands on the
    # behind side; the lens SWINGS (az_off != 0 near it) yet every
    # tick still full-passes — the existing rayset/cam_clear law does
    # the avoiding, this law only orders candidates.
    # the wall stands on the BEHIND side — exactly where the hover
    # lens lives (walks +X from 0, standoff ~11 m, so the lens sweeps
    # x ~ -11..-9.8):
    wall = [{"path": "/Tree/wall_01",
             "lo": [-13.0, -4.0, 0.0], "hi": [-9.0, 4.0, 25.0]}]
    r3, f3 = hover_track("a", walk, "ground_push", grid, OPT, RES,
                         ground=G0, blockers=wall)
    say(not f3 and len(r3) == len(grid),
        "tree wall: a usable continuous path still EXISTS every tick "
        "(rays re-ordered, not filmed through)")
    say(max(abs(r["az_off_deg"]) for r in r3) >= 34.0,
        "and the lens actually SWINGS around the blocker (az offset "
        "moves off 0) — avoidance visible in the ledger, not claimed")
    say(all(r["visibility"]["ok"] and not r["visibility"]["hits"]
            for r in r3),
        "every swung candidate's 9-ray corridor over the SCAN set is "
        "clear (the tree is IN the set: rayset_clear named rows, here "
        "zero hits remain)")

    # (4) the enclosure: canopy over the walk, walls around -> NO
    # clear hover anywhere. fails, LOUD, named — never a silent wide
    # fallback (requirement: report, don't retreat).
    box = [{"path": "/Tree/canopy", "lo": [-30.0, -30.0, 1.0],
            "hi": [40.0, 30.0, 30.0]}]
    r4, f4 = hover_track("a", walk, "ground_push", grid, OPT, RES,
                         ground=G0, blockers=box)
    say(not r4 and len(f4) == len(grid)
        and all("cam_clear" in x["failed"] or "visibility" in x["failed"]
                for x in f4),
        "enclosed by canopy: ZERO rows, EVERY tick failed, and the "
        "failure NAMES cam_clear/visibility (the caller refuses; this "
        "law contains no wide fallback to hide behind)")

    # (5) determinism: same inputs, byte-identical track (the window,
    # the cert and the pytest replay ONE law).
    rA, _ = hover_track("a", walk, "ground_push", grid, OPT, RES,
                        ground=G0, blockers=wall)
    rB, _ = hover_track("a", walk, "ground_push", grid, OPT, RES,
                        ground=G0, blockers=wall)
    say(json.dumps(rA, sort_keys=True) == json.dumps(rB, sort_keys=True),
        "two runs, identical rows — the cert/pytest/window replay the "
        "SAME placements")

    # (6) pose_at sees EXACTLY the grid (requirement 7: fixed
    # simulated-time grid, no invented samples).
    seen = []
    hover_track("a", lambda ag, tt: (seen.append(tt), walk(ag, tt))[1],
                "ground_push", grid, OPT, RES, ground=G0,
                blockers=[])
    say(seen == grid,
        "pose_at is queried at EXACTLY the grid times, in order — "
        "this law never samples between the recorded rows")

    # (7) refusal for a dead interval: no rows -> fails name it.
    r7, f7 = hover_track("a", lambda ag, tt: None, "ground_push",
                         grid, OPT, RES, ground=G0, blockers=[])
    say(not r7 and all(x["failed"] == ["no_recorded_pose"] for x in f7),
        "an interval outside the agent's rows fails LOUD "
        "(no_recorded_pose), never a frozen-robot movie")

    print(f"FOLLOW_LAW_CHECK_OK ({len(ok)}/{len(ok) + len(bad)})")
    return 1 if bad else 0


if __name__ == "__main__":
    import sys
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    print("usage: python3 -I isaac/follow_law.py --self-check")
    sys.exit(2)
