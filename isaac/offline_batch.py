"""isaac/offline_batch.py — the GPU-session driver: ONE command, NO AI.

why this file exists (the hardware law): Isaac and the author's local
model fight for the same GPU, so they never run together. the author's
offline cycle, in full:
    tmux kill-session -t strata        # free the GPU
    ./isaac/offline_batch.sh           # THIS driver (no interaction)
    tmux new -s strata -d ~/Strata/run-iq3_s.sh
    ...model back...
    python3 -I isaac/batch_check.py    # CPU analysis of what was saved
the law this file holds:
  * NOTHING is decided on the GPU. the batch config
    (isaac/offline_batch.json) PRE-PINS every dir: its manifest digest
    + capture count, frozen CPU-side by isaac/manifest.py while the
    model was up. PREFLIGHT re-checks that truth before any GPU cycle:
    a drifted/missing manifest means PREP drifted — record it, skip
    the dir, never silently re-derive and never render a fiction.
  * one subprocess per dir: the venv python runs isaac/render_playback.py
    (the proven renderer, UNCHANGED); its exit frees the GPU before the
    next dir starts. no SimulationApp is ever stacked in one process.
  * CONTINUE-ON-FAILURE: one broken render must not strand the rest of
    the batch — the loop records and moves on (this is why the .sh
    carries no set -e).
  * failures and incomplete runs are DATA: per dir the summary records
    preflight verdicts, exit code, wall seconds, timeout flag, frames
    found vs frames demanded (by NAME — a render that dies mid-batch
    shows exactly what it never painted), and the log tail. everything
    lands in out/isaac_batch_<stamp>/summary.json. the analysis reads
    that later; nothing here waits for Claude.
  * module level imports NOTHING isaacsim-side; the EULA acceptance
    lives in isaac/offline_batch.sh, the human's own launcher (same
    law as isaac/run.sh). this file must py_compile and RUN its
    mechanics (self-check) on the system python3.

run:  python3 -I isaac/offline_batch.py [--config C] [--only SUBSTR]
      python3 -I isaac/offline_batch.py --self-check   # CPU mechanics only
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "isaac" / "offline_batch.json"
DEFAULT_RENDERER = "isaac/render_playback.py"


def load_config(path: str | Path) -> dict:
    return json.loads(Path(path).read_text())


def preflight(root: Path, entry: dict, venv_python: str) -> list[str]:
    """reasons this dir must NOT render ([] = clean). CPU-only, cheap:
    the pinned digest vs the manifest on disk, the capture count, the
    stage USD the render will open, the venv python that will run it."""
    reasons = []
    d = root / entry["dir"]
    mp = d / "isaac_manifest.json"
    if not d.is_dir():
        reasons.append(f"out dir missing: {d}")
        return reasons
    if not mp.exists():
        reasons.append(f"no {mp} — re-prep CPU-side: "
                       f"python3 -I isaac/manifest.py {entry['dir']}")
        return reasons
    man = json.loads(mp.read_text())
    if man.get("digest") != entry["manifest_digest"]:
        reasons.append(f"manifest digest drifted: disk says "
                       f"{man.get('digest','?')[:16]}…, config pins "
                       f"{entry['manifest_digest'][:16]}… — PREP is stale")
    if len(man.get("captures", [])) != entry["captures"]:
        reasons.append(f"capture count {len(man.get('captures', []))} != "
                       f"pinned {entry['captures']}")
    usd = man.get("world", {}).get("usd", "")
    if not usd:                       # empty-ground worlds (stage-b
        if not man.get("world", {}).get("empty"):   # law) pin usd=None +
            reasons.append("world declares neither stage USD nor empty")
    elif not Path(usd).exists():
        reasons.append(f"stage USD missing: {usd}")
    if not Path(venv_python).exists():
        reasons.append(f"venv python missing: {venv_python}")
    return reasons


def frames_found(d: Path, man: dict) -> tuple[int, list[str]]:
    """how many demanded frames exist, by NAME (the manifest's own
    naming law); the missing names ride the summary."""
    froot = d / "isaac" / "frames"
    have, missing = 0, []
    for c in man["captures"]:
        if (froot / c["agent"] / c["frame"]).exists():
            have += 1
        else:
            missing.append(f"{c['agent']}/{c['frame']}")
    return have, missing


def render_one(root: Path, entry: dict, man: dict, renderer: list[str],
               timeout_s: float) -> dict:
    """one dir through the renderer subprocess; the log lands in the
    out dir; NOTHING here raises — a crash is a record, not an exit."""
    d = root / entry["dir"]
    log = d / "isaac" / "render_log.txt"
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = renderer + [str(d)]
    t0 = time.monotonic()
    rc, timed_out = None, False
    try:
        with open(log, "wb") as lf:
            rc = subprocess.run(cmd, cwd=str(root), stdout=lf,
                                stderr=subprocess.STDOUT,
                                timeout=timeout_s).returncode
    except subprocess.TimeoutExpired:
        timed_out = True
    except OSError as e:
        with open(log, "a") as lf:
            lf.write(f"\n[offline_batch] spawn failed: {e}\n")
    # the exit code is INFORMATION; what decides ok is the frame audit
    # below (a renderer may exit 0 yet paint nothing — frames_found says
    # the truth) plus the timeout flag. the log tail names the reason.
    have, missing = frames_found(d, man)
    tail = "\n".join(log.read_text(errors="replace").splitlines()[-12:]) \
        if (missing or timed_out or rc not in (0, None)) else ""
    return {"renderer": cmd, "rc": rc,
            "seconds": round(time.monotonic() - t0, 1),
            "timed_out": timed_out, "log": str(log.relative_to(root)),
            "frames_found": have, "frames_missing": missing,
            "log_tail": tail}


def run_batch(config_path: str | Path, only: str | None = None,
              out_root: Path | None = None) -> tuple[int, Path]:
    """the whole batch; returns (exit code, batch dir). exit 0 only if
    every selected dir preflighted AND rendered with ALL frames found."""
    cfg = load_config(config_path)
    root = Path(cfg.get("root", ROOT))
    venv = cfg["venv_python"]
    renderer = cfg.get("renderer") or [venv, DEFAULT_RENDERER]
    if cfg.get("renderer"):
        print(f"RENDERER OVERRIDE (not isaac): {renderer}")
    timeout_s = float(cfg.get("timeout_s", 2400))
    stamp = time.strftime("%Y%m%d_%H%M%S")
    bdir = (out_root or root / "out") / f"isaac_batch_{stamp}"
    bdir.mkdir(parents=True, exist_ok=True)
    selected = [e for e in cfg["dirs"] if only is None or only in e["dir"]]
    records, all_clean = [], True
    print(f"offline batch {cfg.get('batch','?')}: {len(selected)} dirs "
          f"-> {bdir}")
    for entry in selected:
        name = entry["dir"]
        print(f"\n=== {name} ({entry.get('arm','?')})")
        pre = preflight(root, entry, venv)
        rec = {"dir": name, "arm": entry.get("arm", "?"),
               "manifest_digest": entry["manifest_digest"],
               "captures_expected": entry["captures"],
               "preflight_fail": pre}
        if pre:
            for r in pre:
                print(f"  PREFLIGHT FAIL: {r}")
            all_clean = False
        else:
            man = json.loads((root / entry["dir"] /
                              "isaac_manifest.json").read_text())
            r = render_one(root, entry, man, renderer, timeout_s)
            rec["render"] = r
            ok = (not r["timed_out"]) and not r["frames_missing"]
            if r["timed_out"]:
                print(f"  TIMEOUT after {r['seconds']}s — recorded")
            if r["frames_missing"]:
                print(f"  INCOMPLETE: {len(r['frames_missing'])} of "
                      f"{entry['captures']} frames never painted")
                if r["log_tail"]:
                    print("  log tail:\n" + "\n".join(
                        "    " + ln for ln in r["log_tail"].splitlines()))
            all_clean &= ok
            print(f"  {'OK' if ok else 'FAIL'}: {r['frames_found']}/"
                  f"{entry['captures']} frames in {r['seconds']}s")
        records.append(rec)
    summary = {"batch": cfg.get("batch", "?"), "stamp": stamp,
               "config": str(config_path),
               "renderer": renderer, "venv_python": venv,
               "timeout_s": timeout_s,
               "all_clean": all_clean, "records": records}
    (bdir / "summary.json").write_text(json.dumps(summary, indent=1))
    n_ok = sum(1 for r in records
               if not r["preflight_fail"] and r.get("render")
               and not r["render"]["timed_out"]
               and not r["render"]["frames_missing"])
    print(f"\nISAAC_OFFLINE_BATCH {'OK' if all_clean else 'DONE-WITH-FAILURES'}"
          f" ({n_ok}/{len(records)} dirs clean) -> {bdir/'summary.json'}")
    print("next (CPU, model back): python3 -I isaac/batch_check.py "
          f"{bdir.relative_to(root) if bdir.is_relative_to(root) else bdir}")
    return (0 if all_clean else 1), bdir


# ------------------------------------------------------------- self-check
# CPU mechanics, NO isaacsim: a stub renderer paints (or fails, or hangs)
# so the driver's LAWS are measured without a GPU: preflight refuses a
# drifted manifest and renders nothing; failures do not stop the batch;
# a timeout is recorded, not swallowed; incomplete runs name the exact
# frames never painted; the summary lands whole. the stub override is
# visible in the config and LOUD on stdout — a batch config that does
# not point at isaac says so.

def _self_check() -> int:
    import shutil
    import tempfile
    from PIL import Image
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        def make_dir(name, digest, n_cap):
            d = td / "out" / name
            (d / "isaac").mkdir(parents=True)
            man = {"digest": digest,
                   "captures": [{"agent": "a", "site": "s", "t": 1.0 * i,
                                 "frame": f"s_t{i:08.2f}.png",
                                 "expect": "resolvable" if i % 2 else
                                 "not_resolvable", "min_px": 2.0,
                                 "px_pred": 9.9} for i in range(n_cap)],
                   "world": {"usd": str(td / "stage.usd")}}
            (d / "isaac_manifest.json").write_text(json.dumps(man))
            return d, man

        (td / "stage.usd").write_text("not a usd, only its EXISTENCE is "
                                      "preflight-checked")
        vpy = sys.executable
        good, mgood = make_dir("dir_good", "aa" * 32, 4)
        tam, mtam = make_dir("dir_tampered", "bb" * 32, 4)
        mtam["digest"] = "ff" * 32                    # the drift
        (tam / "isaac_manifest.json").write_text(json.dumps(mtam))
        bad, _mbad = make_dir("dir_crash", "cc" * 32, 4)
        hang, _mh = make_dir("dir_hang", "dd" * 32, 4)
        (td / "painter.py").write_text(
            "import json,sys,time\n"
            "from pathlib import Path\n"
            "from PIL import Image\n"
            "d = Path(sys.argv[1])\n"
            "man = json.loads((d/'isaac_manifest.json').read_text())\n"
            "if d.name == 'dir_crash':\n"
            "    print('RENDER_FAIL: simulated'); sys.exit(1)\n"
            "if d.name == 'dir_hang':\n"
            "    time.sleep(30)\n"
            "for c in man['captures']:\n"
            "    if d.name == 'dir_tampered': break\n"
            "    if c['expect'] == 'resolvable':\n"
            "        f = d/'isaac'/'frames'/c['agent']/c['frame']\n"
            "        f.parent.mkdir(parents=True, exist_ok=True)\n"
            "        Image.new('RGB', (8, 8), (240, 40, 30)).save(f)\n"
        )
        cfg = {"batch": "selfcheck", "venv_python": vpy,
               "renderer": [vpy, str(td / "painter.py")], "timeout_s": 2.0,
               "root": str(td),
               "dirs": [
                   {"dir": "out/dir_good", "arm": "g",
                    "manifest_digest": "aa" * 32, "captures": 4},
                   {"dir": "out/dir_tampered", "arm": "t",
                    "manifest_digest": "bb" * 32, "captures": 4},
                   {"dir": "out/dir_crash", "arm": "c",
                    "manifest_digest": "cc" * 32, "captures": 4},
                   {"dir": "out/dir_hang", "arm": "h",
                    "manifest_digest": "dd" * 32, "captures": 4}]}
        cp = td / "cfg.json"
        cp.write_text(json.dumps(cfg))
        rc, bdir = run_batch(cp)
        s = json.loads((bdir / "summary.json").read_text())
        recs = {r["dir"]: r for r in s["records"]}
        say(s["renderer"] == cfg["renderer"], "stub override recorded in "
            "the summary (never silent)")
        say(len(s["records"]) == 4, "all 4 dirs in the summary — the "
            "crash/hang/preflight fail did NOT strand the batch")
        say(not recs["out/dir_good"]["preflight_fail"]
            and recs["out/dir_good"]["render"]["frames_found"] == 2
            and len(recs["out/dir_good"]["render"]["frames_missing"]) == 2,
            "good dir: painter painted the resolvable half; the OTHER "
            "half is recorded MISSING by name (mechanics only — blob "
            "content is batch_check's law)")
        say(recs["out/dir_tampered"]["preflight_fail"]
            and "render" not in recs["out/dir_tampered"],
            "drifted manifest digest: preflight REFUSED, nothing rendered")
        say(recs["out/dir_crash"]["render"]["frames_found"] == 0
            and "RENDER_FAIL" in recs["out/dir_crash"]["render"]["log_tail"],
            "renderer exit 1: recorded with log tail, batch continued")
        say(recs["out/dir_hang"]["render"]["timed_out"]
            and recs["out/dir_hang"]["render"]["seconds"] < 10,
            "hung renderer KILLED at timeout_s and recorded — no batch "
            "hangs forever")
        say(s["all_clean"] is False and rc == 1, "failures flip exit 1")
        # and an all-clean batch flips exit 0:
        cp2 = td / "cfg2.json"
        cfg2 = dict(cfg, dirs=[cfg["dirs"][0]], batch="selfcheck2")
        cp2.write_text(json.dumps(cfg2))
        (td / "painter.py").write_text(  # honest painter this time
            (td / "painter.py").read_text().replace(
                "if c['expect'] == 'resolvable':", "if True:"))
        rc2, bdir2 = run_batch(cp2)
        say(rc2 == 0, "all frames found -> exit 0")
        say(json.loads((bdir2 / "summary.json").read_text())["all_clean"],
            "all_clean flips True only with every frame painted")
        shutil.rmtree(bdir, ignore_errors=True)
        shutil.rmtree(bdir2, ignore_errors=True)
    print(f"OFFLINE_BATCH_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        sys.exit(_self_check())
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--only", default=None,
                    help="render only dirs whose name contains SUBSTR")
    a = ap.parse_args()
    sys.exit(run_batch(a.config, only=a.only)[0])
