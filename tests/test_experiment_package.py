"""entry 20 — the EXPERIMENT PACKAGE layer (DESIGN §12.5; priority 3).

The package adds an index, a summary and an inventory to a run dir;
it re-measures nothing. Every assertion below is against the PINNED
shipped x1 dirs (out/...134043-6) so a drift in observe.key_events,
check.score or the digest law fails HERE, in plain CPU pytest, with
the run dirs left read-only (the tool writes only into --into).

The package also FAILS LOUDLY on a forged ledger — the copy test
injects a revoke_task row the shipped fleet never enabled (entry 17's
forge_revoke catch) and demands exit != 0: a package that rubber-
stamps a tampered trace is worse than no package.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "experiment_package.py"

ADAPTIVE = ROOT / "out" / "x1_adaptive_base_20261122_134046"
DELEGATED = ROOT / "out" / "x1_delegated_base_20261122_134044"
CENTRALIZED = ROOT / "out" / "x1_centralized_base_20261122_134043"


def _run(*extra):
    return subprocess.run(
        [sys.executable, "-I", str(TOOL), *[str(p) for p in extra]],
        capture_output=True, text=True)


def test_package_answers_from_the_pinned_arm(tmp_path):
    r = _run(ADAPTIVE, "--into", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    pkg = tmp_path / ADAPTIVE.name
    s = (pkg / "summary.txt").read_text()
    # the shipped story, in the package's own words:
    assert "REACHED t=290 by c2" in s
    assert "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef" in s
    assert "grant window 10 <= t < 235" in s        # half-open printed
    assert "node_down at 75 s (PERMANENT)" in s     # fault GROUND-labeled
    assert "billed 85.405" in s                     # the pinned rover_b Wh
    assert "notes.jsonl ABSENT" in s                # honesty: not instrumented
    for gate in ("DETERMINISM_OK", "COMMS_AUDIT_OK", "AUTHORITY_OK",
                 "CONFIRM_LAW_OK", "ENERGY_OK"):
        assert gate in s, gate                      # five gates, verbatim
    # events.jsonl = the index: kinds, ground labels, pinned moments:
    ev = [json.loads(l) for l in (pkg / "events.jsonl").read_text().splitlines()]
    kinds = {e["kind"] for e in ev}
    assert {"authority_change", "fault", "comms_cut", "debris_cleared",
            "sight", "confirmed", "mission_complete", "task_issued",
            "work_started", "discovery"} <= kinds, kinds
    assert ev == sorted(ev, key=lambda e: e["t"])
    ac = [e for e in ev if e["kind"] == "authority_change"
          and e["t"] == 235.0]
    assert len(ac) == 2 and all("GROUND TRUTH" in e["text"] for e in ac)
    assert all("uav -> c2" in e["text"] for e in ac)
    mc = [e for e in ev if e["kind"] == "mission_complete"]
    assert [(e["t"], e["agent"]) for e in mc] == [(290.0, "c2")]
    assert [e["t"] for e in ev if e["kind"] == "debris_cleared"] == [245.0]
    # files.txt: every demanded frame present, no MISSING anywhere:
    f = (pkg / "files.txt").read_text()
    assert "isaac/frames/rover_b: 11/11 demanded present" in f
    assert "isaac/frames/uav: 11/11 demanded present" in f
    assert "MISSING" not in f
    # stage A (DESIGN §12.6): the package REPORTS the derived isaac
    # evidence, it never re-measures pixels:
    assert "isaac/observations.jsonl" in s and "detected 10" in s
    assert "22/22 AGREE" in s and "0 DISAGREE" in s
    assert "isaac flip bracket (243.0, 245.0]" in s
    assert "NEVER fed" in s and "NOT " in s   # seam + scope honesty lines
    # derived evidence HASHED into the inventory:
    assert "isaac/observations.jsonl" in f
    assert "isaac/observation_compare.jsonl" in f
    assert "isaac/observation_candidates.jsonl" in f
    # entry 23: the package must INCLUDE or REFERENCE the playable
    # video. out/ is gitignored, so a pinned dir may or may not carry
    # an encode — EITHER way the summary ANSWERS: hashed mp4 + measured
    # non-constant spacing + sidecar pointer, or UNKNOWN + the EXACT
    # encode command (isaac/encode_video.py, CPU-side):
    assert "video      : " in s
    vid = (ADAPTIVE / "isaac/visual_recording/20261123_221210"
           / "video.mp4")
    if vid.exists():
        assert "video.mp4 — " in s and "NON-constant by law" in s
        assert "video_sidecar.jsonl" in f        # the map is HASHED too
        assert "video.mp4" in f                  # the mp4 bytes hashed
    else:
        assert "UNKNOWN — no video.mp4" in s and "encode_video.py" in s
    # determinism of the index itself: re-run -> byte-identical:
    r2 = _run(ADAPTIVE, "--into", tmp_path / "again")
    assert r2.returncode == 0
    assert ((tmp_path / "again" / ADAPTIVE.name / "events.jsonl")
            .read_bytes() == (pkg / "events.jsonl").read_bytes())


def test_experiment_meta_and_engine_research_lines(tmp_path):
    """entry 26: the package answers "what engine ran this?" as a
    MACHINE-READABLE file — package/experiment_meta.json — plus the
    same truth in prose. Every agent Rule-Based Baseline (model fields
    null, reason given), the verification policy block states the
    confirmers required + whether relay provenance is armed, the
    research block prints the stamped question/hypothesis (UNKNOWN
    pair for the pinned arms that predate the cells), and the live
    cell dir stamps it. The index gains a decision-engine column."""
    r = _run(ADAPTIVE, "--into", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    pkg = tmp_path / ADAPTIVE.name
    meta = json.loads((pkg / "experiment_meta.json").read_text())
    assert meta["digest"] == \
        "cf50e65936ef92ed946754756a3b175485604eda316f5ac7fd1cd08fb0e9bbef"
    eng = meta["decision_engines"]
    assert len(eng) == 4 and all(e["engine_type"] == "rule-based"
                                 and e["model_id"] is None and e["reason"]
                                 for e in eng)
    assert meta["verification_policy"]["confirmers_required"] == 1
    assert meta["verification_policy"]["lock_secs"] == 40.0
    assert meta["verification_policy"]["relay_provenance"] is False
    assert meta["research"] is None        # the pinned arms predate the
    # cell stamping: the meta prints NO invented question (summary.txt
    # carries the honest UNKNOWN pair instead)
    assert meta["outcome"]["goal_met_t"] == 290.0
    assert meta["outcome"]["gates"]["AUTHORITY"] \
        and meta["outcome"]["gates"]["CONFIRM_LAW"]
    s = (pkg / "summary.txt").read_text()
    assert "Rule-Based Baseline" in s
    assert "NOT LLM-powered" in s
    md = (pkg / "evidence_index.md").read_text()
    assert "decision engine" in md.splitlines()[0] or \
        "decision engine" in md
    # the entry-26 live cell stamps its research block end to end
    cell = ROOT / "out" / "x1_adaptive_live_v2_blind_r"
    if not (cell / "decisions.jsonl").exists():
        import pytest
        pytest.skip("live cell dirs are gitignored out/")
    r2 = _run(cell, "--into", tmp_path / "live")
    # BOTH directions, honest to the ON-DISK state: the entry-26 test
    # was written while the live cell's demanded frames were OWED to a
    # GPU session (exit 1 + MISSING). The 2026-11-26 batch
    # (isaac_batch_20261126_135853) PAINTED them — the package's exit
    # tracks whether every demanded frame EXISTS (tools/
    # experiment_package.py: ok = audit and no missing frames), never
    # which session painted it. The package is written EITHER WAY: the
    # meta answers from the ledgers alone.
    mp = cell / "isaac_manifest.json"
    rendered = mp.exists() and all(
        (cell / "isaac" / "frames" / c["agent"] / c["frame"]).exists()
        for c in json.loads(mp.read_text())["captures"])
    assert r2.returncode == (0 if rendered else 1)
    assert ((tmp_path / "live" / cell.name / "experiment_meta.json")
            .is_file())
    ftxt = (tmp_path / "live" / cell.name / "files.txt").read_text()
    assert ("MISSING" in ftxt) == (not rendered)
    pkg2 = tmp_path / "live" / cell.name
    meta2 = json.loads((pkg2 / "experiment_meta.json").read_text())
    st = json.loads((cell / "scenario.json").read_text())["scen"]["research"]
    assert meta2["research"]["question"] == st["question"]
    assert meta2["verification_policy"]["confirmers_required"] == 2
    assert meta2["live_seam"]["blind"] == ["rover_b"]
    assert meta2["outcome"]["goal_met_t"] is None      # NEVER, in the meta too
    s2 = (pkg2 / "summary.txt").read_text()
    assert st["hypothesis"] in s2 or st["question"] in s2


def test_forged_revoke_row_fails_the_package(tmp_path):
    """check.py's forge catcher must gate the package: a revoke_task
    row on a fleet spec that never enabled revoke_on_unseat cannot
    exist — the package exits non-zero and says why."""
    forged = tmp_path / "forged"
    shutil.copytree(ADAPTIVE, forged)
    rows = [json.loads(l) for l in
            (forged / "decisions.jsonl").read_text().splitlines()]
    r0 = next(x for x in rows if x["agent"] == "rover_b"
              and x["klass"] == "work")
    rows.append(dict(r0, chosen="revoke_task:crash_w"))
    (forged / "decisions.jsonl").write_text(
        "\n".join(json.dumps(x, sort_keys=True) for x in rows) + "\n")
    r = _run(forged, "--into", tmp_path / "pkg")
    assert r.returncode != 0
    s = (tmp_path / "pkg" / "forged" / "summary.txt").read_text()
    assert "AUTHORITY_FAILED" in s and "revoke_on_unseat" in s


def test_package_video_line_both_directions(tmp_path):
    """entry 23, BOTH directions on a COPY: with no mp4 the summary
    says UNKNOWN and names the exact encoder; with an mp4 lacking a
    sidecar the package says the mapping is UNKNOWN — it never lets a
    bare mp4 pretend to carry time, and the bytes ride the hash
    inventory either way."""
    copied = tmp_path / "vidrun"
    shutil.copytree(ADAPTIVE, copied)
    stamp = copied / "isaac" / "visual_recording" / "20261123_221210"
    for junk in ("video.mp4", "video_sidecar.jsonl"):
        if (stamp / junk).exists():
            (stamp / junk).unlink()
    r = _run(copied, "--into", tmp_path / "p0")
    assert r.returncode == 0, r.stdout + r.stderr
    s0 = (tmp_path / "p0" / "vidrun" / "summary.txt").read_text()
    assert "video      : UNKNOWN — no video.mp4" in s0
    assert "isaac/encode_video.py" in s0
    (stamp / "video.mp4").write_bytes(b"stubbytes")
    r = _run(copied, "--into", tmp_path / "p1")
    assert r.returncode == 0, r.stdout + r.stderr
    s1 = (tmp_path / "p1" / "vidrun" / "summary.txt").read_text()
    assert "no video_sidecar.jsonl beside it" in s1
    assert "mapping is UNKNOWN here" in s1
    f1 = (tmp_path / "p1" / "vidrun" / "files.txt").read_text()
    assert "video.mp4  9  sha256 " in f1         # bytes hashed in


def test_presentation_layer_answers_and_agrees(tmp_path):
    """entry 24: the package answers the FUTURE-EXPERIMENT schema
    honestly (six model fields — every one UNKNOWN-with-reason /
    rule-based for this arm: the run's own truth, never a fabricated
    model) AND writes package/evidence_index.md whose rows must AGREE
    with the encoder's sidecar (video t), the recording's rows
    (RECORDED caption) and the disk (screenshot paths). Re-run =
    byte-identical index, exactly like events.jsonl."""
    r = _run(ADAPTIVE, "--into", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    pkg = tmp_path / ADAPTIVE.name
    s = (pkg / "summary.txt").read_text()
    assert "model id    : unknown (not in ledger)" in s
    assert "support schema, NOT a model integration" in s
    # which recording did the packager index? It picks a stamp by its
    # OWN law — and a run dir can legitimately hold SEVERAL (the
    # author's 2026-12-01 window added a fresh one beside the pinned
    # 20261123_221210). Hardcoding ONE stamp here made this test fail
    # on a WORKFLOW success (a new recording landed): the fix is to
    # read the stamp the index HEADER names and check the sidecar and
    # the screenshot paths against THAT dir — the teeth (sidecar
    # agreement, every named still EXISTS) are unchanged, only the
    # dir they point at now follows the index instead of memory.
    if "index      : UNKNOWN" in s:
        return
    assert "index      : package/evidence_index.md" in s
    md = (pkg / "evidence_index.md").read_text()
    assert "| suggested caption |" in md
    assert "goal_met decision row" in md       # the mission_complete row
    # ONE SECTION PER RECORDING (the packager indexes every recording
    # dir a run carries — a run can hold several: the author's
    # 2026-12-01 window added one beside the pinned 20261123_221210).
    # Each section names ITS stamp in its header; the teeth now run
    # per-section — the sidecar consistency against a section that
    # HAS a sidecar, the screenshot existence against the dir THAT
    # section indexed (a path from one recording checked in another
    # was the stale assumption, not a phantom file).
    secs = re.split(r"^# EVIDENCE INDEX — ", md, flags=re.M)[1:]
    assert secs, "the index header must NAME each recording it indexes"
    checked_sidecar = 0
    for sec in secs:
        head = sec.splitlines()[0]
        m = re.search(r"/ recording (\S+)", head)
        assert m, sec[:80]
        rec = ADAPTIVE / "isaac/visual_recording" / m.group(1)
        assert (rec / "events.jsonl").exists(), \
            f"index section claims {m.group(1)} but no events.jsonl"
        for shot in re.findall(r"\| (events/event_[^\s|]+\.png)", sec):
            assert (rec / shot.split(" (")[0]).is_file(), (m.group(1),
                                                           shot)
        if (rec / "video_sidecar.jsonl").exists():
            checked_sidecar += 1
            side = [json.loads(l)
                    for l in (rec / "video_sidecar.jsonl")
                    .read_text().splitlines()]
            vrows = [x for x in side if x.get("kind") == "video_frame"]
            idx = next(i for i, x in enumerate(vrows)
                       if float(x["t"]) >= 290 - 1e-9)
            vrow = vrows[idx]
            vt = (vrow.get("video_t_presented")
                  if vrow.get("video_t_presented") is not None
                  else vrow["video_t"])
            assert f"| {vt:.1f} | 290 | mission_complete |" in sec
    assert checked_sidecar, "at least one indexed recording must carry " \
                            "the encoder sidecar the index quotes"
    # determinism (same law as events.jsonl): re-run -> byte-identical
    r2 = _run(ADAPTIVE, "--into", tmp_path / "again")
    assert r2.returncode == 0
    assert ((tmp_path / "again" / ADAPTIVE.name / "evidence_index.md")
            .read_bytes() == (pkg / "evidence_index.md").read_bytes())


def test_three_arms_compare_as_one_world(tmp_path):
    r = _run(CENTRALIZED, DELEGATED, ADAPTIVE, "--into", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    c = (tmp_path / "compare.txt").read_text()
    assert c.count("SAME WORLD, policy the only surface") == 3
    for g, name in (("t=180", CENTRALIZED), ("t=290", DELEGATED),
                    ("t=290", ADAPTIVE)):
        assert g in c and name.name in c
    # and the three world fingerprints are ONE value (the trio varies
    # name + authority surface only — SCENARIOS pins this too):
    fps = [l for l in c.splitlines() if "world " in l]
    vals = {l.split("world ")[1][:16] for l in fps}
    assert vals == {fps[0].split("world ")[1][:16]} and len(fps) == 3


def test_zero_observation_control_packages_not_crashes(tmp_path):
    """entry 28 bug report, end to end: the zero-capture control
    out/x1_adaptive_live_cam2_blind_both produced 0/0 observations
    but the packager CRASHED — isaac/isaac_observations.py wrote
    "\n".join([])+"\n" for zero rows (a file whose only "line" is
    BLANK), and the package reader json.loads'd that blank line
    (JSONDecodeError: Expecting value: line 2 column 1 (char 1)).
    A copy of the pinned adaptive arm rewritten AS the zero-capture
    control pins both halves of the fix and the honesty line between
    them: empty evidence (the legacy blank-line file AND the new
    empty-file form) packages as ZERO rows and SAYS so; a malformed
    row is CORRUPTION — named by file AND line, fatal, never
    swallowed. (The candidate count's old sum(1 for _ in open())
    also reported ONE candidate for a file holding ONE blank line —
    the quiet half of the same bug.)"""
    control = tmp_path / "zero_control"
    shutil.copytree(ADAPTIVE, control)
    (control / "isaac_manifest.json").write_text(json.dumps(
        {"digest": "zero-capture-control", "captures": [],
         "markers": [], "edits": []}))

    for legacy, tag in (("\n", "p_blank"), ("", "p_empty")):
        for nm in ("observations.jsonl", "observation_compare.jsonl",
                   "observation_candidates.jsonl"):
            (control / "isaac" / nm).write_text(legacy)
        r = _run(control, "--into", tmp_path / tag)
        assert r.returncode == 0, r.stdout + r.stderr
        s = (tmp_path / tag / "zero_control" / "summary.txt").read_text()
        assert "0 pixel-derived observations" in s
        assert "ZERO captures" in s               # empty = the honest answer
        assert "observation_candidates.jsonl — 0 REPORT-shaped" in s, \
            "a blank-line file must count as ZERO candidates, never 1"

    # corruption is NOT emptiness: it must stay loud and fatal:
    (control / "isaac" / "observations.jsonl").write_text(
        json.dumps({"t": 1.0, "verdict": "detected"}, sort_keys=True)
        + "\n{nope\n")
    r = _run(control, "--into", tmp_path / "p_corrupt")
    assert r.returncode != 0
    err = r.stdout + r.stderr
    assert "CORRUPT JSONL" in err and "observations.jsonl" in err \
        and "line 2" in err
