"""entry 20 — the per-run research CHARTS (viz/run_charts.py).

Two laws under test. FIRST, the palette is the dataviz skill's
validated trio, pinned as constants — the validator line lives in the
module docstring and this test re-pins the exact hexes, so a silent
hex edit is caught CPU-side (the same discipline that caught x1's
first amber at 2.28:1). The SERIES CAP is three: a fourth name must
raise, never cycle a hue. SECOND, charts are VIEWS built from the
same rows (check.load_run + observe.Trace) — this pins them against
the PINNED x1 dirs: four charts where the data supports them, an
honest SKIPPED where it does not (delegated declares no grant window,
so the seat chart says so instead of drawing an empty plot), and the
RUN_CHARTS_OK gate from the CLI path.

No GPU, no Isaac, no image display: the checks are file presence,
module constants, and pixel-level "the series colors are on the
canvas" via PIL — enough to catch a chart that went blank or lost a
series.
"""
import importlib.util
import pathlib
import subprocess
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHARTS = ROOT / "viz" / "run_charts.py"
ADAPTIVE = ROOT / "out" / "x1_adaptive_base_20261122_134046"
DELEGATED = ROOT / "out" / "x1_delegated_base_20261122_134044"

_spec = importlib.util.spec_from_file_location("run_charts", CHARTS)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_palette_constants_are_the_validated_trio():
    # validate_palette.js "#2a78d6,#eb6834,#1baf7a" --mode light
    # --pairs all -> all six checks pass (worst CVD 9.2, normal 24.0;
    # aqua's 2.74:1 contrast WARN is the RELIEF RULE: every series is
    # direct-labeled and summary.txt is the table view). If these
    # hexes drift, RE-RUN the validator — do not re-derive by eye.
    assert mod.SERIES == ["#2a78d6", "#eb6834", "#1baf7a"]
    assert (mod.SURFACE, mod.INK) == ("#fcfcfb", "#0b0b0b")


def test_series_cap_is_three_never_a_cycled_hue():
    try:
        mod._slots(["a", "b", "c", "d"])
        raise AssertionError("a fourth series must FAIL, not cycle")
    except SystemExit as e:
        assert "series cap" in str(e) and "THREE" in str(e)


def test_four_charts_on_the_pinned_adaptive(tmp_path):
    lines = mod.build(str(ADAPTIVE), str(tmp_path))
    assert len(lines) == 4 and not any("SKIPPED" in l for l in lines)
    want = {"energy_wh_left.png": (1400, 520), "comms_tx.png":
            (1400, 520), "timeline.png": (1400, 468),
            "authority_steps.png": (1400, 460)}
    for f, size in want.items():
        im = Image.open(tmp_path / f)
        assert im.size == size, (f, im.size)
        cols = {c for _, c in (im.getcolors(1 << 20) or [])}
        used = {mod._hex(h) for h in mod.SERIES} & cols
        assert used, f"{f} lost every series color"


def test_grantless_policy_skips_the_seat_chart(tmp_path):
    # delegated seats the uav statically: NO declared window, so the
    # seat chart must SAY so — an empty step chart would be a drawing
    # with no fact behind it (the "charts only where measurements
    # support them" rule):
    lines = mod.build(str(DELEGATED), str(tmp_path))
    auth = [l for l in lines if "authority" in l]
    assert len(auth) == 1 and "SKIPPED — no declared grant windows" \
        in auth[0]
    for f in ("energy_wh_left.png", "comms_tx.png", "timeline.png"):
        assert (tmp_path / f).exists(), f
    # and the CLI gate still passes over a partial build:
    r = subprocess.run([sys.executable, "-I", str(CHARTS),
                        str(DELEGATED), "--into", str(tmp_path / "cli")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "RUN_CHARTS_OK" in r.stdout, r.stdout
