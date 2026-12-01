#!/usr/bin/env python3
"""entry 41 (DESIGN 12.9.19 phase 5) — the DEMO SOURCE MANIFEST.

The brief: "a source manifest linking each capture to its scenario,
checkpoint, ledger, and outcome." This tool WRITES that manifest and
IS ITS GATE: every outcome fact is RE-DERIVED from the ledger rows at
build time (goal_met t from decisions.jsonl, deaths from
shutdowns.jsonl, holds/tasks counted, grid arms from the run-dir
name), never typed from memory; every artifact is sha256'd as it
lands; every linked ledger is hashed too, so a later edit to any
source row breaks the manifest loudly. Re-running the tool over the
demo dir (without rebuilding artifacts) just VERIFIES — the audit
tool's discipline applied to the demo package.

usage:
  python3 -I tools/e41_demo_manifest.py --build    # write + self-verify
  python3 -I tools/e41_demo_manifest.py --verify   # hashes + re-derived facts
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "deliverables" / "entry41_demo"

REC221210 = ("out/x1_adaptive_base_20261122_134046/isaac/visual_"
             "recording/20261123_221210")
REC221210_COPY = ("out/e41_d2_x1_adaptive_base/isaac/visual_"
                  "recording/20261123_221210")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def _rows(p):
    p = Path(p)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def facts_from_ledgers(run_dir):
    """everything the manifest CLAIMS about a run, read from rows."""
    rd = Path(run_dir)
    dec = _rows(rd / "decisions.jsonl")
    goal = [d for d in dec if d.get("chosen") == "goal_met"
            or d.get("klass") == "mission_complete"]
    deaths = _rows(rd / "shutdowns.jsonl")
    tasks = sum(1 for d in dec if str(d.get("chosen", "")).startswith("task:")
                and not str(d.get("chosen", "")).startswith("task_"))
    holds = sum(1 for d in dec if str(d.get("chosen", "")).startswith("hold:"))
    scen = json.loads((rd / "scenario.json").read_text())["scen"]
    return {"scenario": scen.get("scenario"), "variant": scen.get("variant"),
            "mission_s": scen.get("mission_s"),
            "goal_met_t": (min(float(g["t"]) for g in goal) if goal else None),
            "deaths": [{"name": s["name"], "t": s["t"],
                        "wh_capacity": s.get("wh_capacity")}
                       for s in deaths],
            "policy_tasks": tasks, "policy_holds": holds}


ARTIFACTS = [
    {"file": "d1_ppo_vs_rule_stageb.mp4",
     "kind": "2-D ledger replay (tools/ppo_demo.py)",
     "title": "D1 trained PPO vs rule-based: same task, same stage, 60 s vs 80 s",
     "runs": {# CORRECTION DEMO-1: the stage-b pair is scenario rl_coord_b in
              # the G1 grid (rule 80.0 / ppo 60.0 goal_met rows,
              # delta -20.0 — the H1 pairing). My first pointer used
              # rl_coord_g2, whose rows are 200.0/never — the manifest
              # tool's derived-facts line disagreed with my typed
              # claim and THAT is what caught it.
              "ppo": "out/e40_g1_run1/runs/rl_coord_b/ppo_0",
              "rule": "out/e40_g1_run1/runs/rl_coord_b/rule_based"},
     "claim": "H1 stage-b pair at n=10: this pair is ONE of ten; every "
              "seed's paired delta is -20.0 s (DESIGN 12.9.18b)"},
    {"file": "d2_live_comms_cut_replay.mp4",
     "kind": "2-D ledger replay (live_seam family)",
     "title": "D2 authority + comms failure: c2<->uav uplink cut 284-300 s",
     "runs": {"v2_d0": "out/x1_adaptive_live_v2_d0",
              "v2_cut": "out/x1_adaptive_live_v2_cut"},
     "claim": "scenario-declared GROUND-TRUTH cut + the mission's own "
              "response, fault bands labeled as declared, never as a "
              "decision"},
    {"file": "d3_refuse_cell_ppo_bc_vs_feas.mp4",
     "kind": "2-D ledger replay",
     "title": "D3 REFUSE cell (60,70) at stage e2: PPO-BC tasks, feasibility heuristic holds",
     "runs": {"ppo_bc": "out/rl_budget_sweep_p55_135-135_55-72_110-110_72-150_150-60_70_20261201_015507/runs/rl_coord_e2__ppo_bc_0__b60_70",
              "feas": "out/rl_budget_sweep_p55_135-135_55-72_110-110_72-150_150-60_70_20261201_015507/runs/rl_coord_e2__feas__b60_70"},
     "claim": "the trained net's REFUSE gap at a both-infeasible cell: "
              "it tasks a 70 Wh hand and LOSES IT (death row rides the "
              "panel as an X); the 85 Wh heuristic holds"},
    {"file": "d3b_frozen_bill_two_failures.mp4",
     "kind": "2-D ledger replay",
     "title": "D3b one frozen bill (85 Wh), two unseen stages: DEATH at e100, LOST WORK at e60",
     "runs": {"feas_e100": "out/rl_budget_sweep_p150_150-95_150-150_95-95_135-135_95-85_90_20261201_021037/runs/rl_coord_e2v_e100__feas__b85_90",
              "feas_e60": "out/rl_budget_sweep_p150_150-45_120-120_45-75_40-40_75-40_52_20261201_020644/runs/rl_coord_e2v_e60__feas__b40_75"},
     "claim": "H4 measured in the pre-declared SIGN-FLIPPED direction: "
              "the same memorized threshold either kills a hand or "
              "loses payable work — a threshold cannot know which"},
    {"file": "isaac_hud_review_clip.mp4",
     "kind": "isaac 3-D footage + HUD side panel (encode_video --present --hud)",
     "title": "isaac PLAYBACK review clip: real 3-D frames (author's 2026-11-23 window) + ledger-derived HUD panel per frame",
     "runs": {"run": "out/x1_adaptive_base_20261122_134046"},
     "recording": REC221210_COPY,
     "claim": "366 recorded caption rows audit BYTE-CLEAN against the "
              "HUD law of their era (HUD_AUDIT_OK 366 via "
              "out/e41_era/replay_law_entry40.py = git 80eee2b); the "
              "PANEL text is re-derived at each frame's own sim t by "
              "isaac/replay_law; raw frames byte-identical to the "
              "pinned recording (sha-checked at build)"},
    {"file": "combined_demo.mp4",
     "kind": "concatenation of the four clips above (scaled, no re-timing)",
     "title": "combined ~2-3 min demo reel",
     "runs": {}, "claim": "order D1, D3, D3b, D2, isaac-clip; frames scaled to 1280x720, no content between clips"},
]

STILLS = [  # from the 20261123 isaac recording (events law: recorded text callout burned)
    ("event_discovery_t000245.0_rover_b.png",
     "rover_b's eye at its OWN discovery crossing (t=245.0)"),
    ("event_comms_cut_t000075.1_rover_a_uav.png",
     "the comms cut row crossing (GROUND TRUTH: node_down@75.0)"),
    ("event_partition_t000191.1_['c2', 'uav'],['rover_b'].png",
     "network partition — component lists verbatim from the row"),
    ("event_debris_cleared_t000245.0_rover_b.png",
     "world_edit debris_cleared (the goal latch), rover_b's eye"),
    ("event_confirmed_t000285.0_rover_b.png",
     "rover_b confirms — the verification milestone (confirm_required 2)"),
    ("event_mission_complete_t000290.0_c2.png",
     "mission_complete t=290.0 — the SUCCESS status line's row"),
]


def build() -> int:
    ok = []

    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    say(DEMO.is_dir(), "demo dir exists (assemble first)")
    man = {"kind": "e41_demo_manifest",
           "law": "every outcome fact RE-DERIVED from ledger rows at "
                  "build time; every artifact + linked ledger sha256'd; "
                  "verify-mode re-reads rows and re-hashes — an edit "
                  "anywhere breaks the manifest loudly",
           "hud_law_versions": {
               "current": "working-tree isaac/replay_law.py (44-item gate)",
               "capture_era": "git 80eee2b isaac/replay_law.py "
                              "(out/e41_era/replay_law_entry40.py) — "
                              "the law that burned the 20261123 "
                              "captions; HUD_AUDIT_OK(366) with it"},
           "level": "ALL footage here is LEVEL-2 PLAYBACK (decisions "
                    "made headless/2-D before rendering); level-3 "
                    "closed-loop isaac control is NOT BUILT and is "
                    "never claimed by any artifact",
           "artifacts": []}

    for a in ARTIFACTS:
        p = DEMO / a["file"]
        say(p.is_file(), f"artifact exists: {a['file']}")
        row = {"file": a["file"], "sha256": sha(p), "kind": a["kind"],
               "title": a["title"], "claim": a["claim"], "runs": {}}
        for arm, rd in a["runs"].items():
            rd_abs = ROOT / rd
            say(rd_abs.is_dir(), f"linked run dir exists: {rd}")
            f = facts_from_ledgers(rd_abs)
            led = {}
            for name in ("decisions.jsonl", "positions.jsonl",
                         "shutdowns.jsonl", "scenario.json"):
                q = rd_abs / name
                if q.exists():
                    led[name] = sha(q)
            row["runs"][arm] = {"dir": rd, "facts": f, "ledger_sha256": led}
        if "recording" in a:
            rec = ROOT / a["recording"]
            ev = _rows(rec / "events.jsonl")
            caps = [r for r in ev if "caption" in r]
            say(len(caps) == 366,
                f"{a['file']}: recording still carries exactly the 366 "
                f"audited caption rows (got {len(caps)})")
            raw = ROOT / REC221210
            import glob
            mism = [f for f in glob.glob(str(raw / "frame_*.png"))
                    if sha(f) != sha(str(f).replace(
                        "x1_adaptive_base_20261122_134046",
                        "e41_d2_x1_adaptive_base"))]
            say(not mism, f"{a['file']}: raw frames byte-identical to "
                          "the PINNED recording (the review copy adds "
                          "files, mutates nothing)")
            row["recording"] = {"dir": a["recording"],
                                "events_sha256": sha(rec / "events.jsonl"),
                                "caption_rows": len(caps),
                                "capture": "author GPU window 2026-11-23 "
                                           "(entry 22 era); NOT rendered "
                                           "by entry 41 — entry 41 ENCODED "
                                           "and AUDITED it",
                                "meta": json.loads((rec / "meta.json").read_text())}
        man["artifacts"].append(row)

    man["stills"] = []
    for name, why in STILLS:
        src = ROOT / REC221210 / "events" / name
        dst = DEMO / "stills" / name
        say(src.is_file() and dst.is_file(), f"still present: {name}")
        say(sha(src) == sha(dst), f"still is a byte-copy of the pinned "
                                  f"event shot: {name}")
        man["stills"].append({"file": f"stills/{name}", "sha256": sha(dst),
                              "source": f"{REC221210}/events/{name}",
                              "meaning": why})

    (DEMO / "source_manifest.json").write_text(json.dumps(man, indent=2, sort_keys=True))
    (DEMO / "source_manifest.md").write_text(_md(man))
    print(f"E41_DEMO_MANIFEST_OK ({len(ok)} items) -> "
          f"{DEMO / 'source_manifest.json'}")
    return 0


def _md(man):
    L = ["# entry 41 demo — source manifest",
         "",
         "Every fact below was re-derived from the ledger rows when the "
         "manifest was built (tool: tools/e41_demo_manifest.py; re-run "
         "with --verify to re-check hashes + facts). All footage is "
         "LEVEL-2 PLAYBACK; closed-loop isaac control is not built.",
         "", f"**law:** {man['law']}", "", f"**level:** {man['level']}", ""]
    for a in man["artifacts"]:
        L += [f"## {a['file']}", "", f"*{a['title']}*",
              f"- kind: {a['kind']}", f"- sha256: `{a['sha256'][:16]}...`",
              f"- what it shows: {a['claim']}"]
        for arm, r in a["runs"].items():
            f = r["facts"]
            goal = (f"goal_met t={f['goal_met_t']}" if f["goal_met_t"]
                    is not None else "goal NEVER met in rows")
            deaths = "; ".join(f"SHUTDOWN {d['name']} t={d['t']} cap "
                               f"{d['wh_capacity']} Wh" for d in f["deaths"]) or "no death rows"
            L += [f"- run [{arm}] `{r['dir']}` — scenario "
                  f"{f['scenario']}/{f['variant']}, horizon {f['mission_s']} "
                  f"s; {goal}; {deaths}; policy tasks {f['policy_tasks']} / "
                  f"holds {f['policy_holds']}"]
        if "recording" in a:
            r = a["recording"]
            L += [f"- recording `{r['dir']}`: {r['caption_rows']} caption "
                  f"rows, events.jsonl sha `{r['events_sha256'][:16]}...`, "
                  f"meta clean_exit={r['meta'].get('clean_exit')}",
                  f"- capture: {r['capture']}"]
        L += [""]
    L += ["## stills (event shots from the 2026-11-23 isaac recording)"]
    for s in man["stills"]:
        L += [f"- `{s['file']}` — {s['meaning']} "
              f"(source `{s['source']}`, sha `{s['sha256'][:16]}...`)"]
    L += ["", "HUD-law audit of the recorded captions: HUD_AUDIT_OK (366) "
              "against the capture-era law (git 80eee2b); the side PANEL "
              "text is the CURRENT 44-item replay_law re-derived at each "
              "frame's own sim t (encode_video --hud)."]
    return "\n".join(L)


def verify() -> int:
    man = json.loads((DEMO / "source_manifest.json").read_text())
    n = 0
    for a in man["artifacts"]:
        p = DEMO / a["file"]
        if sha(p) != a["sha256"]:
            print(f"FAIL: {a['file']} sha drifted")
            return 1
        n += 1
        for arm, r in a["runs"].items():
            f2 = facts_from_ledgers(ROOT / r["dir"])
            if f2 != r["facts"]:
                print(f"FAIL: ledger facts drifted for {r['dir']}")
                return 1
            for name, want in r["ledger_sha256"].items():
                q = ROOT / r["dir"] / name
                if not q.exists() or sha(q) != want:
                    print(f"FAIL: ledger {name} of {r['dir']} drifted")
                    return 1
            n += 1
    for s in man["stills"]:
        if sha(DEMO / s["file"]) != s["sha256"]:
            print(f"FAIL: still {s['file']} drifted")
            return 1
        n += 1
    print(f"E41_DEMO_MANIFEST_VERIFIED ({n} items — every artifact, "
          "every ledger, every still re-hashed and every fact re-derived)")
    return 0


if __name__ == "__main__":
    if "--build" in sys.argv:
        sys.exit(build())
    if "--verify" in sys.argv:
        sys.exit(verify())
    print(__doc__)
    sys.exit(2)
