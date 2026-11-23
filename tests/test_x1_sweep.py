"""the x1 PARAMETER SWEEP entry point (entry 14; PARAMETER AXES added
2026-11-23) must keep its promise: the shipped cells re-digest the
pinned three hashes — the proof that the sweep's mutations (faults
SUBTRACTED, axis values EDITED, instrument ON) never touched a shipped
path. Run cheap (--quick = the three shipped cells); the full sweep is
pinned in a second test so the measured AXES cannot drift silently.

The goal times the sweep MEASURED (2026-11-23, RUN.md carries the
table):
  centralized  t=180 in ALL FOUR fault conditions — its ORDER was pre-
               authorized before the cut, so comms costs it NOTHING;
               and its digest does NOT move under age*/timeout* axes
               (c2 tasks on its OWN fresh fix — those knobs are inert
               for this arm; hello5 170 / hello30 200 is the beacon-
               FRESHNESS curve moving the ORDER);
  delegated    shipped 290 | cut_only 200 | dead_a_only 120 |
               clean_sky 120 — the two faults COMBINE for +170 s;
               either alone costs 80 s or nothing (the timeout rescue
               re-picks rover_b instantly when only the hand died);
               the ANSWER-timeout axis costs/BUYS the doomed-task
               rescue almost exactly at its own value (270/290/330 at
               t10/ship/40 — medlat 11.4/21.4/41.4); age15 SKIPS the
               doomed task entirely and lands 250 (stricter freshness
               is FASTER here — a measured fact, not a tuned one);
  adaptive     identical to delegated on every cell EXCEPT timeout40,
               where it NEVER finishes: the slow rescue delivers
               uav-issued work to rover_b AFTER the grant window
               [10,235) expires, the work law obeys the issuer's
               CURRENT hold, so the rover refuses its own accepted
               task (note rover.work_authority_check refused_work_ok)
               and c2's own rescue then hits a banned stale rover_b.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PINNED = {
    "centralized": "2d091e6918e2c1622a738932834a5465accd9e79f085d9444b212cd9182b5f25",
    "delegated": "87173d8e68a8d3bf2a8023d3e63001cb518255dbe3e60dc4d0b3f0cbf7aeccd4",
    "adaptive": "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef",
}
# goal times of the axis cells, measured 2026-11-23 (out/x1_sweep_
# 20261123_112557) — pinned so an axis finding can never move silently:
GOALS = {
    ("centralized", "hello5"): 170, ("centralized", "hello30"): 200,
    ("centralized", "age15"): 180, ("centralized", "age60"): 180,
    ("centralized", "timeout10"): 180, ("centralized", "timeout40"): 180,
    ("delegated", "hello5"): 290, ("delegated", "hello30"): 250,
    ("delegated", "age15"): 250, ("delegated", "age60"): 290,
    ("delegated", "timeout10"): 270, ("delegated", "timeout40"): 330,
    ("adaptive", "hello5"): 290, ("adaptive", "hello30"): 250,
    ("adaptive", "age15"): 250, ("adaptive", "age60"): 290,
    ("adaptive", "timeout10"): 270, ("adaptive", "timeout40"): None,
}


def test_sweep_quick_proof_three_pinned_matches(tmp_path):
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_sweep.py"),
                        "--quick", "--outdir", str(tmp_path)],
                       capture_output=True, text=True, timeout=600,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "X1_SWEEP_OK" in r.stdout
    assert r.stdout.count("PINNED-MATCH") == 3
    # exit-0 already PROVES all three shipped digests matched the
    # pinned trio (the tool refuses with 1 otherwise) — and that the
    # notes rode along without moving a single hash (instrument is on
    # in every cell).
    lines = [ln for ln in r.stdout.splitlines() if "shipped" in ln]
    assert len(lines) == 3 and all("audit clean" in ln for ln in lines)


def test_full_sweep_axis_findings_pinned(tmp_path):
    """the 30-cell sweep re-runs and the measured AXES re-measure —
    goal times, the adaptive/timeout40 honest NEVER, and the
    centralized arm's INERT knobs (digest literally identical to the
    shipped hash under age*/timeout*). Also runs the charts gate on
    the same dir (charts are a VIEW of these rows)."""
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_sweep.py"),
                        "--outdir", str(tmp_path)],
                       capture_output=True, text=True, timeout=900,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    import json
    rows = {(x["arm"], x["condition"]): x
            for x in json.load(open(tmp_path / "summary.json"))["rows"]}
    assert len(rows) == 30
    for (arm, cond), goal in GOALS.items():
        assert rows[(arm, cond)]["goal_met_s"] == goal, (arm, cond)
    # the centralization knobs are INERT for the centralized arm:
    for cond in ("age15", "age60", "timeout10", "timeout40"):
        assert rows[("centralized", cond)]["digest"] == PINNED["centralized"]
    # the timeout axis buys/blocks the doomed-task rescue monotonically
    med = lambda a, c: rows[(a, c)]["decision_latency_s"]["med"]
    assert med("delegated", "timeout10") < med("delegated", "shipped") \
        < med("delegated", "timeout40")
    # comms overhead tracks the beacon interval (hello30 tx < shipped <
    # hello5 — same law the RUN.md table records):
    tx = lambda a, c: rows[(a, c)]["tx_bytes"]
    assert tx("delegated", "hello30") < tx("delegated", "shipped") \
        < tx("delegated", "hello5")
    c = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "viz", "x1_charts.py"),
                        "--check", str(tmp_path)],
                       capture_output=True, text=True, timeout=120,
                       cwd=ROOT)
    assert c.returncode == 0 and "CHARTS_OK" in c.stdout, c.stdout + c.stderr
