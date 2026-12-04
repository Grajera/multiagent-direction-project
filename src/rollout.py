#!/usr/bin/env python3
"""rollout.py — the mission loop: tempo-clocked agents, honest energy,
trace writers, and the determinism guarantee (DESIGN.md §1, §7, §8).

this is the DETERMINISM module: the comms ledger already replays
byte-identical (tests/test_determinism.py); rollout extends that law to
positions, energy, decisions and (s2) WORLD EDITS — pushes that change
the world are ledgered like everything else. digest() = sha256 over all
SIX ledgers; two runs of the same scenario MUST return the same hex.

fixed tick order (never reorder — this is what makes runs replayable):
  1) comms first: net.step(t, pos) decides what has been RECEIVED by t
  2) agents act in sorted name order, only when their tempo clock fires
     (tempo_s from 0; multiple periods collapsed into one act, like the
     HELLO loop in comms.py); an agent's inbox is exactly
     net.take(name) — the only window it has into other minds
  3) movement: world.step_toward toward the agent's LAST COMMANDED tgt
     (it persists between acts — acting only at the tempo while the
     world ticks at dt means the yaml's speed_m_s is metres per SECOND
     only if the command persists; the agent re-issues or clears it
     every act). dead agents do not move; a moving agent draws its
     move_mode (drive/hover)
  4) energy: Wh from the mode just held + tx Wh for every msg the radio
     sent this tick (beacons included — airtime is never free). a robot
     MID-PUSH (agent.work_mode set, s2 work law) holds its work kind as
     the mode instead of idle — the shove pays from draw_w exactly like
     drive/hover do, nothing hides in "idle"
  5) death: battery hits 0 -> SHUTDOWN row, position frozen, a
     node_down fault lands on the net (the radio goes silent starting
     the NEXT tick — comms applies faults at step time). a draw is
     CAPPED to what remains, so the battery is never negative; the cap
     is recorded, honest by construction (ENERGY_HONEST, §8)
  6) recorder rows: positions + energy every tick, decisions as they
     happen, world edits as pushes COMPLETE (Ctx.push_lane ->
     world_edits.jsonl), the whole comms ledger at the end
  6b) INSTRUMENTATION (the seventh ledger, opt-in — scen["instrument"]
     True writes notes.jsonl, absent/off writes NOTHING): ctx.note(...)
     records WHAT A RULE ACTUALLY EVALUATED at the decision instant —
     the candidate list with the measured facts the rule read (fix
     age, distance, declared cap, banned set), the chosen candidate,
     and the honest no-choice reason. This is the research answer to
     "what did it consider, where was it evaluated, why that one" —
     the six ledgers keep ONLY the decision that WON; the notes ledger
     is DISTINCT from them: never hashed by digest(), never read by
     the six gates, never written unless the scenario names the knob.
     Notes ride decision acts (same t, same agent, same klass as a
     decision row) and append pure data — no control flow reads a
     note, so the SAME scenario re-digests BYTE-IDENTICAL with the
     knob on or off (pinned in tests/test_observe.py on s1 AND the
     x1 arms): instrumentation that moved an outcome would be a new
     policy, not an observation. Event-driven only — a note exists
     because a decision fired, never per tick.

the agent contract (the brains land in c2.py/uav.py/agent.py next;
this module ships Scripted stand-ins so the loop, the energy law, the
relay chain and determinism are all TESTED before any policy exists):

    agent.act(t, ctx)  — reads ctx.inbox (only msgs delivered to it),
        may ctx.send(...) and ctx.decide(...) (a decision row per
        DESIGN §3: {t, agent, klass, chosen, decided_by,
        basis: order|standing|own|vote, enabled_by, comms}); sets
        agent.action = {"tgt": (x,y,z) | None}.
    ctx.send/decide are the ONLY legitimate side effects, and rollout
    audits them: every enabled_by msg id must have been delivered to
        that agent at or before that t (mini COMMS_AUDIT, §8).

scenario dict = the yaml contract's subset (full loader lives later in
run_mission.py): mission_s, dt_s, fleet{name: {kind, start:[x,y] or
[x,y,z], tempo_s, speed_m_s, move_mode, route, periodic:[kind,to],
relay_to, radio:{r_m,...}, battery_wh, draw_w:{...}}}, sites:[{name,
kind, pos:[x,y] or [x,y,z]}], faults[], and the optional `instrument`
flag (see 6b above — observation only, outcome never). a 2-D start gets z from the
world's ground: +2 m sensor height, +80 m for hover, or the spec's
own z_m; 2-D site pos gets z = ground + 0.6 (the marker's center).

the brains (c2.py/uav.py/agent.py) register their classes here:
AGENT_KINDS[kind] -> cls(name, pos, spec, world); no "kind" = the
Scripted stand-in below, so the loop stays testable without brains.
Ctx hands every agent net/world/sites alongside inbox/send/decide —
and ctx.holds(name, klass, t), the ONE authority seam (DESIGN §12.5
step 2, 2026-11-20): the brains ask Ctx, never import authority.py
nor read the map. Rollout carries the scenario's Policy
(scen["authority"] + authority_policy/authority_grants; absent = the
control map = exactly the behavior the digests measured). Entry 49
(DESIGN §12.17) adds the additive half: scen["authority_agent_grants"]
— named, issued, site-scoped, time-bounded delegations that NEVER
move map_at/holds (the seated tier answers exactly as before; the
grantee is consulted by name through ctx.delegation/grant_ever — the
same no-name-argument law as battery_left: an agent cannot ask about
ANOTHER agent's authority). Step 3
(2026-11-20) adds the PAIRED seam ctx.capable/capset — CAN-EXECUTE,
derived by capability.registry from what the fleet ALREADY declares
(work blocks + armed work_action; no new yaml key). The two answers
sit side by side and never touch: holds rules MAY-DECIDE, capable
rules CAN-EXECUTE, and being capable grants no permission.

zero RNG. run `python3 -I src/rollout.py` for ROLLOUT_CHECK_OK / _FAILED.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from world import World, X0, YMAX, CELL, N
from comms import CommsNet, Radio
import authority
import capability


class Battery:
    """per-agent Wh accounting. never goes below 0: the fatal draw is
    capped and `capped_last` records that (DESIGN §8 ENERGY_HONEST)."""

    def __init__(self, capacity_wh: float, draw_w: dict):
        self.capacity = float(capacity_wh)
        self.draw = {k: float(v) for k, v in draw_w.items()}
        self.left = self.capacity
        self.spent = {}          # mode|"tx" -> Wh
        self.capped_last = None  # the Wh actually taken on the death draw

    def spend(self, key: str, wh: float) -> tuple[float, bool]:
        capped = wh > self.left + 1e-12
        actual = min(wh, max(self.left, 0.0))
        self.spent[key] = self.spent.get(key, 0.0) + actual
        self.left -= actual
        if capped:
            self.capped_last = actual
        return actual, capped


AGENT_KINDS: dict[str, type] = {}   # brains register here (c2.py/uav.py/
                                   # agent.py); import = registration


def _spawn_z(spec, world, pos):
    """2-D start -> a lawful 3-D spawn: rovers sit on the ground at
    sensor height, hover craft get an altitude, `z_m` says otherwise."""
    if len(pos) != 2:
        return tuple(float(v) for v in pos)
    z = float(spec.get("z_m", 80.0 if spec.get("move_mode") == "hover" else 2.0))
    return (float(pos[0]), float(pos[1]), world.ground_at(pos[0], pos[1]) + z)


class Scripted:
    """the stand-in agent: walks a route, optionally sends a periodic
    message and relays what it received. no judgment here — that is
    authority.py's job next; these legs exist to drive the loop."""

    def __init__(self, name, pos, spec, world):
        self.name = name
        self.pos = tuple(float(v) for v in pos)
        self.tempo_s = float(spec.get("tempo_s", 1.0))
        self.speed = float(spec.get("speed_m_s", 0.0))
        self.move_mode = spec.get("move_mode", "drive")
        self.route = [tuple(float(v) for v in p) for p in spec.get("route", [])]
        p = spec.get("periodic")
        self.periodic = tuple(p) if p else None            # (kind, to)
        self.relay_to = spec.get("relay_to")
        self.next_due = self.tempo_s
        self.alive = True
        self.action: dict = {"tgt": None}
        self._leg = 0
        self._k = 0

    def clock_fires(self, t: float) -> bool:
        if t >= self.next_due - 1e-9:
            while self.next_due <= t + 1e-9:
                self.next_due += self.tempo_s
            return True
        return False

    def act(self, t, ctx):
        self._k += 1
        if self.periodic:
            kind, to = self.periodic
            ctx.send(to, kind, {"n": self._k, "from": self.name}, t)
            ctx.decide(klass="mission_goal", chosen=kind,
                       basis="standing", enabled_by=None)
        for m in ctx.inbox:
            if self.relay_to and m.kind not in ("HELLO", "RELAY"):
                payload = {"relays": m.mid}
                payload.update(m.payload)
                ctx.send(self.relay_to, "RELAY", payload, t)
                ctx.decide(klass="assignment", chosen=f"relay->{self.relay_to}",
                           basis="standing", enabled_by=[m.mid])
        if self.route:
            self.action = {"tgt": self.route[self._leg % len(self.route)]}
            self._leg += 1
        else:
            self.action = {"tgt": None}


class Ctx:
    """what one agent may see and do this tick. deliberately thin: the
    audit trail (tx counts, decision rows) is built here, by construction."""

    def __init__(self, ro, agent, t):
        self._ro, self._ag, self._t = ro, agent, t
        self.inbox = ro.net.take(agent.name)
        self.net, self.world, self.sites = ro.net, ro.world, ro.sites
        self.sends = 0

    def send(self, to, kind, payload, t) -> str:
        self.sends += 1
        return self._ro.net.send(self._ag.name, to, kind, payload, t)

    def holds(self, name: str, klass: str, t: float | None = None) -> bool:
        """the authority seam (DESIGN §12.5 step 2): may agent `name`
        decide `klass` at t under this scenario's policy? the brains
        never import authority.py and never read the map — the actor's
        fleet kind comes from Rollout's registry, the ruling from the
        Policy. under the control map every legacy site answers what
        the old hardcoded code assumed, which is why policy: control
        re-digests BYTE-IDENTICAL."""
        return self._ro.policy.holds(name, self._ro.kinds.get(name, name),
                                     klass, t)

    def delegation(self, t: float | None = None) -> tuple:
        """entry 49 (DESIGN §12.17): MY bounded-delegation grants,
        live at t (all of them when t is None — the rung asks "do I
        stand under any delegation at all"). Shape is law, exactly
        like battery_left's: NO name argument — an agent is
        structurally incapable of querying ANOTHER agent's grants.
        () on every scenario that issued none: the rung behind it is
        inert, no control flow anywhere else reads it, and every
        pinned digest is untouched. Comms never enters: t and my own
        name (which I am, not what I ask) — the comms law,
        signature-grepped where the law lives."""
        if t is None:
            return tuple(g for g in self._ro.policy.agent_grants
                         if g["agent"] == self._ag.name)
        return self._ro.policy.delegation(self._ag.name, t)

    def grant_ever(self, klass: str, site: str) -> bool:
        """did this scenario EVER declare, for ME, a grant of this
        klass covering this site — window irrelevant? the joule
        belt's one distinction: 'my WORK authority expired' (print
        the refused_grant_expired row — an authority lapse the record
        must show) vs 'it was never issued' (an investigate-only
        grant must never print a work-expiry row it has no mechanism
        for — the claim-without-a-mechanism family). Own-agent only,
        same shape law; the answer is scenario DATA."""
        return any(g for g in self._ro.policy.agent_grants
                   if g["agent"] == self._ag.name and g["klass"] == klass
                   and site in g["sites"])

    def capable(self, name: str, cap: str) -> bool:
        """can agent `name` EXECUTE `cap` (DESIGN §12.5 step 3): the
        CAN half of the seam pair — holds answers MAY, capable answers
        CAN, and neither reads the other. DERIVED from the scenario's
        own declarations (capability.registry over the fleet's work
        blocks + armed work_action), so s1/s2 need no new yaml key and
        declare-nothing agents (c2, the UAV) are capability-blind:
        the eye that spots debris cannot move it."""
        return cap in self._ro.caps.get(name, frozenset())

    def capset(self, name: str) -> frozenset:
        """the full declared set — what an executor judges ITS OWN
        accept/reject against (capability.judge)."""
        return self._ro.caps.get(name, frozenset())

    def battery_left(self) -> float | None:
        """entry 46 (DESIGN §12.14) FUEL-GAUGE LAW — the accounting
        interface the brief asks for, and its SHAPE is its law: this
        takes NO name argument. The executing agent may feel its OWN
        pack exactly like it drives its own body; asking about
        ANOTHER agent's pack is not banned by convention, it is
        structurally unbuildable through this door (capability.py's
        style: refuse to ship the cheat's interface, not the cheat).
        The channels-only law banned ANOTHER mind's hidden state from
        an observation — it never banned one's own body state, and an
        executor that cannot see its own gauge cannot know it is
        about to die mid-push (entry 45's measured death). Another
        mind may still learn a level the lawful way: ON THE AIR —
        entry 35's hello_battery beacon channel, or this agent's own
        entry-46 answer payload — and only then, only because this
        agent put it there, with the comms ledger as the witness.
        None when no battery is modelled for this agent (c2, gate
        fixtures): an absence the answer arm must face honestly
        (feas_answer REFUSES to price a job with no gauge — never a
        0, never a guess)."""
        b = self._ro.batteries.get(self._ag.name)
        return None if b is None else b.left

    def decide(self, klass, chosen, basis, enabled_by):
        links = sorted(tuple(sorted(p)) for p in self._ro.net.links_prev)
        self._ro.decisions.append({
            "t": round(self._t, 4), "agent": self._ag.name, "klass": klass,
            "chosen": chosen, "decided_by": self._ag.name, "basis": basis,
            "enabled_by": enabled_by,
            "comms": hashlib.sha1(json.dumps(links).encode()).hexdigest()[:8],
        })

    def note(self, klass, rule, chosen, **facts):
        """the instrumentation leg (DESIGN §12.5 entry 14): a note says
        what a rule EVALUATED at this instant — the candidate list with
        the measurements the rule read, the choice, and the reason.
        NO-OP unless the scenario set scen["instrument"]: shipped runs
        never see a note, notes.jsonl is a SEPARATE file that never
        enters digest(), and no control flow anywhere reads a note back
        — so flipping the knob cannot move a single measured digest
        (pinned by tests on s1 AND the x1 arms). Facts must be plain
        JSON (the writer sorts sets at the call site; a caller passing
        a set is a bug this file refuses loudly rather than hashing
        nondeterministic iteration)."""
        if not self._ro.instrument:
            return
        for v in facts.values():
            if isinstance(v, (set, frozenset)):
                raise TypeError(f"ctx.note: fact {v!r} is a set — sort it "
                                "at the call site (iteration order of a "
                                "set is process-seeded: the note must be "
                                "as deterministic as every other row)")
        self._ro.notes.append({"t": round(self._t, 4), "agent": self._ag.name,
                               "klass": klass, "rule": rule,
                               "chosen": chosen, **facts})

    def push_lane(self, site_name, kind, x, y, lane_r):
        """the s2 work law's MUTATION leg: a completed push_debris shoves
        every AABB whose x-y center lies within lane_r of (x,y) out of
        the world — and EVERY removal is ledgered (world_edits.jsonl)
        before it is applied, so check.py can REPLAY the world change
        when it re-detects a confirm. the box indices are numpy-load-
        order stable (world.py), so the rows are themselves deterministic."""
        idxs = [int(i) for i in self._ro.world.boxes_near(x, y, lane_r)]
        if idxs:
            self._ro.world_edits.append({
                "t": round(self._t, 4), "agent": self._ag.name,
                "site": site_name, "kind": kind, "boxes": idxs})
            self._ro.world.remove_boxes(idxs)
        return idxs


class Rollout:
    def __init__(self, scen: dict, world: World | None = None):
        self.scen = scen
        self.mission_s = float(scen["mission_s"])
        self.dt = float(scen["dt_s"])
        if world is None:
            wcfg = scen.get("world", {})
            if wcfg.get("empty"):
                world = World.empty()
            else:
                kw = {}   # pass ONLY what the yaml states — otherwise World's
                if wcfg.get("terrain_heights_npy"):   # real-map defaults apply
                    kw["terrain_npy"] = wcfg["terrain_heights_npy"]
                if wcfg.get("geom_npz"):
                    kw["geom_npz"] = wcfg["geom_npz"]
                world = World(**kw)
        if scen.get("world", {}).get("boxes"):
            # planted AABBs (gate worlds that must test the occlusion law
            # without faking the 778-box cache): scenario-declared, so a
            # check.py replay rebuilds the EXACT same world from
            # scenario.json alone. every box gets real 3-D thickness —
            # lo == hi on an axis poison the slab math with 0*inf NaN.
            lo = [b[0] for b in scen["world"]["boxes"]]
            hi = [b[1] for b in scen["world"]["boxes"]]
            for i in range(len(lo)):
                assert all(hi[i][a] > lo[i][a] for a in range(3)), \
                    f"planted box {i} needs 3-D thickness"
            world.lo = np.concatenate([world.lo, np.asarray(lo, float)])
            world.hi = np.concatenate([world.hi, np.asarray(hi, float)])
            world.name += [f"planted_{i}"
                           for i in range(len(scen["world"]["boxes"]))]
        self.world = world
        self.names = sorted(scen["fleet"])
        self.sites = []       # the things to be found: {name, kind, pos(3-D)}
        for s in scen.get("sites", ()):
            s = dict(s)
            p = [float(v) for v in s["pos"]]
            if len(p) == 2:   # marker center rides the terrain: +0.6 m
                p.append(world.ground_at(p[0], p[1]) + 0.6)
            s["pos"] = (p[0], p[1], p[2])
            self.sites.append(s)
        # entry 35 (DESIGN §12.9.13): the ENERGY-BEACON knob, OFF for
        # every shipped scenario (no yaml sets it) — with the knob off
        # the HELLO payload is EXACTLY the bytes every pinned digest
        # hashed. With it on, a beacon from a battery-carrying radio
        # states its remaining Wh AT THE BEACON INSTANT, so battery
        # becomes a fact receivers hold LAWFULLY (it came in on the
        # air) — the minimum lawful resource channel, declared per
        # scenario, never smuggled into an agent's eye.
        self.hello_battery = bool(scen.get("hello_battery", False))
        self.net = CommsNet(world, [self._radio(n, scen["fleet"][n])
                                    for n in self.names],
                            dt=self.dt, faults=scen.get("faults", ()),
                            hello_battery=self.hello_battery,
                            battery_left=lambda n: (
                                self.batteries[n].left
                                if n in self.batteries else None))
        self.agents = {}
        for n in self.names:
            spec = scen["fleet"][n]
            pos = _spawn_z(spec, world, spec.get("start", spec.get("pos")))
            # A NAMED kind that is not registered is a BRAIN IMPORT the
            # caller forgot — scripting it silently would replay the same
            # scenario dict to a DIFFERENT digest depending on which
            # modules the process happened to import (a cold-process
            # replay of an x1 cell silently became scripted stubs this
            # way; entry 14's sweep found it). Only specs with NO kind
            # key are Scripted, per the docstring contract.
            _k = spec.get("kind")
            if _k is not None and _k not in AGENT_KINDS:
                raise KeyError(
                    f"fleet[{n}].kind {_k!r} has no brain "
                    f"registered (AGENT_KINDS: {sorted(AGENT_KINDS)}). "
                    "Import the brain module (agent/uav/c2) BEFORE "
                    "building the Rollout — a scenario digest must not "
                    "depend on the process's import order.")
            cls = AGENT_KINDS[_k] if _k is not None else Scripted
            self.agents[n] = cls(n, pos, spec, world)
        # WHO-MAY-DECIDE-WHAT as scenario data (DESIGN §12.5 step 2).
        # absent keys = the CONTROL map = exactly the behavior the s1/s2
        # digests measured, so every pre-policy scenario re-runs
        # byte-identical. kinds is the registry Ctx.holds consults for
        # an actor's tier — the spec's kind VERBATIM (authority.holds
        # treats name-match or kind-match as the same agent); a name
        # absent from the registry falls back to the name itself.
        self.policy = authority.Policy(
            scen.get("authority_policy", "control"),
            dict(scen.get("authority", authority.CONTROL)),
            tuple(tuple(g) for g in scen.get("authority_grants", ())),
            # entry 49: agent grants ride the DUMP too (check_determinism
            # replays THIS dict, so the replay's grants are the run's
            # grants, byte for byte). absent key = () = every shipped
            # scenario: the rung behind Policy.delegation is inert and no
            # pinned digest moves.
            tuple(scen.get("authority_agent_grants", ())))
        self.kinds = {n: scen["fleet"][n].get("kind", "scripted")
                      for n in self.names}
        # WHO-CAN-EXECUTE-WHAT as the SAME kind of scenario-derived
        # fact (step 3): the registry reads ONLY the declarations the
        # loader already validated — no new yaml key, no discovery
        # service. in-memory only: caps never enter any ledger, so
        # digests cannot move because this line exists.
        self.caps = capability.registry(scen["fleet"])
        self.batteries = {n: Battery(scen["fleet"][n]["battery_wh"],
                                     scen["fleet"][n]["draw_w"])
                          for n in self.names
                          if scen["fleet"][n].get("battery_wh") is not None}
        self.positions: list[dict] = []
        self.energy: list[dict] = []
        self.decisions: list[dict] = []
        self.shutdowns: list[dict] = []
        self.world_edits: list[dict] = []   # s2: ledgered world mutations
        # the INSTRUMENTATION knob (entry 14): off for every shipped
        # scenario (no yaml sets it) — digest() never sees notes, so the
        # pinned digests stand BY CONSTRUCTION with the key present or
        # absent; only dump() grows the seventh file when notes exist.
        self.instrument = bool(scen.get("instrument"))
        self.notes: list[dict] = []

    @staticmethod
    def _radio(n, spec):
        rd = spec.get("radio", {})
        return Radio(n, rd.get("r_m", 250), rd.get("bitrate_bps", 9600),
                     rd.get("latency_s", 0.2), rd.get("hello_s", 0.0))

    # ---------------------------------------------------------------- run

    def run(self) -> "Rollout":
        ticks = int(round(self.mission_s / self.dt))
        for i in range(1, ticks + 1):
            t = i * self.dt
            pos = {n: self.agents[n].pos for n in self.names}
            self.net.step(t, pos)

            for n in self.names:
                ag = self.agents[n]
                ctx_sends = 0
                if ag.alive and ag.clock_fires(t):
                    ctx = Ctx(self, ag, t)
                    ag.act(t, ctx)
                    ctx_sends = ctx.sends

                # movement (dead agents and tgt-None hold position)
                mode = "idle"
                if not ag.alive:
                    mode = "dead"
                else:
                    tgt = ag.action.get("tgt")   # the command PERSISTS between
                    if tgt is not None and ag.speed > 0:      # acts: speed_m_s
                        q = self.world.step_toward(ag.pos, tgt, ag.speed, self.dt)
                        new = (float(q[0]), float(q[1]), float(q[2]))
                        if new != ag.pos:
                            mode = ag.move_mode
                        ag.pos = new               # is metres per SECOND

                # a robot MID-PUSH pays under its work kind's name, not
                # idle (s2 work law; draw_w carries that W — the loader
                # derives it from the work block, so Wh == work.wh exactly)
                if mode == "idle" and ag.alive and getattr(ag, "work_mode", None):
                    mode = ag.work_mode

                # energy: mode Wh + every send this radio made this tick
                b = self.batteries.get(n)
                if b is not None:
                    wh_mode, capped = b.spend(mode, b.draw.get(mode, 0.0)
                                              * self.dt / 3600.0)
                    n_tx = self._sents(n, t)
                    wh_tx, capped2 = b.spend("tx", n_tx
                                             * b.draw.get("tx_wh_per_msg", 0.0))
                    self.energy.append({
                        "t": round(t, 4), "name": n, "mode": mode,
                        "wh_move": round(wh_mode, 9), "tx_n": n_tx,
                        "wh_tx": round(wh_tx, 9), "wh_left": round(b.left, 9),
                        "capped": capped or capped2})
                    if b.left <= 1e-12 and ag.alive:
                        ag.alive = False
                        row = {"t": round(t, 4), "name": n, "ev": "SHUTDOWN",
                               "wh_capacity": b.capacity}
                        self.shutdowns.append(row)
                        self.net.faults.append(
                            {"kind": "node_down", "radio": n, "at_s": round(t, 4)})

                self.positions.append({
                    "t": round(t, 4), "name": n,
                    "x": round(ag.pos[0], 4), "y": round(ag.pos[1], 4),
                    "z": round(ag.pos[2], 4), "mode": mode,
                    "wh_left": (round(self.batteries[n].left, 9)
                                if n in self.batteries else None)})
        return self

    def _sents(self, name, t) -> int:
        """sends this radio made up to and including tick t (beacons cost
        Wh too — airtime is never free). the ledger is append-only and
        chronological, so each agent keeps a scan cursor: linear total."""
        if not hasattr(self, "_txcur"):
            self._txcur = {n: 0 for n in self.names}
        led, i, seen = self.net.ledger, self._txcur[name], 0
        while i < len(led):
            e = led[i]
            ts = e.get("t_sent")
            if ts is not None and ts > t + 1e-9:
                break                       # future-tamped rows wait for later
            if e.get("ev") == "send" and e.get("frm") == name:
                seen += 1
            i += 1
        self._txcur[name] = i
        return seen

    # ------------------------------------------------------------- audit

    def audit_decisions(self) -> list[str]:
        """the audited law upward: no decision may name a msg that had
        not been DELIVERED to that agent by decision time."""
        # ALL delivery times per mid: the x1 sweep's dead_a_only cell
        # showed a bare last-write-wins map turning an honest citation
        # into a false violation — the known quirk that a HELLO can
        # REUSE the mid of the point-send before it means the same mid
        # can legitimately land twice. A citation is CLEAN when ANY
        # delivery of that mid landed at/before the decision; it still
        # fails when the mid never landed there by then at all. (Fixing
        # the mid quirk itself would re-baseline every digest — ruled
        # out; the audit accommodates it honestly instead.)
        delivered: dict[str, dict[str, list[float]]] = {n: {}
                                                        for n in self.names}
        for e in self.net.ledger:
            if e.get("ev") == "deliver":
                delivered[e["to"]].setdefault(e["mid"], []).append(e["t"])
        bad = []
        for d in self.decisions:
            for mid in (d["enabled_by"] or []):
                landings = delivered[d["agent"]].get(mid) or []
                if not any(t <= d["t"] + 1e-9 for t in landings):
                    bad.append(f"{d['agent']} @t={d['t']} cites {mid} "
                               f"(deliveries {landings or 'NEVER'})")
        return bad

    def digest(self) -> str:
        blob = json.dumps({"positions": self.positions, "energy": self.energy,
                           "decisions": self.decisions,
                           "shutdowns": self.shutdowns,
                           "comms": self.net.ledger,
                           "world_edits": self.world_edits},
                          sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(blob.encode()).hexdigest()

    def dump(self, outdir: str):
        os.makedirs(outdir, exist_ok=True)
        six = list(zip(("positions", "energy", "decisions", "shutdowns",
                        "comms", "world_edits"),
                       (self.positions, self.energy, self.decisions,
                        self.shutdowns, self.net.ledger, self.world_edits)))
        # the seventh file, ONLY when the scenario asked to be observed:
        # digest() hashes the six above and never this one (entry 14).
        extra = [("notes", self.notes)] if self.instrument else []
        for what, rows in six + extra:
            with open(os.path.join(outdir, what + ".jsonl"), "w") as f:
                for r in rows:
                    f.write(json.dumps(r, sort_keys=True,
                                       default=sorted) + "\n")


# ------------------------------------------------------------------ gate

def _demo() -> dict:
    """120 s on an empty world: c2 (no battery, 10 s tempo) pushes an
    ORDER every period; the UAV patrols a square and relays what it
    hears; rover_a hikes toward a far waypoint on a 1.413 Wh battery —
    1.413 is deliberately NOT a whole number of its draws (every draw
    is a multiple of 1/2400 Wh), so the fatal draw overshoots and gets
    CAPPED (the energy law's honest-cap path, ENERGY_HONEST). it dies
    ~38 s in, ~95 m into a 177 m hike, on purpose (freeze + silence +
    the capped death row all get checked); rover_b just sits (the
    mesh floor)."""
    return {
        "mission_s": 120, "dt_s": 0.1, "world": {"empty": True},
        "fleet": {
            "c2": {"start": [-400, 400, 5], "tempo_s": 10, "speed_m_s": 0,
                   "periodic": ["ORDER", "uav"],
                   "radio": {"r_m": 1500, "bitrate_bps": 4800,
                             "latency_s": 0.5, "hello_s": 0}},
            "uav": {"start": [-300, 300, 120], "tempo_s": 2, "speed_m_s": 15,
                    "move_mode": "hover", "battery_wh": 240,
                    "draw_w": {"idle": 20, "hover": 140, "tx_wh_per_msg": 0.05},
                    "route": [[-300, 300, 120], [-240, 300, 120],
                              [-240, 240, 120], [-300, 240, 120]],
                    "relay_to": "rover_a",
                    "radio": {"r_m": 450, "hello_s": 5}},
            "rover_a": {"start": [-260, 270, 2], "tempo_s": 1, "speed_m_s": 2.5,
                        "battery_wh": 1.413,  # not a whole number of draws:
                        "draw_w": {"idle": 15, "drive": 120, "tx_wh_per_msg": 0.02},
                        "route": [[-380, 400, 2]],   # far target: it is still
                        "radio": {"r_m": 250, "hello_s": 5}},   # walking when it dies
            "rover_b": {"start": [-280, 260, 2], "tempo_s": 1, "speed_m_s": 2.5,
                        "battery_wh": 600,
                        "draw_w": {"idle": 15, "drive": 120, "tx_wh_per_msg": 0.02},
                        "radio": {"r_m": 250, "hello_s": 5}},
        },
        "faults": [],
    }


def _check() -> bool:
    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    a = Rollout(_demo()).run()
    b = Rollout(_demo()).run()
    say(a.digest() == b.digest(), "double rollout byte-identical (DETERMINISM)")
    say(a.audit_decisions() == [], "no decision cites an undelivered msg")

    # energy law: capacity - left == exactly the recorded draws + tx,
    # tx count == what the comms ledger says the radio actually sent
    say(all(r["wh_left"] >= 0 for r in a.energy), "battery never negative")
    honest = True
    for n, bat in a.batteries.items():
        moved = sum(r["wh_move"] + r["wh_tx"] for r in a.energy if r["name"] == n)
        if abs(moved - (bat.capacity - bat.left)) > 1e-6:   # rows are rounded
            honest = False
        n_sends = sum(1 for e in a.net.ledger
                      if e["ev"] == "send" and e["frm"] == n)
        n_tx_rows = sum(r["tx_n"] for r in a.energy if r["name"] == n)
        if n_sends != n_tx_rows:
            honest = False
    say(honest, "draws balance the ledger; tx Wh == radio's real sends")

    say(any(s["name"] == "rover_a" and s["ev"] == "SHUTDOWN"
            for s in a.shutdowns), "dead rover has a SHUTDOWN record")
    say(any(r["capped"] and r["wh_left"] == 0.0
            for r in a.energy if r["name"] == "rover_a"),
        "the fatal draw was CAPPED, the cap recorded, left lands on exactly 0.0")
    dead_t = next(s["t"] for s in a.shutdowns if s["name"] == "rover_a")
    after = [r for r in a.positions if r["name"] == "rover_a" and r["t"] > dead_t]
    say(after and len({(r["x"], r["y"], r["z"]) for r in after}) == 1,
        "dead rover's position is frozen")
    late_hellos = [e for e in a.net.ledger if e["ev"] == "deliver"
                   and e["frm"] == "rover_a" and e["t_sent"] > dead_t]
    say(not late_hellos, "dead rover's radio is silent")

    relays = [e for e in a.net.ledger if e["ev"] == "deliver"
              and e["kind"] == "RELAY" and e["to"] == "rover_a"]
    say(bool(relays), "C2 ORDER rode c2->uav and the UAV relayed it to rover_a")
    orders_c2 = sum(1 for e in a.net.ledger
                    if e["ev"] == "send" and e["frm"] == "c2" and e["kind"] == "ORDER")
    say(orders_c2 == int(120 // 10), "c2 tempo clock: exactly one send per period")
    # the 12th ORDER arrives at 120.7 — after the UAV's last tempo fire,
    # so the honest count is against what the UAV actually RECEIVED in-run
    recv = sum(1 for e in a.net.ledger if e["ev"] == "deliver"
               and e["kind"] == "ORDER" and e["to"] == "uav" and e["t"] <= 120)
    say(sum(1 for d in a.decisions if d["agent"] == "uav"
            and d["klass"] == "assignment") == recv,
        "the UAV relayed each ORDER it received exactly once, no more (rows count up)")
    # the authority seam (step 2, 2026-11-20): a scenario with NO
    # authority keys gets the CONTROL map, and holds() answers exactly
    # what the old hardcoded brains assumed — the uav may assign, a
    # rover may not, and only c2 owns the mission goal.
    say(a.policy.name == "control"
        and a.policy.holds("uav", a.kinds["uav"], "assignment")
        and not a.policy.holds("rover_a", a.kinds["rover_a"], "assignment")
        and a.policy.holds("c2", a.kinds["c2"], "mission_goal")
        and not a.policy.holds("uav", a.kinds["uav"], "mission_goal"),
        "no authority keys -> the CONTROL map; ctx.holds matches what "
        "the hardcoded brains assumed")
    # the capability seam PAIR (step 3, 2026-11-20): _demo declares no
    # work blocks, so the registry is ALL-EMPTY — the inert path every
    # pre-capability scenario (s1/s2 included) takes, with zero new
    # yaml. and one declared rover proves the pair stays separate.
    say(all(a.caps[n] == frozenset() for n in a.names),
        "capability DERIVED at rollout time from the fleet's own "
        "declarations: _demo declares none, so the registry is "
        "all-empty — the inert path every pre-capability scenario "
        "takes (no new yaml key, nothing in any ledger)")
    d2 = _demo()
    d2["fleet"]["rover_b"]["work"] = {"push_debris": {"secs": 40.0,
                                                      "wh": 80.0}}
    r2 = Rollout(d2)
    ctxb = Ctx(r2, r2.agents["rover_b"], 0.0)
    say(ctxb.capset("rover_b") == frozenset({"push_debris"})
        and ctxb.capable("rover_b", "push_debris")
        and not ctxb.capable("uav", "push_debris")
        and not ctxb.capable("rover_b", "dig")
        and not ctxb.holds("rover_b", "assignment", 0.0),
        "ctx.capable/capset answer CAN from the declarations right "
        "beside ctx.holds: rover_b becomes CAPABLE of push_debris "
        "while the map still refuses it every assignment — capable != "
        "authorized, the two seams never touch")

    # the INSTRUMENTATION leg (entry 14): the knob alone decides —
    # same scenario, key ON vs OFF, digest identical (the six ledgers
    # cannot see notes), notes.jsonl exists ONLY when asked for, and
    # note() no-ops clean when off (a shipped run never grows the file).
    import tempfile as _tf
    off = Rollout(_demo())
    on = Rollout(_demo() | {"instrument": True})
    Ctx(off, off.agents["c2"], 1.0).note("mission_goal", "rule:x", "y")
    Ctx(on, on.agents["c2"], 1.0).note("mission_goal", "rule:x", "y",
                                       considered=[("a", 1.0)])
    try:
        Ctx(on, on.agents["c2"], 1.0).note("mission_goal", "rule:x", "y",
                                           banned={"a"})
        set_raised = False
    except TypeError:
        set_raised = True
    say(not off.notes and len(on.notes) == 1
        and on.notes[0]["agent"] == "c2"
        and on.notes[0]["rule"] == "rule:x"
        and on.notes[0]["considered"] == [("a", 1.0)]
        and set_raised and len(on.notes) == 1,
        "ctx.note writes the SEVENTH ledger only when scen[instrument] "
        "names it: off the list stays empty (every shipped run), on "
        "the row carries t/agent/klass/rule/chosen plus the rule's own "
        "facts — and a set fact RAISES, because iteration order of a "
        "set is process-seeded and a note must be as deterministic as "
        "every other row")
    with _tf.TemporaryDirectory() as t1, _tf.TemporaryDirectory() as t2:
        Rollout(_demo()).run().dump(t1)
        Rollout(_demo() | {"instrument": True}).run().dump(t2)
        f1, f2 = set(os.listdir(t1)), set(os.listdir(t2))
        say(f2 - f1 == {"notes.jsonl"}
            and open(os.path.join(t2, "notes.jsonl")).read() == ""
            and open(
                os.path.join(t1, "decisions.jsonl"), "rb").read()
            == open(os.path.join(t2, "decisions.jsonl"), "rb").read()
            and Rollout(_demo()).run().digest()
            == Rollout(_demo() | {"instrument": True}).run().digest(),
            "dump grows notes.jsonl ONLY when instrumented, the six "
            "ledgers are BYTE-identical under the knob, and the digest "
            "does not move — instrumentation observes, it never acts")

    # entry 14 (sweep-found): a NAMED kind with no registered brain must
    # DIE, never script silently — otherwise the same scenario dict
    # digests differently depending on which brain modules the process
    # happened to import (a cold replay of an x1 cell really did this).
    try:
        Rollout(_demo() | {"fleet": {**_demo()["fleet"],
                                     "c2": {**_demo()["fleet"]["c2"],
                                            "kind": "nosuchbrain"}}})
        kind_raised = False
    except KeyError:
        kind_raised = True
    say(kind_raised,
        "a named fleet kind with no registered brain RAISES instead of "
        "silently scripting: scenario digest must never depend on the "
        "process's import order (only a spec with NO kind key is "
        "Scripted, per the contract)")

    # the audit and the known mid-reuse quirk (entry 14, sweep-found):
    # a mid that lands TWICE (a HELLO reusing the point-send's mid) must
    # not turn an honest citation into a violation — but a mid that
    # never landed by decision time still must.
    _a = Rollout(_demo()).run()
    _a.net.ledger.append({"ev": "deliver", "to": "uav", "mid": "mZ",
                          "t": 50.0})
    _a.net.ledger.append({"ev": "deliver", "to": "uav", "mid": "mZ",
                          "t": 80.0})
    _a.decisions.append({"t": 60.0, "agent": "uav", "klass": "assignment",
                         "chosen": "cite:reused-mid", "decided_by": "uav",
                         "basis": "standing", "enabled_by": ["mZ"],
                         "comms": "0"})
    _a.decisions.append({"t": 60.0, "agent": "uav", "klass": "assignment",
                         "chosen": "cite:late-mid", "decided_by": "uav",
                         "basis": "standing", "enabled_by": ["mLATE"],
                         "comms": "0"})
    _a.net.ledger.append({"ev": "deliver", "to": "uav", "mid": "mLATE",
                          "t": 70.0})
    _audit = _a.audit_decisions()
    say(len(_audit) == 1 and "mLATE" in _audit[0]
        and not any("mZ" in v for v in _audit),
        "the audit accepts a mid delivered MULTIPLE times when at least "
        "one landing preceded the decision (the HELLO mid-reuse quirk "
        "is scenario truth, not a violation) and still rejects a mid "
        "whose EARLIEST landing postdates it — the law scores the "
        "earliest chance to know, not the last delivery")

    xlo, xhi = X0, X0 + (N - 1) * CELL
    ylo, yhi = YMAX - (N - 1) * CELL, YMAX
    say(all(xlo <= r["x"] <= xhi and ylo <= r["y"] <= yhi
            for r in a.positions), "positions stay inside the grid bounds")

    print("ROLLOUT_CHECK_OK" if ok else "ROLLOUT_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
