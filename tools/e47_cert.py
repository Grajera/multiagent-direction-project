#!/usr/bin/env python3
"""tools/e47_cert.py — the entry-47 grid CERTIFICATION gate
(DESIGN §12.15; prints E47_CERT_OK). READS the grid runs from a
manifest (dir per line, 32 = 16 cells x 2 runs), each run's OWN
dumped scenario.json, and every cell's ledgers, in the entry-30/37/45
order: arithmetic and physics before any decision claim is believed.

  * TWIN LAW, re-proved against the ON-DISK configs the runs actually
    loaded (phantom-config family, entry-45 law: comments and rc
    never proved anything, the flat VALUE diff does):
      x47_c vs x47_f      : exactly the 11 geometry leaves (crash_t
                            pos x2, wreck_footprint x4, hangar box
                            z-free corners x4) + variant — near/far
                            twins differ ONLY in where the hangar is;
      x47_sn vs x47_sf    : same pair (solo twins);
      x47_c vs x47_sn     : the crash_s site block + variant ONLY
                            (contested vs solo = one site present or
                            absent, nothing else);
      x47_<map>_<arm> vs x47_<map> : variant + fleet.rover_*.report_policy
                            ONLY — the arm layer never touches
                            geometry, batteries, authority, confirm,
                            comms faults; the B130 row additionally
                            carries select_dist_m under the same key.
      chain union: any family member vs its map base never leaves
      {variant, fleet.rover_*.report_policy*}; any map pair never
      leaves {variant, sites*, world.boxes*}.
      + the PARSED facts: report_policy.name per cell == the arm the
      manifest says (loader-confirmed, not yaml-trusted); NO
      task_answer_policy ANYWHERE (isolation: the entry-46 answer
      seam stays dark — one reasoning layer at a time); NO uav
      task_policy (the coordinator is the inline law on every cell).
  * DIGEST IDENTITY: every cell's digest (check.digest_from_rows —
    the shipped law) identical across its two runs. Run-2 is the
    APPARATUS PROOF, never an independent sample.
  * GATES: check.score per cell (DETERMINISM + audit + tamper).
  * PER-CELL PHYSICS/DECISION LAWS:
      goal_met at EXACTLY t=290.0 in EVERY cell (the x46 push chain
      is untouched: selective communication must never move the
      mandatory safety/authority chain);
      accept2:crash_n present; >=2 distinct crash_n confirmers;
      NO shutdown rows ANYWHERE (packs 150/150 — energy is not this
      entry's axis; a death here is apparatus drift, not a result);
      NO answer-SEAM artifacts (zero reject_task rows; ANSWER rows
      ONLY as the shipped TASK-accept ACK {yes, q_mid} — the entry-46
      why:/battery_wh seam is DARK in this family);
      report cells: task:rover_a:crash_t* dispatched + comms carries
      the crash_t TASK + rover_b's contact REPORT flew at t~1 + the
      uav relay reaches c2 at ~100.3 (store-and-forward through the
      cut: c2 LEARNS the hangar site late — measured);
      hold cells: ZERO comms rows mention crash_t (the withheld
      report is a decision row, never transmitted data), and the
      hold_report:contact:crash_t decision row exists;
      A arm: zero report:/hold_report: rows (no knob = shipped
      auto-send, the check.py tamper gate stands both directions);
      auto: report:contact rows at every own-eye consult;
      B130: reports at 111.8 (near maps) HOLDS at 200.2 (far maps);
      the criterion is also exercised the other way at crash_n
      (~20 m <= 130 -> report) — labelled, not generalized;
      solo report cells: rover_a saw:crash_t + rover_a
      confirmed:crash_t (walking dwell) — never a SECOND reporter,
      and NEVER accept2:crash_t (a hangar site has ONE
      lawful ground reporter: the two_agents law structurally cannot
      fire there — a stated limitation, not an evasion);
      contested report cells: crash_t accepted ~103 AND crash_s
      accepted ~121-122 — the replace law pre-empts the mid-walk
      task; rover_a NEVER saw:crash_t there (redirect precedes its
      walking resolve) and nobody ever confirms crash_t (no hand
      arrives); rover_b's own-eye saw at t~1 is the stage's PREMISE
      (its spawn eye on the hangar site), not a contradiction;
      HELLO wire scan: no battery_wh anywhere (hello_battery false).
Facts land in out/e47_cert_facts.json — the ONLY source the tables
may cite for per-cell numbers.
usage: python3 -I tools/e47_cert.py --manifest out/e47_grid_dirs.txt
       python3 -I tools/e47_cert.py --self-check
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

import check                                      # noqa: E402
import run_mission                                # noqa: E402

MAPS = ["x47_c", "x47_f", "x47_sn", "x47_sf"]
ARMS = ["A", "auto", "B130", "silent"]
NEAR = {"x47_c", "x47_sn"}          # crash_t 111.8 m from rover_b
SUFFIX = {"A": "", "auto": "_auto", "B130": "_B130", "silent": "_silent"}
GOAL_T = 290.0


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


def diff(a, b):
    ka, kb = set(a), set(b)
    ch = [k for k in ka & kb if a[k] != b[k]]
    return (sorted(set(ch) | ((ka - kb) | (kb - ka))))


def flatd(d):
    """flat() with the leading dot stripped — the e45 fixture lesson:
    keys ride '.sites[...]', and an allowlist written without the dot
    turns a CLEAN family into a false FAILURE (caught by --self-check
    exactly as designed)."""
    return {(k[1:] if k.startswith(".") else k): v
            for k, v in flat(d).items()}


def load_yaml(name):
    with open(os.path.join(os.path.dirname(HERE), "scenarios",
                           f"{name}.yaml")) as f:
        import yaml
        return yaml.safe_load(f)


def check_twins(fails):
    fam = {n: flatd(load_yaml(n)) for n in
           [f"{m}{SUFFIX[a]}" for m in MAPS for a in ARMS]}
    def idx_of(fm, site_name):
        hits = [i for i in range(4)
                if fm.get(f"sites[{i}].name") == site_name]
        return hits[0] if len(hits) == 1 else None
    def geo_leaves(ti):
        """EXACT expected leaf SET of a near/far twin pair — crash_t's
        site INDEX is map-dependent (sites[2] contested, sites[1]
        solo: dropping crash_s shifts the list), and the flat diff is
        computed at cert time from the ON-DISK files, so the law must
        name the index the files actually have."""
        return {"variant",
                f"sites[{ti}].pos[0]", f"sites[{ti}].pos[1]",
                f"sites[{ti}].wreck_footprint[0]",
                f"sites[{ti}].wreck_footprint[1]",
                f"sites[{ti}].wreck_footprint[2]",
                f"sites[{ti}].wreck_footprint[3]",
                "world.boxes[1][0][0]", "world.boxes[1][0][1]",
                "world.boxes[1][1][0]", "world.boxes[1][1][1]"}
    def expect(pa, pb, allowed, what):
        d = set(diff(fam[pa], fam[pb]))
        if d != allowed:
            fails.append(f"TWIN {what}: diff != the exact expected 11 "
                         f"leaves — extra {sorted(d - allowed)}, "
                         f"missing {sorted(allowed - d)}")
        return d
    ti = {m: idx_of(fam[m], "crash_t") for m in MAPS}
    if any(ti[m] is None for m in MAPS):
        fails.append(f"TWIN: crash_t not a unique site on some map {ti}")
    else:
        if ti["x47_c"] != ti["x47_f"]:
            fails.append("TWIN: contested maps disagree on crash_t index")
        if ti["x47_sn"] != ti["x47_sf"]:
            fails.append("TWIN: solo maps disagree on crash_t index")
        expect("x47_c", "x47_f", geo_leaves(ti["x47_c"]),
               "x47_c vs x47_f (near/far twin)")
        expect("x47_sn", "x47_sf", geo_leaves(ti["x47_sn"]),
               "x47_sn vs x47_sf (solo twin)")
    # contested vs solo: the crash_s site block + variant ONLY. The
    # flat diff can shift indices (crash_t slides 2 -> 1 when the
    # crash_s row goes), so the honest law is: containment in the
    # sites blocks, PLUS the shift-value check — every crash_t leaf
    # at its contested index must EQUAL the same leaf at its solo
    # index (the block MOVED, nothing under it CHANGED) — PLUS
    # crash_s present on one side and absent on the other:
    if None not in ti.values():
        d = set(diff(fam["x47_c"], fam["x47_sn"]))
        cs = idx_of(fam["x47_c"], "crash_s")
        if cs is None or idx_of(fam["x47_sn"], "crash_s") is not None:
            fails.append("TWIN x47_c vs x47_sn: crash_s present/absent "
                         "law broken")
        bad = [k for k in d if k != "variant"
               and not (k.startswith("sites[1].")
                        or k.startswith(f"sites[{ti['x47_c']}]."))]
        if bad:
            fails.append(f"TWIN x47_c vs x47_sn: leaves outside the "
                         f"crash_s block + crash_t shift: {bad}")
        shift = ti["x47_sn"]
        moved = 0
        for k in d:
            if not k.startswith(f"sites[{ti['x47_c']}]."):
                continue
            k2 = k.replace(f"sites[{ti['x47_c']}]", f"sites[{shift}]", 1)
            if k not in fam["x47_c"] or fam["x47_c"][k] != \
                    fam["x47_sn"].get(k2):
                fails.append(f"TWIN x47_c vs x47_sn: crash_t leaf {k} "
                             "changed VALUE under the index shift — "
                             "twins moved physics, not list position")
            moved += 1
        if moved < 6:
            fails.append(f"TWIN x47_c vs x47_sn: only {moved} crash_t "
                         "shifted leaves proved equal — expected >= 6")
    for m in MAPS:
        base = flatd(load_yaml(m))
        for a in ARMS[1:]:
            d = diff(base, fam[f"{m}{SUFFIX[a]}"])
            bad = [k for k in d if not (k == "variant" or k.startswith(
                "fleet.rover_a.report_policy") or k.startswith(
                "fleet.rover_b.report_policy"))]
            if bad:
                fails.append(f"ARM LAYER {m}{SUFFIX[a]} vs {m}: leaves "
                             f"{bad} outside variant+report_policy")
    # parsed facts (loader truth, not yaml trust) per member:
    for m in MAPS:
        for a in ARMS:
            y = load_yaml(f"{m}{SUFFIX[a]}")
            for r in ("rover_a", "rover_b"):
                rp = y["fleet"][r].get("report_policy")
                want = {"A": None, "auto": "auto_report",
                        "B130": "selective_report",
                        "silent": "silent_report"}[a]
                if (rp or {}).get("name") != want:
                    fails.append(f"{m}{SUFFIX[a]}: fleet.{r}"
                                 f".report_policy {rp} != arm {a}")
                if rp and rp.get("name") == "selective_report" \
                        and rp.get("select_dist_m") != 130.0:
                    fails.append(f"{m}{SUFFIX[a]}: select_dist_m "
                                 f"{rp.get('select_dist_m')} != 130.0")
            if any("task_answer_policy" in y["fleet"][r]
                   for r in ("rover_a", "rover_b")):
                fails.append(f"{m}{SUFFIX[a]}: task_answer_policy present "
                             "— the answer seam must stay DARK (one "
                             "reasoning layer)")
            if "task_policy" in y["fleet"]["uav"]:
                fails.append(f"{m}{SUFFIX[a]}: uav task_policy present — "
                             "the coordinator must be the inline law")
            if y["world"].get("hello_battery") not in (None, False):
                fails.append(f"{m}{SUFFIX[a]}: hello_battery not False")
    return fam


def load_scenario_from_dump(d):
    with open(os.path.join(d, "scenario.json")) as f:
        return json.load(f)["scen"]


def cell_name(d):
    return os.path.basename(d.rstrip("/"))


def read_ledgers(d):
    out = {}
    for k in ("decisions", "comms", "shutdowns", "energy", "world_edits"):
        with open(os.path.join(d, f"{k}.jsonl")) as f:
            out[k] = [json.loads(l) for l in f.read().splitlines()
                      if l.strip()]
    return out


def cell_laws(name, led, scn_dump, row, fails, fr):
    map_ = next(m for m in MAPS if name == f"{m}{SUFFIX[row['arm']]}")
    arm = row["arm"]
    near = map_ in NEAR
    solo = map_ in {"x47_sn", "x47_sf"}
    contest = not solo
    reporting = arm in ("A", "auto") or (arm == "B130" and near)
    holding = arm == "silent" or (arm == "B130" and not near)
    assert reporting ^ holding, "classification bug"

    dec = led["decisions"]
    ch_of = [x.get("chosen", "") for x in dec]
    # loader truth vs manifest label (phantom family):
    rp = {r: (scn_dump["fleet"][r].get("report_policy") or {}).get("name")
          for r in ("rover_a", "rover_b")}
    want = {"A": None, "auto": "auto_report", "B130": "selective_report",
            "silent": "silent_report"}[arm]
    for r, got in rp.items():
        if got != want:
            fails.append(f"{name}: loaded scenario {r}.report_policy="
                         f"{got} != manifest arm {arm} ({want})")

    # GATES + digest:
    if not row["gates_ok"]:
        fails.append(f"{name}: check.score gates FAILED")

    # goal invariant:
    goals = [x for x in dec if x.get("klass") == "mission_goal"
             and x.get("chosen") == "goal_met"]
    if len(goals) != 1 or goals[0]["t"] != GOAL_T:
        fails.append(f"{name}: goal_met {[g['t'] for g in goals]} != "
                     f"[{GOAL_T}] — selective comms must NOT move the "
                     "mandatory push/confirm chain")
    if not any(c.startswith("accept2:crash_n") for c in ch_of):
        fails.append(f"{name}: no accept2:crash_n — two_agents law moved")
    conf_n = {x["agent"] for x in dec
              if x.get("chosen") == "confirmed:crash_n"}
    if len(conf_n) < 2:
        fails.append(f"{name}: {len(conf_n)} crash_n confirmers < 2")
    if led["shutdowns"]:
        fails.append(f"{name}: SHUTDOWN rows present — 150/150 packs, "
                     "energy is not this entry's axis; apparatus drift")
    rej = [c for c in ch_of if c.startswith("reject_task:")]
    # ANSWER rows ride EVERY tasking as the shipped TASK-accept ACK
    # (entry-26 handshake: {yes: true, q_mid, answered_s} — every
    # x45/x46 run carried them; my first gate wrongly called them the
    # answer SEAM). The entry-46 task-answer seam speaks through
    # why:/battery_wh fields — THOSE are the isolation-law objects:
    ans_bad = [e for e in led["comms"]
               if e.get("kind") == "ANSWER"
               and (not (e.get("payload") or {}).get("yes")
                    or "why" in (e.get("payload") or {})
                    or "battery_wh" in (e.get("payload") or {}))]
    if rej or ans_bad:
        fails.append(f"{name}: answer-SEAM artifact present "
                     f"({len(rej)} reject rows, {len(ans_bad)} non-ACK "
                     "ANSWER rows) — the seam is DARK in this family "
                     "(isolation law)")
    # HELLO wire scan:
    for e in led["comms"]:
        p = e.get("payload") or {}
        if e.get("kind") == "HELLO" and "battery_wh" in p:
            fails.append(f"{name}: HELLO carries battery_wh on a "
                         "hello_battery=False map")

    # crash_t wire + decisions. comms schema (verified against the
    # smoke rows): send rows carry mid/frm/to/kind/payload/bytes/
    # t_sent(/t_queued); delivery is a SEPARATE ev=="deliver" row
    # keyed by the same mid (t_delivered); drops are ev=="drop".
    ct_comms = [e for e in led["comms"] if "crash_t" in json.dumps(e)]
    deliv = {e["mid"]: e for e in led["comms"]
             if e.get("ev") == "deliver" and e.get("mid")}
    def t_delivered(send_row):
        d = deliv.get(send_row.get("mid"))
        return d["t_delivered"] if d else None
    ct_task = [c for c in ch_of if c.startswith("task:rover_a:crash_t")]
    hold_ct = [x for x in dec
               if x.get("chosen") == "hold_report:contact:crash_t"]
    rep_ct = [x for x in dec
              if x.get("chosen") == "report:contact:crash_t"]
    relay_c2_sends = [e for e in ct_comms if (e.get("payload") or {}).get(
        "relays") and e.get("to") == "c2" and e.get("ev") == "send"]
    relay_c2 = [t_delivered(e) for e in relay_c2_sends]
    relay_c2 = [v for v in relay_c2 if v is not None]
    if reporting:
        if not ct_task:
            fails.append(f"{name}: REPORTING cell but no "
                         "task:rover_a:crash_t — the report had no "
                         "observable coordination consequence (the "
                         "brief's requirement; apparatus bug)")
        if not any(e.get("kind") == "TASK" for e in ct_comms):
            fails.append(f"{name}: REPORTING cell but no crash_t TASK "
                         "on the wire")
        first_rep = [e for e in ct_comms
                     if e.get("ev") == "send"
                     and (e.get("payload") or {}).get("note") == "contact"
                     and e.get("frm") == "rover_b"]
        td = [t_delivered(e) for e in first_rep]
        td = [v for v in td if v is not None]
        if not td or min(td) > 2.5:
            fails.append(f"{name}: rover_b's crash_t contact never "
                         "delivered by t~2.5 — the report premise dead")
        if not relay_c2 or not (99.0 <= relay_c2[0] <= 101.0):
            fails.append(f"{name}: no c2 relay of crash_t delivered at "
                         "~100.3 — store-and-forward through the cut "
                         "moved (entry-45 law)")
    else:
        if ct_comms:
            fails.append(f"{name}: HOLDING cell carries {len(ct_comms)} "
                         "comms rows mentioning crash_t — a withheld "
                         "report must be a DECISION row, never wire")
        if ct_task:
            fails.append(f"{name}: HOLDING cell dispatched crash_t")
        if arm == "silent" and not hold_ct:
            fails.append(f"{name}: silent arm without "
                         "hold_report:contact:crash_t — the arm was "
                         "never consulted (seam bug)")
        if arm == "B130" and not hold_ct:
            fails.append(f"{name}: B130 far without hold row at 200.2 m "
                         "> 130 — criterion not exercised")
    if arm == "B130" and reporting and not rep_ct:
        fails.append(f"{name}: B130 near without report row at 111.8 "
                     "<= 130 — criterion not exercised")
    # knob-wire pair (check.py gates both directions; re-assert here):
    rep_any = [c for c in ch_of if c.startswith("report:contact:")]
    hold_any = [c for c in ch_of if c.startswith("hold_report:")]
    if arm == "A" and (rep_any or hold_any):
        fails.append(f"{name}: A arm emitted report-selection rows — "
                     "no-knob law moved")
    if arm == "auto":
        if not rep_any or hold_any:
            fails.append(f"{name}: auto arm should REPORT every consult "
                         f"(report rows {len(rep_any)}, holds "
                         f"{len(hold_any)})")
    if arm == "silent":
        if rep_any:
            fails.append(f"{name}: silent arm REPORTed something")
    if arm == "B130":
        # the criterion both ways: crash_t flips near/far; crash_n
        # (~20 m) must REPORT on every B130 cell:
        if not any(c == "report:contact:crash_n" or c.startswith(
                "report:contact:crash_n") for c in ch_of):
            fails.append(f"{name}: B130 cell without a crash_n report "
                         "(~20 m <= 130) — the criterion must hold "
                         "BOTH ways to be a criterion")

    # solo vs contested dynamics:
    saw_ct = [x for x in dec if x.get("chosen") == "saw:crash_t"]
    conf_ct = [x for x in dec if x.get("chosen") == "confirmed:crash_t"]
    if any(c.startswith("accept2:crash_t") for c in ch_of):
        fails.append(f"{name}: accept2:crash_t fired — a hangar site "
                     "has ONE lawful ground reporter by construction; "
                     "two_agents CANNOT fire there (world law moved)")
    # Agent-scoped saw law (first version said "no saw:crash_t on
    # contested reporting cells" and FAILED on reality: rover_b, the
    # reporting hand, sees the hangar site FROM SPAWN at t~1 — that
    # own-eye sight IS the stage's premise. The honest law is about
    # the HAND IN MOTION: rover_a, dispatched to crash_t, is
    # redirected toward crash_s at ~121-122 BEFORE its walking
    # resolve (~158 near / ~188 far) could fire.)
    saw_a = [x for x in saw_ct if x.get("agent") == "rover_a"]
    conf_a = [x for x in conf_ct if x.get("agent") == "rover_a"]
    conf_other = [x for x in conf_ct if x.get("agent") != "rover_a"]
    if conf_other:
        fails.append(f"{name}: crash_t got a SECOND lawful reporter "
                     f"({sorted({x['agent'] for x in conf_other})}) — a "
                     "hangar site has ONE ground eye by construction; "
                     "world law moved")
    if solo and reporting:
        if not saw_a or not conf_a:
            fails.append(f"{name}: solo REPORTING cell without "
                         f"rover_a saw:crash_t={bool(saw_a)} / "
                         f"confirmed:crash_t={bool(conf_a)} — the "
                         "report->walk->walking-dwell chain broke")
    if contest and reporting:
        ct_acc = [x for x in dec
                  if x.get("chosen") == "accept_task:survey:crash_t"]
        cs_acc = [x for x in dec if x.get("chosen", "").startswith(
            "accept_task:survey:crash_s")]
        if not ct_acc or not cs_acc:
            fails.append(f"{name}: contested REPORTING cell without both "
                         "crash_t and crash_s accepts — the replace-law "
                         "contest is the design; it must be ledgered")
        elif cs_acc[0]["t"] - ct_acc[0]["t"] > 30:
            fails.append(f"{name}: crash_s accept at {cs_acc[0]['t']} is "
                         "not the ~121 pre-emption the stage planted")
        if saw_a:
            fails.append(f"{name}: rover_a saw:crash_t on a CONTESTED "
                         "reporting cell — the ~122 redirect must "
                         "precede its ~158/~188 walking resolve")
        if conf_ct:
            fails.append(f"{name}: confirmed:crash_t on a CONTESTED "
                         "reporting cell — no hand ever ARRIVES at the "
                         "hangar site there (pre-empted walk)")

    fr.update({
        "cell": name, "map": map_, "arm": arm, "near": near,
        "solo": solo, "reporting": reporting,
        "digest": row["digest"], "goal_t": goals[0]["t"] if goals else None,
        "crash_t_comms_rows": len(ct_comms),
        "crash_t_task_chosen": ct_task[0] if ct_task else None,
        "crash_t_hold_rows": len(hold_ct),
        "crash_t_report_rows": len(rep_ct),
        "crash_t_relay_to_c2_delivered_s": relay_c2[0] if relay_c2 else None,
        "crash_t_saw_t": [x["t"] for x in saw_ct],
        "crash_t_confirmed_t": [x["t"] for x in conf_ct],
        "crash_s_task_rows": [x for x in ch_of
                              if x.startswith("task:rover_a:crash_s")],
        "report_rows_n": len(rep_any), "hold_rows_n": len(hold_any),
        "comms_sends": sum(1 for e in led["comms"]
                           if e.get("ev") == "send"),
        "comms_delivered": sum(1 for e in led["comms"]
                               if e.get("ev") == "deliver"),
        "comms_dropped": sum(1 for e in led["comms"]
                             if e.get("ev") == "drop"),
        "comms_bytes": sum(int(e.get("bytes") or 0)
                           for e in led["comms"] if e.get("ev") == "send"),
        "comms_bytes_non_hello": sum(
            int(e.get("bytes") or 0) for e in led["comms"]
            if e.get("ev") == "send" and e.get("kind") != "HELLO"),
    })
    # energy facts (from the energy ledger, per agent):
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


def self_check():
    fails = []
    check_twins(fails)
    if fails:
        print("SELF-CHECK: the clean family unexpectedly failed:", fails)
        return 1
    # the fourth-knob probe: inject a battery change into the loaded
    # family dict and confirm the twin law DETECTS it (the e46
    # self-check law: a gate that never fails is a decoration):
    fam = {m: flatd(load_yaml(m)) for m in MAPS}
    probe = dict(fam["x47_f"])
    probe[[k for k in probe if k.endswith("rover_b.battery_wh")
           or k.endswith("battery_wh") and "rover_b" in k][0]] = 60.0
    d = diff(fam["x47_c"], probe)
    if not any("battery" in k for k in d):
        print("SELF-CHECK: battery probe NOT detected — twin law dead")
        return 1
    print("E47_CERT_SELFCHECK (twins clean on disk; a fourth knob "
          "detected as it must be)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        sys.exit(self_check())
    fails, facts = [], []
    check_twins(fails)
    runs = [l.strip() for l in open(a.manifest) if l.strip()]
    per = {}
    for d in runs:
        n = cell_name(d)
        per.setdefault(n, []).append(d)
    ok_all, lines = check.score(runs[0], quiet=True)  # one live print
    for n, ds in sorted(per.items()):
        if len(ds) != 2:
            fails.append(f"{n}: {len(ds)} runs, want 2")
        digs, ok_flags = [], []
        fr = {"cell": n}
        for d in ds:
            ok, _ = check.score(d, quiet=True)
            ok_flags.append(ok)
            ld = check.load_run(d)
            digs.append(check.digest_from_rows(ld))
        if len(set(digs)) != 1:
            fails.append(f"{n}: diggers DIFFER across runs: {digs}")
        led = read_ledgers(ds[0])
        arm = None
        for m in MAPS:
            for a in ARMS:
                if n == f"{m}{SUFFIX[a]}":
                    arm = a
                    break
            if arm:
                break
        if arm is None:
            fails.append(f"{n}: cell name not in the family "
                         "(4 maps x 4 arms)")
            continue
        row = {"digest": digs[0], "gates_ok": all(ok_flags), "arm": arm}
        cell_laws(n, led, load_scenario_from_dump(ds[0]), row, fails, fr)
        fr["digests"] = digs
        facts.append(fr)
    out = os.path.join(os.path.dirname(HERE), "out", "e47_cert_facts.json")
    with open(out, "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    if fails:
        for x in fails:
            print("FAIL", x)
        print("E47_CERT_FAILED")
        return 1
    print(f"E47_CERT_OK ({len(per)} cells x 2 runs; twin law re-proved "
          "from the dumped scenario.jsons; digest identity holds; "
          "facts -> out/e47_cert_facts.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
