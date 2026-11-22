"""tests/test_isaac.py — gates for the isaac bridge.

The renderer itself (isaac/render_playback.py) is AUTHOR-RUN in a
Strata-down window; no pxr may execute in the suite (importing
isaacsim prompts the EULA). What these tests DO hold to law:
  * manifest: ledger saw:/confirmed: pairs become capture demands —
    exact 10 s grids across each credited window, controls strictly
    before the sim's first saw, marker z IS the loader's ground+0.6,
    digest stable across builds;
  * pixel_audit: the full verdict matrix (blob vs claim vs missing
    frame), and an end-to-end audit() that passes on honest frames and
    FAILS the day a tampered frame contradicts the ledger;
  * render_playback: compiles anywhere (imports inside main() keep it
    pxr-free at module level); run.sh keeps the author-side EULA in
    the launcher and nowhere else;
  * the OFFLINE BATCH (the GPU-session workflow): the config pins the
    prepped manifests (digest + capture count per dir); the driver's
    mechanics refuse drift, keep going past failures, record timeouts
    and missing frames, and flip the exit code honestly; the checker
    fails forged pixels, missing frames and env drift; the x1 arms
    share ONE render environment (the equivalence proof); the launcher
    carries no set -e on purpose (one dead render must not strand the
    batch) and the EULA stays author-side there too.
"""
import json
import py_compile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT / "isaac"))
import manifest as imod          # noqa: E402
import pixel_audit as pmod       # noqa: E402
import offline_batch as obmod    # noqa: E402
import batch_check as bcmod      # noqa: E402


def _mini_out(tmp_path):
    """a synthetic out dir with the REAL asset paths (the World cache
    exists on disk — that is what a manifest is FOR)."""
    yc = tmp_path / "mini.yaml"
    yc.write_text(f"""
world:
  terrain_heights_npy: {imod.World.__init__.__defaults__[0]}
  geom_npz: {imod.World.__init__.__defaults__[1]}
  bounds_m: [-500, -500, 500, 500]
fleet:
  c2: {{pos: [0, 0], tempo_s: 10}}
  rover_b:
    start: [130.0, 105.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
  uav:
    start: [75.0, 250.0]
    camera: {{focal_mm: 8.0, res_x: 960, apw_mm: 20.955, min_px: 2.0, marker_size_m: 1.2}}
sites:
  - name: crash_w
    kind: crash
    pos: [75.0, 275.0]
""")
    od = tmp_path / "out"
    od.mkdir()
    (od / "scenario.json").write_text(
        json.dumps({"scen": "mini", "source_path": str(yc)}))
    rows = []
    for i in range(170):                       # rover drives (130,105)->(75,275)
        f = min(1.0, i / 70.0)
        rows.append({"name": "rover_b", "t": 0.5 * i,
                     "x": 130.0 - 55.0 * f, "y": 105.0 + 170.0 * f,
                     "z": 39.96})
    for i in range(170):                       # uav HOVERS, never moves
        rows.append({"name": "uav", "t": 0.5 * i,
                     "x": 75.0, "y": 250.0, "z": 90.0})
    (od / "positions.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows))
    dec = [{"agent": "c2", "chosen": "order:go", "t": 10.0},
           {"agent": "rover_b", "chosen": "saw:crash_w", "t": 125.0},
           {"agent": "rover_b", "chosen": "confirmed:crash_w", "t": 165.0},
           {"agent": "uav", "chosen": "saw:crash_w", "t": 126.0},
           {"agent": "uav", "chosen": "confirmed:crash_w", "t": 166.0}]
    (od / "decisions.jsonl").write_text(
        "\n".join(json.dumps(d) for d in dec))
    return od


def test_claims_become_captures(tmp_path):
    m = imod.build(_mini_out(tmp_path))
    for agent, ts in (("rover_b", 125.0), ("uav", 126.0)):
        res = [c for c in m["captures"]
               if c["agent"] == agent and c["expect"] == "resolvable"]
        assert [c["t"] for c in res] == [ts, ts + 10, ts + 20, ts + 30,
                                         ts + 40]
        ctrl = [c for c in m["captures"]
                if c["agent"] == agent and c["expect"] == "not_resolvable"]
        assert 2 <= len(ctrl) <= imod.CONTROL_MAX
        assert all(c["t"] < ts for c in ctrl)
    assert not [c for c in m["captures"] if c["agent"] == "c2"]  # no eye


def test_marker_law_and_digest(tmp_path):
    od = _mini_out(tmp_path)
    m1, m2 = imod.build(od), imod.build(od)
    assert m1["digest"] == m2["digest"]
    mk = m1["markers"][0]
    w = imod.World()
    assert abs(mk["pos"][2] - (w.ground_at(75.0, 275.0) + 0.6)) < 1e-9
    assert mk["size_m"] == 1.2
    assert Path(m1["world"]["usd"]).exists()


def test_yaw_is_motion_not_myth(tmp_path):
    m = imod.build(_mini_out(tmp_path))
    import math
    y_move = round(math.degrees(math.atan2(170.0, -55.0)), 3)  # poses round to 3
    rstream = m["poses"]["rover_b"]
    assert rstream[0][4] == 0.0                        # no motion yet
    assert rstream[40][4] == y_move                    # yaw = atan2(drive)
    assert rstream[-1][4] == y_move                    # carried across stop
    assert all(r[4] == 0.0 for r in m["poses"]["uav"])  # hovers: no invented yaw


def _paint(fp, blob_side):
    fp.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (48, 48), (90, 120, 140))
    if blob_side > 0:
        px = im.load()
        for y in range(24 - blob_side // 2, 24 + blob_side // 2 + 1):
            for x in range(24 - blob_side // 2, 24 + blob_side // 2 + 1):
                px[x, y] = (240, 40, 30)
    im.save(fp)


def test_audit_passes_honest_then_fails_tampered(tmp_path):
    od = _mini_out(tmp_path)
    m = imod.build(od)
    (od / "isaac_manifest.json").write_text(json.dumps(m))
    froot = od / "isaac" / "frames"
    for c in m["captures"]:            # HONEST frames: pixels agree
        _paint(froot / c["agent"] / c["frame"],
               6 if c["expect"] == "resolvable" else 0)
    assert pmod.audit(od) == 0
    ctrl = [c for c in m["captures"] if c["expect"] == "not_resolvable"][0]
    _paint(froot / ctrl["agent"] / ctrl["frame"], 9)   # the lie: blob on a
    assert pmod.audit(od) == 1                          # control frame
    (froot / ctrl["agent"] / ctrl["frame"]).unlink()   # and a skipped frame
    assert pmod.audit(od) == 1


def test_render_playback_compiles_without_pxr():
    py_compile.compile(str(ROOT / "isaac" / "render_playback.py"),
                       doraise=True)


BAD_TOP = ("import pxr", "from pxr", "import isaacsim", "from isaacsim",
           "import omni", "from omni", "import rep", "from rep")


def _top_level_imports(src):
    """import lines at column 0 — module scope, i.e. what system python3
    would execute on a bare import (pxr inside main() is indented)."""
    return [ln for ln in src.splitlines()
            if ln.startswith(BAD_TOP)]


def test_launcher_keeps_the_eula_author_side():
    txt = (ROOT / "isaac" / "run.sh").read_text()
    assert "OMNI_KIT_ACCEPT_EULA=YES" in txt and "set -euo pipefail" in txt
    assert "isaaclab" in txt
    for f in ("manifest.py", "pixel_audit.py"):
        assert not _top_level_imports((ROOT / "isaac" / f).read_text()), f
    rp = (ROOT / "isaac" / "render_playback.py").read_text()
    assert not _top_level_imports(rp)                  # nothing at module level
    assert "\n    from pxr import" in rp               # all inside main()
    assert "\n    from isaacsim import" in rp
    assert "\n    import omni.replicator.core as rep" in rp


# ------------------------------------------------------- the offline batch

def test_offline_batch_mechanics_self_check():
    # preflight REFUSES a drifted manifest and renders nothing; a crash
    # and a hang are RECORDED without stranding the batch; a hung
    # renderer is killed at timeout_s; exit flips 1 on any failure and
    # 0 only when every demanded frame exists. stub renderer, CPU only.
    assert obmod._self_check() == 0


def test_batch_check_verdicts_self_check():
    # honest synthetic batch passes; a forged control blob, a deleted
    # frame and an env-section drift between x1 arms are all CAUGHT —
    # including by the cross-arm probe on identical capture lists.
    assert bcmod._self_check() == 0


def test_offline_batch_config_pins_the_prepped_manifests():
    # the batch config is PINNED truth: if this fails, PREP is stale —
    # re-prep CPU-side (python3 -I isaac/manifest.py <dir>) and
    # re-commit the config. no silent GPU render of a drifted manifest.
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    assert Path(cfg["venv_python"]).exists()      # run.sh hardcodes the same
    assert cfg["dirs"], "empty batch"
    for e in cfg["dirs"]:
        man = json.loads((ROOT / e["dir"] /
                          "isaac_manifest.json").read_text())
        assert man["digest"] == e["manifest_digest"], e["dir"]
        assert len(man["captures"]) == e["captures"], e["dir"]


def test_offline_launcher_keeps_the_batch_alive():
    txt = (ROOT / "isaac" / "offline_batch.sh").read_text()
    assert "set -uo pipefail" in txt, "the batch MUST survive a failed " \
        "render — deliberately no set -e"
    assert "\nset -e" not in txt and "set -euo" not in txt
    assert "OMNI_KIT_ACCEPT_EULA=YES" in txt      # EULA author-side, here
    assert "isaac/offline_batch.py" in txt
    for f in ("offline_batch.py", "batch_check.py"):
        assert not _top_level_imports((ROOT / "isaac" / f).read_text()), f


def test_x1_arms_share_ONE_render_environment():
    # the equivalence proof BEFORE trusting any cross-arm comparison:
    # the three arms' manifests agree byte-for-byte on the rendered
    # world (same map, same occluders, same rigs, same marker), clear
    # the SAME edit boxes, and differ ONLY in the shove's t — which is
    # exactly the policy doing its job (centralized 133 s vs 245 s).
    cfg = json.loads((ROOT / "isaac" / "offline_batch.json").read_text())
    arms = [e for e in cfg["dirs"] if str(e["arm"]) in
            ("centralized", "delegated", "adaptive")]
    assert len(arms) == 3
    ms = [json.loads((ROOT / e["dir"] / "isaac_manifest.json").read_text())
          for e in arms]
    assert len({bcmod.env_key(m) for m in ms}) == 1
    boxes = {tuple(tuple(x["boxes"]) for x in m["edits"]) for m in ms}
    assert len(boxes) == 1
    ts = {tuple(x["t"] for x in m["edits"]) for m in ms}
    assert len(ts) == 2, "the arms must NOT script identical shove times"
