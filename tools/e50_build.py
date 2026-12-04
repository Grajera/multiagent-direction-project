#!/usr/bin/env python3
"""tools/e50_build.py — ENTRY 50 (DESIGN §12.19): build the x50 family
from the COMMITTED x47 bytes, changing the PARSED config of each member
by ONLY the declared keys, then prove it.

The stage never moves (brief §1: "reuse the same scenario family"):
every x50 member is the x47 member's body VERBATIM — header comments
regenerated, everything from the `variant:` line down byte-identical
except the declared edits:

    x50_{sn,sf,c,f}          <- x47 same-name   (condition A, no knob)
    x50_{sn,sf,c,f}_auto     <- condition A at the seam (auto_report)
    x50_{sn,sf,c,f}_B130     <- condition B, the UNCHANGED entry-47
                                selective criterion (select_dist_m 130)
    x50_{sn,sf,c,f}_silent   <- negative control (kept: the zero-wire
                                direction entry-47B proved its holds on)
    x50_{sn,sf,c,f}_llmC     <- condition C: the entry-47B config
                                BYTE-PARSED-IDENTICAL (the committed
                                live arm is REUSED as evidence; no new
                                C run exists, and none is needed —
                                same config bytes => same arm)
    x50_{sn,sf,c,f}_llmD     <- condition D: the llmC bytes + EXACTLY
                                two added keys, one per rover:
                                report_prompt: cost_aware. Same arm
                                (llm), same endpoints (:8002 rover_a,
                                :8003 rover_b), same model, same
                                max_tokens/timeout, same temperature
                                (0.0 default), same observation, same
                                mask. ONE variable: the prompt variant.

Guard law (the e45/e46/e47 lesson: comments and rc never proved
anything — the FLAT PARSED VALUE DIFF does): every member is parsed
with the loader's own yaml, flattened to dotted paths, and the diff
vs the parent must equal EXACTLY the declared set; any undeclared
changed/added/removed key ABORTS the build. tools/e50_cert.py re-proves
the same diff from the DUMPED scenario.jsons at cert time.

usage: python3 -I tools/e50_build.py            (system python has the
same pyyaml the loader uses; e47_cert precedent)
"""
from __future__ import annotations

import sys

import yaml

MAPS = ["sn", "sf", "c", "f"]
ARMS = ["", "_auto", "_B130", "_silent", "_llmC", "_llmD"]

HEADER = """# x50_{name} — ENTRY 50 STAGE (DESIGN §12.19): the entry-47 hangar
# stage REUSED UNCHANGED. Every byte from the first CONTENT line below
# (`scenario:` / `variant:`) is the committed scenarios/x47_{parent}.yaml
# body VERBATIM except the
# DECLARED edits (tools/e50_build.py; the FLAT PARSED VALUE DIFF must
# equal exactly {declared} or the build ABORTS — and tools/e50_cert.py
# re-proves it from each run's DUMPED scenario.json).
#
# ENTRY 50 QUESTION: does telling the report-seam model what
# REPORTING costs — the fleet's own declared laws plus state its
# observation ALREADY carries (brief §3: replace law can pull a hand,
# premature reassignment wastes travel + comms, withholding delays
# discovery, every send costs bytes) — change its report/hold
# decisions, and do changed decisions improve coordination? The cost-
# aware prompt states NO distance threshold (the B130 criterion is
# NOT leaked), NO future assignments, NO other agent's state, NO
# per-map steering; it is frozen at its authored sha256 (policy gate)
# and run ONCE per map (brief §5 no-re-tune law).
#
# CONDITIONS (one variable per row):
#   A      = _auto   automatic reporting (the seam always reports;
#                     wire-identical to the no-knob base x50_{mp})
#   B      = _B130   the UNCHANGED deterministic selective criterion
#                     (brief §5: every D result is compared against
#                     this same 130 m baseline, never a re-tuned one)
#   C      = _llmC   the entry-47B live arm — config parsed-IDENTICAL
#                     to x47_*_llmC; the committed entry-47B live runs
#                     are REUSED as this arm's evidence (digest-
#                     anchored; no C re-run exists, labelled)
#   D      = _llmD   the cost-aware prompt: llmC bytes + ONLY
#                     report_prompt: cost_aware on BOTH rovers.
#   controls: (no-knob A base), _silent negative control, and the
#   post-hoc fixed-pattern ablation cell(s) added by e50_build --fit
#   AFTER D's decisions are measured (labelled ablation, never tuned-
#   arm-as-novel).
#
# Isolation law (entry 47, UNCHANGED): no task_answer_policy /
# task_policy anywhere; the coordinator is the INLINE shipped law in
# every member; the deterministic report arms carry no seed variance.
# NO robot/world/comms/authority/confirm/energy LAW moved: the cert
# anchors every deterministic cell's digest to the committed entry-47
# fact (the stage is provably unmoved), and the llmD physics can only
# differ from llmC where a seam DECISION differs — never where a law
# differs.
"""

DECLARED_BASE = {"variant"}
DECLARED_D = DECLARED_BASE | {"fleet.rover_a.report_policy.report_prompt",
                              "fleet.rover_b.report_policy.report_prompt"}

D_OLD = ("model: Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, max_tokens: "
         "120}   # ENTRY 47 CONDITION C")
D_NEW = ("model: Qwen3-4B-Instruct-2507-Q4, timeout_s: 60, max_tokens: "
         "120, report_prompt: cost_aware}   # ENTRY 50 CONDITION D "
         "(the C bytes + ONLY the report_prompt key)")


def flatten(d, prefix=""):
    out = {}
    for k, v in (d or {}).items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        else:
            out[key] = repr(v)
    return out


def split_header(text: str):
    """(leading comment block, body from the first CONTENT line down —
    the parent puts `scenario: rl_coord` ABOVE `variant:`, so cutting
    at variant would DELETE a parsed key; the first self-test of this
    builder caught exactly that, on record)."""
    lines = text.splitlines(keepends=True)
    i = next(j for j, l in enumerate(lines) if l.strip()
             and not l.lstrip().startswith("#"))
    return "".join(lines[:i]), "".join(lines[i:])


def main() -> int:
    fails: list[str] = []
    written = []
    for mp in MAPS:
        for arm in ARMS:
            name = f"x50_{mp}{arm}"
            # D has no x47 sibling: its parent is the x47/50 C member
            # (the one-variable law demands the D bytes BE the C bytes
            # plus the declared key, nothing else).
            parm = "_llmC" if arm == "_llmD" else arm
            parent = f"x47_{mp}{parm}"
            ptxt = open(f"scenarios/{parent}.yaml").read()
            _, body = split_header(ptxt)
            old_v = f"variant: e47_{mp}{parm}"
            new_v = f"variant: e50_{mp}{arm}"
            if body.count(old_v) != 1:
                fails.append(f"{name}: parent variant line {old_v!r} "
                             f"count != 1 — the parent is not the file "
                             "this builder believes it is")
                continue
            nbody = body.replace(old_v, new_v)
            declared = set(DECLARED_BASE)
            if arm == "_llmD":
                if nbody.count(D_OLD) != 2:
                    fails.append(f"{name}: the two report_policy lines "
                                 f"are not the two D targets (count "
                                 f"{nbody.count(D_OLD)})")
                    continue
                nbody = nbody.replace(D_OLD, D_NEW)
                declared = set(DECLARED_D)
            hdr = HEADER.format(name=name, parent=parent, mp=mp,
                                declared=sorted(declared))
            out = hdr + nbody
            with open(f"scenarios/{name}.yaml", "w") as f:
                f.write(out)
            written.append(name)

            # ---- guard: the FLAT PARSED VALUE diff equals the declared set
            dp, dn = flatten(yaml.safe_load(ptxt)), \
                     flatten(yaml.safe_load(out))
            changed = {k for k in set(dp) | set(dn) if dp.get(k) != dn.get(k)}
            if changed != declared:
                fails.append(
                    f"{name}: parsed diff {sorted(changed)} != declared "
                    f"{sorted(declared)} — an undeclared key moved; the "
                    "comparison would be a different experiment")
            # isolation law rides every member
            scen = (yaml.safe_load(out).get("scenario") or {})
            for a, sp in ((yaml.safe_load(out).get("fleet") or {}).items()):
                for badk in ("task_answer_policy", "task_policy"):
                    if badk in sp:
                        fails.append(f"{name}: {a}.{badk} armed — "
                                     "entry-47/50 isolation law")
            # llmD identity law: everything but the KEY is C's
            if arm == "_llmD":
                dc = flatten(yaml.safe_load(
                    open(f"scenarios/x50_{mp}_llmC.yaml").read()))
                dd = flatten(yaml.safe_load(out))
                ch2 = {k for k in set(dc) | set(dd) if dc.get(k) != dd.get(k)}
                if ch2 != {"variant",
                           "fleet.rover_a.report_policy.report_prompt",
                           "fleet.rover_b.report_policy.report_prompt"}:
                    fails.append(f"{name}: C-vs-D parsed diff {sorted(ch2)} "
                                 "!= the two report_prompt keys — the "
                                 "one-variable law is BROKEN, D would not "
                                 "measure the prompt alone")
                for a in ("rover_a", "rover_b"):
                    k = f"fleet.{a}.report_policy.report_prompt"
                    if dd.get(k) != repr("cost_aware"):
                        fails.append(f"{name}: {k} = {dd.get(k)}")

    if fails:
        for m in fails:
            print("  FAIL:", m)
        print("E50_BUILD_FAILED")
        return 1
    print(f"E50_BUILD_OK — {len(written)} x50 configs written "
          f"({len(MAPS)} maps x {len(ARMS)} arms), every parsed diff == "
          "the declared set (variant only; +the two report_prompt keys "
          "on _llmD), isolation law clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
