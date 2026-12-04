#!/usr/bin/env python3
"""e46_build — GENERATE the entry-46 scenario family from the e45
parent bytes (DESIGN §12.14). The twin law, learned the hard way in
entry 45 (the hand-typed _lb that silently lost its whole uav block —
phantom-config family): twins are BUILT from parent bytes with exactly
{variant + one knob} edited, and tools/e46_cert.py re-proves the flat
VALUE diff every run. Nothing here is hand-typed from memory: every
x46 file is rl_coord_e45.yaml's bytes with a declared, counted edit
list, and the builder REFUSES if an anchor appears an unexpected
number of times (an anchor that moved is a parent that changed —
stop, don't paste).

THE FAMILY:
  x46          hidden parent: e45 geometry/laws with hello_battery
               FALSE — the coordinator has NO battery channel; the
               pack is hidden state held only by the hand that owns
               it (the entry-46 research stage: does INDEPENDENT
               reasoning at the hand substitute for the channel the
               e45/e2 families gave the coordinator?).
  x46_la       rover_a 150 -> 65 Wh (E2_DRAWS certified level; the
               near hand cannot pay its 81.70 Wh bill).
  x46_lb       rover_b 150 -> 65 Wh (the rule arm's CONSTANT hand
               cannot pay its 87.66 Wh bill: the e45 measured death
               cell, re-armed under a hidden channel).
  x46_*_fa     the same three with task_answer_policy
               {name: feas_answer} on BOTH rovers — the executor
               seam OPEN (local information + rule: the control the
               llm answer arm is measured against).

usage: python3 -I tools/e46_build.py [--force]
(refuses to overwrite a file whose content differs from what THIS
builder would produce — regenerating committed scenario yamls by
hand between cert runs is how digests get orphaned.)
"""
import difflib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PARENT = ROOT / "scenarios" / "rl_coord_e45.yaml"

HEADER = """\
# x46{vfile} — ENTRY 46 STAGE (DESIGN §12.14): the e45 held-out SAR
# stage with the COORDINATOR'S BATTERY CHANNEL REMOVED{famnote}, and
# — in the _fa arms of this family — the HAND'S OWN VOICE INSTALLED.
# BUILT BY tools/e46_build.py from rl_coord_e45.yaml bytes with the
# EXACT edit list printed there and re-proven by tools/e46_cert.py
# every run (E46_TWIN_OK): the e45 lesson — a hand-typed twin lost a
# whole fleet block and the smoke still exited 0; comments and rc
# never proved anything, the flat VALUE diff does.
#
# WHAT THIS FAMILY ISOLATES (the entry-46 research question, per the
# brief: independent reasoning at the specialist vs information at
# the coordinator):
#   * hello_battery FALSE (e45 had it TRUE): no HELLO carries a
#     level; the loader therefore does NOT arm battery_watch; the
#     tasker-side comparators that READ the beacon level (feas,
#     ppo_bc) are EXCLUDED from this family by law — a channel that
#     does not exist cannot inform them (the entry-35 pair law). The
#     blind ppo family is UNAFFECTED (its vector never carried the
#     number anyway — the e45 grid's ppo decisions replay identically
#     here up to the comms payloads; the hidden leg re-derives that).
#   * the pack is hidden state in the only lawful place left: the
#     hand's OWN gauge (Ctx.battery_left — no name argument, an agent
#     cannot ask about another's pack).
#   * the _fa variants arm task_answer_policy {{name: feas_answer}}
#     on BOTH rovers: when judge physics says EXECUTABLE, the rover
#     prices its own bill (walk + work joules + dwell idle, the
#     datasheet its own body was built from) and may REJECT with
#     why=energy — the requester's shipped retry/ban law then re-
#     tasks the other hand. Physics NO (no_cap/unarmed/busy) still
#     answers VERBATIM and the arm is never consulted (agent.py,
#     gate-proven).
#
# THE GEOMETRY AND ITS NUMBERS ARE INHERITED, NOT RE-GUESSED: the
# e45 scan measured the two hand bills ON THIS IDENTICAL GEOMETRY —
# near 81.70 Wh (rover_a, 20 m), far 87.66 Wh (rover_b, 250 m —
# out/e45_scan1 + the e45 grid's fixed rows). The 65 Wh twins sit
# 16.7 / 22.7 Wh BELOW their respective bills — never borderline
# (the e45 CERT-1 lesson stated: a planning gate must be measured
# against the actual bills, and the x46 fixed rows RE-MEASURE these
# brackets on the hidden map before any learned row is read —
# tools/e46_cert.py gates the physics per cell).
#
# EXPECTED DYNAMICS (to be MEASURED, never asserted — the cert tool
# and the grid own every number):
#   lb / physics-only (inline, rule, blind ppo, fixed_b): the rule's
#     constant far hand accepts a job it cannot pay and dies
#     mid-shove (the e45-measured NEVER+SHUTDOWN outcome re-derived
#     under the hidden channel).
#   lb / executor feas_answer: the far hand REFUSES (why=energy);
#     the ban law re-tasks the near hand (42 s stale, inside the 60
#     s stale_task_ok band — eligible); the near hand's 150 Wh pays
#     81.70: the SAME map, the SAME tasker law, and an outcome that
#     flips because a HAND reasoned about its own body. The
#     coordinator learned nothing about Wh until the ANSWER said
#     "energy" — and whether the NUMBER rides that answer is the
#     report_policy question (arm B auto-states, arm C chooses).
#   la / executor feas_answer: the near hand refuses the PUSH (65 <
#     81.70) but the survey walk (403 m at 120 W ~ 5.4 Wh) is
#     affordable — refusal is per-job arithmetic, not a blanket no.
#   parent / executor: nobody ever refuses (150 pays both bills) —
#     the negative control that the seam does not manufacture
#     refusals when the job is affordable.
#
# WHAT DID NOT MOVE (vs e45, beyond the declared edits): every law,
# authority map, confirm law (two_agents), fault windows, uplink cut,
# staleness cadences, site names (the crash_n < crash_s hover-chase
# law rides), draws, work bills (the 80 Wh / 40 s HYPOTHETICAL and
# the declared 40 s dwell, unchanged), uav/rover cameras and radios.
{body}"""

SPECS = {
    # name -> (variant, famnote, edits)  each edit: (what, nth, old, new)
    "x46": ("e46", "",
            [("variant value", 0, "variant: e45", "variant: e46"),
             ("hello_battery value", 0, "hello_battery: true",
              "hello_battery: false")]),
    "x46_la": ("e46_la", " AND THE NEAR HAND'S PACK LOWERED",
               [("variant value", 0, "variant: e45", "variant: e46_la"),
                ("hello_battery value", 0, "hello_battery: true",
                 "hello_battery: false"),
                ("rover_a battery_wh (1st occurrence)", 0,
                 "battery_wh: 150.0", "battery_wh: 65.0")]),
    "x46_lb": ("e46_lb", " AND THE FAR HAND'S PACK LOWERED",
               [("variant value", 0, "variant: e45", "variant: e46_lb"),
                ("hello_battery value", 0, "hello_battery: true",
                 "hello_battery: false"),
                ("rover_b battery_wh (2nd occurrence)", 1,
                 "battery_wh: 150.0", "battery_wh: 65.0")]),
    "x46_fa": ("e46_fa", ", AND THE HAND'S OWN VOICE INSTALLED", []),
    "x46_la_fa": ("e46_la_fa",
                  " AND THE NEAR HAND'S PACK LOWERED"
                  ", AND THE HAND'S OWN VOICE INSTALLED", []),
    "x46_lb_fa": ("e46_lb_fa",
                  " AND THE FAR HAND'S PACK LOWERED"
                  ", AND THE HAND'S OWN VOICE INSTALLED", []),
}
FA_BASE = {"x46_fa": "x46", "x46_la_fa": "x46_la", "x46_lb_fa": "x46_lb"}
FA_EDIT = ("task_answer_policy on both rovers (after each rover's "
           "radio line)", None, None, None)

# ---------------------------------------------------------------------
# THE LLM-ARM CHAIN (brief effect B / effect C): SAME geometry and
# SAME seam position as the _fa trio — only the ARM BEHIND THE SEAM
# changes (feas_answer -> llm), so every difference between the
# deterministic-executor rows and the LLM rows is the arm, not the
# stage (the §9 attribution law: an LLM gain is only a gain if the
# feas_answer ablation did not already get it).
#   *8002/8003 = one llama-server instance PER AGENT (entry-42 law);
#   arm B: task_answer_policy {name: llm}, NO report_policy — the
#     energy-reject ANSWER auto-carries the level (automatic
#     reporting BY DEFINITION; the knob's absence is the record);
#   arm C: + report_policy {name: llm} — the hand CHOOSES whether
#     the level rides the rejection (report:status / hold_report:status
#     rows, check.py-paired);
#   llmBt: + uav task_policy {name: llm} (:8001) — the coordinator
#     arm, the ONLY consumer of rejected_whys (§12.9.3 field-exact
#     law: the key rides llm-kind taskers only).
# the BODY anchor includes the trailing comment start: the x46 header
# comment also contains "{{name: feas_answer}}" (substring match!), so
# the bare brace form's occurrence #0 was a COMMENT — caught by the
# parsed guard before any file was written, exactly what it is for.
LLM_ANS_OLD = ("task_answer_policy: {name: feas_answer}"
               "   # ENTRY 46 EXECUTOR SEAM")


def llm_ans_line(port):
    return ("task_answer_policy: {name: llm, endpoint: "
            '"http://127.0.0.1:%d/v1/chat/completions", model: '
            "Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, max_tokens: 160}"
            "   # ENTRY 46 EXECUTOR SEAM" % port)
RADIO_A = "    radio: {r_m: 500, bitrate_bps: 9600, latency_s: 0.2, hello_s: 60}"
RADIO_B = "    radio: {r_m: 500, bitrate_bps: 9600, latency_s: 0.2, hello_s: 5}"
RADIO_U = "    radio: {r_m: 450, bitrate_bps: 9600, latency_s: 0.2, hello_s: 10}"




LLM_SPECS = {}
for _stem, _base in (("x46", "x46_fa"), ("x46_la", "x46_la_fa"),
                     ("x46_lb", "x46_lb_fa")):
    _v = _stem.replace("x46", "e46")
    # B rides FROM the _fa map: only the ARM BEHIND THE SEAM changes
    # (feas_answer -> llm) — every B-vs-_fa difference in results is
    # the arm, not the stage (the §9 attribution law).
    LLM_SPECS[f"{_stem}_llmB"] = (
        _v + "_llmB",
        ", AND THE HAND'S VOICE IS A SMALL MODEL (ARM B: "
        "auto-reporting)",
        [("rover_a task_answer -> llm :8002", 0, LLM_ANS_OLD,
          llm_ans_line(8002)),
         ("rover_b task_answer -> llm :8003", 0, LLM_ANS_OLD,
          llm_ans_line(8003))])
    # C rides FROM B: the answer arm is already llm in B's bytes;
    # C's ONLY additions are the report_policy blocks — exactly the
    # B-vs-C difference the effect B/C contrast must hang on (one
    # knob set, nothing else).
    LLM_SPECS[f"{_stem}_llmC"] = (
        _v + "_llmC",
        ", AND THE HAND'S VOICE IS A SMALL MODEL THAT CHOOSES WHAT "
        "TO SAY (ARM C: selective reporting)",
        [("rover_a radio + report_policy :8002", 0, RADIO_A,
          RADIO_A + "\n    report_policy: {name: llm, endpoint: "
          '"http://127.0.0.1:8002/v1/chat/completions", model: '
          "Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, "
          "max_tokens: 120}"),
         ("rover_b radio + report_policy :8003", 0, RADIO_B,
          RADIO_B + "\n    report_policy: {name: llm, endpoint: "
          '"http://127.0.0.1:8003/v1/chat/completions", model: '
          "Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, "
          "max_tokens: 120}")])
LLM_BASE = {"x46_llmB": "x46_fa", "x46_la_llmB": "x46_la_fa",
            "x46_lb_llmB": "x46_lb_fa",
            "x46_llmC": "x46_llmB", "x46_la_llmC": "x46_la_llmB",
            "x46_lb_llmC": "x46_lb_llmB"}
SPECS.update(LLM_SPECS)
# the coordinator arm: arm B physics (lb) + the llm TASKER (:8001) —
# the only arm whose observation carries rejected_whys:
SPECS["x46_lb_llmBt"] = (
    "e46_lb_llmBt",
    ", AND THE HAND'S VOICE IS A SMALL MODEL (ARM B), AND THE "
    "COORDINATOR'S CHOICE IS ONE TOO",
    [("uav radio + task_policy llm :8001", 0, RADIO_U, RADIO_U
      + "\n    task_policy: {name: llm, endpoint: "
      '"http://127.0.0.1:8001/v1/chat/completions", model: '
      "Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, max_tokens: 220}")])
LLM_BASE["x46_lb_llmBt"] = "x46_lb_llmB"


def build(name):
    variant, famnote, edits = SPECS[name]
    chain = FA_BASE.get(name) or LLM_BASE.get(name)
    if chain:
        base = build(chain)
        edits = [("variant value", 0,
                  f"variant: {SPECS[chain][0]}",
                  f"variant: {variant}")] + edits
        if name in FA_BASE:
            edits = edits + [FA_EDIT]
    else:
        base = PARENT.read_text()
    out = base
    # body edits first, then swap the header (the e45 header comments
    # above the scenario line are REPLACED wholesale; the body — from
    # the scenario: line down — rides the declared edits verbatim).
    for what, nth, old, new in edits:
        if old is None:
            continue
        hits = [m.start() for m in re.finditer(re.escape(old), out)]
        if len(hits) <= nth:
            raise SystemExit(
                f"{name}: anchor {old!r} found {len(hits)}x, need "
                f"occurrence #{nth} ({what}) — the PARENT moved; "
                "refusing to paste")
        s = hits[nth]
        out = out[:s] + new + out[s + len(old):]
    if name in FA_BASE:
        # insert the seam knob inside EACH rover block: after every
        # rover radio line (r_m: 500 — only rovers carry that exact
        # line: uav is r_m: 450, c2 has an uplink block).
        anchor = "    radio: {r_m: 500, bitrate_bps: 9600, latency_s: 0.2, hello_s: "
        n = out.count(anchor)
        if n != 2:
            raise SystemExit(f"{name}: rover radio anchors = {n}, want 2")
        out = re.sub(
            re.escape(anchor) + r"(\d+)\}",
            lambda m: m.group(0)
            + "\n    task_answer_policy: {name: feas_answer}"
              "   # ENTRY 46 EXECUTOR SEAM (agent.py): the hand gets"
              "\n                                    # a VOICE on its own TASK"
              " once judge physics says EXECUTABLE; feasibility priced"
              "\n                                    # from the OWN gauge +"
              " OWN datasheet (feas_answer arm, policy.py). Physics NO"
              "\n                                    # (no_cap/unarmed/busy)"
              " stays shipped VERBATIM.",
            out)
    # header swap: replace everything above the first "scenario:" line
    i = out.index("scenario:")
    body_head, body_rest = out[:i], out[i:]
    hdr = (HEADER.replace("{vfile}", name[3:]).replace("{famnote}", famnote)
              .replace("{body}", ""))
    # keep e45's inline comment blocks in the BODY (they ride the
    # bytes); the e45 HEADER note under hello_battery describes the
    # TRUE setting — this family sets FALSE; the x46 header says so.
    note = ("# (NOTE: the comment block under hello_battery below is"
            " INHERITED from e45 and\n"
            "#  describes the TRUE setting; THIS family sets FALSE —"
            " read it with the x46\n"
            "#  header above: the channel is OFF and the beacon-"
            "reading tasker arms are\n"
            "#  excluded by law.)\n")
    out = hdr + note + body_rest
    # variant line sanity from the PARSED doc (the e45 law: parse the
    # product, never trust the source comment)
    doc = yaml.safe_load(out)
    got = doc.get("variant")
    if got != variant:
        raise SystemExit(f"{name}: parsed variant {got!r} != {variant!r}")
    if doc["hello_battery"] is not False:
        raise SystemExit(f"{name}: parsed hello_battery not False — "
                         "the hidden family is the WHOLE POINT")
    if name in FA_BASE:
        for rv in ("rover_a", "rover_b"):
            tp = doc["fleet"][rv].get("task_answer_policy")
            if tp is None or tp.get("name") != "feas_answer":
                raise SystemExit(f"{name}: {rv} task_answer_policy "
                                 f"missing/wrong ({tp!r})")
        if doc["fleet"]["uav"].get("task_answer_policy") is not None:
            raise SystemExit(f"{name}: the TASKER must not carry an "
                             "executor knob (theatre guard, uav.py)")
    elif name in LLM_BASE or name == "x46_lb_llmBt":
        ports = {"rover_a": 8002, "rover_b": 8003}
        for rv, port in ports.items():
            tp = doc["fleet"][rv].get("task_answer_policy")
            if tp is None or tp.get("name") != "llm":
                raise SystemExit(f"{name}: {rv} task_answer_policy "
                                 f"missing/not llm ({tp!r})")
            if f":{port}/" not in str(tp.get("endpoint", "")) or \
                    tp.get("model") != "Qwen3-4B-Instruct-2507-Q4":
                raise SystemExit(f"{name}: {rv} endpoint/model not "
                                 f"pinned to :{port} Qwen3-4B ({tp!r})")
            rp = doc["fleet"][rv].get("report_policy")
            want_report = name.endswith("_llmC")
            if bool(rp) != want_report:
                raise SystemExit(
                    f"{name}: {rv} report_policy presence {bool(rp)} "
                    f"disagrees with the arm (B auto-reports, C "
                    f"chooses)")
            if rp and (rp.get("name") != "llm"
                       or f":{port}/" not in str(rp.get("endpoint", ""))):
                raise SystemExit(f"{name}: {rv} report_policy not "
                                 f"llm@:{port} ({rp!r})")
        if name == "x46_lb_llmBt":
            up = doc["fleet"]["uav"].get("task_policy")
            if not up or up.get("name") != "llm" or \
                    ":8001/" not in str(up.get("endpoint", "")):
                raise SystemExit(f"{name}: uav task_policy not "
                                 f"llm@:8001 ({up!r})")
    else:
        for rv in ("rover_a", "rover_b"):
            if doc["fleet"][rv].get("task_answer_policy") is not None:
                raise SystemExit(f"{name}: physics-only arm carries "
                                 f"a seam knob on {rv}")
    return out


def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        key = f"{pre}.{k}"
        if isinstance(v, dict):
            out.update(flat(v, key))
        else:
            out[key] = v
    return out


def main():
    force = "--force" in sys.argv
    parent_doc = yaml.safe_load(PARENT.read_text())
    for name in SPECS:
        path = ROOT / "scenarios" / f"{name}.yaml"
        want = build(name)
        if path.exists():
            cur = path.read_text()
            if cur == want:
                print(f"  {name}: up to date")
                continue
            if not force:
                raise SystemExit(
                    f"{name}: on-disk file DIFFERS from what this "
                    "builder produces — regenerate by hand is BANNED; "
                    "re-run with --force only if the BUILDER changed")
        path.write_text(want)
        print(f"  wrote scenarios/{name}.yaml")
    # flat-diff report: parent vs every twin (the cert tool re-runs
    # this every grid; printing it here proves the build itself)
    print("\nflat value diffs vs the PARENT (parsed, not comments):")
    for name in SPECS:      # SPECS holds only x46* (the parent is PARENT)
        doc = yaml.safe_load((ROOT / "scenarios" / f"{name}.yaml").read_text())
        a, b = flat(parent_doc), flat(doc)
        keys = sorted(set(a) | set(b))
        dd = [f"{k}: {a.get(k, '<absent>')!r}->{b.get(k, '<absent>')!r}"
              for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
        print(f"  vs {name}: {len(dd)} value diff(s)")
        for x in dd:
            print(f"      {x}")
    # the twin trio's OWN diffs (la vs parent etc. already above);
    # also prove the _fa twins differ from their bases by the seam
    # keys only:
    print("\nflat value diffs vs each family member's declared BASE:")
    for fa, base in {**FA_BASE, **LLM_BASE}.items():
        a = flat(yaml.safe_load(
            (ROOT / "scenarios" / f"{base}.yaml").read_text()))
        b = flat(yaml.safe_load(
            (ROOT / "scenarios" / f"{fa}.yaml").read_text()))
        keys = sorted(set(a) | set(b))
        dd = [f"{k}: {a.get(k, '<absent>')!r}->{b.get(k, '<absent>')!r}"
              for k in keys if a.get(k, "<A>") != b.get(k, "<A>")]
        print(f"  {base} vs {fa}: {len(dd)} value diff(s)")
        for x in dd:
            print(f"      {x}")
    print("E46_BUILD_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
