"""the x1 PARAMETER SWEEP entry point (entry 14) must keep its promise:
the shipped cells re-digest the pinned three hashes — the proof that
the sweep's mutations (faults SUBTRACTED, instrument ON) never touched
a shipped path. Run cheap (--quick = the three shipped cells); the full
12-cell sweep is a research run, not a unit test.

The goal times the sweep MEASURED (2026-11-23, RUN.md carries the
table):
  centralized  t=180 in ALL FOUR conditions — its ORDER was pre-
               authorized before the cut, so comms costs it NOTHING;
  delegated    shipped 290 | cut_only 200 | dead_a_only 120 |
               clean_sky 120 — the two faults COMBINE for +170 s;
               either alone costs 80 s or nothing (the timeout rescue
               re-picks rover_b instantly when only the hand died);
  adaptive     identical to delegated except under the shipped pair
               (grant window only moves when both faults bite).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_sweep_quick_proof_three_pinned_matches():
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_sweep.py"),
                        "--quick"],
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
