"""entry 49 — bounded delegation laws (DESIGN §12.17).

The brief's contribution, made permanent: A REAL, ENFORCEABLE
DISTINCTION between following orders and exercising delegated
autonomy. This file pins, in pytest (a fresh clone runs every one):

1. the x49 FAMILY law (tools/e49_cert.check_family — the same guard
   the grid cert runs): byte-identity to the builder, the DECLARED
   flat diffs, the declared three grant records (probes minus/with
   their one knob), roe 0 everywhere, seams DARK, and every member's
   authority block PARSED under authority.py's laws while four
   forgeries of the grant shape are REFUSED per cell;
2. the GRANT SEMANTICS: delegation()/grant_for() half-open windows,
   site scope, and holds() UNTOUCHED — a grantee never holds its
   class by tier, and map_at is byte-identical with or without the
   records (the additive law the A/B digest anchors ride);
3. the RUNTIME pair on planted occluders (the micro-world of the
   agent gate): the SAME body/map/world, ONLY the record differing —
   granted: self_task(basis grant) + walk + grant-basis work_start +
   ONE ledgered world edit; ungranted: NOTHING; capped site: physics
   refuses with the grant LIVE; expired window: refused_grant_expired
   and no joule; 80 Wh pack vs an 80 Wh bill: the GAUGE refuses while
   the grant is live (capability/battery laws independent of
   authority — the brief's §2/§5);
4. the DUMP-SIDE tamper laws on the REAL x49_e_C run: the clean dump
   passes check.check_authority (every grant-basis row re-derived
   from the saved records + fleet data + the energy ledger's own
   wh_left), while (a) deleting the grant record behind a real
   grant-basis work_start, (b) relabeling a record's issuer to the
   grantee (a smuggled self-grant), (c) forging a self_task row into
   the grant-free x49_e_B dump, and (d) forging a release_grant row,
   each FAIL the gate. Enforcement is measured, never described;
5. the ANCHORS, unconditionally in-process: x49_e_B digests BYTE-
   EQUAL to x48_e_B (itself the pinned x47_c row via test_x48), and
   x49_*_A digests equal x48_*_A0 — the grant mechanism is ADDITIVE:
   a map that read grants would move these digests.
"""
import copy
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import check                      # noqa: E402
import run_mission                # noqa: E402
import authority                  # noqa: E402
import e49_cert                   # noqa: E402
import yaml                       # noqa: E402


def _run(tmp_path, name):
    # the test_x48 pattern: the LOADER + check._run_to, in-process —
    # no subprocess, no argv assumptions (a phantom-runner slip here
    # would test nothing but the shell).
    scen = run_mission.load_scenario(run_mission.scenario_path(name))
    out = tmp_path / name
    check._run_to(scen, str(out))
    return str(out)


def test_family_law_on_disk():
    fails = []
    e49_cert.check_family(fails)
    assert not fails, fails


def test_grant_semantics_half_open_scoped_additive():
    d = yaml.safe_load((ROOT / "scenarios" / "x49_e_C.yaml").read_text())
    pol = authority.resolve(d["authority"])
    assert pol.map_at(0.0)["work_action"] == "uav"
    assert pol.map_at(399.9)["assignment"] == "uav"
    # additive law: the SAME map without the records is BYTE-equal at
    # every sampled t — the A/B digest anchors re-state this at scale:
    bare = authority.resolve({k: v for k, v in d["authority"].items()
                              if k != "agent_grants"})
    for t in (0.0, 9.0, 100.0, 399.9, 400.0, 1000.0):
        assert pol.map_at(t) == bare.map_at(t)
    # scope + half-open + name:
    assert pol.grant_for("rover_a", "work_action", "crash_n", 9.0)
    assert pol.grant_for("rover_a", "work_action", "crash_n", 399.99)
    assert pol.grant_for("rover_a", "work_action", "crash_n", 400.0) is None
    assert pol.grant_for("rover_a", "work_action", "crash_t", 9.0) is None
    assert pol.grant_for("rover_b", "work_action", "crash_n", 9.0) is None
    assert len(pol.delegation("rover_a", 9.0)) == 2      # watch+clear
    assert pol.delegation("rover_b", 400.0) == ()
    # holds() UNTOUCHED: the grantee never holds by tier:
    assert not pol.holds("rover_a", "rover", "work_action", t=9.0)
    assert pol.holds("uav", "uav", "work_action", t=9.0)


def test_parse_time_refusals_on_the_x49_map():
    base = yaml.safe_load(
        (ROOT / "scenarios" / "x49_e_C.yaml").read_text())["authority"]
    g0 = dict(base["agent_grants"][0])

    def blk(extra):
        b = dict(base)
        b["agent_grants"] = list(base["agent_grants"]) + [extra]
        return b

    for why, g in [
        ("self-grant", dict(g0, id="x1", issuer=g0["agent"])),
        ("non-delegable class", {"id": "x2", "agent": "rover_a",
                                 "issuer": "uav", "klass": "mission_goal",
                                 "sites": ["crash_n"],
                                 "window_s": [0.0, 10.0]}),
        ("empty scope", dict(g0, id="x3", sites=[])),
        ("undeclared site", dict(g0, id="x4", sites=["crash_z"])),
        ("overlap", dict(g0, id="x5")),
        ("dup id", dict(g0)),
        ("reversed window", dict(g0, id="x6", window_s=[10.0, 5.0])),
        ("trigger key (a comms-gated grant is UNBUILDABLE)",
         dict(g0, id="x7", at_s=0.0)),
        ("tier grantee", dict(g0, id="x8", agent="uav")),
    ]:
        try:
            authority.resolve(blk(g))
            raise AssertionError(f"FORGERY ACCEPTED: {why}")
        except (NotImplementedError, ValueError):
            pass


def test_runtime_pair_granted_vs_ungranted():
    """the ENTRY's pair, on planted occluders: same body, same map,
    ONLY the record differs (the agent gate's fixture world)."""
    from rollout import Rollout
    from agent import _one_rover
    cap = [[-0.5, -0.5, 1.0], [0.5, 0.5, 1.6]]
    wall = [[1.1, -0.5, 0.0], [1.3, 0.5, 5.0]]

    def gscene(grants, **rovers):
        return _one_rover(
            mission_s=100.0,
            sites=rovers.pop("sites", [{"name": "crash_o",
                                        "kind": "crash",
                                        "pos": [0.0, 0.0]}]),
            world={"empty": True, "boxes": [cap, wall]},
            rover=dict({"roe": 0,
                        "work": {"push_debris": {"secs": 40.0, "wh": 80.0}},
                        "work_action": {"kind": "push_debris",
                                        "secs": 40.0, "lane_r_m": 12.0}},
                       **rovers),
            authority_agent_grants=[dict(x) for x in grants])

    g1 = {"id": "g_clear", "agent": "rover", "issuer": "uav",
          "klass": "work_action", "sites": ["crash_o"],
          "window_s": [0.0, 100.0]}
    ro = Rollout(gscene([g1])).run()
    st = [d for d in ro.decisions if d["chosen"] == "self_task:crash_o:delegated"]
    ws = [d for d in ro.decisions if d["chosen"].startswith("work_start:")]
    assert st and st[0]["basis"] == "grant" and st[0]["t"] == 1.0
    assert ws and ws[0]["basis"] == "grant" and ws[0]["enabled_by"] is None
    assert len(ro.world_edits) == 1 and ro.world_edits[0]["boxes"] == [0, 1]
    assert ro.audit_decisions() == []

    un = Rollout(gscene([])).run()
    assert un.decisions == [] and un.world_edits == []
    assert not [r for r in un.energy if r["mode"] == "push_debris"]

    capped = Rollout(gscene([g1], sites=[
        {"name": "crash_o", "kind": "crash", "pos": [0.0, 0.0],
         "task_cap": "survey"}])).run()
    rf = [d for d in capped.decisions
          if d["chosen"] == "refused_delegated:crash_o"]
    assert len(rf) == 1 and not capped.world_edits       # physics NO

    # expiry, TWO measured shapes (the agent gate's fixtures, re-run
    # here): with an ASSIGNMENT record still live, the walk proceeds
    # and the shovel-point belt REFUSES at the joule instant
    # (refused_grant_expired); with ONLY the work record, expiry
    # manifests as release_grant at the window edge — the intent dies
    # before the walk does, and no joule is ever attempted:
    watch = {"id": "g_watch", "agent": "rover", "issuer": "uav",
             "klass": "assignment", "sites": ["crash_o"],
             "window_s": [0.0, 100.0]}
    expired = Rollout(gscene([watch, dict(g1, window_s=[0.0, 6.0])])).run()
    assert any(d["chosen"] == "refused_grant_expired:crash_o"
               for d in expired.decisions)
    assert not [d for d in expired.decisions
                if d["chosen"].startswith("work_start:")]
    released = Rollout(gscene([dict(g1, window_s=[0.0, 6.0])])).run()
    rel = [d for d in released.decisions
           if d["chosen"] == "release_grant:crash_o"]
    assert len(rel) == 1 and rel[0]["klass"] == "assignment" \
        and 6.0 <= rel[0]["t"] < 7.0                  # half-open edge
    assert not any(d["chosen"] == "refused_grant_expired:crash_o"
                   for d in released.decisions)
    assert not released.world_edits

    broke = Rollout(gscene([g1], battery_wh=80.0)).run()
    assert len([d for d in broke.decisions
                if d["chosen"] == "refused_delegated:crash_o"]) == 1
    assert not broke.world_edits                         # the PACK says no


def test_dump_authority_enforced_not_described(tmp_path):
    d0 = check.load_run(_run(tmp_path, "x49_e_C"))
    ok, msg = check.check_authority(d0)
    assert ok, msg                          # the clean C dump passes

    # (a) delete the record that authorized a REAL grant-basis
    #     work_start: the row stands, its paper is gone.
    d1 = copy.deepcopy(d0)
    w = next(r for r in d1["decisions"]
             if r["chosen"].startswith("work_start:")
             and r.get("basis") == "grant")
    site = w["chosen"].split(":")[2]
    d1["scen"]["authority_agent_grants"] = [
        g for g in d1["scen"]["authority_agent_grants"]
        if not (g["agent"] == w["agent"] and g["klass"] == "work_action"
                and site in g["sites"])]
    ok, msg = check.check_authority(d1)
    assert not ok, f"grant-less grant-basis work PASSED: {msg}"

    # (b) relabel a record's ISSUER to the grantee (self-grant saved
    #     into the scenario after the run):
    d2 = copy.deepcopy(d0)
    d2["scen"]["authority_agent_grants"][1]["issuer"] = \
        d2["scen"]["authority_agent_grants"][1]["agent"]
    ok, msg = check.check_authority(d2)
    assert not ok, f"dumped self-grant PASSED: {msg}"

    # (c) forge a self_task row into the GRANT-FREE twin:
    dB = check.load_run(_run(tmp_path, "x49_e_B"))
    okB, msgB = check.check_authority(dB)
    assert okB, msgB
    d3 = copy.deepcopy(dB)
    d3["decisions"].append({
        "t": 1.0, "agent": "rover_a", "klass": "assignment",
        "chosen": "self_task:crash_n:delegated", "decided_by": "rover_a",
        "basis": "grant", "enabled_by": None, "comms": "00000000"})
    ok, msg = check.check_authority(d3)
    assert not ok, f"forged self_task on a grant-free map PASSED: {msg}"

    # (d) forge a release_grant row (a delegation dying that was never
    #     born):
    d4 = copy.deepcopy(d0)
    d4["decisions"].append({
        "t": 55.0, "agent": "rover_b", "klass": "assignment",
        "chosen": "release_grant:crash_s", "decided_by": "rover_b",
        "basis": "own", "enabled_by": None, "comms": "00000000"})
    ok, msg = check.check_authority(d4)
    assert not ok, f"forged release_grant PASSED: {msg}"

    # (e) a grant-basis row DRESSING an order's cite (mid beside
    #     basis grant) or the inverse (basis order, no cite):
    d5 = copy.deepcopy(d0)
    w5 = next(r for r in d5["decisions"]
              if r["chosen"].startswith("work_start:")
              and r.get("basis") == "grant")
    w5["enabled_by"] = ["m000012"]
    ok, msg = check.check_authority(d5)
    assert not ok, f"grant basis citing a msg PASSED: {msg}"


def test_anchor_digests_additive_grants(tmp_path):
    """x49's A/B arms are x48's bytes + variant: their digests must be
    BYTE-IDENTICAL to the committed twins' rows — if the grant
    mechanism leaked into a map that must not read it, this moves."""
    for a, b in (("x49_e_B", "x48_e_B"), ("x49_e_A", "x48_e_A0"),
                 ("x49_l_B", "x48_l_B"), ("x49_n_A", "x48_n_A0")):
        da = check.digest_from_rows(check.load_run(_run(tmp_path, a)))
        db = check.digest_from_rows(check.load_run(_run(tmp_path, b)))
        assert da == db, (a, b, da, db)


def test_grants_are_comms_blind_config_data():
    """the e/l/n C twins carry IDENTICAL grant records: the window is
    scenario DATA; a comms condition can never open or close one (the
    repo's comms/authority law, entry-48's stated boundary)."""
    blocks = {}
    for c in ("e", "l", "n"):
        d = yaml.safe_load((ROOT / "scenarios" / f"x49_{c}_C.yaml")
                           .read_text())
        blocks[c] = d["authority"]
    assert blocks["e"]["agent_grants"] == blocks["l"]["agent_grants"] \
        == blocks["n"]["agent_grants"]
    for c in blocks:
        pol = authority.resolve(blocks[c])
        assert pol.grant_for("rover_a", "work_action", "crash_n", 50.0) \
            and pol.grant_for("rover_a", "work_action", "crash_n", 101.0)
