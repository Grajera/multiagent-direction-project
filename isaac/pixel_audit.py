"""isaac/pixel_audit.py — do the PIXELS agree with the LEDGER?

INDEPENDENT of src/ on purpose (same separation as tools/ vs the
loader): this file re-implements the resolve law FROM FIRST PRINCIPLES
(pinhole: px = focal_mm * marker_size_m / dist_m * res_x / apw_mm;
resolvable iff px >= min_px) and MEASURES the real Isaac PNGs:
the marker's chroma blob (the manifest declares the material law —
emissive red — so the detector thresholds red-minus-green/blue), the
largest connected component, its bbox. For every capture the manifest
demanded:

    expect resolvable      -> a marker blob MUST be visible AND >= min_px
    expect not_resolvable  -> NO marker blob >= min_px may be visible
    frame missing          -> FAIL (the renderer skipped an evidence frame)

the controls are the real payoff: s2's sim claims crash_w is blind
BEHIND a real pile from every angle before the shove. if a control
frame shows the blob anyway, the GEOMETRY lied (the pile was not
really there, or the marker poked through) — a pixel-level proof that
no amount of offline geometry re-checking can fake.
(the stage is now SWAPPED to the law's world: the manifest ships
geom_npz's AABBs WITH their map-prim paths and render_playback hides
that mesh, stands the cube, and clears it at the world_edits t — the
first audits, 2026-11-20, failed 12 of 22 because the map's rubble
MESH (porous, and Pad_H6 sitting right over the marker) was the only
world the pixels ever saw. this file still measures pixels only: if
pixels and ledger disagree, fix the RENDERER, never the thresholds.)
(batch 2, 2026-11-23: the second audit round disagreed on 26 controls —
and the measurement showed NOTHING physical disagreed: occluder bounds
verify 778/778, the camera->marker rays slab-hit pile boxes, and the
frame CENTER (every capture aims_at the marker, verified 88/88, so the
marker projects to the principal point) showed grey law cube or
terrain, never a marker. the blobs were the map's OWN rust rocks,
which the swap leaves visible because they are not occluder AABBs.
the fix was a POSITION law in this file — see blob_maxdim — never a
threshold, never geometry, never the scenario.)

run:  python3 -I isaac/pixel_audit.py out/<dir>   # needs isaac/frames/
      python3 -I isaac/pixel_audit.py             # self-check (prints *_OK)
"""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

# the resolve law, copied on purpose (see header): if world.py's law and
# this mirror ever disagree, the audit SHOULD fail — that is the check.

def px_law(focal_mm, marker_size_m, dist_m, res_x, apw_mm, min_px):
    px = focal_mm * marker_size_m / max(dist_m, 1.0) * res_x / apw_mm
    return {"px": px, "resolvable": px >= min_px}


def components(mask: np.ndarray):
    """red-chroma connected components -> (size, minx, miny, maxx, maxy).
    chroma law for the marker material (emissive red 0.85/0.12/0.10):
    r high, r beats BOTH g and b — UNCHANGED since 2026-11-20; the
    batch-2 diagnosis of 2026-11-23 fixed a POSITION law, not this."""
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        minx = maxx = x0
        miny = maxy = y0
        while q:
            y, x = q.popleft()
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] \
                        and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        out.append((max(maxx - minx, maxy - miny) + 1,
                    minx, miny, maxx, maxy))
    return out


def convergence_rows(man_path: Path) -> dict:
    """(agent, frame) -> converged bool, from the renderer's OWN
    evidence-quality ledger isaac/render_convergence.jsonl (entry 27:
    an evidence frame ships ONLY after warm_to_convergence settles;
    a WARM_NOT_CONVERGED frame is recorded and must NEVER silently
    count as a trustworthy positive or negative pixel verdict).
    No ledger -> {} : frames rendered BEFORE the warm law (the pinned
    193341 batch) have no convergence rows — that is DOCUMENTED, not
    silently trusted or silently condemned; the sidecar rides the
    warm-law render, and the batch probe/audit judge what exists."""
    fp = Path(man_path).parent / "isaac" / "render_convergence.jsonl"
    if not fp.exists():
        return {}
    rows = {}
    for ln in fp.read_text().splitlines():
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r.get("kind") == "capture":
            rows[(r["agent"], r["frame"])] = bool(r["converged"])
    return rows


def _mask(arr):
    a = arr[..., :3].astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 140) & (r - g > 50) & (r - b > 50)


def centered_marker(arr: np.ndarray, center, win: int = 2):
    """THE marker measure, in full: (max_side, bbox) of the largest
    marker-chroma component whose bbox overlaps the (win x win) window
    at the principal point; (0, None) when none does. THE position law
    lives HERE so the audit and the stage-A observer (isaac/
    isaac_observations.py) can never tell two stories about one frame
    — one marker law, two consumers (same law-per-job rule as
    key_events serves card/shots/package)."""
    mask = _mask(arr)
    if not mask.any():
        return 0, None
    cx, cy = center
    best, bbox = 0, None
    for size, minx, miny, maxx, maxy in components(mask):
        if maxx < cx - win or minx > cx + win \
                or maxy < cy - win or miny > cy + win:
            continue
        if size > best:
            best, bbox = size, (minx, miny, maxx, maxy)
    return best, bbox


def blob_maxdim(arr: np.ndarray, center=None, win: int = 2) -> int:
    """largest marker-chroma component's bbox max side, 0 if none.

    THE POSITION LAW (batch 2 of 2026-11-23, measured before any
    change): the corrected renderer's frames agreed with the law on
    EVERY ray — each failing control's camera->marker segment slab-
    hits pile boxes (537/538/569/571/553...) whose law cubes verify
    778/778 correct world bounds on the REAL manifest, and the frame
    CENTER where the marker projects is grey cube (213,210,207) or
    terrain — no marker. What the OLD whole-frame law measured was
    the map's OWN rust rocks, which the trap-4 swap does NOT hide
    (they are not occluder AABBs): measured RGB (150,95,50) and
    (210,136,123) pass the red mask, e.g. a 45 px rust patch 510 px
    off center at uav t=100.66. The marker is NOT wherever red is —
    the marker projects to the frame's principal point, because EVERY
    capture aims_at the marker center (verified 88/88) and
    look_at_orient lands the aim exactly at the principal point. So
    ONLY a component whose bbox overlaps the (win x win) window at
    `center` counts as the marker; rust anywhere else is scenery.
    center=None keeps the whole-frame measure (diagnostics/tests that
    want to SEE the leak the fix addresses) — with a center, this is
    centered_marker's scalar face; the self-check pins that the two
    NEVER disagree."""
    if center is None:
        mask = _mask(arr)
        if not mask.any():
            return 0
        return max(size for size, *_ in components(mask))
    return centered_marker(arr, center, win)[0]


def audit_capture(man_path: Path, cap: dict, marker_pos=None,
                  converged=None) -> tuple[bool, str]:
    """one manifest capture vs its PNG -> (ok, line). The center-
    projection premise is CHECKED, not trusted: if the manifest ever
    aims somewhere other than the site marker, the audit's projection
    law has moved and this FAILS LOUDLY — the auditor must then be
    re-derived from the new aim law, never quietly retuned.
    `converged` (entry 27) is the renderer's own verdict for THIS
    frame from render_convergence.jsonl: False = WARM_NOT_CONVERGED —
    scored as an explicit UNRESOLVED evidence-quality FAIL from the
    LEDGER, before pixels are even measured (a stale-state frame can
    support neither resolvable nor blind); None = no ledger (pre-warm-
    law render — documented, judged from pixels as always)."""
    fp = man_path.parent / "isaac" / "frames" / cap["agent"] / cap["frame"]
    rig_px = cap["px_pred"]
    if not fp.exists():
        return False, f"MISSING FRAME {fp}"
    if converged is False:
        return False, (f"FAIL t={cap['t']:7.2f} {cap['agent']}/"
                       f"{cap['site']:<8} UNRESOLVED — RENDER NOT "
                       "CONVERGED (recorded by the renderer's own "
                       "render_convergence.jsonl; this capture is "
                       "scored NEITHER resolvable nor blind — "
                       "re-render through the warm law)")
    if marker_pos is not None:
        aim = cap.get("aim_at")
        if aim is None or len(aim) != len(marker_pos) \
                or not all(abs(float(a) - float(m)) < 1e-6
                                  for a, m in zip(aim, marker_pos)):
            return False, (f"FAIL t={cap['t']:7.2f} {cap['agent']}/"
                           f"{cap['site']:<8} AUDIT PREMISE MOVED: aim_at "
                           f"{aim} != marker pos {marker_pos} — the "
                           "center-projection law no longer holds; "
                           "re-derive the auditor, do not retune it")
    arr = np.asarray(Image.open(fp).convert("RGB"))
    H, W = arr.shape[0], arr.shape[1]
    blob = blob_maxdim(arr, center=((W - 1) / 2.0, (H - 1) / 2.0))
    got = blob >= cap["min_px"]
    ok = got == (cap["expect"] == "resolvable")
    return ok, (f"{'ok  ' if ok else 'FAIL'} t={cap['t']:7.2f} "
                f"{cap['agent']}/{cap['site']:<8} expect={cap['expect']:<13}"
                f" blob_px={blob:<4} pred_px={rig_px:<7} -> "
                f"pixels say {'RESOLVABLE' if got else 'blind'}")


def audit(out_dir: str | Path) -> int:
    man_path = Path(out_dir) / "isaac_manifest.json"
    man = json.loads(man_path.read_text())
    mpos = {m["name"]: m["pos"] for m in man["markers"]}
    conv = convergence_rows(man_path)      # entry 27: the renderer's own
    fails = 0                             # evidence-quality ledger
    for cap in man["captures"]:
        mp = mpos.get(cap["site"])
        if mp is None:  # the premise needs the marker's pos — missing
            ok, line = False, (f"FAIL t={cap['t']:7.2f} "
                               f"{cap['agent']}/{cap['site']:<8} site has no "
                               "declared marker in the manifest: the audit "
                               "cannot know where the marker projects")
        else:
            ok, line = audit_capture(man_path, cap, mp,
                                     conv.get((cap["agent"], cap["frame"])))
        print(line)
        fails += 0 if ok else 1
    n = len(man["captures"])
    if fails:
        print(f"PIXEL_AUDIT_FAILED ({fails} of {n} captures disagree)")
        return 1
    print(f"PIXEL_AUDIT_OK ({n} captures agree with the pixels)")
    return 0


# ------------------------------------------------------------- self-check

def _self_check() -> int:
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        man_path = td / "isaac_manifest.json"
        fdir = td / "isaac" / "frames" / "rover_b"
        fdir.mkdir(parents=True)

        def fname(t):
            # DUPLICATED format string — must stay byte-identical to the
            # manifest's frame_name law (the auditor finds its own frames).
            return f"crash_w_t{t:08.2f}.png"

        def frame(name, blob_side, off=False, rust=False):
            im = Image.new("RGB", (64, 64), (90, 120, 140))   # fake terrain
            if blob_side > 0:
                px = im.load()
                cx = cy = 32
                if off:                                        # 24 px away
                    cx = cy = 56
                col = (210, 136, 123) if rust else (240, 40, 30)
                for y in range(cy - blob_side // 2,
                               cy + blob_side // 2 + 1):
                    for x in range(cx - blob_side // 2,
                                   cx + blob_side // 2 + 1):
                        px[x, y] = col       # marker chroma, or rust leak
            im.save(fdir / name)

        MPOS = [75.0, 275.0, 32.36388931274414]                # real value

        def cap(t, expect, aim=MPOS):
            return {"agent": "rover_b", "site": "crash_w", "t": t,
                    "px_pred": 12.3, "min_px": 2.0, "frame": fname(t),
                    "expect": expect, "aim_at": list(aim)}
        # the verdict matrix, measured:
        frame(fname(125.0), 6)
        say(audit_capture(man_path, cap(125.0, "resolvable"), MPOS)[0],
            "resolvable + big blob -> ok")
        frame(fname(135.0), 1)
        say(not audit_capture(man_path, cap(135.0, "resolvable"), MPOS)[0],
            "resolvable + pinhead blob -> FAIL")
        frame(fname(145.0), 0)
        say(audit_capture(man_path, cap(145.0, "not_resolvable"), MPOS)[0],
            "control + no blob -> ok (the occlusion is real in pixels)")
        frame(fname(155.0), 8)
        say(not audit_capture(man_path, cap(155.0, "not_resolvable"), MPOS)[0],
            "control + blob visible -> FAIL (the GEOMETRY lied)")
        say(not audit_capture(man_path, cap(999.0, "resolvable"), MPOS)[0],
            "missing frame -> FAIL")
        say(blob_maxdim(np.asarray(Image.open(fdir / fname(155.0)))) >= 8,
            "blob measurer finds it")

        # THE POSITION LAW, reproduced from the 2026-11-23 batch-2 fail
        # (all 26 "marker blobs" were the map's rust rocks the trap-4 swap
        # does not hide — measured RGB (210,136,123), 45 px, ~510 px off
        # center at uav t=100.66 — while the frame CENTER was grey law
        # cube. the fix is where we look, never the chroma thresholds):
        frame(fname(165.0), 8, off=True, rust=True)
        arr165 = np.asarray(Image.open(fdir / fname(165.0)))
        say(blob_maxdim(arr165) >= 8,
            "whole-frame law WOULD count off-center rust (the 26 fails)")
        say(blob_maxdim(arr165, center=(31.5, 31.5)) == 0,
            "position law: off-center rust is scenery, marker window empty")
        say(audit_capture(man_path, cap(165.0, "not_resolvable"), MPOS)[0],
            "control + only off-center rust -> ok (control agrees now)")
        frame(fname(175.0), 6, rust=True)
        say(audit_capture(man_path, cap(175.0, "resolvable"), MPOS)[0],
            "centered blob counts even rust-hued (position wins, not hue)")
        # one marker law, two consumers: the stage-A observer reads the
        # SAME window measure as the audit — they can never disagree:
        arr175 = np.asarray(Image.open(fdir / fname(175.0)))
        m175 = centered_marker(arr175, center=(31.5, 31.5))
        say(m175 == (7, (29, 29, 35, 35))
            and m175[0] == blob_maxdim(arr175, center=(31.5, 31.5)),
            "centered_marker IS blob_maxdim's full face (same number; "
            "the 7-px square painted 29..35 gets its real bbox)")
        say(centered_marker(arr165, center=(31.5, 31.5)) == (0, None),
            "scenery-only frame: no size, no bbox (never a phantom marker)")
        say(not audit_capture(man_path, cap(175.0, "resolvable",
                                            aim=[75.0, 275.0, 99.0]),
                              MPOS)[0],
            "aim_at != marker pos -> FAIL LOUDLY (premise moved)")
        # entry 27: the renderer's OWN evidence-quality ledger — a
        # WARM_NOT_CONVERGED capture is UNRESOLVED, scored from the
        # LEDGER before pixels, never silently a positive or a negative
        # (the 2026-11-26 lesson: identical manifests, drifting verdicts):
        frame(fname(185.0), 6)             # an HONEST blob frame...
        say(audit_capture(man_path, cap(185.0, "resolvable"), MPOS,
                          converged=False)[0] is False
            and "UNRESOLVED — RENDER NOT CONVERGED" in audit_capture(
                man_path, cap(185.0, "resolvable"), MPOS,
                converged=False)[1],
            "converged=False -> UNRESOLVED FAIL even when the pixels "
            "would AGREE: a stale-state frame can prove nothing")
        say(audit_capture(man_path, cap(185.0, "resolvable"), MPOS,
                          converged=True)[0]
            and audit_capture(man_path, cap(185.0, "resolvable"), MPOS,
                              None)[0],
            "converged=True / no ledger (pre-warm-law render) -> pixels "
            "judged as always (documented, never silently condemned)")
        (td / "isaac_manifest.json").write_text(json.dumps(
            {"markers": [{"name": "crash_w", "pos": MPOS}],
             "captures": [cap(145.0, "not_resolvable"),
                          cap(185.0, "resolvable")]}))
        fconv = td / "isaac" / "render_convergence.jsonl"
        fconv.write_text(json.dumps({"kind": "header",
                                     "law": "warm_to_convergence"}) + "\n"
                         + json.dumps({"kind": "capture", "agent": "rover_b",
                                       "frame": fname(185.0),
                                       "converged": False}) + "\n")
        say(audit(td) == 1, "audit() reads the sidecar end to end: the "
                            "UNCONVERGED capture fails the run even "
                            "though its pixels would AGREE")
        fconv.unlink()
        say(audit(td) == 0, "no ledger -> convergence never INVENTED: "
                            "the same two captures pass from pixels alone")
        l = px_law(8.0, 1.2, 60.0, 960, 20.955, 2.0)
        say(abs(l["px"] - 8.0 * 1.2 / 60.0 * 960 / 20.955) < 1e-9
            and l["resolvable"], "px law mirror = pinhole >= min_px")
    print(f"PIXEL_AUDIT_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(audit(sys.argv[1]))
    sys.exit(_self_check())
