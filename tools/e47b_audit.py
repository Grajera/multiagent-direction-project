#!/usr/bin/env python3
"""tools/e47b_audit.py — ENTRY 47B claim audit (house law: every number
the package states is RE-DERIVED from raw ledgers by an independent
code path, and the literal must also APPEAR in the package prose).

Reads ONLY: deliverables/entry47b/evidence/** (the committed run dirs,
B130 grid dirs, HPC evidence, tables, logs) + the COMMITTED entry-47
package (evidence/e47_cert_facts.json for the grid-side facts) + the
committed scenarios/*.yaml (matched configs). It never re-runs the sim
and never reads out/. E47B_AUDIT_OK only when every claim's computed
value equals the expected value AND its literal appears in the docs
(whitespace-collapsed).

usage: python3 -I tools/e47b_audit.py [pkg_dir]
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = sys.argv[1] if len(sys.argv) > 1 else "deliverables/entry47b"
PKG = os.path.join(ROOT, PKG)
EV = os.path.join(PKG, "evidence")
E47 = os.path.join(ROOT, "deliverables", "entry47", "evidence")

sys.path.insert(0, os.path.join(ROOT, "src"))
import check  # noqa: E402

MAPS = ["sn", "sf", "c", "f"]
fails: list[str] = []
n_claims = 0


def rows(p):
    return [json.loads(l) for l in open(p).read().splitlines()
            if l.strip()]


def led(d):
    return {k: rows(os.path.join(d, f"{k}.jsonl"))
            for k in ("positions", "energy", "decisions", "shutdowns",
                      "comms", "world_edits")}


def claim(label, computed, expected, doc_literal=None, docs=None,
          file_literal=None, file=None):
    global n_claims
    n_claims += 1
    if computed != expected:
        fails.append(f"{label}: computed {computed!r} != {expected!r}")
    if doc_literal is not None:
        txt = " ".join(" ".join(open(os.path.join(PKG, d)).read().split())
                       for d in (docs or ["RESULTS.md", "CONCLUSIONS.md"]))
        lit = " ".join(doc_literal.split())
        if lit not in txt:
            fails.append(f"{label}: literal {lit!r} NOT in package docs")
    if file_literal is not None:
        txt = " ".join(open(os.path.join(EV, file)).read().split())
        lit = " ".join(file_literal.split())
        if lit not in txt:
            fails.append(f"{label}: literal {lit!r} NOT in {file}")


def landing(dl, send):
    cands = [e["t_delivered"] for e in dl
             if e["mid"] == send["mid"] and e.get("kind") == send.get("kind")
             and e.get("to") == send.get("to")
             and e.get("t_delivered") is not None
             and e["t_delivered"] >= send["t_sent"] - 1e-9]
    return min(cands) if cands else None


def seam(dec):
    out = []
    for r in dec:
        ch = str(r.get("chosen", ""))
        if ch.startswith("report:contact:") or ch.startswith(
                "hold_report:contact:"):
            out.append((r["agent"], ch.split(":")[-1],
                        "R" if ch.startswith("report") else "H", r["t"]))
    return sorted(out)


# ---- committed entry-47 facts (independent grid-side source) ------
facts47 = json.load(open(os.path.join(E47, "e47_cert_facts.json")))
fa = {(f["map"], f["arm"]): f for f in facts47}

# ---- per-C-run evidence -------------------------------------------
all_calls = []
per_run = {}
for mp in MAPS:
    d = os.path.join(EV, "runs", f"x47_{mp}_llmC")
    L = led(d)
    ll = [r for r in rows(os.path.join(d, "llm_decisions.jsonl"))
          if r.get("agent")]
    all_calls += ll
    comms = L["comms"]
    sends = [e for e in comms if e.get("ev") == "send"]
    dl = [e for e in comms if e.get("ev") == "deliver" and e.get("mid")]
    dg = check.digest_from_rows(L)
    per_run[mp] = {
        "L": L, "ll": ll, "sends": sends, "dl": dl, "digest": dg,
        "bytes": sum(int(e.get("bytes") or 0) for e in sends
                     if e.get("kind") != "HELLO"),
        "dropped": sum(1 for e in comms if e.get("ev") == "drop"),
    }
    # digest identity vs the COMMITTED auto-arm facts; C != B130/silent
    claim(f"{mp} digest == committed auto", dg,
          fa[(f"x47_{mp}", "auto")]["digest"],
          doc_literal=dg, docs=["RESULTS.md"])
    for arm in ("B130", "silent"):
        claim(f"{mp} digest != committed {arm}",
              dg != fa[(f"x47_{mp}", arm)]["digest"], True)
    # cost equality C == auto from committed facts
    claim(f"{mp} C non-HELLO bytes == auto bytes",
          per_run[mp]["bytes"], fa[(f"x47_{mp}", "auto")]["comms_bytes_non_hello"])
    claim(f"{mp} C drops == auto drops", per_run[mp]["dropped"],
          fa[(f"x47_{mp}", "auto")]["comms_dropped"])
    ea = {}
    for e in L["energy"]:
        if e.get("name") is None:
            continue
        w = ea.setdefault(e["name"], {"by_mode": {}})
        m = e.get("mode", "?")
        w["by_mode"][m] = w["by_mode"].get(m, 0.0) + (
            (e.get("wh_move", 0.0) or 0.0) + (e.get("wh_tx", 0.0) or 0.0))
    claim(f"{mp} C rover_a drive == auto drive (Wh 2dp)",
          round(ea["rover_a"]["by_mode"].get("drive", 0.0), 2),
          round(fa[(f"x47_{mp}", "auto")]["energy"]["rover_a"]["by_mode"]
                .get("drive", 0.0), 2))
    # knowledge laws
    rel = [e for e in sends
           if (e.get("payload") or {}).get("relays") and e.get("to") == "c2"
           and (e.get("payload") or {}).get("site") == "crash_t"]
    claim(f"{mp} crash_t relay delivered @100.220625",
          round(min(landing(dl, e) for e in rel), 6), 100.220625)
    tkt = min(x["t"] for x in L["decisions"]
              if str(x.get("chosen", "")).startswith("task:")
              and "crash_t" in str(x.get("chosen")))
    claim(f"{mp} first crash_t task @102.0 after relay", tkt, 102.0)
    claim(f"{mp} goal_met @290.0",
          [x["t"] for x in L["decisions"]
           if x.get("chosen") == "goal_met"][0], 290.0)
    # first t=1 rover->uav contact landing (the exact literal quoted)
    ct1 = [e for e in sends if e.get("frm") == "rover_b" and e["t_sent"] == 1.0
           and e.get("kind") == "REPORT"
           and (e.get("payload") or {}).get("note") == "contact"]
    claim(f"{mp} t=1 report rover->uav landing", landing(dl, ct1[0]),
          1.3089583333333334)

# ---- C-wide aggregates --------------------------------------------
claim("total live calls == 12", len(all_calls), 12,
      doc_literal="12 live calls across 4 maps")
claim("fallbacks 0 AND content retries 0",
      (sum(1 for r in all_calls if r.get("fallback")),
       sum(1 for r in all_calls if not r.get("parsed_ok"))), (0, 0),
      doc_literal="0 fallbacks, 0 content retries")
claim("all 12 actions == report",
      sorted(set(r["action"] for r in all_calls)), ["report"],
      doc_literal="12/12 reports, 0/12 holds")
claim("C seam-hold decisions == 0 (0/12 holds)",
      sum(1 for mp in MAPS for x in per_run[mp]["L"]["decisions"]
          if str(x.get("chosen", "")).startswith("hold_report:contact:")), 0,
      doc_literal="0/12 holds")
claim("select notes == calls (12 selects)",
      sum(1 for mp in MAPS for l in
          rows(os.path.join(EV, "runs", f"x47_{mp}_llmC", "notes.jsonl"))
          if l.get("rule", "").endswith(".select")), 12,
      doc_literal="selects==calls==EXERCISED 12/12")
tok_in = sum(r.get("tok_in") or 0 for r in all_calls)
tok_out = sum(r.get("tok_out") or 0 for r in all_calls)
claim("prompt tokens 5246 / completion 732", (tok_in, tok_out), (5246, 732),
      doc_literal="5246 prompt tokens, 732 completion tokens")
lats = [r["latency_ms"] for r in all_calls if r.get("latency_ms")]
claim("latency min 252.445 / max 430.255", (min(lats), max(lats)),
      (252.445, 430.255), doc_literal="252.445")
conf = [r.get("confidence") for r in all_calls]
claim("confidence range 0.95-0.99", (min(conf), max(conf)), (0.95, 0.99),
      doc_literal="Confidence 0.95-0.99")
per_tok = {mp: (sum(r.get("tok_in") or 0 for r in per_run[mp]["ll"]),
                sum(r.get("tok_out") or 0 for r in per_run[mp]["ll"]))
           for mp in MAPS}
claim("per-run tok pairs (T3/T7)", per_tok,
      {"sn": (1310, 186), "sf": (1311, 185), "c": (1313, 175),
       "f": (1312, 186)},
      file_literal="1310/186", file="e47_results_tables.md")

# ---- preserved prompts: sight distances + identity + endpoints ----
DIST = {"sn": {1.0: "111.79", 158.0: "217.61", 244.0: "1.4"},
        "sf": {1.0: "200.16", 187.0: "218.64", 244.0: "1.4"},
        "c": {1.0: "111.79", 207.0: "217.94", 244.0: "1.4"},
        "f": {1.0: "200.16", 205.0: "218.57", 244.0: "1.4"}}
ports = {"rover_a": "8002", "rover_b": "8003"}
nprompt = 0
for mp in MAPS:
    d = os.path.join(EV, "runs", f"x47_{mp}_llmC")
    pr = rows(os.path.join(d, "llm_prompts.jsonl"))
    nprompt += len(pr)
    obsp = sorted(r["obs_sha"] for r in pr)
    obsl = sorted(r["obs_sha"] for r in per_run[mp]["ll"])
    claim(f"{mp} prompt obs_sha == ledger obs_sha", obsp, obsl)
    for r in pr:
        for line in r["messages"][1]["content"].splitlines():
            if line.startswith("sight:"):
                got = line.split("site_dist_m=")[1].split()[0]
                want = DIST[mp][r["t"]]
                claim(f"{mp} {r['agent']} t={r['t']} sight dist",
                      got, want, doc_literal=want, docs=["RESULTS.md"])
        claim(f"{mp} prompt endpoint port {r['agent']}",
              r["endpoint"].split(":")[2].split("/")[0], ports[r["agent"]])
claim("12 prompts preserved", nprompt, 12,
      doc_literal="12 prompts", docs=["BRIEFING.md"])
# yaml endpoint/model law (matched configs, committed scenarios)
for mp in MAPS:
    y = open(os.path.join(ROOT, "scenarios", f"x47_{mp}_llmC.yaml")).read()
    claim(f"x47_{mp}_llmC yaml endpoints+model",
          ("http://127.0.0.1:8002/v1/chat/completions" in y
           and "http://127.0.0.1:8003/v1/chat/completions" in y
           and "Qwen3-4B-Instruct-2507-Q4" in y), True)

# ---- isolation: executor seams dark in the dumped configs ---------
for mp in MAPS:
    scen = json.load(open(os.path.join(
        EV, "runs", f"x47_{mp}_llmC", "scenario.json")))["scen"]
    armed = [f"{a}.{k}" for a, s in (scen.get("fleet") or {}).items()
             for k in ("task_answer_policy", "task_policy") if k in s]
    claim(f"{mp} isolation (no executor seam)", armed, [],
          doc_literal="task_answer_policy/task_policy objects armed")

# ---- grid-side deltas from COMMITTED entry-47 facts ---------------
for mp, lit in [("sn", "1840 vs 1614"), ("c", "2241 vs 2015"),
                ("sf", "1839 vs 1134"), ("f", "2240 vs 1587")]:
    a = fa[(f"x47_{mp}", "auto")]["comms_bytes_non_hello"]
    b = fa[(f"x47_{mp}", "B130")]["comms_bytes_non_hello"]
    claim(f"{mp} C-B130 bytes delta", a - b,
          {"sn": 226, "c": 226, "sf": 705, "f": 653}[mp],
          doc_literal=lit)
    da = fa[(f"x47_{mp}", "auto")]["comms_dropped"]
    db = fa[(f"x47_{mp}", "B130")]["comms_dropped"]
    claim(f"{mp} C-B130 drops delta", da - db,
          {"sn": 0, "c": 0, "sf": 48, "f": 1}[mp])
    wa = round(fa[(f"x47_{mp}", "auto")]["energy"]["rover_a"]["by_mode"]
               .get("drive", 0.0), 2)
    wb = round(fa[(f"x47_{mp}", "B130")]["energy"]["rover_a"]["by_mode"]
               .get("drive", 0.0), 2)
    claim(f"{mp} C-B130 drive delta (Wh)", round(wa - wb, 2),
          {"sn": 0.02, "c": 0.02, "sf": 5.96, "f": 1.04}[mp],
          doc_literal={"sf": "5.96 vs 0.00", "f": "6.58 vs 5.54",
                       "sn": "4.98 vs 4.96", "c": "6.63 vs 6.61"}[mp])
claim("goal 290.0 in ALL 16 committed arm-cells",
      all(f["goal_t"] == 290.0 for f in facts47), True,
      doc_literal="goal_t 290.0 in ALL 16 arm-cells",
      docs=["RESULTS.md", "CONCLUSIONS.md", "CHECKLIST.md"])

# ---- seam flips: C (evidence runs) vs B130 (evidence grids) -------
EXP_FLIP = {  # (aligned-key flips, C-only consults, B130-only consults)
    "sn": ([("rover_a", "crash_t", 158.0)], [], []),
    "c": ([("rover_a", "crash_s", 207.0)], [], []),
    "sf": ([("rover_b", "crash_t", 1.0)], [("rover_a", "crash_t", 187.0)],
           [("rover_a", "crash_n", 245.0)]),
    "f": ([("rover_b", "crash_t", 1.0)], [("rover_a", "crash_s", 205.0)],
          [("rover_a", "crash_s", 195.0)]),
}
DOC_FLIP = {"sn": "rover_a@crash_t@158.0", "c": "rover_a@crash_s@207.0",
            "sf": "200.16 m hangar sighting, C reported",
            "f": "200.16 m hangar sighting, C reported"}
for mp in MAPS:
    Ck = {(a, s, t): v for (a, s, v, t)
          in seam(per_run[mp]["L"]["decisions"])}
    Bk = {(a, s, t): v for (a, s, v, t)
          in seam(led(os.path.join(EV, "grids",
                                   f"x47_{mp}_B130"))["decisions"])}
    common = set(Ck) & set(Bk)
    got = (sorted(k for k in common if Ck[k] != Bk[k]),
           sorted(set(Ck) - set(Bk)), sorted(set(Bk) - set(Ck)))
    claim(f"{mp} C-vs-B130 seam diff structure", got, EXP_FLIP[mp],
          doc_literal=DOC_FLIP[mp])

# ---- HPC evidence files -------------------------------------------
mls = open(os.path.join(EV, "hpc", "e47b_hpc_model_and_serverlogs.txt")).read()
sz = [int(l.split()[4]) for l in mls.splitlines()
      if ".gguf" in l and l.startswith("-")]
claim("gguf ls line size column == 2497280448", sz, [2497280448],
      doc_literal="2497280448",
      docs=["BRIEFING.md", "RESULTS.md"])
hold = open(os.path.join(EV, "hpc", "e47b_hold_1887.out")).read()
claim("hold: THREE_SERVERS_UP + cancel 11:51:35 + 3x 4170 MiB",
      ("THREE_SERVERS_UP" in hold
       and "CANCELLED AT 2026-12-04T11:51:35" in hold
       and hold.count("4170 MiB") == 3), True,
      doc_literal="4170 MiB")
sac = open(os.path.join(EV, "hpc", "e47b_sacct_1887.txt")).read()
claim("sacct: job 1887 debug partition adrian",
      ("1887" in sac and "debug" in sac and "adrian" in sac), True,
      doc_literal="1887")
con = open(os.path.join(EV, "hpc",
                        "e47b_hpc_console_20261204_114725.log")).read()
claim("console: 4x E47_RUN_OK, participation, queue empty, cleanup",
      (con.count("E47_RUN_OK") == 4
       and "queue verified empty, tunnel closed" in con
       and "CLEANUP" in con and "11:47:25" in con), True,
      doc_literal="queue verified", docs=["BRIEFING.md", "RESULTS.md"])

# ---- logs: offline re-score, gates, pytest -------------------------
claim("offline re-score SCORE_OK x4",
      open(os.path.join(EV, "e47b_rescore_all.log")).read().count("SCORE_OK"),
      4, doc_literal="re-scored OFFLINE", docs=["BRIEFING.md"])
gb = (open(os.path.join(EV, "gates", "gate_battery.log")).read()
      + open(os.path.join(EV, "gates", "gate_battery_missing4.log")).read())
for banner in ("AGENT_CHECK_OK", "UAV_CHECK_OK", "C2_CHECK_OK",
               "COMMS_CHECK_OK", "ROLLOUT_CHECK_OK",
               "RUN_MISSION_CHECK_OK (55", "CHECK_CHECK_OK (26",
               "AUTHORITY_CHECK_OK (44", "CAPABILITY_CHECK_OK (11",
               "POLICY_CHECK_OK (76"):
    claim(f"gate battery: {banner}", banner in gb, True,
          doc_literal=banner.split(" (")[0], docs=["BRIEFING.md"])
pv = open(os.path.join(EV, "e47b_pytest_venv_full.log")).read()
claim("pytest venv FULL 376 passed RC=0",
      ("376 passed" in pv and "RC=0" in pv), True)
ph = open(os.path.join(EV, "e47b_pytest_halves.log")).read()
claim("pytest halves 222+7 / 135+1, RC 0+0",
      ("222 passed, 7 skipped" in ph and "135 passed, 1 skipped" in ph
       and "RC1=0" in ph and "RC2=0" in ph), True)

# ---- energy wording: package NEVER says energy is measured ---------
allpkg = " ".join(open(os.path.join(PKG, f)).read()
                  for f in ("RESULTS.md", "CONCLUSIONS.md", "BRIEFING.md",
                            "CHECKLIST.md"))
# every occurrence of "physically measured" in the docs must be a
# NEGATION (the package may name the prohibition, never invoke it)
low = allpkg.lower()
pos = [i for i in range(len(low)) if low.startswith("physically measured", i)]
neg = sum(1 for i in pos
          if re.search(r"(never|not)\s*\"?\s*$", low[max(0, i - 30):i]))
claim("every 'physically measured' mention is negated; energy SIMULATED",
      neg, len(pos))

if fails:
    for m in fails:
        print("  FAIL:", m)
    print(f"E47B_AUDIT_FAILED ({len(fails)} of {n_claims} claims)")
    sys.exit(1)
print(f"E47B_AUDIT_OK — {n_claims} claims re-derived from the committed "
      "evidence + entry-47 committed facts by an independent path; every "
      "literal present in the package docs")
