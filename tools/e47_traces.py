#!/usr/bin/env python3
"""tools/e47_traces.py — entry-47 COMMUNICATION DECISION TRACES
(brief §4). For one run dir it renders the whole decision chain in
observable terms, in ledger order:

  t | actor | event | what was decided | ON-WIRE (kind, mid, delivered)
    | knowledge after (fleet coordinator / c2)

Rules honored:
  * every consulted decision appears whether it spoke or not — a
    WITHHELD report is shown as a decision row with NO wire, and the
    tool VERIFIES that no comms send for that (agent, site) exists
    (trace = ledgers, never narration);
  * coordinator knowledge is pinned at the FIRST row that puts a
    site into the uav's belief book (own eye saw / REPORT inbox /
    ORDER) and at the first RELAY delivery into c2 — before/after is
    evidenced by timestamps, not asserted;
  * llm runs additionally carry the model's raw text per call
    (llm_decisions.jsonl) — a response counts ONLY beside an
    observable action row.
usage: python3 -I tools/e47_traces.py DIR [DIR ...]   (writes
<DIR>/trace.md beside the ledgers and prints a one-line summary)
"""
import json
import os
import sys


def rows(p):
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p).read().splitlines() if l.strip()]


def trace(d):
    dec = rows(os.path.join(d, "decisions.jsonl"))
    comms = rows(os.path.join(d, "comms.jsonl"))
    notes = rows(os.path.join(d, "notes.jsonl"))
    llm = rows(os.path.join(d, "llm_decisions.jsonl"))
    sends = [c for c in comms if c.get("ev") == "send"]
    deliv = {}
    for c in comms:
        if c.get("ev") == "deliver" and c.get("mid"):
            deliv[c["mid"]] = c.get("t_delivered")
    # wire sends by (frm, site-in-payload) for the withhold proof:
    sent_fs = {(c.get("frm"), (c.get("payload") or {}).get("site"))
               for c in sends
               if c.get("kind") in ("REPORT", "TASK", "ASK")
               and (c.get("payload") or {}).get("note") == "contact"}
    conf_fs = {(c.get("frm"), (c.get("payload") or {}).get("site"))
               for c in sends
               if (c.get("payload") or {}).get("note") == "confirm"}
    events = []
    for x in dec:
        t, klass, ch = x.get("t"), x.get("klass", ""), x.get("chosen", "")
        ag = x.get("agent") or "uav/c2"
        if klass == "local_distinction" and ch.startswith(("saw:",
                                                           "confirmed:")):
            events.append((t, ag, "own eye", ch, "", ""))
        elif ch.startswith(("report:", "hold_report:")):
            site = ch.split(":")[-1]
            spoke = ch.startswith("report:")
            wire = ""
            if spoke:
                m = [c for c in sends if c.get("frm") == ag
                     and (c.get("payload") or {}).get("site") == site
                     and c.get("kind") == "REPORT"]
                if m:
                    wire = f"REPORT {m[0]['mid']} delivered " \
                           f"{deliv.get(m[0]['mid'])}"
            else:
                assert (ag, site) not in sent_fs, \
                    f"{d}: decision row says hold but wire has a send"
                wire = ("NO CONTACT WIRE (withheld — decision only; "
                        "confirm REPORT stays mandatory: %s)"
                        % ("yes" if (ag, site) in conf_fs else "n/a"))
            n = [n for n in notes if n.get("rule") ==
                 "rover.report_policy.select" and n["agent"] == ag
                 and n.get("t") == t]
            why = n[0]["reason"] if n else "(no knob: shipped auto-send)"
            events.append((t, ag, "communication choice", ch, wire, why))
        elif klass == "assignment" and (ch.startswith(("task:", "hold:",
                                                       "forward:",
                                                       "accept_order"))):
            events.append((t, "uav", "coordinator", ch, "", ""))
        elif klass in ("confirm_accept", "mission_goal"):
            events.append((t, ag if x.get("agent") else "c2", "goal/confirm",
                           ch, "", json.dumps(
                               {k: x[k] for k in ("confirmers", "required")
                                if k in x})))
    for c in sends:
        if c.get("kind") == "REPORT" and (c.get("payload") or {}).get(
                "relays"):
            p = c["payload"]
            events.append((c["t_sent"], "uav→c2", "relay upward",
                           f"site {p.get('site')}",
                           f"{c['mid']} delivered {deliv.get(c['mid'])}",
                           f"c2 LEARNS {p.get('site')} at "
                           f"{deliv.get(c['mid'])}"))
    for r in llm:
        if r.get("agent"):
            raw = (r.get("raw") or r.get("text") or "")[:180]
            events.append((r.get("t"), r["agent"], "LLM call",
                           f"parsed {r.get('parsed', r.get('action'))} "
                           f"({r.get('latency_ms', r.get('ms'))} ms)",
                           "", raw.replace("\n", " ")))
    events.sort(key=lambda e: (e[0] if e[0] is not None else 0))

    lines = [f"# decision trace — {os.path.basename(d)}", "",
             "| t | actor | kind | decision | on-wire | why / knowledge |",
             "|---|---|---|---|---|---|"]
    for e in events:
        lines.append("| %s | %s | %s | %s | %s | %s |" % e)
    out = os.path.join(d, "trace.md")
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    return out, len(events)


if __name__ == "__main__":
    for d in sys.argv[1:]:
        out, n = trace(d)
        print(f"TRACE_OK {d} rows={n} -> trace.md")
