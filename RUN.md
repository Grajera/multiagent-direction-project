# RUN.md — every way to run this project

started **2026-11-09** at scaffold time. rule inherited from the
baseline: whenever we add, remove or rename a way to run something,
this file gets edited in the SAME commit — the menu the code must keep
honest.

## honest status right now

**the brains run, the whole mini-hierarchy replays byte-identical, and
s2's WRECK proves a robot can MOVE the world and the confirm law
survives it honestly.** `src/world.py` (real terrain + 778
radio-cutting AABBs + the baseline camera law), `src/comms.py`
(links/latency/bitrate/store-and-forward/faults/partitions/fix-age +
ledger), `src/rollout.py` (fixed tick order, tempo clocks, capped
honest energy, decision ledger + audit, the push_debris WORK HOOK —
the edit lands in world_edits.jsonl BEFORE the world changes —
.jsonl writers, double-run digest), and the brains: `src/agent.py`
(tier-3 rover: ROE ladder 0/1/2, own-pixels law, the 40 s Dwell, and
the SENSOR-PLANE law — a rover drives ON its camera plane, the mast
never sinks to marker center), `src/uav.py` (relay law, fresh-HELLO-
fix dispatch law, fleet eye + aerial dwell, and work_ok RIDES the
TASK: the UAV relays tier-1 permission, inventing neither site nor
authority) and `src/c2.py` (one order ever; beliefs stamped at SEND
time; the confirm accept; tier-1 work authorisation: the ORDER names
target_site), and `src/run_mission.py` — the REAL yaml loader:
`scenarios/*.yaml` now drive missions end-to-end (radio/confirm/
authority mapping; the WRECK LAWS — footprint must contain the
marker, a REAL AABB must overlap its xy, rover_only_lock re-VERIFIED
twice (strict every-altitude blind + the exact spawn plane), and the
SHOVELED-PLANE law — an armed shovel's spawn plane must clear the
marker or the loader refuses a blind-shovel fiction;
NotImplementedError for unimplemented knobs; out-dir dumps + printed
summary). an out dir is now SELF-CONTAINED evidence: 6 .jsonl ledgers
(+ world_edits.jsonl) + scenario.json, and `src/check.py` scores the
five gates (DETERMINISM / COMMS_AUDIT / AUTHORITY / CONFIRM_LAW /
ENERGY) from that dir ALONE — CONFIRM_LAW first PAIRS every
world_edits row with the same-t work_done decision that caused it
("shoves are decided actions, not spontaneous physics"), then
REPLAYS the edits so post-push confirm windows are re-detected on the
OPENED world. it has caught real bugs, not toys: comms iterated a
frozenset link diff (ledger ORDER hence digest depended on
PYTHONHASHSEED — test_digest_survives_different_python_hash_seeds
pins it), and s2's FIRST rover_b spawn sat 12.8 m UNDER its marker —
a buried camera whose shove would have reopened NOTHING; the
both-eyes test caught the fiction, the loader refuses it by name now.
digest() hashes SIX ledgers (positions, energy, decisions, shutdowns,
comms, world_edits) — so the canonical digests MOVED when the schema
grew, not the behavior: s1_hier_control is f9c1cde0… and s2_confirm40
056dce25… (captured twice in fresh processes; the old a75cc32a was
the 4-ledger-era truth — superseded exactly as 77c0a327 was, don't
chase it; BOTH survived the 2026-11-20 authority.py change, the
same-evening brains-execute-the-map change AND the same-day
capability-delegation change AND the 2026-11-21 discovery-law change
— re-run after each, all twelve ledger files diffed BYTE-IDENTICAL
against the pre-change captures (the 20261121_004640/004642 fresh
runs diff CLEAN against the 20261120_170526/_170528 captures, whole
dirs, scenario.json included), the
only scenario.json deltas being the digest-invisible
`authority_policy` / `authority_grants` keys). all nine law layers
pass their self-checks (items counted from the printed ok lines:
world 17, comms 11, rollout 19, capability 11, agent 44 (the
isaac-eye cells, entry 24), uav 51 (relay provenance + the
two-source stall pin, entry 26),
c2 27 (confirm_required + the multi-reporter accept, entry 26),
authority 26, run_mission 45 (the `confirm.need:
two_agents` translation loads INSTEAD of refusing, entry 26)),
check.py passes its own
(CHECK_CHECK_OK, 19 checks: clean s1 + clean s2 + planted-world
replay + 16 tamper catches (planted-box replay pin, entry 30 — the
auditor could not rebuild world.boxes) — the collision-aware
COMMS_AUDIT teeth, entry 24, plus
the two-source pairing + `relayed_from`-without-the-knob forgery
catches, entry 26),
`isaac/` now bridges out dirs to Isaac — `isaac/manifest.py` (claims
-> evidence-frame CAPTURES + the 778 occluder boxes with their real
obs_names) and `isaac/pixel_audit.py` (pixels vs ledger, independent
law mirror) are CPU gates already run against the REAL s1/s2 out dirs
(s2: 22 captures); `isaac/render_playback.py` + `isaac/run.sh` are
AUTHOR-run machinery and HAVE RUN — four strata-down sessions on
2026-11-20, four renderer traps fixed — and the PINNED offline
batch HAS RUN (author sessions; batch summaries 2026-11-22 15:06
all_clean + 2026-11-23 02:34/02:35, 22 frames per arm on disk).
Its FIRST-EVER audit (batch_check latest, 2026-11-23,
out/isaac_batch_20261123_161133; re-ran clean, identical numbers):
render 4/4 (22/22 frames, rc 0, 19.7-28.3 s), ENV AGREEMENT true,
cross-arm max blob diff 21 px — but ALL FOUR pixel audits FAIL:
s2 11/22, centralized 11/22, delegated 8/22, adaptive 9/22, and
EVERY failure is a PRE-SHOVE control showing the marker where the
law demands occlusion, while EVERY post-clear (resolvable) capture
PASSES. the cause was found by EXECUTION (entry 19): law_world's
occluder cubes listed ops [Scale, Translate], and pxr applies the
LAST-listed op FIRST — every law cube landed at center×size, ~10x
off-map, so the swap hid the meshes but occluded NOTHING. fixed
([Translate, Scale]) + an EXECUTED --law-check guard (venv pxr,
in-memory stage, LAW_CHECK_OK 8, red-verified by re-injecting the
bug). the RE-RENDER on the FIXED law RAN (author session,
out/isaac_batch_20261123_193341: render 4/4, 22/22 frames each,
ENV AGREEMENT true) — and its FIRST audit still failed 0/4 (26 of
88, all pre-clear "markers"). THE SECOND CAUSE, measured out
before any edit (entry 21): NOTHING physical disagreed — occluder
bounds verify 778/778 on the REAL manifest, every failing ray
slab-hits pile boxes, the frame CENTER (aim_at == marker, verified
88/88, so the marker projects to the principal point) shows grey
law cube or terrain, and the "blobs" are the map's OWN rust rocks
(RGB ~(150,95,50)/(210,136,123), NOT occluder AABBs, so the swap
leaves them) passing the chroma mask FAR off center. the fix is a
POSITION law in pixel_audit.py (only a component whose bbox
overlaps the ±2 px principal-point window counts; the aim premise
FAILS LOUDLY if it ever moves; thresholds/min_px/geometry/
scenario UNTOUCHED) + batch_check's cross-arm probe gating on
VERDICT agreement, not byte-equal blob px (two render sessions of
one scene jitter ≤3 px at the AA boundary, measured). THE VERDICT
NOW: batch_check latest on the 193341 frames = PIXEL_AUDIT_OK
22/22 in EVERY arm (88/88 agree), ZERO verdict flips,
BATCH_CHECK OK — the §12.6 stage-A readiness gate is SATISFIED —
and per the 2026-11-20 realignment this is a VALIDATION track, NOT
a research blocker (DESIGN §12.4). STAGE A IS NOW OPENED
(entry 22, 2026-11-23): isaac/isaac_observations.py derives
OBSERVATIONS from those REAL pixels (verdict from pixels ONLY,
five honest categories, every row associated with agent/site/t/
pose/frame+sha256) and COMPARES them with the recorded saw/
confirmed/REPORT rows: ISAAC_DETECTIONS_OK 22/22 in EVERY arm
(88/88 AGREE, 0 below-min_px, 0 unavailable), first positive ==
sim saw for both camera agents, every sim flip inside the
pixel-supported bracket, 10 unrouted REPORT-shaped candidates per
arm costed at the live comms byte law; the six ledgers stay
byte-frozen (new evidence lives only under isaac/); the SCOPE
honesty line rides every output — this is target-PLACED marker
visibility from recorded poses, NOT object detection or
independent discovery. what the GPU still owes stage A: ONE live
window for the M-card/recording CHECKLIST (the gates menu's two-
mode block names it exactly).
and the 242-test pytest battery is green, all CPU-only (five encode/
presentation probes skip under python3 -I where no ffmpeg resolves).
SINCE 2026-11-24 (entry 24) STAGE B IS OPENED — the isaac pixels are
an agent's LIVE EYES: `isaac/live_seam.py` feeds the stage-A witness
rows (derived from the PARENT dir's REAL PNG bytes; the claim never
enters the verdict) into a Rover's eyes via the inert
isaac_eye/isaac_feed knobs in `src/agent.py`, at t_arrive = t_capture
+ scenario-declared isaac_sensor_latency_s (SIM seconds — the wall
clock never enters the loop), behind a POSE GUARD that refuses a
frame this run never stood at. The first closed loop MEASURED on the
adaptive arm (out/x1_adaptive_live_d0): pixel@245 -> saw@245 ->
contact REPORT the same act -> uav relay -> 40 s pixel dwell ->
confirm@285 -> c2 accept@290 CITES that report -> goal@290, five
gates green, digest byte-equal to the pinned cf50e65936ef…; and the
reactivity CONTROLS that make it closed-loop, not scripted: feed-off
blinds the fed agent (zero belief rows, geometry clear), +10 s
shifts the whole fed chain exactly +10 (d10: saw 255, confirm 295 —
goal stays 290 by the uav's OWN un-fed chain: honest, the fed leg is
rover-load-bearing, not yet goal-load-bearing), and a forged
positive on a genuinely blind frame DIES at the shipped CONFIRM_LAW.
SINCE 2026-11-25 (entry 26) STAGE B RUNS ITS FIRST EXPERIMENT CELLS:
the UAV grew its own isaac eye (same law as the rover — with the
eye ON its saw loop AND its 40 s dwell read the PIXEL state, never
the LOS algebra, and an eye ON with an empty feed is BLIND where
geometry is clear), and `isaac/live_seam.py` grew the CELL knobs —
`--eyes a,b`, `--blind` (per-agent feed-off control), `--delay
AGENT=SEC` (per-eye SIM booking), `--fault {json}` (appends
scenario-declared GROUND-TRUTH comms faults), `--verify N` (arms c2
`confirm_required=N` + `relay_provenance` on every uav; the 40 s
law UNTOUCHED) — and each cell stamps its RESEARCH BLOCK
(question/hypothesis/IV/controlled/measures/expected failures) from
its `isaac/offline_batch.json` entry into scenario.json, so
entry 25's cards/index/package fill AUTOMATICALLY. EIGHT cells ran
on the pinned adaptive arm (live dirs `x1_adaptive_live_cam2_*` +
`_v2_*`, digests + capture plans + research blocks PINNED in
offline_batch.json; parent + shipped four + d0/d10 UNTOUCHED):
cam2_d0 (both eyes fed, Δ=0) re-digests cf50e65936ef… BYTE-EXACTLY
(pose guard 0.0005 m over 22 frames); blind_r/blind_u each close at
290 on the SURVIVING eye while the blind agent posts ZERO belief
rows; blind_both NEVER ends (eyes dark, bodies tasked, the world
edit still fires — the pixels are LOAD-BEARING); v2_d0's single
accept2 cites BOTH landed reporters (the relayed rover confirm
counted via `relayed_from` — without the knob the relay name
COLLIDES and the count stalls, measured in uav.py's gate);
v2_blind_r — the headline — NEVER ends: the two-source POLICY
converts one blind sensor into mission failure on the SAME world
that closed at 290; v2_delay_u shifts the uav chain +10 and the
goal 290->300 (rover chain unmoved); v2_cut's uplink_cut [284,300)
lands both confirms at 300.30 (+14.3 s measured) and the goal at
310. New laws default OFF — every shipped digest byte-identical
(UAV 44->51, C2 23->27, CHECK 15->18 pairing teeth + 3 forgeries,
RUN_MISSION 44->45 translating `confirm.need: two_agents`,
LIVE_SEAM 16->29, PRESENTATION 8->10 engine/research lines,
VISUAL_PLAYBACK 47->48); the engine label `Rule-Based Baseline`
now rides EVERY artifact (cards, HUD, index column, meta.json,
package/experiment_meta.json). These are CPU-seeded runs consuming
RENDERED evidence — decision chain live, perception replayed; the
fully-online form stays behind isaacsim's EULA. The GPU owes the
render of TEN live capture plans (d0, d10 + the eight cells), then
isaac_observations + package on them — the exact procedure is the
gate menu's STAGE-B block below. SINCE
2026-11-24 (entry 23) the recording IS a research VIDEO:
isaac/encode_video.py — CPU-side H.264 mp4 + frame->sim-time
sidecar (MEASURED non-constant dt; pause holds and seek steps
NAMED, never smoothed; MP4 chapters embedded ONLY when the rows
are monotonic); event screenshots fire ONE per crossing batch from
the EVENT AGENT'S own eye cam (twins share the picture, each keeps
its ledger row; names carry agent + camera + sim t + event); the
burned caption is legible (DejaVu-Bold sized to the frame and
WRAPPED — the 108-char PLAYBACK line can no longer clip); the M
card SECTIONED into the author's field list; frame rows ride BOTH
clocks (sim t + wall); meta.json names the stage lighting (raw by
default; --present-light is a labeled viewer aid, measured-first:
even the pinned evidence blind controls sit at luma 4.2-13.5 —
dark shadowed POVs are the WORLD, not an exposure bug) and prints
the exact encode command; the package REFERENCES and hashes the
mp4; and entry 20's sidecar key_event rows were UNLABELED (the
{"kind": "key_event", **e} merge let each event's own kind
OVERWRITE the label — the text pin was green while the runtime
fact was false) — fixed, and the encoder reads both shapes off the
20261123 dirs honestly. SINCE 2026-11-24 (entry 25) that video
ANSWERS what it tests: isaac/presentation.py (ONE text law module,
gate PRESENTATION_CHECK_OK) feeds the encoder's --present (title
card: scenario/agents/mission/authority/comms/success from
scenario.json + the batch manifest — research question and
hypothesis UNKNOWN + the SCENARIOS.md pointer, because the pinned
scenario schema has NO question field to cite; closing card:
outcome, per-agent energy/data, world-fingerprint baselines, the
RL/LLM model block honestly UNKNOWN for rule-based arms; callout
chapter titles) -> cards/ + video_presented.mp4 as ADDED files,
raw video.mp4 byte-identical; the sidecar gains video_t_presented
= (lead_in+idx)/fps so ONE map serves BOTH copies; every event
still burns a bottom RECORDED-text callout band (camera center
clear); and every package writes evidence_index.md — each moment
as (ledger sim t, video t, screenshot, agent, camera, event,
RECORDED caption, ledger pointer) — slides selected from the index,
never from frame review; raw isaac frames stay OUT of the index
(pinned by isaac_manifest.json). SINCE 2026-11-23 (entry 20) every run gains a PACKAGE layer —
tools/experiment_package.py (events index + human summary + hashed
inventory + multi-run compare with WORLD fingerprints; the five
gates RE-RUN live, a forged ledger exits 1) and viz/run_charts.py
(RUN_CHARTS_OK, the dataviz-validated trio, charts ONLY where rows
support them) — and the viewer gained M RESEARCH MODE + automatic
event SCREENSHOTS (the same key_events law feeds card, shots and
package). SINCE 2026-11-22 CLOSE that owed run IS a pinned offline
batch:
`./isaac/offline_batch.sh` (one command, no Claude, no local model)
renders the dirs pinned in `isaac/offline_batch.json` — digests
frozen CPU-side, preflight REFUSES drift, failures/timeouts/
incomplete runs RECORDED and the batch survives them — and
`python3 -I isaac/batch_check.py latest` afterwards checks render
status + pixel audit per dir + the x1 ENV-AGREEMENT proof + the
known py-vs-isaac differences. the first pinned batch = s2 (the
trap-4 re-render) + the three x1 arms (22 captures each); it HAS
RUN on the FIXED law (out/isaac_batch_20261123_193341) and its
audit is now GREEN 4/4 (entry 21 completed the second diagnosis —
see the head status above; a CONFIRMATION re-render of one arm,
if the author wants it, is `./isaac/offline_batch.sh
--only x1_delegated`, strata down) (levels:
1 Python sim tests = pytest,
always CPU; 2 isaac PLAYBACK+validation = this batch, and since the
SAME DAY also a VISIBLE window — `./isaac/visual.sh out/<dir>`:
watch/scrub/inspect/record the replayed mission, TWO model-free
execution modes (headless batch for validation, visual for
watching) — the window makes NO claims and its HUD shouts PLAYBACK
on every frame; and since the author reaches this box over SSH and
can NEVER see a window, `--stream` WebRTC-SERVES that same picture
(the NVIDIA Isaac Sim Streaming Client connects; the ext that owns
the framebuffer capture is ENABLED, not rebuilt — HUD + cams +
every key ride it, and it starts PAUSED until a client connects);
3 INTERACTIVE
isaac — NOT built, don't confuse it with 2). s1 on the REAL
map: 720 s mission, ~2 s wall, goal_met at t=60, audit clean. s2:
400 s — NO eye resolves crash_w while the pile stands (verified twice
at load); rover_b drives 178.7 m and shoves 4 boxes for 40 s (ONE
world edit, paired); the shovel re-detects AT the edit instant
t125.0 and the UAV at its very NEXT 2 s poll t126.0 (the honest
tempo grid, no shared clock), each holds its OWN 40 s lock (confirms
t165.0 / t166.0), c2 accepts the FIRST to land. `src/authority.py`
LANDED 2026-11-20 (DESIGN §12.5 step 1) and the brains EXECUTE the
map THE SAME EVENING (step 2): WHO may decide WHAT is DATA —
control/delegated/centralized named policies + adaptive time-window
grants over the same six decision classes — and every decision site
in c2/uav/agent asks its scenario's map (rollout's ctx.holds) before
it acts: on a twin stage the TASK moves uav→c2 under centralized
while BOTH arms finish the mission, an adaptive grant window moves
the issuer mid-run at runtime, and the rover REFUSES a work_ok flag
whose issuer the map unseats; on the SHIPPED s2 radios the
centralized arm LOADS, RUNS and honest-STALLS (c2 r_m 1500 can
never link the 250 m rovers — measured in the gate, not dodged).
STEP 3 LANDED THE SAME DAY (DESIGN §12.5): capability-based
DELEGATION is BEHAVIOR — `src/capability.py` DERIVES each robot's
capset from its existing work/work_action declarations (a simple
registry, no discovery service, no new config key), BOTH tasking
tiers pick THROUGH it — on a twin whose site is tagged
task_cap=push_debris a NEARER HELLOed rover declaring nothing is
SKIPPED (selection is capability, not proximity) — the executor
JUDGES a capped TASK and answers over the existing ANSWER kind
(yes, or no + why: no_cap / unarmed / busy), an honest NO makes
the requester BAN and RETRY (the far ARMED hand gets the TASK),
and no eligible hand — nobody declared, or the capable hand out of
radio reach — means the site WAITS: one none_eligible row, zero
TASKs, no doomed order invented. capability and authority stay
different questions IN ONE TRACE: rover_b ACCEPTS a capped TASK
and REFUSES the shove when a grant window unseats its issuer at
the park instant (test_capability_is_not_authority). cap-free
sites — every shipped s1/s2 site — keep the shipped nearest-first
law VERBATIM; digests re-pinned unchanged. the comms law holds
BY CONSTRUCTION (no Policy method even accepts comms state);
may_delegate answers the PERMISSION half of delegation and never
an executor. the flat
yaml maps s1/s2 shipped are the default ("control"), the arms are
CONFIGS — s2 under `policy: delegated` re-runs BYTE-IDENTICAL to
056dce25…, proven in the run_mission gate and pytest.
STEP 4 LANDED 2026-11-21 (the SCENARIOS s4 queue item, DESIGN §12.5
entry 5): DISCOVERY RESPONSE is BEHAVIOR —
`scenarios/s4_adhoc_tasking.yaml` RUNS on the REAL map (digest
8d73528fa79d…, double-run identical): rover_a is 210.7 m from a
crash OUTSIDE any assigned area and SEES it (px 2.09, LOS clear),
while the UAV is blind from home BY PINHOLE (px 1.93) and c2 is
LOS-deaf to every rover AND uplink-cut to the UAV until t=110 — so
the discovery reaches the top of the hierarchy ONLY through the UAV,
and only when the cut ENDS. mid-mission the dispatcher GRADES the
fix it would act on (the stale-fix law in uav.py — current /
outdated / insufficient): the freshest HELLO fix is 32 s old,
OUTSIDE max_fix_age_s 30, and with the scenario's stale_task_ok_s 60
the TASK is STALE-FLAGGED (`task:rover_a:crash_y:stale`, stale_s
rides the payload) — never silently fresh; with the knob UNSET the
site WAITS (ONE none_fix row) and tasks FRESH after the next HELLO;
a never-HELLOed hand gets NO invented order (one none_eligible, zero
TASKs); a BUSY hand answers an honest busy NO and the requester bans
+ re-picks the SAME tick (the cites carry the causality). WHO stays
capability-driven: the heard nearer rover_b declares no survey and
is never tasked (step 3's law, riding s4's site). the survey order
asks a LOOK (work_ok False): ZERO world edits, ZERO work joules.
`time_to_first_command` is measured INCLUDING the no-command arms
(command_s None + the wait row naming why). the stale flag is
audited FROM THE DUMPS BOTH directions — every `:stale` row points
at a TASK carrying stale_s inside ITS tasker's own window, every
stale_s-carrying TASK has its row — and a forged `:stale` suffix is
CAUGHT (check gate 10->11, incl. its forge_stale catch). s4's
hello_s/R parameter SWEEP and its gap/enter_gap variant stay
deferred. s1/s2 digests f9c1cde0…/056dce25… stand BYTE-IDENTICAL —
no shipped site carries task_cap or a stale knob, so every new
branch is UNREACHABLE on them. x1 RAN 2026-11-22 (DESIGN §12.5
entry 6) — the FIRST RESEARCH COMPARISON, and it PRINTED NUMBERS:
`scenarios/x1_{centralized,delegated,adaptive}.yaml` are ONE body
byte-identical except the authority: block, carrying the SAME two
faults (uplink_cut [c2,uav] for [10,90); rover_a's radio
node_down at 75). All three arms ran end-to-end on the REAL map,
double-run BYTE-IDENTICAL whole dirs, digests pairwise distinct
(2d091e6918e2 / 87173d8e68a8 / cf50e65936ef): goals t=180
centralized / 290 delegated / 290 adaptive; first command t=20 /
92 / 92. The finding came out of the MAP, not a script: c2's direct
HELLO fix on rover_b (487.8 m, LOS clear) lets CENTRALIZED task the
far-but-reachable hand 70 s BEFORE the cut-starved ORDER reaches
the UAV — and the low-tier arms' nearest-first pick was the
radio-DEAD rover_a (its fix was CURRENT when chosen: comms-
blindness, not a capability mismatch), rescued ONLY by the
ANSWER-timeout law (retry t=112, timed_out t=132, ban + the SAME
step re-picks rover_b); STRIP that knob and the task pends forever,
goal_met None — pinned as a stall, not hidden (pytest twin, same
map). adaptive's predicted mid-drive busy collision NEVER RAN: the
pile that hid the marker ALSO hid the parked rover's radio, so c2's
t=240 TASK landed t=245.6 AFTER the shove reopened the LOS — the
job was already done, ZERO extra joules. The ANSWER timeout
(step-3's pinned loose end) is CLOSED: one knob
`answer_timeout_s`, ONE retry with the IDENTICAL payload and a
fresh mid, then timed_out + BAN + same-tick re-pick — the SAME law
at BOTH tiers (uav.py + c2's mirror), and c2's copy now grades
ITSELF in its gate (c2 20->23: dead-hand twin — HELLO lands, radio
dies t=8, c2's t=10 TASK can never arrive — knob ON gives task 10
/ retry 30 / timed_out 50 + one none_eligible wait + an honest
STALL; knob OFF on the SAME stage pends ONE TASK with zero retry
rows, so the whole branch stays UNREACHABLE for any scenario that
doesn't set the knob — digests stand); check.py scores
retry/timeout rows behind their knob FROM THE DUMPS and CATCHES a
forged task_timed_out row on a knob-free fleet (its 10th tamper
catch; self-check 11->12). `tools/x1_scoreboard.py` prints the
seven x1 metrics FROM THE DUMPS only and re-scores check.py per dir
— all three arms ALL GATES OK; `tools/x1_probe.py` is the geometry
search behind the stage. what is STILL
planned (the 2026-11-20 realignment — DESIGN §12, SCENARIOS.md x1):
x1's sweep is DONE and EXTENDED (entry 14: 3 arms × 4 comms
conditions; 2026-11-23: three PARAMETER AXES — comms interval,
fix freshness, ANSWER timeout — 30 cells, + the three §10 charts,
viz/x1_charts.py), AND the sweep's strongest finding — adaptive's
ONE honest NEVER — has its OWN falsification run (entry 16:
tools/x1_window_falsify.py, one experimental scenario leaf, the
HANDOVER BOUNDARY confirmed as cause — see the falsify entry and
SCENARIOS x1); the other §10 charts (mission map, msg swim-lanes,
link health...) remain unbuilt; s3's own mechanisms
(`--variant vote` etc. still refuse at load: their owners are not
even tiers, and the mesh-vote/auto/comms-HOLD machinery is s3's
work), the delegation LOOSE ENDS (the ANSWER timeout LANDED
2026-11-22; still open: judge never looks at battery headroom, no
rover->rover lateral proposals, no "does this serve the mission"
decision class), s3/s5, s4's own
hello_s/R parameter SWEEP + gap/enter_gap variant (the discovery
LAW RUNS on the real map — the SWEEP never has), the
enter_gap law
(only push_debris is shipped), the rest of §10's charts (x1's own
sweep + charts are BUILT — see the sweep + charts entries below),
and the isaac
render's FINAL verification — CLOSED: the PINNED offline batch
RAN, its audit CAUGHT the trap-4 swap broken (reversed occluder op
order flung all 778 law cubes off-map; fixed + EXECUTED --law-check
guard, entry 19), the fixed-law RE-RENDER RAN (out/
isaac_batch_20261123_193341), and the second round's 0/4 was
measured out as the auditor's own whole-frame law (entry 21) —
batch_check latest is now GREEN 4/4, 88/88 pixel agreement;
video: the ENCODER is built (entry 23, isaac/encode_video.py —
EXECUTED on the on-disk 331-frame session recording: 6.6 MB H.264
+ frame->sim-time sidecar + chapters), and the only render-track
item left is ONE live session recorded end-to-end through goal
then encoded;
the
VISUAL window (isaac/visual.sh) RAN TWICE 2026-11-22: it
booted and painted the RIGHT world (law swap 778/0) both times;
run 1 died on UI API drift (fixed: Label.text;
get_default_app_window + carb.input.subscribe_to_keyboard_events),
run 2 died on the LIFECYCLE (this build's update call returns None;
the loop's truth test broke it on the first frame — fixed:
statement-only update, is_running-only loop, the window STAYS OPEN
at the end, dt clamp, COMPLETE/NOT-COMPLETE exit logging). the
THIRD need was the author's own: SSH means the window can never be
SEEN, so --stream serves it over WebRTC via the livestream stack
THIS wheel ships (the ext owns the capture; nothing rebuilt); the
SSH run — client connect, keys through the stream, PAUSED-until-
connect — proven by the FIRST stream session (the client CONNECTED,
the WIRE held); what that session then exposed was the VIEW — black
rover cams + useless overhead, both OURS, fixed + pinned (own_vis,
action-box overhead, F follow, cones/rings/legend, beacons, amber
pile). the SECOND stream session then CRASHED before connect — at
apply()'s first frame, on OUR OWN transform code: Gf.Quatf axis-
angle is a ctor these installed bindings DO NOT HAVE (the heading
cones just added). Fixed by cone_orient (DEGREES in — the yaw
stream is degrees; explicit Quatf convert, because the orient op
rejects GetQuaternion()'s double quat); every OTHER new transform
probed the same way (clean), and the probe promoted to a GATE:
--gfx-check (9 since then; 10 with entry 23's DomeLight construction)
EXECUTES the installed pxr bindings on an in-memory
stage — no Isaac launch, strata UP — where --ui-check (20) +
--stream-check (16) only read shipped TEXT: declarations were not
enough for OUR calls. pinned by --self-check (29; 34 since entry 20;
45 since entry 23; 47 since entry 25 — the event-still callout
band);
the THIRD stream
session (2026-11-23) RAN THE MISSION END TO END through the client
(the author: connected, cams switched, played THROUGH TO
COMPLETION — the author's RE-LOOK happened, the fixed views were
SEEN). What that session handed back, both answered with EVIDENCE
before code: Q raised AttributeError (this build has NO
SimulationApp.quit() — its own source names close/is_running/
is_exiting; Q now fires the SUPPORTED Kit stop post_quit, fallback
set_should_quit — and --ui-check 16->20 now READS that shutdown law
off the installed stubs BEFORE the next session: the Q lesson was
caught BY a session, unlike 9/10/13 which the guards caught first);
NVST_R_BUSY bursts = NVIDIA's OWN disconnect spam (10.1.2 changelog
downgraded it to info; one client allowed), DOCUMENTED, stack
UNTOUCHED. the FOURTH stream session (2026-11-23) connected and
played, then EVERY keystroke raised `UnboundLocalError: cannot
access local variable 'carb'` at on_key's FIRST line — a pure
COMPILER scoping fact: the Q handler's fallback carried a bare
`import carb.app` INSIDE on_key, which binds `carb` as a LOCAL of
the function, so the KEY_REPEAT check (which runs on every event)
read an unbound local on every keystroke. The guard series was
POWERLESS and honest about it: --self-check (29) / --ui-check (20)
/ --stream-check (16) / --gfx-check (9) were ALL GREEN — text
guards read NVIDIA's names, --gfx-check EXECUTES our pxr calls,
but NOTHING executed the callback ITSELF. Fix = the scoping fix
the author asked for, one line: `import carb.app as _carb_app`
(the `as` form binds ONLY the alias — no shadowing); the fix now
CARRIES its proof: tests/test_visual_keyboard.py (3 NEW tests)
EXTRACTS the shipped on_key via ast — the REAL source, never a
copy — wraps it so the closure names are parameters and v_i/rec_dir
are wrapper locals, and INVOKES the callback with KEY_REPEAT (the
crash line, FIRST), KEY_RELEASE, CHAR, then every bound key (TAB,
I, L, V, C, SPACE, F, ,, ., [, ], -, =, R, Q on BOTH shutdown
paths) with fake isaac modules in sys.modules ONLY — plain python3,
no Kit kernel, no GPU, no Isaac launch. Re-injecting the bare
import makes ALL THREE tests fail with the author's EXACT
UnboundLocalError, VERIFIED live before commit; a fourth test asks
the COMPILER directly (on_key's co_varnames must not hold `carb`;
`carb` must be a co_freevar — the mechanism pin, not the symptom).
The USD timecode-range warning the same session logged: isaac/ +
src/ hold ZERO timeCode references — playback drives the stage by
DIRECT attribute .Set() per frame and never samples or keys the
USD timeline, so the warning touches NOTHING on the current path;
it only earns attention when level 3 (DESIGN §12.6) drives stage
TIME with sensors — NOTED THERE, scope NOT expanded (the
asset-importer error stays pre-existing as ruled). the FIFTH
window change (entry 20, 2026-11-23 — CPU-guarded, NO session run
yet): M RESEARCH MODE — the ONE overlay swaps its text between the
mission HUD and the FOCUS agent's research card (every field
labeled; the ledger's own UNKNOWN tag where nothing was recorded;
the camera line labeled WINDOW state — the viewer's picture, NOT a
ledger fact; the next RECORDED action labeled a LEDGER FUTURE,
never an intent); V still clean-cuts EVERYTHING, and pressing M
over a clean cut BRINGS the overlay back (a card you cannot see is
no card — the keyboard test EXECUTES that whole toggle order). The
window now fires AUTOMATIC EVENT SCREENSHOTS: crossing the
observe.key_events index (monotonic — scrubbing back never re-
narrates or re-shoots) narrates in the ledgers' words, and WHILE
RECORDING captures the current view through the SAME 4-line
caption law (PLAYBACK honesty line burned — pinned by counting the
exact call sites EXACTLY twice) into rec_dir/events/ named by the
event kind + t + agent; the sidecar pairs the frame's crossing t
with the event ROW's t (row_t), meta.json counts event_shots, and
events.jsonl carries the FULL index. --self-check 29->34 (entry
20), 34->45 (entry 23: readable burned-caption helper counted
EXACTLY twice, wall-clock rows, batched event shots + shares_shot
+ _safe names + event-agent cam selection + own_vis save/RESTORE,
the key_event label fix, gated --present-light + stage_lighting,
THREE named encode handoffs, --hud-font); --gfx-check 9->10 (the
--present-light DomeLight is CONSTRUCTED, lesson 19). what remains
PENDING:
level 3 STAGE B (the §12.6 proposal; stage A itself OPENED
and is CPU-GREEN — entry 22: isaac/isaac_observations.py derived
observations from the 193341 batch's REAL pixels and compared them
with the recorded saw/REPORT rows — 88/88 AGREE, the scope honesty
baked into every output), the STAGE-A GPU CHECKLIST for ONE live
window (strata down first, CPU guards first: --ui-check (20),
--stream-check (16), --gfx-check (10), --self-check (47) — then
./isaac/visual.sh out/x1_adaptive_base_20261122_134046 --speed 40
--stream: SEE the M card — every label, the next-recd LEDGER
FUTURE line, the NEW processing UNKNOWN row entry 22 added — over
the feed without obscuring it; V clean-cut then M back; TAB focus
cycle re-cards; C cams; SPACE pause; , . [ ] scrub — confirm the
BURNED caption's sim-time t never disagrees with the live HUD t
under pause/scrub/speed change (the recording sidecar rows, not
wall-clock, are the time law) and the tiny default-font caption is
NOW a readable DejaVu-Bold band that wraps; R record END TO END
and leave it through the goal at t=290 (entry 23: event shots now
ride the event agent's OWN eye cam — the discovery shot shows the
discovery — ONE shot per instant, twins share the picture each
with its own row, AND every event still carries the RECORDED event
text in a GREEN bottom callout band — SEE it, and SEE that the
camera CENTER is still uncovered (entry 25); optionally replay one
short stretch with --present-light 4000 and SEE raw vs presentation
side by side — meta.json in each recording NAMES which lighting it
rode); then CPU-side: python3 -I isaac/encode_video.py <rec_dir>
--present — video.mp4 (RAW) + cards/ + video_presented.mp4 +
video_sidecar.jsonl (ONE map, BOTH mappings) + chapters MUST exist
— then the package must COUNT + reference that recording: isaac/
visual_recording/<stamp>/ frame + event-shot counts, events.jsonl
rows, the video line in summary.txt, the mp4 + sidecar HASHED in
files.txt, and package/evidence_index.md whose rows must MATCH the
sidecar video times + screenshot paths (the tests pin the SAME
consistency law on the pinned recording), and
one live window to SEE this entry's M card + event shots; the REAL offline
batch GPU session (entry 7) RAN and is GREEN (entries 19-21); main()
owns the ONE close call every path takes. it is for watching and
adds NO evidence, and its PROVING run rides the same author window
as the batch) —
each gets un-marked as-stated, in the commit that makes it work.
the isaac pixel audit is NOT a blocking dependency for the
research track.

## the layer self-checks (REAL — run after ANY change)

```bash
python3 -I src/world.py      # WORLD_CHECK_OK (17 items): grid 201x201, 778 AABBs, slab LOS
                             # (incl. axis-aligned regression), terrain occlusion,
                             # resolve algebra ~440 m at res_x 1920
python3 -I src/comms.py      # COMMS_CHECK_OK (14 items; 11->14 ENTRY 35 — the hello_battery beacon laws: OFF == the shipped key set EXACTLY, ON carries a MOVING level, battery-less radios keep the shipped set): latency never bypassed, delivered
                             # exactly once, range/hold caps, uplink_cut,
                             # store-and-forward, one-shot beacons, fix_age truth,
                             # double run byte-identical
python3 -I src/rollout.py    # ROLLOUT_CHECK_OK (19 items): double-run digest identical over
                             # SIX ledgers — positions, energy, decisions, shutdowns,
                             # comms, world_edits (DETERMINISM, even through the
                             # real map), fixed tick order, capped death draw (battery never
                             # negative), SHUTDOWN = frozen + silent, relay chain c2->uav->rover,
                             # tempo clocks, decision audit clean (no citing undelivered
                             # msgs), the AUTHORITY SEAM: no authority keys -> the CONTROL
                             # map, and ctx.holds matches what the hardcoded brains assumed;
                             # the CAPABILITY SEAM: ctx.capable/capset come from ONE
                             # capability.registry built from the scenario fleet — brains
                             # never re-derive capsets themselves
python3 -I src/capability.py # CAPABILITY_CHECK_OK (11 items): the SIMPLE registry the
                             # directive asked for: capsets DERIVED from the work/
                             # work_action blocks the fleet yaml ALREADY has (no new
                             # config key, no discovery service, nothing to sync);
                             # pick(cap=None) reproduces the shipped strict-< nearest
                             # law VERBATIM (digest-safe); a cap SKIPS the nearer hand
                             # not built for the job and NEVER silently falls back to
                             # it; judge = the EXECUTOR's own availability facts
                             # (no_cap / unarmed lane / busy hand); a malformed work
                             # block refuses where the fact is BUILT; capability never
                             # answers authority or comms — gate-proven by inspect:
                             # no signature in the module names policy/authority/
                             # holds/link/comms
python3 -I src/agent.py      # AGENT_CHECK_OK (44 items; 36->38 entry 17; 38->44 entry 24 — the ISAAC-EYE cells: the inert isaac_eye/isaac_feed knobs keep EVERY shipped digest byte-identical, an empty feed with eyes ON is BLIND, a fed row lights saw at the first act >= t_arrive with the REPORT the same act and basis own, a later row REPLACES the belief (one saw per agent/site law unchanged), and the isaac_pixel_sight note names the EXACT frame (sha of the PNG bytes + blob + capture/arrive times) beside the belief WITHOUT moving the digest — the provenance ledger observes, it never acts): tier-3 rover — sees only what its
                             # geometry resolves (own pixels law), REPORT in the SAME act as the
                             # sight (stamped at SEND); ROE rungs 0/1/2 proven with the exact
                             # decision bases (rung 0 reports, never acts; rung 1 asks, grants
                             # cite the ANSWER; silence -> grace then own); the 40 s confirm in
                             # BOTH flavors on one interruption (continuous 92 s vs cumulative
                             # 72 s) and re-detecting cam_sees at EVERY tick of the credited
                             # window; rung0 frozen; the SENSOR-PLANE law (a rover drives ON its
                             # sensor plane — the mast never sinks to marker center, so parking
                             # "at" a site keeps the camera at z_m, never inside the ground);
                             # AUTHORITY EXECUTED AT THE SHOVEL: an unauthorized issuer's
                             # work_ok is refused EXACTLY ONCE at the park instant, citing
                             # the delivered TASK that carried the bogus flag (the shovel
                             # checks WHO authorized the work, not just that a flag rode
                             # the payload), and refused work = no shove, no edit, no
                             # joule, no confirm, the refusal row itself audits clean;
                             # THE RELEASE (entry 17, fleet knob revoke_on_unseat,
                             # DEFAULT OFF — shipped digests stand by construction):
                             # an accepted, not-yet-started work_ok task whose issuer
                             # the CURRENT map has unseated is RELEASED — exactly ONE
                             # revoke_task row (klass work, basis order) citing the
                             # DELIVERED TASK, the agent's OWN note naming the issuer,
                             # the flag and why (issuer_unseated_under_current_map —
                             # LOCAL detection through the same ctx.holds seam, no
                             # remote revoke message assumed); the release is CLEAN:
                             # no refused/work_start row, zero edits/joules/confirms,
                             # drive-mode energy bills end before the park, audit
                             # clean; it NEVER aborts a RUNNING push and re-seats
                             # nobody;
                             # the CAP-AWARE TASK half: a capped TASK is JUDGED at
                             # arrival — YES: an accept_task row citing the DELIVERED
                             # TASK (the rover ACCEPTED, not ordered blindly) and the
                             # normal comply chain runs; NO: a reject_task row naming
                             # WHY (no_cap / unarmed / busy) and zero work; accepting
                             # and being-permitted stay SEPARATE: one trace can hold
                             # accept_task AND refused_work_ok and nothing shoves;
                             # double-run digest
python3 -I src/policy.py     # REAL: gate — POLICY_CHECK_OK (31 items;
                             # 15->21 ENTRY 34, 21->25 ENTRY 35,
                             # 25->31 ENTRY 37 — the HAND-SET PAIR:
                             # FIXED names ONLY its declared rover
                             # (picks it EVEN when the nearer hand
                             # sits right there; WAITS when the named
                             # hand is not legal — NEVER falls back to
                             # the rule; no spec.rover = ValueError, a
                             # constant without a mechanism); FEAS
                             # READS the declared bill_wh (the ONLY
                             # feasible hand EVEN when farther; both
                             # feasible -> the shipped strict-< near
                             # tie, NOT a new preference; NONE feasible
                             # -> WAIT, the honest hold — the LEDGER
                             # difference vs task-then-die is the
                             # report's, never a prose saving; a
                             # battery-less candidate set RAISES and a
                             # missing bill_wh RAISE — feasibility
                             # without the number never silently
                             # becomes the rule); the
                             # cand_extra channel: base vector BIT-
                             # IDENTICAL when the knob is off, extra
                             # channels land at the declared indices,
                             # demanded-but-absent and unknown-extra
                             # BOTH RAISE; the ppo ARM: vector scales
                             # == the shipped feats() scales; hidden-key
                             # invariance (a hidden truth key changes ZERO
                             # numbers); index law round trip; stats-length
                             # + missing-file + no-spec refusals ALL execute
                             # BEFORE any torch import (system python, no
                             # sb3 installed, proves the import is never
                             # reached); sha moved 7e55fe12faad->48d8730271b5
                             # ->b672779dbede (entry 37 adds ONLY the two
                             # hand-set classes + their gate items; entry-36's
                             # committed sweeps re-digest BYTE-IDENTICALLY
                             # through the changed file — proven this entry,
                             # the 409fc93f642d/1e2f7f76ed9d pair);
                             # the pinned inline path stays ZERO-impact:
                             # 60/60 shared eval digests byte-identical);
                             # NEW ENTRY 30, DESIGN §12.9.2 — the REPLACEABLE
                             # task-selection seam: the rule_based arm IS the
                             # shipped selection law (strict-< nearest, ties
                             # first, wait ONLY with no lawful hand); the mask
                             # is the law (a policy reaching for a masked hand
                             # RAISES at choose, never clamps); random is
                             # seed-or-refuse; weights load a CHECKPOINT
                             # (identity: sha256+policy_id+origin; a weight
                             # naming no feature = ValueError; missing file =
                             # FileNotFoundError; unknown name = ValueError,
                             # never a silent fall-through to the baseline);
                             # choose() MEASURES inference cost per select)
python3 -I src/uav.py        # UAV_CHECK_OK (57 items; 51->54 ENTRY 30,
                             # 54->57 ENTRY 35 — the battery_watch LAW: the
                             # loader ARMS every uav iff the scenario
                             # broadcasts (half-knob REFUSES BOTH ways,
                             # pinned), and the uav's watch READS the
                             # beacon it is paired with; the seam EXECUTED on a real stage: the rule_based
                             # the seam EXECUTED on a real stage: the rule_based
                             # arm digests BYTE-IDENTICAL to inline (the deleg
                             # wreck stage AND the s4 twin), a seeded random arm rows
                             # hold:crash_w twice then still closes, a policy
                             # reaching for the CAP-MASKED rover raises, and
                             # the cap filter masks that hand for EVERY arm —
                             # capability is the law's, not the policy's to
                             # waive; 44->51 ENTRY
                             # 26 — the uav's OWN isaac eye (saw loop AND
                             # dwell read the pixel state, empty feed =
                             # stone-blind, no LOS fallback), the
                             # relay_provenance knob, and the PINNED
                             # STALL: a need-two count WITHOUT
                             # provenance sees one voice forever (the vc
                             # cell) — the law the cells then fix):
                             # mini-hierarchy alive — order->task->
                             # comply cites land end-to-end (audit clean); no TASK before the
                             # rover's first HELLO reached the UAV, never to a robot with no fix
                             # (range-R discovery law); multihop is agent work (relays cite);
                             # C2's belief stamped at the rover's SEND time through 2 hops; the
                             # aerial 40 s dwell re-checked by geometry tick by tick; exactly
                             # one confirm accepted; work_ok RIDES the TASK — tier-1
                             # authorisation relayed, the UAV invents neither site nor
                             # permission; the over-site hover point keeps keeps_eye_on legal;
                             # POLICY-EXECUTED on a twin stage: under centralized the
                             # middleman turns OFF as tasker AND as answerer — it forwards
                             # the rover's QUERY and relays C2's ANSWER down (both its own
                             # ledgered rows) and issues no TASK; C2's YES cites the QUERY
                             # DELIVERED TO C2 carrying asker rover_a; the rover is granted
                             # on an ANSWER the UAV RELAYED, q_mid still matching its own
                             # QUERY; the control twin is UNCHANGED (uav answers +
                             # dispatches locally) yet BOTH arms finish, their digests
                             # DIFFER, each arm byte-reproducible;
                             # CAP-AWARE DISPATCH on a tagged twin (site task_cap + a
                             # nearer HELLOed rover declaring NOTHING): the near hand
                             # is SKIPPED for the job it was not built for (its fix IS
                             # delivered — the skip is capability, not comms); cap
                             # rides the TASK payload; a declared-but-unarmed hand's
                             # honest NO triggers the retry law (ban, re-pick: the
                             # second TASK lands on the far ARMED hand); accept/reject
                             # are TRACKED (task_accepted:/task_rejected: rows cite
                             # the ANSWER delivered to the UAV); NO eligible hand ->
                             # the site WAITS: one none_eligible row, zero TASKs, no
                             # doomed order invented; the cap-free control twin is
                             # UNCHANGED;
                             # DISCOVERY GRADING on the s4 twin (a rover REPORTs contact at
                             # a site the UAV cannot resolve; c2 uplink-cut; the dispatcher
                             # fires only once the queued ORDER lands — by then the freshest
                             # HELLO fix has AGED past max_fix_age_s): the grade is a
                             # measured DECISION — knob set (stale_task_ok_s 60) ->
                             # task:...:stale row + stale_s 32.0 in the payload (30 < 32
                             # <= 60, the tasker's OWN window); knob unset -> ONE none_fix
                             # wait, then a CLEAN task when the next HELLO refreshes the
                             # fix (no stale_s); never-HELLOed hand -> one none_eligible,
                             # zero TASKs; a BUSY hand's honest busy NO -> task_rejected
                             # cites the delivered ANSWER, ban + re-pick onto the other
                             # rover the same tick; time_to_first_command rows incl. the
                             # command-never cases (command_s None + the wait row);
                             # double-run digest
python3 -I src/c2.py         # C2_CHECK_OK (27 items; 23->27 ENTRY
                             # 26 — confirm_required=N (default 1 = the
                             # shipped law VERBATIM): N>1 counts DISTINCT
                             # reporters per site (reporter =
                             # relayed_from else sender), latches goal_met
                             # on the Nth, fires the ONE acceptN:<site>
                             # cite carrying EVERY counted mid, and the
                             # c2.rule3_multi note records required /
                             # confirmers / reporter mids / counted_at_t):
                             # exactly ONE order ever leaves tier 1;
                             # the ORDER carries target_site (tier-1 work authorisation — the
                             # eyeless tier decides where shovels touch the world); beliefs
                             # keyed by the payload's stamped_s (25.0), never arrival
                             # (~30.7); one confirm_accept (basis own) cites the delivered mid;
                             # goal_met latches — no sends, no re-litigating after; audit clean;
                             # POLICY-EXECUTED on a twin stage: under centralized every
                             # TASK send row is frm c2 (the uav's dispatcher leg is OFF),
                             # c2's task cites a HELLO DELIVERED TO C2 (its own fresh-fix
                             # law, never the fleet's eyes), the control twin is UNCHANGED,
                             # the centralized mission still COMPLETES (blind drive, one
                             # push, confirm over the air), the arms' digests DIFFER (a
                             # different agent decided), each arm byte-reproducible;
                             # rule 4 carries the SAME capability law under
                             # centralized: c2 SKIPS the nearer declaring-nothing
                             # robot inside its OWN ring (its fix is delivered — the
                             # skip is capability), the cap rides its TASK, and the
                             # accept ANSWER is tracked where it LANDS AT C2; a no-
                             # eligible-hand none_eligible row cites NOTHING — c2
                             # may not cite its own outbound ORDER (the audit
                             # credits only msgs that LANDED on the decider; the
                             # self-cite was caught by an old authority-behavior
                             # test and fixed to the legal standing shape);
                             # the ANSWER TIMEOUT law MIRRORED at c2's tier is
                             # GRADED HERE (the real x1 map never starves c2
                             # this way, so the mirror had NO coverage until
                             # now): dead-hand twin on the shared builder —
                             # rover_b's HELLO lands, its radio dies t=8,
                             # c2's t=10 TASK can never arrive (the fix was
                             # CURRENT when chosen — nobody peeks at comms);
                             # knob ON: task t=10 -> ONE retry t=30
                             # (identical payload, fresh mid) -> timed_out
                             # t=50 + ban -> SAME-step re-pick -> the
                             # cap-silent rover_a never inherits: ONE
                             # none_eligible wait, ZERO TASKs delivered to a
                             # dead radio, mission STALLS honestly (no
                             # fallback invented), every timeout cite is the
                             # SAME HELLO fix that LANDED at c2, audit clean;
                             # knob OFF on the SAME stage: ONE pending TASK,
                             # zero retry/timeout/re-pick rows — the rescue
                             # branch UNREACHABLE without the knob (which is
                             # why no shipped digest moves); knob ON/OFF
                             # digests DIFFER, each arm byte-reproducible;
                             # double-run digest
python3 -I src/authority.py  # AUTHORITY_CHECK_OK (26 items): the who-decides-what
                             # MAP AS DATA — control pinned VERBATIM to the map the
                             # s1/s2 digests measured (digest guard); delegated ==
                             # control (arm 2 IS the shipped map, DESIGN §12.2);
                             # centralized differs EXACTLY at the middleman's legs
                             # AND is IMPLEMENTABLE now (step 2 landed): unimplemented()
                             # is EMPTY for control/delegated/centralized; it still
                             # FLAGS a slot no decision site has a brain for
                             # (assignment/work_action owned by 'agent'), and a grant
                             # window may only move authority between IMPLEMENTED
                             # owners, never invent one;
                             # the authorized/unauthorized holds() matrix per policy;
                             # may_delegate = PERMISSION only, never an executor
                             # (capability registry, not this file); adaptive grants
                             # are half-open scenario-NAMED time windows [t0,t1);
                             # the comms law by CONSTRUCTION (no Policy signature
                             # takes comms/link/fault state); every config lie
                             # refuses (NotImplementedError = knob with no law,
                             # ValueError = lie: discrimination moved, overlapping
                             # windows, non-delegable grant)
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (45 items; 44->45
                             # ENTRY 26 — `confirm.need: two_agents` is NO
                             # LONGER a refusal: the loader TRANSLATES the
                             # policy onto the shipped laws (c2.
                             # confirm_required=2 + relay_provenance armed
                             # on every uav) and the 40 s dwell knobs ride
                             # UNCHANGED; an unknown need still raises):
                             # loads the REAL s1 AND s2
                             # yamls — uplink->radio merge, confirm block injected on
                             # uav+rovers, work ARMS only with lane_r_m (80 Wh/40 s DERIVES
                             # 7200 W; a lane-less block stays inert-but-derived); the WRECK
                             # laws refuse a lying yaml (footprint not covering the marker,
                             # rover_only_lock on an aerial-clearable spot, target_site naming
                             # no site, unknown site keys, and a shovel spawn whose SENSOR
                             # PLANE buries it under the marker — s2's first layout, named in
                             # the gate as a regression); unimplemented knobs refuse —
                             # owners that are not even tiers (s3's auto/vote), a map
                             # that VALIDATES yet seats a klass on an owner NO decision
                             # site runs (work_action: "agent"), seed, need:two_agents,
                             # beacons, unregistered kind; the flat six-key yaml form
                             # still resolves (named "yaml"); policy: delegated re-runs
                             # s2 to a BYTE-IDENTICAL digest (arms are configs over ONE
                             # sim, proven on the real wreck); and policy: centralized
                             # LOADS AND RUNS on the real s2 stage — the uav dispatcher
                             # leg is OFF under the map, c2 can never lawfully HELLO the
                             # 250 m rovers so it zero-TASKs, and the mission STALLS
                             # HONESTLY: goal_met None, digest differs, audit clean,
                             # byte-reproducible — centralizing a commander who cannot
                             # reach the hands is MEASURED, not refused;
                             # s1 (720 s) AND s2 (400 s) on the REAL map replay
                             # identical, audit clean; s1 chain order->accept_order->task->
                             # confirmed->accept; s2 chain order->work_start(basis order)->
                             # ONE paired world edit->both eyes' own saw+40 confirms->accept;
                             # delete c2's target_site (s1 shape) and s2's goal_met is NO;
                             # rover_a out of radio range all mission -> never tasked;
                             # sites[].task_cap rides the loader UNTOUCHED (digest-
                             # invisible) and a non-str cap REFUSES (a silent
                             # un-tasking)
```

## the missions (headless, CPU, seconds; never any GPU)

```bash
python3 src/run_mission.py --scenario s1_hier_control  # REAL: ~2 s wall for 720 s sim,
                             # writes out/<name>_<variant>_<stamp>/ SIX .jsonl ledgers
                             # (+ world_edits.jsonl) + scenario.json
                             # (self-contained), prints
                             # digest/goal_met/audit/decisions/energy/partitions
python3 src/run_mission.py --scenario s2_confirm40   # REAL: the WRECK, 400 s: goal
                             # latches after rover_b's confirm (its 40 s lock started at
                             # the edit t125.0) reaches c2 first; ONE paired world edit
                             # (4 real boxes); both eyes re-detect within one poll of
                             # the shove and hold their OWN saw+40 locks; digest + the
                             # same printed summary
python3 src/run_mission.py --scenario s4_adhoc_tasking  # REAL: the DISCOVERY, 720 s:
                             # rover_a SEES a crash outside every assigned area (px 2.09)
                             # while the UAV is blind from home (px 1.93) and c2 is
                             # LOS-deaf to the rovers + uplink-cut until t=110 — the
                             # contact REPORT lands on c2 EXACTLY when the cut ENDS; the
                             # dispatcher grades its 32-s-old fix and tasks rover_a
                             # STALE-flagged (survey LOOK: work_ok False, zero joules,
                             # zero edits); rover_b declares no survey -> never tasked;
                             # 40 s lock, two confirms relayed, goal ~t160; digest
                             # 8d73528fa79d… (double-run); its out dir scores CLEAN
                             # (AUTHORITY_OK incl. the stale-flag law)
python3 src/run_mission.py --scenario x1_centralized  # REAL — THE FIRST RESEARCH
python3 src/run_mission.py --scenario x1_delegated    # COMPARISON (SCENARIOS.md x1):
python3 src/run_mission.py --scenario x1_adaptive     # ONE body, only the authority:
                             # block differs, SAME faults (uplink_cut [c2,uav] [10,90),
                             # rover_a node_down @75). MEASURED 2026-11-22, double-run
                             # whole-dir BYTE-IDENTICAL, digests pairwise distinct:
                             # goal t=180 (2d091e6918e2…) / t=290 (87173d8e68a8…) /
                             # t=290 (cf50e65936ef…); first command t=20 / 92 / 92;
                             # the low tiers' doomed nearest-first tasking of the
                             # radio-dead rover_a is rescued ONLY by the ANSWER-timeout
                             # law (retry 112 / timed_out 132 / ban + same-step
                             # re-pick); the knob-stripped twin pends forever — goal
                             # None, pinned as a stall; every out dir scores ALL
                             # GATES OK — see tools/x1_scoreboard.py below
python3 -I src/check.py $(ls -td out/*/ | head -1)   # REAL: score the newest run's
                             # five gates from its own trace (six ledgers; CONFIRM_LAW
                             # pairs each edit with its work_done decision and REPLAYS
                             # edits before re-detecting confirm windows); exit 1 if any
                             # gate fails
# ---- entry 42 (DESIGN §12.10): the four-arms comparison, REAL ----
python3 -I tools/e42_run.py --scenario x42_rule      # REAL: the baseline twin of
                             # x1_adaptive (+instrument): E42_RUN_OK only when the
                             # FIVE shipped gates + audit pass; digest == the pinned
                             # cf50e659… (six ledgers cmp-IDENTICAL — matched
                             # conditions MEASURED); writes the six + llm/hybrid
                             # ledgers + scenario.json carrying the REPLAY rows (the
                             # determinism re-run needs NO network) + goal/digest in
                             # the e42 block
.venv-rl/bin/python3 tools/e42_run.py --scenario x42_ppo     # REAL: PPO checkpoint
                             # arm (sb3 lives in .venv-rl; do NOT add -I — isolated
                             # mode strips venv site-packages on this interpreter);
                             # consulted 2x, picks == the law here (measured)
# REAL: the LLM arms need THREE independent llama-server instances (model
# Qwen3-4B-Instruct-2507 Q4_K_M, sha256 8cdb57cb…) on the DIRECT HPC node —
# tools/hpc/setup.slurm builds everything once (job trail 1781–1799 in DESIGN
# §12.10: private conda pkgs, NO set -u with conda, -np not -ngs), then
# tools/hpc/serve_hold.slurm holds the three servers and from PhDMachine:
#   ssh -J mgrajera@usu-hpc -L 8001:localhost:8001 -L 8002:localhost:8002 \
#       -L 8003:localhost:8003 mgrajera@adrian
# after which the yamls' 127.0.0.1:800X endpoints are REAL locally:
#   python3 -I tools/e42_run.py --scenario x42_llm
#   .venv-rl/bin/python3 tools/e42_run.py --scenario x42_hybrid
# then: python3 -I tools/e42_compare.py <four run dirs> — one table from
# the committed artifacts ONLY (refuses an llm arm with no recorded raw text).
# ---- entry 44 (DESIGN §12.12): FINAL CLASS PACKAGING, REAL ----
bash tools/run_grids_e44.sh     # REAL: GRID_RUNS_DONE — the gap-fill cells ONLY
                             # (no retrain): e44_g1 = ra_c + g4b battery-VISIBLE
                             # twins × 4 arms × seeds 0–9 (44 rows/RUN), e44_g2 =
                             # the confirm-dwell probe (rl_coord_e2_l20/_l60,
                             # lock_secs 40→20/60, ONE knob, labeled NOT-benchmark;
                             # 16 rows/RUN); EACH grid twice, digest identity
                             # between runs is the gate, manifest
                             # out/e44_grid_dirs.txt. venv-bare + CUDA hidden
                             # (entry-40 apparatus verbatim).
python3 -I tools/e44_report.py  # REAL: E44_REPORT_OK — RESULTS_TABLES.md re-
                             # derives every cell from committed rows (e44 grids
                             # + e40_report.json + e40_g3 sweeps + e42 compare);
                             # prints SKIPPED with a reason, never a invented cell.
.venv-rl/bin/python3 tools/e44_figures.py   # REAL: E44_FIGURES_OK — matplotlib
                             # lives in the VENV (BARE, no -I); two figures from
                             # COMMITTED rows only; re-render sha-identical proven.
python3 tools/e39_render_report.py --md deliverables/final_20261207/class_rl_report.md \
      --out deliverables/final_20261207/class_rl_report.pdf --font 11 --margin 1.0
                             # REAL: E39_RENDER_OK (5 pages @ 11pt/1.0in, two
                             # counters agree) — SYSTEM python WITHOUT -I
                             # (weasyprint is USER-site; -I strips it). The tool
                             # ASSERTS the 3–5 bound.
python3 -I tools/e41_demo_manifest.py --verify   # REAL: E41_DEMO_MANIFEST_VERIFIED
                             # (21) — every demo artifact + ledger re-hashed,
                             # every shown fact re-derived.
# The submission itself: deliverables/final_20261207/ (CHECKLIST.md = the
# eight-requirement map + the human-eyes list; REPRODUCE.md = every command;
# CHECKSUMS.sha256 185 files -c clean). Gates battery:
# out/e44_gates_full_20261203_120130.log + e44_pytest_*.log (halves + FULL
# .venv-rl suite — the entry-41c pair debt PAID).

# ---- entry 45: the held-out SAR generalization grid (DESIGN §12.13) ----
# NEVER train; the checkpoints are read-only files. venv-bare for torch/
# matplotlib tools (NEVER -I: -I strips venv site); CUDA hidden always.
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py \
  --scenarios rl_coord_e45 --arms fixed_a,fixed_b --seeds 0 --out out/e45_scan1
                             # REAL: RL_EXPERIMENT_OK — the bracket FIRST: near
                             # hand bill 81.70 Wh, far 87.66 Wh on the benchmark
                             # geometry, measured BEFORE any learned row runs.
bash tools/run_grids_e45.sh  # REAL: GRID_RUNS_DONE + RL_EXPERIMENT_OK x2 — 3
                             # scenarios (e45 trio) x 25 arms x seeds 0-9, run
                             # TWICE (75 rows/run; run-2 = digest identity).
python3 -I tools/rl_e45_cert.py --self-check
python3 -I tools/rl_e45_cert.py --manifest out/e45_grid_dirs.txt
                             # REAL: E45_CERT_SELFCHECK, then E45_TWIN_OK +
                             # E45_GRID_IDENTITY + E45_CERT_OK -> out/
                             # e45_cert_facts.json. Re-proves the ONE-KNOB twin
                             # law by FLAT VALUE DIFF (the phantom-uav twin
                             # incident: hand-typed yamls default silently,
                             # rc=0 — only the diff proves), re-checks every
                             # physics cell (bill>pack <=> die+slab-stays+NEVER)
                             # and the feas crossover from the ledgers.
python3 -I tools/rl_e45_tables.py out/e45_g1_run1 out/e45_g1_run2
python3 -I tools/rl_e45_timeline.py out/e45_g1_run1/runs/<scen>/<arm>
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/e45_figures.py
                             # REAL: E45_FIGURES_RENDERS_OK; re-render + sha256
                             # compare = E45_FIGURES_OK (byte-identical).
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/ppo_demo.py \
  --rule out/e45_g1_run1/runs/rl_coord_e45/rule_based \
  --ppo out/e45_g1_run1/runs/rl_coord_e45/ppo_0 --stage rl_coord_e45 \
  --out deliverables/entry45_sar/demo/e45_parent_rule_vs_ppo0.mp4
                             # REAL: PPO_DEMO_OK — LEVEL-2 ledger PLAYBACK only
                             # (abstract 2-D, footer law on every frame; Isaac
                             # 3-D needs a MAP twin + an AUTHOR-RUN GPU window,
                             # demo/README.md procedure; Strata law).
# ---- entry 46: independent specialist arms (DESIGN §12.14) ----
python3 -I tools/e46_build.py          # REAL: E46_BUILD_OK — 13 x46 maps from e45
                             # bytes, anchor-counted; refuses hand-edits; prints the
                             # flat diffs (B-vs-C contrast = the 11-key report_policy set).
python3 -I tools/e46_cert.py --self-check     # REAL: E46_CERT_SELFCHECK
bash tools/run_grids_e46.sh  # REAL: GRID_RUNS_DONE — e46_g1 (hidden trio) + e46_g2
                             # (_fa trio) x {inline,rule,fixed_a,fixed_b,ppo x10},
                             # feas/ppo_bc EXCLUDED BY LAW (they READ the beacon
                             # channel this family turns off); run TWICE; the
                             # 3rd pass post-uav-fix also ran (out/e46_g*_run3).
python3 -I tools/e46_cert.py --manifest out/e46_grid_dirs.txt
                             # REAL: E46_CERT_OK (84 cells x 6 runs; twin/chain flat
                             # diffs; digest identity; hidden bills 81.697/87.663 vs
                             # e45 81.70/87.66; per-cell physics laws incl. the
                             # accept-unaffordable-MUST-die law and the feas-never-
                             # accepts law; HELLO-battery wire scan zero hits;
                             # contrast + negative-control existence).
python3 -I tools/e46_telem.py --manifest out/e46_grid_dirs.txt \
        --llmrun out/e46run_... (x7)  # REAL: E46_TELEMETRY_OK — payload bytes only
                             # (no protocol-overhead model -> no on-wire claim),
                             # never-sent (hold_report) counted apart from dropped,
                             # energy by mode, inference per seam.
python3 -I tools/e46_tables.py         # REAL: E46_TABLES_OK (tables from machine facts).
# HPC serving (entry-42 scripts REUSED unchanged):
scp tools/hpc/serve_hold.slurm usu-hpc:~/e46_hold.slurm
ssh usu-hpc 'E42_HOLD_MIN=60 sbatch -w adrian ~/e46_hold.slurm'   # REAL: job 1853
ssh usu-hpc 'ssh-keyscan -t ed25519,ecdsa,rsa adrian 2>/dev/null' >> ~/.ssh/known_hosts
                             # REAL: NEW law — from a fresh workstation pin adrian's
                             # host key THROUGH the jump (login cannot reach compute
                             # ports; the tunnel's first hop verifies it).
ssh -o ExitOnForwardFailure=yes -f -N -J mgrajera@usu-hpc \
    -L 8001:localhost:8001 -L 8002:localhost:8002 -L 8003:localhost:8003 mgrajera@adrian
                             # REAL: TUNNEL_UP; curl /health 200 x3.
.venv-rl/bin/python3 tools/e46_run.py --scenario x46_lb_llmB      # REAL: E46_RUN_OK
                             # (x7 arms: llmB/llmC x {parent,la,lb} + lb_llmBt; 21
                             # live calls 0 fallbacks; participation matrix from
                             # select-notes x calls; NOT_EXERCISED labelled; replay
                             # swap: offline rescore re-verifies masks + obs_sha).
ssh usu-hpc 'scancel 1853'   # REAL: queue verified EMPTY; GPU handed back; runtime
                             # nvidia lines + sacct CANCELLED+ trail in evidence/.
# PLANNED, not implemented:
python3 src/run_mission.py --scenario s3_uplink_cut --variant vote   # refuses AT LOAD,
                             # honestly: "vote" is not even a tier in authority.py, and
                             # the mesh-vote/auto/comms-HOLD machinery s3's variants
                             # need is s3's own work to build — the three NAMED
                             # policies all RUN now (centralized included; its stall
                             # on shipped radios is measured, see the gate)
python3 tools/sweep.py --scenario s3_uplink_cut        # all variants, one seed -> scoreboard rows
python3 -I tools/x1_sweep.py  # REAL: the x1 PARAMETER SWEEP (entry 14;
                             # PARAMETER AXES added 2026-11-23): 3
                             # authority arms × 10 CONDITIONS — the
                             # four COMMS conditions (faults only ever
                             # SUBTRACTED from the arms' own block:
                             # shipped / clean_sky / cut_only /
                             # dead_a_only) + SIX PARAMETER POINTS on
                             # THREE AXES (hello_s = comms INTERVAL:
                             # 5/30; max_fix_age_s = observation
                             # FRESHNESS: 15/60; answer_timeout_s =
                             # the tasking law's PATIENCE: 10/40 —
                             # the shipped values 10/30/20 ARE the
                             # third point of each axis, so that cell
                             # is NOT re-run). Every axis rides on
                             # top of the SHIPPED fault pair
                             # (equivalent comms stress everywhere)
                             # and the SAME value goes into EVERY arm
                             # (equivalent conditions — no arm gets a
                             # private setting); every cell a FULL
                             # headless run with instrument ON (notes
                             # ride, digests cannot move — digest()
                             # never hashes them). THE PROOF IT NEVER
                             # TOUCHED THE SHIPPED PATHS: the three
                             # shipped cells re-digest the three
                             # PINNED hashes exactly, exit non-zero
                             # otherwise; all 30 audits clean.
                             # --quick runs the three shipped cells
                             # only. writes
                             # out/x1_sweep_<stamp>/<arm>_<condition>/
                             # (full dumps + notes, openable by
                             # observe.Trace.load) + rows.jsonl +
                             # summary.json — rows now carry the
                             # AXES' own metrics: tx_bytes (overhead),
                             # decision_latency_s n/min/med/max (the
                             # scoreboard's formula: each tasking/
                             # answer row minus its LATEST LANDED
                             # cite) and an explain dict (waits /
                             # rescues / stale acts / the notes'
                             # candidate rows) so EVERY metric can be
                             # explained from the cell's own trace;
                             # charts read it via viz/x1_charts.py
                             # (the charts section). MEASURED
                             # (out/x1_sweep_20261123_112557; full
                             # table + the WHY in SCENARIOS.md x1):
                             # the centralized arm is INERT to
                             # freshness/timeout — its digest is
                             # BYTE-IDENTICAL to the pinned hash
                             # under age15/60 AND timeout10/40 (c2
                             # tasks on its OWN fix; knobs it never
                             # reads cannot move it); hello_s is its
                             # only axis (170/180/200 at 5/10/30 s —
                             # the ORDER rides the freshest beacon it
                             # can get, and tx bytes 6.8k->37.6k
                             # PRICE that freshness); delegated's
                             # timeout axis buys/blocks the doomed-
                             # task rescue almost EXACTLY at its own
                             # value (270/290/330 at 10/20/40, medlat
                             # 11.4/21.4/41.4 ~= timeout+1.4 — the
                             # patience the dead rover_a gets IS the
                             # delay before rover_b is re-picked);
                             # age15 SKIPS the doomed task entirely
                             # (fix too stale to task on) and lands
                             # 250 — STRICTER freshness was FASTER
                             # here, a measured accident of THIS
                             # fault pair, reported as found;
                             # adaptive == delegated on 29 of 30
                             # cells EXCEPT timeout40 = NEVER: the
                             # slow rescue delivers uav-issued work
                             # to rover_b at 245, AFTER the grant
                             # window [10,235) closed; the work law
                             # obeys the issuer's CURRENT hold, so
                             # the rover REFUSES its own accepted
                             # task (note refused_work_ok,
                             # issuer_holds_work_action False) and
                             # c2's own rescue then hits a BANNED
                             # stale rover_b — a REAL structural
                             # risk of slow handovers across an
                             # authority handoff, NOT tuned away
                             # (the author's law: don't adjust
                             # behavior to make adaptive win). (the old planned line named a
#                             # scenario x1_search_delegate that was never built: the
#                             # shipped trio is x1_centralized / x1_delegated /
#                             # x1_adaptive)
python3 -I tools/x1_window_falsify.py
                             # REAL: the GRANT-WINDOW FALSIFICATION run
                             # (entry 16): THREE cells, ONE code path
                             # (x1_sweep.run_cell) and the SAME timeout40
                             # axis — baseline x1_adaptive (MUST re-digest
                             # the entry-15 cell 3723de5d…: the experiment
                             # leaked nothing into the shipped path), the
                             # EXPERIMENTAL x1_adaptive_w340 (window END
                             # 235 -> 340; parsed-yaml parity is GATED —
                             # exactly two leaves may differ: the name and
                             # window_s[1]), and the reference x1_delegated
                             # (uav seated THROUGHOUT, no window). The
                             # comparison reads the cell dumps back through
                             # observe.Trace — task/work rows, TASK
                             # delivery truth (landed_at per mid), the
                             # rover's OWN work-authority notes, and the
                             # authority seat REPLAYED at the issue/
                             # handover/joule instants 172/235/245 — never
                             # a second measurement. Writes out/
                             # x1_window_<stamp>/ (cell dumps + rows.jsonl
                             # + comparison.json); exit 0 only if parity +
                             # baseline re-digest + all audits + the
                             # variant==reference collapse ALL hold:
                             # X1_WINDOW_OK. MEASURED
                             # (out/x1_window_20261123_122829): goal
                             # NEVER -> 330; the ONE row inverts at 245
                             # (refused_work_ok, issuer_holds FALSE ->
                             # work_start, TRUE), and the variant's SIX
                             # LEDGERS are BYTE-IDENTICAL to the delegated
                             # reference: the [10,235) HANDOVER BOUNDARY,
                             # not the 40 s patience, is the CAUSE
                             # (SCENARIOS x1 carries the row-by-row why;
                             # DESIGN §12.7 discusses the three handoff
                             # rules — consequences only, nothing built).
python3 -I tools/x1_window_falsify.py --band
                             # REAL (entry 17): the WINDOW-END BAND — six
                             # cells "timeout40+win{200,220,235,244,245,
                             # 260}" (COMPOUND axes through x1_sweep.run_cell;
                             # the win axis edits ONLY the ONE declared grant
                             # window's END — scenario DATA), timeout40 fixed.
                             # Each cell REPLAYS the half-open seat at the
                             # joule instant from its OWN dumped map
                             # (map_at(244.999)/map_at(245.0)) — the boundary
                             # DEFINITION is measured, not assumed; win235 is
                             # an IN-BAND ANCHOR that must re-digest the
                             # entry-15 cell 3723de5d…; the measured pattern
                             # is PINNED as BAND_PIN. Writes out/
                             # x1_window_band_<stamp>/ (band.json + cells);
                             # X1_BAND_OK. MEASURED (out/
                             # x1_window_band_20261123_145132): THE FLIP IS
                             # TWOFOLD — ends <=220 SUCCESS 330 (c2 re-seats
                             # while the hand is mid-drive AND in radio reach:
                             # its TASK lands, the issuer SWAPS lawfully, the
                             # joule at 245 rides c2's seat); ends 235/244/245
                             # NEVER (the hand parks ~244.5 INSIDE the pile's
                             # radio shadow before c2's 250 grid act; refused
                             # AT 245.0); end 260 SUCCESS (uav seated AT the
                             # joule, work_start AT 245.0). HALF-OPEN LAW
                             # CONFIRMED: win245 seat uav@244.999 -> GONE
                             # @245.0 with refusal AT 245.0 (a closed-window
                             # reading would have made 245 SUCCEED); win244 ≡
                             # win245 BYTE-IDENTICAL 47418054… (both windows
                             # exclude 245.0; the grid lands ON 245.0).
python3 -I tools/x1_window_falsify.py --revoke
                             # REAL (entry 17): the RELEASE LAW measured as a
                             # SEPARATE experimental variant — three cells:
                             # baseline adaptive/timeout40 (MUST re-digest
                             # 3723de5d… — the original experiment PRESERVED),
                             # adaptive/timeout40+revoke (the agent law's
                             # fleet knob revoke_on_unseat ON), and
                             # w340/timeout40+revoke (law ON where authority
                             # NEVER breaks mid-flight — MUST re-digest the
                             # collapse cell aea8db40…: the knob is INERT
                             # unless the map unseats an in-flight task's
                             # issuer before its joule). Structural read of
                             # the STUCK condition from rows, not narrative:
                             # a revoke_task row exists? refusal gone? does
                             # the re-seated tier's next TASK now LAND? Goal
                             # REPORTED, then pinned (REVOKE_PIN). Writes
                             # out/x1_window_revoke_<stamp>/; X1_REVOKE_OK.
                             # MEASURED (out/x1_window_revoke_20261123_
                             # 145142): rover_b RELEASES the uav-issued task
                             # AT 235.0 — its first act after the half-open
                             # close, citing the delivered TASK m000107 — the
                             # wheels stop OUTSIDE the pile's radio shadow,
                             # c2's next grid TASK (240) LANDS (240.7; accept
                             # 241, work 251-291): NEVER -> goal 340, TEN
                             # SECONDS BEHIND w340's 330, with authority
                             # moved/granted/negotiated by NOBODY. The stuck
                             # condition WAS the radio blocker; check.py's
                             # five gates score the live revoke trace clean.
```

scenarios live in `scenarios/*.yaml` (s1..s5, see SCENARIOS.md for
what each tests and the agreed build order s1 → s2 → s4 → s3 → s5).

## the tools (the SEARCH; the loader is the LAW — separate folder on purpose)

```bash
python3 -I tools/find_wreck_site.py  # REAL: searches the REAL cache for
                             # wreck layouts legal under EVERY law the loader enforces —
                             # marker blind from every hover altitude AND the exact spawn
                             # plane, a real box over the marker, c2/HELLO-ring comms
                             # reach, and the SHOVE laws (the shovel's sensor plane clears
                             # the marker; the drive path never rises over it — no buried
                             # mast en route). prints verified finalists, a RECOMMEND
                             # (shortest lawful drive — a SEARCH heuristic, NOT a law),
                             # and re-verifies the SHIPPED s2_confirm40.yaml layout:
                             # "ALL LAWS PASS" (exit 0) or the failing law (exit 1).
python3 -I tools/x1_probe.py   # REAL: the x1 GEOMETRY search against the REAL cache:
                             # distances + LOS computed at the LINK's own points —
                             # radio point ground+3.5 (the world.py antenna law; this
                             # supersedes an older ground+2.0 probe point) and the
                             # sensor plane ground+2.0 — for every c2/uav leg of the
                             # x1 spots, the exact s2 blindness plane re-confirmed,
                             # drive meters, and `los sensor->marker` proving NO
                             # pre-shove lock is possible at ANY candidate spot (which
                             # is why x1 cannot end early). the tool is the SEARCH;
                             # the loader remains the LAW when the yaml loads.
python3 -I tools/x1_scoreboard.py  # REAL: the x1 comparison table, READ FROM THE
                             # DUMPS only — no re-simulation: default = the latest
                             # out/x1_<arm>_base_* per arm (pass dirs to pin a
                             # capture). prints the seven x1 metrics — completion
                             # (STALL(None) shown as such), first command, decision
                             # latency min/med/max (task row t minus the LATEST
                             # enabled_by cite that LANDED on the decider), sends /
                             # delivers / bytes, every task-outcome row COUNTED
                             # (task: / retries / timeouts / accept / reject /
                             # none_eligible / none_fix — failures and timeouts
                             # included, never hidden), world edits, and energy Wh
                             # used per agent (rows are per-tick deltas: shares are
                             # SUMS, used = battery − last wh_left) — then appends
                             # check.py's five verdicts per dir VERBATIM: the tool
                             # IMPORTS check.py, so the table can never disagree with
                             # the auditor.
python3 -I tools/experiment_package.py <run...> [--into DIR]
                             # REAL (entry 20): the PACKAGE layer — per run
                             # writes package/{events.jsonl, summary.txt,
                             # files.txt}: the key_events index (ONE law for
                             # window event shots + the card + the package),
                             # the human summary (config, grants printed HALF-
                             # OPEN + faults GROUND-labeled, goal REACHED t or
                             # NEVER, check.py's FIVE gates RE-RUN live on the
                             # rows VERBATIM, the six-ledger digest, notes
                             # ABSENT/PRESENT honesty, per-agent decisions-by-
                             # klass + energy billed/left + move/tx split +
                             # comms bytes + last msg + measured latency +
                             # event count — honest UNKNOWN rows), the hashed
                             # inventory (PNG frames INVENTORIED against
                             # isaac_manifest's demanded list — loud on a
                             # missing frame — the manifest digest pins their
                             # content instead of re-hashing pixels). 2+ runs
                             # also get compare.txt: DIGEST + WORLD fingerprint
                             # (scenario minus the authority surface and the
                             # name) per run — the x1 trio prints SAME WORLD x3
                             # (180/290/290 DIRECTLY comparable), anything else
                             # prints the differing scenario keys and warns.
                             # Exit 0 ONLY with every gate green AND every
                             # demanded frame on disk: a copy with one forged
                             # revoke_task row EXITS 1 through check.py's live
                             # forge catcher — no bypass flag exists.
python3 viz/run_charts.py <run> [--into DIR]
                             # REAL (entry 20): per-run charts into
                             # package/charts/ — a VIEW, never a second
                             # measurement (reads through check.load_run +
                             # observe.Trace ONLY): energy_wh_left (0 baseline,
                             # the position rows' own wh_left), comms_tx
                             # (fleet cumulative sent/delivered/dropped BYTES
                             # at each flow's own clock + drop x marks; per-
                             # agent tallies live in summary.txt — the table
                             # view), timeline (the key_events index on agent
                             # lanes, LINKS (measured) and GROUND TRUTH
                             # (scenario-declared) as SEPARATE lanes, authority
                             # edges as dashed verticals — the picture never
                             # blurs "the world changed" with "the agent
                             # decided"), authority_steps (the declared map
                             # replayed per klass with half-open step rings AT
                             # the edges; honestly SKIPPED with a printed
                             # reason when the policy declares no window —
                             # delegated exercises that path). Palette = the
                             # dataviz skill's default light trio, validated
                             # ALL-PAIRS before the first pixel (validator line
                             # pinned in the docstring AND re-pinned by test
                             # _run_charts; aqua's contrast WARN answered by
                             # direct labels + the summary table); the CAP is
                             # THREE — a fourth series RAISES, never a cycled
                             # hue. Prints RUN_CHARTS_OK.
```

## the gates (all CPU, deterministic, re-run after ANY change)

```bash
python3 -I -m pytest tests/ -q      # REAL (252 tests; +10 ENTRY 31 —
                                    # test_rl_train.py (the TRAINING laws:
                                    # checkpoint-format identity at DIGEST level
                                    # on ALL FIVE stages; termination law BOTH
                                    # outcome kinds — NEVER ends at the mission
                                    # clock, exactly one terminal transition;
                                    # gamma-1 NO-LEAK return decomposition; env
                                    # field-exact no-hidden-truth scan; committed
                                    # checkpoints honest + held-out EXCLUDED;
                                    # uncertainty arithmetic) + test_rl_
                                    # experiment.py (trained-arm gates + causal
                                    # law, missing-checkpoint REFUSAL, rl_arm
                                    # RUN-status honesty, label honesty; ENTRY
                                    # 30's laws stand: scenario.json equal in
                                    # EVERY field but the task_policy knob, five
                                    # gates per arm, seed law, NOT-RUN honesty
                                    # for runs without trained arms)):
                                    # 302/6 -> 306/8 ENTRY 41 (+6, NEW
                                    # tests/test_e41_hud.py: the four
                                    # HUD gates green; the caption-law
                                    # COPY cannot drift (audit cap_law
                                    # vs visual_playback._caption pinned
                                    # BOTH by source text and behavior);
                                    # audit fixture 3 rows clean incl. a
                                    # GENUINE rounding-nudge row and a
                                    # one-char caption EDIT CAUGHT;
                                    # un-PREPPED audit REFUSED; encode
                                    # --hud REFUSED copy never on disk +
                                    # sidecar maps nothing refused; --hud
                                    # copy ADDED (raw PNGs byte-identical)
                                    # + decoded-frame side-by-side/ink
                                    # check) — 4 run on system python, the
                                    # 2 ffmpeg bodies skip cleanly AND ran
                                    # FOR REAL through the isaacsim venv
                                    # on real bytes (panel ink 6860 colors
                                    # on the 1920x720 review copy).
                                    # 306/8 -> 315/8 ENTRY 41b (+9, NEW
                                    # tests/test_e41b_cine.py: the --cine
                                    # PLAN on the REAL v2_cut ledger
                                    # matches the brief's beats (wide ->
                                    # uav at the comm cut -> rover_a
                                    # through the tasking failure ->
                                    # rover_b reassignment -> SITE from
                                    # work_started through confirmed ->
                                    # wide at goal_met); EVERY cut cites
                                    # its row; tiling exact; camera math
                                    # = RECORDED rows only; HUD on the
                                    # real run carries PLAYBACK + Rule-
                                    # Based; pixels in/out; the sidecar
                                    # "caption" stays the audit target
                                    # while "hud_burned" rides beside;
                                    # compact-card cited-line + note-row
                                    # + byte-pair laws. ALSO a test FIX,
                                    # honest not quiet: test_experiment_
                                    # package hardcoded the ONE pinned
                                    # recording stamp while the packager
                                    # indexes EVERY dir (one section per
                                    # stamp) — the author's fresh 12-01
                                    # recording's REAL stills looked
                                    # like phantoms; teeth now run PER
                                    # SECTION) — 8 skips unchanged, same
                                    # list:
                                    # world LOS/camera law,
                                    # comms laws, rollout laws (capped energy,
                                    # death = frozen+silent, relay chain,
                                    # decision audit), the BRAINS battery
                                    # (test_agents.py: authority chain cites,
                                    # no-fix-no-task, relay multihop, C2 send-
                                    # time stamps, ROE rungs, continuous-vs-
                                    # cumulative confirm law, the sensor-plane
                                    # law), determinism everywhere incl. brains
                                    # on the real 778-box map and TWO FRESH
                                    # PROCESSES under different PYTHONHASHSEEDs
                                    # (the digest must not care how python was
                                    # launched), the LOADER (test_run_mission.
                                    # py: mapping laws, every refusal kind,
                                    # mini-hierarchy in yaml end-to-end, CLI
                                    # dumps), the AUTHORITY-LAW battery
                                    # (test_authority.py: the shipped map pinned
                                    # byte-for-byte, the authorized/unauthorized
                                    # holds() matrix per policy, the comms law
                                    # by SIGNATURE, the delegation split —
                                    # may_delegate answers permission and its
                                    # vocabulary never names an executor, every
                                    # config lie refuses with the right error
                                    # kind, policy: delegated re-runs a whole
                                    # mission to an IDENTICAL digest, policy:
                                    # centralized RUNS on the real yaml and
                                    # honest-STALLS (no c2<->rover link can form
                                    # on shipped radios: zero TASK rows, no
                                    # goal), maps seating a klass on an owner
                                    # no decision site implements still refuse,
                                    # s3's stub still refuses honestly) and the
                                    # AUTHORITY-BEHAVIOR battery
                                    # (test_authority_behavior.py: ONE twin
                                    # stage, different maps, TRACES compared —
                                    # the TASK moves uav->c2 under centralized
                                    # and BOTH arms finish; an adaptive grant
                                    # window moves the issuer mid-run at
                                    # runtime; an unreachable hand never
                                    # self-grants on ANY map (no TASK sent, no
                                    # work, mission waits); three maps yield
                                    # three distinct digests and each arm
                                    # replays byte-identical), the
                                    # CAPABILITY-DELEGATION battery
                                    # (test_capability_delegation.py: the NEARER
                                    # silent rover SKIPPED though its HELLO fix
                                    # is lawful; the accept handshake citable
                                    # BOTH directions (accept cites the TASK, the
                                    # ANSWER cites its q_mid, task_accepted cites
                                    # an ANSWER delivered to the requester);
                                    # declared-unarmed REJECTED ("unarmed") then
                                    # the TASK retried onto the far armed hand;
                                    # nobody eligible — DECLARED or REACHABLE —
                                    # waits with ONE none_eligible row and zero
                                    # TASKs; capability ACCEPTS while a grant
                                    # window's refusal blocks the shove in ONE
                                    # trace; the centralized arm delegates by
                                    # capability too; every arm replays
                                    # byte-identical), the DISCOVERY-RESPONSE
                                    # battery (test_discovery_response.py: the
                                    # radio-first contact is TASKed AS the outdated
                                    # fix it is — stale_s inside the tasker's own
                                    # window, cap on the payload, the accepting hand
                                    # cites the delivered TASK; knob off -> ONE
                                    # none_fix wait then a CLEAN fresh task, no
                                    # doomed order; a never-HELLOed hand gets ZERO
                                    # orders on the air; a busy hand's honest NO ->
                                    # the reject cites the delivered ANSWER, ban +
                                    # same-tick re-pick, and the refused rover never
                                    # complies the job it declined; ttf scored
                                    # incl. the never-commanded arm (command_s
                                    # None + the wait row naming why); the shipped
                                    # s4 yaml on the REAL map: radio-first chain,
                                    # c2 deaf until the cut ends, zero edits, the
                                    # file double-runs to one digest), the
                                    # X1-COMPARISON battery
                                    # (test_x1.py: the three yamls are ONE body
                                    # except the authority: block — pinned on the
                                    # PARSED dicts; centralized: c2 tasks at
                                    # t=20.0, ZERO uav assignment acts, goal
                                    # 180.0; delegated: the doomed nearest-first
                                    # task at 92.0 rides TWO undelivered TASK
                                    # sends (payload-equal, mints NEW mids — the
                                    # comms mid quirk pinned in the helper),
                                    # retry 112.0, timed_out 132.0, re-pick onto
                                    # rover_b the SAME step, goal 290.0; the
                                    # knob-STRIPPED delegated twin pends forever:
                                    # goal None, a pinned stall not a hidden one;
                                    # adaptive: the grant window hands c2 back at
                                    # 235, its t=240 TASK DELIVERS 245.6 after
                                    # the shove reopens the LOS, ONE work_start
                                    # and ONE world edit, goal 290.0; every arm
                                    # double-runs to ITS pinned digest, and the
                                    # three digests are pairwise distinct), the
                                    # FULL-SWEEP battery (test_x1_sweep.py: all
                                    # 30 cells re-run — every axis goal time,
                                    # the centralized arm's INERT digests under
                                    # age*/timeout*, medlat/tx monotonicities,
                                    # and the charts gate on the same dir), the
                                    # GRANT-WINDOW battery (test_x1_window.py,
                                    # 1->3 tests entries 16+17: the
                                    # falsification contrast pinned — the
                                    # two scenario yamls differ at EXACTLY the
                                    # window-end leaf (tool-gated parity),
                                    # baseline adaptive/timeout40 re-digests
                                    # 3723de5d… with goal None while the w340
                                    # variant lands 330, the ONE row inverting
                                    # at 245 (refused_work_ok -> work_start,
                                    # the rover's OWN note naming
                                    # issuer_holds_work_action False/True),
                                    # c2's rescue TASKs never landed in the
                                    # baseline, the seats replayed at
                                    # 172/235/245, and the variant's six
                                    # ledgers BYTE-IDENTICAL to the delegated
                                    # timeout40 reference aea8db40…; PLUS the
                                    # band pinned — all six win{200,220,235,
                                    # 244,245,260} goals, the win235 in-band
                                    # anchor re-digesting the entry-15 cell,
                                    # the half-open seat replay uav@244.999/
                                    # c2@245.0 for win245 with the refusal AT
                                    # 245.0 vs uav@245.0 work_start for win260,
                                    # c2's mid-drive landing at the low ends
                                    # vs never-landing at 235; PLUS the
                                    # revocation pinned — baseline preserved
                                    # (refusal 245, no revoke row), the ONE
                                    # revoke_task row at 235.0 citing the
                                    # delivered TASK, no refusal and work
                                    # starting 251 once released, c2's TASK
                                    # LANDING only in the revoke cell, goal
                                    # pair None/340, the w340+revoke cell
                                    # INERT (zero revoke rows, digest
                                    # aea8db40…), and check.py's FIVE gates
                                    # run on the live revoke dump), the
                                    # WRECK battery (test_s2.py:
                                    # wreck+shovel laws refuse a lying yaml;
                                    # the push is once, PAIRED and ledgered;
                                    # 400 work rows bill EXACTLY 80 Wh; both
                                    # eyes open within one poll each and hold
                                    # their own saw+40 locks; delete the work
                                    # block -> NOTHING in the world moves;
                                    # double digest), and the FIVE GATES
                                    # (test_check.py: clean s1 AND clean s2
                                    # pass all five; every gate catches its
                                    # tampering — incl. a world_edit with no
                                    # paired work_done decision), and the ISAAC
                                    # BRIDGE (test_isaac.py: claims->captures
                                    # law, the full pixel-audit verdict matrix
                                    # incl. tamper + missing frame, render_
                                    # playback COMPILES without pxr — its isaac
                                    # imports sit inside main() only — and the
                                    # EULA stays in run.sh, nowhere else — plus
                                    # the LAW-CHECK probe (entry 19: pytest runs
                                    # isaac/render_playback.py --law-check under
                                    # the batch's OWN venv python: EXECUTES
                                    # law_world on an in-memory stage, MEASURES
                                    # the occluder cubes' REAL corners onto their
                                    # AABBs — the cause of the audit failure;
                                    # skips cleanly without the venv, and an
                                    # always-on text pin keeps TRANSLATE listed
                                    # before SCALE in the occluder block), and
                                    # the KEYBOARD-INVOKED battery (entry 18,
                                    # test_visual_keyboard.py: the SHIPPED
                                    # on_key EXTRACTED via ast from the real
                                    # file — never a copy — INVOKED with
                                    # representative events (KEY_REPEAT first
                                    # — the line that killed every key in the
                                    # FOURTH stream session — then RELEASE,
                                    # CHAR, and a PRESS for every bound key
                                    # incl. TAB/I/L/V/C/SPACE/Q on BOTH
                                    # shutdown paths), fake isaac modules in
                                    # sys.modules ONLY (no kernel, no GPU, no
                                    # Isaac launch), plus the compiler-
                                    # mechanism pin: on_key's co_varnames
                                    # must not hold `carb`, `carb` stays a
                                    # co_freevar — proven RED by re-injecting
                                    # the bare `import carb.app` VERBATIM
                                    # raising the author's UnboundLocalError;
                                    # entry 20 adds the M presses — toggle
                                    # order, re-show over a clean cut, the
                                    # exact set_visible calls).
                                    # the PACKAGE + CHARTS battery (entry 20:
                                    # test_experiment_package.py — the PINNED
                                    # adaptive arm's whole package (goal/digest/
                                    # billed 85.405/half-open grants/PERMANENT
                                    # fault/notes-ABSENT lines; index kinds +
                                    # GROUND labels + pinned moments 235/245/
                                    # 290; index byte-identical on re-run; the
                                    # frame inventory with NOTHING missing),
                                    # the FORGED revoke_task copy -> exit != 0
                                    # citing revoke_on_unseat, and the trio
                                    # compare -> SAME WORLD x3 under ONE world
                                    # fingerprint; test_run_charts.py — the
                                    # validated trio hexes re-pinned with the
                                    # validator line, a 4th series FAILS the
                                    # cap, four charts on the pinned dir with
                                    # sizes + the series colors actually ON
                                    # the canvas, delegated's no-window seat
                                    # chart SKIPPED-with-reason not drawn;
                                    # entry-20 pins INSIDE test_observe (split
                                    # (83.585, 1.82, 85.405), c2 the None-
                                    # triplet, card labels) and test_isaac
                                    # (card_lines + key_events through Mission
                                    # on the PINNED batch dirs, deterministic
                                    # across fresh loads); entry 21 adds the
                                    # POSITION-LAW REGRESSION on the real
                                    # batch frames — the uav t=100.66 phantom
                                    # pinned (whole-frame blob 45 == the audit
                                    # disagreement), centered window 0, center
                                    # grey, rover_b t=245 centered 144, aim
                                    # premise asserted on all 22 captures, a
                                    # moved aim FAILS AUDIT PREMISE MOVED —
                                    # skipping cleanly where the gitignored
                                    # frames are not local); entry 23 adds the
                                    # VIDEO battery (test_encode_video.py, 5:
                                    # the OFFLINE encoder EXECUTED end-to-end
                                    # on SYNTHETIC recordings — mixed frame
                                    # sizes letterboxed onto ONE canvas, a
                                    # PAUSE hold and a SEEK survive into the
                                    # sidecar MEASURED (pause_holds 1,
                                    # seek_steps 1, sim_dt min -4.0 — the
                                    # non-constant interval the author refused
                                    # to paper over), event STILLS stay out of
                                    # the video frames, b"avc1" in the bytes
                                    # proves H.264, a missing PNG NAMES itself
                                    # and leaves NO partial mp4, --sim-paced
                                    # REFUSES a non-monotonic ride then
                                    # --segments splits AT the seek, chapters
                                    # embed "sight @ t=12"; the execution
                                    # tests skip CLEANLY where no ffmpeg
                                    # resolves — the imageio-ffmpeg wheel is
                                    # how this box got an encoder WITHOUT
                                    # sudo) + the package's video-line BOTH
                                    # directions (test_experiment_package:
                                    # mp4+sidecar -> frames@fps/span/dt lines,
                                    # mp4 WITHOUT sidecar -> "mapping is
                                    # UNKNOWN here", no mp4 -> UNKNOWN + the
                                    # ONE encode command); test_observe +
                                    # test_isaac pin the sectioned card
                                    # (== MISSION .. == ENERGY & DATA == in
                                    # order, the mission line ANSWERING AT t)
                                    # IN PLACE — no new test.
python3 -I isaac/manifest.py        # REAL: gate — ISAAC_MANIFEST_CHECK_OK (15 items; 13->15 ENTRY 24, the STAGE-B live_eye_t overlay — edit_t == the sim's saw t -> the plan is BYTE-IDENTICAL to the shipped one (a Δ=0 live run demands NOTHING new: proved on the real arm, out/x1_adaptive_live_d0's plan == the pinned adaptive plan), and an EARLIER live edit (100 < 125) moves the evidence controls BEFORE the shove + rides the [edit..saw) zone as RESOLVE-WITNESS resolvable samples (pixels from the LIVE pose painting the sim's reaction before the fed belief lights) — and the FOUR pinned manifests REBUILD digest-equal at 22 captures: the shipped evidence plans provably untouched):
                                    # credited windows sampled exactly saw..confirmed
                                    # every 10 s; controls strictly pre-saw; marker z
                                    # IS ground+0.6; yaw = atan2 of the motion, carried
                                    # across stops, NEVER invented for a hover; digest
                                    # stable x2; the stage path derived from the cache;
                                    # + the 778 occluder boxes in numpy-load order and
                                    # each one's real obs_name (the trap-4 swap: the
                                    # renderer hides THAT mesh prim and stands the
                                    # law cube in the box's AABB; the Pad_H6 cite in
                                    # the gate = the box that contains s2's marker).
python3 -I isaac/pixel_audit.py     # REAL: gate — PIXEL_AUDIT_CHECK_OK (18 items; was 7
                                    # until entry 21, 12->14 entry 22, +4 entry 27): the total verdict
                                    # matrix — blob/ resolvable ok, tiny blob/resolvable
                                    # FAIL, blank/ control ok, blob on a control FAIL
                                    # (that is the geometry-lying catch), missing frame
                                    # FAIL, the blob measurer, the px law — PLUS the
                                    # POSITION law: the off-center RUST LEAK REPRODUCED
                                    # (whole-frame law counts it, center-window law
                                    # ignores it and the control AGREES), a centered blob
                                    # counts EVEN rust-hued (position wins, not hue),
                                    # aim_at != marker pos FAILS LOUDLY (AUDIT PREMISE
                                    # MOVED) — and since entry 22 the ONE MARKER LAW:
                                    # centered_marker is the full face (size + bbox),
                                    # blob_maxdim its scalar face, the two PINNED equal,
                                    # so the audit and the stage-A observer (isaac/
                                    # isaac_observations.py) can never disagree about
                                    # one frame — AND SINCE ENTRY 27 the RENDERER'S
                                    # OWN evidence-quality ledger: convergence_rows()
                                    # reads isaac/render_convergence.jsonl (written by
                                    # render_playback per capture); a WARM_NOT_CONVERGED
                                    # capture is scored UNRESOLVED — FAIL — from the
                                    # LEDGER BEFORE pixels (a stale render-state frame
                                    # proves NEITHER resolvable nor blind); converged=
                                    # True or NO ledger (pre-warm-law render) judges
                                    # from pixels as always — convergence is never
                                    # invented from absence.
python3 -I isaac/isaac_observations.py
                                    # REAL: gate — ISAAC_DETECTIONS_CHECK_OK (25 items;
                                    # 17 until entry 27, +7 for the render-unconverged
                                    # chain, +1 entry 28: zero-capture derive writes
                                    # THREE EMPTY files — never a bare blank line)
                                    # NEW 2026-11-23 (entry 22, §12.6 STAGE A): the
                                    # pixel->OBSERVATION law on synthetic frames — FIVE
                                    # honest verdicts (detected / not_detected /
                                    # below_min_px = insufficient image evidence /
                                    # unavailable = missing demanded frame /
                                    # premise_moved; +SIXTH entry 27:
                                    # render_unconverged = the renderer's ledger says
                                    # WARM_NOT_CONVERGED — REFUSED before pixels, no
                                    # blob/sha/verdict, skipped in brackets, no
                                    # candidate, compare row RENDER_UNCONVERGED) —
                                    # derived from PIXELS ONLY
                                    # (cap["expect"]/px_pred never enter a verdict —
                                    # the claim must never contaminate the witness);
                                    # AGREE both directions; the THREE FORGERY classes
                                    # each FAIL the run (painted control -> DISAGREE +
                                    # the failure TRACKS the pixels when restored;
                                    # missing frame -> unavailable named; moved aim ->
                                    # the audit's own AUDIT PREMISE MOVED words); the
                                    # TIMING law: first isaac positive == sim saw row,
                                    # flip bracket (last non-positive, first positive]
                                    # CONTAINS the sim's edit t, contact REPORT shares
                                    # the saw act, measured +0.4 s delivery latency,
                                    # the 40 s dwell law NAMED; candidate REPORTs
                                    # mirror agent.py's payload keys and comms.py's
                                    # byte formula, UNROUTED (to:null, mid:null) —
                                    # stage A feeds NO brain; ledgers + scenario +
                                    # manifest byte-frozen after a run; re-derive is
                                    # byte-identical. pytest +1 runs it on the PINNED
                                    # REAL frames (adaptive arm: 22 observations, 10
                                    # detected / 12 not_detected, 22 AGREE, rover_b
                                    # t=245 blob 145, uav t=100.66 blob 0 — the rust
                                    # phantom stays scenery — bracket (243, 245]
                                    # contains edit 245, candidate bytes == the LIVE
                                    # comms law; skips cleanly without the gitignored
                                    # frames).
python3 -I isaac/isaac_observations.py out/<dir>
                                    # REAL (CPU): STAGE A per arm — derive + compare,
                                    # writes ONLY isaac/{observations,
                                    # observation_compare,observation_candidates}
                                    # .jsonl; prints per-capture AGREE/DISAGREE + the
                                    # per-agent TIMING story + the scope honesty line;
                                    # exit 0 only with ZERO disagreements/unavailable/
                                    # premise-moved. MEASURED VERDICT 2026-11-23 on the
                                    # four 193341-batch arms: ISAAC_DETECTIONS_OK
                                    # 22/22 EACH (88/88), detected 10 / not_detected 12
                                    # per arm, 0 below-min_px, 0 unavailable, first
                                    # positive == sim saw for BOTH camera agents, every
                                    # sim flip inside the pixel bracket.
python3 -I isaac/offline_batch.py --self-check
                                    # REAL: gate — OFFLINE_BATCH_CHECK_OK (9 items): the GPU-session
                                    # driver's laws WITHOUT a GPU (stub renderer): preflight REFUSES a
                                    # drifted manifest and renders NOTHING; a renderer crash and a hang
                                    # are RECORDED without stranding the batch; a hung renderer is
                                    # KILLED at timeout_s; incomplete runs name the exact unpainted
                                    # frames; exit flips 0 only when every demanded frame exists.
python3 -I isaac/batch_check.py --self-check
                                    # REAL: gate — BATCH_CHECK_CHECK_OK (11 items; 7 since
                                    # entry 21, +4 entry 27): the after-the-GPU checker on a synthetic
                                    # honest batch: passes clean; a FORGED control blob, a deleted frame,
                                    # an x1 env-drift and a WARM_NOT_CONVERGED row in the renderer's
                                    # render_convergence.jsonl all FAIL it (the last as an UNRESOLVED
                                    # capture, named PER DIR in the report — stale render state never
                                    # counts as a trustworthy positive or negative; no ledger = a
                                    # pre-warm-law render, REPORTED, never guessed) — the cross-arm probe on
                                    # identical capture lists catches the one-sided forgery AS A
                                    # VERDICT FLIP (blob >= min_px in one render, not the other;
                                    # px jitter <= a few px at the AA boundary between render
                                    # sessions is REPORTED evidence, not a failure). the synthetic
                                    # captures carry aim_at because the audit now REFUSES a
                                    # capture that declares no aim at all.
$V/bin/python isaac/render_playback.py --law-check
                                    # REAL: gate — LAW_CHECK_OK (16 items; 8
                                    # since entry 19 + warm-law items since
                                    # entry 27, RETOOLED by entry 28's MEASURED
                                    # failure modes: raw-pixel noise never
                                    # settles but the marker VERDICT does;
                                    # byte-identical consecutive fetches never
                                    # certify agreement (sha per step); an
                                    # entry-27 false-blind first frame is
                                    # outlived; an oscillating verdict says
                                    # NOT-CONVERGED LOUD at the cap; every
                                    # step's numbers recorded; ENTRY 29's
                                    # DEAD-FEED items: a feed frozen on
                                    # identical reads is NAMED by the
                                    # TRAILING run (192426's rows said
                                    # verdict_never_agreed while the verdict
                                    # agreed 30x and the FEED had died — a
                                    # never-written all-zero buffer,
                                    # byte-identical across render sessions),
                                    # stops EARLY at WARM_DEAD_FEED_READS 4
                                    # after the renderer's ONE render-product
                                    # rebuild (rides the ledger as
                                    # feed_rebuilt), and a feed that dies
                                    # AGAIN ends in the named refusal — never
                                    # a wake loop, never the silent cap) NEW
                                    # 2026-11-23 (entry 19; $V = the batch's own
                                    # venv — venv_python in isaac/offline_batch.
                                    # json — pxr ONLY: in-memory stage, no
                                    # isaacsim import, no Kit kernel, no GPU, no
                                    # Isaac launch, runs with strata UP). the
                                    # 2026-11-23 batch audit failed EVERY
                                    # pre-clear control (11/22, 11/22, 8/22,
                                    # 9/22) because law_world LISTED occluder
                                    # ops [Scale, Translate] — pxr POST-
                                    # multiplies, so the TRANSLATE acts FIRST
                                    # and the scale then multiplies the CENTER:
                                    # all 778 law cubes landed at center×size,
                                    # ~10x off-map, occluding NOTHING. this gate
                                    # EXECUTES the shipped law_world/law_visible
                                    # and MEASURES the REAL local-transform
                                    # corners: both occluder cubes EXACTLY on
                                    # their geom_npz AABBs, the marker at
                                    # pos±size/2 (eps 1e-4 there — the translate
                                    # rides Gf.Vec3f = float32), the EARLIEST
                                    # edit t wins per box, boxes STAND below the
                                    # shove and the shove's OWN t is the CLEAR
                                    # side, markers never toggled. RED-VERIFIED:
                                    # re-injecting the bug order fails exactly
                                    # the 2 occluder-corner checks (2/8). pytest
                                    # runs this same probe (test_isaac.py, skips
                                    # without the venv; an always-on op-ORDER
                                    # pin holds TRANSLATE listed before SCALE).
python3 -I isaac/replay_law.py      # REAL: gate — REPLAY_LAW_CHECK_OK (30 items;
                                    # 30->44 ENTRY 41 — the FULL mission-
                                    # control HUD law (DESIGN 12.9.19):
                                    # scenario line (id/variant/horizon),
                                    # objective + the run's declared
                                    # confirm_required, STATUS (SUCCESS /
                                    # FAILED w/ SHUTDOWN t+Wh / NEVER-ENDED
                                    # / running — precedence pinned),
                                    # net line (links_at + last non-HELLO
                                    # deliver), verify lines (saw/confirmed
                                    # rows + REPORT sends + required N per
                                    # site), timeline (key_events "crossed:"
                                    # / "ahead:"), per-agent lines now
                                    # carry pos=(x,y) + cap + a SHUTDOWN
                                    # marker; engine_note THREE sourced tiers
                                    # (scenario block verbatim / PARENT
                                    # GRID results.json row / run-dir name,
                                    # NEVER a guess about a model) — the
                                    # REAL-dir pins: x1_adaptive_base@250,
                                    # v2_cut@310 SUCCESS required 2,
                                    # v2_blind_r@400 NEVER-ENDED)
                                    # 21->25 on the KNOWLEDGE view, entry 14;
                                    # 25->30 entry 20 — card_lines + key_events
                                    # through the Mission (the window's M overlay
                                    # and event screenshots FETCH these; the
                                    # mission never re-derives a fact): event-
                                    # index merge/sort on synthetic dirs, ghost
                                    # rows surface, NO world_edits -> NO
                                    # debris_cleared (the index never fabricates),
                                    # faults GROUND-labeled + "permanent", the
                                    # declared-window re-seat pair 10/235 via
                                    # map_at ±eps, LEDGER FUTURE labeling,
                                    # "PLAYBACK" NOT inside the card,
                                    # determinism across fresh loads) NEW 2026-11-22:
                                    # the VISUAL mode's HUD law (CPU): task chains rebuilt ONLY from
                                    # msg facts (TASK send -> deliver -> ANSWER citing q_mid -> the
                                    # hand's accept/reject CITING the mid) with handoff windows so a
                                    # re-tasked hand+site never bleeds rows across handoffs; missing
                                    # links say NONE; nothing after t shows early; the authority
                                    # seat named is the run's OWN dumped map's map_at(t); faults,
                                    # edits, goal, mode+wh ride their own rows; HUD text
                                    # deterministic; the PLAYBACK honesty line rides every render.
python3 -I isaac/cine_law.py --self-check
                                    # REAL: gate — CINE_LAW_SELFCHECK_OK (37
                                    # items) ENTRY 41b NEW — the REVIEW-
                                    # CAMERA law (DESIGN 12.9.19c): the
                                    # edit plan comes ONLY from the run's
                                    # key_events (wide at the FIRST
                                    # authority_change/mission_complete,
                                    # FOLLOW the hand an order NAMED —
                                    # even the dead one, so the tasking
                                    # FAILURE is watchable; SITE shot at
                                    # work_started/debris_cleared/discovery/
                                    # confirmed, STICKY through edges that
                                    # would yank the view off the work;
                                    # comms rows follow a cam agent among
                                    # the endpoints, preferring whoever is
                                    # already in shot; <5 s candidates
                                    # refused, the shot PERSISTS — the
                                    # crossed row still rides the HUD band
                                    # + events.jsonl); fit_wide over the
                                    # LEDGER's action fit, not stage
                                    # bounds; cam_basis/project MIRROR
                                    # render_playback.look_at_orient (the
                                    # --gfx-check EXECUTES the mirror);
                                    # hud_texts = 3 slim rows + event
                                    # band, PLAYBACK+engine is ROW 1;
                                    # a PIXEL pass (center untouched,
                                    # amber honesty ink, tag ink in/out);
                                    # the REAL v2_cut-ledger beats pinned
python3 isaac/visual_playback.py --self-check
                                    # REAL: gate — VISUAL_PLAYBACK_CHECK_OK (48
                                    # items; 51->58 ENTRY 41b — --cine:
                                    # ONE added camera /PlaybackCams/cine
                                    # driven per segment (THE CAMERA
                                    # MOVES; THE ROBOTS DO NOT — poses
                                    # ONLY from pose_at rows, every cut's
                                    # why cites its row, the whole plan
                                    # rides meta.json); COMPOUND bodies
                                    # (uav quadrotor; rover chassis+
                                    # cabin+forward BLADE = the push
                                    # specialist recognizable by its
                                    # tool; c2 post+mast) on ONE heading
                                    # Xform, subtree-hide law kept;
                                    # projected name tags; stated SIM
                                    # cadence --cine-dt; "hud_burned"+
                                    # "seg" sidecar keys while "caption"
                                    # stays the 4x110 audit target; meta
                                    # "cine" block; WITHOUT --cine the
                                    # byte law is UNMOVED — plus two
                                    # WHITESPACE-PIN FIXES (a pin that
                                    # breaks on INDENTATION tests the
                                    # formatter, not the law);
                                    # 48->51 ENTRY 41 — --offscreen:
                                    # headless SimulationApp for REVIEW
                                    # recordings with NO display (this box
                                    # has none — GDM greeter only); the
                                    # unattended END law (offscreen session
                                    # ENDS on its own, meta clean_exit true,
                                    # frames counted) + single-app + no_hud-
                                    # decided-once pins;
                                    # 47->48 ENTRY 26 — every
                                    # recording's meta.json now NAMES its
                                    # DECISION ENGINE (presentation.
                                    # ENGINE_LABEL + per-agent engine_fields
                                    # from the SAME module the cards read):
                                    # no screenshot dir can be presented
                                    # without its engine provenance —
                                    # deterministic python, NOT LLM/RL, and
                                    # isaac eyes labeled EVIDENCE, not
                                    # models; 45->47 ENTRY 25 — the EVENT-STILL
                                    # CALLOUT BAND: every event shot burns the
                                    # RECORDED event text (presentation.
                                    # event_callout = key_events law, never
                                    # invented reasoning) in a BOTTOM band —
                                    # caption band TOP + callout band BOTTOM,
                                    # the CAMERA CENTER stays clear; helper
                                    # called EXACTLY once, at the event-shot
                                    # site — routine footage stays clean; and
                                    # meta.json gains the --present handoff
                                    # line (spelled in PARTS so the encode-
                                    # handoff count pin stays EXACTLY 3); 6->9 on
                                    # API drift from run 1, 9->12 on the LIFECYCLE bug from run
                                    # 2, 12->17 on --stream, 17->22 on the VIEW laws from the
                                    # first stream sessions, 22->25 on the Gf CRASH law from
                                    # the second stream session, all the SAME day; 29->34
                                    # entry 20 — the M pins (BOUND_KEYS + the
                                    # research flag), ONE overlay TWO texts (HUD
                                    # or card, both FETCHED through replay_law ->
                                    # observe, the window never authors a HUD
                                    # fact), the event law (key_events fetch,
                                    # capture_event, the sidecar's row_t beside
                                    # the frame's crossing t, meta event_shots)
                                    # and the caption law counted EXACTLY twice:
                                    # routine frame + event shot burn the SAME
                                    # 4-line PLAYBACK caption; 34->45 ENTRY 23 —
                                    # the READABLE-CAPTION law (burn now runs
                                    # through _burn_caption: TrueType at
                                    # max(12, width//40), getlength-wrapped,
                                    # max 6 rows over a black band — the fixed
                                    # 16 px PIL DEFAULT bitmap font at 640 px
                                    # frames was the author's "tiny yellow
                                    # text" complaint; the EXACTLY-twice burn
                                    # pin is re-ANCHORED to the CALL sites by
                                    # indentation so the def line can never
                                    # count as a call), BOTH CLOCKS in every
                                    # rec_step row (frame t + wall — the
                                    # encoder needs the real capture tempo;
                                    # the sim rows stay the TIME law), the
                                    # EVENT-SHOT law (capture_event(batch): ONE
                                    # shot per crossing batch — 15 pixel-
                                    # identical twins at one comms_restore
                                    # were the old bug — shot from the EVENT
                                    # AGENT's OWN eye cam when one exists, the
                                    # sidecar names the view and marks
                                    # shares_shot twins, own_vis applies to the
                                    # SHOT view and restores), the key_event
                                    # sidecar rows FINALLY LABELED (entry 20
                                    # wrote {kind: key_event, **e} — e's own
                                    # kind OVERWROTE the label, so the real
                                    # recordings carry 45 UNLABELED rows and
                                    # grep key_event = 0; entry 23 writes
                                    # {**e, kind: key_event, event_kind:
                                    # e[kind]} — the source-pin was green the
                                    # whole time, the OUTPUT was the tell), the
                                    # encode handoff NAMED three times (the
                                    # meta.json encode line + the recording
                                    # print + the isaac/encode_video.py
                                    # existence pin x3), --rec-res default
                                    # 960 (640 was UNDER-sampling the 960/1920
                                    # rigs AND shrinking the caption font),
                                    # --hud-font, and the --present-light
                                    # GATE (default 0 = the map's OWN lighting
                                    # rides untouched; the presentation aid
                                    # NEVER touches camera geometry — the
                                    # measured sun-4000/dome-1000 forensics
                                    # say the dark POVs are the WORLD): the window
                                    # file's CPU laws WITHOUT a GPU:
                                    # the stage/camera/material math is IMPORTED from
                                    # render_playback (law_world/law_visible/look_at_orient/
                                    # preview_material — never redefined here), the mission truth
                                    # comes from isaac/replay_law only, the honesty line is in
                                    # the code, a burned caption can never escape saying
                                    # PLAYBACK — PLUS Label.text (no model path in this build),
                                    # the installed keyboard law (get_default_app_window +
                                    # subscribe_to_keyboard_events; the old pair must NEVER
                                    # return), ONE close call in main() on every path, the
                                    # LIFECYCLE law (the update call is a STATEMENT, exactly one,
                                    # its truthiness NEVER tested — this build's update() returns
                                    # None; the loop lives on is_running alone; the ONLY quit is
                                    # Q/Esc), the CLOCK law (one frame's dt is clamped — a
                                    # warmup freeze can never teleport the timeline),
                                    # SESSION_ENDED COMPLETE/NOT-COMPLETE + STAYS OPEN
                                    # logging, and the STREAM laws: the ext is ENABLED with
                                    # settings landing first (never a self-built server,
                                    # never self-fed frames — one picture law), the client
                                    # connect/disconnect events gate a PAUSED start (the
                                    # wait is DROPPED, never hung, if detection drifts),
                                    # and ONE device-agnostic keyboard subscription (filtered
                                    # to DeviceType.KEYBOARD) answers local AND streamed
                                    # keys — the app-window keyboard is fallback only. The 5
                                    # VIEW-law items pin the fixes for the first stream
                                    # sessions' two complaints: own_vis hides the viewer's OWN
                                    # markers in its eye view (the eye cam sits INSIDE its own
                                    # single-sided sphere = those black screens); the overhead
                                    # frames the ACTION box (act_x0.. + fit_z), not the stage
                                    # bounds; F-follow rides the SAME scripted overhead ops;
                                    # beacons at the scenario's OWN task_cap sites (never an
                                    # invented position); amber DebrisMat paint + one shouted
                                    # [edit] line per cleared edit time. The 3 NEWEST items
                                    # pin the Gf CRASH law: NO axis-angle Gf.Quatf in the
                                    # window code (these bindings have NO such ctor — it
                                    # killed the second stream session at apply()'s first
                                    # frame); ONE heading law (cone_orient, called with the
                                    # SAME degrees-yaw stream the eye cams ride, spelling
                                    # only ctor-verified installed calls); and --gfx-check
                                    # exists AND can never launch Isaac (pxr-only body: no
                                    # SimulationApp, no isaacsim, no carb). The 4 NEWEST items
                                    # pin the OBSERVABILITY laws (entry 14): TAB focus + V
                                    # clean view join the SAME device-agnostic keyboard law
                                    # (and BOUND_KEYS, so --ui-check validates their NAMES
                                    # against the installed enum before any GPU session); the
                                    # knowledge panel + merged feed are CALLED from the window
                                    # but DERIVED in replay_law -> observe (the window never
                                    # re-derives beliefs — it stays a painter); clean view
                                    # flips the OVERLAY only (the burned caption law in
                                    # rec_step is untouched, so a clean-view recording still
                                    # shouts PLAYBACK); and the recording grows an events
                                    # sidecar (per-frame caption rows + the merged feed +
                                    # ledger counts in meta.json — a future video carries its
                                    # event record in the ledgers' own words).
python3 -I isaac/encode_video.py --self-check
                                    # REAL: gate — ENCODE_CHECK_OK (13 items; 9->13
                                    # 13->18 ENTRY 41 — --hud: the MISSION-
                                    # HUD review copy video_hud.mp4 = per-
                                    # frame SIDE PANEL (presentation.
                                    # render_hud_panel/compose_hud_copy —
                                    # side-by-side, never an overlay; equal-
                                    # height refusal) whose text replay_law
                                    # re-derives at EACH frame's recorded
                                    # sim t; REFUSED when the run dir was
                                    # never PREPPED (no isaac_manifest) —
                                    # never a panel of invented fields;
                                    # sidecar gains hud_out + video_t_hud
                                    # + per-copy card rows (intro_hud.png
                                    # etc — a shared cards/intro.png would
                                    # orphan the other copy's index row);
                                    # separate pres/pres_hud tmp dirs
                                    # (--present AND --hud run the builder
                                    # TWICE — the real first run crashed
                                    # the shared makedirs)
                                    # ENTRY 25: --present writes cards/ +
                                    # video_presented.mp4 as an ADDED copy — the
                                    # raw mp4, the PNGs and events.jsonl stay
                                    # byte-identical (pinned by test); ONE
                                    # sidecar, BOTH mappings (video_t raw +
                                    # video_t_presented = (lead_in+idx)/fps +
                                    # card rows labeled NOT footage); cards
                                    # painted by the SHARED text laws, labeled
                                    # PREVIEW CARD - not footage; presented
                                    # chapters SHIFT by the card lead-in and
                                    # gain TITLE/CLOSING entries — pausing at an
                                    # event chapter lands on the SAME ledger-
                                    # frame in both copies) NEW
                                    # 2026-11-24 (entry 23 — THE MISSING STEP:
                                    # every GPU session recorded PNG sequences
                                    # and the header itself said "encode later
                                    # with ffmpeg if wanted" — NOTHING ever
                                    # encoded, so R produced screenshots and NO
                                    # playable video. the author asked for the
                                    # SMALLEST reliable offline step, NOT a new
                                    # recording system; this is ONE CPU tool
                                    # that READS a recording dir AS-IS and
                                    # writes video.mp4 + a frame->sim-time
                                    # sidecar; the six ledgers, the playback
                                    # laws, the audited evidence and the
                                    # streaming stack UNCHANGED): the ffmpeg
                                    # RESOLUTION order (--ffmpeg arg, $FFMPEG,
                                    # PATH, then the imageio-ffmpeg WHEEL —
                                    # that wheel, pip-installed into the user
                                    # env WITHOUT sudo, is how this box got a
                                    # static ffmpeg n9.0.2 with libx264); the
                                    # frame filter (kind == frame AND no
                                    # event_kind — event STILLS are evidence,
                                    # not video frames); the HONESTY stats
                                    # (monotonic / pause_holds / seek_steps /
                                    # sim_dt min-max-median MEASURED from the
                                    # rows — the author's law: NO constant-
                                    # interval claim when frames rode uneven
                                    # times); the per-frame sidecar rows
                                    # (idx, frame, t, view, video_t, wall_s
                                    # when present — pause the VIDEO, read
                                    # the LEDGER); capture-order mode = one
                                    # constant VIDEO fps (the encoder's OWN
                                    # tempo, labeled as such) with chapters
                                    # from the key_event rows ONLY when
                                    # monotonic — REFUSED loudly otherwise;
                                    # --sim-paced rides the SIM clock via the
                                    # concat demuxer's per-entry duration and
                                    # REFUSES a non-monotonic ride unless
                                    # --segments splits AT the seek; mixed
                                    # frame sizes letterbox onto ONE canvas
                                    # (the entry-13 rigs differ 960 vs 1920 —
                                    # never a resize of the EVIDENCE, the
                                    # source PNGs ride untouched); holes FAIL
                                    # LOUDLY naming each missing PNG, no
                                    # partial mp4; H.264 pinned (libx264/
                                    # yuv420p/+faststart, and the pytest
                                    # battery finds b"avc1" in the real
                                    # bytes). EXECUTED on the REAL 331-frame
                                    # 20261123_221210 recording (adaptive,
                                    # sim t 37.2 -> 399.3, dt 1.0-3.316 NON-
                                    # constant MEASURED): 6.6 MB H.264 mp4 on
                                    # a letterboxed 1280x720 canvas + 331
                                    # per-frame sidecar rows + chapters).
                                    # RE-EXECUTED 2026-11-24 (entry 25) with
                                    # --present on the SAME recording:
                                    # python3 -I isaac/encode_video.py <rec>
                                    # --fps 10 --present -> cards/intro.png +
                                    # cards/outro.png (title: scenario/agents/
                                    # mission/authority/comms/success; closing:
                                    # outcome + resources + baselines + model
                                    # block — every field a row citation or
                                    # UNKNOWN with reason) + video_presented
                                    # .mp4 40+331+40 frames @ 10 fps = 41.1 s,
                                    # 23 chapters (TITLE + CLOSING + the same
                                    # callout chapters shifted by the 40-frame
                                    # lead-in); video.mp4 and every evidence
                                    # byte UNTOUCHED).
python3 -I isaac/presentation.py    # REAL: gate (no args) — PRESENTATION_CHECK_
                                    # OK (10 items; 8->10 ENTRY 26 — the
                                    # FP_STRIP mirror grows: a live dir's
                                    # isaac/live_seam/verification knobs +
                                    # variant LABEL ride OUT of the world
                                    # fingerprint (a cell is a stamped DATA-
                                    # variant of its parent; the verification
                                    # policy is a POLICY surface like
                                    # authority), while world/sites/fleet/
                                    # faults/clocks stay IN — a fault cut
                                    # leaves the family honestly; and the
                                    # decision-engine TEXT law: ENGINE_LABEL
                                    # Rule-Based Baseline read by every card
                                    # + index + meta + package, a scenario
                                    # decision_engines block prints VERBATIM
                                    # (support only), stamped research block
                                    # fills question/hypothesis both ways;
                                    # NEW 2026-11-24 (entry 25 —
                                    # the PRESENTATION-EVIDENCE text laws, ONE
                                    # module read by encoder + viewer +
                                    # package, renders nothing, re-measures
                                    # nothing): the title card answers research
                                    # question/hypothesis UNKNOWN + the
                                    # SCENARIOS.md pointer (the loader schema
                                    # has NO question field — inventing one on
                                    # a card is the forbidden fiction); missing
                                    # scenario -> every field UNKNOWN with its
                                    # reason; the RL/LLM model block SUPPORTS a
                                    # future scenario model block but prints
                                    # UNKNOWN + reason for rule-based arms
                                    # (never fabricates — tests pin BOTH
                                    # directions); world_fp MIRRORS the
                                    # package's comparison law (pinned equal on
                                    # the real x1 dicts) so card baselines and
                                    # compare.txt can never disagree; event
                                    # callouts = the RECORDED key_events text +
                                    # the ledger row's t, never reworded; the
                                    # evidence index reads the ENCODER'S
                                    # sidecar (video_t/video_t_presented), never
                                    # a wall clock — index/video/screenshot
                                    # agree by CONSTRUCTION; cards label them-
                                    # selves NOT footage and the index NEVER
                                    # lists isaac raw frames. THE EVIDENCE
                                    # INDEX: tools/experiment_package.py writes
                                    # package/evidence_index.md — one row per
                                    # key moment (ledger sim t, video t, agent,
                                    # camera, event, RECORDED caption, source
                                    # ledger pointer); select slides from it,
                                    # never from reviewing every frame;
                                    # deterministic (re-run byte-identical,
                                    # pinned like events.jsonl). THE ONE CLOCK
                                    # LESSON: an event's ledger t and its
                                    # shot's frame t DIFFER by the crossing lag
                                    # (goal_met 290.0 vs shot frame 290.7) —
                                    # the index prints the LEDGER time, the
                                    # capture time stays in the recording rows)
python3 -I isaac/live_seam.py       # REAL: gate (no args) — LIVE_SEAM_CHECK_OK
                                    # (29 items; 16->29 ENTRY 26, the
                                    # TWO-CAMERA + VERIFICATION cells:
                                    # a MINI2 stage where the UAV carries
                                    # a TELEPHOTO perch (focal 200 -> 2.4
                                    # px at 300 m, ABOVE its floor, so
                                    # the fed pixels and the pinned
                                    # GEOMETRY AGREE on the verdict and
                                    # CONFIRM_LAW CERTIFIES the uav's
                                    # pixel-driven dwell — the entry-24
                                    # MINI's wide blind lens stays
                                    # untouched) + c2 target_site (the
                                    # chase law that lets the uav's OWN
                                    # dwell run at all): BOTH eyes lit
                                    # at t=30 on their own tempo grids
                                    # with their OWN isaac_pixel_sight
                                    # notes; BLIND controls per eye (eye
                                    # ON, feed OFF: zero belief rows
                                    # even where that agent's own
                                    # geometry RESOLVES — no LOS
                                    # fallback; knowledge stays
                                    # SEPARATE); per-eye Δ {uav:+10}:
                                    # that eye's chain +10, the other
                                    # unmoved; verify=2: accept2 cites
                                    # TWO landed mids and c2.rule3_multi
                                    # names required=2 + confirmers
                                    # [rover,uav]; verify=2 + ONE eye
                                    # BLIND (the mini blinds the uav;
                                    # the REAL headline cell v2_blind_r
                                    # blinds the rover) -> NO accept,
                                    # goal NEVER (one voice cannot
                                    # satisfy the policy; the 40 s law
                                    # untouched); an injected
                                    # uplink_cut [70,80) over the accept
                                    # window: both dwells still EARNED,
                                    # both confirms queued, goal NEVER —
                                    # GROUND-TRUTH fault rows, nothing
                                    # scripted; refusals: verify=1, blind
                                    # outside the eyes, delay naming a
                                    # non-eye, eyes on an EYELESS brain
                                    # (c2). The relay provenance law is
                                    # MEASURED both ways: relayed_from
                                    # rides the relay row + the O->D
                                    # trail; the vc twin (need-2 WITHOUT
                                    # provenance) STALLS — the relay's
                                    # name steals the rover's voice.) +
                                    # RUNNER (one arg), NEW
                                    # 2026-11-24 (entry 24 — §12.6 STAGE B:
                                    # the isaac pixels BECOME an agent's
                                    # LIVE eyes; the stage-A candidates are
                                    # finally FED, and the loop is closed
                                    # by MEASUREMENT not by claim). GATE
                                    # teeth (synthetic parent frames painted
                                    # in-temp + a mini rover/uav/c2 stage,
                                    # the FIVE check.py gates scoring every
                                    # cell): feed arrival at the first act
                                    # >= t_arrive drives the belief clock
                                    # (headless saw would be t=1; isaac-fed
                                    # it is t=30 — the digests DIFFER, so
                                    # nothing was replayed); the 40 s dwell
                                    # rides the pixel lock (30+40 -> 70);
                                    # the contact REPORT rides the SAME act
                                    # and the comms net bills it; the
                                    # isaac_pixel_sight note names the sha
                                    # of the real PNG bytes beside the
                                    # belief; sensor Δ=+9 shifts the WHOLE
                                    # fed chain EXACTLY +9 (SIM seconds;
                                    # the un-fed legs do NOT move);
                                    # feed-OFF leaves the fed agent blind
                                    # though geometry is clear (load-
                                    # bearing proof); below_min_px lights
                                    # NOTHING; a MISSING demanded frame / a
                                    # MOVED aim / a STALE pose (a frame
                                    # this run never stood at -> LIVE_SEAM_
                                    # STALE_EVIDENCE, the dir marked in its
                                    # own stamp, its GPU plan REFUSED) / an
                                    # eye on a brain WITHOUT the isaac law
                                    # all REFUSE loudly; a forged feed row
                                    # moves the belief (content-reactive)
                                    # and the dir self-labels it; the whole
                                    # live family re-runs BYTE-IDENTICAL
                                    # (zero RNG; the feed is scenario DATA,
                                    # and DETERMINISM re-plays each live
                                    # dir from scenario.json alone). RUNNER
                                    # on the REAL arm, CPU-side, strata-UP
                                    # safe (it only READS the parent's
                                    # already-rendered frames):
                                    #   python3 -I isaac/live_seam.py out/<parent>
                                    #       [--latency S sim seconds, the
                                    #        scenario-declared render+derive
                                    #        booking — the wall clock never
                                    #        enters the loop] [--eyes a,b]
                                    #       ENTRY 26 cell knobs: [--blind
                                    #        a,b eye ON / feed OFF for
                                    #        those agents — the per-agent
                                    #        feed-off control] [--delay
                                    #        AGENT=SEC per-eye booking;
                                    #        non-uniform stamps as a MAP
                                    #        in isaac_sensor_latency_s]
                                    #       [--fault '{json}' appends a
                                    #        scenario-declared GROUND-
                                    #        TRUTH fault; faults stay IN
                                    #        the world fingerprint, so a
                                    #        cut cell sits OUTSIDE the
                                    #        closed family] [--verify N
                                    #        c2 confirm_required=N +
                                    #        relay_provenance armed on
                                    #        every uav; N<2 REFUSED]
                                    #       [--cell NAME the live family
                                    #        label — its isaac/offline_
                                    #        batch.json entry stamps the
                                    #        research block into the
                                    #        scenario: cards/index/
                                    #        package fill automatically]
                                    # prints THE CHAIN (observation ->
                                    # decision -> report+measured latency ->
                                    # relay -> mission state -> world_edit),
                                    # the pose guard, the five gates, the
                                    # live digest vs the parent digest, and
                                    # writes the live dir (six ledgers +
                                    # notes + isaac/live_feeds.jsonl O->D
                                    # trail + its OWN isaac_manifest.json
                                    # capture plan for the NEXT GPU window;
                                    # live_eye_t makes the [edit..saw) zone
                                    # ride response-witness frames). NO CLI
                                    # bypass for forged/feed-off cells —
                                    # test hooks only; forged dirs self-
                                    # declare. MEASURED today: d0 (Δ=0)
                                    # re-digests the pinned adaptive arm
                                    # BYTE-EXACTLY (pixel witness == law at
                                    # every act — a measurement, not a
                                    # mechanism); d10 (Δ=+10) shifts the
                                    # fed chain exactly +10 and the goal
                                    # stays 290 by the uav's OWN chain
                                    # (honest limit, entry 24); a forged
                                    # positive on a real blind frame DIES
                                    # at CONFIRM_LAW (pytest). THE STAGE-B
                                    # GPU PROCEDURE, exact, ONE window:
                                    #   (0) CPU (done 2026-11-24 for d0/d10;
                                    #       the EIGHT entry-26 cells CPU-ran
                                    #       2026-11-25; rebuild any of them
                                    #       byte-identically any time):
                                    #     python3 -I isaac/live_seam.py \
                                    #       out/x1_adaptive_base_20261122_134046 --latency 0
                                    #     python3 -I isaac/live_seam.py \
                                    #       out/x1_adaptive_base_20261122_134046 --latency 10
                                    #     P=out/x1_adaptive_base_20261122_134046
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --cell cam2_d0
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --blind rover_b --cell cam2_blind_r
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --blind uav --cell cam2_blind_u
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --blind rover_b,uav --cell cam2_blind_both
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --verify 2 --cell v2_d0
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --verify 2 --blind rover_b --cell v2_blind_r
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --verify 2 --delay uav=10 --cell v2_delay_u
                                    #     python3 -I isaac/live_seam.py $P --eyes rover_b,uav --verify 2 --cell v2_cut --fault '{"kind":"uplink_cut","pair":["c2","uav"],"at_s":284.0,"until_s":300.0}'
                                    #   (1) tmux kill-session -t strata
                                    #   (2) ./isaac/offline_batch.sh --only x1_adaptive_live
                                    #       (renders ALL TEN live dirs —
                                    #       d0 22 frames (plan BYTE-IDENTICAL
                                    #       to adaptive's, zero new poses),
                                    #       d10 23 (the ONE never-yet-painted
                                    #       rover_b/crash_w_t00295.00.png +
                                    #       the t=245 response witness), and
                                    #       the entry-26 cells cam2_d0 23 /
                                    #       cam2_blind_r 12 / cam2_blind_u
                                    #       11 / cam2_blind_both 0 (nothing
                                    #       was believed, so nothing can be
                                    #       credited — the GPU renders NO
                                    #       frames there) / v2_d0 23 /
                                    #       v2_blind_r 12 / v2_delay_u 24 /
                                    #       v2_cut 23; all TEN digests +
                                    #       capture counts pinned in
                                    #       isaac/offline_batch.json with
                                    #       their research blocks, shipped
                                    #       four + d0 + d10 entries
                                    #       UNTOUCHED)
                                    #   (3) tmux new -s strata -d ~/Strata/run-iq3_s.sh
                                    #   (4) CPU, the SUBSEQUENT observation:
                                    #     python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d0
                                    #     python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d10
                                    #     for c in cam2_d0 cam2_blind_r cam2_blind_u cam2_blind_both v2_d0 v2_blind_r v2_delay_u v2_cut; do python3 -I isaac/isaac_observations.py out/x1_adaptive_live_$c; done
                                    #   (5) CPU, the package (exit 0 ONLY
                                    #       after the render — pre-render it
                                    #       exits 1 naming the demanded
                                    #       frames, honest by design; each
                                    #       stamped cell's cards + index +
                                    #       experiment_meta.json print the
                                    #       research block FROM the scenario,
                                    #       and package/compare.txt names the
                                    #       closed family by world fingerprint):
                                    #     python3 -I tools/experiment_package.py out/x1_adaptive_live_d0 out/x1_adaptive_live_d10
                                    #     python3 -I tools/experiment_package.py out/x1_adaptive_live_cam2_d0 out/x1_adaptive_live_cam2_blind_r out/x1_adaptive_live_cam2_blind_u out/x1_adaptive_live_cam2_blind_both out/x1_adaptive_live_v2_d0 out/x1_adaptive_live_v2_blind_r out/x1_adaptive_live_v2_delay_u out/x1_adaptive_live_v2_cut
                                    #   STATUS 2026-11-26/27 (ENTRY 30 — batch
                                    #   220543 + this session's CPU close): the
                                    #   ten-dir warm-law re-render read 9/10 dirs
                                    #   audit-GREEN with ZERO cross-arm verdict
                                    #   flips (blob jitter REPORTED, entry 28's
                                    #   law); cam2_blind_u carries ONE named
                                    #   UNRESOLVED capture (rover_b/
                                    #   crash_w_t00243.00.png — the dead render
                                    #   feed RECURRED; entry 29's ONE wake
                                    #   EXECUTED (feed_rebuilt row) but the post-
                                    #   rebuild bytes stayed IDENTICAL to the
                                    #   pre-death freeze: the guard is BOUNDED
                                    #   and LOUD, NOT an elimination — full
                                    #   numbers in DESIGN §12.6 entry-30
                                    #   addendum). This session re-ran the CPU
                                    #   chain ONLY: all TEN isaac_observations
                                    #   (cam2_blind_u: 10/11 agree + its
                                    #   render_unconverged REFUSE row KEPT in
                                    #   observations.jsonl — never silently
                                    #   excluded; ISAAC_DETECTIONS_FAILED printed
                                    #   for that dir AS DESIGNED) and all TEN
                                    #   experiment_packages exit 0; batch_check
                                    #   latest STILL prints BATCH_CHECK FAILED
                                    #   for that ONE capture. STAGE-B VALIDATION
                                    #   CLOSES HONESTLY: nine live dirs fully
                                    #   certified, the tenth certified EXCEPT one
                                    #   capture; the GPU evidence matrix is NOT
                                    #   declared whole; re-verification of that
                                    #   one capture is owed to a FUTURE author
                                    #   GPU window, and per the author's order
                                    #   NO further renderer debugging cycle and
                                    #   NO further GPU batch ran.
                                    #       (THEN the presentation videos:
                                    #       isaac/encode_video.py --present on
                                    #       a viewer recording of a cell, or
                                    #       the cards alone via presentation —
                                    #       the stamped research makes the
                                    #       title card state the question)

ENTRY 41 (2026-12-01, DESIGN 12.9.19/19b) — the VISIBILITY + AUDIT menu,
ALL CPU (Strata UP throughout; NO Isaac launched by this entry):
python3 -I tools/e41_hud_audit.py <recording dir...>
                                    # REAL (V2 verification): re-derives
                                    # hud_lines from the run's OWN ledgers
                                    # at each recorded frame's t and
                                    # compares BYTE-FOR-BYTE with the
                                    # caption the recording claims was
                                    # burned; rounding window +/-0.0006 s,
                                    # PRINTED when used; --law-module
                                    # audits against a HISTORICAL law
                                    # (out/e41_era/replay_law_entry40.py
                                    # = git 80eee2b, the law that burned
                                    # the 20261123 captions). MEASURED
                                    # 2026-12-01: HUD_AUDIT_OK (366) on
                                    # the only real recording (the two
                                    # other visual_recording dirs are
                                    # EMPTY aborted sessions -> honest
                                    # refusal); 1/366 needed the rounding
                                    # nudge; gate HUD_AUDIT_SELFCHECK_OK
                                    # (5) incl. the fixture pre-SHUTDOWN
                                    # boundary row + one-char-edit caught
python3 -I tools/e41_hud_audit.py --self-check   # the fixture gate
$VENV/bin/python isaac/encode_video.py out/e41_d2_x1_adaptive_base/isaac/visual_recording/20261123_221210 --present --hud
                                    # REAL 2026-12-01 on COPIED real
                                    # footage (pinned dir untouched — every
                                    # raw frame sha-verified identical):
                                    # video_hud.mp4 41.1 s, side panel per
                                    # frame, sidecar hud_out + video_t_hud
                                    # (+4.0 s = card lead-in); decoded
                                    # frame: panel ink 6860 colors, footage
                                    # half untouched (pixels checked, NO
                                    # eyeball claim)
python3 -I tools/e41_demo_manifest.py --build    # E41_DEMO_MANIFEST_OK
python3 -I tools/e41_demo_manifest.py --verify   # E41_DEMO_MANIFEST_VERIFIED
                                    # (re-hashes every artifact + linked
                                    # ledger + still AND re-derives every
                                    # outcome fact from rows — the tool
                                    # caught DEMO-1, my mistyped stage-b
                                    # pointer; deliverables/entry41_demo/)
$VENV/bin/python tools/ppo_demo.py --rule <dirA> --ppo <dirB> [--label-left L --label-right R] --out deliverables/entry41_demo/<clip>.mp4
                                    # the 2-D ledger-replay demos; ENTRY
                                    # 41 added honest labels (an arm is
                                    # named AS the grid row says — a feas
                                    # heuristic is not "the rule-based
                                    # baseline"), optional world boxes,
                                    # GROUND-labeled fault bands, and
                                    # SHUTDOWN X marks at the dead hand's
                                    # last recorded pose (t + capacity
                                    # cited from shutdowns.jsonl)
E41_AUTHOR_WINDOW=yes tools/e41_gpu_window.sh
                                    # AUTHOR-SIDE ONLY, needs the
                                    # deliberate opt-in env (a healthy-
                                    # server preflight PASSES inside an
                                    # agent session — the agent IS the
                                    # requester — so the guard is the
                                    # flag; header names why:
                                    # Strata SERVES this conversation —
                                    # killing it in-session interrupts an
                                    # active request, namely the agent's
                                    # own). The whole GPU window as ONE
                                    # command: preflight BEFORE any kill,
                                    # TRAP restarts+verifies strata on any
                                    # abort, owed targeted probe (entry 29
                                    # debt) -> offline_batch --only
                                    # x1_adaptive_live -> THREE --offscreen
                                    # --record D2 sessions (RAW default;
                                    # --present-light N is the labeled
                                    # ambient aid when a dark map needs
                                    # it — the review-light law, never
                                    # silent) -> strata back
                                    # + probe-verified -> CPU aftermath
                                    # (batch_check, observations x10,
                                    # packages x10). Pre-window baseline
                                    # probe: "pre-e41-gpu-window: wall
                                    # 0.73s predicted 104.8 tok/s"
                                    # (out/e40_strata_probe.log)

ENTRY 41b (2026-12-01, DESIGN §12.9.19c) — the VISUAL CORRECTION menu,
ALL CPU (the author WATCHED the v2_cut mp4s and rejected them as
unwatchable — honest but tiny robots, enormous yellow text, no follow;
this adds the review-camera law + minimal HUD + short cards; the ONE
GPU session stays the author's trigger):
python3 -I isaac/cine_law.py            # prints the EDIT PLAN for the
                                    # v2_cut ledgers to stdout — every cut
                                    # citing its key_events row; READ the
                                    # edit before burning a GPU minute
                                    # (the plan is deterministic: same
                                    # ledgers, same plan, every time)
python3 -I isaac/cine_law.py --self-check   # CINE_LAW_SELFCHECK_OK (37)
python3 isaac/visual_playback.py --self-check  # 51->58 (gate menu above)
python3 isaac/visual_playback.py --ui-check    # UI_COMPAT_CHECK_OK (20)
$VENV/bin/python isaac/visual_playback.py --gfx-check
                                    # VIEW_GFX_CHECK_OK (13) — EXECUTED
                                    # with strata UP: compound bodies +
                                    # cine cam + the executed cam_basis
                                    # mirror — an API typo is not worth
                                    # a GPU minute
"$VENV/bin/python" isaac/encode_video.py <recording dir> --fps 12.5 \
    --present --compact-cards --card-seconds 2
                                    # --compact-cards (presentation.
                                    # compact_cards): the SAME cited
                                    # intro/summary lines FILTERED to a
                                    # handful + engine + playback rows;
                                    # a stamped-model scenario DEFERS to
                                    # the full closing card rather than
                                    # paraphrase a model identity; CARD_
                                    # NOTE kept with pair-render must-
                                    # differ-bytes teeth. REAL 2026-12-01
                                    # on a COPY of the reviewed 12-01
                                    # recording (out/e41b_probe_rec; the
                                    # pinned dir untouched): 16 title +
                                    # 150 footage + 16 closing = 22.8 s
                                    # at 2 s cards (the OLD dense cards
                                    # were 4 s each at the 1 fps floor:
                                    # ~2.5 min of near-still wide shot)
python3 -I tools/e41_hud_audit.py out/x1_adaptive_live_v2_cut/isaac/visual_recording/20261201_140127
                                    # REAL re-confirmed 2026-12-01 AFTER
                                    # all 41b changes: HUD_AUDIT_OK (198)
                                    # — the reviewed recording's own
                                    # captions byte-clean vs the CURRENT
                                    # law (2/198 needed the stated
                                    # +/-0.0006 s rounding nudge,
                                    # printed); the pinned 20261123 dir
                                    # re-audited vs the ERA law:
                                    # HUD_AUDIT_OK (366). --cine does NOT
                                    # move this chain: the 4x110 caption
                                    # still rides every sidecar row; the
                                    # minimal HUD is an ADDED "hud_burned"
                                    # field — if a --cine run ever FAILS
                                    # this audit, the entry is NOT done
E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh
                                    # AUTHOR-SIDE ONLY (same lesson as
                                    # e41_gpu_window.sh: a healthy-server
                                    # preflight PASSES inside an agent
                                    # session — the agent IS the
                                    # requester — so the guard is the
                                    # flag; the brief says "Do not stop
                                    # Strata from the current Claude
                                    # session"). ONE trap-guarded run:
                                    # CPU preflights of the NEW code
                                    # BEFORE any kill; strata kill + TRAP
                                    # re-start+verify on ANY abort; the
                                    # render-product A/B probe for BOTH
                                    # 12-01 batch casualties (rover_b/
                                    # crash_w_t00243.00.png in
                                    # cam2_blind_u + d0 — writes ONLY
                                    # out/render_probe_*, discharges the
                                    # entry-29 owed probe); THEN the one
                                    # recording: ./isaac/visual.sh
                                    # out/x1_adaptive_live_v2_cut
                                    # --offscreen --cine --speed 8
                                    # --cine-dt 0.5 (~800 frames, budget
                                    # 10-13 min at the measured ~0.7 s/
                                    # frame); strata BACK verified; CPU
                                    # encode + hud audit + frame/t
                                    # accounting. NO --cine pixels exist
                                    # until the author runs it; NO GPU
                                    # claim is made from this session.

SINCE 2026-12-01 (entry 41c — DESIGN §12.9.19d) THE PRE-FINAL-VIDEO
DIAGNOSTIC GATE — five labeled stills + mechanical verification, the
FINAL VIDEO WAITS for the author's human feedback (brief item 8):
python3 -I isaac/diag_law.py --self-check
                                    # DIAG_LAW_SELFCHECK_OK (48 — was
                                    # 45 at first close; the post-
                                    # mortem added illegal_path_-
                                    # segments, the pure-CPU SdfPath
                                    # segment law: '.' is a separator,
                                    # a segment may not start with '-'
                                    # or a digit — the law the author's
                                    # failed 12-01 window paid a GPU
                                    # session to teach): the
                                    # five-view shot law (plan-derived
                                    # t; REFUSALS never invented shots;
                                    # v2_cut subjects [None,uav,rover_b,
                                    # rover_a,crash_w] at t=0.1/42.55/
                                    # 83.55/112/205), the minimum-
                                    # subject law (>=8% long side +
                                    # center band; rejected footage was
                                    # ~9x under), frustum = front-of-cam
                                    # (union-AABB corners are EMPTY
                                    # SPACE; onframe_frac reports
                                    # overflow, unscored), occlusion
                                    # Liang-Barsky vs manifest boxes
                                    # (terrain stated, site pile
                                    # EXCLUDED as subject content),
                                    # report.json/md laws (PENDING in
                                    # both, refusals in both, column
                                    # legend for a reader with no repo),
                                    # and diag_law.lint_never_bound —
                                    # the never-bound-name lint that
                                    # entry 41c grew after catching
                                    # len(tags) in --diag and `math` in
                                    # the recheck tool the SAME session
python3 isaac/visual_playback.py --self-check
                                    # VISUAL_PLAYBACK_CHECK_OK (76 —
                                    # was 68; the post-mortem added
                                    # the ONE part-name law CINE_PARTS,
                                    # the spelling-absence pin for the
                                    # 41b float-in-name f-string, the
                                    # never-bound lint over the
                                    # EXTRACTED builder, and pins that
                                    # _session AND --gfx-check both
                                    # CALL build_cine_bodies):
                                    # +--diag pins (ONE path forcing
                                    # --cine+--offscreen+record OFF —
                                    # five stills, no mission mp4, no
                                    # stray empty recording dir); the
                                    # frustum-matrix path pinned with
                                    # THIS BUILD'S PHANTOM spellings
                                    # pinned ABSENT (no GetProjection-
                                    # Matrix on GfCamera, no Compute-
                                    # WorldToLocalTransform on Xform-
                                    # able — AttributeError'd while
                                    # probing; frustum accessors are
                                    # the real path); key_event rows
                                    # carry row-kind and event-kind
                                    # APART; PENDING on all three
                                    # layers; encode_video.py still in
                                    # EXACTLY its 3 pre-41c places —
                                    # --diag adds NO final-video button
"$VENV/bin/python" isaac/visual_playback.py --gfx-check
                                    # VIEW_GFX_CHECK_OK (28 — was 21)
                                    # EXECUTED
                                    # on the installed pxr with strata
                                    # UP (no Isaac launch — an API typo
                                    # must never cost a GPU minute):
                                    # item 8 pins the BBoxCache child-
                                    # prims LOCAL-range trap AND
                                    # measures the body UPRIGHT (whole
                                    # box above its origin under
                                    # heading_orient — the 41b
                                    # cone_orient toppling bug, with a
                                    # rotor placed at the hand-
                                    # computed world point); item 9
                                    # mirrors the camera prim's OWN
                                    # frustum matrices vs the tag law
                                    # (look-at target dead-center,
                                    # behind-cam w<0 REFUSED by the
                                    # px helper — signed w, negative w
                                    # would print plausible garbage)
                                    # and asserts nearFar==clippingRange
                                    # (a Range1d: GetMin/GetMax — the
                                    # Vec2f assumption AttributeError'd);
                                    # item 11 (POST-MORTEM) CALLS the
                                    # production build_cine_bodies on
                                    # an in-memory stage: built
                                    # children == CINE_PARTS exactly,
                                    # 15/15 parts material-bound, the
                                    # ops driver contract intact,
                                    # every produced path legal — and
                                    # EXECUTES the ill-formed 41b
                                    # spelling as a control (SdfPath
                                    # collapses to EMPTY, Define
                                    # raises the window's exact error,
                                    # the MUTED Tf warning prints in
                                    # the clear): production naming
                                    # now runs at CPU preflight
PYTHONPATH=$PWD/isaac "$VENV/bin/python" \
  out/e41c_crash_regression/visual_playback_buggy.py --gfx-check
                                    # EXPECT FAIL (rc=1): the shipped
                                    # builder restored to the 41b
                                    # coordinate-name loop — the
                                    # regression PROOF that preflight
                                    # E now dies AT THE GUARD ("ILL-
                                    # FORMED prim path …") BEFORE any
                                    # kill; evidence kept at out/
                                    # e41c_crash_regression/gfx_check_
                                    # ON_buggy_copy.log (the shipped
                                    # file is untouched by this probe)
python3 -I tools/e41_diag_report.py --self-check
                                    # DIAG_RECHECK_SELFCHECK_OK (17):
                                    # the CPU re-auditor's fixture is
                                    # built from the REAL v2_cut
                                    # ledgers BY the diag law (never
                                    # hand-stamped), and TEN named
                                    # perturbations must be CAUGHT AND
                                    # NAMED: px sizes edited, framing/
                                    # clip verdicts flipped, png hash
                                    # edited, camera moved 40 m off the
                                    # ledgers, t drifted, PENDING
                                    # erased (meta AND report.md),
                                    # threshold zeroed, verdict hand-
                                    # HARDENED on a passing still,
                                    # key_event row that ate its event-
                                    # kind. Recheck re-derives plan/
                                    # cameras/px/verdict-ANDs/occlusion/
                                    # assoc-AND-chains/png hashes/PREP
                                    # digest/events cross-links from
                                    # committed rows — never decodes
                                    # pixels (that law is in its own
                                    # text; the LOOK is PENDING work)
python3 -I tools/e41_diag_contact_sheet.py --self-check
                                    # CONTACT_SHEET_SELFCHECK_OK (12):
                                    # labels read EXCLUSIVELY from
                                    # report.json (zero new claims);
                                    # PRESENT-1 teeth: labeled vs
                                    # UNLABELED renders MUST differ in
                                    # BYTES, and caption/refusal/
                                    # banner bands carry MEASURED
                                    # light-on-dark ink vs an ink-free
                                    # unlabeled control; refusal cells
                                    # are labeled panels, never black
                                    # holes or stand-ins; sidecar
                                    # hashes == report png hashes
E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh
                                    # AUTHOR-SIDE ONLY (the 41b lesson
                                    # stands: the agent session IS the
                                    # healthy Strata requester, so the
                                    # FLAG is the guard — refusal
                                    # EXECUTED in-session, rc 1,
                                    # nothing killed). ONE trap-guarded
                                    # run: EIGHT CPU preflights (all
                                    # self-checks above + ui-check +
                                    # hud_audit self-check) BEFORE any
                                    # kill; strata kill + TRAP re-start
                                    # +probe-verify on ANY abort;
                                    # ./isaac/visual.sh
                                    # out/x1_adaptive_live_v2_cut
                                    # --diag (one Isaac session, five
                                    # STATES of the --cine cam at the
                                    # plan's times — NO recording, NO
                                    # encode; encode_video.py appears
                                    # NOWHERE in this script, pytest
                                    # pins it). THE ISAAC PROCESS EXIT
                                    # RIDES NO PIPE (the author's item
                                    # 7, after the failed 12-01 run):
                                    # rc captured into VIS_RC outside
                                    # any pipe, ISAAC_PROCESS_RC echoed
                                    # into visual_diag.log, a NONZERO
                                    # rc ENDS the window before any
                                    # audit (the trap still restores
                                    # strata) — the old line piped
                                    # through tee (TEE owned the exit)
                                    # and `|| say` CONTINUED past a
                                    # dead Isaac. Every CPU step then
                                    # needs its OWN rc=0 AND its named
                                    # verdict token (DIAG_RECHECK_OK /
                                    # HUD_AUDIT_OK / CONTACT_SHEET_OK;
                                    # RC= echoed inside each log), the
                                    # deliverables copy is cmp-
                                    # verified, zero stills = FAIL,
                                    # and WINDOW COMPLETE prints only
                                    # after all of them; strata BACK
                                    # VERIFIED
                                    # BEFORE any CPU step; then
                                    # tools/e41_diag_report.py + tools/
                                    # e41_hud_audit.py on the fresh
                                    # diag dir (HUD_AUDIT_OK expected
                                    # — the diag events.jsonl carries
                                    # the byte-comparable technical
                                    # caption; a FAIL means the audit
                                    # chain drifted and the entry is
                                    # NOT done) -> copy to deliverables/
                                    # entry41_diag/<stamp>/ + contact
                                    # sheet THERE -> print exact paths.
                                    # THEN THE AUTHOR UPLOADS
                                    # contact_sheet.png + stills to
                                    # ChatGPT (the brief's actual
                                    # visual-inspection step); only
                                    # THEIR feedback authorizes visual
                                    # corrections and the final video
                                    # render. NO still exists until the
                                    # author runs the window; NO GPU
                                    # claim from this session.

SINCE 2026-11-27 (entry 30 — DESIGN §12.9) STAGE C IS OPEN — the FIRST
RL COORDINATION EXPERIMENT, ENTIRELY CPU (no isaac, no GPU, no
renderer, no Strata window; no pinned scenario or digest touched):
python3 -I tools/rl_experiment.py --self-check
                                    # REAL: gate — RL_EXPERIMENT_CHECK_OK (11
                                    # items; 11->14 ENTRY 34 — ppo family
                                    # labels honest (LEARNER AND
                                    # REPRESENTATION together; ablations name
                                    # their ONE knob; ppo_init says ZERO
                                    # episodes), spec shape .zip+.stats, and
                                    # the missing-checkpoint refusal NAMES
                                    # the rl_ppo.py trainer cmd; NEW entry 30 — the small end-to-end
                                    # pin on rl_coord_a × 6 arms: FIVE gates OK
                                    # on EVERY arm; inline == rule_based digest
                                    # on the REAL yaml (the seam cannot move the
                                    # baseline); weights digest != (causal lever);
                                    # parallel-dispatch COMPLETES STRICTLY
                                    # EARLIER (60 < 80, both succeed, energy
                                    # REPORTED both ways); same-seed random byte-
                                    # identical, different seed moves only the
                                    # policy's draws; decision-surface audit
                                    # >=2 real hands at >=2 decisions BOTH sites;
                                    # inference cost MEASURED; policy-code +
                                    # checkpoint sha256 + hand_set origin; RL arm
                                    # NOT RUN with its reason)
python3 -I tools/rl_experiment.py   # REAL: the experiment — 5 stages ×
                                    # [inline, rule_based, weights, random:0/1/2]
                                    # -> out/rl_experiment_<stamp>/: runs/<stage>/
                                    # <arm>/ (six ledgers + scenario.json +
                                    # notes), experiment_meta.json (engine labels
                                    # on EVERY row; rl_arm NOT RUN + reason;
                                    # sim_rng zero-RNG note; isaac NONE; policy
                                    # identity), results.json, decision_surface
                                    # .json, summary.txt. Measured
                                    # 2026-11-27 (run 235220 AND, after the
                                    # section-numbering docstring rename, 003502
                                    # — ALL 30 DIGESTS IDENTICAL across both;
                                    # gates ALL OK): rule 80/
                                    # 80/140/80/80 s, weights 60/270/120/60/60,
                                    # random 80-60/60-80/120-140/60-170/60-80
                                    # (a/b/c/h1/h2) — the heuristic wins FOUR of
                                    # five and LOSES on b (270 vs 80), a random
                                    # seed wins b: held-out stages are why NO
                                    # single-stage conclusion counts.
                                    # THE RL ARM at ENTRY 30: NOT RUN (that was
                                    # the state then; ENTRY 31 ran it — see the
                                    # TRAINING block below; §12.9.8's training
                                    # gate had been MEASURED GREEN: every TRAIN
                                    # stage >=2 lawful hands at >=2 decisions,
                                    # c EVERY decision MIXED grades — training
                                    # was LICENSED before it STARTED, and no RL
                                    # result was claimed before it existed).
SINCE 2026-11-27 (entry 31 — DESIGN §12.9.9) THE FIRST TRAINING RUNS
ARE REAL — CPU-ONLY, no new sim infrastructure:
python3 -I tools/rl_train.py --self-check
                                    # REAL: gate — RL_TRAIN_CHECK_OK (11 items;
                                    # 11->16 ENTRY 32 — SARSA pins: the TD-target
                                    # law EXECUTED on real transitions (qlearn=
                                    # max, sarsa=Q(s', EXECUTED action), terminals
                                    # bootstrap under NEITHER, non-vacuous strict
                                    # suboptimality); a' recorded-not-resampled +
                                    # inside next_legal; the pre-declared alarm
                                    # EXECUTED both directions (fires on |theta|
                                    # >100 and 20-ep update-mean >25, silent on
                                    # stable shapes and partial windows; a flagged
                                    # run's origin NAMES the flag — kept, never
                                    # discarded); sarsa!=qlearn theta with field-
                                    # for-field identical config + sarsa
                                    # determinism; the ALGO-FREE init control is
                                    # ONE byte-identical theta for both families;
                                    # NEW ENTRY 31 — the format check EXECUTED
                                    # (greedy training theta == shipped weights
                                    # arm consult-by-consult on a REAL episode);
                                    # reward decomposition RE-DERIVED INDEPENDENTLY
                                    # from the raw LEDGERS; env observation field-
                                    # exact (§12.9.3 key sets, no hidden truth);
                                    # mask law at training (out-of-mask RAISES);
                                    # eps exploration changes the trajectory;
                                    # training determinism (same seed -> identical
                                    # theta); shuffled-terminal control preserves
                                    # the multiset and MOVES theta; trained
                                    # checkpoint loads through policy.load_policy;
                                    # init control has ZERO updates; held-out
                                    # stages pinned OUT of every training run)
python3 -I tools/rl_train.py --seed K [--control shuffled|init]
                                    # REAL: one INDEPENDENT training run ->
                                    # tools/checkpoints/qlearn[_shuf|_init]_
                                    # v1_sK.json (+.curves.json) — origin string
                                    # VERBATIM (RL_TRAIN:/CONTROL), training
                                    # block = full config (stages/reward/gamma/
                                    # alpha/eps/episodes/seed), curves = learning
                                    # EVIDENCE, committed; train stages
                                    # rl_coord_a/b/c ONLY; final theta ships (NO
                                    # model selection); wall/sim seconds MEASURED
python3 -I tools/rl_experiment.py --arms inline,rule_based,weights,random,rl:0,rl:1,rl:2,ctrl_init:0,ctrl_init:1,ctrl_init:2,ctrl_shuf:0,ctrl_shuf:1,ctrl_shuf:2 --seeds 0,1,2
                                    # REAL: the TRAINED evaluation — 5 stages x
                                    # 15 arms = 75 rows, SAME FIVE GATES per row,
                                    # uncertainty.json (per-stage mean/std/min/
                                    # max ACROSS TRAINING SEEDS + paired deltas
                                    # vs rule_based; NEVER counted as failure,
                                    # never averaged), engine labels per arm
                                    # ("Trained RL — masked Q-learning…",
                                    # "…CONTROL…" — Rule-Based Baseline NEVER
                                    # moves), meta rl_arm RUN with checkpoint
                                    # sha256s + trainer code sha. MEASURED
                                    # (eval1 + eval2: 75 DIGESTS IDENTICAL across
                                    # runs; 150/150 rows ALL GATES OK; ZERO
                                    # authority violations): rule_based 5/5 is
                                    # the ONLY fully reliable arm; RL per seed
                                    # 1/5, 0/5, 5/5 — FIVE OF SIX TRAINING RUNS
                                    # DIVERGED (theta to 1e1..1e21, eval NEVER,
                                    # ~290 hold rows/mission, TD updates 41k-47k
                                    # vs 3.6k for the stable seed — the stalling
                                    # policy makes ~60x its own training data);
                                    # the SHUFFLED control diverged 3/3 (the
                                    # BOOTSTRAP is the culprit, not the reward);
                                    # seed 2 improved over training AND matched
                                    # its train-stage evals on held-out h1/h2 at
                                    # EVERY checkpoint (no overfitting detected);
                                    # paired vs own init: s0 5/5->1/5 REGRESSED,
                                    # s1 5/5->0/5 REGRESSED, s2 0/5->5/5 IMPROVED
                                    # — the answer to the research question with
                                    # THIS evidence is NO (held-out does not
                                    # support "RL superior"); energy honesty:
                                    # NEVER arms spend LESS (13-17 Wh) than
                                    # push-starting successes (~96-100) — energy
                                    # stays a tiebreaker, never a goal; trained
                                    # select 0.0012-0.0024 ms ~= the rule (the
                                    # linear class costs nothing extra — and
                                    # cannot represent history-dependent laws).
SINCE 2026-11-27 (entry 32 — DESIGN §12.9.10) THE PRE-DECLARED
SARSA FOLLOW-UP IS RUN — the SAME pipeline, the ONLY variable the
TD target; CPU-ONLY like every RL entry:
python3 -I tools/rl_train.py --algo sarsa --seed K [--control shuffled|init]
                                    # REAL: the SARSA comparison runs ->
                                    # tools/checkpoints/sarsa[_shuf|_init]_
                                    # v1_sK.json (+.curves.json). The ONLY
                                    # algorithmic change: td_target reads
                                    # Q(s', the action ACTUALLY EXECUTED at
                                    # s') — recorded, never resampled —
                                    # instead of max_a Q. SARSA STILL
                                    # BOOTSTRAPS; terminals bootstrap under
                                    # neither algo. Config EXACTLY matches
                                    # the qlearn twins (seeds 0/1/2, 250
                                    # eps/stage, alpha .05, eps .30->.02,
                                    # gamma 1, same reward/mask/class).
                                    # PRE-DECLARED divergence alarms (set
                                    # BEFORE any sarsa run, from entry-31
                                    # numbers only): |theta|_2 > 100, or TD
                                    # updates/ep > 25 as a 20-episode
                                    # rolling mean — replayed, they flag
                                    # all five diverged entry-31 runs and
                                    # NEVER the stable one. Crossing prints
                                    # DIVERGENCE_FLAGGED, stamps the
                                    # training block AND the origin, and
                                    # the run CONTINUES + is KEPT (never
                                    # stopped, never silently discarded).
                                    # Curves now record per episode: holds,
                                    # updates, |theta|_2, TD-error mean/max.
python3 -I tools/rl_experiment.py --arms inline,rule_based,weights,random,rl:0,rl:1,rl:2,ctrl_init:0,ctrl_init:1,ctrl_init:2,ctrl_shuf:0,ctrl_shuf:1,ctrl_shuf:2,rl_sarsa:0,rl_sarsa:1,rl_sarsa:2,ctrl_init_sarsa:0,ctrl_init_sarsa:1,ctrl_init_sarsa:2,ctrl_shuf_sarsa:0,ctrl_shuf_sarsa:1,ctrl_shuf_sarsa:2 --seeds 0,1,2
                                    # REAL: the PAIRED comparison eval — 5
                                    # stages x 24 arms = 120 rows, the SAME
                                    # five gates per row, uncertainty.json
                                    # covers all SIX trained families,
                                    # labels honest ("...SARSA... STILL
                                    # bootstraps"), paired-init rows carry
                                    # BYTE-IDENTICAL theta (visible: both
                                    # init families digest-identical).
                                    # MEASURED (sarsa_eval1 + eval2: 120
                                    # DIGESTS IDENTICAL across runs; 240/
                                    # 240 rows ALL GATES OK; entry-31's 75
                                    # digests RE-VERIFIED byte-identical
                                    # inside the new run): DIVERGED TRAIN-
                                    # ING RUNS 5/6 -> 0/6 (|theta|<=8.9,
                                    # updates 2.1-3.1k vs 40-47k; eval
                                    # holds 0/mission) — the MAX was the
                                    # amplifier, causally (only td_target
                                    # changed). The three shuffled sarsa
                                    # runs FLAGGED on the stall counter
                                    # (ep440-540) but stayed BOUNDED —
                                    # stall != divergence. All six sarsa
                                    # learning runs EVAL 5/5 on all five
                                    # stages (15/15), incl. the shuffled
                                    # control (qlearn-shuf was 1/5 0/5
                                    # 0/5): the gain is the TARGET, not
                                    # the outcome signal. rl_sarsa s0/s1
                                    # digest-IDENTICAL to the HAND-SET
                                    # parallel arm on ALL FIVE stages
                                    # (b: 270 inherited); s2 digest-
                                    # identical to RULE on a/b/h1/h2,
                                    # c:230 regression; paired vs rule
                                    # b [+190,+190,0] DOMINATES stage
                                    # sums (570/570/550 vs 460) — relia-
                                    # bility gained, SUPERIORITY NOT:
                                    # rule stays the only no-pathology
                                    # arm; random null still wins totals.
                                    # ctrl_init_sarsa == ctrl_init digests
                                    # 15/15 (byte-identical paired theta).
SINCE 2026-11-27 (entry 33 — DESIGN §12.9.11) THE B-STAGE
OBSERVABILITY vs REPRESENTATION AUDIT IS REAL — an AUDITOR, not a
learner: read-ONLY, NOTHING retrained, NO feature added, no law/
scenario/digest/threshold/checkpoint moved, CPU-ONLY:
python3 -I tools/rl_b_probe.py --self-check
                                    # REAL: gate — RL_BPROBE_CHECK_OK (7 items;
                                    # NEW entry 33 — the obs-spy is TRANSPARENT
                                    # (wrapped run digests BYTE-IDENTICAL);
                                    # observation honesty scanned FIELD-BY-FIELD
                                    # on REAL b decisions (exact key sets; zero
                                    # battery/wh/work/lane/armedness/link/
                                    # energy keys ANYWHERE); the pre-order NON-
                                    # DISTINGUISHABILITY EXECUTED (candidate
                                    # rows identical except dist_m/site_dist_m
                                    # while the SAME run's judge note answers
                                    # rover_a 'unarmed' armed None and rover_b
                                    # armed push_debris); greedy reproduction —
                                    # recommitted-theta argmax == the RECORDED
                                    # choice on EVERY b decision of rl:2 and
                                    # rl_sarsa:0; the b fork faces those TWO
                                    # CHECKPOINTS with the IDENTICAL state
                                    # ([rover_b,wait], rover_b already_tasked)
                                    # and the action FLIPS on arithmetic alone
                                    # (HOLD vs TASK); the b-optimal HOLD
                                    # MEASURED on rl:2 (rover_b spawns ON
                                    # crash_y, 144 holds, accepted crash_y,
                                    # goal 60 s); inline == rule_based digest
                                    # on b)
python3 -I tools/rl_b_probe.py      # REAL: the audit — re-runs the committed
                                    # 24-arm grid on rl_coord_b + rl_coord_a
                                    # (the mirror) -> out/rl_b_probe_<stamp>/:
                                    # runs/<stage>/<arm>/ (six ledgers + notes
                                    # + scenario.json), probe_decisions.json
                                    # (EXACT obs + candidate table + legal mask
                                    # + chosen + RECOMPUTED scores + margins,
                                    # per decision), probe_facts.json (fork
                                    # table, reject round trip, judge-truth
                                    # armedness, first crash_w tables both
                                    # stages), summary.txt (fork table).
                                    # MEASURED (48 replays; 24/24 B digests
                                    # BYTE-IDENTICAL to the committed eval1 AND
                                    # sarsa_eval1 rows — the probe moves
                                    # nothing): pre-order crash_w hands differ
                                    # ONLY in dist_m/site_dist_m (104.4/156.2
                                    # vs 235.37/408.53) — the suitable hand is
                                    # strictly FARTHER on every visible axis;
                                    # armedness reaches the UAV ONLY as the
                                    # post-order reject (2.00 s round trip:
                                    # task 12.00 -> deliver 12.31 -> ANSWER
                                    # 'unarmed' 13.00 -> ban row 14.00); the
                                    # stage-a mirror presents the SAME feature
                                    # multiset with names AND armedness truth
                                    # swapped — no observation-only policy is
                                    # right on both, no stage identity exists;
                                    # completion on b = FIRST accepted crash
                                    # confirm (crash_y, the SURVEY site — the
                                    # buried crash_w chain runs 179/219/259 and
                                    # is AFTER every 80 s close); the deciding
                                    # fork = crash_w after the ban, mask
                                    # [rover_b, wait], rover_b already tasked:
                                    # margins (task-wait) hand-set +935.9,
                                    # rl_sarsa:0 +0.0901 (HAIRLINE -> divert ->
                                    # 270), rl_sarsa:1 +1.0828 (270),
                                    # rl_sarsa:2 +2.1791 (rule-law, harmless
                                    # divert, 80), rl:2 -0.3965 (HOLD every act
                                    # -> rover_b dwells crash_y -> GOAL 60 =
                                    # b-optimal, LEARNED). Verdict for the NEXT
                                    # experiment: NOT stability (entry 32), NOT
                                    # representation (rl:2 EXPRESSS and
                                    # EXECUTES the b-optimal hold) — remaining
                                    # gaps: (i) information availability for
                                    # the pre-order choice (armedness invisible
                                    # BY LAW — an author LAW question, never an
                                    # observation patch; the current law's
                                    # price is 2 s, the retry absorbs it) and
                                    # (ii) credit assignment (1/6 trained thetas
                                    # acts on already_tasked+wait at the fork;
                                    # intercept ~8 lifts every hand over the
                                    # wait line; the divert's ~4.2 reward units
                                    # land ~40-150 s after the fork).
SINCE 2026-11-27 (entry 34 — DESIGN §12.9.12) THE PPO COORDINATION
EXPERIMENT IS REAL — the FIRST MLP learner in this repo (LEARNER AND
REPRESENTATION move TOGETHER; the entry says so wherever it can):
python3 -m venv --system-site-packages .venv-rl && .venv-rl/bin/pip install stable-baselines3 sb3-contrib gymnasium matplotlib imageio-ffmpeg
                                    # PINNED for reproduce (entry-38
                                    # audit; these are the versions
                                    # that produced EVERY committed
                                    # checkpoint): stable-baselines3
                                    # ==2.9.2, sb3-contrib==2.9.2,
                                    # gymnasium==1.4.0, numpy==2.5.3,
                                    # matplotlib==3.11.2, imageio-
                                    # ffmpeg==0.8.2, Python 3.14;
                                    # torch==2.14.0 lives in the
                                    # SYSTEM site (which is exactly
                                    # why the venv runs BARE below).
                                    # the CPU venv (repo precedent: isaac
                                    # keeps its OWN venv). EVERY .venv-rl
                                    # command runs BARE (NO -I: -I kills
                                    # --system-site-packages and torch
                                    # disappears). torch touches the CUDA
                                    # accelerator even for CPU tensors ->
                                    # CUDA_VISIBLE_DEVICES="" is set at the
                                    # TOP of tools/rl_ppo.py and inside
                                    # PPOPolicy BEFORE any import: this
                                    # entry NEVER contends for Strata's GPU.
.venv-rl/bin/python3 tools/rl_ppo.py --self-check
                                    # REAL: gate — PPO_TRAIN_CHECK_OK (11 items)
                                    # NEW: SEQUENCE-REPLAY EQUIVALENCE (a
                                    # scripted sequence through the paused-sim
                                    # env gives BYTE-IDENTICAL six-ledger
                                    # digests vs the sync run, consult times
                                    # one-for-one incl. the b t=12.0 same-tick
                                    # pair, Σ step-rewards == the raw-ledger
                                    # re-derivation to 1e-6 — the env is the
                                    # SIM PAUSED, never a wrapper around
                                    # finished episodes); obs field-exactness
                                    # at every consult; hold-loop CANNOT farm
                                    # return (all-wait FAILS at 300.0, −16.1
                                    # vs +8.1; truncated NEVER); dead-slot
                                    # step RAISES on the REAL post-ban
                                    # shrunken mask; mask parity every consult;
                                    # tiny-budget determinism; checkpoint
                                    # loads through the SHIPPED loader and
                                    # replays byte-identically x2 (the
                                    # DETERMINISM-gate path — norm stats are
                                    # plain-JSON arithmetic, the net is a
                                    # deterministic masked argmax); sidecar
                                    # identity + reward constants == rl_train
                                    # (ONE objective, three algorithms);
                                    # masked predict never reaches a dead
                                    # slot; ablations move ONE knob each.
.venv-rl/bin/python3 tools/rl_ppo.py --seed K [--algo ppo|ppo_g99|ppo_l100|ppo_init]
                                    # REAL: one training run -> tools/
                                    # checkpoints/{algo}_v1_sK.zip + .stats.
                                    # json (norm stats + FULL identity/
                                    # training record) + .diagnostics.csv
                                    # (SB3 logger: ep_rew/len, approx_kl,
                                    # clip_fraction, entropy, value/policy
                                    # loss, explained_variance) + .episodes.
                                    # csv (every collected episode from the
                                    # ledgers). MaskablePPO MLP[64,64] tanh,
                                    # n_steps 256 batch 64 epochs 4 clip .2
                                    # ent 0 lr 3e-4 gamma 1.0 lambda .95,
                                    # 6144 decisions (budget cut from the
                                    # pre-declared 12288 by MEASURED wall-
                                    # clock arithmetic ONLY, before any run);
                                    # ppo_init calls learn() NEVER (identity
                                    # stats — the representation-only control).
                                    # MEASURED (3 seeds, contended x3: wall
                                    # 1613-1677 s; solo 25-min-scale runs):
                                    # ep_rew_mean 7.1 -> ~8.7; KL max
                                    # 5.0-7.8e-3, clip 0->.002-.011,
                                    # entropy_loss -ln3 -> ~-0.3 (policy
                                    # SHARPENS), value loss 45 -> ~1;
                                    # explained variance ends
                                    # NEGATIVE on ALL seeds (train-stage
                                    # returns nearly deterministic — the
                                    # ratio is numerically unstable; value-
                                    # loss residual is the honest signal).
                                    # TRAINING SUCCESS SATURATED at 1.00
                                    # from the FIRST 50 episodes (even the
                                    # random MLP closes a/b/c) — success is
                                    # NOT the discriminative axis; TIME is.
.venv-rl/bin/python3 tools/rl_experiment.py --arms inline,rule_based,weights,random,rl:0,rl:1,rl:2,rl_sarsa:0,rl_sarsa:1,rl_sarsa:2,ppo_init:0,ppo:0,ppo:1,ppo:2,ppo_g99:0,ppo_g99:1,ppo_l100:0,ppo_l100:1 --seeds 0,1,2
                                    # REAL: the eval grid — 20 arms x 5
                                    # stages (a/b/c train; h1/h2 HELD-OUT)
                                    # = 100 rows, every row scored by the
                                    # SAME five check.py gates; run TWICE
                                    # (eval1/eval2) for digest identity.
                                    # MEASURED (out/rl_experiment_20261127_
                                    # ppo_eval1/_eval2: 200/200 GATES OK,
                                    # 100/100 DIGESTS IDENTICAL across
                                    # runs): the SEVEN PPO-family runs
                                    # (3 seeds + g99x2 + l100x2) are ALL
                                    # 60/60/120|60/60 at a/b/c|h1/h2,
                                    # 5/5 everywhere, digest-IDENTICAL to
                                    # each other per stage; PAIRED -20 s
                                    # vs rule at EVERY stage (360 vs 460
                                    # sums), the hand-set arm's b-trap
                                    # CLOSED 270->60 (tasks the FARTHER
                                    # armed rover by visible site_dist —
                                    # entry 33's covered decision, the
                                    # linear 0.09 margin RESOLVED);
                                    # a/h1/h2 digests EQUAL the hand-set
                                    # parallel arm's. ppo_init 5/5 but
                                    # 680 + 269 holds. ABLATION HONEST
                                    # NULL: gamma/lambda moved NOTHING
                                    # (episodes 2.5-3.7 decisions).
                                    # Costs: 82.4 vs 36.4 Wh mean,
                                    # select_ms 0.40-0.56 vs 0.014.
.venv-rl/bin/python3 viz/ppo_charts.py --eval out/<dir>
                                    # REAL: PPO_CHARTS_OK — training reward+
                                    # success vs timesteps, six-panel
                                    # diagnostics, eval completion grid
                                    # (NEVER hatched, never hidden), stage-b
                                    # hold-vs-completion, one-knob ablation
                                    # panels, energy+comms resource panels;
                                    # committed CSVs/JSON only, a figure
                                    # without supporting rows SKIPS loudly.
.venv-rl/bin/python3 tools/ppo_demo.py --eval out/<dir>
                                    # REAL: PPO_DEMO_OK — side-by-side rule-
                                    # vs-PPO replay of the SAME stage from
                                    # the two rows' positions/decisions/
                                    # world_edits ledgers, task/hold events
                                    # marked, goal latch printed; every frame
                                    # carries the honesty line "REPLAY of
                                    # SIMULATOR LEDGERS — abstract sensors,
                                    # not physical robots"; NO GPU, NO Isaac.
                                    # THE ppo ARM rides POLICY_CHECK (15->21:
                                    # vector scales == the shipped feats()
                                    # scales; hidden-key invariance; index
                                    # law; stats-length + missing-file
                                    # refusals run BEFORE any torch import);
                                    # RL_EXPERIMENT_CHECK 11->14 (ppo family
                                    # labels, spec shape, refusal names the
                                    # trainer cmd); one WORDING fix: the
                                    # weights label's unscoped "(no learning
                                    # has run)" -> scoped to THIS weight
                                    # vector (learning HAS run since 31 —
                                    # label text only, no measured value).
SINCE 2026-11-28 (entry 36 — DESIGN §12.9.14) THE MANDATORY-LEG
RESOURCE STAGE rl_coord_e1 AND THE ENTRY-36 FIGURE REVIEW RUN —
CPU-only; NOTHING historical moved: entry-35 committed rows,
figures, checkpoints ride VERBATIM (the figure auditor REBUILDS
from committed JSONs and writes NO experiment value; figure fixes
were PRESENTATION-ONLY).
python3 -I -m pytest tests/test_rl_e1.py
                                    # REAL: 6 pins, 6 PASS — the LOADER
                                    # pairing (hello_battery arms
                                    # battery_watch on e1); the CHOICE
                                    # law (the shipped nearest-fix law
                                    # picks rover_a at EVERY pack — a
                                    # stage whose rule dodged the risk
                                    # would measure nothing); the
                                    # CROSSOVER law from the COMMITTED
                                    # draw model (pack 60: goal NEVER
                                    # + SHUTDOWN rover_a MID-PUSH with
                                    # push-mode energy rows + capped
                                    # draws + node_down + world_edits
                                    # 0; pack 150: closes, world_edits
                                    # 1); NEVER-is-not-a-saving (the
                                    # doomed run spends FEWER Wh than
                                    # the succeeding one); remaining
                                    # battery == capacity - ledger
                                    # spend (1e-4 band, STATED); and
                                    # the DEAD DRAFT stays pinned,
                                    # rebuilt in memory (unarmed-
                                    # survey rejects + the uav self-
                                    # confirms an unoccluded site in
                                    # < 100 s). TWO CERTIFICATION
                                    # FINDINGS ride DESIGN §12.9.14:
                                    # the survey draft died on its own
                                    # trace (lane-less survey UNARMED;
                                    # unoccluded site closes on the
                                    # UAV's own eye), and the loader
                                    # REFUSED the "corrected" spawn:
                                    # the shoveled-plane law checks
                                    # armed rovers against the REAL
                                    # map EVEN for empty-world
                                    # scenarios (run_mission.py:163
                                    # vs rollout.py:289-290) — rover_b
                                    # moved to (-249.392, 17.445),
                                    # STILL 250.0 m from the site.
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_experiment.py --scenarios rl_coord_e1 --arms inline,rule_based,weights,random:0,random:1,random:2,ppo:0,ppo:1,ppo:2,ppo_ra:0,ppo_ra:1,ppo_ra:2,ppo_ev:0,ppo_ev:1,ppo_ev:2,ppo_init:0 --out out/e36_grid4_runK
                                    # REAL: GRID-4 TWICE (out/
                                    # e36_grid4_run1/_run2): 16 rows x
                                    # 2, ALL FIVE GATES OK EVERY ROW,
                                    # PAIRS DIGEST-IDENTICAL, ZERO
                                    # authority failures. Baseline is
                                    # the YAML pack 150: EVERY arm
                                    # closes at 200.0 s; the ONE
                                    # decision splits TWO digest
                                    # groups — rover_a-pickers
                                    # 53b3b5e59a69 {inline, rule,
                                    # weights, random:1, random:2} vs
                                    # rover_b-pickers e81753a05798
                                    # {random:0, all PPO families};
                                    # the 408-byte delta sits ENTIRELY
                                    # in HELLO payloads (non-HELLO
                                    # bytes identical at 864 both
                                    # groups). The paired TIME metric
                                    # reads [0,0,0] — equal time does
                                    # NOT mean equal behavior.
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_budget_sweep.py --stages rl_coord_e1 --agent rover_a --budgets 150,120,100,90,86,84,82,80,78,75,70,60,40 --arms rule_based,weights,random:0,ppo:0,ppo_ra:0,ppo_ev:0,ppo_init:0
                                    # REAL: SWEEP-e1 TWICE (91 rows x
                                    # 2, digest-IDENTICAL pairs; RL_
                                    # BUDGET_SWEEP_OK 3->4 items: NEW
                                    # "REMAINING BATTERY IS LEDGER
                                    # ARITHMETIC" ok both runs —
                                    # capacity == ledger spend + left
                                    # per row per agent). MEASURED —
                                    # ENERGY NOW GATES THE MANDATORY
                                    # OUTCOME: rule/weights pick
                                    # rover_a at EVERY pack and NEVER
                                    # at <= 84 (certification cliff:
                                    # 86 ok / 85 fail; at 86 the pack
                                    # drains to 0.00 AT the goal tick)
                                    # — the death IS the objective:
                                    # world_edits 0, the slab STAYS,
                                    # the retry misses the clock;
                                    # NEVER rows spend FEWER Wh
                                    # (94.17 at 84 vs 96.82 at 86) —
                                    # never a saving. random:0 AND ALL
                                    # FOUR PPO families pick rover_b
                                    # at EVERY pack 150->40, DIGEST-
                                    # IDENTICAL per pack across
                                    # families INCLUDING untrained
                                    # ppo_init: survival by CONSTANT,
                                    # not awareness. ppo_ev — battery-
                                    # VISIBLE on a MANDATORY decision
                                    # — is digest-identical to ppo at
                                    # every pack: ev_choice_tracks_
                                    # pack == FALSE.
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_e36_report.py --grid out/e36_grid4_run1 --sweeps <run1> <run2>
                                    # REAL: gate — E36_REPORT_OK (4
                                    # items -> e36_report.json,
                                    # READ-ONLY roll-up): brackets
                                    # rule/weights [86 ok .. 84 fail],
                                    # flip-families exactly them,
                                    # rover_a-choice fractions (1.00
                                    # the law-pickers, 0.00 all six
                                    # constant-rover_b arms),
                                    # ev_choice_tracks_pack FALSE.
                                    # §12.9.14 DECISION PROTOCOL
                                    # answered IN ORDER: (a) the
                                    # crossover EXISTS (for the law-
                                    # determined pickers); (b) NO,
                                    # the battery-visible family does
                                    # NOT condition on the pack;
                                    # (c) documented LIMITATION + a
                                    # PRE-DECLARED, NOT-RUN training
                                    # proposal (pack-AUGMENTED
                                    # episodes, same class/reward/
                                    # seam; §12.9.14b). NO training,
                                    # NO tuning this entry.
.venv-rl/bin/python3 tools/rl_e36_figures.py --grid out/e36_grid4_run1 --sweeps <run1> <run2> --pack 84 --pack-ok 90
.venv-rl/bin/python3 tools/rl_e36_figcheck.py
                                    # REAL: E36_FIGURES_OK (5 figures
                                    # -> out/rl_e36_figs +
                                    # deliverables/figures): success
                                    # vs pack with the MEASURED
                                    # bracket spans printed,
                                    # completion_s with hatched LABELED
                                    # NEVER stubs, MANDATORY (pre-
                                    # latch) energy + REMAINING pack
                                    # (zero-height survivor annotated,
                                    # dead rows hatched in BOTH
                                    # panels), comms sends AND bytes
                                    # vs pack, and the rule-at-two-
                                    # packs FAILURE TIMELINE read from
                                    # decisions + shutdowns +
                                    # world_edits.jsonl (the SHUTDOWN
                                    # label carries the pack from the
                                    # ledger row). Then the FIGURE
                                    # AUDITOR over ALL ELEVEN figures
                                    # (six e35 + five e36, inputs
                                    # PINNED to the committed dirs):
                                    # E36_FIGCHECK_OK (51 items) — it
                                    # caught 16 REAL e35 presentation
                                    # defects + 5 more on the e36 set
                                    # (legend-on-xlabel x2, NEVER
                                    # labels colliding, row-label
                                    # gutter, tick crowding — all
                                    # fixed PRESENTATION-ONLY, zero
                                    # committed values touched) and
                                    # ONE AUDITOR BUG (no-saving text
                                    # lives in a panel TITLE, not the
                                    # subtitle — the audit followed
                                    # the figure). HONEST LIMIT
                                    # unchanged: no image encoder in
                                    # this session — the audit is
                                    # GEOMETRIC; the EYEBALL PASS IS
                                    # OWED to the author.
SINCE 2026-11-28 (entry 35 — DESIGN §12.9.13) THE RESOURCE-AWARE
PAIR + GENERALIZATION GRIDS RUN — CPU-only, the same .venv-rl,
CUDA_VISIBLE_DEVICES="" BEFORE torch; NOTHING historical moved:
entry 34's checkpoints, eval dirs, digests and reward law ride
VERBATIM (the audit re-runs its 100 rows BYTE-IDENTICALLY first).
.venv-rl/bin/python3 tools/rl_ppo.py --self-check
                                    # REAL: gate — PPO_TRAIN_CHECK_OK (11->16
                                    # items; NEW entry 35: REWARD_RA is a
                                    # ONE-KEY diff from rl_train.REWARD
                                    # (energy -0.02 -> -0.05, nothing else);
                                    # the DUAL-REWARD env replay — SAME
                                    # digests, DIFFERENT return, so the
                                    # objective moves the OBJECTIVE not the
                                    # world; the ppo_ra/ppo_ev sidecars
                                    # self-describe (train stages, cand_
                                    # extra, reward law); a ppo_ev CHECKPOINT
                                    # replays rl_coord_ra_b BYTE-IDENTICALLY
                                    # twice and RAISES by NAME on blind
                                    # rl_coord_b — the pairing guard EXECUTED)
.venv-rl/bin/python3 tools/rl_ppo.py --seed K --algo ppo_ra
.venv-rl/bin/python3 tools/rl_ppo.py --seed K --algo ppo_ev
                                    # REAL: one training run each (3 seeds
                                    # x 2 -> tools/checkpoints/ppo_ra_v1_sK.*
                                    # + ppo_ev_v1_sK.*; logs out/
                                    # rl_train_ppo_{ra,ev}_20261128_sK.log).
                                    # ppo_ra = OBJECTIVE ONLY (REWARD_RA,
                                    # trains a/b/c like ppo_v1); ppo_ev =
                                    # OBSERVATION ONLY (cand_extra battery_wh
                                    # channel, trains ra_a/ra_b/ra_c, reward
                                    # = the entry-31 law VERBATIM). MEASURED:
                                    # 6143 decisions each, 1830-1896 episodes,
                                    # collected success 100%, ep_rew_mean
                                    # ~5.8-7.1 -> 8.46-8.73, wall 1662-1714 s;
                                    # ppo_ra's TRAINING energy falls (last-10
                                    # ~50-74 Wh vs ~101 first-5) — pricing
                                    # cheapens behavior; ppo_ev's does not.
python3 -I tools/rl_experiment.py --arms inline,rule_based,weights,random,ppo:0,ppo:1,ppo:2,ppo_ra:0,ppo_ra:1,ppo_ra:2,ppo_init:0 --scenarios a,b,c,h1,h2,g1,g2,g3,g4,g5   # GRID-1 (+ 1b twin)
python3 -I tools/rl_experiment.py --arms rule_based,weights,random,ppo:0,ppo:1,ppo:2,ppo_ev:0,ppo_ev:1,ppo_ev:2 --scenarios ra_a,ra_b,ra_c,ra_h1,ra_h2,g4b  # GRID-2 (+ 2b twin)
                                    # (the real cmds take full scenario names
                                    # rl_coord_*; see DESIGN §12.9.13)
                                    # REAL: 130 rows x 2 + 66 rows x 2 — 392
                                    # rows x 2 runs, ALL five gates OK EVERY
                                    # row, ALL digests IDENTICAL across each
                                    # pair, ZERO authority failures.
                                    # MEASURED (out/rl_experiment_20261128_
                                    # grid1a/1b, grid2a/2b): the ppo -20 s
                                    # TRANSFERS to new stages (g3 120v140,
                                    # g4 60v80) and g2 is the strongest
                                    # positive — rule NEVER (its parking
                                    # strands the confirm out of ALL radios),
                                    # ALL THREE ppo seeds close 200; g5 is
                                    # the discriminator: ppo {60,60,270} vs
                                    # ppo_ra {60,60,60} at 16.8 Wh (n=3 —
                                    # SUGGESTIVE not established); ppo_ev's
                                    # NEGATIVE: all 18 stage x seed pairs
                                    # DIGEST-IDENTICAL to blind ppo on the
                                    # energy-VISIBLE stages — SEEING energy
                                    # changed behavior ZERO times.
.venv-rl/bin/python3 tools/rl_energy_audit.py
                                    # ENTRY-38 AUDIT CORRECTION (3rd
                                    # same-family defect, recorded not
                                    # silent): this line was written
                                    # "python3 -I ..." — BARE python
                                    # CANNOT replay the ppo arms (no
                                    # sb3/torch; ImportError PROVEN in
                                    # gates_e38_20261129.log). The
                                    # tool's OWN docstring (line 47)
                                    # always said .venv-rl BARE; the
                                    # historical entry-35 runs used
                                    # the venv (its evidence logs
                                    # carry the OK gate — the printed
                                    # invocation line was simply
                                    # wrong). Same fix on the sweep
                                    # line below; report §9 corrected.
                                    # REAL: gate — RL_ENERGY_AUDIT_OK (5
                                    # items; NEW entry 35): entry 34's 100
                                    # rows re-run BYTE-IDENTICAL, then the
                                    # decomposition — MANDATORY-OBJECTIVE
                                    # IDENTITY (every successful arm latched
                                    # EXACTLY ONE site by c2 — same job), the
                                    # -20 s REAL, the 82-vs-36 Wh invoice =
                                    # POST-LATCH OPTIONAL WORK (stage a:
                                    # pre -1.7 / post +81.4; stage b pre -5.1/
                                    # post -83.9), partition pinned to the
                                    # RAW ledger at 1e-9. Read-only: NOTHING
                                    # retrained, no threshold moved.
.venv-rl/bin/python3 tools/rl_budget_sweep.py [--budgets 80,60,40]
                                    # (entry-38 correction: the sweep's
                                    # arm lists replay ppo/ppo_ra/ppo_ev
                                    # rows, so it needs the BARE VENV
                                    # too — its docstring line 52 said
                                    # so all along)
                                    # REAL: the resource axis MEASURED —
                                    # RL_BUDGET_SWEEP_OK (3 items; 3->4 SINCE
                                    # entry 36: the REMAINING-BATTERY ledger-
                                    # arithmetic item) per run;
                                    # battery is the ONLY changed field (in-
                                    # memory; dumped scenario.json pins it
                                    # per row). MEASURED: primary {600..100}
                                    # -> ZERO deaths (rover_b's push bill is
                                    # 86.6 Wh, the floor BARELY misses it);
                                    # addendum {80,60,40} -> rover_b SHUTDOWN
                                    # at <=80 for every push-basin arm YET
                                    # success stays 1.0 at 60 s — the death
                                    # lands ON OPTIONAL POST-LATCH WORK.
.venv-rl/bin/python3 tools/rl_e35_figures.py
                                    # REAL: E35_FIGURES_OK (6 figures -> out/
                                    # rl_e35_figs + deliverables/figures):
                                    # time-vs-energy by stage x family, the
                                    # generalization cell grid, success/
                                    # energy vs budget (SHUTDOWN markers),
                                    # per-agent energy SPLIT AT THE LATCH,
                                    # comms messages AND bytes, the g5
                                    # decision timelines. Palette run through
                                    # the dataviz validator (5 hues ALL PASS;
                                    # CVD floor-band pair discharged by
                                    # distinct markers + direct labels).
                                    # HONEST LIMIT: the session's Read had no
                                    # image encoder — inputs cross-checked
                                    # numerically; the eyeball pass is OWED
                                    # to the author.
                                    # THE entry-35 knob rides POLICY (21->25:
                                    # the cand_extra channel — base vector
                                    # BIT-IDENTICAL when off, demanded-but-
                                    # absent and unknown-extra RAISE) + COMMS
                                    # (11->14: the hello_battery beacon laws)
                                    # + UAV (54->57: battery_watch pairing +
                                    # both half-knob refusals) + RL_EXPERIMENT
                                    # (11->15: the ppo_ra/ppo_ev labels and
                                    # the pairing-guard refusal BEFORE the
                                    # rollout); tests: system pytest 280
                                    # collected 274 passed 6 skipped (5
                                    # ffmpeg + the sb3-only module skip),
                                    # .venv-rl rl tests (ppo +
                                    # experiment) RE-RUN AT CLOSE: 25 passed.
SINCE 2026-11-29 (entry 37 — DESIGN §12.9.15/15b) THE BATTERY-
CROSSOVER TRAINING DISTRIBUTION RUNS AND THE DECISION PROTOCOL IS
ANSWERED IN ORDER — (a) LEARNED, (b) the pre-existing families stay
BLIND, (c) the READABLE RULE TIES. CPU-only; .venv-rl BARE with
CUDA_VISIBLE_DEVICES="" BEFORE torch; NOTHING historical moved:
entry 34/35/36 checkpoints, grids, figures ride VERBATIM; e1 and its
committed pack grid are the UN-CHANGED evaluation target (GRID-B
re-sweeps it with NEW arms only).
python3 -I -m pytest tests/test_rl_e2.py tests/test_rl_experiment.py
                                    # REAL: entry-37 pins — the e2/e2h
                                    # MIRROR law (loaded scenarios
                                    # differ by EXACTLY the
                                    # hello_battery line; drift RAISES
                                    # as a real defect); battery_watch
                                    # pairs OFF with the broadcast
                                    # (no half-knob); NO candidate
                                    # carries battery_wh on e2h at
                                    # ANY consult (pinned); the e1
                                    # never-re-consult CORRECTION (a
                                    # doomed push ends in SILENCE,
                                    # not a retry); the CERTIFICATION
                                    # five facts as tests (both-
                                    # sufficient (150,150) baseline;
                                    # the 85-ish bill kills EITHER
                                    # hand — fixed_b 86 ok / 85
                                    # NEVER; both polarities land;
                                    # feas HOLDS at (60,70) with 0
                                    # task + 0 SHUTDOWN rows; beacon
                                    # levels update DOWN and never
                                    # exceed capacity) + entry-37
                                    # test_rl_experiment: HAND-SET
                                    # spec shapes (fixed_a/fixed_b
                                    # rover specs; feas bill ==
                                    # rl_train.FEAS_BILL == 85.0,
                                    # single source), label honesty
                                    # ("CROSSOVER"/"PRICING … NOT
                                    # moved"/"HIDDEN"/"e2h"/"Fixed-
                                    # Rover Constant"/"NOT RL"/"85.0"/
                                    # "READS"), and the ppo_bc-on-e2h
                                    # guard REFUSAL (staged fake
                                    # checkpoint; RAISES naming
                                    # battery_wh BEFORE any rollout).
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_ppo.py --self-check
                                    # REAL: gate — PPO_TRAIN_CHECK_OK
                                    # (16->20; NEW entry 37: the DRAW
                                    # LAW is REAL and the ONLY factor
                                    # (13 e2 resets: drawn packs ==
                                    # E2_DRAWS[ep % 12], every NON-
                                    # battery field byte-equal to the
                                    # yaml, e2h candidates carry NO
                                    # battery_wh); ppo_bc self-
                                    # describes honestly (train e2
                                    # ONLY, cand_extra ['battery_wh'],
                                    # reward == entry-31 REWARD
                                    # VERBATIM — PRICING NOT moved);
                                    # ppo_bh is the HIDDEN TWIN not a
                                    # rebrand (e2h ONLY, cand_extra
                                    # EMPTY, base vector dim, SAME
                                    # draws invisibly); the draw is a
                                    # COUNTER not RNG — same seed
                                    # twice -> identical digest
                                    # streams, episodes.csv carries
                                    # the pair by ep % 12).
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -u tools/rl_ppo.py --seed K --algo ppo_bc
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 -u tools/rl_ppo.py --seed K --algo ppo_bh
                                    # REAL: 3 seeds x 2 families ->
                                    # tools/checkpoints/ppo_{bc,bh}_
                                    # v1_sK.{zip,stats.json,diag-
                                    # nostics.csv,episodes.csv}
                                    # COMMITTED; logs out/
                                    # e37_train_ppo_{bc,bh}_v1_sK.log.
                                    # MEASURED: ALL six decisions_
                                    # total 6144 (budget MATCHED to
                                    # ppo_v1); bc 90.2/89.5/90.1%
                                    # training success, last-20
                                    # window 20/20 at every seed,
                                    # approx_kl <= 0.0014; bh
                                    # 51.7/48.8/49.2% — a COIN FLIP —
                                    # last-20 12/7/7, approx_kl <=
                                    # 0.0032; wall 3606.8/3647.3/
                                    # 3616.3 s vs 2688.2/2688.3/
                                    # 2600.5 s; DRAW LAW RE-VERIFIED
                                    # from the committed episodes.csv
                                    # over ALL 27,606 episodes (0
                                    # mismatches; held-out pairs
                                    # NEVER drawn).
bash tools/run_grids_e37.sh
                                    # REAL: GRIDS A/B/C each TWICE;
                                    # run dirs pinned in out/
                                    # e37_grid_dirs.txt. A = rl_coord
                                    # _e2, 25 arms x 6 HELD-OUT PAIRS
                                    # (150 cells x2); B = entry 36's
                                    # COMMITTED e1 pack grid re-swept
                                    # with the 9 NEW arms only (117
                                    # x2 — the design's "7 arms/91
                                    # rows" label was a TYPO, the
                                    # ENUMERATED set ran, recorded in
                                    # §12.9.15b); C = e2h mirror, 7
                                    # arms x 3 pairs (21 x2, label
                                    # 18->21 same handling). ALL 576
                                    # rows pass ALL FIVE gates; ZERO
                                    # authority failures; digest
                                    # identity 150/117/21 per pair-
                                    # run. The PAIR sweep is the
                                    # entry-36 tool EXTENDED (--pairs
                                    # "a_b,…" mutates BOTH packs as
                                    # ONE grid value, pair recorded
                                    # per row): RL_BUDGET_SWEEP_OK
                                    # (4->5) — + PAIR MUTATION REAL
                                    # AND RECORDED + BATTERY FIELDS
                                    # OUTSIDE THE GRID EQUAL THE YAML
                                    # (an un-swept battery touched by
                                    # a pair run is LOUD). SINGLE-mode
                                    # re-proven BYTE-IDENTICAL to
                                    # entry 36's committed rows
                                    # (409fc93f642d / 1e2f7f76ed9d)
                                    # through the changed tool.
CUDA_VISIBLE_DEVICES="" .venv-rl/bin/python3 tools/rl_e37_report.py --gridA <A1> <A2> --gridB <B1> <B2> --gridC <C1> <C2>
                                    # (dirs exactly from e37_grid_dirs
                                    # .txt; log out/e37_report_run.log;
                                    # JSON rides inside run A1)
                                    # REAL: gate — E37_REPORT_OK (7;
                                    # READ-ONLY, expectations FROM
                                    # committed rows): all-5-gates +
                                    # AUTHORITY totals across 576
                                    # rows; digest identity per grid
                                    # WITH the recorded honesty note
                                    # (cross-pair digest IDENTITY
                                    # would prove the AIR never
                                    # carried the pair — behavior
                                    # rides CHOICES); DRAW LAW re-
                                    # check; HOLD != DIE at (60,70).
                                    # MEASURED: choice_tracks_pack
                                    # feas 4/4 + ppo_bc 4/4 EVERY
                                    # seed, ALL other 17 families
                                    # exactly 2/4; swap-flip 2/2 for
                                    # feas/bc vs 0/2 for every other;
                                    # GRID-B fixed_a [86 ok .. 84
                                    # fail] reproduces the committed
                                    # cliff, feas/fixed_b/ppo_bc/
                                    # ppo_bh never fail (SURVIVAL !=
                                    # CREDIT); bc-vs-feas 13/18 with
                                    # the (60,70) REFUSE case the
                                    # trained nets miss; beacon price
                                    # +7513.3..+7570.7 bytes ALL
                                    # HELLO, sends +0.0; 66 dead rows
                                    # / 42 cheaper-when-dead.
bash tools/run_figs_e37.sh
                                    # REAL: E37_FIGURES_OK (7 figures
                                    # -> out/rl_e37_figs + deliverables/
                                    # figures: GRID-B choice-vs-pack
                                    # (new families in VALIDATED hues,
                                    # entry-36 families gray-dashed
                                    # READ from committed sweeps,
                                    # dotted COMMITTED-bill line),
                                    # GRID-A choice + success cells
                                    # (NEVER hatched AND labeled),
                                    # energy vs pair (dead rows
                                    # hatched in BOTH panels), comms
                                    # bytes+sends e2-vs-e2h, training
                                    # curves bc-vs-bh, the two-pair
                                    # DECISION TIMELINE) then
                                    # E37_FIGCHECK_OK (47 items —
                                    # rebuilds all seven from COMMITTED
                                    # inputs, expectations DERIVED
                                    # from rows: 117 markers vs 117
                                    # rows, hatches 1/1 + 30/30 +
                                    # 12/12, timeline 6/6 + 1/1 + 5/5,
                                    # hues inside the validated set,
                                    # zero text collisions, nothing
                                    # off-figure). THE AUDITOR caught
                                    # its OWN bugs again (marker paths
                                    # stored at HALF canonical scale —
                                    # probed; a 6-vs-3 curve expec-
                                    # tation; its MIRROR of the footer
                                    # placement drifted, now replaced
                                    # by CALLING the figure module's
                                    # own place_footer — one source of
                                    # truth) and real FIGURE defects
                                    # were fixed (measured footer band
                                    # replacing a guessed one; a 139-
                                    # char suptitle measured 933 px on
                                    # an 860 px canvas -> wrapped).
                                    # HONEST LIMIT UNCHANGED: a PNG
                                    # Read attempt showed this session
                                    # has NO image encoder either —
                                    # the EYEBALL PASS on all 18
                                    # figures stays OWED, restated
                                    # never glossed.
bash tools/run_gates_e37.sh       # out/gates_e37_20261129.log
                                    # REAL: EVERY src gate UNCHANGED
                                    # (WORLD 17 / COMMS 14 / ROLLOUT
                                    # 19 / CAPABILITY 11 / AGENT 44 /
                                    # UAV 57 / C2 27 / AUTHORITY 26 /
                                    # RUN_MISSION 45 / OBSERVE 21 /
                                    # CHECK 19) and POLICY 31 (25->31,
                                    # menu line updated); RL thread:
                                    # RL_EXPERIMENT 15->18, RL_TRAIN
                                    # 16, RL_BPROBE 7; EVERY isaac
                                    # CPU gate green UNCHANGED — the
                                    # battery now runs --gfx-check
                                    # with the pxr-only venv python
                                    # (bare python has no pxr; the
                                    # gate's OWN refusal was the first
                                    # battery line's FAIL, script
                                    # fixed, VIEW_GFX_CHECK_OK (10)
                                    # this run). LOG NOTE recorded in
                                    # the log ITSELF: the battery's
                                    # venv PPO section and a mistake-
                                    # launched DUPLICATE of the same
                                    # cmd wrote CONCURRENTLY and
                                    # interleaved (two verdict lines);
                                    # the log was truncated at the
                                    # section header and the section
                                    # re-executed ONCE cleanly — no
                                    # other gate affected, PPO_TRAIN
                                    # _CHECK_OK (20) single.
                                    # CLOSE BATTERIES: system pytest
                                    # 294 passed, 6 skipped (5 ffmpeg
                                    # + the honest sb3 importorskip);
                                    # .venv-rl RL-thread tests (test_
                                    # rl_ppo + test_rl_experiment +
                                    # test_rl_e2 + test_rl_train — a
                                    # superset of entry 36's 2-file
                                    # pair at 25) 51 passed in 489 s.
bash tools/run_gates_e38.sh       # out/gates_e38_20261129.log
                                    # entry 38 (CLASS SUBMISSION
                                    # FINALIZATION — zero training,
                                    # zero code paths moved): a RE-
                                    # PROOF battery. EVERY src gate
                                    # UNCHANGED (WORLD 17 / COMMS 14
                                    # / ROLLOUT 19 / CAPABILITY 11 /
                                    # AGENT 44 / UAV 57 / C2 27 /
                                    # AUTHORITY 26 / RUN_MISSION 45
                                    # / POLICY 31 / OBSERVE 21 /
                                    # CHECK 19); RL_EXPERIMENT 18 /
                                    # RL_TRAIN 16 / RL_BPROBE 7;
                                    # EVERY isaac CPU gate green with
                                    # its DOCUMENTED honest states
                                    # riding (cam2_blind_u's uncon-
                                    # verged capture prints its
                                    # honest FAILED line + the
                                    # render_unconverged REFUSE row;
                                    # batch_check prints its
                                    # documented BATCH_CHECK FAILED —
                                    # Stage-B GPU debt, never
                                    # hidden); PPO_TRAIN_CHECK_OK
                                    # (20) RE-RUN (the class-
                                    # critical gate). AUDIT FINDING
                                    # recorded IN the log: the
                                    # e37 script invoked
                                    # rl_energy_audit with a
                                    # --self-check flag the tool
                                    # never had — the usage error
                                    # rode gates_e37 (lines 375-377)
                                    # AND this battery until caught,
                                    # because the verdict grep
                                    # greps capital-E "Error"; the
                                    # audit's REAL gate is its
                                    # DEFAULT run — RL_ENERGY_
                                    # AUDIT_OK (5), entry 34's 100
                                    # rows byte-identical AGAIN
                                    # (3rd time; evidence dir
                                    # rl_energy_audit_20261129_
                                    # 104849) — the failed attempt
                                    # section TRUNCATED at its
                                    # header and RE-EXECUTED ONCE
                                    # (entry-37 precedent), the
                                    # incident recorded IN the log;
                                    # the script fixed. Close:
                                    # system pytest 294 passed /
                                    # 6 skipped (identical to entry
                                    # 37) in 625.4 s; .venv-rl RL
                                    # pair 51 passed in 559.8 s
                                    # (out/e38_pytest_system.log,
                                    # out/e38_pytest_rl.log).
                                    # CHAIN NOTE: two command
                                    # chains misfired (unterminated
                                    # heredoc; an && short-circuit
                                    # hid a skipped step) — nothing
                                    # quoted rides an interrupted
                                    # run; re-executed via tools/
                                    # fix_e38_battery.sh.
bash tools/run_train_e40.sh       # entry 40 (DESIGN §12.9.18 —
                                    # PRE-REGISTERED before the first
                                    # run): the 14-run TRAINING POOL
                                    # (ppo + ppo_bc x seeds 3..9 at
                                    # the FROZEN 6144-decision budget,
                                    # TWO workers; machine guard re-
                                    # samples before EVERY claim and
                                    # NEVER fired — guardwait 0 x14;
                                    # Strata NEVER stopped: 69.0->64.0
                                    # ->65.3->57.9 tok/s + 68.0 mid-
                                    # grids, out/e40_strata_probe.log;
                                    # samples out/e40_machine_sample.
                                    # log). 34,996 s contended wall
                                    # (~9.7 CPU-h) -> out/e40_train_
                                    # summary.log: 14 exit-0 + TWO
                                    # exit-143 INCIDENT lines KEPT,
                                    # never deleted (a queue-re-join
                                    # bug re-queued completed jobs;
                                    # retries SIGTERM'd at 216 s;
                                    # checkpoints untouched — mtimes
                                    # verify; story in DESIGN
                                    # 12.9.18b). Queue claim = ONE
                                    # atomic mv (the RENAME is the
                                    # lock): the old mkdir-lock's
                                    # "mv: cannot stat" noise was
                                    # BENIGN — mv is exclusive, all
                                    # 14 were claimed exactly once,
                                    # proven from ARTIFACTS+exit
                                    # lines, never from marker
                                    # disappearance (verification
                                    # law); fix applied only AFTER
                                    # the pool exited (bash reads a
                                    # live script by OFFSET).
python3 -I tools/rl_e40_report.py --self-check
                                    # REAL: E40_REPORT_SELFCHECK_OK
                                    # (18) — CP/sign/Wilcoxon exact
                                    # machinery checked against their
                                    # DEFINING identities WHILE ZERO
                                    # RESULTS EXIST.
bash tools/run_grids_e40.sh       # REAL: GRID_RUNS_DONE — 5 grids
                                    # x2 = 2,716 rows/RUN (G1/G2 75,
                                    # G3 174, G4 338, G5 4x174), the
                                    # ppo arms need the .venv-rl
                                    # python (entry-38 reproduce law
                                    # rides: bare python CANNOT
                                    # replay them; the script uses
                                    # the venv throughout), manifest
                                    # out/e40_grid_dirs.txt (16 dirs)
                                    # -> out/e40_grids_run.log.
python3 -I tools/rl_e40_report.py # REAL: E40_REPORT_OK (10 gate
                                    # items: counts DERIVED+exact,
                                    # FIVE GATES all-ok on every row
                                    # of BOTH runs, digest identity
                                    # row-for-row all 8 dirs, two-era
                                    # hyper law, never-trained-on-e2v
                                    # PROVEN from 20 sidecars, draw
                                    # law 52,105+19,142 episodes,
                                    # cross-era e1 identity) + the
                                    # VERDICTS: H1 ESTABLISHED at n=10
                                    # (all deltas -20.0 s, exact p=
                                    # 0.00195); H2 LEARNED-at-n=10
                                    # (10/10 4/4, REFUSE gap 0/10
                                    # carried); H3 e60 RELATIONAL /
                                    # e100 MEMORIZED / d180+d300
                                    # RELATIONAL, e-family MEMORIZED
                                    # (fires on the REFUSE gap, every
                                    # sign-flip trap clean); H4 the
                                    # frozen 85.0 bill fails e2v in
                                    # the PRE-DECLARED direction (lost
                                    # work vs death), NEVER re-fit.
                                    # -> out/e40_report.json +
                                    # out/e40_report_run.log.
python3 -I tools/rl_e40_cert.py --manifest out/e40_cert_dirs.txt
                                    # REAL: E40_CERT_OK (25) RE-
                                    # DERIVED from the committed cert
                                    # rows — zero sim re-run; the
                                    # e100 M-death fact included
                                    # (rides in the battery too).
.venv-rl/bin/python3 tools/rl_e40_figures.py
                                    # REAL: E40_FIGURES_OK (7 figures
                                    # -> out/rl_e40_figs +
                                    # deliverables/figures; house-
                                    # validated palette; values from
                                    # COMMITTED rows only; matplotlib
                                    # lives in the venv — bare python
                                    # cannot run this).
.venv-rl/bin/python3 tools/rl_e40_figcheck.py
                                    # REAL: E40_FIGCHECK_OK (20) —
                                    # all seven rebuilt IN MEMORY
                                    # (zero pixels written), marks
                                    # re-derived INDEPENDENTLY from
                                    # rows, hues inside the validated
                                    # set, nothing off-figure, no
                                    # suptitle collisions (the check
                                    # was BORN when the class was
                                    # found). HONEST LIMIT: no image
                                    # encoder in-repo — the EYEBALL
                                    # PASS on the entry-35..40 figure
                                    # corpus STAYS OWED (deliverables/
                                    # submission_audit.md §5).
bash tools/run_gates_e40.sh       # out/gates_e40_20261201.log —
                                    # entry-40 RE-PROOF battery: EVERY
                                    # src + isaac gate UNCHANGED from
                                    # entry 38 (src/isaac untouched);
                                    # RL thread 18/16/7 UNCHANGED;
                                    # cert RE-DERIVED; report self-
                                    # check; energy audit on its
                                    # DEFAULT run (entry-38
                                    # correction rides); rl_ppo self-
                                    # check in TEMP dirs (new check-
                                    # points cannot shift it).
python3 -I -m pytest tests/ -q    # entry-40 close pair: system
.venv-rl/bin/python3 -m pytest -q # battery + .venv-rl RL pair now
  tests/test_rl_ppo.py tests/     # INCLUDING test_rl_e2v.py (8 NEW
  test_rl_experiment.py tests/    # structural pins) — counts land
  test_rl_e2.py tests/test_rl_    # in the close commit message.
  e1.py tests/test_rl_e2v.py
$V/bin/python isaac/visual_playback.py --gfx-check
                                    # REAL: gate — VIEW_GFX_CHECK_OK (13 items;
                                    # 10->13 ENTRY 41b: section 7 now
                                    # CONSTRUCTS the COMPOUND cine body
                                    # (unit-cube parts + [Scale,Translate]
                                    # ops per the law_world lesson) + the
                                    # cine camera ops on the in-memory
                                    # stage AND EXECUTES the mirror law —
                                    # Gf.Rotation(cq) turns -Z/+Y/+X the
                                    # same way cine_law.cam_basis does,
                                    # agreement < 1e-4 on the INSTALLED
                                    # pxr, strata UP, zero Isaac — so the
                                    # projected name tags cannot silently
                                    # point at empty sky;
                                    # 9->10 ENTRY 23: it now CONSTRUCTS
                                    # UsdLux.DomeLight.Define + an intensity
                                    # round-trip on the in-memory stage — the
                                    # --present-light presentation aid is an
                                    # INSTALLED call before the next GPU
                                    # session, not after it) NEW
                                    # 2026-11-22, where $V is the isaaclab VENV (the VENV=
                                    # line in isaac/visual.sh). the class the TEXT guards
                                    # (--ui-check/--stream-check) CANNOT catch: the second
                                    # stream session died at apply()'s FIRST frame on
                                    # Gf.Quatf(Gf.Vec3d...) — an axis-angle ctor these
                                    # bindings DO NOT HAVE (Boost.Python.ArgumentError).
                                    # this gate EXECUTES the installed python bindings:
                                    # pxr ONLY on an in-memory Usd stage — no Kit kernel,
                                    # no GPU, NO Isaac launch — so it runs with strata UP.
                                    # it re-checks that the crash ctor is STILL rejected;
                                    # verifies the CONE heading law NUMERICALLY at four
                                    # yaws (0/90/137.5/-60) against (cos, sin, 0): DEGREES
                                    # in (the yaw stream is degrees — no radians anywhere),
                                    # pxr's Rotation operator* applies the LEFT rotation
                                    # FIRST (verified, not assumed), and the orient op
                                    # REJECTS GetQuaternion()'s DOUBLE quat ("expected
                                    # 'GfQuatf'") — cone_orient's Quatf(real, Vec3f(imag))
                                    # convert is load-bearing; it CONSTRUCTS every other
                                    # new transform too — marker prims + radius/height
                                    # attrs + Vec3f translates, the overhead's explicit
                                    # 24/24 optics + both Gf.Vec2f clip ranges, the shared
                                    # look_at_orient quat through a real op,
                                    # preview_material's opacity knob (the translucent
                                    # beacon) + MaterialBindingAPI.Apply/Bind, and the
                                    # own_vis visibility round-trip (one MORE binding fact
                                    # logged: MakeInvisible stores 'invisible', but
                                    # MakeVisible RESETS to 'inherited' — visible by
                                    # default — NOT a 'visible' token). where a future
                                    # wheel ACCEPTS a shape this code avoids, the gate
                                    # prints a NOTE, never a FAIL: platform drift to
                                    # re-read, not our break.
python3 isaac/visual_playback.py --ui-check
                                    # REAL: gate — UI_COMPAT_CHECK_OK (20 items; 16->20
                                    # 2026-11-23; the BOUND_KEYS WALK inside it
                                    # now covers M too, entry 20 — a GREEN 20
                                    # means the installed KeyboardInput enum
                                    # carries M's NAME, checked before any GPU
                                    # session) NEW 2026-11-22: the CPU class-guard
                                    # BEFORE a GPU session — reads the VENV's
                                    # OWN shipped declarations (no kernel, no GPU, strata up):
                                    # omni.appwindow's python_api.md exposes get_default_app_
                                    # window + get_keyboard; carb/input.pyi carries KEY_PRESS/
                                    # KEY_REPEAT/KEY_RELEASE and NOT the old pressed/released
                                    # pair; every key the window binds exists in KeyboardInput;
                                    # omni.ui's _ui.pyi shows a Label.text SETTER and no model
                                    # member; the viewport utility ships. THE 4 NEWEST pin the
                                    # SHUTDOWN law the THIRD stream session needed: the
                                    # installed omni.kit.app _app.pyi DECLARES post_quit; the
                                    # installed simulation_app source is readable; that source's
                                    # SimulationApp has close/is_running/is_exiting and NO
                                    # quit( at all (Q hit app.quit() — AttributeError — so the
                                    # guard now reads the shutdown law off the stubs BEFORE
                                    # the next session, where before 9/10/13 caught the NAMES,
                                    # the RETURNS and OUR calls but not this path). also prints the
                                    # asset_converter/asset_importer noise VERDICT (the wheel's
                                    # bundled libassimp wants libxml2.so.2 while wheel+system
                                    # ship libxml2.so.16 — NVIDIA packaging mismatch, NOT on any
                                    # playback path, already in the PINNED batch logs whose
                                    # gates all ran green; system libraries untouched absent an
                                    # author decision).
                                    # entry 18 LESSON (the FOURTH stream
                                    # session): ALL FOUR guards stayed GREEN
                                    # while every keystroke died on a LOCAL
                                    # `carb` shadow inside on_key (the Q
                                    # branch's bare `import carb.app`) — the
                                    # class NAMES(9), RETURNS(10) and OUR-
                                    # CALLS(13) guards all miss: the CALL-
                                    # BACK itself must be INVOKED. tests/
                                    # test_visual_keyboard.py now does that
                                    # on CPU (shipped source, fake isaac
                                    # modules); re-injecting the bare import
                                    # turns all three tests RED with the
                                    # author's exact UnboundLocalError.
                                    # entry 19 LESSON (the fifth rhyme): even
                                    # the OUR-CALLS guard (13) missed THIS
                                    # class — --gfx-check EXECUTED cone/camera
                                    # transforms but never an OCCLUDER cube,
                                    # and the 2026-11-23 audit died on COMPOSI-
                                    # TION: ops listed [Scale, Translate] post-
                                    # multiply, so the translate acts FIRST and
                                    # the scale multiplies the center (the bug
                                    # shipped WITH a comment asserting the
                                    # opposite law). a transform fact is only
                                    # visible by CONSTRUCTION: --law-check
                                    # EXECUTES law_world, MEASURES the corners.
python3 -I isaac/visual_playback.py --stream-check
                                    # REAL: gate — STREAM_COMPAT_CHECK_OK (16 items) NEW
                                    # 2026-11-22: the CPU guard for --stream, same law as
                                    # --ui-check — reads what the VENV SHIPS (files + the
                                    # webrtc plugin's own bytes; no kernel, no GPU): the
                                    # livestream 10.x family (.app/.core/.webrtc) is what
                                    # THIS 6.2 wheel bundles (no 5.x streamsdk leftovers);
                                    # the app ext's extension.toml declares the
                                    # primaryStream settings the window sets; its docs say
                                    # it captures the PRESENTED FRAMEBUFFER at
                                    # PostPresentBuffer (why the HUD + cams ride the stream,
                                    # and why an offscreen --no-window SSH present still
                                    # streams); the webrtc binary contains the
                                    # client_connected/client_disconnected carb events AND
                                    # the NvstKeyCode->KeyboardInput map (connect detection
                                    # and streamed keys are REAL in this build, not hoped
                                    # for); carb/events.pyi ships type_from_string +
                                    # by-type pop; carb/input.pyi ships
                                    # subscribe_to_input_events + DeviceType.KEYBOARD (the
                                    # one-subscription law for local AND streamed keys); the
                                    # core bindings carry ovls_isClientConnected (a second
                                    # detection path); the shipped SimulationApp adds
                                    # --no-window when DISPLAY is absent and documents
                                    # hide_ui for live streaming. PASS = the NAMES exist;
                                    # it never promises the WIRE works (firewall/NAT are
                                    # the author's) — the SSH stream run is the author's.
python3 -I src/check.py             # REAL: no args = CHECK_CHECK_OK (19 checks:
                                    # 18->19 ENTRY 30 — _world_from now REBUILDS
                                    # planted world.boxes too (the CONFIRM_LAW
                                    # replay died on the rl_coord family's wreck
                                    # slab — AUDITOR bug, found by the new stage,
                                    # fixed per the entry-21 law: fix the auditor,
                                    # never the world; unit pin added; NO pinned
                                    # scenario has boxes, no pinned trace moved);
                                    # 12->13 entry 17; 15->18 ENTRY 26 — the
                                    # two-source PAIRING law + the
                                    # relayed_from-without-knob forgery
                                    # (catches listed below); 13->15 ENTRY 24 — the
                                    # COMMS_AUDIT was WRONG, not the world:
                                    # mids are PER-FLOW so the same mid can
                                    # reach ONE recipient as two different
                                    # messages (the pinned adaptive ledger
                                    # carries 6 collisions today, m000010 =
                                    # c2's ORDER AND rover_a's HELLO), and
                                    # the audit's last-write-wins map made a
                                    # LEGITIMATE cite look un-landed on the
                                    # isaac-fed d10 run (m000158 delivered
                                    # 286.4, cited at 290.0, a late HELLO of
                                    # the SAME number at 290.3 overwrote it).
                                    # The audit now reads the EARLIEST
                                    # landing; its teeth RE-PINNED both ways
                                    # (a late collision must NOT un-land a
                                    # genuine cite; a cite moved before its
                                    # only landing still FAILS). Entry 24's
                                    # fix moves NO digest — the comms rows
                                    # are untouched, only how the auditor
                                    # reads them. + a live-run reality note:
                                    # all FIVE gates score an isaac-fed live
                                    # dir UNCHANGED (DETERMINISM replays it
                                    # from scenario.json alone — the feed is
                                    # scenario DATA), and CONFIRM_LAW is the
                                    # gate that REFUSES a forged pixel (the
                                    # d10-forgery pytest pins it on the real
                                    # occluded geometry). clean s1 + clean s2 scored from their own
                                    # dumps + 16 tamper catches (13->16 ENTRY
                                    # 26: an accept1 row wearing a
                                    # confirm_required=2 POLICY (the pairing
                                    # law — a need-2 arm must cite N distinct
                                    # reporters, each owning a confirmed: row,
                                    # and goal_met must follow an accept the
                                    # policy can actually support), and a
                                    # relayed_from on a REPORT whose fleet spec
                                    # never armed the relay-provenance knob —
                                    # the SAME shape as the revoke catch, one
                                    # law over: a row without its mechanism is
                                    # FORGERY) — incl. a
                                    # deleted world_edits row, a work_done
                                    # decision stripped from its edit, s2's
                                    # task row RELABELED to c2 (the AUTHORITY
                                    # gate re-scores WHO decided against the
                                    # map seated AT that t — grant windows
                                    # replayed — relabeling a ledger is CAUGHT,
                                    # not believed), and FORGED capability
                                    # rows: a capped TASK addressed to a robot
                                    # the fleet says declares nothing, and an
                                    # accept_task row naming a cap its agent
                                    # never declared), and a FORGED :stale task
                                    # row — the suffix stamped onto s2's cap-free
                                    # trace, where NO TASK payload carries stale_s
                                    # and no tasker declares a stale_task_ok_s
                                    # knob: a stale claim with no fact behind it
                                    # is CAUGHT, not believed), and a FORGED
                                    # task_timed_out row stamped onto s2's
                                    # KNOB-FREE fleet — no tasker there declares
                                    # answer_timeout_s, so no retry/timeout row
                                    # can lawfully exist at all: a timeout with
                                    # no timeout law behind it is CAUGHT, not
                                    # believed), and a FORGED revoke_task row —
                                    # s2's task row relabeled into a rover_b
                                    # release the fleet never authorized (no
                                    # revoke_on_unseat knob in any spec): a
                                    # revocation with no release law behind it
                                    # is CAUGHT, not believed).
                                    # With an out dir: prints DETERMINISM /
                                    # COMMS_AUDIT / AUTHORITY / CONFIRM_LAW /
                                    # ENERGY _OK or _FAILED with the run's own
                                    # numbers (AUTHORITY scores every
                                    # task:/answer_yes:/answer_no: row — the
                                    # ACTS of assignment authority — against
                                    # the tier the map seats assignment on at
                                    # that row's t; asking/obeying/relaying is
                                    # not deciding and is not scored; plus the
                                    # capability check — a capped TASK's payload
                                    # cap and every accept_task row must name a
                                    # cap capability.registry — the SAME
                                    # registry the brains consult, so gate and
                                    # brain cannot disagree — says the hand
                                    # DECLARED (reject/track/wait rows
                                    # deliberately unscored: declining and
                                    # waiting are not deciding); plus the STALE
                                    # law read BOTH ways from the dump — every
                                    # `:stale` decision row must name a TASK send
                                    # carrying stale_s INSIDE its tasker's own
                                    # window (max_fix_age_s < stale_s <=
                                    # stale_task_ok_s, knobs from that fleet
                                    # spec), and every stale_s-carrying send
                                    # needs its `:stale` row); plus the ANSWER-
                                    # TIMEOUT law read FROM THE DUMPS: every
                                    # task_retry:/task_timed_out: row must belong
                                    # to a tasker whose OWN fleet spec declares
                                    # answer_timeout_s (a knob-free fleet cannot
                                    # lawfully produce either row); plus the
                                    # RELEASE law (entry 17): every work/
                                    # revoke_task: row must belong to an agent
                                    # whose OWN fleet spec declares
                                    # revoke_on_unseat (a revoke row with no
                                    # release law behind it is forgeried out of
                                    # the ledger, and the gate refuses); exit 1
                                    # if any fails. Re-runs the
                                    # saved scenario, REPLAYS its world_edits,
                                    # re-detects the confirms by geometry on
                                    # the OPENED world, re-derives every Wh.
python3 -I src/observe.py           # REAL: no args = OBSERVE_CHECK_OK (21 items;
                                    # 12->21 2026-11-23 entry 20 — the RESEARCH
                                    # layer: energy_at + energy_split (TWO billing
                                    # paths MEASURED EQUAL on pinned rover_b:
                                    # wh_left delta 85.405 == 83.585 move + 1.82
                                    # tx; c2 honestly None), comms_tally (tx/rx/
                                    # drop n+bytes + measured latency t-t_sent),
                                    # key_events (the ONE event law behind window
                                    # screenshots + package events.jsonl + the
                                    # card's event line — GROUND-labeled authority
                                    # edges/faults, relays excluded from
                                    # discovery), research_card (every label;
                                    # camera = WINDOW state; next recd = LEDGER
                                    # FUTURE; model version UNKNOWN WITH REASON —
                                    # no model runs in this sim) +
                                    # 10->12 2026-11-23: the NON-HELLO LANDINGS —
                                    # the merged feed carries relayed TASK/ORDER
                                    # deliveries with their send stamps, and the
                                    # panel's heard line cites the TASK that
                                    # landed at the accepting rover at 132.4
                                    # beside its accept at 133 — the knowledge
                                    # clock starts at DELIVERY, not at send; and
                                    # UNKNOWN for c2 at t=0.5, heard NOTHING yet)
                                    # NEW
                                    # 2026-11-23 (entry 14, the KNOWLEDGE layer): a
                                    # pure READ layer over one trace (six ledgers +
                                    # notes.jsonl when present + scenario.json) — it
                                    # simulates NOTHING and re-derives no physics.
                                    # beliefs REPLAY each brain's OWN consumption law
                                    # from delivered rows (last-HELLO fix uav/c2,
                                    # first-report-wins min-stamp c2, setdefault
                                    # first-contact uav, ORDER-named = tier-1, own
                                    # REPORT = own pixels while RELAYS are not), fix
                                    # ages GRADED by the agent's own max_fix_age_s
                                    # window; authority at t from the dumped map +
                                    # grant windows (the same data holds() consulted);
                                    # the seven research questions (what the
                                    # delegator knew at its delegation time; why
                                    # rover_b and not rover_a — the note's candidate
                                    # rows carry fix age / grade / distance / cap /
                                    # ban; link-awareness separating LEDGER evidence
                                    # from LABELED scenario ground truth; stale
                                    # acting; rejection reasons with the rule that
                                    # recorded them; wait-reason attribution; the
                                    # cite-chain from the confirm-accept row back
                                    # through delivered mids) answer from ROWS — and
                                    # where nothing was recorded they print the
                                    # UNKNOWN tag, never an invented thought; a run
                                    # without notes answers the candidates question
                                    # UNKNOWN. Trace.load opens a dumped sweep cell
                                    # and reproduces the live Trace decisions
                                    # exactly.
```

## the charts (offline, PIL only; no matplotlib on this box — 3 BUILT for x1)

```bash
python3 -I viz/x1_charts.py [--check] [DIR]
                             # REAL 2026-11-23: the x1 charts the sweep
                             # EARNED (this section's house rule — load
                             # the dataviz skill before the first chart
                             # — OBEYED: the palette passed the skill's
                             # six-checks validator; the first amber
                             # FAILED 3:1 contrast and was re-stepped).
                             # Reads a sweep dir's summary.json — never
                             # re-simulates (a chart is a VIEW of the
                             # ledgers, not a second measurement).
                             # Writes <dir>/charts/: completion.png
                             # (unfinished cells are honest NEVER bars,
                             # never a missing bar), latency.png (the
                             # scoreboard's med formula), comms.png
                             # (tx bytes). --check = CHARTS_OK gate.
# PLANNED, not implemented — one script per chart, reading out/<stamp>/:
python3 viz/mission_map.py  out/<stamp>    # map GIF with live radio-link edges
python3 viz/who_decides.py  out/<stamp>    # THE primacy chart
python3 viz/msg_flow.py     out/<stamp>    # swim-lanes: orders/reports/votes + outages
python3 viz/energy_time.py  out/<stamp>    # battery curves + task annotations
python3 viz/link_health.py  out/<stamp>    # adjacency-over-time + latency + t2fc
python3 viz/scoreboard.py   out/...        # variant comparison table
```

(viz code must load the dataviz skill before first chart is written.)

## Isaac (phase 2) — the BRIDGE is real (CPU); the render is AUTHOR-run

the contract inherited from the baseline: the offline rollout is the
deterministic BRAIN; Isaac only RENDERS what the ledgers already
claimed, and CPU gates hold the renderer to the law. Isaac launches
stay AUTHOR-run only, only in a strata-down window. And the sim never
waits for movies: it renders EVIDENCE FRAMES — one per claim.
Per the 2026-11-20 realignment this whole section is a VALIDATION +
VISUALIZATION track — explicitly not a gate on research progress
(DESIGN §12.4); the research queue never waits on a GPU window.

the THREE testing levels, kept SEPARATE on purpose (do not confuse
them): (1) PYTHON SIM TESTS — the pytest battery + the layer self-
checks, always CPU, run any time, no Isaac anywhere; (2) ISAAC
PLAYBACK + VALIDATION — everything in this section: the CPU sim ran
FIRST, its ledgers' claims become rendered evidence frames, and the
audit demands pixels agree with the ledger; (3) INTERACTIVE ISAAC
EXPERIMENTS — isaac supplies observations and environmental feedback
and the agents decide what to do in the loop: NOT BUILT. level 2
re-proves GEOMETRY; it NEVER validates comms, authority or decision
behavior (those live in the ledgers, and the scoreboard reads THOSE)
— playback is not an experiment, and nothing here pretends it is.
since 2026-11-22 level 2 ALSO has a VISIBLE interactive window
(./isaac/visual.sh, below) — watching, scrubbing, inspecting the same
law's world with the HUD the ledgers dictate — but a window is not a
new level: it makes NO claims, validates nothing, and its HUD says
PLAYBACK on every frame, recorded or not.

for x1 specifically, level 2 CAN validate all four physical claims
the arms make (the uav's discovery of crash_w = its resolvable
window captures; the blocked line of sight = the pre-shove controls;
the debris shove = the law cubes clearing at t_edit; two agents on
ONE site = rover_b and uav each claiming crash_w) — and the batch
checker PROVES the three arms render the SAME environment before
any cross-arm comparison is trusted (identical world/markers/
occluders/rigs, identical edit boxes; only the shove's t differs,
and that t IS the policy).

```bash
python3 -I isaac/manifest.py $(ls -td out/*/ | head -1)  # REAL (CPU): writes isaac_manifest.json
                             # into the out dir — marker cubes on the loader's OWN
                             # ground+0.6 law (it IMPORTS src/world.py: the loader
                             # is the law), camera rigs straight from the scenario
                             # yaml (focal/aperture/min_px), the pose stream with
                             # yaw DERIVED from motion (the ledgers store no
                             # heading; inventing one would be a lie), and the
                             # CAPTURES: one evidence frame per claim the decision
                             # ledger made — every saw/confirmed pair sampled
                             # every 10 s across its credited window (expect
                             # "resolvable") + pre-saw controls (expect
                             # "not_resolvable"). measured on the real runs:
                             # s2 -> 22 captures (10 window + 12 controls),
                             # s1 -> 8. a digest pins the whole capture list.
python3 -I isaac/pixel_audit.py $(ls -td out/*/ | head -1)  # REAL (CPU), honest even
                             # before any frame exists (all MISSING -> FAILED):
                             # reads isaac/frames/<agent>/<frame> with an
                             # INDEPENDENT copy of the resolve law (pinhole
                             # px >= min_px, deliberately NOT imported from
                             # world.py — if the two laws ever disagree the
                             # audit SHOULD fail) + the marker's chroma blob
                             # (emissive red, largest component, bbox) AT THE
                             # PRINCIPAL POINT: since entry 21 only a
                             # component whose bbox overlaps a ±2 px window
                             # at ((W-1)/2,(H-1)/2) counts as THE MARKER —
                             # every capture aims_at the marker (audited
                             # premise; a manifest that stops aiming at it
                             # FAILS with AUDIT PREMISE MOVED), so the
                             # marker projects THERE and the map's rust
                             # rocks elsewhere are scenery. thresholds and
                             # min_px UNCHANGED — the fix was WHERE we look.
                             # every claim must agree with the pixels. the
                             # controls are the payoff: s2 claims the pile
                             # hides crash_w from every angle before the
                             # shove — if a control frame shows the blob,
                             # the GEOMETRY lied. PIXEL_AUDIT_OK / exit 1.
# ---- the OFFLINE cycle (added 2026-11-22 close — THE default path;
# no Claude, no local model, one command, results all on disk):
#   PREP (CPU, WITH the model up): manifest.py per dir (above), then
#   the digests PINNED in isaac/offline_batch.json and committed.
#   test_isaac.py pins config == manifests on disk: if PREP drifts the
#   suite goes RED, and preflight REFUSES to render the drift.
tmux kill-session -t strata          # 1. free the GPU (author's own hands)
./isaac/offline_batch.sh             # 2. THE ONE COMMAND. preflight of the pinned
                             # digests, then one subprocess per dir running
                             # isaac/render_playback.py (its exit frees the GPU
                             # before the next dir starts); a crashed or HUNG
                             # render is RECORDED (killed at timeout_s), never
                             # strands the batch (deliberate: no set -e); every
                             # log -> <dir>/isaac/render_log.txt; everything ->
                             # out/isaac_batch_<stamp>/summary.json.
                             # pinned batch: the shipped four (s2_..132447
                             # + three x1 arms 13404x, 22 captures each =
                             # 88 frames, rendered 193341) + TEN live
                             # capture plans (d0/d10 + the eight entry-26
                             # cells; isaac/offline_batch.json pins each
                             # dir's digest, capture count and research
                             # block; blind_both pins ZERO captures).
tmux new -s strata -d ~/Strata/run-iq3_s.sh  # 3. model back on
python3 -I isaac/batch_check.py latest # 4. CPU analysis (safe with strata up):
                             # per-dir RENDER status (frames found vs demanded,
                             # missing NAMES, log tails) + pixel_audit verbatim
                             # per arm + x1 ENV AGREEMENT + a cross-arm blob
                             # probe (delegated vs adaptive demand IDENTICAL
                             # capture lists — the two separate renders must
                             # reach the SAME resolvable/blind verdict per
                             # frame; blob px may jitter a few px at the AA
                             # boundary — a VERDICT FLIP is the renderer
                             # disagreeing with itself) + the known py-vs-
                             # isaac differences. report json in the batch dir.
                             # CURRENT VERDICT (entry 21, on the FIXED-law
                             # batch out/isaac_batch_20261123_193341):
                             # BATCH_CHECK OK — 88/88 captures agree, zero
                             # verdict flips; stage-A gate SATISFIED.
                             # LIVE-FAMILY SESSION 2026-11-26 (entry 27):
                             # out/isaac_batch_20261126_135853 rendered the
                             # TEN live capture plans (blind_both painted
                             # ZERO honestly — zero captures demanded; its
                             # rc=1 was the renderer's OLD zero-capture
                             # exit — entry 28 exits 0 there and opens a
                             # header-only ledger; old batch summaries keep
                             # their recorded numbers, never rewritten);
                             # batch_check: every demanded frame FOUND,
                             # env agreement, 13/14 dirs audit-GREEN and
                             # ONE FAIL — cam2_d0 uav/crash_w@246 blob_px=0
                             # where px_pred 14.4 demands resolvable —
                             # which the cross-arm probe ALSO flagged: the
                             # ONLY verdict flip among three cells sharing
                             # manifest digest 414f5168… (blob 0 / 27 / 16,
                             # byte-identical inputs). Root cause measured:
                             # RENDER STATE — one orchestrator step per
                             # capture, and the FIRST step at a fresh pose
                             # ships the PREVIOUS view's RTX accumulation/
                             # denoise/exposure (frame at capture index 5,
                             # uav cam unseeded through the probe; center
                             # chroma 35 px vs 100-269 in same-pose
                             # neighbors; marker IS there, blown core at
                             # the principal point). FIXED renderer-side
                             # (warm_to_convergence + seed every cam's
                             # first pose; LAW_CHECK 8->11); the run's OWN
                             # feed rode the PARENT's pinned frames (uav@
                             # 246 sha 95dfe5d3, blob 26, detected), so NO
                             # decision, digest or claim moved. Defect
                             # bytes preserved under <batch dir>/
                             # defect_evidence/ (defect_note.json).
                             # ENTRY 27 FOLLOW-UP (the author's law:
                             # WARM_NOT_CONVERGED is an explicit
                             # evidence-quality failure, NEVER silently
                             # a positive or a negative): the warm-law
                             # renderer writes its OWN per-capture
                             # ledger isaac/render_convergence.jsonl;
                             # batch_check reads it per dir — a
                             # WARM_NOT_CONVERGED capture is printed
                             # UNRESOLVED CAPTURES + flips all_ok
                             # (pixel_audit refuses it from the LEDGER
                             # before pixels; isaac_observations gives
                             # it the render_unconverged verdict — no
                             # blob/sha/bracket-edge/candidate; the
                             # live seam REFUSES a cell on such a
                             # frame); dirs rendered BEFORE the ledger
                             # exist (the 193341 batch) are REPORTED
                             # "no render_convergence.jsonl — pre-
                             # warm-law render" — documented, never
                             # guessed, convergence never invented
                             # from absence. Gates rebaselined by the
                             # teeth: PIXEL_AUDIT 14->18,
                             # ISAAC_DETECTIONS 17->24, BATCH_CHECK
                             # 7->11.
                             # ENTRY 28, SAME DAY: that warm-law re-render
                             # RAN (out/isaac_batch_20261126_175638): all
                             # 10 dirs painted, cross-arm probes showed
                             # ZERO verdict flips (uav@246 now measures
                             # 37 / 30 / 37 px — entry 27's 0/27/16 family
                             # is GONE) — but the convergence guard's OWN
                             # stopping test sat below the measured noise
                             # floor: the 23 pose-matched twin pairs
                             # across cam2_d0/v2_cut (digest 414f5168…)
                             # differ by mean-abs pixel 0.267 AT BEST /
                             # 1.29 mean (same manifest, v2_d0's render
                             # sits 66.8 off — cross-render exposure
                             # doubles mean_px 71->128), while WARM_TOL
                             # 0.05 could ONLY be met by byte-identical
                             # fetches: 170/173 captures hit the 12-step
                             # cap UNRESOLVED; the only 3 accepts (3-5
                             # steps, one capture, noise-inconsistent
                             # across dirs) are that duplicate-read
                             # signature. Entry 28 RETOOLED the law onto
                             # the CONSUMER axis: consecutive FRESH
                             # frames (content sha256 differs) agree on
                             # the pixel_audit verdict (centered blob >=
                             # min_px); WARM_AGREE_PAIRS 2 (3 frames must
                             # close); WARM_MAX_STEPS 12->32 (measured
                             # precedent: 30-step black probe); every
                             # step records {step,sha8,mad,blob_px,fresh}
                             # in the ledger row; NOT-CONVERGED keeps
                             # EVERY entry-27 refusal, now with the
                             # reason NAMED. Gates: LAW_CHECK 11->13,
                             # ISAAC_DETECTIONS 24->25; the zero-capture
                             # control exits 0 + header-only ledger;
                             # experiment_package reads JSONL strictly
                             # (empty control packages as 0 rows,
                             # CORRUPTION named by file+line — the
                             # blind_both JSONDecodeError, retired at
                             # BOTH ends: writer + reader).
                             # ENTRY 29, SAME DAY: the RETOOLED re-
                             # render RAN (out/isaac_batch_20261126_
                             # 192426 — after --probe ran clean on its
                             # picks, and a solo cam2_d0 batch
                             # (191811) audited CLEAN): 10/10 painted,
                             # 7/10 audits GREEN, cross-arm probes
                             # ZERO verdict flips — and THREE cells
                             # (cam2_d0 / cam2_blind_u / v2_cut)
                             # UNRESOLVED on ONE capture: rover_b/
                             # crash_w_t00243.00.png. Its OWN ledger
                             # answered the author's five questions:
                             # no alternation (blob 0 at EVERY step;
                             # twins converge at 3 steps blob 0; the
                             # view detects 146/147 at t=245), no
                             # world change (same digest; the capture
                             # is a DECLARED control "sim never
                             # resolved crash_w for rover_b before
                             # t=245.0"), frames NOT fresh (steps
                             # 3..32 all sha8 771fa16b, fresh=False),
                             # criterion defect YES (reason said
                             # verdict_never_agreed while the verdict
                             # AGREED 30x — the classifier missed a
                             # frozen TAIL; 26 further reads of a
                             # dead buffer), and camera/exposure NO:
                             # the PNG is mean 0.000 uniq 1 and BYTE-
                             # IDENTICAL across three render sessions
                             # — a never-written all-zero buffer: the
                             # render product DIED (the twins render
                             # the same pose lit; the same dir 26 min
                             # earlier was CLEAN — cross-run
                             # flakiness). Entry 29: trailing-run
                             # classifier (the reason never blames a
                             # verdict for a dead FEED),
                             # WARM_DEAD_FEED_READS 4 (stops early),
                             # ONE render-product rebuild on the same
                             # camera prim (WARM_FEED_REBUILT/-FAILED;
                             # feed_rebuilt rides the ledger), and
                             # --probe-capture AGENT/FRAME for
                             # targeted single-capture GPU
                             # measurement. Impact: NONE — a declared
                             # negative control measuring blob 0
                             # everywhere it has ever been painted;
                             # no belief/REPORT/goal row rides it;
                             # goal times stand (290x6, 300, 310,
                             # never x2). LAW_CHECK 13->16, pytest
                             # 226->227; failed frames + 32-step
                             # ledgers PRESERVED exactly as rendered.
                             # THE TARGETED WINDOW THIS FILE NOW OWES
                             # (author, strata-down) — SMALL FIRST:
                             # does the wake revive a dead product on
                             # REAL bytes? ONE capture, one dir:
#   tmux kill-session -t strata
#   $V isaac/render_playback.py out/x1_adaptive_live_cam2_d0 --probe --probe-capture rover_b/crash_w_t00243.00.png
#     ($V = the batch venv: GPU but NOT evidence — the capture that
#     froze, through the SHIPPED warm law INCLUDING the dead-feed
#     wake; per-step sha8/mad/blob/fresh + step frames -> out/
#     render_probe_cam2_d0/, never the pinned dir. Expect: if a
#     product death recurs, WARM_FEED_REBUILT then CONVERGED; if the
#     feed never dies in this run, a clean 3-step settle is ALSO an
#     answer — the freeze is rare and the wake is the backstop.)
#   ./isaac/offline_batch.sh --only x1_adaptive_live   # TEN live
#     dirs, one render generation (the four pinned arms KEEP their
#     193341 frames); then <strata back>:
python3 -I isaac/batch_check.py latest  # expect: ZERO UNRESOLVED,
                             # ZERO verdict flips, all_ok, blob
                             # jitter REPORTED (convergence buys the
                             # VERDICT, never byte-equality)
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_cam2_d0
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d0
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d10
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_cam2_blind_r
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_cam2_blind_u
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_cam2_blind_both
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_v2_d0
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_v2_blind_r
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_v2_delay_u
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_v2_cut
                             # every live dir: zero render_
                             # unconverged verdicts; blind_both stays
                             # the ZERO-row honest control. THEN the
                             # TEN packages:
python3 -I tools/experiment_package.py out/x1_adaptive_live_d0 out/x1_adaptive_live_d10 out/x1_adaptive_live_cam2_d0 out/x1_adaptive_live_cam2_blind_r out/x1_adaptive_live_cam2_blind_u out/x1_adaptive_live_cam2_blind_both out/x1_adaptive_live_v2_d0 out/x1_adaptive_live_v2_blind_r out/x1_adaptive_live_v2_delay_u out/x1_adaptive_live_v2_cut
                             # all exit 0 with package/ ledgers +
                             # evidence_index + experiment_meta
                             # (DECISION ENGINE: Rule-Based
                             # Baseline on every row). WHEN THOSE
                             # PASS, STAGE-B VALIDATION CLOSES — and
                             # only then the FIRST RL coordination
                             # experiment begins (author's order:
                             # never on an open evidence debt; the
                             # Rule-Based Baseline label NEVER moves
                             # onto a learned arm — an RL arm rides
                             # its own engine stamp + the SAME
                             # check.py gates).
                             # the FOUR pinned arms KEEP their 193341
                             # frames (they passed); one comparison
                             # family rides ONE render generation —
                             # mixing generations is what the probe
                             # exists to catch.
python3 -I isaac/isaac_observations.py out/s2_confirm40_base_20261122_132447
python3 -I isaac/isaac_observations.py out/x1_centralized_base_20261122_134043
python3 -I isaac/isaac_observations.py out/x1_delegated_base_20261122_134044
python3 -I isaac/isaac_observations.py out/x1_adaptive_base_20261122_134046
                             # 5. STAGE A (entry 22, DESIGN §12.6 — the
                             # sibling DIRECTION of the audit: pixels ->
                             # ASSOCIATED observations (agent/site/t/pose/
                             # frame+sha256/bbox) -> compared against the
                             # recorded saw:/confirmed:/REPORT rows; CPU,
                             # strata UP, needs NO new GPU render).
                             # writes ONLY into isaac/: observations,
                             # observation_compare, observation_candidates
                             # (REPORT-shaped seam shape, unrouted, NEVER
                             # fed — stage B's future input). the six
                             # ledgers byte-frozen by construction, so
                             # pinned digests cannot move.
                             # CURRENT VERDICT (entry 22, same four
                             # 193341 arms, measured 2026-11-23):
                             # ISAAC_DETECTIONS_OK 22/22 in EVERY arm —
                             # 88/88 AGREE; detected 10 / not_detected 12
                             # per arm; 0 below_min_px, 0 unavailable, 0
                             # premise_moved; first positive == sim saw
                             # for BOTH camera agents; every sim flip
                             # inside the pixel bracket (bracket width =
                             # the capture grid, 2 s wide at the flip);
                             # 10 candidates/arm, candidate bytes == the
                             # LIVE comms formula (87 B for this site's
                             # contact REPORT).
# the MANUAL single-dir path stays (author-run, NEVER from chat; the
# EULA lives in isaac/run.sh, the human's own file):
tmux kill-session -t strata
./isaac/run.sh $(ls -td out/*/ | head -1)  # renders ONLY the manifest's captures,
                             # into isaac/frames/ (isaac/render_playback.py,
                             # isaaclab venv)
tmux new -s strata -d ~/Strata/run-iq3_s.sh
python3 -I isaac/pixel_audit.py $(ls -td out/*/ | head -1)  # ...then THIS must go green
```

# ---- the TWO EXECUTION MODES (2026-11-22): headless batch vs VISUAL.
# both run with NO Claude and NO local model in the loop; both are
# AUTHOR-run in a strata-down window (the GPU law is unchanged).
#   MODE 1 — HEADLESS BATCH (automated validation): offline_batch.sh
#     -> batch_check.py. unchanged above; that is what makes claims.
#   MODE 2 — VISUAL (watching + inspecting), added 2026-11-22:
tmux kill-session -t strata          # free the GPU (author's hands)
./isaac/visual.sh $(ls -td out/*/ | head -1)   # ONE command, a WINDOW opens:
                             # preflight runs BEFORE any GPU boot (no
                             # isaac_manifest.json in the dir -> REFUSED,
                             # no window on a broken story; PREP it CPU-
                             # side with isaac/manifest.py first).
                             # options: --speed 40 (sim s per real s),
                             # --view rover_b (start in an agent's eyes),
                             # --record (start recording; also R),
                             # --rec-res 960 (entry 23: was 640 — that
                             # UNDER-sampled the 960/1920 rigs AND shrank
                             # the burned caption with it; 0 = window
                             # size), --hud-font 17 (entry 23: the 13 px
                             # default was the other half of the author's
                             # "tiny text" complaint), --present-light 0
                             # (default = the map's OWN lighting rides
                             # untouched — the raw agent evidence; 4000
                             # defines ONE labeled /PresentationAmbient
                             # DomeLight for PRESENTATION only, NEVER a
                             # camera-geometry change, and the window
                             # SHOUTS that it did), --no-hud-window,
                             # --stream (serve the picture over WebRTC —
                             # see the SSH EYES block below).
                             # keys: SPACE pause/resume, C next cam
                             # (overhead -> each agent's eyes), F follow
                             # (overhead tracks one agent, cycles off),
                             # TAB cycle the FOCUS agent, V clean view
                             # (hides the overlay; burned captions keep
                             # the PLAYBACK line — honesty unaffected),
                             # M research card (the SECTIONS: MISSION /
                             # SELECTED AGENT / CURRENT ACTION /
                             # AUTHORITY / OBSERVATIONS / DECISIONS /
                             # COMMS / ENERGY & DATA / RECENT EVENTS —
                             # entry 20's card law, entry 23's readable
                             # layout; one overlay, TWO texts, both
                             # FETCHED through replay_law -> observe),
                             # , / . step one LEDGER row back/fwd, [ / ]
                             # seek +-10 sim s, - / = half/double speed,
                             # R record on/off, I inspect (state + chain
                             # dump now), L mission log to t, Q quit.
                             # The viewport is an ordinary isaac viewport:
                             # drag-orbit / wheel-zoom anytime.
                             # recording -> <out>/isaac/visual_recording/
                             # <stamp>/ PNG sequence + meta.json +
                             # events.jsonl (every frame row carries BOTH
                             # clocks — sim t + wall — and the first 4 HUD
                             # lines burned top-left, TrueType-sized and
                             # wrapped since entry 23, so a clip can never
                             # hide that it is playback); event crossings
                             # shoot ONE screenshot per BATCH from the
                             # EVENT AGENT's own eye cam (named
                             # event_<kind>_t_<agent>_<view>.png, sidecar
                             # rows mark shares_shot twins) into events/;
                             # THE VIDEO STEP, CPU, strata UP, after the
                             # session: python3 -I isaac/encode_video.py
                             # <rec_dir> -> video.mp4 (H.264) +
                             # video_sidecar.jsonl (frame -> sim t, one
                             # row each, MEASURED non-constant dt stats —
                             # no constant-interval claim) + chapters at
                             # the key_events. ffmpeg resolves in order:
                             # --ffmpeg, $FFMPEG, PATH, then the
                             # imageio-ffmpeg wheel (installed on this box
                             # WITHOUT sudo — the system stays untouched).
                             # meta.json names the exact encode command.
                             # FIRST RUN 2026-11-22 (the user's window):
                             # booted, preflight held, GEOMETRY RIGHT
                             # ("law swap: 778 map prims hidden behind
                             # 778 cubes; 0 names unresolvable") — then
                             # died on the UI, not the story: this
                             # build's omni.ui Label has NO model path
                             # (text is a property), and omni.appwindow
                             # dropped its old module getter + the per-
                             # window keyboard-interface pair. both
                             # fixed to the shapes this venv's OWN
                             # shipped code uses (isaaclab's keyboard
                             # device; isaacsim's interactive policy
                             # example): lab.text=... + word_wrap, and
                             # get_default_app_window().get_keyboard()
                             # + carb.input.subscribe_to_keyboard_events
                             # — kinds KEY_PRESS/KEY_REPEAT/KEY_RELEASE
                             # (KEY_REPEAT is autorepeat as its own
                             # kind: ignoring it replaces the old
                             # held-set hack). the crash law: main()
                             # holds the ONE close call every path
                             # takes — traceback prints, exit 1, and a
                             # recording's finally still writes meta
                             # with clean_exit:false. a crash can never
                             # strand the GPU. --ui-check (gates menu
                             # above) is the class-guard: it reads the
                             # venv's shipped API declarations on the
                             # CPU BEFORE the next window. the
                             # asset_converter + asset_importer startup
                             # ERRORS are PRE-EXISTING wheel noise —
                             # the PINNED offline-batch logs carry the
                             # same two (bundled libassimp wants
                             # libxml2.so.2; wheel+system ship .so.16)
                             # WITH every gate green; FBX/CAD import is
                             # on NO playback path; system libraries
                             # stay untouched absent an author decision.
                             # SECOND RUN 2026-11-22 (the user's):
                             # booted clean — no HUD/keyboard errors —
                             # but died ~10 s in with only t=0.1/400
                             # printed. THE TRUTH, pinned by reading
                             # the INSTALLED SimulationApp source: its
                             # update call returns None, and the loop's
                             # `if not app.update(): break` tested that
                             # None -> `not None` is True -> the loop
                             # broke on the FIRST rendered frame. So
                             # the ~10 s was startup+warmup, NOT the
                             # mission finishing (note: at --speed 40 a
                             # 400 s mission IS ~10 REAL s — the
                             # banner now PRINTS that ETA up front).
                             # Fixed: the update call is a STATEMENT;
                             # the loop lives on app.is_running() alone;
                             # NOTHING auto-closes at the end — the
                             # window STAYS OPEN at the final frame
                             # (C/scrub/SPACE/L/I still work there, Q
                             # quits). NEW lifecycle logs: ETA at start,
                             # a t=NN/400 heartbeat every 10 SIM s while
                             # playing (proof the clock advances),
                             # PLAYBACK_ENDED with wall time, and
                             # SESSION_ENDED naming the exit reason and
                             # playback COMPLETE vs NOT COMPLETE; an
                             # early end nobody asked for exits 1. And
                             # the CLOCK law: one frame's real dt is
                             # clamped to 0.5 s x speed — the GUI's
                             # first-frame warmup froze ~10 s once;
                             # unclamped that would teleport the whole
                             # timeline past frames never rendered.
                             # THIRD NEED — SSH EYES (--stream, added
                             # 2026-11-22): the author reaches this box
                             # over SSH and can NEVER SEE the window; the
                             # NVIDIA Isaac Sim Streaming Client (already
                             # installed on the author's laptop) is the
                             # remote eyes. SAME launcher, one flag:
./isaac/visual.sh $(ls -td out/*/ | head -1) --stream --speed 40
                             # what that does — ALL of it read off the
                             # INSTALLED 6.2 build (never guessed) and
                             # re-proven CPU-side by --stream-check (gates
                             # menu) BEFORE any GPU cycle:
                             #   * it ENABLES omni.kit.livestream.app,
                             #     the ext that captures the PRESENTED
                             #     application framebuffer. the viewport
                             #     (overhead + every agent cam, C still
                             #     switches) and the omni.ui HUD ride ONE
                             #     picture for free — this file never
                             #     builds a stream server, never feeds it
                             #     a frame: window and stream CANNOT
                             #     drift. the primaryStream settings land
                             #     in carb BEFORE enabling (the ext's own
                             #     startup builds the server from them).
                             #   * the client: point the Streaming Client
                             #     at the box IP the banner prints —
                             #     signal TCP 49100, media UDP 47998
                             #     (--stream-signal-port / --stream-port
                             #     move them; the firewall must allow
                             #     both; on a port collision kit moves
                             #     the pair and says so in its own log).
                             #   * keyboard: the webrtc ext's InputHandler
                             #     maps client keycodes to the SAME
                             #     KeyboardInput enum and injects them via
                             #     carb.input — so ONE device-agnostic
                             #     subscription (DeviceType.KEYBOARD
                             #     filter) answers every binding from
                             #     BOTH the local window and the client
                             #     (SPACE C , . [ ] - = R I L Q; Q over the
                             #     stream quits, the window-stays-open law
                             #     is unchanged). the app-window keyboard
                             #     path (run 1's fix) stays as fallback.
                             #   * it starts PAUSED (the console says why)
                             #     and RESUMES the instant a client
                             #     connects — the webrtc binary publishes
                             #     the client_connected/client_disconnected
                             #     carb events this window subscribes to
                             #     (detection confirmed by --stream-check;
                             #     --stream-nowait opts out; if those
                             #     events ever drift the wait is DROPPED,
                             #     so the mission never hangs on the gate;
                             #     a disconnect only prints — state kept).
                             #   * SSH/headless honesty: the shipped
                             #     SimulationApp adds --no-window when
                             #     DISPLAY is absent, and an offscreen
                             #     present is STILL a present — exactly
                             #     what the ext captures (PostPresent-
                             #     Buffer, its own docs). the clock law,
                             #     the loop law, the ledgers: UNTOUCHED.
                             #     --stream changes WHO watches, never
                             #     what is watched.
                             #   * if the ext cannot be enabled the window
                             #     prints STREAM_UNAVAILABLE loudly and
                             #     plays LOCALLY — degraded, never silent.
                             # THE WIRE WORKS (author, 2026-11-22): the
                             # Streaming Client CONNECTED — paused-until-
                             # connect, stream serve, all of it held.
                             # What the author then reported is the
                             # VIEW, not the wire: "the rover cameras
                             # show black screens, and the overhead
                             # camera doesn't give me a useful view".
                             # BOTH causes were OURS, found by reading
                             # our own transforms on the CPU (no GPU
                             # guessing): (1) EYE-BLACK — every eye cam's
                             # translate equals the agent's BODY-SPHERE
                             # center, and the inside of a single-sided
                             # sphere renders exactly black under RTX
                             # backface culling: the window's own paint
                             # occluded its own cameras. Fix (own_vis):
                             # in an agent's own eye view its own
                             # markers are hidden; every other agent's
                             # stay. (2) USELESS OVERHEAD — it centered
                             # the 1000 m stage BOUNDS at ~1250 m with
                             # default optics, while x1's whole story is
                             # a ~350 m cluster: mostly empty terrain,
                             # mission in a corner. Fix: overhead frames
                             # the ACTION box (every recorded position +
                             # every marker) with explicit 24 mm/24 mm
                             # optics and a computed fit height; F
                             # follows one agent by driving the SAME
                             # scripted overhead ops. Visibility also
                             # upgraded (all window paint, physics
                             # untouched): distinct palette color per
                             # agent (the first views painted both
                             # rovers the same green — which is which?)
                             # + a yaw CONE + a ground RING + a printed
                             # legend; 90 m emissive-GREEN beacons at
                             # every task_cap site (crash_w — positions
                             # from the manifest, a site without one
                             # says NONE); and EXACTLY the edited boxes
                             # painted AMBER among the grey law cubes,
                             # with one [edit] console line per cleared
                             # ledger time — the debris find is findable
                             # before it happens and vanishes in plain
                             # sight when it does.
                             # SECOND STREAM SESSION, SAME DAY (the
                             # author, 2026-11-22): the exts LOADED,
                             # the environment initialized — then the
                             # run CRASHED before any client could
                             # connect: at apply()'s FIRST frame,
                             # "Boost.Python.ArgumentError:
                             # Quatf.__init__(Quatf, Vec3d, float)".
                             # The failing call was OUR OWN brand-new
                             # heading-cone code: an axis-angle
                             # Gf.Quatf — a constructor these pxr
                             # bindings DO NOT HAVE. The fix (small,
                             # paint-only, physics untouched):
                             # cone_orient() — Gf.Rotation(axis,
                             # DEGREES) (the yaw stream is ALREADY
                             # degrees; no radians conversion
                             # anywhere), composed LEFT-first as pxr's
                             # operator* actually applies it, then an
                             # EXPLICIT Gf.Quatf(real, Vec3f(imag))
                             # because UsdGeom's orient op REJECTS
                             # Rotation.GetQuaternion()'s DOUBLE quat
                             # ("expected 'GfQuatf'"). Every OTHER
                             # new transform (cameras, optics, clip
                             # ranges, marker prims, materials,
                             # visibility) was probed against the
                             # installed bindings the same way —
                             # clean, no second landmine. AND the
                             # probe became a gate: the lesson is
                             # that --ui-check/--stream-check READ
                             # shipped text, which cannot catch a bad
                             # call in OUR code — --gfx-check (gates
                             # menu above) EXECUTES the installed
                             # pxr bindings for real on an in-memory
                             # Usd stage (no Isaac launch, strata up:
                             # run it BEFORE the next session). The
                             # asset_converter startup noise: still
                             # pre-existing, still untouched.
                             # THIRD STREAM SESSION 2026-11-23 — IT
                             # WORKED (the author): client connected,
                             # cameras switched, the mission played
                             # THROUGH TO COMPLETION in the client.
                             # The author's RE-LOOK is no longer
                             # owed; what the session handed back was
                             # two log lines, both answered with
                             # EVIDENCE before code:
                             #   * Q raised AttributeError:
                             #     SimulationApp has NO quit() — its
                             #     own installed source declares
                             #     close/is_running/is_exiting (and
                             #     NVIDIA's comment there names the
                             #     Kit stop). Q now sets the key flag
                             #     and calls the SUPPORTED
                             #     omni.kit.app.get_app().post_quit()
                             #     — fallback carb.app.
                             #     set_should_quit(True) — NOTE if
                             #     both are unavailable, and main()
                             #     still owns the ONE close() every
                             #     path takes. THE HONEST LESSON:
                             #     entries 9/10/13 fixed NAMES, then
                             #     RETURNS + loop ownership, then OUR
                             #     calls — all caught by guards
                             #     BEFORE a session; THIS one was
                             #     caught BY the session, so the
                             #     guard class grew to cover it:
                             #     --ui-check 16->20 now reads the
                             #     shutdown law off the installed
                             #     stubs (post_quit declared;
                             #     simulation_app source readable;
                             #     NO def quit( on SimulationApp;
                             #     close/is_running present).
                             #   * NVST_R_BUSY errors in the stream
                             #     log: DOCUMENTED, NOT touched (the
                             #     author's law: don't modify a
                             #     working streaming stack). NVIDIA's
                             #     OWN 10.1.2 changelog DOWNGRADED
                             #     NVST_R_BUSY to info — "consistently
                             #     spammed while a client is
                             #     disconnecting" — and the stream
                             #     docs say one client at a time; the
                             #     author's kit log shows the burst
                             #     ~11 ms apart at ONE disconnect
                             #     moment: one client leaving, not a
                             #     second joining. No action was the
                             #     evidence-backed verdict.
tmux new -s strata -d ~/Strata/run-iq3_s.sh   # model back when done

# WHAT THE WINDOW ACTUALLY SHOWS (said plainly, level 2 — PLAYBACK):
#   the SAME law's world the evidence frames render into (law_world is
#   IMPORTED from render_playback, not re-faked: trap-4 occluder SWAP +
#   timed clears at each world_edits t), marker cubes on the loader's
#   z law, EVERY fleet body moving on the RECORDED positions.jsonl rows,
#   overhead + agent-pov cams (an agent's eyes look ALONG THE MOTION —
#   yaw is derived from motion; the ledgers hold no heading, so the
#   camera NEVER re-stages a look at the marker; aiming at the marker
#   belongs to evidence frames, where the aim IS the claim), and the
#   HUD: t, active faults, per agent mode+battery+last decision row,
#   the task chains (issuer tier, delivery, YES/NO or TIMED OUT, work
#   start/done) and WHO AUTHORIZED = the tier the run's OWN dumped map
#   seats the class on at that row's t (map_at, grant windows included
#   — the same keys check.py scores). HUD text is built by
#   isaac/replay_law.py; overlay, console ticker and burned recording
#   captions print THAT ONE text.
# WHAT IT IS NOT: live simulation of agent DECISIONS. The brains ran
#   headless BEFORE the window; the ledgers replay. The header of every
#   HUD render, in-window and burned, says so. For live agent control
#   (level 3) what is needed: isaac observations as the brains' INPUT
#   (isaac sensing replacing world.py's resolve law — and the resolve-
#   law-vs-pixel gap the KNOWN DIFFERENCES list names would become the
#   actual research subject), isaac-side action EXECUTION replacing the
#   scripted shove/AABB clears, a clock that lets brains act on isaac
#   time, and new digests/audits for THAT loop. NOT built, not hinted
#   at by this window. AS OF 2026-11-23 the smallest practical seam
#   (one isaac-side file feeding the SAME REPORT/HELLO shapes through
#   the comms net — rows never change, so audit/observe/digest laws
#   keep working; the is_running loop becomes the brain clock; stage
#   A = isaac-in-the-loop REPLAY, detections only, no brain runs) is
#   WRITTEN as a PROPOSAL ONLY in DESIGN §12.6 — still NOT built: no
#   live_seam.py exists and no brain imports pxr.

honesty line (corrected 2026-11-20): render_playback.py mirrors the
baseline's PROVEN Replicator mechanics (SimulationApp first;
rep.orchestrator.step not app.update; look_at_orient quat with
hand-rolled Shepperd; translate BEFORE orient Xforms; emissive
UsdPreviewSurface — displayColor is ignored by RTX; black-frame
probe seeded with a real pose) and HAS RUN — four strata-down author
sessions on 2026-11-20, each teaching a trap: (1) a prim NAMED with
a dot is not legal USD — the shader had to become a CHILD prim;
(2) `Usd.Stage.Open` builds a DISCONNECTED stage — Replicator/RTX
only see the KIT SESSION stage (omni.usd open_stage + ctx.get_stage);
(3) the renderer drew the map's porous rubble while the 778 AABB
cubes the LEDGER was computed from were invisible, and law_visible(t)
was INVERTED; (4) the fix is a 1:1 SWAP — the manifest ships each
occluder's real obs_name, the renderer MakeInvisible()s that mesh
prim and stands the law cube in its AABB. trap 4 RAN — the pinned
offline batch (summaries 2026-11-22 15:06 all_clean + 2026-11-23
02:34/02:35) put 22 frames per arm on disk — and its FIRST-ever
audit (batch_check latest, 2026-11-23, out/isaac_batch_20261123_
161133; re-ran clean, identical verdicts) reads: render 4/4
(22/22, rc 0, 19.7-28.3 s), ENV AGREEMENT true, cross-arm max blob
diff 21 px — and ALL FOUR pixel audits FAIL: s2 11/22, centralized
11/22, delegated 8/22, adaptive 9/22. EVERY failure is a
pre-shove control showing the marker where the law demands
occlusion (rover_b t=243 blob 120-139 px at 7.6 m from a pile
whose AABBs CONTAIN it; uav controls 27-30 px over rubble that
should hide a 14.4 px prediction — far "blind ok" controls passed
only by pinhole SIZE luck); EVERY post-clear (resolvable) capture
PASSES. THE CAUSE, EXECUTED out (entry 19): law_world listed
occluder ops [Scale, Translate] — pxr POST-multiplies, the LAST-
listed op acting FIRST — so the translate moved the cube and the
scale then MULTIPLIED its center: every cube landed at center×size
~10x off-map; the swap hid the map meshes yet occluded NOTHING.
the 2026-11-20 trap-4 commit shipped that order WITH a comment
asserting the opposite composition law, and its CPU verification
replayed the REMOVAL-TIME law (cam_sees) — never the TRANSFORM.
fix = [Translate, Scale] + the true law taught at every site;
guard = --law-check (gates menu, EXECUTES law_world, measures the
REAL corners, red-verified 2/8 on re-injected bug). those 161133
frames were INVALID for occlusion claims — they DID prove the
renderer boots, paints, runs near-deterministically across arms,
and the marker/chroma/post-clear side of the law agrees — and the
render gets trusted only when a fresh author re-render goes
batch_check GREEN on 4/4 arms. THE RE-RENDER RAN (author session
2026-11-23 19:33, out/isaac_batch_20261123_193341: render 4/4,
22/22 frames each, ENV AGREEMENT true) and its FIRST audit still
failed 0/4 — 26 of 88, EVERY one a pre-clear control with a
"marker" (worst delegated uav t=100.66, 45 px). THE SECOND CAUSE,
measured out BEFORE any edit (entry 21): NOTHING physical
disagreed — occluder bounds verify 778/778 on the REAL manifest,
every failing camera->marker ray slab-hits pile boxes ON THE RAY,
every capture aims_at its marker (88/88) so the marker projects
to the PRINCIPAL POINT — where the frames show grey law cube
(213,210,207) or terrain, NEVER red — and the "blobs" are the
map's OWN rust rocks (NOT occluder AABBs, so the swap leaves them;
RGB ~(150,95,50)/(210,136,123) pass the chroma mask) ~510 px off
center. fix = POSITION law in pixel_audit (only a bbox overlapping
the ±2 px window at the principal point counts; AUDIT PREMISE
MOVED FAILs if aim_at ever leaves the marker; thresholds/min_px/
geometry/scenario UNTOUCHED) + batch_check's cross-arm probe
gating on VERDICT agreement (AA jitter <= 3 px is reported, never
gated; a flip is the renderer lying to itself). VERDICT NOW
(CPU, on the 193341 frames): PIXEL_AUDIT_OK 22/22 in EVERY arm,
BATCH_CHECK OK, zero verdict flips — the render is TRUSTED for
the LAW's solids (rubble caveat unchanged) and the §12.6 stage-A
gate is SATISFIED; stage A itself is the author's call. per the
2026-11-20 realignment the research track does NOT block on it. PINNED 2026-11-22 close: the
cycle is two COMMANDS — ./isaac/offline_batch.sh then
python3 -I isaac/batch_check.py latest — rehearsed CPU-side on
synthetic stub batches (OFFLINE_BATCH_CHECK_OK 9 +
BATCH_CHECK_CHECK_OK 7: drift refused, failures recorded,
forgeries caught). Video stays PLANNED: the capture list is the contract;
a clip writer is a later consumer of the same manifest. 2026-11-22
SAME DAY: the visual window (./isaac/visual.sh) makes the SAME
level-2 stage WATCHABLE — TWO runs 2026-11-22 PROVED the stage law
and the boot path on the GPU (778 map prims swapped behind 778 law
cubes; run 2 booted with no UI errors — entry 19's honest caveat:
those law cubes were flung off-map by the op-order bug, so every
window proved WATCHING, never physical correctness; the SAME
imported law_world painted them, now fixed + guarded), while each
run then exposed
a real bug — run 1 UI API drift, run 2 the update-call-returns-None
lifecycle break — both fixed and pinned (gates menu above); the
window itself (keys/cams/overlay/recorder in one live session) is
STILL owed its proving run — but it is not evidence: the pinned offline batch remains the ONLY way
this repo asks for GPU evidence, a visual recording is for REVIEW
(burned PLAYBACK caption, meta.json naming the manifest digest it
replayed, clean_exit flagging a crashed one), and no isaac pixel or
frame from ANY mode stands as research evidence, and after entry
19 the bar was explicit: batch_check must go GREEN — 4/4 pixel
audits — over a re-render of the FIXED stage law. MET 2026-11-23
(entry 21): batch_check OK on the 193341 re-render, 88/88 pixel
agreement — after the SECOND diagnosis proved the audit's own
POSITION law was the last false claim, not the physics.

## keep this menu honest

if a command in this file fails and is NOT marked PLANNED, that's a
bug in the repo, not a typo here.
