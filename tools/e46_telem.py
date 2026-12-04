#!/usr/bin/env python3
"""tools/e46_telem.py — entry 46 TELEMETRY ROLLUP (brief §5 comms +
§6 energy/inference). READS the certified grid runs and any e46_run
llm run dirs, and emits out/e46_telemetry.json + markdown tables for
the package. Every number is COUNTED FROM THE LEDGERS — nothing is
estimated, nothing interpolated.

THE COMMS LAW IT ENFORCES IN PRINT (brief §5):
  * per message KIND: sends, deliveries, drops (with the ledger's own
    drop REASON), bytes (the serialized payload size the sim models —
    the sim defines NO framing/protocol-overhead model, so this
    report NEVER claims "on-wire bytes"; payload bytes are the only
    byte fact the ledger holds, and the tables say so);
  * the NEVER-SENT ledger: hold_report rows are explicit records of
    an optional report the hand DECIDED not to send — a report that
    was never sent is counted SEPARATELY from a report that was sent
    and dropped (brief: "distinguish a message that was lost from a
    message that was never sent");
  * HELLO beacons are reported per kind so mission-total bytes are
    never quietly dominated by routine traffic.

THE ENERGY LAW (§6): battery Wh are SIMULATED (the model's own
draws); per-agent totals are split by MODE (idle/drive/hover/work
kinds) from the energy ledger. LLM inference energy is NOT in any
battery (it runs on host hardware); when runs are served on the HPC
GPU the package reports the runtime EVIDENCE lines the job printed
(nvidia-smi device/util) but NEVER claims measured Wh for inference
(no per-call power telemetry exists) — declared, not hidden.

THE INFERENCE LAW (§6): per model, per SEAM: calls, tokens
prompt/completion (server-stated), latency mean/max, fallbacks,
content-retries, model id — from llm_decisions.jsonl / scenario.json
policy_stats.

run: python3 -I tools/e46_telem.py --manifest out/e46_grid_dirs.txt \
        [--llmrun out/x46_lb_llmB_...]...
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KINDS = ("ORDER", "TASK", "ANSWER", "QUERY", "REPORT", "CONFIRM",
         "HELLO")


def rows(p):
    with open(p) as f:
        return [json.loads(l) for l in f.read().splitlines()]


def cell_telem(d):
    com, dec, eng = (rows(os.path.join(d, f"{k}.jsonl"))
                     for k in ("comms", "decisions", "energy"))
    out = {"sends": Counter(), "delivers": Counter(), "drops": Counter(),
           "drop_reasons": Counter(), "bytes_sent": Counter(),
           "never_sent": Counter(), "hold_tasking": 0,
           "energy_by_agent_mode": defaultdict(float),
           "energy_total": defaultdict(float)}
    for e in com:
        k = e.get("kind")
        if not k:
            continue
        if e["ev"] == "send":
            out["sends"][k] += 1
            out["bytes_sent"][k] += e.get("bytes", 0)
        elif e["ev"] == "deliver":
            out["delivers"][k] += 1
        elif e["ev"] == "drop":
            out["drops"][k] += 1
            out["drop_reasons"][str(e.get("dropped"))] += 1
    for x in dec:
        ch = x["chosen"]
        if ch.startswith("hold_report:"):
            out["never_sent"][ch.split(":")[1]] += 1
        elif ch.startswith("hold:") and x["agent"] == "uav":
            out["hold_tasking"] += 1
    for r in eng:
        wh = r["wh_move"] + r.get("wh_tx", 0.0)
        out["energy_by_agent_mode"][f'{r["name"]}.{r["mode"]}'] += wh
        out["energy_total"][r["name"]] += wh
    return out


def llm_telem(run_dir):
    sj = json.load(open(os.path.join(run_dir, "scenario.json")))
    e46 = sj["scen"].get("e46", {})
    lines = rows(os.path.join(run_dir, "llm_decisions.jsonl"))
    # call-row keys read from LLMPolicy (shape from the class, never
    # assumed): t/agent/site/role/obs_sha/legal/mode + latency_ms,
    # tok_in, tok_out, n_http_tries, raw, parsed_ok, fallback, action,
    # confidence, why, reason
    per_seam = defaultdict(lambda: {"calls": 0, "tok_prompt": 0,
                                    "tok_completion": 0, "ms": [],
                                    "fallback": 0, "roles": Counter()})
    for l in lines:
        if l.get("ev") == "identity":
            continue
        s = per_seam[f'{l["agent"]}.{l["seam"]}']
        s["calls"] += 1
        s["roles"][str(l.get("role"))] += 1
        if l.get("tok_in") is not None:
            s["tok_prompt"] += l["tok_in"]
        if l.get("tok_out") is not None:
            s["tok_completion"] += l["tok_out"]
        if l.get("latency_ms") is not None:
            s["ms"].append(l["latency_ms"])
        if l.get("fallback"):
            s["fallback"] += 1
    for s in per_seam.values():
        s["ms_mean"] = (round(sum(s["ms"]) / len(s["ms"]), 1)
                        if s["ms"] else None)
        s["ms_max"] = round(max(s["ms"]), 1) if s["ms"] else None
        s["roles"] = dict(s["roles"])
        s.pop("ms")
    return {"run": run_dir, "digest": e46.get("digest"),
            "goal_met": e46.get("goal_met"), "seams": dict(per_seam),
            "participation": e46.get("participation"),
            "host": e46.get("host"), "python": e46.get("python"),
            "git_sha": e46.get("git_sha")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--llmrun", action="append", default=[])
    a = ap.parse_args()
    runs = []
    for line in open(a.manifest):
        if line.strip():
            runs.append(line.split()[1])
    # run-1 dirs of each grid (identity certified; one copy of facts):
    seen, firsts = set(), []
    for d in runs:
        for r in json.load(open(os.path.join(d, "results.json"))):
            key = (r["scenario"], r["arm"])
            if key not in seen:
                seen.add(key)
                firsts.append((key, os.path.join(d, "runs",
                                                 r["scenario"],
                                                 r["arm"].replace(":",
                                                                  "_"))))
    cells = {}
    for (scn, arm), d in sorted(firsts):
        cells[f"{scn}/{arm}"] = cell_telem(d)
    llm = [llm_telem(p) for p in a.llmrun]
    out = {"note_protocol": ("bytes = serialized PAYLOAD size the sim "
                             "models; the sim defines no framing or "
                             "protocol-overhead model, so NO on-wire "
                             "byte estimate is claimed anywhere"),
           "note_never_sent": ("never_sent rows (hold_report:*) are "
                               "explicit not-send decisions; they are "
                               "counted apart from dropped sends"),
           "note_energy": ("battery Wh are SIMULATED draws; LLM "
                           "inference energy is host-side, not in any "
                           "battery; the 80 Wh/40 s debris-clearing "
                           "cost is a DECLARED HYPOTHETICAL parameter"),
           "cells": cells, "llm_runs": llm}
    p = os.path.join(ROOT, "out", "e46_telemetry.json")
    with open(p, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True, default=dict)

    # markdown for the package (tables ride the report):
    L = ["# entry 46 telemetry (counted from ledgers, never estimated)",
         "", out["note_protocol"], "", out["note_never_sent"], "",
         out["note_energy"], "",
         "| cell | sends by kind (non-HELLO) | HELLO s/d/drop | bytes "
         "non-HELLO | never-sent (status/contact) | tasking-holds |",
         "|---|---|---|---|---|---|"]
    for k, c in cells.items():
        nonh = {kd: f"{c['sends'][kd]}/{c['delivers'][kd]}"
                for kd in KINDS if kd != "HELLO" and c["sends"][kd]}
        L.append(f"| {k} | {nonh} | {c['sends']['HELLO']}/"
                 f"{c['delivers']['HELLO']}/{c['drops']['HELLO']} | "
                 f"{sum(v for kd, v in c['bytes_sent'].items() if kd != 'HELLO')} "
                 f"| {dict(c['never_sent'])} | {c['hold_tasking']} |")
    L += ["", "## per-cell energy by mode (Wh, simulated)", ""]
    for k, c in cells.items():
        modes = {m.split(".", 1)[1]: round(v, 2)
                 for m, v in c["energy_by_agent_mode"].items() if v > 0.005}
        L.append(f"- {k}: " + ", ".join(
            f"{n}={round(c['energy_total'][n], 2)}"
            f" ({', '.join(f'{m}:{v}' for m, v in sorted(modes.items()) if m.startswith(n+'.'))})"
            for n in ("rover_a", "rover_b", "uav", "c2")
            if n in c["energy_total"]))
    if llm:
        L += ["", "## LLM inference per run (per seam: calls, tokens, "
              "latency)", ""]
        for r in llm:
            L.append(f"### {r['run']} digest={r['digest']} "
                     f"goal={r['goal_met']} host={r['host']}")
            for seam, s in sorted(r["seams"].items()):
                L.append(f"- {seam}: calls={s['calls']} "
                         f"roles={s['roles']} "
                         f"tok_prompt={s['tok_prompt']} "
                         f"tok_completion={s['tok_completion']} "
                         f"ms_mean={s['ms_mean']} ms_max={s['ms_max']} "
                         f"fallback={s['fallback']}")
            L.append(f"- participation: {r['participation']}")
    p2 = os.path.join(ROOT, "out", "e46_telemetry.md")
    open(p2, "w").write("\n".join(L) + "\n")
    print(f"E46_TELEMETRY_OK cells={len(cells)} llm_runs={len(llm)} "
          f"-> {p} , {p2}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
