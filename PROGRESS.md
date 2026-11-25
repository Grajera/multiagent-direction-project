# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-25, closing entry 26: STAGE B's FIRST EXPERIMENT
FAMILY — isaac eyes on BOTH camera agents and EIGHT stamped cells
run + MEASURED on the pinned adaptive arm (two fed eyes re-digest
the pinned mission BYTE-EXACTLY; each eye withheld leaves that
agent stone-blind yet the survivor carries the mission; both
withheld and the mission NEVER ends; and a verification-policy
variant turns ONE blind sensor into mission FAILURE on the exact
world that closed at 290). The author's directive: give BOTH
camera agents isaac-derived observations, then run the cells —
both feeds; each agent's feed unavailable; both unavailable; comms
interrupted; one agent delayed; single- vs two-agent independent
confirmation as EXPLICITLY separate verification-policy variants —
with the honesty laws verbatim: "Do not label our current agents
as LLM-powered or reinforcement-learning agents. They are
deterministic Python agents operating under our existing authority
and communication rules." (the label everywhere: **Decision
Engine: Rule-Based Baseline**); "Do not fabricate model IDs,
inference times, reasoning traces, or processing measurements. If
something is unavailable, use an accurate UNKNOWN label with a
reason."; no new visualization framework, no duplicate logging —
reuse the existing presentation/experiment infrastructure;
"Maintain the existing 40-second continuous confirmation
requirement unless a separate experimental policy explicitly
changes it. Do not change the rules just to produce a successful
result."; no precomputed missions replayed as if live; "Clearly
distinguish CPU-side seeded runs consuming previously rendered
camera evidence from fully online Isaac sensing/action."; pinned
experiments and digests preserved; the six Markdown files updated
by their roles; commit.

(a) THE SECOND EYE, honestly earned (src/uav.py): the SAME inert
knobs as the rover (`isaac_eye`/`isaac_feed`, `_sees` /
`_isaac_advance`, a `uav.isaac_pixel_sight` note naming the exact
frame sha). With the eye ON, BOTH the fleet-eye saw loop AND the
40 s dwell lock ask the PIXEL state, never the LOS algebra, and
there is NO silent fallback — an eye ON with an empty feed is
stone-blind where the geometry is CLEAR. The dwell had to be WON
under the SHIPPED chase law (the uav chases only a site it is
TASKED to), so the cell scenarios give c2 a `target_site`; once
tasked, `locked = keeps_eye_on(action, pos) and self._sees(...)`
runs the SAME 40 s dwell. And CONFIRM_LAW still CERTIFIES the
dwell: at the mini's 300 m perch with the TELEPHOTO rig (focal
200 mm → the marker projects 2.44 px ≥ min_px 2 — the CAM2MINI
pin) the fed pixels and the pinned geometry AGREE; pixels
contradicting geometry still DIE at the shipped law, and entry 24's
forged-positive control rides the uav too.
(b) THE VOICE THE RELAY MUST SHOW — a law FOUND by MEASUREMENT:
rover's `up` is uav, so in the shipped hierarchy EVERY report
reaches c2 through the uav's mouth. A need-two policy WITHOUT
provenance STALLS FOREVER — c2's distinct-reporter count sees ONE
voice and counts the rover's report as a duplicate (the stall is
pinned in uav.py's gate). The fix is the inert `relay_provenance`
knob: a relaying REPORT payload gains `"relayed_from": <original
reporter>` and c2 counts the ORIGINAL voice. check.py catches the
converse forgery — relayed_from on a fleet spec that never armed
the knob (the SAME shape as the revoke catch, one law over).
(c) VERIFICATION AS POLICY, NOT rule-editing: c2 grows
`confirm_required = N` (default 1 = the shipped law VERBATIM;
every shipped digest byte-identical, re-measured). N>1 counts
DISTINCT reporters per site (reporter = `relayed_from` else
sender), latches goal_met on the Nth, fires ONE `acceptN:<site>`
cite carrying EVERY counted mid, and records the
`c2.rule3_multi` note (required / confirmers / reporter mids /
counted_at_t). check.py SCORES the pairing: distinct ≥ N, each
counted reporter OWNS a confirmed: row, goal_met implies the
accept, and the no-knob relay is forgery (CHECK 15 -> 18, three
new tamper catches). The yaml loader TRANSLATES
`confirm.need: two_agents` onto those laws instead of refusing
(RUN_MISSION 44 -> 45); the 40 s dwell knobs ride UNCHANGED in
every cell — verification changes WHO must confirm, NEVER how long
each one looks.
(d) THE EIGHT-CELL LADDER, MEASURED on the pinned adaptive arm
(parent cf50e65936ef…; digests + capture plans + research blocks
pinned in isaac/offline_batch.json; shipped four + d0 + d10
UNTOUCHED): cam2_d0 (both eyes fed, Δ=0) — the WHOLE arm re-
digests cf50e659… BYTE-EXACTLY; rover_b believes at 245, the uav
at 246, from their OWN recorded PNG bytes (pose guard max 0.0005 m
over 22 fed frames); dwells 285/286 ride the pixel locks; c2's
accept cites the same relayed mid m000159; goal 290. blind_r /
blind_u — the withheld eye posts ZERO belief rows despite CLEAR
geometry (no LOS leak), and the survivor carries the mission to
290 (blind_u's nice twist: the blind uav's BODY still relays
rover_b's confirm — blindness is about beliefs, not routing);
digests differ (75d9a41e… / 604bc54f…). blind_both — ZERO saw/
confirmed rows for either eye, NO accept, NO goal_met: the mission
NEVER ends while the bodies still take TASKs and the world edit
still fires at 245 (physics continues, EYES stay dark); its live
capture plan is EMPTY — nothing was ever believed, so nothing can
be credited, and the GPU renders NOTHING there (0 captures). v2_d0
— the two-source policy with both eyes: the SINGLE accept (290)
cites BOTH landed mids, m000159 (rover's confirm relayed,
relayed_from names rover_b) + m000160 (the uav's own dwell); goal
290 on the same timeline as one voice; digest differs
(12164f0e…, policy rows + relay bytes). v2_blind_r — the HEADLINE:
the uav confirms cleanly (saw 246, conf 286) but ONE voice can
NEVER satisfy need-two: no accept, NO goal_met, the mission NEVER
ends — the SAME fed world that closes at 290 under one voice FAILS
through the POLICY alone, the 40 s law untouched (cc64a2c7…).
v2_delay_u — per-eye booking (uav +10 SIM seconds, rover Δ0): the
uav chain shifts EXACTLY +10 (saw 256, conf 296) and the goal
290 -> 300; the rover chain stands still; the capture plan GAINS
the delayed-window frame (24 vs 23 — the GPU owes one NEW pose at
the shifted window). v2_cut — an injected scenario-declared GROUND-
TRUTH `uplink_cut` [c2,uav] [284,300): both eyes still see and
dwell (conf 285/286) but BOTH confirmations queue through the cut
and land at 300.30 (measured +14.3 s) -> accept2 at 310, goal 310
(+20); the same capture plan as v2_d0 — the decision TIMELINE
moved, the credited windows did not. Faults stay IN the world
fingerprint, so package/compare.txt places the cut cell honestly
OUTSIDE the closed family while fed/blind/delay/policy variants
sit INSIDE it (the comparison law grew its strips ONCE, in
presentation.world_fp, and experiment_package DELEGATES to it).
(e) RESEARCH STAMPING without a new channel: each cell LOOKS its
own planned dir up in isaac/offline_batch.json's dirs[] and stamps
the `research` block (question / hypothesis / IV / controlled /
measures / expected failures) into scenario.json — entry 25's
cards, evidence_index and package fill AUTOMATICALLY; an
unmatched --out stamps NOTHING (the honest UNKNOWN pair still
prints, pinned both ways). Rebuilds are byte-identical (the
stamped scenario.json compared across two rebuilds: ledgers/
notes/trail identical; scenario/manifest differ ONLY by the
dir-name inside the manifest and the research stamp). The package
gains `package/experiment_meta.json` — the same truth machine-
readable: per-agent engine (model fields null WITH reason), the
verification policy, the live_seam block, the outcome gates — plus
a decision-engine column in the evidence index.
(f) THE LABEL, everywhere: `Rule-Based Baseline (deterministic
python — no LLM, no RL)` rides the intro/closing cards, the HUD
research card's new engine line, the index column, meta.json and
the package; the distinctions line "names WHO may decide (a seat
map), never HOW"; the isaac-eye tag "frames are EVIDENCE, not a
model deciding"; a future scenario `decision_engines` block prints
VERBATIM (support only — nothing built). The text-law gates GREW
with the labeling: PRESENTATION_CHECK_OK 8 -> 10 (the FP_STRIP
mirror + the ENGINE_LABEL law), VISUAL_PLAYBACK_CHECK_OK 47 -> 48
(every recording's meta.json names its decision engine — no
screenshot dir gets presented without its engine provenance).
(g) THE HONESTY LINE rides every artifact: these are CPU-side
seeded runs CONSUMING previously rendered camera evidence — the
decision chain is live and reactive, the PERCEPTION is a replay
(the feed books the parent dir's real PNG bytes at t_arrive =
t_capture + scenario-declared latency; the wall clock never enters
the loop); fully-online isaac sensing (actuation steering the next
capture) stays behind isaacsim's EULA, and the live dir's capture
plan + pose guard exist so a GPU window can later CHECK what the
fed eyes believed.
(h) TRAPS FOUND ON THE WAY, documented where they bit: the two-
camera mini needed a uav FLEET camera in its scenario yaml — isaac/
manifest.build reads rigs from the SCENARIO, not the parent dir
(the first run died KeyError uav); `--quiet` is not a live_seam
flag (a scratch byte-identity comparison silently compared an
incomplete dir until re-run without it); and a bare
`python3 -I isaac/offline_batch.py` with NO args ENTERED the real
GPU-session path — it died HONESTLY on the EULA refusal (rc 1,
0.1 s, zero frames, Isaac never launched, Strata untouched), the
stray dir deleted; the CPU entry is `--self-check`.
(i) GATE EVIDENCE TODAY (all CPU, strata UP, no Isaac launched):
LIVE_SEAM_CHECK_OK 29 (16→29) / UAV_CHECK_OK 51 / C2_CHECK_OK 27 /
RUN_MISSION_CHECK_OK 45 / CHECK_CHECK_OK 18 (16 tamper catches) /
PRESENTATION_CHECK_OK 10 / VISUAL_PLAYBACK_CHECK_OK 48 — and
EVERYTHING else re-measured UNCHANGED: WORLD 17 / COMMS 11 /
CAPABILITY 11 / ROLLOUT 19 / AGENT 44 / AUTHORITY 26 / OBSERVE 21
/ ISAAC_MANIFEST 15 / PIXEL_AUDIT 14 / ISAAC_DETECTIONS 17 /
OFFLINE_BATCH 9 / BATCH_CHECK 7 / REPLAY_LAW 30 / ENCODE_CHECK 13
/ RUN_CHARTS_OK (4 charts); venv gates --ui-check 20
--stream-check 16 --gfx-check 10 + LAW_CHECK_OK 8 (the venv
python only — pxr); EXPERIMENT_PACKAGE_OK (4 runs). pytest 226
(221 passed, 5 skipped — the SAME ffmpeg-under--I probes;
tests/test_live_seam.py +8, test_presentation +2,
test_experiment_package +1, test_run_mission +1). THE BOUNDS,
checkable: NO scenario touched — SCENARIOS.md carries NO change (a
live cell dir is a stamped DATA-variant of the pinned run's own
saved scenario); NO shipped digest rebaselined (d0's and cam2_d0's
byte-equality is a MEASUREMENT, never a re-pin); no LLM/RL labeling
anywhere; no new visualization framework, no duplicate logs (the
cells ride the SAME runner, the SAME six ledgers, entry 25's ONE
index); NO new top-level Markdown (the six docs, in their roles:
DESIGN entry 26 + the §12.6 TWO-CAMERA + VERIFICATION ADDENDUM +
§12.8; RUN.md the head + the cell-knob block + the ten-dir STAGE-B
GPU procedure + the count refreshes; README the entry-26 paragraph
+ status counts + folder map; NEXT_SESSION the journal entry +
relabel chain; PROGRESS this file). lesson (the guard series gains
its TWELFTH rhyme — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the
CALLBACK, 19 the TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the
WITNESS, 23 the OUTPUT, 24 the LOOP, 25 the CLOCK, 26 the VOICE):
an independence count that reads the DELIVERY names rather than
the ORIGIN can count ONE voice TWICE — a relay's mouth is not its
reporter, and a two-source policy is only as honest as the
provenance row behind every counted report.

## the one-line state

the sim is REAL, the loop is CLOSED, and stage B now RUNS
EXPERIMENTS: rule brains under real comms/authority/energy laws,
six-ledger determinism with the pinned digests (s1 f9c1cde0…, s2
056dce25…, s4 8d73528f…, x1 centralized 2d091e69…, delegated
87173d8e…, adaptive cf50e659…); the isaac evidence bridge
VALIDATED (batch_check 88/88, stage A 22/22 per arm) and FEEDING
agents LIVE — both camera agents now, across EIGHT stamped cells
(entry 26, CPU-MEASURED); every artifact says Decision Engine:
Rule-Based Baseline, every field a row citation or UNKNOWN with a
reason. THE GPU OWES, exactly: (1) the render of TEN live capture
plans — d0 (22) + d10 (23) from entry 24, still unrendered, plus
the eight cells (cam2_d0 23 / cam2_blind_r 12 / cam2_blind_u 11 /
cam2_blind_both 0 / v2_d0 23 / v2_delay_u 24 / v2_blind_r 12 /
v2_cut 23) — then isaac_observations + the packages on them
(RUN.md's STAGE-B block, exact); (2) in the same kind of window,
the viewer checklist ENDS with `--present` and SEES the green
callout band (entry 25's one ask) — ideally now on a CELL, whose
title card STATES the stamped question. The viewer stays FROZEN;
the presentation layer stays DONE.

## HEAD

this commit (entry 26) sits on: d270aed (entry 25, the
PRESENTATION-EVIDENCE layer — cards, callouts, the evidence index,
raw bytes never mutated), edbfc8c (entry 24, STAGE B opened — the
first closed isaac loop + the auditor collision fix), 49b0218
(entry 23, the video encoder + four viewer fixes, the
visualization track CLOSED), 2eb8d73 (entry 22, stage A, 88/88
independent witnesses), 520b8fc (docs honesty), f52e4a4 (entry 21,
the auditor POSITION law). Six docs updated in their lifecycle
this step: DESIGN (entry 26 + the §12.6 TWO-CAMERA + VERIFICATION
ADDENDUM + §12.8 stages), RUN.md (head + the cell knobs + the
ten-dir GPU procedure + CHECK 18 / UAV 51 / C2 27 / RUN_MISSION 45
/ PRESENTATION 10 / VISUAL_PLAYBACK 48 / battery 226), README
(status counts + the entry-26 paragraph + folder map),
NEXT_SESSION (journal, newest first, + the relabel chain),
PROGRESS (this file), SCENARIOS UNCHANGED (no scenario was
touched).

## what the visual mode IS (one paragraph — so no future session
re-asks it)

isaac/visual.sh + isaac/visual_playback.py replay a RECORDED run's
law-world as a visible, pausable, inspectable, recordable window;
the HUD shouts PLAYBACK on every frame; it makes NO claims and
gates NOTHING. The M card and the replay law fetch EVERY field
through replay_law -> observe (the window is a painter, never an
author of HUD facts); missing facts print UNKNOWN WITH A REASON.
Entry 23 closed the track (encoder + sidecar time law + one shot
per event batch). Entry 24 added NOTHING to the window. Entry 25
added the presentation layer ON TOP: ONE burned green callout band
on event stills (recorded text only) and the encoder's --present
copy — the viewer itself stays frozen by the author's law; cards/
index/model-block law lives in isaac/presentation.py + the
package, CPU-side, NO window behavior. Entry 26 added NO window
behavior either: the frozen viewer's meta.json now NAMES its
decision engine (one line, from the same presentation module), and
the research block a stamped cell carries makes entry 25's title
card state the actual question.

## the replay + mirror laws (the real bugs the REAL traces taught
— do not re-learn them)

the sidecar rows, not wall-clock, are the time law (pause/scrub:
caption t vs HUD t pinned); a seek must REFUSE to claim monotonic
sim time; key_event sidecar rows ride {**e, "kind": "key_event",
"event_kind": e["kind"]} — the merge ORDER is the label (a pin
that reads SOURCE cannot see the RUNTIME fact — only the WRITTEN
file testifies); the encoder filters event STILLS out of the video
track; a recording dir's meta names which lighting it rode (raw =
evidence; --present-light is a labeled presentation aid).
Presentation mirror laws (entry 25): TWO clocks per moment —
ledger t vs the shot's frame t (the crossing lag, 290.0 vs 290.7);
the EVIDENCE INDEX prints the ledger time, the capture time stays
in the recording rows; --present shifts every chapter by the
lead-in and the sidecar carries BOTH mappings (video_t +
video_t_presented), card rows labeled NOT footage; the index,
chapters and screenshots join the ONE sidecar — consistency is a
JOIN, never a re-measure; the presented mp4 is an ADDED copy, raw
bytes hashed unchanged. Stage-B mirror laws (entries 24+26): the
feed rows' t_arrive (not the wall clock) drives the belief clock;
the pose guard's tolerance is rounding-noise-wide and physics-
narrow (1e-3 m); a live dir's isaac_manifest.json is a capture
REQUEST for the next GPU window, never a claim that frames exist;
the per-eye delay map means an eye's chain shifts EXACTLY as
booked and NOTHING else moves (v2_delay_u pinned it); an
independence count must read the ORIGIN (relayed_from), never the
mouth (lesson 26); the comparison law strips POLICY surfaces
(authority, the verification knobs, a live dir's isaac stamps and
variant LABEL) but keeps world/sites/fleet/FAULTS/clocks IN — a
cell is a stamped DATA-variant of its parent, an injected fault
leaves the family honestly.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

python3 -I isaac/live_seam.py out/x1_adaptive_base_20261122_134046 --self-check
  -> LIVE_SEAM_CHECK_OK (29 items; the two-camera mini on a 300 m
  telephoto perch + the blind/delay/fault/verify cells + the
  verify=1 and blind-⊄-eyes refusals)
python3 -I isaac/live_seam.py out/x1_adaptive_base_20261122_134046 --eyes rover_b,uav --cell <c>
  (plus --blind / --delay uav=10 / --verify 2 / --fault '{...}'
  per the RUN.md block) -> the EIGHT live dirs rebuilt; cam2_d0's
  six-ledger digest EQUALS the pinned adaptive cf50e65936ef…
  BYTE-EXACTLY; stamped scenario.json byte-identical across
  rebuilds (ledgers/notes/trail identical; scenario/manifest
  differ ONLY by the manifest's own dir name + the research stamp)
python3 -I isaac/offline_batch.py --self-check   -> OFFLINE_BATCH_CHECK_OK (9)
  (the TEN live dirs + their manifest digests + capture counts +
  research blocks are PINNED in isaac/offline_batch.json)
gates re-run UNCHANGED: CHECK 18 / WORLD 17 / COMMS 11 / AUTHORITY
  26 / CAPABILITY 11 / UAV 51 / C2 27 / ROLLOUT 19 / AGENT 44 /
  RUN_MISSION 45 / OBSERVE 21 / ISAAC_MANIFEST 15 / PIXEL_AUDIT
  14 / ISAAC_DETECTIONS 17 / OFFLINE_BATCH 9 / BATCH_CHECK 7 /
  REPLAY_LAW 30 / ENCODE_CHECK 13 / PRESENTATION 10 /
  VISUAL_PLAYBACK 48 / RUN_CHARTS_OK (4 charts);
  CHANGED-GATES RE-VERIFIED as listed
venv gates, strata UP, no Isaac launched: --ui-check 20,
  --stream-check 16, --gfx-check 10, LAW_CHECK_OK 8 (venv python
  only — pxr)
python3 -I tools/experiment_package.py out/x1_adaptive_base_20261122_134046 (…the other three pinned arms)
  -> EXPERIMENT_PACKAGE_OK (4 runs), each now printing the
  Rule-Based Baseline line + experiment_meta.json; the live cells
  exit 1 PRE-RENDER naming the demanded frames while STILL writing
  the package + meta (honest by design — the test pins BOTH)
python3 -I -m pytest tests/ -q                    -> 226 (221 passed, 5 skipped: the SAME ffmpeg-under--I probes; test_live_seam +8 — both-eyes byte-exact re-digest, the separate-knowledge blinds, the relay-provenance accept2, the two-source policy CHANGING the outcome, per-eye delay, the injected fault, the research stamp, the batch-pin growth; test_presentation +2 — the engine lines, the stamp both directions; test_experiment_package +1 — experiment_meta.json both directions; test_run_mission +1 — confirm.need two_agents LOADS)

## the isaac track (validation + the live seam + the presentation layer)

level 1 offline batch: RUN + GREEN (out/isaac_batch_20261123_193341,
4 arms x 22 frames, ENV AGREEMENT). level 2 visual: RUN + CLOSED by
the author's law (entry 23); entry 25 added the PRESENTATION layer
ON TOP without reopening the window. stage A (entry 22): isaac_
observations derives associated observations from REAL pixels, five
honest verdicts, 88/88 AGREE, scope line baked in (TARGET-PLACED
marker visibility from recorded poses — NOT object detection, NOT
classification, NOT independent discovery). stage B (entry 24
OPENED, entry 26 GREW): the seam is FED — isaac/live_seam.py + the
isaac_eye knobs on rover AND uav; EIGHT stamped cells measured the
author's causal ladder (both eyes byte-exact; one blind carries on
the survivor; both blind never ends; the two-source policy makes
one blind sensor fatal; +10 s per eye shifts only its chain; a
GROUND-TRUTH uplink_cut moves the close +20); relay provenance and
confirm_required are the verification POLICY surface; the pose
guard + capture plans make the two-process law explicit and make
the GPU's next CHECK well-defined. What stage B does NOT claim
stays: the pixels see GEOMETRY, not policy; the fed agents never
MOVE because of the eyes in these cells; the PERCEPTION is a
replay of rendered frames (CPU-seeded), not online sensing; the
frames the eight cells demand are NOT yet painted — the digests
are ledger truth, the pixels that could CONTRADICT them arrive
with the GPU render.

## standing constraints (do not relearn the hard way)

the GPU law: isaac runs are AUTHOR-run, only in a strata-down
window (the three EULA launchers), never from chat; CPU gates never
boot Isaac — and `isaac/offline_batch.py` with NO args is a real
session entry, the CPU entry is `--self-check`. determinism
religion: six ledgers, zero RNG, digest independent of import
order and PYTHONHASHSEED; live runs are SEEDED, STAMPED and NEVER
REBASELINED. a new brain kind registered ONLY in src; an isaac-side
consumer imports src, never forks its laws. every label needs a ROW
behind it or says UNKNOWN with a reason; the WRITTEN artifact
testifies. presentation laws (entry 25): presentation text NEVER
rewords (callouts = the RECORDED key_events text); cards
self-label NOT footage; the evidence index NEVER lists raw isaac
frames; the LEDGER time is the presentation clock; the encoder's
sidecar is the ONE video-time law — index and chapters JOIN it; a
future model's fields print VERBATIM from its scenario block, and
NOTHING prints a number a row does not back. ENTRY-26 laws added:
an agent is Rule-Based Baseline, deterministic python — no artifact
may say LLM or RL, model fields null WITH reason; an independence
count reads the ORIGIN (relayed_from), and relayed_from without
its knob is forgery; a verification policy changes WHO confirms,
NEVER the 40 s dwell; a stamped research block is the ONLY way a
card states a question — cards never invent one; isaac eyes are
EVIDENCE feeding rules, not models. a scenario change means
SCENARIOS.md + a re-pin conversation — NO silent edits (this step
touched none; a live cell is a stamped DATA-variant, not a
scenario). the auditor gets fixed when the AUDIT is wrong, never
the witness (entries 19, 21, 24, 25 — and entry 26's own version
was the mini's missing rig camera: the auditor of the mini was
wrong about where rigs live, and it named itself loudly). notes/
instrument never move a digest. the isaac eye exists ONLY where a
brain has the law.

## next queue (the author's realigned order)

1. THE STAGE-B GPU WINDOW, now bigger — the ONE strata-down
session renders TEN live dirs: `tmux kill-session -t strata &&
./isaac/offline_batch.sh --only x1_adaptive_live && tmux new -s
strata -d ~/Strata/run-iq3_s.sh` (RUN.md's STAGE-B block carries
the exact CPU rebuild commands for the eight cells BEFORE that,
and the post-render CPU commands AFTER: isaac_observations on
every live dir — the stage-A witness CHECKING what the fed eyes
believed, on the cells' own frames — then the packages exit 0,
then --present a video of ONE cell and SEE the green callout band
+ the title card STATING the stamped question). If a rendered
frame CONTRADICTS a fed belief, the pixel law is right and the
belief row is the thing that moves — that is the whole point of
rendering these plans.
2. Then the research the cells unlock, the author's order: the
fault × policy grid at scale (more comms cells, more delay cells),
and whatever the author names next. The viewer and the
presentation layer stay CLOSED tracks — do not grow them.
3. The old queue stays as DESIGN §12.8 says: the §12.7 handoff
CHOICE, replanning as a measured variant — each behind its own
gate, nothing built ahead of a question.

## the next command to give you

The entry-26 family is CPU-MEASURED and PINNED; what closes the
loop is the GPU. Run the one strata-down window:
`tmux kill-session -t strata && ./isaac/offline_batch.sh --only
x1_adaptive_live && tmux new -s strata -d ~/Strata/run-iq3_s.sh`,
then paste back the batch summary + the ten isaac_observations
verdict lines + the package exits — and if the window has time,
--present a video of one stamped cell. If you would rather keep
the GPU queued and keep going CPU-side, the natural next research
step is the fault × policy grid (more --fault/--delay/--verify
cells along the entry-26 ladder) — same runner, new pins, no new
code.
