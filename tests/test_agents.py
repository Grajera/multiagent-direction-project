"""the three brains, as law: the tier chain c2 -> uav -> rover is only
authority if every link CITES a delivered message (audit), a robot
without a HELLO-fix can never be tasked (range-R discovery), C2's
knowledge is stamped at SEND time (not arrival), the ROE ladder
changes what a rover DOES but never what it REPORTS, and the 40 s
confirm law separates continuous from cumulative on a real
interruption. scenario helpers are reused from the module gates."""
import pytest

from rollout import Rollout
from world import World
from agent import (_one_rover, _confirms, _decisions, _positions_at,
                   CAM_ROVER, site_visible)
from uav import _mini_s1, CAM_UAV


# ---------------------------------------------------------------- fixtures

@pytest.fixture(scope="module")
def mini():
    """the whole hierarchy alive: c2 + uav + rover_a (found, tasked) +
    rover_b (never heard). the gates' mini-s1, once, shared."""
    return Rollout(_mini_s1()).run()


@pytest.fixture(scope="module")
def rung2():
    return Rollout(_one_rover(rover={"roe": 2})).run()


@pytest.fixture(scope="module")
def rung1():
    return Rollout(_one_rover(rover={"roe": 1})).run()


@pytest.fixture(scope="module")
def rung0():
    return Rollout(_one_rover(rover={"roe": 0})).run()


# -------------------------------------------------- the hierarchy chain

def test_mini_s1_audit_clean(mini):
    """every decision in the whole c2->uav->rover chain cites only msgs
    that had LANDED by decision time. this is the whole point of the
    authority ledger."""
    assert mini.audit_decisions() == []


def test_authority_chain_cites(mini):
    d = {a: [x for x in mini.decisions if x["agent"] == a]
         for a in ("uav", "rover_a")}
    acc = [x for x in d["uav"] if x["chosen"].startswith("accept_order")]
    tas = [x for x in d["uav"] if x["chosen"].startswith("task:")]
    cmp = [x for x in d["rover_a"] if x["chosen"].startswith("comply:")]
    assert acc and acc[0]["basis"] == "order" and acc[0]["enabled_by"]
    assert tas and tas[0]["basis"] == "order"
    assert tas[0]["enabled_by"] == acc[0]["enabled_by"]  # cites THE order
    assert cmp and cmp[0]["enabled_by"]
    task_mids = {e["mid"] for e in mini.net.ledger
                 if e["ev"] == "deliver" and e["kind"] == "TASK"}
    assert cmp[0]["enabled_by"][0] in task_mids


def test_intent_precedes_tasking(mini):
    """no dispatch exists before the ORDER lands — the UAV does not act
    on its own judgment about the mission."""
    acc = [x for x in mini.decisions if x["agent"] == "uav"
           and x["chosen"].startswith("accept_order")][0]
    tasks = [e for e in mini.net.ledger if e["ev"] == "send"
             and e["kind"] == "TASK"]
    assert tasks and all(e["t_sent"] >= acc["t"] - 1e-9 for e in tasks)


def test_discovery_law_no_fix_no_task(mini):
    """range-R question answered: tasking requires a HELLO-fix, and a
    robot that never beacons is forever untaskable."""
    led = mini.net.ledger
    hel = [e for e in led if e["ev"] == "deliver" and e["kind"] == "HELLO"
           and e["frm"] == "rover_a" and e["to"] == "uav"]
    tasks_a = [e for e in led if e["ev"] == "send" and e["kind"] == "TASK"
               and e["frm"] == "uav" and e["to"] == "rover_a"]
    assert hel and tasks_a
    assert tasks_a[0]["t_sent"] >= hel[0]["t_sent"]
    assert not [e for e in led if e["ev"] == "send" and e["kind"] == "TASK"
                and e["to"] == "rover_b"]


def test_relay_is_agent_work(mini):
    """store-and-forward bridges a TEMPORARY gap only; rover->c2 has no
    link ever, so the UAV must re-send (multihop) with a standing-orders
    decision citing the msg it carries."""
    led = mini.net.ledger
    first = [e for e in led if e["ev"] == "deliver" and e["frm"] == "rover_a"
             and e["kind"] == "REPORT"][0]
    assert first["t_delivered"] > first["t_sent"] + 0.1  # queued, rode the link
    fwd = [x for x in mini.decisions if x["agent"] == "uav"
           and x["chosen"].startswith("forward:")]
    assert fwd and all(x["basis"] == "standing" and x["enabled_by"]
                       for x in fwd)
    assert [e for e in led if e["ev"] == "send" and e["frm"] == "uav"
            and e["kind"] == "REPORT" and e["to"] == "c2"
            and "relays" in e["payload"]]


def test_c2_belief_stamped_at_send(mini):
    """the rover SAW at t=1; radio hops add latency; C2's belief keeps
    1.0 — latency cannot re-age knowledge."""
    assert mini.agents["c2"].belief["crash_x"]["seen_s"] == 1.0
    acc = [x for x in mini.decisions if x["agent"] == "c2"
           and x["klass"] == "confirm_accept"]
    assert len(acc) == 1 and acc[0]["basis"] == "own"  # first confirm wins


def test_aerial_confirm_backed_by_geometry(mini):
    """the UAV's own 40 s aerial lock survives re-running cam_sees at
    EVERY tick of the credited window (the CONFIRM_LAW check, tier 2)."""
    ucon = [x for x in mini.decisions if x["agent"] == "uav"
            and x["chosen"].startswith("confirmed:")][0]
    w = World.empty()
    posn = _positions_at(mini, "uav")
    tc = ucon["t"]
    assert 51 <= tc <= 53
    pts = [p for tt, p in posn.items() if tc - 40.0 <= tt <= tc + 1e-9]
    assert pts and all(site_visible(w, CAM_UAV, p, (0.0, 0.0, 0.6))
                       for p in pts)


def test_brains_double_digest_empty(mini):
    assert Rollout(_mini_s1()).run().digest() == mini.digest()


def _mini_s1_real(mission_s=30.0):
    scen = _mini_s1(mission_s=mission_s)
    scen["world"] = {}                       # World defaults: real terrain + AABBs
    return scen


def test_brains_double_digest_real_world():
    """the whole hierarchy over the REAL 778-box map (terrain LOS
    decides every link): positions/energy/decisions/ledger replay byte
    identical with brains in the loop."""
    assert (Rollout(_mini_s1_real()).run().digest()
            == Rollout(_mini_s1_real()).run().digest())


# ------------------------------------------------------- the ROE ladder

def test_rung2_acts_on_own_basis(rung2):
    saw = [x for x in _decisions(rung2) if x["chosen"].startswith("saw:")]
    pur = [x for x in _decisions(rung2) if x["chosen"].startswith("pursue:")]
    con = [x for x in _decisions(rung2) if x["chosen"].startswith("confirmed:")]
    assert saw and saw[0]["t"] == 1.0 and saw[0]["basis"] == "own"
    assert pur and pur[0]["basis"] == "own" and pur[0]["enabled_by"] is None
    conf = _confirms(rung2)
    assert len(conf) == 1 and abs(conf[0]["t_sent"] - 41.0) < 1e-6
    assert con and con[0]["basis"] == "own"


def test_rung0_reports_but_never_acts(rung0):
    """ROE gates ACTION, never REPORTING: the eyes belong to the
    hierarchy even at rung 0 — but it never moves toward the site."""
    sends = [e for e in rung0.net.ledger if e["ev"] == "send"
             and e["frm"] == "rover" and e["kind"] == "REPORT"]
    assert sends and all((e["payload"] or {}).get("note") == "contact"
                         for e in sends)
    assert not _confirms(rung0)
    hold = [x for x in _decisions(rung0) if x["chosen"].startswith("hold:")]
    assert hold and hold[0]["basis"] == "standing"
    pts = {(round(k, 1), p) for k, p in _positions_at(rung0, "rover").items()}
    assert {p for _, p in pts} == {(20.0, 0.0, 2.0)}     # frozen: never moved


def test_rung1_granted_acts_by_citation(rung1):
    """rung 1 ASKS; when the answer grants, the rover acts on basis
    order citing the ANSWER — leeway by permission, not by default."""
    q = [x for x in _decisions(rung1) if x["chosen"].startswith("ask:")]
    pur = [x for x in _decisions(rung1) if x["chosen"].startswith("pursue:")]
    assert q and q[0]["basis"] == "own"
    ans_mids = {e["mid"] for e in rung1.net.ledger
                if e["ev"] == "deliver" and e["kind"] == "ANSWER"}
    assert pur and pur[0]["basis"] == "order" and pur[0]["enabled_by"]
    assert pur[0]["enabled_by"][0] in ans_mids
    assert _confirms(rung1)


# ----------------------------------------- the 40 s law, two flavors

AWAY_BACK = [{"at_s": 21, "to": "rover", "kind": "TASK",
              "payload": {"site": "decoy", "pos": [60.0, 0.0, 0.6]}},
             {"at_s": 51, "to": "rover", "kind": "TASK",
              "payload": {"site": "crash_x", "pos": [0.0, 0.0, 0.6]}}]
TWO_SITES = [{"name": "crash_x", "kind": "crash", "pos": [0.0, 0.0]},
             {"name": "decoy", "kind": "crash", "pos": [60.0, 0.0]}]


def test_confirm_law_continuous_vs_cumulative():
    """SAME scripted interruption (ordered away at 21, back at 51):
    continuous restarts the lock (confirms at 92), cumulative banks the
    20 s held before the gap (confirms at 72). and the 29 s decoy stare
    confirms NOTHING under either law — the law is about the real
    marker, and the order that moved the camera is what breaks it."""
    cont = Rollout(_one_rover(sites=TWO_SITES,
                              director={"script": AWAY_BACK},
                              rover={"roe": 2, "lock_law": "continuous"})).run()
    cum = Rollout(_one_rover(sites=TWO_SITES,
                             director={"script": AWAY_BACK},
                             rover={"roe": 2, "lock_law": "cumulative"})).run()
    c1 = _confirms(cont)
    c2 = _confirms(cum)
    assert len(c1) == 1 and abs(c1[0]["t_sent"] - 92.0) < 1e-6
    assert len(c2) == 1 and abs(c2[0]["t_sent"] - 72.0) < 1e-6
    for ro in (cont, cum):
        assert not [e for e in ro.net.ledger if e["ev"] == "send"
                    and (e.get("payload") or {}).get("site") == "decoy"
                    and e["kind"] == "REPORT"
                    and e["payload"].get("note") == "confirm"]
        assert ro.audit_decisions() == []
