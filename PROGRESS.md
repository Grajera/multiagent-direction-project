# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-24, closing the STAGE-B OPENING (entry 24: §12.6
stage B BEGINS — the isaac pixels become an agent's LIVE EYES, and
the first closed loop RUNS + MEASURES on the shipped x1 adaptive
arm). The author's directive: the visualization foundation is
finished; assuming the final GPU recording checklist passes, FREEZE
the viewer and begin stage B — "the first genuine closed-loop
multi-agent interaction using Isaac-derived observations" — its ten
milestone points (existing rule brains + one existing mission; a
REAL isaac-rendered observation as input; converted into the
existing observation/REPORT schema; fed through the existing
knowledge + comms systems; a NEW decision from what the agent
actually possesses; current comms + authority constraints enforced;
the action applied to live mission state; a SUBSEQUENT observation
showing the sim responded; everything recorded in the existing
ledgers + energy/data accounting + camera evidence + packages; the
pinned scenarios/digests untouched) and its law: "This must be
genuinely closed-loop. Do not precompute the entire mission and
replay decisions afterward." Deterministic sim time + seeded
configs; latency accounted WITHOUT confusing wall clock with sim
time; "Since Isaac Sim and Strata cannot run simultaneously, develop
the CPU-side integration first and provide exact commands for my GPU
validation session."; NO Ollama, no LLMs, no RL, no moving targets,
no added scenario complexity. (a) THE STATE AUDIT BEFORE code: stage
A's seam existed exactly as designed — isaac_observations wrote
REPORT-shaped CANDIDATES that were NEVER fed — and the brains' eyes
were the headless algebra (agent.py's site_visible seeding + dwell;
uav.py's own eye calls). The loop was OPEN BY CONSTRUCTION; closing
it needed an EYE, not a new world. (b) THE EYE IS A KNOB, NOT A KIND
(src/agent.py, the ONLY src brain change): inert spec keys
isaac_eye + isaac_feed on the Rover, DEFAULT OFF — every shipped
digest byte-identical (re-measured: AGENT 38->44 with the six new
eye cells; s1/s2/x1 digests all UNCHANGED elsewhere); _sees() routes
through the feed when the eye is on (belief seeding AND the 40 s
dwell answer to PIXEL VERDICTS ONLY); _isaac_advance lands rows at
the first act >= t_arrive, ONCE each, and the LAST verdict HOLDS
between captures (a held positive keeps the dwell continuous — the
capture cadence, not a per-act render, is the honest sensor model
for stills). Deliberately NOT a new AGENT_KINDS entry: check.py's
DETERMINISM re-runs Rollout(scen from scenario.json) in a process
that registers only SHIPPED kinds — an isaac-side kind would have
made every live dir un-replayable by the gate that certifies it.
The feed rides the scenario as DATA, so a live run is fully seeded/
replayable like everything else. (c) THE SEAM (isaac/live_seam.py
NEW — runner + LIVE_SEAM_CHECK_OK gate): feed rows are the PARENT
dir's isaac frames scored by the SAME stage-A witness law
(derive_observation -> pixel_audit.centered_marker; cap["expect"] and
px_pred NEVER enter a row — the claim never contaminates the
witness); t_arrive = t_capture + scenario-declared
isaac_sensor_latency_s — SIM seconds, the honest booking of
render+derive cost; the wall clock NEVER enters the loop (the ~0.2 s
it takes to read+hash+score the frames prints ONCE, labeled wall,
bookkeeping). A missing demanded frame or a moved aim REFUSES the
whole run with stage-A's loud words; below_min_px lights NOTHING;
only "detected" is positive. THE POSE GUARD, the two-process honesty
law (CPU and GPU can never coexist — the frames were painted in
ANOTHER session from the PARENT's recorded poses): a fed frame may
light a belief ONLY where THIS run's own ledger says its agent stood
at that frame's pose (TOL_POSE_M 1e-3; MEASURED max 0.0003 m on the
real arm); a diverged frame -> LIVE_SEAM_STALE_EVIDENCE: the dir is
written, marked FAILED in its own scenario.json stamp, and its GPU
capture plan is REFUSED — the GPU never paints a fiction, and the
loop never reads yesterday's eyes. live_seam also REFUSES to attach
isaac eyes to a brain that has no isaac-eye law (the UAV's eye stays
the headless algebra this milestone — DEFINED, not built; no
half-closed loops). (d) THE MANIFEST OVERLAY (isaac/manifest.py
live_eye_t; None = the SHIPPED plan, byte-identical): when the live
run's shove (world_edit) lands BEFORE the fed belief, the
[edit..saw) zone rides as RESOLVE-WITNESS resolvable samples (pixels
from the LIVE pose painting the sim's reaction before the belief
lights) and the evidence controls move strictly BEFORE the edit —
pre-shove blindness DEMANDED in pixels, never assumed. MANIFEST
13->15, and the FOUR pinned manifests REBUILD digest-equal at 22
captures each: the shipped evidence plans provably untouched. (e)
THE FIRST LOOP, MEASURED (out/x1_adaptive_live_d0, latency 0): 11
isaac rows derived from the pinned parent's REAL PNG bytes (5
detected / 6 not_detected; a feed row's frame_sha256 == the sha of
the actual PNG bytes); pose guard max 0.0003 m; the fed eye lights
saw:crash_w AT 245.0 from crash_w_t00245.00.png (blob 145 px >= rig
floor 2, sha 97139238…) — the contact REPORT the SAME act (m000138,
87 B billed by the comms law, delivered to the uav +0.4 s MEASURED,
forwarded m000140); the 40 s dwell rides the PIXEL LOCK (five
credited-window frames) -> confirmed:crash_w@285.0 -> confirm REPORT
m000158 -> uav m000159 -> c2 accept:crash_w@290 CITES m000159 ->
goal_met@290; and the sim's own reaction the pixels witness:
world_edit@245 (4 boxes removed) sits between a BLIND control frame
at 243.0 and a POSITIVE credited frame at 245.0 — the very pixels
stage A certified, now CAUSING a decision. ALL FIVE check.py gates
score the live dir UNCHANGED (DETERMINISM replays it from its own
scenario.json alone — the feed is scenario DATA), and d0
re-digests the pinned adaptive hash cf50e65936ef… BYTE-EXACTLY: a
MEASUREMENT that pixel witness and law agreed at EVERY act (88/88,
entry 22), NOT a replay mechanism — every row was decided at run
time. (f) THE REACTIVITY CONTROLS — what makes it closed-loop, not
scripted (the author's don't-precompute law, three of them):
feed-OFF on the SAME eyes -> ZERO local_distinction rows for the fed
agent though the geometry is CLEAR (the isaac observation is
LOAD-BEARING, not decor); latency +10 (out/x1_adaptive_live_d10)
shifts the ENTIRE fed chain EXACTLY +10 (saw 245->255, contact
245->255, confirm 285->295) while the UN-FED legs (uav sight@246 by
its own law, its dwell, the authority seats) do NOT move; a FORGED
positive pasted onto the REAL blind control frame 195.42 -> belief
@196.0, confirm@236.0, and the SHIPPED CONFIRM_LAW REFUSES it (41
grid samples in [196,236] do not resolve crash_w — the pre-shove
pile really occludes the site): pixels cannot lie about GEOMETRY;
and double live runs are byte-identical across all ten artifacts.
(g) THE HONEST LIMIT, measured at +10: the goal STAYS 290 — by the
UAV's OWN un-fed chain (c2's accept now cites m000158, uav's own
confirm) — while the isaac-fed rover chain lands at 295, AFTER the
mission ends, relayed to nobody's use. For this mission at this
latency the fed leg is load-bearing for the ROVER's whole belief
chain, NOT for the goal — because the second camera agent's eye is
still headless. That IS the author's named next experiment (isaac
eyes on BOTH camera agents + comms failures + the 40 s camera
confirmation): feed the uav's eyes or SEVER its leg and the goal
becomes isaac-load-bearing. DEFINED, not built. (h) THE AUDITOR FIX
the d10 run FORCED (src/check.py check_comms_audit): per-flow mids
COLLIDE at a shared recipient as a SHIPPED ledger fact (the pinned
adaptive carries 6 today — m000010 is c2's ORDER to uav AND
rover_a's HELLO to c2); the audit's last-write-wins map made a
LEGITIMATE cite look un-landed (m000158 delivered 286.4, cited at
290.0, a late rover_b HELLO that ALSO numbered m000158 arrived at
290.3 and overwrote the row the cite rode). THE AUDIT WAS WRONG, NOT
THE WORLD (the entry-21 law: fix the auditor, never the witness) —
it now reads the EARLIEST landing; both teeth RE-PINNED (a late
collision must NOT un-land a genuine cite; a cite moved before its
ONLY landing still FAILS). CHECK 13->15; NO digest moves (the comms
rows are untouched — only how the auditor reads them). (i) THE
ARTIFACTS + pins: each live dir carries the six ledgers + notes (the
rover.isaac_pixel_sight note names frame sha + blob + capture/arrive
times BESIDE the belief — provenance beside the act; notes never
move a digest, entry 14's law re-pinned on isaac rows) +
isaac/live_feeds.jsonl (the O->D trail: every feed row + the act
that consumed it + the decision it lit + the report/relay/mission/
world_edit rows it caused) + scenario.json's live_seam stamp (parent
+ parent manifest digest + latency + eyes + SELF-DECLARED forgeries
+ the pose-guard verdict). isaac/offline_batch.json gains TWO live
entries, the shipped four UNTOUCHED: d0's capture plan is
BYTE-IDENTICAL to adaptive's (ZERO new frames — the guard proves the
run never diverged), d10's names ONE frame the shipped batch NEVER
demanded — rover_b/crash_w_t00295.00.png, the post-decision witness
— plus the resolvable response witness at t=245. experiment_package
on a live dir exits 1 PRE-render (demanded frames missing) — honest
by design, and its isaac block prints UNKNOWN + the exact derive
command; batch_check's scope line updated (interactive isaac LANDED;
what THAT track validates stays geometry, never policy). NO CLI
bypass exists for forged/feed-off cells (test hooks only; forged
dirs self-label). (j) gates/tests ALL re-measured TODAY:
LIVE_SEAM_CHECK_OK 16 NEW; AGENT 38->44, MANIFEST 13->15, CHECK
13->15; UNCHANGED — ISAAC_DETECTIONS 17, PIXEL_AUDIT 14,
OFFLINE_BATCH 9, BATCH_CHECK 7 (+ its scope line current), LAW_CHECK
8, WORLD 17, COMMS 11, ROLLOUT 19, CAPABILITY 11, UAV 44, C2 23,
AUTHORITY 26, RUN_MISSION 44, OBSERVE 21, REPLAY_LAW 30,
VISUAL_PLAYBACK 45, ENCODE_CHECK 9, UI_COMPAT 20, STREAM_COMPAT 16,
VIEW_GFX 10 (venv, strata-UP-safe), RUN_CHARTS_OK; pytest 197->203:
tests/test_live_seam.py NEW (6 on the REAL arm — d0 digest equality
+ the whole cited chain + the EXACT PNG-byte sha + plan==parent
plan; d10 exact +10 + the goal-race contrast + the earliest-landing
cite; feed-off blindness; the forged positive DYING at CONFIRM_LAW
on the real occluded geometry; the live plans pinned + the NEW
witness frame named), skipping CLEANLY where the gitignored out/
frames are not local; the SAME three ffmpeg-under--I encode probes
skip as before. NO scenario touched — SCENARIOS.md carries NO
change (a live dir is a stamped DATA-variant of the pinned run's OWN
saved scenario, not a new scenario); no Ollama/LLM/RL/moving
targets; NO pinned digest rebaselined (d0's byte-equality is a
MEASUREMENT, never a re-pin); no Isaac launched from chat, Strata
untouched throughout. lesson (the guard series gains its TENTH
rhyme — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the CALLBACK,
19 the TRANSFORM, 20 the LABEL, 21 the PLACE, 22 the WITNESS,
23 the OUTPUT, 24 the LOOP): a witness you never FEED proves
nothing — stage A's 88/88 was a MIRROR until a belief could light
ONLY because a pixel said so; closed-loop is not a claim, it is
THREE controls: blind without the feed, shifted by the latency, and
REFUSED by the geometry the day the pixel lies.

## the one-line state

the sim is REAL and the loop is now CLOSED: rule brains under real
comms/authority/energy laws, six-ledger determinism with the pinned
digests (s1 f9c1cde0…, s2 056dce25…, s4 8d73528f…, x1 centralized
2d091e69…, delegated 87173d8e…, adaptive cf50e659…); the isaac
evidence bridge VALIDATED (batch_check 88/88, stage A's witness
ISAAC_DETECTIONS 22/22 per arm) and now FEEDING an agent LIVE
(entry 24, CPU-green: out/x1_adaptive_live_d0 re-digests the pinned
arm byte-exactly while feed-off/+10s/forged controls PROVE the loop
is reactive). THE GPU OWES: (1) the stage-B window — render the two
pinned live capture plans, then isaac_observations + package on
both (RUN.md's live_seam menu carries the EXACT procedure; d10's
t=295 frame is the follow-up witness that the sim responded to a
decision the pixels caused); (2) the stage-A viewer checklist
window, still a formality the author assumed passes when the viewer
was frozen (entry 23). The viewer itself is FROZEN by the author's
law — the next RESEARCH move is stage B's second experiment: isaac
eyes on BOTH camera agents + comms failures + the 40 s camera
confirmation (defined in DESIGN §12.6 STAGE-B STATUS / §12.8, not
built).

## HEAD

this commit (entry 24) sits on: 49b0218 (entry 23, the video
encoder + the four viewer fixes; the visualization track CLOSED at
the author's law), 2eb8d73 (entry 22, stage A opened, 88/88
independent witnesses), 520b8fc (docs honesty), f52e4a4 (entry 21,
the auditor POSITION law, the pixel audit genuinely GREEN), 8a13a14
(entry 20, the research card + event law + packages). Six docs
updated in their lifecycle this step: DESIGN (entry 24 + the §12.6
STAGE-B STATUS + §12.4 + §12.8 stages 1-2), RUN.md (head counts +
the LIVE_SEAM_CHECK_OK menu entry carrying the exact STAGE-B GPU
procedure + AGENT 44 / MANIFEST 15 / CHECK 15 / battery 203),
README (status rollups + the entry-24 paragraph + the folder map),
NEXT_SESSION (journal, newest first), PROGRESS (this file),
SCENARIOS UNCHANGED (no scenario was touched).

## what the visual mode IS (one paragraph — so no future session
re-asks it)

isaac/visual.sh + isaac/visual_playback.py replay a RECORDED run's
law-world as a visible, pausable, inspectable, recordable window;
the HUD shouts PLAYBACK on every frame; it makes NO claims and gates
NOTHING. The M card and the replay law fetch EVERY field through
replay_law -> observe (the window is a painter, never an author of
HUD facts); missing facts print UNKNOWN WITH A REASON. Entry 23
closed the track: the recordings now encode to H.264 CPU-side with a
frame->sim-time sidecar that MEASURES uneven spacing; event shots
fire once per crossing batch from the event agent's own eye cam.
Entry 24 adds NOTHING to the window: the viewer is frozen by the
author's law; stage B lives in the ledgers and the isaac bridge.

## the replay law's hard parts (the real bugs the REAL traces
taught — do not re-learn them)

the sidecar rows, not wall-clock, are the time law (pause/scrub:
caption t vs HUD t pinned); a seek must REFUSE to claim monotonic
sim time; key_event sidecar rows ride {**e, "kind": "key_event",
"event_kind": e["kind"]} — the merge ORDER is the label (entry 20's
{"kind":…, **e} let each event's own kind OVERWRITE it for four
sessions under a GREEN text pin: a pin that reads SOURCE cannot see
the RUNTIME fact — only the WRITTEN file testifies); the encoder
filters event STILLS out of the video track; a recording dir's meta
names which lighting it rode (raw = evidence; --present-light is a
labeled presentation aid). For stage B the mirror laws: the feed
rows' t_arrive (not the wall clock) drives the belief clock; the
pose guard's tolerance is rounding-noise-wide and physics-narrow
(1e-3 m; a 2.5 m/s rover crosses a millimetre in 0.4 ms); and the
live dir's isaac_manifest.json is a capture REQUEST for the next GPU
window, never a claim that frames exist.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

python3 -I isaac/live_seam.py                     -> LIVE_SEAM_CHECK_OK (16 items, NEW)
python3 -I isaac/live_seam.py out/x1_adaptive_base_20261122_134046 --latency 0
  -> LIVE_SEAM_OK: 11 isaac rows fed, pose guard 0.0003 m, five
     gates green, digest cf50e65936ef… == the PINNED adaptive arm
     (byte-exact), chain printed end-to-end with frame shas +
     measured +0.4 s latencies; double run BYTE-IDENTICAL
python3 -I isaac/live_seam.py out/x1_adaptive_base_20261122_134046 --latency 10
  -> LIVE_SEAM_OK: fed chain EXACTLY +10 (saw 255, confirm 295),
     digest ff6581db113b… (only the fed chain moved), goal 290 by
     the uav's own chain — all five gates green AFTER the auditor
     fix below; double run BYTE-IDENTICAL
forge probe (test hook) on the real arm: belief@196.0 +
  confirm@236.0 -> CONFIRM_LAW_FAILED (41 occluded grid samples) —
  the shipped geometry gate REFUSES the lying pixel
python3 -I isaac/manifest.py                      -> ISAAC_MANIFEST_CHECK_OK (15 items; 13->15)
rebuild-in-memory of the FOUR pinned manifests -> digest-equal to
  isaac/offline_batch.json pins, 22 captures each (shipped plans
  provably untouched by live_eye_t)
python3 -I isaac/live_seam.py (gate) + src/check.py -> CHECK_CHECK_OK (15 checks;
  13->15: the collision-aware COMMS_AUDIT teeth, both directions)
python3 -I src/check.py out/x1_adaptive_live_d0 / _d10 -> all five
  gates green on both live dirs
python3 -I isaac/batch_check.py latest            -> BATCH_CHECK OK (live dirs, frameless, do not disturb the 193341 comparison)
python3 -I tools/experiment_package.py out/x1_adaptive_live_d0 -> exit 1 PRE-render, naming the demanded frames (honest; UNKNOWN isaac block + the exact derive command; the isaac manifest digest 9fc08928… == the pinned adaptive plan)
gates re-run UNCHANGED: WORLD 17 / COMMS 11 / ROLLOUT 19 /
  CAPABILITY 11 / AGENT 44 (the six isaac-eye cells NEW) / UAV 44 /
  C2 23 / AUTHORITY 26 / RUN_MISSION 44 / OBSERVE 21 / ISAAC_
  DETECTIONS 17 / PIXEL_AUDIT 14 / OFFLINE_BATCH 9 / BATCH_CHECK 7 /
  LAW_CHECK 8 / REPLAY_LAW 30 / VISUAL_PLAYBACK 45 / ENCODE_CHECK 9
venv gates, strata UP, no Isaac launched: --ui-check 20,
  --stream-check 16, --gfx-check 10 (the venv python only — pxr)
python3 -I -m pytest tests/ -q                    -> 203 (200 passed, 3 skipped: the SAME ffmpeg-under--I encode probes; tests/test_live_seam.py 6 NEW, all on REAL frames)

## the isaac track (validation + the now-OPEN live seam)

level 1 offline batch: RUN + GREEN (out/isaac_batch_20261123_193341,
4 arms x 22 frames, ENV AGREEMENT, the entry-19 transform fix + the
entry-21 position law both EXECUTED out before their fixes). level
2 visual: RUN + CLOSED by the author's law (entry 23). stage A
(entry 22): isaac_observations derives associated observations from
REAL pixels, five honest verdicts, 88/88 AGREE with the ledgers,
scope line baked into every output (TARGET-PLACED marker visibility
from recorded poses — NOT object detection, NOT classification, NOT
independent discovery). stage B (entry 24, OPENED): the seam is FED —
isaac/live_seam.py + the isaac_eye knob; the first loop measured
(see the top record); the pose guard + the live capture plan make
the two-process law (CPU never runs with GPU) an EXPLICIT part of
the design instead of an excuse. What stage B does NOT claim: the
pixels still see GEOMETRY, not policy; the fed rover never MOVES on
what it saw in this milestone (it was already at the site — the next
experiment makes agents move); the uav eye is not built (live_seam
REFUSES to fake it); and the goal at +10 s latency is NOT yet
isaac-bearing — an HONEST finding, reported as the reason for the
multi-agent next step.

## standing constraints (do not relearn the hard way)

the GPU law: isaac runs are AUTHOR-run, only in a strata-down window
(the three EULA launchers), never from chat; CPU gates never boot
Isaac. determinism religion: six ledgers, zero RNG, digest
independent of import order and PYTHONHASHSEED; live runs are
SEEDED, STAMPED and NEVER REBASELINED against the six shipped
digests. a new brain kind registered ONLY in src (check.py replays
what it scores); an isaac-side consumer must import src, never fork
its laws. every label on a card/pin needs a ROW behind it or says
UNKNOWN with a reason; the WRITTEN artifact is what testifies (pins
that read source text are decor). a scenario change means
SCENARIOS.md + a re-pin conversation with the author — NO silent
scenario edits (this step touched no scenario; live dirs are stamped
variants of a pinned run's own saved scen). the auditor gets fixed
when the AUDIT is wrong, never the witness (entries 19, 21, 24 —
three times now, each MEASURED first). notes/instrument never move a
digest; provenance lives BESIDE the act. energy is billed per SEND,
so a report that rides an isaac sight costs the SAME joules as one
that rides algebra (entry 24 measured it: identical tx Wh). the
isaac eye exists ONLY where a brain has the law — refusing to attach
it elsewhere is scope honesty, not a TODO.

## next queue (the realigned order — design one module BEFORE coding it)

1. THE STAGE-B GPU WINDOW (the author's, exact in RUN.md's
live_seam menu): kill strata -> ./isaac/offline_batch.sh --only
x1_adaptive_live (d0's 22 frames — plan byte-identical to
adaptive's — and d10's 23, whose rover_b/crash_w_t00295.00.png is
the ONE never-painted frame) -> strata back -> CPU:
isaac_observations.py on both live dirs (the SUBSEQUENT observation
in isaac pixels; the d10 witness closes milestone item 9's evidence
loop) -> tools/experiment_package.py on both (exit 0 only after the
render). Optionally fold in the stage-A checklist window (with the
encode step) in the SAME strata-down session.
2. STAGE B's SECOND EXPERIMENT (the author's named one): isaac eyes
on BOTH camera agents (the uav's isaac eye law — define before
coding; live_seam already refuses to fake it), then the collaborative
discovery/verification cells: comms failures severing the relay leg,
the 40 s camera confirmation under isaac evidence for BOTH agents,
and agents that MOVE on what they saw (which makes the pose guard
bite and the live capture plans diverge for real). At THAT point the
goal becomes isaac-load-bearing and the d10-style race becomes a
measured variable, not an accident.
3. The old queue stays as DESIGN §12.8 says: comms-cell sweeps,
the §12.7 handoff CHOICE, replanning as a measured variant — each
behind its own gate, nothing built ahead of a question.

## the next command to give you

CPU-side, nothing waits on me except the GPU window above. If you
want the evidence loop CLOSED before the next experiment, run the
stage-B GPU window (RUN.md's live_seam entry, steps 0-5, one
strata-down session + two CPU commands after) and paste the two
isaac_observations verdict lines + the package exits back. If you
want to go straight to the next research question instead, say the
word and the design step first (no code before it): the isaac eye
law for the UAV — where its belief/dwell reads pixel verdicts like
the Rover's, what its own capture plan looks like when it MOVES
toward what it saw, and which cell makes c2's goal isaac-bearing
(feed both eyes; cut the uav leg; the 40 s confirmation on isaac
evidence for both). Then implement behind the same controls that
made entry 24 honest: feed-off, latency shifts, forged pixels,
pose guard, pinned digests never rebaselined.
