# tests/test_x50.py — ENTRY 50 (brief §6 "verified tests"). Three
# families, each proven to BITE, never description:
#  (A) THE PROMPT-INTERFACE LAWS (unit level): the report_prompt knob
#      refuses unnamed variants and non-llm wearers; the entry-47B C
#      bytes are FROZEN (pinned sha == the PRESERVED 47B prompt stream,
#      not a re-typed literal alone); the cost-aware bytes frozen at
#      their authored sha; the variant moves ONLY the system message
#      (user channel + obs_sha identical); the C prompt leaked into no
#      D config and the D prompt carries no B130/threshold/steering.
#  (B) THE EVIDENCE LAWS (against the COMMITTED entry-50/47/47B
#      artifacts): 16 x50 deterministic cells digest-equal the
#      committed entry-47 facts (the stage never moved); every
#      committed D dir re-runs OFFLINE (replay rows) to the digest
#      its scenario.json identity block states and to the
#      digest_from_rows of its own ledgers (DETERMINISM_OK — replay
#      confirms, never authors); D == C == auto digest identity,
#      distinct from B130/silent/base-A; preserved D prompts all ride
#      the frozen sysm; the belief-contamination law on every D
#      consult.
#  (C) THE ENFORCEMENT BITES: forge a real report decision into a
#      hold (wire keeps its send) in a COPY of a committed D dump —
#      the unmodified check.py gate REFUSES.

import ast
import hashlib
import json
import os
import shutil

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, os.path.join(ROOT, "src"))

import check                              # noqa: E402
import policy                             # noqa: E402
from rollout import Rollout               # noqa: E402

SHA_C = hashlib.sha256(policy._CONTACT_SYSM.encode()).hexdigest()
SHA_D = hashlib.sha256(policy._CONTACT_SYSM_COST_AWARE.encode()).hexdigest()
EVID = os.path.join(ROOT, "deliverables", "entry50", "evidence")
MAPS = ("sn", "sf", "c", "f")
CORE = ("positions", "energy", "decisions", "shutdowns", "comms",
        "world_edits")


def rows(p):
    return [json.loads(l) for l in open(p).read().splitlines() if l.strip()]


def led(d):
    return {n: rows(os.path.join(d, f"{n}.jsonl")) for n in CORE}


OBS_CT = {"t": 1.0, "agent": "rover_b",
          "sight": {"site": "crash_t", "site_dist_m": 200.16,
                    "seen_s": 1.0},
          "battery_wh": 150.0, "task": None,
          "beliefs": {"crash_t": 1.0}, "confirmed": [],
          "comms_recent": []}


# ---------------- (A) prompt-interface laws

def test_variant_knob_laws():
    std = policy.load_report_policy({"name": "llm", "model": "m",
                                     "rows": []})
    cost = policy.load_report_policy({"name": "llm", "model": "m",
                                      "rows": [],
                                      "report_prompt": "cost_aware"})
    assert std.report_prompt == "standard"
    assert cost.report_prompt == "cost_aware"
    with pytest.raises(ValueError):
        policy.load_report_policy({"name": "llm", "model": "m", "rows": [],
                                   "report_prompt": "cheaper_hold"})
    for arm, extra in (("auto_report", {}), ("silent_report", {}),
                       ("selective_report", {"select_dist_m": 100.0})):
        with pytest.raises(ValueError):
            policy.load_report_policy({"name": arm, **extra,
                                       "report_prompt": "cost_aware"})


def test_c_prompt_frozen_to_the_live_47B_stream():
    # the pin is not a tautology: the SAME hash must be what the
    # COMMITTED entry-47B preserved prompt stream actually rode.
    assert SHA_C == ("ca8aca851a189e443abe8a1055cbb45a"
                     "7658dce366276fe35a9e1b28b84b5947")
    seen = set()
    for mp in MAPS:
        p = os.path.join(ROOT, "deliverables", "entry47b", "evidence",
                         "runs", f"x47_{mp}_llmC", "llm_prompts.jsonl")
        for r in rows(p):
            seen.add(hashlib.sha256(
                r["messages"][0]["content"].encode()).hexdigest())
    assert seen == {SHA_C}


def test_d_prompt_frozen_and_neutral():
    assert SHA_D == ("b20f76b590c135df0d538a81886c8805"
                     "5ee404490982a9960d55f5d1604fb737")
    d = policy._CONTACT_SYSM_COST_AWARE
    for leak in ("130", "B130", "select_dist", "threshold"):
        assert leak not in d
    assert "WHAT HOLDING COSTS" in d and "WHAT REPORTING COSTS" in d
    assert "neither is safe by default" in d
    # every preserved D prompt rode exactly these bytes (one-shot law)
    for mp in MAPS:
        for r in rows(os.path.join(EVID, "runs", f"x50_{mp}_llmD",
                                   "llm_prompts.jsonl")):
            assert (hashlib.sha256(
                r["messages"][0]["content"].encode()).hexdigest() == SHA_D)


def test_variant_moves_only_the_system_message():
    std = policy.load_report_policy({"name": "llm", "model": "m",
                                     "rows": []})
    cost = policy.load_report_policy({"name": "llm", "model": "m",
                                      "rows": [],
                                      "report_prompt": "cost_aware"})
    ms, mc = std._messages(OBS_CT, ["report", "hold"]), \
             cost._messages(OBS_CT, ["report", "hold"])
    assert ms[1]["content"] == mc[1]["content"]
    assert ms[0]["content"] != mc[0]["content"]
    assert std._obs_sha(OBS_CT, ["report", "hold"]) == \
        cost._obs_sha(OBS_CT, ["report", "hold"])
    # and the C arm never sees the D bytes through any default path
    assert ms[0]["content"] == policy._CONTACT_SYSM


# ---------------- (B) evidence laws

def test_x50_cells_anchor_to_committed_entry47():
    f47 = {x["cell"]: x["digest"] for x in json.load(open(os.path.join(
        ROOT, "deliverables", "entry47", "evidence",
        "e47_cert_facts.json")))}
    f50 = json.load(open(os.path.join(EVID, "e50_cert_facts.json")))
    for mp in MAPS:
        for arm in ("", "_auto", "_B130", "_silent"):
            cell = f"x50_{mp}{arm}"
            assert f50[cell]["digest"] == f47[f"x47_{mp}{arm}"]


def test_digest_identity_and_distinctness():
    f50 = json.load(open(os.path.join(EVID, "e50_cert_facts.json")))
    for mp in MAPS:
        d = f50[f"x50_{mp}_llmD"]["digest"]
        assert d == f50[f"x50_{mp}_llmC"]["digest"] \
            == f50[f"x50_{mp}_auto"]["digest"]
        for arm in ("", "_B130", "_silent"):
            assert d != f50[f"x50_{mp}{arm}"]["digest"]


@pytest.mark.parametrize("mp", MAPS)
def test_d_replay_offline_determinism(mp):
    d = os.path.join(EVID, "runs", f"x50_{mp}_llmD")
    spec = json.load(open(os.path.join(d, "scenario.json")))["scen"]
    ro = Rollout(spec).run()
    assert ro.digest() == check.digest_from_rows(led(d))
    assert spec["e50"]["digest"] == ro.digest()
    assert spec["e50"]["report_prompt"] == {"rover_a": "cost_aware",
                                            "rover_b": "cost_aware"}
    # the replay rows are what re-served the mission — the physics is
    # the live mission's, confirmed offline, never re-authored here:
    llm_rows = [r for r in rows(os.path.join(d, "llm_decisions.jsonl"))
                if r.get("agent")]
    assert all(r["mode"] == "live" for r in llm_rows)


@pytest.mark.parametrize("mp", MAPS)
def test_consult_pairing_and_contamination(mp):
    d = os.path.join(EVID, "runs", f"x50_{mp}_llmD")
    L = led(d)
    dec, comms = L["decisions"], L["comms"]
    sends = [e for e in comms if e.get("ev") == "send"]
    n = 0
    for x in dec:
        ch = str(x.get("chosen", ""))
        if not ch.startswith(("report:contact:", "hold_report:contact:")):
            continue
        site = ch.split(":")[-1]
        want = 1 if ch.startswith("report:") else 0
        got = sum(1 for e in sends
                  if e.get("kind") == "REPORT"
                  and (e.get("payload") or {}).get("note") == "contact"
                  and (e.get("payload") or {}).get("site") == site
                  and e.get("frm") == x["agent"] and e["t_sent"] == x["t"])
        assert got == want
        n += 1
    assert n == 3
    for p in rows(os.path.join(d, "llm_prompts.jsonl")):
        user = p["messages"][1]["content"]
        sight = [x for x in user.splitlines() if x.startswith("sight:")][0]
        bl = ast.literal_eval([x for x in user.splitlines()
                               if x.startswith("beliefs")][0]
                              .split("=", 1)[1])
        site = sight.split()[1]
        # the shipped channel's law entry 50 had to record: the sighted
        # site is ALREADY in beliefs with seen_s == t, so "check your
        # beliefs" cannot detect duplication — a prompt that asks for
        # it cannot be satisfied (brief §3 compliance, apparatus truth)
        assert site in bl and bl[site] == p["t"]


# ---------------- (C) enforcement bites

def test_forged_hold_refused(tmp_path):
    mp = "c"
    d = os.path.join(EVID, "runs", f"x50_{mp}_llmD")
    dst = str(tmp_path / f"x50_{mp}_llmD")
    shutil.copytree(d, dst)
    decp = os.path.join(dst, "decisions.jsonl")
    rl = rows(decp)
    flipped = False
    for x in rl:
        if str(x.get("chosen", "")).startswith("report:contact:"):
            x["chosen"] = "hold_report:" + x["chosen"].split(":", 1)[1]
            flipped = True
            break
    assert flipped
    with open(decp, "w") as f:
        for x in rl:
            f.write(json.dumps(x, sort_keys=True) + "\n")
    ok, _ = check.score(dst, quiet=True)
    assert not ok                      # the pairing law REFUSES
