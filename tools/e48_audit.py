#!/usr/bin/env python3
"""tools/e48_audit.py — re-derive EVERY claim in
deliverables/entry48/RESULTS.md from the RAW ledgers + cert facts
(entry-44 audit law: prose may not keep a number the ledgers
contradict; the audit recomputes instead of re-reading). Prints
E48_AUDIT_OK (N claims) / E48_AUDIT_FAILED with each miss.
usage: python3 -I tools/e48_audit.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONDS = ("e", "l", "n")
ARMS = ("A", "A0", "B", "C", "D", "D2")


def read(d, k):
    with open(os.path.join(d, f"{k}.jsonl")) as f:
        return [json.loads(l) for l in f.read().splitlines() if l.strip()]


def main():
    facts = {x["cell"]: x for x in json.load(
        open(os.path.join(ROOT, "out", "e48_cert_facts.json")))}
    fails = []
    n_claims = 0

    def ck(cond, what):
        nonlocal n_claims
        if cond:
            n_claims += 1
        else:
            fails.append(what)

    def d1(cell):
        return os.path.join(ROOT, "out", "e48_g1_run1", cell)

    def g(c, a):
        return facts[f"x48_{c}_{a}"]

    # 1 T1 matrix exactly as RESULTS prints
    want = {
        "e": {"A": 200.0, "A0": 200.0, "B": 290.0, "C": None,
              "D": 200.0, "D2": 200.0},
        "l": {"A": 270.0, "A0": 270.0, "B": 270.0, "C": 280.0,
              "D": 270.0, "D2": 280.0},
        "n": {"A": 200.0, "A0": 200.0, "B": 200.0, "C": 210.0,
              "D": 200.0, "D2": 210.0}}
    for c in CONDS:
        for a in ARMS:
            ck(g(c, a)["goal_t"] == want[c][a],
               f"T1 x48_{c}_{a} goal {g(c, a)['goal_t']} != {want[c][a]}")

    # 2 zero shutdowns across ALL 36 dirs
    tot_sh = 0
    for c in CONDS:
        for a in ARMS:
            for run in (1, 2):
                tot_sh += len(read(os.path.join(ROOT, "out",
                                                f"e48_g1_run{run}",
                                                f"x48_{c}_{a}"),
                                   "shutdowns"))
    ck(tot_sh == 0, f"{tot_sh} shutdown rows anywhere")

    # 3 A/A0: zero uov/uav task decision + wire rows in raw
    for c in CONDS:
        for a in ("A", "A0"):
            dec = read(d1(f"x48_{c}_{a}"), "decisions")
            comms = read(d1(f"x48_{c}_{a}"), "comms")
            z = [x for x in dec if x.get("agent") == "uav"
                 and str(x.get("chosen", "")).startswith(
                     ("task:", "answer_"))]
            w = [e for e in comms if e.get("kind") == "TASK"
                 and e.get("frm") == "uav" and e.get("ev") == "send"]
            ck(not z and not w, f"A/A0 {c}: {len(z)} decision / "
               f"{len(w)} wire uav task rows")

    # 4 c2 task law: t=10 in all A-family; 110 in all D/D2; none in B/C
    for c in CONDS:
        ck(any(t == 10.0 for t in g(c, "A")["c2_task_ts"]),
           f"A {c}: no c2 task at t=10")
        ck(any(t == 10.0 for t in g(c, "A0")["c2_task_ts"]),
           f"A0 {c}: no c2 task at t=10")
        ck(any(t == 110.0 for t in g(c, "D")["c2_task_ts"]),
           f"D {c}: no c2 task at 110")
        ck(any(t == 110.0 for t in g(c, "D2")["c2_task_ts"]),
           f"D2 {c}: no c2 task at 110")
        ck(not g(c, "B")["c2_task_ts"] and not g(c, "C")["c2_task_ts"],
           f"{c}: B/C has c2 task rows")

    # 5 A ask/answer counts (RESULTS prints 22/20/22 ask; ans- 21/20/22)
    asks = [g(c, "A")["ask_rows"] for c in CONDS]
    ck(asks == [22, 20, 22], f"A ask rows {asks} != [22,20,22]")
    an = [g(c, "A")["answer_no_rows"] for c in CONDS]
    ck(an == [21, 20, 22], f"A answer_no {an} != [21,20,22]")
    ay = [g(c, "A")["answer_yes_rows"] for c in CONDS]
    ck(ay == [1, 0, 0], f"A answer_yes {ay} != [1,0,0]")
    ck(all(g(c, "A0")["ask_rows"] == 0 for c in CONDS),
       "A0 emitted ask rows")

    # 6 non-HELLO byte deltas A - A0: 5774/5240/5774
    dd_ = [g(c, "A")["bytes_non_hello"] - g(c, "A0")["bytes_non_hello"]
           for c in CONDS]
    ck(dd_ == [5774, 5240, 5774], f"ask-rung byte deltas {dd_}")

    # 7 C-e: zero work_start / zero goal / 278 drops / >=1 pursue /
    #   all 3 uav TASK wires addressed to rover_a
    f = g("e", "C")
    dec = read(d1("x48_e_C"), "decisions")
    comms = read(d1("x48_e_C"), "comms")
    ck(not f["work_start_rows"] and f["goal_t"] is None,
       "C-e work/goal claim moved")
    ck(f["comms_drops"] == 278, f"C-e drops {f['comms_drops']} != 278")
    ck(f.get("pursue_rows", 0) >= 1, "C-e pursue claim moved")
    ut = [e for e in comms if e.get("kind") == "TASK"
          and e.get("frm") == "uav" and e.get("ev") == "send"]
    ck(len(ut) == 3 and all(e["to"] == "rover_a" for e in ut),
       f"C-e uav TASK targets {[e['to'] for e in ut]} != all rover_a")

    # 8 zero crash_t TASK wire and zero pursue rows in A/A0 cells
    for c in CONDS:
        for a in ("A", "A0"):
            comms = read(d1(f"x48_{c}_{a}"), "comms")
            dec = read(d1(f"x48_{c}_{a}"), "decisions")
            ct = [e for e in comms if e.get("kind") == "TASK"
                  and (e.get("payload") or {}).get("site") == "crash_t"]
            pu = [x for x in dec
                  if str(x.get("chosen", "")).startswith("pursue:")]
            ck(not ct and not pu, f"{c}_{a}: crash_t TASK wire or "
               "pursue rows present")

    # 9 D-e refusal exactly one (rover_b @204.0); e_D2 revoke 1@105,
    #   zero refusals; drive pair 4.60 vs 0.09
    dec = read(d1("x48_e_D"), "decisions")
    rf = [x for x in dec
          if str(x.get("chosen", "")).startswith("refused_work_ok")]
    ck(len(rf) == 1 and rf[0]["agent"] == "rover_b"
       and rf[0]["t"] == 204.0, f"e_D refusal {rf}")
    dec = read(d1("x48_e_D2"), "decisions")
    rv = [x for x in dec
          if str(x.get("chosen", "")).startswith("revoke_task")]
    rf2 = [x for x in dec
           if str(x.get("chosen", "")).startswith("refused_work_ok")]
    ck(len(rv) == 1 and rv[0]["t"] == 105.0 and not rf2,
       f"e_D2 revoke/refuse claim moved: {rv} {rf2}")
    wD = g("e", "D")["energy"]["rover_b"]["by_mode"].get("drive", 0)
    wD2 = g("e", "D2")["energy"]["rover_b"]["by_mode"].get("drive", 0)
    ck(abs(wD - 4.60) < 0.05 and abs(wD2 - 0.09) < 0.05,
       f"e drive pair {wD}/{wD2} != 4.60/0.09")
    # prevented DUPLICATE shove claim: e_D rover_a pushed, rover_b never did
    ck(g("e", "D")["work_start_agents"] == {"rover_a": 113.0},
       "e_D work attribution moved")

    # 10 l/n heal-faster: D vs D2 rover_b drive equal to the cent
    for c in ("l", "n"):
        a1 = g(c, "D")["energy"]["rover_b"]["by_mode"].get("drive", 0)
        a2 = g(c, "D2")["energy"]["rover_b"]["by_mode"].get("drive", 0)
        ck(abs(a1 - a2) < 0.10, f"{c} D vs D2 rover_b drive {a1}/{a2}")

    # 11 pick notes: n_D & l_D exact 20.0/20.0 tie fresh->rover_b;
    #    e_D 20.0 vs 245.0 -> rover_a
    for cell, ch, dists in (("x48_n_D", "task:rover_b:crash_n",
                             (20.0, 20.0)),
                            ("x48_l_D", "task:rover_b:crash_n",
                             (20.0, 20.0)),
                            ("x48_e_D", "task:rover_a:crash_n",
                             (20.0, 245.0))):
        note = [json.loads(l) for l in open(
            os.path.join(d1(cell), "notes.jsonl"))]
        note = [r for r in note if r.get("rule") == "c2.rule4_pick"
                and r.get("t") == 110.0]
        ok = (len(note) == 1 and note[0]["chosen"] == ch
              and sorted(c["dist_m"] for c in note[0]["considered"])
              == sorted(dists))
        ck(ok, f"{cell} rule4_pick@110 claim moved: {note}")

    # 12 l flush: backlog REPORTs, window, release + geometry
    for a in ARMS:
        comms = read(d1(f"x48_l_{a}"), "comms")
        pos = read(d1(f"x48_l_{a}"), "positions")
        bl = [e for e in comms if e.get("ev") == "deliver"
              and e.get("t_queued") is not None
              and e["t_queued"] - (e.get("t_sent") or 0) > 1.0]
        rep = [e for e in bl if e.get("kind") == "REPORT"
               and e.get("frm") == "uav" and e.get("to") == "c2"]
        rel = min(e["t_queued"] for e in bl)
        u = max((x for x in pos if x["name"] == "uav" and x["t"] <= rel),
                key=lambda x: x["t"])
        drel = ((u["x"] + 400) ** 2 + (u["y"] - 150) ** 2 + u["z"] ** 2) ** 0.5
        u220 = max((x for x in pos if x["name"] == "uav" and x["t"] <= 220),
                   key=lambda x: x["t"])
        d220 = ((u220["x"] + 400) ** 2 + (u220["y"] - 150) ** 2
                + u220["z"] ** 2) ** 0.5
        ck(6 <= len(rep) <= 8 and 100 <= min(e["t_sent"] for e in rep)
           and 220 <= rel <= 275 and d220 > 450 and drel <= 452,
           f"l_{a} flush claim moved: {len(rep)} REPORTs rel {rel:.1f} "
           f"d220 {d220:.0f} drel {drel:.0f}")
        last_conf = max(e["t_delivered"] for e in bl
                        if (e.get("payload") or {}).get("note") == "confirm")
        gt = g("l", a)["goal_t"]
        ck(0 <= gt - last_conf <= 10.1,
           f"l_{a} goal {gt} not within a c2 cycle of last confirm "
           f"{last_conf:.2f}")

    # 13 n backlog: every backlog message sent >= goal tick; counts
    wantq = {"A": 5, "A0": 1, "B": 1, "C": 1, "D": 1, "D2": 1}
    for a in ARMS:
        f = g("n", a)
        comms = read(d1(f"x48_n_{a}"), "comms")
        bl = [e for e in comms if e.get("ev") == "deliver"
              and e.get("t_queued") is not None
              and e["t_queued"] - (e.get("t_sent") or 0) > 1.0]
        ck(f["comms_queued"] == wantq[a], f"n_{a} queued "
           f"{f['comms_queued']} != {wantq[a]}")
        ck(all(e.get("t_sent") >= f["goal_t"] - 0.5 for e in bl),
           f"n_{a}: a pre-goal message queued")

    # 14 push law: ~80 Wh per shove, AT THE SHOVELING HAND'S OWN
    # declared work rate (rover_a 80.06, rover_b 80.48 — the audit
    # caught my first version calling it one number):
    per_hand = {"rover_a": 80.06, "rover_b": 80.48}
    for c in CONDS:
        for a in ARMS:
            ws = g(c, a)["work_start_agents"]
            if not ws:
                continue
            ag = next(iter(ws))
            w = g(c, a)["energy"][ag]["by_mode"].get("push_debris", 0)
            ck(abs(w - per_hand[ag]) < 0.02,
               f"{c}_{a} {ag} push {w} != {per_hand[ag]}")

    # 15 work attribution exactly as RESULTS prints (e family)
    ck({"A": {"rover_b": 112.0}, "A0": {"rover_b": 112.0},
        "B": {"rover_b": 204.0}, "C": {}, "D": {"rover_a": 113.0},
        "D2": {"rover_a": 113.0}}
       == {a: g("e", a)["work_start_agents"] for a in ARMS},
       "e work attribution moved")

    # 16 ORDER rode the queue to ~100.5 in e B/C/D cells (raw)
    for a in ("B", "C", "D"):
        comms = read(d1(f"x48_e_{a}"), "comms")
        od = [e for e in comms if e.get("ev") == "deliver"
              and e.get("kind") == "ORDER"]
        ck(od and 99.0 <= od[0]["t_delivered"] <= 101.5,
           f"e_{a} ORDER delivery {od}")
        # and the DIRECT c2 task in A cells did NOT queue
    for a in ("A", "A0"):
        comms = read(d1(f"x48_e_{a}"), "comms")
        t2 = [e for e in comms if e.get("ev") == "deliver"
              and e.get("kind") == "TASK" and e.get("frm") == "c2"]
        ck(t2 and all(e["t_delivered"] - e["t_sent"] < 1.0 for e in t2),
           f"e_{a}: c2 TASK queued — direct-link claim moved")

    # 17 decision-rows-in-window envelope: e in 4..9, l in 11..21
    for c, lo, hi in (("e", 4, 9), ("l", 11, 21)):
        vals = [g(c, a)["decision_rows_during_outage"] for a in ARMS]
        ck(all(lo <= v <= hi for v in vals),
           f"{c} in-window counts {vals} outside [{lo},{hi}]")
        ck(max(vals) == 21 or c == "e", f"{c} max != 21")

    # 18 anchor digest (loud skip if the dir is gone)
    anchor = os.path.join(ROOT, "out", "e47_g1_run1", "x47_c")
    if os.path.isdir(anchor):
        import hashlib

        def dig(p):
            rows = {k: read(p, k) for k in
                    ("positions", "energy", "decisions", "shutdowns",
                     "comms", "world_edits")}
            blob = json.dumps({"positions": rows["positions"],
                               "energy": rows["energy"],
                               "decisions": rows["decisions"],
                               "shutdowns": rows["shutdowns"],
                               "comms": rows["comms"],
                               "world_edits": rows["world_edits"]},
                              sort_keys=True, separators=(",", ":"))
            return hashlib.sha256(blob.encode()).hexdigest()
        ck(dig(anchor) == g("e", "B")["digest"],
           "anchor digest mismatch — x48_e_B is NOT the x47_c physics")
    else:
        print("LOUD: anchor dir absent; claim 18 SKIPPED "
              "(tests/test_x48.py covers it unconditionally)")

    if fails:
        for x in fails:
            print("AUDIT-FAIL:", x)
        print(f"E48_AUDIT_FAILED ({len(fails)})")
        return 1
    print(f"E48_AUDIT_OK ({n_claims} claims re-derived from raw "
          "ledgers + cert facts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
