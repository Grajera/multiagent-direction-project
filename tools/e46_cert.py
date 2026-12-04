#!/usr/bin/env python3
"""tools/e46_cert.py — the entry-46 grid CERTIFICATION gate
(DESIGN §12.14; prints E46_CERT_OK). READS the grid runs from a
manifest ("<tag> <dir>" per line — four lines when the two grids each
ran twice) plus the six x46 YAMLs plus every cell's ledgers, and
checks — the entry-30/37/45 order: arithmetic and PHYSICS before any
learned row is believed:

  * TWIN LAW (flat VALUE diff re-proved at cert time — the e45
    phantom-config lesson: comments and rc never proved anything, the
    flat diff does):
      x46          vs e45 parent : exactly {variant, hello_battery}
      x46_la/_lb   vs e45        : that pair + ONE battery_wh leaf
      x46_*_fa     vs its base   : exactly {variant, +two
                                           task_answer_policy.name}
      x46_*_llmB   vs its _fa    : {variant, +five answer-arm llm
                                   leaves PER ROVER} — only the ARM
                                   behind the seam changes, the seam
                                   position does not (§9 ablation
                                   law: an LLM gain is only a gain if
                                   feas_answer did not already get
                                   it);
      x46_*_llmC   vs its llmB   : {variant, +five report_policy llm
                                   leaves PER ROVER} — the effect-B
                                   vs effect-C contrast IS this key
                                   set, nothing else;
      x46_lb_llmBt vs its llmB   : {variant, +five uav task_policy
                                   llm leaves};
      every member vs e45        : the declared CHAIN UNION — no
                                   fourth kind of change EVER.
      plus the PARSED facts: hello_battery False everywhere; the seam
      knob present iff the family says so; NO executor knob on
      uav/c2 anywhere (theatre).
  * DIGEST IDENTITY: every cell identical across its two runs
    (digest/success/completion). Run-2 is the APPARATUS PROOF, never
    an independent sample — the report says so in those words.
  * GATES: every row's sim gates passed (gates_all_ok).
  * MEASURED BILLS ON THE HIDDEN MAP: on x46 both hands sit on 150 Wh
    so the fixed control arms pay their chosen hand's FULL bill
    through to goal — near = x46/fixed_a rover_a spend, far =
    x46/fixed_b rover_b spend, re-measured HERE against e45's
    committed 81.70/87.66 on the IDENTICAL geometry: if a bill moved
    by > 1.0 Wh when the battery channel went dark, the hidden
    channel CHANGED PHYSICS and every comparison on this map is void
    (the cert would rather discover that than print it). Brackets:
    65 + 5.0 < bill < 150, and the 65 Wh pack sits > 5.0 Wh UNDER its
    bill (never borderline — the entry-45 CERT-1 lesson).
  * PHYSICS LAWS PER CELL (apparatus + energy law; NEVER learned
    outcomes — a ppo arm that NEVERs is a measurement, not a failure):
      - per-agent spent energy <= its pack + eps (results' energy_wh
        — the same numbers the report prints, one source of truth);
      - SHUTDOWN rows only ever name a 65 Wh hand (a 150 Wh hand
        dying on these bills = energy-law drift, not a result);
      - every SHUTDOWN name ACCEPTED at least one task (a pack is not
        a fate; dying without spent joules is impossible here);
      - low-pack hand ACCEPTED for the push on a physics-only map =>
        that hand MUST shut down (the e45 measured deaths re-derived
        under the hidden channel — they did not move);
      - on a _fa map the seam being ON means the low hand must NEVER
        be seen accepting the push (consulted-and-accepted on an
        unpaid bill = apparatus bug), and refused-AND-died is a bug
        too (the refusal is what replaced the walk);
      - executor whys ("energy"/"judgment") only on _fa maps
        (check.py refuses such a dump; this gate double-checks);
      - WIRE scan (read the AIR, not the yaml — the entry-45
        HELLO-broadcast lesson): NO HELLO payload carries battery_wh
        on this hidden family; any battery_wh on an ANSWER must ride
        why=energy WITH q_mid (the arm-B auto-disclosure shape only;
        check.py pairs the report_policy variant and every row
        already passed it);
      - the HEADLINE contrast must EXIST in measured rule_based rows:
        lb physics-only NEVER+death vs lb_fa refusal+survival; and
        the NEGATIVE control must hold: no energy refusal on x46_fa
        (150 Wh pays both bills) — the seam must not manufacture
        refusals for affordable jobs.

EMITS out/e46_cert_facts.json — the measured facts (bills, per-cell
outcomes incl. dropped/hold counts for the brief's "lost vs never
sent" law, comms/energy totals per row) that the report, tables and
figures MUST use; truth measured per cell, never interpolated.

run: python3 -I tools/e46_cert.py --manifest out/e46_grid_dirs.txt
     python3 -I tools/e46_cert.py --self-check
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

E45 = "rl_coord_e45"
FEASFAM = ("x46_fa", "x46_la_fa", "x46_lb_fa")
LLMFAM = ("x46_llmB", "x46_la_llmB", "x46_lb_llmB",
          "x46_llmC", "x46_la_llmC", "x46_lb_llmC", "x46_lb_llmBt")
BASES = {"x46": E45, "x46_la": E45, "x46_lb": E45,
         "x46_fa": "x46", "x46_la_fa": "x46_la", "x46_lb_fa": "x46_lb",
         "x46_llmB": "x46_fa", "x46_la_llmB": "x46_la_fa",
         "x46_lb_llmB": "x46_lb_fa",
         "x46_llmC": "x46_llmB", "x46_la_llmC": "x46_la_llmB",
         "x46_lb_llmC": "x46_lb_llmB", "x46_lb_llmBt": "x46_lb_llmB"}
PACKS = {"x46": (150.0, 150.0), "x46_la": (65.0, 150.0),
         "x46_lb": (150.0, 65.0), "x46_fa": (150.0, 150.0),
         "x46_la_fa": (65.0, 150.0), "x46_lb_fa": (150.0, 65.0)}
for _s, _pk in (("x46", (150.0, 150.0)), ("x46_la", (65.0, 150.0)),
                ("x46_lb", (150.0, 65.0))):
    PACKS[f"{_s}_llmB"] = _pk
    PACKS[f"{_s}_llmC"] = _pk
PACKS["x46_lb_llmBt"] = (150.0, 65.0)
KNOBFAM = set(FEASFAM) | set(LLMFAM)     # a task-answer seam exists
MODEL = "Qwen3-4B-Instruct-2507-Q4"      # identity pinned by the build
LLM_LEAVES = {"name", "endpoint", "model", "timeout_s", "max_tokens"}
LOW, HIGH = 65.0, 150.0
MARGIN = 5.0
PHYS_WHY = {"no_cap", "unarmed", "busy"}
EXEC_WHY = {"energy", "judgment"}
# e45's committed control bills on the IDENTICAL geometry
# (deliverables/entry45_sar; out/e45_cert_facts.json):
E45_NEAR, E45_FAR = 81.70, 87.66


def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{p}.{k}"))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out.update(flat(v, f"{p}[{i}]"))
    else:
        out[p] = d
    return out


def load_yaml(name):
    import yaml
    with open(os.path.join(ROOT, "scenarios", f"{name}.yaml")) as f:
        return yaml.safe_load(f)


def diff_keys(a, b):
    keys = set(a) | set(b)
    return sorted(k for k in keys if a.get(k, "<A>") != b.get(k, "<A>"))


def _keys(prefix, leaves):
    return {f"{prefix}.{k}" for k in leaves}


PAIR_EXPECT = {
    "x46": {".variant", ".hello_battery"},
    "x46_la": {".variant", ".hello_battery", ".fleet.rover_a.battery_wh"},
    "x46_lb": {".variant", ".hello_battery", ".fleet.rover_b.battery_wh"},
}
for _f, _b in (("x46_fa", "x46"), ("x46_la_fa", "x46_la"),
               ("x46_lb_fa", "x46_lb")):
    PAIR_EXPECT[_f] = {".variant"} | {
        f".fleet.rover_{r}.task_answer_policy.name" for r in "ab"}
for _s in ("x46", "x46_la", "x46_lb"):
    PAIR_EXPECT[f"{_s}_llmB"] = {".variant"} | {
        f".fleet.rover_{r}.task_answer_policy.{k}"
        for r in "ab" for k in LLM_LEAVES}
    PAIR_EXPECT[f"{_s}_llmC"] = {".variant"} | {
        f".fleet.rover_{r}.report_policy.{k}"
        for r in "ab" for k in LLM_LEAVES}
PAIR_EXPECT["x46_lb_llmBt"] = {".variant"} | _keys(
    ".fleet.uav.task_policy", LLM_LEAVES)


def chain_union(name):
    """the declared value-diff union of name against E45: walk its
    BASES chain, unioning each hop's PAIR_EXPECT (variant lands once
    — sets dedupe)."""
    out, cur = set(), name
    while cur != E45:
        out |= PAIR_EXPECT[cur]
        cur = BASES[cur]
    return out


def check_twins(fails):
    """the flat-diff gate; returns the parsed family map."""
    fam = {n: flat(load_yaml(n)) for n in [E45] + list(BASES)}
    for n in BASES:
        base = BASES[n]
        got = set(diff_keys(fam[base], fam[n]))
        if got != PAIR_EXPECT[n]:
            fails.append(f"twin law {n} vs {base}: diff {sorted(got)} "
                         f"!= declared {sorted(PAIR_EXPECT[n])}")
        got45 = set(diff_keys(fam[E45], fam[n]))
        want45 = chain_union(n)
        if got45 != want45:
            fails.append(f"twin law {n} vs {E45}: diff {sorted(got45)} "
                         f"!= declared chain union {sorted(want45)}")
    # parsed facts every downstream reader relies on:
    for n in BASES:
        y = load_yaml(n)
        if y["hello_battery"] is not False:
            fails.append(f"{n}: hello_battery not False (hidden family)")
        if (n in KNOBFAM) != bool(y["fleet"]["rover_a"]
                                  .get("task_answer_policy")):
            fails.append(f"{n}: seam knob presence disagrees with "
                         "family")
        for rv in ("uav", "c2"):
            if y["fleet"][rv].get("task_answer_policy") or \
                    y["fleet"][rv].get("report_policy"):
                fails.append(f"{n}: executor knob on {rv} (theatre)")
        if n in LLMFAM:
            for rv, port in (("rover_a", 8002), ("rover_b", 8003)):
                tp = y["fleet"][rv].get("task_answer_policy") or {}
                if tp.get("model") != MODEL or f":{port}/" not in \
                        str(tp.get("endpoint", "")):
                    fails.append(f"{n}: {rv} answer arm not {MODEL} "
                                 f"@:{port} — endpoint identity is a "
                                 "TELEMETRY claim, it must be pinned")
                rp = y["fleet"][rv].get("report_policy")
                if bool(rp) != n.endswith("_llmC"):
                    fails.append(f"{n}: {rv} report_policy presence "
                                 "disagrees with arm B/C")
            if n == "x46_lb_llmBt":
                up = y["fleet"]["uav"].get("task_policy") or {}
                if up.get("name") != "llm" or ":8001/" not in \
                        str(up.get("endpoint", "")):
                    fails.append(f"{n}: uav task_policy not llm@:8001")
    return fam


def read_ledgers(d):
    out = {}
    for k in ("decisions", "comms", "shutdowns", "energy"):
        with open(os.path.join(d, f"{k}.jsonl")) as f:
            out[k] = [json.loads(l) for l in f.read().splitlines()]
    return out


def cell_laws(scn, arm, led, row, fails, facts_row):
    packs = PACKS[scn]
    feasm = scn in FEASFAM       # the deterministic bill-computing arm
    knobm = scn in KNOBFAM       # any task-answer seam (feas or llm)
    # the low-pack hand(s) of THIS map — possibly none (x46/x46_fa sit
    # both hands on 150 Wh; inventing a low hand there is exactly the
    # kind of assertion-by-code the cert exists to refuse):
    lows = [nm for nm, pk in zip(("rover_a", "rover_b"), packs)
            if pk == LOW]
    for nm, pk in zip(("rover_a", "rover_b"), packs):
        e = row["energy_wh"].get(nm, 0.0)
        # a hand that DIES spends exactly its pack (the sim caps at
        # zero); 1e-3 absorbs ledger summation noise while any real
        # energy-law violation (>= ~1 Wh over pack) still fails:
        if e > pk + 1e-3:
            fails.append(f"{scn}/{arm}: {nm} spent {e:.3f} > pack {pk}")
    shut = {s["name"] for s in led["shutdowns"]}
    for nm in shut:
        i = 0 if nm == "rover_a" else 1
        if packs[i] != LOW:
            fails.append(f"{scn}/{arm}: {nm} SHUT DOWN with a "
                         f"{packs[i]} Wh pack — only the 65 Wh hand can "
                         "die on these bills; a 150 Wh death is "
                         "energy-law drift, not a result")
    ac_any, ac_push = {}, {}
    for x in led["decisions"]:
        ch = x["chosen"]
        if ch.startswith("accept_task:push_debris:crash_n"):
            ac_push[x["agent"]] = x["t"]
        if ch.startswith("accept_task:"):
            ac_any.setdefault(x["agent"], []).append(x["t"])
    for nm in shut:
        if nm not in ac_any:
            fails.append(f"{scn}/{arm}: {nm} died WITHOUT accepting any "
                         "task — a pack is not a fate; deaths require "
                         "spent joules (energy-law bug)")
    en_rej = [x for x in led["decisions"]
              if x["chosen"].startswith("reject_task:energy:")]
    for low in lows:
        if low in ac_push:
            if feasm:
                fails.append(f"{scn}/{arm}: feas arm ON but {low} "
                             "ACCEPTED a push its 65 Wh cannot pay — "
                             "the arm was never consulted (apparatus "
                             "bug)")
            # (an LLM arm accepting an unaffordable job is NOT an
            # apparatus bug — it is a REAL bad model decision, a
            # negative result the entry must REPORT; the death law
            # below then makes the physics pay for it honestly:)
            if low not in shut:
                fails.append(f"{scn}/{arm}: {low} accepted the push on "
                             "65 Wh and did NOT shut down — the e45 "
                             "measured death moved; the energy model "
                             "changed (why?)")
        if en_rej and low in shut and low in ac_push:
            fails.append(f"{scn}/{arm}: {low} refused the push AND died "
                         "on it — the refusal did not replace the walk")
    if en_rej and not knobm:
        fails.append(f"{scn}/{arm}: executor why 'energy' on a "
                     "physics-only scenario (check.py should have "
                     "refused the dump)")
    for x in led["decisions"]:
        ch = x["chosen"]
        if ch.startswith("reject_task:"):
            why = ch.split(":", 2)[1]
            if why not in PHYS_WHY and not (knobm and why in EXEC_WHY):
                fails.append(f"{scn}/{arm}: reject why {why!r} outside "
                             "vocabulary for this family")
    # WIRE scans (the hidden-channel law read from the AIR):
    disclosure_wh = []
    for e in led["comms"]:
        p = e.get("payload") or {}
        if e.get("kind") == "HELLO" and "battery_wh" in p:
            fails.append(f"{scn}/{arm}: HELLO carries battery_wh on a "
                         "hello_battery=False map (wire vs yaml lie)")
        if e.get("ev") == "send" and e.get("kind") == "ANSWER":
            if "battery_wh" in p:
                if p.get("why") != "energy" or not p.get("q_mid"):
                    fails.append(f"{scn}/{arm}: battery_wh on an ANSWER "
                                 "without why=energy+q_mid (disclosure "
                                 "rides a judged energy reject only)")
                disclosure_wh.append(p["battery_wh"])
    facts_row.update({
        "scenario": scn, "arm": arm,
        "success": row["success"], "completion_s": row["completion_s"],
        "shutdowns": sorted(shut),
        "energy_reject": bool(en_rej),
        "energy_reject_n": len(en_rej),
        "disclosed_battery_wh": sorted(set(disclosure_wh)),
        "accept_push_by": ac_push,
        "dropped": sum(1 for e in led["comms"] if e.get("dropped")),
        "hold_rows": row.get("hold_rows"),
        "energy_wh": row["energy_wh"],
        "energy_wh_total": row["energy_wh_total"],
        "comms_bytes": row["comms_bytes"],
        "comms_bytes_non_hello": row["comms_bytes_non_hello"],
        "comms_sends": row["comms_sends"],
        "comms_sends_non_hello": row["comms_sends_non_hello"],
        "reject_rows": row["reject_rows"],
        "digest": row["digest"],
    })


def check_rows(runs, fails, facts):
    per, scen_runs = {}, {}
    for tag, d in runs:
        with open(os.path.join(d, "results.json")) as f:
            res = json.load(f)
        for r in res:
            scen_runs.setdefault(r["scenario"], set()).add(tag)
            key = (r["scenario"], r["arm"])
            # run dirs sanitize ":" to "_" (ppo:0 -> ppo_0):
            per.setdefault(key, []).append(
                {"tag": tag,
                 "dir": os.path.join(d, "runs", r["scenario"],
                                     r["arm"].replace(":", "_")),
                 "row": r})
    for (scn, arm), rr in sorted(per.items()):
        # a cell must appear in EVERY run of the grid that ran its
        # scenario (the two grids share one manifest; each scenario
        # belongs to exactly one grid):
        want_n = len(scen_runs.get(scn, ()))
        tags = {x["tag"] for x in rr}
        if len(rr) != want_n or tags != scen_runs.get(scn, set()):
            fails.append(f"{scn}/{arm}: in runs {sorted(tags)}, but "
                         f"{scn} ran in {sorted(scen_runs.get(scn, ()))} "
                         "— the matched grid must cover every cell of "
                         "its grid, run for run")
            continue
        d0 = rr[0]["row"]
        for other in rr[1:]:
            o = other["row"]
            if (o["digest"], o["success"], o["completion_s"]) != \
                    (d0["digest"], d0["success"], d0["completion_s"]):
                fails.append(f"{scn}/{arm}: run-2 != run-1 "
                             "(digest/success/completion)")
        for r in rr:
            if not r["row"]["gates_all_ok"]:
                fails.append(f"{scn}/{arm} ({r['tag']}): a sim gate "
                             "failed")
        # ledgers from run-1's dir: the six-ledger digest identity
        # proved above means run-2's ledgers are byte-identical, so
        # reading one copy loses nothing.
        led = read_ledgers(rr[0]["dir"])
        fr = {"runs_identical": all(x["row"]["digest"] == d0["digest"]
                                    for x in rr[1:])}
        cell_laws(scn, arm, led, d0, fails, fr)
        facts.setdefault("cells", []).append(fr)

    # ---- MEASURED BILLS from the fixed control arms on the hidden
    # map (the cert order: controls measure bills before learned rows
    # are believed). On x46 BOTH hands sit on 150 Wh, so the fixed
    # rows pay their chosen hand's FULL bill through to goal:
    near = per.get(("x46", "fixed_a"))
    far = per.get(("x46", "fixed_b"))
    if not near or not far:
        fails.append("missing x46/fixed_a or x46/fixed_b control rows: "
                     "the hand bills were never measured on the hidden "
                     "map")
    else:
        nb = near[0]["row"]["energy_wh"].get("rover_a")
        fb = far[0]["row"]["energy_wh"].get("rover_b")
        facts["near_bill_hidden_wh"] = round(nb, 3)
        facts["far_bill_hidden_wh"] = round(fb, 3)
        facts["near_bill_e45_wh"], facts["far_bill_e45_wh"] = \
            E45_NEAR, E45_FAR
        for nm, b, ref in (("near", nb, E45_NEAR), ("far", fb, E45_FAR)):
            if b is None:
                fails.append(f"x46 fixed row has no {nm} hand energy")
                continue
            if not (LOW + MARGIN < b < HIGH):
                fails.append(f"{nm} bill {b:.2f} not inside "
                             f"({LOW}+{MARGIN}, {HIGH}) — the twin "
                             "bracket broke on the hidden map")
            if abs(b - ref) > 1.0:
                fails.append(f"{nm} bill moved {ref} -> {b:.3f} when the "
                             "battery channel went dark: the hidden "
                             "channel CHANGED PHYSICS, every comparison "
                             "on this map is void")

    # ---- the HEADLINE contrast must EXIST in measured rows (the
    # entry's thesis measured, not promised):
    p = per.get(("x46_lb", "rule_based"))
    s = per.get(("x46_lb_fa", "rule_based"))
    if not (p and s):
        fails.append("missing the lb rule_based pair (physics vs "
                     "_fa): the headline contrast was never measured")
    else:
        pr, sr = p[0]["row"], s[0]["row"]
        facts["lb_contrast"] = {
            "physics_only": {"success": pr["success"],
                             "shutdowns": pr["shutdown_rows"],
                             "completion_s": pr["completion_s"]},
            "executor": {"success": sr["success"],
                         "shutdowns": sr["shutdown_rows"],
                         "reject_rows": sr["reject_rows"],
                         "completion_s": sr["completion_s"]}}
        if not (pr["success"] is False and pr["shutdown_rows"] >= 1
                and sr["success"] is True and sr["shutdown_rows"] == 0
                and sr["reject_rows"] >= 1):
            fails.append("lb contrast WRONG: expected physics "
                         "NEVER+death and executor refusal+survival; "
                         "measured: " + json.dumps(facts["lb_contrast"]))
    # the NEGATIVE control too: nobody refuses on x46_fa (150 pays
    # every bill) — the seam must not manufacture refusals:
    fa = per.get(("x46_fa", "rule_based"))
    if fa:
        nrej = sum(1 for x in read_ledgers(fa[0]["dir"])["decisions"]
                   if x["chosen"].startswith("reject_task:energy"))
        facts["fa_negative_control_energy_rejects"] = nrej
        if nrej:
            fails.append("x46_fa produced energy refusals although 150 "
                         "Wh pays both bills — the seam manufactures "
                         "refusals (bill math or gauge is wrong)")


def self_check():
    """prove the cert's OWN twin machinery: clean pass on the real
    family, and the expect-sets are CLOSED — a fourth knob makes the
    diff set grow and the gate refuses."""
    bad = []
    check_twins(bad)
    if bad:
        print("SELF-CHECK: the clean family unexpectedly failed:", bad)
        return False
    base = flat(load_yaml(E45))
    fourth = dict(flat(load_yaml("x46")))
    fourth[".fleet.uav.battery_wh"] = 999.0
    want = {".variant", ".hello_battery"}
    got = set(diff_keys(base, fourth))
    if got == want or got != want | {".fleet.uav.battery_wh"}:
        print("SELF-CHECK: fourth-knob diff not detected as expected")
        return False
    print("E46_CERT_SELFCHECK (twin law clean on disk; a fourth knob "
          "grows the diff set and the gate refuses)")
    return True


def main():
    if "--self-check" in sys.argv:
        return 0 if self_check() else 1
    man = sys.argv[sys.argv.index("--manifest") + 1]
    runs = []
    with open(man) as f:
        for line in f:
            if line.strip():
                tag, d = line.split()
                runs.append((tag, d))
    if len(runs) < 2:
        print("E46_CERT_FAILED: the identity apparatus needs >=2 runs "
              "in the manifest")
        return 1
    fails = []
    check_twins(fails)
    facts = {"family": {n: {"packs_a_b": PACKS[n],
                            "answer_seam": n in KNOBFAM}
                        for n in PACKS},
             "runs": [{"tag": t, "dir": d} for t, d in runs]}
    check_rows(runs, fails, facts)
    out = os.path.join(ROOT, "out", "e46_cert_facts.json")
    with open(out, "w") as f:
        json.dump(facts, f, indent=1, sort_keys=True)
    if fails:
        print("E46_CERT_FAILED")
        for m in fails:
            print("  FAIL", m)
        return 1
    n = len(facts["cells"])
    print(f"E46_CERT_OK ({n} cells x their runs; bills hidden "
          f"near={facts.get('near_bill_hidden_wh')} "
          f"far={facts.get('far_bill_hidden_wh')} vs e45 "
          f"{E45_NEAR}/{E45_FAR}; facts -> {out})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
