"""isaac/isaac_observations.py — §12.6 STAGE A: what the PIXELS observe,
and whether the LEDGER's world agrees with them.

the pixel audit (isaac/pixel_audit.py) asks one direction: does the
IMAGE match what the sim CLAIMED? stage A asks the other direction —
the one the §12.6 seam will one day answer for a live agent: WHAT does
the image claim, and only THEN does the law get asked? For every
capture the manifest demanded, this file:

  1. DERIVES an observation from pixels ALONE: the chroma law and the
     position law (pixel_audit.centered_marker — the SAME law the audit
     measures with, so audit and observer can never disagree about one
     frame) plus the rig's min_px. The sim's prediction (px_pred) and
     the sim's claim (expect) NEVER enter the verdict — only the
     compare step reads them. Categories stay honest about what one
     frame supports:
         detected       marker component at the principal point,
                        max side >= min_px        (POSITIVE evidence)
         not_detected   readable frame, premise holds, NO marker
                        component at center       (NEGATIVE evidence)
         below_min_px   chroma at center but smaller than the rig can
                        resolve: something is there the image cannot
                        stand behind    (INSUFFICIENT image evidence)
         unavailable    the demanded PNG is not on disk    (NO evidence)
         premise_moved  aim_at drifted from the declared marker pos —
                        the center-projection law is dead: FAIL LOUDLY,
                        re-derive the observer, never quietly retune
         render_unconverged  the renderer's OWN ledger
                        (isaac/render_convergence.jsonl, entry 27) says
                        this frame shipped UNCONVERGED (WARM_NOT_
                        CONVERGED): a stale render-state frame proves
                        NOTHING — neither positive nor negative; it is
                        REFUSED before pixels are read, never counted
                        in a bracket, never fed to a belief
     Each row carries its ASSOCIATION: agent, target site, sim time t,
     camera pose + yaw, source frame WITH the sha256 of those exact
     PNG bytes, the blob's bbox, the rig that measured it, and the
     manifest digest the capture plan rode. Same bytes -> same row.

  2. COMPARES against the ORIGINAL mission records — the first
     saw:/confirmed: decision rows and the REPORT send/deliver/drop
     rows in comms — per capture (AGREE / DISAGREE / EVIDENCE GAP) and
     per (agent, site) as a TIMING story: the sim's flip instant (its
     world_edit t and the saw row that rode it, +0.4 s REPORT contact,
     +40 s dwell to confirm) against the BRACKET the pixels support
     (last non-positive capture, first positive capture). Every gap
     gets its CAUSE NAMED from rows: the agent tempo grid, the
     manifest's CLAIM_STEP_S sample grid, measured link latency
     (deliver t - t_sent), the CONFIRM dwell law. Nothing is invented:
     an "observation" here is a frame's evidence, never a thought.

  3. WRITES the stage-B seam SHAPE without feeding anybody: each
     positive becomes a REPORT-shaped CANDIDATE row — payload keys
     mirror agent.py's contact REPORT law, bytes mirror comms.py's
     formula — in isaac/observation_candidates.jsonl. UNROUTED (no
     mid, to:null), labeled, NEVER injected: stage A replays decisions
     from the ledgers; NO brain acts on isaac pixels yet.

HONESTY, before any number is read: every capture aims_at the
MANIFEST-DECLARED marker — an emissive cube the bridge PLACED at the
site (loader ground+0.6 law) from RECORDED poses. This proves a
rendered camera can SEE, and NOT see, a declared target — TARGET-
PLACED visibility. It is NOT object detection, NOT classification, NOT
independent discovery: nothing here could find a site the scenario
never declared. And the entry-19/21 gate still bounds what geometry the
pixels may prove: the LAW's solids, not the map's porous rubble
(KNOWN_DIFFERENCES unchanged).

Writes ONLY <run>/isaac/{observations.jsonl, observation_compare.jsonl,
observation_candidates.jsonl}. The six ledgers, notes.jsonl,
scenario.json and isaac_manifest.json stay byte-frozen — check.py's
digests never read these files, so no pinned research result can move.

run:  python3 -I isaac/isaac_observations.py out/<dir>  # derive+compare
      python3 -I isaac/isaac_observations.py            # gate *_CHECK_OK
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixel_audit as pa              # ONE marker law (entry-21 position)

DETECTED, NOT_DETECTED = "detected", "not_detected"
BELOW, UNAVAIL, PREMISE = "below_min_px", "unavailable", "premise_moved"
UNCONV = "render_unconverged"        # entry 27: renderer's own ledger
# says WARM_NOT_CONVERGED — evidence-quality UNRESOLVED, never a
# positive, never a negative

SCOPE_LINE = ("scope: every capture aims_at a MANIFEST-DECLARED marker "
              "from a RECORDED pose — target-placed visibility. This is "
              "NOT object detection, NOT classification, NOT independent "
              "discovery (§12.6 stage A; KNOWN_DIFFERENCES unchanged).")


def _jsonl(p: Path):
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text().splitlines()
            if ln.strip()]


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def derive_observation(man_path: Path, cap: dict, marker_pos) -> dict:
    """ONE capture -> ONE pixel-derived observation. NEVER reads
    cap["expect"] or cap["px_pred"] — those are the sim's claim, and
    the claim must never contaminate the witness. The aim premise is
    CHECKED, not trusted (same law and same loud wording as the audit:
    if aim_at != marker pos the center-projection law has MOVED and the
    observer must be re-derived, never retuned)."""
    fp = man_path.parent / "isaac" / "frames" / cap["agent"] / cap["frame"]
    obs = {"t": cap["t"], "agent": cap["agent"], "site": cap["site"],
           "pose": cap["pose"], "yaw_deg": cap.get("yaw_deg"),
           "aim_at": cap.get("aim_at"), "min_px": cap["min_px"],
           "source_frame": f"isaac/frames/{cap['agent']}/{cap['frame']}",
           "frame_sha256": None, "frame_size": None,
           "blob_px": None, "blob_bbox": None,
           "verdict": None, "note": "",
           "capture_why": cap.get("why", ""),
           "law": "isaac/pixel_audit.centered_marker (chroma + position)"}
    if not fp.exists():
        obs["verdict"] = UNAVAIL
        obs["note"] = (f"MISSING FRAME {fp} — the renderer never painted "
                       "an evidence frame the manifest demanded")
        return obs
    if marker_pos is None:
        obs["verdict"] = PREMISE
        obs["note"] = (f"FAIL {cap['agent']}/{cap['site']}: site has no "
                       "declared marker in the manifest — the observer "
                       "cannot know where the marker projects")
        return obs
    aim = cap.get("aim_at")
    if (aim is None or len(aim) != len(marker_pos)
            or not all(abs(float(a) - float(m)) < 1e-6
                       for a, m in zip(aim, marker_pos))):
        obs["verdict"] = PREMISE
        obs["note"] = (f"t={cap['t']:7.2f} {cap['agent']}/{cap['site']} "
                       f"AUDIT PREMISE MOVED: aim_at {aim} != marker pos "
                       f"{marker_pos} — the center-projection law no "
                       "longer holds; re-derive the observer, do not "
                       "retune it")
        return obs
    if pa.convergence_rows(man_path).get((cap["agent"],
                                          cap["frame"])) is False:
        obs["verdict"] = UNCONV
        obs["note"] = (f"t={cap['t']:7.2f} {cap['agent']}/{cap['site']} "
                       "RENDER NOT CONVERGED — the renderer's own "
                       "ledger (isaac/render_convergence.jsonl, entry "
                       "27) recorded WARM_NOT_CONVERGED for this frame: "
                       "stale render state proves NEITHER presence nor "
                       "absence; the observation is UNRESOLVED — "
                       "re-render through the warm law before any "
                       "belief or audit claim rides it")
        return obs
    arr = np.asarray(Image.open(fp).convert("RGB"))
    H, W = arr.shape[0], arr.shape[1]
    blob, bbox = pa.centered_marker(arr, center=((W - 1) / 2.0,
                                                 (H - 1) / 2.0))
    obs["frame_size"] = [W, H]
    obs["frame_sha256"] = _sha(fp)
    obs["blob_px"] = int(blob)
    # components() walks np.nonzero, so its bbox coords are np.int64 —
    # json.dumps refuses them; the row is JSONL, so they get COERCED:
    obs["blob_bbox"] = [int(v) for v in bbox] if bbox else None
    if blob >= cap["min_px"]:
        obs["verdict"] = DETECTED
    elif blob > 0:
        obs["verdict"] = BELOW
        obs["note"] = (f"{blob} px of marker chroma at center, under "
                       f"min_px {cap['min_px']}: the image sees "
                       "something it cannot resolve — no claim rides "
                       "this frame alone")
    else:
        obs["verdict"] = NOT_DETECTED
    return obs


def _sim_claims(out_dir: Path) -> dict:
    """what the mission RECORDED about this run's camera work (read
    only, rows cited): first saw:/confirmed: rows per (agent, site);
    REPORT send/deliver/drop rows per (frm, site); world_edits per
    site; agent tempo grid from the scenario dump."""
    dec = _jsonl(out_dir / "decisions.jsonl")
    com = _jsonl(out_dir / "comms.jsonl")
    scen = json.loads((out_dir / "scenario.json").read_text())
    saw, conf = {}, {}
    for r in dec:
        ch = r["chosen"]
        if ch.startswith("saw:") and (r["agent"], ch[4:]) not in saw:
            saw[(r["agent"], ch[4:])] = r
        elif (ch.startswith("confirmed:")
              and (r["agent"], ch[10:]) not in conf):
            conf[(r["agent"], ch[10:])] = r
    rep = {}
    for e in com:
        if e.get("kind") != "REPORT":
            continue
        p = e.get("payload", {})
        slot = rep.setdefault((e["frm"], p.get("site")),
                              {"send": [], "deliver": [], "drop": []})
        ev = e.get("ev")
        if ev in slot:
            slot[ev].append({
                "t_sent": e.get("t_sent"), "t": e.get("t"),
                "note": p.get("note"), "mid": e.get("mid"),
                "relay": "relays" in p,
                "latency_s": (round(e["t"] - e["t_sent"], 3)
                              if e.get("t_sent") is not None
                              and e.get("t") is not None else None),
                "why": e.get("dropped")})
    edits = {}
    for w in _jsonl(out_dir / "world_edits.jsonl"):
        edits.setdefault(w.get("site"), []).append(w.get("t"))
    tempo = {n: (f or {}).get("tempo_s")
             for n, f in (scen.get("fleet") or {}).items()}
    return {"saw": saw, "conf": conf, "rep": rep, "edits": edits,
            "tempo": tempo}


def _pair_row(agent: str, site: str, samples, sim: dict) -> dict:
    """the per-(agent,site) TIMING story: sim rows vs the bracket the
    pixels support. Every explanation names a LAW and cites its row."""
    samples = sorted(samples)                      # [(t, verdict), ...]
    # entry 27: an UNRESOLVED (unconverged-render) capture is NEITHER
    # positive NOR negative — it never lands in either edge of the
    # bracket; the bracket is built only from frames the pixels spoke
    # through (the renderer's ledger said converged, or it predates it):
    pos = [t for t, v in samples if v == DETECTED]
    neg = [t for t, v in samples if v not in (DETECTED, UNCONV)]
    first_pos = pos[0] if pos else None
    last_neg = max((t for t in neg if first_pos is None or t < first_pos),
                   default=None)
    saw_r = sim["saw"].get((agent, site))
    conf_r = sim["conf"].get((agent, site))
    edit_ts = sim["edits"].get(site, [])
    rep = sim["rep"].get((agent, site), {"send": [], "deliver": [],
                                         "drop": []})
    notes = []
    if saw_r:
        notes.append(f"sim saw row t={saw_r['t']:g} (klass "
                     f"{saw_r['klass']}, basis {saw_r['basis']})")
    if edit_ts:
        et = min(edit_ts)
        notes.append(f"world_edit cleared the site at t={et:g}")
        if saw_r is not None:
            d = saw_r["t"] - et
            tp = sim["tempo"].get(agent)
            notes.append(
                f"saw - edit = {d:g} s = the agent's own act grid"
                + (f" (tempo_s {tp:g})" if tp else "")
                + " — the SIM clock records the change at the next act; "
                  "the pixels never disputed the geometry itself")
    if first_pos is not None:
        if saw_r is not None:
            d = first_pos - saw_r["t"]
            notes.append(f"first isaac positive t={first_pos:g} vs sim "
                         f"saw t={saw_r['t']:g} — delta {d:g} s"
                         " (the manifest samples the credited window AT "
                         "the saw row's t, so 0 is the expected answer)")
        if last_neg is not None and edit_ts:
            et = min(edit_ts)
            ok = last_neg < et <= first_pos
            notes.append(f"isaac flip bracket ({last_neg:g}, {first_pos:g}] "
                         f"{'CONTAINS' if ok else 'DOES NOT CONTAIN'} the "
                         f"sim's flip t={et:g} — pixels resolve the flip "
                         "instant only to the capture grid "
                         f"(width {first_pos - last_neg:g} s)")
    else:
        notes.append("isaac saw NOTHING for this pair — consistent with "
                     "the sim never resolving it"
                     + (" (no saw row either)" if saw_r is None
                        else " — DISAGREE: the sim DID have a saw row"))
    sends = rep["send"]
    if sends:
        c = [s for s in sends if s["note"] == "contact"]
        rel = sum(1 for s in sends if s["relay"])
        if c:
            dl = [x for x in rep["deliver"] if x["note"] == "contact"]
            lat = next((x["latency_s"] for x in dl if x["latency_s"]
                        is not None), None)
            notes.append(
                f"sim REPORT(contact) sent t={c[0]['t_sent']:g}"
                + (f" by {agent} itself; {rel} relay send(s) also rode "
                   "the comms ledger" if rel else "")
                + (f"; delivered t={dl[0]['t']:g} — measured link "
                   f"latency +{lat:g} s (from these rows)"
                   if dl and dl[0].get("t") is not None
                   else "; NEVER delivered (see drop rows)")
                + ("; the contact REPORT shares the saw row's act — "
                   "observation and report are one decision, latency "
                   "separates KNOWING from HEARING"
                   if saw_r is not None
                   and c[0]["t_sent"] == saw_r["t"] else ""))
        if conf_r is not None and c:
            notes.append(f"REPORT(confirm) at t={conf_r['t']:g} — "
                         f"{conf_r['t'] - c[0]['t_sent']:g} s after first "
                         "contact: the 40 s dwell law, a LAW on the "
                         "agent's commanded gaze, NOT re-derivable from "
                         "single still frames")
    if rep["drop"]:
        notes.append(f"{len(rep['drop'])} REPORT send(s) DROPPED "
                     f"({' ; '.join(sorted({str(x['why']) for x in rep['drop']}))})")
    return {"kind": "pair", "agent": agent, "site": site,
            "isaac_first_positive_t": first_pos,
            "isaac_last_nonpositive_t": last_neg,
            "sim_saw_t": (saw_r["t"] if saw_r else None),
            "sim_confirmed_t": (conf_r["t"] if conf_r else None),
            "sim_edit_ts": edit_ts,
            "first_positive_minus_saw": (
                round(first_pos - saw_r["t"], 4)
                if first_pos is not None and saw_r else None),
            "tempo_s": sim["tempo"].get(agent),
            "report_contact_sends_t": sorted(
                s["t_sent"] for s in rep["send"] if s["note"] == "contact"),
            "report_drops_n": len(rep["drop"]),
            "notes": notes}


def _candidates(man_path: Path, caps, obs) -> list:
    """positives -> REPORT-shaped CANDIDATES (the §12.6 seam shape,
    unrouted, never fed). payload keys mirror agent.py's contact law;
    bytes mirror comms.py's formula — the cost of an isaac-fed REPORT
    becomes visible BEFORE stage B spends a joule on it."""
    out = []
    for cap, o in zip(caps, obs):
        if o["verdict"] != DETECTED:
            continue
        payload = {"note": "contact", "site": o["site"],
                   "pos": [round(float(v), 2) for v in o["pose"]],
                   "stamped_s": round(float(o["t"]), 4)}
        # key-for-key against a REAL comms send row ({"ev","mid","kind",
        # "frm","to","bytes","t_sent","t_queued","t_delivered",
        # "dropped","payload"}), plus the provenance tail:
        out.append({"ev": "send", "kind": "REPORT", "frm": o["agent"],
                    "to": None, "mid": None,
                    "t_sent": o["t"], "t_queued": None,
                    "t_delivered": None, "dropped": None,
                    "payload": payload,
                    "bytes": len(json.dumps(payload, sort_keys=True)),
                    "source": "isaac_pixels_derived",
                    "source_frame": o["source_frame"],
                    "blob_px": o["blob_px"], "blob_bbox": o["blob_bbox"],
                    "frame_sha256": o["frame_sha256"],
                    "note": "CANDIDATE — unrouted, no mid, NEVER fed to "
                            "any agent (stage A replays; only stage B "
                            "consumes, through the comms net, §12.6)"})
    return sorted(out, key=lambda r: (r["frm"], r["payload"]["site"],
                                      r["t_sent"]))


def derive(out_dir: str | Path) -> int:
    out_dir = Path(out_dir)
    man_path = out_dir / "isaac_manifest.json"
    if not man_path.exists():
        print(f"FAIL: {man_path} missing — prep CPU-side first: "
              f"python3 -I isaac/manifest.py {out_dir}")
        return 1
    man = json.loads(man_path.read_text())
    mpos = {m["name"]: m["pos"] for m in man["markers"]}

    obs = [derive_observation(man_path, cap, mpos.get(cap["site"]))
           for cap in man["captures"]]
    sim = _sim_claims(out_dir)

    counts = {v: 0 for v in (DETECTED, NOT_DETECTED, BELOW, UNAVAIL,
                             PREMISE, UNCONV)}
    agree = disagree = 0
    cmp_rows, pairs = [], {}
    for cap, o in zip(man["captures"], obs):
        counts[o["verdict"]] += 1
        pairs.setdefault((cap["agent"], cap["site"]), []).append(
            (cap["t"], o["verdict"]))
        claim_res = cap["expect"] == "resolvable"
        if o["verdict"] in (UNAVAIL, PREMISE, UNCONV):
            ag = ("EVIDENCE_GAP" if o["verdict"] == UNAVAIL else
                  "PREMISE_MOVED" if o["verdict"] == PREMISE else
                  "RENDER_UNCONVERGED")
            note = o["note"]
        else:
            isaac_res = o["verdict"] == DETECTED
            if isaac_res == claim_res:
                ag = "AGREE"
                agree += 1
                note = (f"pixels say {'RESOLVABLE' if isaac_res else 'BLIND'} "
                        f"— sim {'claims' if claim_res else 'controls'} "
                        f"the same (blob {o['blob_px']} px "
                        f"{'<' if o['blob_px'] < cap['min_px'] else '>='} "
                        f"min_px {cap['min_px']})")
            else:
                ag = "DISAGREE"
                disagree += 1
                note = (("isaac POSITIVE where the law claims occluded — "
                         "the GEOMETRY or the aim lied; audit the stage "
                         "before any stage-A claim rides it"
                         if isaac_res else
                         "isaac BLIND where the law claims resolvable — "
                         "check pose/dist against the manifest and the "
                         "KNOWN_DIFFERENCES before believing either side"))
                if o["verdict"] == BELOW:
                    note = (f"sub-threshold chroma at center "
                            f"({o['blob_px']} px < min_px "
                            f"{cap['min_px']}) where the law CLAIMED "
                            "resolvable — the smaller marker is the "
                            "disagreement to explain")
        cmp_rows.append({"kind": "capture", "t": cap["t"],
                         "agent": cap["agent"], "site": cap["site"],
                         "isaac_verdict": o["verdict"],
                         "blob_px": o["blob_px"],
                         "sim_claim": cap["expect"], "agreement": ag,
                         "source_frame": o["source_frame"],
                         "frame_sha256": o["frame_sha256"], "note": note})
    for (a, s), samples in sorted(pairs.items()):
        cmp_rows.append(_pair_row(a, s, samples, sim))

    cands = _candidates(man_path, man["captures"], obs)

    isaac_dir = out_dir / "isaac"
    isaac_dir.mkdir(exist_ok=True)

    def _wj(p: Path, rows):
        # JSONL, one row per line. ZERO rows -> an EMPTY file, never a
        # bare "\n": join([])+"\n" wrote a single BLANK LINE for the
        # zero-capture control (entry 28 — out/x1_adaptive_live_cam2_
        # blind_both), and experiment_package's line reader choked on
        # it (JSONDecodeError "line 2 column 1"). Legitimately-empty
        # and CORRUPTED must stay distinguishable, so when there is
        # nothing to say the writer writes NOTHING (the byte-output for
        # any non-empty row list is identical to the old form).
        p.write_text("".join(json.dumps(r, sort_keys=True) + "\n"
                             for r in rows))
    _wj(isaac_dir / "observations.jsonl", obs)
    _wj(isaac_dir / "observation_compare.jsonl", cmp_rows)
    _wj(isaac_dir / "observation_candidates.jsonl", cands)

    print(f"# stage A — {out_dir}  manifest {man['digest'][:16]}…")
    for r in cmp_rows:
        if r["kind"] == "capture":
            print(f"  {r['agreement']:<13} t={r['t']:7.2f} "
                  f"{r['agent']}/{r['site']:<8} sim={r['sim_claim']:<13}"
                  f"isaac={r['isaac_verdict']:<13} {r['note']}")
        else:
            print(f"  PAIR {r['agent']}/{r['site']}: "
                  f"isaac first positive {r['isaac_first_positive_t']} "
                  f"(sim saw {r['sim_saw_t']}, delta "
                  f"{r['first_positive_minus_saw']}); "
                  f"non-positive until {r['isaac_last_nonpositive_t']}")
            for n in r["notes"]:
                print(f"      · {n}")
    # one count, no double-add: UNAVAIL -> EVIDENCE_GAP and PREMISE ->
    # PREMISE_MOVED are ALREADY the non-AGREE capture rows:
    fails = sum(1 for r in cmp_rows
                if r["kind"] == "capture" and r["agreement"] != "AGREE")
    print(f"  counts: " + "  ".join(f"{k} {v}" for k, v in
                                    counts.items()))
    print(f"  {SCOPE_LINE}")
    if fails:
        print(f"ISAAC_DETECTIONS_FAILED ({fails} of {len(man['captures'])}"
              f" captures not clean) -> isaac/observation_compare.jsonl")
        return 1
    print(f"ISAAC_DETECTIONS_OK ({agree}/{len(man['captures'])} capture"
          f"{'s' if len(man['captures']) != 1 else ''} agree with the "
          f"recorded claims; {counts[BELOW]} below-min_px, "
          f"{counts[UNAVAIL]} unavailable frames; {len(cands)} REPORT-"
          f"shaped candidates written, none fed) -> isaac/"
          f"observations.jsonl + observation_compare.jsonl + "
          f"observation_candidates.jsonl")
    return 0


# ------------------------------------------------------------- self-check
# a SYNTHETIC run dir, CPU only, honest paint (the frame law duplicated
# from pixel_audit's self-check): every stage-A claim gets its teeth —
# all five verdicts, AGREE both directions, the three FORGERY classes
# (missing frame / moved aim / painted control) each FAIL the run, the
# timing story brackets the sim's flip, the candidate rows mirror the
# comms REPORT law, and the ledgers come out byte-frozen.

def _self_check() -> int:
    import tempfile
    ok = []

    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        d = td / "out" / "mini_run"
        (d / "isaac" / "frames" / "rover_b").mkdir(parents=True)
        (d / "scenario.json").write_text(json.dumps(
            {"scenario": "mini", "fleet": {"rover_b": {"tempo_s": 1.0}}}))

        def fname(t):
            return f"s_t{t:08.2f}.png"

        def frame(name, side, off=False, col=(240, 40, 30)):
            im = Image.new("RGB", (64, 64), (90, 120, 140))
            if side > 0:
                px = im.load()
                cx = cy = 32
                if off:
                    cx = cy = 56
                for y in range(cy - side // 2, cy + side // 2 + 1):
                    for x in range(cx - side // 2, cx + side // 2 + 1):
                        px[x, y] = col
            im.save(d / "isaac" / "frames" / "rover_b" / name)

        MPOS = [0.0, 0.0, 1.6]
        man = {"digest": "minidigest",
               "world": {"usd": "x", "terrain_npy": "y", "geom_npz": "z",
                         "bounds_m": [-500, -500, 500, 500]},
               "marker_material": {"color01": [0.85, 0.12, 0.10],
                                   "emissive": 6.0},
               "markers": [{"name": "s", "pos": list(MPOS), "size_m": 1.2}],
               "occluders": [], "edits": [{"t": 50.0, "boxes": [0]}],
               "agents": {"rover_b": {"rig": {"focal_mm": 8.0,
                                              "res_x": 1920,
                                              "apw_mm": 20.955,
                                              "min_px": 2.0,
                                              "marker_size_m": 1.2}}},
               "poses": {"rover_b": [[10.0, 10.0, 10.0, 5.0, 0.0]]},
               "captures": []}

        def cap(t, expect, why, aim=MPOS):
            man["captures"].append(
                {"agent": "rover_b", "t": t, "site": "s",
                 "pose": [10.0, 10.0, 5.0], "yaw_deg": 0.0,
                 "aim_at": list(aim), "dist_m": 12.0, "px_pred": 50.0,
                 "min_px": 2.0, "expect": expect, "why": why,
                 "frame": fname(t)})
        frame(fname(20.0), 0);       cap(20.0, "not_resolvable", "ctrl")
        frame(fname(25.0), 7, off=True); cap(25.0, "not_resolvable", "ctrl")
        frame(fname(30.0), 1);       cap(30.0, "not_resolvable", "ctrl")
        frame(fname(50.0), 7);       cap(50.0, "resolvable", "credited")
        frame(fname(60.0), 7);       cap(60.0, "resolvable", "credited")
        (d / "isaac_manifest.json").write_text(json.dumps(man))
        (d / "decisions.jsonl").write_text("\n".join([
            json.dumps({"t": 50.0, "agent": "rover_b",
                        "klass": "local_distinction", "chosen": "saw:s",
                        "basis": "own"}),
            json.dumps({"t": 90.0, "agent": "rover_b", "klass": "dwell",
                        "chosen": "confirmed:s", "basis": "own"})]) + "\n")
        payload = {"note": "contact", "site": "s", "pos": [10.0, 10.0, 5.0],
                   "stamped_s": 50.0}
        row = {"mid": "m1", "kind": "REPORT", "frm": "rover_b", "to": "uav",
               "bytes": len(json.dumps(payload, sort_keys=True)),
               "t_sent": 50.0, "t_queued": 50.0, "t_delivered": 50.4,
               "dropped": None, "payload": payload}
        (d / "comms.jsonl").write_text("\n".join([
            json.dumps({"ev": "send", **row}),
            json.dumps({"ev": "deliver", "t": 50.4, **row})]) + "\n")
        (d / "world_edits.jsonl").write_text(json.dumps(
            {"t": 50.0, "agent": "rover_b", "site": "s",
             "kind": "push_debris", "boxes": [0]}) + "\n")
        for extra in ("positions.jsonl", "energy.jsonl", "shutdowns.jsonl"):
            (d / extra).write_text("")

        def frozen_state():
            return {p.name: _sha(p) for p in d.iterdir()
                    if p.suffix in (".jsonl", ".json")}
        frozen = frozen_state()

        say(derive(d) == 0, "honest stage-A run: exit 0")
        obs = _jsonl(d / "isaac" / "observations.jsonl")
        say(len(obs) == 5 and
            [o["verdict"] for o in obs] ==
            [NOT_DETECTED, NOT_DETECTED, BELOW, DETECTED, DETECTED],
            "five pixels, three verdicts: clean/off-center/1-px -> "
            "not_detected, not_detected, below_min_px (insufficient)")
        say(obs[3]["blob_px"] == 7 and obs[3]["blob_bbox"]
            == [29, 29, 35, 35] and len(obs[3]["frame_sha256"]) == 64,
            "positive association complete: blob 7 px, real bbox, "
            "sha256 of the exact PNG bytes")
        say(frozen_state() == frozen,
            "ledgers + scenario + manifest byte-frozen after the run — "
            "the observer writes ONLY into isaac/")

        cmps = _jsonl(d / "isaac" / "observation_compare.jsonl")
        capts = [r for r in cmps if r["kind"] == "capture"]
        say(all(r["agreement"] == "AGREE" for r in capts),
            "all 5 captures AGREE (sub-threshold at t=30 is still "
            "'not resolvable' on BOTH sides — honest, not a flip)")
        pairs = [r for r in cmps if r["kind"] == "pair"]
        say(len(pairs) == 1
            and pairs[0]["isaac_first_positive_t"] == 50.0
            and pairs[0]["sim_saw_t"] == 50.0
            and pairs[0]["first_positive_minus_saw"] == 0.0
            and pairs[0]["isaac_last_nonpositive_t"] == 30.0,
            "timing law: first isaac positive == sim saw row, bracket "
            "(30, 50] built from the capture grid")
        txt = " ; ".join(pairs[0]["notes"])
        say("CONTAINS the sim's flip t=50" in txt
            and "tempo_s 1" in txt and "latency +0.4" in txt
            and "40 s dwell" in txt,
            "every timing gap named by its LAW: bracket contains edit, "
            "act grid tempo, measured +0.4 s latency, dwell law")

        cands = _jsonl(d / "isaac" / "observation_candidates.jsonl")
        say(len(cands) == 2 and cands[0]["kind"] == "REPORT"
            and cands[0]["to"] is None and cands[0]["mid"] is None,
            "candidates are REPORT-shaped but UNROUTED — stage A feeds "
            "nobody")
        say(sorted(cands[0]["payload"]) == ["note", "pos", "site",
                                            "stamped_s"]
            and cands[0]["bytes"] == len(json.dumps(cands[0]["payload"],
                                                    sort_keys=True))
            and cands[0]["bytes"] == row["bytes"],
            "the seam shape costs WHAT comms costs: payload keys and "
            "byte formula mirror agent.py + comms.py exactly")

        obs1 = (d / "isaac" / "observations.jsonl").read_bytes()
        say(derive(d) == 0
            and (d / "isaac" / "observations.jsonl").read_bytes() == obs1,
            "reproducible: same bytes -> byte-identical observations")

        # the three forgeries, each caught AS THE STAGE-A FAILURE:
        fp = d / "isaac" / "frames" / "rover_b" / fname(25.0)
        frame(fname(25.0), 7)                     # paint the control
        say(derive(d) == 1, "painted control -> run FAILS")
        say(any(r["agreement"] == "DISAGREE"
                for r in _jsonl(d / "isaac" / "observation_compare.jsonl")
                if r["kind"] == "capture"),
            "the disagreement is RECORDED, not swallowed")
        frame(fname(25.0), 7, off=True)           # restore
        say(derive(d) == 0, "restored control -> clean again (the failure "
                            "tracked the pixels, not the path)")

        man2 = json.loads((d / "isaac_manifest.json").read_text())
        man2["captures"][0]["frame"] = "nope.png"
        (d / "isaac_manifest.json").write_text(json.dumps(man2))
        say(derive(d) == 1, "missing demanded frame -> run FAILS")
        say(_jsonl(d / "isaac" / "observations.jsonl")[0]["verdict"]
            == UNAVAIL, "missing frame -> verdict unavailable, named")
        man2["captures"][0]["frame"] = fname(20.0)
        man2["captures"][1]["aim_at"] = [0.0, 0.0, 9.0]
        (d / "isaac_manifest.json").write_text(json.dumps(man2))
        say(derive(d) == 1, "moved aim -> run FAILS LOUDLY")
        say("AUDIT PREMISE MOVED" in _jsonl(
            d / "isaac" / "observations.jsonl")[1]["note"],
            "the premise law speaks the SAME loud words as the audit "
            "(entry 21): re-derive, never retune")
        man2["captures"][1]["aim_at"] = list(MPOS)
        (d / "isaac_manifest.json").write_text(json.dumps(man2))
        say(derive(d) == 0, "plan restored -> clean again (the failure "
                            "tracked the plan, not the path)")

        # entry 27: the renderer's OWN evidence-quality ledger — a
        # WARM_NOT_CONVERGED capture is UNRESOLVED: REFUSED before
        # pixels, never a positive, never a negative, never in a
        # bracket, never fed (the 2026-11-26 defect chain):
        (d / "isaac" / "render_convergence.jsonl").write_text(
            json.dumps({"kind": "header"}) + "\n"
            + json.dumps({"kind": "capture", "agent": "rover_b",
                          "frame": fname(50.0),
                          "converged": False}) + "\n")
        say(derive(d) == 1, "renderer's UNCONVERGED ledger row -> the "
                            "stage-A run FAILS, never silent")
        o50 = next(o for o in _jsonl(d / "isaac" / "observations.jsonl")
                   if o["t"] == 50.0)
        say(o50["verdict"] == UNCONV and o50["blob_px"] is None
            and o50["frame_sha256"] is None,
            "unconverged frame REFUSED BEFORE pixels: no blob, no sha, "
            "no verdict — it proves neither presence nor absence")
        cmps = _jsonl(d / "isaac" / "observation_compare.jsonl")
        say(any(r["agreement"] == "RENDER_UNCONVERGED" for r in cmps
                if r["kind"] == "capture"),
            "the compare row names it RENDER_UNCONVERGED — not AGREE, "
            "not DISAGREE, not an ordinary evidence gap")
        pr = next(r for r in cmps if r["kind"] == "pair")
        say(pr["isaac_first_positive_t"] == 60.0
            and pr["isaac_last_nonpositive_t"] == 30.0,
            "the bracket SKIPS the unresolved capture: first positive "
            "moves to the next clean cred frame (t=60); the unconverged "
            "t=50 is neither edge of the bracket")
        say(not [c for c in _jsonl(
            d / "isaac" / "observation_candidates.jsonl")
            if c["t_sent"] == 50.0],
            "the unresolved frame yields NO REPORT-shaped candidate — "
            "a stale frame never becomes fuel for a belief")
        (d / "isaac" / "render_convergence.jsonl").unlink()
        say(derive(d) == 0, "no ledger -> convergence is never INVENTED: "
                            "the same plan scores clean from pixels")
        # entry 28 (the writer half; tools/experiment_package.py's
        # reader half is pinned in tests/test_experiment_package.py):
        # a manifest demanding ZERO captures derives ZERO rows and
        # writes THREE EMPTY files. The old join([])+"\n" wrote a
        # single BLANK LINE there, and the packager's line reader
        # choked on it (JSONDecodeError on the blind_both control) —
        # legitimately-empty and corrupted must stay distinguishable:
        # empty is a valid answer, corruption is not.
        (d / "isaac_manifest.json").write_text(json.dumps(
            {**man, "captures": []}))
        say(derive(d) == 0 and all(
            (d / "isaac" / nm).read_bytes() == b"" for nm in (
                "observations.jsonl", "observation_compare.jsonl",
                "observation_candidates.jsonl")),
            "zero-capture derive: exit 0 + three EMPTY files — never a "
            "bare blank line (the blind_both crash's writer half)")
    print(f"ISAAC_DETECTIONS_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(derive(sys.argv[1]))
    sys.exit(_self_check())
