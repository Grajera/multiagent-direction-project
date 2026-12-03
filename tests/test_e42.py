"""tests/test_e42.py — entry 42 (DESIGN §12.10): distributed LLM
intelligence on the x42 arms. CPU-only, NO network: every live-arm
test injects a stub transport at the LLMClient seam (the transport
belongs to the GATE; mission evidence comes only from real endpoints —
the NO-FAKERY law in llm_client.py says a stub answers here, never in
a run dir). Laws pinned:

  1. the four x42 arms are x1_adaptive PARSED-BODY-IDENTICAL except
     the policy knobs + instrument — matched conditions are
     structural. (The pop must be real: my own first verify script
     appended knob names without popping and cried "arms differ" —
     an accuser that mutates what it compares must show the diff key.)
  2. LLMPolicy: mask law (an illegal model answer never runs — the
     SHIPPED law's pick replaces it, fallback-flagged), one stated
     content retry, transport failure = fallback NAMED (never a
     silent default), raw text always ledgered.
  3. replay CONFIRMS, never invents: rows are re-served ONLY while
     (legal mask, obs_sha) match the re-run; any mismatch RAISES —
     this is what makes check.py's unmodified DETERMINISM gate
     meaningful for an LLM mission.
  4. hybrid arbitration as DATA: PPO default; the LLM overrides ONLY
     legal AND stated confidence >= conf_min; agree-below-min,
     silence, and illegal advice all keep the ppo action; every row
     names its arbitration verdict.
  5. load_policy REFUSES typos (name/key) and a no-endpoint live llm
     spec — a typo'd arm quietly running as baseline would forge the
     comparison.
  6. the rover target_policy seam is INERT by default (x42_rule digest
     == the pinned x1_adaptive digest cf50e659…) and when armed, its
     note carries obs_sha256 + legal (auditable like every note).
"""
import copy
import os
import sys

import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import llm_client  # noqa: E402
import policy as pol  # noqa: E402
import run_mission  # noqa: E402
from rollout import Rollout  # noqa: E402

PINNED_X1_ADAPTIVE_DIGEST = (
    "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef")
KNOB_ATTRS = ("task_policy", "target_policy")
KNOBBED_AGENTS = ("uav", "rover_a", "rover_b")


def _load(name):
    return run_mission.load_scenario(run_mission.scenario_path(name))


# ------------------------------------------------------- 1. arm identity

def test_arms_identical_except_knobs_and_instrument():
    base = _load("x1_adaptive")
    expected = {
        "x42_rule": {},
        "x42_ppo": {"uav": "ppo"},
        "x42_llm": {"uav": "llm", "rover_a": "llm", "rover_b": "llm"},
        "x42_hybrid": {"uav": "hybrid", "rover_a": "llm", "rover_b": "llm"},
    }
    for name, want in expected.items():
        scen = _load(name)
        assert scen["instrument"] is True, f"{name} must be instrumented"
        knobs = {}
        for ag in KNOBBED_AGENTS:
            for attr in KNOB_ATTRS:
                spec = scen["fleet"][ag].pop(attr, None)  # POP, do not peek
                if spec is not None:
                    knobs.setdefault(ag, []).append(spec["name"])
        got = {a: sorted(v) for a, v in knobs.items()}
        exp = {a: sorted([v]) for a, v in want.items()}
        assert got == exp, f"{name} knobs {got} != expected {exp}"
        s2 = copy.deepcopy(scen)
        s2["instrument"] = False
        s2.pop("e42", None)
        # show the diff KEY if it ever fails (hello_battery lesson: a
        # loader default added after the pinned run is visible drift)
        diffs = [k for k in set(base) | set(s2) if base.get(k) != s2.get(k)]
        if diffs:
            k = diffs[0]
            raise AssertionError(
                f"{name} body differs from x1_adaptive at {diffs}; "
                f"first: key {k!r}: base={base.get(k)!r} arm={s2.get(k)!r}")


# ---------------------------------------------------- llm live-arm laws

TASKER_OBS = {
    "t": 92.0, "agent": "uav", "site": "crash_w", "task_cap": "push_debris",
    "goal_in_hand": False, "beliefs_unconfirmed": ["crash_w"],
    "dispatched": {}, "ineligible": {},
    "candidates": [
        {"rover": "rover_a", "grade": "current", "fix_age_s": 22.0,
         "dist_m": 139.5, "site_dist_m": 42.7, "cap_declared": True,
         "banned": False, "already_tasked": False},
        {"rover": "rover_b", "grade": "current", "fix_age_s": 2.0,
         "dist_m": 202.6, "site_dist_m": 178.7, "cap_declared": True,
        "banned": False, "already_tasked": False}],
}
TASKER_LEGAL = ["rover_a", "rover_b", "wait"]


def _stub_transport(replies):
    """replies: list of content strings served in order (ONE chat call
    per reply); exhausted -> ConnectionError (transport failure arm).
    GATE transport only — never mission evidence."""
    box = {"i": 0}

    def transport(url, payload, timeout):
        i = box["i"]
        box["i"] += 1
        if i >= len(replies):
            raise ConnectionError("stub: no more answers")
        return {"choices": [{"message": {"role": "assistant",
                                         "content": replies[i]}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 12}}
    return transport


def _live_llm(replies, spec_extra=None):
    spec = {"name": "llm", "endpoint": "http://127.0.0.1:9/v1/chat/completions",
            "model": "gate-stub-model", "retries": 0}
    spec.update(spec_extra or {})
    p = pol.load_policy(spec)
    assert p.mode == "live" and p.kind == "llm"
    p.client.transport = _stub_transport(replies)
    return p


def test_live_parse_mask_retry_fallback():
    # (a) clean JSON, legal pick -> honored, row carries raw + usage
    p = _live_llm(['{"action": "rover_b", "confidence": 0.9, '
                   '"reason": "fresher fix"}'])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_b"
    row = p.calls[0]
    assert row["fallback"] is False and row["parsed_ok"] is True
    assert row["raw"].startswith("{") and row["latency_ms"] is not None
    assert row["tok_in"] == 100 and row["tok_out"] == 12
    assert row["obs_sha"] and row["legal"] == sorted(TASKER_LEGAL)

    # (b) prose first -> ONE stated content retry, second answer wins
    p = _live_llm(["I think rover_a is closest.",
                   '{"action": "wait", "reason": "hold the queue"}'])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "wait"
    assert p.n_content_retry == 1 and p.calls[0]["fallback"] is False

    # (c) fence-wrapped JSON parses (fence-aware contract)
    p = _live_llm(['```json\n{"action": "rover_a", "reason": "fence"}\n```'])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_a"
    assert p.calls[0]["fallback"] is False

    # (d) MASK LAW: a valid-JSON answer naming an illegal action never
    #     runs; the SHIPPED law's pick (nearest candidate) replaces it,
    #     flagged, and the model's illegal pick stays visible in the row.
    p = _live_llm(['{"action": "rover_z", "reason": "ghost robot"}'])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_a"  # nearest law
    row = p.calls[0]
    assert row["fallback"] is True and row["llm_action"] == "rover_z"

    # (e) two bad answers -> fallback NAMED, never a silent default
    p = _live_llm(["sorry, cannot help", "not json at all"])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_a"
    assert p.n_fallback == 1 and p.calls[0]["fallback"] is True

    # (f) transport down -> LLMError recorded, fallback = shipped law
    p = _live_llm([])
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_a"
    assert p.calls[0]["fallback"] is True and "error" in p.calls[0]


def test_rover_role_and_fallback_is_legal_pick():
    obs = {"t": 301.0, "agent": "rover_a", "pos": [90.0, 235.0],
           "task": None, "work_done": [], "beliefs": {"crash_w": 246.0},
           "confirmed": [], "unconfirmed": ["crash_w", "cache_e"],
           "comms_recent": []}
    p = _live_llm(['{"action": "cache_e", "reason": "nearer my eyes"}'])
    assert p.select(obs, ["cache_e", "crash_w"]) == "cache_e"
    assert p.calls[0]["role"] == "rover"
    p = _live_llm(["prose only"])
    # rover fallback law: sorted(legal)[0] — the stated tie-break
    assert p.select(obs, ["cache_e", "crash_w"]) == "cache_e"
    assert p.calls[-1]["fallback"] is True
    # an observation NEITHER shape refuses loudly (no hidden-truth feed)
    with pytest.raises(ValueError, match="neither a tasker"):
        pol.LLMPolicy._role_of({"battery": "SECRET"})


def test_replay_confirms_and_refuses_tamper():
    live = _live_llm(['{"action": "rover_b", "confidence": 0.7, '
                      '"reason": "x"}'])
    live.select(TASKER_OBS, TASKER_LEGAL)
    rows = [dict(r) for r in live.calls]

    rp = pol.load_policy({"name": "llm", "model": "gate-stub-model",
                          "rows": rows})
    assert rp.mode == "replay" and rp.client is None
    assert rp.select(TASKER_OBS, TASKER_LEGAL) == "rover_b"   # confirms
    assert rp.calls[0]["replayed_from"] == 92.0
    # each refusal gets its OWN replay object: the exhaustion check
    # runs FIRST in the arm's order, so a tamper probe on an
    # already-exhausted object would only prove exhaustion
    rpB = pol.load_policy({"name": "llm", "model": "m", "rows": rows})
    with pytest.raises(ValueError, match="recorded legal mask"):
        # mask moved (legality law changed) -> REFUSE, not adapt
        rpB.select(TASKER_OBS, ["rover_a", "rover_b", "rover_c", "wait"])
    rpC = pol.load_policy({"name": "llm", "model": "m", "rows": rows})
    with pytest.raises(ValueError, match="obs_sha"):
        # observation law moved (same legal, different obs) -> REFUSE
        rpC.select({**TASKER_OBS, "site": "other_site"}, TASKER_LEGAL)
    rpD = pol.load_policy({"name": "llm", "model": "m", "rows": rows})
    rpD.select(TASKER_OBS, TASKER_LEGAL)
    # ran out of rows -> the trace drifted: REFUSE loudly
    with pytest.raises(ValueError, match="no recorded answer"):
        rpD.select(TASKER_OBS, TASKER_LEGAL)


# ------------------------------------------------- hybrid arbitration

class _StubPPO:
    kind = "ppo"
    checkpoint_sha256 = stats_sha256 = "stub"
    origin = "stub"
    policy_id = "ppo:stub"

    def __init__(self, spec):
        self.spec = spec

    def select(self, obs, legal):
        return "rover_a"                      # the learned arm's pick

    def stats(self):
        return {"kind": "ppo", "stub": True}


def _hybrid(reply, conf_min=None):
    spec = {"name": "hybrid", "ppo_checkpoint": "stub.zip",
            "ppo_stats": "stub.json",
            "endpoint": "http://127.0.0.1:9/v1/chat/completions",
            "model": "gate-stub-model", "retries": 0}
    if conf_min is not None:
        spec["conf_min"] = conf_min
    real = pol.PPOPolicy
    pol.PPOPolicy = _StubPPO                       # no torch in this suite
    try:
        p = pol.load_policy(spec)
    finally:
        pol.PPOPolicy = real
    p.adv.client.transport = _stub_transport([reply])
    return p


@pytest.mark.parametrize("reply,want,arb", [
    # legal + confidence >= min + different pick -> override
    ('{"action": "rover_b", "confidence": 0.9, "reason": "r"}',
     "rover_b", "llm_override"),
    # different pick, confidence below min -> PPO keeps the floor
    ('{"action": "rover_b", "confidence": 0.5, "reason": "r"}',
     "rover_a", "ppo_default"),
    # same pick, confidence above min -> agree
    ('{"action": "rover_a", "confidence": 0.9, "reason": "r"}',
     "rover_a", "agree"),
    # same pick, confidence below min -> agree_below_min (still ppo)
    ('{"action": "rover_a", "confidence": 0.2, "reason": "r"}',
     "rover_a", "agree_below_min"),
    # confidence absent -> NOT an override (silence keeps ppo floor)
    ('{"action": "rover_b", "reason": "no confidence stated"}',
     "rover_a", "ppo_default"),
    # illegal advice -> masked before arbitration even sees it
    ('{"action": "rover_z", "confidence": 1.0, "reason": "r"}',
     "rover_a", "ppo_default"),
])
def test_hybrid_arbitration_verdicts(reply, want, arb):
    p = _hybrid(reply)
    assert p.select(TASKER_OBS, TASKER_LEGAL) == want
    row = p.rows[0]
    assert row["arbitration"] == arb and row["chosen"] == want
    assert row["ppo_action"] == "rover_a"
    assert {"t", "agent", "site", "llm_action", "confidence", "agree"} <= set(row)
    # the ADVISOR never falls back into the chosen column: an unusable
    # advisor is silence, llm_action None (or the raw pick) — never the
    # fallback law's pick presented as the model's advice
    if arb == "ppo_default" and want == "rover_a" and "rover_z" in reply:
        assert row["llm_action"] is None


def test_hybrid_endpoint_down_keeps_ppo():
    p = _hybrid("")                     # stub exhausted -> ConnectionError
    assert p.select(TASKER_OBS, TASKER_LEGAL) == "rover_a"
    assert p.rows[0]["arbitration"] == "ppo_default"
    assert p.rows[0]["llm_action"] is None


def test_hybrid_refuses_without_the_learned_half():
    with pytest.raises(ValueError, match="ppo_checkpoint AND ppo_stats"):
        pol.load_policy({"name": "hybrid",
                         "endpoint": "http://127.0.0.1:9/x", "model": "m"})


# --------------------------------------------------------- load_policy

def test_load_policy_refuses_typos():
    with pytest.raises(ValueError, match="unknown"):
        pol.load_policy({"name": "hm"})
    with pytest.raises(ValueError, match="no law"):
        pol.load_policy({"name": "hybrid", "conf_minn": 0.5})
    # a live llm spec with NO endpoint refuses BEFORE the first HTTP
    with pytest.raises(ValueError, match="endpoint"):
        pol.load_policy({"name": "llm", "model": "m"})


# ------------------------------------------------------------- llm_client

def test_llm_client_refusals():
    with pytest.raises(llm_client.LLMError):
        llm_client.LLMClient("ftp://nope", "m")          # not http(s)

    c = llm_client.LLMClient("http://127.0.0.1:9/x", "m", retries=0)
    c.transport = lambda url, payload, timeout: {"nope": 1}
    with pytest.raises(llm_client.LLMError, match="malformed"):
        c.chat([{"role": "user", "content": "x"}])      # no silent default


# ------------------------------------------------- rover seam (agent.py)

def test_rover_target_policy_inert_by_default_and_notes_when_armed():
    # inert law: x42_rule (no knobs) digests EXACTLY the pinned
    # x1_adaptive run — the shipped roe-2 law is byte-untouched.
    assert Rollout(_load("x42_rule")).run().digest() == PINNED_X1_ADAPTIVE_DIGEST

    # armed law: capture what _target_select feeds the policy and what
    # it notes. Policy here is a GATE stub (choose() is the seam).
    ro = Rollout(_load("x42_rule")).run()
    rover = ro.agents["rover_a"]
    seen = {}

    class _StubChoose:
        def choose(self, obs, legal):
            seen["obs"] = obs
            return "crash_w" if "crash_w" in legal else sorted(legal)[0]

    rover.target_policy = _StubChoose()
    notes = []

    class _Ctx:
        class net:
            ledger = []

        def note(self, klass, rule, **kw):
            notes.append({"klass": klass, "rule": rule, **kw})

    out = rover._target_select(_Ctx(), 300.0, ["cache_e", "crash_w"])
    assert out == "crash_w"
    obs = seen["obs"]
    assert obs["unconfirmed"] == ["cache_e", "crash_w"]
    assert "comms_recent" in obs and "beliefs" in obs and "confirmed" in obs
    assert len(notes) == 1 and notes[0]["rule"] == "rover.target_policy.select"
    assert notes[0]["obs_sha256"] and notes[0]["legal"] == ["cache_e", "crash_w"]
    assert "chosen" in notes[0] and notes[0]["chosen"] == "pursue:crash_w"
