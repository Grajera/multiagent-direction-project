# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-26, closing entry 29: THE TEN-DIR RETOOLED RE-RENDER
RAN (out/isaac_batch_20261126_192426) and came back almost shut:
10/10 dirs painted their demanded frames, cross-arm probes ZERO
verdict flips, SEVEN of ten audits GREEN — and exactly THREE cells
(x1_adaptive_live_cam2_d0 / cam2_blind_u / v2_cut) still UNRESOLVED,
all on ONE capture: rover_b/crash_w_t00243.00.png, the evidence step
immediately before the world edit at t=245. The author's order: read
the three failures' per-step render_convergence rows against the
SUCCESSFUL renders of the same capture in the other variants; answer
five named questions (alternation? marker/occluder change? genuine
freshness? a boundary-case defect in the convergence criterion? a
camera/exposure/temporal/sync problem?); distinguish a legitimate
not-detected from renderer instability; PRESERVE the failed evidence
and change NO detector/sim law/pin/threshold to force green; find
the smallest justified correction + regression test + CPU
validation; if GPU work is needed, TARGET this single capture rather
than demanding another ten-dir batch; check whether the experimental
conclusions are materially affected; then close Stage-B validation,
generate all ten packages, prepare a concise research baseline
summary; then STOP renderer development and move to the first RL
coordination experiment, keeping the decision engine labeled
Rule-Based Baseline, separate from the Adaptive Authority policy;
six-doc lifecycle; commit; report precise next commands.

what the LEDGERS said, all five questions answered by the numbers
entry 28 finally put there: (1) NO detected/not-detected
alternation — the failing capture measures blob 0 at EVERY step in
all three dirs; the four dirs sharing the capture (d0 / d10 / v2_d0
/ v2_delay_u) CONVERGED at 3 fresh steps at blob 0; the same rover
view measures 146/147 DETECTED at t=245, right after the edit
clears the boxes — the control did its job. (2) NO unexpected
change — every twin rides manifest digest 414f5168…; law_visible's
stand-until-t_edit / clear-AT-t_edit law is EXECUTED by
--law-check; the capture's own why says "control: sim never
resolved crash_w for rover_b before t=245.0". (3) NOT genuinely
fresh — that IS the failure: steps 3..32 all sha8 771fa16b,
fresh=False, in all three dirs, and a scan found trailing-identical
runs NOWHERE else in the batch's 170+ captures. (4) the criterion
had a boundary-case defect — TWO: the reason classifier required
"every read but the FIRST identical" and MISSED a frozen TAIL, so
the rows read verdict_never_agreed while the verdict AGREED 30
times (blob 0 at every step) — the FEED had died, and the guard
blamed the VERDICT; and the loop then read the dead buffer 26 more
times. (5) NO camera/exposure/temporal/sync problem in the world:
the shipped PNGs are mean 0.000, min 0, max 0, uniq 1 — and
BYTE-IDENTICAL across the THREE separate render sessions. Entry 28
MEASURED that real RTX renders never match across runs; the only
bytes that CAN match across sessions are bytes that were NEVER
WRITTEN: a render product that DIED mid-capture, handing back its
all-zero buffer. Cross-run proof: the SAME dir solo-rendered 26
minutes earlier (batch 191811) audited CLEAN, and four twins in
THIS batch render the same pose LIT (mean 12.2, std 5.6, uniq
33-35). So: the observation is legitimately NOT-DETECTED; tonight's
failure is purely RENDER STATE.

impact on the conclusions, measured: NONE moves. rover@243 is a
manifest-DECLARED negative control whose only research job is
proving the shove at 245 mattered, and it has measured NOT-DETECTED
everywhere it has ever been painted (four fresh-converged twins;
the frozen frame itself measures 0; the five cells whose earlier
isaac_observations pass ran carry a real t=243 not_detected row
with a REAL frame sha). No belief, REPORT, accept or goal row rides
it; the ten live cells keep every entry-26 measurement: goal_met
290 x6, 300 (delay_u), 310 (cut), never for blind_both (both eyes
blind) and v2_blind_r (the verification-policy variant that turns
ONE blind sensor into mission failure) — all STANDING. What is owed
is RE-VERIFICATION of three cells, not a moved result.

the fix (isaac/render_playback.py ONLY; pixel detector, thresholds,
min_px, geometry, scenario, authority, every pin, and the whole
REFUSAL chain UNTOUCHED): (a) the reason classifier now counts the
TRAILING run of identical reads — a frozen tail is named
consecutive_identical_reads, and a reason that blames a verdict for
a feed's death can never return; (b) WARM_DEAD_FEED_READS = 4 — a
feed frozen that long is DEAD, not slow: the loop stops AT the
threshold instead of reading a corpse to the 32-step cap, but
FIRST the renderer gets exactly ONE wake: main() recreates
render_product + the rgb annotator on the SAME camera prim (pose,
law_visible and stage untouched) — WARM_FEED_REBUILT /
WARM_FEED_REBUILD_FAILED printed LOUD, and the wake attempt rides
the per-step ledger rows as feed_rebuilt; a feed that dies AGAIN
ends in the named refusal, never a wake loop. The refusal law is
UNCHANGED: dead feed or not, an unconverged capture is still
UNRESOLVED to every consumer and still ships its last frame. (c)
--probe gained --probe-capture AGENT/FRAME: the author's targeted
GPU measurement of ONE named capture (a name not in the plan is a
LOUD error, never a silent skip) — the author's "targeted test of
this single capture, not another ten-dir batch". The three black
frames + their 32-step ledgers STAND ON DISK exactly as rendered
(gitignored out/, referenced by name); batch_check on 192426 still
names them UNRESOLVED — the fix changes what the NEXT render
records, never what this one says.

tests = the 192426 failure mode, EXECUTED (no venv, no GPU):
test_dead_render_feed_is_named_woken_once_then_refused pins the
exact shape — real frame, fresh all-zero frame, then the SAME dead
bytes forever: NAMED consecutive_identical_reads, stopped EARLY
(steps = 2 + threshold < cap) with the verdict agreeing blob 0
throughout and the last frame still shipped; ONE successful wake
revives the capture (settled at step 9, a feed_rebuilt row in the
measures, and the FRESH settled frame ships, never the corpse); a
feed that dies again ends in the named refusal after exactly ONE
rebuild. --law-check now runs EIGHT warm-law probes under the
batch's own venv python: LAW_CHECK_OK 13 -> 16. The zero-capture
ledger test pins dead_feed_reads in the header. The LAW_CHECK
subprocess pin moved 13 -> 16 (PARTS spelling kept, lesson 20).

gates/tests as MEASURED: pytest 226 -> 227 passed, 5 SAME ffmpeg-
under--I skips (232 collected); LAW_CHECK_OK 16 EXECUTED under the
batch's OWN venv python (CPU-only, strata UP safe); MANIFEST 15 /
PIXEL_AUDIT 18 / ISAAC_DETECTIONS 25 / BATCH_CHECK 11 / OFFLINE_
BATCH 9 / LIVE_SEAM 29 / REPLAY_LAW 30 / PRESENTATION 10 /
VISUAL_PLAYBACK 48 re-measured UNCHANGED. NO pixel-detector law,
NO threshold, NO min_px, NO geometry, NO scenario (SCENARIOS.md
carries NO change), NO authority law, NO pinned digest moved; NO
GPU launched from this session; Strata stayed UP throughout.

what the author runs next, TARGETED (RUN.md's STAGE-B block,
exact):
  tmux kill-session -t strata
  $V isaac/render_playback.py out/x1_adaptive_live_cam2_d0 --probe \
      --probe-capture rover_b/crash_w_t00243.00.png
    # the ONE capture that froze, through the shipped warm law
    # INCLUDING the wake: does a dead product come back CONVERGED
    # after WARM_FEED_REBUILT? (a clean 3-step settle this run is
    # also an answer — the death is rare; the wake is the backstop)
  ./isaac/offline_batch.sh --only x1_adaptive_live
    # TEN live dirs, ONE render generation; the four pinned arms
    # KEEP their 193341 frames
  tmux new -s strata -d ~/Strata/run-iq3_s.sh
  python3 -I isaac/batch_check.py latest
    # expect ZERO UNRESOLVED, ZERO verdict flips, all_ok; blob
    # jitter stays REPORTED (convergence buys the VERDICT)
  python3 -I isaac/isaac_observations.py out/<each of the ten live dirs>
    # zero render_unconverged verdicts; blind_both stays the honest
    # ZERO-row control
  python3 -I tools/experiment_package.py <the ten live dirs>
    # ten packages, every DECISION ENGINE row "Rule-Based
    # Baseline"; THEN the concise research baseline summary
    # (arms x authority-policy axis; engine labels separate).
    # Stage-B validation CLOSES there — and only after that close
    # does the FIRST RL coordination experiment begin: a learned
    # arm for the coordination laws, stamped as its OWN engine
    # (the Rule-Based Baseline label never moves onto it), scored
    # by the SAME check.py five gates, never rebaselining a pinned
    # digest; renderer development STOPS here.

lesson (the guard series gains its FIFTEENTH rhyme — 9 NAMES,
10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20
the LABEL, 21 the PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the
LOOP, 25 the CLOCK, 26 the VOICE, 27 the STATE, 28 the AXIS, 29
the PULSE): a witness that stops BREATHING must be woken or named —
entry 28 taught the ledger to answer "was this frame NEW?"; this
capture asked "is this feed ALIVE?", and the answer was already in
plain sight: the same bytes forever, identical even ACROSS render
sessions, is not a view of the world, it is a buffer that was
never written. A guard's REASON is evidence too —
"verdict_never_agreed" on a capture whose verdict agreed 30 times
pointed the whole investigation at the world while the render
product had died. Name a failure for the thing that DIED, bound
the retry, wake ONCE, and refuse loudly when the wake fails.
