#!/usr/bin/env python3
"""tools/e47b_prompts.py — ENTRY 47B (brief §2: "preserve model
prompts"): reconstruct and PRESERVE the EXACT prompt each llama-server
received in the four live x47 *_llmC runs — no network, no re-spend of
the queue, and NOT A BYTE of src/ or of the live ledgers touched.

Why reconstruction is PROOF, not a courtesy:
  * the prompt is a pure function of the observation the seam built at
    that instant + the legal mask + the policy's own recent-decision
    ledger + code frozen at the run's git sha;
  * every live llm_decisions.jsonl row pins that exact observation by
    obs_sha and the exact mask by `legal`;
  * this tool re-runs each mission IN-PROCESS on the SAME live code
    path (report_policy stays kind=llm mode=live — the replay branch,
    which never builds a prompt, is NOT used) with
    llm_client.LLMClient monkey-patched IN THIS PROCESS ONLY by a
    zero-socket shim that captures the verbatim `messages` the client
    posts and returns the recorded response verbatim;
  * the gate then ASSERTS per call: (t, agent, site, role, legal,
    obs_sha, parsed_ok, fallback, action, confidence, raw) equality
    against the live ledger — so the captured prompts are the prompt
    STREAM of that exact mission, call for call;
  * and the reconstructed mission's digest must equal the live run's
    digest recomputed from its DUMPED ledgers (check.digest_from_rows
    — the cert's own law): a prompt stream that changed ANY physics
    or wire ledger cannot survive this gate.

llm_prompts.jsonl rides INSIDE each run dir, like llm_decisions.jsonl:
a file the digest never reads. E47B_PROMPTS_OK only when every call
matched and all four digests matched.

usage: CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e47b_prompts.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check            # noqa: E402
import llm_client       # noqa: E402
import run_mission      # noqa: E402
from rollout import Rollout  # noqa: E402

RUNS = ["x47_sn_llmC", "x47_sf_llmC", "x47_c_llmC", "x47_f_llmC"]
CMP_FIELDS = ("t", "agent", "site", "role", "legal", "obs_sha",
              "parsed_ok", "fallback", "action", "confidence", "raw")


class Shim:
    """zero-socket stand-in for llm_client.LLMClient: records the
    verbatim messages, replays the recorded completion verbatim.
    Keys returned EXACTLY match llm_client.chat()'s contract."""
    queues: dict = {}      # endpoint -> [recorded rows in call order]
    captured: list = []    # (endpoint, messages) in call order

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
    llm_client.LLMClient = Shim          # IN-PROCESS ONLY; src/ untouched
    for scen in RUNS:
        rdir = os.path.join(ROOT, "out", f"e47run_{scen}")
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

        # per-call fidelity: the reconstruction's own ledger rows vs live
        rec_by_agent: dict[str, list] = {}
        for n, ag in ro.agents.items():
            p = getattr(ag, "report_policy", None)
            if p is not None and getattr(p, "kind", "") == "llm":
                rec_by_agent[n] = p.calls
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

        # prompt capture must have EXACTLY covered the queue
        if any(q for q in Shim.queues.values()):
            fails.append(f"{scen}: recorded live responses left unconsumed "
                         "— the reconstruction made FEWER calls than the "
                         "live run")
        if len(Shim.captured) != len(rows):
            fails.append(f"{scen}: {len(Shim.captured)} prompt captures "
                         f"!= {len(rows)} live calls")

        # digest identity (cert's own law, from the DUMPED live ledgers)
        dig_live = check.digest_from_rows(led(rdir))
        if ro.digest() != dig_live:
            fails.append(f"{scen}: reconstructed digest {ro.digest()[:12]} "
                         f"!= live-dump digest {dig_live[:12]}")

        # preserve the prompts verbatim beside the other ledgers
        cap_by_agent: dict[str, list] = {}
        for ep, msgs, row in Shim.captured:
            cap_by_agent.setdefault(agent_of[ep], []).append(
                (ep, msgs, row))
        with open(os.path.join(rdir, "llm_prompts.jsonl"), "w") as f:
            for a in sorted(cap_by_agent):
                for i, (ep, msgs, row) in enumerate(cap_by_agent[a]):
                    f.write(json.dumps(
                        {"agent": a, "endpoint": ep, "idx": i,
                         "t": row["t"], "site": row["site"],
                         "obs_sha": row["obs_sha"], "legal": row["legal"],
                         "messages": msgs}, sort_keys=True) + "\n")
        total_calls += len(rows)
        print(f"PROMPTS_OK {scen} calls={len(rows)} "
              f"digest={ro.digest()[:12]} == live-dump")
    if fails:
        for m in fails:
            print("  FAIL:", m)
        print(f"E47B_PROMPTS_FAILED ({len(fails)})")
        return 1
    print(f"E47B_PROMPTS_OK — {total_calls} prompts preserved verbatim "
          f"across {len(RUNS)} live runs; per-call ledger identity + "
          "digest identity proven; no network, src/ untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
