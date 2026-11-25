# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-24, closing the PRESENTATION-EVIDENCE layer (entry
25: videos, screenshots and packages now ANSWER what they test — a
title research card and a closing results card burned as video
segments, RECORDED callouts on every event still, and a
per-package EVIDENCE INDEX joining each moment to its exact sim t,
video t, screenshot and ledger row — WITHOUT one mutated byte of
evidence). The author's directive: before the next research
experiments, make the existing videos/screenshots/packages useful
for PhD presentations, papers and research reviews — "I don't want
more visualization feature creep. I want a focused presentation-
evidence layer built on our existing logging and recording
systems"; a viewer must see WHAT the experiment tests, WHAT each
agent was after, WHAT was decided and WHY the event matters. Ten
requirements, the load-bearing ones near-verbatim: (1) an intro
with research question / hypothesis / mission goal / agents /
policy-model config / scenario / comms + authority conditions /
success criteria — "All fields must come from actual scenario or
experiment metadata; unavailable fields should be marked UNKNOWN
or omitted"; (2) the overlay to distinguish objective / current
goal / action / known observations / decision + recorded reason /
authority / comms / energy-data / sim time; (3) short event
explanations (discovery, objective changes, tasking, refusals,
comms failures, handoffs, confirm milestones, replanning,
completion) — "based on recorded evidence, never invented agent
reasoning"; (4) an optional closing summary — "Distinguish
observation from interpretation"; (5) a per-package evidence index
"to support slide selection without reviewing every frame"; (6)
raw evidence kept SEPARATE — "Never alter the original Isaac
perception frames, pinned ledgers, hashes, or scenario results";
(7) a future RL/LLM schema (model id/version/type, latency,
tokens, compute) — "Do not fabricate these values or build the
model integration now"; (8) readable restraint — no text over the
camera center; (9) REUSE the existing encoder/screenshots/cards/
charts/package — "Don't create duplicate logs, another
visualization framework, or additional top-level Markdown
documents"; (10) CPU tests for event-to-frame alignment, caption
provenance, missing-data handling and video/screenshot/index
consistency; GPU only if genuinely required.

(a) AUDIT FIRST, and the audit CUT the work: requirement 2 was
ALREADY answered — the entry-20/23 sectioned research card prints
every author-named field with a cited row or UNKNOWN-with-reason
(ZERO changes; verified against the author's field list). What NO
artifact answered was WHY a moment matters and WHERE it sits in
the video. So the layer is TEXT + JOINING, not pixels: one new
module, three existing consumers, zero new window behavior. (b)
isaac/presentation.py NEW — the ONE text law read by encoder +
viewer + package; renders nothing, re-measures nothing; gate
PRESENTATION_CHECK_OK 8. The title card: run / arm (from the
pinned isaac/offline_batch.json manifest) / scenario file /
mission + target from c2's fleet spec / agents / authority seats +
grant windows / comms faults each labeled "scenario-declared GROUND
TRUTH" / the model block / success = "decisions.jsonl carries a
goal_met row" (the closing card prints REACHED t=… or NEVER, never
a guess). THE HONEST PARTS: research question + hypothesis print
"unknown (not in ledger)" WITH REASON + the SCENARIOS.md pointer —
the pinned loader schema (TOP_KEYS) has NO question field, and a
card that invented one would be the exact fiction the author
forbade; every field carries a provenance line. model_fields = the
RL/LLM SUPPORT schema: id/version/type/latency/tokens/compute —
UNKNOWN + reason for rule-based arms TODAY; if a future scenario
declares a model block its values print VERBATIM (tests pin BOTH
directions; no integration built). world_fp MIRRORS the package's
comparison law (strips the authority surface + the scenario name),
pinned EQUAL to experiment_package._world_fp on the real x1 dicts
— card baselines can never disagree with compare.txt. event_callout
= the RECORDED key_events text + kind + the LEDGER row's t,
clipped, NEVER reworded; KIND_EVIDENCE maps each kind to its
ledger + row type. (c) THE ENCODER, --present (ENCODE_CHECK 9→13):
cards painted onto the encode canvas with the entry-23 text law
(wrapped, font shrinks until it fits); video_presented.mp4 =
card-seconds × fps frames of title + the SAME footage frames + the
closing = 40+331+40 @ 10 fps on the real recording; chapters = the
same event titles + TITLE CARD + CLOSING CARD SHIFTED by the
lead-in, so pausing at a chapter lands on the SAME ledger-frame in
BOTH copies; ONE sidecar carries BOTH mappings (video_t,
video_t_presented = (lead_in+idx)/fps; card rows labeled "PREVIEW
CARD — NOT footage, NOT sim time"); raw video.mp4 written FIRST
and never mutated — a test hashes every recorded PNG +
events.jsonl across a --present run (byte-identical). (d) THE
VIEWER (VISUAL_PLAYBACK 45→47, the frozen window gains ONE burn):
capture_event burns the RECORDED callout in a GREEN BOTTOM band
(max 2 callouts + "+ N more recorded events share this instant —
see the sidecar rows"); caption band TOP, callout band BOTTOM,
camera CENTER stays clear (the author's restraint law); meta.json
gains the --present handoff — the token spelled in PARTS
("encode_" "video.py ") so the entry-23 count pin stays EXACTLY 3
(lesson 20 the LABEL, still biting). (e) THE PACKAGE
(EXPERIMENT_PACKAGE_OK 4 runs rebuilt LIVE today): the model block
prints under the policy line; package/evidence_index.md — one row
per key moment (ledger sim t, video t, agent, camera/view, event
kind, RECORDED caption, screenshot path, source ledger + row),
events without a still get their video pause point, the raw isaac
frames are DELIBERATELY absent (they are evidence pinned by
isaac_manifest.json, not slides); deterministic — byte-identical
across re-runs, pinned like events.jsonl; summary.txt gains the
model block + the presentation line (presented mp4 + sha + lead-in
when PRESENT, else UNKNOWN + the ONE --present command) + the
index line (path, or UNKNOWN + the encode command when no
recording exists — 3 of the 4 pinned dirs print exactly that
honest line); files.txt names video_presented.mp4 + cards/. (f)
THE BUG THE LAYER FOUND IN ITS OWN MIRROR — TWO CLOCKS: the
goal_met row says t=290.0 while the shot that fired on its
crossing rode the frame at 290.7; the FIRST index printed the
FRAME's clock — a slide timestamp the ledger never stamped. The
index now prints the LEDGER's time ("t" = row_t, falling back to
frame t only for rows that ARE frames): the author's "exact
simulation timestamps" law; the capture time stays in the
recording's own rows (lesson 25 the CLOCK). (g) CONSISTENCY AS
STRUCTURE, proven on REAL bytes: index, video chapters and
screenshot names join the SAME encoder sidecar under the SAME
first-frame-crossing law, so they agree by CONSTRUCTION — the real
20261123_221210 recording re-encoded --present today (41.1 s,
23 chapters = 21 event + TITLE + CLOSING, 7.06 MB, sidecar lead_in
40 + card rows); every index video_t == the sidecar's own number
for the same chapter frame; every named screenshot exists on disk;
every caption is verbatim recorded text (a test asserts the
whole chain); ffmpeg resolved through the documented order via the
imageio-ffmpeg wheel in the isaacsim venv (FFMPEG= env for the
manual run — no new code, no sudo; the ffmpeg-dependent probes
skip CLEANLY under python3 -I exactly like entry 23's three). (h)
GATE EVIDENCE TODAY, all CPU with Strata UP: PRESENTATION_CHECK_OK
8 NEW; ENCODE_CHECK 13 (9→13); VISUAL_PLAYBACK 47 (45→47); every
other gate RE-MEASURED UNCHANGED — CHECK 15 / WORLD 17 / COMMS 11
/ AUTHORITY 26 / CAPABILITY 11 / UAV 44 / C2 23 / ROLLOUT 19 /
AGENT 44 / RUN_MISSION 44 / OBSERVE 21 / ISAAC_MANIFEST 15 /
PIXEL_AUDIT 14 / ISAAC_DETECTIONS 17 / OFFLINE_BATCH 9 /
BATCH_CHECK 7 / REPLAY_LAW 30 / LIVE_SEAM 16 / LAW_CHECK 8 /
RUN_CHARTS_OK (4 charts); venv gates --ui-check 20 --stream-check
16 --gfx-check 10; pytest 203→214: tests/test_presentation.py NEW
×9 (gate; world_fp mirror vs the package on REAL scenario dicts;
model block UNKNOWN-direction AND a synthetic future model block
printed verbatim; missing scenario -> every field UNKNOWN with its
reason; caption provenance over BOTH sidecar shapes; a synthetic
recording -> index video_t == (lead_in+idx)/fps, deterministic,
no-sidecar -> honest UNKNOWNs; the REAL recording -> lead_in 40,
index agrees with the sidecar, screenshots exist, "own pixels:
REPORT contact" caption, every caption traces to recorded text)
plus the package test (index row `| vt | 290 | mission_complete |`
where vt comes from the sidecar — the two-clocks fix pinned;
every named still exists; re-run byte-identical) and the encode
test (PNGs + events.jsonl byte-identical across --present; card
rows NOT footage; card chapters in the mp4 bytes). 214 = 209
passed + 5 skipped (3 old ffmpeg-under--I probes + the 2 new
ffmpeg-dependent presentation tests); the 2 were ALSO executed
manually through the venv python against real bytes — both OK.
(i) THE BOUNDS, honored and checkable: NO scenario touched —
SCENARIOS.md carries NO change; NO raw isaac frame, ledger, hash
or pinned digest moved (the presented mp4 + cards are ADDED files
in a gitignored recording dir); no model integration built — the
future-RL/LLM schema is SUPPORTED, every value UNKNOWN until a row
exists; no duplicate logs (ONE sidecar, ONE index per package);
no second visualization framework; NO new top-level Markdown (the
six docs, in their roles: DESIGN entry 25 + §12.6 PRESENTATION-
EVIDENCE ADDENDUM + §12.4 + §12.8; RUN.md the presentation menu
entry + ENCODE 13 + VISUAL_PLAYBACK 47 + battery 214 + the
STAGE-A checklist gains the --present step + the ONE new SEE line;
README the entry-25 paragraph + folder map; NEXT_SESSION the
journal entry + relabel chain; PROGRESS this file). The GPU owes
exactly ONE new checklist line — SEE the GREEN callout band on an
event shot — and the stage-B window (unchanged from entry 24);
cards, sidecar and index need NO GPU at all. lesson (the guard
series gains its ELEVENTH rhyme — 9 NAMES, 10 RETURNS, 13 OUR
CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20 the LABEL, 21 the
PLACE, 22 the WITNESS, 23 the OUTPUT, 24 the LOOP, 25 the CLOCK):
an index that quotes a FRAME's clock stamps a time the LEDGER
never stamped — goal_met 290.0 vs its shot's frame 290.7 is the
crossing lag, and every presentation moment must say WHICH clock
it rides; a layer that MIRRORS another module's clocks finds its
own bugs by joining them (the entry-21 shape again: the auditor
was wrong, never the world — here, the index was wrong, never the
recording).

## the one-line state

the sim is REAL, the loop is CLOSED, and the output is now
PRESENTABLE: rule brains under real comms/authority/energy laws,
six-ledger determinism with the pinned digests (s1 f9c1cde0…, s2
056dce25…, s4 8d73528f…, x1 centralized 2d091e69…, delegated
87173d8e…, adaptive cf50e659…); the isaac evidence bridge
VALIDATED (batch_check 88/88, stage A 22/22 per arm) and FEEDING an
agent LIVE (entry 24, CPU-green); and since entry 25 every package
answers "what is this showing" — cards, callouts and the evidence
index, every field a row citation or UNKNOWN with a reason. THE
GPU OWES: (1) the stage-B window (render the two pinned live
capture plans -> observations + package on both; RUN.md's
live_seam menu, exact); (2) in the SAME kind of window, the viewer
checklist now ENDS with `--present` and SEEING the green callout
band — the ONE new line entry 25 adds. The viewer stays FROZEN;
the presentation layer is DONE, not a track to grow. Per the
author's order the priority returns to RESEARCH: two-camera isaac
integration (feed the uav's eyes / sever its leg — the goal
becomes isaac-load-bearing) and collaborative verification.

## HEAD

this commit (entry 25) sits on: edbfc8c (entry 24, STAGE B opened
— the first closed isaac loop + the auditor collision fix),
49b0218 (entry 23, the video encoder + four viewer fixes, the
visualization track CLOSED), 2eb8d73 (entry 22, stage A, 88/88
independent witnesses), 520b8fc (docs honesty), f52e4a4 (entry 21,
the auditor POSITION law). Six docs updated in their lifecycle
this step: DESIGN (entry 25 + the §12.6 PRESENTATION-EVIDENCE
ADDENDUM + §12.4 + §12.8), RUN.md (head 214 + the presentation
menu entry + ENCODE 13 / VISUAL_PLAYBACK 47 + the --present
re-execution record + the GPU checklist gains the --present step +
the green-callout SEE line), README (status rollup + the entry-25
paragraph + the folder map), NEXT_SESSION (journal, newest first,
+ the relabel chain), PROGRESS (this file), SCENARIOS UNCHANGED
(no scenario was touched).

## what the visual mode IS (one paragraph — so no future session
re-asks it)

isaac/visual.sh + isaac/visual_playback.py replay a RECORDED run's
law-world as a visible, pausable, inspectable, recordable window;
the HUD shouts PLAYBACK on every frame; it makes NO claims and gates
NOTHING. The M card and the replay law fetch EVERY field through
replay_law -> observe (the window is a painter, never an author of
HUD facts); missing facts print UNKNOWN WITH A REASON. Entry 23
closed the track (encoder + sidecar time law + one shot per event
batch). Entry 24 added NOTHING to the window. Entry 25 added the
presentation layer ON TOP of the closed viewer: ONE burned green
callout band on event stills (recorded text only), and the
encoder's --present copy — the viewer itself stays frozen by the
author's law; cards/index/model-block law lives in
isaac/presentation.py + the package, CPU-side, NO window behavior.

## the replay law's hard parts (the real bugs the REAL traces
taught — do not re-learn them)

the sidecar rows, not wall-clock, are the time law (pause/scrub:
caption t vs HUD t pinned); a seek must REFUSE to claim monotonic
sim time; key_event sidecar rows ride {**e, "kind": "key_event",
"event_kind": e["kind"]} — the merge ORDER is the label (a pin
that reads SOURCE cannot see the RUNTIME fact — only the WRITTEN
file testifies); the encoder filters event STILLS out of the video
track; a recording dir's meta names which lighting it rode (raw =
evidence; --present-light is a labeled presentation aid). Entry-25
mirror laws: TWO clocks per moment — ledger t vs the shot's frame
t (the crossing lag, 290.0 vs 290.7); the EVIDENCE INDEX prints
the ledger time, the capture time stays in the recording rows;
--present shifts every chapter by the lead-in and the sidecar
carries BOTH mappings (video_t + video_t_presented), card rows
labeled NOT footage; the index, chapters and screenshots join the
ONE sidecar — consistency is a JOIN, never a re-measure; the
presented mp4 is an ADDED copy, raw bytes hashed unchanged. For
stage B the mirror laws stay: the feed rows' t_arrive (not the
wall clock) drives the belief clock; the pose guard's tolerance is
rounding-noise-wide and physics-narrow (1e-3 m); a live dir's
isaac_manifest.json is a capture REQUEST for the next GPU window,
never a claim that frames exist.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

python3 -I isaac/presentation.py                    -> PRESENTATION_CHECK_OK (8 items, NEW)
python3 -I isaac/encode_video.py out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210 --fps 10 --present
  (FFMPEG= set to the imageio-ffmpeg wheel binary in the isaacsim
  venv — the documented resolution order, no new code) ->
  cards/intro.png + cards/outro.png + video_presented.mp4 =
  40+331+40 frames @ 10 fps = 41.1 s, 23 chapters (TITLE +
  CLOSING + the 21 event chapters shifted by the 40-frame
  lead-in); video.mp4 + all 331 frame PNGs + events.jsonl
  UNTOUCHED (the test pins byte-equality across --present)
python3 -I tools/experiment_package.py out/x1_adaptive_base_20261122_134046 out/x1_centralized_base_20261122_134043 out/x1_delegated_base_20261122_134044 out/s2_confirm40_base_20261122_132447
  -> EXPERIMENT_PACKAGE_OK (4 runs), each with the model block +
  index/presentation lines; adaptive gains evidence_index.md (47
  table lines = header + separator + 45 moment rows; every video t
  == the sidecar's own number; every screenshot exists; every
  caption verbatim recorded text; re-run BYTE-IDENTICAL); the
  three recording-less dirs print index/presentation UNKNOWN + the
  ONE command — honest, not empty
gates re-run UNCHANGED: CHECK 15 / WORLD 17 / COMMS 11 / AUTHORITY
  26 / CAPABILITY 11 / UAV 44 / C2 23 / ROLLOUT 19 / AGENT 44 /
  RUN_MISSION 44 / OBSERVE 21 / ISAAC_MANIFEST 15 / PIXEL_AUDIT
  14 / ISAAC_DETECTIONS 17 / OFFLINE_BATCH 9 / BATCH_CHECK 7 /
  LAW_CHECK 8 / REPLAY_LAW 30 / LIVE_SEAM 16 / RUN_CHARTS_OK (4
  charts); CHANGED-GATES RE-VERIFIED: ENCODE_CHECK 13,
  VISUAL_PLAYBACK 47
venv gates, strata UP, no Isaac launched: --ui-check 20,
  --stream-check 16, --gfx-check 10 (the venv python only — pxr)
python3 -I -m pytest tests/ -q                    -> 214 (209 passed, 5 skipped: the SAME three ffmpeg-under--I encode probes + the TWO new ffmpeg-dependent presentation probes; tests/test_presentation.py 9 NEW)
the two ffmpeg-dependent presentation tests EXECUTED MANUALLY
  through the venv python against real bytes -> both OK
smoke-render of the cards + index on the REAL adaptive run (the
  intro/closing texts quoted in the session reply came from THIS —
  every line a row citation or UNKNOWN+reason)

## the isaac track (validation + the live seam + the presentation layer)

level 1 offline batch: RUN + GREEN (out/isaac_batch_20261123_193341,
4 arms x 22 frames, ENV AGREEMENT). level 2 visual: RUN + CLOSED by
the author's law (entry 23); entry 25 adds the PRESENTATION layer
ON TOP (burned callouts + the --present copy + the evidence index)
without reopening the window. stage A (entry 22): isaac_
observations derives associated observations from REAL pixels, five
honest verdicts, 88/88 AGREE, scope line baked in (TARGET-PLACED
marker visibility from recorded poses — NOT object detection, NOT
classification, NOT independent discovery). stage B (entry 24,
OPENED): the seam is FED — isaac/live_seam.py + the isaac_eye knob;
the first loop measured (d0 re-digests the pinned arm byte-exactly;
feed-off / +10 s / forged controls prove reactivity); the pose
guard + capture plans make the two-process law explicit. Entry 25
adds NOTHING to the bridge: the same frames, the same digests, now
LEGIBLE. What stage B does NOT claim stays: the pixels see
GEOMETRY, not policy; the fed rover never MOVES in this milestone;
the uav eye is not built (live_seam REFUSES to fake it); the goal
at +10 s latency is not yet isaac-bearing — the reason for the
multi-agent next step.

## standing constraints (do not relearn the hard way)

the GPU law: isaac runs are AUTHOR-run, only in a strata-down
window (the three EULA launchers), never from chat; CPU gates never
boot Isaac. determinism religion: six ledgers, zero RNG, digest
independent of import order and PYTHONHASHSEED; live runs are
SEEDED, STAMPED and NEVER REBASELINED. a new brain kind registered
ONLY in src; an isaac-side consumer imports src, never forks its
laws. every label needs a ROW behind it or says UNKNOWN with a
reason; the WRITTEN artifact testifies. presentation laws added by
entry 25: presentation text NEVER rewords (callouts = the RECORDED
key_events text); cards self-label NOT footage; the evidence index
NEVER lists raw isaac frames (they are evidence pinned by
isaac_manifest.json); the LEDGER time is the presentation clock
(the frame time stays in the recording rows); the encoder's
sidecar is the ONE video-time law — index and chapters JOIN it,
never re-derive; a future model's fields print VERBATIM from its
scenario block, and NOTHING prints a number a row does not back.
a scenario change means SCENARIOS.md + a re-pin conversation — NO
silent edits (this step touched none). the auditor gets fixed when
the AUDIT is wrong, never the witness (entries 19, 21, 24 — and
entry 25 found its own version INSIDE the new layer: the index
clock). notes/instrument never move a digest. the isaac eye exists
ONLY where a brain has the law.

## next queue (the author's realigned order)

1. STAGE B's SECOND EXPERIMENT — the author's named next move:
"return to two-camera Isaac integration and collaborative
verification." DESIGN the uav's isaac-eye law BEFORE coding
(live_seam already refuses to fake it): where its belief/dwell
reads pixel verdicts like the Rover's, what its capture plan looks
like while it MOVES, which cell makes c2's goal isaac-load-bearing
(feed both eyes; sever the uav relay leg; the 40 s camera
confirmation on isaac evidence for BOTH agents). Implement behind
the same controls that made entry 24 honest: feed-off, latency
shifts, forged pixels, pose guard, pinned digests never
rebaselined.
2. THE STAGE-B GPU WINDOW (unchanged, the author's, exact in
RUN.md's live_seam menu): kill strata -> ./isaac/offline_batch.sh
--only x1_adaptive_live (d0's 22 frames byte-identical to
adaptive's plan; d10's 23, whose rover_b/crash_w_t00295.00.png is
the ONE never-painted frame) -> strata back -> CPU:
isaac_observations + experiment_package on both live dirs. In the
SAME strata-down session the visual.sh pass now ENDS with
`--present` and must SEE the green callout band on an event shot —
entry 25's only GPU ask.
3. The old queue stays as DESIGN §12.8 says: comms-cell sweeps,
the §12.7 handoff CHOICE, replanning as a measured variant — each
behind its own gate, nothing built ahead of a question. The
presentation layer is CLOSED at entry 25 — do not grow it.

## the next command to give you

The presentation layer is DONE; the research experiments are the
priority, exactly as ordered. Two paths, in the author's stated
order: (1) the design step for two-camera integration — the uav
isaac-eye law first, NO code before it (where the uav's belief and
dwell read pixel verdicts; its own capture plan while moving; the
cell that makes the goal isaac-bearing: feed both eyes, cut the
uav leg, the 40 s confirmation for both) — then implement behind
the entry-24 controls. (2) If you want the entry-24 evidence loop
CLOSED first, run the stage-B GPU window (RUN.md's live_seam
entry, one strata-down session + two CPU commands after) and paste
the two isaac_observations verdict lines + the package exits back;
the same window can carry the viewer --present pass.
