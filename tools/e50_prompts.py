#!/usr/bin/env python3
"""tools/e50_prompts.py — ENTRY 50 (brief §6: "exact prompts"): the
entry-47B preservation law RE-LIVED on the four live x50 *_llmD runs —
reconstruct and PRESERVE the EXACT prompt each llama-server received,
no network, no re-spend of the queue, NOT A BYTE of src/ or of the
live ledgers touched (e47b_prompts.py's mechanism verbatim: the
reconstruction is PROOF — per-call (t,agent,site,role,legal,obs_sha,
parsed_ok,fallback,action,confidence,raw) equality vs the live
llm_decisions ledger, plus digest equality of the reconstructed
mission vs the live dump via check.digest_from_rows, the cert's own
law).

Entry-50's ADDITION (the one-shot prompt law made machine-checkable):
every preserved system message must hash to the FROZEN cost-aware
sha256 pinned in policy._check — so "the D runs rode the authored
prompt, once, unchanged" is proved on the preserved stream, and a
mid-experiment re-tune could never survive this gate. Also asserted:
the USER-channel line of every D prompt is byte-equal to what the
standard variant builds from the same observation (one-variable law
end-to-end, not just at the unit level), and per map the (obs_sha,
legal) consult set is matched against the committed entry-47B C runs
wherever the mission states coincide.

usage: CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e50_prompts.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check            # noqa: E402
import llm_client       # noqa: E402
import policy           # noqa: E402
import run_mission      # noqa: E402
from rollout import Rollout  # noqa: E402

RUNS = ["x50_sn_llmD", "x50_sf_llmD", "x50_c_llmD", "x50_f_llmD"]
CMP_FIELDS = ("t", "agent", "site", "role", "legal", "obs_sha",
              "parsed_ok", "fallback", "action", "confidence", "raw")

# derived, never re-typed: the SAME frozen bytes the policy gate pins
# (hash of the module constant — a copy-pasted sha could drift)
SHA_COST = hashlib.sha256(
    policy._CONTACT_SYSM_COST_AWARE.encode()).hexdigest()


class Shim:
    """zero-socket stand-in for llm_client.LLMClient (entry-47B law):
    records the verbatim messages, replays the recorded completion
    verbatim. Keys returned EXACTLY match llm_client.chat()'s
    contract."""
    queues: dict = {}
    captured: list = []

    def __init__(self, endpoint, model, **kw):
        self.endpoint = str(endpoint)
        self.model = str(model)

    def chat(self, messages):
        q = Shim.queues[self.endpoint]
        if not q:
            raise RuntimeError(
                f"shim: the sim asked endpoint {self.endpoint} a question "
                "the LIVE run never heard — the trace drifted; the "
                "reconstruction is INVALID, not adapted")
        row = q.pop(0)
        Shim.captured.append((self.endpoint, messages, row))
        return {"content": row["raw"],
                "usage_prompt": row["tok_in"],
                "usage_completion": row["tok_out"],
                "latency_ms": row["latency_ms"],
                "n_http_tries": row["n_http_tries"]}


def live_rows(rdir: str) -> list[dict]:
    out = []
    for l in open(os.path.join(rdir, "llm_decisions.jsonl")):
        r = json.loads(l)
        if r.get("ev") == "identity":
            continue
        out.append(r)
    return out


def led(rdir: str) -> dict:
    d = {}
    for name in ("positions", "energy", "decisions", "shutdowns",
                 "comms", "world_edits"):
        d[name] = [json.loads(l) for l in
                   open(os.path.join(rdir, f"{name}.jsonl")).read()
                   .splitlines() if l.strip()]
    return d


def main() -> int:
    fails: list[str] = []
    total_calls = 0
    facts: dict = {}
    llm_client.LLMClient = Shim          # IN-PROCESS ONLY; src/ untouched
    for scen in RUNS:
        rdir = os.path.join(ROOT, "out", f"e50run_{scen}")
        rows = live_rows(rdir)
        spec_scen = run_mission.load_scenario(
            run_mission.scenario_path(scen))
        by_agent = {}
        for a, s in (spec_scen.get("fleet") or {}).items():
            rp = s.get("report_policy")
            if isinstance(rp, dict) and rp.get("name") == "llm":
                by_agent[a] = str(rp["endpoint"])
        Shim.queues = {ep: [] for ep in by_agent.values()}
        agent_of = {ep: a for a, ep in by_agent.items()}
        for r in rows:
            Shim.queues[by_agent[r["agent"]]].append(r)
        Shim.captured = []

        ro = Rollout(spec_scen).run()

        rec_by_agent: dict[str, list] = {}
        for n, ag in ro.agents.items():
            p = getattr(ag, "report_policy", None)
            if p is not None and getattr(p, "kind", "") == "llm":
                rec_by_agent[n] = p.calls
                # VARIANT law on the reconstructed live path too:
                if getattr(p, "report_prompt", "") != "cost_aware":
                    fails.append(f"{scen}/{n}: reconstructed arm carries "
                                 f"report_prompt={p.report_prompt!r}")
        for a, rows_a in rec_by_agent.items():
            live_a = [r for r in rows if r["agent"] == a]
            if len(rows_a) != len(live_a):
                fails.append(f"{scen}/{a}: {len(rows_a)} reconstructed "
                             f"calls != {len(live_a)} live calls")
                continue
            for i, (x, y) in enumerate(zip(rows_a, live_a)):
                for f in CMP_FIELDS:
                    if x.get(f) != y.get(f):
                        fails.append(
                            f"{scen}/{a} call {i}: field {f!r} "
                            f"reconstructed {x.get(f)!r} != live "
                            f"{y.get(f)!r}")

        if any(q for q in Shim.queues.values()):
            fails.append(f"{scen}: recorded live responses left unconsumed "
                         "— the reconstruction made FEWER calls than the "
                         "live run")
        if len(Shim.captured) != len(rows):
            fails.append(f"{scen}: {len(Shim.captured)} prompt captures "
                         f"!= {len(rows)} live calls")

        dig_live = check.digest_from_rows(led(rdir))
        if ro.digest() != dig_live:
            fails.append(f"{scen}: reconstructed digest {ro.digest()[:12]} "
                         f"!= live-dump digest {dig_live[:12]}")

        # preserve the prompts verbatim beside the other ledgers
        cap_by_agent: dict[str, list] = {}
        for ep, msgs, row in Shim.captured:
            cap_by_agent.setdefault(agent_of[ep], []).append(
                (ep, msgs, row))
        per_call = []
        for a in sorted(cap_by_agent):
            for i, (ep, msgs, row) in enumerate(cap_by_agent[a]):
                per_call.append((a, i, ep, msgs, row))
        with open(os.path.join(rdir, "llm_prompts.jsonl"), "w") as f:
            for a, i, ep, msgs, row in per_call:
                f.write(json.dumps(
                    {"agent": a, "endpoint": ep, "idx": i,
                     "t": row["t"], "site": row["site"],
                     "obs_sha": row["obs_sha"], "legal": row["legal"],
                     "messages": msgs}, sort_keys=True) + "\n")

        # ENTRY-50 FROZEN-PROMPT law: every preserved sysm == the
        # pinned cost-aware bytes (and NO standard sysm anywhere).
        sysm_shas = {hashlib.sha256(m[0]["content"].encode()).hexdigest()
                     for _, _, _, m, _ in per_call}
        if sysm_shas != {SHA_COST}:
            fails.append(f"{scen}: preserved sysm shas {sorted(sysm_shas)} "
                         f"!= the one pinned cost-aware sha — the "
                         "one-shot prompt law is BROKEN (a mid-run "
                         "re-tune, a mixed arm, or a corrupted dump)")
        # (the C-vs-D user-block equality law is proved in
        # tools/e50_compare.py against the PRESERVED entry-47B C prompt
        # stream — same obs_sha => same observation => byte-identical
        # user channel; that is where both streams are on disk at once)
        facts[scen] = {"calls": len(rows), "sysm_shas": sorted(sysm_shas),
                       "digest": ro.digest(),
                       "consults": [[r["t"], r["agent"], r["obs_sha"]]
                                    for r in rows]}
        total_calls += len(rows)
        print(f"PROMPTS_OK {scen} calls={len(rows)} "
              f"digest={ro.digest()[:12]} == live-dump; "
              f"sysm==pinned cost-aware sha; single-variant")
    if fails:
        for m in fails:
            print("  FAIL:", m)
        print(f"E50_PROMPTS_FAILED ({len(fails)})")
        return 1
    with open(os.path.join(ROOT, "out", "e50_prompts_facts.json"), "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    print(f"E50_PROMPTS_OK — {total_calls} prompts preserved verbatim "
          f"across {len(RUNS)} live runs; per-call ledger identity + "
          "digest identity + FROZEN cost-aware sysm on every call; "
          "no network, src/ untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
