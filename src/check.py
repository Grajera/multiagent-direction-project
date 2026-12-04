"""check.py — the five named gates, scored from a run's OWN TRACE.

Not a re-run of the in-process objects: the point is that the six
.jsonl ledgers + scenario.json in an out/ dir are SELF-CONTAINED
evidence. If the dumps lie, check.py catches it.

  DETERMINISM       re-run the saved scenario -> digest == the digest
                    recomputed from the dump rows (sha256 over the same
                    blob rollout.digest() hashes — that is why dump()
                    writes all six ledgers, shutdowns and world_edits
                    included).
  COMMS_AUDIT_OK    every decision's enabled_by cites a comms-ledger
                    deliver row TO that agent that LANDED <= decision t.
  AUTHORITY_OK      klass owners match the authority map saved with the
                    run (mission_goal / confirm_accept decided only by
                    their named owner); every basis in {order,standing,
                    own,vote,grant}; basis=order cites >= 1 msg; a
                    local_distinction only by an agent that HAS a camera
                    (discrimination: agent — c2 must never "see");
                    a work_start (s2) has basis=order OR basis=grant —
                    grant VERIFIED, never taken on faith: the dump's
                    authority_agent_grants record must cover agent+
                    klass+site in a half-open window live AT that act,
                    the hand's own fleet data (armed lane, work
                    datasheet, declared capability) and its own energy
                    ledger (wh_left > the bill it cites) must re-derive
                    a PAYABLE, CAPABLE joule, and the record itself
                    must be lawful (rover grantee, c2/uav issuer, a
                    delegable klass, declared sites, issuer seated on
                    that klass when the window opened — a grant cannot
                    exceed its issuer); basis=order means work
                    permission (authority work_action: uav) travelled
                    down the ORDER->TASK chain, never from the robot's
                    own wish;
                    a task:/answer_yes:/answer_no: row (klass
                    assignment — the ACTS of assignment authority:
                    issuing an order, granting over the air) was decided
                    by the tier the map seats assignment on AT THAT t,
                    grant windows replayed. obey/ask/comply/relay rows
                    are NOT scored: asking and obeying are not deciding;
                    a revoke_task: row (klass work, entry 17 — the
                    executor releasing an assignment its issuer can no
                    longer authorize) requires revoke_on_unseat on
                    THAT agent's fleet spec — a claim with no law
                    behind it, the same forgery the timeout knob catches.
                    ENTRY 49's delegated rows are scored the same way —
                    every self_task:/work_start(grant)/refused_delegated:
                    /refused_grant_expired:/release_grant: row is
                    RE-DERIVED from the dump's grant records, fleet
                    data and energy ledger; a grant-basis row citing a
                    msg mid is a relabel (a record cites itself).
  CONFIRM_LAW_OK    every "confirmed:" decision: re-detect the marker
                    (site_visible: resolve algebra + LOS, fresh World
                    from scenario.json) at every tempo-grid position
                    sample of its credited window [tc - lock_secs, tc] —
                    no window can be credited on geometry that fails.
                    THE WORLD IS NOT STATIC: world_edits rows are
                    REPLAYED (boxes removed for samples at or after the
                    edit's t), so s2's post-push confirms are credited
                    on the OPENED world — and a confirm whose window
                    straddles the push without the ledgered edit FAILS.
                    Every edit row must also PAIR with a work decision
                    by the same agent at the same t (shoves are decided
                    actions, not spontaneous physics). And the confirm
                    cannot precede first sight + lock (continuous law;
                    cumulative: total visible sample time is the weaker
                    necessary bound, labelled so).
  ENERGY_HONEST     per-row balance capacity - sum(draws) == left,
                    left never < 0, wh_move == draw[mode]*dt/3600
                    (or row.capped), wh_tx == tx_n * tx_wh_per_msg,
                    and summed tx_n == real send rows per radio.

run `python3 -I src/check.py` (no args) for CHECK_CHECK_OK — it runs
s1 AND s2, scores their dumps, and proves each gate CATCHES tampering
(including STEALING s2's world edit and ORPHANING it from its work
decision). With an out dir: `python3 -I src/check.py out/<stamp>`.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import authority                         # entry 49: the SAME grant laws
                                         # (DELEGABLE, issuers) the
                                         # loader enforced at parse time
                                         # are re-scored from the dump
import capability                        # the same registry the brains
                                         # consult — gate and brain can
                                         # never disagree about who can
                                         # do the work (step 3)
import run_mission                       # registers brains; loader reuse
from rollout import Rollout
from world import World
from agent import site_visible

BASES = ("order", "standing", "own", "vote", "grant")
EPS = 1e-6


def load_run(outdir: str) -> dict:
    d = {}
    with open(os.path.join(outdir, "scenario.json")) as f:
        d["scen"] = json.load(f)["scen"]
    for what in ("positions", "energy", "decisions", "shutdowns", "comms"):
        with open(os.path.join(outdir, what + ".jsonl")) as f:
            d[what] = [json.loads(l) for l in f if l.strip()]
    # s2-era sixth ledger; pre-s2 traces (5 ledgers) read as if the
    # world was never touched — which is exactly what they are.
    p = os.path.join(outdir, "world_edits.jsonl")
    if os.path.exists(p):
        with open(p) as f:
            d["world_edits"] = [json.loads(l) for l in f if l.strip()]
    else:
        d["world_edits"] = []
    return d


def digest_from_rows(d: dict) -> str:
    """exactly rollout.digest()'s blob, rebuilt from the dump rows."""
    blob = json.dumps({"positions": d["positions"], "energy": d["energy"],
                       "decisions": d["decisions"],
                       "shutdowns": d["shutdowns"], "comms": d["comms"],
                       "world_edits": d["world_edits"]},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


# ------------------------------------------------------------------ gates

def check_determinism(d: dict):
    ro = Rollout(d["scen"]).run()          # scenario.json alone
    dig_dump = digest_from_rows(d)
    if ro.digest() != dig_dump:
        return False, f"replay {ro.digest()[:12]} != trace {dig_dump[:12]}"
    return True, f"replay == trace ({dig_dump[:12]}), {len(d['positions'])} pos rows"


def check_comms_audit(d: dict):
    # EARLIEST landing answers "did it land before the act?": mids are
    # PER-FLOW (rollout's net numbers each (frm,to) lane), so the SAME
    # mid can arrive at one recipient as two different messages — the
    # pinned adaptive ledger carries 6 such collisions TODAY (e.g.
    # m000010 = c2's ORDER to uav AND rover_a's HELLO to c2). A
    # last-write-wins map made a LEGITIMATE cite look un-landed when a
    # later collision overwrote the row the cite actually rode (measured
    # 2026-11-24 on the out/x1_adaptive_live_d10 isaac-fed run: c2's
    # accept@290 cited uav's confirm m000158 delivered 286.4, while a
    # rover_b HELLO that ALSO numbered m000158 arrived at 290.3 — the
    # audit said "not landed" while the world said landed. THE AUDIT
    # WAS WRONG, NOT THE WORLD (the entry-21 law: fix the auditor, never
    # the witness). Earliest-landing is the honest reading: SOME message
    # with that mid reached this agent before this act. Teeth unchanged:
    # a mid that never landed, or lands AFTER the act, still fails.
    delivered: dict[str, dict[str, float]] = {}
    for e in d["comms"]:
        if e.get("ev") == "deliver":
            got = delivered.setdefault(e["to"], {})
            if e["mid"] not in got or e["t"] < got[e["mid"]]:
                got[e["mid"]] = e["t"]
    bad = []
    for dec in d["decisions"]:
        for mid in (dec["enabled_by"] or []):
            got = delivered.get(dec["agent"], {}).get(mid)
            if got is None or got > dec["t"] + 1e-9:
                bad.append(f"{dec['agent']} @t={dec['t']} cites {mid}")
    if bad:
        return False, f"{len(bad)} cite(s) not landed, first: {bad[0]}"
    return True, f"{len(d['decisions'])} decisions, every cite landed first"


def check_authority(d: dict):
    scen, auth = d["scen"], d["scen"]["authority"]
    fleet = scen["fleet"]
    grants = [tuple(g) for g in scen.get("authority_grants", ())]
    ag_grants = [dict(g) for g in scen.get("authority_agent_grants", ())]
    caps = capability.registry(fleet)    # DECLARED capability sets, same
                                         # rule the dispatcher and the
                                         # rover judge use

    def seat(klass, t):
        """the tier holding klass at sim time t — base map plus any
        grant window [t0, t1) covering it (same [t0,t1) half-open law
        as Policy.map_at). no shipped s1/s2 run carries grants, so
        this is the base map for every trace scored today."""
        tier = auth[klass]
        for t0, t1, k, owner in grants:
            if k == klass and t0 <= t < t1:
                tier = owner
        return tier

    def matches(ag, kind, want):
        """the same name-or-kind rule Policy.holds uses in-process;
        the "agent" tier is every robot that is not c2."""
        if want == "agent":
            return kind != "c2"
        return ag == want or kind == want

    owner_ok = {"mission_goal": auth["mission_goal"],
                "confirm_accept": auth["confirm_accept"]}
    bad = []

    # ---- ENTRY 49 (DESIGN §12.17): BOUNDED DELEGATION, scored from
    # the DUMP. The loader refused unlawful grant RECORDS at parse time
    # (tests prove it); this gate's job is the other direction — the
    # RECORDS A RUN CARRIED must be lawful AS SAVED (a scenario.json
    # hand-edited after the run to make a delegation look authorized
    # is the whole point of a dump-side gate), AND every delegated
    # DECISION row must re-derive from them plus the fleet's own data:
    # the record says MAY, and MAY is re-scored at the act's t with
    # the SAME half-open window law; CAN stays capability + energy,
    # re-derived from fleet declarations and the energy ledger — the
    # decision row's own claim is never evidence. No shipped scenario
    # carries authority_agent_grants, so every branch here is
    # unreachable on s1/s2/x45-48 traces, by design.
    site_names = {s["name"] for s in scen.get("sites", ())}

    def g_live(name, klass, site, t):
        return [g for g in ag_grants
                if g.get("agent") == name and g.get("klass") == klass
                and site in (g.get("sites") or ())
                and len(g.get("window_s") or ()) == 2
                and float(g["window_s"][0]) <= t < float(g["window_s"][1])]

    def g_ever(name, klass, site):
        return [g for g in ag_grants
                if g.get("agent") == name and g.get("klass") == klass
                and site in (g.get("sites") or ())]

    def joule_payable(ag0, kind0, site0, t0):
        """the belt pair the brain re-scores AT the joule, re-derived
        here from DECLARATIONS and the ENERGY LEDGER only. returns
        (payable, why). Capability is the same registry check the
        step-3 gate and the rover judge share; the pack is read from
        wh_left (the row's own remaining capacity), never from a
        number the decision row asserts."""
        spec0 = fleet.get(ag0, {})
        armed = (spec0.get("work_action") or {}).get("kind")
        if armed != kind0:
            return False, (f"its armed lane is {armed!r}, not {kind0!r} "
                           "— no lane armed for the work it started")
        sheet = (spec0.get("work") or {}).get(kind0)
        if not isinstance(sheet, dict) or sheet.get("wh") is None:
            return False, ("its fleet spec carries no work datasheet for "
                           f"{kind0!r}: a basis=grant GO would price the "
                           "pack against NOTHING (a claim without a "
                           "mechanism is never a GO)")
        sd = next((s for s in scen.get("sites", ())
                   if s["name"] == site0), None)
        cap0 = (sd or {}).get("task_cap") or kind0
        if cap0 not in caps.get(ag0, frozenset()):
            return False, (f"capability physics: the site answers "
                           f"{cap0!r}, this robot declares "
                           f"{sorted(caps.get(ag0, frozenset())) or 'nothing'}")
        rows0 = [r for r in d["energy"]
                 if r["name"] == ag0 and r["t"] <= t0 + 1e-9]
        if not rows0:
            return False, f"no energy row for {ag0!r} at or before t={t0}"
        gauge = rows0[-1].get("wh_left")
        if gauge is None:
            return False, "energy rows carry no wh_left — the pack level " \
                          "the belt reads is not in the dump"
        if not gauge > float(sheet["wh"]) + 1e-9:
            return False, (f"the pack held {gauge} Wh at t={t0} and the "
                           f"job bills {sheet['wh']} Wh — the joule was "
                           "UNPAYABLE: a start row here is arithmetic "
                           "the ledger forbids")
        return True, ""

    seen_gid = set()
    for gi_i, g in enumerate(ag_grants):
        gid, gn = g.get("id"), g.get("agent")
        gis, gk = g.get("issuer"), g.get("klass")
        gs, gw = (g.get("sites") or ()), (g.get("window_s") or ())
        tag = f"agent grant {gid!r} (#{gi_i})"
        if gid in seen_gid:
            bad.append(f"{tag}: id issued TWICE — two records claim one "
                       "authority, and 'which grant authorized this act' "
                       "stops being a function of the dump")
        seen_gid.add(gid)
        if gn not in fleet:
            bad.append(f"{tag}: names {gn!r}, which is not in the fleet — "
                       "a grant to nobody")
        elif fleet[gn].get("kind") != "rover":
            bad.append(f"{tag}: names {gn!r} ('{fleet[gn].get('kind')}') — "
                       "the delegation rung is the ROVER brain's law; a "
                       "grant to any other brain claims a code path that "
                       "does not exist (and a 'tier name' grantee is the "
                       "map smuggled back in through the grants table)")
        if gis not in authority.GRANT_ISSUERS:
            bad.append(f"{tag}: issuer {gis!r} — only {list(authority.GRANT_ISSUERS)}"
                       " issue grants; a ROVER-issued grant (including one "
                       "issued to ITSELF) is self-delegation, and the "
                       "authority layer makes it unrepresentable, not "
                       "merely unseated")
        if gk not in authority.DELEGABLE:
            bad.append(f"{tag}: delegates {gk!r} outside "
                       f"{sorted(authority.DELEGABLE)} — goals, accepts "
                       "and eyes are never in a hand's pocket")
        if not gs:
            bad.append(f"{tag}: scopes NO site — an unbounded 'do it "
                       "anywhere' grant is not bounded delegation")
        for sn in gs:
            if sn not in site_names:
                bad.append(f"{tag}: scopes {sn!r}, which the scenario "
                           "never declared — authority over an undeclared "
                           "site is authority over a fiction")
        if len(gw) != 2 or not float(gw[0]) < float(gw[1]):
            bad.append(f"{tag}: window {list(gw)!r} is absent or reversed "
                       "— an expiry the arithmetic can never reach is not "
                       "a validity condition")
        else:
            seat0 = seat(gk, float(gw[0]))
            if seat0 != gis:
                bad.append(f"{tag}: {gis} issued {gk} while the map (with "
                           "tier windows replayed) seats {gk} on {seat0!r} "
                           "at the window's opening — A GRANT CANNOT "
                           "EXCEED ITS ISSUER'S OWN SEAT")
            for g2 in ag_grants[gi_i + 1:]:
                if (g2.get("agent") == gn and g2.get("klass") == gk
                        and set(g2.get("sites") or ()) & set(gs)
                        and len(g2.get("window_s") or ()) == 2
                        and float(gw[0]) < float(g2["window_s"][1])
                        and float(g2["window_s"][0]) < float(gw[1])):
                    bad.append(f"{tag} and agent grant {g2.get('id')!r}: "
                               "overlapping windows for the SAME hand and "
                               "class over a shared site — two live "
                               "records for one act; the loader refused "
                               "this pair, and a saved dump may not "
                               "un-refuse it")

    for dec in d["decisions"]:
        ag0, ch, t0 = dec["agent"], dec["chosen"], dec["t"]
        if dec["basis"] == "grant" and dec["enabled_by"]:
            bad.append(f"{ag0} basis 'grant' cites {dec['enabled_by']!r} — "
                       "a grant cites a RECORD (scenario data), never a "
                       "msg mid: a mid beside basis=grant is a run "
                       "dressing an ORDER as a DELEGATION")
        if dec["klass"] == "assignment" and ch.startswith("self_task:"):
            site0 = ch[len("self_task:"):].removesuffix(":delegated")
            if dec["basis"] != "grant":
                bad.append(f"{ag0} rows {ch!r} on basis {dec['basis']!r} — "
                           "a hand self-tasking has exactly one lawful "
                           "basis: the cited grant record")
            if not any(g for g in ag_grants
                       if g.get("agent") == ag0 and site0 in (g.get("sites") or ())
                       and len(g.get("window_s") or ()) == 2
                       and float(g["window_s"][0]) <= t0 < float(g["window_s"][1])):
                bad.append(f"{ag0} self-tasked {site0!r} at t={t0} with NO "
                           "grant record covering that hand+site at that "
                           "act — the row claims delegated authority the "
                           "scenario never issued")
        if dec["klass"] == "work":
            if ch.startswith("work_start:") and dec["basis"] == "grant":
                _, kind0, site0 = ch.split(":", 2)
                if not g_live(ag0, "work_action", site0, t0):
                    bad.append(f"{ag0} started {kind0!r} work at {site0!r} "
                               f"on basis grant at t={t0} with no live "
                               "work_action grant — the shovel is not "
                               "authorized (this is the same joule-instant "
                               "law the rover brain applies, scored from "
                               "the other side)")
                else:
                    ok0, why0 = joule_payable(ag0, kind0, site0, t0)
                    if not ok0:
                        bad.append(f"{ag0} work_start on basis grant at "
                                   f"t={t0}: {why0} — the dump claims a "
                                   "DELEGATED joule its OWN physics and "
                                   "energy data forbid")
            elif ch.startswith("work_start:") and dec["basis"] != "order":
                # s2 / authority work_action: uav — the permission to MOVE
                # the world rides the ORDER->TASK chain. A robot deciding
                # to shovel on any other basis is the authority violation
                # s3 must argue for; entry 49 admits EXACTLY one other
                # basis, "grant", VERIFIED above — never assumed.
                bad.append(f"{ag0} started work on basis {dec['basis']!r} — "
                           f"work requires an order chain or a VERIFIED "
                           f"grant (map: work_action: "
                           f"{auth.get('work_action')})")
            if ch.startswith("work_done:") and dec["basis"] == "grant":
                site0 = ch.split(":", 2)[2]
                if not g_ever(ag0, "work_action", site0):
                    bad.append(f"{ag0} completed grant-basis work at "
                               f"{site0!r} though NO work_action grant for "
                               "that hand+site is in the scenario — the "
                               "expired-window rejection law had nothing "
                               "to expire")
            if ch.startswith("refused_delegated:"):
                site0 = ch[len("refused_delegated:"):]
                if not g_live(ag0, "work_action", site0, t0):
                    bad.append(f"{ag0} rows {ch!r} without a live "
                               "work_action grant at that t — a 'declined "
                               "the delegated job' record for a job that "
                               "was never delegated to it")
                else:
                    kind0 = (fleet.get(ag0, {}).get("work_action")
                             or {}).get("kind")
                    if kind0 is not None:
                        ok0, _ = joule_payable(ag0, kind0, site0, t0)
                        if ok0:
                            bad.append(
                                f"{ag0} rows {ch!r} at t={t0} with a LIVE "
                                "grant AND a capable, payable joule — "
                                "nothing in the dump forbids the work it "
                                "claims to decline: a refusal row is the "
                                "ledgered OUTPUT of a failing belt, and a "
                                "refusal with no failing belt is a claim "
                                "with no mechanism (inverted)")
        if dec["klass"] == "assignment" and ch.startswith("release_grant:"):
            # the brain emits this on klass ASSIGNMENT (it releases the
            # DRIVE/look authority), while the joule-expiry refusal is a
            # WORK row — the two row families score apart exactly as
            # the two authorities are separate records.
            site0 = ch[len("release_grant:"):]
            if any(g.get("agent") == ag0 and site0 in (g.get("sites") or ())
                   and len(g.get("window_s") or ()) == 2
                   and float(g["window_s"][0]) <= t0 < float(g["window_s"][1])
                   for g in ag_grants):
                bad.append(f"{ag0} rows {ch!r} while a grant for "
                           f"{site0!r} still covers it at t={t0} — "
                           "releasing authority the record says is "
                           "live is a run hiding permission it held")
            elif not any(g.get("agent") == ag0
                         and site0 in (g.get("sites") or ())
                         and len(g.get("window_s") or ()) == 2
                         and float(g["window_s"][0]) <= t0
                         for g in ag_grants):
                bad.append(f"{ag0} rows {ch!r} with no grant over "
                           f"{site0!r} that had started by t={t0} — "
                           "there was nothing to release (the claim- "
                           "without-mechanism family, grant side)")
        if dec["klass"] == "work" and ch.startswith("refused_grant_expired:"):
            site0 = ch[len("refused_grant_expired:"):]
            if g_live(ag0, "work_action", site0, t0):
                bad.append(f"{ag0} rows {ch!r} while a work_action "
                           f"grant for {site0!r} is LIVE at t={t0} — "
                           "the expiry arithmetic says otherwise")
            elif not [g for g in g_ever(ag0, "work_action", site0)
                      if len(g.get("window_s") or ()) == 2
                      and float(g["window_s"][1]) <= t0]:
                bad.append(f"{ag0} rows {ch!r} but no work_action "
                           f"grant over {site0!r} had even STARTED by "
                           f"t={t0} — 'expired' claims a delegation "
                           "that lapsed; 'never issued' is a "
                           "different fact (and ctx.grant_ever is the "
                           "law the brain used to keep them apart)")
    for dec in d["decisions"]:
        ag = dec["agent"]
        kind = fleet[ag].get("kind")
        if dec["klass"] in owner_ok:
            want = owner_ok[dec["klass"]]
            if not matches(ag, kind, want):
                bad.append(f"{dec['klass']} decided by {ag} "
                           f"(map says {want})")
        if (dec["klass"] == "assignment"
                and dec["chosen"].startswith(
                    ("task:", "answer_yes:", "answer_no:",
                     "task_retry:", "task_timed_out:"))):
            # (x1: a retry RE-ISSUES the order and a timeout CANCELS
            # the tasking — both are assignment acts, both must match
            # the seat at their t, both ride the same knob law below.)
            # the ACTS of assignment authority: task: issues an order
            # for a site (delegated arm), answer_yes:/answer_no: grants
            # or refuses one over the air (centralized arm). a row whose
            # decider the map at that t does not seat on assignment is
            # the forgery the x1 scoreboard must never reward — relabel
            # decided_by in a dump and this fires.
            want = seat("assignment", dec["t"])
            if not matches(ag, kind, want):
                bad.append(f"assignment {dec['chosen']!r} decided by "
                           f"{ag} ('{kind}') at t={dec['t']} — the map "
                           f"seats assignment on {want}")
        if dec["basis"] not in BASES:
            bad.append(f"{ag} basis {dec['basis']!r} not in {BASES}")
        if dec["basis"] == "order" and not dec["enabled_by"]:
            bad.append(f"{ag} acted on orders citing NOTHING")
        if dec["klass"] == "local_distinction" and not fleet[ag].get("camera"):
            bad.append(f"{ag} ('{dec['chosen']}') discriminates with no camera")
        if (dec["klass"] == "work" and dec["chosen"].startswith("work_start:")
                and dec["basis"] not in ("order", "grant")):
            # s2 / authority work_action: uav — the permission to MOVE the
            # world rides the ORDER->TASK chain. A robot deciding to shovel
            # on its own basis is exactly the authority violation s3 will
            # have to argue for; today it is a gate failure. ENTRY 49
            # admits EXACTLY ONE more basis, "grant" — and that basis is
            # never taken on faith: the entry-49 block above re-derives it
            # from the saved grant record, the fleet's own lane/datasheet
            # declarations and the energy ledger's own wh_left.
            bad.append(f"{ag} started work on basis {dec['basis']!r} — "
                       f"work requires an order chain (map: "
                       f"work_action: {auth.get('work_action')})")
        if dec["klass"] == "assignment" and \
                dec["chosen"].startswith("accept_task:"):
            # accept_task:<cap>:<site> — the executor's YES to a capped
            # TASK (step 3). Saying yes to work the fleet data says this
            # robot never DECLARED is a forged capability: the row names
            # the cap, so the gate reads it and asks the fleet, never
            # the row. reject_task: rows are deliberately NOT scored —
            # declining work you cannot do is the honest answer, not a
            # violation.
            cap = dec["chosen"].split(":", 2)[1]
            if cap not in caps.get(ag, frozenset()):
                bad.append(f"{ag} accepted cap {cap!r} it never declared "
                           f"(fleet says it does: "
                           f"{sorted(caps.get(ag, frozenset())) or 'nothing'})")
    # s4 / DESIGN §12.5 step 4 — the STALE-FIX decision law, scored
    # from the DUMPS only. The ":stale" flag on a task row and the
    # stale_s on its TASK send are ONE fact stamped TWICE: the send
    # must exist, carry stale_s, and that age must sit inside the
    # TASKER's own declared window — max_fix_age_s < stale_s <=
    # stale_task_ok_s, knobs on its fleet spec (max_fix_age_s absent
    # means the shipped 30 s). Flag with no payload, payload with no
    # flag, or an age the tasker's own knob forbids: all three are
    # forgeries of the decision record that requirement 8's
    # policy-comparison depends on. s1/s2 carry no knob and no
    # stale_s, so every branch here is unreachable on shipped traces.
    for dec in d["decisions"]:
        _pfx = next((p0 for p0 in ("task_timed_out:", "task_retry:",
                                   "task:")
                     if dec["chosen"].startswith(p0)), None)
        if (dec["klass"] == "assignment" and _pfx is not None
                and dec["chosen"].endswith(":stale")):
            # x1: a RETRY or a timeout row keeps the `:stale` suffix
            # the original tasking carried — the suffix then claims a
            # stale fix for a send that exists (the retry re-sent the
            # SAME payload), so the pairing law scores it identically.
            r, site = dec["chosen"][len(_pfx):-len(":stale")].split(
                ":", 1)
            spec = fleet.get(dec["agent"], {})
            knob = spec.get("stale_task_ok_s")
            age0 = float(spec.get("max_fix_age_s", 30.0))
            ss = [float((e.get("payload") or {}).get("stale_s"))
                  for e in d["comms"]
                  if e.get("ev") == "send" and e.get("kind") == "TASK"
                  and e.get("to") == r
                  and (e.get("payload") or {}).get("site") == site
                  and (e.get("payload") or {}).get("stale_s")
                  is not None]
            if not ss:
                bad.append(f"{dec['chosen']!r} claims a tasking against "
                           f"a STALE fix, but no TASK to {r} for {site} "
                           f"carries a stale_s")
            for s_ in ss:
                if knob is None or not age0 < s_ <= float(knob):
                    bad.append(
                        f"stale tasking {dec['chosen']!r}: fix age {s_} s "
                        f"outside the tasker's own window (> {age0} s, "
                        f"knob {'unset' if knob is None else knob} s)")
    for e in d["comms"]:
        p = e.get("payload") or {}
        if (e.get("ev") == "send" and e.get("kind") == "TASK"
                and p.get("stale_s") is not None):
            row = f"task:{e.get('to')}:{p.get('site')}:stale"
            if not any(x["chosen"] == row for x in d["decisions"]):
                bad.append(f"TASK to {e.get('to')!r} for {p.get('site')!r} "
                           f"carries stale_s {p['stale_s']} with no "
                           f"{row!r} decision row — the SEND knows the "
                           f"fix is outdated; the record hides it")
    for dec in d["decisions"]:
        if (dec["klass"] == "assignment"
                and dec["chosen"].startswith(("task_retry:",
                                              "task_timed_out:"))):
            # x1 / requirement 5: the timeout law runs ONLY behind the
            # tasker's own answer_timeout_s knob. A retry/timeout row
            # with no knob on that agent's fleet spec is a claim with
            # no mechanism behind it — the same "flag without a fact"
            # forgery the stale pairing catches, one knob over.
            # s1/s2/s4 ship no knob: unreachable there, by design.
            if fleet.get(dec["agent"], {}).get("answer_timeout_s") is None:
                bad.append(f"{dec['agent']} rows {dec['chosen']!r} but its "
                           f"fleet spec sets no answer_timeout_s — the "
                           f"timeout law has no code path that could have "
                           f"produced it")
    for dec in d["decisions"]:
        if (dec["klass"] == "work"
                and dec["chosen"].startswith("revoke_task:")):
            # ENTRY 17: REVOCATION is a law behind its OWN fleet knob.
            # A revoke_task: row on an agent whose spec never set
            # revoke_on_unseat claims a mechanism no code path could
            # have produced — the same "claim without its mechanism"
            # forgery the timeout-knob rule above catches, one knob
            # over. (The in-run cite law already forces the row to
            # name a DELIVERED TASK; this catches the row asserted
            # without the law that writes it.)
            if not fleet.get(dec["agent"], {}).get("revoke_on_unseat"):
                bad.append(f"{dec['agent']} rows {dec['chosen']!r} but "
                           f"its fleet spec sets no revoke_on_unseat — "
                           f"the revocation law has no code path that "
                           f"could have produced it")
    # ENTRY 46 (DESIGN §12.14) — the EXECUTOR-seam decision laws, scored
    # from the DUMPS. Every new row shape and every new payload key
    # REQUIRES the fleet knob that could have produced it (the x1
    # knob-pairing family, three generations on), AND the decision
    # ledger must AGREE with the comms ledger about every silence: a
    # "held" row with a send on the wire, or a send with report_policy
    # set and no choice row, are the two ways a run forges what the
    # brief calls "what it chose NOT to send". Physics reject whys
    # (no_cap/unarmed/busy, step-3 words) stay knob-free — they predate
    # the seam; EXECUTOR whys (energy/judgment) require the arm.
    _phys_why = ("no_cap", "unarmed", "busy")
    for dec in d["decisions"]:
        ag0, spec0 = dec["agent"], fleet.get(dec["agent"], {})
        ch = dec["chosen"]
        if dec["klass"] == "assignment" and ch.startswith("ask_task:"):
            if not spec0.get("task_answer_policy"):
                bad.append(f"{ag0} rows {ch!r} but its fleet spec sets no "
                           "task_answer_policy — the TASK-answer ask has no "
                           "code path that could have produced it (the "
                           "leeway ask: row is a DIFFERENT, roe-gated law)")
        if dec["klass"] == "assignment" and ch.startswith("reject_task:"):
            why0 = ch.split(":", 2)[1]
            if why0 not in _phys_why:
                if not spec0.get("task_answer_policy"):
                    bad.append(f"{ag0} rows {ch!r} — an EXECUTOR reject why "
                               "with no task_answer_policy knob: the "
                               "capability judge only ever states "
                               f"{_phys_why}, so no path wrote this why")
                elif why0 not in ("energy", "judgment"):
                    bad.append(f"{ag0} executor-reject why {why0!r} is "
                               "outside the answer-arm vocabulary "
                               "{energy, judgment} — a why the fleet "
                               "cannot score is a why the fleet must not "
                               "put on the wire")
        if (dec["klass"] == "comms"
                and ch.startswith(("report:", "hold_report:"))):
            if not spec0.get("report_policy"):
                bad.append(f"{ag0} rows {ch!r} but its fleet spec sets no "
                           "report_policy — an OPTIONAL-voice decision row "
                           "with no optional voice installed: the silence "
                           "is claimed by a run that never could have "
                           "chosen it")
        if (dec["klass"] == "comms"
                and ch.startswith(("report:status:", "hold_report:status:"))
                and not spec0.get("task_answer_policy")):
            # the status choice only exists beside an energy-reject
            # ANSWER, which only the answer seam can produce.
            bad.append(f"{ag0} rows {ch!r} with no task_answer_policy — a "
                       "DISCLOSURE choice presupposes a judged energy "
                       "reject; neither exists without the answer seam")
    for dec0 in d["decisions"]:
        if (dec0["klass"] == "comms"
                and dec0["chosen"].startswith("hold_report:contact:")):
            site0 = dec0["chosen"].split(":", 2)[2]
            if any(e.get("ev") == "send" and e.get("kind") == "REPORT"
                   and (e.get("payload") or {}).get("note") == "contact"
                   and (e.get("payload") or {}).get("site") == site0
                   and e.get("frm") == dec0["agent"] for e in d["comms"]):
                bad.append(f"{dec0['agent']} rows {dec0['chosen']!r} YET a "
                           f"contact REPORT for {site0!r} from it IS on the "
                           "wire — the silence and the send cannot both be "
                           "true; one of the two ledgers is lying")
    for e in d["comms"]:
        p = e.get("payload") or {}
        if (e.get("ev") == "send" and e.get("kind") == "QUERY"
                and p.get("q_task") is not None):
            if not fleet.get(e.get("frm"), {}).get("task_answer_policy"):
                bad.append(f"QUERY from {e.get('frm')!r} carries q_task (a "
                           "TASK-answer clarification) with no "
                           "task_answer_policy knob — a protocol move no "
                           "installed law could have made (entry-42: three "
                           "letters, and this one's rider needs its arm)")
        if (e.get("ev") == "send" and e.get("kind") == "REPORT"
                and p.get("note") == "contact"
                and fleet.get(e.get("frm"), {}).get("report_policy")):
            row0 = f"report:contact:{p.get('site')}"
            if not any(dd["chosen"] == row0 and dd["agent"] == e["frm"]
                       for dd in d["decisions"]):
                bad.append(f"contact REPORT from {e['frm']!r} for "
                           f"{p.get('site')!r} with report_policy SET but "
                           f"no {row0!r} row — an arm-gated send with no "
                           "choice row is the seam silently bypassed")
        if (e.get("ev") == "send" and e.get("kind") == "ANSWER"
                and "battery_wh" in p):
            frm0, spec0 = e["frm"], fleet.get(e.get("frm"), {})
            if not spec0.get("task_answer_policy"):
                bad.append(f"ANSWER from {frm0!r} carries battery_wh with "
                           "no task_answer_policy — a level on the wire "
                           "with no answer seam behind it (entry 35's "
                           "beacon channel is the ONLY other lawful "
                           "carrier, and it never rides an ANSWER)")
            elif spec0.get("report_policy"):
                # arm C: the level was a CHOICE — the comms ledger and
                # the decision ledger must name the same site's choice.
                sites0 = {(x.get("payload") or {}).get("site")
                          for x in d["comms"]
                          if x.get("ev") == "send"
                          and x.get("kind") == "TASK"
                          and x.get("mid") == p.get("q_mid")
                          and x.get("to") == frm0}
                if not any(dd["agent"] == frm0
                           and dd["chosen"] == f"report:status:{s0}"
                           for dd in d["decisions"] for s0 in sites0):
                    bad.append(f"ANSWER from {frm0!r} states battery_wh "
                               "with report_policy SET but no "
                               "report:status:<site> row — the number "
                               "reached the air without its recorded "
                               "choice (forgery of arm C in one direction)")
    for dec0 in d["decisions"]:
        if (dec0["klass"] == "comms"
                and dec0["chosen"].startswith("hold_report:status:")):
            # the other direction of the disclosure pair: a recorded
            # withholding must correspond to a real energy-reject
            # ANSWER that carries NO number.
            site0 = dec0["chosen"].split(":", 2)[2]
            mids0 = {x["mid"] for x in d["comms"]
                     if x.get("ev") == "send" and x.get("kind") == "TASK"
                     and x.get("to") == dec0["agent"]
                     and (x.get("payload") or {}).get("site") == site0}
            if not any(e.get("ev") == "send" and e.get("kind") == "ANSWER"
                       and e.get("frm") == dec0["agent"]
                       and (e.get("payload") or {}).get("q_mid") in mids0
                       and (e.get("payload") or {}).get("yes") is False
                       and (e.get("payload") or {}).get("why") == "energy"
                       and "battery_wh" not in (e.get("payload") or {})
                       for e in d["comms"]):
                bad.append(f"{dec0['agent']} rows {dec0['chosen']!r} but no "
                           f"energy-reject ANSWER about {site0!r} withheld "
                           "a level — a recorded silence with nothing "
                           "held (forgery of arm C in the other direction)")
    for e in d["comms"]:
        if (e.get("ev") == "send" and e.get("kind") == "TASK"
                and (e.get("payload") or {}).get("cap")):
            # the other leg: a TASK that ORDERS capped work must address
            # a hand the fleet data says DECLARES that cap. cap-free
            # shipped TASKs (s1/s2) never carry the key — this only
            # bites on delegation traces.
            cap, to = e["payload"]["cap"], e.get("to")
            if cap not in caps.get(to, frozenset()):
                bad.append(f"TASK cap {cap!r} sent to {to!r}, which the "
                           f"fleet says does: "
                           f"{sorted(caps.get(to, frozenset())) or 'nothing'}")
    # ENTRY 26 — N-CONFIRMER VERIFICATION, scored from the dumps.
    # confirm_required N>1 on the c2 spec claims a mechanism (c2.py
    # rule 3); the record must SHOW the mechanism worked:
    #   * every confirm_accept on such an arm cites >= N REPORT-confirm
    #     msgs that DELIVERED to it, with DISTINCT reporters
    #     (relayed_from names the original voice when the relay spoke
    #     with provenance; else the sender — one voice, one count);
    #   * every counted reporter OWNS a confirmed: decision row for
    #     that site — independence is each confirmer's own 40 s dwell,
    #     never a second row wearing the same eyes;
    #   * a goal_met row on such an arm implies such an accept exists.
    # And the converse forgery: relayed_from on any REPORT send whose
    # sender's fleet spec never set relay_provenance — a payload key
    # with no code path that could have written it (the timeout/
    # revocation knob catch, one law over). confirm_required 1 (every
    # shipped arm) keeps rule 3 verbatim: these branches never fire.
    need = {a: int(sp.get("confirm_required", 1))
            for a, sp in fleet.items() if sp.get("kind") == "c2"}
    if any(n > 1 for n in need.values()):
        conf_rows = [e for e in d["comms"] if e.get("ev") == "deliver"
                     and (e.get("payload") or {}).get("note") == "confirm"]
        confirmed = {(dec["agent"], dec["chosen"][len("confirmed:"):])
                     for dec in d["decisions"]
                     if dec["chosen"].startswith("confirmed:")}
        accs = [dec for dec in d["decisions"]
                if dec["klass"] == "confirm_accept"]
        gms = [dec for dec in d["decisions"]
               if dec["klass"] == "mission_goal"
               and dec["chosen"] == "goal_met"]
        for c2a, n_req in need.items():
            if n_req <= 1:
                continue
            mine = [a for a in accs if a["agent"] == c2a]
            if gms and not mine:
                bad.append(f"goal_met row with NO confirm_accept on "
                           f"{c2a}: the arm's policy requires "
                           f"{n_req} distinct confirmers before the "
                           f"mission may end — a latch without its "
                           f"accept is a claim without its mechanism")
            for a in mine:
                site = a["chosen"].split(":", 1)[1]
                cites = [e for e in conf_rows
                         if e["mid"] in (a["enabled_by"] or [])]
                reps = {}
                for e in cites:
                    p = e.get("payload") or {}
                    reps.setdefault(p.get("relayed_from", e["frm"]),
                                    []).append(e["mid"])
                if len(reps) < n_req:
                    bad.append(
                        f"confirm_accept {a['chosen']!r} cites "
                        f"{sorted(a['enabled_by'] or ())} — only "
                        f"{len(reps)} DISTINCT confirm reporters "
                        f"({sorted(reps)}) landed, but the map's own "
                        f"fleet spec (c2.confirm_required) demands "
                        f"{n_req}")
                for who in reps:
                    if (who, site) not in confirmed:
                        bad.append(
                            f"confirm reporter {who!r} counted for "
                            f"{site} has NO confirmed: row — a voice "
                            f"without its own 40 s dwell is not a "
                            f"second witness, it is the same witness "
                            f"speaking twice")
    for e in d["comms"]:
        if (e.get("ev") == "send"
                and "relayed_from" in (e.get("payload") or {})
                and not fleet.get(e.get("frm"), {}).get(
                    "relay_provenance")):
            bad.append(f"REPORT send by {e.get('frm')!r} carries "
                       f"relayed_from but that fleet spec sets no "
                       f"relay_provenance — the provenance law has no "
                       f"code path that could have written it")
    if bad:
        return False, "; ".join(bad[:3])
    n = len(d["decisions"])
    return True, (f"{n} decisions: map owners match, bases legal, every "
                  f"order cites a msg, no blind 'sight', every capped "
                  f"TASK names a declaring hand, every stale flag rides "
                  f"a real fix age inside its tasker's own window, every "
                  f"retry/timeout row sits behind its knob"
                  + (", every counted confirmer owns its own dwell row"
                     if any(int(sp.get("confirm_required", 1)) > 1
                            for sp in d["scen"]["fleet"].values()
                            if sp.get("kind") == "c2") else ""))


def _grid_samples(d: dict, name: str, tempo: float):
    """(t, pos) position rows on the agent's act grid (k*tempo)."""
    out = []
    for p in d["positions"]:
        if p["name"] != name:
            continue
        k = p["t"] / tempo
        if abs(k - round(k)) < 1e-6:
            out.append((p["t"], (p["x"], p["y"], p["z"])))
    return out


def _world_from(scen: dict) -> World:
    world = (World.empty() if scen["world"].get("empty") else
             World(terrain_npy=scen["world"].get("terrain_heights_npy"),
                   geom_npz=scen["world"].get("geom_npz")))
    # PLANTED AABBs are PART of the run's world (entry 30, found by the
    # first RL coord stage — a planted wreck slab + a paired push):
    # Rollout.__init__ appends scen["world"]["boxes"] to the world it
    # runs on, so a replay world that silently lacks them cannot
    # re-judge geometry honestly (CONFIRM_LAW's edit replay even died
    # removing an index it never had). THE AUDITOR WAS WRONG, NOT THE
    # WORLD (entry-21 law): rebuild exactly what the run built.
    boxes = scen.get("world", {}).get("boxes", ())
    if boxes:
        import numpy as _np
        lo = [b[0] for b in boxes]
        hi = [b[1] for b in boxes]
        world.lo = _np.concatenate([world.lo, _np.asarray(lo, float)])
        world.hi = _np.concatenate([world.hi, _np.asarray(hi, float)])
        world.name += [f"planted_{i}" for i in range(len(boxes))]
    return world


def check_confirm_law(d: dict):
    scen = d["scen"]
    world = _world_from(scen)               # only for site ground heights
    sites = {}
    for s in scen["sites"]:
        p = [float(v) for v in s["pos"]]
        if len(p) == 2:
            p.append(world.ground_at(p[0], p[1]) + 0.6)
        sites[s["name"]] = tuple(p)
    edits = sorted(d.get("world_edits", []), key=lambda e: e["t"])
    bad = []

    # PAIRING: every world edit is a DECIDED action. Boxes do not move by
    # wishful physics — each edit needs a work_done decision by the pushing
    # agent at the SAME t (rollout ledgers the row exactly as the push
    # completes). An unpaired edit row is a dump that lied about the world.
    for e in edits:
        want = f"work_done:{e['kind']}:{e['site']}"
        if not [x for x in d["decisions"]
                if x["agent"] == e["agent"] and x["klass"] == "work"
                and x["chosen"] == want and abs(x["t"] - e["t"]) <= EPS]:
            bad.append(f"world edit {e['kind']}@{e['site']} t={e['t']} by "
                       f"{e['agent']} has NO paired {want!r} decision at "
                       f"that t — shoves are decided actions, not "
                       f"spontaneous physics")
    if bad:
        return False, "; ".join(bad[:3])

    for dec in d["decisions"]:
        if not dec["chosen"].startswith("confirmed:"):
            continue
        site, ag, tc = dec["chosen"].split(":", 1)[1], dec["agent"], dec["t"]
        spec = scen["fleet"][ag]
        lock, law = float(spec.get("lock_secs", 40.0)), spec.get("lock_law", "continuous")
        tempo = float(spec.get("tempo_s", 1.0))
        cam = spec.get("camera")
        if site not in sites or cam is None:
            bad.append(f"{ag} confirmed {site} with no site/camera")
            continue
        sp = sites[site]
        samples = sorted((t, pos) for t, pos in _grid_samples(d, ag, tempo)
                         if tc - lock - EPS <= t <= tc + EPS)
        if not samples or samples[-1][0] < tc - EPS or \
                samples[0][0] > tc - lock + tempo + EPS:
            # a confirmed: row at a t where NO grid samples cover the
            # credited window is not "nothing failed" — it is evidence
            # the row was edited after the fact.
            bad.append(f"{ag} confirm t={tc}: grid samples do not cover "
                       f"the credited window [{tc - lock:g}, {tc:g}]")
            continue
        # THE WORLD IS NOT STATIC: fresh World per confirm, world_edits
        # rows replayed (removals, monotone) as the samples advance. s2's
        # confirms are judged on the OPENED world — steal the edit row and
        # the same samples see the pile again and the gate FAILS. Replaying
        # is not a courtesy: geometry must be re-judged at the t it was
        # actually judged at.
        w = _world_from(scen)
        ei = 0
        seen = []
        for t, pos in samples:
            while ei < len(edits) and edits[ei]["t"] <= t + EPS:
                w.remove_boxes([int(i) for i in edits[ei]["boxes"]])
                ei += 1
            seen.append((t, site_visible(w, cam, pos, sp)))
        if law == "continuous":
            missed = [t for t, ok in seen if not ok]
            if missed:
                bad.append(f"{ag} confirm t={tc}: {len(missed)} grid sample(s) "
                           f"in the credited window did not resolve {site}")
                continue
            n_sight = [s2 for s2 in d["decisions"]
                       if s2["agent"] == ag and s2["klass"] == "local_distinction"
                       and s2["chosen"] == f"saw:{site}"]
            if not n_sight or n_sight[0]["t"] > tc - lock + EPS:
                bad.append(f"{ag} confirmed {site} at t={tc} before "
                           f"sight + {lock:g}s lock")
                continue
        else:  # cumulative: weaker necessary bound, labelled
            vis = sum(tempo for _, ok in seen if ok)
            if vis < lock - EPS:
                bad.append(f"{ag} cumulative confirm t={tc}: only {vis:g}s "
                           f"of visible grid time inside the window")
                continue
    if bad:
        return False, "; ".join(bad[:3])
    n = sum(1 for dec in d["decisions"] if dec["chosen"].startswith("confirmed:"))
    return True, (f"{n} confirm(s) re-detected by geometry at every grid "
                  f"sample of the credited window "
                  f"({len(edits)} world edit(s) replayed + paired)")


def check_energy(d: dict):
    scen = d["scen"]
    dt = float(scen["dt_s"])
    sends: dict[str, int] = {}
    for e in d["comms"]:
        if e.get("ev") == "send":
            sends[e["frm"]] = sends.get(e["frm"], 0) + 1
    bad, names = [], []
    per: dict[str, list] = {}
    for r in d["energy"]:
        per.setdefault(r["name"], []).append(r)
    for name, rows in per.items():
        spec = scen["fleet"][name]
        cap = float(spec["battery_wh"])
        draw = {k: float(v) for k, v in spec.get("draw_w", {}).items()}
        left = cap
        for r in sorted(rows, key=lambda x: x["t"]):
            if abs(left - r["wh_move"] - r["wh_tx"] - r["wh_left"]) > 1e-6:
                bad.append(f"{name} @t={r['t']}: balance broken")
                break
            if r["wh_left"] < -1e-9:
                bad.append(f"{name} @t={r['t']}: negative battery")
                break
            want_m = draw.get(r["mode"], 0.0) * dt / 3600.0
            if abs(r["wh_move"] - want_m) > 1e-9 and not r["capped"]:
                bad.append(f"{name} @t={r['t']}: wh_move {r['wh_move']} != "
                           f"draw[{r['mode']}]*dt/3600")
                break
            want_tx = r["tx_n"] * draw.get("tx_wh_per_msg", 0.0)
            if abs(r["wh_tx"] - want_tx) > 1e-6 and not r["capped"]:
                bad.append(f"{name} @t={r['t']}: tx Wh != tx_n * rate")
                break
            left = r["wh_left"]
        if not bad:
            tot_tx = sum(r["tx_n"] for r in rows)
            if tot_tx != sends.get(name, 0) and abs(cap - left) > 1e-6:
                pass                        # capped runs legitimately short
            if not any(r["capped"] for r in rows) and tot_tx != sends.get(name, 0):
                bad.append(f"{name}: summed tx_n {tot_tx} != "
                           f"{sends.get(name, 0)} ledger sends")
        names.append(f"{name} {left:.2f} Wh left")
    if bad:
        return False, "; ".join(bad[:3])
    return True, f"{len(per)} batteries balanced; tx Wh == ledger sends (" \
                 + ", ".join(names) + ")"


GATES = [("DETERMINISM", check_determinism),
         ("COMMS_AUDIT", check_comms_audit),
         ("AUTHORITY", check_authority),
         ("CONFIRM_LAW", check_confirm_law),
         ("ENERGY", check_energy)]


def score(outdir: str, quiet: bool = False) -> tuple[bool, list[str]]:
    d = load_run(outdir)
    lines, ok_all = [], True
    for name, fn in GATES:
        ok, msg = fn(d)
        ok_all &= ok
        lines.append(f"{name}_{'OK' if ok else 'FAILED'}  {msg}")
    if not quiet:
        print("\n".join(lines))
    return ok_all, lines


# ------------------------------------------------------------------- gate

def _run_to(scen: dict, outdir: str) -> None:
    ro = Rollout(scen).run()
    ro.dump(outdir)
    json.dump({"source_path": "gate", "scen": scen},
              open(os.path.join(outdir, "scenario.json"), "w"),
              sort_keys=True, indent=1)


def _check() -> int:
    import tempfile
    ok_n, bad = 0, []
    scen = run_mission.load_scenario(run_mission.scenario_path("s1_hier_control"))
    scen2 = run_mission.load_scenario(run_mission.scenario_path("s2_confirm40"))
    with tempfile.TemporaryDirectory() as td, \
            tempfile.TemporaryDirectory() as td2:
        _run_to(scen, td)
        # s2 through the SAME loader the user runs (`python3 -I
        # src/run_mission.py scenarios/s2_confirm40.yaml`): the loader
        # IS the wreck law — footprint, double aerial_blind, work draws.
        _run_to(scen2, td2)
        for label, d_ in (("clean s1", td), ("clean s2", td2)):
            ok, lines = score(d_, quiet=True)
            if ok:
                ok_n += 1
            else:
                bad.append(f"{label} trace scored: {lines}")

        # each gate must CATCH tampering — a gate that never fails is decor
        def tamper(src, what, mutate):
            d = load_run(src)
            mutate(d[what])
            return d

        t = tamper(td, "decisions", lambda ds: ds[-1].__setitem__(
            "enabled_by", ["mid_that_never_landed"]))
        ok, _ = check_comms_audit(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("COMMS_AUDIT did not catch a cite to a phantom msg")

        # per-flow mid COLLISIONS are a shipped ledger fact (the net
        # numbers each (frm,to) lane; the adaptive arm carries 6 today).
        # The audit reads the EARLIEST landing: a LATER collision of the
        # same (to, mid) must not un-land a cite that genuinely rode an
        # earlier delivery — the d10 isaac-fed exposure, entry 24.
        def add_late_collision(cs):
            for e in cs:
                if e.get("ev") == "deliver":
                    late = dict(e, t=e["t"] + 1000.0)
                    cs.append(late)
                    return
        t = tamper(td, "comms", add_late_collision)
        ok, _ = check_comms_audit(t)
        ok_n += 1 if ok else 0
        if not ok:
            bad.append("COMMS_AUDIT un-landed a genuine cite because a "
                       "later per-flow mid collision overwrote the row")

        # and the tooth stays: a cite moved BEFORE its message landed
        # (the only landing) still fails.
        def cite_before_landing(ds):
            for dec in ds:
                if dec["enabled_by"]:
                    dec["t"] -= 1000.0
                    return
        t = tamper(td, "decisions", cite_before_landing)
        ok, _ = check_comms_audit(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("COMMS_AUDIT did not catch a cite moved BEFORE "
                       "its message landed")

        t = tamper(td, "energy", lambda rs: rs[0].__setitem__("wh_tx", 999.0))
        ok, _ = check_energy(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("ENERGY did not catch a broken tx Wh")

        def steal_owner(ds):                       # mission_goal by a rover?
            for d in ds:
                if d["klass"] == "mission_goal":
                    d["agent"] = "rover_a"
                    return
        t = tamper(td, "decisions", steal_owner)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch the wrong klass owner")

        # relabel WHO ISSUED the order: s2's comms ledger still says
        # uav sent the TASK, but the decision row now claims c2
        # decided it. Under the control map that is the exact cheat
        # the directive forbids ("do not simply change decided_by in
        # a ledger while leaving behavior unchanged") — the gate must
        # see the map disagree with the name.
        def relabel_tasker(ds):
            for d in ds:
                if d["klass"] == "assignment" and \
                        d["chosen"].startswith("task:"):
                    d["agent"] = "c2"
                    return
            raise AssertionError("no task: row to relabel — s2 changed?")
        t = tamper(td2, "decisions", relabel_tasker)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch s2's task row relabeled "
                       "to c2")

        # STEAL s2's world edit: the confirms stay in the trace, the
        # shove vanishes — CONFIRM_LAW replays the samples against the
        # UN-pushed pile and must fail. The dump cannot keep its story
        # while deleting the world change that story rode on.
        t = tamper(td2, "world_edits", lambda es: es.clear())
        ok, _ = check_confirm_law(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("CONFIRM_LAW did not catch s2's confirms losing "
                       "their world edit")

        # ORPHAN the edit from its decision: the world changed, nobody
        # decided it. Same fail must come back the other direction.
        def drop_work_done(ds):
            for i, x in enumerate(ds):
                if x["klass"] == "work" and x["chosen"] == \
                        "work_done:push_debris:crash_w":
                    del ds[i]
                    return
            raise AssertionError("no work_done row to orphan — s2 changed?")
        t = tamper(td2, "decisions", drop_work_done)
        ok, _ = check_confirm_law(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("CONFIRM_LAW did not catch an edit orphaned from "
                       "its work decision")

        # FORGE a capability OVER THE AIR (step 3): a capped TASK
        # addressed to a robot the fleet says declares nothing. The row
        # is shaped like a real send; only the fleet data knows whether
        # the addressed hand can do the work. c2 declares nothing.
        def forge_cap_task(es):
            es.append({"ev": "send", "t_sent": 20.0, "mid": "forged-task",
                       "frm": "uav", "to": "c2", "kind": "TASK",
                       "payload": {"site": "crash_w", "goal": "recover",
                                   "pos": [0.0, 0.0], "cap": "push_debris",
                                   "work_ok": True, "stamped_s": 20.0}})
        t = tamper(td2, "comms", forge_cap_task)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a capped TASK sent to a "
                       "robot that declares nothing")

        # FORGE the acceptance side: a decision row claiming YES to
        # capped work by a robot that never declared it. Same cheat, the
        # other leg of the handshake — the gate must read the cap out of
        # the row and ask the FLEET, not believe the row's own story.
        # agent forced to c2 (declares nothing) so the ONLY rule that
        # can fire is the capability one — the catch fails for the right
        # reason or not at all.
        def forge_accept(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, agent="c2",
                           chosen="accept_task:push_debris:crash_w"))
        t = tamper(td2, "decisions", forge_accept)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged accept_task row "
                       "for an undeclared cap")

        # FORGE the stale FLAG (step 4): s2's task row gets the ":stale"
        # suffix — the record would claim the UAV knowingly tasked an
        # OUTDATED fix. No TASK payload carries stale_s and s2 sets no
        # stale_task_ok_s knob, so the claim has no fact behind it: the
        # gate must cross-check flag vs payload vs knob and refuse the
        # row, never believe the suffix.
        def forge_stale(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:")
                       and not x["chosen"].endswith(":stale"))
            ds.append(dict(src, chosen=src["chosen"] + ":stale"))
        t = tamper(td2, "decisions", forge_stale)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged :stale task row "
                       "with no stale_s payload behind it")

        # FORGE a TIMEOUT row (x1): s2's task row re-spelled as if the
        # ANSWER had been lost. s2's fleet sets NO answer_timeout_s, so
        # the timeout law had no code path to produce this row — the
        # same "claim without its mechanism" forgery the knob law
        # pins. (The seat rule alone CANNOT catch it: uav holds
        # assignment on s2's map at that t — the catch must come from
        # the knob, for the right reason.)
        def forge_timeout(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, chosen="task_timed_out:"
                                      + src["chosen"][len("task:"):]))
        t = tamper(td2, "decisions", forge_timeout)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged task_timed_out "
                       "row on a scenario with no answer_timeout_s knob")

        # FORGE a REVOCATION row (entry 17): s2's task row re-spelled
        # as if its EXECUTOR had released it. s2's fleet sets NO
        # revoke_on_unseat, so no code path could have written the
        # row — the knob catch, one law over from the timeout twin.
        def forge_revoke(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            site = src["chosen"].split(":")[2]
            ds.append(dict(src, agent="rover_b", klass="work",
                           chosen=f"revoke_task:{site}", basis="order"))
        t = tamper(td2, "decisions", forge_revoke)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged revoke_task "
                       "row on a scenario with no revoke_on_unseat knob")

        # FORGE AN EXECUTOR DECISION (entry 46): s2's rover_b "refuses
        # on energy" although its fleet spec carries NO
        # task_answer_policy — physics whys only (no_cap/unarmed/busy)
        # predate the seam, so an executor why on a knob-free fleet is
        # the claim-without-its-mechanism family, one knob over.
        def forge_exec_why(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            site = src["chosen"].split(":")[2]
            ds.append(dict(src, agent="rover_b",
                           chosen=f"reject_task:energy:push_debris:{site}",
                           basis="order"))
        t = tamper(td2, "decisions", forge_exec_why)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged "
                       "reject_task:energy row on a fleet with no "
                       "task_answer_policy — the run claims a model "
                       "refused when no model was installed")

        # FORGE A CHOSEN SILENCE: a hold_report: row (arm C's ledger
        # signature) on a fleet with no report_policy — the silence is
        # claimed by a run that never had an optional voice to hold.
        def forge_hold_row(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, agent="rover_b", klass="comms",
                           chosen="hold_report:contact:crash_x",
                           basis="own", enabled_by=None))
        t = tamper(td2, "decisions", forge_hold_row)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged hold_report "
                       "row on a fleet with no report_policy — a "
                       "silence attributed to no one")

        # FORGE THE LEVEL ON THE WIRE: a battery_wh in an ANSWER
        # payload from a fleet with no answer seam (entry 35's beacon
        # channel is the only other lawful carrier, and it never
        # rides an ANSWER — pairing that channel is entry 35's own
        # gate, not a license here).
        def forge_battery_answer(cs):
            src = next(x for x in cs if x.get("ev") == "send"
                       and x.get("kind") == "TASK")
            cs.append(dict(src, kind="ANSWER", frm=src["to"],
                           to=src["frm"], mid="forge46",
                           payload={"q_mid": src["mid"], "yes": False,
                                    "why": "energy", "battery_wh": 12.0}))
        t = tamper(td2, "comms", forge_battery_answer)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged battery_wh "
                       "ANSWER on a fleet with no task_answer_policy — "
                       "hidden state reaching the air with no law that "
                       "could have released it")

        # FORGE THE PAIRING (entry 26): s2's shipped single-confirmer
        # trace re-labeled as if the map had DEMANDED two independent
        # confirmers. The accept row stays, the goal_met stays — only
        # the POLICY changed after the fact. s2's trace shows ONE
        # distinct reporter landing, so a two-required map cannot be
        # satisfied by it: the gate must refuse the relabel.
        def relabel_two(ds_scen):
            ds_scen["fleet"]["c2"]["confirm_required"] = 2
        t = tamper(td2, "scen", relabel_two)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a single-confirmer "
                       "accept row wearing a confirm_required=2 policy")

        # the same relabel, AND the accept row stolen: only the
        # goal_met remains. A latch with no accept on an N-confirmer
        # arm is a mission ended on nothing.
        t = tamper(td2, "scen", relabel_two)
        t["decisions"] = [x for x in t["decisions"]
                          if x["klass"] != "confirm_accept"]
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch goal_met WITHOUT an "
                       "accept row on a confirm_required=2 arm")

        # FORGE the provenance payload key: s2's relayed REPORT send
        # gains relayed_from, but s2's uav spec never set
        # relay_provenance — a payload key no code path could have
        # written (the knob-forgery catch, one law over).
        def forge_prov(cs):
            for e in cs:
                if (e.get("ev") == "send" and e.get("kind") == "REPORT"
                        and (e.get("payload") or {}).get("relays")):
                    e["payload"] = dict(e["payload"],
                                        relayed_from="rover_b")
                    return
        t = tamper(td2, "comms", forge_prov)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch relayed_from on a send "
                       "from a relay whose spec sets no relay_provenance")

        # ---- ENTRY 49 (DESIGN §12.17): the DELEGATION forgeries. s2
        # ships NO agent_grants, so every delegated row shape here is
        # "authority claimed, never issued" — and the third catch is
        # the one that matters most: a WELL-FORMED record injected
        # into the saved scenario.json AFTER the run, dressing the
        # forgery in scenario data. The grant laws must bite there.
        def forge_self_task(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, agent="rover_b",
                           chosen="self_task:crash_x:delegated",
                           basis="grant", enabled_by=None))
        t = tamper(td2, "decisions", forge_self_task)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged self_task "
                       "row on a scenario that issued NO agent grant")

        def forge_grant_joule(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, agent="rover_b", klass="work",
                           chosen="work_start:push_debris:crash_x",
                           basis="grant", enabled_by=None))
        t = tamper(td2, "decisions", forge_grant_joule)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a work_start row wearing "
                       "basis='grant' with no grant record behind it — "
                       "the exact 'following orders vs exercising delegated "
                       "authority' relabel the entry exists to make "
                       "detectable")

        def forge_record(ds_scen):
            ds_scen["authority_agent_grants"] = [{
                "id": "forge49", "agent": "rover_b", "issuer": "rover_b",
                "klass": "work_action", "sites": ["crash_x"],
                "window_s": [0.0, 100.0]}]
        t = tamper(td2, "scen", forge_record)
        src = next(x for x in t["decisions"] if x["klass"] == "assignment"
                   and x["chosen"].startswith("task:"))
        t["decisions"].append(dict(src, agent="rover_b", klass="work",
                                   chosen="work_start:push_debris:crash_x",
                                   basis="grant", enabled_by=None))
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY accepted a ROVER-issued grant (to "
                       "itself) in the saved scenario — self-delegation "
                       "must be UNREPRESENTABLE in the dump, not merely "
                       "refused at parse time")

        def forge_release(ds):
            src = next(x for x in ds if x["klass"] == "assignment"
                       and x["chosen"].startswith("task:"))
            ds.append(dict(src, agent="rover_b",
                           chosen="release_grant:crash_x",
                           basis="own", enabled_by=None))
        t = tamper(td2, "decisions", forge_release)
        ok, _ = check_authority(t)
        ok_n += 1 if not ok else 0
        if ok:
            bad.append("AUTHORITY did not catch a forged release_grant "
                       "row with no grant mechanism to release — the "
                       "run narrates a delegation dying that was never "
                       "born")

    # ENTRY 30 (found by the FIRST RL COORDINATION STAGE, not by a
    # tamper — an RL stage planted its wreck slab in yaml-land and
    # scored clean, then CONFIRM_LAW died replaying the push against
    # a world the auditor had never built): _world_from must carry
    # the scenario's PLANTED boxes exactly as Rollout.__init__ appends
    # them, and remove_boxes must replay against them. Unit pin.
    pw = _world_from({"world": {"empty": True,
                                "boxes": [[[-10.0, -10.0, 0.0],
                                           [10.0, 10.0, 3.0]]]}})
    planted_ok = (len(pw.lo) == 1 and len(pw.hi) == 1
                  and pw.name[-1] == "planted_0")
    pw.remove_boxes([0])
    planted_ok = planted_ok and len(pw.lo) == 0
    if not planted_ok:
        bad.append("_world_from lost the scenario's PLANTED boxes — "
                   "the auditor would judge a phantom-clear world "
                   "the run never ran in (entry 30: fix the auditor, "
                   "never the world)")
    else:
        ok_n += 1

    if bad:
        print("CHECK_CHECK_FAILED")
        for m in bad:
            print("  FAIL", m)
        return 1
    print(f"CHECK_CHECK_OK ({ok_n} checks: clean s1 + clean s2 + "
          f"planted-world replay + {ok_n - 3} tamper catches)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit(_check())
    ok, _ = score(sys.argv[1])
    sys.exit(0 if ok else 1)
