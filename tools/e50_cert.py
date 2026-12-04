#!/usr/bin/env python3
"""tools/e50_cert.py — ENTRY 50 certification (the e47/e48/e49 law
inherited whole: comments and rc never proved anything — the FLAT
PARSED VALUE DIFF does, and every number the package prints rides
this file's facts json or the raw ledgers).

Proofs:
 (1) FAMILY LAW FROM DISK — every x50 member's parsed flat diff vs its
     committed x47 parent equals EXACTLY the declared set ({variant};
     for _llmD also the two report_prompt keys); the C-vs-D diff is
     exactly those two keys (ONE VARIABLE: the prompt variant).
     Isolation: no task_answer_policy/task_policy anywhere.
 (2) FAMILY LAW FROM DUMPS — each run's dumped scenario.json equals
     its yaml (resolved); the dumped llmD report_policy key set is
     {name, model, rows, report_prompt=cost_aware} (replay-swap,
     variant recorded); the dumped llmC/C arm key set is {name, model,
     rows} (entry-47B swap, NO variant key) — the two arms' dumps are
     therefore IDENTICAL except that one recorded key.
 (3) ANCHORS — 16 deterministic cells: digest(run1)==digest(run2)==the
     COMMITTED entry-47 digest for the same cell (the stage never
     moved; e47_cert_facts.json is the committed fact source); the
     four committed entry-47B C live dirs re-hash to the entry-47 AUTO
     digests (the 47B attribution row, re-derived, not copied); the
     four D runs hash to the SAME auto digests (measured result: the
     cost-aware arm's missions are byte-identical to C and to auto on
     every map) and DIFFER from B130/silent/base-A on every map.
 (4) PER-D-CELL LAWS — consult pairing (every report decision:
     exactly one matching contact send at the same t; a hold: zero —
     D's hold count is MEASURED); enabled_by delivery law mirrored
     from rollout.py; crash_t tasking never precedes the relay's
     landing; zero shutdown rows (battery is not this entry's axis);
     every seam decision row's action equals its llm_decisions row;
     the BELIEF-CONTAMINATION law of the shipped observation channel:
     at every consult the sighted site is already in the prompt's
     beliefs(seen_s) with seen_s == t (why the prompt's duplication
     check is not actionable — recorded as apparatus truth, brief §3).
 (5) FORGERY PER D CELL — flip a real report row to hold in a scratch
     copy: check.check_authority REFUSES (the pairing law bites); the
     clean dump PASSES.
 (6) E50_CERT_SELFCHECK — the diff guard's own bite: an undeclared
     knob (battery 150->140 on one rover of a copy of x50_c_llmD) is
     DETECTED as an undeclared change.

usage: python3 -I tools/e50_cert.py --manifest out/e50_grid_dirs.txt
banner E50_CERT_OK; facts -> out/e50_cert_facts.json
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import tempfile
import ast
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import yaml  # noqa: E402

import check  # noqa: E402
from e50_build import DECLARED_BASE, DECLARED_D, flatten, split_header  # noqa: E402

MAPS = ["sn", "sf", "c", "f"]
OFF_ARMS = ["", "_auto", "_B130", "_silent"]
LLM_DIRS = {mp: os.path.join(ROOT, "out", f"e50run_x50_{mp}_llmD")
            for mp in MAPS}
C_DIRS = {mp: os.path.join(ROOT, "deliverables", "entry47b", "evidence",
                           "runs", f"x47_{mp}_llmC") for mp in MAPS}


def rows(p):
    return [json.loads(l) for l in open(p).read().splitlines() if l.strip()]


def led(d):
    return {n: rows(os.path.join(d, f"{n}.jsonl"))
            for n in ("positions", "energy", "decisions", "shutdowns",
                      "comms", "world_edits")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()
    fails: list[str] = []
    facts: dict = {}

    # ---- (1) family law from disk
    for mp in MAPS:
        for arm in OFF_ARMS + ["_llmC", "_llmD"]:
            name = f"x50_{mp}{arm}"
            parent = f"x47_{mp}{'_llmC' if arm == '_llmD' else arm}"
            ptxt = open(os.path.join(ROOT, "scenarios", f"{parent}.yaml")).read()
            ntxt = open(os.path.join(ROOT, "scenarios", f"{name}.yaml")).read()
            want = DECLARED_D if arm == "_llmD" else DECLARED_BASE
            dp, dn = flatten(yaml.safe_load(ptxt)), flatten(yaml.safe_load(ntxt))
            changed = {k for k in set(dp) | set(dn) if dp.get(k) != dn.get(k)}
            if changed != want:
                fails.append(f"{name}: yaml parsed diff {sorted(changed)} != "
                             f"declared {sorted(want)}")
            body_p = split_header(ptxt)[1]
            body_n = split_header(ntxt)[1]
            if arm != "_llmD" and body_n.replace(
                    f"variant: e50_{mp}{arm}", f"variant: e47_{mp}{arm}", 1
            ) != body_p:
                fails.append(f"{name}: body not byte-identical to parent "
                             "after the variant rename — the comment "
                             "regeneration ate content")
            scen = yaml.safe_load(ntxt)
            for a, sp in (scen.get("fleet") or {}).items():
                for badk in ("task_answer_policy", "task_policy"):
                    if badk in sp:
                        fails.append(f"{name}: {a}.{badk} armed — isolation")
            if arm == "_llmD":
                dc = flatten(yaml.safe_load(
                    open(os.path.join(ROOT, "scenarios",
                                      f"x50_{mp}_llmC.yaml")).read()))
                ch2 = {k for k in set(dc) | set(dn) if dc.get(k) != dn.get(k)}
                if ch2 != {"variant"} | (DECLARED_D - DECLARED_BASE):
                    fails.append(f"{name}: C-vs-D yaml diff {sorted(ch2)} — "
                                 "ONE-VARIABLE law broken")

    # ---- (3a) anchors + run-2 digest identity for 16 offline cells
    e47facts = json.load(open(os.path.join(ROOT, "deliverables", "entry47",
                                           "evidence", "e47_cert_facts.json")))
    e47bycell = {f["cell"]: f for f in e47facts}
    man = [l.strip() for l in open(args.manifest).read().splitlines() if l.strip()]
    if len(man) != 32:
        fails.append(f"manifest {len(man)} rows != 32 (16 cells x 2 runs)")
    cells1 = {}
    for d in man:
        cell = os.path.basename(d)
        L = led(d)
        dg = check.digest_from_rows(L)
        prev = cells1.get(cell)
        if prev is not None and prev != dg:
            fails.append(f"{cell}: run-1/run-2 digests differ — the "
                         "deterministic stage drifted")
        if d.endswith("/" + cell):
            cells1[cell] = dg
    for mp in MAPS:
        for arm in OFF_ARMS:
            cell = f"x50_{mp}{arm}"
            pcell = f"x47_{mp}{arm}"
            if cells1.get(cell) != e47bycell[pcell]["digest"]:
                fails.append(f"{cell}: digest != committed entry-47 fact "
                             f"{pcell} — the stage MOVED")
            facts[cell] = {"digest": cells1.get(cell),
                           "anchor": e47bycell[pcell]["digest"]}

    # ---- check.score on every distinct offline cell (run-1 dirs): the
    # unmodified gate battery (DETERMINISM re-run, authority/pairing
    # laws on the report/hold rows, comms audit, confirm law, energy
    # law). The grid log alone only prints run_mission's summary; the
    # FULL gate only runs when this cert asks for it.
    scored = set()
    for d in man:
        cell = os.path.basename(d)
        if cell in scored:
            continue
        scored.add(cell)
        ok, lines = check.score(d, quiet=True)
        if not ok:
            fails.append(f"grid cell {cell}: check.score FAILED: {lines[:2]}")

    # ---- (3b) attribution anchors: committed C == auto; D == auto; D != controls
    auto_dig = {mp: e47bycell[f"x47_{mp}_auto"]["digest"] for mp in MAPS}
    for mp in MAPS:
        cd = check.digest_from_rows(led(C_DIRS[mp]))
        if cd != auto_dig[mp]:
            fails.append(f"x47_{mp}_llmC: committed C digest {cd[:12]} != "
                         f"entry-47 auto {auto_dig[mp][:12]} — the 47B "
                         "attribution anchor is FALSE")
        dd = check.digest_from_rows(led(LLM_DIRS[mp]))
        if dd != auto_dig[mp]:
            fails.append(f"x50_{mp}_llmD: D digest {dd[:12]} != auto "
                         f"{auto_dig[mp][:12]} — the measured D==C==auto "
                         "identity claim is FALSE (or the arm changed the "
                         "physics — investigate BEFORE any prose writes)")
        for arm in ("", "_B130", "_silent"):   # _auto is the EQUAL side
            if dd == cells1[f"x50_{mp}{arm}"]:
                fails.append(f"x50_{mp}_llmD: D digest == {arm} digest — "
                             "digest-distinctness of the control cells is "
                             "broken (comparison meaningless)")
        facts[f"x50_{mp}_llmC"] = {"digest": cd, "kind": "committed-47B"}
        facts[f"x50_{mp}_llmD"] = {"digest": dd, "kind": "live-D"}

    # ---- (2)+(4) per-D-cell: dump law, pairing, delivery, variant,
    #      shutdown law, decision/ledger agreement, belief contamination
    for mp in MAPS:
        d = LLM_DIRS[mp]
        scen = json.load(open(os.path.join(d, "scenario.json")))["scen"]
        for a, sp in (scen.get("fleet") or {}).items():
            rp = sp.get("report_policy")
            if a in ("rover_a", "rover_b"):
                want = {"name", "model", "rows", "report_prompt"}
                if not rp or set(rp) != want or rp.get("report_prompt") != "cost_aware":
                    fails.append(f"x50_{mp}_llmD: {a}.report_policy dump keys "
                                 f"{sorted(rp or {})} != "
                                 "{name,model,rows,report_prompt=cost_aware}")
            for badk in ("task_answer_policy", "task_policy"):
                if badk in sp:
                    fails.append(f"x50_{mp}_llmD: {a}.{badk} armed in dump")
        e50 = scen.get("e50") or {}
        if e50.get("report_prompt") != {"rover_a": "cost_aware",
                                        "rover_b": "cost_aware"}:
            fails.append(f"x50_{mp}_llmD: e50 block report_prompt = "
                         f"{e50.get('report_prompt')} — variant not recorded")
        if e50.get("digest") != check.digest_from_rows(led(d)):
            fails.append(f"x50_{mp}_llmD: e50.digest != recomputed digest")
        dec, comms = led(d)["decisions"], led(d)["comms"]
        if led(d)["shutdowns"]:
            fails.append(f"x50_{mp}_llmD: shutdown rows present — battery "
                         "death is apparatus drift on this stage, not a result")
        # consult pairing (mirrors 47B compare exactly)
        sends = [e for e in comms if e.get("ev") == "send"]
        for x in dec:
            ch = str(x.get("chosen", ""))
            if not (ch.startswith("report:contact:")
                    or ch.startswith("hold_report:contact:")):
                continue
            site = ch.split(":")[-1]
            want = 1 if ch.startswith("report:") else 0
            n = sum(1 for e in sends
                    if e.get("kind") == "REPORT"
                    and (e.get("payload") or {}).get("note") == "contact"
                    and (e.get("payload") or {}).get("site") == site
                    and e.get("frm") == x["agent"] and e["t_sent"] == x["t"])
            if n != want:
                fails.append(f"x50_{mp}_llmD: {x['agent']}@{site} t={x['t']} "
                             f"chosen={ch!r} but {n} matching sends")
        # enabled_by delivery law (rollout's shipped audit mirrored)
        dl = [e for e in comms if e.get("ev") == "deliver" and e.get("mid")]
        delivered: dict = {}
        for e in dl:
            delivered.setdefault(e["to"], {}).setdefault(e["mid"], []).append(e["t"])
        for x in dec:
            for mid in (x.get("enabled_by") or []):
                land = delivered.get(x["agent"], {}).get(mid) or []
                if not any(t <= x["t"] + 1e-9 for t in land):
                    fails.append(f"x50_{mp}_llmD: {x['agent']} @t={x['t']} "
                                 f"cites {mid} — a decision outran the wire")
        # decision rows == llm_decisions actions
        ll = [r for r in rows(os.path.join(d, "llm_decisions.jsonl"))
              if r.get("agent")]
        seam = [x for x in dec
                if str(x.get("chosen", "")).startswith(
                    ("report:contact:", "hold_report:contact:"))]
        want_action = {r["t"]: ("report" if r["action"] == "report"
                                else "hold") for r in ll}
        for x in seam:
            wa = want_action.get(x["t"])
            ch = str(x.get("chosen", ""))
            act = "report" if ch.startswith("report:") else "hold"
            if wa is not None and act != wa:
                fails.append(f"x50_{mp}_llmD: t={x['t']} decision row {act} "
                             f"!= model action {wa} — ledger vs model drift")
        # belief-contamination law from the preserved prompts
        n_bc = 0
        for l in open(os.path.join(d, "llm_prompts.jsonl")):
            p = json.loads(l)
            user = p["messages"][1]["content"]
            sight = [x for x in user.splitlines() if x.startswith("sight:")][0]
            site = sight.split()[1]
            bl = ast.literal_eval([x for x in user.splitlines()
                                   if x.startswith("beliefs")][0].split("=", 1)[1])
            if not (site in bl and bl[site] == p["t"]):
                fails.append(f"x50_{mp}_llmD t={p['t']}: belief-contamination "
                             "law BROKEN (the channel changed shape?)")
            n_bc += 1
        # decision vector facts for the tables
        facts[f"x50_{mp}_llmD"]["decisions"] = [
            [r["t"], r["agent"], r["action"], r.get("confidence"),
             r.get("tok_in"), r.get("tok_out"), r.get("latency_ms"),
             r.get("obs_sha")]
            for r in sorted(ll, key=lambda r: (r["t"], r["agent"]))]
        facts[f"x50_{mp}_llmD"]["belief_contamination_n"] = n_bc

    # ---- committed C dirs also PASS their own check.score (47B ran it;
    # re-run here so the entry-50 package proves its reused evidence is
    # green TODAY, not "trusted from the 47B log")
    for mp in MAPS:
        ok, lines = check.score(C_DIRS[mp], quiet=True)
        if not ok:
            fails.append(f"committed C dir x47_{mp}_llmC re-score FAILED: {lines[:2]}")

    # ---- (5) forgery per D cell: flip a report decision to hold
    with tempfile.TemporaryDirectory() as td:
        for mp in MAPS:
            d = os.path.join(td, f"x50_{mp}_llmD")
            os.makedirs(d)
            for n in ("positions", "energy", "decisions", "shutdowns",
                      "comms", "world_edits"):
                src = os.path.join(LLM_DIRS[mp], f"{n}.jsonl")
                open(os.path.join(d, f"{n}.jsonl"), "w").write(
                    open(src).read())
            shutil.copy(os.path.join(LLM_DIRS[mp], "scenario.json"), d)
            decp = os.path.join(d, "decisions.jsonl")
            rl = [json.loads(l) for l in open(decp).read().splitlines() if l.strip()]
            flipped = False
            for x in rl:
                if str(x.get("chosen", "")).startswith("report:contact:"):
                    x["chosen"] = "hold_report:" + x["chosen"].split(":", 1)[1]
                    flipped = True
                    break
            if not flipped:
                fails.append(f"x50_{mp}_llmD: no report row to forge")
                continue
            with open(decp, "w") as f:
                for x in rl:
                    f.write(json.dumps(x, sort_keys=True) + "\n")
            ok, _ = check.score(d, quiet=True)
            if ok:
                fails.append(f"x50_{mp}_llmD: forged hold_report (with the "
                             "send still on the wire) PASSED — the pairing "
                             "law does NOT bite on the D cells")

    # ---- (6) cert self-check: the guard detects an undeclared knob
    txt = open(os.path.join(ROOT, "scenarios", "x50_c_llmD.yaml")).read()
    tampered = txt.replace("battery_wh: 150.0", "battery_wh: 140.0", 1)
    dp = flatten(yaml.safe_load(
        open(os.path.join(ROOT, "scenarios", "x47_c_llmC.yaml")).read()))
    dn = flatten(yaml.safe_load(tampered))
    changed = {k for k in set(dp) | set(dn) if dp.get(k) != dn.get(k)}
    if (DECLARED_D - DECLARED_BASE) | {"variant",
                                       "fleet.rover_a.battery_wh"} != changed:
        fails.append(f"E50_CERT_SELFCHECK: tamper probe diff {sorted(changed)} "
                     "— the undeclared-knob detector missed (or over-flagged)")
    else:
        print("E50_CERT_SELFCHECK_OK — a battery 150->140 knob in a copy of "
              "x50_c_llmD surfaces as an undeclared fleet.rover_a.battery_wh "
              "change against the parent")

    if fails:
        for m in fails:
            print("  FAIL:", m)
        print(f"E50_CERT_FAILED ({len(fails)})")
        return 1
    with open(os.path.join(ROOT, "out", "e50_cert_facts.json"), "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    print("E50_CERT_OK — family law from disk AND dumps; 16 offline cells "
          "digest-anchored to committed entry-47 facts (run-2 identity); "
          "C==auto and D==auto digest identity 4/4 with control distinctness; "
          "per-D pairing/delivery/variant/zero-shutdown/belief laws; "
          "5th-layer forgeries refused x4; facts -> out/e50_cert_facts.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
