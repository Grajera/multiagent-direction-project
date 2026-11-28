"""comms.py battery: the laws this project will be audited against —
latency, delivered-exactly-once, range AND occlusion kill links (through
the REAL geom cache), beacons are one-shot, store-and-forward, faults,
partitions, and the send-time-stamped fix law."""
import pytest

from world import World
from comms import CommsNet, Radio


@pytest.fixture(scope="module")
def real():
    return World()


@pytest.fixture()
def flat():
    return World.empty()


def drive(net, pos, ticks, dt=0.1, start=1):
    for i in range(start, start + ticks):
        net.step(i * dt, pos)


# ---------------------------------------------------------------- links

def test_link_range_and_los_with_real_buildings(real):
    import numpy as np
    i = int(np.argmax(real.hi[:, 2] - real.lo[:, 2]))
    mid = (real.lo[i] + real.hi[i]) / 2.0
    span = (real.hi[i][0] - real.lo[i][0]) / 2.0 + 30.0
    assert span * 2 < 400.0
    a = (float(mid[0] - span), float(mid[1]), float(mid[2]))
    b = (float(mid[0] + span), float(mid[1]), float(mid[2]))
    # same two radios, same R: BELOW the roof they can't hear each other,
    # 10 m above the roof they can. the building cuts the radio.
    low = CommsNet(real, [Radio("a", 400, hello_s=1.0), Radio("b", 400, hello_s=0)],
                   dt=0.1)
    drive(low, {"a": a, "b": b}, 40)
    assert low.fix_age("b", "a", 4.0) is None
    assert not any(e["ev"] == "link_up" for e in low.ledger)
    up = float(real.hi[i][2]) + 5.0
    high = CommsNet(real, [Radio("a", 400, hello_s=1.0), Radio("b", 400, hello_s=0)],
                    dt=0.1)
    drive(high, {"a": a[:2] + (up,), "b": b[:2] + (up,)}, 40)
    assert high.fix_age("b", "a", 4.0) is not None


def test_delivered_exactly_once(flat):
    n = CommsNet(flat, [Radio("a", 200), Radio("b", 200)], dt=0.1)
    p = {"a": (0, 0, 1), "b": (100, 0, 1)}
    mids = []
    for i in range(1, 21):
        n.step(i * 0.1, p)
        mids.append(n.send("a", "b", "REPORT", {"i": i}, i * 0.1))
    drive(n, p, 30)
    for m in mids:
        assert sum(1 for e in n.ledger if e["ev"] == "deliver" and e["mid"] == m) == 1
    got = n.take("b")
    assert len(got) == len(mids)
    assert [m.mid for m in got] == mids          # order preserved, none lost


def test_beacons_are_one_shot(flat):
    """HELLO describes NOW: no link at the beacon instant -> nobody ever
    hears that beacon; it does not ride in when the link returns."""
    n = CommsNet(flat, [Radio("u", 150, hello_s=1.0), Radio("r", 150, hello_s=0)],
                 dt=0.1)
    far, near = {"u": (0, 0, 1), "r": (500, 0, 1)}, {"u": (0, 0, 1), "r": (100, 0, 1)}
    drive(n, far, 20)                                    # t 0.1..2.0, out of range
    assert any(e["ev"] == "drop" and e["kind"] == "HELLO"
               and e["dropped"] == "no_link_at_beacon_instant" for e in n.ledger)
    assert n.fix_age("r", "u", 2.0) is None              # heard nothing
    n2 = CommsNet(flat, [Radio("u", 150, hello_s=1.0), Radio("r", 150, hello_s=0)],
                  dt=0.1)
    drive(n2, far, 20)
    drive(n2, near, 16, start=21)                        # link up from t=2.1 to 3.6
    assert n2.fix_age("r", "u", 4.0) is not None         # 3.0 beacon heard
    assert n2.fix_age("r", "u", 4.0) == pytest.approx(1.0)  # stamped at SEND


def test_bitrate_serializes_two_big_msgs(flat):
    n = CommsNet(flat, [Radio("a", 200, bitrate_bps=960.0, latency_s=0.0),
                        Radio("b", 200)], dt=0.1)
    p = {"a": (0, 0, 1), "b": (100, 0, 1)}
    n.step(0.1, p)
    m1 = n.send("a", "b", "REPORT", {"blob": "x" * 480}, 0.1)
    m2 = n.send("a", "b", "REPORT", {"blob": "y" * 480}, 0.1)
    drive(n, p, 30)
    d = {e["mid"]: e["t_delivered"] for e in n.ledger if e["ev"] == "deliver"}
    assert d[m1] is not None and d[m2] >= d[m1] + 480 / 960.0 - 1e-9


def test_partition_events(flat):
    n = CommsNet(flat, [Radio("a", 150), Radio("mid", 150), Radio("b", 150)],
                 dt=0.1, los_terrain=False)
    near = {"a": (0, 0, 1), "mid": (100, 0, 1), "b": (200, 0, 1)}
    drive(n, near, 10)
    splits = [e for e in n.ledger if e["ev"] == "partition" and e["n"] == 2]
    assert not splits
    n.step(1.1, {"a": (0, 0, 1), "mid": (100, 0, 1), "b": (400, 0, 1)})
    drive(n, {"a": (0, 0, 1), "mid": (100, 0, 1), "b": (400, 0, 1)}, 5, start=12)
    assert any(e["ev"] == "partition" and e["n"] == 2 for e in n.ledger)


def test_node_down_silences_a_radio(flat):
    n = CommsNet(flat, [Radio("u", 200, hello_s=0.5), Radio("r", 200)],
                 dt=0.1, faults=[{"kind": "node_down", "radio": "u", "at_s": 1.0}])
    p = {"u": (0, 0, 1), "r": (100, 0, 1)}
    drive(n, p, 30)
    hellos_after = [e for e in n.ledger if e["ev"] == "deliver" and e["kind"] == "HELLO"
                    and e["t_sent"] >= 1.0]
    assert not hellos_after


def test_take_consumes_once(flat):
    n = CommsNet(flat, [Radio("a", 200), Radio("b", 200)], dt=0.1)
    p = {"a": (0, 0, 1), "b": (50, 0, 1)}
    n.step(0.1, p)
    n.send("a", "b", "ORDER", {"go": 1}, 0.1)
    drive(n, p, 10)
    assert len(n.take("b")) == 1
    assert n.take("b") == []


# ---------------------------------------------------------------- entry 35
# hello_battery (DESIGN §12.9.13): the MINIMUM lawful resource
# broadcast. OFF is the shipped law byte-for-byte; ON, battery rides
# the beacon, moves while it drains, and a radio WITHOUT a battery
# says nothing at all (a broadcast with no source is a refusal, never
# a zero).

def test_hello_battery_off_is_the_exact_shipped_key_set(flat):
    n = CommsNet(flat, [Radio("a", 200, hello_s=1.0),
                        Radio("b", 200, hello_s=0)], dt=0.1)
    drive(n, {"a": (0, 0, 1), "b": (50, 0, 1)}, 12)
    hs = [e for e in n.ledger if e["ev"] == "send" and e["kind"] == "HELLO"]
    assert hs, "a hello_s=1.0 radio must beacon inside 12 ticks"
    assert all(set(e["payload"]) == {"who", "pos", "stamped_s"}
               for e in hs)


def test_hello_battery_on_carries_a_moving_level(flat):
    left = {"a": [500.0]}
    # radio b DOES beacon (hello_s=1.0) but has NO battery source:
    # its beacons must stay the shipped key set — silence about
    # battery, never a fabricated 0.
    n = CommsNet(flat, [Radio("a", 200, hello_s=1.0),
                        Radio("b", 200, hello_s=1.0)], dt=0.1,
                 hello_battery=True,
                 battery_left=lambda nm: (left[nm][0]
                                          if nm in left else None))
    pos = {"a": (0, 0, 1), "b": (50, 0, 1)}
    drive(n, pos, 12)                         # t = 0.1 .. 1.2
    left["a"][0] = 417.5                      # the drain is REAL time
    drive(n, pos, 12, start=13)               # t = 1.3 .. 2.4 (the
                                              # clock moves FORWARD)
    a_beacons = [e for e in n.ledger if e["ev"] == "send"
                 and e["kind"] == "HELLO" and e["frm"] == "a"]
    assert len(a_beacons) >= 2
    lv = [e["payload"]["battery_wh"] for e in a_beacons]
    assert lv == [500.0, 417.5], lv           # CURRENT, not stale, not 0
    b_beacons = [e for e in n.ledger if e["ev"] == "send"
                 and e["kind"] == "HELLO" and e["frm"] == "b"]
    assert b_beacons and all(
        "battery_wh" not in e["payload"] for e in b_beacons)
    assert all(set(e["payload"]) == {"who", "pos", "stamped_s"}
               for e in b_beacons)
