#!/usr/bin/env python3
"""EXPERIMENT PACKAGE — one folder per run that answers every question
a finished experiment gets asked (DESIGN §12.5 entry 20; the user's
priority 3: "a consistent reproducible package").

What already existed is kept as the RAW layer, untouched: the six
ledgers, notes.jsonl (when instrumented), scenario.json, isaac/frames
+ isaac_manifest.json, visual recordings. This tool adds only the
MISSING pieces — an index, a human summary, an inventory with hashes,
and a cross-run comparison — and derives every number by CALLING the
existing laws:

    audit + digest   src/check.py   score()/digest_from_rows()
    rollups + events src/observe.py Trace.load -> energy_at,
                     energy_split, comms_tally, key_events
    goal latch       the key_events mission_complete row (the same
                     goal_met decision the HUD latched)
    isaac evidence   isaac_manifest.json + isaac/frames/ inventoried;
                     the stage-A derived layer (isaac/isaac_
                     observations.py -> isaac/observations.jsonl,
                     observation_compare.jsonl, observation_candidates
                     .jsonl) is REPORTED when present and named
                     UNKNOWN when not — the package never re-measures
                     pixels, it packages what was measured

Writes <run>/package/ (or --into DIR/<run name>/):
  events.jsonl   observe.key_events index — discoveries, task
                 issued/accepted/retried/timed-out/released, work
                 refused/started/done, authority edges (labeled
                 scenario-declared GROUND TRUTH), comms cuts, debris
                 clears, mission completion. Row pointers only: each
                 entry cites the ledger moment it mirrors, so pausing
                 a recording at a moment finds the ledger rows for
                 what every agent knew, did, why, spent and heard.
  summary.txt    config + policy + grants + faults (GROUND-labeled),
                 goal time or NEVER, the FIVE-gate verdict VERBATIM,
                 the six-ledger digest, instrumented-or-NOT, and per
                 agent: decisions by klass, energy billed/left with
                 the move/tx split, comms tx/rx/drops in BYTES, last
                 delivered msg + its measured latency. Missing facts
                 print the honest UNKNOWN tag, never a guess.
  files.txt      every file in the run: size + sha256 (ledgers,
                 config, logs, recording sidecars). PNG frames are
                 INVENTORIED, not hashed: the isaac_manifest digest
                 pins them; presence is checked against the manifest
                's demanded frame list, loud on any missing frame.
  evidence_index.md
                 entry 24: the PRESENTATION evidence index — one row
                 per key moment joining the recording's event rows,
                 the encoder's frame->video-time map, and the LEDGER
                 each event cites (sim t, video t, agent, DECISION
                 ENGINE, camera, event kind, suggested caption built
                 from the RECORDED key_events text, source reference).
                 Pick slides from this, never from frame-by-frame
                 review. Raw isaac frames are deliberately NOT listed:
                 they are evidence, indexed by isaac_manifest.json.
  experiment_meta.json
                 entry 26: the SAME facts as DATA — run/arm, the six-
                 ledger digest + world fingerprint, scenario/variant/
                 clocks, the authority surface + faults (GROUND
                 TRUTH), the verification policy (lock_secs/law,
                 confirmers_required, relay_provenance), per-agent
                 decision-engine fields (Rule-Based Baseline for every
                 shipped agent — deterministic python, NOT LLM/RL;
                 model id/version/latency/tokens null with a reason
                 until a row exists; a scenario decision_engines block
                 would ride verbatim), the research block when the
                 experiment stamped one, and the live-seam stamp when
                 the run was isaac-FED. Determinism: built only from
                 on-disk rows — re-run byte-identical.
  summary.txt also answers the FUTURE-EXPERIMENT schema (requirement
                 7): model id / version / policy type / inference
                 latency / token counts / compute — each from a row
                 when one exists, each UNKNOWN with its reason when
                 none does. Nothing is fabricated; no model
                 integration exists to measure.

Multi-run mode (2+ dirs): prints a comparison table with two
fingerprints per run — the six-ledger DIGEST and a WORLD fingerprint
(the scenario minus the POLICY surfaces an experiment may vary by
declaration: authority, scenario/variant labels, and — entry 26 — the
verification-policy knobs, the instrument knob and the stamped
experiment/live-seam/isaac-feed metadata; the law lives once,
isaac/presentation.world_fp, and _world_fp delegates to it). Only
runs whose WORLD fingerprints match are directly comparable — same
world, same conditions, policy the ONE difference; anything else
prints the scenario keys that differ and warns against comparing
blindly (an experiment whose IV is a FAULT or a fleet number is by
design outside the family: author's Part 4, compare only compatible
controlled conditions).

Exit is 0 (EXPERIMENT_PACKAGE_OK) only when every run's five-gate
audit passes AND every manifest-demanded frame is on disk — the
check.py gates are re-run live, so a tampered ledger fails the
package exactly as it fails check.py. No bypass flag exists on
purpose.
"""
import argparse
import collections
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "isaac"))

import check                 # score, digest_from_rows — the law
from observe import Trace    # the knowledge layer — also the law
import presentation          # entry 24 text laws: the RL/LLM model
                            # block + the evidence index (joins the
                            # recording's rows to the ledgers)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _world_fp(scen):
    """DELEGATES to isaac/presentation.world_fp — ONE law, two readers
    (entry 25 mirrored it side-by-side; entry 26 collapses the mirror
    because the package already imports presentation, so a card's
    baselines and compare.txt CANNOT disagree — the mirror test in
    tests/test_presentation.py now pins the delegation holds on REAL
    scenario dicts). The law: authority surface + scenario/variant
    LABELS out; entry 26 adds the policy/metadata surfaces an
    experiment may vary without leaving the comparison family
    (research/engines blocks, live-seam stamps + isaac knobs +
    instrument knob, confirm_required/relay_provenance); world, sites,
    fleet numbers, faults and clocks stay IN — those are the
    controlled conditions, and changing one leaves the family."""
    return presentation.world_fp(scen)


def _read_jsonl_strict(path):
    """JSONL rows with BLANK lines skipped, and a strict line rule:
    a zero-observation control (e.g. the zero-capture cell
    out/x1_adaptive_live_cam2_blind_both) legitimately has NO rows —
    an EMPTY file, or the legacy single blank line isaac_
    observations.py wrote there before entry 28 ("\n".join([])+"\n")
    — and THAT is EMPTY evidence, packages as 0 rows, never a crash.
    A NON-blank line that refuses to parse is CORRUPTION: name the
    file AND the line, loudly. Empty-vs-malformed must never be
    conflated in either direction: the packager accepts legitimate
    nothing, never malformed something (lesson 10, the RETURNS —
    an empty answer is a valid answer; a broken one is not)."""
    rows = []
    with open(path) as f:
        for i, ln in enumerate(f, 1):
            if not ln.strip():
                continue
            try:
                rows.append(json.loads(ln))
            except json.JSONDecodeError as e:
                raise ValueError(
                    f"CORRUPT JSONL {path}: line {i}: {e}") from None
    return rows


def build_package(run_dir, pkg_dir):
    """one run -> package dir; returns (ok, summary dict) for compare."""
    name = os.path.basename(run_dir.rstrip("/"))
    ok_audit, gate_lines = check.score(run_dir, quiet=True)
    d = check.load_run(run_dir)
    scen = d["scen"]
    trace = Trace.load(run_dir)
    t_end = max((p["t"] for p in d["positions"]), default=0.0)
    events = trace.key_events()
    digest = check.digest_from_rows(d)

    # ---------------- events.jsonl (the index, rows only) -----------
    os.makedirs(pkg_dir, exist_ok=True)
    with open(os.path.join(pkg_dir, "events.jsonl"), "w") as f:
        for e in events:
            f.write(json.dumps(e, sort_keys=True) + "\n")

    # ---------------- summary.txt -----------------------------------
    L = []
    L.append(f"EXPERIMENT PACKAGE — {name}")
    L.append(f"  scenario   : {scen.get('scenario')} (variant "
             f"{scen.get('variant')}) from "
             f"{json.load(open(os.path.join(run_dir, 'scenario.json')))['source_path']}")
    L.append(f"  duration   : {t_end:g} s of sim time (scenario "
             f"mission_s {scen.get('mission_s')})")
    L.append(f"  policy     : {scen.get('authority_policy')} — "
             "rule-based brains; NO model runs in this sim, so there "
             "is no model version to report")
    # entry 24 requirement 7: the RL/LLM recording schema PRINTED —
    # every field from a row if one exists, every field UNKNOWN with
    # its reason when none does. For today's arms all six are honest
    # UNKNOWN/rule-based; the schema exists so a future RL/LLM run
    # fills rows and the package reports them WITHOUT new code.
    for x in presentation.model_fields(scen, trace.notes, "model"):
        L.append(f"    {x}")
    # entry 26: the DECISION ENGINE named for every agent (author:
    # Rule-Based Baseline — deterministic python; never LLM/RL), the
    # authority-vs-engine and isaac-evidence-vs-model distinctions
    # printed, and the research block when the experiment stamped one
    # (UNKNOWN pair otherwise — the entry-25 law intact).
    for x in presentation.engine_lines(scen):
        L.append(f"    {x}")
    for x in presentation.research_lines(scen):
        L.append(f"    {x}")
    if scen.get("live_seam"):
        ls = scen["live_seam"]
        L.append(f"    live seam : isaac-FED closed loop (stage B, "
                 f"entry 24/26) — eyes {ls.get('eyes')}, sensor Δ "
                 f"{ls.get('sensor_latency_s')} s SIM seconds, "
                 f"{ls.get('feed_frames')} isaac rows fed, pose guard "
                 f"{ls.get('pose_guard')}; parent {ls.get('parent')} "
                 f"(manifest {str(ls.get('parent_manifest_digest'))[:16]}"
                 "…). Every decision below was made AT RUN TIME by the "
                 "shipped laws consuming delivered rows — NOT a "
                 "precomputed replay")
    grants = scen.get("authority_grants") or []
    L.append("  authority  : static map "
             + json.dumps(scen.get("authority", {}), sort_keys=True))
    for g in grants:
        L.append(f"    grant window {g[0]:g} <= t < {g[1]:g}: "
                 f"{g[2]} -> {g[3]}   (scenario-declared GROUND TRUTH"
                 " — half-open; agents act on it only as their maps "
                 "say)")
    for fl in scen.get("faults") or []:
        until = (f"until {fl['until_s']:g}" if fl.get("until_s")
                 is not None else "PERMANENT")
        L.append(f"    fault {fl['kind']} at {fl['at_s']:g} s "
                 f"({until}) — GROUND TRUTH, not agent knowledge")
    goal = next((e for e in events if e["kind"] == "mission_complete"),
                None)
    L.append("  goal       : " + (
        f"REACHED t={goal['t']:g} by {goal['agent']}" if goal
        else "NEVER (no goal_met decision row in the ledger)"))
    L.append("  audit      : five gates RE-RUN on these rows "
             "(check.py live, not a stored verdict)")
    for line in gate_lines:
        L.append(f"    {line}")
    L.append(f"  digest     : {digest}  (six ledgers, check.py's blob)")
    notes_p = os.path.join(run_dir, "notes.jsonl")
    L.append("  records    : notes.jsonl "
             + ("PRESENT — candidate/why notes were instrumented"
                if os.path.exists(notes_p) else
                "ABSENT — this run was NOT instrumented; candidate "
                "sets and recorded whys are UNKNOWN here, not empty"))

    # ------------- isaac evidence + stage-A derived observations -------
    man_p = os.path.join(run_dir, "isaac_manifest.json")
    man = (json.load(open(man_p)) if os.path.exists(man_p) else None)
    if man is not None:
        nc = len(man["captures"])
        nres = sum(1 for c in man["captures"]
                   if c["expect"] == "resolvable")
        L.append(f"  isaac      : manifest digest {man['digest']} — "
                 f"{nc} captures ({nres} resolvable claims / {nc - nres} "
                 "blind controls); frame presence in files.txt")
        obs_p = os.path.join(run_dir, "isaac", "observations.jsonl")
        cmp_p = os.path.join(run_dir, "isaac", "observation_compare.jsonl")
        cand_p = os.path.join(
            run_dir, "isaac", "observation_candidates.jsonl")
        if os.path.exists(obs_p):
            # entry 28: strict reader — a zero-observation control is
            # EMPTY evidence (0 rows), a malformed line is CORRUPTION
            # named with file + line; the packager never crashes on
            # nothing and never swallows something broken:
            obs = _read_jsonl_strict(obs_p)
            vc = collections.Counter(o["verdict"] for o in obs)
            L.append("    derived   : isaac/observations.jsonl — "
                     f"{len(obs)} pixel-derived observations: "
                     + " / ".join(f"{k} {vc[k]}" for k in sorted(vc))
                     + (" (empty control — this run's manifest demands "
                        "ZERO captures, so zero rows is the honest "
                        "answer, not a lost measurement)"
                        if not obs and nc == 0 else
                        " (EMPTY vs the manifest's "
                        f"{nc} demanded captures — re-run isaac/"
                        "isaac_observations.py; this package reports "
                        "what was measured, never re-measures)"
                        if not obs else "")
                     + " (verdict from pixels ONLY, one marker law with "
                     "isaac/pixel_audit.py — DESIGN §12.6 stage A)")
            if os.path.exists(cmp_p):
                cm = _read_jsonl_strict(cmp_p)
                cps = [r for r in cm if r["kind"] == "capture"]
                pairs = [r for r in cm if r["kind"] == "pair"]
                ag = sum(1 for r in cps if r["agreement"] == "AGREE")
                dis = sum(1 for r in cps if r["agreement"] == "DISAGREE")
                L.append(f"    compare   : {ag}/{len(cps)} AGREE with the "
                         f"recorded saw/REPORT claims, {dis} DISAGREE; "
                         "flips + REPORT timing below, full rows in "
                         "isaac/observation_compare.jsonl")
                for p in pairs:
                    L.append(
                        f"      {p['agent']}/{p['site']}: isaac first "
                        f"positive {p['isaac_first_positive_t']} vs sim "
                        f"saw {p['sim_saw_t']} (delta "
                        f"{p['first_positive_minus_saw']}); isaac flip "
                        f"bracket ({p['isaac_last_nonpositive_t']}, "
                        f"{p['isaac_first_positive_t']}] vs sim flip "
                        f"{p['sim_edit_ts']}")
            if os.path.exists(cand_p):
                # entry 28: the old line-count said ONE candidate for a
                # file holding ONE BLANK LINE and ZERO rows — a quiet
                # lie the strict reader kills:
                n_cand = len(_read_jsonl_strict(cand_p))
                L.append("    seam      : isaac/observation_candidates"
                         f".jsonl — {n_cand} "
                         "REPORT-shaped candidate observations, unrouted "
                         "and NEVER fed (stage A replays from ledgers; "
                         "stage B would consume through the comms net)")
        else:
            L.append("    derived   : UNKNOWN — frames rendered but never "
                     "DERIVED into observations: run "
                     f"python3 -I isaac/isaac_observations.py {run_dir}")
        L.append("    scope     : pixels prove a MANIFEST-DECLARED marker "
                 "from recorded poses — target-placed visibility, NOT "
                 "object detection or independent discovery; and only the "
                 "LAW's solids are proven occluders (KNOWN_DIFFERENCES)")
    else:
        L.append("  isaac      : NOT PREPPED — no isaac_manifest.json; "
                 "camera evidence UNKNOWN here (prep: python3 -I "
                 "isaac/isaac/manifest.py)")

    # ---------------- video: referenced, never re-made -----------------
    # the author's demand (2026-11-24): the package must include or
    # REFERENCE the playable MP4. isaac/encode_video.py makes it OFFLINE
    # from a recording; the package just POINTS at it + hashes it
    # (files.txt's walk covers the mp4 bytes) and prints the exact
    # encode command when there is no video — a package that quietly
    # omits the video is how a run becomes unreproducible footage.
    vr = os.path.join(run_dir, "isaac", "visual_recording")
    vrows = []
    if os.path.isdir(vr):
        for stamp in sorted(os.listdir(vr)):
            vp = os.path.join(vr, stamp, "video.mp4")
            if not os.path.exists(vp):
                continue
            sc = os.path.join(vr, stamp, "video_sidecar.jsonl")
            hdr = None
            if os.path.exists(sc):
                first = open(sc).readline().strip()
                hdr = json.loads(first) if first else None
            sh = _sha(vp)[:16]
            if hdr:
                vrows.append(
                    f"isaac/visual_recording/{stamp}/video.mp4 — "
                    f"{hdr['frames']} frames @ {hdr['video_fps']:g} video "
                    f"fps = {hdr['video_s']:g} s; sim t "
                    f"{hdr['sim_t_first']:g}..{hdr['sim_t_last']:g}; "
                    f"frame dt min {hdr['sim_dt_s']['min']:g}/max "
                    f"{hdr['sim_dt_s']['max']:g} s — NON-constant by "
                    f"law, map in video_sidecar.jsonl; sha256 {sh}")
            else:
                vrows.append(f"isaac/visual_recording/{stamp}/video.mp4 "
                             f"(no video_sidecar.jsonl beside it — the "
                             f"frame->sim-time mapping is UNKNOWN here; "
                             f"sha256 {sh})")
    L.append("  video      : " + (
        "; ".join(vrows) if vrows else
        "UNKNOWN — no video.mp4 under isaac/visual_recording. Frames "
        "and their sidecar rows ride files.txt; make the playable "
        "H.264 mp4 CPU-side with: python3 -I isaac/encode_video.py "
        f"{os.path.join(run_dir, 'isaac', 'visual_recording', '<stamp>')}"))

    # ------------- presentation layer (entry 24) ----------------------
    # REPORTS the presentation artifacts the author's ask needs; names
    # the ONE command when they don't exist yet. The package never
    # encodes, never re-measures pixels: the EVIDENCE INDEX joins
    # ALREADY-WRITTEN rows — the recording's event rows, the encoder's
    # frame->video-time map, and the ledger each event kind cites —
    # so a researcher picks slides FROM the index, never by reviewing
    # every frame (the author's requirement 5). Determinism: built
    # only from on-disk rows (no clock, no randomness) — re-run is
    # byte-identical, pinned in tests like events.jsonl.
    pres = []
    for stamp in sorted(os.listdir(vr)) if os.path.isdir(vr) else []:
        vp = os.path.join(vr, stamp, "video_presented.mp4")
        if not os.path.exists(vp):
            continue
        sc = os.path.join(vr, stamp, "video_sidecar.jsonl")
        lead = None
        if os.path.exists(sc):
            h0 = open(sc).readline().strip()
            if h0:
                lead = json.loads(h0).get("lead_in_frames")
        pres.append(f"isaac/visual_recording/{stamp}/video_presented.mp4"
                    " — title + closing research cards + callout "
                    "chapters" + (f", card lead-in {lead} frames"
                                  if lead is not None else "")
                    + f"; sha256 {_sha(vp)[:16]}")
    L.append("  presentation: " + ("; ".join(pres) if pres else
               "UNKNOWN — no video_presented.mp4. Make the "
               "PRESENTATION copy CPU-side with: python3 -I "
               "isaac/encode_video.py "
               + os.path.join(run_dir, "isaac", "visual_recording",
                              "<stamp>")
               + " --present (title + closing cards from scenario.json/"
               "ledgers, UNKNOWN honest; the RAW video.mp4 stays "
               "exactly as written)"))
    idx_parts = []
    for stamp in sorted(os.listdir(vr)) if os.path.isdir(vr) else []:
        rd = os.path.join(vr, stamp)
        if not os.path.exists(os.path.join(rd, "events.jsonl")):
            continue
        rows, hdr = presentation.evidence_index_rows(rd)
        idx_parts.append(presentation.render_index_md(name, stamp,
                                                      rows, hdr))
    if idx_parts:
        with open(os.path.join(pkg_dir, "evidence_index.md"), "w") as f:
            f.write("\n".join(idx_parts))
        L.append("  index      : package/evidence_index.md — every key "
                 "moment as (sim t, video t, screenshot, agent, "
                 "camera, event, RECORDED caption, ledger pointer); "
                 "raw isaac frames are NOT listed there — they are "
                 "evidence pinned by isaac_manifest.json")
    else:
        L.append("  index      : UNKNOWN — no recording with "
                 "events.jsonl under isaac/visual_recording here. "
                 "Record through goal in the viewer, encode, and the "
                 "index joins recording rows to ledgers — it never "
                 "invents moments")
    for n in trace.names:
        kind = trace.kind[n]
        kc = collections.Counter(dc["klass"] for dc in d["decisions"]
                                 if dc["agent"] == n)
        L.append(f"  agent {n} ({kind}): {sum(kc.values())} decisions "
                 + ", ".join(f"{k}:{v}" for k, v in sorted(kc.items())))
        billed, left = trace.energy_at(n, t_end)
        mv, tx, tot = trace.energy_split(n)
        cap = (scen.get("fleet", {}).get(n, {}) or {}).get("battery_wh")
        if left is None or not isinstance(left, (int, float)):
            L.append(f"    energy   : {left} — no battery rows for "
                     "this agent in the ledgers"
                     + ("; its scenario spec declares no battery_wh"
                        if cap is None else ""))
        else:
            split = (f"move {mv} + tx {tx} Wh" if mv is not None
                     else "split UNKNOWN (no energy rows loaded)")
            L.append(f"    energy   : billed {billed} Wh of "
                     f"battery_wh {cap} -> {left:.3f} Wh left; {split}")
        tall = trace.comms_tally(n, t_end)
        ld = tall["last_delivered"]
        lat = (f"latency {round(ld['t'] - ld['t_sent'], 3)} s"
               if ld and ld.get("t_sent") is not None
               else "latency not computable (row carries no send stamp)"
               if ld else "nothing delivered in the ledger")
        L.append(f"    comms    : tx {tall['tx_n']} msgs "
                 f"{tall['tx_bytes']} B | rx {tall['rx_n']} msgs "
                 f"{tall['rx_bytes']} B | dropped {tall['drop_n']} "
                 f"{tall['drop_bytes']} B "
                 + (f"({', '.join(tall['drop_why'])})"
                    if tall["drop_why"] else "(none)"))
        L.append(f"    last msg : "
                 + (f"{ld.get('mid', '?')} arrived t={ld['t']:g} — "
                    f"{lat}" if ld else "UNKNOWN — " + lat))
        n_ev = sum(1 for e in events if e["agent"] == n)
        L.append(f"    events   : {n_ev} in events.jsonl index")
    with open(os.path.join(pkg_dir, "summary.txt"), "w") as f:
        f.write("\n".join(L) + "\n")

    # ---------------- experiment_meta.json (MACHINE-readable) ----------
    # entry 26 (author part 1): the engine labels, the verification
    # policy, the research block and the reproducibility identity, as
    # DATA beside the text lines — the same rows, no new measurements,
    # nothing fabricated: a field with no row is null, and the reason
    # rides engine_fields.
    c2spec = (scen.get("fleet") or {}).get("c2") or {}
    uavspec = next((sp for sp in (scen.get("fleet") or {}).values()
                    if sp.get("kind") == "uav"), {})
    shovspec = next((sp for sp in (scen.get("fleet") or {}).values()
                     if sp.get("kind") == "rover"), {})
    gates_d = {}
    for ln in gate_lines:
        head = ln.split("  ", 1)[0]
        gates_d[head.replace("_FAILED", "").replace("_OK", "")] = \
            not head.endswith("_FAILED")
    meta = {
        "run": name,
        "arm": presentation.batch_arm(run_dir),
        "digest": digest,
        "world_fp": _world_fp(scen),
        "scenario": scen.get("scenario"),
        "variant": scen.get("variant"),
        "seed": None,
        "rng": "zero-RNG by law (src/rollout.py); seed stays null",
        "mission_s": scen.get("mission_s"), "dt_s": scen.get("dt_s"),
        "authority_policy": scen.get("authority_policy"),
        "authority": scen.get("authority"),
        "authority_grants": scen.get("authority_grants"),
        "faults": scen.get("faults"),
        "verification_policy": {
            "lock_secs": shovspec.get("lock_secs",
                                      uavspec.get("lock_secs")),
            "lock_law": shovspec.get("lock_law", uavspec.get("lock_law")),
            "confirmers_required": c2spec.get("confirm_required", 1),
            "relay_provenance": bool(uavspec.get("relay_provenance")),
        },
        "decision_engines": presentation.engine_fields(scen),
        "research": scen.get("research"),
        "live_seam": scen.get("live_seam"),
        "outcome": {"goal_met_t": (goal["t"] if goal else None),
                    "gates": gates_d},
    }
    with open(os.path.join(pkg_dir, "experiment_meta.json"), "w") as f:
        f.write(json.dumps(meta, indent=1, sort_keys=True) + "\n")

    # ---------------- files.txt (inventory + hashes) ----------------
    I = []
    frames_root = os.path.join(run_dir, "isaac", "frames")
    missing_frames = []
    if man is not None:
        I.append(f"isaac_manifest.json  {os.path.getsize(man_p)}  "
                 f"sha256 {_sha(man_p)}")
        I.append(f"  manifest declares digest {man['digest']} and "
                 f"{len(man['captures'])} captures — frames are "
                 "INVENTORIED against that list (the manifest digest "
                 "pins their content; hashing every PNG would spend "
                 "time the digest already covers)")
        want = collections.defaultdict(set)
        for c in man["captures"]:
            want[c["agent"]].add(c["frame"])
        for agent, frames in sorted(want.items()):
            have = ({f for f in os.listdir(os.path.join(frames_root,
                                                        agent))}
                    if os.path.isdir(os.path.join(frames_root, agent))
                    else set())
            miss = sorted(frames - have)
            missing_frames += [f"{agent}/{m}" for m in miss]
            I.append(f"  isaac/frames/{agent}: {len(have & frames)}/"
                     f"{len(frames)} demanded present"
                     + (f"  MISSING {miss}" if miss else ""))
    for dirpath, dirnames, filenames in os.walk(run_dir):
        rel = os.path.relpath(dirpath, run_dir)
        if rel.split(os.sep)[0] in ("package",):
            continue
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            rp = "" if rel == "." else rel + "/"
            if fn.endswith(".png") or (rel == "." and
                                       fn == "isaac_manifest.json"):
                continue   # PNGs inventoried via the manifest; and
                           # the manifest itself was hashed up top
            I.append(f"{rp}{fn}  {os.path.getsize(p)}  sha256 "
                     f"{_sha(p)}")
    # visual recordings: counts + sidecars (frames ride the sidecar rows)
    rec_root = os.path.join(run_dir, "isaac", "visual_recording")
    if os.path.isdir(rec_root):
        for stamp in sorted(os.listdir(rec_root)):
            rd = os.path.join(rec_root, stamp)
            n_png = sum(1 for f in os.listdir(rd)
                        if f.endswith(".png"))
            ev_p = os.path.join(rd, "events.jsonl")
            n_ev = (sum(1 for l in open(ev_p) if '"kind": "key_event"'
                        in l) if os.path.exists(ev_p) else 0)
            vid = ("video.mp4 PRESENT (+video_sidecar.jsonl — the "
                   "frame->sim-time map"
                   + ("; video_presented.mp4 PRESENT + cards/ "
                      "(PREVIEW cards — presentation artifacts, PNGs "
                      "inventoried not hashed)"
                      if os.path.exists(os.path.join(rd,
                          "video_presented.mp4")) else
                      "; no video_presented.mp4 yet (--present))")
                   if os.path.exists(os.path.join(rd, "video.mp4"))
                   else "no video.mp4 yet (encode: python3 -I "
                        "isaac/encode_video.py " + rd + ")")
            I.append(f"isaac/visual_recording/{stamp}: {n_png} frames "
                     f"+ event index rows {n_ev} (sidecar rows pin "
                     "each frame's caption + sim t AND its real wall "
                     f"capture time; {vid})")
    ch = os.path.join(run_dir, "package", "charts")
    if os.path.isdir(ch):
        n_png = sum(1 for f in os.listdir(ch) if f.endswith(".png"))
        I.append(f"package/charts: {n_png} PNGs — views built by "
                 "viz/run_charts.py from these same rows (not hashed: "
                 "charts are derived views; the ledger digests pin "
                 "the data underneath)")
    with open(os.path.join(pkg_dir, "files.txt"), "w") as f:
        f.write("\n".join(I) + "\n")

    ok = ok_audit and not missing_frames
    return ok, {"name": name, "policy": scen.get("authority_policy"),
                "goal": (goal["t"] if goal else None),
                "digest": digest, "world_fp": _world_fp(scen),
                "scen": scen}


def write_compare(info, path):
    L = ["MULTI-RUN COMPARISON — only rows sharing a WORLD "
         "fingerprint are directly comparable (same world/faults/"
         "fleet; the authority POLICY surface may differ).",
         ""]
    for i in info:
        g = (f"t={i['goal']:g}" if i["goal"] is not None else "NEVER")
        L.append(f"{i['name']:40s} policy {i['policy']:11s} goal "
                 f"{g:>8s}\n{'':40s}   digest {i['digest'][:16]}  "
                 f"world {i['world_fp'][:16]}")
    L.append("")
    for a in range(len(info)):
        for b in range(a + 1, len(info)):
            x, y = info[a], info[b]
            if x["digest"] == y["digest"]:
                L.append(f"  {x['name']} == {y['name']}: identical "
                         "ledgers (same conditions AND same policy)")
            elif x["world_fp"] == y["world_fp"]:
                L.append(f"  {x['name']} vs {y['name']}: SAME WORLD, "
                         "policy the only surface — goal times are "
                         "directly comparable")
            else:
                keys = sorted(k for k in set(x["scen"]) | set(y["scen"])
                              if x["scen"].get(k) != y["scen"].get(k))
                L.append(f"  {x['name']} vs {y['name']}: conditions "
                         f"differ at {keys} — do NOT compare blindly")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--into", default=None,
                    help="put package/ dirs under DIR instead of "
                         "inside each run dir")
    args = ap.parse_args()
    info, all_ok = [], True
    for run in args.runs:
        if not os.path.exists(os.path.join(run, "scenario.json")):
            print(f"FAIL: {run} has no scenario.json — that is not a "
                  "run trace; a package describes a run, it does not "
                  "invent one")
            return 1
        pkg = (os.path.join(args.into,
                            os.path.basename(run.rstrip("/")))
               if args.into else os.path.join(run, "package"))
        ok, i = build_package(run, pkg)
        all_ok &= ok
        info.append(i)
        g = f"t={i['goal']:g}" if i["goal"] is not None else "NEVER"
        print(f"{'OK ' if ok else 'FAIL'} {run}: goal {g}  "
              f"digest {i['digest'][:12]}  -> {pkg}")
    if len(info) > 1:
        cp = os.path.join(args.into or os.path.join(
            args.runs[0].rstrip("/"), "package"), "compare.txt")
        write_compare(info, cp)
    if not all_ok:
        print("FAIL: an audit gate or a demanded frame is missing — "
              "see the gate lines in each summary.txt")
        return 1
    print(f"EXPERIMENT_PACKAGE_OK ({len(info)} runs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
