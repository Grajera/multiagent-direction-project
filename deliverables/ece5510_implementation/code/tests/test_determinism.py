"""the baseline religion, transplanted: two runs of the same script must
be byte-identical — in the comms ledger and in the world's geometry
answers. no RNG anywhere in the sim path."""
import json

import numpy as np

from world import World
from comms import CommsNet, Radio


def scripted_ledger():
    w = World()                                   # the REAL 778-box world
    radios = [Radio("c2", 500, hello_s=2.0),
              Radio("uav", 400, hello_s=2.0),
              Radio("rover_a", 250, hello_s=5.0)]
    net = CommsNet(w, radios, dt=0.1, faults=[
        {"kind": "uplink_cut", "pair": ["c2", "uav"], "at_s": 3.0}])
    pos = {"c2": (-300, 300, 5.0), "uav": (0, 0, 80.0), "rover_a": (60, 40, 2.0)}
    for i in range(1, 61):
        t = i * 0.1
        pos = {k: (v[0] + 0.2 * np.cos(i / 7 + j), v[1] + 0.2 * np.sin(i / 7 + j), v[2])
               for j, (k, v) in enumerate(pos.items())}   # deterministic wobble
        net.step(t, pos)
        if i % 5 == 0:
            net.send("c2", "uav", "ORDER", {"n": i}, t)
            net.send("uav", "rover_a", "REPORT", {"seen": i}, t)
        for name in ("c2", "uav", "rover_a"):
            net.take(name)
    return json.dumps(net.ledger, sort_keys=True)


def test_comms_double_run_is_byte_identical():
    assert scripted_ledger() == scripted_ledger()


def test_digest_survives_different_python_hash_seeds(tmp_path):
    """the in-process double run above CANNOT see this law: two runs in
    ONE process share frozenset hash order whatever the seed. check.py's
    DETERMINISM gate caught a mission whose ledger ORDER depended on
    PYTHONHASHSEED (comms iterated a frozenset link diff); the fix made
    every set iteration sorted. Two FRESH processes, different seeds,
    same digest — or the religion is a lie."""
    import os
    import subprocess
    import sys

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for scen in ("s1_hier_control", "s2_confirm40"):   # the wreck replays
        digs = []                                      # too — world_edits
        for seed in ("3", "998244353"):                # hash order included
            env = dict(os.environ, PYTHONHASHSEED=seed)
            p = subprocess.run(
                [sys.executable, os.path.join(root, "src", "run_mission.py"),
                 "--scenario", scen,
                 "--out", str(tmp_path / f"{scen}_o{seed}")],
                capture_output=True, text=True, env=env)
            assert p.returncode == 0, p.stderr
            digs.append(next(l for l in p.stdout.splitlines()
                             if l.startswith("digest")))
        assert digs[0] == digs[1], scen


def test_world_answers_are_stateless_and_repeatable():
    """LOS from two separately loaded worlds is identical — no hidden
    global state in the geometry layer."""
    a, b = World(), World()
    rng = np.random.default_rng(3)                 # fixed test sample
    for _ in range(60):
        p = tuple(rng.uniform(-450, 450, 3))
        q = tuple(rng.uniform(-450, 450, 3))
        p = (p[0], p[1], float(rng.uniform(0, 200)))
        q = (q[0], q[1], float(rng.uniform(0, 200)))
        assert a.los_blocked(p, q) == b.los_blocked(p, q)
        assert a.ground_at(p[0], p[1]) == b.ground_at(p[0], p[1])
