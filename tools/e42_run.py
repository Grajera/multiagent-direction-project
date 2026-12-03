#!/usr/bin/env python3
"""tools/e42_run.py — entry 42 (DESIGN §12.10): run ONE x42 arm end to
end and prove it with the SHIPPED five gates.

    python3 -I tools/e42_run.py --scenario x42_rule
    .venv-rl/bin/python3 tools/e42_run.py --scenario x42_ppo
    (run ppo/hybrid under .venv-rl: the SB3 half; run inside the HPC
     allocation with the three llama-servers up for the llm arms —
     the endpoints ride the yaml, so "local vs one HPC allocation" is
     an endpoint-config switch, not a code switch.)

WHAT IT ADDS over `src/run_mission.py` (which stays untouched):
  1. the LLM ledgers: every live model call (raw text, parsed action,
     latency, server-stated tokens, fallback flags) -> <run>/
     llm_decisions.jsonl; hybrid arbitration rows -> hybrid_rows.jsonl.
  2. the REPLAY SWAP: scenario.json's llm/hybrid specs are rewritten
     to inline `rows` (the isaac-feed precedent, agent.py's eye law)
     so check.py's UNMODIFIED DETERMINISM gate re-runs the whole LLM
     mission with NO network — replayed answers must match the
     re-run's legal masks and obs hashes or the arm REFUSES (a gate
     failure, not an adaptation).
  3. the identity block: models, endpoints, python, git sha, host,
     and the policy stats (n_calls / fallbacks / retry / tokens /
     mean+max latency) ride scenario.json — the brief's "save actual
     model decisions, inference metrics, communications, outcomes".

E42_RUN_OK prints ONLY when: the six ledgers dumped, the gates (via
src/check.py score) are ALL green, and audit_decisions() is clean.
Nothing here fakes inference: the live path is src/llm_client.py over
a real endpoint; the stub client exists in policy.py's GATE only.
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


def _git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"],
                              capture_output=True, text=True,
                              timeout=5).stdout.strip() or "UNKNOWN"
    except Exception:
        return "UNKNOWN"


def _policies(ro):
    """(agent_name, kind, policy_obj) for every fleet policy seam that
    entry 42 grew — task_policy on the tasker, target_policy on the
    rovers. None entries are skipped: the shipped inline law leaves no
    ledger because no model was consulted."""
    out = []
    for n, ag in ro.agents.items():
        for attr in ("task_policy", "target_policy"):
            p = getattr(ag, attr, None)
            if p is not None and getattr(p, "kind", "") in ("llm", "hybrid"):
                out.append((n, p))
    return out


def _ppo_pols(ro):
    """PPO-seam policies for PRINT ONLY (the brief wants PPO inference
    metrics next to the LLM ones). They get no llm_decisions rows — no
    model text exists to record — and no replay swap: a checkpoint
    re-runs live, deterministic by the entry-34 argmax law."""
    out = []
    for n, ag in ro.agents.items():
        for attr in ("task_policy", "target_policy"):
            p = getattr(ag, attr, None)
            if p is not None and getattr(p, "kind", "") == "ppo":
                out.append((n, p))
    return out


def _replay_spec(p, original_spec):
    """rewrite a live policy spec into its REPLAY form, exactly as the
    arm's law requires: llm -> rows of its recorded calls; hybrid ->
    the ppo halves verbatim (the learned arm re-runs live,
    deterministic by entry-34 law) + the advisor's recorded rows."""
    if p.kind == "llm":
        return {"name": "llm", "model": p.model, "rows": p.calls}
    spec = {"name": "hybrid",
            "ppo_checkpoint": original_spec["ppo_checkpoint"],
            "ppo_stats": original_spec["ppo_stats"],
            "model": p.adv.model, "rows": p.adv.calls}
    if "conf_min" in original_spec:
        spec["conf_min"] = original_spec["conf_min"]
    return spec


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

    ppo_pols = _ppo_pols(ro)
    pols = _policies(ro)
    # ---- LLM ledgers (extra files BESIDE the six; digests never see them)
    if pols:
        with open(os.path.join(outdir, "llm_decisions.jsonl"), "w") as f:
            ident = {"ev": "identity", "scenario": scenario,
                     "models": {n: p.stats() for n, p in pols}}
            f.write(json.dumps(ident, sort_keys=True) + "\n")
            for n, p in pols:
                # llm keeps its ledger on .calls; HYBRID on .adv.calls
                # (the advisor's raw text) + .rows (arbitration) — the
                # AttributeError this line had without the branch is
                # the third phantom-attribute family member of the
                # entry (shape read from the class, never assumed)
                calls = p.calls if p.kind == "llm" else p.adv.calls
                for row in calls:
                    f.write(json.dumps({"agent": n, "kind": p.kind, **row},
                                       sort_keys=True) + "\n")
    hyb_rows = [(n, p) for n, p in pols if p.kind == "hybrid"]
    if hyb_rows:
        with open(os.path.join(outdir, "hybrid_rows.jsonl"), "w") as f:
            for n, p in hyb_rows:
                for r in p.rows:
                    f.write(json.dumps({"agent": n, **r}, sort_keys=True) + "\n")

    # ---- the REPLAY SWAP into scenario.json (the trace's self-contained
    # truth: a fresh process can re-run every LLM arm with NO network)
    for n, p in pols:
        spec_key = "task_policy" if p is getattr(ro.agents[n], "task_policy",
                                                 None) else "target_policy"
        original = scen["fleet"][n][spec_key]
        scen["fleet"][n][spec_key] = _replay_spec(p, original)
    gm_agent, gm_t = run_mission.goal_met(ro)
    scen["e42"] = {
        "arm": scenario, "git_sha": _git_sha(), "python": sys.version.split()[0],
        "wall_s": wall_s, "host": os.uname().nodename,
        # the outcome rides the ARTIFACT, not just my terminal (the
        # compare tool reads scenario.json, never my scrollback):
        "goal_met": {"by": gm_agent, "at_s": gm_t},
        # the six-ledger digest rides the artifact too (compare reads
        # it from scenario.json — scenario.json is NOT one of the six,
        # so writing the digest into it cannot move the digest)
        "digest": ro.digest(),
        "policy_stats": {**{n: p.stats() for n, p in ppo_pols},
                         **{n: p.stats() for n, p in pols}},
    }
    with open(os.path.join(outdir, "scenario.json"), "w") as f:
        json.dump({"source_path": path, "scen": scen}, f, sort_keys=True,
                  indent=1)

    # ---- the SHIPPED gates, unchanged (determinism now re-runs the
    # whole mission INCLUDING the replayed LLM calls)
    ok, lines = check.score(outdir, quiet=True)
    audit = ro.audit_decisions()

    print(f"run dir    {outdir}")
    print(f"wall       {wall_s} s   mission sim t up to {ro.mission_s}")
    for n, p in ppo_pols:
        print(f"policy     {n:8s} ppo    " + json.dumps(p.stats(), sort_keys=True))
    for n, p in pols:
        s = p.stats()
        print(f"policy     {n:8s} {p.kind:6s} " + json.dumps(s, sort_keys=True))
        if p.kind == "hybrid":
            print(f"hybrid rows {len(p.rows)}: "
                  f"agree {s['n_agree']}  llm_overrides {s['n_llm_override']}")
    for line in lines:
        print(line)
    if audit:
        print(f"AUDIT violations: {len(audit)}")
        for a in audit[:5]:
            print("  ", a)
    print("digest     ", ro.digest())
    verdict = ok and not audit
    print(f"E42_RUN_{'OK' if verdict else 'FAILED'} scenario={scenario} "
          f"goal_met={(gm_agent, gm_t)} policies={len(pols)} "
          f"ppo_policies={len(ppo_pols)}")
    return 0 if verdict else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True,
                    help="x42_rule | x42_ppo | x42_llm | x42_hybrid")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    sys.exit(run(args.scenario, args.out))
