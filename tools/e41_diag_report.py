#!/usr/bin/env python3
"""entry 41c ROUND FOUR (DESIGN 12.9.19f) — the DIAG RECHECK: a
CPU-side auditor for the five diagnostic stills, run AFTER the
author's GPU window, with Strata UP and zero isaacsim.

Question it answers: does what report.json CLAIMS still follow from
the ledgers, recomputed here from scratch? ROUND THREE raised the
bar with the placement laws it audits; ROUND FOUR moves the audit
WITH the laws that moved:
  * the WIDE inputs box is wide_box (hands' yaw-rotated nominal
    boxes at the shot's t + marker cubes — cluster_lists died with
    the c2-node lesson), and the measured-vs-nominal WIDE EXEMPTION
    died with its excuse: one body law, one tolerance, all five;
  * the sun-side walk is an INPUT (inputs carry sun_az_deg; the
    ladder replays with it) and the wide's base bearing is the sun
    bearing — an az no law passes is a hand-edit;
  * the ERA is a PRINTED stamp (meta.laws_era == diag_law.LAWS_ERA),
    not an absence the auditor infers — pointing this auditor at a
    rejected batch prints "predates ROUND FOUR" naming the stored
    era, never a mystery failure;
  * meta.wreckage_prims re-derives from the manifest's own edits
    (edit_site -> /Wreckage/<site>, earliest clear_t) — the beams
    the site box brackets are ledger arithmetic, not a paint claim.

  * PLACEMENT REPLAY (new): the pixels obeyed a SEARCH, so the
    report must carry the winner (placement.chosen) AND its inputs.
    The auditor does both directions: (1) re-DERIVES the stored
    inputs box/optics/base-bearing from the ledgers (a hand-edited
    stored box is caught against the nominal/site/cluster law), and
    (2) REPLAYS the ladder from the stored inputs over the STORED
    stage scan (meta.visibility_scan) + the sim's OWN ground_at
    (src/world.py over the manifest's named paths), expecting the
    SAME winner bit-for-bit (float64 math, exact). The stored camera
    pos is the USD OPS (Gf.Vec3f — float32), so only THAT compare
    gets a 1e-4 m quantization window; the 1 cm tamper tooth and the
    float32 round-trip tooth keep the window honest BOTH ways.
  * OCCLUSION REPLAY (new): the 9-ray rayset (subject center + all
    8 measured corners) re-run over the stored scan rows and the
    stored terrain sampler — rays/buried/tested/hits/terrain_hits —
    plus the provenance limits compared against diag_law's ONE
    constant. The old single-ray manifest-box re-run is GONE: it
    certified the round-two blind spot (the 778-box set is not the
    visible world).
  * FRAMING as the mode-aware BAND through the ONE framing_ok
    (close-ups [30%,62%], wide <=92%), centered tri-state with the
    plan's REAL mode string ("wide", not the stale "overview" — the
    same dead-literal class that crashed the window one branch over,
    pinned dead HERE too).
  * ASSOCIATION expected_parts re-derived from the ONE parts law
    (body_kind -> CINE_PARTS / ground_parts) — "expected parts" in
    the report cannot silently drift from the parts the builder is
    law-bound to build.
  * the five SHOTS: the plan is re-derived from the run's own
    key_events -> segment_plan -> shot_plan; any t/mode/subject/
    refusal that differs is drift (or a hand-edit) and FAILS by name.
  * the SUBJECT GEOMETRY: the stored world AABB is re-projected
    through the tag law; px sizes, center, depths, corners_behind
    re-derived; framing/centered/clip/frustum VERDICTS re-derived
    from the STORED px dict + meta thresholds (flipping a boolean in
    the report is a FAIL, not a difference of opinion).
  * the whole-shot VERDICT re-derived from the stored per-check flags
    through diag_law's ONE chain (the 23:17 crash window: a
    CONCATENATED check name died in the summary — schema absent-fields
    are NAMED here, never defaulted).
  * PNGs exist, sha256 + bytes match report (existence/CHECKSUMS only
    — this tool NEVER decodes pixels and never claims a still LOOKS
    right: brief items 6/7; the byte-law of burned captions is the
    entry-41 auditor's job, python3 -I tools/e41_hud_audit.py <dir>).
  * the manifest DIGEST in meta equals the digest the PREP builder
    re-derives from THIS run dir (the stills are bound to the ledgers
    they claim, not just to plausible numbers).
  * events.jsonl cross-links: one diag_frame row per rendered still,
    same name/t/verdict; key_event rows equal the re-derived
    key_events count; report.md carries the PENDING line and every
    refusal.

ERA LAW (the HUD auditor's 2026-11-23 lesson, re-earned here before
anyone re-runs this tool on the REJECTED 2026-12-02 batches): this
file audits ROUND-FOUR evidence, and round four prints its era —
meta.laws_era is COMPARED to diag_law.LAWS_ERA first, so pointing
this auditor at the 09:17 or 15:51 dir (or any older batch) prints
"predates ROUND FOUR" naming the stored stamp, never a mystery
failure three checks deeper. A hand-edited stamp is caught by the
same compare. That old footage was audited by the auditor OF ITS ERA
inside its own window; it is kept as evidence of what was REJECTED.

usage:
  python3 -I tools/e41_diag_report.py <diag dir>...   # real rechecks
  python3 -I tools/e41_diag_report.py --self-check    # fixture gate

A diag dir is <run>/isaac/diag_shots/<stamp>/ — the same walk-up law
the entry-41 HUD auditor uses, so one path serves both auditors.
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))   # so "from src.world import World"
                                # resolves no matter who launched us
                                # (the window's OWN terrain import is
                                # that spelling — one sampler, one
                                # way to name it)
import cine_law                                        # noqa: E402
import diag_law                                        # noqa: E402
import replay_law                                      # noqa: E402
import visual_playback as vpmod                        # noqa: E402
# visual_playback imports clean WITHOUT pxr (every isaacsim import is
# inside functions) — the recheck needs its CINE_PARTS / ground_parts,
# the ONE parts law the builder and _diag share; re-implementing the
# part names here would be a second spelling to drift.

T_T = 1e-6      # t / depth / float64-math agreement (both sides CPU)
T_C = 1e-4      # stored CAMERA pos vs the replayed law: the report
                # stores the USD ops (Gf.Vec3f = float32; at these
                # coordinates the quantization step is ~1e-5), so an
                # honest ops-vs-law compare cannot be tighter than
                # the storage. Teeth BOTH ways (self-check): a 3e-5
                # float32 round-trip must NOT spurious-fail, a 1e-2
                # tamper MUST fail — 1e-4 sits two orders under the
                # smallest meaningful move and an order above noise.
T_O = 1e-3      # optics (stored as float attr round-trips)
T_PX = 2e-3     # report bboxes are rounded to 3 decimals
T_EXACT = 1e-9  # float64 replay of float64 math: bit-parity minus
                # json round-trip noise — no tolerance story needed,
                # the SAME pure function ran on the SAME stored inputs


def _f32(x):
    """the float32 round-trip USD ops storage performs (the window
    stores Gf.Vec3f; the fixture mirrors that storage honestly —
    quantization must live in the DATA, never be papered over by a
    tolerance the data never needed)."""
    return struct.unpack("f", struct.pack("f", float(x)))[0]


class _Fail(Exception):
    pass


def _chk(cond, msg):
    if not cond:
        raise _Fail(msg)


def _close(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


def _law_optics(mode, res):
    """the ONE optics table, mode-keyed (the placement inputs carry
    list(optics); the recheck re-derives it from cine_law instead of
    trusting the stored numbers)."""
    if mode == "follow":
        return (cine_law.FOLLOW_FOCAL, cine_law.FOLLOW_APW_H,
                cine_law.apw_v(cine_law.FOLLOW_APW_H, res))
    if mode == "site":
        return (cine_law.SITE_FOCAL, cine_law.SITE_APW_H,
                cine_law.apw_v(cine_law.SITE_APW_H, res))
    return (cine_law.WIDE_FOCAL, cine_law.WIDE_APW_H,
            cine_law.apw_v(cine_law.WIDE_APW_H, res))


def _law_inputs_box(mode, mission, kinds, tools, shot):
    """(1) of the placement double-sided pin: the inputs box must
    FOLLOW FROM the ledgers — nominal_box(pose, body_kind) for a
    follow, site_nominal_box(marker+present pile+beams) for a site,
    wide_box(hands' YAW-ROTATED nominal boxes at the shot instant +
    marker cubes) for the wide. ROUND FOUR: cluster_lists died with
    the c2-node lesson (its 300 m off-screen cluster made an empty
    map), and with it the measured-vs-nominal EXEMPTION below — the
    wide's nominal box is now built from the SAME body law the stage
    draws, so one tolerance serves every mode. A stored box that no
    ledger law produces is a hand-edit, not evidence."""
    if mode == "follow":
        p = mission.pose_at(shot["subject"], shot["t"])
        if p is None:
            return None
        return diag_law.nominal_box(
            p, diag_law.body_kind(kinds, tools, shot["subject"]))
    if mode == "site":
        return diag_law.site_nominal_box(mission, shot["subject"],
                                         shot["t"])
    return diag_law.wide_box(mission, kinds, tools, shot["t"])


def _law_base_az(mode, mission, shot):
    """the law's BASE bearing, re-derived: follow = behind the agent
    on its OWN derived heading; site = the named site bearing
    (candidate zero, not the answer — the rejected batch rode exactly
    that bearing into the pile's flank); wide = the SUN bearing (round
    four: the production wide call passes az_deg = SUN_AZ_DEG — one
    lighting story across all five looks — and an az the law never
    passes is a hand-edit)."""
    if mode == "follow":
        p = mission.pose_at(shot["subject"], shot["t"])
        return None if p is None else p[3] + 180.0
    if mode == "site":
        return cine_law.SITE_AZ_DEG
    return diag_law.SUN_AZ_DEG


def _find_run_dir(diag_dir: Path, meta):
    """production layout: walk up to the dir owning scenario.json,
    identical to the entry-41 HUD auditor. meta["out_dir"] is the
    session's own record of the run dir — trusted ONLY as a fallback
    and only if it really owns a scenario.json (a fixture/self-check
    diag dir lives under tmp/, where no scenario.json is above it)."""
    p = diag_dir.resolve()
    d = next((d for d in (p, *p.parents)
              if (d / "scenario.json").is_file()), None)
    if d is not None:
        return d
    od = str(meta.get("out_dir") or "")
    cand = Path(od) if Path(od).is_absolute() else ROOT / od
    if (cand / "scenario.json").is_file():
        return cand
    raise _Fail(f"no scenario.json up the tree from {diag_dir} and "
                f"meta out_dir {od!r} does not own one either — the "
                "recheck re-derives from the run's OWN ledgers, so it "
                "refuses a diag dir whose ledgers it cannot locate")


def _terrain_sampler(mission, meta):
    """the sim's OWN ground_at — src/world.py over the terrain paths
    the report NAMES in meta (which the manifest digest binds). The
    recheck does not re-implement bilinear sampling any more than it
    re-implements the camera: one law, N measurements. ENTRY 8G: an
    EMPTY-grid run (world_mode says so, and the manifest's own world
    block is checked, not trusted) replays through the window's OWN
    cine_world loader mirror — World.empty() + the scenario's planted
    boxes — the same ground the --cine placement used there; the
    recheck still refuses to invent a flat ground for a MAP run."""
    from src.world import World
    if (mission.man["world"].get("empty")
            and str(meta.get("world_mode", "")).startswith("EMPTY")):
        return vpmod.cine_world(mission.scen).ground_at
    tn = str(meta.get("terrain_npy")
             or mission.man["world"]["terrain_npy"])
    gn = str(meta.get("terrain_geom_npz")
             or mission.man["world"]["geom_npz"])
    tp = Path(tn) if Path(tn).is_absolute() else ROOT / tn
    gp = Path(gn) if Path(gn).is_absolute() else ROOT / gn
    _chk(tp.is_file() and gp.is_file(),
         f"meta terrain paths {tn!r}/{gn!r} do not name files on disk "
         "— the terrain law the placement claims to have tested "
         "against cannot be replayed; REFUSE, never fall back to a "
         "flat ground the window never used")
    return World(str(tp), str(gp)).ground_at


def recheck_diag_dir(diag_dir: Path) -> int | None:
    """one diag dir -> item count (PASS) or None (sentinel FAIL,
    printed with shot + field + both sides). Never returns an error
    code that could be confused with a count."""
    diag_dir = Path(diag_dir)
    items = 0

    def chk(c, m):
        nonlocal items
        _chk(c, m)
        items += 1

    rp = diag_dir / "report.json"
    _chk(rp.is_file(), f"{diag_dir}: no report.json — nothing to "
                       "recheck")
    rep = json.loads(rp.read_text())
    meta, shots = rep["meta"], rep["shots"]
    mp = diag_dir / "meta.json"
    _chk(mp.is_file(), "no meta.json")
    chk(json.loads(mp.read_text()) == meta,
        "meta.json and report.json's meta section must be the SAME "
        "object — two metas could disagree about the PENDING state")

    # ---- PENDING / final-video law (brief items 7/8) ----
    chk(meta.get("human_visual_inspection") == "PENDING",
        "meta.human_visual_inspection must read PENDING — a recheck "
        "of a dir whose author already claims eyes-on is a different "
        "(human-side) document, not this audit")
    chk(str(meta.get("final_video", "")).startswith("NOT RENDERED"),
        "meta.final_video must read NOT RENDERED (brief item 8 — this "
        "gate exists precisely because no final video was made yet)")

    # ---- ERA GATE (HUD auditor's era-law rhyme, ROUND FOUR form):
    # the era is a PRINTED string the window writes and the auditor
    # compares — not an absence the auditor infers. Pointing this
    # auditor at the rejected 09:17/15:51 dirs (or a round-two dir)
    # must print "predates ROUND FOUR" with the STORED era named,
    # never a mystery failure three checks deeper. A hand-edited
    # era string is caught by the same compare. ----
    _era = str(meta.get("laws_era") or "")
    _chk(_era == diag_law.LAWS_ERA,
         f"{diag_dir}: meta.laws_era {_era!r} != "
         f"diag_law.LAWS_ERA {diag_law.LAWS_ERA!r} — this dir "
         "predates the CURRENT law era (or its era stamp was "
         "edited). ERA LAW "
         "(learned auditing 2026-11-23 HUD captions against an "
         "evolved layout, executed for round three and re-earned as "
         "a printed stamp since): this auditor audits "
         f"{diag_law.LAWS_ERA} evidence (ROUND FIVE 8N: the "
         "mode-aware follow band, the lens-clearance check and the "
         "WIDE-fallback law are NEW laws an older batch never saw); "
         "an older batch was audited by the auditor OF ITS "
         "ERA inside its own window, and stays as evidence of what "
         "was REJECTED — never re-judged by laws it never saw")
    _chk("visibility_scan" in meta,
         f"{diag_dir}: meta.visibility_scan absent — no stage scan "
         "was stored, so the occlusion replay has NO rows to run "
         "over. REFUSE, never re-derive boxes from the manifest set "
         "(the 778-box set was the round-two blind spot this whole "
         "round closes)")
    scan = meta.get("visibility_scan")
    _chk(isinstance(scan, list) and all(
        isinstance(r, dict) and {"path", "lo", "hi"} <= set(r)
        and len(r["lo"]) == len(r["hi"]) == 3 for r in scan),
        "meta.visibility_scan rows malformed — each must carry "
        "path/lo/hi; the occlusion replay runs over THESE exact rows")
    chk(not any(str(r["path"]).startswith(p)
                for r in scan for p in diag_law.VIS_SKIP_PATH_PREFIXES),
        "a stored scan row carries a machinery/terrain prefix the ONE "
        "skip law (diag_law.VIS_SKIP_PATH_PREFIXES) forbids — the "
        "whole-map terrain AABB in the box set would convict every "
        "ray; terrain lives in its own sampled arithmetic")

    chk(diag_law.MIN_SUBJECT_MAXDIM_FRAC == meta.get(
            "min_subject_maxdim_frac")
        and diag_law.CENTER_BAND_FRAC == meta.get("center_band_frac")
        and diag_law.CLOSE_FRAC_HI == meta.get("close_frac_hi")
        and diag_law.WIDE_FIT_FRAC == meta.get("wide_fit_frac")
        and diag_law.CLOSE_TARGET_FRAC == meta.get(
            "close_target_frac")
        # ENTRY 8N: the FOLLOW band and the lens-clearance law are
        # constants the window scored with — the recheck re-scores
        # under the SAME numbers or it audits a different law.
        and diag_law.FOLLOW_MIN_FRAC == meta.get("follow_min_frac")
        and diag_law.FOLLOW_FRAC_HI == meta.get("follow_frac_hi")
        and diag_law.FOLLOW_TARGET_FRAC == meta.get(
            "follow_target_frac")
        and diag_law.CAM_CLEAR_M == meta.get("cam_clear_m")
        and diag_law.ROBOT_CLEAR_M == meta.get("robot_clear_m")
        and diag_law.CAM_ABOVE_GROUND_M == meta.get(
            "cam_above_ground_m")
        and list(diag_law.AZ_CANDS) == meta.get("az_cands")
        and list(diag_law.DIST_CANDS) == meta.get("dist_cands")
        and {str(k): float(v) for k, v in
             (meta.get("close_elev_deg") or {}).items()}
        == {str(k): float(v) for k, v in
            diag_law.CLOSE_ELEV_DEG.items()}
        and _close(meta.get("sun_az_deg", -1e18), diag_law.SUN_AZ_DEG,
                   T_O)
        and _close(meta.get("sun_elev_deg", -1e18),
                   diag_law.SUN_ELEV_DEG, T_O),
        "meta must carry the SAME band/target/clearance/ladder/"
        "elevation/sun constants the diag law states, or the recheck "
        "would re-derive verdicts under different laws than the "
        "session applied (and the ladder replay could not mean the "
        "same walk; the sun constants ARE the walk's order — they "
        "come from the SHIPPED lighting asset, and meta carries them "
        "so the replay is replayable without re-parsing USD)")
    chk(meta.get("occlusion_limits") == diag_law.OCCLUSION_LIMITS_NOTE,
        "meta.occlusion_limits must be diag_law's ONE provenance "
        "constant — a paragraph re-worded per call site is a law "
        "that drifts")
    md = diag_dir / "report.md"
    _chk(md.is_file(), "no report.md")
    mdt = md.read_text()
    chk("HUMAN VISUAL INSPECTION: PENDING" in mdt,
        "report.md must carry the PENDING line — the human gate lives "
        "in the document the author uploads, not only in JSON")

    # ---- ledgers: run dir, PREP digest binding, law plan ----
    run_dir = _find_run_dir(diag_dir, meta)
    mission = replay_law.Mission(run_dir)
    chk(meta.get("manifest_digest") == mission.man["digest"],
        f"meta.manifest_digest {str(meta.get('manifest_digest'))[:16]}"
        "… != digest re-derived from the run dir's own PREPPED "
        "manifest — the stills are not bound to THESE ledgers")
    # ROUND FOUR: the wreckage the site box brackets is a CLAIM the
    # ledger can answer. meta.wreckage_prims (site -> prim path +
    # clear_t) re-derives from the manifest's OWN edits through
    # diag_law.edit_site — the same function build_wreckage and
    # site_nominal_box read — so "we painted beams at crash_w and
    # they vanish at 245 s" is replayable arithmetic, and the three
    # ends (placement law <-> builder <-> --gfx item 14's stage
    # measurement) stay ONE law.
    _wkr = meta.get("wreckage_prims")
    _exp_wk: dict = {}
    for _e4 in mission.edits:
        _s4 = diag_law.edit_site(mission.man, _e4)
        if _s4 is not None:
            _exp_wk[_s4] = min(_exp_wk.get(_s4, 1e30),
                               float(_e4["t"]))
    chk(isinstance(_wkr, dict) and set(_wkr) == set(_exp_wk)
        and all(isinstance(_wkr[k], dict)
                and str(_wkr[k].get("prim")) == f"/Wreckage/{k}"
                and isinstance(_wkr[k].get("clear_t"),
                               (int, float))
                and _close(_wkr[k]["clear_t"], _exp_wk[k], T_T)
                for k in _exp_wk),
        # str(), never dict(): the MESSAGE builds eagerly and must
        # survive whatever type it is naming (a list would TypeError
        # before the audit could FAIL it — the auditor cannot crash
        # on the shape it exists to convict):
        f"meta.wreckage_prims {_wkr!r} != the site groups "
        f"the ledger's edits require {dict(_exp_wk)} — every edit "
        "names a site (its own `site` field, else the nearest "
        "marker), each site owns exactly one /Wreckage/<site> group, "
        "and clear_t is the EARLIEST clear for that site")
    res = tuple(meta["cine_res"])
    chk(len(res) == 2 and res[0] > 0 and res[1] > 0,
        "meta.cine_res must be a real (w, h) — every px fraction in "
        "the report is divided by it")
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
    tools = {a: diag_law.ground_tag(f)
             for a, f in mission.scen["fleet"].items()}
    ground_at = _terrain_sampler(mission, meta)
    plan = cine_law.segment_plan(mission.key_events(),
                                 mission.cam_agents(),
                                 mission.t0, mission.t_end)
    plan5 = diag_law.shot_plan(plan, kinds, mission.t0)
    chk(len(plan5) == len(shots) == 5,
        f"the report must hold EXACTLY the five requested shots "
        f"(report {len(shots)}, law plan {len(plan5)}) — a sixth "
        "photogenic extra or a dropped requested view both fail")
    chk(json.loads(json.dumps(plan5)) == meta.get("shot_plan"),
        "meta.shot_plan != the plan re-derived from the ledgers here "
        "— the report's own copy of the shot table must be the law's")

    # report.md shows every refusal (a dropped refusal = an invisible gap)
    for s in plan5:
        if "refused" in s:
            chk(s["shot_id"] in mdt,
                f"refusal {s['shot_id']} missing from report.md")

    # ---- per-shot re-derivation ----
    for p5, st in zip(plan5, shots):
        sid = p5["shot_id"]
        chk(st["shot_id"] == sid, f"shot order: report {st['shot_id']} "
                                  f"!= law plan {sid}")
        if "refused" in p5:
            chk("refused" in st and p5["refused"] == st["refused"],
                f"{sid}: law plan REFUSES this shot and the report "
                "must carry the identical refusal (never a still for "
                "a moment the ledger never cut to)")
            continue
        chk("refused" not in st, f"{sid}: report refuses a shot the "
                                 "ledger DOES back — a refusal the "
                                 "rows contradict is as false as an "
                                 "invented shot")
        chk(st.get("mode") == p5["mode"]
            and st.get("subject") == p5["subject"]
            and _close(st.get("t"), p5["t"], T_T),
            f"{sid}: stored shot (mode={st.get('mode')} "
            f"subject={st.get('subject')} t={st.get('t')}) != "
            f"law-rederived (mode={p5['mode']} subject={p5['subject']} "
            f"t={p5['t']}) — t/subject drift is a hand-edit or a "
            "law change, both fatal")

        if not st.get("rendered"):
            # a planned-but-never-rendered still is a RECORDED state
            # (clean_exit False — the window was cut), not a lie, but
            # it must be marked as such on every layer and the count
            # must say so: what the recheck refuses is a verdict-less
            # gap presented as coverage.
            chk("png" not in st and "verdict" in st
                and st["verdict"].startswith("NOT RENDERED")
                and meta["clean_exit"] is False,
                f"{sid}: planned shot rendered= False — the honest "
                "shape is NO png claim, a NOT RENDERED verdict and "
                "clean_exit False; anything else hides a hole in the "
                "window")
            continue

        # PNG existence + digests (existence/CHECKSUMS ONLY — the
        # recheck never decodes pixels and says so; the LOOK is the
        # human/ChatGPT step, PENDING)
        png = diag_dir / st["png"]
        chk(png.is_file(), f"{sid}: claimed png {st['png']} is not on "
                           "disk")
        b = png.read_bytes()
        chk(hashlib.sha256(b).hexdigest() == st["png_sha256"],
            f"{sid}: png sha256 != report (the bytes the report "
            "hashed are not the bytes on disk)")
        chk(len(b) == st["png_bytes"],
            f"{sid}: png byte count != report")
        chk(st.get("rendered") is True, f"{sid}: report says not "
                                        "rendered but claims a png")

        # ---- PLACEMENT: two-sided (new, round three) ----
        pl = st.get("placement")
        _chk(isinstance(pl, dict) and pl.get("inputs")
             and pl.get("chosen"),
             f"{sid}: no placement record (inputs+chosen) — the "
             "pixels of a round-three still obeyed a SEARCH and the "
             "report must carry it; a rendered shot without one is "
             "round-two-era evidence in a round-three audit")
        mode = pl["inputs"]["mode"]
        _fbrow = mode == "wide_fallback"      # ENTRY 8N, req 5
        chk(mode == p5["mode"] or (_fbrow
                                   and p5["mode"] in ("follow",
                                                      "site")),
            f"{sid}: placement input mode {mode!r} != the shot's "
            f"mode {p5['mode']!r} — the search that ran is not the "
            "search this row claims (the ONE admitted exception: a "
            "follow/site row whose close-up ladder FAILED every "
            "candidate films the wide_fallback — the segment's safe "
            "answer, stamped as such and replayed below)")
        if _fbrow:
            _chk(pl.get("fallback_of")
                 and pl["inputs"].get("fallback_of"),
                 f"{sid}: mode wide_fallback WITHOUT the "
                 "fallback_of stamps (failed check names + the "
                 "close-up inputs that produced them) — an "
                 "unlabelled wide pose on a close-up row is a "
                 "hand-cut, not a law's fallback")
        ib = pl["inputs"]["box"]
        want_box = _law_inputs_box(mode, mission, kinds, tools, p5)
        _chk(want_box is not None,
             f"{sid}: the ledger cannot produce this shot's "
             "placement box at all")
        chk(all(abs(want_box[0][k] - ib[0][k]) < T_EXACT
                and abs(want_box[1][k] - ib[1][k]) < T_EXACT
                for k in range(3)),
            f"{sid}: placement INPUTS box {[ib[0], ib[1]]} != the "
            f"ledger-derived nominal box {[list(want_box[0]), list(want_box[1])]} "
            "— a stored search input no law produces is a hand-edit")
        opt_law = _law_optics(mode, res)
        chk(all(abs(a - bb) < 1e-12 for a, bb
                in zip(pl["inputs"]["optics"], opt_law)),
            f"{sid}: placement optics {pl['inputs']['optics']} != "
            f"the ONE cine_law optics for mode {mode!r} {list(opt_law)}")
        az_law = _law_base_az(mode, mission, p5)
        _chk(az_law is not None, f"{sid}: no base bearing")
        chk(abs(pl["inputs"].get("base_az_deg")
                - az_law) < T_EXACT,
            f"{sid}: base bearing != the law's (follow: behind "
            "the agent's OWN heading; site: the named site "
            "bearing as candidate ZERO; wide: the SUN bearing — "
            "round four put every look on the sun side and inputs "
            "record the number it actually passed)")
        if mode in ("follow", "site"):
            # the sun-side ORDER is an INPUT of the ladder, not a
            # side effect: replaying without it replays a DIFFERENT
            # search and the "same winner" claim would be fiction.
            # (The dead-literal rhyme again: this compare must name
            # the spelling production WRITES — read off _cine_place,
            # not remembered.)
            _sun_in = pl["inputs"].get("sun_az_deg")
            chk(isinstance(_sun_in, (int, float))
                and _close(_sun_in, diag_law.SUN_AZ_DEG, T_EXACT),
                f"{sid}: close-up placement inputs carry no "
                f"sun_az_deg == diag_law.SUN_AZ_DEG "
                f"({diag_law.SUN_AZ_DEG}) — the walk's ORDER is a "
                "law input the replay must re-apply")
        # (2) REPLAY the ladder from the stored inputs — same pure
        # functions, same stored scan set, the sim's own sampler,
        # production's EXACT kwargs (the probe-mirror law: replay a
        # different kwarg set and you replay a different search):
        ibox = (tuple(ib[0]), tuple(ib[1]))
        if mode == "wide":
            cand2 = diag_law.place_wide(ibox, tuple(opt_law), res,
                                        az_deg=diag_law.SUN_AZ_DEG,
                                        ground=ground_at)
        elif mode == "wide_fallback":
            # ENTRY 8N: replay BOTH halves of the fallback decision.
            # (a) the close-up the segment WANTED must genuinely
            # fail on the stored scan+terrain — a fallback the ladder
            # would not have chosen is a hand-cut wide in disguise;
            # (b) the wide pose must be exactly place_wide on the
            # stored box at the shot instant.
            _fo = pl["inputs"]["fallback_of"]
            _fbox = (tuple(_fo["box"][0]), tuple(_fo["box"][1]))
            _fcen = tuple((_fbox[0][k] + _fbox[1][k]) / 2.0
                          for k in range(3))
            _candc = diag_law.place_closeup(
                _fcen, _fbox, _fo["base_az_deg"],
                tuple(_fo["optics"]), res, mode=_fo["mode"],
                ground=ground_at, blockers=scan,
                sun_az_deg=diag_law.SUN_AZ_DEG)
            _chk(_candc["failed"],
                 f"{sid}: fallback REJECTED — the close-up ladder "
                 "FULLY PASSES on the stored scan+terrain, so the "
                 "wide pose was NOT the law's answer")
            chk(sorted(pl["fallback_of"].get("failed") or [])
                == sorted(_candc["failed"]),
                f"{sid}: fallback_of.failed "
                f"{pl['fallback_of'].get('failed')} != the check "
                f"names the replayed ladder fails "
                f"{sorted(_candc['failed'])} — the WHY must replay")
            chk(_close(_fo.get("sun_az_deg", -1e18),
                       diag_law.SUN_AZ_DEG, T_EXACT),
                f"{sid}: fallback close-up inputs carry no "
                "sun_az_deg == the law's — the walk's ORDER is a "
                "law input the replay must re-apply")
            cand2 = diag_law.place_wide(ibox, tuple(opt_law), res,
                                        az_deg=diag_law.SUN_AZ_DEG,
                                        ground=ground_at)
        else:
            cen2 = tuple((ibox[0][k] + ibox[1][k]) / 2.0
                         for k in range(3))
            cand2 = diag_law.place_closeup(
                cen2, ibox, pl["inputs"]["base_az_deg"],
                tuple(opt_law), res, mode=mode, ground=ground_at,
                blockers=scan, sun_az_deg=diag_law.SUN_AZ_DEG)
        ch = pl["chosen"]
        chk(all(abs(a - bb) < T_EXACT
                for a, bb in zip(ch["pos"], cand2["pos"])),
            f"{sid}: placement replay DIVERGED — stored chosen pos "
            f"{ch['pos']} != ladder replay {list(cand2['pos'])} "
            "(same inputs + stored scan + stored terrain must give "
            "the same winner: one law, N measurements)")
        chk(all(abs(a - bb) < T_EXACT
                for a, bb in zip(ch["look"], cand2["look"])),
            f"{sid}: placement replay look != the ladder's")
        chk(abs(pl["px"]["maxdim_frac"]
                - cand2["px"]["maxdim_frac"]) < 1e-9,
            f"{sid}: placement px frac {pl['px']['maxdim_frac']} != "
            f"replayed {cand2['px']['maxdim_frac']}")
        if mode in ("follow", "site"):
            # the visibility dict rides SIBLING to chosen (the window
            # writes placement.visibility, not placement.chosen.-
            # visibility — the 23:17 phantom-key class lives by
            # ASSUMING a shape instead of READING one):
            chk(list(ch["cand"]) == list(cand2["cand"])
                and ch["checks"] == cand2["checks"]
                and ch["failed"] == cand2["failed"]
                and pl.get("visibility") is not None
                and all(pl["visibility"].get(k)
                        == cand2["visibility"].get(k)
                        for k in ("rays", "buried", "tested", "hits",
                                  "terrain_hits", "ok")),
                f"{sid}: placement replay DIVERGED on the winner "
                "(cand/checks/failed/visibility) — the stored search "
                "is not the one this ladder runs on THIS stored scan")
        # the camera the pixels obeyed (USD ops, float32) vs the
        # replayed winner (float64) — the ONLY 1e-4 window in the
        # file, and its two teeth run in the self-check:
        cam = st["camera"]
        chk(all(_close(a, bb, T_C) for a, bb
                in zip(cam["pos"], cand2["pos"])),
            f"{sid}: stored camera pos {cam['pos']} != placement "
            f"replay {list(cand2['pos'])} (ops float32 vs law "
            f"float64, window {T_C:g} m)")
        chk(all(_close(a, bb, T_T) for a, bb
                in zip(st["target"], cand2["look"])),
            f"{sid}: stored look target {st['target']} != ladder "
            f"{list(cand2['look'])}")
        chk(_close(cam["focal_mm"], opt_law[0], T_O)
            and _close(cam["apw_h_mm"], opt_law[1], T_O)
            and _close(cam["apw_v_mm"], opt_law[2], T_O),
            f"{sid}: stored optics != the ONE optics table for "
            f"mode {mode!r} (focal/apw_h/apw_v)")
        chk(cam["clip_near"] == meta["clip_range"][0]
            and cam["clip_far"] == meta["clip_range"][1],
            f"{sid}: per-shot clip range != meta clip_range")
        chk(st["camera_pos_matches_law"] is (st["camera_pos_err_m"]
                                             < 1e-2)
            and st["optics_match_law"] is True,
            f"{sid}: camera-vs-law booleans inconsistent with their "
            "stored errors")
        chk(st["orient_aims_target_deg"] < 0.5,
            f"{sid}: camera axis off its own look-at target by "
            f"{st['orient_aims_target_deg']:.3f} deg")

        # subject geometry re-derived from the STORED world AABB
        box = st["subject_aabb_world"]
        _chk(box is not None, f"{sid}: no stored subject AABB")
        # (the wide-OR exemption clause is DEAD, round four: it
        # was honest only while the wide framed a cluster AABB no
        # stage prim matched. wide_box is built from the SAME
        # yaw-rotated body law the builder paints — gfx item 12's
        # yaw-116.6 pass EXECUTES that agreement on the real stage —
        # so one tolerance now serves all five modes. An exemption
        # kept after its excuse died is how drift hides.)
        chk(all(abs(box["lo"][k] - ib[0][k])
                <= diag_law.NOMINAL_MEASURE_TOL_M
                and abs(box["hi"][k] - ib[1][k])
                <= diag_law.NOMINAL_MEASURE_TOL_M for k in range(3)),
            f"{sid}: the MEASURED subject box is more than "
            f"nominal ({diag_law.NOMINAL_MEASURE_TOL_M} m) from the "
            "box the camera law framed — the camera is framing a box "
            "the geometry does not have (the nominal-vs-built pin "
            "--gfx-check items 12/14 execute on the stage, bodies "
            "AND wreckage beams; this compares "
            "the two stored boxes the report itself carries)")
        px = diag_law.project_bbox_px(
            diag_law.aabb_corners(box["lo"], box["hi"]),
            cam["pos"], st["target"],
            (cam["focal_mm"], cam["apw_h_mm"], cam["apw_v_mm"]), res)
        sp = st["subject_px"]
        chk(_close(sp["px_w"], px["px_w"], T_PX)
            and _close(sp["px_h"], px["px_h"], T_PX)
            and _close(sp["maxdim_frac"], px["maxdim_frac"], 1e-9)
            and _close(sp["area_frac"], px["area_frac"], 1e-9),
            f"{sid}: stored px sizes != sizes re-derived from the "
            "stored AABB through the tag law — the 'meaningful "
            "portion of frame' claim must survive re-painting the "
            "arithmetic")
        chk(sp["corners_behind"] == px["corners_behind"]
            and sp["frustum_ok"] == px["frustum_ok"]
            and _close(sp["onframe_frac"], px["onframe_frac"], 1e-9),
            f"{sid}: frustum(front-of-cam)/behind/on-frame-overflow "
            "facts != re-derived")
        # framing as the MODE-AWARE band through the ONE function
        # (the stale "overview" literal is dead HERE too — a compare
        # that never matches silently scores the wide shot against
        # the close-up ceiling). ENTRY 8N: the edges follow the
        # SEARCH THAT RAN — a wide_fallback row is scored at the WIDE
        # edge (its subject is the cluster the safe pose was fit to;
        # scoring it at the close-up band would convict the law's own
        # correct answer), and follow/site use the FOLLOW band vs the
        # SITE band respectively.
        _fr_mode = mode
        chk(st["framing_ok"] is diag_law.framing_ok(
                sp, res, meta["min_subject_maxdim_frac"],
                max_dim_frac=(meta["follow_frac_hi"]
                              if _fr_mode == "follow"
                              else meta["close_frac_hi"]
                              if _fr_mode == "site"
                              else meta["wide_fit_frac"])),
            f"{sid}: framing_ok != the threshold law applied to the "
            f"stored px (band per placement mode {_fr_mode!r}; a "
            "flipped verdict FAILS)")
        chk(st["centered_ok"] is (None if _fr_mode not in ("follow",
                                                           "site")
                                  else diag_law.centered_ok(
                                      sp, res, meta["center_band_frac"])),
            f"{sid}: centered_ok != band law on stored px (wide AND "
            "wide_fallback are tri-state None — the whole cluster is "
            "never 'off center')")
        chk(st["clip_ok"] is diag_law.clip_ok(
                sp, cam["clip_near"], cam["clip_far"]),
            f"{sid}: clip_ok != clip law on stored depths")
        chk(st["projection_matrix_agrees_px"] is not None
            and st["projection_matrix_agrees_px"] <= 2.0,
            f"{sid}: in-session matrix-vs-law disagreement "
            f"{st['projection_matrix_agrees_px']} px > 2 — the pixels "
            "and the reported numbers would be different pictures")

        # OCCLUSION REPLAY (round three): the SAME 9 rays over the
        # STORED scan set + the sim's OWN sampler. The old manifest-
        # box re-run is gone — re-deriving against 778 boxes would
        # certify the blind spot this whole round exists to close.
        lo, hi = box["lo"], box["hi"]
        bc = tuple((a + bb) / 2.0 for a, bb in zip(lo, hi))
        oc2 = diag_law.rayset_clear(tuple(cam["pos"]),
                                    [bc] + diag_law.aabb_corners(lo,
                                                                 hi),
                                    scan, lo, hi, ground_at)
        soc = st["occlusion"]
        chk(soc["ok"] == oc2["ok"]
            and sorted(soc["hits"]) == sorted(oc2["hits"])
            and soc["terrain_hits"] == oc2["terrain_hits"]
            and soc["buried"] == oc2["buried"]
            and soc["rays"] == oc2["rays"]
            and soc["tested"] == oc2["tested"],
            f"{sid}: occlusion != re-run of the 9-ray rayset over "
            f"the STORED scan set (stored rays={soc.get('rays')} "
            f"buried={soc.get('buried')} tested={soc.get('tested')} "
            f"terr={soc['terrain_hits']} ok={soc['ok']} "
            f"hits={soc['hits']} vs replay rays={oc2['rays']} "
            f"buried={oc2['buried']} tested={oc2['tested']} "
            f"terr={oc2['terrain_hits']} ok={oc2['ok']} "
            f"hits={oc2['hits']})")
        chk(soc["limits"] == diag_law.OCCLUSION_LIMITS_NOTE,
            f"{sid}: occlusion provenance string != diag_law's ONE "
            "constant (four ends ride one spelling: result, report, "
            "meta, this compare)")

        # THE SCHEMA GATE (the 2026-12-01 23:17 window wrote NO
        # report at all — it KeyError-crashed on a field name the
        # builder had CONCATENATED, after rendering one still). Had
        # it written a PARTIAL report, a stored shot missing a check
        # field must be NAMED here — the auditor neither crashes on
        # absent data (a KeyError buries the other 4 shots' verdicts)
        # nor re-derives a verdict over it as if the check had run:
        absent = [f for f in ("association", "luma") if f not in st]
        absent += diag_law.missing_rendered_checks(st)
        chk(not absent,
            f"{sid}: rendered shot entry MISSING fields {absent} — a "
            "scored still must carry an explicit True/False for every "
            "check plus its association record and luma; the recheck "
            "refuses to re-derive verdicts over absent data")
        # association: re-derive the AND-chain from stored fields,
        # AND the expected-parts from the ONE parts law (the names
        # the builder is bound to build; "expected_parts" drifting
        # from that law is PRESENT-1's pattern — a claim in the
        # report the production law never made):
        assoc = st["association"]
        for a in assoc["checked_agents"]:
            kk2 = diag_law.body_kind(kinds, tools, a["agent"])
            need_law = (sorted(vpmod.CINE_PARTS[kk2])
                        if kk2 in vpmod.CINE_PARTS
                        else sorted(vpmod.ground_parts(
                            tools.get(a["agent"]))))
            chk(sorted(a["expected_parts"]) == need_law,
                f"{sid}/{a['agent']}: expected_parts != the parts law "
                f"body_kind({kk2!r}) selects — {sorted(set(a['expected_parts']) ^ set(need_law))} "
                "drift between the report and what the builder is "
                "law-bound to build")
            re_ok = (a["prim_exists"] and a["parts_ok"]
                     and a["material_bound"]
                     and a["pose_matches_own_rows_m"] is not None
                     and a["pose_matches_own_rows_m"] < 1e-4
                     and a["heading_matches_derived_yaw"])
            chk(a["ok"] is re_ok,
                f"{sid}/{a['agent']}: association ok flag != its own "
                "stored fields")
            need = set(a["expected_parts"])
            chk(need <= set(a["parts_found"]),
                f"{sid}/{a['agent']}: expected parts "
                f"{sorted(need - set(a['parts_found']))} missing from "
                "recorded parts_found")
        if p5["mode"] != "site":
            chk(assoc["all_ok"] == all(a["ok"]
                                       for a in assoc["checked_agents"]),
                f"{sid}: association all_ok != AND over its agents")
        else:
            chk(any("/Markers/" in str(p)
                    for p in st["subject_prims"]),
                f"{sid}: site shot's measured subject prims include "
                "NO /Markers/ prim — the site still would not be a "
                "still OF the site")
        chk(st["association_ok"] is bool(assoc["all_ok"]),
            f"{sid}: association_ok != assoc.all_ok")
        chk(isinstance(st["luma"]["mean"], float)
            and 0.0 <= st["luma"]["nonblack_frac"] <= 1.0,
            f"{sid}: luma fields malformed — NOTE: luma is reported, "
            "NOT re-derived (the recheck never decodes the png; that "
            "is the human's job, PENDING)")

        # whole-shot verdict re-derived through the ONE diag_law
        # chain the window itself scored with — a hand-written copy
        # of the AND-chain here was a second drift risk (the window's
        # copy drifted on a NAME and the summary died; this copy
        # would have kept nodding at whatever the window wrote):
        v_ok = diag_law.rendered_verdict_ok(st)
        want = "MECHANICALLY-OK" if v_ok else "SEE-CHECKS"
        chk(st["verdict"].startswith(want),
            f"{sid}: verdict {st['verdict'][:24]!r} != the AND of its "
            f"own stored flags ({want})")
        chk(mdt.count(f"`{st['png']}`") >= 1,
            f"{sid}: png name absent from report.md's table")

    # ---- counts + events cross-links ----
    n_refused = sum(1 for s in shots if "refused" in s)
    n_render = sum(1 for s in shots
                   if "refused" not in s and s.get("rendered"))
    n_mech = sum(1 for s in shots
                 if s.get("verdict", "").startswith("MECHANICALLY-OK"))
    chk(meta["stills_planned"] == 5 - n_refused
        and meta["stills_rendered"] == n_render
        and meta["stills_mechanically_ok"] == n_mech
        and meta["clean_exit"] == (n_render == 5 - n_refused),
        "meta counts != counts re-derived from the shots array")

    ev = diag_dir / "events.jsonl"
    _chk(ev.is_file(), "no events.jsonl — the audit chain (entry-41 "
                       "HUD auditor rides the same rows) is broken")
    rows = [json.loads(x) for x in ev.read_text().splitlines() if x.strip()]
    dfr = [r for r in rows if r.get("kind") == "diag_frame"]
    chk(len(dfr) == n_render,
        f"{len(dfr)} diag_frame rows vs {n_render} rendered stills — "
        "a still with no evidence row is an unaccounted pixel")
    for r in dfr:
        st = next((s for s in shots if s.get("png") == r["frame"]), None)
        _chk(st is not None, f"events row {r['frame']} matches no "
                             "report shot")
        chk(abs(r["t"] - round(float(st["t"]), 3)) < 1e-9
            and r["shot"] == st["shot_id"]
            and r["verdict"] == st["verdict"]
            and isinstance(r.get("caption"), list) and r["caption"],
            f"events row {r['frame']} disagrees with the report entry "
            "(t/shot/verdict/caption) — the caption's BYTE law is the "
            "entry-41 auditor's job; this recheck pins the linkage")
    kev = [r for r in rows if r.get("kind") == "key_event"]
    ke = mission.key_events()
    chk(len(kev) == len(ke),
        f"{len(kev)} stored key_event rows vs {len(ke)} re-derived "
        "from the ledgers")

    def _rebuild(r):
        # the diag spelling keeps the row-kind and the event-kind
        # apart (observe rows ARE {t, kind, agent, text} — kind IS
        # the event type); reconstruct the observe row exactly.
        d = {k: v for k, v in r.items() if k != "kind"}
        if "event_kind" not in d:
            return None
        d["kind"] = d.pop("event_kind")
        return d
    rebuilt = [_rebuild(r) for r in kev]
    chk(all(rb is not None for rb in rebuilt),
        "a stored key_event row lost its EVENT-kind — the diag law "
        "splits row-kind from event-kind precisely so this index "
        "stays reconstructable")
    rebuilt.sort(key=lambda r: (r["t"], json.dumps(r, sort_keys=True)))
    ke_sorted = sorted(ke, key=lambda r: (r["t"],
                                          json.dumps(r, sort_keys=True)))
    for a, b in zip(rebuilt, ke_sorted):
        chk(a == b,
            f"key_event row at t={a['t']} kind={a.get('kind')} != "
            "re-derived row — the diagnostic's shot reasons must be "
            "the rows themselves, not paraphrases of them")
    return items


# ------------------------------------------------------------- self-check
def _fixture_diag(td: Path):
    """a diag dir built IN TMP from the REAL v2_cut ledgers, in the
    ROUND-THREE production shape: the placement seam is called the way
    _cine_place calls it (nominal/site/cluster box, ONE optics table,
    the ladder with the sim's OWN ground_at), the occlusion is the 9-
    ray rayset, the framing is the mode-aware band, the meta carries
    the constants + the stored scan set. What the fixture CANNOT do
    is a stage scan (no pxr here, and the recheck never needs one):
    the stored scan set is EMPTY — visibility is then rays against
    zero boxes plus REAL terrain, and the honesty of that empty set
    is stated, never faked. Subject AABBs are the PLACEMENT box: the
    window measures the real prims and the recheck pins measured-vs-
    nominal within NOMINAL_MEASURE_TOL_M; the built-vs-nominal half
    of that chain is executed against REAL prims by --gfx-check
    item 12. Tiny placeholder pngs whose real sha/size the report
    records — the recheck checks existence + hash, never pixel
    content, so placeholder bytes are HONEST fixtures, never a fake
    LOOK."""
    from src.world import World
    run_dir = ROOT / "out" / "x1_adaptive_live_v2_cut"
    mission = replay_law.Mission(run_dir)
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
    tools = {a: diag_law.ground_tag(f)
             for a, f in mission.scen["fleet"].items()}
    w = World(mission.man["world"]["terrain_npy"],
              mission.man["world"]["geom_npz"])
    ground = w.ground_at
    res = (1280, 720)
    near, far = 0.5, 2.0e4
    plan = cine_law.segment_plan(mission.key_events(),
                                 mission.cam_agents(),
                                 mission.t0, mission.t_end)
    plan5 = diag_law.shot_plan(plan, kinds, mission.t0)
    d = td / "diag"
    d.mkdir(parents=True)
    shots = []
    for i, s in enumerate(plan5):
        if "refused" in s:
            shots.append({"shot_id": s["shot_id"],
                          "author_label": s["author_label"],
                          "t": None, "mode": None, "subject": None,
                          "refused": s["refused"]})
            continue
        # ---- the placement seam, the SAME calls _cine_place makes
        if s["mode"] == "follow":
            p = mission.pose_at(s["subject"], s["t"])
            bx = diag_law.nominal_box(
                p, diag_law.body_kind(kinds, tools, s["subject"]))
            center = tuple((bx[0][k] + bx[1][k]) / 2.0
                           for k in range(3))
            opt = _law_optics("follow", res)
            base_az = p[3] + 180.0
            cand = diag_law.place_closeup(center, bx, base_az, opt,
                                          res, mode="follow",
                                          ground=ground, blockers=[],
                                          sun_az_deg=diag_law.SUN_AZ_DEG)
            cand["inputs"] = {"mode": "follow",
                              "base_az_deg": base_az,
                              "sun_az_deg": diag_law.SUN_AZ_DEG,
                              "box": [list(bx[0]), list(bx[1])],
                              "optics": list(opt)}
        elif s["mode"] == "site":
            bx = diag_law.site_nominal_box(mission, s["subject"],
                                           s["t"])
            center = tuple((bx[0][k] + bx[1][k]) / 2.0
                           for k in range(3))
            opt = _law_optics("site", res)
            cand = diag_law.place_closeup(
                center, bx, cine_law.SITE_AZ_DEG, opt, res,
                mode="site", ground=ground, blockers=[],
                sun_az_deg=diag_law.SUN_AZ_DEG)
            cand["inputs"] = {"mode": "site",
                              "base_az_deg": cine_law.SITE_AZ_DEG,
                              "sun_az_deg": diag_law.SUN_AZ_DEG,
                              "box": [list(bx[0]), list(bx[1])],
                              "optics": list(opt)}
        else:
            # ROUND FOUR: the wide inputs box is wide_box — the
            # mobile hands' yaw-rotated nominal boxes AT THE SHOT'S t
            # plus the marker cubes. cluster_lists died honestly (it
            # put the c2 node 300 m from the hands and fit an empty
            # map), and the measured-vs-nominal wide exemption died
            # with it: the fixture stores exactly the box the audit
            # will re-derive, same law both sides.
            bx = diag_law.wide_box(mission, kinds, tools, s["t"])
            opt = _law_optics("wide", res)
            cand = diag_law.place_wide(bx, opt, res,
                                       az_deg=diag_law.SUN_AZ_DEG,
                                       ground=ground)
            cand["inputs"] = {"mode": "wide",
                              "base_az_deg": diag_law.SUN_AZ_DEG,
                              "box": [list(bx[0]), list(bx[1])],
                              "optics": list(opt)}
        if s["mode"] == "follow":
            spaths = [f"/PlaybackAgents/{s['subject']}"]
        elif s["mode"] == "site":
            # round four: the site's subject_prims also carry the
            # /Wreckage/<site> GROUP the builder paints (production
            # appends w["prim"] per site whose edit-site matches) —
            # the beams are subject CONTENT at the site instant, and
            # a fixture that left them out would certify a shape the
            # window no longer writes.
            _sites_here = {diag_law.edit_site(mission.man, e)
                           for e in mission.edits}
            spaths = [f"/Markers/{s['subject']}"] + [
                f"/Wreckage/{s['subject']}"] * (
                    1 if s["subject"] in _sites_here else 0) + [
                f"/Occluders/{o['name']}" for o in mission.man["occluders"]
                if o["i"] in [e_i for e in mission.edits
                              for e_i in e["boxes"]
                              if float(s["t"]) < float(e["t"])]]
        else:
            spaths = ([f"/PlaybackAgents/{a}" for a in mission.agents()]
                      + [f"/Markers/{m['name']}"
                         for m in mission.man["markers"]])
        name = f"{i + 1:02d}_{s['shot_id']}.png"
        (d / name).write_bytes(b"\x89PNG fixture bytes "
                               + s["shot_id"].encode())
        # PRODUCTION-FAITHFUL storage: the window's camera pos comes
        # off USD ops (Gf.Vec3f = float32) and its subject_px AND
        # occlusion were computed FROM that quantized cpos, not from
        # the float64 law candidate. The fixture mirrors exactly
        # that: pos_stored is the float32 round-trip of the law pos,
        # and px/occlusion are computed from pos_stored. This makes
        # the CLEAN fixture itself the anti-spurious tooth for T_C
        # (a 1e-6 camera compare would convict this honest storage
        # ~1e-5 apart — the 09:17-era failure class), while the
        # 1 cm and 40 m perturbation teeth keep the window a window,
        # not a free pass. placement.chosen stays float64 — that is
        # what the window stores for the candidate (state, not ops).
        pos = tuple(_f32(v) for v in cand["pos"])
        look = cand["look"]
        lo, hi = [float(v) for v in bx[0]], [float(v) for v in bx[1]]
        corners = diag_law.aabb_corners(lo, hi)
        bcen = tuple((a + b) / 2.0 for a, b in zip(lo, hi))
        oc = diag_law.rayset_clear(pos, [bcen] + corners, [],
                                   lo, hi, ground)
        px = diag_law.project_bbox_px(corners, pos, list(look),
                                      list(opt), res)
        assoc = {"checked_agents": [], "all_ok": True}
        ags = ([s["subject"]] if s["mode"] == "follow"
               else (mission.agents() if s["mode"] == "wide" else []))
        for a2 in ags:
            prow = mission.pose_at(a2, s["t"])
            kk2 = diag_law.body_kind(kinds, tools, a2)
            need = (list(vpmod.CINE_PARTS[kk2])
                    if kk2 in vpmod.CINE_PARTS
                    else list(vpmod.ground_parts(tools.get(a2))))
            assoc["checked_agents"].append(
                {"agent": a2, "prim_exists": True,
                 "expected_parts": need, "parts_found": sorted(need),
                 "parts_ok": True,
                 "rotors_found": (sum(1 for n2 in need
                                      if n2.startswith("rotor_"))
                                  if kk2 == "uav" else None),
                 "material_bound": True,
                 "pose_matches_own_rows_m": 0.0 if prow else None,
                 "heading_matches_derived_yaw": prow is not None,
                 "ok": prow is not None})
            if prow is None:
                assoc["all_ok"] = False
        if s["mode"] == "site":
            assoc["beacon_present"] = True
            assoc["hands_at_site_from_rows"] = []
            assoc["all_ok"] = (assoc["all_ok"]
                               and any("/Markers/" in str(p)
                                       for p in spaths) and bool(spaths))
        assoc.setdefault("all_ok", True)
        # fixture: the camera IS the law camera (camera_for_shot), so
        # its axis aims EXACTLY at its own target — 0 deg. The
        # in-session check measures this off the live ops instead.
        orient_deg = 0.0
        st = {"shot_id": s["shot_id"], "author_label": s["author_label"],
              "t": s["t"], "mode": s["mode"], "subject": s["subject"],
              "why": s["why"], "rendered": True, "png": name,
              "png_sha256": hashlib.sha256(
                  (d / name).read_bytes()).hexdigest(),
              "png_bytes": (d / name).stat().st_size,
              "placement": {
                  "chosen": {k: cand.get(k) for k in (
                      "pos", "look", "az_deg", "dh_m", "cand",
                      "lift_m", "elev_deg", "checks", "failed",
                      "visibility_skipped", "terrain_skipped")},
                  "visibility": cand.get("visibility"),
                  "inputs": cand["inputs"],
                  # placement px = the FLOAT64 candidate's framing
                  # (state side); subject_px below = the framing the
                  # float32 ops pose produced (cpos side). The window
                  # stores BOTH and they differ at float32 noise —
                  # the fixture caught that distinction by FAILING
                  # its own replay at 1e-9, exactly the value of
                  # executing fixtures against production shapes:
                  "px": {"maxdim_frac": cand["px"]["maxdim_frac"]}},
              "camera": {"pos": list(pos), "look": list(look),
                         "focal_mm": opt[0], "apw_h_mm": opt[1],
                         "apw_v_mm": opt[2], "clip_near": near,
                         "clip_far": far},
              "camera_pos_err_m": float(max(
                  abs(a - bb) for a, bb in zip(pos, cand["pos"]))),
              "camera_pos_matches_law": True,
              "optics_match_law": True,
              "orient_aims_target_deg": orient_deg,
              "target": list(look),
              "subject_prims": spaths,
              "subject_aabb_world": {"lo": lo, "hi": hi},
              "subject_px": px,
              "framing_ok": diag_law.framing_ok(
                  px, res,
                  max_dim_frac=(diag_law.CLOSE_FRAC_HI
                                if s["mode"] in ("follow", "site")
                                else diag_law.WIDE_FIT_FRAC)),
              "centered_ok": (None if s["mode"] == "wide"
                              else diag_law.centered_ok(px, res)),
              "clip_ok": diag_law.clip_ok(px, near, far),
              "frustum_ok": px["frustum_ok"],
              "projection_matrix_agrees_px": 0.0,
              "projection_matrix_checked_pts": 5,
              "projection_behind_agree_pts": "5/5",
              "occlusion": oc, "occlusion_ok": oc["ok"],
              "association": assoc, "association_ok": bool(assoc["all_ok"]),
              "luma": {"mean": 42.0, "nonblack_frac": 0.5}}
        # fixture verdict rides the SAME diag_law chain production
        # and the audit both use — three hand-written copies of one
        # AND-chain is how a name can drift in one and nod in the
        # other (the 23:17 lesson):
        st["verdict"] = ("MECHANICALLY-OK"
                         if diag_law.rendered_verdict_ok(st)
                         else "SEE-CHECKS")
        shots.append(st)
    n_render = sum(1 for s in shots if "refused" not in s
                   and s.get("rendered"))
    n_refused = sum(1 for s in shots if "refused" in s)
    # ROUND FOUR: the site groups the LEDGER's edits require.
    # Production writes {site: {prim, clear_t}} straight off
    # man["edits"] via diag_law.edit_site (build_wreckage's own
    # return), and the recheck RE-DERIVES the same map from the same
    # edits; a fixture that wrote {} while the real manifest carries
    # an edit would certify a shape the window no longer writes
    # (fixture-not-production, re-earned). Mirrors the builder's
    # EXACT shape — never a prettier one.
    _wkn_meta = {}
    for _e3 in mission.edits:
        _s3 = diag_law.edit_site(mission.man, _e3)
        if _s3 is None:
            continue
        _wkn_meta[_s3] = min(
            _wkn_meta.get(_s3, 1e30), float(_e3["t"]))
    _wkn_meta = {k: {"prim": f"/Wreckage/{k}", "clear_t": v}
                 for k, v in _wkn_meta.items()}
    meta = {"mode": "diag", "run": run_dir.name, "out_dir": str(run_dir),
            "manifest_digest": mission.man["digest"],
            "clean_exit": n_render == 5 - n_refused,
            "stills_planned": 5 - n_refused, "stills_rendered": n_render,
            "stills_mechanically_ok": sum(
                1 for s in shots if s.get("verdict", "").startswith(
                    "MECHANICALLY-OK")),
            "all_mech_ok": all(
                s.get("verdict") == "MECHANICALLY-OK" for s in shots
                if "refused" not in s),
            "cine_res": list(res), "clip_range": [near, far],
            "decision_engine": "fixture-engine", "engines": {},
            "lighting": "fixture", "law_files": ["isaac/diag_law.py"],
            "min_subject_maxdim_frac": diag_law.MIN_SUBJECT_MAXDIM_FRAC,
            "center_band_frac": diag_law.CENTER_BAND_FRAC,
            "close_frac_hi": diag_law.CLOSE_FRAC_HI,
            "close_target_frac": diag_law.CLOSE_TARGET_FRAC,
            "follow_min_frac": diag_law.FOLLOW_MIN_FRAC,
            "follow_frac_hi": diag_law.FOLLOW_FRAC_HI,
            "follow_target_frac": diag_law.FOLLOW_TARGET_FRAC,
            "cam_clear_m": diag_law.CAM_CLEAR_M,
            "robot_clear_m": diag_law.ROBOT_CLEAR_M,
            "wide_fit_frac": diag_law.WIDE_FIT_FRAC,
            "cam_above_ground_m": diag_law.CAM_ABOVE_GROUND_M,
            "az_cands": list(diag_law.AZ_CANDS),
            "dist_cands": list(diag_law.DIST_CANDS),
            "terrain_npy": mission.man["world"]["terrain_npy"],
            "terrain_geom_npz": mission.man["world"]["geom_npz"],
            # EMPTY on purpose and stated: the fixture has no stage
            # to scan (no pxr by design). Visibility verdicts in this
            # fixture therefore rest on REAL terrain rays only; the
            # stage-scan half of the rayset is executed against the
            # REAL composed USD by --gfx-check item 13. The planted-
            # blocker perturbation below proves a tampered row here
            # would NOT pass quietly.
            "visibility_scan": [],
            "wreckage_prims": _wkn_meta,
            "fleet_roles": {
                a: {"kind": f.get("kind", "scripted"),
                    "camera_rig": "camera" in f,
                    "isaac_eye": bool(f.get("isaac_eye")),
                    "work": sorted((f.get("work") or {}).keys()),
                    "tool_tag": (diag_law.ground_tag(f)
                                 if f.get("kind") not in ("uav", "c2")
                                 else None)}
                for a, f in mission.scen["fleet"].items()},
            "max_projection_matrix_disagree_px": 0.0,
            "occlusion_limits": diag_law.OCCLUSION_LIMITS_NOTE,
            # the ERA stamp the window PRINTS (meta carries it so the
            # auditor compares a string instead of inferring an era
            # from absent fields) and the round-four placement
            # constants the ladder's order rides (the sun comes from
            # the SHIPPED lighting asset; meta stores the parsed
            # numbers so a replay needs no USD):
            "laws_era": diag_law.LAWS_ERA,
            "close_elev_deg": dict(diag_law.CLOSE_ELEV_DEG),
            "sun_az_deg": diag_law.SUN_AZ_DEG,
            "sun_elev_deg": diag_law.SUN_ELEV_DEG,
            "shot_plan": plan5,
            "final_video": "NOT RENDERED — fixture copy of the law",
            "human_visual_inspection": "PENDING"}
    (d / "meta.json").write_text(json.dumps(meta, indent=2))
    diag_law.write_report(d, meta, shots)
    ev = []
    for s in shots:
        if "refused" in s or not s.get("rendered"):
            continue
        ev.append({"kind": "diag_frame", "frame": s["png"],
                   "t": round(float(s["t"]), 3), "wall": 0.0,
                   "view": "cine",
                   "caption": [f"fixture caption for {s['shot_id']}"],
                   "hud_burned": [], "shot": s["shot_id"],
                   "tags_burned": 0, "verdict": s["verdict"]})
    for e in mission.key_events():
        # the diag law's OWN spelling (row-kind vs event-kind apart)
        ev.append({"kind": "key_event", "event_kind": e["kind"],
                   **{k: v for k, v in e.items() if k != "kind"}})
    with open(d / "events.jsonl", "w") as f:
        for r in ev:
            f.write(json.dumps(r) + "\n")
    return d


def _reperturb(d: Path, fn, expect: str):
    """apply fn to the fixture report, write it, and confirm the
    recheck FAILS naming `expect` — the teeth proof for each law the
    auditor claims."""
    rep = json.loads((d / "report.json").read_text())
    fn(rep)
    (d / "report.json").write_text(json.dumps(rep))
    (d / "meta.json").write_text(json.dumps(rep["meta"], indent=2))
    import subprocess
    r = subprocess.run([sys.executable, "-I", str(Path(__file__)),
                        str(d)], capture_output=True, text=True)
    return r.returncode == 1 and expect in (r.stdout + r.stderr)


def _self_check() -> int:
    import subprocess
    import tempfile
    ok = []

    def say(c, m):
        (ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1)))

    src = Path(__file__).resolve().read_text()

    def lit(*parts):
        return "".join(parts)

    say(lit("replay_", "law") in src and lit("cine_", "law") in src
        and lit("diag_", "law") in src and lit("visual_", "playback")
        in src,
        "the recheck re-derives from the run's OWN ledgers through "
        "the SAME laws the session rode — and round three adds "
        "visual_playback's ONE parts law (CINE_PARTS/ground_parts): "
        "the auditor never re-implements the camera, the ladder, the "
        "rayset or the part names")
    say(lit("NEVER decodes pixels") in src
        and lit("existence/CHECKSUMS ONLY") in src,
        "the honest limit is IN the tool: png checks are bytes + "
        "hash, and the module says out loud that LOOKS are the human "
        "step (brief item 7's PENDING, respected by the auditor too)")
    say(lit("manifest_digest", " == mission.man") in src
        or lit("meta.manifest_digest") in src,
        "the stills are bound to the ledgers by the PREP digest, not "
        "just by plausible numbers")
    say(lit("diag_law.OCCLUSION_LIMITS_NOTE") in src
        and lit("rayset_", "clear(") in src
        and lit("place_", "closeup(") in src
        and lit("place_", "wide(") in src,
        "round three shipped: the auditor replays the LADDER "
        "(place_closeup/place_wide) and the 9-RAY rayset, and "
        "compares the provenance paragraph against diag_law's ONE "
        "constant — the old single-ray manifest-box re-run "
        "(occlusion_test) certifies the blind spot and is DEAD here")
    say(lit("occlusion_", "test(") not in src.split(
        "def _self_check")[0],
        "the era-blind occlusion_test is ABSENT from the audit body "
        "itself (forbidden spelling assembled in PARTS — a negative "
        "pin spelling its own dead name in one piece can never fail; "
        "this file's own lit() law honored)")
    say(lit('p5["mode"] == "over', 'view') not in src.split(
        "def _self_check")[0],
        "the stale 'overview' mode literal is DEAD in the audit body "
        "too — the plan says 'wide', and a compare that never matches "
        "silently scores the wide shot against the close-up band "
        "(the same slip the window committed one branch over; the "
        "literal must die in BOTH halves or the drift half-wins)")
    say(lit("diag_law.", "cluster_lists(") not in src.split(
        "def _self_check")[0],
        "the convicted cluster_lists CALL is dead in the AUDITOR's "
        "body too — box law and replay law must be ONE function "
        "(wide_box); the dead spelling is pinned absent in both "
        "halves (the dead-literal rhyme, this time a dead FUNCTION "
        "one branch from a live call)")
    say(lit('chk(mode == "wide"', " or") not in src.split(
        "def _self_check")[0],
        "the measured-vs-nominal wide-OR exemption is DEAD here: the "
        "excuse (a cluster AABB no stage prim matched) died with "
        "cluster_lists — wide_box rides the same yaw-rotated body "
        "law gfx item 12 measures, so one tolerance serves all five "
        "modes. An exemption outliving its excuse is where drift "
        "hides, and the spelling is pinned absent")
    say(lit('meta.get("laws', '_era")') in src,
        'the ERA is a PRINTED compare in the audit body '
        '(meta.get("laws_era")) — the window writes the stamp and '
        "the auditor NAMES it on mismatch, instead of inferring an "
        "era from absent fields (round four's form of the 2026-11-23 "
        "lesson: refuse old evidence LOUDLY, name the era, never "
        "fail mysteriously deeper in)")
    say(lit("sun_az_deg=", "diag_law.SUN_AZ_DEG)") in src
        and lit("az_deg=", "diag_law.SUN_AZ_DEG,") in src
        and lit('get("sun_az_deg")') in src,
        "the replay applies the sun-side ORDER EXACTLY as production "
        "passes it (place_closeup sun_az_deg=..., place_wide "
        "az_deg=...) and the inputs compare READS the spelling "
        "production writes — replay kwargs mirror the production "
        "call or the 'same winner' claim is about a different search")
    bad = diag_law.lint_never_bound(
        src, ["recheck_diag_dir", "_find_run_dir", "_fixture_diag",
              "_reperturb", "_self_check", "_law_optics",
              "_law_inputs_box", "_law_base_az", "_terrain_sampler"])
    bad = {k: v for k, v in bad.items() if v}
    say(not bad,
        f"the never-bound lint rides THIS auditor's own functions "
        f"too ({bad or 'clean'}) — the class entry 41c found in "
        "PRODUCTION (tags) is the class this file committed against "
        "ITSELF (a stray math reference caught before this lint "
        "landed): a NameError inside the recheck would die in the "
        "author's post-window CPU step, the one moment the window "
        "log must not go quiet")

    with tempfile.TemporaryDirectory() as tdp:
        td = Path(tdp)
        d = _fixture_diag(td)
        n = recheck_diag_dir(d)
        say(n is not None and n >= 45,
            f"clean fixture (built from the REAL v2_cut ledgers by "
            f"the diag law ITSELF, placement seam and all): "
            f"DIAG_RECHECK OK at {n} items")
        rep_clean = json.loads((d / "report.json").read_text())
        n_ok = sum(1 for s in rep_clean["shots"]
                   if s.get("verdict", "").startswith(
                       "MECHANICALLY-OK"))
        say(n_ok >= 3,
            f"honest fixture: {n_ok}/5 stills pass ALL mechanical "
            "checks — a fixture that manufactured failures everywhere "
            "would leave the verdict-hardening test no truthful target "
            "and train the auditor on fakes")
        say(all(s.get("placement") for s in rep_clean["shots"]
                if "refused" not in s),
            "the fixture stores the placement seam (inputs+chosen) — "
            "the shape the round-three window writes; an auditor "
            "testing an old shape tests nothing production does")

        def _first_rendered(rep):
            return next(s for s in rep["shots"] if "refused" not in s)

        def _first_ok(rep):
            return next(s for s in rep["shots"]
                        if "refused" not in s
                        and s.get("verdict", "").startswith(
                            "MECHANICALLY-OK"))

        def _first_ok_closeup(rep):
            # the wide law never consults blockers (place_wide has no
            # scan input — the stated limit of the overview row), so
            # the scan-set tampering teeth must plant on a CLOSE-UP,
            # where the rayset actually tests the set:
            return next(s for s in rep["shots"]
                        if "refused" not in s
                        and s.get("mode") in ("follow", "site")
                        and s.get("verdict", "").startswith(
                            "MECHANICALLY-OK"))

        def _first_mode(rep, want):
            # the wide teeth need the WIDE row specifically (a
            # "first_ok" that happens to be the overview is not a
            # promise): read the mode, never assume the order —
            # reading the plan's order wrong is how the rover_a
            # draft once assumed the wrong cut.
            return next(s for s in rep["shots"]
                        if "refused" not in s
                        and s.get("mode") == want)

        reps = [
            ("px sizes edited",
             lambda rep: _first_rendered(rep)["subject_px"].__setitem__(
                 "maxdim_frac", 0.009),
             "stored px sizes"),
            ("framing verdict flipped",
             lambda rep: _first_rendered(rep).__setitem__(
                 "framing_ok", not _first_rendered(rep)["framing_ok"]),
             "framing_ok != the threshold law"),
            ("clip verdict flipped",
             lambda rep: _first_rendered(rep).__setitem__(
                 "clip_ok", False),
             "clip_ok != clip law"),
            ("png hash edited",
             lambda rep: _first_rendered(rep).__setitem__(
                 "png_sha256", "0" * 64),
             "png sha256"),
            ("camera moved 40 m off the ledgers",
             lambda rep: _first_rendered(rep)["camera"]["pos"].__setitem__(
                 0, _first_rendered(rep)["camera"]["pos"][0] + 40.0),
             "stored camera pos"),
            ("t drifted off the plan",
             lambda rep: _first_rendered(rep).__setitem__(
                 "t", _first_rendered(rep)["t"] + 0.5),
             "law-rederived"),
            ("PENDING erased in meta",
             lambda rep: rep["meta"].__setitem__(
                 "human_visual_inspection", "PASSED"),
             "must read PENDING"),
            ("threshold zeroed to pass everything",
             lambda rep: rep["meta"].__setitem__(
                 "min_subject_maxdim_frac", 0.0),
             "SAME band/target/clearance/ladder"),
            # hardened on a shot whose stored flags ALL pass: the
            # still exists and its checks are green, so SEE-CHECKS
            # text on it is a claim the stored numbers contradict
            ("verdict hardened without any check failing",
             lambda rep: _first_ok(rep).__setitem__(
                 "verdict", "SEE-CHECKS — hand-hardened"),
             "the AND of its own stored flags"),
            # the crashed window's schema damage ITSELF: the builder
            # never WROTE the field (the concatenated spelling raised
            # before any report existed; had a PARTIAL report been
            # written, this is its shape). The auditor must NAME the
            # absent field — not KeyError-crash over it, and not
            # re-derive a verdict as if the check had run:
            ("a check field never written (assoc-KeyError shape)",
             lambda rep: _first_rendered(rep).pop(
                 "association_ok", None),
             "MISSING fields"),
            # ---- ROUND THREE teeth ----
            # the chosen winner edited while inputs/camera stayed:
            # the ladder replay must disagree (the camera pos still
            # matches the REPLAYED winner within ops slack, so only
            # the placement compare can see this):
            ("placement chosen-pose edited",
             lambda rep: _first_ok(rep)["placement"]["chosen"]["pos"]
             .__setitem__(0, _first_ok(rep)["placement"]["chosen"]
                          ["pos"][0] + 0.02),
             "placement replay DIVERGED"),
            # a stored input the ledger-law never produces:
            ("placement inputs box hand-edited",
             lambda rep: _first_ok(rep)["placement"]["inputs"]["box"]
             [0].__setitem__(2, _first_ok(rep)["placement"]["inputs"]
                             ["box"][0][2] - 100.0),
             "no law produces"),
            # the stored scan set is the rayset's input — planting a
            # blocker on the winner's center ray must make the stored
            # all-clear disagree with the replay (the round-two blind
            # spot REVERSED: then the set was too small by omission;
            # a tampered set must fail just as loud):
            ("visibility scan set tampered (planted blocker)",
             lambda rep: rep["meta"]["visibility_scan"].append(
                 {"path": "/Tamper/Wall",
                  "lo": [_first_ok_closeup(rep)["camera"]["pos"][k]
                         + (_first_ok_closeup(rep)["target"][k]
                            - _first_ok_closeup(rep)["camera"]["pos"][k]
                            ) / 2 - 0.5 for k in range(3)],
                  "hi": [_first_ok_closeup(rep)["camera"]["pos"][k]
                         + (_first_ok_closeup(rep)["target"][k]
                            - _first_ok_closeup(rep)["camera"]["pos"][k]
                            ) / 2 + 0.5 for k in range(3)]}),
             "occlusion != re-run"),
            # the provenance paragraph re-worded (a law restated per
            # call site drifts — ONE constant or the compare fails):
            ("occlusion provenance paragraph re-worded",
             lambda rep: _first_ok(rep)["occlusion"].__setitem__(
                 "limits", "trust me, the boxes were enough"),
             "ONE"),
            # expected_parts drifted from the parts law the builder
            # is bound to (the report claiming a part no law builds):
            ("expected_parts drifted from the parts law",
             lambda rep: _first_ok(rep)["association"]["checked_agents"]
             and _first_ok(rep)["association"]["checked_agents"][0]
             .__setitem__("expected_parts", ["chassis", "flux_capacitor"]),
             "!= the parts law"),
            # the 1 cm camera tamper: two orders above the ops-
            # quantization window — MUST be caught:
            ("camera pos tampered by 1 cm",
             lambda rep: _first_rendered(rep)["camera"]["pos"]
             .__setitem__(0, _first_rendered(rep)["camera"]["pos"][0]
                          + 1e-2),
             "stored camera pos"),
            # the float32 ANTI-spurious tooth lives in the CLEAN
            # fixture itself now: camera pos is stored as the float32
            # round-trip (_f32) exactly as USD ops do, and the clean
            # recheck must PASS at T_C — if the window were 1e-6 (the
            # 09:17-era compare that convicted honest storage), this
            # fixture would fail and say so. Teeth both ways, no
            # extra subprocess needed:
            # ---- ROUND FOUR teeth (every one moves WITH a law that
            # moved; a law change without its tooth is how the
            # 09:17-era auditor kept nodding) ----
            # the sun-side ORDER is an input: deleting it from a
            # close-up's inputs must be NAMED, and the replay (which
            # applies the law's own sun arg) must not quietly agree
            # with a search that never had one:
            ("close-up sun-order input deleted",
             lambda rep: _first_ok_closeup(rep)["placement"][
                 "inputs"].pop("sun_az_deg", None),
             "carry no"),
            # the wide stands sun-side too: an az the law never
            # passes is a hand-edit, and the bisect replay would
            # otherwise never see which bearing produced the pose:
            ("wide base bearing edited off the sun",
             lambda rep: _first_mode(rep, "wide")["placement"][
                 "inputs"].__setitem__("base_az_deg", 180.0),
             "base bearing !="),
            # the exemption that died: a WIDE measured box 0.6 m off
            # the wide_box the law frames MUST fail now (the round-
            # three auditor skipped this compare entirely for the
            # overview). 0.6 m > NOMINAL_MEASURE_TOL_M, and the
            # AABB is read BEFORE the px re-derivation, so this is
            # the check that fires — not a px complaint:
            ("measured wide AABB 0.6 m off the law box",
             lambda rep: _first_mode(rep, "wide")["subject_aabb_world"]
             ["lo"].__setitem__(0, _first_mode(rep, "wide")
                                ["subject_aabb_world"]["lo"][0] - 0.6),
             "MEASURED subject box is more than"),
            # the beams are a ledger claim, not a paint story:
            ("wreckage_prims erased from meta",
             lambda rep: rep["meta"].pop("wreckage_prims", None),
             "site groups"),
            # the constants the ladder's ORDER rides:
            ("sun constants deleted from meta",
             lambda rep: rep["meta"].pop("sun_az_deg", None),
             "SAME band/target/clearance/ladder"),
            ("close_elev_deg edited off the law",
             lambda rep: rep["meta"].__setitem__(
                 "close_elev_deg", {"follow": 22.0, "site": 28.0}),
             "SAME band/target/clearance/ladder"),
            # the era is hand-editable data now — an EDITED stamp is
            # caught by the same printed compare:
            ("laws_era hand-edited to an older stamp",
             lambda rep: rep["meta"].__setitem__(
                 "laws_era", "2026-12-02 ROUND THREE"),
             "predates the CURRENT law era"),
            # a key_event row written in the OLD stamping (kind eaten)
            # is not reconstructable to an observe row -> the index is
            # broken (kept below, it edits events.jsonl not report):
            ("a key_event row re-stamped old-style (event kind eaten)",
             None, None),   # events-level, handled below its own way
        ]
        import shutil
        for i, (label, fn, expect) in enumerate(reps):
            if expect is None:
                continue
            dd = td / f"perturb_{i}"
            shutil.copytree(d, dd)
            say(_reperturb(dd, fn, expect),
                f"perturbation caught+named: {label}")

        # ENTRY 8N: the WIDE FALLBACK is a law, not an escape hatch.
        # Both teeth re-derive the forgery THROUGH the ledger laws
        # (the mission is loaded here — same ledgers the fixture
        # used), because a box no law produces would die at the
        # INPUTS-box gate and never reach the fallback gate:
        # (a) a close-up row whose placement claims wide_fallback
        # WITHOUT the fallback_of WHY stamps -> refused;
        # (b) a row dressed as a fallback whose own close-up ladder
        # FULLY PASSES on the stored scan -> "fallback REJECTED".
        _res = (1280, 720)     # the fixture's res (same numbers)
        for _tag, _claim_only in (("perturb_fb_nostamp", True),
                                  ("perturb_fb_clean", False)):
            dd = td / _tag
            shutil.copytree(d, dd)
            rep = json.loads((dd / "report.json").read_text())
            _m = replay_law.Mission(ROOT / "out"
                                    / "x1_adaptive_live_v2_cut")
            _k = {n: _m.scen["fleet"][n].get("kind", "scripted")
                  for n in _m.scen["fleet"]}
            _t = {a: diag_law.ground_tag(f)
                  for a, f in _m.scen["fleet"].items()}
            from src.world import World as _W
            _g = _W(_m.man["world"]["terrain_npy"],
                    _m.man["world"]["geom_npz"]).ground_at
            st = _first_ok_closeup(rep)
            _fo = dict(st["placement"]["inputs"])   # clean close-up
            _wx = diag_law.wide_box(_m, _k, _t, st["t"])
            _wo = _law_optics("wide", _res)
            _wc = diag_law.place_wide(_wx, _wo, _res,
                                      az_deg=diag_law.SUN_AZ_DEG,
                                      ground=_g)
            st["placement"]["chosen"]["pos"] = list(_wc["pos"])
            st["placement"]["chosen"]["look"] = list(_wc["look"])
            st["placement"]["px"] = {
                "maxdim_frac": _wc["px"]["maxdim_frac"]}
            st["placement"]["inputs"] = {
                "mode": "wide_fallback",
                "base_az_deg": diag_law.SUN_AZ_DEG,
                "box": [list(_wx[0]), list(_wx[1])],
                "optics": list(_wo),
                "fallback_of": _fo}
            if not _claim_only:
                st["placement"]["fallback_of"] = {
                    "mode": _fo["mode"], "failed": ["visibility"],
                    "closeup_pos": list(_wc["pos"])}
            st["camera"]["pos"] = list(_wc["pos"])
            st["target"] = list(_wc["look"])
            st["framing_ok"] = diag_law.framing_ok(
                st["subject_px"], _res, 0.30,
                max_dim_frac=diag_law.WIDE_FIT_FRAC)
            st["centered_ok"] = None
            with open(dd / "report.json", "w") as f:
                json.dump(rep, f)
            r = subprocess.run([sys.executable, "-I",
                                str(Path(__file__)), str(dd)],
                               capture_output=True, text=True)
            _exp = "WITHOUT the" if _claim_only else "fallback REJECTED"
            say(r.returncode == 1 and _exp in r.stdout + r.stderr,
                f"perturbation caught+named: wide-fallback abuse "
                f"({'no WHY stamp' if _claim_only
                   else 'claimed on a clean ladder'}) refused with "
                   f"{_exp!r} in the output")

        # a key_event row written in the OLD spelling (kind eaten) is
        # not reconstructable to an observe row -> the index is broken:
        dd = td / "perturb_kev"
        shutil.copytree(d, dd)
        rows = [json.loads(x) for x in
                (dd / "events.jsonl").read_text().splitlines() if x]
        for r in rows:
            if r.get("kind") == "key_event":
                # the OLD spelling's exact damage: the row still
                # claims to be a key_event, but WHICH event it was is
                # gone (the first draft's {**e, "kind": "key_event"}
                # ate observe's kind). Count stays intact; only the
                # reconstruct check can see it.
                r.pop("event_kind", None)
                break
        with open(dd / "events.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        r = subprocess.run([sys.executable, "-I", str(Path(__file__)),
                            str(dd)], capture_output=True, text=True)
        say(r.returncode == 1 and "lost its EVENT-kind"
            in r.stdout + r.stderr,
            "a key_event row that ate its own event-kind (the old "
            "spelling) FAILS the recheck — the shot reasons stay "
            "reconstructable against observe or the audit chain is "
            "declared broken")

        # PENDING erased from report.md -> the gap becomes invisible
        dd = td / "perturb_pending_md"
        shutil.copytree(d, dd)
        mdt = (dd / "report.md").read_text()
        (dd / "report.md").write_text(mdt.replace(
            "HUMAN VISUAL INSPECTION: PENDING", "done"))
        r = subprocess.run([sys.executable, "-I", str(Path(__file__)),
                            str(dd)], capture_output=True, text=True)
        say(r.returncode == 1 and "PENDING line" in r.stdout + r.stderr,
            "a report.md with the PENDING line ERASED fails the "
            "recheck — the human gate must live in the uploaded "
            "document, not only in JSON")

        # an ERA dir (round two: no placement, no stored scan) must
        # REFUSE with the era named, not fail mysteriously — the HUD
        # auditor learned this on 2026-11-23 captions; here the
        # REJECTED 09:17 batch is the real target this tooth models:
        dd = td / "perturb_era"
        shutil.copytree(d, dd)
        rep = json.loads((dd / "report.json").read_text())
        # the REAL round-two shape: no stamp printed (the stamp is a
        # round-four product), no stage scan stored. Both absences
        # model the REJECTED 09:17/15:51 dirs' older cousins honestly
        # — the era gate must fire FIRST, on the missing stamp, and
        # name the stored era as the empty string it is:
        rep["meta"].pop("laws_era", None)
        rep["meta"].pop("visibility_scan", None)
        (dd / "report.json").write_text(json.dumps(rep))
        (dd / "meta.json").write_text(json.dumps(rep["meta"], indent=2))
        r = subprocess.run([sys.executable, "-I", str(Path(__file__)),
                            str(dd)], capture_output=True, text=True)
        say(r.returncode == 1 and "predates the CURRENT law era"
            in r.stdout + r.stderr,
            "a pre-round-four diag dir (no printed stamp, no stored "
            "scan) gets the ERA REFUSAL naming the stored stamp — "
            "old evidence is never re-judged by new laws, and the "
            "refusal says so in WORDS (verified EXECUTED: rc=1 plus "
            "the era words) instead of crashing on absent keys")

    print(f"DIAG_RECHECK_SELFCHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    total = 0
    for d in sys.argv[1:]:
        try:
            n = recheck_diag_dir(Path(d))
        except _Fail as e:
            print(f"FAIL: {d}: {e}")
            sys.exit(1)
        if n is None:
            sys.exit(1)
        total += n
        print(f"RECHECKED {d}: {n} item(s) re-derived clean")
    print(f"DIAG_RECHECK_OK ({total} items)")
