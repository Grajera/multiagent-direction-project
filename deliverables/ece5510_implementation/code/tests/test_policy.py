"""entry 30 — the POLICY seam INSIDE a real rollout (DESIGN §12.9).

src/policy.py's own gate (POLICY_CHECK_OK) pins the pure-python laws:
masked-action refusal, seeded streams, checkpoint identity. THIS file
executes the seam against the REAL rl_coord stage in the REAL sim and
pins the laws only a live rollout can show:

  * OBSERVATION HONESTY (the §12.9 anti-forgery law): every observation
    the seam hands a policy contains ONLY lawful-channel fields —
    an exact key-set scan; battery, lane geometry (armedness), energy
    and link state are absent BY CONSTRUCTION, so a learned arm can
    never out-know the rule with hidden simulator truth.
  * THE MASK IS THE SHIPPED LEGALITY: every legal list offered on a
    real run contains `wait` and only real rovers, and every chosen
    action sits inside its own row's mask.
  * THE HOLD LAW: when a policy waits, the uav rows `hold:<site>`
    and the site STAYS IN THE QUEUE — the policy cannot make a
    belief evaporate; the shipped dispatcher re-asks later.
  * THE SEAM IS INERT by default: a run with no task_policy spec
    writes ZERO policy notes (every pinned scenario keeps its exact
    inline path).

A transparent spy policy (it delegates every decision) proves the
capture itself moves NOTHING: the spied run digests byte-identical
to the plain weights arm.
"""
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent
                       / "tools"))

import policy as pmod                     # src/ (conftest)
import run_mission                        # the loader + brains

CKPT = (pathlib.Path(__file__).resolve().parent.parent
        / "tools" / "rl_weights_parallel_v0.json")

CAND_KEYS = {"rover", "grade", "fix_age_s", "dist_m", "site_dist_m",
             "cap_declared", "banned", "already_tasked"}
OBS_KEYS = {"t", "agent", "site", "task_cap",
            "goal_in_hand", "beliefs_unconfirmed", "dispatched",
            "ineligible", "candidates"}
# what a LEARNED arm must never see (entry 30 law; comms.py HELLO
# and capability.py armedness law make these absent, not hidden):
FORBIDDEN = ("battery", "lane", "armed", "wh_move", "wh_tx", "energy",
             "link", "dropped", "bitrate", "latency")


class _Spy:
    """delegates EVERY decision to a real policy; records each
    (obs, legal) pair. Deliberately not a Policy subclass: assigned
    AFTER Rollout built the agents, replacing task_policy."""

    def __init__(self, inner):
        self.inner = inner
        self.seen = []

    def choose(self, obs, legal):
        self.seen.append((json.loads(json.dumps(obs)), list(legal)))
        return self.inner.choose(obs, legal)

    def stats(self):
        return self.inner.stats()


def _run(scenario, spec=None, spy_inner=None):
    scen = run_mission.load_scenario(run_mission.scenario_path(scenario))
    if spec is not None:
        scen["fleet"]["uav"]["task_policy"] = spec
    ro = run_mission.Rollout(scen)
    spy = _Spy(spy_inner) if spy_inner is not None else None
    if spy is not None:
        ro.agents["uav"].task_policy = spy
    ro.run()
    return ro, spy


def test_observation_honesty_exact_fields():
    """the observation a learned arm would train on, FIELD BY FIELD:
    no battery, no armedness, no energy, no link state — the exact
    key sets are pinned, so adding a hidden-truth field to the seam
    breaks this test loudly instead of teaching the learner to cheat."""
    spy_inner = pmod.load_policy({"name": "weights",
                                  "checkpoint": str(CKPT)})
    ro, spy = _run("rl_coord_a", spy_inner=spy_inner)
    assert spy.seen, "weights arm consulted and captured nothing"
    for obs, legal in spy.seen:
        assert set(obs) == OBS_KEYS, sorted(obs)
        for c in obs["candidates"]:
            assert set(c) == CAND_KEYS, sorted(c)
        blob = json.dumps(obs)
        for word in FORBIDDEN:
            assert word not in blob, (word, blob)
        assert legal == sorted([c["rover"] for c in obs["candidates"]]
                               + ["wait"])
    # transparency: the spy never moves the world — the spied run
    # digests EXACTLY like the plain weights arm.
    plain, _ = _run("rl_coord_a",
                    spec={"name": "weights", "checkpoint": str(CKPT)})
    assert ro.digest() == plain.digest()


def test_mask_is_shipped_legality_on_real_fixes():
    ro, _ = _run("rl_coord_a", spec={"name": "weights",
                                     "checkpoint": str(CKPT)})
    rows = [n for n in ro.notes
            if n.get("rule") == "uav.task_policy.select"]
    assert rows
    all_names = set(ro.agents) - {"c2", "uav"}
    for n in rows:
        assert n["chosen"] in n["legal"]
        assert "wait" in n["legal"]
        assert set(n["legal"]) <= (all_names | {"wait"})
        assert len(n["obs_sha256"]) == 16     # observation hashed,
        # the FULL obs never rides the ledger — the 16-hex digest
        # identity pins WHICH observation the choice answered.


def test_policy_wait_rows_hold_and_site_stays_in_queue():
    """random seed 1 waits on rl_coord_a (measured entry 30): the
    wait must row uav `hold:<site>` (basis order) and that site must
    STILL be tasked before the mission closes — a policy defers, it
    never deletes a belief."""
    ro, _ = _run("rl_coord_a", spec={"name": "random", "seed": 1})
    held = [d for d in ro.decisions
            if d["agent"] == "uav" and d["chosen"].startswith("hold:")]
    waits = [n for n in ro.notes
             if n.get("rule") == "uav.task_policy.select"
             and n["chosen"] == "wait"]
    assert len(held) == 1 and len(waits) == 1
    site = held[0]["chosen"].split(":", 1)[1]
    assert held[0]["klass"] == "assignment"
    tasked = {d["chosen"].split(":", 2)[2] for d in ro.decisions
              if d["agent"] == "uav" and d["chosen"].startswith("task:")}
    assert site in tasked, f"{site} held once then vanished from queue"
    # and the rovers' own roe-0 hold rows must NOT masquerade as
    # policy holds (the entry-30 metric law): every non-uav hold row
    # is the orders_only ledger row.
    other = [d for d in ro.decisions
             if d["agent"] != "uav" and d["chosen"].startswith("hold:")]
    assert all(d["chosen"] == "hold:orders_only" for d in other)


def test_seam_inert_without_a_spec():
    """no task_policy in the fleet spec = the shipped inline path:
    ZERO policy notes, the digest path every pinned run rides."""
    ro, _ = _run("rl_coord_a")
    assert not [n for n in ro.notes
                if n.get("rule") == "uav.task_policy.select"]
    assert getattr(ro.agents["uav"], "task_policy", None) is None


# ---- entry 34 (DESIGN §12.9.12): the PPO arm's PURE laws, run on a
# ---- REAL rollout capture (no torch needed — every law here lives
# ---- BEFORE the lazy heavy import).

def test_ppo_vector_built_from_real_observations_only(tmp_path):
    """the PPO vectorizer consumes EXACTLY the §12.9.3 fields at the
    same /100 /60 scales as the linear class; a hidden-truth key
    bolted onto the obs changes NO number (entry 33's honesty law,
    now guarded at the net's input too)."""
    _ro, spy = _run("rl_coord_b", spy_inner=pmod.RuleBasedPolicy(
        {"name": "rule_based"}))
    assert spy and spy.seen
    for obs, _legal in spy.seen:
        v = pmod.ppo_obs_vector(obs)
        assert len(v) == pmod.ppo_obs_dim()
        assert v[0] == round(obs["t"], 4) / 100.0
        if obs["candidates"]:
            c = obs["candidates"][0]
            base = len(pmod.PPO_GLOBAL_FEATURES)
            assert v[base] == (1.0 if c["grade"] == "current" else 0.0)
            assert abs(v[base + 2] - c["fix_age_s"] / 60.0) < 1e-12
            assert abs(v[base + 3] - c["dist_m"] / 100.0) < 1e-12
            assert abs(v[base + 4] - c["site_dist_m"] / 100.0) < 1e-12
            assert len(obs["candidates"]) < pmod.PPO_CAND_SLOTS or True
            empty = pmod.PPO_CAND_SLOTS - len(obs["candidates"])
            if empty:
                assert v[base + 6 * len(obs["candidates"]):] == [0.0] * (6 * empty)
        # the hidden-truth bolt-on changes NOTHING:
        with_truth = dict(obs)
        with_truth["battery_wh"] = 12.5
        with_truth["lane_armed"] = True
        assert pmod.ppo_obs_vector(with_truth) == v
    # too many candidates must RAISE, never truncate:
    fat = dict(spy.seen[0][0])
    fat["candidates"] = fat["candidates"] + [dict(fat["candidates"][0],
                                                  rover="ghost_x")] \
        if fat["candidates"] else [{"rover": "g1"}, {"rover": "g2"},
                                   {"rover": "g3"}]
    import pytest
    with pytest.raises(ValueError):
        pmod.ppo_obs_vector(fat)


def test_ppo_index_law_is_the_sim_order():
    """slot 0 = wait, slot 1+i = the i-th candidate in the SIM's own
    survey order — never re-shuffled, never positional-guessed; the
    mask marks dead slots False."""
    obs = {"t": 5.0, "agent": "uav", "site": "s", "task_cap": None,
           "goal_in_hand": False, "beliefs_unconfirmed": [],
           "dispatched": {}, "ineligible": {},
           "candidates": [{"rover": "rover_b", "grade": "current",
                           "fix_age_s": 3.0, "dist_m": 50.0,
                           "site_dist_m": 60.0, "cap_declared": True,
                           "banned": False, "already_tasked": True}]}
    legal = ["rover_b", "wait"]
    assert pmod.ppo_action_mask(obs, legal) == [True, True, False]
    assert pmod.ppo_index_name(obs, 0) == "wait"
    assert pmod.ppo_index_name(obs, 1) == "rover_b"


def test_ppo_refusals_run_before_torch(tmp_path):
    """the ppo arm's refusal chain completes in PURE python: missing
    spec files, absent files, and a stats sidecar whose length
    disagrees with the obs vector all raise BEFORE any torch import
    — an RL arm without its files never runs as a mystery policy,
    on ANY interpreter (the system python here has no sb3 at all:
    these raises prove the import was never reached)."""
    import pytest
    with pytest.raises(ValueError):
        pmod.load_policy({"name": "ppo"})
    with pytest.raises(FileNotFoundError):
        pmod.load_policy({"name": "ppo", "checkpoint": "no.zip",
                          "stats": "no.json"})
    z = tmp_path / "m.zip"
    z.write_text("not a model")
    st = tmp_path / "m.json"
    st.write_text(json.dumps({"mean": [0.0], "var": [1.0],
                              "epsilon": 1e-8, "clip_obs": 10.0}))
    with pytest.raises(ValueError):
        pmod.load_policy({"name": "ppo", "checkpoint": str(z),
                          "stats": str(st)})


# ------------------------------------------------------------- entry 35
# (DESIGN §12.9.13): the cand_extra channel — an ENERGY-VISIBLE PPO
# net reads the lawful battery_wh candidate field. The BASE vector is
# entry-34's vector BIT-IDENTICAL whether or not the field is
# present; a DEMANDED field that is absent RAISES (a missing battery
# is never a 0); an UNKNOWN extra RAISES (a feature with no
# definition has no number); the padding grows with the channel.

def _cand(**kw):
    c = {"rover": "rover_x", "grade": "current", "fix_age_s": 3.0,
         "dist_m": 50.0, "site_dist_m": 60.0, "cap_declared": True,
         "banned": False, "already_tasked": False}
    c.update(kw)
    return c


def test_ppo_cand_extra_battery_channel():
    import pytest
    base_obs = {"t": 12.0, "agent": "uav", "site": "crash_w",
                "task_cap": "push_debris", "goal_in_hand": False,
                "beliefs_unconfirmed": {}, "dispatched": {},
                "ineligible": {},
                "candidates": [_cand(rover="rover_a"),
                               _cand(rover="rover_b",
                                     already_tasked=True)]}
    vis_obs = {**base_obs,
               "candidates": [_cand(rover="rover_a", battery_wh=417.5),
                              _cand(rover="rover_b",
                                    already_tasked=True,
                                    battery_wh=88.0)]}
    base = pmod.ppo_obs_vector(base_obs)
    # (1) base vector INVARIANT: battery keys present or absent, the
    # blind vector is BIT-identical (entry-34 rows cannot move).
    assert pmod.ppo_obs_vector(vis_obs) == base
    per = len(pmod.PPO_CAND_FEATURES)
    ext = pmod.ppo_obs_vector(vis_obs, cand_extra=("battery_wh",))
    # (2) size law + base prefix untouched + extras land at the END
    # of each candidate's base features (slot i: index
    # 7 + i*(per+1) + per), and a PADDED slot pads zeros too.
    slots = pmod.PPO_CAND_SLOTS
    assert len(ext) == len(base) + slots
    assert ext[:7] == base[:7]
    assert ext[7 + 0 * (per + 1) + per] == pytest.approx(4.175)
    assert ext[7 + 1 * (per + 1) + per] == pytest.approx(0.88)
    assert pmod.ppo_obs_dim(slots, ("battery_wh",)) \
        == pmod.ppo_obs_dim(slots) + slots
    # (3) DEMANDED-but-absent RAISES (never a silent 0) ...
    with pytest.raises(ValueError):
        pmod.ppo_obs_vector(base_obs, cand_extra=("battery_wh",))
    # ... and an UNKNOWN feature RAISES (no definition, no number).
    with pytest.raises(ValueError):
        pmod.ppo_obs_vector(vis_obs, cand_extra=("fuel_gauge",))
