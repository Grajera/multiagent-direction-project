# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-01, closing entry 41b (THE VISUAL CORRECTION, DESIGN
§12.9.19c): THE REJECTED DEMO NOW HAS A CAMERA LAW. The author
watched the v2_cut mp4s and said NOT ACCEPTABLE as a human-
understandable SAR demonstration — fixed far-overhead view, enormous
yellow burned text, no visual follow of the story, cards longer than
the footage. What exists now, ALL CPU: isaac/cine_law.py (an edit
plan derived ONLY from the run's key_events; CINE_LAW_SELFCHECK_OK
37 incl. a PIXEL pass and the REAL-ledger beats), --cine in
visual_playback (one added camera per segment, COMPOUND readable
bodies — quadrotor uav, rover with a push BLADE, c2 mast — projected
name tags; VISUAL_PLAYBACK_CHECK 58, VIEW_GFX_CHECK 13 EXECUTED on
the installed pxr with strata UP), a minimal 3-row HUD (PLAYBACK+
engine is row 1) replacing the giant caption IN THE PIXELS only — the
4-line technical caption law is UNMOVED in every sidecar row, re-
confirmed HUD_AUDIT_OK (366, pinned dir vs the era law) AND (198) on
the reviewed 2026-12-01 recording vs the current law; the new text
rides beside as "hud_burned". --compact-cards trims title/closing
cards to cited lines (EXECUTED on a COPY: 22.8 s total vs the old
~2.5 min near-still reel). NO GPU was touched, NO --cine pixels exist
yet, NO pinned digest/ledger/frame/mp4 moved, class submission +
checkpoints UNTOUCHED.

THE BRIEF ANSWERS, one line each:
1. WATCHABLE? THE LAW SAYS YES, THE PIXELS ARE THE AUTHOR'S TRIGGER:
   wide -> uav at the comm cut -> rover_a THROUGH the tasking failure
   (the camera stays on the dead node because the controller kept
   tasking it) -> rover_b reassignment -> sticky SITE shot from
   work_started through debris_cleared/confirmed -> wide at goal_met;
   every cut cites its ledger row; sub-5-s cuts refused; the whole
   plan rides meta.json. THE CAMERA MOVES; THE ROBOTS DO NOT — poses
   only from pose_at rows (no invented movement). The ONE targeted
   recording is tools/e41b_cine_window.sh, author-only guard
   (E41B_AUTHOR_WINDOW=yes): CPU preflights BEFORE any kill, TRAP
   restarts+verifies Strata on ANY abort, the render A/B probe first,
   then ./isaac/visual.sh out/x1_adaptive_live_v2_cut --offscreen
   --cine --speed 8 --cine-dt 0.5 (~800 frames, ~10-13 min), then
   CPU encode --fps 12.5 --present --compact-cards --card-seconds 2
   (~64 s demo for the 400 s mission, a STATED ~6.2x) + the HUD audit
   + frame/t accounting. Strata SERVES this conversation, so the
   window is author-side BY LAW; Strata NEVER stopped; NO GPU claim.
2. APPEARANCE: compound geometric bodies (no asset-download project,
   no robotics modeling), visible heading via the ONE-heading-Xform
   law (the gfx-check EXECUTES the cone/camera orientation mirror to
   1e-4), projected name tags, scale from the site/wide fits. v2_cut
   lists BOTH rovers as push-capable — the footage shows BOTH
   rovers, no rover is drawn camera-only.
3. HUD + AUDIT: minimal mission HUD as the brief asked (mission/
   time/objective, actual engine, current task, comms net, short
   event band, outcome when it exists); full technical audit text
   STAYS in the ledgers (every frame row) and in the audit tool.
4. BATCH-CHECK / OBSERVATION "FAILURES" INVESTIGATED, SUPPRESSED
   NOTHING (verified from the committed ledgers in-session): the
   12-01 batch FAILED on exactly TWO entries — d0 + cam2_blind_u —
   each unconverged=[rover_b/crash_w_t00243.00.png], the SAME
   capture and the SAME frozen feed hash 771fa16b (bytes identical
   across sessions = bytes never written, entry 29's class): real
   GPU render-product flakiness, guarded not eliminated, now 2/173 —
   and DESIGN's "the ONE remaining failure (cam2_blind_u)" sentence
   is STALE (casualties moved dirs; this section is the 12-01 state).
   The capture is a declared NEGATIVE CONTROL and re-renders CLEAN in
   the warm probe — the A/B for BOTH dirs is scripted into the
   window (writes only out/render_probe_*). The validators refusing
   (pixel_audit refuses from the ledger; isaac_observations keeps
   dead frames out of brackets AND fails loud) is the documented
   honest state EXECUTING, not a defect: no threshold/law/FAILED
   line touched. v2_cut — the dir the video is made from — is CLEAN:
   23/23 AGREE. NEW fix this session: test_experiment_package
   hardcoded ONE recording stamp while the packager indexes EVERY
   section — the author's fresh recording's REAL stills looked like
   phantoms; the TEST was the bug; fixed per-section, teeth kept.

GATES NOW: CINE_LAW 37 NEW, VISUAL_PLAYBACK 51->58, GFX 10->13,
UI 20, REPLAY_LAW 44, PRESENTATION 19, ENCODE 18 (--compact-cards
plumbing; self-check count unchanged), HUD_AUDIT re-confirmed 366/198
+ selfcheck 5. SYSTEM pytest 315 passed / 8 skipped in 627.52 s
(306+9 e41b pins; same 8 skips; the ffmpeg bodies also EXECUTED via
the isaacsim venv on real bytes — the compact-card encode ran on the
copy). .venv-RL pair NOT re-run: no RL file moved. NO training, NO
scenario/digest/bill moved, NO RL numbers consumed.

STANDING DEBTS at this close: (1) THE EYEBALL PASS — the author, by
hand, now covering the CINE REEL when it exists + the entry41 demo
package + the 25-figure corpus + the class PDF (submission_audit §5);
(2) THE GPU WINDOWS — tools/e41b_cine_window.sh (one cine recording +
the A/B probe) and tools/e41_gpu_window.sh (stage-B re-render + three
--offscreen D2 sessions, whose --speed 40->10 line is the author's,
the parameter the reviewed recordings rode); (3) render-product
flakiness stays BOUNDED-not-eliminated: if a future full stage-B
re-render dies at the same t=245 step in multiple dirs, the prim-hide
swap becomes the prime suspect and gets its own probe; (4) RL debts
unchanged from entry 40 (g5 polarity at n=10 with polarity IN
TRAINING; REFUSE-gap fork designed-ready; qlearn/sarsa 3..9 NOT RUN,
~9,600 s recorded); (5) the isaac manifest still cannot PREP
rl_coord empty-world maps (named blocker; why D1/D3 are 2-D
replays); (6) class submission keep-vs-upgrade (recorded both ways,
§12.9.18b).

WHAT THE AUTHOR CAN DO NEXT, concretely: run
E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh in their own
terminal, THEN watch the produced video_presented.mp4 — that single
act discharges the targeted-probe debt AND starts the eyeball pass on
the corrected demo. NO Entry 42 was started (brief law: do not start
it automatically).
