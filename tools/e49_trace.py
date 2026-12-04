#!/usr/bin/env python3
"""tools/e49_trace.py — per-cell GRANT + WIRE + DECISION timelines for
the entry-49 bounded-delegation grid (DESIGN §12.17), written to
out/e49_traces/<cell>/trace.md from the run-1 dumps, WITH per-cell
ASSERTS inside the tool (entry-47/48 law: the trace tool ASSERTS; a
timeline whose mechanism broke aborts, it does not narrate on).
Prints "trace ok <cell>" per cell and TRACE_ALL_OK (12) at the end.

Sections per cell:
  A. GRANT TABLE (only the 6 delegated cells x49_{e,l,n}_C + x49_p_*):
     every grant record from the DUMPED scenario.json (id, agent,
     issuer, klass, sites, window [t0,t1)) plus the decision rows that
     fall inside that window for that agent, labeled by basis.
  B. WIRE TIMELINE: every non-HELLO comms row chronological
     (t_sent, ev, kind, frm->to, bytes). ENTRY-48's measured backlog
     law: a row is BACKLOGGED when t_queued - t_sent > 1 s, and
     t_queued rides the DELIVER rows — the e48 bug read it on SENDS
     and printed "queued 0"; here it is read ONLY off delivers.
     For condition e/l the fault window from the dump ([0,100) /
     [100,220)) is printed and rows sent inside it are marked.
  C. DECISION TIMELINE: every decisions.jsonl row (t, klass, chosen,
     basis), basis=="grant" rows marked; then an ENERGY summary per
     agent (wh_move summed by mode + final wh_left, from
     energy.jsonl).
  D. DELEGATED STORY: pure facts (rows + windows), no interpretation.

ASSERT LAWS (all re-derived from the rows/dump, none trusted; check.py
already certified the five gates — this tool re-derives the ROW-level
census independently):
  (a) A/B cells (x49_{e,l,n}_A/_B): ZERO rows whose chosen starts with
      self_task:/refused_delegated:/refused_grant_expired:/
      release_grant: AND ZERO rows with basis=="grant" — the rung is
      inert without a record;
  (b) C cells: exactly 2 self_task rows at t=1.0 (rover_a, rover_b);
      exactly ONE work_start row with basis=="grant" whose t sits
      INSIDE the dumped window_s of a dumped work_action grant
      covering that agent+site (recomputed from scenario.json — the
      row's own basis field is never trusted); and its work_done pair
      (same agent, same cap:site, basis=="grant");
  (c) p_cap: exactly one refused_delegated:crash_t by rover_b, and
      ZERO work_start/work_done rows for rover_b;
  (d) p_exp: exactly one refused_grant_expired:crash_n and ZERO
      basis=="grant" work rows;
  (e) p_batt: exactly one refused_delegated:crash_n and ZERO
      basis=="grant" work rows;
  (f) any cell with a goal_met row: >=2 distinct agents have
      chosen=="confirmed:crash_n" (the two_agents pair law);
  (g) grant-window recompute, EVERY cell, EVERY row: for every
      decision row with basis=="grant" there must be at least one
      dumped grant record naming that agent whose window satisfies
      t0 <= t < t1 (half-open — the release_grant rows sitting at
      t=400.0 against [0.0,400.0) are OUTSIDE by this same law and
      carry basis "own", so (g) never sees them).
usage: python3 -I tools/e49_trace.py [cell ...]   (default: all 12)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONDS = ("e", "l", "n")
ARMS = ("A", "B", "C")
PROBES = ("p_cap", "p_exp", "p_batt")
CELLS = ([f"x49_{c}_{a}" for c in CONDS for a in ARMS]
         + [f"x49_{p}" for p in PROBES])

DELEGATED_PREFIXES = ("self_task:", "refused_delegated:",
                      "refused_grant_expired:", "release_grant:")


def cell_kind(cell):
    """'x49_e_C' -> ('e','C'); 'x49_p_cap' -> ('e','probe')."""
    n = cell[len("x49_"):]
    if n in PROBES:
        return "e", "probe"
    cond, arm = n.split("_")
    return cond, arm


def read(d, k):
    with open(os.path.join(d, f"{k}.jsonl")) as f:
        return [json.loads(l) for l in f.read().splitlines() if l.strip()]


def chosen_of(x):
    return str(x.get("chosen", ""))


def main():
    cells = sys.argv[1:] or CELLS
    for cell in cells:
        d = os.path.join(ROOT, "out", "e49_g1_run1", cell)
        if not os.path.isdir(d):
            print(f"ASSERT FAIL {cell}: run dir {d} absent")
            return 1
        cond, arm = cell_kind(cell)
        delegated = arm == "probe" or arm == "C"
        dec = read(d, "decisions")
        comms = read(d, "comms")
        ener = read(d, "energy")
        scen = json.load(open(os.path.join(d, "scenario.json")))["scen"]
        grants = scen.get("authority_agent_grants") or []
        faults = scen.get("faults") or []

        def a(ok, msg):
            if not ok:
                print(f"ASSERT FAIL {cell}: {msg}")
                raise SystemExit(1)

        def in_window(g, t):
            t0, t1 = g["window_s"]
            return t0 <= t < t1          # HALF-OPEN, the dump's own law

        # ---------- shared row facts ----------
        goals = [x for x in dec if chosen_of(x) == "goal_met"]
        conf_n = [x for x in dec
                  if chosen_of(x) == "confirmed:crash_n"]
        st = [x for x in dec if chosen_of(x).startswith("self_task:")]
        gb_rows = [x for x in dec if x.get("basis") == "grant"]
        deleg_rows = [x for x in dec
                      if chosen_of(x).startswith(DELEGATED_PREFIXES)]
        ws_g = [x for x in gb_rows if chosen_of(x).startswith("work_start")]
        wd_g = [x for x in gb_rows if chosen_of(x).startswith("work_done")]

        # ---------- (g) grant-window recompute, every basis==grant row:
        for x in gb_rows:
            a(any(g["agent"] == x["agent"] and in_window(g, x["t"])
                  for g in grants),
              f"basis=grant row {chosen_of(x)}@{x['t']} by {x['agent']} "
              "sits OUTSIDE every dumped grant window naming that agent "
              "(half-open [t0,t1) re-computed from scenario.json)")

        # ---------- (a) A/B census ----------
        if arm in ("A", "B"):
            a(not deleg_rows,
              f"arm {arm} carries {len(deleg_rows)} delegated-family rows "
              f"{[(x['t'], x['agent'], chosen_of(x)) for x in deleg_rows]}"
              " — the rung fired without a record")
            a(not gb_rows,
              f"arm {arm} carries {len(gb_rows)} basis=grant rows — the "
              "grant-free contrast is dead on arrival")

        # ---------- (b) C cells ----------
        if arm == "C":
            a(len(st) == 2 and all(x["t"] == 1.0 for x in st)
              and {x["agent"] for x in st} == {"rover_a", "rover_b"},
              f"C self_task census {[(x['agent'], x['t']) for x in st]}"
              " — want exactly rover_a+rover_b at t=1.0")
            a(len(ws_g) == 1,
              f"{len(ws_g)} basis=grant work_start rows, want exactly 1 "
              f"{[(x['agent'], x['t'], chosen_of(x)) for x in ws_g]}")
            w = ws_g[0]
            parts = chosen_of(w).split(":")       # work_start:<cap>:<site>
            cap, site = parts[1], parts[2]
            covering = [g for g in grants
                        if g["klass"] == "work_action"
                        and g["agent"] == w["agent"]
                        and site in g["sites"]
                        and in_window(g, w["t"])]
            a(covering,
              f"work_start {chosen_of(w)}@{w['t']} by {w['agent']}: no "
              "dumped work_action grant covers agent+site with the row t "
              "inside window_s (recomputed from scenario.json, the row's "
              "own basis field was NOT trusted)")
            a(len(wd_g) == 1
              and wd_g[0]["agent"] == w["agent"]
              and chosen_of(wd_g[0]) == f"work_done:{cap}:{site}",
              f"work_done pair of {chosen_of(w)} missing/mismatched: "
              f"{[(x['agent'], chosen_of(x)) for x in wd_g]}")

        # ---------- (c) p_cap ----------
        if cell == "x49_p_cap":
            rc = [x for x in dec if x.get("agent") == "rover_b"
                  and chosen_of(x) == "refused_delegated:crash_t"]
            a(len(rc) == 1,
              f"p_cap refused_delegated:crash_t (rover_b) census "
              f"{len(rc)}, want EXACTLY 1")
            wb = [x for x in dec if x.get("agent") == "rover_b"
                  and chosen_of(x).startswith(("work_start", "work_done"))]
            a(not wb,
              f"p_cap rover_b carries work rows "
              f"{[(x['t'], chosen_of(x)) for x in wb]} — a grant bought "
              "capability it does not have")

        # ---------- (d) p_exp ----------
        if cell == "x49_p_exp":
            re_ = [x for x in dec
                   if chosen_of(x) == "refused_grant_expired:crash_n"]
            a(len(re_) == 1,
              f"p_exp refused_grant_expired:crash_n census {len(re_)}, "
              "want EXACTLY 1")
            a(not ws_g and not wd_g,
              f"p_exp carries basis=grant work rows "
              f"{[(x['t'], chosen_of(x)) for x in ws_g + wd_g]} — an "
              "EXPIRED window bought work")

        # ---------- (e) p_batt ----------
        if cell == "x49_p_batt":
            rb = [x for x in dec
                  if chosen_of(x) == "refused_delegated:crash_n"]
            a(len(rb) == 1,
              f"p_batt refused_delegated:crash_n census {len(rb)}, "
              "want EXACTLY 1")
            a(not ws_g and not wd_g,
              f"p_batt carries basis=grant work rows "
              f"{[(x['t'], chosen_of(x)) for x in ws_g + wd_g]} — a 65 "
              "Wh pack paid an 80 Wh bill")

        # ---------- (f) confirmers before/at any goal ----------
        if goals:
            a(len({x["agent"] for x in conf_n}) >= 2,
              f"goal_met {goals[0]['t']} with only "
              f"{sorted({x['agent'] for x in conf_n})} crash_n "
              "confirmers — the two_agents pair law moved")

        # ---------- wire facts (ENTRY-48 backlog law, DELIVER side) ----------
        wire = [e for e in comms if e.get("kind") not in (None, "HELLO")
                and e.get("ev") in ("send", "deliver", "drop")]
        deliv_nh = [e for e in comms if e.get("kind") not in (None, "HELLO")
                    and e.get("ev") == "deliver"]
        # t_queued rides the DELIVER rows. Never read it on sends — the
        # e48 T3 bug read t_queued on SEND rows and printed "queued 0":
        backlog_mids = {e.get("mid") for e in deliv_nh
                        if e.get("t_queued") is not None
                        and e["t_queued"] - (e.get("t_sent") or 0.0) > 1.0}
        hello_s = [e for e in comms
                   if e.get("ev") == "send" and e.get("kind") == "HELLO"]
        hello_drops = [e for e in comms
                       if e.get("ev") == "drop" and e.get("kind") == "HELLO"]
        link_ev = [e for e in comms
                   if e.get("ev") in ("link_up", "link_down", "partition")]

        def in_fault(t_sent):
            return any(f["at_s"] <= t_sent < f["until_s"] for f in faults)

        # ---------- the trace document ----------
        L = []

        def emit(s=""):
            L.append(s)

        emit(f"# trace {cell} — arm {arm}, condition {cond}")
        emit("")
        emit("authority (resolved map in the dump): "
             + ", ".join(f"{k}:{v}" for k, v in sorted(
                 scen["authority"].items())))
        emit(f"faults: {faults or 'NONE'}")
        emit(f"goal_met: {goals[0]['t'] if goals else 'UNMET'}; "
             f"confirmed:crash_n by "
             f"{sorted({x['agent'] for x in conf_n})}")
        emit(f"delegated-family rows: {len(deleg_rows)}; basis=grant "
             f"rows: {len(gb_rows)}")
        emit("")

        # ---- A. GRANT TABLE (delegated cells only) ----
        if delegated:
            emit("## A. grant table (dumped scenario.json records; "
                 "windows half-open [t0,t1))")
            emit("")
            emit("| id | agent | issuer | klass | sites | window |")
            emit("|---|---|---|---|---|---|")
            for g in grants:
                emit(f"| {g['id']} | {g['agent']} | {g['issuer']} | "
                     f"{g['klass']} | {','.join(g['sites'])} | "
                     f"[{g['window_s'][0]}, {g['window_s'][1]}) |")
            emit("")
            emit("decision rows inside each grant's window for that "
                 "agent (labeled by basis; GRANT = basis==\"grant\"):")
            emit("")
            emit("| grant | t | klass | chosen | basis |")
            emit("|---|---|---|---|---|")
            for g in grants:
                inner = sorted((x for x in dec
                                if x["agent"] == g["agent"]
                                and in_window(g, x["t"])),
                               key=lambda x: (x["t"], chosen_of(x)))
                for x in inner:
                    lbl = "GRANT" if x.get("basis") == "grant" \
                        else str(x.get("basis"))
                    emit(f"| {g['id']} | {x['t']:.1f} | {x.get('klass')} | "
                         f"{chosen_of(x)} | {lbl} |")
            emit("")

        # ---- B. WIRE TIMELINE ----
        emit("## B. wire timeline (non-HELLO comms rows, chronological)")
        emit("")
        if faults:
            emit("fault window(s) from the dump: " + "; ".join(
                f"{f['kind']} {f['pair']} [{f['at_s']}, {f['until_s']})"
                for f in faults) + " — rows SENT inside are marked "
                "IN-FAULT")
            emit("")
        emit("| t_sent | ev | kind | frm->to | bytes | flags |")
        emit("|---|---|---|---|---|---|")
        for e in sorted(wire, key=lambda e: (e.get("t_sent", e.get("t", 0)),
                                             e.get("ev", ""),
                                             e.get("mid") or "")):
            flags = []
            if e.get("mid") in backlog_mids:
                flags.append(f"BACKLOGGED (queued {e['t_queued']:.2f})"
                             if e.get("ev") == "deliver"
                             else "BACKLOGGED (see deliver row)")
            if e.get("ev") == "drop" and e.get("dropped"):
                flags.append(f"dropped: {e['dropped']}")
            if cond in ("e", "l") and faults \
                    and in_fault(e.get("t_sent", 0.0)):
                flags.append("IN-FAULT")
            emit(f"| {e.get('t_sent', e.get('t', 0)):.1f} | {e.get('ev')} | "
                 f"{e.get('kind')} | {e.get('frm')}->{e.get('to')} | "
                 f"{e.get('bytes', 0)} | {', '.join(flags)} |")
        emit("")
        n_back = len(backlog_mids)
        rel = [e["t_queued"] for e in deliv_nh if e.get("mid")
               in backlog_mids]
        emit(f"backlog law (t_queued - t_sent > 1 s, t_queued read only "
             f"on DELIVER rows): backlogged non-HELLO messages {n_back}"
             + (f" (released {min(rel):.2f}..{max(rel):.2f})" if rel else
                "") + f"; HELLO sends {len(hello_s)}, HELLO drops "
             f"{len(hello_drops)}; link/partition events {len(link_ev)}")
        emit("")

        # ---- C. DECISION TIMELINE ----
        emit("## C. decision timeline (every decisions.jsonl row)")
        emit("")
        emit("| t | agent | klass | chosen | basis |")
        emit("|---|---|---|---|---|")
        for x in sorted(dec, key=lambda x: (x["t"], chosen_of(x))):
            basis = str(x.get("basis"))
            if x.get("basis") == "grant":
                basis = "**GRANT**"
            emit(f"| {x['t']:.1f} | {x['agent']} | {x.get('klass')} | "
                 f"{chosen_of(x)} | {basis} |")
        emit("")
        emit("energy (wh_move summed by mode + final wh_left, from "
             "energy.jsonl):")
        emit("")
        emit("| agent | mode sums (Wh) | tx (Wh) | wh_left (last) |")
        emit("|---|---|---|---|")
        per = {}
        for r in ener:
            d0 = per.setdefault(r["name"], {"modes": {}, "tx": 0.0,
                                            "left": None})
            d0["modes"][r["mode"]] = d0["modes"].get(r["mode"], 0.0) \
                + (r.get("wh_move") or 0.0)
            d0["tx"] += r.get("wh_tx") or 0.0
            d0["left"] = r.get("wh_left")     # rows chronological: last wins
        for ag in sorted(per):
            d0 = per[ag]
            modes = ", ".join(f"{m} {v:.3f}"
                              for m, v in sorted(d0["modes"].items()))
            emit(f"| {ag} | {modes} | {d0['tx']:.2f} | {d0['left']:.3f} |")
        emit("")

        # ---- D. DELEGATED STORY (pure facts) ----
        emit("## D. delegated story (rows only, no interpretation)")
        emit("")
        parts = []
        chain = [x for x in sorted(dec, key=lambda x: (x["t"],
                                                       chosen_of(x)))
                 if chosen_of(x).startswith(DELEGATED_PREFIXES)
                 or x.get("basis") == "grant"]
        def needed_klass(ch):
            # which grant record class each delegated-family row rides:
            # joule-side rows (work/refusal) score work_action windows;
            # assignment-side rows (self_task/release_grant) score
            # assignment windows — the same split the belts use:
            if ch.startswith(("work_start", "work_done",
                              "refused_delegated:",
                              "refused_grant_expired:")):
                return "work_action"
            return "assignment"

        def desc(g):
            return (f"{g['id']} (klass {g['klass']}) "
                    f"[{g['window_s'][0]},{g['window_s'][1]})")

        for x in chain:
            ch = chosen_of(x)
            parts_ = ch.split(":")
            # site position per row FORM: work_start/work_done carry
            # <cap>:<site>; every other delegated row is
            # <what>:<site>[:delegated]. Getting this wrong prints the
            # CAP as the site and the story then wrongly claims "no
            # dumped grant names that agent+site" for the very rows
            # assert (b) just proved covered — caught by self-reading
            # the generated x49_e_C story, before any of it shipped:
            if ch.startswith(("work_start", "work_done")):
                site = parts_[2]
            else:
                site = parts_[1] if len(parts_) > 1 else None
            klass = needed_klass(ch)
            naming = [g for g in grants
                      if g["agent"] == x["agent"]
                      and (site is None or site in g["sites"])]
            gids = [g for g in naming if g["klass"] == klass]
            live = [g for g in gids if in_window(g, x["t"])]
            if x.get("basis") == "grant" and live:
                win = ", ".join(desc(g) for g in live)
                parts.append(f"{ch} {x['agent']} t={x['t']} basis grant "
                             f"under {win}")
            elif gids:
                inside = any(in_window(g, x["t"]) for g in gids)
                parts.append(
                    f"{ch} {x['agent']} t={x['t']} basis={x.get('basis')}; "
                    f"{klass} grant(s) naming {x['agent']}+{site}: "
                    f"{', '.join(desc(g) for g in gids)}; window contains "
                    f"t={x['t']}: {inside}")
            elif naming:
                # the MEASURED p_cap quirk, printed as a fact: the
                # delegation_rung note for rover_b's self_task cites
                # test_t whose klass is work_action — the rung matched
                # agent+site+window WITHOUT a klass filter at the
                # self-task instant (assert (g) encodes exactly that
                # law; the klass-specific belt is the joule check):
                inside = any(in_window(g, x["t"]) for g in naming)
                parts.append(
                    f"{ch} {x['agent']} t={x['t']} basis={x.get('basis')}; "
                    f"NO dumped {klass} grant names {x['agent']}+{site}; "
                    f"records naming agent+site of another klass: "
                    f"{', '.join(desc(g) for g in naming)}; window "
                    f"contains t={x['t']}: {inside}")
            else:
                parts.append(
                    f"{ch} {x['agent']} t={x['t']} basis={x.get('basis')}; "
                    f"no dumped grant names {x['agent']}+{site}")
        conf_txt = "; ".join(
            f"{x['agent']}@{x['t']}" for x in
            sorted(conf_n, key=lambda x: x["t"])) or "none"
        parts.append(f"confirmed:crash_n rows: {conf_txt}")
        parts.append(f"goal_met: "
                     f"{goals[0]['t'] if goals else 'NO goal_met row (UNMET)'}")
        parts.append(f"refusal rows: "
                     + (", ".join(f"{chosen_of(x)} {x['agent']}@{x['t']}"
                                  for x in dec if chosen_of(x).startswith(
                                      ("refused_delegated:",
                                       "refused_grant_expired:")))
                        or "none"))
        parts.append(f"backlogged non-HELLO messages: {n_back}")
        emit("; ".join(parts) + ".")
        emit("")

        outd = os.path.join(ROOT, "out", "e49_traces", cell)
        os.makedirs(outd, exist_ok=True)
        with open(os.path.join(outd, "trace.md"), "w") as f:
            f.write("\n".join(L) + "\n")
        print(f"trace ok {cell} ({len(wire)} non-HELLO wire rows, "
              f"{len(dec)} decision rows, {len(grants)} dumped grants; "
              "all per-cell asserts passed)")
    print(f"TRACE_ALL_OK ({len(cells)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
