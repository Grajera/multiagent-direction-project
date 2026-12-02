"""isaac/diag_law.py — the DIAGNOSTIC-STILL law for entry 41c (the
author's brief of 2026-12-01, delivered after entry 41b's camera law was
written but BEFORE any new pixels exist).

the author's correction, from the brief:
  "Your Strata-backed session cannot visually inspect image pixels or
  video frames… Do not claim visual verification based on successful
  rendering, file existence, checksums, or metadata. Instead: 1.
  Generate five Isaac Sim diagnostic screenshots: full-scene overview,
  UAV close-up, camera rover close-up, push/pull rover close-up, and
  crash-site close-up. 2. Verify camera positions, orientation,
  targets, projection matrices, clipping planes, object bounding boxes,
  and viewport visibility programmatically. 3. Calculate projected
  object sizes in pixels. Verify that the intended subject occupies a
  meaningful portion of the frame rather than appearing as a tiny dot.
  4. Verify that the rendered robot assets exist and are associated
  with the intended simulation agents. 5. Save the screenshots and a
  labeled contact sheet to an accessible output directory. 6. Report
  the exact paths and the mechanical verification results. 7.
  Explicitly mark human visual inspection as PENDING. 8. Stop before
  generating another final video."

the honesty laws this module exists to keep:
  * NO PIXEL JUDGEMENT. This repo has no image encoder in-session
    (eyeball pass OWED since entry 35), so nothing here may claim a
    frame LOOKS good. The law measures instead: camera state read back
    from the stage against the law that placed it, the USD projection
    matrix cross-checked against the tag-projection law, real bounding
    boxes projected to PIXEL sizes against a minimum-subject law, a
    near/far clipping check, an analytic occlusion test against the
    manifest's own occluder boxes, and an asset<->agent association
    proof (the body prim exists, is material-bound, and its xform ops
    equal that agent's own positions.jsonl row at the shot t). Luma
    statistics ride as REPORTED numbers with no verdict attached.
  * THE SHOTS ARE LEDGER-DERIVED, not hand-picked. Every diagnostic
    shot is a STATE OF THE --cine REVIEW CAMERA at a time chosen from
    cine_law.segment_plan's own event-derived segments — the exact
    camera the final video will ride, frozen at the story beats
    (opening wide, comm-loss UAV follow, the dead-handed tasking
    rover, the working rover, the task site). No sixth invented shot,
    no re-aimed robot, no pose off the rows (the entry-14/41b laws
    stay whole). If the ledger never cuts to a requested subject, the
    shot reports REFUSED — never an invented moment.
  * THE REPORT IS RE-DERIVED, not hand-stamped. tools/e41_diag_report.py
    recomputes every number below from the ledgers + this law and
    compares it to what the session stored (the entry-41 auditor's
    lesson: an auditor's first honest target is its author's claims).
    meta/events rows keep the technical caption law byte-UNMOVED so
    tools/e41_hud_audit.py can run on the diag dir exactly as on a
    recording dir.
  * HUMAN INSPECTION IS PENDING, in the report, in the contact sheet
    and in the session's own print. The author uploads the stills to
    ChatGPT; the final video waits for that feedback (brief item 8 —
    NOTHING in entry 41c renders a final video; there is no --final
    flag to press).

run `python3 -I isaac/diag_law.py --self-check` — stdlib only, strata
up, no pxr, no GPU: the shot plan against the REAL v2_cut ledger, the
camera-law recomputation (which the in-session checks and the CPU
recheck both ride), projection/framing/clipping/occlusion math against
hand-checkable cases, and the REFUSE law when a ledger has no subject.
"""
from __future__ import annotations

import math

# the ONE optics law (entry 41b): the diagnostic projection is
# cine_law.project — the SAME math the burned name tags ride, so a
# projected bbox can never disagree with what the pixels show by a
# convention slip. diag_law runs wherever cine_law runs (stdlib only).
try:
    import cine_law
except ImportError:                                  # script run from
    import os                                         # repo root or
    import sys                                        # tools/: add the
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cine_law

# the author's five requested views (brief item 1) — these LABELS are
# what the report and contact sheet print, next to the ledger truth.
# the x1 fleet holds no "camera rover" vs "push/pull rover" CLASS (the
# scenario's own blocks: BOTH rovers carry a camera rig AND declare
# push_debris), so the two rover labels RIDE THE PLAN'S CUT ORDER —
# camera_rover = the FIRST ground-level cut the ledger opens,
# push_rover = the SECOND unique ground hand — and every shot row
# prints its own `why` (the ledger row behind the cut) plus the
# report's fleet-role table. On v2_cut that makes camera_rover the
# partition-surviving rover_b and push_rover the hand tasked through
# its DEAD radio (rover_a): the labels follow the rows, never lead
# them.
AUTHOR_LABELS = {
    "overview": "full-scene overview",
    "uav": "UAV close-up",
    "camera_rover": "camera rover close-up",
    "push_rover": "push/pull rover close-up",
    "crash_site": "crash-site close-up",
}
SHOT_ORDER = ("overview", "uav", "camera_rover", "push_rover",
              "crash_site")

# the minimum-subject law (brief item 3: "a meaningful portion of the
# frame rather than appearing as a tiny dot"). PRESENTATION law, not a
# ledger fact; stated here so the recheck re-derives the same verdict:
MIN_SUBJECT_MAXDIM_FRAC = 0.08    # the subject's projected bbox must
                                  # span >= 8% of the frame's LONGER
                                  # side (the v2_cut complaint was a
                                  # few-pixel marker in a 1280-px
                                  # frame: 12 px = 0.009 -> ~9x under
                                  # this law, which is the point)
CENTER_BAND_FRAC = 0.30           # follow/site subjects: the bbox
                                  # center must sit within the middle
                                  # 60% of frame (a subject parked at
                                  # the edge is a framing failure the
                                  # author would rightly reject)

# the diag dir under the run, mirroring the visual_recording layout so
# the entry-41 auditor's walk-up law locates the run dir unchanged:
DIAG_SUBDIR = "isaac/diag_shots"


# ------------------------------------------------- rendered-shot schema
# The check-field law (the author's 2026-12-01 23:17 --diag window,
# ROUND two). All eight CPU preflights passed, Strata came down,
# Isaac launched, the FIRST still RENDERED — then the per-shot summary
# died: the tally loop read the entry field by CONCATENATING
# ("assoc" + "_ok"), a key NO dict in the repo ever built; the schema
# name is association_ok. Initialization order was fine (the field is
# set before the tally); this is a schema mismatch — a name
# CONSTRUCTED at the call site that was never remembered (the
# phantom-API family's dict cousin) — and it lived in lines that run
# ONLY inside the GPU window, where no preflight had ever executed
# them (attempt one died before any render: line 2124 had NEVER run).
# The fix law, again the CINE_PARTS lesson: names as ONE DATA
# constant read by the builder, the tally, the verdict chain,
# write_report and tools/e41_diag_report.py; the verdict/tally half is
# pure arithmetic, so diag_law --self-check and tests/test_e41c_diag.py
# EXECUTE the exact crashed shape CPU-side — a preflight can only gate
# code that RUNS in the preflight (41c post-mortem, re-earned).
RENDERED_CHECK_KEYS = (("framing", "framing_ok"),
                       ("clip", "clip_ok"),
                       ("frustum", "frustum_ok"),
                       ("occlusion", "occlusion_ok"),
                       ("assoc", "association_ok"))


def missing_rendered_checks(entry):
    """Check fields a RENDERED shot entry should carry but does not —
    absent, or present-but-not-a-bool (the check itself crashed
    mid-shot). Callers NEVER default these to True: an absent or
    invalid check fails the verdict explicitly and is NAMED (brief
    items 4/5: no phantom-key=True patch, no hiding default). The
    joined phantom spelling is written nowhere in this repo's code —
    pins in visual_playback._self_check and tests/test_e41c_diag.py
    keep it out; even THIS docstring names it only split apart."""
    return [key for _, key in RENDERED_CHECK_KEYS
            if not isinstance(entry.get(key), bool)]


def rendered_verdict_ok(entry):
    """The whole-shot AND-chain — ONE chain for the window's verdict
    (_diag) AND the auditor's re-derivation (tools/e41_diag_report),
    so the two can never drift the way the 23:17 tally drifted on a
    name. Any missing/non-bool check field fails it; a None
    centered_ok (overview: not-applicable) does not."""
    return (not missing_rendered_checks(entry)
            and bool(entry["camera_pos_matches_law"])
            and bool(entry["optics_match_law"])
            and entry["orient_aims_target_deg"] < 0.5
            and entry["projection_matrix_agrees_px"] is not None
            and entry["projection_matrix_agrees_px"] <= 2.0
            and all(entry[key] for _, key in RENDERED_CHECK_KEYS)
            and (entry["centered_ok"] is not False))


def tally_rendered_checks(entry):
    """per-check tally increments for one rendered shot: True counts;
    False AND absent/non-bool do NOT — a check that never ran did not
    pass (the tally counts passes, so counting absent as anything
    would hide which check is broken on a mixed batch)."""
    return {name: (1 if entry.get(key) is True else 0)
            for name, key in RENDERED_CHECK_KEYS}


# ---------------------------------------------------------------- shots
def shot_plan(cine_plan, kinds, t0):
    """the FIVE diagnostic shots as STATES of the --cine review cam,
    derived from cine_law's own event plan (see module header). kinds =
    {agent: scenario fleet kind} — air = "uav". Returns one entry per
    REQUESTED shot (never fewer, never extra): rendered shots carry
    mode/subject/t/why; a shot the ledger cannot back carries
    refused=<why> and NO invented t.

    t choices, all ledger-tied: the opening WIDE rides the first wide
    segment's own t0 (the mission's first recorded row); a FOLLOW
    rides the MIDPOINT of its segment (pose_at nearest-row law at any
    t inside it, and the midpoint keeps pose AND camera inside the
    same segment the cut opened); the SITE shot rides the site
    segment's t0 — the work_started row's own instant (pile present,
    the edit that clears it has not happened yet)."""
    out = []
    segs = list(cine_plan)

    def seg_id(s):
        return (round(s["t0"], 3), s["mode"], s["subject"])

    wide = next((s for s in segs if s["mode"] == "wide"
                 and s["t0"] <= t0 + 1e-9), None) or \
        next((s for s in segs if s["mode"] == "wide"), None)
    if wide is None:
        out.append({"shot_id": "overview",
                    "author_label": AUTHOR_LABELS["overview"],
                    "refused": "the event plan holds no wide segment"})
    else:
        out.append({"shot_id": "overview",
                    "author_label": AUTHOR_LABELS["overview"],
                    "mode": "wide", "subject": None,
                    "t": max(t0, wide["t0"]),
                    "seg_t0": wide["t0"], "seg_t1": wide["t1"],
                    "seg": seg_id(wide), "why": wide["why"]})

    def follow_shot(s, sid):
        return {"shot_id": sid, "author_label": AUTHOR_LABELS[sid],
                "mode": "follow", "subject": s["subject"],
                "t": (s["t0"] + s["t1"]) / 2.0,
                "seg_t0": s["t0"], "seg_t1": s["t1"],
                "seg": seg_id(s), "why": s["why"]}

    grounds = []
    uav_seg = None
    for s in segs:
        if s["mode"] != "follow":
            continue
        who = s["subject"]
        if kinds.get(who) == "uav":
            if uav_seg is None and (s["t0"], who) not in \
                    [(g["seg_t0"], g["subject"]) for g in grounds]:
                uav_seg = s
        elif all(g["subject"] != who for g in grounds):
            grounds.append(s)
    if uav_seg is None:
        out.append({"shot_id": "uav", "author_label": AUTHOR_LABELS["uav"],
                    "refused": "no ledger row ever cuts the camera to a "
                               "uav-level follow — no invented shot"})
    else:
        out.append(follow_shot(uav_seg, "uav"))
    for i, sid in enumerate(("camera_rover", "push_rover")):
        if i < len(grounds):
            out.append(follow_shot(grounds[i], sid))
        else:
            out.append({"shot_id": sid,
                        "author_label": AUTHOR_LABELS[sid],
                        "refused": "the event plan cuts to "
                                   f"{len(grounds)} ground-level "
                                   "hand(s); the "
                                   f"{i + 1}-th requested hand has no "
                                   "segment behind it — no invented "
                                   "shot"})
    site = next((s for s in segs if s["mode"] == "site"), None)
    if site is None:
        out.append({"shot_id": "crash_site",
                    "author_label": AUTHOR_LABELS["crash_site"],
                    "refused": "the event plan holds no site segment"})
    else:
        out.append({"shot_id": "crash_site",
                    "author_label": AUTHOR_LABELS["crash_site"],
                    "mode": "site", "subject": site["subject"],
                    "t": site["t0"], "seg_t0": site["t0"],
                    "seg_t1": site["t1"], "seg": seg_id(site),
                    "why": site["why"]})
    return out


# -------------------------------------------------------- camera laws
def cluster_lists(mission):
    """every RECORDED x/y/z of every agent + every manifest marker —
    the SAME fit list the --cine WIDE camera rides (an exact copy of
    what _session assembles); the CPU recheck rides this to prove the
    stored wide camera against the ledgers."""
    ax, ay, az = [], [], []
    for rs in mission.pos.values():
        for r in rs:
            ax.append(r["x"])
            ay.append(r["y"])
            az.append(r["z"])
    for m in mission.man["markers"]:
        ax.append(m["pos"][0])
        ay.append(m["pos"][1])
        az.append(m["pos"][2])
    if not ax:
        ax = ay = az = [0.0]
    return ax, ay, az


def wide_fit(mission):
    """the WIDE camera law, recomputed: fit_wide over the cluster,
    wide_cam at the action's mid-z — the exact expression _session
    runs for --cine (the recheck compares the session's stored camera
    to THIS; a drift between the two would land as a numeric FAIL,
    not a silent difference)."""
    import cine_law
    ax, ay, az = cluster_lists(mission)
    mpts = [(m["pos"][0], m["pos"][1]) for m in mission.man["markers"]]
    wc, wr = cine_law.fit_wide(list(zip(ax, ay)) + mpts)
    return cine_law.wide_cam(wc, wr, (min(az) + max(az)) / 2.0)


def camera_for_shot(shot, mission, kinds, cine_res):
    """the law-recomputed (pos, look, focal, apw_h, apw_v) for one
    shot at ITS stored t — pose_at nearest-row law for follows, the
    manifest marker for sites, wide_fit for the overview. The
    in-session check compares what the stage OPS hold to this; the
    CPU recheck compares the stored report numbers to this. One
    camera law, three measurements."""
    import cine_law
    if "refused" in shot:
        return None
    t = shot["t"]
    if shot["mode"] == "follow":
        p = mission.pose_at(shot["subject"], t)
        if p is None:
            return None
        kind = "air" if kinds.get(shot["subject"]) == "uav" \
            else "ground"
        pos, look, (foc, aph) = cine_law.follow_cam(p, kind)
    elif shot["mode"] == "site":
        mk = next((m for m in mission.man["markers"]
                   if m["name"] == shot["subject"]), None)
        if mk is None:
            return None
        pos, look, (foc, aph) = cine_law.site_cam(mk["pos"])
    else:
        pos, look, (foc, aph) = wide_fit(mission)
    return pos, look, float(foc), float(aph), \
        cine_law.apw_v(float(aph), cine_res)


# ------------------------------------------------------------ framing
def aabb_corners(lo, hi):
    return [(x, y, z) for x in (lo[0], hi[0])
            for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


def project_bbox_px(corners, pos, look, optics, res):
    """project 8 world AABB corners through cine_law.project (the SAME
    law the name tags ride); -> bbox in px + depth stats + how many
    corners fell BEHIND the cam. A corner behind the cam is not a
    silent drop — frustum_ok False rides the report.

    frustum_ok (REDEFINED entry 41c, before any window ran): ALL
    corners in FRONT of the camera plane — the condition under which
    the clip check is even meaningful and RTX can draw the subject at
    all. It does NOT demand the projected box sit INSIDE the frame:
    the subject of a multi-object shot is the UNION AABB, whose
    corners are EMPTY SPACE (a correctly framed wide shot of several
    agents projects a union box wider than the frame while every real
    object sits comfortably inside it). 'Does it fit / is it parked
    at the edge' is framing_ok + centered_ok territory; the overflow
    fraction rides onframe_frac as REPORTED data (no verdict) — a law
    an honest wide shot must fail is a wrong law."""
    pxs, depths, behind = [], [], 0
    for c in corners:
        q = cine_law.project(c, pos, look, optics, res)
        if q is None:
            behind += 1
            continue
        pxs.append((q[0], q[1]))
        depths.append(q[2])
    if not pxs:
        return {"px_w": 0.0, "px_h": 0.0, "maxdim_frac": 0.0,
                "area_frac": 0.0, "bbox": None, "center": None,
                "depth_min": None, "depth_max": None,
                "corners_behind": behind, "frustum_ok": False,
                "onframe_frac": 0.0, "clip_span": None}
    xs = [p[0] for p in pxs]
    ys = [p[1] for p in pxs]
    bx = (min(xs), min(ys), max(xs), max(ys))
    w, h = bx[2] - bx[0], bx[3] - bx[1]
    frustum_ok = behind == 0
    ix = max(0.0, min(bx[2], res[0]) - max(bx[0], 0.0))
    iy = max(0.0, min(bx[3], res[1]) - max(bx[1], 0.0))
    onframe_frac = (ix * iy) / (w * h) if w > 0 and h > 0 else 0.0
    return {"px_w": w, "px_h": h,
            "maxdim_frac": max(w, h) / float(max(res)),
            "area_frac": (w * h) / float(res[0] * res[1]),
            "bbox": [round(v, 3) for v in bx],
            "center": [(bx[0] + bx[2]) / 2.0, (bx[1] + bx[3]) / 2.0],
            "depth_min": min(depths), "depth_max": max(depths),
            "corners_behind": behind, "frustum_ok": frustum_ok,
            "onframe_frac": onframe_frac,
            "clip_span": (min(depths), max(depths))}


def framing_ok(px, res, min_dim_frac=MIN_SUBJECT_MAXDIM_FRAC):
    """brief item 3's law: the intended subject must span
    min_dim_frac of the frame's LONGER side. Tiny-subject math is
    exactly what the author rejected on the 2026-12-01 mp4s (robots as
    a few pixels under a fixed overhead fit) — a number, not a taste."""
    if not px["bbox"]:
        return False
    return px["maxdim_frac"] >= min_dim_frac


def centered_ok(px, res, band=CENTER_BAND_FRAC):
    if not px["center"]:
        return False
    cx, cy = px["center"]
    return (abs(cx - res[0] / 2.0) <= res[0] * band
            and abs(cy - res[1] / 2.0) <= res[1] * band)


def clip_ok(px, near, far):
    """brief item 2's clipping-plane check: every projected corner's
    depth must live inside [near, far] (outside, RTX draws NOTHING —
    the subject silently vanishes at a clip, which no pixel count in a
    later still can tell you was geometry vs paint)."""
    if px["clip_span"] is None or px["corners_behind"]:
        return False
    lo, hi = px["clip_span"]
    return near - 1e-6 <= lo and hi <= far + 1e-6


# ---------------------------------------------------- occlusion (2-D-3-D)
def seg_hits_box(p0, p1, lo, hi, eps=1e-9):
    """Liang-Barsky slab test, segment vs axis-aligned box. The
    analytic half of 'viewport visibility': the manifest's occluder
    boxes (buildings, law rocks — the same geometry trap-4 swapped
    for evidence renders) against the cam->target segment. This tests
    the BOXED occluders the repo already certifies; the terrain height
    FIELD is NOT a box list, so terrain relief is a STATED LIMITATION
    of the analytic check, never a silent pass (the still itself is
    what the human/ChatGPT read covers)."""
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = p1[i] - p0[i]
        if abs(d) < 1e-12:
            if p0[i] < lo[i] - eps or p0[i] > hi[i] + eps:
                return False
        else:
            a = (lo[i] - eps - p0[i]) / d
            b = (hi[i] + eps - p0[i]) / d
            if a > b:
                a, b = b, a
            t0 = max(t0, a)
            t1 = min(t1, b)
            if t0 > t1:
                return False
    return t1 > eps and t0 < 1.0 - eps


def occlusion_test(cam_pos, target, occluders, exclude_i):
    """cam->target against every manifest occluder box not excluded.
    exclude_i: the occluder INDICES that are the shot's OWN subject
    content (at the crash-site shot the debris pile sits between cam
    and marker — that IS the mission's physical claim, so the pile is
    the subject, not a blocker; the report says so in prose). A hit
    outside the exclusions names the blocker prim: a follow cam
    staring at a building is the exact failure this diagnostic
    exists to catch, and the NAME plus the still give the reader the
    picture."""
    hits = []
    for o in occluders:
        if o.get("i") in exclude_i:
            continue
        if seg_hits_box(cam_pos, target, o["lo"], o["hi"]):
            hits.append(o.get("name") or f"occluder#{o.get('i')}")
    return {"tested": len(occluders), "excluded": sorted(exclude_i),
            "hits": hits, "ok": not hits,
            "limits": "boxed manifest occluders only; terrain height "
                      "field not modeled (stated, never a silent pass)"}


# ------------------------------------------------------------- report
def write_report(diag_dir, meta, shots):
    """report.json (machine truth: every shot, every check, every
    path, every sha) + report.md (the human-readable table the author
    uploads alongside) + the PENDING line in BOTH. The session never
    claims more than these numbers say."""
    diag_dir.mkdir(parents=True, exist_ok=True)
    (diag_dir / "report.json").write_text(
        __import__("json").dumps({"meta": meta, "shots": shots},
                                 indent=2))
    lines = ["# entry 41c — diagnostic stills: mechanical verification",
             "",
             f"- run: `{meta['run']}`  manifest digest "
             f"`{meta['manifest_digest'][:16]}…`  clean_exit: "
             f"`{meta['clean_exit']}`",
             f"- engine: {meta['decision_engine']}",
             f"- lighting: {meta['lighting']}",
             f"- laws: {', '.join(meta['law_files'])}  |  "
             f"min subject: {meta['min_subject_maxdim_frac']} of the "
             "frame long side  |  center band: "
             f"±{meta['center_band_frac']}",
             "- column meanings (the reader is a human/LLM with no "
             "repo access): px WxH = projected subject bbox (share "
             "of the frame's long side · share of that box sitting "
             "inside the frame); clip = every corner's depth inside "
             "the camera's near/far; frustum = EVERY bbox corner IN "
             "FRONT of the camera (renderable) — NOT 'fits inside "
             "the frame': a multi-object subject is a UNION AABB "
             "whose corners are empty space, so a correct wide shot "
             "can legitimately overrun; occlusion = cam->target "
             "segment vs the manifest's occluder boxes (terrain "
             "relief NOT modeled); luma mean = pixel brightness, "
             "NO verdict attached — dark-but-watchable is a human "
             "call, this row is why PENDING below is honest.",
             "",
             "| shot | author label | subject | t (s) | png | px WxH "
             "(long-side %) | clip | frustum | occlusion | assoc | "
             "framing | centered | luma mean |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in shots:
        if "refused" in s:
            lines.append(f"| {s['shot_id']} | {s['author_label']} | "
                         f"**REFUSED** | — | — | — | — | — | — | — | — "
                         f"| — | — |")
            continue
        def cell(s, key, na_is="\x00"):
            """The uploaded table NEVER crashes on a hole and NEVER
            defaults a check: the 23:17 shape — a check field never
            BUILT — renders MISSING (the state names itself, matching
            checks_missing in report.json) instead of a KeyError
            killing the whole report over one hole, and instead of
            an OK the entry never earned."""
            v = s.get(key, "\x00ABSENT")
            if v is na_is:
                return "—"
            if not isinstance(v, bool):
                return "MISSING"
            return "OK" if v else "FAIL"
        px = s["subject_px"]
        lines.append(
            f"| {s['shot_id']} | {s['author_label']} | {s['subject']} "
            f"| {s['t']:g} | `{s['png']}` | {px['px_w']:.0f}x"
            f"{px['px_h']:.0f} ({100 * px['maxdim_frac']:.1f}% · "
            f"on-frame {100 * px.get('onframe_frac', 1.0):.0f}%) | "
            f"{cell(s, 'clip_ok')} | "
            f"{cell(s, 'frustum_ok')} | "
            f"{cell(s, 'occlusion_ok')} | "
            f"{cell(s, 'association_ok')} | "
            f"{cell(s, 'framing_ok')} | "
            f"{cell(s, 'centered_ok', na_is=None)} | "
            f"{s['luma']['mean']:.1f} |")
    lines += ["", "refusals (ledger-backed, never an invented shot):"]
    for s in shots:
        if "refused" in s:
            lines.append(f"- `{s['shot_id']}` ({s['author_label']}): "
                         f"{s['refused']}")
    if not any("refused" in s for s in shots):
        lines.append("- none — all five requested views are "
                     "ledger-backed on this run")
    lines += ["", "**HUMAN VISUAL INSPECTION: PENDING** — this session "
              "has no image encoder; no claim here says any still "
              "LOOKS acceptable. The author uploads the PNGs + this "
              "table to ChatGPT; the final video waits for that "
              "feedback (brief item 8: no final-video render in entry "
              "41c).", ""]
    (diag_dir / "report.md").write_text("\n".join(lines))


# ------------------------------------------------------------- lint teeth
def lint_never_bound(src: str, func_names):
    """entry 41c static teeth, ONE law for both 41c tools. For each
    named function in src: names it LOADS that NOTHING in the file
    ever BINDS. --diag's first draft referenced len(tags) with no
    binding anywhere — a NameError that would have died at GPU time,
    at the line writing the evidence rows, past every preflight; the
    recheck tool then made the SAME mistake on itself (math). Both
    now ride this one lint. HONEST LIMIT: an over-approximation — a
    name bound in a scope the function cannot see still counts as
    bound; this proves "never bound ANYWHERE", not closure legality."""
    import ast
    import builtins
    tree = ast.parse(src)
    # module-level implicit names (not in dir(builtins)): __file__ is
    # exactly how these auditors read their own source for the pin
    # gates, so the lint must know it exists.
    bound = set(dir(builtins)) | {
        "__file__", "__name__", "__doc__", "__spec__", "__loader__",
        "__package__", "__builtins__", "__class__", "__debug__"}
    for nd in ast.walk(tree):
        if isinstance(nd, ast.Name) and isinstance(nd.ctx, ast.Store):
            bound.add(nd.id)
        elif isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)):
            bound.add(nd.name)
            aa = nd.args
            for a in aa.posonlyargs + aa.args + aa.kwonlyargs:
                bound.add(a.arg)
            if aa.vararg:
                bound.add(aa.vararg.arg)
            if aa.kwarg:
                bound.add(aa.kwarg.arg)
        elif isinstance(nd, ast.ClassDef):
            # a CLASS has a name but no args — the first union branch
            # (FunctionDef, ..., ClassDef) + nd.args AttributeError'd
            # the moment the lint met its first class (this tool's own
            # _Fail). Construct-don't-trust, AST edition.
            bound.add(nd.name)
        elif isinstance(nd, ast.Import):
            for al in nd.names:
                bound.add((al.asname or al.name).split(".")[0])
        elif isinstance(nd, ast.ImportFrom):
            for al in nd.names:
                bound.add(al.asname or al.name)
        elif isinstance(nd, ast.ExceptHandler) and nd.name:
            bound.add(nd.name)
        elif isinstance(nd, (ast.Global, ast.Nonlocal)):
            bound.update(nd.names)
    out = {}
    for fname in func_names:
        fns = [f for f in ast.walk(tree)
               if isinstance(f, ast.FunctionDef) and f.name == fname]
        if len(fns) != 1:
            out[fname] = [f"<defined {len(fns)} times — the lint "
                          "itself silently escaped>"]
            continue
        out[fname] = sorted({n.id for n in ast.walk(fns[0])
                             if isinstance(n, ast.Name)
                             and isinstance(n.ctx, ast.Load)
                             and n.id not in bound})
    return out


def illegal_path_segments(path):
    """THE SdfPath LAW the author's 2026-12-01 GPU window paid a whole
    Isaac session to teach (out/e41c_diag_window_20261201_215934/
    visual_diag.log): the 41b rotor names interpolated FLOATS into a
    prim path — f".../rotor_{sx}_{sy}" -> "rotor_-1.6_-1.6" — which is
    ILL-FORMED, so pxr SILENTLY collapses it to the EMPTY path and
    Define dies with 'Path must be an absolute path: <>' deep inside
    UsdStage::_IsValidPathForCreatingPrim. USD's rules, as this build
    enforces them (probed CPU-side on the installed pxr, no GPU):
      * a prim path is '/'-separated; each segment must be a legal
        identifier: start [A-Za-z_], then only [A-Za-z0-9_];
      * '.' is a SEPARATOR (property namespace), never a character in
        an identifier — a float interpolates a '.', which SPLITS the
        segment, and the pieces after it start with '-' or a digit or
        are empty: all illegal;
      * Tf warns "Ill-formed SdfPath" but omni.usd MUTES warnings —
        the crash arrives as the empty-path error, several frames away
        from the f-string that caused it.
    Returns the offending segments ([] = legal). Pure CPU, no pxr, so
    the system pytest can pin it. Why nothing caught the 41b spelling:
    the --gfx fixture named a plain "rotor" — production naming was
    NEVER executed (the check must run on the production path or it
    certifies a fiction)."""
    bad = []
    for s in str(path).split("/"):
        if s == "":
            continue
        if not (s[0].isalpha() or s[0] == "_"):
            bad.append(s)
        elif not all(ch.isalnum() or ch == "_" for ch in s):
            bad.append(s)
    return bad


# ------------------------------------------------------------ self-check
def _self_check() -> int:
    ok = []

    def say(c, m):
        ok.append((bool(c), m))

    import os
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cine_law

    # ---- the shot law, on a SYNTHETIC plan shaped like the real one
    plan = [
        {"t0": 0.1, "t1": 10.0, "mode": "wide", "subject": None,
         "why": "mission start"},
        {"t0": 10.0, "t1": 75.0, "mode": "follow", "subject": "uav",
         "why": "comms_cut @ t=10"},
        {"t0": 75.0, "t1": 132.0, "mode": "follow", "subject": "rover_a",
         "why": "fault node_down rover_a @ t=75"},
        {"t0": 132.0, "t1": 205.0, "mode": "follow", "subject": "rover_b",
         "why": "task_issued rover_b @ t=132"},
        {"t0": 205.0, "t1": 310.0, "mode": "site", "subject": "crash_w",
         "why": "work_started @ t=205"},
        {"t0": 310.0, "t1": 400.0, "mode": "wide", "subject": None,
         "why": "mission_complete @ t=310"},
    ]
    kinds = {"c2": "c2", "uav": "uav", "rover_a": "scripted",
             "rover_b": "scripted"}
    sp = shot_plan(plan, kinds, 0.1)
    say([s["shot_id"] for s in sp] == list(SHOT_ORDER),
        "the five REQUESTED shots are always present, in the author's "
        "order — a ledger gap becomes a refusal entry, never a dropped "
        "or invented shot: " + ",".join(s["shot_id"] for s in sp))
    say(sp[0]["t"] == 0.1 and sp[0]["mode"] == "wide",
        "the overview rides the FIRST wide segment's own t0 (the first "
        "recorded row), not the closing wide (an outcome shot cannot "
        "double as the establishing still)")
    say(abs(sp[1]["t"] - 42.5) < 1e-9 and sp[1]["subject"] == "uav",
        "the UAV close-up rides the midpoint of the uav-level follow "
        "segment (pose_at nearest-row at any t in-segment)")
    say([s["subject"] for s in sp[2:4]] == ["rover_a", "rover_b"],
        "the two rover close-ups take the plan's ground-level cuts in "
        "PLAN ORDER (first unique ground subject, then second) — the "
        "labels never assert a narrative role the rows may not back")
    say(sp[4]["t"] == 205.0 and sp[4]["mode"] == "site",
        "the crash-site still rides the site segment's t0 = the "
        "work_started row's instant (pile PRESENT: the clearing edit "
        "has not happened yet at the shot)")
    say(all("why" in s and s["why"] for s in sp if "refused" not in s),
        "every shot names the LEDGER ROW behind its moment")
    sp2 = shot_plan(plan[:2] + plan[4:], kinds, 0.1)
    say(sum(1 for s in sp2 if "refused" in s) == 2
        and any("no invented shot" in s.get("refused", "") for s in sp2),
        "a plan with no ground follows REFUSES both rover stills — the "
        "refusal carries the reason and NO invented t")

    # ---- the plan against the REAL ledger (the pin the synthetic
    # cannot be), exactly as the window will build it
    real = Path("out/x1_adaptive_live_v2_cut")
    if real.is_dir():
        import replay_law
        m = replay_law.Mission(real)
        k = {a: m.scen["fleet"][a].get("kind", "scripted")
             for a in m.scen["fleet"]}
        rp = cine_law.segment_plan(m.key_events(), m.cam_agents(),
                                   m.t0, m.t_end)
        rsp = shot_plan(rp, k, m.t0)
        ids = [s.get("shot_id") for s in rsp]
        subj = [s.get("subject") for s in rsp]
        # pinned against the REAL ledger (read, not assumed): the
        # v2_cut plan's ground-level cuts land rover_b FIRST (the
        # t=75.1 partition re-cut) then rover_a (the t=92 task into
        # the DEAD radio — the camera holds the doomed hand through
        # the timed-out tasking). The synthetic plan above is NOT
        # this order — that was my guess, the rows are the truth.
        say(ids == list(SHOT_ORDER)
            and subj == [None, "uav", "rover_b", "rover_a", "crash_w"],
            f"REAL v2_cut ledger backs ALL FIVE requested views, in "
            f"its OWN cut order: {subj}")
        for s in rsp:
            seg = next(x for x in rp
                       if (round(x["t0"], 3), x["mode"], x["subject"])
                       == s["seg"])
            say(seg["t0"] <= s["t"] < seg["t1"],
                f"{s['shot_id']} t={s['t']:g} lies inside its own "
                f"segment [{seg['t0']:g},{seg['t1']:g}) — the still "
                "rides the segment the cut opened, pose and camera")
        # camera law + framing on the REAL geometry: the author's
        # rejected footage was ~9x under this law; if these real shots
        # land UNDER it, the whole point of the camera law failed and
        # these teeth must shout BEFORE any GPU minute is spent.
        res = (1280, 720)
        for s in rsp:
            cam = camera_for_shot(s, m, k, res)
            say(cam is not None, f"{s['shot_id']}: the camera law "
                                 "recomputes from the ledgers")
            foc, aph, apv = cam[2], cam[3], cam[4]
            opt = (foc, aph, apv)
            if s["mode"] == "follow":
                p = m.pose_at(s["subject"], s["t"])
                span = 4.3 if k.get(s["subject"]) == "uav" else 3.6
                ctr = (p[0], p[1], p[2] + 1.2)
                box = ((ctr[0] - span / 2, ctr[1] - span / 2,
                        ctr[2] - 1.0),
                       (ctr[0] + span / 2, ctr[1] + span / 2,
                        ctr[2] + 1.4))
            elif s["mode"] == "site":
                # the measured SUBJECT is the physical crash content —
                # the marker and the debris pile; the 90 m presentation
                # BEACON deliberately overruns the frame at close range
                # (it is a locatable aid, not the subject), so it is
                # checked for existence/position, never for clip/
                # frustum (a law that a correct shot must fail is a
                # wrong law — this one isn't).
                mk = next(x for x in m.man["markers"]
                          if x["name"] == s["subject"])
                box = ((mk["pos"][0] - 3.0, mk["pos"][1] - 3.0,
                        mk["pos"][2]),
                       (mk["pos"][0] + 3.0, mk["pos"][1] + 3.0,
                        mk["pos"][2] + 1.2))
            else:
                ax, ay, az = cluster_lists(m)
                box = ((min(ax), min(ay), min(az)),
                       (max(ax), max(ay), max(az)))
            px = project_bbox_px(aabb_corners(*box), cam[0], cam[1],
                                 opt, res)
            say(framing_ok(px, res) and clip_ok(px, 0.5, 2.0e4),
                f"{s['shot_id']}: subject spans "
                f"{100 * px['maxdim_frac']:.1f}% of the frame's long "
                "side — OVER the 8% minimum-subject law (the rejected "
                "v2_cut footage sat ~9x UNDER it)")
            if s["mode"] != "overview":
                say(centered_ok(px, res),
                    f"{s['shot_id']}: subject bbox center inside the "
                    "middle band (edge-parked framing would FAIL here)")
    else:
        say(True, "real-ledger block SKIPPED (no out/x1_adaptive_live_"
                  "v2_cut here) — the synthetic law still ran")

    # ---- occlusion math, hand-checkable
    say(seg_hits_box((0, 0, 5), (10, 0, 5), (4, -1, 0), (6, 1, 10)),
        "a segment through a box hits (Liang-Barsky slab test)")
    say(not seg_hits_box((0, 0, 5), (10, 0, 5), (4, 2, 0), (6, 4, 10)),
        "a segment past a box's side misses")
    say(not seg_hits_box((0, 0, 5), (3, 0, 5), (4, -1, 0), (6, 1, 10)),
        "a box BEHIND the segment's end never blocks (the subject, "
        "not the scenery, is what the cam->target test measures)")
    occ = [{"i": 0, "name": "Tower", "lo": [4, -1, 0], "hi": [6, 1, 10]},
           {"i": 1, "name": "pile_a", "lo": [7, -1, 0], "hi": [9, 1, 6]}]
    r1 = occlusion_test((0, 0, 5), (10, 0, 5), occ, set())
    say(r1["hits"] == ["Tower", "pile_a"],
        "two blockers named, both listed — a follow cam staring at a "
        "building is CAUGHT and NAMED, not painted over")
    r2 = occlusion_test((0, 0, 5), (10, 0, 5), occ, {1})
    say(r2["hits"] == ["Tower"] and r2["excluded"] == [1],
        "the crash-site pile excludes as SUBJECT content (its own "
        "occlusion of the marker IS the mission's physical claim — "
        "stated in the report, not scored as a blocker)")
    say(r2["limits"].startswith("boxed manifest"),
        "the terrain-field limitation rides INSIDE every occlusion "
        "result (analytic boxes only; stated, never a silent pass)")

    # ---- framing law edges (brief item 3 is a LAW, test it both ways)
    tiny = {"px_w": 12.0, "px_h": 9.0, "maxdim_frac": 12.0 / 1280,
            "area_frac": 0.0, "bbox": [0, 0, 12, 9], "center": [6, 6],
            "depth_min": 1, "depth_max": 2, "corners_behind": 0,
            "frustum_ok": True, "clip_span": (1, 2)}
    say(not framing_ok(tiny, (1280, 720)),
        "a 12-px subject FAILS the law — this is precisely the "
        "'tiny dot' the author rejected; the verdict is arithmetic, "
        "not taste")
    good = dict(tiny, px_w=200.0, px_h=150.0,
                maxdim_frac=200.0 / 1280, bbox=[500, 300, 700, 450],
                center=[600, 375])
    say(framing_ok(good, (1280, 720)) and centered_ok(good, (1280, 720)),
        "a 200-px centered subject passes")
    edge = dict(good, center=[1270, 375])
    say(not centered_ok(edge, (1280, 720)),
        "a subject parked at the frame EDGE fails the center band even "
        "at passing size (framed-but-off-center is the author's "
        'unwatchable class too)')

    # ---- clip check both ways
    say(clip_ok({"clip_span": (5.0, 30.0), "corners_behind": 0},
                0.5, 2.0e4),
        "depths inside [near, far] pass")

    # frustum law REDEFINED entry 41c: FRONT-of-cam (renderability),
    # not in-frame. The 132.1% wide shot in the real-ledger section is
    # CORRECT and must not read as a failure; its union-AABB corners
    # are empty space. Teeth both ways:
    wide_px = project_bbox_px(
        aabb_corners((-400.0, 50.0, -50.0), (400.0, 450.0, 50.0)),
        (0.0, 0.0, 5.0), (0.0, 300.0, 5.0),
        (8.0, 20.955, 20.955 * 720 / 1280), (1280, 720))
    say(wide_px["frustum_ok"] is True and wide_px["corners_behind"] == 0
        and wide_px["maxdim_frac"] > 1.0
        and wide_px["onframe_frac"] < 1.0,
        "a subject that OVERFLOWS the frame but sits entirely in "
        "front: frustum_ok TRUE (it is renderable — RTX will draw "
        "the parts inside), and the overflow is REPORTED via "
        "onframe_frac, never scored — the old in-frame clause "
        "convicted honest wide shots")
    behind_px = project_bbox_px(
        aabb_corners((-1.0, -1.0, 8.0), (1.0, 1.0, 9.0)),
        (0.0, 0.0, 0.0), (0.0, 0.0, -1.0),
        (8.0, 20.955, 20.955 * 720 / 1280), (1280, 720))
    say(behind_px["frustum_ok"] is False
        and behind_px["corners_behind"] == 8
        and behind_px["onframe_frac"] == 0.0 and behind_px["bbox"] is None,
        "the same law still HARD-fails a subject BEHIND the camera "
        "(all 8 corners unprojectable, bbox None) — the redefinition "
        "relaxed the frame clause, not the geometry clause; a corner "
        "behind the cam means the clip check could never have seen "
        "the subject at all")
    say(not clip_ok({"clip_span": (5.0, 30.0), "corners_behind": 1},
                    0.5, 2.0e4),
        "a corner BEHIND the camera never passes (a clip failure draws "
        "NOTHING — invisible to any later pixel count)")

    # ---- report skeleton: refusals still get their table line
    import json as _json
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        from pathlib import Path as P
        d = P(td)
        meta = {"run": "fixture", "manifest_digest": "0" * 64,
                "clean_exit": False, "decision_engine": "e",
                "lighting": "raw", "law_files": ["diag_law.py"],
                "min_subject_maxdim_frac": MIN_SUBJECT_MAXDIM_FRAC,
                "center_band_frac": CENTER_BAND_FRAC}
        full = {**dict(sp2[0]),
                "rendered": True, "png": "01_overview.png",
                "png_sha256": "0" * 64, "png_bytes": 10,
                "camera": {"pos": [0, 0, 10], "look": [0, 0, 0],
                           "focal_mm": 24.0, "apw_h_mm": 36.0,
                           "apw_v_mm": 20.25, "clip_near": 0.5,
                           "clip_far": 20000.0},
                "camera_pos_matches_law": True,
                "orient_aims_target_deg": 0.0,
                "target": [0.0, 0.0, 0.0],
                "projection_matrix_agrees_px": 0.1,
                "subject_prims": ["/PlaybackAgents/uav"],
                "subject_aabb_world": {"lo": [0, 0, 0],
                                       "hi": [1, 1, 1]},
                "subject_px": {"px_w": 200.0, "px_h": 150.0,
                               "maxdim_frac": 200.0 / 1280,
                               "area_frac": 0.0, "bbox": [0, 0, 1, 1],
                               "center": [0.5, 0.5], "depth_min": 1,
                               "depth_max": 2, "corners_behind": 0,
                               "frustum_ok": True,
                               "clip_span": (1, 2)},
                "framing_ok": True, "centered_ok": True,
                "clip_ok": True, "frustum_ok": True,
                "occlusion_ok": True, "association_ok": True,
                "luma": {"mean": 40.0, "nonblack_frac": 0.3}}
        write_report(d, meta, [full, dict(sp2[2])])
        txt = (d / "report.md").read_text()
        say("PENDING" in txt and "REFUSED" in txt
            and "no invented shot" in (d / "report.json").read_text(),
            "report.md carries the PENDING line AND every refusal; "
            "report.json is valid JSON with the same refusals "
            "(a dropped refusal is how a gap becomes invisible)")
        # the 23:17 shape through the WRITER too: a check field never
        # built must not kill the report of ALL shots — the cell says
        # MISSING (names the hole in the uploaded doc; never defaults
        # to OK, never buries the other rows under a KeyError):
        hole = {k: v for k, v in full.items() if k != "association_ok"}
        write_report(d / "hole", meta, [hole])
        htxt = (d / "hole" / "report.md").read_text()
        hrep = _json.loads((d / "hole" / "report.json").read_text())
        say("MISSING" in htxt
            and "association_ok" not in hrep["shots"][0]
            and "HUMAN VISUAL INSPECTION: PENDING" in htxt,
            "a report whose rendered entry is MISSING a check field "
            "STILL WRITES in full: the cell renders MISSING, the "
            "PENDING gate survives, nothing defaults to OK — one "
            "hole may never cost the whole evidence set")

    # ---- the never-bound lint itself (entry 41c teeth) ----
    lint_src = ("class Holder:\n"
                "    pass\n"
                "def target():\n"
                "    return mystery_name + len(kept) + len(later) \\\n"
                "        + Holder.meth()\n"
                "kept = []\n"
                "def outer():\n"
                "    later = []\n"
                "    return target\n")
    r = lint_never_bound(lint_src, ["target"])
    say(r["target"] == ["mystery_name"],
        "the lint names the never-bound LOAD (mystery_name) and "
        "PASSES names bound elsewhere in the file (kept, later, and a "
        "CLASS name — the ClassDef branch has no .args and the first "
        "union crashed the lint on its first class; fixture-pinned)")
    say(lint_never_bound(lint_src, "nosuchfn".split())[
        "nosuchfn"][0].startswith("<defined"),
        "a renamed or split target function FAILS LOUD ('defined 0 "
        "times') instead of silently returning an empty lint — the "
        "gate cannot be ducked by renaming the gated path")
    self_lint = lint_never_bound(
        Path(__file__).resolve().read_text(),
        ["lint_never_bound", "shot_plan", "camera_for_shot",
         "project_bbox_px", "occlusion_test", "write_report",
         "wide_fit", "cluster_lists", "illegal_path_segments",
         "missing_rendered_checks", "rendered_verdict_ok",
         "tally_rendered_checks"])
    say(all(not v for v in self_lint.values()),
        f"diag_law's OWN functions are never-bound clean "
        f"({{k: v for k, v in self_lint.items() if v}})")

    # ---- THE SdfPath law (the author's 2026-12-01 window crash):
    say(illegal_path_segments("/PlaybackAgents/uav/rotor_-1.6_-1.6")
        == ["rotor_-1.6_-1.6"]
        and illegal_path_segments("rotor_-1.6") == ["rotor_-1.6"],
        "the EXACT 41b spelling is named ILL-FORMED by this law — "
        "'.' is a separator and a segment may not start with '-' or a "
        "digit, so the float-interpolated name was THREE rule breaks "
        "in one segment (probed on the installed pxr: Tf 'Ill-formed "
        "SdfPath', then the empty-path crash at Define)")
    say(illegal_path_segments("/PlaybackAgents/uav/rotor_0") == []
        and illegal_path_segments("/PlaybackAgents/Mat_uav") == []
        and illegal_path_segments("/PlaybackCams/overhead") == [],
        "the FIXED production spelling (index names, geometry on the "
        "translate ops) and every other prim path this view Defines "
        "pass the law — the correction is executable, not prose")
    say(illegal_path_segments("/a/6bad") == ["6bad"]
        and illegal_path_segments("/a/-x") == ["-x"]
        and illegal_path_segments("/a/b.c") == ["b.c"]
        and illegal_path_segments("/") == [],
        "teeth both ways: digit-start, dash-start and dot-inside "
        "segments are each named; the root path '/' holds zero "
        "segments and is legal (no phantom failure)")

    # ---- the check-field schema law (round two of the author's
    # 2026-12-01 window): the --diag tally read a CONCATENATED field
    # name that no dict in the repo ever built, KeyError-crashing the
    # summary AFTER the first still rendered and BEFORE report/meta
    # existed. These items EXECUTE the fix — names as data, the
    # verdict+tally as functions — because the half that runs only
    # inside the GPU window must be paid for by CPU arithmetic first.
    chkentry = {"camera_pos_matches_law": True,
                "optics_match_law": True, "orient_aims_target_deg": 0.0,
                "projection_matrix_agrees_px": 0.0,
                "centered_ok": True, "framing_ok": True,
                "clip_ok": True, "frustum_ok": True,
                "occlusion_ok": True, "association_ok": True}
    say(rendered_verdict_ok(chkentry)
        and tally_rendered_checks(chkentry)
        == {n: 1 for n, _ in RENDERED_CHECK_KEYS},
        "a COMPLETE entry passes the ONE chain and tallies 1 per law "
        "name — the honest all-green fixture, not a manufactured "
        "failure (the fixture law re-used from the recheck)")
    broken = {k: v for k, v in chkentry.items() if k != "association_ok"}
    broken["assoc" + "_" + "ok"] = True    # the phantom spelling,
    # ASSEMBLED APART here: this file ships pins whose teeth the
    # joined token would self-satisfy or self-defeat (PARTS lesson)
    say(missing_rendered_checks(broken) == ["association_ok"]
        and not rendered_verdict_ok(broken)
        and tally_rendered_checks(broken)["assoc"] == 0,
        "the crashed window's EXACT shape — concatenated phantom "
        "present, real field absent — is NAMED missing, FAILS the "
        "verdict chain and counts NOTHING: an absent check is never "
        "defaulted to True (brief item 4: no phantom-key=True patch, "
        "no hiding default)")
    nulled = {**chkentry, "association_ok": None}
    say(missing_rendered_checks(nulled) == ["association_ok"]
        and not rendered_verdict_ok(nulled)
        and tally_rendered_checks(nulled)["assoc"] == 0,
        "a NON-bool check field (None: the check itself died mid-shot) "
        "is missing too — invalid == absent == explicit FAIL (brief "
        "item 5: an absent or invalid association yields a failed "
        "verdict)")
    say([k for _, k in RENDERED_CHECK_KEYS]
        == ["framing_ok", "clip_ok", "frustum_ok", "occlusion_ok",
            "association_ok"]
        and not any(n == "centered" for n, _ in RENDERED_CHECK_KEYS),
        "the law keys are EXACTLY the fields the window builder writes "
        "(association_ok, never the phantom); centered stays OUT — "
        "tri-state None means not-applicable (overview), not failed")

    bad = [m for c, m in ok if not c]
    print(("DIAG_LAW_SELFCHECK_OK (%d)" % len(ok)) if not bad
          else "DIAG_LAW_SELFCHECK_FAILED:")
    for m in bad:
        print("  FAIL:", m)
    for c, m in ok:
        print(("  ok  " if c else "  XX  ") + m)
    return 0 if not bad else 1


if __name__ == "__main__":
    import sys
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    print("diag law: run with --self-check (CPU), or import from "
          "isaac/visual_playback.py --diag and tools/e41_diag_report.py")
    sys.exit(0)
