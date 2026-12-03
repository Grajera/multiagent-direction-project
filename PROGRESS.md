# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-01, closing entry 41c (THE PRE-FINAL-VIDEO
DIAGNOSTIC GATE, DESIGN §12.9.19d): THE BRIEF SAYS THIS SESSION
CANNOT SEE PIXELS — SO IT BUILT THE INSTRUMENT THAT MAKES A HUMAN
VIEW CHEAP AND THE AUDITOR THAT MAKES A FALSE MECHANICAL CLAIM
EXPENSIVE. The author's correction: stop claiming anything visual;
generate FIVE diagnostic stills (full overview, UAV, camera-rover,
push-rover, crash-site); verify cameras/orientation/targets/
projection matrices/clipping/bounding boxes/visibility
PROGRAMMATICALLY; compute projected px sizes ("not a tiny dot");
verify robot assets EXIST and are ASSOCIATED with the intended
agents; save stills + a LABELED CONTACT SHEET to an accessible dir;
report exact paths + mechanical results; mark HUMAN VISUAL
INSPECTION explicitly PENDING; STOP before another final video. The
author will upload the stills to ChatGPT; corrections follow THEIR
feedback; only then the final video. What exists now, ALL CPU:

isaac/diag_law.py (DIAG_LAW_SELFCHECK_OK 45): the five views are FIVE
STATES of the 41b --cine camera at plan-derived t (wide = first
recorded row; follows = segment midpoints; site = the work_started
instant, pile present, clear-edit not yet); a ledger-unbacked view is
a REFUSAL, never an invented shot/t; the brief's "camera rover /
push-pull rover" labels ride the plan's GROUND-CUT ORDER because this
x1 fleet holds no such CLASS (the fleet-role table prints the truth);
the v2_cut REAL plan pins [None,uav,rover_b,rover_a,crash_w] at
t=0.1/42.55/83.55/112/205 (my early draft had rover_a first — the
ROWS overruled it). Anti-tiny-dot law: subject bbox >= 8% of the
frame long side + center in the middle band (thresholds in meta so
the recheck re-derives identical verdicts); rejected footage was ~9x
under. frustum_ok REDEFINED before any window ran: FRONT-of-cam
(renderable), not in-frame — union-AABB corners are EMPTY SPACE, so
correct wide shots legitimately overrun; onframe_frac reports the
overflow unscored. Occlusion = Liang-Barsky vs manifest boxes, site
pile EXCLUDED as subject content, terrain relief stated as a limit
in every result. report.json/md: PENDING + refusals + a column-
meanings legend for a reader with no repo; luma REPORTED, no verdict.

visual_playback --diag (VISUAL_PLAYBACK_CHECK 68; VIEW_GFX_CHECK 21
EXECUTED on the installed pxr, strata up): forces --cine +
--offscreen + record OFF (five stills, NO mission mp4, NO stray
empty recording dir); per shot: apply() law -> orchestrator.step ->
annotator frame (None = NOT-RENDERED row, never a black stand-in) ->
burn 41b HUD + tags -> png + sha256/bytes -> camera ops vs law
(<1e-2 m, orient <0.5 deg), the prim's OWN frustum matrices mirrored
vs the tag law, REAL measured AABBs (child-prim BBoxCache trap
pinned; body UPRIGHT measured under heading_orient — the 41b toppling
bug stays measured-out), clip planes vs corner depths, occlusion,
association by arithmetic (parts + material:binding + ops == THAT
agent's own rows <1e-4 m + heading == heading_orient(derived yaw) +
site marker really in the measured set), minimum-subject verdict;
events.jsonl rows keep the technical 4x110 caption (byte law
unchanged — tools/e41_hud_audit.py runs on the diag dir UNCHANGED)
and key_event rows with row-kind and event-kind APART (the first
draft would have eaten observe's kind).

BUGS FOUND AND FIXED BEFORE ANY GPU MINUTE (the --gfx-check law,
third time it pays): (1) this build's GfCamera has NO
GetProjectionMatrix and Xformable NO ComputeWorldToLocalTransform —
the frustum accessors are the real path; BOTH phantom spellings are
pinned ABSENT; (2) frustum nearFar is a Gf.Range1d (GetMin/GetMax);
(3) --diag referenced len(tags) with NO binding anywhere — a
NameError at the evidence-writing line AT GPU TIME, past every
preflight; answered by diag_law.lint_never_bound (ONE law; visual_
playback + both 41c tools ride it; teeth pinned: flags never-bound
names, fails loud on renamed gated functions, ClassDef-has-no-.args
fixture; the recheck tool had committed the SAME mistake — caught
the session it was written).

tools/e41_diag_report.py (DIAG_RECHECK_SELFCHECK_OK 17): the CPU
auditor re-derives from committed rows the plan, cameras, px sizes,
every framing/clip/frustum/verdict boolean (the AND of stored flags),
occlusion with stored exclusions, association AND-chains, png
sha/bytes, the PREP DIGEST binding, meta<->report identity, events
cross-links, and the PENDING + final-video law in BOTH layers; it
NEVER decodes pixels and says so. Its fixture is built from the REAL
v2_cut ledgers BY the diag law; TEN named perturbations must be
caught+named (px edit, verdict flips, hash edit, 40-m camera move,
t drift, PENDING erased in meta AND md, threshold zeroed, verdict
hand-hardened, key_event event-kind eaten); the fixture must itself
pass >= 3/5 — a fixture manufacturing failures trains the auditor on
fakes (its own overview box once bracketed the whole-history cluster
— a box the stage never holds at one instant — and that manufactured
SEE-CHECKS).

tools/e41_diag_contact_sheet.py (CONTACT_SHEET_SELFCHECK_OK 12):
labeled 3x2 mosaic, captions read EXCLUSIVELY from report.json,
refusal/unrendered cells are LABELED panels (never black holes,
never stand-ins), PENDING banner; PRESENT-1 byte-pair teeth (labeled
vs unlabeled MUST differ in bytes) + measured ink per band vs an
ink-free control; sidecar hashes bind tiles to the report's png
hashes; primary font == the video cards'.

PAPER PREVIEW (fixture over real ledgers, NOT stage measurements):
five subjects span 9.9–135.2% of the long edge at the law's cameras
(uav 9.9%, rovers 13.6%, site 63.5%, wide 135.2% with overflow
reported) vs the rejected ~1% — ALL FIVE MECHANICALLY-OK at law
level. NO --diag pixel EXISTS — and the first attempt at one FAILED CPU-
side-of-view: the author ran the window (out/
e41c_diag_window_20261201_215934/), eight preflights went green, the
law swap completed, and then Isaac died at visual_playback.py:697 ->
part():657 with pxr 'Path must be an absolute path: <>'. POST-MORTEM
(DESIGN §12.9.19d post-mortem block, this session): 41b interpolated
FLOATS into a prim NAME ("rotor_-1.6_-1.6") — an ill-formed SdfPath
('.' is a separator, a segment may not start with '-') that pxr
collapses to EMPTY (the Tf warning is MUTED by omni.usd, so the crash
arrives frames from the cause); stage = the --cine uav body
construction, BEFORE cameras/diag/render; nothing had ever executed
those names because the gfx fixture named a plain "rotor". FIXES,
all CPU, no cinematic change: index-based rotor names zipped over the
ORIGINAL 41b layout (geometry identical); ONE name law CINE_PARTS
read by builder + --diag association + gfx assert; diag_law.
illegal_path_segments (pure-CPU law, teeth both ways); a _legal()
guard in the builder that NAMES the law at the Define site; the whole
--cine body block EXTRACTED to module-level build_cine_bodies (+
ground_ring) so --gfx-check item 11 CALLS the production builder on
an in-memory stage (children == CINE_PARTS exactly, 15/15 parts
bound, every path legal, and the ill-formed spelling EXECUTED as a
control: collapse + raise — the window error reproduced with zero
GPU); REGRESSION PROOF EXECUTED on a deliberately-buggy copy (out/
e41c_crash_regression/gfx_check_ON_buggy_copy.log: preflight E dies
rc=1 at the guard BEFORE any kill). LAUNCHER hardened (author's item
7): isaac/visual.sh was already clean (`exec` — rc IS python's); the
risk was the window's own `… | tee log || say` (tee's exit, and a
continue-on-crash) — now no pipe on the Isaac line, ISAAC_PROCESS_RC
echoed into the log, nonzero rc ENDS the window (trap still restores
strata), every CPU step gated on its OWN rc AND its named verdict
token, the copy cmp-verified, zero stills = FAIL, WINDOW COMPLETE
only at the end (bash -n EXECUTED in pytest). The window
tools/e41c_diag_window.sh stays ONE author command
(E41C_AUTHOR_WINDOW=yes — refusal EXECUTED, rc 1): eight CPU
preflights -> probes -> kill + TRAP restore/verify -> ./isaac/
visual.sh out/x1_adaptive_live_v2_cut --diag -> strata VERIFIED back
-> recheck + HUD audit + copy to deliverables/entry41_diag/<stamp>/ +
contact sheet THERE + print exact paths. encode_video.py appears
NOWHERE in the window (pytest pins it).

GATES NOW (post-post-mortem): DIAG_LAW 45->48 (the SdfPath segment
law), VISUAL_PLAYBACK_CHECK 58->68->76 (the name law, the extraction,
the spelling-absence + production-call pins), VIEW_GFX_CHECK
13->21->28 (item 11 EXECUTES the production body builder on the
installed pxr), UI 20, REPLAY_LAW 44, CINE_LAW 37 (unmoved),
HUD_AUDIT selfcheck 5, DIAG_RECHECK_SELFCHECK 17, CONTACT_SHEET_
SELFCHECK 12; tests/test_e41c_diag.py x11->x13 (the crash law in
pure CPU + the launcher exit-code law, bash -n EXECUTED); the eight
window preflights re-run green in sequence (out/
e41c_preflight_rerun_223500/); targeted pytest files that pin the
touched surfaces 53 passed / 2 skipped + referrers 15 passed / 5
skipped (out/e41c_pytest_targeted_*.log, out/e41c_pytest_referrers_
*.log). THE FULL SUITE: attempt #2 (this session) was OOM-KILLED
AGAIN at ~70% — Strata now holds 55 of 59 GiB, 3 GiB free — incident
log kept (out/e41c_pytest_system_full_OOMkill_incident_2.log; the
harness "exit code 0" was the wrapper's, the child's was never
written — a notification is not a completion, third time). The suite
then ran IN HALVES, both green: 194 passed / 6 skipped in 164 s + 134
passed / 2 skipped in 468 s = 328 passed / SAME 8 skips (326 + the 2
NEW e41c pins), PYTEST_RC inside each log (out/e41c_pytest_halfA_
225104.log, out/e41c_pytest_halfB_225615.log) — though my own
wrapper slipped the very class it names: two $(date) evaluations put
the RC echo in a SIBLING log (merged after; the child's rc was never
in doubt). .venv-RL pair NOT re-run (no RL file moved). Earlier-close
record: SYSTEM pytest 326 passed / 8 skipped in 710.14 s (315 + the
11 e41c pins then; same 8 skips) —
the FIRST full run DIED at ~74%: Strata alone holds 47.5/59 GiB RSS
and the suite peaked over the headroom (OOM-class kill); the
compound wrapper's "exit 0" was TAIL'S — entry 40's "a notification
is not a completion" rhyme caught ME this time; re-ran with
PYTEST_RC logged inside the log. .venv-RL pair NOT re-run (no RL
file moved). NO training, NO RL numbers consumed, NO scenario/
digest/bill/hyper moved.

STANDING DEBTS at this close: (1) THE WINDOW: the author runs
E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh, then UPLOADS
deliverables/entry41_diag/<stamp>/contact_sheet.png + stills to
ChatGPT — the brief's actual visual-inspection step; (2) THE CHAIN
THE BRIEF DEFINES: author feedback -> only the corrections THEY ask
for -> THEN the final video render (nothing else first; Entry 42 NOT
started, brief law); (3) the older windows stay open (e41b_cine_
window.sh for the full --cine REEL — the --diag stills verify the
SAME camera, so stills-first is also cheaper insurance for that
window; e41_gpu_window.sh); (4) EYEBALL PASS still owed (now
STARTS at the contact sheet); (5) render-product flakiness bounded
not eliminated; (6) RL debts unchanged (g5 polarity n=10; REFUSE-gap
fork ready; qlearn/sarsa 3..9 ~9,600 s recorded NOT RUN); (7)
manifest cannot PREP rl_coord empty-world maps (named blocker).

WHAT DID NOT MOVE: pinned digests/ledgers/frames/mp4s (the diag dir
is NEW files BESIDE the pinned run dir — its ledgers are READ, never
written); class submission + PPO checkpoints; the 4x110 caption law;
the 41b --cine/HUD/tag laws (--diag RIDES them); validators/
thresholds/FAILED lines; Strata NEVER stopped; GPU NEVER touched.

ENTRY 44 (2026-12-03, DESIGN §12.12) — FINAL CLASS PACKAGING,
CPU-ONLY, deadline-first. The submission was BUILT at
deliverables/final_20261207/ (protected baseline submission/ kept
untouched beside it): new 5-page report (two independent page
counters; SAR framing + the synthetic-not-accident law + the
80 Wh/40 s = 7200 W and 40 s dwell disclosures UP FRONT; four
reward experiments; three robustness families with exact seed
counts; entry-42 LLM kept preliminary at n=1/arm), 8 figures (the
two e44 panels RE-RENDERED sha256-IDENTICAL), 31 PPO checkpoint
triples copied byte-identical (NO retrain), the six accepted demo
clips + stills with the manifest RE-VERIFIED (E41_DEMO_MANIFEST_
VERIFIED 21 — ledger-driven PLAYBACK labeled, no closed-loop
claim), evidence rows + cited per-seed ledgers + all 25 tested
scenario yamls, and a 185-file CHECKSUMS.sha256 that verifies
clean (one xargs space-split slip caught by file COUNT, redone
NUL-safe). VERIFICATION CAUGHT REAL WRITING ERRORS before
submission: the roll-up tool's "4/10 pay +20/+110" is 5/10 in the
ledgers, and "g4 twins 140/120" are actually 80/60 — both fixed
in the tool and the tables re-run; a third catch was my OWN
correction over-claiming "VERIFIED here" inside a citing tool.
The entry-34 §5 grid was re-derived row-for-row (my check script's
sarsa:2 "mismatch" was MY transcription, the report was right);
g5 is now certified at n=10 — 6/10 close at 60 s, 4/10 pay the
270 s inverted habit — and the report says the FAILURE transfers.
GATES: every src/tools self-check re-executed green (CHECK 19,
OBSERVE 21, RUN_MISSION 45, POLICY 44, CAPABILITY 11,
RL_EXPERIMENT 18, RL_TRAIN 16, RL_BPROBE 7, PPO_TRAIN 20,
E40_REPORT_SELFCHECK 18, REPLAY_LAW 44), pytest SYSTEM in halves
(324+22 passed / 8 skipped, RC inside each log — 41c law kept)
plus the FULL .venv-rl suite (365 passed — the entry-41c pair
DEBT PAID); the one RC=1 in the log is MY -I-vs-venv slip on
tools/e44_figures.py (matplotlib lives in the venv — the tool's
own docstring said so; fixed in REPRODUCE too). NOT re-run with
reason: the e44 grids (completed this morning stand), E40_FIGCHECK
(its figures are not in this package; green at entry-40 close).
NO training, NO GPU/HPC/Isaac job, NO pinned digest/scenario/
checkpoint moved, NO new law/robot/scenario beyond the two one-
knob dwell probes (labeled NOT-benchmark). STANDING DEBT: the
author's EYEBALL PASS over the PDF, 8 figures, 6 clips and 6
stills (CHECKLIST §4) — HUMAN VISUAL INSPECTION: PENDING; the
older windows (e41b reel etc.) stay open and are NOT needed for
this submission.
