#!/usr/bin/env python3
"""tools/e50_run.py — ENTRY 50 (DESIGN §12.19): run ONE x50 *_llmD
mission end to end and prove it, in the entry-42/46/47B shape
(e47_run.py's law narrowed to this family; banners and the identity
block renamed, and the run RECORDS the prompt variant it actually
served):

    .venv-rl/bin/python3 tools/e50_run.py --scenario x50_c_llmD
    (endpoints ride the YAML: :8002 rover_a, :8003 rover_b — one
     llama-server instance PER AGENT, entry-42 law; :8001 serves
     the entry-42 script UNCHANGED and is NOT_EXERCISED here —
     labelled, never counted.)

WHAT IT PROVES (participation law — a launched endpoint is not a
participant):
  1. llm_decisions.jsonl (BESIDE the six core ledgers; digests never
     see it): every live model call — raw text, parsed action,
     latency, server-stated tokens, fallback flags.
  2. the participation matrix from the notes ledger: per agent x
     report_policy — select-note count, calls, fallbacks. Selects
     without calls or calls without notes are HARD FAILURES.
  3. the ISOLATION check: no task_answer_policy / task_policy object
     anywhere in the running fleet (one reasoning layer, entry-47).
  4. the VARIANT LAW, entry 50's own addition: every running
     report_policy object carries report_prompt == 'cost_aware', and
     the identity block pins the sha256 of the system message THAT
     CODE would serve for that variant (the frozen prompt bytes; the
     preserved llm_prompts.jsonl from tools/e50_prompts.py must ride
     exactly this sha, gate-proven in both directions).
  5. the REPLAY SWAP into scenario.json (llm rows re-serve decisions
     OFFLINE; check.py's unmodified DETERMINISM gate re-runs the
     mission with no network — masks + obs_sha equality). The
     swapped spec keeps report_prompt so the dump states the arm it
     is replaying; replay builds NO prompt, so the physics of the
     re-run cannot be re-authored (entry-46 law).
  6. identity block inside scenario.json (git sha, host, python,
     per-seam stats, digest, goal) — packaging reads numbers from
     the artifact, not scrollback.
E50_RUN_OK only when ledgers dumped + check.score green + audit clean
+ participation law + isolation law + variant law all hold.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check                 # noqa: E402
import policy                # noqa: E402
import run_mission           # noqa: E402
from rollout import Rollout  # noqa: E402

NOTE_RULE = {"report_policy": "rover.report_policy.select"}


def _git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"],
                              capture_output=True, text=True,
                              timeout=5).stdout.strip() or "UNKNOWN"
    except Exception:
        return "UNKNOWN"


def _sysm_sha(variant: str) -> str:
    const = (policy._CONTACT_SYSM_COST_AWARE
             if variant == "cost_aware" else policy._CONTACT_SYSM)
    return hashlib.sha256(const.encode()).hexdigest()


def run(scenario: str, outdir: str | None) -> int:
    path = run_mission.scenario_path(scenario)
    scen = run_mission.load_scenario(path)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    if outdir is None:
        outdir = os.path.join(ROOT, "out", f"{scenario}_{stamp}")
    t0 = time.perf_counter()
    ro = Rollout(scen).run()
    wall_s = round(time.perf_counter() - t0, 2)
    ro.dump(outdir)

    pols = []
    for n, ag in ro.agents.items():
        p = getattr(ag, "report_policy", None)
        if p is not None and getattr(p, "kind", "") == "llm":
            pols.append((n, "report_policy", p))

    fails: list[str] = []
    # ---- VARIANT LAW (entry 50): the D run must actually wear the D
    # prompt. The running objects, not the yaml, decide what was sent.
    variants = {n: getattr(p, "report_prompt", "?") for n, _, p in pols}
    if set(variants.values()) != {"cost_aware"}:
        fails.append(f"variant law: report_prompt = {variants} — an "
                     "x50 *_llmD mission that did NOT run the "
                     "cost_aware arm is not condition D, it is "
                     "condition C mislabelled")

    # ---- LLM ledger (extra file beside the six core ledgers)
    with open(os.path.join(outdir, "llm_decisions.jsonl"), "w") as f:
        f.write(json.dumps(
            {"ev": "identity", "scenario": scenario,
             "seams": {f"{n}.{attr}": p.stats() for n, attr, p in pols}},
            sort_keys=True) + "\n")
        for n, attr, p in pols:
            for row in p.calls:
                f.write(json.dumps({"agent": n, "seam": attr,
                                    "kind": p.kind, **row},
                                   sort_keys=True) + "\n")

    # ---- participation matrix from the notes ledger
    notes = [json.loads(l) for l in
             open(os.path.join(outdir, "notes.jsonl")).read().splitlines()]
    notes = [x for x in notes if x.get("rule", "").endswith(".select")]
    part_lines = []
    for n, attr, p in pols:
        rule = NOTE_RULE[attr]
        seen = sum(1 for y in notes if y["agent"] == n
                   and y["rule"] == rule)
        s = p.stats()
        calls = s.get("n_calls", 0)
        if seen and not calls:
            fails.append(f"{n}.{attr}: {seen} select note(s) but ZERO "
                         "model calls — the note claims a consult the "
                         "model never served")
        if calls and not seen:
            fails.append(f"{n}.{attr}: {calls} call(s) with no select "
                         "note — consulted without the arm's own record")
        if calls < seen:
            fails.append(f"{n}.{attr}: {calls} calls < {seen} selects "
                         "(a consult served no call)")
        part_lines.append(
            f"participation {n:8s} {attr:18s} selects={seen:<3} "
            f"calls={calls:<3} fallback={s.get('n_fallback', 0):<3} "
            f"retry={s.get('n_content_retry', 0):<3} "
            f"tok_prompt/comp={s.get('tokens_prompt', 0)}/"
            f"{s.get('tokens_completion', 0)} "
            f"ms_mean={s.get('select_ms_mean')} "
            + ("EXERCISED" if seen else
               "NOT_EXERCISED (configured; this mission never asked "
               "that seam a question — labelled, not counted)"))
    for n, spec in (scen.get("fleet") or {}).items():
        sp = spec.get("report_policy")
        if isinstance(sp, dict) and sp.get("name") == "llm" and \
                not any(a == n for a, _, _ in pols):
            fails.append(f"{n}.report_policy: yaml says llm, the running "
                         "agent has no such policy object")
    # ISOLATION LAW (entry-47): the answer seam and the uav tasker
    # must be DARK everywhere — one reasoning layer at a time:
    for n, ag in ro.agents.items():
        for attr in ("task_answer_policy", "task_policy"):
            if getattr(ag, attr, None) is not None:
                fails.append(f"{n}.{attr}: armed in an entry-50 run — "
                             "two reasoning layers would make the "
                             "attribution meaningless")

    # ---- the REPLAY SWAP into scenario.json (report_prompt rides so
    # the dump states the arm; replay builds no prompt, never re-authors)
    for n, attr, p in pols:
        scen["fleet"][n][attr] = {"name": "llm", "model": p.model,
                                  "rows": p.calls,
                                  "report_prompt": p.report_prompt}
    gm_agent, gm_t = run_mission.goal_met(ro)
    scen["e50"] = {
        "arm": scenario, "git_sha": _git_sha(),
        "python": sys.version.split()[0],
        "wall_s": wall_s, "host": os.uname().nodename,
        "goal_met": {"by": gm_agent, "at_s": gm_t},
        "digest": ro.digest(),
        "report_prompt": variants,
        "sysm_sha": {v: _sysm_sha(v) for v in set(variants.values())},
        "policy_stats": {f"{n}.{attr}": p.stats() for n, attr, p in pols},
        "participation": {f"{n}.{attr}":
                          {"selects": sum(
                              1 for y in notes if y["agent"] == n
                              and y["rule"] == NOTE_RULE[attr])}
                          for n, attr, _ in pols},
    }
    with open(os.path.join(outdir, "scenario.json"), "w") as f:
        json.dump({"source_path": path, "scen": scen}, f,
                  sort_keys=True, indent=1)

    ok, lines = check.score(outdir, quiet=True)
    audit = ro.audit_decisions()

    print(f"run dir    {outdir}")
    print(f"wall       {wall_s} s   mission sim t up to {ro.mission_s}")
    for line in part_lines:
        print(line)
    for line in lines:
        print(line)
    if audit:
        print(f"AUDIT violations: {len(audit)}")
        for a in audit[:5]:
            print("  ", a)
    for m in fails:
        print("  PARTICIPATION/ISOLATION/VARIANT FAIL:", m)
    print("digest     ", ro.digest())
    verdict = ok and not audit and not fails
    print(f"E50_RUN_{'OK' if verdict else 'FAILED'} scenario={scenario} "
          f"goal_met={(gm_agent, gm_t)} llm_seams={len(pols)} "
          f"variant={sorted(set(variants.values()))}")
    return 0 if verdict else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True,
                    help="x50_{c,f,sn,sf}_llmD")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    sys.exit(run(args.scenario, args.out))
