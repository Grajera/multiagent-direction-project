"""isaac/live_seam.py — §12.6 STAGE B: the isaac pixels BECOME an
agent's eyes, and the rule brains answer LIVE (DESIGN entry 24).

Stage A (isaac/isaac_observations.py) asked what the rendered frames
claim and whether the LEDGER agrees — 88/88 AGREE on the pinned arms —
and wrote REPORT-shaped CANDIDATES that were never fed to anybody.
This file feeds them, honestly, and asks the next question:

    if the agent's own camera is isaac, does a mission made of
    rule-based brains still close its loop around the pixels?

THE SEAM, as proposed in §12.6 and now measured:

  1. THE FEED IS A WITNESS, NOT A SCRIPT. Feed rows are built from the
     PARENT run's isaac frames through the SAME stage-A witness law
     (isaac_observations.derive_observation -> pixel_audit.centered_
     marker: chroma mask + the entry-21 position window + the rig's
     OWN min_px floor). cap["expect"] and px_pred NEVER enter a row —
     the claim must never contaminate the witness. A missing demanded
     frame or a moved aim REFUSES the whole run (stage-A's loud
     words, unchanged): the loop never runs on holes or lies.
  2. THE EYES ARE LIVE, THE WORLD IS STILL HEADLESS (§12.6 stage B's
     own words: headless still actuates). The feed-target agent's
     Rover spec carries isaac_eye + isaac_feed (src/agent.py, default
     OFF — every shipped digest byte-identical); its belief seeding
     and its 40 s dwell lock then answer to PIXEL VERDICTS ONLY, and
     nothing else: the feed-off control makes the agent blind even
     where the geometry is clear, which is what makes the isaac
     observation load-bearing rather than decorative. Motion, comms
     links, authority, work, energy: the shipped laws, untouched.
  3. THE CLOCK IS SIM TIME, THE LATENCY IS BOOKED IN SIM TIME. A
     capture at t lands on the eye at the first act at or after
     t_arrive = t_capture + isaac_sensor_latency_s — a scenario-
     DECLARED sim-seconds booking of render+derive cost (the knob's
     whole point: downstream decision rows move WITH the arrival,
     which the d+Δ cells measure as an exact +Δ shift of the fed
     agent's chain). The wall clock never enters the loop; the
     render+derive seconds this script measures are printed ONCE,
     labeled wall — bookkeeping, not physics.
  4. THE POSE GUARD (the two-process honesty law — the CPU and the
     GPU can never run together, so the frames were painted in a
     DIFFERENT session, from the PARENT's recorded poses). A fed
     frame may only light a belief if THIS run's own ledger says its
     agent stood at the frame's pose at that instant (max deviation
     <= TOL_POSE_M); a frame showing some other run's view is
     refused LOUDLY (LIVE_SEAM_STALE_EVIDENCE), because closed-loop
     means the agent acts on what IT saw, not on what a previous run
     saw. When the loop genuinely diverges (the next experiments will
     make agents MOVE on what they saw), the live dir's own
     isaac_manifest.json — written here, from the LIVE positions,
     including response-witness and post-decision captures the
     parent never had — is what the author's next strata-down GPU
     session renders; THEN isaac_observations scores the live dir,
     and the follow-up observation is painted from THIS run's world.
  5. EVERYTHING RIDES THE LEDGERS. Six ledgers + notes (instrument is
     forced on: the isaac_pixel_sight note names the EXACT frame —
     sha256 of its bytes — that lit each belief; notes never enter a
     digest, entry 14's law), isaac/live_feeds.jsonl (the O->D trail:
     every feed row + the act that consumed it + the decision it
     lit), and the SAME five check.py gates score the live dir UN-
     CHANGED — including DETERMINISM, which re-runs the live scenario
     from scenario.json alone (the feed rides the scenario as DATA,
     so a live run is fully replayable/seeded) and CONFIRM_LAW, which
     re-judges every isaac-driven confirm against GEOMETRY — that is
     the shipped gate that refuses a pixel which lies about the
     world (tests/test_live_seam.py: forge a positive where the
     pinned frames say blind and CONFIRM_LAW_FAILED names it).
  6. SEEDED, STAMPED, NEVER REBASELINED (§12.6.5): scenario.json
     carries a live_seam block (parent + its manifest digest + the
     latency + the eyes + self-declared forgeries + the pose-guard
     verdict). The live digest NEVER rebaselines the six shipped
     hashes; the pinned scenario/digests are untouched inputs.
     The d0 cell's equality with the parent's digest, WHEN it
     happens, is a MEASUREMENT of pixel-vs-law agreement at every
     act — not the mechanism: every row was decided live.

WHAT IS NOT CLAIMED: the scope line rides stage A UNCHANGED — every
fed frame testifies to a MANIFEST-DECLARED marker from a pose this
run actually held: TARGET-PLACED visibility. NOT object detection,
NOT classification, NOT independent discovery. And for THIS milestone
only Rover grows an isaac-eye law: the UAV's own eye stays the
headless algebra until its own milestone (live_seam REFUSES to put
isaac eyes on a brain that has no such law, so nobody can quietly
half-close a loop and call it closed).

run:  python3 -I isaac/live_seam.py out/<parent run dir>
          [--latency S]  sim-seconds render+derive booking (default 0)
          [--eyes rover_b]  agents whose pixel evidence comes from isaac
      [--cell NAME] [--out DIR]
      python3 -I isaac/live_seam.py            # gate LIVE_SEAM_CHECK_OK
forged feeds exist as a python-call-only test hook (NO CLI flag): the
forged dir self-labels it in scenario.json, and the shipped gates
then refuse to certify it — the forgery never hides.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "isaac"))

import run_mission                     # registers the brains — the
from rollout import Rollout            # entry-14 law: a digest never
import check as checkpy                # depends on which modules a
import manifest as isman               # process happened to import
import isaac_observations as iobs      # ONE witness law with stage A

TOL_POSE_M = 1e-3   # capture pose (manifest, 3 dp) vs THIS run's pose
                    # at that instant (ledger, 4 dp): rounding noise
                    # rides far under this; real divergence sits
                    # orders above it (a 2.5 m/s rover needs 0.4 ms
                    # of motion to cross a millimetre)

SCOPE = ("scope: every fed frame is isaac-rendered evidence of a "
         "MANIFEST-DECLARED marker from a pose THIS run's ledger says "
         "its agent held (pose guard) — target-placed visibility. NOT "
         "object detection, NOT classification, NOT independent "
         "discovery (stage A's scope line rides stage B unchanged). "
         "isaac_sensor_latency_s is a scenario-DECLARED sim-time "
         "booking of render+derive cost, never a wall-clock reading; "
         "the wall clock never enters the loop.")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _live_dir_name(parent: Path, cell: str) -> str:
    stem = re.sub(r"_base_\d{8}_\d{6}$", "", parent.name)
    return f"{stem}_live_{cell}"


def _refuse(msg: str) -> dict:
    print(msg)
    return {"rc": 1, "refuse": msg}


def run_live(parent: str | Path, latency_s: float = 0.0,
             eyes: tuple = ("rover_b",), cell: str | None = None,
             out: str | Path | None = None, forge: list | None = None,
             no_feed: bool = False, quiet: bool = False) -> dict:
    """ONE closed-loop live run. Returns a measured dict (rc 0 only
    with clean evidence, clean pose guard AND all five check.py gates
    green; for the gate/pytest forged cells rc reflects exactly what
    the shipped gates decided)."""
    parent = Path(parent)
    scenj = json.loads((parent / "scenario.json").read_text())
    live_scen = copy.deepcopy(scenj["scen"])
    man_path = parent / "isaac_manifest.json"
    if not man_path.exists():
        return _refuse(f"FAIL: no {man_path} — prep CPU-side first: "
                       f"python3 -I isaac/manifest.py {parent}")
    man = json.loads(man_path.read_text())
    mpos = {m["name"]: m["pos"] for m in man["markers"]}

    eyes = tuple(eyes)
    for a in eyes:
        if a not in live_scen["fleet"]:
            return _refuse(f"FAIL: eye {a!r} is not in this scenario's "
                           f"fleet {sorted(live_scen['fleet'])}")

    # ---- (1) THE FEED: derived from the PNG bytes, stage-A witness
    #      law, claim never in scope (derive_observation reads neither
    #      expect nor px_pred — that is its own docstring's law).
    t_feed0 = time.monotonic()
    feed = []
    if not no_feed:
        for cap in man["captures"]:
            if cap["agent"] not in eyes:
                continue
            o = iobs.derive_observation(man_path, cap, mpos.get(cap["site"]))
            if o["verdict"] == iobs.UNAVAIL:
                return _refuse("LIVE_SEAM_EVIDENCE_MISSING: " + o["note"])
            if o["verdict"] == iobs.PREMISE:
                return _refuse("LIVE_SEAM_REFUSED — " + o["note"])
            feed.append({
                "agent": cap["agent"],
                "t_capture": round(float(cap["t"]), 4),
                "t_arrive": round(float(cap["t"]) + float(latency_s), 4),
                "site": o["site"], "verdict": o["verdict"],
                "blob_px": o["blob_px"], "min_px": cap["min_px"],
                "source_frame": o["source_frame"],
                "frame_sha256": o["frame_sha256"],
                "capture_why": cap.get("why", "")})
    for f in (forge or ()):            # test hook ONLY (no CLI flag):
        for row in feed:               # a forged dir self-labels, and
            if (row["agent"] == f["agent"]
                    and abs(row["t_capture"] - float(f["t_capture"])) < 1e-9):
                row["verdict"] = f["verdict"]
                row["forged_verdict"] = True
    feed.sort(key=lambda r: (r["t_arrive"], r["agent"], r["site"]))
    feed_wall_s = round(time.monotonic() - t_feed0, 3)

    # ---- (2) THE LIVE SCENARIO: stamped, seeded (zero RNG — the
    #      inherited religion), the feed riding it as DATA.
    cell = cell or f"d{latency_s:g}"
    live_scen["variant"] = cell
    live_scen["instrument"] = True     # provenance notes; entry 14's
                                       # law: notes never move digest
    for a in eyes:
        sp = live_scen["fleet"][a]
        sp["isaac_eye"] = True
        sp["isaac_feed"] = [r for r in feed if r["agent"] == a]
    live_scen["isaac_sensor_latency_s"] = float(latency_s)
    live_scen["live_seam"] = {
        "stage": "12.6 stage B — brains consume isaac observations "
                 "(headless still actuates)",
        "parent": str(parent),
        "parent_manifest_digest": man.get("digest"),
        "sensor_latency_s": float(latency_s),
        "eyes": sorted(eyes),
        "feed_frames": len(feed),
        "forged": [f for f in (forge or ())] or None,
        "no_feed_control": bool(no_feed),
    }

    ro = Rollout(live_scen)
    for a in eyes:                     # REFUSE to half-close: an eye
        if not hasattr(ro.agents[a], "_isaac_advance"):
            return _refuse(
                f"FAIL: the brain for {a!r} ({type(ro.agents[a]).__name__}) "
                "has NO isaac-eye law — isaac eyes exist for the Rover "
                "only, until that brain grows its own (stage B's next "
                "steps); refusing to fake a closed loop")
        if not no_feed and not [c for c in man["captures"]
                                if c["agent"] == a]:
            return _refuse(f"FAIL: isaac painted NO captures for {a!r} — "
                           "the eye would be silently blind while the "
                           "stamp claims isaac-fed; paint the evidence "
                           "plan first (the GPU session) or run the "
                           "explicit feed-off control")
    ro.run()                           # THE LIVE RUN — every decision
                                       # row below was decided AT RUN
                                       # TIME by the shipped rule laws

    # ---- (3) THE POSE GUARD.
    posrows: dict = {}
    for r in ro.positions:
        posrows.setdefault(r["name"], []).append(r)
    stale, worst = [], -1.0
    for row in feed:
        near = min(posrows[row["agent"]],
                   key=lambda r: abs(r["t"] - row["t_capture"]))
        cap = next(c for c in man["captures"]
                   if c["agent"] == row["agent"]
                   and abs(float(c["t"]) - row["t_capture"]) < 1e-9)
        dev = max(abs(float(v) - float(cap["pose"][k]))
                  for k, v in enumerate((near["x"], near["y"], near["z"])))
        worst = max(worst, dev)
        if dev > TOL_POSE_M:
            stale.append(f"{row['agent']} t={row['t_capture']:g}: frame "
                         f"posed {cap['pose']}, THIS run stood at "
                         f"({near['x']}, {near['y']}, {near['z']}) "
                         f"— {dev:.1f} m apart")
    guard = ("FAILED (LIVE_SEAM_STALE_EVIDENCE) — a fed frame shows a "
             "pose this run never held; the loop would be reading "
             "another run's eyes" if stale
             else f"OK (max deviation {worst if worst >= 0 else 0.0:.4f} m "
                  f"over {len(feed)} fed frames)")
    live_scen["live_seam"]["pose_guard_max_dev_m"] = round(max(worst, 0.0), 6)
    live_scen["live_seam"]["pose_guard"] = guard

    # ---- (4) THE LIVE DUMP: six ledgers + notes + stamped scenario.
    live_dir = (Path(out) if out
                else parent.parent / _live_dir_name(parent, cell))
    live_dir.mkdir(parents=True, exist_ok=True)
    ro.dump(live_dir)
    with open(live_dir / "scenario.json", "w") as f:
        json.dump({"source_path": scenj.get("source_path"),
                   "scen": live_scen}, f, sort_keys=True, indent=1)

    # ---- (5) THE LIVE EVIDENCE PLAN (the capture REQUESTS the GPU
    #      session paints): same manifest law as the pinned batch,
    #      from THIS run's ledgers — live poses, live credited
    #      windows, response-witness samples where the sim reacted
    #      before the fed belief landed (the isaac-eye overlay rides
    #      manifest.build's live_eye_t law). REFUSED on a stale run:
    #      the GPU never paints a fiction.
    lm_digest = None
    if not stale:
        edits = [w["t"] for w in ro.world_edits]
        live_eye_t = {a: {"edit_t": min(edits) if edits else None}
                      for a in eyes}
        lm = isman.build(live_dir, live_eye_t=live_eye_t)
        (live_dir / "isaac_manifest.json").write_text(json.dumps(lm, indent=1))
        lm_digest = lm["digest"]

    # ---- (6) THE FIVE GATES, UNCHANGED, scored on the live dir.
    gates_ok, gate_lines = checkpy.score(live_dir, quiet=True)

    # ---- (7) THE O->D TRAIL (machine-readable beside the ledgers).
    tempo = {a: float(live_scen["fleet"][a].get("tempo_s", 1.0))
             for a in eyes}
    (live_dir / "isaac").mkdir(exist_ok=True)
    side = []
    for r in feed:
        k = math.ceil((r["t_arrive"] - 1e-9) / tempo[r["agent"]])
        side.append({"kind": "feed", **r,
                     "consumed_act_t": round(max(k * tempo[r["agent"]],
                                                 tempo[r["agent"]]), 4)})
    chain = []
    for a in eyes:
        for d in ro.decisions:
            if d["agent"] != a:
                continue
            if d["klass"] == "local_distinction" and \
                    (d["chosen"].startswith("saw:")
                     or d["chosen"].startswith("confirmed:")):
                site = d["chosen"].split(":", 1)[1]
                if d["chosen"].startswith("saw:"):
                    src = [r for r in feed if r["agent"] == a
                           and r["site"] == site and r["verdict"] == "detected"
                           and r["t_arrive"] <= d["t"] + 1e-9]
                    r = src[-1] if src else None
                    chain.append({"kind": "decision", "t": d["t"],
                                  "agent": a, "chosen": d["chosen"],
                                  "lit_by_frame": (r["source_frame"]
                                                  if r else None),
                                  "lit_by_sha256": (r["frame_sha256"]
                                                   if r else None),
                                  "lit_by_capture_t": (r["t_capture"]
                                                       if r else None)})
                else:                                   # confirmed: the
                    win = [r for r in feed if r["agent"] == a  # dwell's
                           and r["site"] == site            # credited
                           and d["t"] - 40.0 - 1e-9 <= r["t_capture"]
                           <= d["t"] + 1e-9]               # window
                    chain.append({"kind": "decision", "t": d["t"],
                                  "agent": a, "chosen": d["chosen"],
                                  "window_frames": [r["source_frame"]
                                                    for r in win],
                                  "window_sha256s": [r["frame_sha256"][:12]
                                                     for r in win]})
    for e in ro.net.ledger:
        if e.get("ev") == "send" and e.get("kind") == "REPORT" \
                and (e.get("frm") in eyes or e["payload"].get("relays")):
            chain.append({"kind": "report_sent", "t": e["t_sent"],
                          "agent": e["frm"], "to": e["to"], "mid": e["mid"],
                          "note": e["payload"].get("note"),
                          "site": e["payload"].get("site"),
                          "relays": e["payload"].get("relays"),
                          "bytes": e["bytes"]})
        if e.get("ev") == "deliver" and e.get("kind") == "REPORT":
            chain.append({"kind": "report_delivered", "t": e["t"],
                          "agent": e["to"], "frm": e["frm"], "mid": e["mid"],
                          "note": e["payload"].get("note"),
                          "latency_s": round(e["t"] - e["t_sent"], 3),
                          "cited_by": sorted(
                              d2["agent"] + " " + d2["chosen"]
                              for d2 in ro.decisions
                              if e["mid"] in (d2["enabled_by"] or []))})
    for d in ro.decisions:
        if d["klass"] in ("confirm_accept", "mission_goal"):
            chain.append({"kind": "mission_state", "t": d["t"],
                          "agent": d["agent"], "chosen": d["chosen"],
                          "cites": d["enabled_by"]})
    for w in ro.world_edits:
        chain.append({"kind": "world_edit", "t": w["t"], "agent": w["agent"],
                      "site": w["site"], "kind_": w["kind"],
                      "boxes_removed": len(w["boxes"])})
    for c in chain:
        side.append(c)
    (live_dir / "isaac" / "live_feeds.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in side) + "\n")

    digest = ro.digest()
    parent_digest = checkpy.digest_from_rows(checkpy.load_run(parent))
    res = {"rc": 0 if (gates_ok and not stale) else 1,
           "dir": str(live_dir), "digest": digest,
           "parent_digest": parent_digest, "digest_equals_parent":
           digest == parent_digest,
           "gates_ok": gates_ok, "gate_lines": gate_lines,
           "pose_max_m": round(max(worst, 0.0), 6), "stale": stale,
           "guard": guard, "feed_n": len(feed),
           "manifest_digest": lm_digest, "chain": chain, "feed": feed,
           "feed_wall_s": feed_wall_s}

    if not quiet:
        print(f"# §12.6 STAGE B live seam — parent {parent}  cell {cell}"
              f"  eyes {sorted(eyes)}  sensor Δ {latency_s:g} s (SIM "
              "seconds, scenario-declared booking)")
        n_v = {}
        for r in feed:
            n_v[r["verdict"]] = n_v.get(r["verdict"], 0) + 1
        print(f"  feed: {len(feed)} isaac rows derived from PNG bytes "
              f"(stage-A witness law) " +
              "  ".join(f"{k} {v}" for k, v in sorted(n_v.items())) +
              f"   [wall {feed_wall_s} s to read+hash+score the frames"
              " — bookkeeping ONLY, never sim time]")
        if feed:
            print(f"  pose guard: {guard}")
        else:
            print("  pose guard: n/a (feed-off control: no frames fed)")
        print("  THE CHAIN (observation -> decision -> action -> sim state):")
        for c in chain:
            if c["kind"] == "decision":
                if c["chosen"].startswith("saw:"):
                    print(f"    t={c['t']:7.2f}  OBS {c['lit_by_capture_t']} "
                          f"-> {c['agent']} {c['chosen']}  "
                          f"(frame {Path(c['lit_by_frame']).name if c['lit_by_frame'] else '?'}"
                          f" sha {str(c['lit_by_sha256'])[:12]})")
                else:
                    print(f"    t={c['t']:7.2f}  {c['agent']} "
                          f"{c['chosen']}  (isaac-eye lock window: "
                          f"{len(c['window_frames'])} fed frames: "
                          f"{', '.join(s for s in c['window_sha256s'])})")
            elif c["kind"] == "report_sent":
                print(f"    t={c['t']:7.2f}  ACTION {c['agent']} REPORT "
                      f"{c['note']} {c['site']} -> {c['to']} mid {c['mid']} "
                      f"({c['bytes']} B — the comms law bills it)")
            elif c["kind"] == "report_delivered":
                print(f"    t={c['t']:7.2f}  {c['frm']} {c['note']} "
                      f"delivered to {c['agent']} mid {c['mid']} "
                      f"(measured latency +{c['latency_s']} s)"
                      + (f" — cited by {'; '.join(c['cited_by'])}"
                         if c["cited_by"] else " — never cited"))
            elif c["kind"] == "mission_state":
                print(f"    t={c['t']:7.2f}  SIM STATE {c['agent']} "
                      f"{c['chosen']}"
                      + (f" (cites {','.join(c['cites'])})" if c["cites"] else ""))
            elif c["kind"] == "world_edit":
                print(f"    t={c['t']:7.2f}  SIM STATE world_edit "
                      f"{c['agent']} {c['kind_']} {c['site']} "
                      f"({c['boxes_removed']} boxes removed)")
        for ln in gate_lines:
            print(f"  {ln}")
        print(f"  digest     live {digest[:16]}…   parent "
              f"{parent_digest[:16]}…   "
              + ("EQUAL — the isaac-fed live run re-digests the pinned "
                 "arm BYTE-EXACTLY: a MEASUREMENT that pixel witness and "
                 "law agreed at EVERY act (88/88, entry 22), NOT a "
                 "mechanism — every row was decided at run time"
                 if res["digest_equals_parent"] else
                 "differs (the fed chain moved the decision timeline — "
                 "and only it)"))
        print(f"  live manifest : "
              + (f"digest {lm_digest[:16]}… -> the GPU session paints "
                 "the LIVE poses (response-witness + post-decision "
                 "captures the parent never had)" if lm_digest else
                 "REFUSED (stale evidence — the GPU never paints a "
                 "fiction)"))
        print(f"  {SCOPE}")
        if stale:
            print("LIVE_SEAM_STALE_EVIDENCE — refused; the frames shown "
                  "are NOT this run's views:")
            for s in stale:
                print(f"    {s}")
            print("  next: re-render from THIS run's poses (the live "
                  "capture plan above names them) — never feed yesterday's "
                  "eyes and call the loop closed")
        elif not gates_ok:
            print("LIVE_SEAM_GATE_FAIL — the shipped gates refused this "
                  "run (the forged-pixel control path; the dir self-"
                  "labels its forgery in scenario.json)")
        else:
            print(f"LIVE_SEAM_OK ({len(feed)} isaac observations fed; "
                  f"guard {res['pose_max_m']:.4f} m; five gates green; "
                  f"O->D trail isaac/live_feeds.jsonl) -> {live_dir}")
            print("  next (GPU, strata-down, author-run): "
                  f"python3 -I isaac/live_seam.py {parent} --latency "
                  f"{latency_s:g}   # rebuild this dir byte-identically, then")
            print(f"    tmux kill-session -t strata && ./isaac/offline_batch"
                  f".sh --only {Path(live_dir).name} && tmux new -s strata "
                  f"-d ~/Strata/run-iq3_s.sh")
            print(f"  then (CPU): python3 -I isaac/isaac_observations.py "
                  f"{live_dir}   # the follow-up observation, in isaac "
                  "pixels, scored by the stage-A witness")
    return res


# ------------------------------------------------------------- self-check
# CPU-only, synthetic frames + a synthetic two-node stage (a Rover whose
# eye is the feed + a scripted director), the SAME five gates scoring
# every cell. Every seam law gets teeth: feed arrival drives the belief
# clock; Δ shifts the whole fed chain EXACTLY; the feed-off control is
# blind; missing frames / moved aims / stale poses REFUSE; eyes on a
# brain without the law REFUSE; a forged feed moves the decision (the
# chain is content-reactive); the double-run is byte-identical; check.
# py's UNCHANGED gates certify a clean live run.

def _self_check() -> int:
    import tempfile
    from PIL import Image
    ok = []

    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    CAM = {"focal_mm": 8.0, "res_x": 64, "apw_mm": 20.955,
           "min_px": 2.0, "marker_size_m": 1.2}
    # specs mirror the shipped rover_b/uav/c2 shapes (same keys the
    # brains read); the UAV's lens is deliberately WIDE (focal 4 at
    # 300 m -> 1.5 px < its own floor 2 -> pixel-blind): the relay
    # leg is law-driven, only the fed rover's eyes are isaac, so the
    # cells can prove WHICH legs moved the timeline. The rover parks
    # ON the marker (sensor (0,0,2), marker (0,0,0.6), 20.9 px >= 2):
    # the shipped dwell geometry resolves, the wheels never move, so
    # the pose guard rides clean and the only divergence between
    # cells is the decision timeline.
    MINI = {"scenario": "mini_live", "variant": "base",
            "mission_s": 80.0, "dt_s": 0.1, "world": {"empty": True},
            "authority": {"assignment": "c2", "confirm_accept": "c2",
                          "discrimination": "agent", "mission_goal": "c2",
                          "route": "agent", "work_action": "c2"},
            "authority_grants": [],
            "sites": [{"name": "crash_x", "kind": "crash",
                       "pos": [0.0, 0.0]}],
            "faults": [],
            "fleet": {
                "c2": {"kind": "c2", "pos": [0.0, 300.0], "tempo_s": 10,
                       "goal": "locate_and_confirm_x", "answer_timeout_s": 20,
                       "radio": {"bitrate_bps": 4800, "latency_s": 0.5,
                                 "r_m": 1500},
                       "uplink": {"to": "uav", "bitrate_bps": 4800,
                                  "latency_s": 0.5, "r_m": 1500}},
                "uav": {"kind": "uav", "start": [0.0, 300.0], "z_m": 6.0,
                        "tempo_s": 2, "speed_m_s": 0.0,   # pinned relay
                        "move_mode": "hover",             # leg: it never
                        # approaches, so its 1.5-px view of the site
                        # stays blind and every uav row is ORDER +
                        # COMMS law, not eyes
                        "max_fix_age_s": 30, "answer_timeout_s": 20,
                        "battery_wh": 240, "lock_secs": 40,
                        "lock_law": "continuous",
                        "camera": {"focal_mm": 4.0, "res_x": 64,
                                   "apw_mm": 20.955, "min_px": 2.0,
                                   "marker_size_m": 1.2},
                        "draw_w": {"drive": 90, "hover": 140, "idle": 20,
                                   "tx_wh_per_msg": 0.05},
                        "radio": {"bitrate_bps": 9600, "hello_s": 10,
                                  "latency_s": 0.2, "r_m": 1500}},
                "rover": {"kind": "rover", "start": [0.0, 0.0], "z_m": 2.0,
                          "tempo_s": 1.0, "speed_m_s": 2.5, "camera": dict(CAM),
                          "roe": 2, "lock_secs": 40, "lock_law": "continuous",
                          "battery_wh": 600,
                          "draw_w": {"idle": 15, "drive": 120,
                                     "tx_wh_per_msg": 0.02},
                          "radio": {"bitrate_bps": 9600, "hello_s": 10,
                                    "latency_s": 0.2, "r_m": 1500}}}}
    # (no target_site on c2 -> no ORDER leg this stage; the chain that
    # matters here is pixels -> belief -> report -> relay -> goal)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        yc = td / "mini.yaml"
        # (the yaml is only read by isaac/manifest.build for sites/rigs/
        #  stage paths — write it honestly with the real cache paths)
        from world import World as _W
        yc.write_text(
            "world:\n"
            f"  terrain_heights_npy: {_W.__init__.__defaults__[0]}\n"
            f"  geom_npz: {_W.__init__.__defaults__[1]}\n"
            "  bounds_m: [-500, -500, 500, 500]\n"
            "fleet:\n"
            "  rover:\n"
            "    start: [0.0, 0.0]\n"
            "    camera: {focal_mm: 8.0, res_x: 64, apw_mm: 20.955, "
            "min_px: 2.0, marker_size_m: 1.2}\n"
            "sites:\n"
            "  - name: crash_x\n    kind: crash\n    pos: [0.0, 0.0]\n")

        def make_parent(name, cred_side=7, cred_names=None,
                        aim_at=(0.0, 0.0, 0.6)):
            par = td / "out" / name
            par.mkdir(parents=True)
            ro = Rollout(copy.deepcopy(MINI)).run()
            ro.dump(par)
            (par / "scenario.json").write_text(json.dumps(
                {"source_path": str(yc), "scen": copy.deepcopy(MINI)},
                sort_keys=True, indent=1))
            fr = par / "isaac" / "frames" / "rover"
            fr.mkdir(parents=True)
            marker = [0.0, 0.0, 0.6]

            def paint(t, side):
                im = Image.new("RGB", (64, 64), (90, 120, 140))
                if side > 0:
                    px = im.load()
                    for yy in range(32 - side // 2, 32 + side // 2 + 1):
                        for xx in range(32 - side // 2, 32 + side // 2 + 1):
                            px[xx, yy] = (240, 40, 30)
                im.save(fr / isman.frame_name("crash_x", t))

            caps = []
            for t, exp in [(5.0, "not_resolvable"), (10.0, "not_resolvable"),
                           (15.0, "not_resolvable"), (30.0, "resolvable"),
                           (40.0, "resolvable"), (50.0, "resolvable"),
                           (60.0, "resolvable"), (70.0, "resolvable")]:
                side = cred_side if exp == "resolvable" else 0
                paint(t, side)
                fname = cred_names.get(t) if cred_names else None
                if fname is None:
                    fname = isman.frame_name("crash_x", t)
                caps.append({"agent": "rover", "t": t, "site": "crash_x",
                             "pose": [0.0, 0.0, 2.0], "yaw_deg": 0.0,
                             "aim_at": list(aim_at), "dist_m": 1.4,
                             "px_pred": 20.9, "min_px": 2.0, "expect": exp,
                             "why": "gate control" if exp == "not_resolvable"
                             else "gate credited", "frame": fname})
            (par / "isaac_manifest.json").write_text(json.dumps({
                "digest": "gate", "out_dir": str(par),
                "world": {"usd": str(td / "stage.usd"), "bounds_m":
                          [-500, -500, 500, 500]},
                "marker_material": {"color01": [0.85, 0.12, 0.10],
                                    "emissive": 6.0},
                "markers": [{"name": "crash_x", "pos": marker, "size_m": 1.2}],
                "occluders": [], "edits": [],
                "agents": {"rover": {"rig": dict(CAM)}},
                "poses": {}, "captures": caps}))
            (td / "stage.usd").write_text("existence only — the gate "
                                          "never renders")
            return par

        par = make_parent("mini_parent")

        def decs(d, **kw):
            rows = [json.loads(l) for l in
                    (Path(d) / "decisions.jsonl").read_text().splitlines()
                    if l.strip()]
            for k, v in kw.items():
                rows = [r for r in rows if r[k] == v]
            return rows

        # (1) honest run, Δ=0: the belief fires at the first credited
        # frame's ARRIVAL (t=30), never earlier (controls at 5/10/15
        # say blind — the eye says blind); dwell 40 s -> confirm 70;
        # provenance note names the exact PNG bytes; all five gates
        # green UNCHANGED.
        r0 = run_live(par, 0.0, ("rover",), cell="gate_d0",
                      out=td / "live_d0", quiet=True)
        say(r0["rc"] == 0 and r0["gates_ok"],
            "honest isaac-fed live run: exit 0, check.py's FIVE gates "
            "UNCHANGED certify the live dir (DETERMINISM replays it from "
            "scenario.json alone — the feed is scenario DATA)")
        saw = [d for d in decs(r0["dir"], klass="local_distinction")
               if d["chosen"].startswith("saw:")]
        cf = [d for d in decs(r0["dir"], klass="local_distinction")
              if d["chosen"].startswith("confirmed:")]
        say(len(saw) == 1 and saw[0]["t"] == 30.0,
            "belief lights at the FIRST positive frame's arrival (t=30), "
            "not at the clear geometry (headless saw would be t=1): the "
            "isaac pixels are the eyes (parents headless vs live isaac "
            "digests DIFFER — no replay)")
        say(len(cf) == 1 and cf[0]["t"] == 70.0,
            "the 40 s dwell ran from the PIXEL lock: 30 + 40 -> CONFIRMED "
            "at t=70; the law itself untouched (CONFIRM_LAW green)")
        sends = [e for e in r0["chain"] if e["kind"] == "report_sent"]
        say(any(s["t"] == 30.0 and s["note"] == "contact" for s in sends),
            "the contact REPORT rides the SAME act as the isaac sight — "
            "the shipped provenance law survived the seam; it then rides "
            "the comms net (measured deliver latency, cited_by rows)")
        notes = [json.loads(l) for l in
                 (Path(r0["dir"]) / "notes.jsonl").read_text().splitlines()
                 if l.strip()]
        pn = [n for n in notes if n["rule"] == "rover.isaac_pixel_sight"]
        sha_cred = _sha(par / "isaac" / "frames" / "rover" /
                        isman.frame_name("crash_x", 30.0))
        say(len(pn) == 1 and pn[0]["frame_sha256"] == sha_cred
            and pn[0]["blob_px"] == 7,
            "the isaac_pixel_sight note names the EXACT fed frame: its "
            "sha256 is the sha of the real PNG bytes the feed derived from")
        lf = [json.loads(l) for l in
              (Path(r0["dir"]) / "isaac" / "live_feeds.jsonl").read_text()
              .splitlines() if l.strip()]
        say(any(x["kind"] == "feed" for x in lf)
            and any(x["kind"] == "decision" for x in lf),
            "isaac/live_feeds.jsonl carries the O->D trail: every fed row "
            "+ the act that consumed it + the decision it lit")
        say(r0["manifest_digest"] is not None
            and (Path(r0["dir"]) / "isaac_manifest.json").exists(),
            "the live dir writes its OWN isaac capture plan (LIVE poses — "
            "the capture requests the GPU session paints next)")

        # (2) the d+Δ cell: the fed chain shifts EXACTLY +9 s; the
        # un-fed legs do not move (what is reactive vs what is law).
        r9 = run_live(par, 9.0, ("rover",), cell="gate_d9",
                      out=td / "live_d9", quiet=True)
        saw9 = [d for d in decs(r9["dir"], klass="local_distinction")
                if d["chosen"].startswith("saw:")]
        cf9 = [d for d in decs(r9["dir"], klass="local_distinction")
               if d["chosen"].startswith("confirmed:")]
        say(len(saw9) == 1 and saw9[0]["t"] == 39.0
            and len(cf9) == 1 and cf9[0]["t"] == 79.0,
            "sensor Δ=+9 s (scenario-DECLARED sim seconds): sight 30->39, "
            "confirm 70->79 — the SIM timeline moves with the observation's "
            "ARRIVAL, and it is SIM time, not the wall clock, that rode it")

        # (3) the feed-OFF control: same eyes, no pixels -> blind even
        # where geometry is clear.
        rf = run_live(par, 0.0, ("rover",), cell="gate_off", no_feed=True,
                      out=td / "live_off", quiet=True)
        say(rf["rc"] == 0
            and not [d for d in decs(rf["dir"], klass="local_distinction")],
            "feed-off control: isaac eyes ON, no feed -> ZERO "
            "local_distinction rows for the fed agent — blind even where "
            "the geometry is clear; the isaac observation is LOAD-BEARING")

        # (4) below_min_px: insufficient evidence lights NOTHING.
        par4 = make_parent("mini_parent_below", cred_side=1)
        r4 = run_live(par4, 0.0, ("rover",), cell="gate_below",
                      out=td / "live_below", quiet=True)
        say(not [d for d in decs(r4["dir"], klass="local_distinction")],
            "a fed row of below_min_px (1 px < rig floor 2) is INSUFFICIENT "
            "image evidence and lights nothing (entry 22's honest "
            "category rides the eye)")

        # (5,6) evidence holes and moved aims REFUSE the whole run.
        par5 = make_parent("mini_parent_hole",
                           cred_names={30.0: "nope.png"})
        r5 = run_live(par5, 0.0, ("rover",), cell="gate_hole",
                      out=td / "live_hole", quiet=True)
        say(r5["rc"] == 1 and "LIVE_SEAM_EVIDENCE_MISSING" in r5["refuse"]
            and "nope.png" in r5["refuse"],
            "a demanded frame never painted -> REFUSED, NAMED, nothing runs")
        par6 = make_parent("mini_parent_moved", aim_at=(0.0, 0.0, 99.0))
        r6 = run_live(par6, 0.0, ("rover",), cell="gate_moved",
                      out=td / "live_moved", quiet=True)
        say(r6["rc"] == 1 and "AUDIT PREMISE MOVED" in r6["refuse"],
            "an aim that drifted from the declared marker -> the same loud "
            "stage-A words, re-derive never retune")

        # (7) the pose guard: a frame that shows some OTHER view.
        par7 = make_parent("mini_parent_stale")
        man7 = json.loads((par7 / "isaac_manifest.json").read_text())
        for c in man7["captures"]:
            if c["expect"] == "resolvable":
                c["pose"] = [80.0, 0.0, 2.0]
        (par7 / "isaac_manifest.json").write_text(json.dumps(man7))
        r7 = run_live(par7, 0.0, ("rover",), cell="gate_stale",
                      out=td / "live_stale", quiet=True)
        say(r7["rc"] == 1 and r7["stale"]
            and "LIVE_SEAM_STALE_EVIDENCE" in json.dumps(
                json.loads((Path(r7["dir"]) / "scenario.json").read_text())
                ["scen"]["live_seam"]["pose_guard"])
            and not (Path(r7["dir"]) / "isaac_manifest.json").exists(),
            "pose guard: a fed frame posed 80 m off this run's stance -> "
            "LIVE_SEAM_STALE_EVIDENCE: the dir is written, marked FAILED "
            "in its own stamp, and its GPU capture plan is REFUSED — the "
            "loop never reads yesterday's eyes")

        # (8) eyes on a brain WITHOUT the law: refused (no half-closed
        # loops — the UAV's isaac eye is a future milestone, not a
        # quiet default).
        r8 = run_live(par, 0.0, ("uav",), cell="gate_nolaw",
                      out=td / "live_nolaw", quiet=True)
        say(r8["rc"] == 1 and "NO isaac-eye law" in r8["refuse"],
            "isaac eyes REFUSE to attach to a brain without the law — "
            "scope honesty: only Rover carries isaac eyes for this "
            "milestone; the UAV grows its own as its own milestone")

        # (9) forged feed: content-reactivity — the brain believes what
        # the (lying) pixels say; the dir self-labels the forgery.
        rfg = run_live(par, 0.0, ("rover",), cell="gate_forged",
                       out=td / "live_forged",
                       forge=[{"agent": "rover", "t_capture": 5.0,
                               "verdict": "detected"}], quiet=True)
        sawf = [d for d in decs(rfg["dir"], klass="local_distinction")
                if d["chosen"].startswith("saw:")]
        lbl = json.loads((Path(rfg["dir"]) / "scenario.json").read_text())["scen"]["live_seam"]
        say(len(sawf) == 1 and sawf[0]["t"] == 5.0
            and lbl["forged"],
            "a forged positive at t=5 (the real frame is BLIND) -> belief "
            "at 5.0: the loop is CONTENT-reactive, not scripted — and the "
            "run self-labels its forgery (the shipped gates catch forgeries "
            "that CONTRADICT GEOMETRY on the real arms: pytest)")

        # (10) determinism: the whole live family is replayable — two
        # runs byte-identical (ledgers, notes, scenario, manifest,
        # trail).
        r0b = run_live(par, 0.0, ("rover",), cell="gate_d0",
                       out=td / "live_d0b", quiet=True)
        files = ["decisions.jsonl", "comms.jsonl", "positions.jsonl",
                 "energy.jsonl", "shutdowns.jsonl", "world_edits.jsonl",
                 "notes.jsonl", "scenario.json", "isaac/live_feeds.jsonl"]
        say(all((Path(r0["dir"]) / f).read_bytes()
                == (Path(r0b["dir"]) / f).read_bytes() for f in files)
            and r0["manifest_digest"] == r0b["manifest_digest"],
            "double live run byte-identical across ALL artifacts (the "
            "capture plan by digest — it names its own dir) — the closed "
            "loop is deterministic like the rest of the project (zero "
            "RNG; the feed is seeded scenario data, and check.py's "
            "DETERMINISM gate re-ran each live dir from it alone)")

    print(f"LIVE_SEAM_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] not in ("-",) and not str(
            sys.argv[1]).startswith("-"):
        ap = argparse.ArgumentParser(
            description="§12.6 stage B: run the parent scenario LIVE with "
                        "isaac-rendered observations feeding the named "
                        "agents' eyes (CPU-side; the GPU session renders "
                        "the live capture plan afterwards)")
        ap.add_argument("parent", help="out dir of the PINNED parent run")
        ap.add_argument("--latency", type=float, default=0.0,
                        help="scenario-DECLARED sim seconds booked for "
                             "isaac render+derive (default 0; the wall "
                             "clock never enters the loop)")
        ap.add_argument("--eyes", default="rover_b",
                        help="csv of agents whose PIXEL EVIDENCE comes "
                             "from isaac frames (must be brains with an "
                             "isaac-eye law)")
        ap.add_argument("--cell", default=None, help="live family label")
        ap.add_argument("--out", default=None)
        a = ap.parse_args()
        sys.exit(run_live(a.parent, latency_s=a.latency,
                          eyes=tuple(x.strip() for x in a.eyes.split(",")
                                     if x.strip()),
                          cell=a.cell, out=a.out)["rc"])
    sys.exit(_self_check())
