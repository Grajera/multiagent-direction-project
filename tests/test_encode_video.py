"""entry 23 — the OFFLINE VIDEO ENCODER (isaac/encode_video.py).

The 2026-11-24 GPU session finally answered the author's question —
"the mission reaches its goal and screenshots are being generated, but
I did not get a playable video" — by BUILDING the missing encode step.
These tests EXECUTE it end-to-end over SYNTHETIC recordings (mixed
frame sizes, a pause hold, a seek, event stills mixed into the frame
rows): the sidecar mapping, the honesty stats (non-constant dt,
pause/seek counts), the event-still filter, the loud failure on holes,
and the sim-paced refusal. A real ffmpeg runs wherever one resolves
(PATH or the imageio-ffmpeg wheel — THAT wheel is how this box got an
encoder without sudo); where none resolves the EXECUTION tests skip
CLEANLY, and the static gate always runs."""
import json
import shutil
import subprocess
import sys
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "isaac" / "encode_video.py"


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def _run(*extra):
    return subprocess.run([sys.executable, "-I", str(TOOL),
                           *[str(p) for p in extra]],
                          capture_output=True, text=True)


def _mk_rec(tmp, ts, sizes):
    """a recording dir in visual_playback's OWN shape: PNG sequence +
    events.jsonl (routine frame rows carrying BOTH clocks, an event
    still row, a key_event row, feed rows) + meta.json."""
    d = tmp / "rec"
    (d / "events").mkdir(parents=True, exist_ok=True)
    rows = []
    for i, (t, size) in enumerate(zip(ts, sizes)):
        im = Image.new("RGB", size, (i * 23 % 255, 40 + i, 90))
        name = f"frame_{i:05d}_eye_a.png"
        im.save(d / name)
        rows.append({"kind": "frame", "frame": name, "t": float(t),
                     "wall": 1000.0 + i, "view": "eye:a",
                     "caption": ["t fake"]})
    (Image.new("RGB", (64, 64), (9, 9, 9))
     .save(d / "events" / "event_sight_t0000012.0_a_eye_a.png"))
    rows.append({"kind": "frame", "frame":
                 "events/event_sight_t0000012.0_a_eye_a.png",
                 "t": 12.0, "row_t": 12.0, "view": "eye:a",
                 "event_kind": "sight", "event_agent": "a",
                 "event_text": "saw crash_w", "caption": ["t fake"]})
    # NEW key_event shape (label AFTER the merge; event_kind rides):
    rows.append({"kind": "key_event", "event_kind": "sight", "t": 12.0,
                 "agent": "a", "text": "saw crash_w"})
    rows.append({"kind": "event", "t": 11.0, "text": "[decision] a go"})
    with open(d / "events.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (d / "meta.json").write_text(json.dumps({"frames": len(ts),
                                             "clean_exit": True}))
    return d


def test_static_gate():
    r = _run("--self-check")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ENCODE_CHECK_OK" in r.stdout


def test_encode_capture_order_honest_mapping(tmp_path):
    """the author's demand in ONE test: a real playable H.264 mp4 from
    mixed-size frames, and an EXPLICIT frame->sim-time mapping that
    says the interval is non-constant. The synthetic recording holds a
    PAUSE (t repeats at 12) and a SEEK (13 -> 9); the encode keeps
    capture order at a constant VIDEO fps (the encoder's tempo) and
    MEASURES the sim tempo into the sidecar — the pause and the seek
    stay visible, never smoothed."""
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg on PATH and no imageio-ffmpeg wheel")
    ts = [10, 11, 12, 12, 13, 9, 10, 11, 12, 13]
    sizes = [(64, 64), (128, 64)] * 5
    rec = _mk_rec(tmp_path, ts, sizes)
    r = _run(rec, "--fps", "5")
    assert r.returncode == 0, r.stdout + r.stderr
    mp4 = rec / "video.mp4"
    assert mp4.is_file() and mp4.stat().st_size > 0
    rows = [json.loads(l) for l in
            (rec / "video_sidecar.jsonl").read_text().splitlines()]
    hdr = rows[0]
    assert hdr["kind"] == "video" and hdr["video_fps"] == 5.0
    # event STILLS are not video frames — 10 routine rows only:
    assert hdr["frames"] == 10
    frames = [x for x in rows if x["kind"] == "video_frame"]
    assert len(frames) == 10
    assert [x["frame"] for x in frames] == [f"frame_{i:05d}_eye_a.png"
                                            for i in range(10)]
    assert [x["t"] for x in frames] == [float(t) for t in ts]
    assert [x["video_t"] for x in frames] == [round(i / 5.0, 3)
                                              for i in range(10)]
    assert hdr["monotonic"] is False
    assert hdr["pause_holds"] == 1 and hdr["seek_steps"] == 1
    assert hdr["sim_dt_s"]["min"] == -4.0        # the seek, MEASURED
    # chapters refuse a non-monotonic ride — loudly, not silently:
    assert "CHAPTERS SKIPPED" in r.stdout
    # H.264 in a playable container: the mp4 sample entry for H.264
    # is 'avc1' — proof the ask ('preferably H.264') was met:
    assert b"avc1" in mp4.read_bytes()


def test_missing_png_named_fails_loud(tmp_path):
    rec = _mk_rec(tmp_path, [10, 11, 12, 13], [(64, 64)] * 4)
    (rec / "frame_00002_eye_a.png").unlink()
    r = _run(rec)
    assert r.returncode != 0
    out = r.stdout + r.stderr
    assert "MISSING" in out and "frame_00002_eye_a.png" in out
    assert not (rec / "video.mp4").exists()      # no partial claim


def test_sim_paced_refuses_nonmonotonic_then_splits(tmp_path):
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg on PATH and no imageio-ffmpeg wheel")
    ts = [10, 11, 12, 12, 13, 9, 10, 11, 12, 13]
    rec = _mk_rec(tmp_path, ts, [(64, 64)] * 10)
    r = _run(rec, "--sim-paced")
    assert r.returncode != 0 and "REFUSED" in r.stdout
    r2 = _run(rec, "--sim-paced", "--segments")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    segs = sorted(p.name for p in rec.glob("video_seg*.mp4"))
    assert segs == ["video_seg1.mp4", "video_seg2.mp4"]   # split AT the seek
    s1 = json.loads((rec / "video_seg1_sidecar.jsonl")
                    .open().readline())
    assert s1["mode"] == "sim-paced" and s1["frames"] == 5


def test_sim_paced_monotonic_single_with_chapters(tmp_path):
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg on PATH and no imageio-ffmpeg wheel")
    ts = [10, 12, 16, 20]
    rec = _mk_rec(tmp_path, ts, [(64, 64)] * 4)
    r = _run(rec, "--sim-paced")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (rec / "video.mp4").is_file()
    hdr = json.loads((rec / "video_sidecar.jsonl").open().readline())
    assert hdr["mode"] == "sim-paced" and hdr["frames"] == 4
    # the capture-order rerun (default mode) on a monotonic recording
    # embeds chapters from the key_event row — the playable research
    # video jumps TO ledger moments:
    r2 = _run(rec, "--fps", "5", "--out", rec / "co.mp4")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    blob = (rec / "co.mp4").read_bytes().decode("latin-1")
    assert "sight @ t=12" in blob


def test_present_adds_copy_and_never_touches_evidence(tmp_path):
    """entry 24 requirement 6: --present is an ADDED presentation
    layer, never a mutation of evidence. Recorded PNGs byte-identical,
    events.jsonl untouched, raw video.mp4 separate from
    video_presented.mp4; the sidecar carries BOTH time mappings
    (video_t for the raw copy, video_t_presented = (lead+idx)/fps for
    the presented one) and card frames are NEVER counted as footage;
    the presented chapters keep the event titles and gain TITLE/CLOSING
    entries shifted by the card lead-in. (No scenario.json exists
    above the synthetic rec: the title card still renders — every
    field UNKNOWN with its reason, never a guess.)"""
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg on PATH and no imageio-ffmpeg wheel")
    ts = [10, 12, 16, 20]
    rec = _mk_rec(tmp_path, ts, [(64, 64)] * 4)
    pngs = {p: p.read_bytes() for p in list(rec.glob("frame_*.png"))
            + list((rec / "events").glob("*.png"))}
    ev_before = (rec / "events.jsonl").read_bytes()
    r = _run(rec, "--fps", "5", "--present")
    assert r.returncode == 0, r.stdout + r.stderr
    for p, b in pngs.items():
        assert p.read_bytes() == b, p        # evidence bytes UNTOUCHED
    assert (rec / "events.jsonl").read_bytes() == ev_before
    assert (rec / "video.mp4").is_file()
    assert (rec / "video_presented.mp4").is_file()
    assert (rec / "cards" / "intro.png").is_file()
    assert (rec / "cards" / "outro.png").is_file()
    rows = [json.loads(l) for l in
            (rec / "video_sidecar.jsonl").read_text().splitlines()]
    hdr = rows[0]
    assert hdr["lead_in_frames"] == 20 and hdr["outro_frames"] == 20
    assert "video_presented" in hdr["presented"]
    assert hdr["frames"] == 4               # cards are NOT footage
    vf = [x for x in rows if x["kind"] == "video_frame"]
    assert all(x["video_t_presented"] == round((20 + i) / 5.0, 3)
               for i, x in enumerate(vf))
    cards = [x for x in rows if x["kind"] == "video_card"]
    assert len(cards) == 2 and all("NOT footage" in c["law"]
                                   for c in cards)
    blob = (rec / "video_presented.mp4").read_bytes().decode("latin-1")
    assert "TITLE CARD" in blob and "CLOSING CARD" in blob
    assert "sight @ t=12" in blob           # callout chapter survives
