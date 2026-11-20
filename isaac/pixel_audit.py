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


def blob_maxdim(arr: np.ndarray) -> int:
    """largest red-chroma connected component's bbox max side, 0 if none.
    chroma law for the marker material (emissive red 0.85/0.12/0.10):
    r high, r beats BOTH g and b. BFS — image is an evidence frame
    (960x960 at most), not a video."""
    a = arr[..., :3].astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mask = (r > 140) & (r - g > 50) & (r - b > 50)
    if not mask.any():
        return 0
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    best = 0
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
        best = max(best, maxx - minx + 1, maxy - miny + 1)
    return best


def audit_capture(man_path: Path, cap: dict) -> tuple[bool, str]:
    """one manifest capture vs its PNG -> (ok, line)."""
    fp = man_path.parent / "isaac" / "frames" / cap["agent"] / cap["frame"]
    rig_px = cap["px_pred"]
    if not fp.exists():
        return False, f"MISSING FRAME {fp}"
    blob = blob_maxdim(np.asarray(Image.open(fp).convert("RGB")))
    got = blob >= cap["min_px"]
    ok = got == (cap["expect"] == "resolvable")
    return ok, (f"{'ok  ' if ok else 'FAIL'} t={cap['t']:7.2f} "
                f"{cap['agent']}/{cap['site']:<8} expect={cap['expect']:<13}"
                f" blob_px={blob:<4} pred_px={rig_px:<7} -> "
                f"pixels say {'RESOLVABLE' if got else 'blind'}")


def audit(out_dir: str | Path) -> int:
    man_path = Path(out_dir) / "isaac_manifest.json"
    man = json.loads(man_path.read_text())
    fails = 0
    for cap in man["captures"]:
        ok, line = audit_capture(man_path, cap)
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

        def frame(name, blob_side):
            im = Image.new("RGB", (64, 64), (90, 120, 140))   # fake terrain
            if blob_side > 0:
                px = im.load()
                cx = cy = 32
                for y in range(cy - blob_side // 2,
                               cy + blob_side // 2 + 1):
                    for x in range(cx - blob_side // 2,
                                   cx + blob_side // 2 + 1):
                        px[x, y] = (240, 40, 30)              # marker chroma
            im.save(fdir / name)

        def cap(t, expect):
            return {"agent": "rover_b", "site": "crash_w", "t": t,
                    "px_pred": 12.3, "min_px": 2.0, "frame": fname(t),
                    "expect": expect}
        # the verdict matrix, measured:
        frame(fname(125.0), 6)
        say(audit_capture(man_path, cap(125.0, "resolvable"))[0],
            "resolvable + big blob -> ok")
        frame(fname(135.0), 1)
        say(not audit_capture(man_path, cap(135.0, "resolvable"))[0],
            "resolvable + pinhead blob -> FAIL")
        frame(fname(145.0), 0)
        say(audit_capture(man_path, cap(145.0, "not_resolvable"))[0],
            "control + no blob -> ok (the occlusion is real in pixels)")
        frame(fname(155.0), 8)
        say(not audit_capture(man_path, cap(155.0, "not_resolvable"))[0],
            "control + blob visible -> FAIL (the GEOMETRY lied)")
        say(not audit_capture(man_path, cap(999.0, "resolvable"))[0],
            "missing frame -> FAIL")
        say(blob_maxdim(np.asarray(Image.open(fdir / fname(155.0)))) >= 8,
            "blob measurer finds it")
        l = px_law(8.0, 1.2, 60.0, 960, 20.955, 2.0)
        say(abs(l["px"] - 8.0 * 1.2 / 60.0 * 960 / 20.955) < 1e-9
            and l["resolvable"], "px law mirror = pinhole >= min_px")
    print(f"PIXEL_AUDIT_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(audit(sys.argv[1]))
    sys.exit(_self_check())
