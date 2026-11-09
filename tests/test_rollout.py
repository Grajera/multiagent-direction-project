"""rollout.py battery: the mission loop's laws — double-run digest
identical (in the empty demo world AND through the real 778-box world),
the energy law (never negative, ledger balances, tx Wh == real sends,
capped death draw recorded), the dead-robot consequences (frozen,
silent, SHUTDOWN record), the relay chain, and the decision audit."""
import os

import pytest

from world import World
from rollout import Rollout, _demo


@pytest.fixture(scope="module")
def ro():
    return Rollout(_demo()).run()


def test_double_digest_identical_empty_world(ro):
    assert ro.digest() == Rollout(_demo()).run().digest()


def test_double_digest_identical_real_world():
    """the determinism law against the REAL map: real terrain LOS
    decides every link, positions/energy/decisions still replay byte
    for byte."""
    scen = {"mission_s": 30, "dt_s": 0.1, "world": {}, "faults": [],
            "fleet": {
                "c2": {"start": [-300, 300, 5], "tempo_s": 5, "speed_m_s": 0,
                       "periodic": ["ORDER", "uav"],
                       "radio": {"r_m": 1500, "hello_s": 2}},
                "uav": {"start": [-280, 290, 120], "tempo_s": 1, "speed_m_s": 10,
                        "move_mode": "hover", "battery_wh": 500,
                        "draw_w": {"idle": 20, "hover": 140, "tx_wh_per_msg": 0.05},
                        "route": [[-240, 260, 120], [-300, 240, 120]],
                        "radio": {"r_m": 450, "hello_s": 3}},
                "rover_a": {"start": [-270, 280, 2], "tempo_s": 1,
                            "speed_m_s": 2.0, "battery_wh": 600,
                            "draw_w": {"idle": 15, "drive": 120,
                                       "tx_wh_per_msg": 0.02},
                            "route": [[-300, 250, 2]],
                            "radio": {"r_m": 250, "hello_s": 4}}}}
    a, b = Rollout(scen).run(), Rollout(scen).run()
    assert a.digest() == b.digest()
    assert len(a.positions) == 300 * 3 and len(a.energy) == 300 * 2


def test_energy_ledger_balances_and_never_negative(ro):
    assert all(r["wh_left"] >= 0 for r in ro.energy)
    for n, bat in ro.batteries.items():
        spent = sum(r["wh_move"] + r["wh_tx"] for r in ro.energy
                    if r["name"] == n)
        assert spent == pytest.approx(bat.capacity - bat.left, abs=1e-6)
        sends = sum(1 for e in ro.net.ledger
                    if e["ev"] == "send" and e["frm"] == n)
        assert sends == sum(r["tx_n"] for r in ro.energy if r["name"] == n)


def test_death_is_capped_shut_down_frozen_and_silent(ro):
    dead = next(s for s in ro.shutdowns if s["name"] == "rover_a")
    rows = [r for r in ro.energy if r["name"] == "rover_a"]
    assert any(r["capped"] and r["wh_left"] == 0.0 for r in rows)
    after = [r for r in ro.positions if r["name"] == "rover_a" and r["t"] > dead["t"]]
    assert after and len({(r["x"], r["y"], r["z"]) for r in after}) == 1
    assert not [e for e in ro.net.ledger if e["ev"] == "deliver"
                and e["frm"] == "rover_a" and e["t_sent"] > dead["t"]]


def test_relay_chain_and_decision_audit(ro):
    assert ro.audit_decisions() == []
    rel = [e for e in ro.net.ledger if e["ev"] == "deliver"
           and e["kind"] == "RELAY" and e["to"] == "rover_a"]
    assert rel, "c2 ORDER -> uav inbox -> RELAY delivered to rover_a"
    cites = [d for d in ro.decisions if d["agent"] == "uav"]
    assert cites and all(d["basis"] == "standing" and d["enabled_by"] for d in cites)


def test_tempo_clock_hits_once_per_period(ro):
    n_orders = sum(1 for e in ro.net.ledger
                   if e["ev"] == "send" and e["frm"] == "c2" and e["kind"] == "ORDER")
    assert n_orders == int(ro.mission_s // ro.agents["c2"].tempo_s)


def test_dump_writes_the_ledger_files(ro, tmp_path):
    ro.dump(str(tmp_path / "run1"))
    for what in ("positions", "energy", "decisions", "comms"):
        path = tmp_path / "run1" / f"{what}.jsonl"
        assert os.path.getsize(path) > 0
