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
# ledger fact; stated here so the recheck re-derives the same verdict.
# ROUND THREE (the author's 2026-12-02 pixel review of the first real
# --diag batch): the 8% floor PASSED the close-ups the author then
# rejected as tiny — the uav/push-rover stills measured maxdim_frac
# 0.153/0.134 with EVERY check green ("close-up" at 13% of the long
# side is a dot with a label on it). A law the rejected batch satisfied
# is a wrong law: the floor moves to a BAND, and the camera law places
# into it by aperture arithmetic (place_closeup) instead of hoping a
# fixed standoff lands there.
MIN_SUBJECT_MAXDIM_FRAC = 0.30    # close-up subject: >= 30% of ITS
                                  # frame axis (0.08 was the rejected
                                  # law, named in history, never again
                                  # the gate). ROUND FOUR: frac is
                                  # PER-AXIS — width vs frame width,
                                  # height vs frame height (see
                                  # project_bbox_px; the 15:51 crash
                                  # still "fit" at 71.8% while 894 of
                                  # 720 rows of subject ran off the
                                  # bottom of the frame)
CLOSE_FRAC_HI = 0.62              # and <= 62% — the 05_crash_site
                                  # still (0.635, all checks green,
                                  # author: "excessively close to a
                                  # huge glowing object") is the exact
                                  # ceiling this pins; the band exists
                                  # because BOTH edges were rejected
                                  # inside one review
CLOSE_TARGET_FRAC = 0.35          # what the placement law SOLVES for
                                  # (focal*span/(aperture*frac) — the
                                  # pinhole law src/world.py already
                                  # owns, inverted for the camera).
                                  # ROUND FOUR (author, 2026-12-02:
                                  # "move the camera back so the full
                                  # ... surroundings are visible"):
                                  # the 15:51 batch SOLVED to 0.42 and
                                  # landed 53-56% — technically inside
                                  # the band, humanly still cramped
                                  # ("entire quadrotor and SOME
                                  # SURROUNDING TERRAIN"). The solve
                                  # moves back to 0.35; the band
                                  # [30,62] is UNCHANGED (it convicted
                                  # both rejected edges and stays)
# ENTRY 8N (author's 2026-12-06 pixel review of the world_v1 8L
# pair): "PPO UAV close-ups fill nearly the entire frame… change
# follow-camera framing to show agents at MEDIUM distance with
# terrain around them." The [30,62] band above is the SITE close-up
# law — a follow cam tracking a moving hand lives further out: the
# uav's 6.4 m body at the 62% ceiling was exactly the "fills the
# frame" complaint. ONE band law, looked up by mode, so the ladder,
# the in-window verdict, the --diag recheck, the report and the CPU
# tests all read the SAME edges (the one-function law this entry
# keeps repeating):
FOLLOW_MIN_FRAC = 0.26            # follow subject: >= 26% of its axis
                                  # (26-30% reads MEDIUM at 720p — a
                                  # moving hand with ground context,
                                  # not the 13-15% dot round three
                                  # convicted: the floor moved DOWN
                                  # for context, never to dot-land)
FOLLOW_FRAC_HI = 0.42             # and <= 42% — the 8N defect: uav
                                  # close-ups at the old 62% ceiling
                                  # FILLED the frame; 42% is the
                                  # author's "medium distance, terrain
                                  # around it" edge
FOLLOW_TARGET_FRAC = 0.32         # what a FOLLOW solves for (the
                                  # pinhole law inverted, as above)
FRAC_BANDS = {"follow": (FOLLOW_MIN_FRAC, FOLLOW_FRAC_HI),
              "site": (MIN_SUBJECT_MAXDIM_FRAC, CLOSE_FRAC_HI)}
FRAC_TARGETS = {"follow": FOLLOW_TARGET_FRAC, "site": CLOSE_TARGET_FRAC}


def band_for(mode):
    """ONE lookup for the (floor, ceiling, target) a mode places and
    scores with — wide has no close-up band (place_wide's fit law is
    its own gate); a mode outside follow/site raises, never defaults."""
    if mode not in FRAC_BANDS:
        raise ValueError(f"no close-up band for mode {mode!r}")
    lo, hi = FRAC_BANDS[mode]
    return lo, hi, FRAC_TARGETS[mode]


WIDE_FIT_FRAC = 0.92              # the WIDE shot's fit law: the whole
                                  # cluster's projected bbox spans AT
                                  # MOST this of the long side. The
                                  # 41b wide_cam formula fit the 2-D
                                  # RADIUS but multiplied the ground
                                  # coverage by cos(elev) — it silently
                                  # OVERFLOWED (onframe_frac 0.65 on
                                  # the real batch), the corner bug
                                  # place_wide's bisect replaces.
CENTER_BAND_FRAC = 0.30           # follow/site subjects: the bbox
                                  # center must sit within the middle
                                  # 60% of frame (a subject parked at
                                  # the edge is a framing failure the
                                  # author would rightly reject)

# the camera CLEARANCE law (round three). HONESTY NOTE, earned the
# hard way: the FIRST version of this comment cited "veg_forensics"
# numbers (RuralNE Trees/Canes topping at ground+4.4, lenses 0.1-1.7
# m UNDER branch boxes). Re-run on the installed build 2026-12-02,
# that probe CRASHES at its BBoxCache ctor (phantom first arg) BEFORE
# printing a single number (out/e41c3_probes/veg_rerun.log) — and the
# stage holds NO RuralNE Trees/Canes prims at all (veg_names.log: two
# Tree-family prims under Urban, none in RuralNE). The numbers were
# evidence from a probe that never ran; STRICKEN here and everywhere.
# The lift stands on its own MEASURED ground: the 41b fixed standoffs
# never read terrain at all, so on the real height field a lens can
# land AT or UNDER the ground it stands in — and then its own ray
# clips into its own hill (the site ladder convicted on exactly this:
# pile bottom 27.69 vs field ~28-30). A lens under ground sees
# nothing; raise it.
CAM_ABOVE_GROUND_M = 6.0          # the lens sits at least this far
                                  # above the terrain under IT (clears
                                  # local relief with margin; the
                                  # stricken canopy story is NOT the
                                  # reason — lift_m rides the report)
# ENTRY 8N (author's world_v1 review): "Some cameras intersect robot
# or environmental geometry." The 9-ray rayset can miss exactly this:
# rays START at the lens, and a lens INSIDE a trunk/canopy box is
# only accidentally convicted (the subject box is exempt from its own
# rayset, the robot bodies are skipped from the scan set — they are
# bodies, not scenery — so a lens buried in the SUBJECT's own shape
# had NO arithmetic saying so). So the lens position gets its OWN
# explicit check — cam_clear — inside place_closeup: the position
# must sit outside every blocker box inflated by CAM_CLEAR_M AND
# outside the subject's nominal box inflated by ROBOT_CLEAR_M. A
# lens that fails cam_clear is not patched — it fails the candidate
# like any other check, and the wide fallback below catches the
# segment (requirement: a safe wider camera when no clear angle
# exists).
CAM_CLEAR_M = 2.0                 # the lens stays this far OUTSIDE
                                  # every scanned blocker box (tree
                                  # canopies, roofs, pads, law cubes)
ROBOT_CLEAR_M = 1.5               # and this far outside the SUBJECT's
                                  # nominal body box (never inside the
                                  # robot it is filming)


def cam_clear_ok(pos, subj_box, boxes):
    """True iff pos lies outside the subject box inflated by
    ROBOT_CLEAR_M and outside every blocker row (boxes = scan rows
    {path, lo, hi}; None/[] -> only the subject-box half runs, and
    the caller's visibility_skipped stamp already states the
    no-stage-set case honestly).
    Subject-interior rows are SKIPPED — box_interior's law, mirrored
    exactly: subject content (the debris pile inside its own marker
    box, a body shape riding inside its own nominal box) is never a
    blocker of its own shot, at the lens or on the ray."""
    slo, shi = subj_box
    if (slo[0] - ROBOT_CLEAR_M <= pos[0] <= shi[0] + ROBOT_CLEAR_M
            and slo[1] - ROBOT_CLEAR_M <= pos[1] <= shi[1] + ROBOT_CLEAR_M
            and slo[2] - ROBOT_CLEAR_M <= pos[2] <= shi[2] + ROBOT_CLEAR_M):
        return False
    for bx in boxes or []:
        lo, hi = bx["lo"], bx["hi"]
        if box_interior((lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]),
                        slo, shi):
            continue
        if (lo[0] - CAM_CLEAR_M <= pos[0] <= hi[0] + CAM_CLEAR_M
                and lo[1] - CAM_CLEAR_M <= pos[1] <= hi[1] + CAM_CLEAR_M
                and lo[2] - CAM_CLEAR_M <= pos[2] <= hi[2] + CAM_CLEAR_M):
            return False
    return True


def wide_fallback_needed(cand, mode):
    """THE fallback law, pure: a follow/site candidate whose check set
    is NOT empty (no clear angle in the ladder — the author's
    branch-blocked rover) must not film through the failure; the
    segment falls back to the WIDE pose (the safe fit every run
    carries). wide shots themselves never fall back (their gate is
    the fit; place_wide always answers). Returns the reason (failed
    check names) or None."""
    if mode == "wide" or cand is None or not cand["failed"]:
        return None
    return list(cand["failed"])
CLOSE_ELEV_DEG = {"follow": 30.0,  # ROUND FOUR (author, camera-rover
                  "site": 28.0}    # still: "improve visibility by
                                   # ADJUSTING THE CAMERA ANGLE"): the
                                   # 15:51 lens sat 22 deg over its
                                   # subject with the sun BEHIND the
                                   # subject-side faces it filmed; a
                                   # steeper look-down plus the
                                   # sun-side ordering below reads
                                   # lit faces over less foreground.
                                   # Site elevation UNCHANGED

# THE SUN law (round four — the map's OWN lighting, read from the
# asset, never hand-chosen): regions/lighting.usda DistantLight "sun"
# carries xformOp:rotateXYZ = (55, 0, 135), so its light direction is
# Rz(135)*Rx(55)*(0,0,-1) = (-0.579, -0.579, -0.574): the sun itself
# sits at world bearing +45 deg (toward +X+Y), elevation asin(0.574)
# = 35 deg. A camera standing ON the sun side of its subject films
# faces the sun LIT; the 15:51 batch sat on the opposite side and the
# author's camera-rover read as shadow ("excessive shadow"). These
# two numbers are pinned against the lighting file by a --self-check
# tooth (asset changed -> constant moved -> the tooth shouts; a hand-
# kept constant drifting off the asset is the law-drift class).
SUN_AZ_DEG = 45.0
SUN_ELEV_DEG = 35.0

# ONE era tag for the placement/framing laws (round four). meta.json
# stamps LAWS_ERA; tools/e41_diag_report.py REFUSES any dir whose
# stamped era differs, NAMING the era — auditing the 15:51 batch
# (round-three laws) against round-four laws would convict EVIDENCE
# for a LAW change (the HUD auditor's era rhyme, honored by name this
# time, not by key-presence inference):
LAWS_ERA = "2026-12-06 ROUND FIVE (8N)"   # 8N: mode-aware follow
                                          # band (medium distance +
                                          # terrain context), the
                                          # cam_clear lens-position
                                          # check, and the wide
                                          # fallback on a failed
                                          # close-up ladder. Old
                                          # batches refuse under the
                                          # new era BY NAME — auditing
                                          # round-four pixels against
                                          # round-five law would
                                          # convict evidence for a
                                          # law change.

# the deterministic candidate ladder (placement law below): a SEARCH,
# not a guess — the order is fixed so the window and the CPU recheck
# pick the SAME candidate from the SAME inputs (one law, N
# measurements). az offsets ride the base bearing (follow: behind the
# derived yaw; site: the manifest-named marker bearing); the distance
# multipliers bracket the aperture-solved stand-off. ROUND FOUR adds
# ONE ordering input, sun_az_deg: when passed, the bearing list is
# walked nearest-the-sun-side FIRST (a lit face, not a shadowed one),
# with the ORIGINAL ladder order breaking ties — still deterministic,
# and the recheck replays the identical walk because inputs.sun_az_deg
# rides the placement record.
AZ_CANDS = (0.0, 18.0, -18.0, 36.0, -36.0, 55.0, -55.0, 75.0, -75.0,
            100.0, -100.0, 130.0, -130.0, 180.0)
DIST_CANDS = (1.0, 0.82, 1.25, 1.6)
BURIED_EPS_M = 0.05               # a subject point this far UNDER
                                  # the local ground field is not
                                  # observable (rayset_clear counts
                                  # it 'buried', never tests it) —
                                  # 5 cm of measurement slack only,
                                  # NOT a licence to film through a
                                  # hill
TERRAIN_SAMPLE_M = 2.0            # the SAME 2 m sampling law the sim's
                                  # own LOS (src/world.py) uses — one
                                  # terrain math, never a second one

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

    t choices, all ledger-tied: ROUND FOUR moved the WIDE — the
    overview rides the LAST wide segment's own t0 (the outcome cut:
    the author asked for "the mission area ... more closely", and the
    mission happens where the hands CONVERGED, not at the spawn-side
    spread of the first row — at the first wide t the hands sit at
    spawn 300 m apart and the frame is mostly empty ground; at the
    outcome cut every mobile hand is on site and one tight fit frames
    the whole story). An earlier law rode the FIRST wide and its pin
    said an outcome shot "cannot double as the establishing still" —
    the author's next review overruled that taste; the rows still
    choose the instant (the segment's OWN t0, never an invented t).
    A FOLLOW rides the MIDPOINT of its segment (pose_at nearest-row
    law at any t inside it, and the midpoint keeps pose AND camera
    inside the same segment the cut opened); the SITE shot rides the
    site segment's t0 — the work_started row's own instant (pile
    present, the edit that clears it has not happened yet)."""
    out = []
    segs = list(cine_plan)

    def seg_id(s):
        return (round(s["t0"], 3), s["mode"], s["subject"])

    wide = next((s for s in reversed(segs) if s["mode"] == "wide"),
                None)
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
# cluster_lists is GONE (round four, the author's item 2: "the robots
# are too small, and too much of the frame is empty"): its union over
# EVERY RECORDED ROW put the c2 node 300 m from the hands, so the wide
# fit had to back off to ~450 m and every rover became a 1-2% smudge.
# The wide SUBJECT is now the mobile hands at the shot's instant plus
# the manifest markers — the mission area, framed at the outcome cut
# where the hands actually are. Same discipline as every other box:
# ONE law, read by the placer, the window's subject set AND the CPU
# recheck, so the measured-vs-nominal pin can be UN-EXEMPTED for the
# wide (round three exempted it because the two boxes were
# legitimately different; now they are the same law and the exemption
# dies with the reason — validation STRENGTHENED, never weakened).
def wide_subject_agents(mission, kinds):
    """the overview's SUBJECT set: the MOBILE hands (every agent that
    is not the fixed c2 node — c2 rides the ledger as infrastructure
    300 m from the work, and a subject set that includes it can only
    be an empty map). If a fleet had NO non-c2 agent (never in this
    repo's ledgers), fall back to all agents and say so in the box
    that gets reported — never an empty subject."""
    ags = [a for a in mission.agents()
           if (kinds or {}).get(a) != "c2"]
    return ags or list(mission.agents())


def wide_box(mission, kinds, roles, t):
    """the WIDE placement box: the NOMINAL body boxes of the mobile
    hands AT THE SHOT INSTANT (nominal_box = the same table --gfx-
    check item 12 measures the BUILT bodies against) unioned with the
    marker cubes — so the box the camera frames IS the box the report
    measures (to within built-vs-nominal tolerance, which the
    recheck now pins for EVERY mode including wide)."""
    lo, hi = None, None

    def _union(b):
        nonlocal lo, hi
        if lo is None:
            lo, hi = [b[0][k] for k in range(3)], [b[1][k]
                                                   for k in range(3)]
        else:
            for k in range(3):
                lo[k] = min(lo[k], b[0][k])
                hi[k] = max(hi[k], b[1][k])
    for a in wide_subject_agents(mission, kinds):
        p = mission.pose_at(a, t)
        if p is None:
            continue
        _union(nominal_box(p, body_kind(kinds, roles, a)))
    for m in mission.man["markers"]:
        _union(marker_box(m))
    if lo is None:
        lo = hi = [0.0, 0.0, 0.0]
    return ((lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2]))


# (wide_fit is GONE, round three: it recomputed the 41b fit_wide/
# wide_cam pair, which the author's pixel review convicted — the wide
# shot it fit OVERFLOWED the frame (onframe_frac 0.65 on the real
# batch). The wide law is now place_wide's bisect-to-WIDE_FIT_FRAC
# below; keeping a dead recomputation of a dead formula around would
# be the drift itself.)


def marker_box(m):
    """a marker prim's OWN box (render_playback/visual_playback define
    /Markers/<name> as a Cube of size size_m TRANSLATED to pos, so the
    cube is pos +- size_m/2 on every axis). site_nominal_box and
    wide_box both union THIS, so the nominal brackets the measured
    marker prim exactly (09:17/15:51: a site box of bare marker
    POINTS sat 0.6 m inside the measured 1.2 m cube on every side —
    inside tolerance by luck; the law states the cube instead)."""
    h = float(m.get("size_m", 1.0)) / 2.0
    return ([m["pos"][k] - h for k in range(3)],
            [m["pos"][k] + h for k in range(3)])


def wreckage_placements(pile_lo, pile_hi):
    """THE crash-site wreckage law, round four — and now ONE law for
    BOTH ends of the 15:51 mismatch. Round three built the beams in
    visual_playback (builder) but the site NOMINAL box never included
    them: the camera framed the pile-only box while _diag measured
    pile+marker+beams, and the recheck's measured-vs-nominal pin
    FAILED the crash_site row (the author's "confirmed nominal-vs-
    measured mismatch"). This function is the single source:
    build_wreckage paints THESE centers/rotations/sizes,
    site_nominal_box unions THESE AABBs, and --gfx-check EXECUTES the
    production builder on an in-memory stage and measures every beam
    geo against THESE boxes (NOMINAL_MEASURE_TOL_M) — three ends, one
    law, replayable from the ledgers.
    ROUND FOUR geometry law: the beams REST ON the pile's top face
    (bottom of the rotated box touches pile_hi[2]) instead of being
    buried at 0.72 of the slab height — the 15:51 still showed "a
    large dark structure instead of recognizable wreckage" because
    the tilted silhouettes were INSIDE the 14 m brown slab stack
    nothing could see. Rotated-cube AABBs use the |M| rule — but the
    INDEX matters, and the executed stage, not my algebra, is what
    settled it (probe out/e41c4_probes/dbg8.py READ, not assumed):
    USD's OWN ComputeLocalToWorldTransform 3x3 equals the rows below
    EXACTLY, yet the half-extent along world axis i is
    sum_j |M[j][i]| e_j — the i-th COLUMN, because row-vector
    composition sends a local corner c to c*M, whose i-th coordinate
    reads M's i-th column. The round-four draft wrote sum_j |M[i][j]|
    e_j (row contract) and the gfx tooth convicted every rx != 0 beam
    at 0.55-0.96 m while a pure-Rz chunk scored 0.0000 — |Rz| is
    transpose-symmetric, so the row/column slip hides from every
    upright box and betrays itself only under tilt. dbg6 had compared
    the draft contract against Gf's matrix UNDER THE SAME WRONG
    CONTRACT and could never fire; only comparing against the
    EXECUTED BBoxCache caught it (rhyme: probe against executed
    truth, never against your own transcription twice)."""
    sx, sy, sz = (pile_hi[0] - pile_lo[0], pile_hi[1] - pile_lo[1],
                  pile_hi[2] - pile_lo[2])
    cx, cy = (pile_lo[0] + pile_hi[0]) / 2.0, \
             (pile_lo[1] + pile_hi[1]) / 2.0
    out = []
    for (name, lfrac, thick, (fx, fy), rz, rx, hue) in \
            cine_law.CINE_WRECKAGE_BEAMS:
        L = lfrac * max(sx, sy)
        rzr, rxr = math.radians(rz), math.radians(rx)
        czr, szr = math.cos(rzr), math.sin(rzr)
        cxr, sxr = math.cos(rxr), math.sin(rxr)
        # M = Rz(rz) * Rx(rx) (row-vector convention, same product the
        # builder's Gf.Rotation(z,rz)*Gf.Rotation(x,rx) quaternion
        # yields from GetRotationMatrix):
        rows = ((czr, szr * cxr, szr * sxr),
                (-szr, czr * cxr, czr * sxr),
                (0.0, -sxr, cxr))
        e = (L / 2.0, thick / 2.0, thick / 2.0)
        # COLUMN contract (dbg8: world axis i sees M's i-th COLUMN;
        # the row contract was the round-four draft's slip):
        h = tuple(abs(rows[0][i]) * e[0] + abs(rows[1][i]) * e[1]
                  + abs(rows[2][i]) * e[2] for i in range(3))
        ctr = (cx + fx * sx, cy + fy * sy, pile_hi[2] + h[2])
        out.append({"name": name, "center": ctr,
                    "size": (L, thick, thick), "hue": hue,
                    "rz_deg": float(rz), "rx_deg": float(rx),
                    "aabb_lo": [ctr[0] - h[0], ctr[1] - h[1],
                                ctr[2] - h[2]],
                    "aabb_hi": [ctr[0] + h[0], ctr[1] + h[1],
                                ctr[2] + h[2]]})
    return out


def pile_union(man, edit):
    """the union AABB of ONE ledger edit's pile boxes (the same union
    build_wreckage and site_nominal_box build — one reading of
    man['occluders'], never two spellings)."""
    lo, hi = [1e18] * 3, [-1e18] * 3
    for bi in edit["boxes"]:
        oc = next((o for o in man["occluders"] if o["i"] == bi),
                  None)
        if oc is None:
            continue
        for k in range(3):
            lo[k] = min(lo[k], oc["lo"][k])
            hi[k] = max(hi[k], oc["hi"][k])
    return None if lo[0] > hi[0] else (lo, hi)


def edit_site(man, edit):
    """the marker an edit's wreckage belongs to: the manifest's OWN
    site field when it carries one (v2_cut: crash_w), else the NEAREST
    marker to the pile center (the round-three fallback, kept — the
    builder and the nominal box resolve sites the SAME way through
    this one function, so a group can never be counted present under
    one name and measured under another)."""
    if edit.get("site"):
        return str(edit["site"])
    u = pile_union(man, edit)
    if u is None:
        return None
    cx, cy = (u[0][0] + u[1][0]) / 2.0, (u[0][1] + u[1][1]) / 2.0
    mk = min(man["markers"],
             key=lambda m: math.hypot(m["pos"][0] - cx,
                                      m["pos"][1] - cy))
    return mk["name"]


def site_nominal_box(mission, subject, t):
    """the crash-site SUBJECT box the placement law aims at: the
    marker CUBE plus the debris-pile prims AND their wreckage beams
    still PRESENT at t (edits remove them LATER — the shot's instant
    is BEFORE the clear, so the pile + beams are the subject; the 60 m
    presentation beacon is a locatable aid, never subject content and
    never a blocker — the skip law). ONE law: camera_for_shot places
    against this box, _diag measures the real prims (marker + pile +
    /Wreckage/<site>), and the self-check projects THIS box — the
    round-four repair of the exact mismatch the author confirmed: the
    builder's beams were never in the box the camera law aimed at."""
    mk = next((m for m in mission.man["markers"]
               if m["name"] == subject), None)
    if mk is None:
        return None
    lo, hi = marker_box(mk)
    for e in mission.edits:
        if float(t) >= float(e["t"]):
            continue
        if edit_site(mission.man, e) != subject:
            continue
        u = pile_union(mission.man, e)
        if u is None:
            continue
        for k in range(3):
            lo[k] = min(lo[k], u[0][k])
            hi[k] = max(hi[k], u[1][k])
        for wp in wreckage_placements(*u):
            for k in range(3):
                lo[k] = min(lo[k], wp["aabb_lo"][k])
                hi[k] = max(hi[k], wp["aabb_hi"][k])
    return (list(lo), list(hi))


# (the OLD camera_for_shot — fixed standoff follow_cam/site_cam/wide_cam
# — is REPLACED WHOLE by the placement-law wrapper below, entry 41c
# round three: one name, one definition; the never-bound lint's
# "defined twice FAILS LOUD" teeth would have caught a leftover copy,
# so there is none.)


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
    # ROUND FOUR: maxdim_frac is PER-AXIS — max(w/res_w, h/res_h).
    # The 15:51 crash still is the tooth: its subject box projected
    # 918x894 px; dividing BOTH by the LONG side (1280) reported
    # 71.8% and an "on-frame 78%" footnote while 894 px of subject in
    # a 720 px frame ran two hundred rows off the BOTTOM — the
    # author saw the clipping, the arithmetic had been averaging the
    # axis away. A fit law must be checked against the axis it
    # occupies (the empty-space-corner lesson below stays: union-
    # AABB overhang is reported by onframe_frac, never scored).
    return {"px_w": w, "px_h": h,
            "maxdim_frac": max(w / float(res[0]),
                               h / float(res[1])),
            "area_frac": (w * h) / float(res[0] * res[1]),
            "bbox": [round(v, 3) for v in bx],
            "center": [(bx[0] + bx[2]) / 2.0, (bx[1] + bx[3]) / 2.0],
            "depth_min": min(depths), "depth_max": max(depths),
            "corners_behind": behind, "frustum_ok": frustum_ok,
            "onframe_frac": onframe_frac,
            "clip_span": (min(depths), max(depths))}


def framing_ok(px, res, min_dim_frac=MIN_SUBJECT_MAXDIM_FRAC,
               max_dim_frac=None):
    """brief item 3's law: the intended subject must span at least
    min_dim_frac of the frame's LONGER side — and (round three) when a
    max is passed, AT MOST it. Tiny-subject math is exactly what the
    author rejected on the 2026-12-01 mp4s (robots as a few pixels
    under a fixed overhead fit); the too-close 05_crash_site still is
    what the max edge pins. Numbers, not taste — and the band is ONE
    function so the placement law, the in-window verdict and the CPU
    re-derivation can never disagree on which edge is the gate."""
    if not px["bbox"]:
        return False
    if px["maxdim_frac"] < min_dim_frac:
        return False
    # +1e-9 at the UPPER edge only: place_wide's bisect lands exactly
    # ON WIDE_FIT_FRAC (0.9200000000000001 in float), and its fit_ok
    # already carries this tolerance — a verdict function that is
    # STRICTER than the law it re-checks would convict the law's own
    # correct output (the 92% overview failed its own fit for 1e-16;
    # caught at self-check, no GPU paid). Tamper perturbations move
    # fracs by 1e-2+, orders above this epsilon, so the teeth stay.
    return max_dim_frac is None or px["maxdim_frac"] <= max_dim_frac + 1e-9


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
            hits.append(o.get("name") or f"occluder#{o['i']}")
    return {"tested": len(occluders), "excluded": sorted(exclude_i),
            "hits": hits, "ok": not hits,
            "limits": OCCLUSION_LIMITS_NOTE}


# ------------------------------------------------- THE visibility set
# WHY (round three, the author's 2026-12-02 review + a corridor probe
# EXECUTED on the composed USD with the row builder that SHIPS —
# out/e41c3_probes/veg_honest.log): the 778 geom_npz boxes are NOT
# the visible world. law_world hides the map prims those boxes were
# measured from and stands a law cube in each — but the composed map
# carries MORE: the scan finds 1490 visible prims where the manifest
# knows 778 (220 more are law-hidden). The probe named what actually
# sat on the rejected rays: Church_Roof 2.5 m from the 04_push_rover
# ray, House_6/Roof/Pad on the 05_site ray (SUBJECT content — the
# pile IS the house), and NOTHING within 6 m of the 03_camera_rover
# ray. The author's "tree branches" over 03 is NOT reproducible from
# stage geometry and stays a human-pending look, never an asserted
# arithmetic hit — the round-two probe that claimed branch boxes on
# all four rays CRASHES on this build before printing one number
# (veg_rerun.log), and RuralNE holds no trees to branch (veg_names
# .log); its corridor claims are stricken along with them. What
# survives forensics is the class the scan was built for: roofs,
# pads and piles the 778 boxes never measured. Those prims stay
# VISIBLE (RTX draws them, the author's eyes read them) while the
# occlusion law never saw them — "occlusion hits: []"
# was arithmetically correct against the boxes it was given, and the
# box set was the wrong world. A check that certifies a model of the
# scene instead of the scene is the fixture-that-is-not-production law
# again, at stage scale. THE FIX IS A SCAN, not a bigger manifest: the
# manifest is PINNED evidence (digest-bound) and must never move for a
# camera's benefit; the window reads what is actually visible, names
# every blocker by PRIM PATH, stores the scanned boxes in report.json,
# and the CPU recheck replays the SAME arithmetic over the STORED set
# (provenance limit stated: the auditor re-checks the arithmetic, the
# scan's completeness on the real stage is executed by --gfx-check
# against the REAL composed USD — production path, not a lookalike).

# THE provenance sentence, ONE string as DATA (the house law again):
# rayset_clear's own result carries it, the window copies it into the
# report, meta.occlusion_limits IS it, and the CPU recheck compares
# every copy against THIS constant — four ends, one spelling, no
# drifting paragraph describing the law it is supposed to prove.
OCCLUSION_LIMITS_NOTE = (
    "STAGE-SCANNED visible prims (the manifest's law boxes ride "
    "inside that set; the FULL row list is committed in "
    "meta.visibility_scan so the CPU recheck replays the identical "
    "rays) + the terrain height field sampled at 2 m BETWEEN cam "
    "and subject (src/world.py ground_at over the paths named in "
    "meta; terrain lives in THIS arithmetic, never in the box set); "
    "prims hidden by the stage's own visibility flags are skipped; "
    "the 778-box-only set was the round-two blind spot (the executed "
    "corridor scan named map roofs and pads the boxes never "
    "measured); subject points UNDER the ground field are EXCLUDED "
    "and COUNTED as buried — a ray to a buried corner is a ray "
    "underground — and terrain sampling CLIPS at the subject box's "
    "own entry parameter, so the ground a subject stands in never "
    "convicts its own shot")

VIS_SKIP_PATH_PREFIXES = ("/PlaybackAgents", "/PlaybackCams", "/Beacons",
                          "/PresentationAmbient", "/EvidenceLights",
                          "/root/World_v1/Terrain")
# THE TERRAIN MESH rides the skip list on PURPOSE: its single prim
# spans the whole map, so as an AABB it swallows every ray (the
# executed preflight probe: EVERY ray, including the placement
# ladder's own winner, "hit" WorldTerrainMesh) — a coarse over-
# approximation that convicts every shot, the inverse of the honest
# test. Terrain occlusion is already a LAW: the ground height field
# sampled at 2 m along the ray (rayset_clear's ground= input, the
# same src/world.py law the evidence path uses). Skipping the mesh
# from the BOX set is not ignoring terrain; it is keeping terrain in
# its own arithmetic. Measured 2026-12-02 on the real composed USD,
# one probe before any preflight saw this function.
# /Beacons and our own paint are SKIPPED for a reason stated in the
# report, not silently: beacons are translucent PRESENTATION columns
# (they must never count as blockers — the site shot's beacon sits AT
# its subject by construction); /PlaybackAgents is the subject itself
# (the interior test below still keeps a NON-subject agent visible in
# the set for scenery honesty? NO — agents ride heading ops and are
# bodies, not scenery: skipped, stated).

def box_interior(box, subj_lo, subj_hi, eps=0.25):
    """True when a blocker box's CENTER sits inside the SUBJECT box —
    subject content is never a blocker of its own shot (the debris
    pile occluding its own marker IS the mission's physical claim; the
    41b exclude-by-index list hard-coded exactly that — the center
    test generalizes it to the scanned set, and the report prints
    which blockers it skipped and why)."""
    cx = (box[0] + box[1]) / 2.0
    cy = (box[2] + box[3]) / 2.0
    cz = (box[4] + box[5]) / 2.0
    return (subj_lo[0] - eps <= cx <= subj_hi[0] + eps
            and subj_lo[1] - eps <= cy <= subj_hi[1] + eps
            and subj_lo[2] - eps <= cz <= subj_hi[2] + eps)


def _corridor_cross(p0, p1, lo, hi):
    """cheap AABB-vs-segment-bounds reject BEFORE the slab test (the
    scan set runs ~1400 boxes x ~56 candidates x 9 rays in the search;
    the slab test is exact but not free — the corridor reject is this
    law's ONLY perf note, and it can never reject a real hit: a box
    the segment crosses overlaps the segment's own bounds)."""
    for k in range(3):
        a, b = p0[k], p1[k]
        s0, s1 = (a, b) if a <= b else (b, a)
        if hi[k] < s0 or lo[k] > s1:
            return False
    return True


def _seg_box_entry(p0, p1, lo, hi):
    """the ray-parameter (0..1) at which segment p0->p1 ENTERS the
    box — Liang-Barsky's entry slab, FULL window test: 1.0 when the
    segment never enters (parallel outside a slab, or the windows
    disjoint). Pure arithmetic, pinned by teeth below."""
    tmin, tmax = 0.0, 1.0
    for k in range(3):
        d = p1[k] - p0[k]
        if abs(d) < 1e-12:
            if p0[k] < lo[k] or p0[k] > hi[k]:
                return 1.0
            continue
        t0 = (lo[k] - p0[k]) / d
        t1 = (hi[k] - p0[k]) / d
        if t0 > t1:
            t0, t1 = t1, t0
        if t0 > tmin:
            tmin = t0
        if t1 < tmax:
            tmax = t1
        if tmin > tmax:
            return 1.0
    return max(0.0, min(tmin, 1.0))


def rayset_clear(cam_pos, pts, boxes, subj_lo=None, subj_hi=None,
                 ground=None):
    """the visibility half of 'robust camera framing checks based on
    projected actor bounds and visibility' (the round-three brief).
    Rays: cam -> the subject AABB CENTER and all EIGHT corners (the
    old single cam->target ray was the 'merely target-point
    projection' the brief says to replace: a ray past the center can
    sail between two thin blockers while a corner sits behind one).
    boxes: scan rows {path, lo, hi}; subject-interior rows skipped
    when a subject box is given; ground: optional callable
    ground(x, y) -> terrain z (the 2 m sample law — a ray that dips
    below the terrain is blocked by the ground itself, the height
    field the 41b check only ever *stated* as a limit; when a
    subject box is given the sampled span CLIPS at the ray's entry
    into it — terrain occludes when it stands BETWEEN cam and
    subject, it never convicts a subject for the ground it sits on).
    A subject POINT that sits under the ground field (a pile box
    bottom measured 27.69 while the field there is ~28-30 — the
    pile half-stands in its own crash hollow) is NOT observable:
    demanding a ray to it demands a ray underground, and the
    measured REAL stage convicted all 56 site candidates that way.
    Buried points are EXCLUDED from the rayset and COUNTED in the
    result ("buried": n) — stated, never silently relaxed; if every
    subject point is buried the subject is underground and ok is
    FALSE with the reason NAMED in hits.
    -> {"rays": n_tested, "buried": n_excluded, "tested": len(boxes),
        "hits": [names], "terrain_hits": n_ground_blockers,
        "ok": bool}"""
    hits, terr, buried, tested_n = [], 0, 0, 0
    for pt in pts:
        if ground is not None and subj_lo is not None:
            g_pt = ground(pt[0], pt[1])
            if g_pt < 1e8 and pt[2] < g_pt - BURIED_EPS_M:
                buried += 1
                continue
        tested_n += 1
        for bx in boxes:
            lo, hi = bx["lo"], bx["hi"]
            if subj_lo is not None and box_interior(
                    (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]),
                    subj_lo, subj_hi):
                continue
            if not _corridor_cross(cam_pos, pt, lo, hi):
                continue
            if seg_hits_box(cam_pos, pt, lo, hi):
                nm = bx.get("path") or "?"
                if nm not in hits:
                    hits.append(nm)
        if ground is not None:
            # THE CLIP, round three, measured on the REAL composed
            # USD: terrain occlusion means terrain BETWEEN the cam
            # and the subject — so the sampled span ends at the
            # ray's ENTRY into the subject box. Without it, the site
            # placement's ONLY failing clause was a ray into the
            # pile's own bottom corner (a manifest-measured box
            # bottom 27.69 vs height-field ~28.4 — the pile sits ON
            # the ground, and a box bottom the field rounds above
            # became a phantom hill that convicted every candidate).
            # This is box_interior's terrain twin: subject content —
            # including the ground it stands on — is never a blocker
            # of its own shot. NO subject box -> no clip (the
            # self-check's bare-ray teeth keep testing the field
            # along the WHOLE segment).
            f_hi = (_seg_box_entry(cam_pos, pt, subj_lo, subj_hi)
                    if subj_lo is not None else 1.0)
            dx = pt[0] - cam_pos[0]
            dy = pt[1] - cam_pos[1]
            dz = pt[2] - cam_pos[2]
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            n = max(2, int(ln * f_hi / TERRAIN_SAMPLE_M))
            # (INDENT FIXED, caught by the ridge tooth: my first
            # draft computed x,y,z,g OUTSIDE the sample loop — the
            # loop only ever set f, so the "2 m sampling" tested ONE
            # sample (the last) per ray, and a dip anywhere ELSE
            # sailed through. The flat/hill/off-grid fixtures were
            # single-RAY tests with near-CONSTANT z, so they passed
            # either way: a fixture cannot catch a law that only
            # runs at the point the fixture already got right. The
            # break now exits the SAMPLE loop (one terrain_hit per
            # ray), not the ray loop.)
            for j in range(1, n):          # endpoints exempt: the cam
                f = j / float(n) * f_hi    # is above its ground by
                x = cam_pos[0] + dx * f    # its own clearance law;
                y = cam_pos[1] + dy * f    # the subject sits on/
                z = cam_pos[2] + dz * f    # above its own
                g = ground(x, y)
                if g >= 1e8:
                    continue       # off the height grid: the World
                                   # law returns 1e9 outside it
                                   # (src/world.py ground_at,
                                   # VERIFIED) — unreachable, NEVER
                                   # a blocker (outside != under-
                                   # ground)
                if z < g - 1e-6:
                    terr += 1
                    break
    if tested_n == 0:
        hits.append("SUBJECT-BURIED: every subject point under the "
                    "ground field — a camera cannot film underground")
    return {"rays": tested_n, "buried": buried,
            "tested": len(boxes), "hits": hits,
            "terrain_hits": terr, "ok": not hits and not terr,
            "limits": OCCLUSION_LIMITS_NOTE}


# ------------------------------------------------------------- report
# ------------------------------------------------------ placement laws
# ROUND THREE (the author's 2026-12-02 pixel review): "Fix camera
# distance, elevation, orientation, near clipping, and foliage
# occlusion… Ensure close-up subjects occupy a substantial, useful
# portion of the frame without clipping." The 41b laws placed the
# camera by FIXED standoffs (22/30 m behind, 26 m at the site) — the
# batch proved what that measures: 13-15% subjects at green checks.
# These laws PLACE by aperture arithmetic and then VERIFY in the same
# arithmetic the verdict rides — a SEARCH over a deterministic
# candidate ladder, first full-pass wins, so the window and the CPU
# recheck replay the SAME choice from the SAME inputs (one law, N
# measurements — the drift the entry keeps getting bitten by stays
# impossible). NO candidate passing all checks never hides it: the
# best partial is chosen AND its failed check names ride the report.

# the nominal body boxes (the paint law's OWN footprint, stated as
# data): the video path has no stage measurement per frame, so it
# places from these; --gfx-check item 12 MEASURES the built children
# and pins built-AABB == nominal within 0.25 m (executed, installed
# pxr) — if the builder drifts from the nominal, the camera law would
# be framing the wrong box and the CPU preflight says so BEFORE the
# author pays a GPU minute. Offsets ride the agent's pose (the body
# Xform origin).
# ROUND THREE re-derived these against the ROUND-THREE paint law
# (author's brief: recognizable reasonably-scaled quadrotor with
# arms/rotors; rovers with WHEELS; camera rover with a VISIBLE camera;
# push rover with a FRONT BLADE); the roles come from ground_tag
# below, i.e. from the fleet LEDGER flags, never from a guess. There
# is no more plain "ground": a nominal that brackets BOTH roles
# frames a push rover 1.7 m of air too high (the fill % a pixel
# review will see), and a law that cannot say which body it is
# framing is the drift class again.
# AND item 12 EXECUTED and CORRECTED them: my first draft hand-wrote
# "uav x reaches 4.25 for the nose cone apex" (cone base 1.8 + height
# 2.4 — but the Ry(90) cone's apex is local +h/2, so the apex lands
# at 3.0, BEHIND the rotor disc edge 3.15) and a symmetric +-2.75
# ground box from the OLD skirt layout, while round three's wheels
# stop at x -1.95 and the eye rover's mast+cam_head at x 1.15/z 4.15.
# A 1.1-1.6 m phantom box around a 3 m body is exactly what the
# camera law would frame wrong — the gate that exists to catch this
# caught IT, on its first run. The values below are the measured
# footprints (+-0.05 slack); the +-0.25 executed pin stays armed for
# the NEXT edit.
NOMINAL_MEASURE_TOL_M = 0.25      # --gfx-check item 12: the BUILT
                                  # body's world AABB vs this table,
                                  # per side, at yaw 0 — a built box
                                  # the camera does NOT frame is
                                  # air in the still (this tolerance
                                  # is what convicted my own
                                  # hand-written table on its first
                                  # run)
# (AND the executed gate corrected it a SECOND time when I re-ran
# it: the uav's top is the nose CONE's circular base (radius 0.6 ->
# z 0.6), not the rotor discs at 0.475; and the eye rover's x-hi is
# the +X WHEEL (1.95), not the cam_head (1.15) — I had again written
# the tool and forgotten the base silhouette. Two rounds of "I
# wrote the interesting part and forgot the boring one" — exactly
# what the measurement is for. The c2 0.2 slack is a DELIBERATE
# margin for a fixed node; the tolerance pin stays armed either
# way.)
CINE_NOMINAL_BOX = {
    "uav":         ((-3.2, -3.2, -1.25), (3.2, 3.2, 0.65)),
    "ground_push": ((-2.05, -1.75, 0.0), (2.75, 1.75, 2.6)),
    "ground_eye":  ((-2.05, -1.75, 0.0), (2.05, 1.75, 4.25)),
    "c2":          ((-3.0, -3.0, 0.0), (3.2, 3.2, 7.5)),
}


def ground_tag(fleet_entry):
    """ONE role law (round three): the rovers' TOOLS come from the
    fleet LEDGER, not from a shot label — isaac_eye (the agent whose
    camera captures are credited in the ledger — rover_b on v2_cut)
    gets mast+cam_head; work_action (push_debris — rover_a, and
    rover_b too) gets the blade. EYE is checked FIRST because the
    round-three brief's visual claim for an eye rover is "a visible
    camera" (that IS its credited role), and a rover that both sees
    and shoves reads best as the eye it is audited as. None = base
    rover (wheels+chassis+cabin only). visual_playback builds, _diag
    associates and --gfx-check executes all THREE off this one tag —
    CINE_PARTS cannot drift from the fleet any more than the camera
    can drift from CINE_PARTS."""
    if fleet_entry.get("isaac_eye"):
        return "eye"
    if fleet_entry.get("work_action"):
        return "push"
    return None


def body_kind(kinds, roles, agent):
    """ONE resolution of (fleet kind, ledger role tag) -> the
    CINE_NOMINAL_BOX / CINE_PARTS key that agent's paint law uses —
    the camera law (below), the builder, the burned name tags and
    _diag's association check ALL call this; four hand-written if-
    chains agreeing by luck is exactly how a camera ends up framing a
    box no geometry has."""
    k = (kinds or {}).get(agent)
    if k in ("uav", "c2"):
        return k
    tag = (roles or {}).get(agent)
    return "ground_" + (tag if tag in ("eye", "push") else "push")


def nominal_box(pose, kind):
    """the CINE_NOMINAL_BOX of a kind at a pose row, ROTATED BY THE
    ROW'S YAW (offset law, not a guess: the offsets are pinned against
    the BUILT bodies by --gfx-check at yaw 0; apply() drives every
    body through heading_orient — an upright spin about WORLD Z — so
    the BUILT world AABB is the yaw-rotated footprint, and a
    round-THREE axis-aligned box mis-framed every turned rover by up
    to half its blade length: the push nominal is +2.75/-2.05 in
    local x, 4.8 m of blade that swings with heading. The rotated
    AABB uses the |M| rule (exact, one line per axis; a corner
    rotate-and-hull would agree, |M| is just the closed form). The
    recheck replays THIS from the same pose row, so the measured-vs-
    nominal pin (which the round-three run failed for other reasons
    and which is now UN-EXEMPTED for wide too) compares apples."""
    lo, hi = CINE_NOMINAL_BOX[kind]
    c = ((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0,
         (lo[2] + hi[2]) / 2.0)
    e = ((hi[0] - lo[0]) / 2.0, (hi[1] - lo[1]) / 2.0,
         (hi[2] - lo[2]) / 2.0)
    yr = math.radians(pose[3])
    cy, sy = math.cos(yr), math.sin(yr)
    cx = pose[0] + cy * c[0] - sy * c[1]
    cyy = pose[1] + sy * c[0] + cy * c[1]
    hx = abs(cy) * e[0] + abs(sy) * e[1]
    hy = abs(sy) * e[0] + abs(cy) * e[1]
    return ((cx - hx, cyy - hy, pose[2] + c[2] - e[2]),
            (cx + hx, cyy + hy, pose[2] + c[2] + e[2]))


def _candidate_pos(cx, cy, cz, az_deg, dh, elev_deg, ground):
    """the pose of ONE candidate; the terrain clearance law RAISES the
    lens (never buries it, never silently accepts): a candidate whose
    computed height lands under (its ground + CAM_ABOVE_GROUND_M) is
    lifted to exactly that floor. The lift rides the report as
    lift_m; framing/visibility are re-MEASURED from the raised pose
    below, so verdict and pixels still agree exactly — and if the
    lift breaks the framing band the candidate FAILS like any other
    (a hill the camera must climb over is scenery talking, and the
    ladder keeps trying)."""
    az = math.radians(az_deg)
    el = math.radians(elev_deg)
    pos = [cx + dh * math.cos(az), cy + dh * math.sin(az),
           cz + dh * math.tan(el)]
    lift = 0.0
    if ground is not None:
        gz = ground(pos[0], pos[1])
        if gz < 1e8 and pos[2] < gz + CAM_ABOVE_GROUND_M:
            lift = gz + CAM_ABOVE_GROUND_M - pos[2]
            pos[2] = gz + CAM_ABOVE_GROUND_M
    return tuple(pos), lift


def solve_d0(center, box, base_az_deg, optics, res, mode):
    """the aperture-solved stand-off distance for a mode's target fill
    frac (ENTRY 8W factor-out: the pinhole law place_closeup solved
    inline — d0 = focal*span/(aperture*target), then the BOTH-AXES
    one-step refinement frac~1/d measured at the base bearing — now
    ONE function feeding place_closeup AND the hover-follow track
    (isaac/follow_law). The 8N both-axes correction (the horizontal-
    only solve under-solved the 30 deg look-down and landed the
    subject over the ceiling — measured 48.0% with every other check
    green) rides here unchanged; a second copy elsewhere is the
    drift this repo keeps being bitten by."""
    lo, hi = box
    corners = aabb_corners(lo, hi)
    span = max(hi[k] - lo[k] for k in range(3))
    cx, cy = center[0], center[1]
    cz = (lo[2] + hi[2]) / 2.0
    look = (cx, cy, cz)
    focal, apw_h, _apw_v = optics
    elev = CLOSE_ELEV_DEG.get(mode, CLOSE_ELEV_DEG["follow"])
    _f_lo, _f_hi, f_target = band_for(mode)
    d0 = focal * span / (apw_h * f_target)
    if d0 > 0.0:
        _dh0 = d0 * math.cos(math.radians(elev))
        _pos0, _ = _candidate_pos(cx, cy, cz, base_az_deg, _dh0, elev,
                                  None)
        _px0 = project_bbox_px(corners, _pos0, look, optics, res)
        if _px0["frustum_ok"] and _px0["maxdim_frac"] > 0.0:
            d0 *= _px0["maxdim_frac"] / f_target
    return d0


def place_closeup(center, box, base_az_deg, optics, res, mode="follow",
                  ground=None, blockers=None, near=0.5, far=2.0e4,
                  sun_az_deg=None):
    """ONE close-up placement law (follow AND site — same law,
    different base bearing/elevation). center/box = the measured
    subject (window, recheck) or the nominal (video); optics =
    (focal_mm, apw_h, apw_v) exactly as the renderer sets them;
    blockers = scan rows [{path, lo, hi}] (None -> visibility check
    SKIPPED, stated in the returned dict — a synthetic check without
    a stage scan cannot claim it); ground = callable (x,y)->z (None
    -> terrain check skipped, same rule).
    -> dict {pos, look, az_deg, dh_m, cand, px, checks, failed,
       visibility} — cand = (dist_idx, az_idx) INTO the ladder (the
       recheck replays exactly this); checks is the six-check dict the
       verdict rides; failed is [] only for a full pass.
    Candidate order: base distance band first, ALL bearings before a
    distance step. ROUND FOUR adds sun_az_deg (None = the round-three
    walk, exactly): when set, the bearing walk ORDERS bearings by
    circular distance to the sun side first — the camera films faces
    the map's own sun lights, not the shadow side that made the 15:51
    camera-rover still read "excessive shadow" — with the ORIGINAL
    ladder index breaking every tie, so the walk is still a total
    order and the recheck replays it from inputs.sun_az_deg. "Behind
    the agent on its own heading" survives as the BASE bearing (the
    ladder's origin), demoted from first-by-position to one candidate
    among the walk. Deterministic by construction."""
    lo, hi = box
    corners = aabb_corners(lo, hi)
    cx, cy = center[0], center[1]
    cz = (lo[2] + hi[2]) / 2.0          # aim at the BOX center, not
    focal, apw_h, apw_v = optics        # a hand-picked eye height —
    look = (cx, cy, cz)                 # projected-bounds framing is
    optics3 = (focal, apw_h, apw_v)    # the brief's law
    elev = CLOSE_ELEV_DEG.get(mode, CLOSE_ELEV_DEG["follow"])
    pts = [center] + corners
    # ENTRY 8N: the band is MODE-LOOKED-UP (band_for), never one
    # global edge — follow places at its medium-distance target,
    # site at the close-up target, and every scorer (window, --diag
    # recheck, report, CPU tests) reads the SAME edges.
    f_lo, f_hi, f_target = band_for(mode)
    # ENTRY 8W: the d0 solve (pinhole + 8N both-axes refinement, the
    # full history in its docstring) moved WHOLE into solve_d0 so the
    # hover-follow track (isaac/follow_law) and this ladder share ONE
    # standoff law; the DIST_CANDS ladder still fine-tunes around it.
    d0 = solve_d0(center, box, base_az_deg, optics3, res, mode)
    # the deterministic walk order (see docstring): a total order,
    # independent of dict/set iteration anywhere:
    az_walk = list(range(len(AZ_CANDS)))
    if sun_az_deg is not None:
        def _sun_dist(ai):
            d = (base_az_deg + AZ_CANDS[ai] - float(sun_az_deg)
                 + 180.0) % 360.0 - 180.0
            return abs(d)
        az_walk.sort(key=lambda ai: (_sun_dist(ai), ai))
    best = None
    best_key = None
    for di, md in enumerate(DIST_CANDS):
        dh = d0 * md * math.cos(math.radians(elev))
        for slot, ai in enumerate(az_walk):
            off = AZ_CANDS[ai]
            az = base_az_deg + off
            pos, lift = _candidate_pos(cx, cy, cz, az, dh, elev,
                                       ground)
            px = project_bbox_px(corners, pos, look, optics3, res)
            checks = {
                "frustum": bool(px["frustum_ok"]),
                "clip": bool(clip_ok(px, near, far)),
                "framing": bool(framing_ok(px, res, f_lo, f_hi)),
                "centered": bool(centered_ok(px, res)),
                # 8N: the lens POSITION is checked, not just the rays
                # from it (a lens inside a canopy/trunk/robot shape is
                # the author's "camera intersects geometry" class).
                "cam_clear": bool(cam_clear_ok(pos, box, blockers)),
            }
            vis = (rayset_clear(pos, pts, blockers, lo, hi, ground)
                   if blockers is not None else None)
            checks["visibility"] = (vis["ok"]
                                    if vis is not None else True)
            failed = sorted(k for k, v in checks.items() if not v)
            key = (len(failed),
                   abs(px["maxdim_frac"] - f_target), di, ai)
            cand = {"pos": pos, "look": look, "az_deg": az,
                    "dh_m": dh, "cand": (di, ai), "px": px, "lift_m":
                    lift, "checks": checks, "failed": failed,
                    "visibility": vis, "elev_deg": elev,
                    "visibility_skipped": blockers is None,
                    "terrain_skipped": ground is None}
            if not failed:
                return cand            # first full pass wins,
                                       # ladder order — deterministic
            if best is None or key < best_key:
                best, best_key = cand, key
    return best                        # a partial: failed names ride
                                       # the report; never hidden


def place_wide(box, optics, res, az_deg=180.0, elev_deg=25.0,
               ground=None):
    """the WIDE fit law, replaced whole (the 41b wide_cam fit the 2-D
    radius but multiplied frame coverage by cos(elev) — the real
    batch overflowed at onframe_frac 0.65 with framing_ok TRUE: the
    union-AABB-corners lesson again, one notch up). BISECT the
    ground distance so the projected cluster bbox spans <= WIDE_FIT_
    FRAC of the long side: the CLOSEST pose that still fits, i.e. the
    largest honest agents an overview of the whole cluster can show.
    ROUND FOUR: the production call passes az_deg = SUN_AZ_DEG — the
    overview stands on the sun side too (one lighting story across the
    batch, the author's item 4 applies to every still); az 180 (41b's
    "south of the cluster looking north") stays as the DEFAULT and as
    the synthetic-tooth spelling. With per-axis maxdim_frac the bisect
    also now fits the VERTICAL extent honestly (a uav at 93 m inside a
    wide box used to be scoreable as a long-side fraction only). The
    FRAMING is ledger geometry."""
    lo, hi = box
    corners = aabb_corners(lo, hi)
    cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
    cz = (lo[2] + hi[2]) / 2.0
    look = (cx, cy, cz)
    el = math.radians(elev_deg)
    azr = math.radians(az_deg)

    def frac_at(dh):
        pos = (cx + dh * math.cos(azr), cy + dh * math.sin(azr),
               cz + dh * math.tan(el))
        px = project_bbox_px(corners, pos, look, optics, res)
        return px["maxdim_frac"] if px["frustum_ok"] else 9.0, pos, px

    a, b = 20.0, 6000.0
    fa, _, _ = frac_at(a)
    fb, _, _ = frac_at(b)
    if fa <= WIDE_FIT_FRAC:            # a tiny cluster fits at the
        dh = a                         # nearest legal pose already
    elif fb > WIDE_FIT_FRAC:           # even 6 km cannot fit it:
        dh = b                         # land at the far edge and let
    else:                              # the fit_ok check SHOUT (never
        for _ in range(60):            # a silently broken fit)
            m = (a + b) / 2.0
            fm, _, _ = frac_at(m)
            if fm > WIDE_FIT_FRAC:     # frac DECREASES with distance:
                a = m                  # need FARTHER -> raise the low
            else:                      # bound; else lower the high
                b = m
        dh = b
    _, pos, px = frac_at(dh)
    return {"pos": pos, "look": look, "az_deg": az_deg, "dh_m": dh,
            "px": px, "elev_deg": elev_deg,
            # frustum_ok first: at the far edge a cluster wider than
            # the map has corners BEHIND the cam — project_bbox_px
            # then yields an EMPTY bbox (maxdim_frac 0.0), which a
            # naked frac compare would read as a perfect fit. An
            # unprojectable wide shot is a fit FAILURE, named. (The
            # huge-cluster tooth caught this of all places.)
            "fit_ok": bool(px["frustum_ok"]) and px["maxdim_frac"]
            <= WIDE_FIT_FRAC + 1e-9}


def wide_fallback_cand(t, mission, kinds, cine_res, roles, ground):
    """ENTRY 8N, requirement 5: when NO angle in a follow/site ladder
    is clear (a rover parked in its own tree), the segment films the
    SAFE WIDER camera instead of shooting through the failure — the
    SAME place_wide fit an overview segment gets, RE-FIT at this
    instant (the cluster moved since the cut). ONE function so the
    window's _cine_place and camera_for_shot (the recheck replay)
    compute the IDENTICAL fallback pose from the SAME inputs; the
    failed close-up cand rides in the returned cand's "fallback_of"
    field so the WHY survives into report.json."""
    import cine_law
    bx = wide_box(mission, kinds, roles, t)
    cand = place_wide(bx, (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
                           cine_law.apw_v(cine_law.WIDE_APW_H,
                                          cine_res)),
                      cine_res, az_deg=SUN_AZ_DEG, ground=ground)
    cand["inputs"] = {"mode": "wide_fallback",
                      "base_az_deg": SUN_AZ_DEG,
                      "box": [list(bx[0]), list(bx[1])],
                      "optics": [cine_law.WIDE_FOCAL,
                                 cine_law.WIDE_APW_H,
                                 cine_law.apw_v(cine_law.WIDE_APW_H,
                                                cine_res)]}
    return cand


def camera_for_shot(shot, mission, kinds, cine_res, box=None,
                    ground=None, blockers=None, roles=None,
                    return_placement=False):
    """thin wrapper over the placement laws returning the
    (pos, look, focal, apw_h, apw_v) TUPLE the tuple-comparators
    (window law-check, recheck camera law) consume; the placement
    DICT (cand/failed/visibility) is what the report carries, and
    place_closeup/place_wide return it. Same inputs -> same output at
    BOTH call sites — that is the whole drift-proof design: pass the
    SAME box/ground/blockers in and the recheck replays the window's
    choice exactly. ENTRY 8N: close-ups honor the WIDE FALLBACK law —
    a candidate with failed checks films the safe wider camera, so
    the replayed pose equals what the pixels obeyed. return_placement
    additionally yields (tuple, closeup_cand, failed_names_or_None)
    for --diag scoring; default stays the bare tuple."""
    import cine_law
    if "refused" in shot:
        return None
    t = shot["t"]
    if shot["mode"] == "follow":
        p = mission.pose_at(shot["subject"], t)
        if p is None:
            return None
        # one mapping (body_kind): unknown-role rover -> the SHORTER
        # push nominal — backing off more is recoverable, crowding a
        # mast out of frame is not; stated in body_kind, not guessed
        # here
        bx = box if box is not None else nominal_box(
            p, body_kind(kinds, roles, shot["subject"]))
        center = ((bx[0][0] + bx[1][0]) / 2.0,
                  (bx[0][1] + bx[1][1]) / 2.0,
                  (bx[0][2] + bx[1][2]) / 2.0)
        _fopt = (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                 cine_law.apw_v(cine_law.FOLLOW_APW_H, cine_res))
        cand = place_closeup(center, bx, p[3] + 180.0, _fopt,
                             cine_res, mode="follow", ground=ground,
                             blockers=blockers, sun_az_deg=SUN_AZ_DEG)
        return _finish_shot(cand, "follow", t, mission, kinds,
                            cine_res, roles, ground,
                            return_placement, _fopt)
    if shot["mode"] == "site":
        bx = box if box is not None else site_nominal_box(
            mission, shot["subject"], t)
        if bx is None:
            return None
        center = ((bx[0][0] + bx[1][0]) / 2.0,
                  (bx[0][1] + bx[1][1]) / 2.0,
                  (bx[0][2] + bx[1][2]) / 2.0)
        # BASE bearing = the site bearing 41b chose (SITE_AZ_DEG): the
        # cut's geography stays readable (the camera stands off the
        # side the segment opened on) — but the fixed bearing is now
        # candidate ZERO, not the answer: the rejected batch showed
        # that exact bearing staring into House_6's glowing flank.
        _sopt = (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
                 cine_law.apw_v(cine_law.SITE_APW_H, cine_res))
        cand = place_closeup(center, bx, cine_law.SITE_AZ_DEG,
            _sopt,
            cine_res, mode="site", ground=ground, blockers=blockers,
            sun_az_deg=SUN_AZ_DEG)
        return _finish_shot(cand, "site", t, mission, kinds,
                            cine_res, roles, ground,
                            return_placement, _sopt)
    # wide (round four: the MISSION-AREA box — mobile hands' nominal
    # boxes at the shot instant + marker cubes, NOT the union of every
    # recorded row ever; that old box put the 300 m-away c2 in the
    # subject and the fit had to back off until the hands were smudges)
    import cine_law
    bx = box if box is not None else wide_box(mission, kinds, roles, t)
    cand = place_wide(bx, (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
                           cine_law.apw_v(cine_law.WIDE_APW_H,
                                          cine_res)),
                      cine_res, az_deg=SUN_AZ_DEG, ground=ground)
    tup = (cand["pos"], cand["look"], cine_law.WIDE_FOCAL,
           cine_law.WIDE_APW_H,
           cine_law.apw_v(cine_law.WIDE_APW_H, cine_res))
    return tup if not return_placement else (tup, cand, None)


def _finish_shot(cand, mode, t, mission, kinds, cine_res, roles,
                 ground, return_placement, opt3):
    """the ONE close-up exit of camera_for_shot: a clean candidate
    returns its own pose; a candidate with ANY failed check applies
    the ENTRY 8N WIDE FALLBACK (wide_fallback_needed) and returns the
    SAFE wider pose — the same function the window calls, so replay
    and pixels cannot drift."""
    import cine_law
    fb = wide_fallback_needed(cand, mode)
    if fb is None:
        tup = (cand["pos"], cand["look"], opt3[0], opt3[1], opt3[2])
        return tup if not return_placement else (tup, cand, None)
    wc = wide_fallback_cand(t, mission, kinds, cine_res, roles,
                            ground)
    wc["fallback_of"] = {"mode": mode, "failed": list(fb),
                         "closeup_pos": list(cand["pos"])}
    tup = (wc["pos"], wc["look"], cine_law.WIDE_FOCAL,
           cine_law.WIDE_APW_H,
           cine_law.apw_v(cine_law.WIDE_APW_H, cine_res))
    return tup if not return_placement else (tup, cand, fb)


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
             f"- laws: {', '.join(meta['law_files'])}  |  era tag: "
             f"`{meta.get('laws_era', '?')}`  |  "
             f"subject BAND: {meta['min_subject_maxdim_frac']}..{meta.get('close_frac_hi', '?')} of the matched frame axis (width vs width, height vs height) "
             f"(close-ups place toward {meta.get('close_target_frac', '?')}, the wide fits <= {meta.get('wide_fit_frac', '?')})  "
             f"|  center band: ±{meta['center_band_frac']}  |  "
             f"lens clearance: >= {meta.get('cam_above_ground_m', '?')} m over terrain under it  |  "
             f"follow elevation: {meta.get('close_elev_deg', {}).get('follow', '?')} deg, site {meta.get('close_elev_deg', {}).get('site', '?')} deg  |  "
             f"sun-side bearings tried first (map sun az {meta.get('sun_az_deg', '?')} deg elev {meta.get('sun_elev_deg', '?')} deg)  |  "
             "cameras PLACED by a deterministic candidate ladder "
             "(aperture-solved distance x bearing ladder) — the chosen "
             "candidate index + every failed check ride report.json, "
             "and the CPU recheck REPLAYS the same ladder from the "
             "stored scan set (round three: fixed standoffs measured "
             "13-15% subjects at green checks; the ladder replaces "
             "them. Round four: framing is PER-AXIS — the 15:51 "
             "crash still ran 894 px of subject through a 720 px "
             "frame while a long-side division printed 71.8%)",
             "- column meanings (the reader is a human/LLM with no "
             "repo access): px WxH = projected subject bbox (share "
             "of the LARGER axis share: width/frame width vs "
             "height/frame height · share of that box sitting "
             "inside the frame); clip = every corner's depth inside "
             "the camera's near/far; frustum = EVERY bbox corner IN "
             "FRONT of the camera (renderable) — NOT 'fits inside "
             "the frame': a multi-object subject is a UNION AABB "
             "whose corners are empty space, so a correct wide shot "
             "can legitimately overrun; occlusion = rays to the "
             "subject center + all 8 bbox corners (corners under "
             "the ground field are EXCLUDED and COUNTED as buried — "
             "a ray to a buried corner is a ray underground) vs the "
             "STAGE-SCANNED visible prims — scenery the geom_npz "
             "never measured (trees/houses/benches) is tested too, "
             "the subject's own box is excluded as content, and the "
             "terrain height field is SAMPLED at 2 m along the ray "
             "BETWEEN cam and subject (src/world.py's LOS law), so "
             "relief is no longer a stated-only limit and the "
             "ground a subject stands in never convicts its own "
             "shot; "
             "luma mean = pixel brightness, "
             "NO verdict attached — dark-but-watchable is a human "
             "call, this row is why PENDING below is honest.",
             "",
             "| shot | author label | subject | t (s) | png | px WxH "
             "(max axis % · on-frame) | clip | frustum | occlusion | "
             "assoc | framing | centered | luma mean |",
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
    say(sp[0]["t"] == 310.0 and sp[0]["mode"] == "wide",
        "the overview rides the LAST wide segment's own t0 (the "
        "outcome cut, t=310 here — where the hands have CONVERGED). "
        "ROUND FOUR overruled round one's FIRST-wide pin honestly: "
        "at the first wide t the hands sit at their SPAWN spread and "
        "the fit frames an empty map — the author's item 2 ('the "
        "robots are too small, and too much of the frame is empty') "
        "was the first wide plus cluster_lists, and the review's "
        "eyes outrank my taste about which wide is the establishing "
        "still. The ROWS still choose the instant: the segment's own "
        "t0, never an invented t)")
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
        # the ROLE tags ride the fleet ledger through the ONE law
        # (ground_tag) — same tags the builder paints and _diag
        # associates, so this loop cannot frame a box the paint law
        # never built
        roles = {a: ground_tag(m.scen["fleet"][a])
                 for a in m.scen["fleet"]}
        for s in rsp:
            cam = camera_for_shot(s, m, k, res, roles=roles)
            say(cam is not None, f"{s['shot_id']}: the camera law "
                                 "recomputes from the ledgers")
            foc, aph, apv = cam[2], cam[3], cam[4]
            opt = (foc, aph, apv)
            # THE SAME SUBJECT BOX THE PLACER AIMS AT (round three —
            # this very block used to hand-build its own marker+-3 m /
            # span-centered boxes and score the camera that
            # camera_for_shot had placed against DIFFERENT boxes:
            # 23.9% vs the ladder's real 61.8%, an XX that was a bug
            # in the CHECK, not the law. One law, one box, both ends.)
            if s["mode"] == "follow":
                p = m.pose_at(s["subject"], s["t"])
                box = nominal_box(p, body_kind(k, roles,
                                               s["subject"]))
            elif s["mode"] == "site":
                # the measured SUBJECT is the physical crash content —
                # the marker and the debris pile; the 90 m presentation
                # BEACON deliberately overruns the frame at close range
                # (it is a locatable aid, not the subject), so it is
                # checked for existence/position, never for clip/
                # frustum (a law that a correct shot must fail is a
                # wrong law — this one isn't).
                box = site_nominal_box(m, s["subject"], s["t"])
            else:
                # the SAME box the placer was aimed at (round four:
                # wide_box = mobile hands + markers at the SHOT's t,
                # read through the one law — this block used to
                # rebuild the cluster_lists union and score the
                # camera that had been placed against a DIFFERENT
                # box; the author's item 2 killed cluster_lists
                # whole, so scoring against a recomputed copy of it
                # would be scoring a fiction)
                box = wide_box(m, k, roles, s["t"])
            px = project_bbox_px(aabb_corners(*box), cam[0], cam[1],
                                 opt, res)
            # shot_id is "overview" but the PLAN's mode string is
            # "wide" (seg modes are wide/follow/site) — an earlier
            # draft of this line compared to "overview", never
            # matched, and silently scored the wide shot against the
            # CLOSE-UP ceiling (0.92 > 0.62 = the XX). Rode the mode
            # set, not one literal.
            if s["mode"] in ("follow", "site"):
                f_lo_r, hi_frac, _t_r = band_for(s["mode"])
            else:
                f_lo_r, hi_frac = MIN_SUBJECT_MAXDIM_FRAC, WIDE_FIT_FRAC
            say(framing_ok(px, res, f_lo_r, hi_frac)
                and clip_ok(px, 0.5, 2.0e4),
                f"{s['shot_id']}: subject spans "
                f"{100 * px['maxdim_frac']:.1f}% of the frame "
                f"(LONGER axis: max(w/width, h/height)) — inside the "
                f"[{100 * f_lo_r:g}%, {100 * hi_frac:g}%] band "
                f"for mode {s['mode']!r} (8N: mode-looked-up; "
                "follow = medium distance + terrain). ROUND FOUR "
                "moved the fraction PER-AXIS: the 15:51 crash_site "
                "row printed 71.8% (maxdim/max-long-side) while a "
                "894 px tall box ran through a 720 px frame — the "
                "old single ratio hid an axis that was 124% of its "
                "own edge (the author's 'large dark structure' was "
                "the pile FILLED edge to edge and past it)")
            if s["mode"] != "wide":
                say(centered_ok(px, res),
                    f"{s['shot_id']}: subject bbox center inside the "
                    "middle band (edge-parked framing would FAIL here)")
        # ENTRY 8N PURE TEETH for the two helpers the author's pixel
        # review made law: cam_clear_ok (the lens itself must be clear
        # — the intersecting-camera defect) and wide_fallback_needed
        # (a failed close-up films the SAFE WIDE camera, never the
        # best partial through a branch). Arithmetic only — no stage,
        # no pxr. pytest tests/test_e8n_cine.py mirrors these; the LAW
        # HOME pins its own arithmetic first.
        _sb = ((0.0, 0.0, 0.0), (2.0, 2.0, 2.0))
        _wl = [{"path": "/Wall", "lo": (4.0, -5.0, -1.0),
                "hi": (6.0, 5.0, 5.0)}]
        say(not cam_clear_ok((5.0, 0.0, 2.0), _sb, _wl),
            "cam_clear_ok: a lens INSIDE a blocker box inflated by "
            f"CAM_CLEAR_M={CAM_CLEAR_M:g} m FAILS — the author's "
            "camera-intersecting-geometry class, refused at the "
            "candidate stage")
        say(cam_clear_ok((12.0, 0.0, 2.0), _sb, _wl),
            "cam_clear_ok: the SAME lens 5 m clear PASSES — the check "
            "bites at the wall, not everywhere (a law every candidate "
            "fails is a wrong law)")
        say(not cam_clear_ok((1.0, 1.0, 1.0), _sb, []),
            "cam_clear_ok: a lens inside the SUBJECT box inflated by "
            f"ROBOT_CLEAR_M={ROBOT_CLEAR_M:g} m FAILS even with zero "
            "blockers — a camera inside the robot films the inside of "
            "the robot")
        _pile = [{"path": "/Occluders/pile", "lo": (1.6, 0.9, 0.9),
                  "hi": (2.4, 1.1, 1.1)}]  # row CENTER inside _sb
        say(cam_clear_ok((2.0, 1.0, 5.0), _sb, _pile),
            "cam_clear_ok: a scan row whose CENTER is inside the "
            "subject is SUBJECT content, never a blocker — the "
            "box_interior skip mirrored here too (the debris pile in "
            "its own shot's box)")
        _tree = [{"path": "/Tree", "lo": (1.6, 0.9, 2.4),
                  "hi": (2.4, 1.1, 3.6)}]  # CENTER outside _sb
        say(not cam_clear_ok((2.0, 1.0, 5.0), _sb, _tree),
            "cam_clear_ok: a NON-interior row at the same spot is NOT "
            "skipped — the skip is per-row GEOMETRY, not a category "
            "exemption (a real tree never gets excused)")
        say(wide_fallback_needed({"failed": []}, "follow") is None
            and wide_fallback_needed(None, "follow") is None,
            "wide_fallback_needed: a CLEAN close-up (or no candidate "
            "at all) keeps its close-up — the fallback never fires "
            "unbidden and never steals a good shot")
        _badf = ["cam_clear", "visibility"]
        say(wide_fallback_needed({"failed": _badf}, "follow") == _badf
            and wide_fallback_needed({"failed": _badf}, "site") == _badf,
            "wide_fallback_needed: a close-up candidate with ANY "
            "failed check returns its failures — the WHY rides the "
            "record into placement[\"fallback_of\"] for the auditor")
        say(wide_fallback_needed({"failed": _badf}, "wide") is None,
            "wide_fallback_needed: the WIDE camera is the SAFE END of "
            "the ladder, never its own fallback (no infinite widen)")
        # the ONE box both ends aim at (site_nominal_box, above): the
        # pile is subject content ONLY while it is PRESENT — the
        # v2_cut manifest carries exactly ONE edit (the t=245 clear
        # of 4 boxes, read not assumed), so at the shot's t=205 the
        # box carries pile AND beams, and after the clear it
        # collapses to the marker CUBE — exactly what the stage
        # draws (round four: the beams entered the box — the 15:51
        # recheck FAIL was them being painted but never nominal —
        # and the marker's own 1.2 m cube replaced its bare POINT).
        s_before = site_nominal_box(m, "crash_w", 205.0)
        s_after = site_nominal_box(m, "crash_w", 300.0)
        mkx = next(x for x in m.man["markers"]
                   if x["name"] == "crash_w")
        mkb = marker_box(mkx)
        pile_u = pile_union(m.man, m.edits[0])
        wps = wreckage_placements(*pile_u)
        crown = max(w["aabb_hi"][2] for w in wps)
        say(s_before and max(b - a for a, b in zip(s_before[0],
                                                   s_before[1])) > 5.0
            and s_after[0] == mkb[0] and s_after[1] == mkb[1],
            "site_nominal_box rides the EDIT law: marker CUBE + pile "
            "+ beams at the shot instant, marker CUBE alone after the "
            "t=245 clear — never a hand-fixed box that outlives its "
            "own edit, never a bare point where the stage draws a "
            f"{mkx.get('size_m', 1.0)} m cube")
        say(all(s_before[0][k] <= pile_u[0][k] + 1e-9
                and s_before[1][k] >= pile_u[1][k] - 1e-9
                for k in range(3))
            and abs(s_before[1][2] - crown) < 1e-9
            and s_before[1][2] > pile_u[1][2] + 0.4,
            "the site box BRACKETS its own wreckage (measured "
            f"probe: pile union {[round(v,2) for v in pile_u[0]]} .. "
            f"{[round(v,2) for v in pile_u[1]]} on the ledger; the "
            f"beam crowns reach z={crown:.2f} ABOVE the pile top, "
            "and the box may OVERHANG the pile edges (long tilted "
            "beams stick out — 67.26 < 68.0 on x) but NEVER falls "
            "short of the pile it contains — the 15:51 mismatch was "
            "built prims OUTSIDE the nominal box, and this tooth "
            "names the arithmetic the author confirmed)")
        say(all(w["aabb_lo"][2] == pile_u[1][2]
                and abs((w["aabb_lo"][0] + w["aabb_hi"][0]) / 2.0
                        - w["center"][0]) < 1e-12
                and illegal_path_segments(w["name"]) == []
                for w in wps),
            "every beam's rotated-box BOTTOM sits exactly on the "
            "pile top (center = bottom + half-span from the |M| "
            "rule), boxes are self-consistent, and every beam NAME "
            "satisfies the 41b path law (names carry identifiers, "
            "never coordinates — the rotor-name rhyme, applied to "
            "the wreckage tuple BEFORE anyone typed it into a stage)")
        # the COLUMN-vs-ROW |M| contract, pinned by a number the
        # STAGE said, not by the formula (out/e41c4_probes/dbg8.py:
        # the installed BBoxCache measured beam_b's z half-span
        # 1.2528 while the draft's row contract computed 0.2929 —
        # a yawed-then-tilted long axis dips by sin(rz)*sin(rx)
        # into z, 4.9*0.1985 = 0.97 on its own; the transpose tooth
        # scored 0.0000 against built and is now the law). A pure-
        # Rz chunk is transpose-symmetric, which is why the slip
        # hid behind chunk_a's perfect 0.0 for a whole run.
        _bzb = next(w for w in wps if w["name"] == "beam_b")
        _zhalf_b = (_bzb["aabb_hi"][2] - _bzb["aabb_lo"][2]) / 2.0
        say(_zhalf_b >= 0.9,
            "beam_b's z half-span is >= 0.9 m — the executed stage "
            "number (1.2528 measured), NOT the row contract's "
            f"0.2929: {round(_zhalf_b, 4)} here. If anyone reverts "
            "the |M| rule to rows, THIS fails: the row/column "
            "convention is data physics, pinned to BBoxCache")
        # the SUN constants must match the SHIPPED asset, not my
        # notebook (the execute-before-assert law — SUN_AZ/ELEV came
        # from reading regions/lighting.usda, and this tooth RE-READS
        # it at gate time). The asset's sun is a DistantLight with
        # xformOp:rotateXYZ = (55, 0, 135): a DistantLight points
        # along the prim's local -Z, dir = Rz(rz)*Rx(rx)*(0,0,-1),
        # and the SUN (the place light comes FROM) is -dir.
        _sun_f = (Path(m.man["world"]["usd"]).parent
                  / "regions" / "lighting.usda")
        if _sun_f.is_file():
            import re as _re
            _txt = _sun_f.read_text()
            _mm = _re.search(
                r'def DistantLight "sun"[^{]*\{([^}]*)\}', _txt,
                _re.S)
            _rx = (_re.search(r"xformOp:rotateXYZ\s*=\s*"
                              r"\(\s*([-\d.e+]+)[,\s]+"
                              r"([-\d.e+]+)[,\s]+([-\d.e+]+)\s*\)",
                              _mm.group(1)) if _mm else None)
            _ax, _ay, _az = (float(_rx.group(i)) for i in (1, 2, 3))
            # (ay unused: rotateXYZ composes X then Y then Z for the
            # prim transform; this asset's Y stays 0 — pinning that
            # keeps the derivation honest if the asset ever moves)
            _cr, _sr = math.cos(math.radians(_az)), math.sin(
                math.radians(_az))
            _cx, _sx = math.cos(math.radians(_ax)), math.sin(
                math.radians(_ax))
            _dx = -_sr * _sx
            _dy = _cr * _sx
            _dz = -_cx
            _az_sun = math.degrees(math.atan2(-_dy, -_dx))
            _el_sun = math.degrees(math.asin(-_dz))
            say(_ay == 0.0 and (_ax, _az) == (55.0, 135.0)
                and abs(_az_sun - SUN_AZ_DEG) < 0.6
                and abs(_el_sun - SUN_ELEV_DEG) < 0.6,
                f"SUN_AZ_DEG/SUN_ELEV_DEG = {SUN_AZ_DEG}/{SUN_ELEV_DEG} "
                f"RE-READ from {_sun_f.name}: rotateXYZ "
                f"({_ax},{_ay},{_az}) -> light dir ({_dx:.3f},"
                f"{_dy:.3f},{_dz:.3f}) -> sun at az {_az_sun:.1f} "
                f"elev {_el_sun:.1f}. The shadow-side camera of "
                "15:51 (luma 22.4) had no asset check; this does")
        else:
            say(True, f"sun-asset tooth SKIPPED ({_sun_f} not here) "
                      "— the constants themselves were still pinned "
                      "in the data-law block")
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
    say(r2["limits"] == OCCLUSION_LIMITS_NOTE,
        "the occlusion PROVENANCE rides INSIDE every occlusion result "
        "AS ONE CONSTANT — rayset_clear's 9-ray result, the report, "
        "meta and the recheck all carry THIS spelling (four ends, one "
        "string: a paragraph rewritten per call site is a law that "
        "drifts; the 778-box set being the wrong world is stated in "
        "the result itself, never a silent pass)")

    # ---- framing law edges (brief item 3 is a LAW, test it both
    # ways). ROUND FOUR: maxdim_frac is PER-AXIS — max(w/width,
    # h/height) — exactly as project_bbox_px computes it; every
    # fixture below carries the number the function would store, not
    # the retired long-side ratio (a fixture whose hand-stamped
    # number disagrees with the producer is fixture-not-production,
    # the class this entry keeps paying for).
    tiny = {"px_w": 12.0, "px_h": 9.0,
            "maxdim_frac": max(12.0 / 1280, 9.0 / 720),
            "area_frac": 0.0, "bbox": [0, 0, 12, 9], "center": [6, 6],
            "depth_min": 1, "depth_max": 2, "corners_behind": 0,
            "frustum_ok": True, "clip_span": (1, 2)}
    say(not framing_ok(tiny, (1280, 720)),
        "a 12-px subject FAILS the law — this is precisely the "
        "'tiny dot' the author rejected; the verdict is arithmetic, "
        "not taste")
    # round three moved the floor to 30% — so the fixture moves WITH
    # the law, and the REJECTED measurements become the teeth: the
    # uav close-up round three rejected measured 712x353 (old ratio
    # 55.6%, round-THREE law passed it and the author still rejected
    # the LOOK); per-axis the 09:17-era 200-px dot below fails hard.
    small = dict(tiny, px_w=200.0, px_h=150.0,
                 maxdim_frac=max(200.0 / 1280, 150.0 / 720))
    say(not framing_ok(small, (1280, 720)),
        "a 200x150 subject (20.8% of its LONGER axis, the taller one "
        "at 150/720) FAILS the raised floor: the old 8% law PASSED "
        "the close-ups the author rejected as tiny dots, so the LAW "
        "was the defect and its 'passing' measurement is this "
        "fixture")
    good = dict(tiny, px_w=500.0, px_h=375.0,
                maxdim_frac=max(500.0 / 1280, 375.0 / 720),
                bbox=[390.0, 172.5, 890.0,
                                                547.5],
                center=[640.0, 360.0])
    say(framing_ok(good, (1280, 720)) and centered_ok(good, (1280, 720)),
        f"a 500-px centered subject passes the "
        f"[{100 * MIN_SUBJECT_MAXDIM_FRAC:g}%, "
        f"{100 * CLOSE_FRAC_HI:g}%] band (52.1% on the height axis "
        "is inside — the band is per-axis, so the TALLER axis is the "
        "one that must fit)")
    too_close = dict(good, px_w=900.0, px_h=675.0,
                     maxdim_frac=max(900.0 / 1280, 675.0 / 720))
    say(not framing_ok(too_close, (1280, 720),
                       max_dim_frac=CLOSE_FRAC_HI),
        "900x675 (93.8% of the height axis) FAILS the close-up "
        "CEILING — the 09:17 05_crash_site measured 63.5% "
        "('excessively close to a huge glowing yellow object'), and "
        "62% is the ceiling that convicts exactly that still")
    # THE per-axis tooth, built from the rejected batch's OWN row
    # (15:51 report.md, read not assumed): 03_camera_rover measured
    # 618x682. The round-three long-side ratio printed 53.3% and the
    # report's framing column said OK; a 682-px subject inside a 720-
    # px frame actually filled 94.7% of the height. Same pixels, two
    # laws — the new one convicts what the old one passed, which is
    # exactly what 'green verdicts + bad pictures' demanded.
    row1551 = dict(good, px_w=618.0, px_h=682.0,
                   maxdim_frac=max(618.0 / 1280, 682.0 / 720))
    say(not framing_ok(row1551, (1280, 720),
                       max_dim_frac=CLOSE_FRAC_HI)
        and MIN_SUBJECT_MAXDIM_FRAC
        <= max(618.0, 682.0) / 1280.0 <= CLOSE_FRAC_HI,
        "PER-AXIS is the correction, with numbers: the 15:51 "
        "camera_rover (618x682, printed 53.3% framing OK) passes the "
        "OLD long-side ratio and FAILS the per-axis law at 94.7% of "
        "height — the axis the author's eyes saw. The tooth is the "
        "rejected row itself, not a hand-picked pair")
    edge = dict(good, center=[1270.0, 360.0])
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

    # ---- THE PLACEMENT laws (round three): the camera is a SEARCH
    # over a deterministic ladder now, so the teeth pin the SEARCH —
    # not one lucky answer. All pure CPU; the REAL composed-USD run of
    # these functions happens in --gfx-check (fixture-that-is-not-
    # production law, 41d, paid for at GPU cost once and never again).
    res_p = (1280, 720)
    opt_p = (30.0, 36.0, 36.0 * 720.0 / 1280.0)
    cen_p = (0.0, 0.0, 40.0)
    # box_p's z band MOVED with the per-axis law (round four). The
    # old 6 m tall box made the TILT-PROJECTED VERTICAL the longer
    # axis (a 30 deg lens carries depth span into height:
    # dz*cos(el) + silhouette*sin(el)), candidate (0,0) died on
    # framing, and EVERY downstream tooth (tree/pile/sun ordering)
    # silently degraded into "the law moved the candidate for
    # FRAMING reasons" — the tree stopped being the discriminator
    # and the teeth stopped proving what they claim. Probed first
    # (dbg1.py, out/e41c4_probes), then fixed: a flat 2.4 m box puts
    # the base candidate honestly inside the band (ROUND FIVE 8N:
    # d0 solves BOTH axes toward the 32% follow target via the
    # correction above — horizontal-only would solve 14.06 m and
    # measure 51.1%, the exact over-ceiling defect this round
    # convicted; corrected, (0,0) lands 31.7%), so
    # the tree's rayset is again what moves the answer. This is the
    # fixture-not-production rhyme paid in the OPPOSITE direction:
    # the teeth must stay able to say what they say UNDER the law.
    # (The tree's z band stays roof-height-real: cam->center rays
    # still pass through 40.6-44.8 at x 4-4.6.)
    box_p = ((-2.7, -1.7, 38.8), (2.7, 1.7, 41.2))
    p0 = place_closeup(cen_p, box_p, 0.0, opt_p, res_p)
    p1 = place_closeup(cen_p, box_p, 0.0, opt_p, res_p)
    say(p0["cand"] == (0, 0) and not p0["failed"],
        "open ground, no blockers/ground: candidate (0,0) — base "
        "bearing, base distance — wins, and the ladder's arithmetic "
        f"lands the subject at {100 * p0['px']['maxdim_frac']:.1f}% "
        "PER-AXIS inside the band: d0 solves BOTH axes toward the "
        "32% FOLLOW target (the 8N correction — horizontal-only "
        "solves 14.06 m and measures 51.1%, the over-ceiling defect "
        "this round named) and the 30 deg tilt-projected vertical "
        "rides under the 42% ceiling (the d0 SOLVE + per-axis law "
        "working, "
        "not luck — and NOT a hair's width either: the fixture moved "
        "to keep this tooth honest after the axis change, see the "
        "box_p comment above)")
    say((p0["pos"], p0["cand"], p0["failed"]) == (p1["pos"],
       p1["cand"], p1["failed"]),
        "determinism: the SAME inputs return the SAME pose and the "
        "SAME candidate index — the window and the CPU recheck will "
        "replay the SAME choice; a flaky placement law cannot be "
        "audited and was never allowed to exist")
    say(p0["visibility"] is None and p0["visibility_skipped"]
        and p0["terrain_skipped"],
        "a placement run WITHOUT a stage scan says so in its own "
        "result (visibility_skipped/terrain_skipped) — checks the "
        "inputs cannot make are never silently TRUE")
    # a THIN column (1.4 m wide, y +-0.4) at mid-range: it blocks the
    # base-bearing center ray exactly (y=0 is the subject centerline)
    # and the 18-deg corner rays miss it by the corridor math — a
    # fatter box would block every nearby bearing too and the tooth
    # would silently test "no bearing fits" instead of "the ladder
    # MOVED". The z band 40.6-44.8 is ROOF-height: RuralNE roof tops
    # span 34.2-65.4 m on the real stage (veg_names.log). The path is
    # a FIXTURE label, not a stage path — and honesty demands saying
    # what this tooth does NOT prove: the stage has no RuralNE trees,
    # and the probe that once claimed branch boxes on the rejected
    # rays crashes before printing (veg_rerun.log).
    tree = {"path": "/Fixture/Obstacle/Column_1",
            "lo": [4.0, -0.4, 40.6], "hi": [4.6, 0.4, 44.8]}
    say(not rayset_clear(p0["pos"], [cen_p] + aabb_corners(*box_p),
                         [tree], box_p[0], box_p[1])["ok"],
        "the candidate-(0,0) ray into a THIN roof-height obstacle IS "
        "a hit — the rayset has teeth against tall narrow blockers at "
        "CPU cost. The author's rejected-03 'tree branches' stay "
        "HUMAN-PENDING (the honest corridor probe named ZERO scan "
        "prims within 6 m of that ray); the fixture proves the LAW, "
        "never the scene")
    pT = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                       blockers=[tree])
    say(pT["cand"] == (0, 1) and not pT["failed"]
        and pT["visibility"]["ok"] and pT["visibility"]["hits"] == [],
        "the SAME tree with the SAME inputs forces the ladder to the "
        "NEXT bearing candidate (18 deg), which passes EVERYTHING "
        "with a clear rayset — the fix for foliage occlusion is a "
        "SEARCH that verifies, not a bigger standoff; and the "
        "blocker-free run above kept (0,0): the tree moved the "
        "choice, the inputs did not")
    # ---- ROUND FOUR sun-ordering teeth (author's item 4: the 15:51
    # camera_rover luma 22.4 was the darkest still of the batch —
    # the ladder walked into shadow-side bearings first). The law:
    # the AZ walk is SORTED by circular distance to the sun bearing,
    # tie-broken by the ORIGINAL ladder index; candidate SETS never
    # change, only the visit order — so determinism and the recheck
    # replay survive, and inputs.sun_az_deg makes the order
    # auditable arithmetic.
    ps = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                       sun_az_deg=90.0)
    say(ps["cand"] == (0, 9) and ps["az_deg"] == 100.0
        and not ps["failed"],
        "sun at az 90, base 0: on open ground the FIRST walk slot "
        "wins outright, and the sort puts 100 deg (10 away) before "
        "75 (15 away) — the camera starts on the LIT side; the base "
        "bearing survives as the ladder origin, demoted by "
        "arithmetic, not by taste")
    ptie = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                         sun_az_deg=155.0)
    say(ptie["cand"] == (0, 11) and ptie["az_deg"] == 130.0,
        "tie-break is a TOTAL ORDER: sun 155 sits 25 deg from BOTH "
        "130 (index 11) and 180 (index 13) — (circular distance, "
        "original index) decides, so sort stability never votes and "
        "the recheck replaying from stored inputs cannot land on the "
        "other side of the tie")
    pTs = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                        blockers=[tree], sun_az_deg=0.0)
    say(pTs["cand"] == (0, 1) and pTs["cand"] == pT["cand"],
        "ordering does not OVERRIDE verification: sun exactly on the "
        "base bearing still starts at (0,0), the tree still blocks "
        "that rayset, and the ladder still moves to 18 deg — the sun "
        "changes WHO ASKS FIRST, the rayset still holds the veto")
    say(place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                      sun_az_deg=90.0)["pos"] == ps["pos"],
        "the sun-ordered walk is DETERMINISTIC — the CPU recheck "
        "replays the identical winner from stored inputs.sun_az_deg")
    pile = {"path": "/root/World_v1/RuralNE/Village/House_6",
            "lo": [-2.0, -1.5, 38.9], "hi": [2.0, 1.5, 41.1]}
    say(box_interior((-2.0, 2.0, -1.5, 1.5, 38.9, 41.1),
                     box_p[0], box_p[1]),
        "a box entirely INSIDE the subject AABB reads as subject "
        "content (the crash-site pile box sits inside the pile's own "
        "measured box — scoring it as a blocker would convict the "
        "mission's own physical claim, the entry-41c exclusion "
        "law's round-three corner-case)")
    pv = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                       blockers=[pile])
    say(pv["cand"] == (0, 0) and pv["visibility"]["ok"]
        and pv["visibility"]["hits"] == [],
        "…so the interior box NEVER blocks (rays to corners pass "
        "through it — skipped by the interior law, not by luck)")
    flat = rayset_clear((0.0, 0.0, 10.0), [(10.0, 0.0, 10.0)], [],
                        ground=lambda x, y: 6.0)
    hill = rayset_clear((0.0, 0.0, 10.0), [(10.0, 0.0, 10.0)], [],
                        ground=lambda x, y: 12.0)
    off = rayset_clear((0.0, 0.0, 10.0), [(10.0, 0.0, 10.0)], [],
                       ground=lambda x, y: 1e9)
    say(flat["ok"] and not flat["terrain_hits"] and hill["terrain_hits"]
        and not hill["ok"] and off["ok"] and not off["terrain_hits"],
        "the terrain height field is TESTED, not just stated (2 m "
        "samples, same law as src/world.py LOS): ground under the ray "
        "clear, ground THROUGH the ray blocks, and OFF-GRID (the "
        "World's own 1e9-outside value) never blocks — outside is "
        "not underground")
    # (THE mid-sample tooth — the one that would have caught my own
    # indent bug: my first draft computed x,y,z,g OUTSIDE the sample
    # loop, so each ray tested only its LAST interior sample. The
    # flat/hill/off teeth all have near-constant z along the ray, so
    # every one of them passed either way. A fixture that cannot
    # distinguish "sampled every step" from "sampled once at the
    # end" is the fixture-that-is-not-production lesson AGAIN,
    # caught this time by the ridge tooth refusing to fail.)
    _ridge = lambda x, y: (12.0 if 12.0 <= y <= 18.0  # noqa: E731
                           else 6.0)
    _mid = rayset_clear((0.0, 0.0, 10.0), [(0.0, 30.0, 10.0)], [],
                        ground=_ridge)
    say(_mid["terrain_hits"] and not _mid["ok"],
        "a MIDDLE-of-ray dip blocks even though the LAST interior "
        "sample (y=28, clear) is the only point the old single-"
        "sample code ever evaluated: the law samples EVERY 2 m step "
        "— pinned on the exact shape the indent bug hid")
    # THE CLIP fixture, rebuilt against PHYSICS after my FIRST draft
    # was wrong (the fixture convicted the clip, and the fixture was
    # right): a corner sunk into a flat high field is not a phantom
    # hill — the ray really does fly through solid ground on the way
    # IN, and no clip may hide that. The real composed-USD failure
    # was a dip ONLY at the subject's own edge: so the fixture is a
    # LOW RIDGE (field 6.0 in a band, 5.0 outside) that overtakes
    # the ray's line exactly inside the subject's footprint; the
    # corner itself stays ABOVE the field (g(2,2)=5.0), so this
    # tooth pins the CLIP alone, independent of the buried-point law
    # next to it. (Two new laws, TWO independent fixtures — one
    # fixture covering both would leave one of them untested the day
    # the other is edited.)
    _dep = lambda x, y: (6.0 if -1.5 <= x <= 1.5 and  # noqa: E731
                         -2.0 <= y <= 2.0 else 5.0)   # low ridge
    _bxr = ([-2.0, -2.0, 5.5], [2.0, 2.0, 7.5])
    _cam = (0.0, -12.0, 7.0)
    _crn = max((c for c in aabb_corners(*_bxr) if c[2] == 5.5),
               key=lambda c: c[0] + c[1])     # the (2,2,5.5) corner:
    _unc = rayset_clear(_cam, [_crn], [], ground=_dep)          # ray
    _clp = rayset_clear(_cam, [_crn], [], _bxr[0], _bxr[1],      # dips
                        ground=_dep)                             # IN
    say(_unc["terrain_hits"] and not _unc["ok"] and _clp["ok"]
        and not _clp["terrain_hits"] and _clp["buried"] == 0,
        "the SAME ray to the SAME corner (itself ABOVE the field): "
        "WITHOUT the subject box it BLOCKS — the ridge overtakes the "
        "ray (bare-ray law above stays armed); WITH the box the "
        "sampling CLIPS at the box-entry parameter 0.714 and the ray "
        "is CLEAR: terrain occludes only BETWEEN cam and subject, "
        "never the ground at the subject's own edge. Measured on the "
        "real composed USD (the site ladder convicted on dips into "
        "the pile's own footprint): box_interior's terrain twin")
    # the buried-POINT law, its OWN fixture: the pile's bottom
    # corners sit INSIDE a pit the pile occupies (field 6.5 under
    # the footprint) — those corners are under ground and get
    # EXCLUDED-and-COUNTED, while center + the 4 top corners are
    # still fully tested. An all-buried subject is underground: ok
    # FALSE with the reason NAMED, never a silent pass.
    _pit = lambda x, y: (6.5 if -2.0 <= x <= 2.0 and  # noqa: E731
                         -2.0 <= y <= 2.0 else 5.0)
    _pbox = ([-2.0, -2.0, 5.5], [2.0, 2.0, 7.5])
    _pcen = tuple((_pbox[0][k] + _pbox[1][k]) / 2.0
                  for k in range(3))
    _pv = rayset_clear((0.0, -12.0, 10.0),
                       [_pcen] + aabb_corners(*_pbox), [],
                       _pbox[0], _pbox[1], ground=_pit)
    _ab = rayset_clear((0.0, -12.0, 10.0), [(0.0, 0.0, 2.0),
                                            (2.0, 2.0, 1.0)], [],
                       [-2.0, -2.0, 0.0], [2.0, 2.0, 3.0],
                       ground=_pit)
    say(_pv["buried"] == 4 and _pv["rays"] == 5 and _pv["ok"]
        and not _pv["terrain_hits"]
        and not _ab["ok"] and _ab["rays"] == 0 and _ab["buried"] == 2
        and _ab["hits"] and "BURIED" in _ab["hits"][0]
        and _pv["limits"] == _ab["limits"] == OCCLUSION_LIMITS_NOTE,
        "4 sunk bottom corners EXCLUDED and COUNTED (rays 5: center "
        "+ 4 top, ALL fully sampled to the box-entry clip), while an "
        "ALL-buried subject FAILS LOUD with the reason named — the "
        "real v2_cut site convicted every candidate on rays into "
        "box corners the height field covers (pile bottom 27.69 vs "
        "~28-30 there); the law states the exclusion, it never "
        "silently relaxes the rayset")
    say(abs(_seg_box_entry((0.0, 0.0, 10.0), (0.0, 0.0, 0.0),
                           (-1.0, -1.0, 5.0), (1.0, 1.0, 7.0))
            - 0.3) < 1e-9
        and _seg_box_entry((0.0, 0.0, 10.0), (0.0, 0.0, 20.0),
                           (-1.0, -1.0, 5.0), (1.0, 1.0, 7.0)) == 1.0
        and _seg_box_entry((0.0, 0.0, 6.0), (0.0, 10.0, 6.0),
                           (-1.0, -1.0, 5.0), (1.0, 1.0, 7.0)) == 0.0
        and _seg_box_entry((0.0, -10.0, 0.0), (0.0, 10.0, 0.0),
                           (-1.0, -1.0, 5.0), (1.0, 1.0, 7.0)) == 1.0,
        "_seg_box_entry teeth, both ways: straight-down entry lands "
        "t=(10-7)/10=0.3 exactly; a ray heading AWAY never enters; a "
        "camera INSIDE the box enters at 0 (no ground samples at all "
        "— degenerate, exempt like endpoints); a parallel ray "
        "OUTSIDE the z-slab never enters. The clip's arithmetic is "
        "pinned, not implied by the fixture above")
    pg = place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                       ground=lambda x, y: 50.0)
    say(pg["lift_m"] > 0.0 and abs(pg["pos"][2] - (50.0
        + CAM_ABOVE_GROUND_M)) < 1e-9,
        "a lens computed UNDER (terrain + CAM_ABOVE_GROUND_M) is "
        "RAISED to exactly that floor and the lift rides the report "
        "(lift_m): the 41b standoffs NEVER read terrain, so on the "
        "real height field a lens can sit AT or UNDER its own hill "
        "(the site ladder's dip convicts on exactly this class: pile "
        "bottom 27.69 vs field ~28-30). The old justification — "
        "lenses 'UNDER canopy boxes' per veg_forensics — is STRICKEN: "
        "that probe crashed before measuring anything (veg_rerun.log)")
    # (the hill must be BIG enough to actually push the raised pose
    # under the band: at 52 m the lens rides to 58 m and STILL lands
    # in band — my first draft of this tooth asserted a break that
    # never happened, caught only by running it. 60 m was the honest
    # fixture THROUGH ROUND THREE — and the rhyme fired AGAIN in
    # round four: with the per-axis ratio (h/720 not h/1280) and the
    # re-squared box, 60 m passed at frac 0.31 (dbg2.py — the break
    # I asserted had stopped happening). The rhyme fired a THIRD time
    # in ROUND FIVE (8N): the mode band moved the follow floor to
    # 0.26 AND the both-axes correction moved the solve (horizontal-
    # only d0 = 14.06 measured frac 51.1% — the exact "fills the
    # frame" defect — corrected to 22.5 m, frac 31.7%), so 45 m no
    # LONGER lifts anything (the corrected natural lens sits at
    # z 51.23, floor 51.0) and 68 m now FITS: the best partial
    # candidate (1,1) rides the 0.82 rung to frac 0.2611, 0.0011
    # above the floor (margin LOUD — an edge this thin is a fixture
    # fact, not a law fact). The re-measured "hill the camera cannot
    # shoot across" is 75 m: the lens rides to 81, EVERY candidate
    # lands under the 26% floor (winner 22.9%), failed == ['framing']
    # across the whole ladder. Every time a law moves, EVERY fixture
    # that depends on its numbers moves, or the tooth goes quietly
    # vacuous.)
    say(place_closeup(cen_p, box_p, 0.0, opt_p, res_p,
                      ground=lambda x, y: 75.0)["failed"]
        == ["framing"],
        "when the terrain lift BREAKS the framing band the best "
        "partial comes back with the check NAMED ('framing', every "
        "candidate failed): a hill the camera must climb over is "
        "scenery talking — the ladder tried them all, reported WHY, "
        "and never hid a default")
    cl_w = place_wide(((-300.0, -300.0, -10.0), (300.0, 300.0, 10.0)),
                      (24.0, 36.0, 36.0 * 720.0 / 1280.0), res_p)
    say(cl_w["fit_ok"] and cl_w["px"]["maxdim_frac"]
        <= WIDE_FIT_FRAC + 1e-9,
        f"the bisected wide fit lands at "
        f"{100 * cl_w['px']['maxdim_frac']:.1f}% <= "
        f"{100 * WIDE_FIT_FRAC:g}% (the 41b formula overflowed to "
        "135%/0.65-onframe on the real cluster — a law a correct "
        "shot must pass, now SEARCHED for by bisection)")
    # the look-at is the cluster center (0,0,0), so HALF the pose IS
    # half the distance (no hidden cz term — an earlier draft of this
    # very expression carried one and would have tested a pose the
    # law never places)
    near_px = project_bbox_px(
        aabb_corners((-300.0, -300.0, -10.0), (300.0, 300.0, 10.0)),
        tuple(v * 0.5 for v in cl_w["pos"]),
        (0.0, 0.0, 0.0), (24.0, 36.0, 36.0 * 720.0 / 1280.0), res_p)
    say(near_px["maxdim_frac"] > WIDE_FIT_FRAC,
        "HALF the chosen distance OVERFLOWS the fit law — the "
        "bisect really landed on the CLOSEST pose that fits (the "
        "brief's 'substantial, useful portion' for the OVERVIEW: "
        "as big as it can be without clipping), not an arbitrary "
        "one")
    tiny_w = place_wide(((-5.0, -5.0, 0.0), (5.0, 5.0, 2.0)),
                        (24.0, 36.0, 36.0 * 720.0 / 1280.0), res_p)
    say(tiny_w["dh_m"] == 20.0 and tiny_w["fit_ok"],
        "a tiny cluster takes the NEAREST legal pose (the bisection "
        "never wanders when nothing needs fixing)")
    huge_w = place_wide(((-10000.0, -10000.0, -100.0),
                         (10000.0, 10000.0, 100.0)),
                        (24.0, 36.0, 36.0 * 720.0 / 1280.0), res_p)
    say(not huge_w["fit_ok"] and huge_w["dh_m"] == 6000.0,
        "a cluster no pose can fit LANDS at the far edge with "
        "fit_ok FALSE — a broken fit SHOUTS in the report; there is "
        "no silently-accepted wide shot")
    nb = nominal_box((10.0, 20.0, 30.0, 0.0), "uav")
    say(set(CINE_NOMINAL_BOX) == {"uav", "ground_push", "ground_eye",
                                  "c2"}
        and nb[0] == (6.8, 16.8, 28.75) and nb[1] == (13.2, 23.2,
        30.65),
        "the nominal boxes are ONE data table (uav / ground_push / "
        "ground_eye / c2 — the paint law's own round-three "
        "footprints, NO plain 'ground': a both-role nominal frames "
        "1.7 m of nonexistent mast) offset by the pose row — "
        "--gfx-check measures the BUILT prims of BOTH roles against "
        "this same table (built-AABB within 0.25 m), so the camera "
        "cannot be framing a box the geometry does not have")
    # ROUND FOUR: the box ROTATES with the row's yaw (pose[3]). The
    # 15:51 batch proved the failure: the push blade is +2.75/-2.05
    # in LOCAL x — an axis-aligned nominal box of a turned rover
    # aimed the camera at up to ~4.8 m of swung blade, framing a
    # footprint the painted body does not have AT THAT HEADING.
    # |M| rule for the extents, Rz(+yaw) on the offset center — the
    # SAME upright world-Z spin heading_orient() drives the body
    # with (Gf.Rotation(Vec3d(0,0,1),yaw), row-vector), and --gfx-
    # check item 12 now measures a yaw-NON-ZERO rover against this
    # function so the sign is stage-verified, not notebook-verified.
    # (table read, not remembered: ground_push lo(-2.05,-1.75,0)
    # hi(2.75,1.75,2.6) -> center (0.35,0,1.3), halves (2.4,1.75,1.3);
    # the numbers below are that table at yaw 90/180 computed once and
    # pinned — the same habit CINE_NOMINAL_BOX hand-numbers got burned
    # for twice in round three)
    n90 = nominal_box((10.0, 20.0, 30.0, 90.0), "ground_push")
    n00 = nominal_box((10.0, 20.0, 30.0, 180.0), "ground_push")
    _nr = lambda a, b: abs(a - b) < 1e-9
    say(all(_nr(v, w) for v, w in zip(n90[0], (8.25, 17.95, 30.0)))
        and all(_nr(v, w) for v, w in zip(n90[1], (11.75, 22.75,
                                                   32.6))),
        "yaw 90: the blade (local +X up to 2.75) swings to +Y — "
        "center (10, 20.35), halves swap to x=1.75/y=2.4 — the exact "
        "AABB the upright heading_orient spin produces on the stage")
    say(all(_nr(v, w) for v, w in zip(n00[0], (7.25, 18.25, 30.0)))
        and all(_nr(v, w) for v, w in zip(n00[1], (12.05, 21.75,
                                                   32.6))),
        "yaw 180: halves are back to the yaw-0 pair but the center "
        "moves to (9.65, 20) — the SWUNG center is what a YAW-SIGN "
        "slip gets wrong (2.35 m off), so this pins the center, and "
        "--gfx-check item 12 executes the same comparison on the "
        "installed pxr where only the truth survives")
    say(body_kind({"x": "uav"}, {}, "x") == "uav"
        and body_kind({"x": "c2"}, {}, "x") == "c2"
        and body_kind({"x": "rover"}, {"x": "eye"}, "x") == "ground_eye"
        and body_kind({"x": "rover"}, {}, "x") == "ground_push",
        "body_kind: the ONE (fleet kind, ledger tag) -> nominal/PARTS "
        "key mapping the camera, builder, tags and association share "
        "(rover with no ledger role = push nominal, the recoverable "
        "default)")
    say(ground_tag({"isaac_eye": True, "work_action": {"kind": "x"}})
        == "eye"
        and ground_tag({"work_action": {"kind": "x"}}) == "push"
        and ground_tag({"kind": "rover"}) is None,
        "ground_tag: BOTH-flag entry = eye (the credited sensor is "
        "the visual claim), work-only = push, neither = base — the "
        "three fleet shapes v2_cut+history actually carry, read "
        "from the flags not the shot label (rover_b is BOTH on "
        "v2_cut — isaac_eye wins, and the camera_rover label "
        "happens to ride it: coincidence THIS pin names rather "
        "than relies on)")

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
         "wide_subject_agents", "wide_box", "marker_box",
         "wreckage_placements", "pile_union", "edit_site",
         "illegal_path_segments",
         "missing_rendered_checks", "rendered_verdict_ok",
         "tally_rendered_checks", "site_nominal_box", "nominal_box",
         "place_closeup", "place_wide", "_candidate_pos",
         "rayset_clear", "_corridor_cross", "box_interior",
         "_seg_box_entry", "ground_tag", "body_kind"])
    say(all(not v for v in self_lint.values()),
        f"diag_law's OWN functions are never-bound clean "
        f"({{k: v for k, v in self_lint.items() if v}})")

    # ---- ROUND FOUR data laws pinned AS DATA before any window can
    # stamp them: the era tag (the recheck's FIRST gate), the sun
    # bearing (ordering replay), and the wreck tuples' shape. The
    # dead cluster_lists CALL spelling is pinned absent in its own
    # file too — a law removed from production must stay dead in the
    # auditor's home file as well (the literal must die in BOTH
    # halves or the drift half-wins; the forbidden spelling is
    # ASSEMBLED APART so this very line cannot self-satisfy).
    _src = Path(__file__).resolve().read_text()
    say(isinstance(LAWS_ERA, str) and "ROUND FIVE" in LAWS_ERA
        and "cluster_lists" + "(" not in _src,
        f"LAWS_ERA = {LAWS_ERA!r} is the stamp meta carries and the "
        "recheck demands; the convicted cluster_lists CALL is absent "
        "from this file's code (prose about why it died is allowed, "
        "a surviving call is not)")
    say(-180.0 <= SUN_AZ_DEG <= 180.0 and 0.0 < SUN_ELEV_DEG < 90.0
        and set(CLOSE_ELEV_DEG) == {"follow", "site"},
        "the sun bearing and the follow/site elevations are finite, "
        "in-range DATA — the report prints them and the recheck "
        "replays from them, so an out-of-range constant fails HERE, "
        "not in a GPU window")
    say(len(cine_law.CINE_WRECKAGE_BEAMS) == 5
        and all(len(b) == 7 and b[6] in ("rust", "steel")
                and 0.0 < b[1] <= 1.0 and b[2] > 0.0
                and b[3][0] ** 2 + b[3][1] ** 2 < 1.0
                and illegal_path_segments(b[0]) == []
                for b in cine_law.CINE_WRECKAGE_BEAMS),
        "the wreck tuple shape: five 7-tuples, hue from the "
        "ledger-pinned pair, length a FRACTION of the footprint, "
        "offset INSIDE the footprint (|f|<1) so beams cannot wander "
        "off their own pile, and every NAME legal under the 41b "
        "path law (the rotor rhyme applied before anyone Defines)")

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
