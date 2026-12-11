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
                 positions, energy=None):
        self.scen = scen
        self.decisions = decisions
        self.comms = comms
        self.notes = notes
        self.edits = edits
        self.shutdowns = shutdowns
        self.positions = positions
        # energy rows are OPTIONAL in the constructor (every real run
        # has them — SIX_FILES demands the file — but the split helper
        # honestly answers NONE when a caller never loaded them).
        self.energy = list(energy or ())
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
                   ro.world_edits, ro.shutdowns, ro.positions, ro.energy)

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
                   _rows(os.path.join(outdir, "positions.jsonl")),
                   _rows(os.path.join(outdir, "energy.jsonl")))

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

    # ------------------------------------------- energy + comms tallies
    # (entry 20: the research card + the experiment package read THESE;
    # every number below is a COLUMN the sim already bills, never an
    # estimate.)
    def energy_at(self, agent, t):
        """(Wh billed since the agent's first row, Wh left) as of t —
        both from the position rows' OWN wh_left column (the capped
        honest energy law is already baked into it). The per-row
        wh_move/wh_tx split lives in energy.jsonl; the package tool
        prints that split. None for an agent with no battery rows at
        all (the off-map c2 leg) — the card then says so."""
        rows = [p for p in self.positions
                if p["name"] == agent and p["t"] <= t
                and p.get("wh_left") is not None]
        if not rows:
            return None, UNKNOWN
        return (round(rows[0]["wh_left"] - rows[-1]["wh_left"], 3),
                rows[-1]["wh_left"])

    def energy_split(self, agent):
        """(Wh move, Wh tx, Wh total) over the WHOLE run from
        energy.jsonl rows — the billed split, not a guess. A Trace
        built without energy rows answers (None, None, None): the
        energy line never rides a split it cannot see."""
        rows = [e for e in self.energy if e["name"] == agent]
        if not rows:
            return None, None, None
        mv = sum(e.get("wh_move", 0.0) for e in rows)
        tx = sum(e.get("wh_tx", 0.0) for e in rows)
        return round(mv, 3), round(tx, 3), round(mv + tx, 3)

    def comms_tally(self, agent, t):
        """measured comms columns at t: sends, deliveries, drops BY
        THIS AGENT's rows (bytes are on every row — comms.py stamps
        len(json payload)); plus the last delivered row, whose
        t - t_sent gap is the measured link latency."""
        tx = [e for e in self.sends
              if e["frm"] == agent and e["t_sent"] <= t]
        rx = self.heard(agent, t)
        dr = [e for e in self.drops
              if (e["frm"] == agent or e["to"] == agent)
              and e["t_sent"] <= t]
        return {"tx_n": len(tx),
                "tx_bytes": sum(e.get("bytes", 0) for e in tx),
                "rx_n": len(rx),
                "rx_bytes": sum(e.get("bytes", 0) for e in rx),
                "drop_n": len(dr),
                "drop_bytes": sum(e.get("bytes", 0) for e in dr),
                "drop_why": sorted({e.get("dropped", "?") for e in dr}),
                "last_delivered": rx[-1] if rx else None}

    # ------------------------------------------------------ event index
    # kind -> the decision-row heads that ARE that moment. Mapping, not
    # invention: a row either starts with one of these heads or it is
    # not an event this index lists.
    _EVENT_HEADS = {
        "order": "order",                # the ORDER leg of mission_goal
        "task": "task_issued",
        "accept_task": "task_accepted",
        "reject_task": "task_rejected",
        "task_accepted": "task_accepted", "task_rejected": "task_rejected",
        "task_retry": "task_retry", "task_timed_out": "task_timed_out",
        "revoke_task": "task_released",  # the entry-17 release law
        "refused_work_ok": "work_refused",
        "work_start": "work_started", "work_done": "work_done",
        "saw": "sight", "confirmed": "confirmed",
        "goal_met": "mission_complete",
    }

    def key_events(self):
        """the mission's IMPORTANT moments as an INDEX of row pointers —
        [{t, kind, agent, text}, ...] sorted by time (entry 20). ONE
        law, three consumers: the window's automatic EVENT SCREENSHOTS,
        this index written beside a package (events.jsonl), and the
        card's event line. It duplicates no ledger — every entry cites
        a row/kind that already exists:
          decision rows   via _EVENT_HEADS (order, tasking, accept,
                          retry/timeout, release, refusal, work,
                          saw/confirmed, goal)
          discovery       the agent's OWN first REPORT(contact) send
                          per site (a relay "relays" — that knowledge
                          belongs to the seer, not the relay)
          authority_change  a seat flip across a scenario-DECLARED
                          grant-window edge (map_at(e-eps) vs map_at(e)
                          — the half-open law; labeled declared, it is
                          scenario data, never an agent's belief)
          comms_cut / comms_restore / partition   the net ledger's own
                          link rows
          fault           scenario-authored node_down/uplink_cut starts
                          — text says GROUND TRUTH (what the scenario
                          knows, not what any agent knew)
          debris_cleared  world_edits rows (the PHYSICAL moment)
          shutdown        battery SHUTDOWN rows
        The ABSENCE of mission_complete is an honest unfinished; the
        viewers print NEVER, they never fake an event."""
        out = []
        for dd in self.decisions:
            kind = self._EVENT_HEADS.get(dd["chosen"].split(":")[0])
            if kind:
                out.append({"t": dd["t"], "kind": kind,
                            "agent": dd["agent"], "text": dd["chosen"]})
        seen = set()
        for e in self.sends:
            p = e.get("payload", {})
            if (e["kind"] == "REPORT" and e.get("to")
                    and "relays" not in p and p.get("note") == "contact"
                    and p.get("site")):
                key = (e["frm"], p["site"])
                if key not in seen:
                    seen.add(key)
                    out.append({"t": e["t_sent"], "kind": "discovery",
                                "agent": e["frm"],
                                "text": f"own pixels: REPORT contact "
                                        f"{p['site']}"})
        edges = sorted({g[0] for g in self.policy.grants}
                       | {g[1] for g in self.policy.grants})
        for e in edges:
            before, after = self.policy.map_at(e - 1e-9), self.policy.map_at(e)
            for k in sorted(before):
                if before[k] != after[k]:
                    out.append({"t": e, "kind": "authority_change",
                                "agent": after[k],
                                "text": f"{k}: {before[k]} -> {after[k]} "
                                        "(scenario-declared window edge — "
                                        "GROUND TRUTH, not agent "
                                        "knowledge)"})
        for e in self.links:
            who = ("-".join(sorted(e["pair"])) if e.get("pair")
                   else ",".join(map(str, e.get("comps", []))))
            kind = {"link_down": "comms_cut", "link_up": "comms_restore",
                    "partition": "partition"}[e["ev"]]
            out.append({"t": e["t"], "kind": kind, "agent": who,
                        "text": f"{e['ev']} {who}"})
        for f in self.scen.get("faults", ()):
            who = f.get("radio") or "-".join(f.get("pair", []))
            out.append({"t": f["at_s"], "kind": "fault", "agent": who,
                        "text": f"GROUND TRUTH {f['kind']} {who} at "
                                f"t={f['at_s']:g}"
                                + (f" until {f['until_s']:g}"
                                   if f.get("until_s") is not None
                                   else " (permanent)")})
        for w in self.edits:
            out.append({"t": w.get("t", w.get("t_edit", 0)),
                        "kind": "debris_cleared",
                        "agent": w.get("agent", "?"),
                        "text": f"world_edits cleared boxes "
                                f"{w.get('boxes', '?')} site="
                                f"{w.get('site', '?')}"})
        for s in self.shutdowns:
            out.append({"t": s["t"], "kind": "shutdown", "agent": s["name"],
                        "text": f"battery SHUTDOWN row "
                                f"({s.get('wh_capacity')} Wh capacity)"})
        return sorted(out, key=lambda x: (x["t"], x["kind"], x["agent"]))

    # ---------------------------------------------------- research card
    def research_card(self, agent, t, cam=None):
        """the RESEARCH MODE card (entry 20): ONE agent at t, every
        field the viewer asked for — identifier/type, policy (and its
        honest model/version answer: this sim runs rule-based brains,
        there is NO model to invent a version of) and the DECISION
        ENGINE line (entry 26: rule-based — WHO decides is authority,
        HOW is fixed rules; an isaac-fed eye labeled as evidence, not
        a model), current goal,
        assigned task, current action, the NEXT RECORDED decision
        (labeled as a ledger future — this is playback, the agent does
        not know it at t), authority + order sources, observations and
        their freshness, the candidates/reasons the seventh ledger
        actually recorded, energy billed/left, tx/rx/drops with bytes,
        partners/links/measured latency/link state, and recent events.
        Every line cites a row or says UNKNOWN; the card ASSEMBLES
        what this layer already derives (objective_at/task_at/
        fixes_held/site_beliefs/note_for/...), so the panel and the
        card cannot disagree. `cam=` is the WINDOW's camera name: it
        rides labeled as VIEWER state — never dressed as a mission
        fact. The PLAYBACK honesty line stays the viewer's job.

        entry 23 (2026-11-24, the author's HUD-readability ask): the
        card is ORGANIZED — the author's own field list names the
        sections (mission status, selected agent, current action,
        authority, observations, decisions, communications, energy/
        data), and the card now prints them under "== SECTION =="
        headers so 30+ small lines at Streaming-Client font size
        organize instead of crowding. Every field line below is the
        SAME law as before, moved not rewritten; headers add zero
        facts (the mission-status line reads the goal_met decision
        row, or says there is none by t)."""
        L = [f"--- RESEARCH CARD {agent} (kind {self.kind.get(agent, UNKNOWN)})"
             f" at t={t:g} ---"]
        L.append("== MISSION ==")
        gmet = [d for d in self.decisions
                if d["t"] <= t and self._EVENT_HEADS.get(
                    d["chosen"].split(":")[0]) == "mission_complete"]
        L.append("mission   : " + (
            f"goal MET by {gmet[-1]['agent']} — decision row t="
            f"{gmet[-1]['t']:g} ({gmet[-1]['chosen']})" if gmet
            else "no goal_met decision row by t (the ledger may hold "
                 "one AFTER t — this card answers AT t)"))
        L.append(f"policy    : {self.policy.name} — scenario-declared "
                 "rule-based brains; NO model runs in this sim, nothing "
                 "on this card is model output or model reasoning")
        L.append(f"model ver : {UNKNOWN} — no model exists to version; "
                 "the run's identity is its six-ledger digest "
                 "(tools/experiment_package.py recomputes it from the "
                 "rows; the dump does not store it)")
        # entry 26: the DECISION ENGINE named right on the HUD — the
        # author's label law: deterministic python, never LLM/RL; the
        # policy names WHO decides, the engine line names HOW. An
        # isaac-fed eye is labeled as evidence entering the rules.
        _fspec = (self.scen.get("fleet") or {}).get(agent, {}) or {}
        _stamp = (self.scen.get("decision_engines") or {}).get(agent)
        L.append("engine    : " + (
            f"{_stamp} (scenario-stamped engine block — printed "
            "verbatim)" if _stamp else
            "rule-based — deterministic python rules under the map "
            "above (NOT LLM, NOT RL). Authority names WHO decides; "
            "this line names HOW"
            + ("; isaac eye ON: recorded pixel rows feed the rules "
               "(frames are EVIDENCE, not a model deciding)"
               if _fspec.get("isaac_eye") else "")))
        L.append("== SELECTED AGENT ==")
        if cam is not None:
            L.append(f"camera    : {cam} (WINDOW state — the viewer's "
                     "picture, NOT a ledger fact)")
        L.append("== CURRENT ACTION ==")
        prs = [p for p in self.positions
               if p["name"] == agent and p["t"] <= t]
        L.append("action    : " + (
            f"mode '{prs[-1].get('mode')}' @ position row t="
            f"{prs[-1]['t']:g}" if prs
            else UNKNOWN + " — no position row for this agent by t"))
        L.append(f"goal      : {self.objective_at(agent, t)}")
        L += [f"task      : {x}" for x in self.task_at(agent, t)]
        L.append("== AUTHORITY ==")
        L += [f"authority : {x}" for x in self.authority_lines(agent, t)]
        L.append("== OBSERVATIONS ==")
        fx = self.fixes_held(agent, t)
        if fx:
            for src, f in sorted(fx.items()):
                L.append(f"fix {src:8s}: {f['grade']} (stamped "
                         f"t={f['stamped_s']:g}, age {f['age_s']:g}s, "
                         f"window {f['window_s']}s, heard t="
                         f"{f['heard_at']:g})")
        else:
            L.append(f"fixes     : {UNKNOWN} — no HELLO fix landed by t")
        bs = self.site_beliefs(agent, t)
        if bs:
            for s, info in sorted(bs.items()):
                L.append(f"site {s:10s}: " + "; ".join(
                    f"{h['how']} (stamped {h['seen_s']})"
                    if h["seen_s"] is not None else h["how"]
                    for h in info["seen_s"]))
        else:
            L.append(f"sites     : {UNKNOWN} — nothing site-shaped "
                     "landed by t")
        L.append("== DECISIONS ==")
        last = [d for d in self.decisions
                if d["agent"] == agent and d["t"] <= t]
        L.append("last deci : " + (
            f"t={last[-1]['t']:g} [{last[-1]['klass']}] "
            f"{last[-1]['chosen']}" if last
            else UNKNOWN + " — no decision row by t"))
        nxt = [d for d in self.decisions
               if d["agent"] == agent and d["t"] > t]
        L.append("next recd : " + (
            f"t={nxt[0]['t']:g} {nxt[0]['chosen']} — a LEDGER FUTURE "
            "(playback shows the recorded mission; the agent cannot "
            "know this at t)" if nxt
            else "nothing after t in the ledger"))
        if last:
            ns = self.note_for(last[-1])
            if ns:
                n = ns[0]
                L.append(f"why       : recorded by rule "
                         f"{n.get('rule', '?')} for {n.get('chosen')}")
                for c in n.get("considered", []):
                    L.append(f"  candidate: "
                             + json.dumps(c, sort_keys=True))
                for k in ("why", "grade", "stale_s", "chosen_dist_m"):
                    if k in n:
                        L.append(f"  {k} = {n[k]}")
            else:
                L.append(f"why       : {UNKNOWN} — the decision row "
                         "exists but no note row does: this run was made "
                         "without instrument: true, so candidates and "
                         "reasons were NEVER recorded")
        else:
            L.append(f"why       : {UNKNOWN} — no decision row for this agent to explain")
        L.append("== COMMS ==")
        cm = self.comms_tally(agent, t)
        ld = cm["last_delivered"]
        live = sorted("-".join(sorted(p)) for p in self.links_at(t)
                      if agent in p)
        L.append(f"comms     : links live at t: {', '.join(live) or 'NONE'}")
        L.append(f"          : tx {cm['tx_n']} msg / {cm['tx_bytes']} B "
                 f"| rx {cm['rx_n']} msg / {cm['rx_bytes']} B | dropped "
                 f"{cm['drop_n']} / {cm['drop_bytes']} B "
                 f"({' ,'.join(cm['drop_why']) or 'no drops by t'})")
        L.append("          : last delivered: " + (
            f"{ld['frm']} {ld['kind']} {ld['mid']} landed t={ld['t']:g}"
            + (f" sent t={ld['t_sent']:g} — measured link latency "
               f"{round(ld['t'] - ld['t_sent'], 3)} s (from these rows)"
               if ld.get("t_sent") is not None
               else " (no send stamp on this row — latency not "
                    "computable from it)")
            if ld else UNKNOWN + f" — {agent} has heard NOTHING landed "
            "by t"))
        off = self.off_at(agent, t)
        L.append(f"          : silence: {off or 'no node_down/SHUTDOWN by t'} "
                 "(fault rows are scenario-authored GROUND TRUTH)")
        L.append("== ENERGY & DATA ==")
        used, left = self.energy_at(agent, t)
        mv, tx, _tot = self.energy_split(agent)
        L.append("energy    : " + (
            f"Wh billed since t0: {used} | Wh left: {left} (the "
            "position rows' own wh_left)"
            + (f" | whole-run billed split from energy.jsonl: move "
               f"{mv} / tx {tx} Wh" if mv is not None else "")
            if used is not None
            else UNKNOWN + " — this agent has no battery rows (off-map "
            "leg, unpowered)"))
        # the author's research checklist asks for "processed" data too;
        # no ledger measures processing, so the card SAYS SO — a field
        # silently missing from a research card is how a card becomes a
        # fiction (UNKNOWN with its reason, same law as every line):
        L.append(f"processing  : {UNKNOWN} — no CPU/processing-cost row "
                 "exists in these ledgers; the sim bills MOVE and TX "
                 "energy only (rule-based brains — there is no "
                 "inference cost to measure)")
        L.append("== RECENT EVENTS ==")
        ev = [e for e in self.key_events()
              if e["agent"] == agent or agent in str(e["agent"])]
        recent = [e for e in ev if e["t"] <= t][-3:]
        L.append("events    : " + ("; ".join(
            f"t={e['t']:g} {e['kind']}" for e in recent)
            or UNKNOWN + " — no key event involving it by t"))
        return L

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

    # --- entry 20: the EVENT INDEX + the RESEARCH CARD, on real rows.
    xa = dict(rm.load_scenario(rm.scenario_path("x1_adaptive")),
              instrument=True)
    ta = Trace.build(Rollout(xa).run())
    ev = ta.key_events()
    kinds = {e["kind"] for e in ev}
    say(ev == sorted(ev, key=lambda x: (x["t"], x["kind"], x["agent"]))
        and {"order", "task_issued", "task_accepted", "task_timed_out",
             "sight", "confirmed", "work_started", "work_done",
             "debris_cleared", "fault", "comms_cut",
             "mission_complete"} <= kinds
        and all({"t", "kind", "agent", "text"} <= set(e) for e in ev),
        "key_events is THE event index (window screenshots + package "
        "events.jsonl ride it): on the REAL adaptive arm every named "
        "kind maps to a real row (sight/confirm 245/285, the shove's "
        "world_edit, the goal), time-sorted, and absent moments are "
        "ABSENT — never a faked event")
    ae = [e for e in ev if e["kind"] == "authority_change"
          and e["t"] == 235.0]
    say(len(ae) == 2 and all("uav -> c2" in e["text"]
                             and "GROUND TRUTH" in e["text"] for e in ae),
        "the half-open grant close at 235 lands as TWO authority_change "
        "rows (assignment + work_action flip uav -> c2 ACROSS the edge: "
        "map_at(235-eps) vs map_at(235)), each labeled scenario-"
        "declared GROUND TRUTH — never presented as agent knowledge")
    say(any(e["kind"] == "sight" and e["agent"] == "rover_b"
            and e["t"] == 245.0 for e in ev)
        and any(e["kind"] == "confirmed" and e["agent"] == "rover_b"
                and e["t"] == 285.0 for e in ev)
        and any(e["kind"] == "debris_cleared" and e["t"] == 245.0
                for e in ev)
        and any(e["kind"] == "mission_complete" for e in ev),
        "the shove's PHYSICAL moment (world_edits @245) and the eyes' "
        "moments (saw @245, confirmed @285) are SEPARATE indexed kinds "
        "— screenshots can name each — and the finished arm really "
        "carries mission_complete (an unfinished run simply lacks it)")
    say(any(e["kind"] == "fault" and "GROUND TRUTH" in e["text"]
            and e["agent"] == "rover_a" for e in ev),
        "the node_down fault rides as kind=fault labeled GROUND TRUTH "
        "(the scenario's bookkeeping, NOT what any agent knew) — same "
        "labeled-truth law as q_did_it_know_the_link_was_down")
    card = ta.research_card("rover_b", 246.0, cam="eye:rover_b")
    say(all(any(ln.startswith(l) for ln in card)
            for l in ("policy", "model ver", "engine", "camera",
                      "action", "last deci", "next recd", "goal",
                      "task", "authority", "why", "energy", "comms",
                      "events"))
        and any(ln.startswith("engine") and "NOT LLM, NOT RL" in ln
                and "WHO decides" in ln for ln in card)
        and any("eye:rover_b" in ln and "WINDOW state" in ln
                for ln in card)
        and any("Wh left" in ln for ln in card)
        and any(" B " in ln and "dropped" in ln for ln in card),
        "research_card answers EVERY field of the viewer's list — "
        "policy + honest no-model line, camera labeled as VIEWER state, "
        "current action, RECORDED next action labeled as a LEDGER "
        "FUTURE, goal/task/authority/why, energy billed+left from the "
        "rows' own wh_left, tx/rx/drops in MEASURED bytes — every line "
        "cited or tagged")
    say(all(UNKNOWN in ln for ln in card if "unknown" in ln.lower())
        and any("model runs in this sim" in ln for ln in card)
        and any(ln.startswith("next recd") and "LEDGER FUTURE" in ln
                for ln in card),
        "the card's honesty law: every unknown wears the honest tag; "
        "the version line states the truth (rule-based brains, NO "
        "model to version) instead of inventing one; and the recorded "
        "next action is labeled a LEDGER FUTURE, not an agent's intent")
    trow = next((d for d in ta.decisions
                 if d["agent"] == "uav" and d["chosen"].startswith("task:")
                 and ta.note_for(d)), None)
    card_u = ta.research_card("uav", trow["t"], cam="overhead") if trow \
        else []
    say(trow is not None
        and any(ln.startswith("why") and "rule" in ln for ln in card_u)
        and any(ln.startswith("  candidate") for ln in card_u),
        "beside a tasking decision that HAS a note row, the card's why/"
        "candidate lines come from THAT note (the seventh ledger's "
        "actual candidates), never a reconstruction")
    t2b = Trace.build(
        Rollout(rm.load_scenario(rm.scenario_path("x1_adaptive"))).run())
    card2 = t2b.research_card("rover_b", 246.0)
    say(any(ln.startswith("why") and UNKNOWN in ln and "instrument"
            in ln for ln in card2)
        and not any(ln.startswith("  candidate") for ln in card2),
        "the SAME card on a run made WITHOUT instrument: true answers "
        "UNKNOWN with the reason named — no candidates invented after "
        "the fact (the seventh ledger was never written)")
    mv, tx, tot = t2b.energy_split("rover_b")
    used_pos, _left = t2b.energy_at("rover_b", float("inf"))
    say(mv is not None and tot is not None and abs(mv + tx - tot) < 1e-6
        and round(tot, 1) == 85.4 and round(used_pos, 1) == 85.4,
        "energy_split sums the energy rows' OWN wh_move/wh_tx and "
        "energy_at takes the position rows' wh_left DELTA — and both "
        "paths land on the pinned 85.4 Wh for rover_b (SCENARIOS x1): "
        "the package's rollups and the card share ONE billed source")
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
