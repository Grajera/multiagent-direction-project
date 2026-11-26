# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-26, closing entry 27: THE STAGE-B GPU WINDOW RAN —
all ten live capture plans painted (out/isaac_batch_20261126_135853;
blind_both honestly painted ZERO, it demands ZERO) — and the batch
carried its FIRST audit FAIL: out/x1_adaptive_live_cam2_d0,
uav/crash_w t=246.0, expect resolvable (px_pred 14.4, min_px 2),
measured blob_px=0 — PIXEL_AUDIT_FAILED (1 of 23). The author's
order: investigate THAT failure before any collaborative-
verification conclusions or RL work; keep the independent detector
unless a detector defect is EVIDENCED; never weaken thresholds,
pinned digests or sim laws to make a gate pass; verify the WHOLE
batch summary, not the render count; preserve all evidence; prepare
the smallest targeted GPU re-render.

what happened, measured first: the complete batch verdict was READ
(all frames found everywhere, env agreement, 13/14 dirs GREEN, one
fail) and the batch's OWN cross-arm probe named the same capture as
the ONLY verdict flip among cells sharing manifest digest 414f5168…
— cam2_d0 / v2_d0 / v2_cut have BYTE-IDENTICAL capture plans and
rendered the SAME uav@246 capture as blob 0 / 27 / 16. The failing
frame was opened: its pose/aim match the manifest exactly (aim ==
marker pos, audit premise holds), its occluders (537/538/539/569)
cleared at t=245 by the ledger law, and its CENTER SHOWS THE MARKER
— a blown emissive core (255,239,234) at the principal point, not
grey cube, not terrain. Same dir, same pose: t=245 blob 19 PASSES,
t=256 blob 26 PASSES. The only difference is RENDER STATE: the
renderer stepped the orchestrator ONCE per capture, Replicator/RTX
carry accumulation/denoise/exposure state ACROSS steps, and
uav@246 sits at capture index 5 — the uav camera's FIRST step at
its pose, after the probe warmed 30+ steps at its UNSEEDED (0,0,0)
seat (only captures[0]'s agent was seeded). A fresh-pose first step
ships the PREVIOUS view: 35 chroma px in the center window against
100-269 in its converged neighbors. The detector is exonerated by
the twins (the same law reads 27 and 16); the sim decision is
untouched (the run's belief at 246 rode the PARENT dir's pinned
frame, uav@246 sha 95dfe5d3…, blob 26 detected — the honest CPU-
seeded-run-on-rendered-evidence form), so discovery / dwell /
two-source / outcome claims stand on evidence this defect never
touched; the bad frame belongs to the live dir's own response-
witness verification layer.

THE FIX, renderer-side only (pixel_audit's own law: if pixels and
ledger disagree, fix the RENDERER, never the thresholds): EVERY
camera seeds its own first capture pose before the probe; ONE
CAPTURE = ONE CONVERGED VIEW — warm_to_convergence steps until two
consecutive denoised frames agree (WARM_TOL 0.05 mean-abs, cap
WARM_MAX_STEPS 12) and ships the LAST frame; a view that never
settles prints WARM_NOT_CONVERGED LOUD and still ships its last
frame. The law is pure python (step/fetch injected) so --law-check
EXECUTES it on CPU: LAW_CHECK_OK 8 -> 11; tests/test_isaac.py
+test_capture_warm_law_executes. Thresholds, min_px, geometry,
scenarios, detectors, digests: ZERO changes. Pixels are STILL not
byte-identical across runs (per-run RTX RNG) — convergence buys the
stable VERDICT; the cross-arm probe (identical capture lists ⇒
refuse flips, jitter REPORTED) is the standing class guard.

THE FOLLOW-UP LAW (the author's next order, committed apart):
WARM_NOT_CONVERGED must be an EXPLICIT evidence-quality failure /
UNRESOLVED capture in the relevant validation results — it may
NEVER silently count as a trustworthy positive or negative Isaac
observation. Implementation: the warm-law renderer writes its OWN
per-capture evidence-quality ledger, isaac/render_convergence.jsonl
(header law + flushed rows agent/frame/steps/converged, written as
the frames land), and EVERY consumer refuses what it condemns
before anything rides it: pixel_audit scores the capture UNRESOLVED
from the LEDGER, before pixels (thresholds/chroma/position law
UNTOUCHED; gate 14 -> 18); isaac_observations gives it a SIXTH
verdict, render_unconverged — refused pre-pixel (no blob, no sha,
no verdict), never a bracket edge, never a REPORT-shaped candidate,
compare row RENDER_UNCONVERGED (gate 17 -> 24); live_seam REFUSES
the WHOLE cell on such a feed frame — the same loud refuse path as
a missing frame or a moved aim (test_unconverged_render_ledger_
refuses_the_cell); batch_check prints UNRESOLVED CAPTURES per dir,
records unconverged[] in the report, and flips all_ok (gate 7 ->
11). Absence is DOCUMENTED, never guessed: dirs rendered before the
ledger report "pre-warm-law render — no ledger"; convergence is
never invented from absence, and the real cam2_d0 dir keeps its
measured 1/23 FAIL exactly as defect_evidence documents it.

TESTED: full battery python3 -I -m pytest tests/ -q = 224 passed,
5 skipped (229 collected, 226 -> 227 -> 229) — one stale test
retired honestly: test_experiment_package pinned the live-cell
package exit 1 "frames owed"; the GPU PAINTED them, so the test now
scores BOTH directions off the on-disk manifest/frames (the
package's law is existence, never which session painted). isaac CPU
gates re-run GREEN: MANIFEST 15 / OFFLINE_BATCH 9 / REPLAY_LAW 30 /
LIVE_SEAM 29 UNCHANGED; PIXEL_AUDIT 14->18, ISAAC_DETECTIONS 17->24,
BATCH_CHECK 7->11 (the chain's teeth) + LAW_CHECK_OK 11 executed
under the batch's OWN venv python (pxr only, no Kit kernel, strata
UP safe). Evidence PRESERVED: out/
isaac_batch_20261126_135853/defect_evidence/ — the failing PNG
(sha e94b66d5…, matching the observations row), a same-pose passing
neighbor, the v2_d0 PASS twin, and defect_note.json carrying every
measured number and the sha of the feed frame the run actually used.

CHANGED files (fix commit): isaac/render_playback.py (seed-every-cam
+ the warm law + the ONE CAPTURE = ONE CONVERGED VIEW header law +
LAW_CHECK 8->11); tests/test_isaac.py (+rpmod import,
+test_capture_warm_law_executes, the LAW_CHECK 11 pin);
tests/test_experiment_package.py (both-directions live-cell exit
scoring). CHANGED files (chain commit): render_playback again (the
render_convergence.jsonl ledger) + isaac/pixel_audit.py,
isaac/isaac_observations.py, isaac/live_seam.py, isaac/batch_check.py
(the refuse-each-what-it-consumes chain, gates 18/24/—/11) +
tests/test_isaac.py (+the unconverged-observation pin) +
tests/test_live_seam.py (+test_unconverged_render_ledger_refuses_
the_cell); the six Markdown files by their roles (SCENARIOS.md
carries NO change — no scenario touched). NO src/, tools/,
manifest/pixel-audit thresholds/observation law, pinned digest or
pinned arm touched in EITHER commit.

NEXT (the author's hands, RUN.md's STAGE-B block, exact): ONE short
strata-down window — tmux kill-session -t strata;
./isaac/offline_batch.sh --only x1_adaptive_live (the TEN live dirs
THROUGH THE WARM LAW; the pinned four arms KEEP their 193341 frames
— one comparison family rides one render generation); strata back;
python3 -I isaac/batch_check.py latest (expect all_ok + zero
verdict flips); isaac_observations.py per live dir (the uav@246
DISAGREE row must flip to AGREE); package rebuilds (exit 0). That
CLOSES stage B's observation + experiment-package validation. RL
stays unstarted and gated — its gate being precisely this trust:
no model on camera evidence whose verdict depends on how many
frames the GPU happened to render beforehand.

lesson (the guard series gains its THIRTEENTH rhyme — 9 NAMES,
10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20
the LABEL, 21 the PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the
LOOP, 25 the CLOCK, 26 the VOICE, 27 the STATE): an evidence frame
whose look depends on the renderer's HISTORY observes the GPU's
schedule, not the world — identical digests rendered blob 0 and 27
of one capture; make the witness CONVERGE before it testifies, and
let the cross-arm probe keep listening, because it is the one that
turns a silent fluke into a measured class.
