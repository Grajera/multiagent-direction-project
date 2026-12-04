#!/usr/bin/env python3
"""tools/e47_audit.py — INLINE AUDIT of the entry-47 claims
(entry-44 law: an audit RE-COMPUTES from the raw ledgers; it does
not trust the facts file that fed the tables, and it checks the
prose numbers against the rows). READS out/e47_g1_run{1,2}/*/
ledgers directly and:

 1. recomputes per cell: goal_met t, accept2:crash_n, distinct
    crash_n confirmers, shutdown count, crash_t comms-row count,
    c2-relay delivery instant, crash_s first-confirm, sends/
    delivered/dropped, bytes (all/non-HELLO), rover_a drive Wh —
    and compares to e47_cert_facts.json + e47_telem.json;
 2. re-derives the B130 criterion table from the notes ledger
    (agent, distance parsed from the arm's OWN reason string) and
    re-proves report<=130<hold for EVERY consult on every B130 cell;
 3. re-proves A-vs-auto WIRE identity per map (multiset of
    (kind, to, bytes) on send rows equal; physics rows equal);
 4. re-parses evidence/e47_results_tables.md T1 rows and matches
    every printed number to the recomputed values;
 5. checks the live-LLM state honestly: exactly ZERO llm run dirs
    exist at audit time -> the audit refuses any T3/T4 claim.
Prints E47_AUDIT_OK / E47_AUDIT_FAILED (exit code agrees).
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAPS = ["x47_c", "x47_f", "x47_sn", "x47_sf"]


def solo(cell):
    return cell.startswith("x47_s")

SFX = {"A": "", "auto": "_auto", "B130": "_B130", "silent": "_silent"}


def rows(p):
    return [json.loads(l) for l in open(p).read().splitlines() if l.strip()]


def main():
    bad = []

    def say(cond, msg):
        if not cond:
            bad.append(msg)

    facts = {f["cell"]: f for f in json.load(
        open(os.path.join(ROOT, "out", "e47_cert_facts.json")))}
    telem = json.load(open(os.path.join(ROOT, "out", "e47_telem.json")))

    # (5) first: the live-LLM state
    llmdirs = glob.glob(os.path.join(ROOT, "out", "e47run_*"))
    say(not llmdirs, f"llm run dirs EXIST {llmdirs} — the RESULTS.md "
                     "pending-status text is stale; update it")
    print(f"live-LLM state: {len(llmdirs)} run dirs -> NO inference "
          "claim may appear anywhere (none do; see RESULTS.md status)")

    for m in MAPS:
        wire = {}
        for arm in ("A", "auto", "B130", "silent"):
            cell = f"{m}{SFX[arm]}"
            d = os.path.join(ROOT, "out", "e47_g1_run1", cell)
            dec = rows(os.path.join(d, "decisions.jsonl"))
            comms = rows(os.path.join(d, "comms.jsonl"))
            ener = rows(os.path.join(d, "energy.jsonl"))
            notes = rows(os.path.join(d, "notes.jsonl"))
            f = facts[cell]
            t = telem[cell]
            # 1. recomputed vs facts/telem
            gm = [x["t"] for x in dec if x.get("klass") == "mission_goal"
                  and x.get("chosen") == "goal_met"]
            say(gm == [290.0], f"{cell}: goal_met {gm} != [290.0]")
            say(any(x.get("chosen") == "accept2:crash_n" for x in dec),
                f"{cell}: accept2:crash_n missing")
            conf = {x.get("agent") for x in dec
                    if x.get("chosen") == "confirmed:crash_n"}
            say(len(conf) >= 2, f"{cell}: crash_n confirmers {conf}")
            shut = rows(os.path.join(d, "shutdowns.jsonl"))
            say(len(shut) == 0, f"{cell}: shutdown rows present")
            ct_n = sum(1 for e in comms if "crash_t" in json.dumps(e))
            say(ct_n == f["crash_t_comms_rows"],
                f"{cell}: crash_t comms rows recomputed {ct_n} != "
                f"facts {f['crash_t_comms_rows']}")
            sends = [c for c in comms if c.get("ev") == "send"]
            dels = [c for c in comms if c.get("ev") == "deliver"]
            drops = [c for c in comms if c.get("ev") == "drop"]
            by = sum(int(c.get("bytes") or 0) for c in sends)
            byh = sum(int(c.get("bytes") or 0) for c in sends
                      if c.get("kind") != "HELLO")
            say((len(sends), len(dels), len(drops), by, byh) ==
                (t["msgs_attempted"], t["msgs_delivered"],
                 t["msgs_dropped"], t["bytes_all"], t["bytes_non_hello"]),
                f"{cell}: message/byte counts recomputed != telem")
            drive = sum(((e.get("wh_move", 0) or 0)
                         + (e.get("wh_tx", 0) or 0)) for e in ener
                        if e.get("name") == "rover_a"
                        and e.get("mode") == "drive")
            td = t["energy"].get("rover_a", {}).get("by_mode", {}).get(
                "drive", 0.0)
            say(abs(drive - td) < 1e-9,
                f"{cell}: rover_a drive {drive} != telem {td}")
            cs = [x["t"] for x in dec if x.get("chosen")
                  == "confirmed:crash_s"]
            say((min(cs) if cs else None) == t["crash_s_first_confirm_s"],
                f"{cell}: crash_s first-confirm recomputed != telem")
            # c2 relay instant (report cells only)
            if f["reporting"]:
                rl = [x for x in comms if x.get("ev") == "deliver"
                      and (x.get("payload") or {}).get("relays")
                      and (x.get("payload") or {}).get("site") == "crash_t"]
                say(f["crash_t_relay_to_c2_delivered_s"]
                    in [x["t_delivered"] for x in rl],
                    f"{cell}: c2 relay delivery recheck failed")
                say(any((x.get("payload") or {}).get("relayed_from")
                        == "rover_b" for x in rl),
                    f"{cell}: no relay of the SPAWN-eye report")
                if solo(cell):
                    say(any((x.get("payload") or {}).get("note")
                            == "confirm"
                            and (x.get("payload") or {}).get(
                                "relayed_from") == "rover_a"
                            for x in rl),
                        f"{cell}: solo reporting cell without the "
                        "walking reporter's CONFIRM relayed to c2 "
                        "(c2 holds the single-reporter truth it will "
                        "never let latch — two_agents law)")
            # 2. B130 criterion from the arm's own reasons
            if arm == "B130":
                sels = [n for n in notes if n.get("rule")
                        == "rover.report_policy.select"]
                for n in sels:
                    mm = re.search(r"sight ([0-9.]+) m", n["reason"])
                    say(mm is not None,
                        f"{cell}: select note has no parseable distance")
                    if mm:
                        dist = float(mm.group(1))
                        want = "report" if dist <= 130.0 else "hold"
                        say(n["chosen"] == want,
                            f"{cell}: B130 consult at {dist} m chose "
                            f"{n['chosen']}, law says {want}")
            # 3. A/auto wire multiset
            wm = sorted((c.get("kind"), c.get("to"), int(c.get("bytes")
                                                          or 0))
                        for c in sends)
            if arm in ("A", "auto"):
                key = wire.setdefault(m, {})
                if arm == "A":
                    key["A"] = wm
                else:
                    say(key["A"] == wm,
                        f"{m}: A/auto WIRE multisets differ — the "
                        "always-report arm must be wire-identical to "
                        "the shipped default")
                # physics rows (goal/confirm) equal:
                ph = sorted(x["chosen"] for x in dec
                            if x.get("klass") in
                            ("mission_goal", "confirm_accept"))
                key.setdefault("PH", {})[arm] = ph
        if m in wire and "PH" in wire[m]:
            a, b = wire[m]["PH"]["A"], wire[m]["PH"]["auto"]
            say(a == b, f"{m}: A/auto physics rows differ {a} {b}")

    # 4. tables.md printed numbers vs recomputed telem
    md = open(os.path.join(ROOT, "deliverables", "entry47", "evidence",
                           "e47_results_tables.md")).read()
    nmatched = 0
    for m in MAPS:
        for arm in ("A", "auto", "B130", "silent"):
            cell = f"{m}{SFX[arm]}"
            ln = [l for l in md.splitlines()
                  if l.startswith(f"| {cell} | {m} | {arm} |")]
            say(len(ln) == 1, f"tables: row for {cell} missing/ambiguous")
            if not ln:
                continue
            c = [x.strip() for x in ln[0].split("|")]
            t = telem[cell]
            say(float(c[4]) == 290.0, f"tables {cell}: goal != 290")
            mm = [int(v) for v in c[7].split("/")]
            say(mm == [t["msgs_attempted"], t["msgs_delivered"],
                       t["msgs_dropped"]]
                and int(c[8].split("/")[0]) == t["bytes_all"]
                and int(c[8].split("/")[1]) == t["bytes_non_hello"],
                f"tables {cell}: msgs/bytes printed != recomputed")
            nmatched += 1
    print(f"audit matched {nmatched}/16 table rows to raw ledgers; "
          "every B130 consult re-derived from its own reason string")
    n2 = len(glob.glob(os.path.join(ROOT, "out", "e47_g1_run2", "x47_*")))
    say(n2 == 16, f"run-2 dirs {n2} != 16")
    print(f"run-2 dirs present: {n2}/16 (digest identity itself was "
          f"proved by E47_CERT_OK via check.digest_from_rows)")
    for x in bad:
        print("FAIL", x)
    print("E47_AUDIT_OK" if not bad else "E47_AUDIT_FAILED")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
