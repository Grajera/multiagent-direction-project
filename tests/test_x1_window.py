"""the GRANT-WINDOW FALSIFICATION run (DESIGN §12.5 entry 16) and its
entry-17 FOLLOW-UPS — the window-END band sweep and the revocation
law — all pinned.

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


def test_window_end_band_pinned(tmp_path):
    """entry 17 band sweep: grant-window END moved across
    {200, 220, 235, 244, 245, 260}, timeout40 fixed, everything else
    byte-identical. MEASURED (out/x1_window_band_20261123_144606):
    the flip is TWOFOLD —
      ends <=220 SUCCESS (330): c2 re-seats while the hand is still
        mid-drive and IN RADIO REACH — its TASK LANDS, the hand swaps
        issuer, the joule at 245 is lawful under c2;
      ends {235, 244, 245} NEVER: the hand parks ~244.5 INSIDE the
        pile's radio shadow before c2's next tasking grid act (250)
        — the refusal at 245 then locks it (win235 IS the entry-15
        cell, digest-pinned inside the tool as an in-band anchor);
      end 260 SUCCESS (330): the uav is still seated AT the joule
        instant. win245 vs win260 replays the HALF-OPEN window law at
        the exact boundary: for [10,245) the seat is uav at 244.999
        and GONE at 245.0 (refusal at 245.0); for [10,260) it is uav
        at 245.0 (work_start at 245.0). A closed-window reading of
        the grant would have made 245 succeed — it does not.
    """
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_window_falsify.py"),
                        "--band", "--outdir", str(tmp_path)],
                       capture_output=True, text=True, timeout=600,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "X1_BAND_OK" in r.stdout
    band = json.load(open(tmp_path / "band.json"))
    assert all(band["gates"].values())          # incl. the pinned pattern
    cells = band["cells"]
    goals = {e: cells[f"win{e:g}"]["row"]["goal_met_s"]
             for e in (200, 220, 235, 244, 245, 260)}
    assert goals == {200.0: 330.0, 220.0: 330.0, 235.0: None,
                     244.0: None, 245.0: None, 260.0: 330.0}
    # the in-band anchor: win235 + timeout40 IS the entry-15 cell.
    assert cells["win235"]["row"]["digest"] == PINNED_BASELINE
    # the half-open law REPLAYED from each cell's own dumped map:
    s245 = cells["win245"]["seat_before_at_245"]
    assert s245["244.999"] == "uav" and s245["245.0"] == "c2"
    s260 = cells["win260"]["seat_before_at_245"]
    assert s260["244.999"] == "uav" and s260["245.0"] == "uav"
    assert cells["win245"]["refused"] == [245.0]      # joule instant
    assert cells["win260"]["work_start"] == [245.0]
    # WHY the low ends succeed: c2's rescue TASK LANDS mid-drive;
    # at the middle ends it never can (the pile shadow):
    assert any(d["landed"] for d in cells["win200"]["c2_task_deliveries"])
    assert not any(d["landed"]
                   for d in cells["win235"]["c2_task_deliveries"])


def test_revocation_pinned(tmp_path):
    """entry 17 revocation experiment: the rover law `revoke_on_unseat`
    (fleet knob; check.py REQUIRES the knob behind every revoke_task
    row — its 11th tamper catch) across the SAME broken handover.
    MEASURED (out/x1_window_revoke_20261123_144838):
      baseline (no knob): preserved EXACTLY (digest 3723de5d…, refusal
        at 245, never);
      law ON: rover_b RELEASES the uav-issued task at t=235.0 — the
        EXACT half-open boundary, its first act after the window
        closes, citing the delivered TASK m000107 — the wheels stop
        OUTSIDE the pile's radio shadow, c2's next grid act (240)
        LANDS (241 accept — a re-task by the CURRENTLY seated tier
        through the EXISTING laws, authority moved by nobody), and
        the mission completes at t=340, ten seconds behind the w340
        arm. The stuck condition was itself the radio blocker;
      law ON with NO broken handover (w340): INERT — the cell's six
        ledgers are byte-identical to the no-knob w340 collapse cell
        (aea8db40…, no revoke row).
    The revocation is RECORDED (decision row: t/agent/klass/chosen/
    cite; note: issuer, flag, why) and check.py's FIVE gates run clean
    on the live revoke trace."""
    r = subprocess.run([sys.executable, "-I",
                        os.path.join(ROOT, "tools", "x1_window_falsify.py"),
                        "--revoke", "--outdir", str(tmp_path)],
                       capture_output=True, text=True, timeout=600,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "X1_REVOKE_OK" in r.stdout
    rv = json.load(open(tmp_path / "revoke.json"))
    assert all(rv["gates"].values())
    c = rv["cells"]

    # baseline: stuck, untouched.
    assert c["baseline"]["row"]["digest"] == PINNED_BASELINE
    assert c["baseline"]["refused"] == [245.0]
    assert not c["baseline"]["revoke_rows"]

    # law ON: release at the exact half-open boundary, recorded.
    rev = c["revoke"]["revoke_rows"]
    assert len(rev) == 1 and rev[0]["t"] == 235.0
    assert rev[0]["agent"] == "rover_b"
    assert len(rev[0]["cites"]) == 1          # the delivered TASK
    assert c["revoke"]["refused"] == []       # released, not refused
    assert c["revoke"]["work_start"] == [251.0]
    assert any(d["frm"] == "c2" and d["landed"]
               for d in c["revoke"]["task_deliveries"])
    assert not any(d["frm"] == "c2" and d["landed"]
                   for d in c["baseline"]["task_deliveries"])
    assert c["revoke"]["row"]["goal_met_s"] == 340.0

    # law ON where nothing breaks: inert byte-for-byte.
    assert not c["w340_revoke"]["revoke_rows"]
    assert c["w340_revoke"]["row"]["digest"] == PINNED_COLLAPSE
    assert c["w340_revoke"]["row"]["goal_met_s"] == 330.0

    # and the FIVE research gates pass on the live revoke trace
    # (incl. the new revoke-knob authority rule — a revoke row on a
    # spec without the knob is a forgery the gate fires on):
    chk = subprocess.run([sys.executable, "-I",
                          os.path.join(ROOT, "src", "check.py"),
                          str(tmp_path / "adaptive_timeout40+revoke")],
                         capture_output=True, text=True, timeout=300,
                         cwd=ROOT)
    assert chk.returncode == 0, chk.stdout + chk.stderr
    assert "AUTHORITY_OK" in chk.stdout
