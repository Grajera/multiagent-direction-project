#!/usr/bin/env python3
"""e49_build — GENERATE the entry-49 bounded-delegation family from the
x48 bytes (DESIGN §12.17). The twin law rides verbatim from entries
45/46/47/48: every file is a PARENT's bytes with a DECLARED, COUNTED
edit list; the builder refuses an unexpected anchor count;
tools/e49_cert.py re-proves the flat VALUE diff of every file against
its parent, from disk, every run. A hand-typed twin is the phantom-
config family — the reason this tool exists.

THE QUESTION (author brief, entry 49): can a hand exercise DELEGATED
authority — not leeway, not an order — and can the fleet ENFORCE the
difference? Entry 48 documented the gap (authority.py refuses an
agent-tier map owner); entry 49 closes it with the smallest auditable
mechanism: per-agent GRANT RECORDS (agent, issuer, klass, site scope,
validity window) that are ADDITIVE to the map, issued only by a tier
that HOLDS the class, and re-scored by three independent belts at the
act.

ARMS (the comms conditions are x48's, VERBATIM, per condition):
  arm A  CENTRALIZED, NO DELEGATION — byte-identical to x48_{c}_A
         except the variant name. Requirement "nondelegated scenarios
         behave identically": here it is true BY BYTES, and the cert
         re-proves it by DIGEST against the committed x48 rows.
  arm B  UAV-LEVEL DELEGATION ONLY — byte-identical to x48_{c}_B
         except the variant name (and B-e == the PINNED x47_c digest
         through the x48 anchor: the whole family's stage physics
         never moved).
  arm C  EXPLICIT BOUNDED ROVER DELEGATION — arm B's bytes plus the
         authority block's `agent_grants` list and NOTHING ELSE.
         roe stays 0: leeway OFF; the GRANT replaces the leeway
         ladder's naked own-basis chase for the scoped sites. Three
         records:
           watch_n  rover_a  assignment  crash_n   [0,400)
           clear_n  rover_a  work_action crash_n   [0,400)
           watch_t  rover_b  assignment  crash_t   [0,400)
         Why TWO records for crash_n (the duty law, agent.py 7c):
         the WORK grant buys the shovel and the walk to it; when the
         job ends its command dies with it — keeps_eye_on goes False,
         the 40 s dwell never lights, and NOTHING confirms. The
         ASSIGNMENT grant is what keeps the eyes on the marker, i.e.
         what keeps the hierarchy's EVIDENCE chain running. One
         record per authority, each bounded by its own site list and
         window: work buys the joule, assignment buys the eyes.
         rover_b's watch_t converts the entry-47/48
         report->task->walk round trip into a walk that STARTS at
         t=1 under cited authority — the delegation's payoff is
         MEASURED against arm B's identical map, never assumed.
  probes x49_p_cap / p_exp / p_batt — x49_e_C bytes plus EXACTLY ONE
         knob each, designed to fail LOUDLY (a grant that cannot buy
         capability / a grant that EXPIRES before the joule / a pack
         that cannot pay the bill): the "actions outside a grant are
         rejected" and "capability and battery checks stay
         INDEPENDENT of authority" requirements, exercised as
         missions, not just as unit tests. The two expiry/energy
         probes carry a MEASURED negative the pre-run prediction got
         wrong (see their headers): the order chain ACCEPTS the fix
         site and the uav's replace law starves it before any joule —
         no compensation, and in p_batt no mid-push death either.

GRID: 3 arms x 3 conditions + 3 probes = 12 cells, run TWICE (run-2 =
the digest-identity apparatus proof, NOT an independent sample).

WHAT DID NOT MOVE vs x48: every src LAW except the entry-49 grant
mechanism (additive: with no agent_grants the map and every seat are
byte-identical — A/B prove it by digest); the stage, world, sites,
spawns, radios, cameras, draws, packs (except the ONE probe knob),
the ORDER/TASK/ANSWER/CONFIRM/HELLO chain, the confirm pair law
(two_agents / 40 s continuous), the fault MECHANISM (only the declared
window differs, per condition), zero-RNG, instrument: true. The
entry-46/47 seams stay DARK (the parser guard refuses one); no
revoke_on_unseat anywhere (entry 48's D2 already priced that knob);
no tier-level authority_grants (arms D/D2's form is entry 48's — this
family isolates AGENT-level grants against the SAME maps).
usage: python3 -I tools/e49_build.py [--force]
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONDS = ("e", "l", "n")
ARMS = ("A", "B", "C")

PROBES = ("p_cap", "p_exp", "p_batt")

TAIL_ANCHOR = "\nconfirm:"

GRANTS_C = """\
  agent_grants:                             # ENTRY 49 (DESIGN §12.17):
    - {id: watch_n, agent: rover_a, issuer: uav, klass: assignment,
       sites: [crash_n], window_s: [0.0, 400.0]}
    - {id: clear_n, agent: rover_a, issuer: uav, klass: work_action,
       sites: [crash_n], window_s: [0.0, 400.0]}
    - {id: watch_t, agent: rover_b, issuer: uav, klass: assignment,
       sites: [crash_t], window_s: [0.0, 400.0]}
                                             # the ONLY rover-tier
                                             # authority in this family:
                                             # THREE cited records, each
                                             # bounded by agent+class+
                                             # site-list+window. The map
                                             # is UNCHANGED (additive by
                                             # construction: authority.py
                                             # map_at/holds NEVER read
                                             # these rows, so every seat
                                             # and every shipped digest
                                             # rides unchanged — A/B
                                             # prove it by DIGEST). The
                                             # ISSUER (uav) holds both
                                             # classes on this map, so
                                             # no grant exceeds its
                                             # issuer's seat; a rover
                                             # CANNOT issue at all
                                             # (GRANT_ISSUERS refuses at
                                             # parse, check.py re-scores
                                             # from the dump). roe stays
                                             # 0: this is DELEGATION,
                                             # not leeway — the ladder's
                                             # naked own-basis rung is
                                             # OFF for scoped sites.
"""

EXPECTED_GRANTS = [
    {"id": "watch_n", "agent": "rover_a", "issuer": "uav",
     "klass": "assignment", "sites": ["crash_n"], "window_s": [0.0, 400.0]},
    {"id": "clear_n", "agent": "rover_a", "issuer": "uav",
     "klass": "work_action", "sites": ["crash_n"], "window_s": [0.0, 400.0]},
    {"id": "watch_t", "agent": "rover_b", "issuer": "uav",
     "klass": "assignment", "sites": ["crash_t"], "window_s": [0.0, 400.0]},
]

# module-level (the CERT re-proves the SAME declared sets from disk;
# a constant hidden inside main() is a constant the auditor cannot
# read — the flat-diff law has TWO independent callers now):
DECLARED = {
    "e_A": {"variant"}, "l_A": {"variant"}, "n_A": {"variant"},
    "e_B": {"variant"}, "l_B": {"variant"}, "n_B": {"variant"},
    "e_C": {"variant", "authority.agent_grants"},
    "l_C": {"variant", "authority.agent_grants"},
    "n_C": {"variant", "authority.agent_grants"},
    "p_cap": {"variant", "authority.agent_grants[2]"},
    "p_exp": {"variant", "authority.agent_grants[1]"},
    "p_batt": {"variant", "fleet.rover_a.battery_wh"},
}


def parent_of(name):
    """(parent tag, parent filename) for a family member — the cert
    re-proves diffs against the SAME parent the builder pasted from."""
    if name in PROBES:
        return "x49_e_C", "x49_e_C.yaml"
    cond, arm = name.split("_")
    pa = "A0" if arm == "A" else ("B" if arm == "C" else arm)
    return f"x48_{cond}_{pa}", f"x48_{cond}_{pa}.yaml"

HEADER = """\
# x49_{name} — ENTRY 49 STAGE (DESIGN §12.17): GENUINE BOUNDED
# DELEGATION on the x48/x47_c SAR stage — built by tools/e49_build.py
# from {parent} bytes with the EXACT declared edit list;
# tools/e49_cert.py re-proves the flat VALUE diff every run (comments
# and rc never proved anything).
#
# ARM {arm}: {arm_txt}
# CONDITION {cond}: {cond_txt}
#
# MATCHED BY CONSTRUCTION (brief §3): physics, sensing, energy,
# knowledge and comms conditions are PARENT BYTES; ONLY the declared
# authority/delegation knob differs (for C: the agent_grants list and
# the variant name — roe 0 in EVERY member, leeway OFF, so a granted
# row vs arm B's zero-grant rows is a pure authority contrast). The
# simulator enforces authority INDEPENDENTLY of policy: the map seats
# every task/answer act (uav.py/c2.py ctx.holds), agent.py re-scores
# the grant WINDOW + capability.judge + the hand's OWN gauge vs its
# OWN datasheet at the joule instant, and check.py's AUTHORITY gate
# re-derives every self_task:/grant-basis work row, every refusal and
# every release from the scenario.json grant records + fleet data +
# the energy ledger's own wh_left (tests/test_x49.py FORGES the rows
# and watches the gate refuse). Comms paths are NEVER artificially
# suppressed to make delegation look necessary: x48's uplink windows
# ride verbatim, and rover->uav links stay live under every cut.
#
# WHAT DID NOT MOVE (vs {parent} beyond the declared edits): every
# law, the world/boxes, all three sites, spawns/radios/cameras/draws,
# confirm (two_agents, 40 s continuous), staleness cadences, zero-RNG,
# instrument: true, the entry-46/47 seams (DARK — the parser guard
# refuses one), revoke_on_unseat (ABSENT — entry 48 priced it), and
# every pinned digest (A/B re-digest == x48 rows, cert-proven).
{body}"""

ARM_TXT = {
    "A": ("centralized, NO delegation — x48 arm A0's bytes (policy: "
          "centralized; rovers roe 0: obey orders, else hold; NO ask "
          "rung — that rung is entry 48 arm A's protocol story, not a "
          "variable here; roe 0 keeps the trio A/B/C single-variable). "
          "Requirement 'nondelegated scenarios behave identically': "
          "byte-identity + digest identity against the committed "
          "x48_*_A0 rows."),
    "B": ("UAV-level delegation ONLY — x48 arm B's bytes (the shipped "
          "map: assignment/work_action on the UAV; hands roe 0). Zero "
          "rover-tier rows expected in EVERY B cell: the entry-49 "
          "rung is inert without a record, and the cert counts rows "
          "to prove that, per cell."),
    "C": ("EXPLICIT bounded rover delegation — arm B's bytes + THREE "
          "agent_grants (watch_n/clear_n rover_a, watch_t rover_b) "
          "and NOTHING else. roe 0: the grant REPLACES the leeway "
          "rung for its sites. Duty law: the WORK grant buys the "
          "shovel and the walk; the ASSIGNMENT grant buys the eyes "
          "(and with them the 40 s dwell and the CONFIRM report — "
          "the evidence chain the goal needs)."),
}
COND_TXT = {
    "e": ("uplink cut [c2,uav] [0,100) — the x47_c window VERBATIM: "
          "the delegated TIER (uav) is starved of c2's ORDER to "
          "~100.5, but rover<->uav links are LIVE — the exact brief "
          "condition 'C2 uplink loss with local UAV-to-rover comms "
          "available', and the grant issuer is the LOCAL tier."),
    "l": ("uplink cut moved to [100.0,220.0): both tiers informed at "
          "the start; the outage lands over the work/confirm chain. "
          "The delegated walk starts BEFORE any outage — the "
          "authority axis separated from the fault calendar."),
    "n": ("NO fault — the no-outage counterpart: any A/B/C gap that "
          "survives condition n is an AUTHORITY effect, not a comms "
          "effect."),
}
PROBE_TXT = {
    "p_cap": ("PROBE — a grant CANNOT buy capability: rover_b's "
              "crash_t record is re-typed from assignment to "
              "WORK_ACTION over the survey-capped hangar site. The "
              "hand is BUILT and ARMED for push_debris; capability "
              "physics answers no_cap at the joule with the grant "
              "fully live: one refused_delegated row, zero shove, "
              "zero edit (authority MAY, capability CAN — separate "
              "laws, requirement §2/§5)."),
    "p_exp": ("PROBE — an EXPIRED grant cannot buy work, and the stack "
              "does not compensate it: clear_n's window is [0,6.0) "
              "while watch_n stays open. The hand self-tasks at t=1, "
              "walks 8 s, and at the park the joule belt re-scores the "
              "HALF-OPEN window: refused_grant_expired (ctx.grant_ever "
              "keeps 'expired' apart from 'never issued'), ZERO "
              "grant-basis work rows. The ORDER chain DOES arrive "
              "(work_ok TASK at 102, accept_task:push_debris:crash_n "
              "at 103) — and crash_n is STILL never shoveled: the uav's "
              "three-site dispatch replaces the fix task within ~20 s "
              "(the entry-48 replace-law interaction, now measured "
              "with the hand already PARKED on the site); goal NEVER. "
              "The expiry is enforced LOCALLY at the act; the mission "
              "fails for the STACK's re-tasking law — the two "
              "authority layers stay scored APART, and nobody quietly "
              "backfills the delegated act."),
    "p_batt": ("PROBE — the pack decides, not the grant: rover_a's "
               "pack is the entry-45 twin level 65.0 Wh against the "
               "DECLARED 80 Wh shove. The delegated joule belt (own "
               "gauge vs own datasheet — Ctx.battery_left, nameless) "
               "REFUSES while the grant is live (refused_delegated at "
               "the park instant). MEASURED, correcting this probe's "
               "pre-run prediction: the order chain accepts crash_n and "
               "then NEVER shovels (the same replace-law starvation as "
               "p_exp), so the entry-45 DEATH law never gets to bill — "
               "ZERO shutdowns, slab intact, goal NEVER. A refusal the "
               "stack never compensates is a real failure; the death "
               "law itself rides its OWN pinned entry-45 rows, it is "
               "not re-run here."),
}


def edit(out, old, new, what, nth=0, want=None):
    hits = [m.start() for m in re.finditer(re.escape(old), out)]
    if want is not None and len(hits) != want:
        raise SystemExit(f"anchor {old[:60]!r} found {len(hits)}x, want "
                         f"exactly {want} ({what})")
    if len(hits) <= nth:
        raise SystemExit(f"anchor {old[:60]!r} found {len(hits)}x, need "
                         f"#{nth} ({what}) — the PARENT moved; refusing "
                         "to paste")
    s = hits[nth]
    return out[:s] + new + out[s + len(old):]


def swap_header(out, name, parent, arm, cond, txts):
    """the parent's comment header is REPLACED wholesale (comments are
    never a VALUE diff; the body from 'scenario:' rides untouched)."""
    i = out.index("scenario:")
    hdr = (HEADER.replace("{name}", name).replace("{parent}", parent)
           .replace("{arm}", arm).replace("{arm_txt}", txts[0])
           .replace("{cond}", cond).replace("{cond_txt}", txts[1])
           .replace("{body}", ""))
    return hdr + out[i:]


def grant_lines(doc):
    return (doc.get("authority") or {}).get("agent_grants") or []


def build(name):
    """name is 'e_C', 'l_A', ... or a probe name. Lineage:
    A/B <- x48_<same> bytes;  C <- x48_<cond>_B bytes + grants;
    probes <- x49_e_C bytes (written EARLIER in this same run) + one
    knob. Probes never inherit x48's roe-2 C: that arm is entry 48's
    leeway story, and this family measures DELEGATION with leeway off."""
    if name in PROBES:
        cond, arm = "e", "C"
        parent_file = ROOT / "scenarios" / "x49_e_C.yaml"
        ptag, pvariant = "x49_e_C", "e49_e_C"
        if not parent_file.exists():
            raise SystemExit(f"{name}: probe parent x49_e_C.yaml is not on "
                             "disk — build order broke (C cells first)")
    else:
        cond, arm = name.split("_")
        # arm A rides x48's A0 bytes — CENTRALIZED with rovers roe 0,
        # no ask rung: entry 49's trio is a SINGLE-variable chain
        # (A centralized-roe0 / B uav-map-roe0 / C uav-map-roe0 +
        # grants). x48's arm A (roe 1 + grace hold) is that entry's
        # protocol-cost story, not this one's variable.
        pa = "A0" if arm == "A" else ("B" if arm == "C" else arm)
        parent_file = ROOT / "scenarios" / f"x48_{cond}_{pa}.yaml"
        ptag, pvariant = f"x48_{cond}_{pa}", f"e48_{cond}_{pa}"
    variant = f"e49_{name}"
    out = parent_file.read_text()

    # 1) header swap (comments only).
    if name in PROBES:
        txts = (PROBE_TXT[name], COND_TXT["e"] + " PROBE parent: x49_e_C "
                "(built from THIS run's C bytes — probes ride roe 0).")
        out = swap_header(out, name, ptag, "C-probe", "e", txts)
    else:
        out = swap_header(out, name, ptag, arm, cond,
                          (ARM_TXT[arm], COND_TXT[cond]))

    # 2) variant (the ONLY value diff for A/B arms).
    out = edit(out, f"variant: {pvariant}", f"variant: {variant}",
               "variant value", nth=0)

    # 3) arm C: the grant block, inserted INSIDE the authority block
    #    (the x48 B authority map slice rides byte-identical).
    if arm == "C" and name not in PROBES:
        i = out.index("\nauthority:")
        j = out.index(TAIL_ANCHOR, i)
        out = out[:j] + GRANTS_C + out[j:]

    # 4) probe knobs: EXACTLY one each, against x49_e_C's own bytes.
    if name == "p_cap":
        out = edit(out,
                   "    - {id: watch_t, agent: rover_b, issuer: uav, "
                   "klass: assignment,",
                   "    - {id: test_t, agent: rover_b, issuer: uav, "
                   "klass: work_action,",
                   "p_cap grant klass", nth=0)
    elif name == "p_exp":
        out = edit(out,
                   "    - {id: clear_n, agent: rover_a, issuer: uav, "
                   "klass: work_action,\n       sites: [crash_n], "
                   "window_s: [0.0, 400.0]}",
                   "    - {id: clear_n, agent: rover_a, issuer: uav, "
                   "klass: work_action,\n       sites: [crash_n], "
                   "window_s: [0.0, 6.0]}",
                   "p_exp clear_n window", nth=0)
    elif name == "p_batt":
        out = edit(out,
                   "    battery_wh: 150.0                       # THE "
                   "VARIANT KNOB:",
                   "    battery_wh: 65.0                        # PROBE "
                   "p_batt: the entry-45 twin pack LEVEL 65.0 against\n"
                   "                                             # the "
                   "DECLARED 80 Wh shove: the delegated gauge belt\n"
                   "                                             # "
                   "refuses it; the ORDER path still buys the joule.",
                   "p_batt rover_a pack", nth=0)

    # ---- parsed guards (the PARSED product is the truth — e45 law).
    doc = yaml.safe_load(out)
    if doc.get("variant") != variant:
        raise SystemExit(f"{name}: parsed variant {doc.get('variant')!r}")
    if doc.get("mission_s") != 400 or doc.get("hello_battery") is not False:
        raise SystemExit(f"{name}: mission_s/hello_battery drifted")
    if [s["name"] for s in doc["sites"]] != ["crash_n", "crash_s", "crash_t"]:
        raise SystemExit(f"{name}: sites drifted from the x47_c stage")
    if doc.get("confirm") != {"lock_secs": 40, "law": "continuous",
                              "need": "two_agents"}:
        raise SystemExit(f"{name}: confirm law drifted (two_agents pair "
                         "law is INVARIANT across arms)")
    if doc.get("instrument") is not True:
        raise SystemExit(f"{name}: instrument must ride true")
    if doc["fleet"]["c2"].get("target_site") != "crash_n":
        raise SystemExit(f"{name}: the ORDER must name crash_n in every "
                         "member (c2's tasking is target-scoped by law)")
    auth = doc.get("authority") or {}
    deleg_map = {"mission_goal": "c2", "assignment": "uav", "route": "agent",
                 "discrimination": "agent", "confirm_accept": "c2",
                 "work_action": "uav"}
    if arm in ("B", "C"):
        rest = {k: v for k, v in auth.items() if k != "agent_grants"}
        if rest != deleg_map:
            raise SystemExit(f"{name}: arm {arm} MUST ride the parent "
                             "control map UNCHANGED")
        if arm == "C" and name not in PROBES and grant_lines(doc) != EXPECTED_GRANTS:
            raise SystemExit(f"{name}: C's agent_grants must be EXACTLY "
                             "the three declared records")
        if arm == "B" and grant_lines(doc):
            raise SystemExit(f"{name}: arm B carries agent_grants — the "
                             "contrast would be dead on arrival")
        if arm == "A" or "policy" in auth:
            raise SystemExit(f"{name}: no policy alias in this arm")
    else:
        if auth != {"policy": "centralized"}:
            raise SystemExit(f"{name}: arm A authority must be the named "
                             "centralized policy")
    if (auth or {}).get("grants"):
        raise SystemExit(f"{name}: tier-level authority grants belong to "
                         "entry 48's D arms — this family isolates "
                         "AGENT-level grants against the same maps")
    if doc["fleet"].get("uav", {}).get("task_policy") is not None:
        raise SystemExit(f"{name}: the coordinator must ride the INLINE "
                         "law in every member")
    for rv in ("rover_a", "rover_b"):
        sp = doc["fleet"][rv]
        if sp.get("roe") != 0:
            raise SystemExit(f"{name}: {rv} roe {sp.get('roe')} != 0 — "
                             "leeway is OFF FAMILY-wide (arm A rides "
                             "x48's A0 bytes: roe 0; the delegation "
                             "arms need roe 0 so a granted row vs arm "
                             "B's zero-grant rows is a pure authority "
                             "contrast; x48 arm C already priced the "
                             "leeway rung)")
        if sp.get("grace_proceed") is not None:
            raise SystemExit(f"{name}: grace_proceed on {rv} — that "
                             "belongs to x48 arm A's ask rung; this "
                             "family rides A0's bytes: no rung, no "
                             "grace (single-variable chain)")
        for dark in ("report_policy", "task_answer_policy",
                     "revoke_on_unseat"):
            if sp.get(dark) is not None:
                raise SystemExit(f"{name}: {rv} carries {dark} — outside "
                                 "this family's declared knob set (the "
                                 "entry-46/47 seams and entry-48's "
                                 "revoke knob stay DARK here)")
    faults = doc.get("faults") or []
    if cond == "n" and faults:
        raise SystemExit(f"{name}: condition n must carry NO faults")
    if cond == "e" and (len(faults) != 1 or faults[0]["at_s"] != 0.0
                        or faults[0]["until_s"] != 100.0):
        raise SystemExit(f"{name}: condition e must ride the parent "
                         "window [0,100) VERBATIM")
    if cond == "l" and (len(faults) != 1 or faults[0]["at_s"] != 100.0
                        or faults[0]["until_s"] != 220.0):
        raise SystemExit(f"{name}: condition l must carry the moved "
                         "window [100,220)")
    packs = {rv: float(doc["fleet"][rv].get("battery_wh", 0))
             for rv in ("rover_a", "rover_b")}
    want_pack = 65.0 if name == "p_batt" else 150.0
    if packs["rover_a"] != want_pack or packs["rover_b"] != 150.0:
        raise SystemExit(f"{name}: packs must be {packs} — only p_batt "
                         "moves rover_a (and ONLY rover_a: the far hand "
                         "stays at the x48 level)")
    return out, variant, doc


def flat(d, pre=""):
    out = {}
    if isinstance(d, list):
        for i, v in enumerate(d):
            if isinstance(v, (dict, list)):
                out.update(flat(v, f"{pre}[{i}]"))
            else:
                out[f"{pre}[{i}]"] = v
    elif isinstance(d, dict):
        for k, v in d.items():
            if isinstance(v, (dict, list)):
                out.update(flat(v, f"{pre}.{k}"))
            else:
                out[f"{pre}.{k}"] = v
    return out


def norm(k):
    """flat() prefixes top-level keys with '.'; declared sets are spelled
    WITHOUT it. The leading-dot family bit FOUR times (e45, e47, e48's
    own builder); normalize or every guard silently misses."""
    return k[1:] if k.startswith(".") else k


def main():
    force = "--force" in sys.argv
    made = {}
    docs = {}
    # ORDER matters: p_* probes are built from x49_e_C's bytes, so C
    # must be on disk BEFORE probes build (this run writes it first).
    names = [f"{c}_{a}" for c in CONDS for a in ARMS] + list(PROBES)
    for name in names:
        want, variant, doc = build(name)
        path = ROOT / "scenarios" / f"x49_{name}.yaml"
        made[name] = want
        docs[name] = flat(doc)
        if path.exists():
            cur = path.read_text()
            if cur == want:
                print(f"  x49_{name}: up to date")
                continue
            if not force:
                raise SystemExit(
                    f"x49_{name}: on-disk file DIFFERS from what this "
                    "builder produces — hand-regeneration is BANNED; "
                    "re-run with --force only if the BUILDER changed")
        path.write_text(want)
        print(f"  wrote scenarios/x49_{name}.yaml")

    # flat VALUE diff report against each member's OWN parent (the
    # cert re-runs exactly this against the ON-DISK files):
    print("\nflat value diffs vs each member's x48 PARENT (parsed, not "
          "comments):")
    allowed = {}
    for name in names:
        if name in PROBES:
            parent_tag, pfile = "x49_e_C", "x49_e_C.yaml"
        else:
            cond, arm = name.split("_")
            pa = "A0" if arm == "A" else ("B" if arm == "C" else arm)
            pn = f"{cond}_{pa}"
            parent_tag, pfile = f"x48_{pn}", f"x48_{pn}.yaml"
        parent_doc = yaml.safe_load(
            (ROOT / "scenarios" / pfile).read_text())
        pf = flat(parent_doc)
        keys = sorted(set(pf) | set(docs[name]))
        changed = {norm(k) for k in keys
                   if pf.get(k, "<A>") != docs[name].get(k, "<A>")}
        print(f"  {parent_tag} vs x49_{name}: {sorted(changed)}")
        allowed[name] = changed

    # the DECLARED sets, re-checked (a diff outside the declared set is
    # a phantom config, refused): (module-level DECLARED — the cert
    # re-proves the SAME sets from disk)
    for name in names:
        # allow any sub-leaf under a declared PREFIX (list growth/shape
        # lands as .[i].field leaves — the PREFIX is what was declared):
        bad = [k for k in sorted(allowed[name])
               if not any(k == d or k.startswith(d + ".") or
                          k.startswith(d + "[")
                          for d in DECLARED[name])]
        if bad:
            raise SystemExit(f"x49_{name}: diff leaves {bad} outside the "
                             "DECLARED edit set — refused")
        missing = [d for d in DECLARED[name]
                   if not any(k == d or k.startswith(d + ".")
                              or k.startswith(d + "[")
                              for k in allowed[name] | {d})]
        if missing:
            raise SystemExit(f"x49_{name}: declared edit {missing} did NOT "
                             "appear — the edit silently vanished (the "
                             "phantom-config family, inverted)")

    # the condition twins: same arm, only fault leaves + variant.
    for arm in ARMS:
        a = docs[f"e_{arm}"]
        for cond in ("l", "n"):
            b = docs[f"{cond}_{arm}"]
            keys = sorted(set(a) | set(b))
            dd = [norm(k) for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
            ok = all(k == "variant" or k.startswith("faults") for k in dd)
            print(f"  x49_e_{arm} vs x49_{cond}_{arm}: {len(dd)} diff(s) "
                  f"{dd} {'OK' if ok else 'REFUSED'}")
            if not ok:
                raise SystemExit(f"condition twin {arm} e/{cond} left the "
                                 "fault block + variant — refused")

    # the ARMS contrast at condition e (the brief's controlled-
    # experiment hygiene: every other leaf is SHARED physics):
    print("\nARM CONTRASTS at condition e (keys that differ; every "
          "other leaf is SHARED physics):")
    for x, y, claim in [("A", "B", "variant + authority block ONLY"),
                        ("B", "C", "variant + the THREE grant records ONLY "
                                  "(map BYTE-IDENTICAL, roe 0 both)")]:
        a, b = docs[f"e_{x}"], docs[f"e_{y}"]
        keys = sorted(set(a) | set(b))
        dd = sorted(norm(k) for k in keys
                    if a.get(k, "<A>") != b.get(k, "<A>"))
        print(f"  {x} vs {y}: {dd}   ({claim})")
        if any(not (k == "variant" or k.startswith("authority"))
               for k in dd):
            raise SystemExit(f"{x}-vs-{y} contrast left the authority "
                             "block — the controlled experiment is dead")
    print("E49_BUILD_OK (12 files; every diff inside the declared set)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
