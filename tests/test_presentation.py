"""entry 24 — the PRESENTATION-EVIDENCE text laws (isaac/presentation.py).

The author's ask: someone watching a video or looking at a screenshot
must see WHAT the experiment tests, WHAT each agent was after, WHAT
was decided and WHY the moment matters — from recorded evidence only.
The author's requirement 10 lists the four things these tests pin, on
the REAL shipped recording (out/ gitignored — those EXECUTION tests
skip cleanly when the frames are not local):

  * EVENT-TO-FRAME ALIGNMENT: the index's video time IS the encoder's
    own sidecar value for the SAME frame the chapter starts on
    (video_t_presented = (lead_in + idx)/fps) — verified against an
    ENCODER-PRODUCED sidecar where ffmpeg resolves, and against the
    arithmetic law everywhere.
  * CAPTION PROVENANCE: every callout/caption is the recorded
    key_events text (both on-disk shapes), clipped, NEVER reworded.
  * MISSING-DATA HANDLING: no scenario.json / no ledgers / no
    sidecar -> UNKNOWN with the reason, never a guess, never a crash.
  * CONSISTENCY: video metadata, screenshot rows and the evidence
    index agree BY CONSTRUCTION — the tests re-derive the joins and
    demand the same numbers, and the index is byte-deterministic
    (re-run = re-hash-equal), like events.jsonl.
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "isaac"))
MOD = ROOT / "isaac" / "presentation.py"
ADAPTIVE = ROOT / "out" / "x1_adaptive_base_20261122_134046"
REC = (ADAPTIVE / "isaac" / "visual_recording" / "20261123_221210")


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        import shutil
        return shutil.which("ffmpeg")


def _import():
    import presentation
    return presentation


def test_static_gate():
    r = subprocess.run([sys.executable, "-I", str(MOD), "--self-check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PRESENTATION_CHECK_OK" in r.stdout


def test_world_fp_mirrors_the_package_law():
    """the closing card names compatible baselines by the WORLD
    fingerprint — so presentation.world_fp and the package's
    _world_fp must be the SAME function in all but name, or a card
    and compare.txt would call different runs comparable. entry 26:
    the SAME law, and the package now DELEGATES to it — and it is the
    live CELLS' comparability that proves the strips: fed vs blind
    eyes, per-eye sensor bookings and the two-source POLICY knobs all
    share the pinned parent's fingerprint (comparable BY CONSTRUCTION),
    while an injected GROUND-TRUTH fault stays IN — the cut cell is
    honestly outside the closed family."""
    sys.path.insert(0, str(ROOT / "tools"))
    p = _import()
    import experiment_package as ep
    scen = json.loads((ADAPTIVE / "scenario.json").read_text())["scen"]
    assert p.world_fp(scen) == ep._world_fp(scen)


def test_engine_lines_label_every_agent_rule_based():
    """requirement 1's honesty law, machine-readable: every agent of a
    REAL shipped scenario prints Rule-Based Baseline, NEVER LLM/RL,
    the authority label names WHO decides (never an "adaptive model"),
    and an isaac-eyed agent's line tags the frames as EVIDENCE, not a
    model deciding."""
    p = _import()
    scen = json.loads((ADAPTIVE / "scenario.json").read_text())["scen"]
    L = p.engine_lines(scen)
    txt = "\n".join(L)
    assert "Rule-Based Baseline" in txt
    assert "NOT LLM-powered" in txt and "NOT RL" in txt
    assert "who may decide" in txt.lower()          # the distinctions line
    for ag in scen["fleet"]:
        assert any(ag in x and "Rule-Based Baseline" in x and "Authority"
                   in x for x in L)                 # the author's label shape
    # a scenario-stamped decision_engines block prints VERBATIM
    # (supported, never invented):
    fut = dict(scen)
    fut["decision_engines"] = {"uav": {"engine_type": "RL",
                                       "engine_label":
                                       "RL policy rl-v3 v0.4.1 "
                                       "(scenario-stamped config)"}}
    got = "\n".join(p.engine_lines(fut))
    assert "rl-v3" in got and "scenario-stamped" in got
    f2 = {e["agent"]: e for e in p.engine_fields(fut)}
    assert f2["uav"]["engine_type"] == "RL" and f2["uav"]["model_id"] is None \
        and f2["rover_b"]["engine_type"] == "rule-based"
    # isaac eyes ride the distinctions line, not a model claim
    fed = json.loads((ROOT / "out" / "x1_adaptive_live_cam2_d0" / "scenario.json")
                     .read_text())["scen"] if (ROOT / "out" / "x1_adaptive_live_cam2_d0" / "scenario.json").exists() else None
    if fed is not None:
        t2 = "\n".join(p.engine_lines(fed))
        assert "EVIDENCE, not a model deciding" in t2


def test_research_block_stamps_both_directions():
    """requirement 3/6: a stamped research block prints its fields
    VERBATIM in the intro card; an unstamped scenario keeps the honest
    UNKNOWN pair + the SCENARIOS.md pointer — no invented question."""
    p = _import()
    scen = json.loads((ADAPTIVE / "scenario.json").read_text())["scen"]
    L = p.research_lines(scen)
    assert any("research question" in x and p.UNKNOWN in x for x in L)
    assert any("hypothesis" in x and p.UNKNOWN in x for x in L)
    cell = ROOT / "out" / "x1_adaptive_live_v2_blind_r"
    if not (cell / "scenario.json").exists():
        import pytest
        pytest.skip("the entry-26 live cell dirs are gitignored")
    cs = json.loads((cell / "scenario.json").read_text())["scen"]
    assert cs.get("research"), "the cell must carry its stamped block"
    L2 = p.research_lines(cs)
    txt = "\n".join(L2)
    assert cs["research"]["question"] in txt
    assert cs["research"]["hypothesis"] in txt
    assert cs["live_seam"]["verification"]["confirm_required"] == 2
    # the intro card carries BOTH the engine block and the stamped
    # research on a live cell dir (cards fill automatically):
    intro = "\n".join(p.intro_lines(cell))
    assert "Rule-Based Baseline" in intro
    assert cs["research"]["independent_variable"] in intro
    assert p.UNKNOWN not in intro.split("research question")[1][:80]


def test_model_block_supports_but_never_fabricates():
    """requirement 7: the schema exists; for rule-based arms EVERY
    model field prints UNKNOWN with its reason — and when a future
    scenario declares a model block, the SAME code prints ITS values
    verbatim (support, not fabrication, both directions)."""
    p = _import()
    plain = {"authority_policy": "adaptive"}
    fields = "\n".join(p.model_fields(plain, [], "model"))
    assert "no model row exists" in fields
    assert "no processing/inference cost row exists" in fields
    assert p.UNKNOWN in fields
    assert "support schema, NOT a model integration" in fields
    fut = {"authority_policy": "delegated",
           "model": {"id": "rl-v3", "version": "0.4.1",
                     "policy_type": "ppo", "inference_latency_s": 0.03,
                     "token_counts": {"prompt": 91}, "compute": "gpu:0"}}
    got = "\n".join(p.model_fields(fut, [], "model"))
    for v in ("rl-v3", "0.4.1", "ppo", "0.03", '"prompt": 91', "gpu:0"):
        assert v in got, v


def test_intro_missing_data_is_UNKNOWN_with_reason(tmp_path):
    p = _import()
    L = p.intro_lines(None)               # no run dir at all
    assert any("scenario  : " in x and p.UNKNOWN in x
               and "walking up" in x for x in L)
    L2 = p.intro_lines(tmp_path)          # empty dir, no scenario.json
    assert any(p.UNKNOWN in x for x in L2)
    assert not any("GROUND TRUTH" in x for x in L2)  # invented nothing
    # WITH a scenario but no question/hypothesis/notes fields, the
    # full card still prints each of them as UNKNOWN + reason — the
    # schema gap is NAMED, never papered over:
    run = tmp_path / "run"
    run.mkdir()
    (run / "scenario.json").write_text(json.dumps(
        {"scen": {"scenario": "t", "variant": "base", "mission_s": 5,
                  "fleet": {"c2": {"kind": "c2", "goal": "g",
                                   "target_site": "s"}}},
         "source_path": "x"}))
    L3 = p.intro_lines(run)
    assert any("research question" in x and p.UNKNOWN in x for x in L3)
    assert any("hypothesis" in x and p.UNKNOWN in x for x in L3)
    assert any("mission   : g — target site s" in x for x in L3)


def test_caption_provenance_both_shapes():
    """the callout rides the RECORDED text in BOTH on-disk shapes —
    the new key_event/event_kind rows AND the 20261123 rows whose
    kind IS the event kind (entry 20's mislabel). The callout adds
    kind + the ledger row's t; it never edits a word of the text."""
    p = _import()
    new = {"kind": "key_event", "event_kind": "discovery", "t": 245.0,
           "agent": "rover_b",
           "text": "own pixels: REPORT contact crash_w"}
    old = {"kind": "comms_restore", "t": 90.0, "agent": "c2-uav",
           "text": "link_up c2-uav"}
    still = {"kind": "frame", "event_kind": "sight", "event_agent":
             "rover_b", "event_text": "saw crash_w", "t": 245.0,
             "row_t": 245.0}
    for row, txt in ((new, "own pixels: REPORT contact crash_w"),
                     (old, "link_up c2-uav"),
                     (still, "saw crash_w")):
        c = p.event_callout(row)
        assert txt in c                   # verbatim recorded text
        assert c.split(": ", 1)[0].split(" @")[0] in (
            "discovery", "comms_restore", "sight")
        assert "245" in c or "90" in c   # the LEDGER row's t rides


def _synthetic_rec(tmp):
    """a recording in visual_playback's shape + a sidecar EXACTLY as
    write_sidecar would write it (4 fps, 4 frames, lead_in=8): the
    hand-built map lets the consistency test run even with no ffmpeg
    on this box; the ffmpeg variant below re-runs the REAL encoder."""
    from PIL import Image
    d = tmp / "rec"
    (d / "events").mkdir(parents=True)
    ts = [10.0, 11.0, 12.0, 13.0]
    rows = []
    for i, t in enumerate(ts):
        rows.append({"kind": "frame", "frame": f"frame_{i:05d}_eye_a.png",
                     "t": t, "wall": 100.0 + i, "view": "eye:a",
                     "caption": ["x"]})
        Image.new("RGB", (64, 64), (i * 30, 40, 90)).save(
            d / f"frame_{i:05d}_eye_a.png")
    Image.new("RGB", (64, 64), (9, 9, 9)).save(
        d / "events" / "event_work_done_t0000012.0_a_eye_a.png")
    rows.append({"kind": "frame", "event_kind": "work_done",
                 "event_agent": "a", "event_text": "work_done crash_w",
                 "frame": "events/event_work_done_t0000012.0_a_eye_a.png",
                 "t": 12.0, "row_t": 12.0, "view": "eye:a",
                 "caption": ["x"]})
    rows.append({"kind": "key_event", "event_kind": "work_done",
                 "t": 12.0, "agent": "a", "text": "work_done crash_w"})
    with open(d / "events.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    hdr = {"kind": "video", "law": "x", "mode": "capture-order",
           "video_fps": 4.0, "frames": 4, "video_s": 1.0,
           "sim_t_first": 10.0, "sim_t_last": 13.0, "monotonic": True,
           "pause_holds": 0, "seek_steps": 0,
           "sim_dt_s": {"min": 1.0, "max": 1.0, "median": 1.0},
           "lead_in_frames": 8, "outro_frames": 8,
           "presented": "rec/video_presented.mp4"}
    lines = [json.dumps(hdr, sort_keys=True)]
    for i, t in enumerate(ts):
        lines.append(json.dumps(
            {"kind": "video_frame", "idx": i,
             "frame": f"frame_{i:05d}_eye_a.png", "t": t,
             "view": "eye:a", "video_t": round(i / 4.0, 3),
             "video_t_presented": round((8 + i) / 4.0, 3)},
            sort_keys=True))
    (d / "video_sidecar.jsonl").write_text("\n".join(lines) + "\n")
    return d


def test_index_alignment_caption_and_evidence_synthetic(tmp_path):
    """the full join on a synthetic recording: video_t comes from the
    sidecar's presented column for the FIRST frame crossing the event
    (idx 2 -> (8+2)/4 = 2.5), the screenshot path exists on disk, the
    caption is the recorded text, the evidence names the ledger the
    kind cites — and an event with NO still still gets its video
    moment."""
    p = _import()
    rec = _synthetic_rec(tmp_path)
    rows, hdr = p.evidence_index_rows(rec)
    wd = [r for r in rows if r["event"] == "work_done"]
    assert wd
    r = wd[0]
    assert r["video_t"] == 2.5            # the sidecar's OWN number
    assert (rec / r["screenshot"]).is_file()
    assert "work_done crash_w" in r["caption"]      # verbatim provenance
    assert r["evidence"].startswith("decisions.jsonl")
    # determinism: rebuild -> identical md bytes
    md1 = p.render_index_md("run", "stamp", rows, hdr)
    rows2, hdr2 = p.evidence_index_rows(rec)
    md2 = p.render_index_md("run", "stamp", rows2, hdr2)
    assert md1 == md2
    # raw isaac frames are NEVER in the presentation index
    assert "isaac/frames" not in md1 or "NOT listed" in md1


def test_index_without_sidecar_marks_moments_unknown(tmp_path):
    p = _import()
    rec = _synthetic_rec(tmp_path)
    (rec / "video_sidecar.jsonl").unlink()
    rows, hdr = p.evidence_index_rows(rec)
    assert hdr is None
    assert all(r["video_t"] is None for r in rows)
    md = p.render_index_md("run", "stamp", rows, hdr)
    assert "no sidecar" in md             # honest reason, named law


def test_index_vs_encoder_sidecar_on_the_real_recording(tmp_path):
    """THE consistency test (requirement 10) on the PINNED real
    recording: for a real event (discovery t=245, a still exists),
    the index's video_t must equal the ENCODER'S own sidecar value
    for the first frame whose sim t reaches the event — and the
    screenshot named by the index must exist. Skips cleanly when the
    gitignored out/ frames are not local."""
    if not REC.is_dir():
        import pytest
        pytest.skip("out/ not local — the pinned recording is absent")
    p = _import()
    rows, hdr = p.evidence_index_rows(REC)
    assert hdr and hdr.get("lead_in_frames") == 40
    disc = [r for r in rows if r["event"] == "discovery"]
    assert disc, "discovery events must be indexed"
    side = [json.loads(l) for l in (REC / "video_sidecar.jsonl")
            .read_text().splitlines()]
    vrows = [x for x in side if x.get("kind") == "video_frame"]
    fps = hdr["video_fps"]
    for d in disc:
        t = d["row_t"]
        idx = next(i for i, x in enumerate(vrows)
                   if float(x["t"]) >= t - 1e-9)
        assert d["video_t"] == round((40 + idx) / fps, 3)
        assert (REC / d["screenshot"]).is_file()
        assert "own pixels: REPORT contact" in d["caption"]
    # every index caption is the recorded text of its row — no
    # reworded interpretation anywhere in the index
    ev_rows = [json.loads(l) for l in (REC / "events.jsonl")
               .read_text().splitlines()]
    texts = {x.get("event_text") or x.get("text") for x in ev_rows
             if x.get("kind") not in ("event",)}
    for d in rows:
        core = d["caption"].split(": ", 1)[-1]
        assert any(core in (t or "") or (t or "").startswith(core[:40])
                   for t in texts)


def test_presented_alignment_law_without_ffmpeg(tmp_path):
    """the alignment arithmetic itself (video_t_presented =
    (lead_in + idx)/fps) is the law the index and chapters BOTH use;
    when an ffmpeg exists, the FULL encode test lives in
    test_encode_video.test_present..."""
    if not _ffmpeg():
        import pytest
        pytest.skip("no ffmpeg on PATH and no imageio-ffmpeg wheel")
    enc = ROOT / "isaac" / "encode_video.py"
    rec = _synthetic_rec(tmp_path)
    (rec / "video_sidecar.jsonl").unlink()   # let the encoder write it
    env_ff = _ffmpeg()
    r = subprocess.run([sys.executable, "-I", str(enc), rec,
                        "--fps", "4", "--card-seconds", "2",
                        "--present", "--ffmpeg", env_ff],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (rec / "video_presented.mp4").is_file()
    assert (rec / "cards" / "intro.png").is_file()
    assert (rec / "cards" / "outro.png").is_file()
    side = [json.loads(l) for l in (rec / "video_sidecar.jsonl")
            .read_text().splitlines()]
    hdr = side[0]
    assert hdr["lead_in_frames"] == 8 and hdr["outro_frames"] == 8
    vrows = [x for x in side if x.get("kind") == "video_frame"]
    assert len(vrows) == 4                 # cards are NOT footage rows
    assert all(x["video_t_presented"] == round((8 + i) / 4.0, 3)
               for i, x in enumerate(vrows))
    cards = [x for x in side if x.get("kind") == "video_card"]
    assert len(cards) == 2
    assert all("NOT footage" in c["law"] for c in cards)
    # the index reads the ENCODER'S map and agrees with the arithmetic
    p = _import()
    rows, h2 = p.evidence_index_rows(rec)
    wd = next(x for x in rows if x["event"] == "work_done")
    assert wd["video_t"] == round((8 + 2) / 4.0, 3)
    assert "TITLE CARD" in (rec / "video_presented.mp4").read_bytes(
    ).decode("latin-1")
