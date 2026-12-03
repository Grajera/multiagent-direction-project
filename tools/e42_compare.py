#!/usr/bin/env python3
"""tools/e42_compare.py — entry 42: ONE table for the four arms, built
ONLY from the committed run dirs (the same ledgers the gates scored —
never my terminal scrollback):

    python3 -I tools/e42_compare.py out/x42_rule_* out/x42_ppo_* \
        out/x42_llm_* out/x42_hybrid_*

Per arm it reports: outcome (goal by/at), digest, wall clock, host +
git sha (provenance), mission traffic (sends/delivered/dropped, bytes,
mean delivery latency), per-policy inference (n calls, latency p50/
p95 from llm_decisions rows or select_ms for the ppo arm, fallbacks,
tokens) and hybrid arbitration counts. Battery left per rover (the
brief asked for resource usage; battery IS the sim's resource).

Writes deliverables/entry42_compare/compare_<stamp>.{json,md}. A
missing llm_decisions.jsonl for an llm arm is an ERROR (an llm arm
without recorded model text would be an unproven claim), never a zero.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pctl(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = min(len(xs) - 1, max(0, int(round((p / 100.0) * (len(xs) - 1)))))
    return round(xs[k], 1)


def read_jsonl(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def one_run(d: str) -> dict:
    scen_doc = json.load(open(os.path.join(d, "scenario.json")))
    scen = scen_doc["scen"]
    e42 = scen.get("e42") or {}
    out = {"run_dir": d, "arm": e42.get("arm"),
           "scenario": scen.get("scenario"),
           "host": e42.get("host"), "python": e42.get("python"),
           "git_sha": e42.get("git_sha"), "wall_s": e42.get("wall_s"),
           "goal_met": e42.get("goal_met"), "digest": e42.get("digest")}

    # ---- battery: last sample per agent (the sim's resource ledger)
    energy = read_jsonl(os.path.join(d, "energy.jsonl")) or []
    last = {}
    for r in energy:
        last[r["name"]] = r
    out["battery_left_wh"] = {n: round(r["wh_left"], 2)
                              for n, r in sorted(last.items())
                              if n != "c2"}
    out["tx_wh"] = {n: round(r["wh_tx"], 2) for n, r in sorted(last.items())
                    if n != "c2" and r["wh_tx"]}

    # ---- comms: what the fleet actually said to each other
    comms = read_jsonl(os.path.join(d, "comms.jsonl")) or []
    sends = [r for r in comms if r["ev"] == "send"]
    deliv = [r for r in comms if r["ev"] == "deliver" and not r["dropped"]]
    # the ledger says 'drop' as its OWN event (and marks dropped sends
    # with a flag); counting only deliver-with-flag would print "0
    # drop" over a ledger holding 36 drop rows — measurement, not hope
    drops = [r for r in comms
             if r["ev"] == "drop" or (r["ev"] in ("send", "deliver")
                                      and r.get("dropped"))]
    lat = [(r["t_delivered"] - r["t_sent"]) for r in deliv
           if r.get("t_delivered") is not None and r.get("t_sent")]
    kinds = {}
    for r in deliv:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    out["comms"] = {"sends": len(sends), "delivered": len(deliv),
                    "dropped": len(drops),
                    "bytes_delivered": sum(r["bytes"] for r in deliv),
                    "mean_delivery_lag_s": (round(statistics.mean(lat), 3)
                                            if lat else None),
                    "delivered_kinds": kinds}

    # ---- model inference: recorded rows, not vibes
    ps = e42.get("policy_stats") or {}
    out["policies"] = {}
    for agent, st in sorted(ps.items()):
        row = {"kind": st.get("kind"), "n_select": st.get("n_select"),
               "select_ms_mean": st.get("select_ms_mean"),
               "select_ms_max": st.get("select_ms_max")}
        if st.get("kind") == "llm":
            row.update({"mode_seen_in_spec": st.get("mode"),
                        "n_calls": st.get("n_calls"),
                        "n_fallback": st.get("n_fallback"),
                        "n_content_retry": st.get("n_content_retry"),
                        "tokens_prompt": st.get("tokens_prompt"),
                        "tokens_completion": st.get("tokens_completion")})
        if st.get("kind") == "hybrid":
            row.update({"conf_min": st.get("conf_min"),
                        "n_arbitrated": st.get("n_arbitrated"),
                        "n_llm_override": st.get("n_llm_override"),
                        "n_agree": st.get("n_agree"),
                        "llm": {k: (st.get("llm") or {}).get(k)
                                for k in ("n_calls", "n_fallback",
                                          "n_content_retry")}})
        out["policies"][agent] = row

    rows = read_jsonl(os.path.join(d, "llm_decisions.jsonl"))
    arm = (e42.get("arm") or "")
    if arm in ("x42_llm", "x42_hybrid"):
        if rows is None:
            raise SystemExit(
                f"{d}: arm {arm} has NO llm_decisions.jsonl — an llm arm "
                "without recorded model text is an unproven claim; refuse")
        calls = [r for r in rows if r.get("ev") != "identity"]
        lat2 = [r["latency_ms"] for r in calls if r.get("latency_ms")]
        out["llm_measured"] = {
            "n_rows": len(calls),
            "latency_ms_p50": pctl(lat2, 50), "latency_ms_p95": pctl(lat2, 95),
            "mean_tok_out": (round(statistics.mean(
                [r["tok_out"] for r in calls if r.get("tok_out")]), 1)
                if any(r.get("tok_out") for r in calls) else None),
            "n_fallback_rows": sum(1 for r in calls if r.get("fallback")),
            "n_error_rows": sum(1 for r in calls if r.get("error")),
            "by_agent": {},
        }
        for r in calls:
            a = out["llm_measured"]["by_agent"].setdefault(
                r.get("agent"), {"calls": 0, "fallback": 0})
            a["calls"] += 1
            a["fallback"] += 1 if r.get("fallback") else 0
    hyb = read_jsonl(os.path.join(d, "hybrid_rows.jsonl"))
    if hyb:
        arb = {}
        for r in hyb:
            arb[r["arbitration"]] = arb.get(r["arbitration"], 0) + 1
        out["hybrid_arbitration"] = arb
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    args = ap.parse_args()
    dirs = []
    for g in args.run_dirs:
        hit = sorted(glob.glob(g)) or [g]
        dirs.extend(hit)
    docs = [one_run(d) for d in dirs]

    os.makedirs(os.path.join(ROOT, "deliverables", "entry42_compare"),
                exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    base = os.path.join(ROOT, "deliverables", "entry42_compare",
                        f"compare_{stamp}")
    with open(base + ".json", "w") as f:
        json.dump({"generated": stamp, "runs": docs}, f, sort_keys=True,
                  indent=1)

    lines = ["| arm | goal (by@t) | digest8 | host | LLM calls p50/p95 ms "
             "| fallbacks | tokens out | batt left (Wh) | comms deliv |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in docs:
        gm = r["goal_met"] or {}
        lm = r.get("llm_measured") or {}
        ppo = [f"{a}:{p['n_select']}@{p['select_ms_mean']}ms"
               for a, p in r["policies"].items() if p.get("kind") == "ppo"]
        lines.append(
            f"| {r['arm']} | {gm.get('by')}@{gm.get('at_s')} "
            f"| {(r['digest'] or '')[:8]} | {r['host']} "
            f"| {lm.get('latency_ms_p50')} / {lm.get('latency_ms_p95')}"
            f"{(' (' + str(lm.get('n_rows')) + ' calls)') if lm else (' ' + ';'.join(ppo) if ppo else '-')} "
            f"| {lm.get('n_fallback_rows', 0)} | {lm.get('mean_tok_out', '-')} "
            f"| {', '.join(f'{k} {v}' for k, v in r['battery_left_wh'].items())} "
            f"| {r['comms']['delivered']}/{r['comms']['sends']} "
            f"({r['comms']['dropped']} drop) |")
        if r.get("hybrid_arbitration"):
            lines.append(f"| ↳ arbitration | {json.dumps(r['hybrid_arbitration'])} "
                         "||||||||")
    md = "\n".join(lines) + "\n\nmatch-rule: digests — see DESIGN §12.10; " \
        "model latency from llm_decisions rows (measured); PPO select_ms " \
        "from policy stats.\n"
    with open(base + ".md", "w") as f:
        f.write(md)
    print(md)
    print(f"E42_COMPARE_OK wrote {base}.json + .md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
