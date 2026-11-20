"""authority.py — WHO may decide WHAT, as data (DESIGN §12.5 step 1,
landed 2026-11-20 with the research realignment).

before this file the map was a literal inside run_mission.py and the
loader accepted exactly the ONE map the brains happen to hardcode.
This lifts that law into DATA without moving a single decision site:
the brains still make exactly the calls they always made, the loader
consults this file, check.py's AUTHORITY gate already scores WHATEVER
map the trace carries, and the arms (s3's variants, x1's three arms)
become different maps over the SAME sim — the experimental variable
the realignment names, with no new infrastructure.

the laws this file encodes:

  THE COMMS LAW (DESIGN §12.1-D): losing comms changes what an agent
  KNOWS, never what it may DECIDE. Nothing here can even read comms
  state: a Policy's map is a function of the scenario config — for
  the adaptive policy also of scenario-NAMED time windows, declared
  before the run. There is no hook, callback or fault event by which
  a cut uplink could widen anyone's authority, because there is
  nowhere to plug one in. (Arm 1 of x1 survives a cut by HOLDING —
  agents below tier-1 simply have no channel for the orders their
  map requires; uav.py's `hold:orders_only` rows are exactly that.
  Arm 3 may act inside a window the yaml NAMED in advance.)

  THE DISCRIMINATION LAW: `discrimination: agent` is not an
  experimental variable — what an eye resolves rides on where that
  camera physically IS. Any policy moving that key is a lie, not an
  unimplemented knob -> ValueError.

  THE DELEGATION SPLIT (DESIGN §12.1-C): authority answers ONLY
  "is this actor allowed to delegate this decision" (may_delegate).
  WHO can execute it is the CAPABILITY question — the future
  capability registry's job; this file never names an executor for a
  task, and no Policy method takes or returns candidates. The seam
  between the two questions is the whole design.

  NO PREMATURE POLICY: the adaptive policy below is a CONFIG
  STRUCTURE (base map + named grant windows), not a learning
  algorithm. BRAINS_IMPLEMENT below is the map every decision site
  runs UNCONDITIONALLY (c2: mission_goal + confirm_accept; robots:
  route, their own distinctions, and work EXECUTION under an order
  chain); the two DELEGABLE legs (assignment, work_action) became
  POLICY-CONDITIONAL on 2026-11-20 step 2: c2.py/uav.py/agent.py
  consult Policy.holds() through Ctx at those sites, so control/
  delegated/centralized and named grant windows RUN — and under the
  control map every site lands on exactly the code it ran before,
  which is why the s1/s2 digests survived a policy change. What is
  still refused to RUN (ALLOWED_OWNERS / unimplemented(), checked by
  the loader): map slots NO decision site has a brain for —
  assignment/work_action granted to "agent", or any class moved to a
  mechanism (vote/auto) this sim does not implement. Refusing those
  is the same rule every knob without a law follows; faking them by
  letting a brain silently grow authority would be the lie.

decision classes are the six the sim already scores (DESIGN §3). Two
carry different LEDGER klass names (LEDGER_KLASS) — the gate has known
that difference since s2 (`work` rows under the `work_action` map key;
`local_distinction` rows under `discrimination`); `route` has no
decision row — a route is an action target, not a ruling.

run `python3 -I src/authority.py` for AUTHORITY_CHECK_OK / _FAILED.
"""
from __future__ import annotations

import inspect
import sys

# the six decision classes, in the map's vocabulary (DESIGN §3).
DECISION_KLASSES = ("mission_goal", "assignment", "route",
                    "discrimination", "confirm_accept", "work_action")
# a map owner names a TIER, not a fleet kind: "c2"/"uav" match both the
# agent name and the brain kind; "agent" = ANY robot brain (fleet kinds
# rover/uav/director — the tier is deliberately coarser than the kinds).
TIERS = ("c2", "uav", "agent")
# map key -> decision-ledger klass name (None: the class has no row).
LEDGER_KLASS = {"mission_goal": "mission_goal", "assignment": "assignment",
                "route": None, "discrimination": "local_distinction",
                "confirm_accept": "confirm_accept", "work_action": "work"}

CONTROL = {                     # the map s1/s2 measured under (2026-11-09),
    "mission_goal": "c2",       # moved VERBATIM out of run_mission.py —
    "assignment": "uav",        # digests f9c1cde0…/056dce25… are pinned to
    "route": "agent",           # EXACTLY these values (gate item 1)
    "discrimination": "agent",  # the law — never movable
    "confirm_accept": "c2",
    "work_action": "uav",
}
# the map the sites UNCONDITIONALLY implement; the two DELEGABLE legs
# now run policy-conditional and land back on exactly this under
# control. divergences() below is a DIAGNOSTIC of an arm's shape, not
# a run gate — unimplemented() is what the loader refuses on.
BRAINS_IMPLEMENT = CONTROL

# DESIGN §12.2: the DELEGATED arm's map IS the shipped control map —
# s1/s2 already ran it, and running s2 under `policy: delegated`
# redigests IDENTICAL to base (pinned by gate + pytest: the arms differ
# by policy data, and today only arm 2's brains exist to run).
DELEGATED = dict(CONTROL)

# CENTRALIZED: every decision that touches the MISSION rides tier-1 —
# the difference from control is EXACTLY the middleman's legs
# (assignment, work_action move up to c2). route/discrimination stay
# with the robot: even maximal centralization cannot move an eye it
# does not physically have (the discrimination law) or drive every
# wheel at dt granularity without faking the sim.
CENTRALIZED = {"mission_goal": "c2", "assignment": "c2", "route": "agent",
               "discrimination": "agent", "confirm_accept": "c2",
               "work_action": "c2"}

POLICIES = {"control": CONTROL, "delegated": DELEGATED,
            "centralized": CENTRALIZED}

# the only two legs this sim has EVER delegated in the act: the UAV
# passing work permission down on a TASK (s2: c2's ORDER names the
# site, the uav relays work_ok, the robot executes). mission_goal and
# confirm_accept are tier-1 judgment by design; discrimination is law.
# adaptive grants may only touch DELEGABLE classes.
DELEGABLE = frozenset({"assignment", "work_action"})


class Policy:
    """name + flat map + optional grant windows (adaptive only). the
    flat map is what the trace carries (scenario.json's "authority"
    key — byte-compatible with every run scored since 2026-11-09) and
    what check.py's gate scores; grants ride along so a future t-aware
    gate can replay them. deliberately NO comms/fault state anywhere
    in this API — the comms law holds by CONSTRUCTION (the test
    greps the signatures for the words)."""

    def __init__(self, name: str, map_: dict, grants: tuple = ()):
        self.name = name
        self.map = dict(map_)
        self.grants = tuple(grants)          # (t0, t1, klass, tier)

    def holder(self, klass: str) -> str:
        return self.map[klass]

    def map_at(self, t: float) -> dict:
        """the map in force at sim time t. a window is [t0, t1): the
        grant binds AT t0 and is gone at t1 — reconnection restores the
        base map automatically, because comms never had a say either
        way (the law). a pure function of t: no comms argument exists."""
        if not self.grants:
            return dict(self.map)
        m = dict(self.map)
        for t0, t1, klass, tier in self.grants:
            if t0 <= t < t1:
                m[klass] = tier
        return m

    def holds(self, name: str, kind: str, klass: str, t: float | None = None
              ) -> bool:
        """may THIS actor decide klass right now? actor = (agent name,
        fleet kind); t given consults the grant windows (adaptive).
        mirrors check.py's owner rule: name-or-kind matches the tier,
        and the "agent" tier is every robot (anything not c2)."""
        want = (self.map if t is None else self.map_at(t))[klass]
        if want == "agent":
            return kind != "c2"
        return name == want or kind == want

    def may_delegate(self, klass: str) -> bool:
        """the PERMISSION half of delegation: may this policy's holder
        pass this decision class down at all? never answers WHO — the
        capability registry (future) does."""
        return klass in DELEGABLE


def divergences(map_: dict) -> dict:
    """klass -> (policy, brains) for every klass where map_ diverges
    from BRAINS_IMPLEMENT — the SHAPE of an arm (diagnostic since
    2026-11-20 step 2: the brains consult holds() per decision, so
    diverging from control is what makes the arms DIFFERENT, not
    unrunnable). runnability is unimplemented()'s question."""
    return {k: (map_[k], BRAINS_IMPLEMENT[k])
            for k in DECISION_KLASSES if map_[k] != BRAINS_IMPLEMENT[k]}


# which owners a decision site actually consults (measured 2026-11-20,
# the day the policies became EXECUTABLE): c2.py asks holds() for
# mission_goal/confirm_accept/assignment/work_action; uav.py for
# assignment/work_action; agent.py verifies its TASK issuer's
# work_action. an owner OFF this table has no code that asks — a map
# naming one is an unimplemented mechanism, and the loader refuses to
# RUN it rather than let some brain quietly grow authority to fill the
# slot. assignment/work_action to "agent" is the honest placeholder
# for x1's per-agent autonomy: lawful per _flat_map, no brain yet.
ALLOWED_OWNERS = {"mission_goal": {"c2"}, "assignment": {"c2", "uav"},
                  "route": {"agent"}, "discrimination": {"agent"},
                  "confirm_accept": {"c2"}, "work_action": {"c2", "uav"}}


def unimplemented(policy: "Policy") -> list:
    """[(klass, owner)] for every base-map OR grant-window slot whose
    owner has no brain; empty = the policy can actually RUN. grant
    tiers are checked too: a window may move authority, not invent an
    owner."""
    out = [(k, policy.map[k]) for k in DECISION_KLASSES
           if policy.map[k] not in ALLOWED_OWNERS[k]]
    for _t0, _t1, k, tier in policy.grants:
        if tier not in ALLOWED_OWNERS[k] and (k, tier) not in out:
            out.append((k, tier))
    return out


def _flat_map(block: dict) -> dict:
    """a plain six-key authority block (the form s1/s2 shipped — still
    the trace format). unknown key/missing key/unimplemented owner ->
    NotImplementedError (a knob with no law is a typo pretending to
    be law); discrimination moved -> ValueError (no policy buys a law).
    'vote' as an owner is NOTImplementedError: an unimplemented
    mechanism (s3), not a lie about the world."""
    unknown = set(block) - set(DECISION_KLASSES)
    if unknown:
        raise NotImplementedError(
            f"authority: unknown key(s) {sorted(unknown)} "
            f"(known: {sorted(DECISION_KLASSES)}) — a knob this law "
            f"does not translate is a typo pretending to be a law")
    missing = [k for k in DECISION_KLASSES if k not in block]
    if missing:
        raise NotImplementedError(
            f"authority map missing key(s) {missing} — a partial map is "
            f"an unimplemented mechanism, not a default")
    for k in DECISION_KLASSES:
        if block[k] not in TIERS:
            raise NotImplementedError(
                f"authority.{k}: owner {block[k]!r} is not an implemented "
                f"tier {TIERS} — mechanisms like vote/agent_all/auto land "
                f"with s3's brains")
    if block["discrimination"] != "agent":
        raise ValueError(
            f"authority.discrimination={block['discrimination']!r}: what an "
            f"eye resolves rides on where the camera physically IS — that "
            f"key is not movable by ANY policy (the discrimination law)")
    return {k: block[k] for k in DECISION_KLASSES}


def _grants(rows, base: dict) -> tuple:
    """adaptive grant rows -> validated (t0, t1, klass, tier) tuples.
    rows: {window_s: [t0, t1], grant: {klass: tier}[, name]}."""
    out = []
    for row in rows:
        if not isinstance(row, dict):
            raise NotImplementedError(
                f"authority.grants row {row!r} must be a mapping")
        unknown = set(row) - {"name", "window_s", "grant"}
        if unknown:
            raise NotImplementedError(
                f"authority.grants: unknown key(s) {sorted(unknown)} — a "
                f"trigger (comms/fault/event) is FORBIDDEN by the comms "
                f"law: grants bind only scenario-declared time windows")
        win = row.get("window_s")
        if (not isinstance(win, (list, tuple)) or len(win) != 2
                or not all(isinstance(v, (int, float)) for v in win)
                or not win[0] < win[1]):
            raise ValueError(
                f"authority.grants[{row.get('name', '?')}].window_s must be "
                f"[t0, t1] with t0 < t1, got {win!r}")
        grant = row.get("grant")
        if not isinstance(grant, dict) or not grant:
            raise NotImplementedError(
                f"authority.grants[{row.get('name', '?')}]: needs a "
                f"non-empty grant map")
        for klass, tier in grant.items():
            if klass not in DECISION_KLASSES:
                raise NotImplementedError(
                    f"authority.grants grant {klass!r} is not a decision "
                    f"class {sorted(DECISION_KLASSES)}")
            if tier not in TIERS:
                raise NotImplementedError(
                    f"authority.grants owner {tier!r} is not an implemented "
                    f"tier {TIERS}")
            if klass not in DELEGABLE:
                raise ValueError(
                    f"authority.grants: {klass!r} is not delegable under "
                    f"ANY policy (delegable: {sorted(DELEGABLE)}) — "
                    f"mission goals, accepts and eyes are not granted "
                    f"by the clock")
            for (o0, o1, ok, _) in out:
                if ok == klass and o0 < win[1] and win[0] < o1:
                    raise ValueError(
                        f"authority.grants: windows for {klass!r} overlap "
                        f"([{o0}, {o1}) vs [{win[0]}, {win[1]})]) — one "
                        f"class has ONE holder per instant")
            out.append((float(win[0]), float(win[1]), klass, tier))
    return tuple(out)


def resolve(block) -> Policy:
    """the yaml `authority:` block -> Policy. accepted forms:
      (a) absent/None            -> the control policy (s1/s2 ran
                                     without naming it — digests pinned);
      (b) the flat six-key map    (the s1/s2 form, still the trace format);
      (c) {policy: control|delegated|centralized};
      (d) {policy: adaptive, base: <name or flat map>, grants: [...]}.
    forms (c)/(d) may also be the plain NAME ("delegated")."""
    if block is None:
        return Policy("control", CONTROL)
    if isinstance(block, str):
        block = {"policy": block}
    if not isinstance(block, dict):
        raise NotImplementedError(
            f"authority block must be a mapping or a policy name, "
            f"got {block!r}")
    if "policy" in block:
        mixed = set(block) & set(DECISION_KLASSES)
        if mixed:
            raise NotImplementedError(
                f"authority: mixing flat keys {sorted(mixed)} with "
                f"policy: — pick one form")
        unknown = set(block) - {"policy", "base", "grants"}
        if unknown:
            raise NotImplementedError(
                f"authority: unknown key(s) {sorted(unknown)} in a policy "
                f"block (allowed: policy, base, grants)")
        name = block["policy"]
        base = block.get("base", name)
        if isinstance(base, str):
            if base not in POLICIES:
                raise NotImplementedError(
                    f"policy {base!r} is not implemented (named: "
                    f"{sorted(POLICIES)}, plus policy: adaptive with an "
                    f"explicit base; a mechanism like vote/agent_all "
                    f"has no brain to name)")
            m = POLICIES[base]
        else:
            m = _flat_map(base)
        grants = _grants(block.get("grants", ()), m)
        return Policy(name, m, grants)
    return Policy("yaml", _flat_map(block))


# ------------------------------------------------------------------- gate

def _check():
    """the authority gate: the shipped map pinned byte-for-byte (it is
    what the s1/s2 digests measured), the three named policies' shapes,
    the authorized/unauthorized matrix, grant-window boundary math, and
    every law-refusal. zero sim runs — this file is pure law."""
    ok: list[str] = []
    bad: list[str] = []

    def cond(msg, b):
        (ok if b else bad).append(msg)

    def refuses(label, fn, exc=NotImplementedError):
        try:
            fn()
            cond(label, False)
        except exc:
            cond(label, True)
        except Exception as e:                         # wrong exc = fail loud
            cond(f"{label} (got {type(e).__name__}, wanted {exc.__name__})",
                 False)

    # 1) THE DIGEST GUARD: control == the map s1/s2 measured under.
    cond("control == the shipped s1/s2 map VERBATIM (f9c1cde0…/056dce25… "
         "are pinned to these six values)", resolve(None).map == {
             "mission_goal": "c2", "assignment": "uav", "route": "agent",
             "discrimination": "agent", "confirm_accept": "c2",
             "work_action": "uav"})
    cond("BRAINS_IMPLEMENT IS control — the loader still runs exactly "
         "what it ran before this file existed", BRAINS_IMPLEMENT is CONTROL)
    # 2) the arms as data.
    cond("delegated == control (DESIGN §12.2: arm 2 IS the shipped map — "
         "s2 redigests identical under it, test pins the digest)",
         POLICIES["delegated"] == POLICIES["control"])
    cond("centralized differs from control at EXACTLY the middleman's legs "
         "(assignment, work_action -> c2); route/discrimination stay with "
         "the robot", divergences(CENTRALIZED) == {
             "assignment": ("c2", "uav"), "work_action": ("c2", "uav")})
    cond("LEDGER_KLASS maps the two renamed classes (the gate's trick "
         "since s2: work rows under work_action)",
         LEDGER_KLASS["work_action"] == "work"
         and LEDGER_KLASS["discrimination"] == "local_distinction"
         and LEDGER_KLASS["route"] is None)
    # 3) the authorized/unauthorized matrix, per policy.
    c = resolve(None)
    cond("control: c2 decides mission_goal/confirm_accept; the uav "
         "assigns and holds work PERMISSION; robots route/see/execute",
         c.holds("c2", "c2", "mission_goal") and c.holds("c2", "c2",
                                                         "confirm_accept")
         and c.holds("uav", "uav", "assignment")
         and c.holds("uav", "uav", "work_action")
         and c.holds("rover_b", "rover", "route")
         and c.holds("rover_b", "rover", "discrimination"))
    cond("control REFUSES: a rover mission-goal ruling, a rover "
         "assigning, a uav confirming its own sighting, c2 routing "
         "a robot", not c.holds("rover_a", "rover", "mission_goal")
         and not c.holds("rover_b", "rover", "assignment")
         and not c.holds("uav", "uav", "confirm_accept")
         and not c.holds("c2", "c2", "route"))
    z = resolve({"policy": "centralized"})
    cond("centralized MOVES the authority layer with it: uav can no "
         "longer task or grant work; c2 can; robots still own their "
         "route", not z.holds("uav", "uav", "assignment")
         and not z.holds("uav", "uav", "work_action")
         and z.holds("c2", "c2", "assignment")
         and z.holds("c2", "c2", "work_action")
         and z.holds("rover_b", "rover", "route"))
    cond("centralized is IMPLEMENTABLE now (2026-11-20 step 2: c2.py's "
         "tasking rule + its own work_ok, uav.py's holds-gated "
         "dispatcher/QUERY relay, agent.py's issuer check): "
         "unimplemented() is EMPTY for control, delegated and "
         "centralized alike",
         unimplemented(resolve(None)) == []
         and unimplemented(resolve({"policy": "delegated"})) == []
         and unimplemented(resolve({"policy": "centralized"})) == [])
    cond("unimplemented() FLAGS a slot no site has a brain for: "
         "assignment or work_action owned by 'agent' (x1's per-agent "
         "autonomy: a lawful tier with NO brain yet — the loader "
         "refuses it, it does not fake it)",
         unimplemented(Policy("per_agent", {
             "mission_goal": "c2", "assignment": "agent", "route": "agent",
             "discrimination": "agent", "confirm_accept": "c2",
             "work_action": "uav"})) == [("assignment", "agent")]
         and unimplemented(Policy("shovel_grant", {
             "mission_goal": "c2", "assignment": "uav", "route": "agent",
             "discrimination": "agent", "confirm_accept": "c2",
             "work_action": "agent"})) == [("work_action", "agent")])
    cond("a grant WINDOW moves authority between IMPLEMENTED owners, "
         "never invents one: assignment->uav in a window runs, "
         "assignment->agent in a window is flagged",
         unimplemented(resolve({"policy": "adaptive", "base": "centralized",
                                "grants": [{"window_s": [120.0, 200.0],
                                            "grant": {"assignment": "uav"}}]})) == []
         and unimplemented(resolve({"policy": "adaptive", "base": "control",
                                    "grants": [{"window_s": [10.0, 20.0],
                                                "grant": {"assignment": "agent"}}]}))
         == [("assignment", "agent")])
    cond("may_delegate: the middleman's legs are delegable, goals/"
         "accepts/eyes are not — and the answer is a PERMISSION, never "
         "an executor (the capability registry, not this file, picks "
         "the robot)", c.may_delegate("assignment")
         and c.may_delegate("work_action")
         and not c.may_delegate("mission_goal")
         and not c.may_delegate("confirm_accept")
         and not c.may_delegate("discrimination"))
    # 4) adaptive: named windows, half-open, law-bound.
    a = resolve({"policy": "adaptive", "base": "centralized", "grants": [
        {"name": "blind_window", "window_s": [120.0, 200.0],
         "grant": {"assignment": "uav"}}]})
    cond("adaptive map_at: [t0, t1) — the grant binds AT t0 and is GONE "
         "at t1 (reconnection restores the base map because comms never "
         "had a say either way)", a.map_at(119.9)["assignment"] == "c2"
         and a.map_at(120.0)["assignment"] == "uav"
         and a.map_at(199.9)["assignment"] == "uav"
         and a.map_at(200.0)["assignment"] == "c2")
    cond("adaptive holds() follows the window: the uav may task INSIDE "
         "the named blind window and nowhere else",
         not a.holds("uav", "uav", "assignment", t=119.0)
         and a.holds("uav", "uav", "assignment", t=150.0)
         and not a.holds("uav", "uav", "assignment", t=200.0))
    _params = [p for m in (Policy.holder, Policy.map_at, Policy.holds,
                           Policy.may_delegate, resolve)
               for p in inspect.signature(m).parameters]
    cond("the comms law by CONSTRUCTION: no Policy method nor resolve() "
         "even accepts a comms/link/fault/uplink argument — there is "
         "nowhere to plug an uplink cut into the map",
         not any(w in p for p in _params
                 for w in ("comms", "link", "fault", "uplink")))
    # 5) every refusal, loud.
    refuses("flat map with 'vote' owner -> NotImplementedError (s3's "
            "mechanism, not a tier)",
            lambda: resolve({"mission_goal": "c2", "assignment": "vote",
                             "route": "agent", "discrimination": "agent",
                             "confirm_accept": "c2", "work_action": "uav"}))
    refuses("discrimination moved by ANY policy -> ValueError (a lie, not "
            "an unimplemented knob)",
            lambda: resolve({"mission_goal": "c2", "assignment": "uav",
                             "route": "agent", "discrimination": "c2",
                             "confirm_accept": "c2", "work_action": "uav"}),
            exc=ValueError)
    refuses("partial authority map -> NotImplementedError (no silent "
            "defaults)", lambda: resolve({"assignment": "c2"}))
    refuses("unknown authority key -> NotImplementedError",
            lambda: resolve({"mission_goal": "c2", "assignment": "uav",
                             "route": "agent", "discrimination": "agent",
                             "confirm_accept": "c2", "work_action": "uav",
                             "lunch_break": "c2"}))
    refuses("unimplemented policy name -> NotImplementedError",
            lambda: resolve({"policy": "emergent_swarm"}))
    refuses("flat keys mixed with policy: -> NotImplementedError",
            lambda: resolve({"policy": "centralized", "assignment": "uav"}))
    refuses("grant on a NON-delegable class -> ValueError (goals and eyes "
            "are not granted by the clock)",
            lambda: resolve({"policy": "adaptive", "base": "centralized",
                             "grants": [{"window_s": [1, 2],
                                         "grant": {"mission_goal": "uav"}}]}),
            exc=ValueError)
    refuses("overlapping windows for one class -> ValueError (one holder "
            "per instant)",
            lambda: resolve({"policy": "adaptive", "base": "centralized",
                             "grants": [
                                 {"window_s": [100, 200],
                                  "grant": {"assignment": "uav"}},
                                 {"window_s": [150, 250],
                                  "grant": {"assignment": "c2"}}]}),
            exc=ValueError)
    refuses("a grant with a comms/fault TRIGGER key -> NotImplementedError "
            "(the comms law forbids the hook itself)",
            lambda: resolve({"policy": "adaptive", "base": "centralized",
                             "grants": [{"window_s": [1, 2],
                                         "grant": {"assignment": "uav"},
                                         "on_uplink_cut": True}]}))
    refuses("reversed window bounds -> ValueError",
            lambda: resolve({"policy": "adaptive", "base": "centralized",
                             "grants": [{"window_s": [200, 100],
                                         "grant": {"assignment": "uav"}}]}),
            exc=ValueError)
    refuses("adaptive base 'vote' -> NotImplementedError",
            lambda: resolve({"policy": "adaptive", "base": "vote",
                             "grants": []}))

    if bad:
        print("AUTHORITY_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return []
    print(f"AUTHORITY_CHECK_OK ({len(ok)} items)")
    for m in ok:
        print("  ok", m)
    return ok


if __name__ == "__main__":
    sys.exit(0 if _check() else 1)
