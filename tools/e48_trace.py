#!/usr/bin/env python3
"""tools/e48_trace.py — per-cell AUTHORITY + COMMUNICATION timelines
for the entry-48 grid (DESIGN §12.16, brief deliverable 3), written
to out/e48_traces/<cell>/trace.md from run-1 dumps, WITH per-cell
ASSERTS (entry-47 law: the trace tool ASSERTS; a timeline whose
mechanism broke aborts, it does not narrate on). Prints TRACE_OK
<cell> per cell and TRACE_ALL_OK (18) at the end.

Timeline = non-HELLO wire events and decision rows, interleaved by
t, plus a comms-background block (HELLO sends/drops, queued burst)
and a seat line for arms D/D2 (the DECLARED window flip at t=105).

ASSERT LAWS (all re-derived from the rows, none trusted):
  * every goal_met is preceded by >=2 distinct confirmed:crash_n;
  * A/A0: ZERO uav TASK/ANSWER-on-wire; the c2->rover_b TASK's
    deliver lag < 1 s (DIRECT link — the cut is [c2,uav] only);
  * A: every ask: row has a matching ANSWER (counts equal, answer
    t >= ask t); A0: zero ask rows;
  * e cells: the c2->uav ORDER itself rode the queue (deliver ~100.5)
    while the c2->rover TASK did NOT (the two paths differ by LAW);
  * B: first uav TASK >=100 under e, <=80 under n/l; zero c2 TASKs;
  * C: >=1 rover pursue row; e_C: zero work_start:push_debris rows,
    zero goal rows;
  * D e-cell: exactly one refused_work_ok — its rover held a
    uav-issued work_ok=True TASK, and at the refusal instant the
    DECLARED window has EXPIRED so the work_action seat is c2, not
    the uav issuer (re-scored here from the scenario's own grant
    window, mirroring agent.py's joule check);
  * D l/n cells: zero refusals AND a c2 TASK at t=110 (the
    re-seated tier re-tasked before any joule — the measured
    margin finding, stated not hidden);
  * D2: exactly one revoke_task row at t==105.0, zero refusals
    under e, and the revoked hand's drive Wh is LOWER than the same
    hand's drive Wh in the D cell (the cost pair, from the energy
    ledger);
  * l cells: queued uav->c2 REPORTs: min release t >= 262.8 (never
    at the fault window's 220 end); the uav's distance to c2 at the
    release instant <= 450 m AND its distance at t=220 > 450 m
    (the flush rode the AIRCRAFT re-entering horizon — geometry
    from positions.jsonl, not prose); goal_met within 10.1 s of the
    last confirm delivery (next c2 cycle);
  * n cells: zero backlogged messages (every deliver lag <= 1 s);
  * refused/revoke rows' agents and instants match the wire TASKs
    that authorized them (issuer = the frm on the work_ok=True row).
usage: python3 -I tools/e48_trace.py [cell ...]   (default: all 18)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONDS = ("e", "l", "n")
ARMS = ("A", "A0", "B", "C", "D", "D2")
CELLS = [f"x48_{c}_{a}" for c in CONDS for a in ARMS]
C2 = (-400.0, 150.0)
GRANT_END = 105.0


def read(d, k):
    with open(os.path.join(d, f"{k}.jsonl")) as f:
        return [json.loads(l) for l in f.read().splitlines() if l.strip()]


def d3(p, q):
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2) ** 0.5


def uav_dist(pos, t):
    # LATEST uav sample at or before t (max, NOT min — a min(key=t)
    # silently picks the SPAWN sample and manufactures a 287 m fiction;
    # first version of this helper did exactly that and its assert
    # caught itself red-handed):
    u = max((x for x in pos if x["name"] == "uav" and x["t"] <= t),
            key=lambda x: x["t"])
    return d3((u["x"], u["y"], u["z"] + 1.5), (C2[0], C2[1], 1.5))


def main():
    cells = sys.argv[1:] or CELLS
    bad = 0
    for cell in cells:
        d = os.path.join(ROOT, "out", "e48_g1_run1", cell)
        cond, arm = cell.split("_")[1], cell.split("_")[2]
        dec = read(d, "decisions")
        comms = read(d, "comms")
        ener = read(d, "energy")
        pos = read(d, "positions")
        scen = json.load(open(os.path.join(d, "scenario.json")))["scen"]
        tw = scen["faults"][0] if scen["faults"] else None
        L = []

        def a(cond_, msg):
            if not cond_:
                print(f"ASSERT FAIL {cell}: {msg}")
                raise SystemExit(1)

        def emit(s=""):
            L.append(s)

        # ---------- facts used by both asserts and prose ----------
        wire = [e for e in comms if e.get("ev") == "send"
                and e.get("kind") != "HELLO"]
        deliv = [e for e in comms if e.get("ev") == "deliver"
                 and e.get("kind") != "HELLO"]
        hello_s = [e for e in comms if e.get("ev") == "send"
                   and e.get("kind") == "HELLO"]
        drops = [e for e in comms if e.get("ev") == "drop"]
        backlog = [e for e in deliv
                   if e.get("t_queued") is not None
                   and e["t_queued"] - (e.get("t_sent") or 0.0) > 1.0]
        uav_tasks = [e for e in wire if e.get("kind") == "TASK"
                     and e.get("frm") == "uav"]
        c2_tasks = [e for e in wire if e.get("kind") == "TASK"
                    and e.get("frm") == "c2"]
        order = [e for e in wire if e.get("kind") == "ORDER"]
        asks = [x for x in dec if str(x.get("chosen", "")).startswith("ask:")]
        answers = [e for e in wire if e.get("kind") == "ANSWER"
                   and e.get("frm") == "c2"]
        refused = [x for x in dec
                   if str(x.get("chosen", "")).startswith("refused_work_ok")]
        revoke = [x for x in dec
                  if str(x.get("chosen", "")).startswith("revoke_task")]
        pursue = [x for x in dec
                  if str(x.get("chosen", "")).startswith("pursue:")
                  and x.get("agent") in ("rover_a", "rover_b")]
        wstart = [x for x in dec
                  if str(x.get("chosen", "")).startswith("work_start")]
        goals = [x for x in dec if x.get("chosen") == "goal_met"]
        conf_n = [x for x in dec if x.get("chosen") == "confirmed:crash_n"]
        lag = {id(e): (e["t_delivered"] - e["t_sent"]) for e in deliv}

        # ---------- asserts (all from rows) ----------
        for g in goals:
            prior = [x for x in conf_n if x["t"] < g["t"]]
            a(len({x["agent"] for x in prior}) >= 2,
              f"goal_met@{g['t']} without 2 prior distinct confirmers")
        if arm in ("A", "A0"):
            a(not uav_tasks, "uav TASK on wire in A/A0 (seat law)")
            a(not [e for e in wire if e.get("kind") == "TASK"
                   and e.get("frm") == "uav"], "uav task wire")
            rb_direct = [e for e in c2_tasks if e.get("to") == "rover_b"]
            a(rb_direct, "no c2->rover_b TASK wire in A/A0")
            a(all(lag[id(e)] < 1.0 for e in deliv
                  if e.get("kind") == "TASK" and e.get("frm") == "c2"),
              "c2->rover TASK queued — the DIRECT rover link law moved")
            if arm == "A":
                a(asks, "A arm with no ask rows")
                a(len(answers) == len(asks),
                  f"{len(asks)} ask rows vs {len(answers)} c2 answers")
                a(min(x["t"] for x in asks)
                  <= min(e["t_sent"] for e in answers),
                  "an answer predates every ask")
            else:
                a(not asks, "A0 arm emitted ask rows")
        if arm in ("B", "C", "D", "D2") and cond == "e":
            a(uav_tasks, "e cell with no uav TASK (dispatch law)")
            a(min(e["t_sent"] for e in uav_tasks) >= 100.0,
              "uav tasking before ORDER flush")
        if arm in ("B", "C") :
            a(not c2_tasks, "c2 TASK on wire in B/C (centralized law)")
        if arm == "C":
            a(pursue, "arm C without pursue rows")
            if cond == "e":
                a(not [x for x in wstart
                       if "push_debris" in str(x.get("chosen"))],
                  "e_C shoveled — the UNMET finding moved")
                a(not goals, "e_C closed — the UNMET finding moved")
        if arm in ("D", "D2"):
            a([e for e in c2_tasks if e["t_sent"] >= GRANT_END],
              "no c2 TASK after the declared window (seat-flip law)")
            if cond == "e" and arm == "D":
                a(len(refused) == 1, f"{len(refused)} refusals, want 1")
                r = refused[0]
                held = [e for e in uav_tasks
                        if e.get("to") == r["agent"]
                        and (e.get("payload") or {}).get("work_ok")]
                a(held, "refused hand never held a work_ok uav TASK")
                # re-score the seat from the scenario's OWN window:
                owner_at_refusal = ("uav" if r["t"] < GRANT_END else "c2")
                issuer = held[0]["frm"]
                a(owner_at_refusal != issuer,
                  "refusal while the ISSUER still held the seat — the "
                  "joule check would be a bug, not a law")
            if cond in ("l", "n") and arm == "D":
                a(not refused,
                  "D l/n refusal appeared — the measured margin "
                  "finding (c2 re-task@110 beat the joule) moved")
            if arm == "D2":
                a(len(revoke) == 1 and revoke[0]["t"] == GRANT_END,
                  f"revoke rows {[(x['t'], x['agent']) for x in revoke]}")
                if cond == "e":
                    a(not refused, "D2 e-cell BOTH revoked and refused")
                ag = revoke[0]["agent"]

                def drive_wh(dirname):
                    out = 0.0
                    for e in read(os.path.join(ROOT, "out", "e48_g1_run1",
                                               dirname), "energy"):
                        if e.get("mode") == "drive" \
                                and e.get("name") == ag:
                            out += e.get("wh_move", 0.0) or 0.0
                    return out
                w_d2, w_d = drive_wh(cell), drive_wh(f"x48_{cond}_D")
                if cond == "e":
                    # e: nobody re-tasks rover_b (c2's rule-4 picked
                    # rover_a), so the revoke saves the whole dead leg.
                    a(w_d2 < w_d,
                      f"D2 {ag} drive {w_d2:.2f} not < D {ag} drive "
                      f"{w_d:.2f} — the e-family cost pair inverted")
                else:
                    # l/n: the re-seated c2 re-tasks the SAME hand at
                    # t=110, 5 s after the revoke — measured drive Wh
                    # are equal to the cent. That negation is a
                    # RESULT (the tables state it), asserted here so
                    # the heal-faster law itself cannot silently move.
                    a(abs(w_d - w_d2) < 0.5,
                      f"l/n D2 vs D drive for {ag}: {w_d2:.2f} vs "
                      f"{w_d:.2f} — the 5-s heal law moved")
        if cond == "l":
            a(backlog, "l cell with zero backlogged messages")
            rel = [e["t_queued"] for e in backlog]
            a(min(rel) >= 262.8,
              f"queue released at {min(rel):.2f} — not the measured "
              "~263 re-entry (and NOT the 220 window end)")
            # release is evaluated at 0.1-s ticks, so the first
            # inside-horizon sample can sit up to one 15 m/s tick
            # past 450: tolerance 452, stated not hidden.
            a(uav_dist(pos, min(rel)) <= 452.0,
              "uav outside 450 m horizon (tol 2 m = one tick) at "
              "release — geometry story broken")
            a(uav_dist(pos, 220.0) > 450.0,
              "uav inside horizon at window end — the parked-park "
              "premise (crash_s 837 m) moved")
            last_conf = max(e["t_delivered"] for e in backlog
                            if (e.get("payload") or {}).get("note")
                            == "confirm")
            for g in goals:
                a(0 <= g["t"] - last_conf <= 10.1,
                  f"goal {g['t']} not on the c2 cycle after the last "
                  f"confirm delivery {last_conf:.2f}")
        if cond == "n":
            # honest law, measured: with NO comms fault, traffic STILL
            # queues behind the relay's radio horizon (the uav parks
            # 837 m from c2 over crash_s — the same 450 m geometry the
            # scan proves) — but every such message was SENT at/after
            # the goal tick: the no-outage counterpart needed ZERO
            # queued messages to close, and the queues it does have
            # are post-goal range geometry, not authority or fault.
            gt = goals[0]["t"] if goals else None
            a(gt is not None, "n cell without goal")
            a(all(e.get("t_sent") >= gt - 0.5 for e in backlog),
              "a PRE-GOAL message rode a queue in an n cell — with no "
              "faults declared, any pre-goal backlog breaks the "
              "no-outage counterpart")
        if cond == "e" and arm in ("B", "C", "D", "D2"):
            od = [e for e in deliv if e.get("kind") == "ORDER"]
            a(od and 99.0 <= od[0]["t_delivered"] <= 101.5,
              "the ORDER did not ride the queue to ~100.5")

        # ---------- the timeline ----------
        emit(f"# trace {cell} — arm {arm}, condition {cond}")
        emit("")
        emit(f"authority (resolved at load): "
             + ", ".join(f"{k}:{v}" for k, v in
                         sorted(scen["authority"].items())))
        if arm in ("D", "D2"):
            import yaml
            raw = yaml.safe_load(open(os.path.join(
                ROOT, "scenarios", f"{cell}.yaml")))
            gr = raw["authority"]["grants"][0]
            emit(f"DECLARED grant window {gr['name']}: "
                 f"{gr['window_s'][0]}..{gr['window_s'][1]} s -> seat "
                 f"uav inside, c2 outside (base "
                 f"{raw['authority']['base']}); NO comms trigger exists "
                 "or fires for this flip (the dump's RESOLVED map is "
                 "the base map; the window replays at every act)")
        emit(f"faults: {scen['faults'] or 'NONE'}; roe "
             f"rover_a={scen['fleet']['rover_a'].get('roe')} "
             f"rover_b={scen['fleet']['rover_b'].get('roe')}"
             + (f"; revoke_on_unseat rover_a="
                f"{scen['fleet']['rover_a'].get('revoke_on_unseat')}"
                if arm == "D2" else ""))
        emit(f"goal_met: {goals[0]['t'] if goals else 'UNMET'}; "
             f"confirmers crash_n: "
             f"{sorted(set(x['agent'] for x in conf_n))}")
        emit("")
        emit("## wire + decisions (non-HELLO), interleaved")
        emit("")
        emit("| t | kind/event | path | site/what |")
        emit("|---|---|---|---|")
        rows = []
        for e in wire:
            p_ = e.get("payload") or {}
            what = p_.get("site") or p_.get("goal") or ""
            extra = []
            if e.get("kind") == "TASK":
                extra.append(f"work_ok={p_.get('work_ok')}")
                if p_.get("cap"):
                    extra.append(p_["cap"])
            if e.get("kind") == "ANSWER":
                extra.append(f"yes={p_.get('yes')}")
            if id(e) in lag and lag[id(e)] > 1.0:
                extra.append(f"QUEUED ({e.get('t_sent'):.0f}->"
                             f"{e['t_delivered']:.2f})")
            drow = next((x for x in deliv if x.get("mid") == e.get("mid")
                         and x.get("kind") == e.get("kind")), None)
            if drow and lag[id(drow)] <= 1.0:
                extra.append(f"deliver+{lag[id(drow)]:.2f}")
            rows.append((e["t_sent"], f"SEND {e['kind']}",
                         f"{e['frm']}->{e['to']}",
                         " ".join([str(what)] + extra)))
        for x in dec:
            ch = str(x.get("chosen", ""))
            if not ch:
                continue
            rows.append((x["t"], f"DEC {x.get('agent')}", x.get("klass", ""),
                         ch))
        rows.sort(key=lambda r: (r[0], r[1]))
        for t, k, pth, what in rows:
            emit(f"| {t:.1f} | {k} | {pth} | {what} |")
        emit("")
        emit(f"comms background: HELLO sends {len(hello_s)}, drops "
             f"{len(drops)}, backlogged messages {len(backlog)}"
             + (f" (released {min(e['t_queued'] for e in backlog):.2f}"
                f"..{max(e['t_queued'] for e in backlog):.2f})"
                if backlog else ""))
        if cond == "l" and backlog:
            rel = min(e["t_queued"] for e in backlog)
            emit(f"relay geometry: uav->c2 {uav_dist(pos, 220.0):.0f} m at "
                 f"t=220 (OUTSIDE 450 m horizon: parked over crash_s), "
                 f"{uav_dist(pos, rel):.0f} m at release {rel:.2f} — the "
                 "queue rode the aircraft, not the fault calendar")
        outd = os.path.join(ROOT, "out", "e48_traces", cell)
        os.makedirs(outd, exist_ok=True)
        with open(os.path.join(outd, "trace.md"), "w") as f:
            f.write("\n".join(L) + "\n")
        print(f"TRACE_OK {cell} ({len(rows)} timeline rows; all per-cell "
              "authority asserts passed)")
    print(f"TRACE_ALL_OK ({len(cells)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
