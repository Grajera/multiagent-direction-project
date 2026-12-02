#!/usr/bin/env python3
"""entry 41c (DESIGN 12.9.19d) — the DIAG RECHECK: a CPU-side auditor
for the five diagnostic stills the author's 2026-12-01 brief asks for,
run AFTER the author's GPU window, with Strata UP and zero isaacsim.

Question it answers: does what report.json CLAIMS still follow from
the ledgers, recomputed here from scratch? The in-session --diag
checks were executed against the LIVE stage (real ops, real frustum,
real measured AABBs); this tool re-derives the LEDGER-BACKED half from
committed rows (replay_law + cine_law + diag_law, the same three laws)
and compares every stored number/verdict byte-comparably:

  * the five SHOTS: the plan is re-derived from the run's own
    key_events -> segment_plan -> shot_plan; any t/mode/subject/refusal
    that differs is drift (or a hand-edit) and FAILS by name.
  * the CAMERA per shot: camera_for_shot recomputes pos/look/optics
    from the ledgers; stored camera dict must match.
  * the SUBJECT GEOMETRY: the stored world AABB is re-projected
    through cine_law.project; px sizes, center, depths, corners_behind
    re-derived; framing/centered/clip/frustum VERDICTS re-derived from
    the STORED px dict + meta thresholds (flipping a boolean in the
    report is a FAIL, not a difference of opinion).
  * the whole-shot VERDICT re-derived from the stored per-check flags
    (the same AND the session used).
  * OCCLUSION re-run vs the manifest's occluder boxes with the
    stored exclusions.
  * ASSOCIATION self-consistency re-derived from stored per-agent
    fields, and the site shot's marker presence re-derived from the
    stored subject_prims list ("/Markers/" really in it).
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

usage:
  python3 -I tools/e41_diag_report.py <diag dir>...   # real rechecks
  python3 -I tools/e41_diag_report.py --self-check    # fixture gate

A diag dir is <run>/isaac/diag_shots/<stamp>/ — the same walk-up law
the entry-41 HUD auditor uses, so one path serves both auditors.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))
import cine_law                                        # noqa: E402
import diag_law                                        # noqa: E402
import replay_law                                      # noqa: E402

T_T = 1e-6      # t / position / depth agreement (both sides CPU math)
T_O = 1e-3      # optics (stored as float attr round-trips)
T_PX = 2e-3     # report bboxes are rounded to 3 decimals


class _Fail(Exception):
    pass


def _chk(cond, msg):
    if not cond:
        raise _Fail(msg)


def _close(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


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
    chk(diag_law.MIN_SUBJECT_MAXDIM_FRAC == meta.get(
            "min_subject_maxdim_frac")
        and diag_law.CENTER_BAND_FRAC == meta.get("center_band_frac"),
        "meta must carry the SAME framing thresholds the diag law "
        "module states, or the recheck would re-derive verdicts under "
        "different laws than the session applied")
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
    res = tuple(meta["cine_res"])
    chk(len(res) == 2 and res[0] > 0 and res[1] > 0,
        "meta.cine_res must be a real (w, h) — every px fraction in "
        "the report is divided by it")
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
    plan = cine_law.segment_plan(mission.key_events(),
                                 mission.cam_agents(),
                                 mission.t0, mission.t_end)
    plan5 = diag_law.shot_plan(plan, kinds, mission.t0)
    chk(len(plan5) == len(shots) == 5,
        f"the report must hold EXACTLY the five requested shots "
        f"(report {len(shots)}, law plan {len(plan5)}) — a sixth "
        "photogenic extra or a dropped requested view both fail")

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

        # camera law
        law = diag_law.camera_for_shot(p5, mission, kinds, res)
        _chk(law is not None, f"{sid}: camera_for_shot returned None "
                              "for a non-refused shot")
        cam = st["camera"]
        chk(all(_close(a, bb, T_T) for a, bb in
                zip(cam["pos"], law[0])),
            f"{sid}: stored camera pos {cam['pos']} != law-rederived "
            f"{list(law[0])}")
        chk(all(_close(a, bb, T_T) for a, bb in
                zip(st["target"], law[1])),
            f"{sid}: stored look target {st['target']} != law "
            f"{list(law[1])}")
        chk(_close(cam["focal_mm"], law[2], T_O)
            and _close(cam["apw_h_mm"], law[3], T_O)
            and _close(cam["apw_v_mm"],
                       cine_law.apw_v(law[3], res), T_O),
            f"{sid}: stored optics != law optics (focal/apw_h/apw_v)")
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
        chk(st["framing_ok"] is diag_law.framing_ok(
                sp, res, meta["min_subject_maxdim_frac"]),
            f"{sid}: framing_ok != the threshold law applied to the "
            "stored px (a flipped verdict FAILS)")
        chk(st["centered_ok"] is (None if p5["mode"] == "overview"
                                  else diag_law.centered_ok(
                                      sp, res, meta["center_band_frac"])),
            f"{sid}: centered_ok != band law on stored px")
        chk(st["clip_ok"] is diag_law.clip_ok(
                sp, cam["clip_near"], cam["clip_far"]),
            f"{sid}: clip_ok != clip law on stored depths")
        chk(st["projection_matrix_agrees_px"] is not None
            and st["projection_matrix_agrees_px"] <= 2.0,
            f"{sid}: in-session matrix-vs-law disagreement "
            f"{st['projection_matrix_agrees_px']} px > 2 — the pixels "
            "and the reported numbers would be different pictures")

        # occlusion re-run against the manifest's OWN boxes
        oc = diag_law.occlusion_test(cam["pos"], st["target"],
                                     mission.man["occluders"],
                                     set(st["occlusion"]["excluded"]))
        chk(st["occlusion"]["ok"] == oc["ok"]
            and sorted(st["occlusion"]["hits"]) == sorted(oc["hits"])
            and st["occlusion"]["tested"] == oc["tested"],
            f"{sid}: occlusion {st['occlusion']['hits']} != "
            f"re-derived {oc['hits']} vs the manifest boxes")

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
        # association: re-derive the AND-chain from stored fields
        assoc = st["association"]
        for a in assoc["checked_agents"]:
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
    """a diag dir built IN TMP from the REAL v2_cut ledgers: the five
    shots, cameras, px sizes and verdicts are produced by the SAME
    diag_law/cine_law functions the session calls (the fixture is not
    hand-stamped numbers), and tiny placeholder pngs whose real sha/
    size the report records — the recheck checks existence + hash,
    never pixel content, so placeholder bytes are HONEST fixtures,
    never a fake LOOK."""
    run_dir = ROOT / "out" / "x1_adaptive_live_v2_cut"
    mission = replay_law.Mission(run_dir)
    kinds = {n: mission.scen["fleet"][n].get("kind", "scripted")
             for n in mission.scen["fleet"]}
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
        law = diag_law.camera_for_shot(s, mission, kinds, res)
        if s["mode"] == "follow":
            spaths = [f"/PlaybackAgents/{s['subject']}"]
        elif s["mode"] == "site":
            spaths = [f"/Markers/{s['subject']}"] + [
                f"/Occluders/{o['name']}" for o in mission.man["occluders"]
                if o["i"] in [e_i for e in mission.edits
                              for e_i in e["boxes"]
                              if float(s["t"]) < float(e["t"])]]
        else:
            spaths = ([f"/PlaybackAgents/{a}" for a in mission.agents()]
                      + [f"/Markers/{m['name']}"
                         for m in mission.man["markers"]])
        # fixture AABBs: the follow body is a 3 m cube AT the pose
        # (the real still measures the composed prim; the law half of
        # the recheck — project + verdicts — is identical either way);
        # the site box brackets marker + named boxes; overview brackets
        # the cluster fit list. Sizes deliberately DIFFER from any
        # invented "robot px": these come from ledger positions.
        if s["mode"] == "follow":
            p = mission.pose_at(s["subject"], s["t"])
            lo = [p[0] - 1.5, p[1] - 1.5, p[2]]
            hi = [p[0] + 1.5, p[1] + 1.5, p[2] + 3.0]
        elif s["mode"] == "site":
            mk = next(m for m in mission.man["markers"]
                      if m["name"] == s["subject"])
            bx = [mission.man["occluders"][k] for k in
                  [bi for e in mission.edits
                   if float(s["t"]) < float(e["t"]) for bi in e["boxes"]
                   if bi < len(mission.man["occluders"])]]
            lo = [mk["pos"][0], mk["pos"][1], mk["pos"][2]]
            hi = list(mk["pos"])
            for o in bx:
                lo = [min(a, b) for a, b in zip(lo, o["lo"])]
                hi = [max(a, b) for a, b in zip(hi, o["hi"])]
        else:
            # overview = what the stage ACTUALLY holds at the shot t:
            # one body (3 m-ish) per agent AT ITS POSE plus each 1.2 m
            # marker — NOT the whole-history cluster fit (an early
            # draft used cluster_lists, which spans every recorded t;
            # it measures a box the stage never contains at one
            # instant, inflating the subject until even a correctly
            # framed wide shot reads SEE-CHECKS — a fixture that
            # manufactures failures hides the real ones).
            boxes = []
            for a2 in mission.agents():
                p2 = mission.pose_at(a2, s["t"])
                if p2 is None:
                    continue
                boxes.append(([p2[0] - 1.5, p2[1] - 1.5, p2[2]],
                              [p2[0] + 1.5, p2[1] + 1.5, p2[2] + 3.0]))
            for mk2 in mission.man["markers"]:
                boxes.append([[mk2["pos"][0] - 0.6,
                               mk2["pos"][1] - 0.6, mk2["pos"][2]],
                              [mk2["pos"][0] + 0.6,
                               mk2["pos"][1] + 0.6,
                               mk2["pos"][2] + 1.2]])
            lo = [min(b[0][k] for b in boxes) for k in range(3)]
            hi = [max(b[1][k] for b in boxes) for k in range(3)]
        name = f"{i + 1:02d}_{s['shot_id']}.png"
        (d / name).write_bytes(b"\x89PNG fixture bytes "
                               + s["shot_id"].encode())
        px = diag_law.project_bbox_px(diag_law.aabb_corners(lo, hi),
                                      list(law[0]), list(law[1]),
                                      (law[2], law[3], law[4]), res)
        present = [bi for e in mission.edits
                   if float(s["t"]) < float(e["t"])
                   for bi in e["boxes"]]
        oc = diag_law.occlusion_test(list(law[0]), list(law[1]),
                                     mission.man["occluders"],
                                     set(present))
        assoc = {"checked_agents": [], "all_ok": True}
        ags = ([s["subject"]] if s["mode"] == "follow"
               else (mission.agents() if s["mode"] == "overview" else []))
        for a2 in ags:
            prow = mission.pose_at(a2, s["t"])
            assoc["checked_agents"].append(
                {"agent": a2, "prim_exists": True,
                 "expected_parts": ["chassis"], "parts_found": ["chassis"],
                 "parts_ok": True, "rotors_found": None,
                 "material_bound": True,
                 "pose_matches_own_rows_m": 0.0 if prow else None,
                 "heading_matches_derived_yaw": prow is not None,
                 "ok": prow is not None})
            if prow is None:
                assoc["all_ok"] = False
        if s["mode"] == "site":
            assoc["beacon_present"] = True
            assoc["hands_at_site_from_rows"] = []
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
              "camera": {"pos": list(law[0]), "look": list(law[1]),
                         "focal_mm": law[2], "apw_h_mm": law[3],
                         "apw_v_mm": law[4], "clip_near": near,
                         "clip_far": far},
              "camera_pos_err_m": 0.0, "camera_pos_matches_law": True,
              "optics_match_law": True,
              "orient_aims_target_deg": orient_deg,
              "target": list(law[1]),
              "subject_prims": spaths,
              "subject_aabb_world": {"lo": lo, "hi": hi},
              "subject_px": px,
              "framing_ok": diag_law.framing_ok(px, res),
              "centered_ok": (None if s["mode"] == "overview"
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
            "max_projection_matrix_disagree_px": 0.0,
            "occlusion_limits": "fixture", "fleet_roles": {},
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
        and lit("diag_", "law") in src,
        "the recheck re-derives from the run's OWN ledgers through "
        "the SAME three laws the session rode — it never re-implements "
        "the camera or framing math")
    say(lit("NEVER decodes pixels") in src
        and lit("existence/CHECKSUMS ONLY") in src,
        "the honest limit is IN the tool: png checks are bytes + "
        "hash, and the module says out loud that LOOKS are the human "
        "step (brief item 7's PENDING, respected by the auditor too)")
    say(lit("manifest_digest", " == mission.man") in src
        or lit("meta.manifest_digest") in src,
        "the stills are bound to the ledgers by the PREP digest, not "
        "just by plausible numbers")
    bad = {k: v for k, v in diag_law.lint_never_bound(
        src, ["recheck_diag_dir", "_find_run_dir", "_fixture_diag",
              "_reperturb", "_self_check"]).items() if v}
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
        say(n is not None and n >= 40,
            f"clean fixture (built from the REAL v2_cut ledgers by "
            f"the diag law itself): DIAG_RECHECK OK at {n} items")
        rep_clean = json.loads((d / "report.json").read_text())
        n_ok = sum(1 for s in rep_clean["shots"]
                   if s.get("verdict", "").startswith(
                       "MECHANICALLY-OK"))
        say(n_ok >= 3,
            f"honest fixture: {n_ok}/5 stills pass ALL mechanical "
            "checks — a fixture that manufactured failures everywhere "
            "would leave the verdict-hardening test no truthful target "
            "and train the auditor on fakes")

        def _first_rendered(rep):
            return next(s for s in rep["shots"] if "refused" not in s)

        def _first_ok(rep):
            return next(s for s in rep["shots"]
                        if "refused" not in s
                        and s.get("verdict", "").startswith(
                            "MECHANICALLY-OK"))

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
             "SAME framing thresholds"),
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

        # a key_event row written in the OLD stamping (kind eaten) is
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
