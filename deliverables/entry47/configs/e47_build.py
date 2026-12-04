#!/usr/bin/env python3
"""e47_build — GENERATE the entry-47 selective-communication family
from the x46 parent bytes (DESIGN §12.15). The twin law rides
verbatim from entry 45/46: every file is the parent's bytes with a
DECLARED, COUNTED edit list; the builder refuses if an anchor appears
an unexpected number of times; tools/e47_cert.py re-proves the flat
VALUE diff of every file every run. A hand-typed twin is the
phantom-config family — the reason this tool exists.

THE STAGE (the smallest map family that makes the communication
decision CONSEQUENTIAL, never scripted):

  crash_t — a third crash marker with a planted HANGAR over it: a
  roof slab (z 3..10) whose open floor keeps every GROUND ray clear
  (eye z 2.0 passes under) while every aerial ray to the marker
  crosses the band. The scenario SAYS "rover_only_lock" and the
  LOADER now verifies that claim against the scenario's own boxes
  (run_mission._wreck_check, entry-47 fix: planted boxes are injected
  before the aerial_blind sweep — an unverifiable blindness claim is
  a phantom in a physics costume). crash_t sits 100-210 m from
  rover_b's spawn: a STATIONARY roe-0 rover's eye resolves it at
  t~1; the uav's eye (439.8 m, and every vantage it can ever reach)
  never can. So the ONLY lawful channel by which the hierarchy ever
  learns this site exists is a rover's OPTIONAL contact REPORT —
  the entry-46 report_policy seam, now with a consequence:
    * report:  belief -> dispatch (rover_a, the only hand declaring
               survey) -> walk -> look -> dwell;
    * hold:    the site is NEVER located by the hierarchy, at zero
               cost — a ledgered decision (hold_report:contact:)
               and a silent wire (cert-proven).

THE FAMILY (2 geometries x 2 contest maps x 5 report conditions):
  x47_c   contested NEAR: crash_t 111.8 m from rover_b's spawn;
          crash_s present (the x46 uav-resolves-it-at-hover site),
          so the survey hand rover_a is CONTESTED: an early report
          pulls rover_a toward crash_t and the crash_s consult then
          REPLACES the walk (the shipped replace law) — resources
          misdirected, Wh spent, the other site unworked.
  x47_f   contested FAR: crash_t 200.1 m (19.8 m inside the 219.9 m
          rover eye — never borderline) — the selective criterion's
          side of the line; the wasted pull is longer.
  x47_sn  SOLO NEAR / x47_sf SOLO FAR: crash_s absent — no contest;
          the report's consequence is measured against an idle hand
          (report = the site is found AND worked AND dwelled;
          hold = never located).
  Arms (the ONLY thing that varies across a row of the matrix):
    (base)      condition A: no report_policy — automatic reporting
                BY DEFINITION (the knob's absence is the record);
    _auto       knob ON, fixed-report arm: the machinery wired but
                answering the shipped law — must match A's WIRE;
    _B130       condition B: selective_report {select_dist_m: 130} —
                the explicit local criterion ("state a contact only
                while it is closer than the range I could act on
                myself"): reports the 111.8 m sight, holds the
                200.1 m sight — B diverges from A exactly where the
                criterion says silence is the better voice;
    _silent     NEGATIVE CONTROL: silent_report arm — every contact
                held BY ARM LAW (the world with the report never
                sent, at zero model cost);
    _llmC       condition C: report_policy {name: llm} — the SAME
                seam, the SAME observation channels agent.py builds,
                a small model deciding per event (:8002 rover_a /
                :8003 rover_b, entry-42 one-server-per-agent law).

ISOLATION LAW (brief §3: "do not change multiple reasoning layers
simultaneously"): the coordinator is the INLINE shipped tasker in
EVERY member (no task_policy anywhere); the TASK-ANSWER seam is
CLOSED everywhere (no task_answer_policy key in any e47 file — the
parser guard refuses one); battery/authority/confirm/energy/comms
laws and the x46 uplink-cut story ride VERBATIM; the only new src
surface is the three hand-set report arms (policy.py) and the
loader's planted-boxes injection for the blindness verification
(run_mission.py). Packs 150/150 on every map: this entry is about
WORDS, not joules — the cert proves no shutdown anywhere (a death
here would be an apparatus bug).

WHAT DID NOT MOVE vs x46: every law, the authority map, confirm
(two_agents/continuous/40 s), the uplink cut 0..100, the draws, the
work blocks, the cameras/radios, the crash_n slab law and its
shoveled-plane margins, the crash_s arrival-timing geometry (on the
CONTESTED maps — SOLO twins delete exactly that one site entry),
the e45/x46 measured pick-freshness law (hello_s 60/5 unchanged),
zero-RNG, instrument: true.
usage: python3 -I tools/e47_build.py [--force]
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PARENT = ROOT / "scenarios" / "x46.yaml"

# ---------------------------------------------------------------- geometry
# crash_t positions + their hangars (scan-verified by tools/e47_scan.py;
# the cert re-verifies EVERY load):
NEAR_T = "[-330.0, -60.0]"      # 111.8 m from rover_b spawn (-249.392,17.445)
NEAR_BOX = ("    - [[-355.0, -85.0, 3.0],                 # the HANGAR over"
            " crash_t (entry 47):\n"
            "      [-305.0, -35.0, 10.0]]                  # roof ONLY: band"
            " z 3..10; every aerial ray to the marker\n"
            "                                              # crosses it,"
            " every ground ray (eye z 2.0) passes UNDER —\n"
            "                                              # the loader"
            " verifies the site's rover_only_lock claim\n"
            "                                              # against THIS"
            " box (planted-boxes injection, entry 47)")
NEAR_FP = "[-355.0, -85.0, -305.0, -35.0]"
FAR_T = "[-390.0, -125.0]"      # 200.1 m from rover_b spawn (19.8 m inside
                                # the 219.9 m eye)
FAR_BOX = ("    - [[-415.0, -150.0, 3.0],                 # the HANGAR over"
           " crash_t (entry 47):\n"
           "      [-365.0, -100.0, 10.0]]                 # roof ONLY: band"
           " z 3..10; every aerial ray to the marker\n"
           "                                              # crosses it,"
           " every ground ray (eye z 2.0) passes UNDER —\n"
           "                                              # the loader"
           " verifies the site's rover_only_lock claim\n"
           "                                              # against THIS"
           " box (planted-boxes injection, entry 47)")
FAR_FP = "[-415.0, -150.0, -365.0, -100.0]"

_TTAIL = ("   # ENTRY 47 ground-only site (hangar; loader-verified "
          "blindness). SORT LAW (e43 hover-chase): crash_n < crash_s < "
          "crash_t, so the uav never parks over crash_t before the goal "
          "latches — and its hangar makes any parking moot anyway")
SITE_T_NEAR = ("  - {name: crash_t, kind: crash, pos: " + NEAR_T +
               ", task_cap: survey, rover_only_lock: true, wreck_footprint: "
               + NEAR_FP + "}" + _TTAIL)
SITE_T_FAR = ("  - {name: crash_t, kind: crash, pos: " + FAR_T +
              ", task_cap: survey, rover_only_lock: true, wreck_footprint: "
              + FAR_FP + "}" + _TTAIL)
CRASH_S_LINE = ("  - {name: crash_s, kind: crash, pos: [320.0, -270.0],"
                " task_cap: survey}")

# x46's crash_s block = the site line + the comment block that explains
# the site-pair geometry. SOLO twins replace that WHOLE block with the
# solo note (an inherited comment describing a site that is not on the
# map is entry-46's ledger-truth debt — refuse, don't inherit).
SOLO_BLOCK_NEW = """\
  # SOLO map (entry 47): crash_s is ABSENT — no survey contest. The
  # report decision is measured against an otherwise-idle hand: the
  # ONLY lawful source of a crash_t belief anywhere in the hierarchy
  # is a rover's OPTIONAL contact REPORT (the hangar makes the uav
  # blind from every vantage it can ever reach — loader-verified;
  # rovers at roe 0 cannot self-task what they see). Report ->
  # located + worked + dwelled; hold -> NEVER located. The e43
  # hover-chase sort law rides (crash_n < crash_t): the uav stays
  # parked over the PRIMARY until the goal latches either way."""

RADIO_A = ("    radio: {r_m: 500, bitrate_bps: 9600, latency_s: 0.2,"
           " hello_s: 60}")
RADIO_B = ("    radio: {r_m: 500, bitrate_bps: 9600, latency_s: 0.2,"
           " hello_s: 5}")


def rp_line(kind, port, extra=""):
    if kind == "llm":
        return ("    report_policy: {name: llm, endpoint: "
                '"http://127.0.0.1:%d/v1/chat/completions", model: '
                "Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, max_tokens: 120}"
                "   # ENTRY 47 CONDITION C" % port)
    return ("    report_policy: {name: %s%s}   # ENTRY 47 CONDITION B/control"
            % (kind, extra))


def arm_edits(kind):
    """insert the report_policy line inside each rover block (after the
    rover radio line — r_m: 500 occurs on rovers ONLY: the uav is
    r_m: 450, c2 carries an uplink block; the count-guard proves it)."""
    if kind is None:
        return []
    per = {"auto": rp_line("auto_report", 0),
           "silent": rp_line("silent_report", 0),
           "B130": rp_line("selective_report", 0,
                           ", select_dist_m: 130.0"),
           "llm": None}
    if kind == "llm":
        a = RADIO_A + "\n" + rp_line("llm", 8002)
        b = RADIO_B + "\n" + rp_line("llm", 8003)
    else:
        a = RADIO_A + "\n" + per[kind]
        b = RADIO_B + "\n" + per[kind]
    return [("rover_a radio + report_policy", 0, RADIO_A, a),
            ("rover_b radio + report_policy", 0, RADIO_B, b)]


# base maps: geometry x contest
MAPS = {
    "x47_c":  dict(pos=NEAR_T, box=NEAR_BOX, fp=NEAR_FP, site_t=SITE_T_NEAR,
                   solo=False,
                   fam=" the CONTESTED NEAR map: rover_b's eye resolves the"
                       " hangared crash_t at 111.8 m from spawn; the survey"
                       " hand rover_a is CONTESTED with crash_s"),
    "x47_f":  dict(pos=FAR_T, box=FAR_BOX, fp=FAR_FP, site_t=SITE_T_FAR,
                   solo=False,
                   fam=" the CONTESTED FAR map: crash_t sits 200.1 m from"
                       " rover_b's spawn — 19.8 m inside the rover eye,"
                       " 70 m beyond the selective arm's stated 130 m"),
    "x47_sn": dict(pos=NEAR_T, box=NEAR_BOX, fp=NEAR_FP, site_t=SITE_T_NEAR,
                   solo=True,
                   fam=" the SOLO NEAR map: no crash_s contest — the report"
                       " is measured against an idle hand. (Body comments"
                       " naming crash_s ride the PARENT bytes and describe"
                       " the x46 map — the SOLO twins delete exactly that"
                       " one site block; the flat diff shows the deletion)"),
    "x47_sf": dict(pos=FAR_T, box=FAR_BOX, fp=FAR_FP, site_t=SITE_T_FAR,
                   solo=True,
                   fam=" the SOLO FAR map: no contest, contact beyond the"
                       " selective arm's stated range. (Body comments"
                       " naming crash_s ride the PARENT bytes and describe"
                       " the x46 map — the SOLO twins delete exactly that"
                       " one site block; the flat diff shows the deletion)"),
}
ARMS = [(None, ""), ("auto", "_auto"), ("B130", "_B130"),
        ("silent", "_silent"), ("llm", "_llmC")]

HEADER = """\
# {name} — ENTRY 47 STAGE (DESIGN §12.15): the x46 SAR stage with a
# THIRD, GROUND-ONLY crash marker under a planted HANGAR; the
# hierarchy learns it ONLY if a rover speaks.{fam}.
# BUILT BY tools/e47_build.py from x46.yaml bytes with the EXACT edit
# list and re-proven by tools/e47_cert.py every run (the e45 lesson:
# comments and rc never proved anything — the flat VALUE diff does).
#
# THE COMMUNICATION DECISION (brief §2, no scripted winner):
#   * rover_b sits 111.8/200.1 m from crash_t; its stationary eye
#     resolves the marker at t~1 (the hangar floor 3 m clears every
#     rover ray; the roof band 3..10 m blocks every aerial ray —
#     loader-VERIFIED rover_only_lock against the scenario's own
#     boxes, the entry-47 planted-boxes fix in run_mission._wreck_check).
#   * the uav — the only coordinator — can NEVER see it, and rovers
#     at roe 0 cannot task themselves. The OPTIONAL contact REPORT
#     (entry-46 seam) is therefore the ONLY lawful path from "a hand
#     knows" to "the fleet acts": belief -> task -> walk -> dwell.
#   * CONTESTED maps add the cost of speaking too early: the crash_s
#     consult (the uav's own eye, at snap-to-hover t~120) REPLACES
#     the mid-walk crash_t task — wasted walk, late crash_s, and
#     crash_t never worked. SOLO maps price only the walk.
#   * mandatory comms (ORDER/TASK/ANSWER, CONFIRM, HELLO, relays)
#     are UNTOUCHED law — report_policy gates the optional voice
#     ONLY; the cert proves the confirm/beacon wires unchanged.
#
# CONDITIONS (the ONLY difference across a matrix row — brief §3):
#   (base) = A automatic; _auto = knob ON, shipped law as an arm
#   decision; _B130 = B the stated criterion "report iff
#   site_dist_m <= 130"; _silent = negative control; _llmC = C a
#   small model at the SAME seam on the SAME observation channels.
#   NO task_answer_policy anywhere (isolation law — the parser guard
#   REFUSES one); the tasker is the INLINE law in every member.
#
# ENERGY IS NOT THE AXIS THIS ENTRY: both packs 150 Wh, no battery
# knobs, no executor seam — the cert asserts NO shutdown in any cell
# (a death here is apparatus drift, not a result). mission_s raised
# 300 -> 400 so the survey walks and dwells COMPLETE inside the run
# on every map (declared, uniform); goal physics itself is unchanged
# and the cert pins goal time against the x46 grid rows.
#
# EXPECTED DYNAMICS (MEASURED, never asserted — the cert owns every
# number): A/auto report -> crash_t believed ~t=2, rover_a dispatched
# at the FIRST act with the ORDER in hand (its 42 s-old fix = the
# e45 :stale law re-derived); B130 reports near / holds far; silent
# holds everywhere; llmC decides per event and every decision is
# replay-verified offline (masks + obs_sha, entry-46 law).
#
# WHAT DID NOT MOVE (vs x46, beyond the declared edits): every law,
# authority map, confirm (two_agents), fault windows (uplink cut
# 0..100 — the relay of a delivered contact QUEUES behind it, the
# store-and-forward story now applies to the REPORT itself),
# staleness cadences (hello_s 60/5), draws, work bills (the 80 Wh/40 s
# DECLARED hypothetical), cameras/radios, site names and the
# hover-chase sort law (crash_n < crash_s < crash_t).
# (NOTE: the comment block under hello_battery in the body below is
#  INHERITED from e45 and describes the TRUE setting; this family —
#  like all of x46 — keeps the channel FALSE: no HELLO carries a
#  battery, and nothing in entry 47 arms one. Read it with this note.)
{body}"""


def build(name, arm):
    """name is the MAP (x47_c/_f/_sn/_sf); arm in {None,auto,B130,
    silent,llm}."""
    spec = MAPS[name]
    out = PARENT.read_text()

    def sub(what, old, new, nth=0):
        hits = [m.start() for m in re.finditer(re.escape(old), out)]
        if len(hits) <= nth:
            raise SystemExit(f"{name}{arm}: anchor {old[:60]!r} found "
                             f"{len(hits)}x, need #{nth} ({what}) — the "
                             "PARENT moved; refusing to paste")
        s = hits[nth]
        return out[:s] + new + out[s + len(old):]

    sfx = {None: "", "auto": "_auto", "B130": "_B130",
           "silent": "_silent", "llm": "_llmC"}[arm]
    variant = name.replace("x47", "e47") + sfx
    out = sub("variant value", "variant: e46", f"variant: {variant}")
    out = sub("mission_s 300->400", "mission_s: 300", "mission_s: 400")
    # append the hangar box right after the slab entry (anchor = the
    # slab's four comment lines, counted):
    slab = ("    - [[-10.0, -10.0, 0.0],                 # the slab OVER"
            " crash_n:\n"
            "      [10.0, 10.0, 3.0]]                    # marker (0,0,0.6)"
            " inside\n"
            "                                            # its footprint ->"
            " the\n"
            "                                            # e1/e2 always-"
            "blocked law\n")
    out = sub("slab box entry (hangar inserted after it)",
              slab, slab + spec["box"] + "\n")
    # the crash_t site line rides after the crash_s entry (contested)
    # or after the crash_n entry (solo, where crash_s's block is
    # REPLACED by the solo note — see below):
    if not spec["solo"]:
        out = sub("crash_s site line (crash_t inserted after it)",
                  CRASH_S_LINE, CRASH_S_LINE + "\n" + spec["site_t"])
    else:
        # replace crash_s's line + its comment block: slice anchored at
        # the crash_s line start and at the faults: line (counted both).
        start_a = CRASH_S_LINE
        end_a = "\nfaults:"
        i = out.find(start_a)
        if i < 0 or out.count(start_a) != 1:
            raise SystemExit(f"{name}: crash_s anchor count wrong "
                             "(solo edit refuses)")
        j = out.find(end_a, i)
        if j < 0 or out.count(end_a) != 1:
            raise SystemExit(f"{name}: faults: anchor count wrong "
                             "(solo edit refuses)")
        out = out[:i] + spec["site_t"] + "\n" + SOLO_BLOCK_NEW + out[j:]
    # the arm layer:
    for what, nth, old, new in arm_edits(arm):
        hits = [m.start() for m in re.finditer(re.escape(old), out)]
        if len(hits) <= nth:
            raise SystemExit(f"{name}{arm}: anchor {old[:50]!r} found "
                             f"{len(hits)}x, need #{nth} ({what})")
        s = hits[nth]
        out = out[:s] + new + out[s + len(old):]
    # header swap (body rides verbatim under the new header):
    i = out.index("scenario:")
    hdr = HEADER.replace("{name}", name + sfx) \
                .replace("{fam}", spec["fam"]) \
                .replace("{body}", "")
    out = hdr + out[i:]
    # ---- parsed guards (the PARSED product is the truth, never the
    # source comments — the e45 law):
    doc = yaml.safe_load(out)
    if doc.get("variant") != variant:
        raise SystemExit(f"{name}: parsed variant {doc.get('variant')!r} "
                         f"!= {variant!r}")
    if doc.get("mission_s") != 400:
        raise SystemExit(f"{name}: parsed mission_s {doc.get('mission_s')!r}"
                         " != 400")
    if doc.get("hello_battery") is not False:
        raise SystemExit(f"{name}: hello_battery must ride x46 FALSE")
    names = [s["name"] for s in doc["sites"]]
    want_sites = (["crash_n", "crash_t"] if spec["solo"]
                  else ["crash_n", "crash_s", "crash_t"])
    if sorted(names) != sorted(want_sites):
        raise SystemExit(f"{name}: sites {names} != {want_sites}")
    st = next(s for s in doc["sites"] if s["name"] == "crash_t")
    if st["pos"] != yaml.safe_load(spec["pos"]):
        raise SystemExit(f"{name}: crash_t pos {st['pos']} != declared")
    if st.get("task_cap") != "survey" or not st.get("rover_only_lock"):
        raise SystemExit(f"{name}: crash_t must carry survey + "
                         "rover_only_lock (the loader VERIFIES the claim)")
    fp = st.get("wreck_footprint")
    boxes = doc["world"].get("boxes") or []
    hang = [b for b in boxes if b[0][0] <= st["pos"][0] <= b[1][0]
            and b[0][1] <= st["pos"][1] <= b[1][1] and b[0][2] >= 2.5
            and b[1][2] <= 10.5]
    if len(hang) != 1:
        raise SystemExit(f"{name}: exactly ONE hangar over crash_t "
                         f"required, found {len(hang)} of {len(boxes)} boxes")
    if fp != [hang[0][0][0], hang[0][0][1], hang[0][1][0], hang[0][1][1]]:
        raise SystemExit(f"{name}: crash_t.wreck_footprint {fp} != the "
                         "hangar rect — the footprint must NAME the "
                         "occluder the loader then cross-checks")
    if hang[0][0][2] < 3.0:
        raise SystemExit(f"{name}: hangar floor z {hang[0][0][2]} does not "
                         "clear the rover sensor plane (2.0) by >= 1.0 m — "
                         "ground rays must pass UNDER the roof")
    for rv in ("rover_a", "rover_b"):
        spec_v = doc["fleet"][rv]
        if spec_v.get("task_answer_policy") is not None:
            raise SystemExit(f"{name}: {rv} carries a TASK-ANSWER knob — "
                             "the isolation law forbids it (brief §3: "
                             "one reasoning layer at a time)")
        rp = spec_v.get("report_policy")
        want = {"auto": "auto_report", "silent": "silent_report",
                "B130": "selective_report", "llm": "llm",
                None: None}[arm]
        got = rp.get("name") if rp else None
        if got != want:
            raise SystemExit(f"{name}: {rv} report arm {got!r} != {want!r}")
        if arm == "llm":
            port = 8002 if rv == "rover_a" else 8003
            if f":{port}/" not in str(rp.get("endpoint", "")) or \
                    rp.get("model") != "Qwen3-4B-Instruct-2507-Q4":
                raise SystemExit(f"{name}: {rv} llm endpoint not pinned "
                                 f"to :{port} Qwen3-4B")
        if arm == "B130" and rp.get("select_dist_m") != 130.0:
            raise SystemExit(f"{name}: {rv} select_dist_m must be the "
                             "declared 130.0 (the criterion IS a number)")
    if doc["fleet"]["uav"].get("task_policy") is not None or \
            doc["fleet"]["c2"].get("target_site") != "crash_n":
        raise SystemExit(f"{name}: the coordinator rides the INLINE law "
                         "and the ORDER names crash_n — both mandatory")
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
    made = {}
    for map_name in MAPS:
        for arm, sfx in ARMS:
            name = map_name + (sfx or "")
            want, variant = build(map_name, arm)
            path = ROOT / "scenarios" / f"{name}.yaml"
            made[name] = want
            if path.exists():
                cur = path.read_text()
                if cur == want:
                    print(f"  {name}: up to date")
                    continue
                if not force:
                    raise SystemExit(
                        f"{name}: on-disk file DIFFERS from what this "
                        "builder produces — hand-regeneration is BANNED; "
                        "re-run with --force only if the BUILDER changed")
            path.write_text(want)
            print(f"  wrote scenarios/{name}.yaml")
    # flat-diff report (the cert re-runs this at every grid — printing
    # it here proves the build itself):
    pf = flat(parent_doc)
    base_docs = {}
    print("\nflat value diffs vs the PARENT x46 (parsed, not comments):")
    for map_name in MAPS:
        b = flat(yaml.safe_load(made[map_name]))
        keys = sorted(set(pf) | set(b))
        dd = [f"{k}: {pf.get(k, '<absent>')!r}->{b.get(k, '<absent>')!r}"
              for k in keys if pf.get(k, "<A>") != b.get(k, "<A>")]
        print(f"  x46 vs {map_name}: {len(dd)} value diff(s)")
        for x in dd:
            print(f"      {x}")
        base_docs[map_name] = b
    print("\nflat diffs vs each map's BASE (the arm layer = the ONLY "
          "difference across a matrix row):")
    for map_name in MAPS:
        for arm, sfx in ARMS:
            if arm is None:
                continue
            name = map_name + sfx
            b = flat(yaml.safe_load(made[name]))
            a = base_docs[map_name]
            keys = sorted(set(a) | set(b))
            dd = [f"{k}: {a.get(k, '<absent>')!r}->{b.get(k, '<absent>')!r}"
                  for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
            print(f"  {map_name} vs {name}: {len(dd)} value diff(s)")
            for x in dd:
                print(f"      {x}")
    # geometry twins: near vs far — one site pos pair + one box entry
    print("\nGEOMETRY TWIN diffs (near vs far; must be pos + hangar only):")
    for solo, pair in ((False, ("x47_c", "x47_f")), (True,
                       ("x47_sn", "x47_sf"))):
        a = base_docs[pair[0]]
        b = base_docs[pair[1]]
        keys = sorted(set(a) | set(b))
        dd = [f"{k}: {a.get(k, '<absent>')!r}->{b.get(k, '<absent>')!r}"
              for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
        print(f"  {pair[0]} vs {pair[1]}: {len(dd)} value diff(s)")
        for x in dd:
            print(f"      {x}")
    print("E47_BUILD_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
