# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-26, closing entry 28: THE WARM-LAW RE-RENDER RAN and
proved TWO things at once — the warm STEPS fixed entry 27's defect
(cross-arm probes: ZERO verdict flips; uav@246 now measures 37 / 30 /
37 px where entry 27 measured 0 / 27 / 16) — and the convergence
GUARD itself was the next defect: batch out/isaac_batch_20261126_
175638 came back with 170 of 173 captures WARM_NOT_CONVERGED and
batch_check FAILED, while a separate report showed the packager
CRASHING on the zero-observation control out/x1_adaptive_live_
cam2_blind_both (JSONDecodeError: Expecting value: line 2 column 1).
The author's order: investigate scientifically, keep explicit
WARM_NOT_CONVERGED refusals for genuinely unresolved evidence, no
arbitrary threshold loosening, NO ten-dir GPU batch until a small
targeted test proves the corrected renderer, fix the packager crash
without hiding malformed data, six-doc lifecycle, CPU tests +
commit, hand over the smallest targeted GPU commands — and do NOT
declare stage-B evidence validation complete until the corrected
GPU evidence and the rebuilt packages pass.

what the measurement said, before any edit: (LEDGERS) every refused
convergence row reads steps=12 + converged=false — the CAP, not a
settle — and the ONLY three accepts in the whole batch are the SAME
capture, rover_b/crash_w_t00243.00.png, accepted in d0/blind_u/
v2_cut at 5/3/5 steps while d10/cam2_d0/v2_d0 refused that SAME
frame at the cap: an accept pattern only per-run noise can produce.
The ledger recorded NO per-step data at all — freshness (the author's
question 3) was literally unanswerable from it. (NOISE FLOOR, on the
batch's own PNGs) for the three cells sharing digest 414f5168…, the
23 pose-matched twin pairs across cam2_d0/v2_cut differ by mean-abs
pixel (0..255) 0.267 AT BEST and 1.29 MEAN; and v2_d0 — the SAME
manifest digest, a third render process — sits 66.8 mean units off
BOTH, because cross-render EXPOSURE alone doubles frame brightness
(mean_px ~71 vs ~128 on identical poses; blob sizes follow — rover
147 vs 130, uav 37 vs 30 — while EVERY (blob >= min_px) verdict
HOLDS, the exact entry-19/23 tolerance). So WARM_TOL 0.05 sat 5x to
3000x BELOW the renderer's actual noise floor: "two consecutive
denoised frames agree within 0.05" could ONLY ever be satisfied by
mean-abs EXACTLY 0 — two fetches returning the SAME BYTES. The
entry-27 law therefore refused every fresh RTX frame and accepted
only possible duplicate/stale-buffer reads (the 3-5-step accepts are
that signature): an INVERTED signal, and NOT retunable — the
quantity itself was the bug (author's item 7: no loosening; the
threshold is RETIRED).

the retool (isaac/render_playback.py ONLY on the law; every
CONSUMER untouched): warm_to_convergence(step, fetch, min_px) now
stops on the axis the CONSUMERS judge — the SHIPPED pixel_audit
marker law (centered chroma blob >= min_px at the principal point)
AGREEING across CONSECUTIVE FRESH frames. Fresh = consecutive
content sha256 DIFFER: two byte-identical consecutive fetches are
ONE observation, not two, and the batch's only accepts are exactly
that stale/async-buffer shape — freshness is now MEASURED per step
instead of assumed, and an all-identical feed is NOT-CONVERGED with
reason consecutive_identical_reads. Three frames must close
(WARM_AGREE_PAIRS 2 — entry 27's lag is a stale FIRST frame; one
agreeing pair cannot prove the view is past it). WARM_MAX_STEPS
12 -> 32: 12 was never measured; the measured precedent at a fresh
seat is the 30-step black-frame probe, and --probe turns precedent
into distribution. Every step RECORDS {step, sha8, mad, blob_px,
fresh} inside the ledger capture row, with the outcome reason NAMED
(settled / verdict_never_agreed / consecutive_identical_reads /
no_frame): the next investigation starts from numbers, not from a
flag. NOT-CONVERGED keeps EVERY entry-27 refusal EXACTLY as shipped
(item 8: pixel_audit scores UNRESOLVED from the ledger before
pixels; isaac_observations refuses pre-pixel; live_seam refuses the
cell; batch_check names UNRESOLVED per dir) — the fix changed WHEN
a frame earns trust, never what refusal means. --probe (author GPU,
writes ONLY out/render_probe_<dir>/, NEVER into a pinned dir): the
THREE representative captures — a blind control, a rover positive,
uav@246 — through the SHIPPED warm law with a per-step table + the
step frames themselves: the answer to freshness, to steps-to-VERDICT-
settle (the cap rides THAT data), and to how far blob_px wanders at
a fixed pose, on real bytes (item 4; CPU-side, the same dirs'
shipped frames already carry the verdict-level outcome: 37/30/37).

the zero-observation control, honest at BOTH ends: render_playback's
zero-capture branch used to return rc 1 — the cell that renders
EXACTLY what its manifest demands (nothing) was reported as a failed
render in every batch summary; it now EXITS 0 and opens a header-
only ledger ("nothing had to converge" is a FACT a consumer can
read), and batch_check reads the ledger's EXISTS-vs-ABSENT so a
zero-row ledger is never conflated with a pre-warm-law render (and
never guessed the other way). The reported packager CRASH traced to
bytes: isaac/observations.jsonl in blind_both is exactly ONE byte,
"\n" — isaac_observations wrote "\n".join([]) + "\n" for zero rows —
and the packager's `json.loads(l) for l in open(...)` parsed that
BLANK line. Fixed both ends, never conflating empty with corrupt:
the writer now writes an EMPTY file for zero rows (non-empty output
byte-identical; ISAAC_DETECTIONS_CHECK 24 -> 25 pins it), and the
packager got _read_jsonl_strict — blank lines skipped, the
zero-capture control packages as 0 rows and prints an honest
"empty control — ZERO captures" line, a malformed line is CORRUPT
JSONL named by FILE AND LINE and fatal. The packager's candidate
count (`sum(1 for _ in open(...))`) had been quietly reporting ONE
candidate for the blank-line file; it now counts strict rows.
live_seam's feed writer follows the same one-law.

tests = the real failure modes, EXECUTED (item 9):
test_capture_warm_law_executes now pins the ACTUAL 175638 shape —
raw pixels that never agree (mad 8.89, 177x the retired gate) while
the verdict is steady -> CONVERGED at 3 frames (if anyone re-adds a
raw-pixel threshold this burns); byte-identical consecutive fetches
NEVER close the loop, later fresh pairs keep counting; an
all-identical feed is named consecutive_identical_reads and still
ships its frame; entry 27's false-blind first frame is OUTLIVED and
the settled frame ships; an oscillating verdict says NOT-CONVERGED
LOUD at the cap with 32 recorded rows; min_px is REQUIRED
(ValueError). A new subprocess test pins the zero-capture manifest
-> rc 0 + header-only ledger + no frames painted (no venv: the zero
branch returns BEFORE the isaacsim import). tests/test_experiment_
package.py pins legacy-blank vs empty vs CORRUPT observation files
SEPARATELY on a copy of the pinned adaptive arm rewritten as the
zero-capture control (packages as 0 rows both empty shapes;
malformed -> CORRUPT JSONL naming file+line, non-zero exit).
--law-check runs FIVE warm-verdict probes (the same failure modes,
venv pxr, in-memory stage): LAW_CHECK_OK 11 -> 13.

gates/tests as MEASURED: pytest 224 -> 226 passed, 5 SAME ffmpeg-
under--I skips (231 collected); LAW_CHECK_OK 13 EXECUTED under the
batch's OWN venv python (CPU-only, strata UP safe); ISAAC_
DETECTIONS_CHECK_OK 24 -> 25; MANIFEST 15 / PIXEL_AUDIT 18 /
BATCH_CHECK 11 / OFFLINE_BATCH 9 / LIVE_SEAM 29 / REPLAY_LAW 30 /
PRESENTATION 10 re-measured UNCHANGED. NO pixel-detector law, NO
threshold, NO min_px, NO geometry, NO scenario (SCENARIOS.md
carries NO change), NO authority law, NO pinned digest moved; the
175638 dirs and their ledgers stand PRESERVED on disk (gitignored
out/, referenced by name) as the mis-guard's evidence — batch_check
on that batch still reports its 170 UNRESOLVED exactly as rendered.

what the author runs next, SMALLEST FIRST (item 10 — the ten-dir
window is BARRED until these pass; RUN.md's STAGE-B block, exact):
  tmux kill-session -t strata
  $V -I isaac/render_playback.py out/x1_adaptive_live_cam2_d0 --probe
  ./isaac/offline_batch.sh --only x1_adaptive_live_cam2_d0
  tmux new -s strata -d ~/Strata/run-iq3_s.sh
  python3 -I isaac/batch_check.py latest
    # expect: convergence rows CLOSE at steps well under 32, ZERO
    # UNRESOLVED, ZERO verdict flips, all_ok; if the probe's
    # per-step numbers disagree with the 32-cap / 2-pair close, the
    # NUMBERS win and the cap rides them (that is exactly what the
    # probe is for — and it would be a documented measurement, not
    # a threshold "loosened to force green")
  python3 -I isaac/isaac_observations.py out/x1_adaptive_live_cam2_d0
    # expect ISAAC_DETECTIONS_OK (23/23), zero render_unconverged
  python3 -I tools/experiment_package.py out/x1_adaptive_live_cam2_d0 \
      out/x1_adaptive_live_cam2_blind_both
    # BOTH exit 0 — cam2 dir packages with its derived rows; the
    # zero-capture control packages as 0 rows with the honest
    # empty-control line (the reported crash, retired)
  # only then: ./isaac/offline_batch.sh --only x1_adaptive_live +
  # batch_check + isaac_observations + packages per dir — stage-B
  # evidence validation CLOSES only there. RL stays unstarted
  # behind exactly this trust question.

lesson (the guard series gains its FOURTEENTH rhyme — 9 NAMES,
10 RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20
the LABEL, 21 the PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the
LOOP, 25 the CLOCK, 26 the VOICE, 27 the STATE, 28 the AXIS): a
witness asked the WRONG QUESTION testifies either way — entry 27
made every frame converge but judged it on raw pixels the GPU was
never promised to hold still, and the guard built to PROTECT
evidence became the largest refuser of it (170 of 173). The
stopping test must sit on the axis the CONSUMER judges (one marker
law, now applied to render STATE), freshness must be MEASURED
(hashes) not assumed, and every verdict must CARRY its per-step
numbers — or the next investigation starts blind again, and "the
gate is red" is indistinguishable from "the world is broken".
