#!/usr/bin/env python3
"""e48_build — GENERATE the entry-48 authority-comparison family from
the x47_c parent bytes (DESIGN §12.16). The twin law rides verbatim
from entries 45/46/47: every file is the parent's bytes with a
DECLARED, COUNTED edit list; the builder refuses if an anchor appears
an unexpected number of times; tools/e48_cert.py re-proves the flat
VALUE diff of every file against the parent and against the arm-B
anchor of its condition, every run. A hand-typed twin is the
phantom-config family — the reason this tool exists.

THE QUESTION (author brief, entry 48): WHO is authorized to decide
when higher command is unreachable? Three fixed authority
arrangements over ONE matched SAR stage, plus the enforcement arms:

  arm A   CENTRALIZED APPROVAL. authority.py's shipped
          `policy: centralized` map: assignment + work_action seat
          on c2; the UAV may not task, may not grant work (its
          relay/forward laws still run — authority, not ability).
          Rovers at roe 1: a discretionary change rides a QUERY
          UP (the rovers ask), and an unanswered request HOLDS
          (grace_proceed: hold) — the brief's "existing permitted
          fallback" is the shipped hold law, not a new mechanism.
  arm A0  centralized map, rovers roe 0 — the PURE map contrast:
          A0 vs B differs in EXACTLY the authority block; A vs A0
          differs in EXACTLY the request rung (protocol cost of
          asking, same physics expected — measured, not assumed).
  arm B   UAV DELEGATION. The parent's shipped control map UNCHANGED
          (assignment + work_action seat on the UAV) — authority.py
          BOUNDS this delegation by law: exactly the two DELEGABLE
          legs move; mission_goal, confirm_accept and every eye
          never do. B is x47_c's base physics re-named: the cert
          ANCHORS B's condition-e ledgers to the pinned x47_c base
          grid digest (apparatus proof against a committed number).
  arm C   LIMITED ROVER AUTONOMY. Same map as B; rovers roe 2 —
          the shipped leeway ladder's "act on my own beliefs" rung.
          This is the ONLY lawful expression of rover-local authority
          this sim implements: authority.py's unimplemented()
          REFUSES assignment/work_action owned by "agent" (s3's
          never-built stub; the brief's "identify the gap, don't
          fake it"). C widens WHAT A HAND MAY START, never what it
          may ORDER or SHOVEL: the work joule still requires the
          ISSUER to hold work_action at the instant (agent.py), and
          a TASK still outranks a self-chosen chase.
  arms D / D2  EXPLICIT BOUNDED DELEGATION (the enforcement arms).
          Base centralized + ONE scenario-declared grant window
          [0,105) handing assignment+work_action to the UAV
          (authority.py's adaptive form — a TIME window named in
          the yaml; the comms law forbids a comms TRIGGER, and none
          exists). The window EXPIRES mid-deployment, inside the
          declared e-condition outage: a hand already walking on
          the delegated tier's work_ok TASK must be re-authorized
          by the tier NOW SEATED before any joule (rule of primacy,
          DESIGN §12.7 option (a)). D2 arms the entry-17 REVOKE law
          (revoke_on_unseat): the hand itself releases the
          now-unauthorizable assignment instead of walking on it.

CONDITIONS (the comms axis, brief §4): every arm runs under
  e — the x47 uplink cut [0,100) VERBATIM (the ORDER starves the
      delegated tier; store-and-forward measured at 100.517),
  l — the cut MOVED to [100.0,220.0): both tiers are informed at
      the start; the outage lands over the work/confirm chain
      instead of the tasking chain,
  n — NO FAULT (the brief's no-outage counterpart: authority
      effects separate from comms effects).
Nothing else varies across the family: world, boxes, sites,
spawns, radios, cameras, draws, packs, confirm law (two_agents /
40 s continuous), instrument, zero-RNG — all parent bytes. The
entry-47 report/answer seams stay DARK (no report_policy, no
task_answer_policy, no uav task_policy anywhere — the parser
guard refuses one; one decision layer at a time).

GRID: 6 arms x 3 conditions = 18 cells, run TWICE (run-2 = the
digest-identity apparatus proof, NOT an independent sample).

WHAT DID NOT MOVE vs x47_c: every src law; the stage; the
mandatory ORDER/TASK/ANSWER/CONFIRM/HELLO chain; the confirm
pair law; the fault MECHANISM (only its declared window changes,
per condition); energy (packs 150/150 — the cert asserts no
shutdown: a death here is apparatus drift, not a result).
usage: python3 -I tools/e48_build.py [--force]
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PARENT = ROOT / "scenarios" / "x47_c.yaml"

CONDS = ("e", "l", "n")
ARMS = ("A", "A0", "B", "C", "D", "D2")

# ---------------------------------------------------------------- blocks
AUTH_CENTRALIZED = """\
authority:                                  # ARM A/A0: C2 decides
  policy: centralized                       # assignment + work_action
                                             # (authority.py's shipped
                                             # centralized map: the UAV
                                             # holds NO tasking seat;
                                             # its relay/forward laws
                                             # still run. c2's rule-4
                                             # tasking law scopes C2's
                                             # own sends to the site
                                             # its ORDER NAMED —
                                             # c2.py; a site c2 never
                                             # ordered work on is a
                                             # site c2 cannot lawfully
                                             # send anyone to.)
"""

AUTH_ADAPTIVE = """\
authority:                                  # ARMS D/D2: EXPLICIT
  policy: adaptive                          # BOUNDED DELEGATION.
  base: centralized                         # C2 keeps the seat EXCEPT
  grants:                                   # inside ONE scenario-
    - name: declared_bounded_delegation     # declared time window
      window_s: [0.0, 105.0]                # [0,105) — named BEFORE
      grant: {assignment: uav, work_action: uav}   # the run (the comms
                                             # law: a window, NEVER a
                                             # comms trigger). The
                                             # window spans the tasking
                                             # act (uav dispatches at
                                             # 102 under condition e)
                                             # and EXPIRES mid-
                                             # deployment: the tier
                                             # seated at the joule
                                             # rules (DESIGN §12.7
                                             # option (a)); D2 adds
                                             # the entry-17 revoke law.
"""

ROE0 = "    roe: 0"
ROE_A = ("    roe: 1                              # ARM A rung: request "
         "authorization for\n                                             "
         "# a discretionary change (shipped\n"
         "    grace_proceed: hold                # leeway ladder rung 1); "
         "an unanswered\n                                             # "
         "request HOLDS (the fallback law)")
ROE_C = ("    roe: 2                              # ARM C rung: act on "
         "the hand's OWN\n                                             # "
         "beliefs (shipped leeway ladder rung 2;\n"
         "                                             # the map is "
         "UNCHANGED — a work joule\n"
         "                                             # still requires "
         "the seated issuer)")
ROE_D2 = ("    roe: 0\n"
          "    revoke_on_unseat: true             # ARM D2: the entry-17 "
          "REVOKE law —\n"
          "                                             # a held work_ok "
          "TASK whose issuer\n"
          "                                             # no longer holds "
          "work_action is RELEASED")

FAULTS_E = """\
faults:
  - {kind: uplink_cut, pair: [c2, uav], at_s: 0.0, until_s: 100.0}
    # CONDITION e — the x47_c parent window VERBATIM. c2 issues its
    # ONE ORDER at t=10; the cut queues it and it FLUSHES at
    # ~100.517 (measured x47/x46 rows). The delegated tier (arms
    # B/C) is STARVED for 80 s; the centralized tier (arms A/A0)
    # never depends on this link for its own fixes — rover HELLOs
    # reach c2 DIRECTLY (rover_b 200.6 m — inside BOTH radios).
    # Beacon drops and store-and-forward law unchanged (comms.py).

"""

FAULTS_L = """\
faults:
  - {kind: uplink_cut, pair: [c2, uav], at_s: 100.0, until_s: 220.0}
    # CONDITION l — the SAME mechanism, window MOVED (the brief's
    # matched-event-timing axis): at the start BOTH tiers are
    # informed (ORDER lands ~10.5; the uav dispatches from ~12);
    # the outage lands over the walk/work/confirm chain instead of
    # the tasking chain. CONFIRM reports (mandatory, never gated)
    # QUEUE — and the MEASURED flush is NOT at the window's end:
    # by t=220 the relay has hopped on to crash_s, 837 m from c2
    # (OUTSIDE its 450 m horizon — tools/e48_scan.py claim 7), so
    # the queue rides the AIRCRAFT: six queued uav->c2 REPORTs
    # (sent 152-234) flush only when the uav re-enters c2's radio
    # horizon at t~263.2 mid-hop (measured: 450.8 -> 449.5 m),
    # serializing 263.3-263.6, and the goal LATCH — which only c2
    # may stamp (confirm_accept: c2, the one class NO arm moves) —
    # lands on the next c2 cycle at 270.0. A late-window cut costs
    # its delay through RELAY GEOMETRY, not the fault calendar.

"""

FAULTS_N = """\
faults: []
    # CONDITION n — NO OUTAGE (the brief's no-outage counterpart):
    # every authority arm runs on a healthy [c2,uav] link. Any
    # arm-to-arm gap that survives condition n is an AUTHORITY
    # effect, not a comms effect; gaps that vanish here are comms
    # effects the arrangement happens to be exposed to.

"""

FAULT_ANCHOR_START = "faults:\n"
FAULT_ANCHOR_END = "\nauthority:"
AUTH_ANCHOR_START = "authority:"
TAIL_ANCHOR = "\nconfirm:"

HEADER = """\
# x48_{name} — ENTRY 48 STAGE (DESIGN §12.16): WHO MAY DECIDE when
# higher command is unreachable — authority arms on the x47_c SAR
# stage. Built by tools/e48_build.py from x47_c.yaml bytes with the
# EXACT declared edit list; tools/e48_cert.py re-proves the flat
# VALUE diff every run (comments and rc never proved anything).
#
# ARM {arm}: {arm_txt}
# CONDITION {cond}: {cond_txt}
#
# MATCHED BY CONSTRUCTION (brief §4): physics, sensors, capabilities,
# initial information and comms conditions are PARENT bytes; ONLY the
# declared authority/leeway knobs above differ across arms, ONLY the
# fault window differs across conditions. The simulator enforces the
# map independently of any policy: uav.py/c2.py consult ctx.holds at
# every tasking act, agent.py re-checks the ISSUER's seat at the work
# joule, and check.py's AUTHORITY gate re-scores every task/answer/
# revoke row against the map FROM THE DUMP (a relabeled row fails).
# The report seam (entry 46) and the answer seam stay DARK; the
# coordinator is the INLINE shipped law everywhere (the parser guard
# refuses a seam knob in this family).
#
# EXPECTED DYNAMICS (MEASURED, never asserted — the cert and tables
# own every number): condition e starves the delegated tier's ORDER
# to ~100.5 (arms B/C dispatch at 102); the centralized tier (A/A0)
# lives on DIRECT rover HELLOs and tasks at t=10 — but ONLY toward
# the site its ORDER named, and it never learns crash_t lawfully
# actionable: rule-4 tasking is target-scoped (c2.py). Arm C's roe-2
# hand walks toward the hangar site on its own eye — and the hangar
# law that made it the only witness also kills its radio under the
# roof (scan-measured; the same planted box entry 47 certified).
# D/D2 hand the seat BACK to c2 at t=105 mid-deployment; D2's hand
# releases the dead delegation itself (revoke_task rows).
#
# WHAT DID NOT MOVE (vs x47_c beyond the declared edits): every law,
# the world/boxes, all three sites, spawns/radios/cameras/draws/packs,
# confirm (two_agents, 40 s continuous), staleness cadences, energy
# stance (zero shutdowns certified — a death is apparatus drift),
# zero-RNG, instrument: true.
{body}"""

ARM_TXT = {
    "A": ("centralized approval — policy: centralized map; rovers roe 1 "
          "(REQUEST permission, unanswered -> HOLD). Discretionary "
          "changes need c2; c2 answers over the air (answer_yes/no = "
          "the gate-scored grant act)."),
    "A0": ("centralized approval, NO requests — the same map; rovers "
           "roe 0 (obey orders, else hold). The PURE authority-map "
           "contrast against arm B: exactly one block differs."),
    "B": ("UAV delegation — the parent's shipped control map UNCHANGED "
          "(assignment+work_action seated on the UAV; the bound is "
          "LAW: mission_goal/confirm_accept/eyes never delegate). "
          "Rovers roe 0. B's condition-e ledgers == the PINNED x47_c "
          "base row (cert cross-checks the digest against the "
          "entry-47 grid)."),
    "C": ("limited rover autonomy — SAME map as B; rovers roe 2 (act "
          "on the hand's own beliefs — the shipped leeway ladder's "
          "top rung; the widest rover authority this sim LAWFULLY "
          "implements: authority.py REFUSES assignment/work_action "
          "owned by 'agent' — s3's gap, documented, unfaked). A TASK "
          "still outranks a self-chase; the work joule still needs "
          "the seated issuer."),
    "D": ("explicit bounded delegation — base centralized + ONE "
          "scenario-declared grant window [0,105) handing "
          "assignment+work_action to the UAV, expiring MID-OUTAGE "
          "under condition e. The tier seated at the joule rules "
          "(rule of primacy, DESIGN §12.7(a)); whoever re-tasks, "
          "the SIMULATOR re-prices the joule."),
    "D2": ("the same window as D, PLUS the entry-17 REVOKE law "
           "(revoke_on_unseat): a hand holding a work_ok TASK whose "
           "issuer lost the seat RELEASES the assignment instead of "
           "walking on dead authority."),
}
COND_TXT = {
    "e": ("uplink cut [c2,uav] [0,100) — the x47_c parent window "
          "VERBATIM; the delegated tier's ORDER starves to ~100.5."),
    "l": ("uplink cut moved to [100.0,220.0) — both tiers informed at "
          "the start; the outage lands over the work/confirm chain."),
    "n": ("NO fault — the no-outage counterpart separating authority "
          "effects from comms effects."),
}


def edit(out, old, new, what, nth=0):
    hits = [m.start() for m in re.finditer(re.escape(old), out)]
    if len(hits) <= nth:
        raise SystemExit(f"anchor {old[:60]!r} found {len(hits)}x, need "
                         f"#{nth} ({what}) — the PARENT moved; refusing "
                         "to paste")
    s = hits[nth]
    return out[:s] + new + out[s + len(old):]


def edit_all(out, old, new, what, want=2):
    """replace EVERY occurrence (count-guarded). Needed where the
    replacement would re-contain the anchor (D2 keeps `roe: 0` and
    the next edit would hit the same line twice — an anchor that
    survives its own replacement is a silent double-paste waiting
    to happen, so both D2 rovers are written in ONE counted pass)."""
    hits = [m.start() for m in re.finditer(re.escape(old), out)]
    if len(hits) != want:
        raise SystemExit(f"anchor {old[:60]!r} found {len(hits)}x, want "
                         f"exactly {want} ({what})")
    for s in reversed(hits):
        out = out[:s] + new + out[s + len(old):]
    return out


def slice_replace(out, start_a, end_a, new, what):
    """replace [start_a .. end_a) with new (both anchors counted)."""
    if out.count(start_a) != 1 or out.count(end_a) != 1:
        raise SystemExit(f"slice anchors wrong ({what}): "
                         f"{start_a[:20]!r}x{out.count(start_a)} "
                         f"{end_a[:20]!r}x{out.count(end_a)}")
    i = out.index(start_a)
    j = out.index(end_a, i)
    return out[:i] + new + out[j:]


def build(cond, arm):
    out = PARENT.read_text()
    name = f"{cond}_{arm}"
    variant = f"e48_{name}"

    # 1) fault block: per condition (slice between unique anchors).
    fault_new = {"e": FAULTS_E, "l": FAULTS_L, "n": FAULTS_N}[cond]
    out = slice_replace(out, FAULT_ANCHOR_START, FAULT_ANCHOR_END,
                        fault_new, f"faults ({cond})")

    # 2) authority block: A/A0 centralized; D/D2 adaptive; B/C parent.
    if arm in ("A", "A0"):
        out = slice_replace(out, AUTH_ANCHOR_START, TAIL_ANCHOR,
                            AUTH_CENTRALIZED, f"authority ({arm})")
    elif arm in ("D", "D2"):
        out = slice_replace(out, AUTH_ANCHOR_START, TAIL_ANCHOR,
                            AUTH_ADAPTIVE, f"authority ({arm})")

    # 3) roe ladder (the two rover blocks; roe: 0 occurs on rovers ONLY):
    if arm == "A":
        out = edit(out, ROE0, ROE_A, "rover_a roe rung", nth=0)
        out = edit(out, ROE0, ROE_A, "rover_b roe rung", nth=0)
    elif arm == "C":
        out = edit(out, ROE0, ROE_C, "rover_a roe rung", nth=0)
        out = edit(out, ROE0, ROE_C, "rover_b roe rung", nth=0)
    elif arm == "D2":
        out = edit_all(out, ROE0, ROE_D2, "rover revoke knobs", want=2)

    # 4) variant + header swap (parent body rides under the new header):
    out = edit(out, "variant: e47_c", f"variant: {variant}",
               "variant value", nth=0)
    i = out.index("scenario:")
    hdr = (HEADER.replace("{name}", name).replace("{arm}", arm)
           .replace("{arm_txt}", ARM_TXT[arm]).replace("{cond}", cond)
           .replace("{cond_txt}", COND_TXT[cond]).replace(
               "{body}", ""))
    out = hdr + out[i:]

    # ---- parsed guards: the PARSED product is the truth (e45 law).
    doc = yaml.safe_load(out)
    if doc.get("variant") != variant:
        raise SystemExit(f"{name}: parsed variant {doc.get('variant')!r}")
    if doc.get("mission_s") != 400 or doc.get("hello_battery") is not False:
        raise SystemExit(f"{name}: mission_s/hello_battery drifted")
    if [s["name"] for s in doc["sites"]] != ["crash_n", "crash_s",
                                             "crash_t"]:
        raise SystemExit(f"{name}: sites drifted from the x47_c stage")
    auth = doc.get("authority")
    if arm in ("B", "C"):
        if auth != {"mission_goal": "c2", "assignment": "uav",
                    "route": "agent", "discrimination": "agent",
                    "confirm_accept": "c2", "work_action": "uav"}:
            raise SystemExit(f"{name}: arm {arm} MUST ride the parent "
                             "control map UNCHANGED")
    elif arm in ("A", "A0"):
        if auth != {"policy": "centralized"}:
            raise SystemExit(f"{name}: arm {arm} authority must be the "
                             "named centralized policy")
    else:
        if (auth or {}).get("policy") != "adaptive" \
                or (auth or {}).get("base") != "centralized":
            raise SystemExit(f"{name}: arm {arm} must be adaptive over a "
                             "centralized base")
        g = (auth or {}).get("grants")
        if g != [{"name": "declared_bounded_delegation",
                  "window_s": [0.0, 105.0],
                  "grant": {"assignment": "uav", "work_action": "uav"}}]:
            raise SystemExit(f"{name}: D-grant must be EXACTLY the "
                             "declared [0,105) bounded delegation")
    want_roe = {"A": 1, "A0": 0, "B": 0, "C": 2, "D": 0, "D2": 0}[arm]
    for rv in ("rover_a", "rover_b"):
        sp = doc["fleet"][rv]
        if sp.get("roe") != want_roe:
            raise SystemExit(f"{name}: {rv} roe {sp.get('roe')} != "
                             f"{want_roe} (arm {arm})")
        if arm == "A" and sp.get("grace_proceed") != "hold":
            raise SystemExit(f"{name}: {rv} arm A must carry the "
                             "grace_proceed: hold fallback")
        if arm != "A" and "grace_proceed" in sp:
            raise SystemExit(f"{name}: {rv}: grace_proceed outside arm A")
        if sp.get("revoke_on_unseat", False) != (arm == "D2"):
            raise SystemExit(f"{name}: {rv} revoke knob must exist iff "
                             "arm D2")
        for dark in ("report_policy", "task_answer_policy"):
            if sp.get(dark) is not None:
                raise SystemExit(f"{name}: {rv} carries {dark} — the "
                                 "isolation law forbids it (the entry-46 "
                                 "seams stay DARK in entry 48)")
    if doc["fleet"]["uav"].get("task_policy") is not None:
        raise SystemExit(f"{name}: the coordinator must ride the INLINE "
                         "law in every member")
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
    if doc.get("confirm") != {"lock_secs": 40, "law": "continuous",
                              "need": "two_agents"}:
        raise SystemExit(f"{name}: confirm law drifted (two_agents pair "
                         "law is INVARIANT across arms)")
    if doc.get("instrument") is not True:
        raise SystemExit(f"{name}: instrument must ride true")
    if doc["fleet"]["c2"].get("target_site") != "crash_n":
        raise SystemExit(f"{name}: the ORDER must name crash_n in every "
                         "member (c2's tasking is target-scoped by law)")
    return out, variant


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


def main():
    force = "--force" in sys.argv
    parent_doc = yaml.safe_load(PARENT.read_text())
    pf = flat(parent_doc)
    made = {}
    for cond in CONDS:
        for arm in ARMS:
            name = f"{cond}_{arm}"
            want, variant = build(cond, arm)
            path = ROOT / "scenarios" / f"x48_{name}.yaml"
            made[name] = want
            if path.exists():
                cur = path.read_text()
                if cur == want:
                    print(f"  x48_{name}: up to date")
                    continue
                if not force:
                    raise SystemExit(
                        f"x48_{name}: on-disk file DIFFERS from what "
                        "this builder produces — hand-regeneration is "
                        "BANNED; re-run with --force only if the "
                        "BUILDER changed")
            path.write_text(want)
            print(f"  wrote scenarios/x48_{name}.yaml")

    # flat diff report (the cert re-runs this against the ON-DISK files):
    print("\nflat value diffs vs the PARENT x47_c (parsed, not "
          "comments):")
    docs = {n: flat(yaml.safe_load(t)) for n, t in made.items()}
    allowed = {
        "e_B": {"variant"},
        "l_B": {"variant", "faults[0].at_s", "faults[0].until_s"},
        "n_B": {"variant", "faults[0].kind", "faults[0].pair[0]",
                "faults[0].pair[1]", "faults[0].at_s",
                "faults[0].until_s"},
        "e_A": {"variant", "fleet.rover_a.roe", "fleet.rover_b.roe",
                "fleet.rover_a.grace_proceed",
                "fleet.rover_b.grace_proceed",
                ".authority.mission_goal", ".authority.assignment",
                ".authority.route", ".authority.discrimination",
                ".authority.confirm_accept", ".authority.work_action",
                ".authority.policy"},
        "e_A0": {"variant", ".authority.mission_goal",
                 ".authority.assignment", ".authority.route",
                 ".authority.discrimination", ".authority.confirm_accept",
                 ".authority.work_action", ".authority.policy"},
        "e_C": {"variant", "fleet.rover_a.roe", "fleet.rover_b.roe"},
        "e_D": {"variant", ".authority.mission_goal",
                ".authority.assignment", ".authority.route",
                ".authority.discrimination", ".authority.confirm_accept",
                ".authority.work_action", ".authority.policy",
                ".authority.base", ".authority.grants[0].name",
                ".authority.grants[0].window_s[0]",
                ".authority.grants[0].window_s[1]",
                ".authority.grants[0].grant.assignment",
                ".authority.grants[0].grant.work_action"},
        "e_D2": {"variant", "fleet.rover_a.revoke_on_unseat",
                 "fleet.rover_b.revoke_on_unseat",
                 ".authority.mission_goal", ".authority.assignment",
                 ".authority.route", ".authority.discrimination",
                 ".authority.confirm_accept", ".authority.work_action",
                 ".authority.policy", ".authority.base",
                 ".authority.grants[0].name",
                 ".authority.grants[0].window_s[0]",
                 ".authority.grants[0].window_s[1]",
                 ".authority.grants[0].grant.assignment",
                 ".authority.grants[0].grant.work_action"},
    }
    for cond in CONDS:
        for arm in ARMS:
            n = f"{cond}_{arm}"
            keys = sorted(set(pf) | set(docs[n]))
            dd = [f"{k}: {pf.get(k, '<absent>')!r}->{docs[n].get(k, '<absent>')!r}"
                  for k in keys if pf.get(k, "<A>") != docs[n].get(k, "<A>")]
            # the condition layer is uniform: everything outside the
            # fault block must equal the SAME-ARM diff at condition e.
            print(f"  x47_c vs x48_{n}: {len(dd)} value diff(s)")
            for x in dd:
                print(f"      {x}")
        # condition twins: same arm, different conditions -> fault
        # leaves + variant ONLY.
        for arm in ARMS:
            a = docs[f"e_{arm}"]
            for cond in ("l", "n"):
                b = docs[f"{cond}_{arm}"]
                keys = sorted(set(a) | set(b))
                # the leading-dot family (e45/e47 lesson): flat()
                # prefixes top-level keys with "."; declared sets are
                # spelled WITHOUT it — normalize before comparing or
                # every guard silently misses.
                dd = [k[1:] if k.startswith(".") else k for k in keys
                      if a.get(k, "<A>") != b.get(k, "<A>")]
                ok = all(k == "variant" or k.startswith("faults")
                         for k in dd)
                print(f"  x48_e_{arm} vs x48_{cond}_{arm}: {len(dd)} "
                      f"diff(s) {dd} {'OK' if ok else 'REFUSED'}")
                if not ok:
                    raise SystemExit(f"condition twin {arm} e/{cond} left "
                                     "the fault block + variant — refused")
    # arm contrasts at condition e (the pairwise hygiene the brief asks):
    print("\nARM CONTRASTS at condition e (keys that differ; every "
          "other leaf is SHARED physics):")
    pairs = [("B", "A0", "variant + authority block ONLY"),
             ("A0", "A", "variant + roe + grace_proceed ONLY"),
             ("B", "C", "variant + roe ONLY (map IDENTICAL)"),
             ("B", "D", "variant + authority block ONLY (window vs map)"),
             ("D", "D2", "variant + revoke knob ONLY"),
             ("A", "D", "variant + authority form + roe rung")]
    for x, y, claim in pairs:
        a, b = docs[f"e_{x}"], docs[f"e_{y}"]
        keys = sorted(set(a) | set(b))
        dd = [k for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
        print(f"  {x} vs {y}: {dd}   ({claim})")
    # arm-vs-parent allowed-set check (the cert re-runs this):
    for cond in CONDS:
        for arm in ARMS:
            n = f"{cond}_{arm}"
            keys = sorted(set(pf) | set(docs[n]))
            changed = {(k[1:] if k.startswith(".") else k)
                       for k in keys
                       if pf.get(k, "<A>") != docs[n].get(k, "<A>")}
            alw = {(k[1:] if k.startswith(".") else k)
                   for k in allowed[f"e_{arm}"]} | {k for k in changed
                                              if k == "variant"
                                              or k.startswith("faults")}
            if not changed <= alw:
                raise SystemExit(f"x48_{n}: diff {sorted(changed - alw)} "
                                 "outside the DECLARED edit set — refused")
    print("E48_BUILD_OK (18 files; every diff inside the declared set)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
