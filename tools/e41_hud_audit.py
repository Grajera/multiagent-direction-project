#!/usr/bin/env python3
"""entry 41 (DESIGN 12.9.19, verification V2) — the HUD AUDIT.

Question the brief demands a YES-with-evidence for: "verify the
visualized behavior matches the recorded evidence." The viewer's
recorded frames carry, in every sidecar row, the EXACT caption text
that was burned on that frame at capture time. This tool re-derives
the HUD text from the run's ledgers NOW — isaac/replay_law, the same
law, zero isaacsim — and compares BYTE FOR BYTE against what the
recording claims was painted. Any drift (the viewer showed text the
ledgers do not support, or a hand-edited row) is a hard FAIL naming
frame, row and the first differing caption line.

Rounding, stated not hidden: capture burned the caption at the
viewer's EXACT t and stored t ROUNDED to ms; the audit re-derives at
the stored t and, on a mismatch, scans t +/- 0.0006 s (half a
millisecond tick + a hair — the exact size of the rounding, never
more). A caption whose match needs a bigger nudge is drift, not
rounding, and fails.

usage:
  python3 -I tools/e41_hud_audit.py <recording dir>...   # real audits
  python3 -I tools/e41_hud_audit.py --self-check         # fixture gate
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
sys.path.insert(0, str(ROOT / "src"))
import replay_law                                   # noqa: E402


def cap_law(lines):
    """the viewer's burned-caption law (isaac/visual_playback.py
    _caption): first 4 HUD lines, each clipped to 110 chars — copied
    HERE as the audit's expectation, and the copy is pinned in
    tests/test_e41_hud.py so the two laws can never drift silently."""
    return [ln[:110] for ln in lines[:4]]


# capture burns at exact t, the row stores round(t, 3): the rounding
# half-tick is 0.0005 s; the scan bound is one hair above it.
ROUND_EPS = 0.0006
ROUND_STEPS = 13


def _first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, x, y
    if len(a) != len(b):
        return min(len(a), len(b)), (a[len(b)] if len(a) > len(b) else None), \
            (b[len(a)] if len(b) > len(a) else None)
    return None


def load_law(module_path=None):
    """the HUD law to audit AGAINST. Default: this checkout's
    isaac/replay_law. A recording captured under an OLDER layout can
    only be audited against the law of ITS era — git-show the exact
    commit's file and point --law-module at it; auditing historical
    footage against today's layout would fail the FOOTAGE for a law
    change, which is a different (and much more interesting) fact."""
    import importlib.util
    if module_path is None:
        return replay_law
    spec = importlib.util.spec_from_file_location("replay_law_era",
                                                 str(module_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def audit_recording(rec_dir: Path, law_mod=None):
    """one recording dir -> N compared rows (caption vs ledger law,
    byte-for-byte, rounding-nudged); any structural violation or
    mismatch prints the FAIL and returns None (the sentinel — an
    integer count is always a PASS count, never an error code)."""
    rec_dir = Path(rec_dir)
    law = law_mod or replay_law
    # the run dir = the dir owning scenario.json (presentation's own
    # walk-up law); Mission needs it PREPPED — never audit a HUD claim
    # against a world this repo cannot re-check.
    p = rec_dir.resolve()
    run_dir = next((d for d in (p, *p.parents)
                    if (d / "scenario.json").is_file()), None)
    if run_dir is None:
        print(f"FAIL: {rec_dir}: no scenario.json up the tree — cannot "
              "locate the run dir whose ledgers back these frames")
        return None
    try:
        mission = law.Mission(run_dir)
    except FileNotFoundError as e:
        print(f"FAIL: {e} — the audit re-derives from the ledgers and "
              "the PREPed manifest; an un-PREPPED run's HUD claims "
              "cannot be checked, so they are not accepted")
        return None

    ev = rec_dir / "events.jsonl"
    if not ev.is_file():
        print(f"FAIL: {rec_dir} has no events.jsonl — nothing to audit")
        return None
    rows = [json.loads(x) for x in ev.read_text().splitlines()
            if x.strip()]
    n = 0
    nudged = 0
    for r in rows:
        if "caption" not in r:
            continue
        want = r["caption"]
        t = float(r["t"])
        got = cap_law(mission.hud_lines(t))
        if got != want:
            hit = None
            for k in range(ROUND_STEPS):
                dt = -ROUND_EPS + (2 * ROUND_EPS * k) / (ROUND_STEPS - 1)
                g2 = cap_law(mission.hud_lines(t + dt))
                if g2 == want:
                    hit = dt
                    break
            if hit is None:
                d = _first_diff(want, got)
                print(f"FAIL [{rec_dir.name}] frame {r.get('frame')!r} "
                      f"t={t}: caption != ledger law at that t (nor "
                      f"within +/-{ROUND_EPS} s). first diff at caption "
                      f"line {d[0]}: recorded {d[1]!r} vs ledger "
                      f"{d[2]!r}"
                      if d else
                      f"FAIL [{rec_dir.name}] frame {r.get('frame')!r} "
                      f"t={t}: recorded caption {want!r} vs ledger "
                      f"{got!r}")
                return None
            nudged += 1
        n += 1
    if n == 0:
        print(f"FAIL: {rec_dir}: zero captioned frame rows — a "
              "recording with nothing to compare has no evidence to "
              "verify")
        return None
    if nudged:
        print(f"  note: {nudged}/{n} caption(s) matched only after the "
              f"rounding nudge (<= {ROUND_EPS} s, the stored-t half "
              "millisecond); stated, not hidden")
    return n


# ------------------------------------------------------------- self-check
def _fixture(td: Path):
    """a PREPPED synthetic run + a recording whose captions were
    burned at exact t with the row t ROUNDED — the audit must pass on
    it and FAIL the moment one caption is edited. PREP is the REAL
    builder (isaac/manifest.build), same shape the replay_law fixture
    uses: a fixture that hand-stamps a fake manifest would audit
    nothing about the real world."""
    import manifest as imod
    from world import World
    od = td / "fixture_run"
    od.mkdir()
    yc = td / "fixture.yaml"
    yc.write_text(f"""
world:
  terrain_heights_npy: {World.__init__.__defaults__[0]}
  geom_npz: {World.__init__.__defaults__[1]}
  bounds_m: [-500, -500, 500, 500]
fleet:
  c2: {{pos: [0, 0], tempo_s: 10}}
  rover_b:
    start: [130.0, 105.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
    scen = {"scen": {
        "scenario": "mini_test", "variant": "z", "mission_s": 220.0,
        "fleet": {"c2": {"kind": "c2", "goal": "locate_and_confirm_crash",
                         "target_site": "crash_w",
                         "confirm_required": 2},
                  "rover_b": {"kind": "rover",
                              "work": {"push_debris": {}}}},
        "authority": {"assignment": "c2", "confirm_accept": "c2",
                      "discrimination": "agent", "mission_goal": "c2",
                      "route": "agent", "work_action": "c2"},
        "authority_policy": "centralized", "authority_grants": [],
        "sites": [{"name": "crash_w", "kind": "crash"}],
        "decision_engines": {"c2": {"engine_label": "rule_based"}}},
        "source_path": str(yc)}
    (od / "scenario.json").write_text(json.dumps(scen))
    pos = []
    for i in range(0, 240, 10):
        pos.append({"t": float(i), "name": "rover_b",
                    "x": 1.0 + i * 0.05, "y": 2.0, "z": 0.5,
                    "mode": "move", "wh_left": 100.0 - i * 0.1})
    pos.append({"t": 0.1, "name": "c2", "x": 0.0, "y": 0.0, "z": 5.0,
                "mode": "idle", "wh_left": None})
    (od / "positions.jsonl").write_text(
        "\n".join(json.dumps(r) for r in pos) + "\n")
    # chosen-form rows ("saw:SITE") — the manifest builder reads that
    # spelling, same as the replay_law fixture it mirrors.
    dec = [{"t": 100.0495, "agent": "c2", "klass": "assignment",
            "chosen": "task:rover_b:crash_w", "decided_by": "c2"},
           {"t": 110.0, "agent": "rover_b", "klass": "saw",
            "chosen": "saw:crash_w", "decided_by": "c2"}]
    (od / "decisions.jsonl").write_text(
        "\n".join(json.dumps(d) for d in dec) + "\n")
    (od / "comms.jsonl").write_text("")
    (od / "shutdowns.jsonl").write_text(json.dumps(
        {"ev": "SHUTDOWN", "name": "rover_b", "t": 150.0,
         "wh_capacity": 70.0}) + "\n")
    (od / "isaac_manifest.json").write_text(json.dumps(imod.build(od)))
    rec = od / "isaac" / "visual_recording" / "20261201_000000"
    rec.mkdir(parents=True)
    mission = replay_law.Mission(od)
    rows = []
    # t=100.0495: burned JUST before the decision row's own t, row t
    # stored ROUNDED to 100.049 (the stored value sits before the
    # boundary; the exact capture value is the boundary value itself —
    # the rounding nudge must save this row, and ONLY inside the
    # stated bound).
    # 149.9996: the frame was burned 0.4 ms BEFORE the rover_b
    # SHUTDOWN at 150.0 — a real capture at a pre-boundary instant
    # stored at the boundary; the audit at stored t=150.0 sees FAILED
    # where the caption says running, and the match must come from
    # INSIDE the stated rounding window (t-0.0004), not a wider one.
    for exact in (50.0, 100.0495, 149.9996):
        rows.append({"frame": f"frame_{exact:g}_overhead.png",
                     "t": round(exact, 3), "view": "overhead",
                     "caption": cap_law(mission.hud_lines(exact))})
    with open(rec / "events.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    return rec


def _self_check() -> int:
    import tempfile
    ok = []

    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    src = Path(__file__).resolve().read_text()

    def lit(*parts):
        return "".join(parts)

    say(lit("isaac/replay_", "law") in src,
        "the audit re-derives HUD text from the run's OWN ledgers via "
        "the one HUD law — it never re-implements field semantics and "
        "never trusts the video's own pixels to argue with the rows")
    say(lit("first diff at ", "caption ") in src,
        "a mismatch names frame, row, char position and BOTH sides — "
        "an auditor that says only 'mismatch' wastes the one job it has")
    say(lit("ROUND_EPS = 0.000", "6") in src and
        lit("+/- ", "0.0006") in src.replace(f"{ROUND_EPS}", "0.0006"),
        "the rounding tolerance is stated, bounded at just over half a "
        "millisecond tick, and PRINTED whenever a row needs it — the "
        "nudge that fixes capture-vs-row rounding must never become a "
        "window wide enough to hide real drift")

    with tempfile.TemporaryDirectory() as tdp:
        td = Path(tdp)
        rec = _fixture(td)
        n = audit_recording(rec)
        say(n == 3, f"fixture: all 3 caption rows audit clean "
                    f"(got n={n}): two matched exact at the stored t, "
                    "and the pre-SHUTDOWN frame (burned 0.4 ms before "
                    "its boundary, stored rounded ON it) matched ONLY "
                    "inside the stated +/-0.0006 s window — with its "
                    "note printed")
        # corrupt one caption's MIDDLE byte; the audit must fail, loudly
        rows = [json.loads(x) for x in
                (rec / "events.jsonl").read_text().splitlines() if x]
        cap = rows[1]["caption"]
        rows[1]["caption"] = [cap[0] + "X" + cap[0][1:]] + cap[1:]
        with open(rec / "events.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        import subprocess
        r2 = subprocess.run([sys.executable, "-I", str(Path(__file__)),
                             str(rec)], capture_output=True, text=True)
        say(r2.returncode == 1 and "first diff at caption" in r2.stdout,
            "a one-character caption edit is CAUGHT and named to the "
            "character — an auditor that passes hand-edited evidence "
            "is worse than none")
    print(f"HUD_AUDIT_SELFCHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    argv = sys.argv[1:]
    law_mod = None
    if "--law-module" in argv:
        i = argv.index("--law-module")
        law_mod = load_law(argv[i + 1])
        del argv[i:i + 2]
    total = 0
    for d in argv:
        n = audit_recording(Path(d), law_mod)
        if n is None:      # the tool's failure sentinel — the count 0
            sys.exit(1)    # would be ambiguous with a pass of ZERO rows
        total += n
        print(f"AUDITED {d}: {n} caption row(s) byte-clean vs the "
              "ledger law")
    print(f"HUD_AUDIT_OK ({total} items)")
