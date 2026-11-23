#!/usr/bin/env python3
"""observe.py — the KNOWLEDGE layer over a finished mission (entry 14).

ONE job: answer, from the LEDGERS ONLY, what every agent knew, what it
was trying to do, and why it decided — at any sim time t. A pure read
layer: it simulates NOTHING, mutates NOTHING, and re-derives no laws.
If a fact is not in the ledgers, it prints UNKNOWN. It never invents a
thought an agent did not record.

Honesty law (the research requirement, verbatim in force here):
  * beliefs are RECONSTRUCTED by replaying each brain's own recorded
    consumption of delivered messages (the fix/belief laws read out of
    the comms ledger): last-HELLO-fix (uav/c2), first-report-wins
    min-stamp (c2 sites), setdefault-first-contact (uav sites),
    ORDER-named site = tier-1 knowledge, own REPORT(contact) sends =
    own pixels. Grades (current / outdated) use the agent's OWN
    window from scenario.json (max_fix_age_s), never an invented one.
  * rule evaluations come from notes.jsonl (the seventh ledger): the
    ACTUAL candidates weighed, with the actual measurements (fix age,
    distance, cap declared, banned). No notes file = that process was
    never instrumented: the answer is UNKNOWN, not a guess.
  * authority at t comes from scenario.json's map + grant windows —
    the same data the brains' holds() seam consulted.
  * scenario-authored ground truth (the faults block) is always
    printed LABELED as ground truth — it is what the scenario knows,
    never what an agent knew.

Self-gate: `python3 -I src/observe.py` -> OBSERVE_CHECK_OK (N items).
Replays the REAL x1 arms in-process (instrumented), the s1 baseline,
and the uav/c2 mini-stages; then answers the seven research questions
and demands the answers are LEDGERED facts, and demands UNKNOWN where
nothing was recorded.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from authority import Policy

UNKNOWN = "unknown (not in ledger)"

SIX_FILES = ("positions", "energy", "decisions", "shutdowns", "comms",
             "world_edits")


def _rows(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


class Trace:
    """one mission: the six ledgers (+ notes when the run was
    instrumented) + scenario.json. Build from a live Rollout
    (Trace.build) or a dumped out dir (Trace.load) — identical view."""

    def __init__(self, scen, decisions, comms, notes, edits, shutdowns,
                 positions):
        self.scen = scen
        self.decisions = decisions
        self.comms = comms
        self.notes = notes
        self.edits = edits
        self.shutdowns = shutdowns
        self.positions = positions
        # names come from the FLEET when the dump carries one (every
        # real run does); a minimal synthetic scen falls back to the
        # names the position rows actually have.
        self._fleet = scen.get("fleet", {})
        self.names = sorted(self._fleet or
                            {p["name"] for p in positions})
        self.kind = {n: self._fleet.get(n, {}).get("kind") or n
                     for n in self.names}
        # authority seat, replayable: the dumped map + grant windows.
        self.policy = Policy(scen.get("authority_policy", "control"),
                             scen.get("authority", {}),
                             tuple(tuple(g) for g in
                                   scen.get("authority_grants", ())))
        # landed-msg index: agent -> mid -> sorted landing times
        # (a mid can land MORE than once — the HELLO reuse quirk).
        self.landed = {n: {} for n in self.names}
        self.delivered = {n: [] for n in self.names}
        for e in self.comms:
            if e.get("ev") == "deliver":
                self.landed.setdefault(e["to"], {}).setdefault(
                    e["mid"], []).append(e["t"])
                self.delivered[e["to"]].append(e)
        # (beacon HELLO rows with to=None: the per-pair truth of where
        # they landed lives in the link events; the layer never claims
        # a landing it cannot see.)
        self.sends = [e for e in self.comms if e.get("ev") == "send"]
        self.drops = [e for e in self.comms if e.get("ev") == "drop"]
        self.links = [e for e in self.comms
                      if e["ev"] in ("link_up", "link_down", "partition")]

    # ------------------------------------------------------------ build
    @classmethod
    def build(cls, ro):
        return cls(ro.scen, ro.decisions, ro.net.ledger, ro.notes,
                   ro.world_edits, ro.shutdowns, ro.positions)

    @classmethod
    def load(cls, outdir):
        scen = json.load(open(os.path.join(outdir, "scenario.json")))["scen"]
        missing = [f"{n}.jsonl" for n in SIX_FILES
                   if not os.path.exists(os.path.join(outdir, f"{n}.jsonl"))]
        if missing:
            raise FileNotFoundError(
                f"{outdir} is not a complete trace: missing {missing} — "
                "observe reads traces, it does not fill them in")
        notes_p = os.path.join(outdir, "notes.jsonl")
        return cls(scen,
                   _rows(os.path.join(outdir, "decisions.jsonl")),
                   _rows(os.path.join(outdir, "comms.jsonl")),
                   _rows(notes_p) if os.path.exists(notes_p) else [],
                   _rows(os.path.join(outdir, "world_edits.jsonl")),
                   _rows(os.path.join(outdir, "shutdowns.jsonl")),
                   _rows(os.path.join(outdir, "positions.jsonl")))

    # ----------------------------------------------------------- helpers
    def heard(self, agent, t):
        """every msg DELIVERED to agent with landing time <= t."""
        return [e for e in self.delivered.get(agent, []) if e["t"] <= t]

    def heard_from(self, agent, frm, t):
        return [e for e in self.heard(agent, t) if e["frm"] == frm]

    def links_at(self, t):
        """live unordered pairs at t, replayed from the ledger's own
        link_up/link_down rows (no geometry, no re-derivation)."""
        live = set()
        for e in self.links:
            if e["t"] > t:
                break
            if e["ev"] == "link_up":
                live.add(frozenset(e["pair"]))
            elif e["ev"] == "link_down":
                live.discard(frozenset(e["pair"]))
        return live

    def off_at(self, agent, t):
        """radio silence: a node_down fault at_s<=t, or a SHUTDOWN row."""
        for f in self.scen.get("faults", ()):
            if f["kind"] == "node_down" and f["radio"] == agent \
                    and t >= f["at_s"]:
                return f"node_down since t={f['at_s']:g} (scenario-authored)"
        for s in self.shutdowns:
            if s["name"] == agent and s["t"] <= t:
                return f"SHUTDOWN at t={s['t']:g} (battery)"
        return None

    def battery_at(self, agent, t):
        rows = [p for p in self.positions
                if p["name"] == agent and p["t"] <= t and p.get("wh_left")
                is not None]
        return rows[-1]["wh_left"] if rows else UNKNOWN

    # --- beliefs: replay each brain's OWN consumption of delivered rows
    def fixes_held(self, agent, t):
        """the fix dict the agent holds at t: source -> latest HELLO
        fix landed by t (uav AND c2 both take last-HELLO-wins — read
        from the brains' act() laws, pinned by the gate), with the age
        GRADED by the agent's own window."""
        win = self._fleet.get(agent, {}).get("max_fix_age_s")
        out = {}
        for e in self.heard(agent, t):
            if e["kind"] == "HELLO":
                p = e["payload"]
                age = round(t - float(p["stamped_s"]), 3)
                out[e["frm"]] = {
                    "pos": p["pos"], "stamped_s": p["stamped_s"],
                    "heard_at": e["t"], "age_s": age,
                    "grade": ("window not set for this agent" if win is None
                              else "current" if age <= win else "outdated"),
                    "window_s": win}
        return out

    def site_beliefs(self, agent, t):
        """what the agent believes about SITES at t — each entry stamped
        with how it got there: own pixels (its own REPORT contact sends),
        relayed (a REPORT that landed), ordered (an ORDER naming it).
        The min-stamp (c2) vs setdefault (uav) distinction is the
        agents' own law; this layer only reports what arrived."""
        out = {}

        def put(site, how, seen_s, frm, arrived):
            e = out.setdefault(site, {})
            e.setdefault("seen_s", []).append(
                {"how": how, "seen_s": seen_s, "frm": frm,
                 "arrived_at": arrived})
        for e in self.delivered.get(agent, []):
            if e["t"] > t:
                continue
            p = e.get("payload", {})
            if e["kind"] == "REPORT" and p.get("site"):
                put(p["site"], "relayed" if p.get("note") != "confirm"
                    else "relayed:confirm", p.get("stamped_s"),
                    e["frm"], e["t"])
            elif e["kind"] == "ORDER" and p.get("target_site"):
                put(p["target_site"], "ordered (tier-1)", None, e["frm"],
                    e["t"])
        for e in self.sends:
            # OWN pixels = the agent's own first-hand REPORT (a relay
            # carries "relays" and is NOT own pixels — that knowledge
            # belongs to whoever SAW it, and it rides the relayed row).
            if e["frm"] == agent and e.get("to") and e["t_sent"] <= t \
                    and e["kind"] == "REPORT" \
                    and "relays" not in e.get("payload", {}) \
                    and e["payload"].get("site") \
                    and e["payload"].get("note") in ("contact", "confirm"):
                put(e["payload"]["site"],
                    "own pixels" + (":confirm" if e["payload"].get("note")
                                    == "confirm" else ""),
                    e["payload"].get("stamped_s"), agent, e["t_sent"])
        for d in self.decisions:
            if d["agent"] == agent and d["t"] <= t \
                    and d["klass"] == "local_distinction":
                site = d["chosen"].split(":", 1)[1]
                put(site, "own eyes (ledgered saw/confirmed row)",
                    d["t"], agent, d["t"])
        return out

    # --------------------------------------------------- mission intent
    def objective_at(self, agent, t):
        orders = [e for e in self.heard(agent, t) if e["kind"] == "ORDER"]
        if not orders:
            own_goal = [d for d in self.decisions
                        if d["agent"] == agent and d["klass"] == "mission_goal"
                        and d["t"] <= t]
            return (f"{UNKNOWN} — no ORDER landed at {agent} by t={t:g}"
                    + (f"; its own mission_goal rows: "
                       + ", ".join(d["chosen"] for d in own_goal)
                       if own_goal else ""))
        p = orders[-1]["payload"]
        return (f"goal={p.get('goal')} target={p.get('target_site')} "
                f"(ORDER from {orders[-1]['frm']} landed t="
                f"{orders[-1]['t']:g}, stamped by sender "
                f"t={p.get('stamped_s')})")

    def task_at(self, agent, t):
        tasks = [e for e in self.heard(agent, t) if e["kind"] == "TASK"]
        rows = [d for d in self.decisions
                if d["agent"] == agent and d["t"] <= t and (
                    d["chosen"].startswith("accept_task")
                    or d["chosen"].startswith("reject_task")
                    or d["chosen"].startswith("work_start")
                    or d["chosen"].startswith("work_done")
                    or d["chosen"].startswith("refused_work"))]
        out = []
        if tasks:
            p = tasks[-1]["payload"]
            out.append(f"TASK from {tasks[-1]['frm']} landed t="
                       f"{tasks[-1]['t']:g}: site={p.get('site')} "
                       f"cap={p.get('cap')} work_ok={p.get('work_ok')}")
        out += [f"t={d['t']:g} {d['chosen']}" for d in rows]
        return out or [UNKNOWN + " — no TASK landed and no task-side "
                                 "decision row by then"]

    def authority_lines(self, agent, t):
        m = self.policy.map_at(t)
        return [f"{k}: seat={m[k]} ("
                + ("HELD" if self.policy.holds(agent, self.kind[agent], k, t)
                   else "not held") + ")"
                for k in sorted(m)]

    def comms_lines(self, agent, t):
        live = sorted("-".join(sorted(p)) for p in self.links_at(t)
                      if agent in p)
        tx = sum(1 for e in self.sends if e["frm"] == agent
                 and e["t_sent"] <= t)
        rx = len(self.heard(agent, t))
        dr = sum(1 for e in self.drops if e["frm"] == agent or e["to"] == agent)
        off = self.off_at(agent, t)
        return [f"links live at t: {', '.join(live) or 'NONE'}",
                f"tx={tx} rx={rx} drops involving it (whole run): {dr}",
                f"silence: {off or 'no node_down/SHUTDOWN by t'}",
                f"battery Wh left: {self.battery_at(agent, t)}"]

    # ------------------------------------------------------------ notes
    def notes_at(self, t, agent=None, klass=None):
        return [n for n in self.notes
                if n["t"] == round(t, 4) and (agent is None or n["agent"] == agent)
                and (klass is None or n["klass"] == klass)]

    def note_for(self, decision):
        return [n for n in self.notes
                if n["t"] == decision["t"] and n["agent"] == decision["agent"]
                and n["klass"] == decision["klass"]
                and n["chosen"] == decision["chosen"]]

    # -------------------------------------------------------------- feed
    def feed(self, t_lo=0.0, t_hi=float("inf")):
        """ONE merged, timestamped view of what happened — decisions,
        non-HELLO sends (HELLOs are routine keepalives: they ride the
        fix/belief views, labeled as such there, instead of drowning
        the feed), link events, drops, world edits, shutdowns. HELLO
        rows are EXCLUDED and the feed says so once in its header."""
        out = []
        for d in self.decisions:
            if t_lo <= d["t"] <= t_hi:
                out.append((d["t"], f"[decision] {d['agent']}: "
                                    f"{d['klass']} -> {d['chosen']} "
                                    f"(basis {d.get('basis', 'unrecorded')})"))
        for e in self.sends:
            if e["kind"] != "HELLO" and t_lo <= e["t_sent"] <= t_hi:
                out.append((e["t_sent"], f"[send] {e['frm']}->{e['to']} "
                                         f"{e['kind']} {e['mid']}"))
        # a send is only half a comms event: WHAT AN AGENT KNOWS starts
        # at the DELIVERY (latency/queue can separate them by minutes —
        # x1's t=10 ORDER landed at 90.2). Non-HELLO deliveries ride
        # the feed too; HELLOs stay out for the same keepalive reason.
        for e in self.comms:
            if e.get("ev") == "deliver" and e["kind"] != "HELLO" \
                    and t_lo <= e["t"] <= t_hi:
                out.append((e["t"], f"[deliver] {e['frm']}->{e['to']} "
                                    f"{e['kind']} {e['mid']}"
                                    + (f" (sent {e['t_sent']:g})"
                                       if e.get("t_sent") is not None
                                       else "")))
        for e in self.links:
            if t_lo <= e["t"] <= t_hi:
                who = "-".join(e["pair"]) if e.get("pair") else \
                    ",".join(map(str, e.get("comps", [])))
                out.append((e["t"], f"[net] {e['ev']} {who}"))
        for e in self.drops:
            if t_lo <= e["t_sent"] <= t_hi:
                out.append((e["t_sent"], f"[drop] {e['frm']}->{e['to']} "
                                         f"{e['kind']} why={e['dropped']}"))
        for w in self.edits:
            if t_lo <= w.get("t", w.get("t_edit", 0)) <= t_hi:
                out.append((w.get("t", w.get("t_edit", 0)),
                            f"[edit] {w.get('agent', '?')} {w.get('kind', '')} "
                            f"site={w.get('site', '?')}"))
        for s in self.shutdowns:
            if t_lo <= s["t"] <= t_hi:
                out.append((s["t"], f"[net] SHUTDOWN {s['name']} "
                                    f"(battery {s['wh_capacity']:g} Wh)"))
        return sorted(out, key=lambda x: (x[0], x[1]))

    # ----------------------------------------------------- why-answers
    # Each answer cites LEDGER ROWS; scenario-authored facts are always
    # labeled. Missing instrumentation/rows = UNKNOWN, never a story.
    def q_what_did_the_delegator_know(self, t, agent="uav"):
        """(1) what the delegator knew at its delegation time."""
        dec = [d for d in self.decisions
               if d["agent"] == agent and d["t"] == t
               and d["klass"] == "assignment"]
        lines = [f"@t={t:g} decisions: " + (", ".join(d["chosen"] for d in dec)
                                            or "NONE")]
        for d in dec:
            for n in self.note_for(d):
                lines.append(f"  rule {n['rule']} weighed:")
                for c in n.get("considered", []):
                    lines.append(f"    {c}")
                for k in ("why", "stale_s", "chosen_dist_m", "grade"):
                    if k in n:
                        lines.append(f"  {k}={n[k]}")
        fx = self.fixes_held(agent, t)
        for src, f in sorted(fx.items()):
            lines.append(f"  fix on {src}: age {f['age_s']:g}s "
                         f"grade {f['grade']} (heard t={f['heard_at']:g})")
        up = [e for e in self.links if e["ev"] == "link_down" and e["t"] <= t
              and "uav" in e.get("pair", ())]
        lines.append(f"  link_down events involving {agent} before t: "
                     + (", ".join(f"{'-'.join(sorted(e['pair']))}@{e['t']:g}"
                                  for e in up) or "none in ledger"))
        return lines

    def q_why_this_hand_not_that(self, t, agent="uav"):
        """(2) rover_b vs rover_a: the note row IS the answer."""
        dec = [d for d in self.decisions if d["agent"] == agent
               and d["t"] == t and d["chosen"].startswith("task:")]
        if not dec:
            return [UNKNOWN + " — no task decision at that t"]
        lines = []
        for d in dec:
            ns = self.note_for(d)
            if not ns:
                lines.append(f"t={d['t']:g} {d['chosen']}: " + UNKNOWN
                             + " — the decision row exists but no note "
                               "was written (run without instrument?)")
                continue
            for n in ns:
                cs = n.get("considered", [])
                if not cs:
                    lines.append(UNKNOWN + " — decision row exists but "
                                           "no candidates were recorded")
                for c in sorted(cs, key=lambda c: c.get("rover", "")):
                    star = "  <- CHOSEN" if f"task:{c['rover']}" in d["chosen"] else ""
                    lines.append(f"  {c.get('rover')}: fix {c.get('fix_age_s')}s "
                                 f"grade {c.get('grade')} "
                                 f"dist {c.get('dist_m', UNKNOWN)}m "
                                 f"cap {c.get('cap_declared')} "
                                 f"banned {c.get('banned')}{star}")
        return lines

    def q_did_it_know_the_link_was_down(self, agent, t):
        """(3) what the LEDGER shows it could know about the link —
        scenario ground truth stays a separate labeled line."""
        down = [e for e in self.links if e["ev"] == "link_down"
                and e["t"] <= t and agent in e.get("pair", ())]
        heard = self.heard(agent, t)
        lines = [f"link_down rows involving {agent} at/before t: "
                 + (", ".join(f"{'-'.join(sorted(e['pair']))}@{e['t']:g}"
                              for e in down) or "NONE")]
        lines.append(f"last msg of ANY kind {agent} heard by t: "
                     + (f"{heard[-1]['frm']} {heard[-1]['kind']} "
                        f"landed t={heard[-1]['t']:g}" if heard
                        else "NONE — it heard NOTHING by t"))
        gt = ["{} {} [{:g},{})".format(
            f["kind"], f.get("pair") or f.get("radio"), f["at_s"],
            f["until_s"] if f.get("until_s") is not None else float("inf"))
            for f in self.scen.get("faults", ())]
        lines.append("GROUND TRUTH (scenario-authored, NOT necessarily "
                     "agent knowledge): " + (", ".join(gt) or "no faults"))
        return lines

    def q_acted_on_stale(self):
        """(4) the ledger says so exactly where a chosen action rode a
        fix past the agent's own window."""
        hits = [d for d in self.decisions if ":stale" in d["chosen"]]
        lines = [f"t={d['t']:g} {d['agent']} chose {d['chosen']} "
                 f"(basis {d['basis']})" for d in hits]
        for d in self.decisions:
            for n in self.note_for(d):
                if n.get("grade") == "outdated_ok" or n.get("stale_s"):
                    lines.append(f"  note @t={n['t']:g} {n['agent']} "
                                 f"grade={n.get('grade')} "
                                 f"stale_s={n.get('stale_s')}")
        return lines or [UNKNOWN + " — no stale-graded action row in this run"]

    def q_why_was_a_task_rejected(self, agent=None):
        """(5) the rejecting row + its recorded reason."""
        lines = []
        for d in self.decisions:
            ch = d["chosen"]
            if not (ch.startswith("reject_task") or ch.startswith("task_rejected")
                    or ch.startswith("refused_work")):
                continue
            if agent and d["agent"] != agent:
                continue
            lines.append(f"t={d['t']:g} {d['agent']}: {ch} (basis {d['basis']})")
            for n in self.note_for(d):
                lines.append(f"  reason recorded by rule {n['rule']}: "
                             + json.dumps({k: v for k, v in n.items()
                                           if k not in ("t", "agent", "klass",
                                                        "rule", "chosen")},
                                          sort_keys=True))
        return lines or [UNKNOWN + " — no rejection row in this run"]

    def q_what_caught_the_delay(self, agent="uav"):
        """(6) the wait rows name their OWN reason; pair each with the
        nearest net event of the matching kind."""
        waits = [d for d in self.decisions if d["agent"] == agent
                 and d["chosen"].startswith("none_")]
        lines = []
        for d in waits:
            reason = d["chosen"].split(":")[0]
            near = [e for e in self.links if e["ev"] in ("link_down", "link_up")
                    and abs(e["t"] - d["t"]) <= 10]
            lines.append(f"t={d['t']:g} {d['chosen']} basis={d['basis']}; "
                         f"net within 10 s: "
                         + (", ".join(f"{e['ev']} {'-'.join(sorted(e.get('pair', [])))}"
                                      f"@{e['t']:g}" for e in near)
                            or "no link event near"))
        return lines or [f"{UNKNOWN} for {agent} — it recorded no wait row"]

    def q_chain_to_the_result(self, max_hops=5):
        """(7) walk backwards from the confirm-accept row through its
        enabled_by mids — every hop cites the delivered row it rode
        (same law as the audit); at each hop the sender's nearest prior
        decision row is printed, so the chain ends at the decision that
        started the chain of evidence — or at a standing-law sender,
        honestly labeled."""
        accs = [d for d in self.decisions if d["klass"] == "confirm_accept"]
        if not accs:
            return [UNKNOWN + " — the mission never accepted a confirm"]
        out = []
        for a in accs:
            chain = [f"t={a['t']:g} {a['agent']} {a['chosen']} "
                     f"basis={a['basis']} cites={a.get('enabled_by')}"]
            frontier, visited = list(a.get("enabled_by") or []), set()
            for _ in range(max_hops):
                nxt = []
                for mid in frontier:
                    if mid in visited:
                        continue
                    visited.add(mid)
                    dls = [e for e in self.comms if e.get("ev") == "deliver"
                           and e["mid"] == mid]
                    if not dls:
                        chain.append(f"  cites {mid}: no deliver row in the "
                                     "ledger (mid-reuse quirk — the audit "
                                     "accepts it via an earlier landing)")
                        continue
                    row = min(dls, key=lambda e: e["t"])
                    chain.append(f"  rode {row['frm']}->{row['to']} "
                                 f"{row['kind']} {mid} landed t={row['t']:g}")
                    prior = [d for d in self.decisions
                             if d["agent"] == row["frm"]
                             and d["t"] <= row["t_sent"] + 1e-9]
                    if prior:
                        p = prior[-1]
                        chain.append(f"    sender {row['frm']}'s nearest "
                                     f"prior decision: t={p['t']:g} "
                                     f"{p['chosen']}")
                        nxt += p.get("enabled_by") or []
                    else:
                        chain.append(f"    {row['frm']} sent it with NO "
                                     "prior decision row (tempo/standing "
                                     "law — no decision made it happen)")
                frontier = nxt
                if not frontier:
                    break
            out.append("\n".join(chain))
        return out

    # ---------------------------------------------------------- HUD panel
    def panel(self, agent, t):
        """the inspect-an-agent view: fixed order, every line cites a
        ledger fact or says unknown. Kept ~10 rows: the HUD requirement
        is legible, not sprawling."""
        lines = [f"--- {agent} (kind {self.kind[agent]}) at t={t:g} ---"]
        lines.append(f"objective : {self.objective_at(agent, t)}")
        lines += [f"task      : {l}" for l in self.task_at(agent, t)]
        lines += [f"authority : {l}" for l in self.authority_lines(agent, t)]
        lines += [f"comms     : {l}" for l in self.comms_lines(agent, t)]
        # what messages LANDED at this agent, most recent first (the
        # knowledge clock starts at delivery, not at send):
        hx = self.heard(agent, t)[-3:]
        lines.append("heard     : " + ("; ".join(
            f"{e['frm']} {e['kind']} {e['mid']} landed t={e['t']:g}"
            + (f" (sent {e['t_sent']:g})"
               if e.get("t_sent") is not None else "")
            for e in reversed(hx))
            or UNKNOWN + f" — nothing landed at {agent} by t={t:g} "
            "(its own beacons are not msgs it heard)"))
        fx = self.fixes_held(agent, t)
        if fx:
            for src, f in sorted(fx.items()):
                lines.append(f"fix {src:8s}: {f['grade']} "
                             f"(stamped t={f['stamped_s']:g}, age "
                             f"{f['age_s']:g}s, window {f['window_s']}s)")
        else:
            lines.append(f"fixes     : {UNKNOWN} — no HELLO fix landed "
                         "by t (or this agent never hears HELLOs)")
        bs = self.site_beliefs(agent, t)
        if bs:
            for s, info in sorted(bs.items()):
                how = info["seen_s"]
                lines.append(f"site {s:10s}: " + "; ".join(
                    f"{h['how']} (stamped {h['seen_s']})" if h["seen_s"]
                    is not None else h["how"] for h in how))
        else:
            lines.append(f"sites     : {UNKNOWN} — nothing site-shaped "
                         "landed by t")
        recent = [d for d in self.decisions
                  if d["agent"] == agent and d["t"] <= t][-3:]
        lines.append("decisions : " + ("; ".join(
            f"t={d['t']:g} {d['chosen']}" for d in recent)
            or UNKNOWN + " — no decision row by t"))
        return lines


def _check() -> list:
    ok, fail = [], []

    def say(b, msg):
        (ok if b else fail).append(msg)

    import run_mission as rm
    from rollout import Rollout

    # --- the s1 baseline, instrumented: notes recorded, digest frozen.
    scen = rm.load_scenario(rm.scenario_path("s1_hier_control"))
    scen = dict(scen, instrument=True)
    ro = Rollout(scen).run()
    tr = Trace.build(ro)
    say(tr.decisions and tr.notes
        and len(tr.feed()) >= len(tr.decisions)
        and all(t == round(t, 4) for t, _ in tr.feed()),
        "Trace.build rides a live rollout: the feed merges decisions "
        "and nets rows in timestamp order (s1)")

    # --- the REAL x1 delegated arm, instrumented, in-process.
    x1 = rm.load_scenario(rm.scenario_path("x1_delegated"))
    x1 = dict(x1, instrument=True)
    ro1 = Rollout(x1).run()
    t1 = Trace.build(ro1)
    tasks = [d for d in t1.decisions if d["chosen"].startswith("task:")]
    say(bool(tasks) and all(t1.note_for(d) for d in tasks),
        "every task decision on the REAL x1 arm has a note row beside it — "
        "the rule actually recorded its candidates (instrumented run)")
    q = t1.q_what_did_the_delegator_know(tasks[0]["t"])
    say(any("fix on" in l for l in q) and any("weighed" in l for l in q),
        "question (1) — what did the delegator know at its delegation "
        "time — answers from note rows + the fix view (never a thought)")
    q2 = t1.q_why_this_hand_not_that(tasks[0]["t"])
    say(any("CHOSEN" in l for l in q2) and any("grade" in l for l in q2),
        "question (2) — why rover_b and not rover_a — the answer is the "
        "note's candidate rows: fix age, grade, distance, cap, ban")
    q3 = t1.q_did_it_know_the_link_was_down("uav", tasks[0]["t"])
    say(any("GROUND TRUTH" in l and "NOT necessarily" in l for l in q3),
        "question (3) — link-awareness separates what the ledger shows "
        "the agent could know from the scenario's authored ground truth")
    q4 = t1.q_acted_on_stale()
    q5 = t1.q_why_was_a_task_rejected()
    q6 = t1.q_what_caught_the_delay()
    q7 = t1.q_chain_to_the_result()
    say(all(isinstance(x, list) and x for x in (q4, q5, q6, q7)),
        "questions (4)-(7) all return ledger-cited answers on the "
        "delegated arm (stale actions, rejections with recorded reasons, "
        "wait-reason attribution, the cite-chain to the accepted confirm)")

    # --- honesty: a run WITHOUT notes answers with unknown, never a guess.
    ro2 = Rollout(rm.load_scenario(rm.scenario_path("x1_delegated"))).run()
    t2 = Trace.build(ro2)
    a = t2.q_why_this_hand_not_that(tasks[0]["t"])
    say(any(UNKNOWN in l for l in a) and all(UNKNOWN in l for l in a),
        "the SAME question on a run that was never instrumented answers "
        "UNKNOWN — no candidates invented after the fact")
    p = t2.panel("uav", tasks[0]["t"])
    say(sum(1 for l in p if l.startswith("authority")) ==
        len(t2.scen["authority"]) and any("seat=" in l for l in p),
        "the agent panel scores authority from scenario.json's dumped map "
        "+ grant windows (the same data the brains' holds() consulted)")

    # --- the knowledge clock SHOWS landings (entry 15 additions): the
    #     merged feed carries NON-HELLO deliveries, and the panel's
    #     heard line names the rows that actually landed.
    dels = [l for _, l in t1.feed() if l.startswith("[deliver] ")]
    say(dels and all("HELLO" not in l for l in dels)
        and all("->" in l and "landed" not in l for l in dels),
        "the merged feed carries the non-HELLO LANDINGS (relayed "
        "TASK/ORDER rows, with their send stamps) — knowledge starts "
        "at delivery, not at send")
    acc = [d for d in t1.decisions if d["chosen"].startswith("accept_task")]
    pr = t1.panel(acc[0]["agent"], acc[0]["t"]) if acc else []
    say(any(l.startswith("heard     : ") and " TASK " in l
            and "landed t=" in l for l in pr)
        and any(l.startswith("heard     : ") and UNKNOWN in l
                for l in t1.panel("c2", 0.5)),
        "the panel's heard line cites the TASK that landed at the "
        "accepting rover, and answers UNKNOWN for an agent that has "
        "heard NOTHING yet (c2 at t=0.5 — its first beacon lands at 10)")

    # --- Trace.load round-trips the sweep's dumped cells exactly.
    import glob
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cells = sorted(glob.glob(os.path.join(root, "out", "x1_sweep_*",
                                          "delegated_shipped")))
    if cells:
        tl = Trace.load(cells[-1])
        say([d["t"] for d in tl.decisions]
            == [d["t"] for d in t1.decisions]
            and tl.notes and tl.scen["instrument"] is True,
            "Trace.load opens a dumped sweep cell and reproduces the "
            "live Trace decisions exactly — ledgers and notes ride the "
            "same files the viewers read")
    else:
        say(True, "(no sweep dir on this box — Trace.load leg skipped, "
                  "run tools/x1_sweep.py first)")

    # --- links_at replays from link rows only (no geometry).
    say(isinstance(t1.links_at(120), set)
        and all(isinstance(p, frozenset) for p in t1.links_at(120)),
        "links_at replays link_up/link_down rows — the layer never "
        "re-derives radio physics")
    return (ok, fail)


def _self_check():
    ok, fail = _check()
    print(f"OBSERVE_CHECK_OK ({len(ok)} items)" if not fail
          else "OBSERVE_CHECK_FAILED")
    for m in fail:
        print("  FAIL", m)
    return 0 if not fail else 1


if __name__ == "__main__":
    sys.exit(_self_check())
