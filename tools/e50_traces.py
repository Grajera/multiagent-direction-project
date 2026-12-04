#!/usr/bin/env python3
"""tools/e50_traces.py — ENTRY 50 per-cell traces (the e47/e49 trace
law): one trace.md INSIDE each cited run dir — decision timeline, wire
timeline, knowledge chain — with the cell's ASSERTS inside the tool
(a trace that cannot check itself is decoration).

Cited dirs: the four live x50_*_llmD runs + their B130 twins (the
unchanged baseline's decision timeline, for the flip picture).

usage: python3 -I tools/e50_traces.py <run dirs...>   (banners TRACE_OK)
"""
from __future__ import annotations

import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check  # noqa: E402


def rows(p):
    return [json.loads(l) for l in open(p).read().splitlines() if l.strip()]


def trace(d):
    name = os.path.basename(d.rstrip("/"))
    fails = []
    L = {n: rows(os.path.join(d, f"{n}.jsonl"))
         for n in ("positions", "energy", "decisions", "shutdowns",
                   "comms", "world_edits")}
    dec, comms = L["decisions"], L["comms"]
    e50 = {}
    if os.path.exists(os.path.join(d, "scenario.json")):
        e50 = (json.load(open(os.path.join(d, "scenario.json")))
               ["scen"].get("e50") or {})
    L_t = []

    def add(s=""):
        L_t.append(s)

    add(f"# trace — {name}")
    add()
    if e50:
        add(f"* arm {e50.get('arm')} git {str(e50.get('git_sha'))[:10]} "
            f"host {e50.get('host')} python {e50.get('python')}")
        add(f"* report_prompt {e50.get('report_prompt')} — sysm sha "
            + ", ".join(f"{k}:{v[:12]}" for k, v in
                        (e50.get('sysm_sha') or {}).items()))
    dg = check.digest_from_rows(L)
    add(f"* digest (six ledgers, check.digest_from_rows): {dg}")
    if e50.get("digest") and e50["digest"] != dg:
        fails.append("e50.digest != recomputed digest")
    goal = [x["t"] for x in dec if x.get("chosen") == "goal_met"]
    add(f"* goal_met {goal[0] if goal else 'NEVER'}")
    add()

    # ---- seam decision timeline (dist/conf from the preserved prompts)
    pr = {}
    if os.path.exists(os.path.join(d, "llm_prompts.jsonl")):
        for p in rows(os.path.join(d, "llm_prompts.jsonl")):
            sight = [x for x in p["messages"][1]["content"].splitlines()
                     if x.startswith("sight:")][0]
            bl = ast.literal_eval([x for x in p["messages"][1]["content"]
                                   .splitlines()
                                   if x.startswith("beliefs")][0]
                                  .split("=", 1)[1])
            pr[(p["t"], p["agent"])] = (sight.split()[1],
                                        float(sight.split("site_dist_m=")[1]
                                              .split()[0]), bl)
    add("## seam decisions (report:/hold_report:contact rows)")
    add()
    n_rep = n_hold = 0
    for x in dec:
        ch = str(x.get("chosen", ""))
        if ch.startswith(("report:contact:", "hold_report:contact:")):
            act = "report" if ch.startswith("report:") else "HOLD"
            site = ch.split(":")[-1]
            dist = ""
            if (x["t"], x["agent"]) in pr:
                s_, d_, _ = pr[(x["t"], x["agent"])]
                assert s_ == site, (s_, site)
                dist = f" dist={d_:.2f} m"
            add(f"- t={x['t']:>7} {x['agent']:8s} {site:8s} {act}{dist}")
            n_rep += act == "report"
            n_hold += act == "HOLD"
    add()
    add(f"reports={n_rep} holds={n_hold}")
    add()

    # ---- wire contact timeline
    add("## optional-voice wire (note:contact REPORT sends + relays)")
    add()
    sends = [e for e in comms if e.get("ev") == "send"]
    dl = [e for e in comms if e.get("ev") == "deliver" and e.get("mid")]

    def tdel(e):
        cands = [x["t_delivered"] for x in dl
                 if x["mid"] == e["mid"] and x.get("kind") == e.get("kind")
                 and x.get("to") == e.get("to")
                 and x["t_delivered"] is not None
                 and x["t_delivered"] >= e["t_sent"] - 1e-9]
        return min(cands) if cands else None
    for e in sends:
        p = e.get("payload") or {}
        if e.get("kind") == "REPORT" and p.get("note") == "contact":
            tag = "RELAY" if p.get("relays") else "CONTACT"
            add(f"- t_sent={e['t_sent']:>7} {e['frm']:>7}->{e['to']:<6} "
                f"{tag} {p.get('site')} mid={e['mid']} "
                f"delivered={tdel(e)}")
    add()

    # ---- knowledge chain for the hangar site + the pairing asserts
    first_know = None
    rel = [e for e in sends if (e.get("payload") or {}).get("relays")
           and e.get("to") == "c2"
           and (e.get("payload") or {}).get("site") == "crash_t"]
    td = [v for v in (tdel(e) for e in rel) if v is not None]
    if td:
        first_know = min(td)
    first_task = min((x["t"] for x in dec
                      if str(x.get("chosen", "")).startswith("task:")
                      and "crash_t" in str(x.get("chosen"))), default=None)
    add("## knowledge chain (the hangar site crash_t)")
    add()
    add(f"- earliest c2-side landing of a crash_t relay: {first_know}")
    add(f"- FIRST task row naming crash_t: {first_task}")
    if first_know is not None and first_task is not None \
            and first_task < first_know:
        fails.append("crash_t tasked BEFORE c2 learned it")
    if first_know is None:
        add("- crash_t NEVER reached c2 on this arm (the voice stayed "
            "silent about it — see seam rows above)")
    add()
    for x in dec:
        ch = str(x.get("chosen", ""))
        if not ch.startswith(("report:contact:", "hold_report:contact:")):
            continue
        site = ch.split(":")[-1]
        want = 1 if ch.startswith("report:") else 0
        n = sum(1 for e in sends
                if e.get("kind") == "REPORT"
                and (e.get("payload") or {}).get("note") == "contact"
                and (e.get("payload") or {}).get("site") == site
                and e.get("frm") == x["agent"] and e["t_sent"] == x["t"])
        if n != want:
            fails.append(f"pairing: {x['agent']}@{site} t={x['t']} "
                         f"{ch!r} vs {n} sends")
    for x in dec:
        for mid in (x.get("enabled_by") or []):
            land = [e["t"] for e in dl if e["mid"] == mid
                    and e.get("to") == x["agent"]]
            if not any(t <= x["t"] + 1e-9 for t in land):
                fails.append(f"delivery: {x['agent']} t={x['t']} cites "
                             f"{mid} never delivered by then")

    with open(os.path.join(d, "trace.md"), "w") as f:
        f.write("\n".join(L_t) + "\n")
    return fails


def main() -> int:
    bad = 0
    for d in sys.argv[1:]:
        f = trace(d)
        if f:
            print(f"TRACE_FAILED {os.path.basename(d)}: {f}")
            bad += 1
        else:
            print(f"TRACE_OK {os.path.basename(d)} (trace.md inside)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
