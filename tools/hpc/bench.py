#!/usr/bin/env python3
"""tools/hpc/bench.py — entry 42 inference benchmark through the SIM's
own door (src/llm_client.LLMClient): one, then two, then three
independent llama-server instances under concurrent load, exactly the
brief's ordering. The prompts are BENCH load — the production
strict-JSON contract shape so the token profile is realistic, but
their content says BENCH: bench numbers are never mission decisions,
and mission rows are never faked from these.

Writes JSON: per-phase per-port {n, mean/p50/p95 ms, mean tok/s,
mean tok_out} + a gpu sample list (nvidia-smi) during the heaviest
phase. Exit 0 only if EVERY port answered in EVERY phase."""
import argparse
import json
import os
import statistics
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "src"))
import llm_client  # noqa: E402

BENCH_PROMPT = (
    "BENCH LOAD (infrastructure measurement, not a mission decision). "
    "You are a search-and-rescue agent receiving this situation: "
    '{"t": 100.0, "agent": "bench_rover", "unconfirmed": ["site_a",'
    '"site_b"], "battery_wh": 400}. legal actions (choose EXACTLY one):'
    ' ["site_a", "site_b", "wait"]. Reply with strict JSON: {"action":'
    ' <one legal action>, "confidence": 0..1, "reason": "<short>"}')


def pctl(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    k = min(len(xs) - 1, max(0, int(round((p / 100.0) * (len(xs) - 1)))))
    return xs[k]


def run_calls(port, model, n, timeout_s):
    c = llm_client.LLMClient(f"http://127.0.0.1:{port}/v1/chat/completions",
                             model, timeout_s=timeout_s, retries=0,
                             max_tokens=200)
    lat, toks, tins = [], [], []
    for _ in range(n):
        r = c.chat([{"role": "user", "content": BENCH_PROMPT}])
        lat.append(r["latency_ms"])
        if r["usage_completion"] and r["latency_ms"] > 0:
            toks.append(r["usage_completion"] / (r["latency_ms"] / 1000.0))
        tins.append(r["usage_prompt"])
    return {"port": port, "n": len(lat),
            "mean_ms": round(statistics.mean(lat), 1),
            "p50_ms": round(pctl(lat, 50), 1), "p95_ms": round(pctl(lat, 95), 1),
            "mean_tok_out": (round(statistics.mean(
                [t * l / 1000.0 for t, l in zip(toks, lat)]), 1)
                if toks else None),
            "mean_tok_s": round(statistics.mean(toks), 1) if toks else None,
            "mean_tok_in": round(statistics.mean(tins), 1) if tins else None}


def gpu_sampler(out, stop):
    while not stop.is_set():
        try:
            r = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used,utilization.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5)
            if r.returncode == 0:
                out.append(r.stdout.strip())
        except Exception:
            pass
        stop.wait(2.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ports", default="8001,8002,8003")
    ap.add_argument("--model", default="Qwen3-4B-Instruct-2507-Q4_K_M")
    ap.add_argument("--n", type=int, default=6, help="sequential calls per port per phase")
    ap.add_argument("--timeout-s", type=float, default=120.0)
    ap.add_argument("--out", default="bench.json")
    a = ap.parse_args()
    ports = [int(p) for p in a.ports.split(",")]
    doc = {"model": a.model, "phases": [], "gpu_samples": []}
    for level in (1, 2, 3):
        subset = ports[:level]
        res, errs = [], []

        def worker(port, res=res, errs=errs):
            try:
                res.append(run_calls(port, a.model, a.n, a.timeout_s))
            except Exception as e:
                errs.append(f"port {port}: {e}")

        gpus, stop = [], threading.Event()
        sampler = threading.Thread(target=gpu_sampler, args=(gpus, stop),
                                   daemon=True)
        if level == len(ports):
            sampler.start()
        t0 = time.perf_counter()
        ths = [threading.Thread(target=worker, args=(p,)) for p in subset]
        [t.start() for t in ths]
        [t.join() for t in ths]
        stop.set()
        wall = round(time.perf_counter() - t0, 1)
        res.sort(key=lambda r: r["port"])
        doc["phases"].append({"concurrent_instances": level,
                              "wall_s": wall, "results": res, "errors": errs})
        doc["gpu_samples"] = gpus if level == len(ports) else doc["gpu_samples"]
        print(f"phase {level} instance(s): " + json.dumps(res, sort_keys=True))
        if errs:
            print("ERRORS:", errs)
    with open(a.out, "w") as f:
        json.dump(doc, f, sort_keys=True, indent=1)
    all_ok = all(not ph["errors"] and len(ph["results"]) == ph["concurrent_instances"]
                 for ph in doc["phases"])
    print("BENCH_OK" if all_ok else "BENCH_FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
