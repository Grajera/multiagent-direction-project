"""isaac/encode_video.py — the SMALLEST reliable video step: turn a
visual_playback PNG recording into a PLAYABLE H.264 MP4, OFFLINE and
CPU-side (no Kit, no GPU, no Isaac launch — strata can stay UP; the
author's GPU law holds: the recorder already did its GPU work, this
just packs the stills it left).

WHY this file exists (2026-11-24, the Stage-A GPU viewer session): the
window recorded 331 frames + event shots through goal, and the honest
header in visual_playback always said "No mp4 dependency: encode later
with ffmpeg if wanted." The author watched a real session and did NOT
get a playable video — the "later" was never built. This is that
later, as ONE offline command, not a second recording system:

    python3 -I isaac/encode_video.py <out>/<run>/isaac/visual_recording/<stamp>

What it writes (in the recording dir):
  video.mp4            H.264 (libx264, yuv420p, +faststart) of the
                       recorded frames IN CAPTURE ORDER — the viewer's
                       actual watch: the camera they held, the
                       pauses, the seeks. Constant VIDEO fps (--fps,
                       default 10) is a property of the ENCODER,
                       never a claim about SIM time: frames were
                       captured at the viewer's tempo (~one per 0.2
                       REAL s), and speed changes, pauses and seeks
                       make the SIM spacing irregular BY LAW. The
                       explicit frame->sim-time mapping is the sidecar.
  video_sidecar.jsonl  one header row (kind "video"): the encoding law,
                       fps, measured sim-dt min/max/median, pause
                       holds, seek segments, monotonic flag — the
                       honesty numbers. Then one row per video frame:
                       idx, png, sim t, view, video_t = idx/fps.
                       Event chapters map key_event rows to the frame
                       that crosses them (chapter start), so pausing
                       AT a chapter lands ON the ledger moment's
                       picture.

--present (entry 24, the presentation-evidence layer) ALSO writes
  cards/intro.png + cards/outro.png    the title card (research
                       preview: scenario, agents, mission goal,
                       authority/comms conditions, success criteria —
                       every field from scenario.json/the batch
                       manifest, UNKNOWN with its reason otherwise —
                       isaac/presentation.py) and the closing results
                       card (outcome, per-agent resources, baselines
                       on the SAME world fingerprint, the RL/LLM model
                       block).
  video_presented.mp4    title frames + the SAME frames + closing
                       frames, callout chapter titles, card chapters.
                       The RAW video.mp4 is written UNCHANGED by the
                       same run — presentation output and raw evidence
                       are separate files, never one mutated video
                       (the author's requirement 6). The sidecar gains
                       video_t_presented per frame + lead_in/outro
                       counts + card rows: ONE map, BOTH mappings,
                       each labeled.

HONESTY LAWS, pinned by --self-check and tests/test_encode_video.py:
  * NEVER claim a constant simulated-time interval: the sidecar prints
    the MEASURED dt stats and labels pause holds (t not moving) and
    seek segments (t going BACKWARD). A pause is a still, a seek is a
    cut — both stay visible, nothing is smoothed away.
  * --sim-paced encodes each frame for its OWN sim dt, so the video
    plays at MISSION speed; it refuses any non-monotonic recording by
    default (a negative dt is a lie the encoder will not tell) and
    splits into named monotonic segments with --segments.
  * Pauses, scrubbing and speed changes need no special encoder mode
    in the default capture-order mode: the frames ARE the recorded
    tempo; the sidecar names what happened.
  * The encoder RESOLVES an ffmpeg: --ffmpeg PATH, $FFMPEG env, PATH
    lookup, then the imageio-ffmpeg wheel's bundled STATIC ffmpeg
    (pip install imageio-ffmpeg — no sudo, ships libx264; THAT is how
    this box got an encoder on 2026-11-24). If NONE is found it fails
    LOUDLY with both install options — it never leaves a PNG pile
    pretending to be a video.
  * It re-measures NOTHING: no re-render, no new frames, no second
    ledger. events.jsonl + meta.json (visual_playback's rows) are the
    source; this tool only reads them. Event-shot rows (which carry
    event_kind) are NOT video frames — the sequence is the routine
    capture rows only; the stills live in events/ as stills.
  * chapters are embedded ONLY when sim t is monotonic (every frame's
    t >= the previous); otherwise the encode prints CHAPTERS SKIPPED
    and why — a chapter list that lies about time is worse than none.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

# python3 -I does NOT put the script's dir on sys.path (isolated mode):
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import presentation      # the text laws (isaac/presentation.py):
                        # title/closing card lines + event callouts —
                        # CPU-safe (PIL + stdlib + observe.Trace only)


def find_ffmpeg(explicit=None):
    """ONE encoder-resolution law, in priority order; returns
    (path, how) or (None, reason)."""
    cands = []
    if explicit:
        cands.append((explicit, "--ffmpeg"))
    env = os.environ.get("FFMPEG")
    if env:
        cands.append((env, "$FFMPEG"))
    w = shutil.which("ffmpeg")
    if w:
        cands.append((w, "PATH"))
    try:
        import imageio_ffmpeg
        cands.append((imageio_ffmpeg.get_ffmpeg_exe(), "imageio-ffmpeg wheel"))
    except Exception:
        pass
    for path, how in cands:
        if path and os.path.exists(path):
            return path, how
    return None, ("no encoder found — install one:  sudo apt install ffmpeg   "
                  "OR   python3 -m pip install imageio-ffmpeg")


def read_recording(rec_dir):
    """the recording's OWN rows — visual_playback wrote them; this tool
    reads, never re-measures. routine frame rows are the video; rows
    with event_kind (the event stills) are NOT frames of the sequence.
    Returns (frame_rows, key_event_rows, meta)."""
    ev_p = Path(rec_dir) / "events.jsonl"
    if not ev_p.is_file():
        raise SystemExit(f"FAIL: no events.jsonl in {rec_dir} — that file "
                         "IS the recording's record; without it a video "
                         "would be pixels without time. Not encoding.")
    rows = [json.loads(l) for l in ev_p.read_text().splitlines() if l.strip()]
    frames = [r for r in rows if r.get("kind") == "frame"
              and "event_kind" not in r]
    # the key-event index rows: NEW recordings say kind "key_event" (the
    # 2026-11-24 fix re-labeled them — entry 20's {"kind": "key_event",
    # **e} let the EVENT's own kind overwrite the label, so the 20261123
    # on-disk recordings carry them UNLABELED, their kind = the event
    # kind). Read both shapes honestly: anything that is not a frame
    # row, not a feed row, not our own output.
    key_ev = [r for r in rows if r.get("kind") not in
              ("frame", "event", "video", "video_frame")]
    if not frames:
        raise SystemExit(f"FAIL: no routine frame rows in {ev_p} — nothing "
                         "to encode (event stills alone are a gallery, "
                         "not a video)")
    missing = [r["frame"] for r in frames
               if not (Path(rec_dir) / r["frame"]).is_file()]
    if missing:
        raise SystemExit(f"FAIL: {len(missing)} recorded PNGs are MISSING "
                         f"from disk, first: {missing[0]} — a video built "
                         "over holes would silently repeat neighbours. "
                         "Not encoding.")
    meta_p = Path(rec_dir) / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.is_file() else {}
    return frames, key_ev, meta


def canvas_size(frames, rec_dir, force=None):
    if force:
        return force
    ws, hs = [], []
    for r in frames:
        with Image.open(Path(rec_dir) / r["frame"]) as im:
            ws.append(im.width)
            hs.append(im.height)
    return (max(ws) + max(ws) % 2, max(hs) + max(hs) % 2)


def normalized_frames(frames, rec_dir, tmp, canvas):
    """scale/letterbox each PNG onto ONE canvas (mixed views — overhead
    1280x720 and agent 960x960 in one recording — so ffmpeg sees a
    constant stream; the letterbox is HONEST padding, nothing is
    cropped)."""
    cw, ch = canvas
    paths = []
    same = True
    for r in frames:
        with Image.open(Path(rec_dir) / r["frame"]) as im:
            if im.size != (cw, ch):
                same = False
                break
    for i, r in enumerate(frames):
        out = os.path.join(tmp, f"f_{i:05d}.jpg")
        if same:
            shutil.copyfile(Path(rec_dir) / r["frame"],
                            os.path.join(tmp, f"f_{i:05d}.png"))
            paths.append(os.path.join(tmp, f"f_{i:05d}.png"))
            continue
        with Image.open(Path(rec_dir) / r["frame"]) as im:
            im = im.convert("RGB")
            if im.size != (cw, ch):
                s = min(cw / im.width, ch / im.height)
                im = im.resize((max(1, round(im.width * s)),
                                max(1, round(im.height * s))), Image.LANCZOS)
                pad = Image.new("RGB", (cw, ch), (0, 0, 0))
                pad.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2))
                im = pad
            im.save(out, quality=95)
        paths.append(out)
    return paths, same


def run_ffmpeg(ffmpeg, args):
    r = subprocess.run([ffmpeg, "-hide_banner", "-y", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        tail = (r.stderr or "").strip().splitlines()[-6:]
        raise SystemExit("FAIL: ffmpeg exited "
                         f"{r.returncode}: {' | '.join(tail)}")
    return r


def dt_stats(frames):
    ts = [float(r["t"]) for r in frames]
    dts = [round(b - a, 6) for a, b in zip(ts, ts[1:])]
    holds = sum(1 for d in dts if abs(d) < 1e-6)
    seeks = sum(1 for d in dts if d < -1e-6)
    pos = [d for d in dts if d > 1e-6]
    return {"sim_t_first": ts[0], "sim_t_last": ts[-1],
            "monotonic": seeks == 0,
            "pause_holds": holds, "seek_steps": seeks,
            "sim_dt_s": {"min": round(min(dts), 3) if dts else 0.0,
                         "max": round(max(dts), 3) if dts else 0.0,
                         "median": round(statistics.median(pos), 3) if pos
                         else 0.0}}


def write_sidecar(path, law, fps, frames, stats, mode, lead_in=None,
                  outro=None, presented=None, hud=None, hud_lead=None,
                  hud_outro=None):
    """ONE map, ALL copies' mappings: video_t is the raw video's time
    (frame i at i/fps); when --present ran, lead_in_frames/outro_frames
    and video_t_presented = (lead_in + i)/fps describe the PRESENTED
    copy; when --hud built its copy (entry 41, DESIGN 12.9.19), hud_out
    + video_t_hud = (hud_lead + i)/fps describe THAT one (hud_lead 0
    when the HUD copy carries no cards) — the evidence index reads
    THESE numbers, never a wall clock, so video metadata, screenshot
    rows and the index can never drift. A REFUSED hud (unprepped run)
    writes no hud fields: absent honest, never a mapping to a file
    that was refused."""
    with open(path, "w") as f:
        hdr = {"kind": "video", "law": law, "mode": mode,
               "video_fps": fps, "frames": len(frames),
               "video_s": round(len(frames) / fps, 3), **stats}
        if lead_in is not None:
            hdr["lead_in_frames"] = lead_in
            hdr["outro_frames"] = outro
            hdr["presented"] = presented
        if hud is not None:
            hdr["hud_out"] = hud
        f.write(json.dumps(hdr, sort_keys=True) + "\n")
        for i, r in enumerate(frames):
            row = {"kind": "video_frame", "idx": i, "frame": r["frame"],
                   "t": r["t"], "view": r["view"],
                   "video_t": round(i / fps, 3)}
            if lead_in is not None:
                row["video_t_presented"] = round((lead_in + i) / fps, 3)
            if hud_lead is not None:
                row["video_t_hud"] = round((hud_lead + i) / fps, 3)
            if "wall" in r:
                row["wall_s"] = r["wall"]      # real-capture stamps the
            f.write(json.dumps(row, sort_keys=True) + "\n")
        for ln, suff, li, ot in ((lead_in, "", lead_in, outro),
                                 (hud_lead, "_hud", hud_lead, hud_outro)):
            if ln is None or not ln:
                continue
            for card, fr, lo, hi in (
                    ("intro", f"cards/intro{suff}.png", 0.0,
                     round(ln / fps, 3)),
                    ("outro", f"cards/outro{suff}.png",
                     round((ln + len(frames)) / fps, 3),
                     round((ln + len(frames) + ot) / fps, 3))):
                f.write(json.dumps(
                    {"kind": "video_card", "card": card, "frame": fr,
                     "video_t_start": lo, "video_t_end": hi,
                     "law": "PREVIEW CARD — presentation artifact, "
                            "NOT footage, NOT sim time"},
                    sort_keys=True) + "\n")


def chapters_meta(frames, key_ev, fps, tmp, lead_in=0, total=None,
                  name="chapters.txt"):
    """MP4 chapters ONLY on a monotonic recording: chapter k starts at
    the FIRST frame whose sim t reaches event k. Non-monotonic -> None
    (caller prints CHAPTERS SKIPPED). With --present (lead_in > 0) the
    chapters SHIFT by the card frames and gain a TITLE + CLOSING
    chapter — the event chapter STARTS on the same ledger-frame the
    raw copy starts it on, only later by the card lead-in, so pausing
    at a chapter lands on the same picture in BOTH copies (the
    index/alignment law, tests pin it)."""
    ts = [float(r["t"]) for r in frames]
    if any(b < a for a, b in zip(ts, ts[1:])):
        return None
    marks = []
    if lead_in:
        marks.append((0, "TITLE CARD — preview (presentation, not "
                         "footage)"))
    for e in key_ev:
        t = float(e["t"])
        idx = next((i for i, tt in enumerate(ts) if tt >= t - 1e-9), None)
        if idx is None or idx >= len(ts):
            continue
        # NEW rows wear kind "key_event" + event_kind; the 20261123
        # rows wear the EVENT kind directly — title either honestly:
        marks.append((lead_in + idx,
                      f"{e.get('event_kind', e['kind'])} "
                      f"@ t={e['t']:g} {e.get('agent', '')}".strip()))
    total = total if total is not None else len(frames)
    if lead_in:
        marks.append((lead_in + len(frames),
                      "CLOSING CARD — results (presentation)"))
    marks = sorted(set(marks))
    if not marks:
        return None
    p = os.path.join(tmp, name)
    with open(p, "w") as f:
        f.write(";FFMETADATA1\nTIMEBASE=1/1000\n")
        for j, (idx, title) in enumerate(marks):
            start = int(idx / fps * 1000)
            end = (int(marks[j + 1][0] / fps * 1000) - 1
                   if j + 1 < len(marks) else int(total / fps * 1000))
            if end <= start:
                continue
            f.write(f"[CHAPTER]\nSTART={start}\nEND={end}\n"
                    f"title={title}\n")
    return p


def letterbox(im, canvas):
    """ONE honest-padding law, shared by normalized_frames' cards and
    the card paint: resize-fit, never crop; the pad is black."""
    cw, ch = canvas
    if im.size != (cw, ch):
        s = min(cw / im.width, ch / im.height)
        im = im.resize((max(1, round(im.width * s)),
                        max(1, round(im.height * s))), Image.LANCZOS)
        pad = Image.new("RGB", (cw, ch), (0, 0, 0))
        pad.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2))
        im = pad
    return im


def build_presentation(ffmpeg, rec, tmp, canvas, frames, paths, key_ev,
                       fps, card_seconds, out, cards=True, hud=False,
                       panel_w=0, compact=False):
    """--present: paint the two cards (presentation.intro_lines /
    summary_lines — scenario+ledger text, UNKNOWN honest, NEVER
    invented), write them to the recording's cards/ dir, and encode
    cards + THE SAME normalized frames + cards into
    video_presented.mp4 with shifted callout chapters. The raw
    video.mp4 and its rows were already written and are never touched
    — a presentation copy is an ADDED artifact, never a mutation of
    evidence.

    --hud (entry 41, DESIGN 12.9.19): footage frames carry the mission
    HUD as a SIDE PANEL (presentation.render_hud_panel +
    compose_hud_copy — never an overlay on the pixels): the panel text
    is replay_law.Mission.hud_lines at THAT frame's recorded sim t —
    the same law the in-window overlay prints. The copy is named
    video_hud.mp4 and is a labeled REVIEW artifact. REFUSED when the
    run dir was never PREPPED (no isaac_manifest.json): a panel of
    invented fields is the one thing this layer may never show; the
    raw + presented copies are unaffected. Returns (lead_in, outro),
    or None when the HUD was refused."""
    run_dir = presentation.find_run_dir(rec)
    mission = None
    if hud:
        if not (run_dir / "isaac_manifest.json").exists():
            print(f"HUD COPY REFUSED: {run_dir} has no isaac_manifest"
                  ".json — this run was never PREPPED, so NO field set "
                  "backs a HUD panel, and this layer never shows "
                  "invented fields (raw video.mp4 + any presented copy "
                  "above are complete and unaffected)")
            return None
        import replay_law          # CPU ledger law; only loaded for --hud
        mission = replay_law.Mission(run_dir)
    out_canvas = (canvas[0] + panel_w, canvas[1]) if hud else canvas
    n = max(1, round(card_seconds * fps)) if cards else 0
    cards_dir = rec / "cards"
    if cards:
        if compact:
            # entry 41b --compact-cards: the SAME cited lines, few of
            # them (the author's watch: no "long black screens of
            # text"); the full research cards remain for the flag-off
            # path — the two are different artifacts, both ledger-bound
            cc = presentation.compact_cards(run_dir, rec, frames)
            intro, outro = cc["intro"], cc["outro"]
        else:
            intro = presentation.intro_lines(run_dir, rec)
            outro = presentation.summary_lines(run_dir, frames)
        # a HUD copy re-renders the cards at ITS canvas — into card
        # files of their OWN: overwriting cards/intro.png would leave
        # the evidence index pointing at a PNG that is not the frame
        # already encoded into video_presented.mp4.
        suff = "_hud" if hud else ""
        ci = presentation.render_card(intro, out_canvas,
                                      cards_dir / f"intro{suff}.png")
        co = presentation.render_card(outro, out_canvas,
                                      cards_dir / f"outro{suff}.png")
    # separate frame dirs per copy: with --present AND --hud this
    # function runs TWICE in one tmp dir — sharing "pres" crashed the
    # second makedirs (and would mix the two encode sequences).
    pres = os.path.join(tmp, "pres_hud" if hud else "pres")
    os.makedirs(pres)

    def put(img, k):
        img.save(os.path.join(pres, f"f_{k:05d}.jpg"), quality=95)

    def footage(src, t, k):
        # letterboxed footage at its own canvas; with --hud the frame
        # gets the panel APPENDED to the right (pixels untouched) —
        # panel text re-derived from the ledgers at THIS row's t.
        foot = letterbox(Image.open(src).convert("RGB"), canvas)
        if mission is None:
            put(foot, k)
            return
        pn = os.path.join(pres, f"p_{k:05d}.png")
        presentation.render_hud_panel(mission.hud_lines(t),
                                      (panel_w, canvas[1]), pn)
        presentation.compose_hud_copy(foot, Image.open(pn),
                                      os.path.join(pres,
                                                   f"f_{k:05d}.jpg"))

    k = 0
    if cards:
        card1 = letterbox(Image.open(ci).convert("RGB"), out_canvas)
        for _ in range(n):
            put(card1, k)
            k += 1
    for src, r in zip(paths, frames):
        footage(src, r["t"], k)
        k += 1
    if cards:
        card2 = letterbox(Image.open(co).convert("RGB"), out_canvas)
        for _ in range(n):
            put(card2, k)
            k += 1
    chap_p = chapters_meta(frames, key_ev, fps, tmp, lead_in=n,
                           total=2 * n + len(frames),
                           name=("chapters_hud.txt" if hud else
                                 "chapters_presented.txt"))
    encode_sequence(
        ffmpeg, os.path.join(pres, f"f_%05d.jpg"), fps, out,
        ("MISSION-HUD COPY — footage frames carry a side PANEL whose "
         "text isaac/replay_law re-derived from the run's OWN ledgers "
         "at each frame's recorded sim t (VIEWER AID, PLAYBACK, not "
         "footage text, not live control); the panel never overlays "
         "the pixels; the raw evidence sequence rides video.mp4 "
         "beside it; frame->sim-time map = video_sidecar.jsonl"
         if hud else
         "PRESENTATION COPY — title + closing cards are PREVIEW CARD "
         "artifacts generated from scenario.json + ledger rows (NOT "
         "footage); the raw evidence sequence rides video.mp4 beside "
         "it; frame->sim-time map = video_sidecar.jsonl, column "
         "video_t_presented"), chapters=chap_p)
    if chap_p is None and key_ev:
        print("CHAPTERS SKIPPED (presented copy): sim t is not "
              "monotonic — same law as the raw copy; a chapter list "
              "that lies about time is worse than none")
    if hud:
        lead = (f"cards lead in {card_seconds:g} s each; " if n
                else "no cards — add --present for them; ")
        print(f"HUD COPY: {out}  {n} title + {len(frames)} footage + "
              f"{n} closing frames = {(2*n + len(frames))/fps:.1f} s "
              f"({lead}raw video.mp4 UNCHANGED, side panel appended "
              "per frame)")
    else:
        print(f"PRESENTED: {out}  {n} title + {len(frames)} footage + "
              f"{n} closing frames = {(2*n + len(frames))/fps:.1f} s "
              f"(cards lead in {card_seconds:g} s each; raw video.mp4 "
              "UNCHANGED)")
    return n, n


def monotone_segments(frames):
    segs, cur = [], []
    for r in frames:
        if cur and float(r["t"]) < float(cur[-1]["t"]) - 1e-9:
            segs.append(cur)
            cur = []
        cur.append(r)
    if cur:
        segs.append(cur)
    return segs


def encode_sequence(ffmpeg, imgs, fps, out, comment, chapters=None):
    args = ["-framerate", f"{fps}", "-start_number", "0",
            "-i", imgs,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-metadata", f"comment={comment}", out]
    run_ffmpeg(ffmpeg, args)
    if chapters:
        tmpc = out + ".chap.mp4"
        run_ffmpeg(ffmpeg, ["-i", out, "-i", chapters, "-map", "0",
                            "-map_metadata", "1", "-codec", "copy", tmpc])
        os.replace(tmpc, out)


def encode_paced(ffmpeg, frames, rec_dir, tmp, canvas, fps_q, out_base,
                 comment, seg_report):
    """--sim-paced: frame i holds for (t_{i+1} - t_i) SIM seconds, so
    the video plays at mission speed. Requires monotonic t per
    segment; each segment is its own mp4 with its OWN sidecar."""
    cw, ch = canvas
    segs = monotone_segments(frames)
    outs = []
    for k, seg in enumerate(segs, 1):
        durs = []
        for i in range(len(seg) - 1):
            d = float(seg[i + 1]["t"]) - float(seg[i]["t"])
            durs.append(max(1.0 / fps_q, round(d, 6)))
        durs.append(1.0 / fps_q)             # last frame holds one tick
        list_p = os.path.join(tmp, f"seg{k}_list.txt")
        with open(list_p, "w") as f:
            f.write("ffconcat version 1.0\n")
            for i, r in enumerate(seg):
                src = os.path.join(tmp, f"p_{k}_{i:05d}.jpg")
                with Image.open(Path(rec_dir) / r["frame"]) as im:
                    im = im.convert("RGB")
                    if im.size != (cw, ch):
                        s = min(cw / im.width, ch / im.height)
                        im = im.resize((max(1, round(im.width * s)),
                                        max(1, round(im.height * s))),
                                       Image.LANCZOS)
                        pad = Image.new("RGB", (cw, ch), (0, 0, 0))
                        pad.paste(im, ((cw - im.width) // 2,
                                       (ch - im.height) // 2))
                        im = pad
                    im.save(src, quality=95)
                f.write(f"file '{os.path.basename(src)}'\n"
                        f"duration {durs[i]}\n")
            f.write(f"file '{os.path.basename(os.path.join(tmp, f'p_{k}_{len(seg)-1:05d}.jpg'))}'\n")
        out = out_base if len(segs) == 1 else (
            os.path.splitext(out_base)[0] + f"_seg{k}.mp4")
        run_ffmpeg(ffmpeg, ["-f", "concat", "-safe", "0", "-i", list_p,
                            "-fps_mode", "passthrough",
                            "-c:v", "libx264", "-preset", "medium",
                            "-crf", "18", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart",
                            "-metadata", f"comment={comment}", out])
        stats = dt_stats(seg)
        vdir = stats["sim_dt_s"]
        sidcar = os.path.splitext(out)[0] + "_sidecar.jsonl"
        law = ("sim-paced: frame i holds for its OWN sim dt "
               f"(quantized to >=1/{fps_q:g} s); the sidecar's t is the "
               "ledger time — interval NOT constant unless the rows say so")
        write_sidecar(sidcar, law, fps_q, seg, stats, "sim-paced")
        outs.append(out)
        seg_report.append({"out": out, "frames": len(seg), **stats})
    return outs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("rec_dir", help="a visual_playback recording dir "
                                    "(meta.json + events.jsonl + PNGs)")
    ap.add_argument("--fps", type=float, default=10.0,
                    help="constant VIDEO fps for capture-order mode "
                         "(a property of the ENCODER, not of sim time)")
    ap.add_argument("--out", default=None,
                    help="output mp4 (default <rec_dir>/video.mp4)")
    ap.add_argument("--ffmpeg", default=None,
                    help="explicit ffmpeg path (else $FFMPEG, PATH, "
                         "imageio-ffmpeg wheel)")
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--sim-paced", action="store_true",
                    help="hold each frame for its OWN sim dt (video "
                         "plays at mission speed); refuses non-monotonic "
                         "recordings unless --segments is also given")
    ap.add_argument("--segments", action="store_true",
                    help="with --sim-paced: split at each seek into "
                         "named monotonic segments instead of refusing")
    ap.add_argument("--fps-quant", type=float, default=30.0,
                    help="--sim-paced: pacing quantization floor "
                         "(min hold per frame = 1/fps-quant s)")
    ap.add_argument("--present", action="store_true",
                    help="ALSO write the PRESENTATION copy: title + "
                         "closing cards (from scenario.json/ledgers, "
                         "UNKNOWN honest) and callout chapters -> "
                         "video_presented.mp4; the RAW video.mp4 is "
                         "still written and never mutated (capture-"
                         "order mode only)")
    ap.add_argument("--card-seconds", type=float, default=4.0,
                    help="--present: hold each card this many VIDEO "
                         "seconds")
    ap.add_argument("--compact-cards", action="store_true",
                    help="--present: SHORT cards (presentation."
                         "compact_cards — the same cited lines, few of "
                         "them, engine + PLAYBACK attribution kept) "
                         "instead of the full research preview/"
                         "results cards: the entry-41b brief's 'no long "
                         "black screens of text' for the demo copy; "
                         "pairs naturally with --card-seconds 2")
    ap.add_argument("--hud", action="store_true",
                    help="ALSO write the MISSION-HUD review copy: each "
                         "footage frame gets a side PANEL whose text "
                         "isaac/replay_law re-derives from the run's "
                         "OWN ledgers at that frame's sim t (DESIGN "
                         "12.9.19) -> video_hud.mp4; REFUSED unless the "
                         "run dir is PREPPED (isaac_manifest.json); the "
                         "panel never overlays footage; raw stays "
                         "byte-identical (capture-order mode only)")
    ap.add_argument("--hud-width", type=int, default=None,
                    help="--hud: panel width in px (default half the "
                         "footage canvas, min 360)")
    args = ap.parse_args()

    rec = Path(args.rec_dir)
    if not rec.is_dir():
        print(f"FAIL: {rec} is not a recording dir")
        return 1
    frames, key_ev, meta = read_recording(rec)
    ffmpeg, how = find_ffmpeg(args.ffmpeg)
    if not ffmpeg:
        print(f"FAIL: {how}")
        return 1
    print(f"ffmpeg: {ffmpeg}  ({how})")

    canvas = None
    with tempfile.TemporaryDirectory(prefix="enc_") as tmp:
        canvas = canvas_size(frames, rec,
                             (args.width, args.height)
                             if args.width and args.height else None)
        comment = ("LEVEL-2 PLAYBACK — decisions were made headless "
                   "BEFORE the window; frames are capture-ordered at the "
                   "viewer's tempo; frame->sim-time map rides "
                   "video_sidecar.jsonl beside this file")
        out_base = args.out or str(rec / "video.mp4")
        stats = dt_stats(frames)
        if args.sim_paced:
            if not stats["monotonic"] and not args.segments:
                print(f"REFUSED --sim-paced: the recording is NOT "
                      f"monotonic ({stats['seek_steps']} seek steps, "
                      f"{stats['pause_holds']} pause holds) — sim dt is "
                      "zero/negative there and the encoder will not "
                      "fake an interval. Re-run with --segments to get "
                      "one mp4 per monotonic run, or use the default "
                      "capture-order mode.")
                return 1
            if canvas[0] % 2 or canvas[1] % 2:
                canvas = (canvas[0] + canvas[0] % 2, canvas[1] + canvas[1] % 2)
            if args.present or args.hud:
                print("NOTE: --present/--hud ride the capture-order mode "
                      "(cards/HUD panel are review frames, not sim-"
                      "paced); encoding raw sim-paced only — rerun "
                      "without --sim-paced for those copies")
            seg_rep = []
            outs = encode_paced(ffmpeg, frames, rec, tmp, canvas,
                                args.fps_quant, out_base, comment, seg_rep)
            for s in seg_rep:
                print(f"SEGMENT {s['out']}: {s['frames']} frames  "
                      f"sim t {s['sim_t_first']:g}..{s['sim_t_last']:g}")
            print(f"ENCODE_OK ({len(outs)} mp4, sim-paced, ffmpeg via "
                  f"{how})")
            return 0

        paths, same = normalized_frames(frames, rec, tmp, canvas)
        pat = os.path.join(tmp, "f_%05d." + ("png" if same else "jpg"))
        chap = chapters_meta(frames, key_ev, args.fps, tmp)
        out = out_base
        encode_sequence(ffmpeg, pat, args.fps, out, comment,
                        chapters=chap)
        if chap is None and key_ev:
            print("CHAPTERS SKIPPED: sim t is not monotonic across the "
                  "recording (pauses/scrubs) — a chapter list that lies "
                  "about time is worse than none")
        lead_in = outro = None
        presented_out = None
        if args.present:
            presented_out = str(Path(out_base).with_name(
                Path(out_base).stem + "_presented.mp4"))
            lead_in, outro = build_presentation(
                ffmpeg, rec, tmp, canvas, frames, paths, key_ev,
                args.fps, args.card_seconds, presented_out,
                compact=args.compact_cards)
        hud_out = hud_lead = hud_outro = None
        if args.hud:
            panel_w = args.hud_width or max(360, canvas[0] // 2)
            hud_cand = str(Path(out_base).with_name(
                Path(out_base).stem + "_hud.mp4"))
            got = build_presentation(
                ffmpeg, rec, tmp, canvas, frames, paths, key_ev,
                args.fps, args.card_seconds, hud_cand,
                cards=args.present, hud=True, panel_w=panel_w,
                compact=args.compact_cards)
            if got:
                hud_out, hud_lead, hud_outro = hud_cand, got[0], got[1]
        write_sidecar(str(rec / "video_sidecar.jsonl"),
                      ("capture-order constant VIDEO fps (the viewer's "
                       "watch: speed changes, pauses and seeks stay "
                       "visible); sim-time spacing is NON-constant and "
                       "the MEASURED dt stats ride this row; every "
                       "frame's exact sim t is its own video_frame row"),
                      args.fps, frames, stats, "capture-order",
                      lead_in=lead_in, outro=outro,
                      presented=presented_out,
                      hud=hud_out, hud_lead=hud_lead,
                      hud_outro=hud_outro)
        size = os.path.getsize(out)
        if size <= 0:
            print("FAIL: ffmpeg wrote an empty file — the encode failed "
                  "and no claim is made")
            return 1
        print(f"VIDEO: {out}  {len(frames)} frames @ {args.fps:g} fps "
              f"= {len(frames)/args.fps:.1f} s of video, {size/1e6:.1f} MB, "
              f"canvas {canvas[0]}x{canvas[1]}")
        print(f"  sim t span {stats['sim_t_first']:g}..{stats['sim_t_last']:g} "
              f"s | frame dt min {stats['sim_dt_s']['min']:g} / median "
              f"{stats['sim_dt_s']['median']:g} / max "
              f"{stats['sim_dt_s']['max']:g} s — NON-constant by law; the "
              "frame->sim-time map rides video_sidecar.jsonl beside it")
        print(f"  {stats['pause_holds']} pause hold(s), "
              f"{stats['seek_steps']} seek step(s) kept visible "
              f"(monotonic={stats['monotonic']}); event chapters "
              f"{'embedded' if chap else 'SKIPPED'}")
    print(f"ENCODE_OK (ffmpeg via {how})")
    return 0


# ------------------------------------------------------------- self-check
# static CPU gate (system python3, strata up, no encoder executed — the
# EXECUTION half is tests/test_encode_video.py, which runs a real
# encode over synthetic frames when an ffmpeg is resolvable and skips
# cleanly where none is).

def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))
    src = Path(__file__).resolve().read_text()

    def lit(*parts):
        return "".join(parts)     # a positive pin spelling its own
                                  # searched token can never fail — the
                                  # repo's lesson, spelled in PARTS
    say(lit("libx", "264") in src and lit("yuv", "420p") in src
        and lit("+fast", "start") in src,
        "the MP4 law: H.264 + yuv420p + faststart — playable everywhere "
        "(the author's ask: 'an actual MP4 output, preferably H.264')")
    say(src.count("--ffmpeg") >= 2 and "$FFMPEG" in src
        and lit("imageio_ffmpeg.get_", "ffmpeg_exe") in src,
        "ONE encoder-resolution law in priority order: --ffmpeg, "
        "$FFMPEG, PATH, then the imageio-ffmpeg wheel's static binary "
        "(pip, no sudo) — and loud failure naming BOTH install paths "
        "when none exists")
    say(lit('"event_kind" not i', "n r") in src,
        "event STILLS are never video frames: the sequence is the "
        "routine capture rows only — the stills live in events/ as "
        "stills (and the sidecar's event rows carry event_kind)")
    say(lit('missing = [r["frame"] for r in ', "frames") in src
        and "Not encoding" in src,
        "holes in the PNG sequence FAIL LOUDLY and named — a video over "
        "missing frames would silently repeat neighbours")
    say(lit("video_", "sidecar.jsonl") in src and lit('"video_', 'fps"')
        in src and lit('"pause_', 'holds"') in src
        and lit('"seek_', 'steps"') in src,
        "the sidecar carries the mapping law + measured dt stats + "
        "pause/seek counts — the author's 'explicit frame-to-simulation-"
        "time mappings, and don't claim a constant simulated-time "
        "interval when frames were captured at uneven times'")
    say(lit("REFUSED --sim-", "paced") in src and lit("--", "segments")
        in src,
        "sim-paced mode refuses non-monotonic recordings (no faked "
        "intervals); --segments splits at seeks into named monotone "
        "runs, each with its own sidecar")
    say(lit("chapters", "_meta") in src and lit("CHAPTERS ", "SKIPPED")
        in src,
        "MP4 chapters only on a monotonic recording; otherwise the "
        "skipped chapters and their reason are PRINTED")
    say(lit("normalized", "_frames") in src and lit("LANC", "ZOS") in src
        and lit('Image.new("RGB", (cw, ch), (0, 0, ', '0))') in src,
        "mixed-view recordings (overhead 1280x720 + agent 960x960) "
        "letterbox onto ONE canvas with HONEST padding — nothing "
        "cropped, ffmpeg sees a constant stream")
    say(lit("read_", "recording") in src and lit("meta.", "json") in src
        and ("rep." + "create") not in src and ("isaac" + "sim") not in src,
        "this tool READS the recording's own rows and renders nothing: "
        "no Replicator, no " + "isaac" + "sim — offline CPU, strata can "
        "stay up (the forbidden tokens are spelled in PARTS here too: "
        "a pin that spells its own forbidden word can never fail)")
    say(lit('"--prese', 'nt"') in src and lit("video_prese", "nted")
        in src and lit("build_", "presentation") in src,
        "--present writes the PRESENTATION copy (video_presented.mp4) "
        "as an ADDED artifact — the raw video.mp4 and its rows are "
        "written first and never mutated: presentation output and raw "
        "evidence stay separate files (requirement 6)")
    say(lit('"video_t_pre', 'sented"') in src and lit('"lead_in_f',
        'rames"') in src and lit('"outro_', 'frames"') in src,
        "ONE sidecar carries BOTH mappings: video_t for the raw copy, "
        "video_t_presented = (lead_in + idx)/fps for the presented "
        "copy — the evidence index and a paused video can never "
        "disagree about when a moment plays")
    say(lit("render_", "card") in src and lit("PREVIEW ", "CARD") in src
        and lit("cards/", "intro.png") in src,
        "title + closing cards are painted by the SHARED text laws "
        "(isaac/presentation.py), labeled PREVIEW CARD - not footage, "
        "and land in the recording's cards/ dir — the isaac raw "
        "frames and every ledger stay untouched")
    say(lit("TITLE ", "CARD") in src and lit("CLOSING ", "CARD") in src
        and lit("lead_", "in=") in src,
        "presented chapters SHIFT by the card lead-in and gain TITLE/"
        "CLOSING entries — pausing at an event chapter lands on the "
        "SAME ledger-frame in both copies (event-to-frame alignment)")
    say(lit('"--hu', 'd"') in src and lit("video_", "hud") in src
        and lit("presentation.render_hud_p", "anel") in src,
        "entry 41 --hud: the MISSION-HUD review copy (video_hud.mp4) is "
        "built by the SHARED panel laws (presentation.render_hud_panel / "
        "compose_hud_copy — no local pixel code in the encoder) and is "
        "an ADDED file; the raw video.mp4 law is unchanged by it")
    say(lit("mission.hud_", "lines(t)") in src
        and lit("replay_l", "aw") in src,
        "the panel's text is re-derived from the run's OWN ledgers at "
        "EACH frame's recorded sim t through replay_law — the SAME law "
        "the in-window overlay prints (one HUD law, four renderers); "
        "the encoder invents no field and rewords none")
    say(lit("HUD COPY REFU", "SED") in src
        and lit("isaac_man", "ifest.json") in src,
        "the HUD copy is REFUSED when the run dir was never PREPPED: "
        "no run ledger backs a panel field, so no panel is painted — "
        "absent-honest, and the raw + presented copies above the "
        "refusal stay complete")
    say(lit('pres_hud" if hud else ', '"pres') in src,
        "the two presentation builds use SEPARATE tmp frame dirs: with "
        "--present AND --hud build_presentation runs twice per encode "
        "and shared one dir — the real first run crashed on the second "
        "makedirs (the first-real-run law bites the new tool too); the "
        "raw + presented encodes still finish first, HUD copy after")
    say(lit('"hud_', 'out"') in src and lit('"video_t_', 'hud"') in src,
        "the HUD copy rides the SAME sidecar join: hud_out in the "
        "header, video_t_hud per frame row, card rows only for the "
        "copy that HAS cards — every copy's clock is one column of "
        "ONE map, index/video/screenshots can never drift apart")
    print(f"ENCODE_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    sys.exit(main())
