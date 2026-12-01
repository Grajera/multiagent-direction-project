# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-12-01, closing entry 41: THE SYSTEM IS NOW VISIBLE AND
THE HUD IS AUDITED AGAINST ITS OWN LEDGERS — the one HUD law feeds
FOUR renderers, a NEW auditor proves the rendered words byte-match
the recorded rows, and a demo package with a self-verifying source
manifest exists. NO GPU was touched, NO training ran, NO pinned
digest/frame/ledger moved; the class submission is UNTOUCHED.

THE FOUR BRIEF ANSWERS, one line each:
1. ISAAC LAUNCHED? NO — and nothing claims otherwise. Strata serves
   THIS conversation (model qwen3.8-flash-next-iq3_s = the running
   server; the tmux pane shows the session's own tool-call streams),
   so killing it in-session would interrupt an active request — the
   agent's own — violating the brief's own idle rule; the launchers
   name the author's hands. The FULL window is handed over as ONE
   trap-guarded command: tools/e41_gpu_window.sh (preflight probe +
   no-stacking check BEFORE any kill; TRAP restarts+probe-verifies
   Strata on any abort; the entry-29 owed targeted probe FIRST;
   offline_batch --only x1_adaptive_live stage-B re-render; THREE
   --offscreen --record D2 sessions — the new no-display mode; then
   the CPU aftermath chain). Pre-window baseline probe logged:
   "pre-e41-gpu-window: wall 0.73s predicted 104.8 tok/s". Strata
   NEVER stopped this entry; its config untouched.
2. HUD FIELDS + EVIDENCE: isaac/replay_law (30->44 items) prints
   scenario/variant/horizon; objective + the run's OWN
   confirm_required; STATUS SUCCESS/FAILED(SHUTDOWN t+Wh)/
   NEVER-ENDED; comms net (links + last non-HELLO deliver); verify
   progress (saw/confirmed rows, REPORT sends, required N per site);
   decision-event timeline (key_events crossed/ahead); per-agent
   pos/tasks/cap/mode/battery + SHUTDOWN marker; engine labeled by
   THREE sourced tiers (scenario block verbatim / parent grid
   results.json row / run-dir name) — NEVER a guess about a model;
   the PLAYBACK honesty line rides line 1 of every render. FOUR
   renderers, ONE law: in-window overlay, console ticker, burned
   caption, NEW side panel (presentation.render_hud_panel +
   encode_video --hud, side-by-side, never an overlay, REFUSED for
   un-PREPPED runs — never a panel of invented fields).
3. RENDERED == RECORDED, MEASURED: HUD_AUDIT_OK (366) — every
   caption row of the one real shipped recording (20261123_221210)
   is BYTE-IDENTICAL to what its ledgers imply at that frame's t,
   audited against the law of ITS era (git 80eee2b via --law-module;
   the layout evolved after capture — auditing old captions against
   today's law would convict footage for a law change); 1/366
   matched only inside the stated +/-0.0006 s rounding window
   (printed, not hidden); the two other visual_recording dirs are
   EMPTY aborted sessions — honestly refused. A one-character
   caption edit is caught and named to the differing line.
4. DEMOS (all from committed evidence, all labeled): D1 TRUE
   stage-b pair rl_coord_b ppo:0 vs rule_based (goal rows 60.0/80.0
   — one of the ten identical -20 s pairs); D2 live-family v2_d0 vs
   v2_cut (c2<->uav uplink cut 284-300, GROUND-labeled); D3 REFUSE
   cell (60,70): PPO-BC tasks a 70 Wh hand and LOSES IT (X mark at
   the death row) while the 85 Wh heuristic holds 145 times; D3b
   the frozen bill SIGN-FLIPPED: same feas arm DIES at e100 (85,90)
   but LOSES WORK at e60 — a memorized threshold cannot know which
   error it is making; isaac 3-D HUD review clip = the real
   captured frames + the ledger-derived panel per frame (raw frames
   sha-verified identical to the pinned recording; panel ink proven
   by decoding pixels — NO eyeball claim, none possible: this
   session has no image encoder, the pass over the new clips/stills
   + 25-figure corpus STAYS OWED with the submission_audit §5
   checklist). Combined reel ~2.1 min.
   deliverables/entry41_demo/source_manifest.json links every clip
   and still to its scenario/run/ledgers(+shas)/outcome, with every
   fact RE-DERIVED from rows at build time (tools/e41_demo_manifest.
   py E41_DEMO_MANIFEST_OK 30 / VERIFIED 21 — the tool caught my own
   mistyped stage-b pointer, DEMO-1, by disagreeing with my prose).

BUGS FOUND AND FIXED, carried WITH the record: PRESENT-1 — a REAL
entry-25 bug: render_card's body slice silently DROPPED the
"NOT footage" disclaimer from the DRAWN pixels for six entries
(grey-fill branch was dead code; a static-only gate could never see
it; no test ever read rendered text) — fixed, with permanent pixel-
difference teeth (with-note vs without-note renders MUST differ).
The new pin then hit the repo's oldest trap ITSELF (it quoted the
forbidden string and self-satisfied) — re-spelled in PARTS. First-
real-run fixes on the new code: shared tmp "pres" dir crashed the
second --hud/--present build (separate pres_hud); main never passed
the hud kwargs to write_sidecar (caught by the venv-python execute
probe, not by 15 static pins); audit failure sentinel overloaded
count-1 (None now); generator shadowed its loop var; "first diff at
char" -> caption-LINE index; the rounding window was UN-exercised
until a pre-SHUTDOWN boundary frame forced a real nudge; ppo_demo
grew honest labels / optional boxes / fault bands / SHUTDOWN marks
(an arm named "rule-based baseline" when the row says feas is a
relabeled claim).

GATES NOW: REPLAY_LAW 44, VISUAL_PLAYBACK 51, PRESENTATION 19,
ENCODE 18, NEW HUD_AUDIT_SELFCHECK 5, NEW E41_DEMO_MANIFEST 30/21;
all others RE-MEASURED UNCHANGED (MANIFEST 15, PIXEL_AUDIT 18, UI
20, STREAM 16, GFX 10, LAW_CHECK 16, OFFLINE_BATCH 9, BATCH_CHECK 11,
LIVE_SEAM 29, DETECTIONS 25). SYSTEM pytest 306 passed / 8 skipped
(681.92 s; the 8 = entry-40's 6 + the 2 new ffmpeg-dependent bodies,
which ALSO ran for real through the isaacsim venv against real
bytes); .venv-rl RL pair 65 passed (471.81 s).

STANDING DEBTS at this close: (1) EYEBALL PASS — the author, on the
demo clips/stills/panel + the entry-35..40 corpus + class PDF
(procedure: deliverables/submission_audit.md §5); (2) the GPU window
— author runs tools/e41_gpu_window.sh (this closes the stage-B
re-render debt AND the entry-29 targeted-probe debt AND produces the
three --offscreen D2 recordings); (3) RL debts unchanged from entry
40 (g5 polarity at n=10 with polarity IN TRAINING; the REFUSE-gap
fork designed-ready; qlearn/sarsa 3..9 NOT RUN, ~9,600 s recorded);
(4) the isaac manifest still cannot PREP rl_coord empty-world maps —
named blocker, why D1/D3 are 2-D replays (their worlds have no
terrain to render); (5) class submission keep-vs-upgrade decision
(recorded both ways in §12.9.18b).

WHAT THE AUTHOR CAN DO NEXT, concretely: watch
deliverables/entry41_demo/combined_demo.mp4 (that IS the eyeball
pass, first three minutes); run tools/e41_gpu_window.sh in their own
terminal for the D2 isaac recordings + stage-B close; then rule on
the RL next-phase fork as before.
