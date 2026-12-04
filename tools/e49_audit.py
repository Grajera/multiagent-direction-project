#!/usr/bin/env python3
"""tools/e49_audit.py — re-derive EVERY claim in
deliverables/entry49/RESULTS.md (+ the prose in CONCLUSIONS.md and
BRIEFING.md/CHECKLIST.md that quotes numbers) from the RAW ledgers
and the COMMITTED entry-48/47 facts — entry-44/46/47/48 audit law:
prose may not keep a number the ledgers contradict; the audit
RE-COMPUTES, it does not re-read. The cert's facts file
(out/e49_cert_facts.json) is itself re-derived here from the
raw .jsonl files (an independent code path over independent
files), so a facts bug cannot hide behind agreement. Prints
E49_AUDIT_OK (N claims) / E49_AUDIT_FAILED with each miss.

usage: python3 -I tools/e49_audit.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import check                                        # noqa: E402
CONDS = ("e", "l", "n")
ARMS = ("A", "B", "C")
PROBES = ("x49_p_cap", "x49_p_exp", "x49_p_batt")
CELLS = [f"x49_{c}_{a}" for c in CONDS for a in ARMS] + list(PROBES)
DELEG = ("self_task:", "refused_delegated:", "refused_grant_expired:",
         "release_grant:")
OUTAGE = {"e": (0.0, 100.0), "l": (100.0, 220.0)}


def read(d, k):
    p = os.path.join(d, f"{k}.jsonl")
    if not os.path.exists(p):
        return []
    with open(p) as f:
        return [json.loads(l) for l in f.read().splitlines() if l.strip()]


def main():
    fails = []
    n_claims = 0

    def ck(cond, what):
        nonlocal n_claims
        if cond:
            n_claims += 1
        else:
            fails.append(what)

    facts = {x["cell"]: x for x in json.load(
        open(os.path.join(ROOT, "out", "e49_cert_facts.json")))}
    e48 = {x["cell"]: x for x in json.load(open(os.path.join(
        ROOT, "deliverables", "entry48", "evidence",
        "e48_cert_facts.json")))}
    e47p = os.path.join(ROOT, "deliverables", "entry47", "evidence",
                        "e47_cert_facts.json")
    e47 = {x["cell"]: x for x in json.load(open(e47p))} \
        if os.path.exists(e47p) else {}

    def d1(cell):
        return os.path.join(ROOT, "out", "e49_g1_run1", cell)

    def d2(cell):
        return os.path.join(ROOT, "out", "e49_g1_run2", cell)

    def g(c):
        return facts[c]

    # ---- 0. recompute EVERY facts metric from RAW ledgers (run-1),
    # so the tables' source itself is audited, not trusted.
    for c in CELLS:
        dec, comms = read(d1(c), "decisions"), read(d1(c), "comms")
        ener, goals = read(d1(c), "energy"), \
            [x for x in dec if x["chosen"] == "goal_met"]
        sends = [e for e in comms if e.get("ev") == "send"]
        ck(sum(e.get("bytes", 0) for e in sends) == g(c)["bytes_total"],
           f"{c}: bytes_total re-derive")
        ck(sum(e.get("bytes", 0) for e in sends
               if e.get("kind") != "HELLO") == g(c)["bytes_non_hello"],
           f"{c}: bytes_non_hello re-derive")
        ck(len(sends) == g(c)["comms_sends"], f"{c}: sends re-derive")
        ck(sum(1 for e in comms if e.get("dropped")) == g(c)["comms_drops"],
           f"{c}: drops re-derive")
        ck(sum(1 for e in comms if e.get("t_queued") is not None
               and e.get("t_queued") - e.get("t_sent", 0) > 1.0)
           == g(c)["comms_queued"], f"{c}: backlog rows re-derive")
        ow = OUTAGE.get(g(c)["cond"])
        ck(len([x for x in dec if ow and ow[0] <= x["t"] < ow[1]])
           == g(c)["decision_rows_during_outage"],
           f"{c}: in-outage decision rows re-derive")
        em = {}
        for r in ener:
            e0 = em.setdefault(r["name"], {"m": {}, "tx": 0.0})
            e0["m"][r["mode"]] = round(
                e0["m"].get(r["mode"], 0.0) + r.get("wh_move", 0.0), 6)
            e0["tx"] = round(e0["tx"] + r.get("wh_tx", 0.0), 6)
            e0["left"] = r.get("wh_left")
        ok = all(round(em[a]["m"].get(k, 0.0), 6)
                 == g(c)["energy"][a]["by_mode"].get(k, 0.0)
                 for a in em for k in set(em[a]["m"]) | set(
                     g(c)["energy"][a]["by_mode"])) \
            and all(round(em[a]["tx"], 6) == g(c)["energy"][a]["wh_tx"]
                    and em[a]["left"] == g(c)["energy"][a]["wh_left"]
                    for a in em)
        ck(ok, f"{c}: energy by mode/tx/wh_left re-derive")
        ck((goals[0]["t"] if goals else None) == g(c)["goal_t"],
           f"{c}: goal_t re-derive")
        ck(sorted({x["agent"] for x in dec
                   if x["chosen"] == "confirmed:crash_n"})
           == g(c)["confirmers_crash_n"], f"{c}: confirmers re-derive")
        ck(sum(1 for x in dec if x["chosen"].startswith(DELEG)
               or x.get("basis") == "grant")
           == g(c)["delegated_rows"], f"{c}: delegated census re-derive")
        ck(not [e for e in comms if "battery_wh" in (e.get("payload") or {})],
           f"{c}: battery_wh dark on the wire")
        ck(not [x for x in dec if x.get("basis") == "grant"
                and x.get("enabled_by")],
           f"{c}: a grant-basis row cited a MID (record-only law)")

    # ---- 1. run-2 digests == run-1 (apparatus identity, not a sample)
    import check
    for c in CELLS:
        ck(check.digest_from_rows(check.load_run(d2(c))) == g(c)["digest"],
           f"{c}: run-2 digest moved")

    # ---- 2. ANCHORS vs COMMITTED entry-48/47 facts (never re-run):
    # the backward-compatibility claim, against committed numbers.
    for c in CONDS:
        ck(g(f"x49_{c}_A")["digest"] == e48[f"x48_{c}_A0"]["digest"],
           f"x49_{c}_A digest != committed x48_{c}_A0")
        ck(g(f"x49_{c}_B")["digest"] == e48[f"x48_{c}_B"]["digest"],
           f"x49_{c}_B digest != committed x48_{c}_B")
    if e47:
        ck(g("x49_e_B")["digest"] == e47["x47_c"]["digest"],
           "x49_e_B digest != pinned x47_c row")
    ck(g("x49_e_C")["digest"] != g("x49_e_B")["digest"],
       "C-e digest equals B-e (the records changed NOTHING?)")

    # ---- 3. zero shutdowns + zero ask/answer + zero pursue +
    # grace_proceed nowhere, across ALL 24 run dirs (raw).
    n_sh = 0
    for c in CELLS:
        for dd in (d1(c), d2(c)):
            n_sh += len(read(dd, "shutdowns"))
        dec = read(d1(c), "decisions")
        ck(not [x for x in dec if x["chosen"].startswith(
            ("ask", "answer_", "pursue"))],
           f"{c}: ask/answer/pursue rows present")
        scen = json.load(open(os.path.join(d1(c), "scenario.json")))["scen"]
        ck("grace_proceed" not in json.dumps(scen),
           f"{c}: grace_proceed in the dumped scenario")
    ck(n_sh == 0, f"{n_sh} shutdown rows anywhere")

    # ---- 4. census: delegated row families ONLY in record cells.
    scen_g = {}
    for c in CELLS:
        scen_g[c] = json.load(open(os.path.join(d1(c),
            "scenario.json")))["scen"]   # the dump wraps: {"scen","source_path"}
        recs = scen_g[c].get("authority_agent_grants") or []
        ck(bool(recs) == (c.endswith("_C") or c in PROBES),
           f"{c}: authority_agent_grants presence != delegated-family "
           "membership")
        if c.endswith(("_A", "_B")):
            dec = read(d1(c), "decisions")
            ck(not [x for x in dec
                    if x["chosen"].startswith(DELEG)
                    or x.get("basis") == "grant"],
               f"{c}: delegated rows in a GRANT-FREE cell")
    for c in [x for x in CELLS if x.endswith("_C")] + list(PROBES):
        st = [x for x in read(d1(c), "decisions")
              if x["chosen"].startswith("self_task")]
        ck(len(st) == 2 and all(x["t"] == 1.0 and x["basis"] == "grant"
                                for x in st)
           and {(x["agent"], x["chosen"]) for x in st} ==
           {("rover_a", "self_task:crash_n:delegated"),
            ("rover_b", "self_task:crash_t:delegated")},
           f"{c}: self-task census moved")
    # records IDENTICAL across e/l/n C (comms-blind config data) and
    # probes = C minus/with one knob:
    recsC = [scen_g[f"x49_{c}_C"]["authority_agent_grants"]
             for c in CONDS]
    ck(recsC[0] == recsC[1] == recsC[2],
       "the three C twins carry DIFFERENT grant records")
    k = {(r["id"], r["klass"]) for r in scen_g["x49_p_cap"][
        "authority_agent_grants"]}
    ck(("watch_t", "assignment") not in k and ("test_t", "work_action") in k,
       "p_cap knob not as documented (watch_t assignment -> test_t "
       "work_action)")
    wn = [r for r in scen_g["x49_p_exp"]["authority_agent_grants"]
          if r["id"] == "clear_n"]
    ck(wn and wn[0]["window_s"] == [0.0, 6.0],
       "p_exp clear_n window != [0,6)")
    ck(float(scen_g["x49_p_batt"]["fleet"]["rover_a"]["battery_wh"])
       == 65.0, "p_batt rover_a pack != 65.0 Wh")
    ts = [s for s in scen_g["x49_p_cap"]["sites"]
          if s["name"] == "crash_t"]
    ck(ts and ts[0].get("task_cap") == "survey",
       "p_cap crash_t task_cap survey moved")

    # ---- 5. the e_C chain (RESULTS sentence, row by row).
    dec = read(d1("x49_e_C"), "decisions")

    def rows(start=None, agent=None, t=None, basis=None, chosen_eq=None):
        out = [x for x in dec if (start is None
                                  or x["chosen"].startswith(start))
               and (agent is None or x["agent"] == agent)
               and (t is None or x["t"] == t)
               and (basis is None or x.get("basis") == basis)
               and (chosen_eq is None or x["chosen"] == chosen_eq)]
        return out

    ck(rows("work_start", "rover_a", 9.0, "grant"), "e_C work_start grant@9")
    ck(rows("work_done", "rover_a", 49.0, "grant"), "e_C work_done grant@49")
    ck(len(read(d1("x49_e_C"), "world_edits")) == 1, "e_C world edits != 1")
    ck(rows(chosen_eq="confirmed:crash_t", agent="rover_b", t=41.0),
       "e_C rover_b confirmed crash_t@41")
    ck(rows(chosen_eq="confirmed:crash_n", agent="rover_a", t=89.0),
       "e_C rover_a confirmed crash_n@89 (the DUTY-LAW claim)")
    ck(rows(chosen_eq="confirmed:crash_n", agent="uav", t=142.0),
       "e_C uav confirmed crash_n@142")
    ck(rows("release_grant", "rover_b", 400.0), "e_C release_grant@400")
    ck(rows("accept_task", "rover_a", 103.0, "order")
       and rows(chosen_eq="accept_task:push_debris:crash_n",
                agent="rover_a", t=103.0),
       "e_C rover_a order-accept@103 (coexistence claim)")
    ck(any(x.get("enabled_by") == ["m000103"] for x in dec),
       "e_C accept@103 cite m000103 moved")

    # ---- 6. l_C / n_C chains + the duplicate shove.
    for c in ("x49_l_C", "x49_n_C"):
        dec = read(d1(c), "decisions")

        def r2(start=None, agent=None, t=None, basis=None, eq=None):
            return [x for x in dec
                    if (start is None or x["chosen"].startswith(start))
                    and (agent is None or x["agent"] == agent)
                    and (t is None or x["t"] == t)
                    and (basis is None or x.get("basis") == basis)
                    and (eq is None or x["chosen"] == eq)]

        ck(r2(eq="task:rover_b:crash_n", agent="uav", t=12.0, basis="order")
           and r2("accept_task:push_debris:crash_n", "rover_b", 13.0,
                  "order"),
           f"{c}: uav task rover_b crash_n@12 / accept@13 moved")
        ck(r2("task:rover_a:crash_s", "uav", 62.0)
           and r2("task:rover_a:crash_t", "uav", 62.0)
           and r2("accept_task", "rover_a", 63.0),
           f"{c}: rover_a re-tasked off crash_n@62-63 (replace law)")
        ck(r2(eq="confirmed:crash_n", agent="rover_b", t=89.0)
           and r2(eq="confirmed:crash_n", agent="uav", t=90.0),
           f"{c}: pair law via rover_b@89 + uav@90 moved")
        ck(g(c)["goal_t"] == 100.0, f"{c}: goal != 100.0")
        ws = [x for x in r2("work_start", "rover_b") if x["basis"] == "order"]
        wd = [x for x in r2("work_done", "rover_b") if x["basis"] == "order"]
        ck(ws and ws[0]["t"] == 122.0 and wd and wd[0]["t"] == 162.0,
           f"{c}: rover_b ORDER-basis shove 122-162 moved")
        ck(len(read(d1(c), "world_edits")) == 1,
           f"{c}: world edits != 1 (two shoves, ONE edit — the "
           "duplicate-shove claim)")
        em = g(c)["energy"]
        ck(em["rover_a"]["by_mode"].get("push_debris") == 80.0
           and em["rover_b"]["by_mode"].get("push_debris") == 80.0,
           f"{c}: per-hand 80.00 push Wh (the +80 duplicate cost) moved")
    ck(g("x49_l_C")["goal_t"] == 100.0 and OUTAGE["l"][0] == 100.0,
       "l_C goal == the first tick of the declared window (the "
       "RESULTS sentence on l)")

    # ---- 7. the watch costs DROPS not bytes (RESULTS sentence).
    ck(g("x49_e_C")["comms_drops"] == 306
       and g("x49_e_B")["comms_drops"] == 26
       and g("x49_e_A")["comms_drops"] == 16, "e drops 306/26/16 moved")
    ck(g("x49_e_C")["comms_queued"] == 6
       and g("x49_e_B")["comms_queued"] == 3
       and g("x49_e_A")["comms_queued"] == 3, "e backlog 6/3/3 moved")
    ck(g("x49_e_C")["bytes_non_hello"] == 2210
       and g("x49_e_B")["bytes_non_hello"] == 2241
       and g("x49_e_C")["bytes_non_hello"] < g("x49_e_B")["bytes_non_hello"],
       "the bytes-FLAT claim (2210 vs 2241) moved")
    ck(g("x49_e_C")["comms_sends"] == 399
       and g("x49_e_B")["comms_sends"] == 399
       and g("x49_e_A")["comms_sends"] == 393, "e sends 399/399/393 moved")

    # ---- 8. the probes (RESULTS paragraph, every number).
    dec = read(d1("x49_p_cap"), "decisions")
    rf = [x for x in dec if x["chosen"].startswith("refused")]
    ck(len(rf) == 1 and rf[0]["chosen"] == "refused_delegated:crash_t"
       and rf[0]["t"] == 46.0 and rf[0]["agent"] == "rover_b"
       and rf[0]["basis"] == "own",
       "p_cap refusal row moved (one, rover_b, crash_t, 46.0, basis own)")
    ck([x for x in dec if x["chosen"] == "confirmed:crash_t"
        and x["agent"] == "rover_b" and x["t"] == 41.0],
       "p_cap rover_b confirmed crash_t@41 STILL stands (the "
       "outcome-unchanged claim)")
    ck(g("x49_p_cap")["goal_t"] == 150.0
       and g("x49_p_cap")["confirmers_crash_n"] == ["rover_a", "uav"],
       "p_cap goal 150 / confirmers rover_a+uav moved")
    ck(not g("x49_p_cap")["releases"],
       "p_cap releases != [] (no assignment grant to expire — the "
       "trace-tool note)")
    for c, want in (("x49_p_exp", "refused_grant_expired:crash_n"),
                    ("x49_p_batt", "refused_delegated:crash_n")):
        dec = read(d1(c), "decisions")
        rf = [x for x in dec if x["chosen"].startswith("refused")]
        ck(len(rf) == 1 and rf[0]["chosen"] == want and rf[0]["t"] == 9.0,
           f"{c} refusal != one {want}@9.0")
        ck(not [x for x in dec if x["chosen"].startswith("work_start")],
           f"{c}: a work_start of ANY basis (starvation claim moved)")
        ck(not read(d1(c), "world_edits"), f"{c}: world edits != 0")
        ck(g(c)["goal_t"] is None and not g(c)["confirmers_crash_n"],
           f"{c}: goal/confirmers != NEVER/[]")
        ck([x for x in dec
            if x["chosen"] == "accept_task:push_debris:crash_n"
            and x["agent"] == "rover_a" and x["t"] == 103.0
            and x["basis"] == "order"],
           f"{c}: the ORDER chain still ACCEPTED a crash_n push@103")
        ck([x for x in dec if x["chosen"].startswith("accept_task:survey")
            and x["agent"] == "rover_a" and x["t"] == 121.0],
           f"{c}: replace law re-tasked rover_a to surveys@121 "
           "(the starvation mechanism)")
        ck([x for x in dec if x["chosen"] == "confirmed:crash_t"
            and x["agent"] == "rover_b" and x["t"] == 41.0]
           and [x for x in dec if x["chosen"] == "confirmed:crash_s"
                and x["agent"] == "rover_a" and x["t"] == 253.0],
           f"{c}: crash_t@41 / crash_s@253 confirms moved")
        ck(g(c)["releases"] == ["rover_b@400.0"],
           f"{c}: release_grant row moved")

    # ---- 9. n cells: REACH != OUTAGE; no declared window.
    for c in ("e", "l"):
        ups = [f for f in scen_g[f"x49_{c}_C"]["faults"]
               if f.get("kind") == "uplink_cut"]
        ck(bool(ups), f"x49_{c}_C: the declared uplink cut moved")
    ck(not [f for f in scen_g["x49_n_C"]["faults"]
            if f.get("kind") == "uplink_cut"],
       "x49_n_C declares an uplink cut (the n-condition law)")
    ck(g("x49_n_A")["comms_queued"] == 1
       and g("x49_n_B")["comms_queued"] == 1
       and g("x49_n_C")["comms_queued"] == 3
       and all(g(f"x49_n_{a}")["decision_rows_during_outage"] == 0
               for a in ARMS),
       "n-cell queue law (1/1/3 queued, 0 in-window decisions) moved")

    # ---- 10. the goal matrix exactly as T1 prints.
    want = {"x49_e_A": 200.0, "x49_e_B": 290.0, "x49_e_C": 150.0,
            "x49_l_A": 270.0, "x49_l_B": 270.0, "x49_l_C": 100.0,
            "x49_n_A": 200.0, "x49_n_B": 200.0, "x49_n_C": 100.0,
            "x49_p_cap": 150.0, "x49_p_exp": None, "x49_p_batt": None}
    for c, t in want.items():
        ck(g(c)["goal_t"] == t, f"T1 {c}: goal {g(c)['goal_t']} != {t}")
    conf = {"x49_e_A": ["rover_b", "uav"], "x49_e_B": ["rover_b", "uav"],
            "x49_e_C": ["rover_a", "uav"], "x49_l_A": ["rover_b", "uav"],
            "x49_l_B": ["rover_b", "uav"], "x49_l_C": ["rover_b", "uav"],
            "x49_n_A": ["rover_b", "uav"], "x49_n_B": ["rover_b", "uav"],
            "x49_n_C": ["rover_b", "uav"],
            "x49_p_cap": ["rover_a", "uav"], "x49_p_exp": [],
            "x49_p_batt": []}
    for c, s in conf.items():
        ck(g(c)["confirmers_crash_n"] == s, f"T1 {c}: confirmers moved")

    # ---- 11. energy sentences quoted in RESULTS/CONCLUSIONS.
    ck(round(g("x49_e_C")["energy"]["rover_a"]["wh_left"], 2) == 62.01
       and round(g("x49_e_B")["energy"]["rover_a"]["wh_left"], 2) == 142.32,
       "the 62.01 vs 142.32 Wh-left sentence moved")
    ck(round(g("x49_e_C")["energy"]["rover_a"]["by_mode"].get("drive", 0.0),
             2) == 6.85,
       "e_C rover_a drive 6.85 moved")

    print()
    if fails:
        for f_ in fails:
            print("MISS:", f_)
        print(f"E49_AUDIT_FAILED ({len(fails)} misses, {n_claims} claims "
              "passed)")
        return 1
    print(f"E49_AUDIT_OK ({n_claims} claims re-derived from RAW ledgers "
          "+ committed entry-48/47 facts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
