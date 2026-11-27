"""isaac/batch_check.py — the CPU analysis AFTER the GPU session.

run:  python3 -I isaac/batch_check.py             # self-check (synthetic)
      python3 -I isaac/batch_check.py latest      # newest out/isaac_batch_*/
      python3 -I isaac/batch_check.py out/isaac_batch_<stamp>
reads a batch's summary.json (written by isaac/offline_batch.py), each
out dir's isaac_manifest.json + isaac/frames/, and answers FOUR
questions — then writes <batch>/batch_report.json and prints the same.
exit 0 only when EVERY answer is clean.

 1. RENDER STATUS — per dir: preflight verdicts, renderer exit, seconds,
    frames found vs demanded, the missing NAMES, the log tail. a dead
    or hung render shows exactly what it never painted. failures are
    reported, never swallowed.
 2. PIXEL AUDIT — isaac/pixel_audit.py VERBATIM (its own copy of the
    resolve law + chroma blob) over each arm's own manifest. the
    controls are the payoff: a blob on a pre-shove control means the
    GEOMETRY lied — the pile was not really where the ledger's law
    says it was. ALSO read here (entry 27): each dir's render-side
    evidence-quality ledger isaac/render_convergence.jsonl — a
    WARM_NOT_CONVERGED capture is reported UNRESOLVED and flips the
    exit; a stale render-state frame is NEVER silently a trustworthy
    positive or negative observation. A dir with NO ledger is
    reported as a pre-warm-law render (documented, never guessed).
 3. ENV AGREEMENT — the x1 equivalence proof, checked BEFORE trusting
    any cross-arm comparison: the three arms' manifests must agree
    byte-for-byte on world / marker_material / markers / occluders /
    rigs (ONE map, ONE sensing law), and clear the SAME edit boxes —
    their t MAY differ, because that t is the POLICY doing its job.
    where two arms demand the identical capture list (delegated vs
    adaptive on the 2026-11-22 stage: their pixel-claim ledgers
    coincided), the two SEPARATE render processes must reach the SAME
    resolvable/blind verdict per frame — a renderer non-determinism
    probe for free (blob px counts may jitter a few px at the AA
    boundary; a VERDICT flip may never).
 4. KNOWN PY-vs-ISAAC DIFFERENCES — static, honest; read with the
    numbers. the playback bridge (levels 1-2) validates GEOMETRY; it
    never validates comms, authority or decision behavior, and the
    interactive stage (isaac feeds, agents decide) is NOT built.
"""
from __future__ import annotations

import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixel_audit as pmod                       # noqa: E402 (CPU, honest)

ENV_SECTIONS = ("world", "marker_material", "markers", "occluders",
                "agents")

KNOWN_DIFFERENCES = [
    "LOS/occlusion: the sim slab-tests geom_npz AABBs (sample 2 m) over "
    "a terrain HEIGHT GRID; the isaac stage is the map USD with each "
    "AABB's own map prim hidden and the law's cube standing in its "
    "place (trap-4 swap) — pixels see the LEDGER's solids, not the "
    "map's porous rubble. the stage's terrain MESH vs the sampled grid "
    "can differ sub-cell; only AABBs are occluders by law.",
    "eyes: the sim's eye is the point at the position-row z (rover "
    "ground+2 m, uav ground+80 m) + the pinhole px formula vs min_px; "
    "the isaac camera sits at that exact pose aiming at the marker "
    "center, but the audit measures the largest red-chroma BLOB, not "
    "the formula — the pred/blob columns agree meaningfully near the "
    "min_px boundary; far from it both verdicts saturate.",
    "marker: ONE cube per site at the loader's ground+0.6 (min "
    "marker_size_m wins if rigs disagree), emissive material from the "
    "manifest — the audit thresholds exactly that chroma law.",
    "edits: AABBs clear INSTANTLY at t_edit (t_edit is the clear side) "
    "in BOTH worlds; the shove's physical motion is simulated in "
    "NEITHER.",
    "light: the stage adds a DistantLight fill (a bare stage is pitch "
    "black); the sim has no lighting law — the chroma threshold "
    "absorbs intensity.",
    "NOT validated by this track (level 3, NOT built): comms outages, "
    "authority seats, decision rows, energy — pixels see GEOMETRY, not "
    "policy; rover motion is a REPLAYED pose stream (yaw derived from "
    "motion), not simulated kinematics. interactive isaac (isaac feeds "
    "observations, agents decide) LANDED as stage B (entry 24, "
    "isaac/live_seam.py) — and what THIS track validates about it is "
    "still only geometry: a live run's own captures score through the "
    "same audit law; policy rows are scored by check.py, never here.",
]


def _manifest(d: Path) -> dict:
    return json.loads((d / "isaac_manifest.json").read_text())


def env_key(man: dict) -> str:
    return json.dumps({k: man[k] for k in ENV_SECTIONS}, sort_keys=True)


def audit_lines(out_dir: Path) -> tuple[list[str], int]:
    """pixel_audit.audit() verbatim, output captured as lines."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = pmod.audit(out_dir)
    lines = buf.getvalue().splitlines()
    fails = sum(1 for ln in lines if ln.startswith("FAIL")
                or ln.startswith("  FAIL"))
    return lines, (0 if rc == 0 else max(1, fails))


def claim_timeline(man: dict) -> dict:
    """what the arm CLAIMED, from its manifest: edit t, and per agent "
    "the first/last resolvable frame + control count — the timing the "
    "policy produced, side by side across arms."""
    per = {}
    for c in man["captures"]:
        e = per.setdefault(c["agent"], {"resolv_first": None,
                                        "resolv_last": None, "ctrl": 0})
        if c["expect"] == "resolvable":
            e["resolv_first"] = (c["t"] if e["resolv_first"] is None
                                 else min(e["resolv_first"], c["t"]))
            e["resolv_last"] = c["t"] if e["resolv_last"] is None \
                else max(e["resolv_last"], c["t"])
        else:
            e["ctrl"] += 1
    return {"edit_ts": [e["t"] for e in man["edits"]], "per_agent": per}


def cross_arm_probe(dirs: dict[dict], pairs: list[tuple[str, str]],
                    root: Path) -> list[dict]:
    """for arm pairs with byte-identical capture lists: measure the
    MARKER blob (position law, see pixel_audit) in BOTH renders.
    GATED ON THE VERDICT, not on exact px counts: two independent
    render sessions of the identical scene jitter a few px at the
    blob's anti-aliased boundary (measured 2026-11-23, batch 2:
    rover_b t=245 144 vs 145, uav 25 vs 26 — max 3 px; entry-19's
    whole-frame probe saw 21 px of the same fact at rust patches).
    DEMANDING byte-equal blob sizes would fail on renderer noise that
    no physics claim depends on. what MUST be identical is the
    claim: blob >= min_px in both renders or neither. a flip = the
    RENDERER disagreeing with itself (no ledger involved)."""
    out = []
    for a, b in pairs:
        ma, mb = dirs[a]["man"], dirs[b]["man"]
        if json.dumps(ma["captures"], sort_keys=True) != \
                json.dumps(mb["captures"], sort_keys=True):
            continue
        worst, diffs, flips = 0, [], []
        for cap in ma["captures"]:
            fa = root / a / "isaac" / "frames" / cap["agent"] / cap["frame"]
            fb = root / b / "isaac" / "frames" / cap["agent"] / cap["frame"]
            if not (fa.exists() and fb.exists()):
                continue                          # missing frames: the
            import numpy as np                    # audit already screams
            from PIL import Image                 # about those
            ia = np.asarray(Image.open(fa).convert("RGB"))
            ib = np.asarray(Image.open(fb).convert("RGB"))
            ba = int(pmod.blob_maxdim(
                ia, center=((ia.shape[1] - 1) / 2.0,
                            (ia.shape[0] - 1) / 2.0)))
            bb = int(pmod.blob_maxdim(
                ib, center=((ib.shape[1] - 1) / 2.0,
                            (ib.shape[0] - 1) / 2.0)))
            if ba != bb:
                diffs.append({"agent": cap["agent"], "t": cap["t"],
                              "site": cap["site"], "blob_a": ba, "blob_b": bb})
            if (ba >= cap["min_px"]) != (bb >= cap["min_px"]):
                flips.append({"agent": cap["agent"], "t": cap["t"],
                              "site": cap["site"], "blob_a": ba, "blob_b": bb,
                              "min_px": cap["min_px"]})
            worst = max(worst, abs(ba - bb))
        out.append({"pair": f"{a} vs {b}", "identical_captures": True,
                    "max_blob_diff": worst, "diffs": diffs[:20],
                    "verdict_flips": flips})
    return out


def check(batch_dir: str | Path, root: Path = None) -> int:
    root = root or Path(__file__).resolve().parent.parent
    batch_dir = Path(batch_dir)
    summary = json.loads((batch_dir / "summary.json").read_text())
    all_ok = True
    dirs = {}
    print(f"# batch {summary.get('batch','?')} stamp {summary.get('stamp')}"
          f"  renderer={summary.get('renderer')}")
    print("\n## 1. RENDER STATUS")
    for rec in summary["records"]:
        d = root / rec["dir"]
        man = _manifest(d)
        dirs[rec["dir"]] = {"man": man, "rec": rec}
        if rec["preflight_fail"]:
            print(f"  {rec['dir']:<45} PREFLIGHT_FAIL: "
                  f"{'; '.join(rec['preflight_fail'])}")
            all_ok = False
            continue
        r = rec["render"]
        ok = (not r["timed_out"]) and not r["frames_missing"]
        all_ok &= ok
        print(f"  {rec['dir']:<45} {rec['arm']:<12} "
              f"{'ok' if ok else 'FAIL'} rc={r['rc']} "
              f"{r['seconds']}s frames {r['frames_found']}/"
              f"{rec['captures_expected']}"
              + (f" MISSING {len(r['frames_missing'])}"
                 if r["frames_missing"] else "")
              + (" TIMED_OUT" if r["timed_out"] else ""))
        if r["log_tail"]:
            print("\n".join("      " + ln
                            for ln in r["log_tail"].splitlines()))

    print("\n## 2. PIXEL AUDIT (isaac/pixel_audit.py verbatim, per arm)")
    audits = {}
    for rec in summary["records"]:
        d = root / rec["dir"]
        if rec["preflight_fail"]:
            continue
        lines, fails = audit_lines(d)
        for ln in lines:
            print("  " + ln)
        conv = pmod.convergence_rows(d / "isaac_manifest.json")
        unc = sorted(f"{a}/{fr}" for (a, fr), c in conv.items() if not c)
        has_ledger = (d / "isaac" / "render_convergence.jsonl").exists()
        audits[rec["dir"]] = {"fails": fails, "unconverged": unc,
                              "convergence_ledger": bool(conv)
                              or has_ledger}
        # entry 28: EXISTS-vs-ABSENT is the honest read — a zero-capture
        # cell (blind_both) now gets a header-only ledger ("nothing had
        # to converge" is a FACT), while a dir with NO file at all is a
        # pre-warm-law render. Rows-vs-no-rows never conflates the two.
        if unc:
            print("  UNRESOLVED CAPTURES (renderer's ledger says "
                  "WARM_NOT_CONVERGED — scored NEITHER resolvable nor "
                  "blind; re-render through the warm law): "
                  + "  ".join(unc))
        elif not conv and not has_ledger and rec["captures_expected"]:
            print("  (no render_convergence.jsonl — pre-warm-law "
                  "render; documented, not guessed)")
        elif not conv and has_ledger:
            print("  (ledger present, zero capture rows — this cell "
                  "demanded zero captures; nothing had to converge)")
        all_ok &= (fails == 0 and not unc)

    print("\n## 3. ENV AGREEMENT (x1 equivalence proof)")
    x1 = [rec["dir"] for rec in summary["records"] if "/x1_" in rec["dir"]]
    env_equal = True
    for i, a in enumerate(x1):
        for b in x1[i + 1:]:
            eq = env_key(dirs[a]["man"]) == env_key(dirs[b]["man"])
            boxes_a = sorted(e["boxes"] for e in dirs[a]["man"]["edits"])
            boxes_b = sorted(e["boxes"] for e in dirs[b]["man"]["edits"])
            env_equal &= (eq and boxes_a == boxes_b)
            print(f"  {a.split('/')[-1]} vs {b.split('/')[-1]}: "
                  f"env sections {'EQUAL' if eq else 'DIFFER'}, "
                  f"edit boxes {'EQUAL' if boxes_a == boxes_b else 'DIFFER'}"
                  f" (edit t {dirs[a]['man']['edits']} vs "
                  f"{dirs[b]['man']['edits']} — t MAY differ: that is the "
                  "policy)")
    all_ok &= env_equal
    probes = cross_arm_probe(dirs, [(a, b) for i, a in enumerate(x1)
                                    for b in x1[i + 1:]], root)
    for p in probes:
        print(f"  cross-arm probe {p['pair']}: identical capture lists, "
              f"max blob diff {p['max_blob_diff']} px "
              f"(AA jitter, verdict-flip GATED), "
              f"verdict flips {len(p['verdict_flips'])}"
              + ("" if not p["diffs"] else f"  DIFFS {p['diffs']}"))
        all_ok &= (not p["verdict_flips"])
    print("  claim timeline (what each arm's policy produced, from the "
          "manifests):")
    for rec in summary["records"]:
        if "/x1_" not in rec["dir"]:
            continue
        man = dirs[rec["dir"]]["man"]
        tl = claim_timeline(man)
        print(f"    {rec['arm']:<12} edit t={tl['edit_ts']}  "
              + "  ".join(f"{a}: resolv {e['resolv_first']}..{e['resolv_last']}"
                          f" ctrl {e['ctrl']}"
                          for a, e in sorted(tl["per_agent"].items())))

    print("\n## 4. KNOWN PY-vs-ISAAC DIFFERENCES (read with the numbers)")
    for i, ln in enumerate(KNOWN_DIFFERENCES, 1):
        print(f"  {i}. {ln}")

    report = {"batch": summary.get("batch"), "stamp": summary.get("stamp"),
              "render": [{"dir": r["dir"], "arm": r["arm"],
                          "preflight_fail": r["preflight_fail"],
                          **({k: r["render"][k] for k in
                             ("rc", "seconds", "timed_out",
                              "frames_found", "frames_missing")}
                             if r.get("render") else {})}
                         for r in summary["records"]],
              "audit": audits, "env_agreement": env_equal,
              "cross_arm_probes": probes,
              "known_differences": KNOWN_DIFFERENCES,
              "all_ok": all_ok}
    (batch_dir / "batch_report.json").write_text(json.dumps(report, indent=1))
    print(f"\nBATCH_CHECK {'OK' if all_ok else 'FAILED'} "
          f"-> {batch_dir / 'batch_report.json'}")
    return 0 if all_ok else 1


# ------------------------------------------------------------- self-check
# synthetic batch, CPU ONLY (the driver's stub-renderer override paints
# honest chroma): the checker must pass an honest batch, flag forged
# pixels, flag a missing frame, and flag env drift — CAUGHT, not
# believed. reuses isaac/offline_batch.py's own mechanics so the
# summary SCHEMA coupling between driver and checker is itself tested.

def _self_check() -> int:
    import tempfile
    from PIL import Image
    import numpy as np
    import offline_batch as ob
    ok = []
    def say(c, m):
        ok.append(m) if c else (print(f"FAIL: {m}"), sys.exit(1))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "stage.usd").write_text("existence only")

        def make_dir(name, env_seed):
            d = td / "out" / name
            (d / "isaac").mkdir(parents=True)
            man = {"digest": f"dig-{name}", "out_dir": str(d),
                   "world": {"usd": str(td / "stage.usd"),
                             "seed": env_seed},
                   "marker_material": {"color01": [0.85, 0.12, 0.10],
                                       "emissive": 6.0},
                   "markers": [{"name": "s", "pos": [0, 0, 1.6],
                                "size_m": 1.2}],
                   "occluders": [{"i": 0, "name": "/root/x",
                                  "lo": [-1, -1, 0], "hi": [1, 1, 2]}],
                   "edits": [{"t": 10.0, "boxes": [0]}],
                   "agents": {"a": {"rig": {"min_px": 2.0}}},
                   "captures": [{"agent": "a", "site": "s",
                                 "t": 1.0 * i, "frame": f"s_t{i:08.2f}.png",
                                 "expect": ("resolvable" if i % 2 else
                                            "not_resolvable"),
                                 "min_px": 2.0, "px_pred": 30.0,
                                 "aim_at": [0, 0, 1.6]}
                                for i in range(4)]}
            (d / "isaac_manifest.json").write_text(json.dumps(man))
            return man

        make_dir("x1_alpha", 1)
        make_dir("x1_beta", 1)                    # SAME env as alpha
        (td / "painter.py").write_text(
            "import json,sys\n"
            "from pathlib import Path\n"
            "from PIL import Image\n"
            "d = Path(sys.argv[1])\n"
            "man = json.loads((d/'isaac_manifest.json').read_text())\n"
            "for c in man['captures']:\n"
            "    im = Image.new('RGB', (16, 16), (90, 120, 140))\n"
            "    if c['expect'] == 'resolvable':\n"
            "        px = im.load()\n"
            "        for yy in (5, 6, 7):\n"
            "            for xx in (5, 6, 7):\n"
            "                px[xx, yy] = (240, 40, 30)\n"
            "    f = d/'isaac'/'frames'/c['agent']/c['frame']\n"
            "    f.parent.mkdir(parents=True, exist_ok=True)\n"
            "    im.save(f)\n")
        cfg = {"batch": "bc-selfcheck", "venv_python": sys.executable,
               "renderer": [sys.executable, str(td / "painter.py")],
               "timeout_s": 30, "root": str(td),
               "dirs": [{"dir": f"out/{n}", "arm": n,
                         "manifest_digest": f"dig-{n}", "captures": 4}
                        for n in ("x1_alpha", "x1_beta")]}
        cp = td / "cfg.json"
        cp.write_text(json.dumps(cfg))
        rc, bdir = ob.run_batch(cp)
        say(rc == 0, "synthetic batch rendered honest")
        say(check(bdir, root=td) == 0, "honest batch: checker says OK")
        rep = json.loads((bdir / "batch_report.json").read_text())
        say(rep["env_agreement"] and rep["cross_arm_probes"]
            and rep["cross_arm_probes"][0]["max_blob_diff"] == 0
            and not rep["cross_arm_probes"][0]["verdict_flips"],
            "env agreement + identical-capture blob probe both ran clean")
        say(rep["audit"]["out/x1_alpha"]["convergence_ledger"] is False,
            "a pre-warm-law render (no ledger) is REPORTED as such — "
            "convergence is never invented from its absence")
        # entry 27: the renderer's evidence-quality ledger — a
        # WARM_NOT_CONVERGED row must FAIL the batch as UNRESOLVED,
        # never ride on as a trustworthy positive or negative:
        unc_cap = _manifest(td / "out" / "x1_alpha")["captures"][1]
        conv = (td / "out" / "x1_alpha" / "isaac" /
                "render_convergence.jsonl")
        conv.write_text(json.dumps({"kind": "header"}) + "\n"
                        + json.dumps({"kind": "capture", "agent": "a",
                                      "frame": unc_cap["frame"],
                                      "converged": False}) + "\n")
        say(check(bdir, root=td) == 1,
            "WARM_NOT_CONVERGED ledger row -> batch FAILED: the capture "
            "is UNRESOLVED (the pixel audit refuses it from the LEDGER, "
            "before pixels)")
        rep = json.loads((bdir / "batch_report.json").read_text())
        say(rep["audit"]["out/x1_alpha"]["unconverged"]
            == [f"a/{unc_cap['frame']}"]
            and rep["audit"]["out/x1_beta"]["unconverged"] == [],
            "the report names the unconverged capture PER DIR")
        conv.unlink()
        say(check(bdir, root=td) == 0,
            "ledger removed -> honest batch OK again (the frame itself "
            "is honest; only the LEDGER's word gates it)")
        # the lie 1: paint a control frame visible in beta only
        ctrl = [c for c in _manifest(td / "out" / "x1_beta")["captures"]
                if c["expect"] == "not_resolvable"][0]
        fp = td / "out" / "x1_beta" / "isaac" / "frames" / "a" / ctrl["frame"]
        im = Image.open(fp); pxs = im.load()
        for yy in (4, 5, 6, 7):
            for xx in (4, 5, 6, 7):
                pxs[xx, yy] = (240, 40, 30)
        im.save(fp)
        say(check(bdir, root=td) == 1, "forged control blob -> FAILED")
        rep = json.loads((bdir / "batch_report.json").read_text())
        say(rep["audit"]["out/x1_beta"]["fails"] >= 1,
            "the audit names the lie")
        say(rep["cross_arm_probes"][0]["max_blob_diff"] > 0
            and rep["cross_arm_probes"][0]["verdict_flips"],
            "the cross-arm probe caught the forgery AS A VERDICT FLIP")
        # the lie 2: env drift — one occluder differs in beta's manifest
        mb = _manifest(td / "out" / "x1_beta")
        mb["occluders"][0]["hi"][0] = 1.5
        (td / "out" / "x1_beta" / "isaac_manifest.json").write_text(
            json.dumps(mb))
        say(check(bdir, root=td) == 1, "x1 env-section drift -> FAILED")
    print(f"BATCH_CHECK_CHECK_OK ({len(ok)} items)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1 or "--self-check" in sys.argv:
        sys.exit(_self_check())          # house gate pattern: no args = self-check
    arg = sys.argv[1]
    if arg == "latest":
        cands = sorted((Path(__file__).resolve().parent.parent
                        / "out").glob("isaac_batch_*"))
        if not cands:
            print("no out/isaac_batch_* dirs — run ./isaac/offline_batch.sh"
                  " (strata-down window) first")
            sys.exit(1)
        arg = str(cands[-1])
    if not (Path(arg) / "summary.json").exists():
        print(f"no summary.json in {arg} — that is not a batch dir "
              "(isaac/offline_batch.py writes one)")
        sys.exit(1)
    sys.exit(check(arg))
