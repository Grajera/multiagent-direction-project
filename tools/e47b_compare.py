#!/usr/bin/env python3
"""tools/e47b_compare.py — ENTRY 47B (brief §3+§4): the MATCHED A/B/C
comparison — A = deterministic automatic reporting (`_auto` grid cells),
B = selective deterministic reporting (`_B130`), C = selective LLM
reporting (the four live `*_llmC` runs) — EVERY number derived from RAW
LEDGERS ONLY (never from the cert facts file, which the audit tool
separately owns), with the brief §2 laws ASSERTED per C run:

  CONSULT PAIRING: every report decision (decisions.jsonl, chosen
    "report:contact:<site>") has EXACTLY ONE matching wire send
    (kind=REPORT, payload.note=contact, payload.site=<site>, frm=agent,
    t_sent=t); every hold decision has ZERO matching sends at its t —
    a withheld message is a DECISION row and ZERO transmitted bytes.
    (C's hold count is MEASURED (it is zero), never assumed.)
  DELIVERY LAW: the uav's first forward of a contact (decision row
    enabled_by the contact's mid) is at t >= that mid's t_delivered;
    for crash_t — the one site the uav can never see from the air —
    the FIRST task row naming crash_t is at t >= the crash_t relay-to-
    c2 t_delivered (~100.22 under the declared 0..100 cut): hierarchy
    knowledge moves ONLY after lawful delivery.
  DIGEST IDENTITY (attribution proof): C == auto per map (the live
    model's mission is the auto arm's mission byte-for-byte over the
    physics+wire ledgers), C != B130, C != silent — all re-derived
    here with check.digest_from_rows, the cert's own law.
  ISOLATION LAW: the dumped scenario.json fleet carries NO
    task_answer_policy / task_policy anywhere (one reasoning layer).

Metrics per map x arm (brief §4): sends / delivered / dropped, contact
reports, holds, serialized payload bytes total + non-HELLO, contact
report send->deliver latency and c2-relay latency (the store-and-
forward cost), per-agent SIMULATED energy (Wh by mode; SIMULATED, not
physically measured — declared), goal_met, digests; LLM calls / tokens /
latency ride the llm_decisions ledger for C only (inference telemetry
measured at the SERVER, kept separate from simulated energy).

Emits out/e47b_compare_facts.json + out/e47b_tables.md (the package's
comparison tables, GENERATED). Banner E47B_COMPARE_OK only if every
assertion holds.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check  # noqa: E402

MAPS = ["sn", "sf", "c", "f"]
ARMS = {"auto": "x47_%s_auto", "B130": "x47_%s_B130",
        "silent": "x47_%s_silent"}


def rows(path: str) -> list[dict]:
    out = []
    with open(path) as f:
        for l in f.read().splitlines():
            if l.strip():
                out.append(json.loads(l))
    return out


def led(d: str) -> dict:
    return {name: rows(os.path.join(d, f"{name}.jsonl"))
            for name in ("positions", "energy", "decisions", "shutdowns",
                         "comms", "world_edits")}


def metrics(d: str, llm_dir: bool) -> dict:
    L = led(d)
    comms, dec = L["comms"], L["decisions"]
    # NOTE the mid quirk (rollout.py's own audit law): a HELLO can REUSE
    # the mid of an earlier point-send, so ANY (mid,kind,to) can have
    # SEVERAL legit deliver rows. Latencies pair a SEND with its OWN
    # landing: same mid AND kind AND recipient, earliest at/after t_sent.
    dl = [e for e in comms if e.get("ev") == "deliver" and e.get("mid")]

    def tdel(send):
        cands = [e["t_delivered"] for e in dl
                 if e["mid"] == send["mid"] and e.get("kind") ==
                 send.get("kind") and e.get("to") == send.get("to")
                 and e.get("t_delivered") is not None
                 and e["t_delivered"] >= send["t_sent"] - 1e-9]
        return min(cands) if cands else None

    rep = [x for x in dec if str(x.get("chosen", "")).startswith(
        "report:contact:")]
    hold = [x for x in dec if str(x.get("chosen", "")).startswith(
        "hold_report:contact:")]
    sends = [e for e in comms if e.get("ev") == "send"]
    contact_sends = [e for e in sends if e.get("kind") == "REPORT"
                     and (e.get("payload") or {}).get("note") == "contact"]

    # contact REPORT legs, SPLIT honestly: the rover->uav hand leg vs
    # every uav->c2 uplink (the uav's OWN upward contact report AND the
    # relay of a rover's — the [c2,uav] cut lands on the uplink).
    rep_direct = sorted(tdel(e) - e["t_sent"] for e in contact_sends
                        if e["frm"].startswith("rover")
                        and tdel(e) is not None)
    rep_up = sorted(tdel(e) - e["t_sent"] for e in contact_sends
                    if e["frm"] == "uav" and tdel(e) is not None)

    ea = {}
    for e in L["energy"]:
        a = e.get("name")
        if a is None:
            continue
        w = ea.setdefault(a, {"wh_move": 0.0, "wh_tx": 0.0,
                              "wh_left": None, "by_mode": {}})
        w["wh_move"] += e.get("wh_move", 0.0) or 0.0
        w["wh_tx"] += e.get("wh_tx", 0.0) or 0.0
        w["wh_left"] = e.get("wh_left", w["wh_left"])
        m = e.get("mode", "?")
        w["by_mode"][m] = w["by_mode"].get(m, 0.0) + (
            (e.get("wh_move", 0.0) or 0.0) + (e.get("wh_tx", 0.0) or 0.0))

    goal = [x["t"] for x in dec if x.get("chosen") == "goal_met"]

    m = {
        "digest": check.digest_from_rows(L),
        "goal_t": goal[0] if goal else None,
        "sends": len(sends),
        "delivered": sum(1 for e in comms if e.get("ev") == "deliver"),
        "dropped": sum(1 for e in comms if e.get("ev") == "drop"),
        "bytes_total": sum(int(e.get("bytes") or 0) for e in sends),
        "bytes_non_hello": sum(int(e.get("bytes") or 0) for e in sends
                               if e.get("kind") != "HELLO"),
        "seam_reports": len(rep), "seam_holds": len(hold),
        "wire_contact_reports": len(contact_sends),
        "report_direct_max_s": rep_direct[-1] if rep_direct else None,
        "report_uplink_max_s": rep_up[-1] if rep_up else None,
        "energy": ea,
    }
    if llm_dir:
        ll = [r for r in rows(os.path.join(d, "llm_decisions.jsonl"))
              if r.get("agent")]
        lat = [r["latency_ms"] for r in ll if r.get("latency_ms")]
        m["llm"] = {
            "calls": len(ll),
            "fallbacks": sum(1 for r in ll if r.get("fallback")),
            "content_retries": sum(1 for r in ll if not r["parsed_ok"]),
            "tok_in": sum(r.get("tok_in") or 0 for r in ll),
            "tok_out": sum(r.get("tok_out") or 0 for r in ll),
            "ms_mean": round(sum(lat) / len(lat), 1) if lat else None,
            "ms_min": min(lat) if lat else None,
            "ms_max": max(lat) if lat else None,
            "conf_min": min(r.get("confidence") or 0 for r in ll),
            "conf_max": max(r.get("confidence") or 0 for r in ll),
        }
    return m, L


def assert_c_laws(name: str, L: dict) -> list[str]:
    fails = []
    dec, comms = L["decisions"], L["comms"]
    sends = [e for e in comms if e.get("ev") == "send"]
    dl = [e for e in comms if e.get("ev") == "deliver" and e.get("mid")]

    # the shipped audit law, mirrored EXACTLY (rollout.py:555-573): a
    # cite is CLEAN when ANY delivery of that mid to the DECIDING agent
    # landed at/before the decision (HELLO mid-reuse quirk accommodated)
    delivered: dict[str, dict[str, list[float]]] = {}
    for e in dl:
        delivered.setdefault(e["to"], {}).setdefault(e["mid"], []).append(
            e["t"])
    for x in dec:
        for mid in (x.get("enabled_by") or []):
            land = delivered.get(x["agent"], {}).get(mid) or []
            if not any(t <= x["t"] + 1e-9 for t in land):
                fails.append(f"{name}: {x['agent']} @t={x['t']} cites "
                             f"{mid} (deliveries {land or 'NEVER'}) — "
                             "a decision outran the wire that made it "
                             "lawful")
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
            fails.append(f"{name}: {x['agent']}@{site} t={x['t']} chosen="
                         f"{ch!r} but {n} matching contact sends "
                         f"(law: report=>exactly 1, hold=>ZERO bytes)")
    # crash_t knowledge law (the one aerial-blind site, every map):
    # the FIRST task row naming crash_t is at/after the earliest
    # pair-matched landing of a crash_t relay to c2 — the hierarchy
    # acts on the hangared site only after lawful delivery.
    def landing(send):
        cands = [e["t_delivered"] for e in dl
                 if e["mid"] == send["mid"]
                 and e.get("kind") == send.get("kind")
                 and e.get("to") == send.get("to")
                 and e.get("t_delivered") is not None
                 and e["t_delivered"] >= send["t_sent"] - 1e-9]
        return min(cands) if cands else None
    ct = "crash_t"
    ct_rep = [e for e in sends
              if e.get("kind") == "REPORT"
              and (e.get("payload") or {}).get("note") == "contact"
              and (e.get("payload") or {}).get("site") == ct]
    if ct_rep:
        rel = [e for e in sends
               if (e.get("payload") or {}).get("relays")
               and e.get("to") == "c2"
               and (e.get("payload") or {}).get("site") == ct]
        rel_td = [v for v in (landing(e) for e in rel) if v is not None]
        if rel_td:
            first_know = min(rel_td)
            task_t = [x["t"] for x in dec
                      if str(x.get("chosen", "")).startswith(
                          f"task:") and ct in str(x.get("chosen"))]
            if task_t and min(task_t) < first_know:
                fails.append(f"{name}: crash_t tasked at {min(task_t)} "
                             f"BEFORE c2 learned it at {first_know}")
    # isolation: dumped scenario.json fleet dark on executor seams
    with open(os.path.join(ROOT, "out", f"e47run_{name}",
                           "scenario.json")) as f:
        scen = json.load(f)["scen"]
    for a, s in (scen.get("fleet") or {}).items():
        for k in ("task_answer_policy", "task_policy"):
            if k in s:
                fails.append(f"{name}: {a}.{k} armed in the dump — "
                             "two reasoning layers")
    return fails


def main() -> int:
    fails: list[str] = []
    facts = {}
    for mp in MAPS:
        row = {}
        for arm, tmpl in ARMS.items():
            d = os.path.join(ROOT, "out", "e47_g1_run1", tmpl % mp)
            m, _ = metrics(d, False)
            row[arm] = m
        cdir = os.path.join(ROOT, "out", f"e47run_x47_{mp}_llmC")
        m, L = metrics(cdir, True)
        fails += assert_c_laws(f"x47_{mp}_llmC", L)
        row["llmC"] = m
        # attribution identities (recomputed here, not copied)
        if row["llmC"]["digest"] != row["auto"]["digest"]:
            fails.append(f"x47_{mp}: C digest != auto digest — the "
                         "byte-identity attribution claim is FALSE")
        for arm in ("B130", "silent"):
            if row["llmC"]["digest"] == row[arm]["digest"]:
                fails.append(f"x47_{mp}: C digest == {arm} digest — the "
                             "ablation rows would be meaningless")
        facts[mp] = row
    with open(os.path.join(ROOT, "out", "e47b_compare_facts.json"),
              "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)

    # ---- the package tables (GENERATED numbers)
    T = []

    def add(s=""):
        T.append(s)

    add("## T5 — matched A/B/C per map (RAW ledgers; A=auto, B=B130, "
        "C=live llmC)")
    add()
    add("seam reports/holds = the ARM's decisions (decisions.jsonl "
        "report:/hold_report:contact rows); wire contact = every "
        "note:contact REPORT send, INCLUDING the uav's own mandatory "
        "upward contact reports (no seam decision behind those); the "
        "[c2,uav] uplink cut (0..100 declared) lands on every uav->c2 "
        "leg — hence the ~98 s max uplink latency on reporting arms "
        "(store-and-forward) vs ~0.3 s post-cut.")
    add()
    add("| map | arm | goal_t | sends | delivered | dropped | seam "
        "rep/hold | wire contact | bytes non-HELLO | rep rover->uav "
        "max s | rep uav->c2 max s | digest12 |")
    add("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for mp in MAPS:
        for arm in ("auto", "B130", "silent", "llmC"):
            m = facts[mp][arm]
            add(f"| x47_{mp} | {arm} | {m['goal_t']} | {m['sends']} | "
                f"{m['delivered']} | {m['dropped']} | "
                f"{m['seam_reports']}/{m['seam_holds']} | "
                f"{m['wire_contact_reports']} | "
                f"{m['bytes_non_hello']} | "
                f"{round(m['report_direct_max_s'], 3) if m['report_direct_max_s'] is not None else '-'} | "
                f"{round(m['report_uplink_max_s'], 3) if m['report_uplink_max_s'] is not None else '-'} | "
                f"{m['digest'][:12]} |")
    add()
    add("## T6 — SIMULATED energy per agent (Wh; ledger by-mode; "
        "NOT physically measured)")
    add()
    add("| map | arm | rover_a drive | rover_a left | rover_b drive | "
        "rover_b push | rover_b left | uav hover | uav left |")
    add("|---|---|---|---|---|---|---|---|---|")
    for mp in MAPS:
        for arm in ("auto", "B130", "silent", "llmC"):
            e = facts[mp][arm]["energy"]
            add(f"| x47_{mp} | {arm} | {e['rover_a']['by_mode'].get('drive', 0.0):.2f} | "
                f"{e['rover_a']['wh_left']:.2f} | "
                f"{e['rover_b']['by_mode'].get('drive', 0.0):.2f} | "
                f"{e['rover_b']['by_mode'].get('push_debris', 0.0):.2f} | "
                f"{e['rover_b']['wh_left']:.2f} | "
                f"{e['uav']['by_mode'].get('hover', 0.0):.2f} | "
                f"{e['uav']['wh_left']:.2f} |")
    add()
    add("## T7 — LLM inference telemetry (C runs; measured at the "
        "server; separate from simulated energy)")
    add()
    add("| run | calls | fallback | tok in/out | ms mean/min/max | "
        "confidence min-max |")
    add("|---|---|---|---|---|---|")
    for mp in MAPS:
        m = facts[mp]["llmC"]["llm"]
        add(f"| x47_{mp}_llmC | {m['calls']} | {m['fallbacks']} | "
            f"{m['tok_in']}/{m['tok_out']} | {m['ms_mean']}/{m['ms_min']}/"
            f"{m['ms_max']} | {m['conf_min']}-{m['conf_max']} |")
    with open(os.path.join(ROOT, "out", "e47b_tables.md"), "w") as f:
        f.write("\n".join(T) + "\n")

    if fails:
        for m in fails:
            print("  FAIL:", m)
        print(f"E47B_COMPARE_FAILED ({len(fails)})")
        return 1
    print(f"E47B_COMPARE_OK — {len(MAPS)} maps x 4 arms from raw ledgers; "
          "C==auto digest identity on every map; consult-pairing, "
          "delivery, isolation laws asserted; tables+facts written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
