"""entry 41 (DESIGN 12.9.19) — the HUD law's presentation renderers and
the audit that VERIFIES rendered-vs-recorded.

Three things get pinned here, each with its reason:
  * the FOUR renderers of ONE HUD law (replay_law.hud_lines -> in-window
    overlay / ticker / burned caption / NEW side panel) — the copy of
    the burned-caption truncation law in tools/e41_hud_audit.py is
    pinned against visual_playback's ORIGINAL so an edit to one cannot
    silently un-sync the audit;
  * encode --hud: the side-panel review copy is an ADDED artifact
    (raw stays byte-identical), and a run dir that was never PREPPED
    gets a REFUSED copy, never a panel of invented fields (ffmpeg-
    dependent probes skip cleanly exactly like entry 23/25's);
  * tools/e41_hud_audit.py: passes the fixture byte-clean, and a
    ONE-CHARACTER caption edit is caught — the whole V2 verification
    ("visualized behavior matches recorded evidence") rests on this
    being true, not on dimensions or decodability.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load(tool):
    spec = importlib.util.spec_from_file_location("e41hud", tool)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


AUDIT = _load(ROOT / "tools" / "e41_hud_audit.py")


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


# ------------------------------------------------------------ gates
def test_gates_green():
    for tool, want in ((ROOT / "isaac/presentation.py",
                        "PRESENTATION_CHECK_OK"),
                       (ROOT / "isaac/encode_video.py", "ENCODE_CHECK_OK"),
                       (ROOT / "isaac/replay_law.py", "REPLAY_LAW_CHECK_OK"),
                       (ROOT / "tools/e41_hud_audit.py",
                        "HUD_AUDIT_SELFCHECK_OK")):
        r = subprocess.run([sys.executable, "-I", str(tool)]
                           + ([] if tool.name == "presentation.py"
                              else ["--self-check"]),
                           capture_output=True, text=True)
        assert r.returncode == 0, f"{tool.name}: {r.stdout}{r.stderr}"
        assert want in r.stdout, f"{tool.name}: {r.stdout}"


# ------------------------------------------------- caption-law copies
def test_caption_law_cannot_drift():
    """the audit's cap_law must equal visual_playback._caption: first
    4 lines, each clipped to 110. The tool's copy is pinned to the
    ORIGINAL's source text AND by behavior — the entry-25 PRESENT-1
    lesson: a law asserted in prose but never in pixels/rows is a law
    nobody checks."""
    src = (ROOT / "isaac/visual_playback.py").read_text()
    assert "return [ln[:110] for ln in lines[:4]]" in src, \
        "visual_playback._caption changed its shape — update the audit " \
        "copy AND this pin together, never one alone"
    out = AUDIT.cap_law([f"L{i} " + "x" * 300 for i in range(7)])
    assert len(out) == 4 and all(len(ln) == 110 for ln in out[:1]), \
        "audit cap_law must clip to 4 lines x 110 chars exactly"
    assert AUDIT.cap_law(["a", "b"]) == ["a", "b"], "fewer rows: honest, " \
        "never padded to a false 4-line window"


# ------------------------------------------------------------ audit teeth
def test_audit_passes_fixture_and_catches_one_char_edit(tmp_path):
    rec = AUDIT._fixture(tmp_path)
    n = AUDIT.audit_recording(rec)
    assert n == 3, f"clean fixture must audit 3 rows byte-clean, got {n}"
    rows = [json.loads(x) for x in
            (rec / "events.jsonl").read_text().splitlines() if x]
    cap = rows[0]["caption"]
    rows[0]["caption"] = [cap[0][:20] + "FORGED" + cap[0][20:]] + cap[1:]
    with open(rec / "events.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    assert AUDIT.audit_recording(rec) is None, \
        "a forged caption middle MUST fail the audit — this is the " \
        "one job the V2 verification has"


def test_audit_refuses_unprepped_run(tmp_path):
    rec = AUDIT._fixture(tmp_path)
    run_dir = rec.parents[2]
    (run_dir / "isaac_manifest.json").unlink()
    assert AUDIT.audit_recording(rec) is None, \
        "a HUD claim whose run was never PREPPED cannot be checked " \
        "against the world — the audit refuses, it does not guess"


# ------------------------------------------------------ encode --hud
def _hud_rec(tmp):
    """the audit fixture, given the ENCODER's row shape (kind frame +
    real PNGs + meta.json) — same captions, same t's, so the panel the
    encoder will paint is the very text the audit certifies."""
    rec = AUDIT._fixture(tmp)
    rows = [json.loads(x) for x in
            (rec / "events.jsonl").read_text().splitlines() if x]
    for i, r in enumerate(rows):
        r["kind"] = "frame"
        r["wall"] = 1000.0 + i
        Image.new("RGB", (96, 64), (30 + i * 40, 60, 90)).save(rec / r["frame"])
    with open(rec / "events.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (rec / "meta.json").write_text(json.dumps({"frames": len(rows),
                                              "clean_exit": True}))
    return rec


def test_hud_copy_refused_when_unprepped(tmp_path):
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg resolvable — execution probe skips cleanly")
    rec = _hud_rec(tmp_path)
    run_dir = rec.parents[2]
    (run_dir / "isaac_manifest.json").unlink()
    r = subprocess.run([sys.executable, "-I", str(ROOT / "isaac/encode_video.py"),
                        str(rec), "--fps", "5", "--hud"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "HUD COPY REFUSED" in r.stdout, r.stdout
    assert not list(rec.glob("video_hud.mp4")), \
        "a refused HUD copy must not exist on disk at all"
    side = (rec / "video_sidecar.jsonl").read_text().splitlines()
    assert "hud_out" not in side[0], "the sidecar must not map a copy " \
        "that was refused — absent honest"
    assert "ENCODE_OK" in r.stdout, "refusing the HUD never breaks the " \
        "raw encode: raw first, always"


def test_hud_copy_added_and_raw_untouched(tmp_path):
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg resolvable — execution probe skips cleanly")
    rec = _hud_rec(tmp_path)
    raw_hashes = {p.name: p.read_bytes() for p in rec.glob("frame_*.png")}
    r = subprocess.run([sys.executable, "-I", str(ROOT / "isaac/encode_video.py"),
                        str(rec), "--fps", "5", "--hud"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "HUD COPY REFUSED" not in r.stdout, \
        r.stdout + r.stderr
    hud = rec / "video_hud.mp4"
    assert hud.is_file() and hud.stat().st_size > 0
    assert (rec / "video.mp4").is_file()
    now = {p.name: p.read_bytes() for p in rec.glob("frame_*.png")}
    assert now == raw_hashes, "the HUD copy is an ADDED artifact — the " \
        "raw recorded PNGs are never repainted (evidence stays separate)"
    rows = [json.loads(x) for x in
            (rec / "video_sidecar.jsonl").read_text().splitlines()]
    hdr = rows[0]
    assert hdr["hud_out"].endswith("video_hud.mp4")
    frows = [r_ for r_ in rows if r_.get("kind") == "video_frame"]
    assert frows and all("video_t_hud" in r_ for r_ in frows)
    # no --present here: the HUD copy carries no cards, so its clock
    # IS the raw copy's — the column proves it, row by row.
    assert all(abs(r_["video_t_hud"] - r_["video_t"]) < 1e-9
               for r_ in frows)
    # DECODE the first HUD frame (video-decoding is NOT an eyeball
    # pass — but pixels are the only honest witness that the panel is
    # IN the copy, not just claimed by the sidecar): footage half is
    # one flat synthetic color; the panel half carries ink.
    ff = _ffmpeg()
    png = str(rec / "hud_frame0.png")
    subprocess.run([ff, "-y", "-i", str(hud), "-frames:v", "1", png],
                   capture_output=True)
    im = Image.open(png)
    assert im.size == (96 + 360, 64), \
        "HUD copy must be footage + panel side by side, same height"
    panel = im.crop((96, 0, 96 + 360, 64))
    assert len(set(panel.getdata())) > 1, \
        "the panel column has ZERO ink — the copy claims a HUD the " \
        "pixels do not contain"
    assert len(set(im.crop((0, 0, 96, 64)).getdata())) == 1, \
        "footage half must be untouched synthetic flat color — a panel " \
        "that bleeds over the footage is the overlay the law forbids"
