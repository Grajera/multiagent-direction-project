#!/usr/bin/env python3
"""tools/e48_cert.py — the entry-48 grid CERTIFICATION gate
(DESIGN §12.16; prints E48_CERT_OK). READS the grid runs from a
manifest (dir per line, 36 = 18 cells x 2 runs), each run's OWN
dumped scenario.json, and every cell's ledgers, in the entry-30/37/45
order: physics and config identity before any decision claim is
believed.

  * TWIN LAW re-proved against the ON-DISK configs the runs actually
    loaded (phantom-config family: comments and rc never proved
    anything, the flat VALUE diff does). Every member vs the PARENT
    x47_c stays inside {arm knobs} u {condition knobs} u {variant}:
      arms A/A0   authority block (centralized) — A adds the roe-1 +
                  grace_proceed: hold rungs ONLY vs A0;
      arm B       variant ONLY at condition e (the x47_c anchor cell);
      arm C       fleet.rover_*.roe ONLY (the authority map is
                  BYTE-IDENTICAL to B — the counterfactual pair);
      arms D/D2   authority block swapped to policy adaptive +
                  base centralized + ONE declared grant window; D2
                  adds fleet.rover_*.revoke_on_unseat ONLY;
      conditions  the faults block ONLY (+variant). l/n members are
                  condition twins of e members: same arm, one window.
    + the PARSED shape guard per member (loader-visible yaml, not
    comments): authority dict EXACT per arm (B/C == the parent's flat
    control map, A/A0 == {policy: centralized}, D/D2 == the exact
    adaptive block); roe/grace/revoke per arm; NO report_policy,
    NO task_answer_policy, NO uav task_policy ANYWHERE (the entry-46/
    47 decision seams stay DARK — one reasoning layer at a time);
    confirm two_agents INVARIANT; instrument true; target_site
    crash_n everywhere.
  * DIGEST IDENTITY across each cell's two runs (check.digest_from_rows
    — run-2 is the APPARATUS proof, never an independent sample).
  * GATES: check.score per run — this includes check.py's AUTHORITY
    gate RE-SCORING every task:/answer/revoke seat FROM THE DUMP:
    the simulator's enforcement is certified per cell, not asserted.
  * ANCHOR: the digest of x48_e_B (variant-only twin of x47_c) must
    EQUAL the pinned entry-47 grid run's digest IF that dir is on
    disk (loud skip otherwise; tests/test_x48.py proves the anchor
    unconditionally by re-running BOTH yamls in-process).
  * PER-CELL AUTHORITY/DECISION LAWS (the enforcement claims the
    brief demands as measured, not described):
      zero shutdown rows ANYWHERE (packs 150/150; energy is not this
      entry's axis — a death here is apparatus drift);
      goal_met (when present) rides >=2 distinct confirmed:crash_n
      agents + accept2:crash_n (two_agents law replayed from rows);
      arms A/A0: ZERO task:/answer_yes:/answer_no: rows chosen by the
      uav (no seat), and c2's task:rover_b:crash_n chosen at t<=15 in
      EVERY condition (the direct-HELLO law: e's cut cannot starve
      c2's own fix stream); the TASK wire rides c2->rover_b DIRECTLY;
      arm A carries ask: + answer_ rows (rung 1 asked and was
      answered, eventually), arm A0 carries ZERO ask rows (rung 0
      never requests);
      arm B/C first uav task: t>=100 under condition e (starved),
      <=80 under n/l (informed); arm C cells carry rover pursue:
      rows (leeway rung 2 acts on own beliefs);
      arm C at e: NO work_start:push_debris ANYWHERE, NO goal_met,
      NO confirmed:crash_n — the mission is UNMET by authority
      interaction, recorded as a result;
      arms D/D2: a c2 task:/answer... row at t>=105 in EVERY cell
      (the seat flips back on the declared window), uav task rows
      before 105 also present under e (two-tier handoff, both tiers
      on the ledger);
      arm D e-cell: EXACTLY ONE refused_work_ok row (the joule-instant
      issuer check firing on an expired grant — DESIGN §12.7(a));
      arm D2: EXACTLY ONE revoke_task row at t==105.0 (entry-17
      revoke_on_unseat), and zero refused rows in the e-cell (the
      hand released the task BEFORE any joule — the measured
      D-vs-D2 cost pair);
      seam-dark wire scan: no ANSWER/HELLO payload carries
      battery_wh (hello_battery false).
Facts land in out/e48_cert_facts.json — the ONLY source the tables
and the trace may cite for per-cell numbers.
usage: python3 -I tools/e48_cert.py --manifest out/e48_grid_dirs.txt
       python3 -I tools/e48_cert.py --self-check
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

import check                                      # noqa: E402
import yaml                                       # noqa: E402

CONDS = ("e", "l", "n")
ARMS = ("A", "A0", "B", "C", "D", "D2")
FAM = [f"x48_{c}_{a}" for c in CONDS for a in ARMS]
AUTH_PARENT = {"mission_goal": "c2", "assignment": "uav", "route": "agent",
               "discrimination": "agent", "confirm_accept": "c2",
               "work_action": "uav"}
AUTH_A = {"policy": "centralized"}
AUTH_D = {"policy": "adaptive", "base": "centralized",
          "grants": [{"name": "declared_bounded_delegation",
                      "window_s": [0.0, 105.0],
                      "grant": {"assignment": "uav",
                                "work_action": "uav"}}]}
FAULTS = {"e": [{"kind": "uplink_cut", "pair": ["c2", "uav"],
                 "at_s": 0.0, "until_s": 100.0}],
          "l": [{"kind": "uplink_cut", "pair": ["c2", "uav"],
                 "at_s": 100.0, "until_s": 220.0}],
          "n": []}


def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{p}.{k}"))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out.update(flat(v, f"{p}[{i}]"))
    else:
        out[p] = d
    return out


def flatd(d):
    """leading-dot normalization (e45/e47 lesson, fourth bite): flat()
    prefixes top-level keys with '.'; allowlists are spelled without."""
    return {(k[1:] if k.startswith(".") else k): v
            for k, v in flat(d).items()}


def diff(a, b):
    ka, kb = set(a), set(b)
    ch = [k for k in ka & kb if a[k] != b[k]]
    return sorted(set(ch) | ((ka - kb) | (kb - ka)))


def load_yaml(name):
    with open(os.path.join(ROOT, "scenarios", f"{name}.yaml")) as f:
        return yaml.safe_load(f)


def arm_knobs(arm):
    a7 = {f"authority.{k}" for k in
          ("policy", "mission_goal", "assignment", "route",
           "discrimination", "confirm_accept", "work_action")}
    ad = {"authority.policy", "authority.base",
          "authority.grants[0].name", "authority.grants[0].window_s[0]",
          "authority.grants[0].window_s[1]",
          "authority.grants[0].grant.assignment",
          "authority.grants[0].grant.work_action"} | {
        f"authority.{k}" for k in
        ("mission_goal", "assignment", "route", "discrimination",
         "confirm_accept", "work_action")}
    return {
        "A": a7 | {f"fleet.rover_{r}.{k}" for r in "ab"
                   for k in ("roe", "grace_proceed")},
        "A0": a7,
        "B": set(),
        "C": {f"fleet.rover_{r}.roe" for r in "ab"},
        "D": ad,
        "D2": ad | {f"fleet.rover_{r}.revoke_on_unseat" for r in "ab"},
    }[arm]


def cond_knobs(cond):
    return {"e": set(),
            "l": {"faults[0].at_s", "faults[0].until_s"},
            "n": {f"faults[0].{k}" for k in
                  ("kind", "pair[0]", "pair[1]", "at_s", "until_s")}}[cond]


def check_family(fails):
    parent = flatd(load_yaml("x47_c"))
    fam = {}
    for n in FAM:
        y = load_yaml(n)
        fam[n] = flatd(y)
        d = set(diff(parent, fam[n]))
        allowed = arm_knobs(n.split("_")[2]) | cond_knobs(n.split("_")[1]) \
            | {"variant"}
        if not d <= allowed:
            fails.append(f"TWIN {n} vs x47_c: leaves {sorted(d - allowed)} "
                         "outside the declared arm+condition knobs")
    # parsed shape guard (loader-visible values, not comments):
    for n in FAM:
        y = load_yaml(n)
        cond, arm = n.split("_")[1], n.split("_")[2]
        au = y["authority"]
        want = {"A": AUTH_A, "A0": AUTH_A, "B": AUTH_PARENT,
                "C": AUTH_PARENT, "D": AUTH_D, "D2": AUTH_D}[arm]
        if au != want:
            fails.append(f"{n}: authority block {au} != the arm's exact "
                         f"parsed shape {want}")
        for r in ("rover_a", "rover_b"):
            f = y["fleet"][r]
            roe = {"A": 1, "A0": 0, "B": 0, "C": 2, "D": 0, "D2": 0}[arm]
            if f.get("roe", 2 if arm == "C" else 0) != roe:
                fails.append(f"{n}: fleet.{r}.roe {f.get('roe')} != arm {arm}")
            if (f.get("grace_proceed") == "hold") != (arm == "A"):
                fails.append(f"{n}: fleet.{r}.grace_proceed present/absent "
                             "mismatch with arm A-only law")
            if bool(f.get("revoke_on_unseat")) != (arm == "D2"):
                fails.append(f"{n}: fleet.{r}.revoke_on_unseat mismatch "
                             "with arm D2-only law")
            for seam in ("report_policy", "task_answer_policy"):
                if seam in f:
                    fails.append(f"{n}: fleet.{r}.{seam} present — the "
                                 "decision seams stay DARK in this family")
        if "task_policy" in y["fleet"]["uav"]:
            fails.append(f"{n}: uav task_policy — inline coordinator law "
                         "moved")
        if y.get("faults") != FAULTS[cond]:
            fails.append(f"{n}: faults {y.get('faults')} != condition {cond} "
                         "window")
        if y.get("confirm") != {"lock_secs": 40, "law": "continuous",
                                "need": "two_agents"}:
            fails.append(f"{n}: confirm law drifted — two_agents is "
                         "INVARIANT across arms")
        if y.get("instrument") is not True:
            fails.append(f"{n}: instrument must ride true")
        if y["fleet"]["c2"].get("target_site") != "crash_n":
            fails.append(f"{n}: the ORDER must name crash_n in every member")
        if y["world"].get("hello_battery") not in (None, False):
            fails.append(f"{n}: hello_battery not False")
    return fam


def self_check():
    fails = []
    check_family(fails)
    if fails:
        print("SELF-CHECK: the clean family unexpectedly failed:", fails)
        return 1
    # a gate that never fails is a decoration: inject a FOURTH knob
    # (battery) and an UNDECLARED fault move into loaded dicts and
    # confirm the twin law DETECTS both.
    fam = {n: flatd(load_yaml(n)) for n in FAM}
    probe = dict(fam["x48_e_B"])
    key = next(k for k in probe if k.endswith("rover_b.battery_wh"))
    probe[key] = 60.0
    if "battery" not in " ".join(diff(flatd(load_yaml("x47_c")), probe)):
        print("SELF-CHECK: battery probe NOT detected — twin law dead")
        return 1
    # move condition e's window on an e member: condition e carries
    # NO condition knobs (the window is the parent VERBATIM), so the
    # key law must refuse it. (A move on an l member would be
    # LEGAL by that law — l's whole point is the moved window; the
    # VALUE-level guard for l/n members is the parsed faults check
    # in check_family, which this probe must not be confused with.)
    p2 = dict(fam["x48_e_C"])
    p2["faults[0].at_s"] = 50.0
    if set(diff(flatd(load_yaml("x47_c")), p2)) - (
            arm_knobs("C") | cond_knobs("e") | {"variant"}):
        print("E48_CERT_SELFCHECK (clean family passes; a fourth knob "
              "and an undeclared window move on an e member are both "
              "detected)")
        return 0
    print("SELF-CHECK: undeclared fault move NOT detected — law dead")
    return 1


def read_ledgers(d):
    out = {}
    for k in ("decisions", "comms", "shutdowns", "energy", "positions",
              "world_edits"):
        with open(os.path.join(d, f"{k}.jsonl")) as f:
            out[k] = [json.loads(l) for l in f.read().splitlines()
                      if l.strip()]
    return out


def chosen(led, start, agent=None):
    return [x for x in led["decisions"]
            if str(x.get("chosen", "")).startswith(start)
            and (agent is None or x.get("agent") == agent)]


def cell_laws(name, led, scn_dump, gates_ok, fr, fails):
    cond, arm = name.split("_")[1], name.split("_")[2]
    if name != f"x48_{cond}_{arm}":
        fails.append(f"{name}: cell name outside the family")
        return
    # loader truth vs manifest label (phantom family). The dump
    # carries the RESOLVED authority map (run_mission resolves
    # policy/grants at load — the dump says what the SIMULATOR
    # enforced, not what the yaml spelled), so the dump-side law is
    # SEMANTIC: A/A0/D/D2 resolve to the centralized map (D's grant
    # is a time window, invisible to the static resolution), B/C to
    # the control map. The yaml-shape side (check_family) is what
    # separates A's flat centralized policy from D's declared grant
    # window; the two guards together pin the arm.
    CEN = {"mission_goal": "c2", "assignment": "c2", "route": "agent",
           "discrimination": "agent", "confirm_accept": "c2",
           "work_action": "c2"}
    au = scn_dump["authority"]
    want = {"A": CEN, "A0": CEN, "B": AUTH_PARENT,
            "C": AUTH_PARENT, "D": CEN, "D2": CEN}[arm]
    if au != want:
        fails.append(f"{name}: DUMPED scenario authority {au} != arm {arm} "
                     f"resolved map {want} — the run did not load the "
                     "config the manifest names")
    for r in ("rover_a", "rover_b"):
        f = scn_dump["fleet"][r]
        roe = {"A": 1, "A0": 0, "B": 0, "C": 2, "D": 0, "D2": 0}[arm]
        if f.get("roe") != roe:
            fails.append(f"{name}: DUMPED fleet.{r}.roe {f.get('roe')} "
                         f"!= arm {arm} ({roe})")
        if (f.get("grace_proceed") == "hold") != (arm == "A"):
            fails.append(f"{name}: DUMPED grace_proceed mismatch with "
                         "arm A-only law")
        if bool(f.get("revoke_on_unseat")) != (arm == "D2"):
            fails.append(f"{name}: DUMPED revoke_on_unseat mismatch with "
                         "arm D2-only law")
    if not gates_ok:
        fails.append(f"{name}: check.score gates FAILED")
    if led["shutdowns"]:
        fails.append(f"{name}: SHUTDOWN rows present — 150/150 packs, "
                     "energy is not this entry's axis; apparatus drift")

    goals = [x for x in led["decisions"]
             if x.get("klass") == "mission_goal"
             and x.get("chosen") == "goal_met"]
    conf_n = {x["agent"] for x in led["decisions"]
              if x.get("chosen") == "confirmed:crash_n"}
    acc2 = chosen(led, "accept2:crash_n")
    if goals:
        if len(goals) != 1:
            fails.append(f"{name}: {len(goals)} goal_met rows, want 1")
        if len(conf_n) < 2 or not acc2:
            fails.append(f"{name}: goal_met without the two_agents pair "
                         f"({len(conf_n)} confirmers, accept2 {bool(acc2)})")
    # battery channel dark:
    for e in led["comms"]:
        p = e.get("payload") or {}
        if "battery_wh" in p:
            fails.append(f"{name}: battery_wh on the wire "
                         f"({e.get('kind')}) — hello_battery is false "
                         "across this family")

    uav_task = [x for x in led["decisions"]
                if str(x.get("chosen", "")).startswith("task:")
                and x.get("agent") == "uav"]
    c2_task = [x for x in led["decisions"]
               if str(x.get("chosen", "")).startswith("task:")
               and x.get("agent") == "c2"]
    first_uav_task = min((x["t"] for x in uav_task), default=None)
    fr.update({"cond": cond, "arm": arm, "goal_t": goals[0]["t"] if goals
               else None, "n_uav_task": len(uav_task),
               "first_uav_task_t": first_uav_task,
               "c2_task_ts": sorted(x["t"] for x in c2_task),
               "n_confirmers_crash_n": len(conf_n)})

    if arm in ("A", "A0"):
        uav_auth = [x for x in led["decisions"]
                    if x.get("agent") == "uav" and str(x.get("chosen", ""))
                    .startswith(("task:", "answer_yes:", "answer_no:"))]
        if uav_auth:
            fails.append(f"{name}: uav emitted {len(uav_auth)} "
                         "task/answer rows on a centralized map — the "
                         "SIMULATOR's seat law (not the policy) moved")
        early = [x for x in c2_task if x["t"] <= 15]
        if not early:
            fails.append(f"{name}: no c2 task by t<=15 — the direct-HELLO "
                         "law (c2 sees rover fixes WITHOUT the uplink) "
                         "failed to fire")
        if not any(e.get("frm") == "c2" and e.get("to") == "rover_b"
                   and e.get("kind") == "TASK" and e.get("ev") == "send"
                   for e in led["comms"]):
            fails.append(f"{name}: no direct c2->rover_b TASK wire — arm-A "
                         "tasking must ride the DIRECT rover link")
        if any(e.get("frm") == "uav" and e.get("kind") == "TASK"
               and e.get("ev") == "send" for e in led["comms"]):
            fails.append(f"{name}: a uav TASK sits on the wire in an A/A0 "
                         "cell — no-seat law moved")
        asks = chosen(led, "ask:")
        answers = [x for x in led["decisions"]
                   if str(x.get("chosen", "")).startswith("answer_")]
        if arm == "A" and (not asks or not answers):
            fails.append(f"{name}: rung-1 arm without ask/answer rows "
                         f"({len(asks)} ask, {len(answers)} answer) — the "
                         "request rung never exercised")
        if arm == "A0" and (asks or answers):
            fails.append(f"{name}: rung-0 arm emitted {len(asks)} ask rows "
                         "— orders-only law moved")
    if arm in ("B", "C"):
        if not uav_task:
            fails.append(f"{name}: no uav task rows on a map that seats "
                         "the uav — dispatcher law moved")
        if cond == "e" and (first_uav_task is None
                            or first_uav_task < 100.0):
            fails.append(f"{name}: starved condition but first uav task "
                         f"at {first_uav_task} (< 100) — ORDER-queue law "
                         "moved")
        if cond in ("n", "l") and (first_uav_task is None
                                   or first_uav_task > 80.0):
            fails.append(f"{name}: informed condition but first uav task "
                         f"at {first_uav_task} (> 80) — matched-initial-"
                         "information law moved")
    if arm == "C":
        purs = [x for x in led["decisions"]
                if str(x.get("chosen", "")).startswith("pursue:")
                and x.get("agent") in ("rover_a", "rover_b")]
        if not purs:
            fails.append(f"{name}: arm C without rover pursue rows — the "
                         "leeway rung-2 arm never acted on own beliefs")
        fr["pursue_rows"] = len(purs)
        if cond == "e":
            if chosen(led, "work_start:push_debris"):
                fails.append(f"{name}: e_C cell SHOVELLED crash_n — the "
                             "measured unmet-mission finding is moved; "
                             "re-check before believing anything")
            if goals or conf_n:
                fails.append(f"{name}: e_C cell closed or confirmed "
                             "crash_n — the measured UNMET finding moved")
    if arm in ("D", "D2"):
        late = [x for x in c2_task if x["t"] >= 105.0]
        if not late:
            fails.append(f"{name}: no c2 task at/after t=105 — the declared "
                         "grant window EXPIRED with nobody re-seated: the "
                         "window law (not comms) is what arms D/D2 test")
        if cond == "e" and not uav_task:
            fails.append(f"{name}: e-family D cell without a uav task "
                         "inside the window — the bounded-delegation "
                         "premise (in-window dispatch at ~102) moved")
        nref = len(chosen(led, "refused_work_ok"))
        fr["refused_rows"] = nref
        rev_f = chosen(led, "revoke_task")
        fr["revoke_rows"] = len(rev_f)
        fr["revoke_ts"] = [r["t"] for r in rev_f]
        if arm == "D":
            # The joule-instant issuer check (DESIGN 12.7a) must fire
            # on an expired grant whenever the hand JOULES on the dead
            # task. e_D measures exactly one (225 m of margin). In n/l
            # the seat flip can land BEFORE the joule (measured n_D:
            # c2's own re-task beat it by ~6 cm of strict-< pick —
            # tools/e48_scan.py's LOUD rover_a margin), so 0 is lawful
            # THERE; >1 in any D cell means the check fires repeatedly,
            # which the unseat-then-replace law forbids.
            if cond == "e" and nref != 1:
                fails.append(f"{name}: D e-cell refused_work_ok count "
                             f"{nref} != 1 — the joule-instant issuer "
                             "check must fire EXACTLY once on the "
                             "expired grant")
            if nref > 1:
                fails.append(f"{name}: D cell refused_work_ok {nref} > 1 "
                             "— repeated refusal means the replace/unseat "
                             "law moved")
        if arm == "D2":
            rev = chosen(led, "revoke_task")
            if len(rev) != 1 or rev[0]["t"] != 105.0:
                fails.append(f"{name}: D2 revoke_task rows {[(r['t'], r['agent']) for r in rev]} "
                             "!= exactly one at t==105.0 — the seat-flip "
                             "instant is a DECLARED constant, it must "
                             "stamp exactly")
            if cond == "e" and rev and chosen(led, "refused_work_ok"):
                fails.append(f"{name}: D2 e-cell BOTH revoked AND refused "
                             "— the revoke pre-empts the joule; the "
                             "D/D2 cost pair depends on that ordering")
    # protocol/comms facts (tables-only sources; no law):
    sends = [e for e in led["comms"] if e.get("ev") == "send"]
    fr.update({
        "comms_sends": len(sends),
        "comms_drops": sum(1 for e in led["comms"] if e.get("ev") == "drop"),
        # BACKLOGED messages only: every deliver row stamps
        # t_queued ~= t_sent (serialization); a message queued BEHIND
        # an obstruction shows t_queued - t_sent >> 1.
        "comms_queued": sum(
            1 for e in led["comms"]
            if e.get("ev") == "deliver" and e.get("t_queued") is not None
            and e["t_queued"] - (e.get("t_sent") or 0.0) > 1.0),
        "bytes_total": sum(int(e.get("bytes") or 0) for e in sends),
        "bytes_non_hello": sum(int(e.get("bytes") or 0) for e in sends
                               if e.get("kind") != "HELLO"),
        "last_flush_delivered_s": max(
            (e["t_delivered"] for e in led["comms"]
             if e.get("ev") == "deliver" and e.get("t_delivered")),
            default=None),
        "ask_rows": len(chosen(led, "ask:")),
        "answer_no_rows": len(chosen(led, "answer_no:")),
        "answer_yes_rows": len(chosen(led, "answer_yes:")),
        "work_start_rows": [x["t"] for x in chosen(led, "work_start")],
        "work_start_agents": {x["agent"]: x["t"]
                              for x in chosen(led, "work_start")},
    })
    dec_in_outage = FAULTS[cond][0] if FAULTS[cond] else None
    if dec_in_outage:
        w0, w1 = dec_in_outage["at_s"], dec_in_outage["until_s"]
        fr["decision_rows_during_outage"] = sum(
            1 for x in led["decisions"] if w0 <= x.get("t", -1) < w1)
    else:
        fr["decision_rows_during_outage"] = None
    ea = {}
    for e in led["energy"]:
        a = e.get("name")
        if a is None:
            continue
        w = ea.setdefault(a, {"wh_move": 0.0, "wh_tx": 0.0, "wh_left": None,
                              "by_mode": {}})
        w["wh_move"] += e.get("wh_move", 0.0) or 0.0
        w["wh_tx"] += e.get("wh_tx", 0.0) or 0.0
        w["wh_left"] = e.get("wh_left", w["wh_left"])
        m = e.get("mode", "?")
        w["by_mode"][m] = w["by_mode"].get(m, 0.0) + (
            (e.get("wh_move", 0.0) or 0.0) + (e.get("wh_tx", 0.0) or 0.0))
    fr["energy"] = ea


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        sys.exit(self_check())
    fails, facts = [], []
    check_family(fails)
    runs = [l.strip() for l in open(a.manifest) if l.strip()]
    if len(runs) != 36:
        fails.append(f"manifest has {len(runs)} rows, want 36 "
                     "(18 cells x 2 runs) — silent shrinkage guard")
    per = {}
    for d in runs:
        per.setdefault(os.path.basename(d.rstrip("/")), []).append(d)
    check.score(runs[0], quiet=True)          # one live gate print
    for n, ds in sorted(per.items()):
        if len(ds) != 2:
            fails.append(f"{n}: {len(ds)} runs, want 2")
        digs, oks = [], []
        for d in ds:
            ok, _ = check.score(d, quiet=True)
            oks.append(ok)
            digs.append(check.digest_from_rows(check.load_run(d)))
        if len(set(digs)) != 1:
            fails.append(f"{n}: digests DIFFER across runs {digs} — the "
                         "instrument is not deterministic")
        led = read_ledgers(ds[0])
        fr = {"cell": n, "digest": digs[0]}
        cell_laws(n, led, json.load(open(os.path.join(
            ds[0], "scenario.json")))["scen"], all(oks), fr, fails)
        fr["digests"] = digs
        facts.append(fr)
    # anchor: x48_e_B is x47_c + variant ONLY, so its DIGEST must
    # equal the entry-47 grid's x47_c row (physics identical).
    eB = next((f for f in facts if f["cell"] == "x48_e_B"), None)
    anchor = os.path.join(ROOT, "out", "e47_g1_run1", "x47_c")
    if eB and os.path.isdir(anchor):
        ad = check.digest_from_rows(check.load_run(anchor))
        if ad != eB["digest"]:
            fails.append(f"ANCHOR: x48_e_B digest {eB['digest'][:8]} != "
                         f"x47_c pinned grid digest {ad[:8]} — the "
                         "variant-only twin claim is FALSE")
    else:
        print("LOUD: anchor dir out/e47_g1_run1/x47_c absent — digest-"
              "anchor check SKIPPED here; tests/test_x48.py re-runs BOTH "
              "yamls in-process and covers this UNCONDITIONALLY")
    out = os.path.join(ROOT, "out", "e48_cert_facts.json")
    with open(out, "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    if fails:
        for x in fails:
            print("FAIL", x)
        print("E48_CERT_FAILED")
        return 1
    print(f"E48_CERT_OK ({len(per)} cells x 2 runs; family law re-proved "
          "from on-disk yamls AND the dumped scenario.jsons; check.py "
          "AUTHORITY gate passed per cell = the simulator's enforcement "
          "is certified from the ledgers; facts -> out/e48_cert_facts.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
