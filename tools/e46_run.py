#!/usr/bin/env python3
"""tools/e46_run.py — entry 46 (DESIGN §12.14): run ONE x46 llm-arm
mission end to end and prove it, in the entry-42 shape:

    .venv-rl/bin/python3 tools/e46_run.py --scenario x46_lb_llmB
    (endpoints ride the YAML (:8001 uav only in *_llmBt, :8002
     rover_a, :8003 rover_b — one llama-server instance PER AGENT,
     entry-42 law); run inside the HPC allocation with the servers
     up, or behind the ssh -J tunnel; "local vs one allocation" is
     an endpoint switch, not a code switch.)

WHAT IT PROVES (the brief's participation law — "do not count a model
as participating merely because its endpoint was launched"):
  1. llm_decisions.jsonl: every live model call (raw text, parsed
     action, latency, server-stated tokens, fallback flags) tagged
     with the SEAM it served (task_answer_policy / report_policy /
     task_policy) — per-model, per-role inference telemetry (brief §6).
  2. the participation matrix, read from the notes ledger: per
     agent x seam — select-note count (opportunities the arm's law
     actually gave it), model-call count, fallback count. A seam
     with ZERO select notes is reported NOT_EXERCISED (labelled,
     never counted as a participant) — honest-limit language, e42
     §12.10(6), not a silent zero. A select note with no call is a
     HARD FAILURE (the note claims a consult the model never served).
  3. the REPLAY SWAP: scenario.json's llm seam specs are rewritten
     to inline rows so check.py's UNMODIFIED DETERMINISM gate
     re-runs the whole mission with NO network — replayed answers
     must match the re-run's legal masks AND observation hashes
     (obs_sha; the entry-46 observation law includes the rover's OWN
     gauge reading — lawful fuel-gauge state, never another agent's).
  4. the identity block: model ids, endpoints, python, git sha,
     host, per-seam stats (n_select/n_calls/fallbacks/tokens/mean +
     max latency) — all INSIDE scenario.json, so compare/packaging
     reads numbers from the artifact, not the scrollback.

E46_RUN_OK prints ONLY when the six ledgers dumped, check.score is
all-green (incl. the replayed-llm determinism half), audit_decisions
is clean, and the participation law above holds. Nothing here fakes
inference: the live path is src/llm_client.py over a real endpoint.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check                 # noqa: E402
import run_mission           # noqa: E402
from rollout import Rollout  # noqa: E402

SEAMS = ("task_answer_policy", "report_policy", "task_policy")
NOTE_RULE = {"task_answer_policy": "rover.task_answer_policy.select",
             "report_policy": "rover.report_policy.select",
             "task_policy": "uav.task_policy.select"}


def _git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"],
                              capture_output=True, text=True,
                              timeout=5).stdout.strip() or "UNKNOWN"
    except Exception:
        return "UNKNOWN"


def _llm_seams(ro):
    """(agent, seam_attr, policy) for every live llm seam this
    mission installed. feas_answer/hybrid arms carry no model text;
    this entry's arms are pure llm (the feas ablation rides the
    grid, the llm rides here)."""
    out = []
    for n, ag in ro.agents.items():
        for attr in SEAMS:
            p = getattr(ag, attr, None)
            if p is not None and getattr(p, "kind", "") == "llm":
                out.append((n, attr, p))
    return out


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

    pols = _llm_seams(ro)

    # ---- LLM ledger (extra file BESIDE the six; digests never see it)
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

    # ---- participation matrix from the NOTE ledger (the inert 7th;
    # select notes are the arm's own record of being consulted)
    notes = [json.loads(l) for l in
             open(os.path.join(outdir, "notes.jsonl")).read().splitlines()]
    notes = [x for x in notes if x.get("rule", "").endswith(".select")]
    part_lines, fails = [], []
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
        tag = ("EXERCISED" if seen else
               "NOT_EXERCISED (configured; this mission never asked "
               "that seam a non-forced question — labelled, not "
               "counted as a participant)")
        part_lines.append(
            f"participation {n:8s} {attr:18s} selects={seen:<3} "
            f"calls={calls:<3} fallback={s.get('n_fallback', 0):<3} "
            f"retry={s.get('n_content_retry', 0):<3} "
            f"tok_prompt/comp={s.get('tokens_prompt', 0)}/"
            f"{s.get('tokens_completion', 0)} "
            f"ms_mean={s.get('select_ms_mean')} "
            f"{tag}")
    # seams configured in the YAML but absent as objects = the loader
    # refused/did not build one — must never happen silently:
    for n, spec in (scen.get("fleet") or {}).items():
        for attr in SEAMS:
            sp = spec.get(attr)
            if isinstance(sp, dict) and sp.get("name") == "llm" and \
                    not any(a == n and t == attr for a, t, _ in pols):
                fails.append(f"{n}.{attr}: yaml says llm, the running "
                             "agent has no such policy object")

    # ---- the REPLAY SWAP into scenario.json
    for n, attr, p in pols:
        scen["fleet"][n][attr] = {"name": "llm", "model": p.model,
                                  "rows": p.calls}
    gm_agent, gm_t = run_mission.goal_met(ro)
    scen["e46"] = {
        "arm": scenario, "git_sha": _git_sha(),
        "python": sys.version.split()[0],
        "wall_s": wall_s, "host": os.uname().nodename,
        "goal_met": {"by": gm_agent, "at_s": gm_t},
        "digest": ro.digest(),
        "policy_stats": {f"{n}.{attr}": p.stats()
                         for n, attr, p in pols},
        "participation": {f"{n}.{attr}":
                          {"selects": sum(
                              1 for y in notes if y["agent"] == n
                              and y["rule"] == NOTE_RULE[attr])}
                          for n, attr, _ in pols},
    }
    with open(os.path.join(outdir, "scenario.json"), "w") as f:
        json.dump({"source_path": path, "scen": scen}, f,
                  sort_keys=True, indent=1)

    # ---- the SHIPPED gates, unchanged (determinism now re-runs the
    # whole mission with the llm rows replayed — no network)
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
        print("  PARTICIPATION FAIL:", m)
    print("digest     ", ro.digest())
    verdict = ok and not audit and not fails
    print(f"E46_RUN_{'OK' if verdict else 'FAILED'} scenario={scenario} "
          f"goal_met={(gm_agent, gm_t)} llm_seams={len(pols)}")
    return 0 if verdict else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True,
                    help="x46_*_llmB | x46_*_llmC | x46_lb_llmBt")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    sys.exit(run(args.scenario, args.out))
