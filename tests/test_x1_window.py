"""the GRANT-WINDOW FALSIFICATION run (DESIGN §12.5 entry 16), pinned.

Entry 15's confound: the adaptive arm == delegated on every sweep cell
EXCEPT timeout40, where it NEVER finishes. Was that the 40 s patience,
or the [10,235) handover landing inside the accepted task's flight? The
run contrasts TWO cells with exactly ONE authored leaf of difference —
the grant window's END (235.0 -> 340.0), checked on the parsed yamls,
not trusted — both carrying the SAME timeout40 axis through the SAME
tools/x1_sweep.run_cell.

Measured (out/x1_window_20261123_122829, all audits clean):
  baseline (window [10,235)): goal NEVER. uav tasks rover_b at 172,
    rover_b ACCEPTS at 173; the drive ends on the marker at 245 — after
    the window closed at 235 — so the rover's execution-time issuer
    check sees issuer_holds_work_action FALSE and refuses its own
    accepted task (refused_work_ok:crash_w, recorded ONCE). The
    re-seated c2's own TASK (sent 240, retry 280) NEVER LANDS — the
    pile that hid the marker also hides rover_b's radio, and nothing
    ever shoves it — then c2's timeout law BANS the only eligible hand
    (320) and the honest terminal row is none_eligible:crash_w.
  variant (window [10,340)): goal t=330 by c2 — the 245 row INVERTS:
    same accepted task, same instant, issuer_holds_work_action TRUE ->
    work_start, work_done at 285, confirm at 330.
  reference (x1_delegated, uav seated THROUGHOUT, same axis): goal
    t=330 — and the SHARPEST fact of the run: the variant's six
    ledgers are BYTE-IDENTICAL to this cell (digest aea8db40…), even
    though its DECLARED map differs outside the window ([0,10) and
    [340,400) seat c2). Remove the handover boundary from the
    mission's decisive span and the two maps trace the SAME run.
The CAUSE is the authority handover boundary inside the in-flight
task's span, not the patience knob — but the variant only OUTRUNS the
boundary (the joule lands at 245, inside [10,340)); nothing about the
law is made safe for a window that ends mid-flight, and the failure is
LEFT STANDING in the baseline cell (DESIGN §12.7 discusses the three
handoff rules — proposal only, nothing implemented).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PINNED_BASELINE = "3723de5d0958e3f6cd4d13d644ab06f1b339afb43fb4ce4b7261645a1e3d2c57"
PINNED_COLLAPSE = "aea8db40a1b9021621ee02a43de7c9683d8a4b5c3d45cbdef08c6ff84697ebaa"  # == delegated timeout40 (out/x1_sweep_20261123_112557)


def test_grant_window_falsification_pinned(tmp_path):
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_window_falsify.py"),
                        "--outdir", str(tmp_path)],
                       capture_output=True, text=True, timeout=600,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "X1_WINDOW_OK" in r.stdout
    cmp = json.load(open(tmp_path / "comparison.json"))

    # the CONTRAST is controlled: parity gate green, and the gate says
    # the baseline cell is byte-for-byte the entry-15 cell (digest),
    # and the COLLAPSE claim (variant == delegated reference) is
    # MEASURED live, not quoted from constants.
    assert cmp["gates"] == {"parity": True,
                            "baseline_digest_pinned": True,
                            "audits_clean": True,
                            "variant_matches_delegated": True}
    assert cmp["cells"]["adaptive"]["row"]["digest"] == PINNED_BASELINE
    assert cmp["cells"]["adaptive_w340"]["row"]["digest"] == \
        cmp["cells"]["delegated"]["row"]["digest"] == PINNED_COLLAPSE

    b, v = cmp["cells"]["adaptive"], cmp["cells"]["adaptive_w340"]
    assert b["row"]["goal_met_s"] is None          # NEVER, kept visible
    assert v["row"]["goal_met_s"] == 330.0
    assert cmp["cells"]["delegated"]["row"]["goal_met_s"] == 330.0

    # the ONE row that inverts, and the fact the rover's OWN note
    # records as its cause: the flag was true, the map unseated the
    # issuer (baseline) / the issuer still held (variant).
    def note(notes, chosen_prefix):
        m = [n for n in notes if n["chosen"].startswith(chosen_prefix)]
        assert len(m) == 1, (chosen_prefix, notes)
        return m[0]

    ref = note(b["view"]["work_authority_notes"], "refused_work_ok")
    assert ref["issuer"] == "uav" and ref["work_ok_flag"] is True \
        and ref["issuer_holds_work_action"] is False
    assert ref["t"] == 245.0
    ws = note(v["view"]["work_authority_notes"], "work_start")
    assert ws["issuer"] == "uav" and ws["issuer_holds_work_action"] is True
    assert ws["t"] == 245.0

    # baseline NEVER starts the work anywhere; variant has NO refusal;
    # the variant ALSO never needed c2's doomed re-tasking rows.
    assert not any(x["chosen"].startswith("work_start")
                   for x in b["view"]["task_work_rows"])
    assert not any(x["chosen"].startswith("refused_work_ok")
                   for x in v["view"]["task_work_rows"])
    assert not any(x["agent"] == "c2" and x["chosen"].startswith("task:")
                   for x in v["view"]["task_work_rows"])
    # c2's own rescue TASK in the baseline never LANDED (the pile hid
    # the hand's radio and the shove that would reopen it never ran):
    assert all(d["landed_at"] is None for d in b["view"]["task_deliveries"]
               if d["frm"] == "c2")

    # seats replayed from the dumped map: at the handover instant the
    # baseline has re-seated c2 while the variant keeps the uav.
    seat = lambda view, leg, t: view["seats"][1][f"{leg}@{t:g}"]
    assert seat(b["view"], "work_action", 235.0) == "c2"
    assert seat(v["view"], "work_action", 235.0) == "uav"
    # ... and at the joule instant the baseline's issuer is UNSEATED:
    seat3 = lambda view, leg: view["seats"][2][f"{leg}@245"]
    assert seat3(b["view"], "work_action") == "c2"
    assert seat3(v["view"], "work_action") == "uav"
