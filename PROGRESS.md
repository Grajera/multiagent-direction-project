# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-24, closing the STAGE-A VIEWER session (entry 23:
the author's live window RAN, reached the goal, shot screenshots —
and reported FOUR defects; all four MEASURED out BEFORE code, then
fixed, and the visualization track CLOSES at the author's law —
"our priority is the PhD research, not endlessly polishing the
visualization"; Stage B NOT started, exactly as ordered). (1) NO
PLAYABLE VIDEO because the encode step NEVER existed — the
recording header itself said "encode later with ffmpeg if wanted"
and nothing ever encoded; BUILT + EXECUTED isaac/encode_video.py
(NEW, CPU, strata-UP-safe): a recording dir -> playable H.264
video.mp4 + video_sidecar.jsonl (ONE row per frame -> its sim t;
pause_holds / seek_steps / MEASURED sim_dt stats — the NON-
constant interval STATED, never smoothed; the author's law honored
STRUCTURALLY); ffmpeg resolves --ffmpeg > $FFMPEG > PATH > the
imageio-ffmpeg WHEEL (static ffmpeg n9.0.2 WITH libx264, pip-
installed into the user env WITHOUT sudo — system untouched);
chapters ONLY when monotonic, REFUSED loudly otherwise; --sim-paced
rides the SIM clock and REFUSES non-monotonic unless --segments
splits AT the seek; mixed rig sizes letterboxed onto ONE canvas,
source PNGs UNTOUCHED; missing PNG NAMED, no partial mp4; b"avc1"
pinned by the battery. ON THE REAL 331-frame 20261123_221210
recording: 6.6 MB, 1280x720, sim t 37.2->399.3, dt 1.0-3.316
MEASURED. (2) TINY TEXT = two laws: PIL's DEFAULT bitmap font at a
fixed 16 px burned onto 640 px frames + a fixed 13 px overlay;
fixed via _burn_caption (TrueType sized max(12, width//40),
getlength-wrapped, max 6 rows over a black band), --rec-res 960
(640 under-sampled the 960/1920 rigs), --hud-font. (3) THE
DARKNESS answered as the WORLD, not an exposure bug: the asset's
own sun 4000 + dome sky 1000, the PINNED evidence blind controls
measure luma 4.2-13.5, and rover_a@399.3 sits PARKED facing +X
with its marker 110.6 deg OFF-AXIS — a VALID agent perspective —
so geometry, optics and raw evidence are UNTOUCHED and the
validated perception/visibility results ride the same frames; a
labeled default-off --present-light (ONE /PresentationAmbient
DomeLight, CONSTRUCTED in --gfx-check 9->10 first, meta.json
stage_lighting names which lighting a dir rode) exists for
PRESENTATION only — a presentation frame can never pretend to be
evidence. (4) EVENT SHOTS rode the VIEWER's camera (a discovery
shot that does not show the discovery) and one instant could fire
15 pixel-identical twins; now the loop BATCHES crossings and fires
capture_event ONCE per instant from the EVENT AGENT's own eye cam
when one exists (own_vis applied to the shot view, restored in a
finally), names carry kind/t/agent/view, twins share the picture
but keep their own rows marked shares_shot; rec_step rows carry
BOTH clocks (sim t + wall) + view. FOUND WHILE BUILDING CHAPTERS:
entry 20's sidecar wrote {"kind": "key_event", **e} — every
event's OWN kind OVERWROTE the label, so the real 20261123 dirs
carry 45 UNLABELED rows and grep key_event = 0 while the --self-
check TEXT pin sat GREEN for four sessions — the RUNTIME file was
the truth, the source pin could not see it (lesson 23 the OUTPUT);
fixed ({**e, kind: "key_event", event_kind: e["kind"]}), the
encoder reads BOTH shapes so the already-recorded dirs encode
honestly. The M card is SECTIONED into the author's field list
(== MISSION == with a new mission line ANSWERING AT t .. == ENERGY
& DATA == + RECENT EVENTS), every field line kept VERBATIM so
every old pin holds, UNKNOWN-with-reason + LEDGER-FUTURE labels
unchanged, V still clean-cuts. The package now REFERENCES the
video (frames@fps, sim span, MEASURED dt spread, mp4 sha; UNKNOWN
+ the one encode command when absent) and hashes mp4 + sidecar —
it REPORTS, never re-measures; no new logs. gates: ENCODE_CHECK_OK
9 NEW, VISUAL_PLAYBACK 34->45, VIEW_GFX 9->10, EVERYTHING else
re-measured UNCHANGED (ISAAC_DETECTIONS 17, PIXEL_AUDIT 14,
OBSERVE 21, all TEN src gates — inside src/ ONLY observe.py's
card re-sectioned); pytest 191->197 (test_encode_video.py NEW x5
EXECUTING the encoder on synthetic recordings — pause, seek,
mixed sizes, holes, both paced modes, chapters; package video-line
both directions). The six ledgers, every pinned digest, the
audited evidence, the camera rigs and the streaming stack
UNCHANGED; NO scenario, NO new render, no Isaac launched, Strata
UP throughout; SCENARIOS carries no change. GPU STILL OWED: ONE
live window running the checklist AS WRITTEN, now ending with the
encode step (video.mp4 + sidecar + chapters MUST exist; the
package must COUNT + HASH them) — with that window the viewer
track is DONE and stage B (the brains CONSUME the seam-shaped
isaac observations, seeded + stamped live runs NEVER rebaselined)
is the author's next move. Before it, the STAGE-A session
(2026-11-23, entry 22: §12.6
stage A OPENED — isaac/isaac_observations.py, the pixel audit's
SIBLING DIRECTION: for every capture the pixels are asked WHAT
they observe — five honest verdicts (detected / not_detected /
below_min_px = insufficient image evidence / unavailable =
missing demanded frame / premise_moved = the audit's own AUDIT
PREMISE MOVED) derived by pixel_audit.centered_marker + the rig
min_px, cap["expect"]/px_pred NEVER entering a verdict (the claim
must never contaminate the witness) — and ONLY THEN is the law
asked whether it agrees. Every observation carries its
ASSOCIATION: agent, site, sim t, pose+yaw, source frame + sha256
of the exact PNG bytes, blob bbox, manifest digest. THE MEASURED
VERDICT on the four pinned 193341 arms: ISAAC_DETECTIONS_OK
22/22 in EVERY arm — 88/88 AGREE, detected 10 / not_detected 12
per arm, 0 below_min_px, 0 unavailable, 0 premise_moved; first
isaac positive == sim saw t for BOTH camera agents (delta 0.0);
every sim flip INSIDE the pixel-supported bracket (adaptive
rover (243.0, 245.0] ∋ edit 245.0; uav (244.0, 246.0] ∋ 245.0);
every timing difference NAMED by its law: contact REPORT shares
the saw act, delivery adds the measured +0.4 s, the confirm
REPORT rides the 40 s dwell law, the rover-vs-uav 1 s is the
agents' OWN tempo grid. Positives ALSO become REPORT-shaped
CANDIDATES (payload keys == agent.py's contact law, bytes ==
comms.py's formula — 87 B, byte-equal to the live rows) in isaac/
observation_candidates.jsonl: unrouted, labeled, NEVER fed —
NO brain acts on isaac pixels yet (stage B). THE SCOPE line rides
every output: TARGET-PLACED marker visibility from RECORDED
poses — NOT object detection, NOT classification, NOT
independent discovery. Writes go ONLY into isaac/{observations,
observation_compare,observation_candidates}.jsonl — six ledgers +
scenario + manifest byte-frozen (teeth EXECUTED), re-derive
byte-identical, NO new GPU render (the detector law re-scores the
pinned frames). pixel_audit gained the ONE shared marker law
(centered_marker = size AND bbox; blob_maxdim delegates; the
equality PINNED — 12->14 items) so audit and observer can never
disagree about one frame; NEW gate ISAAC_DETECTIONS_CHECK_OK 17
(all three forgery classes FAIL: painted control -> DISAGREE
that TRACKS the pixels on restore; missing frame -> named
unavailable; moved aim -> AUDIT PREMISE MOVED; bracket contains
the edit; candidate keys+bytes mirror the live comms law;
ledgers frozen); experiment_package now REPORTS the derived
evidence (verdict counts, AGREE line, flip brackets, seam line,
scope line; UNKNOWN + the command when not derived) and HASHES
the three new files; the M card gained the one author-list field
no ledger measures — processing: unknown (not in ledger), with
its reason; pytest 190->191 (the whole chain pinned on the REAL
adaptive frames, skip-clean without out/); gates: PIXEL_AUDIT
12->14, ISAAC_DETECTIONS 17 NEW, everything else UNCHANGED (in
src/ only observe.py's card grew a line). THE GPU owes stage A
exactly ONE live window — the M-card/recording CHECKLIST, exact
commands in RUN.md — and nothing GPU-dependent was claimed from
CPU tests. LESSON (the guard series' EIGHTH rhyme — 9 NAMES, 10
RETURNS, 13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20 the
LABEL, 21 the PLACE, 22 the WITNESS): a witness that has READ
the verdict testifies for free — 88/88 means nothing unless the
observation was formed WITHOUT the claim in scope; image first,
then the law, is what makes the sibling of the audit a
MEASUREMENT, not a tautology. Before it, SAME DAY, the
AUDIT-GREEN session (entry 21: the
author re-rendered the batch on the FIXED law (out/
isaac_batch_20261123_193341 — render 4/4 arms, 22/22 frames each)
and the SECOND audit round STILL failed 0/4: 26 of 88, every one a
pre-clear control "showing a marker" the law says is occluded
(worst delegated uav t=100.66, a 45-px blob). The author ordered
the DIAGNOSIS BEFORE any code change, through seven named steps,
and every one MEASURED the same way: occluder prims verified by
BUILDING the shipped law_world in an in-memory venv-pxr stage on
the REAL manifest — 778/778 boxes match their geom_npz AABBs
EXACTLY, 0 bad, entry 19's transform fix genuinely shipped (the
GPU log itself says "778 map prims hidden behind 778 cubes; 0
names unresolvable"); every failing camera->marker SEGMENT slab-
hits pile boxes ON ITS OWN RAY (uav 100.66 enters Box538 at
t=0.8555, then 537, 569; s2 rover_b 52.26 hits 553/571/569) and
world.py's 3D-slab LOS was independently reconstructed and
matches; THE AIM LAW, verified 88/88 — every capture's aim_at ==
its site marker pos, so the marker projects EXACTLY to the
principal point — and the pixel THERE is grey law cube (213,210,
207) or terrain or dark, NEVER red in any failing control;
component forensics found the phantoms: the map's OWN rust/amber
rocks — NOT occluder AABBs, so the trap-4 swap leaves them —
measured RGB (150,95,50)/(210,136,123), passing the loose chroma
mask ~510 px OFF center. NOTHING physical disagreed: the whole-
frame detector was measuring SCENERY. THE SMALLEST FIX (isaac/
pixel_audit.py ONLY + batch_check's probe): the POSITION law — a
component counts as THE MARKER only if its BBOX OVERLAPS a ±2 px
window at the principal point; the emissive core BLOWS OUT
(255,231,225) and FAILS the mask, so the law is bbox-overlaps-
center, never component-contains-center (measured on the
resolvable rover_b t=245: a 144-px component straddling the
center, blown core inside); THE PREMISE IS CHECKED, NOT TRUSTED —
audit_capture takes the marker pos and FAILs LOUDLY ("AUDIT
PREMISE MOVED") on aim_at drift / a missing aim / an undeclared
site; batch_check's cross-arm probe gates on VERDICT agreement
(blob >= min_px in BOTH renders or NEITHER), not byte-equal blob
px — two render sessions of one scene jitter <=3 px at the AA
boundary (144/145, 146/147, 25/26, 30/33, 34/35 — reported as
evidence; entry 19 saw the same fact as 21 px across whole-frame
rust), a FLIP is the renderer lying to itself. NO threshold, no
min_px, no geometry, no scenario changed — the user's bar
honored. VERDICT, CPU on the EXISTING frames (the detector law
RE-SCORES them; no GPU rerender was needed for it): PIXEL_AUDIT_OK
22/22 in EVERY arm — 88/88 agree, ZERO verdict flips, BATCH_CHECK
OK. THE §12.6 STAGE-A READINESS GATE IS SATISFIED (re-render on
the FIXED renderer DONE + audit 4/4 GREEN); opening stage A stays
the author's call. Teeth EXECUTED live on the real uav t=100.66
control frame (in memory, bytes untouched): marker chroma AT
center -> centered measure 13 px and the audit FAILs; rust OFF
center -> 0, scenery. A CONFIRMATION rerender when the author
wants one is ONE flag — `./isaac/offline_batch.sh --only
x1_delegated` (the launcher's "$@" passthrough already existed).
Gates: PIXEL_AUDIT 7->12 (the leak REPRODUCED synthetically +
ignored by the position law + control AGREES; centered blob counts
EVEN rust-hued — position wins, not hue; premise FAILs LOUDLY);
BATCH_CHECK 7 items, TOOTHER (forgery caught AS A VERDICT FLIP;
the synthetic captures grew aim_at BECAUSE the audit now refuses
a capture with no aim at all); MANIFEST 13 / OFFLINE_BATCH 9 /
REPLAY_LAW 30 / VISUAL_PLAYBACK 34 / UI_COMPAT 20 / STREAM 16 /
VIEW_GFX 9 / LAW_CHECK 8 re-measured UNCHANGED; ALL TEN src gates
UNCHANGED (src/ untouched); pytest 189->190 (test_isaac +1: the
disagreement REPRODUCED on the PINNED real frames — phantom blob
== 45 pinned at the audit moment, centered window 0, center pixel
grey, rover_b t=245 centered 144, aim premise asserted on all 22
captures, a moved aim FAILs LOUDLY — skipping CLEANLY where the
gitignored out/ frames are not local). LESSON (the guard series'
seventh rhyme — 9 NAMES, 10 RETURNS, 13 OUR CALLS, 18 the
CALLBACK, 19 the TRANSFORM, 20 the LABEL, 21 the PLACE): an
auditor measuring the right substance at the WRONG place still
measures the world wrong — "wherever red is" was never where the
MARKER is, because the marker projects to the principal point
ONLY by the aim law, and the law that makes the look valid must
itself be CHECKED, never trusted. Before it, SAME DAY, the
RESEARCH-INSTRUMENT + PACKAGE session (entry 20: one directive —
finish the visualization/observability/experiment-data foundation
before the real experiments; CPU-side only, GPU stays the author's
Strata-down window; NO scenario touched) — built ON TOP of what
already worked, ONE law per job: the KNOWLEDGE law in observe.py's read layer
(energy_at/energy_split — two independent billing paths MEASURED
EQUAL on pinned rover_b, 85.405 == 83.585 move + 1.82 tx;
comms_tally — tx/rx/drop counts + BYTES + last delivery with its
MEASURED latency; key_events — the ONE event law for the whole
stack: decision heads, first-contact discoveries with relays
excluded, grant edges replayed through map_at ±eps and labeled
"scenario-declared window edge — GROUND TRUTH", link cuts, faults,
debris clears, shutdowns; research_card — ~30 labeled lines where
every label has a ROW behind it or wears the UNKNOWN tag with its
reason: NO model runs in this sim so the version line prints the
six-ledger digest instead of inventing one, the camera is labeled
WINDOW state, the next RECORDED action is labeled a LEDGER FUTURE);
the WINDOW's M RESEARCH MODE — clean camera is V, detailed research
is M, ONE overlay swaps HUD <-> card, M over a clean cut brings the
overlay BACK — plus AUTOMATIC event SCREENSHOTS: while recording,
every key-event crossing captures the current view under the SAME
burned caption law into rec_dir/events/, sidecar pairing the
frame's crossing t with the event ROW's t (the pause-the-video-to-
the-ledger-row law in pixels; --self-check 29->34; the entry-18
keyboard harness EXECUTES M; --ui-check's BOUND_KEYS walk proves
KeyboardInput.M exists in the installed enum);
tools/experiment_package.py (per run package/{events.jsonl,
summary.txt, files.txt}: the FIVE gates RE-RUN live on the rows +
the six-ledger digest + per-agent rollups + hashed inventory with
PNG frames checked against isaac_manifest's DEMANDED list; multi-
run compare.txt with DIGEST + WORLD fingerprint — the x1 trio
prints SAME WORLD x3, goals 180/290/290 directly comparable; a
copy with ONE forged revoke_task row EXITS 1 through check.py's
live catcher — no bypass flag); viz/run_charts.py (four VIEWS
through the same read layer — energy_wh_left, fleet comms_tx, the
key-events timeline with LINKS vs GROUND TRUTH lanes SEPARATE,
authority_steps with half-open rings; dataviz skill loaded first:
skill default trio validated ALL-PAIRS, three-series cap, aqua's
contrast WARN answered by direct labels + the summary table; an
unsupported chart prints SKIPPED with its reason — delegated's
no-window path proves it; RUN_CHARTS_OK); DESIGN §12.8 ADDED — the
author's six-stage roadmap as a dependency ladder, DOC ONLY,
nothing built. P1 NOT rushed: no Isaac launched, Strata stayed UP;
the commands handed over EXACT — `tmux kill-session -t strata` ->
`./isaac/offline_batch.sh` -> `tmux new -s strata -d
~/Strata/run-iq3_s.sh` -> `python3 -I isaac/batch_check.py latest`,
and physical visibility stays UNCLAIMED until batch_check reports
4/4 pixel audits GREEN on the FIXED renderer (§12.6 stage A's gate
untouched). Gates: OBSERVE 12->21, REPLAY_LAW 25->30,
VISUAL_PLAYBACK 29->34; UI_COMPAT 20 (its key-walk now covers M) /
STREAM_COMPAT 16 / VIEW_GFX 9 / LAW_CHECK 8 / MANIFEST 13 /
PIXEL_AUDIT 7 / OFFLINE_BATCH 9 / BATCH_CHECK 7 / CHARTS_OK all
UNCHANGED; ALL TEN src gates UNCHANGED (inside src/ only
observe.py's read layer grew); pytest 180->189 (NEW
test_experiment_package.py 3 + test_run_charts.py 4; test_observe
+1 index/split/card on the instrumented adaptive; test_isaac +1
card_lines + key_events on the PINNED batch dirs deterministic
across fresh loads; test_visual_keyboard now presses M).
LESSON (the guard series gains a new rhyme — 9 NAMES, 10 RETURNS,
13 OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM, 20 the LABEL):
every label on the screen needs a ROW behind it, or the label says
UNKNOWN — key_events + research_card turned "pause the video and
ask what every agent knew, did, why, spent and heard" from a wish
into a LOOKUP, one law feeding the card, the screenshots and the
package so the three can NEVER tell three stories about one
moment. Before it, SAME DAY, the batch AUDIT + the TRANSFORM fix
(entry 19: the author's "finish the physical validation before
adding new features" — ran `python3 -I isaac/batch_check.py latest`
over the COMPLETED offline GPU batch (summaries 2026-11-22 15:06
all_clean + 2026-11-23 02:34/02:35; the pinned frames had NEVER
been audited; re-ran the check clean, identical verdicts): render
4/4 (22/22 each, rc 0), ENV AGREEMENT true, cross-arm max blob
diff 21 px, EVERY post-clear (resolvable) capture PASSES in EVERY
arm — but ALL FOUR pixel audits FAIL (s2 11/22, centralized 11/22,
delegated 8/22, adaptive 9/22), and the shape is ONE law broken:
EVERY failure is a PRE-SHOVE control where the law demands pile
occlusion (rover_b t=243 blob 120-139 px, 7.6 m from a pile whose
AABBs CONTAIN it). THE CAUSE, EXECUTED out BEFORE code changed (the
author's order): law_world listed occluder ops [Scale, Translate]
— pxr POST-multiplies, the LAST-listed op acting FIRST — so
TRANSLATE applied first and the scale then MULTIPLIED the center:
all 778 law cubes landed at center×size ~10x off-map; the swap hid
the 778 map meshes yet occluded NOTHING (far "blind ok" controls
passed by pinhole size-luck). Installed-venv-pxr probe proved both
orders on an in-memory stage; fix = [Translate, Scale] + the true
composition law taught at every site; NEW CPU guard --law-check
(venv pxr, in-memory stage, no Kit kernel, no GPU, NO Isaac launch
— Strata stays UP): LAW_CHECK_OK 8, RED-VERIFIED (re-injecting the
bug order fails exactly the 2 occluder-corner checks); pytest +1
(179->180) runs the guard under the batch's OWN venv python + an
always-ON op-ORDER pin. THE FIFTH RHIME: 9 NAMES, 10 RETURNS, 13
OUR CALLS, 18 the CALLBACK, 19 the TRANSFORM. The author's
separation holds: the audit scored the PRE-experiment pinned arm
runs — it says NOTHING about the authority findings; and
visual_playback IMPORTS the same law_world, so every window's law
cubes were flung too — windows proved WATCHING, never physics.
VERDICT: post-clearance agreement PROVEN; occlusion DISPROVEN for
the on-disk frames (INVALID); NOT ready for §12.6 stage A — the
precondition is a fresh author re-render with batch_check GREEN on
4/4 arms. Gates: LAW_CHECK_OK 8 NEW; visual guards 29/20/16/9
re-measured UNCHANGED; ALL TEN src gates UNCHANGED (src/
untouched); pytest 179->180). Before it, SAME DAY, the
FOURTH-STREAM-SESSION fix (entry 18:
the Streaming Client worked, then EVERY keystroke raised
`UnboundLocalError: cannot access local variable 'carb'` at on_key
line 659 — the author's diagnosis was exact: the Q/ESCAPE branch's
bare `import carb.app` INSIDE on_key bound the ROOT name, making
`carb` a local of the whole callback, so the KEY_REPEAT check that
runs on every event read an unbound local on EVERY key. One-line
SCOPING fix (`import carb.app as _carb_app` — the `as` form binds
ONLY the alias), NOT a keyboard rewrite. THE PROOF INVOKES, per the
author's "source inspection alone isn't sufficient": tests/
test_visual_keyboard.py (3 NEW tests) ast-EXTRACTS the shipped
on_key (the real source, never a copy), wraps it faithfully
(nonlocal v_i/rec_dir are wrapper-owned), and CALLS it — KEY_REPEAT
FIRST (the exact crash line), RELEASE, CHAR, then every bound key
(TAB, I, L, V, C, SPACE, Q, F, step/seek/speed, R) on BOTH shutdown
paths — fake isaac modules in sys.modules ONLY, plain python3, no
Kit kernel, no GPU, NO Isaac launch (never launch Isaac while
Strata runs). RED-VERIFIED live: re-injecting the bare import fails
ALL THREE with the author's VERBATIM error; the fix greens them.
A fourth pin asks the COMPILER: on_key.co_varnames must not hold
`carb`; `carb` stays a co_freevar. THE LESSON (fourth rhyme: 9
NAMES, 10 RETURNS + loop ownership, 13 EXECUTE OUR calls, 18 the
CALLBACK ITSELF): all four guards — self-check 29, ui-check 20,
stream-check 16, gfx-check 9 — stayed GREEN while every key died;
this bug is a COMPILE-TIME scoping fact no text read can see. The
USD timecode-range warning, answered with evidence and no scope
creep: isaac/ + src/ hold ZERO timeCode references, playback drives
the stage by DIRECT .Set() per frame and never samples the USD
timeline — harmless on the current path, level 3 (§12.6) is where
stage time becomes a data path to set deliberately. The asset-
importer error stands pre-existing, untouched, as ruled. Gates
UNCHANGED (29/20/16/9 + all ten src gates — src/ untouched);
pytest 176->179). Before it, SAME DAY, the BAND + RELEASE session
(entry 17: the author's "finish investigating BEFORE changing the
authority system" — (1) RUN the window-END band {200,220,235,244,245,260}
("I want to see exactly where the outcome changes and whether the
behavior at the boundary matches our half-open authority-window
definition"), (2) PROTOTYPE the smallest REVOCATION (KEEP
execution-time; stop AND release the invalid assignment; RECORD
task/previous issuer/reason/time; reassign ONLY through an
authorized decision-maker; comms NEVER grants; REUSE existing
records; NO negotiation protocol; the original x1 PRESERVED,
revocation a SEPARATE variant; a window ending at 235 makes the
task unexecutable AT 235; don't assume knowledge of a REMOTE
decision; prior: "I don't expect revocation alone to make the
mission succeed"). BUILT: COMPOUND axes in tools/x1_sweep.py
("timeout40+win245", "timeout40+revoke") + a win<v> mutator
(scenario DATA — the ONE declared grant window's END; loud refusal
otherwise) + a revoke mutator (the fleet knob into EVERY arm);
tools/x1_window_falsify.py --band (each cell REPLAYS the half-open
seat at 244.999/245.0 from its OWN dumped map; win235 in-band
anchor MUST re-digest 3723de5d…; X1_BAND_OK + BAND_PIN from
measured rows) and --revoke (baseline MUST re-digest 3723de5d…;
w340+revoke MUST re-digest aea8db40…; structural stuck-condition
reads; REVOKE_PIN; X1_REVOKE_OK); ONE small auditable law in
src/agent.py behind fleet knob revoke_on_unseat DEFAULT OFF
(shipped digests stand BY CONSTRUCTION): an accepted, NOT-YET-
STARTED work_ok task whose issuer the CURRENT map has unseated is
RELEASED at the agent's OWN act — revoke_task:<site> citing the
DELIVERED TASK, its OWN note naming issuer + why
(issuer_unseated_under_current_map) — LOCAL detection through the
SAME ctx.holds seam (no remote revoke assumed), NEVER aborts a
running push, re-seats NOBODY; check.py REQUIRES the knob behind
every revoke row (11th tamper catch forge_revoke; checks 12->13;
agent gate 36->38: ONE revoke row + a CLEAN release). MEASURED
BAND (out/x1_window_band_20261123_145132): THE FLIP IS TWOFOLD —
ends <=220 SUCCESS 330 (c2 re-seats MID-DRIVE and IN RADIO REACH:
its TASK LANDS 200.7/220.7, the issuer SWAPS lawfully, the joule
at 245 rides c2's seat), ends 235/244/245 NEVER (the hand parks
~244.5 INSIDE the pile's radio shadow before c2's 250 grid act;
refused AT 245.0), end 260 SUCCESS (uav seated AT the joule;
work_start AT 245.0); HALF-OPEN CONFIRMED at the exact boundary
(win245 seat uav@244.999 -> GONE@245.0 with refusal AT 245.0 — a
CLOSED-window reading would have made 245 SUCCEED; win244 ≡
win245 BYTE-IDENTICAL 47418054… — both windows EXCLUDE 245.0 and
the grid lands ON 245.0). MEASURED REVOCATION
(out/x1_window_revoke_20261123_145142): rover_b RELEASES AT 235.0
(first act past the half-open close; cites m000107), the wheels
stop OUTSIDE the shadow, c2's next grid TASK (240) LANDS (accept
241, work 251-291): NEVER -> goal 340, TEN SECONDS behind w340's
330, authority moved/granted/negotiated by NOBODY — THE STUCK
CONDITION WAS ITSELF THE RADIO BLOCKER (a refusing hand parks
INSIDE the shadow; a released hand parks where a lawful rescue can
reach it); the law is INERT where nothing breaks (w340+revoke ≡
aea8db40…, zero revoke rows); check.py's five gates score the live
revoke trace clean. FOR DECLARED WINDOWS AN EXPLICIT HANDOFF IS
NOT NECESSARY on the executor side (local detection suffices); it
becomes MANDATORY only if authority goes REMOTE-runtime — not
asked here, not built. tests/test_x1_window.py 1->3; pytest
174->176; --quick 3x PINNED-MATCH. Before it, SAME DAY, the
GRANT-WINDOW falsification (entry 16: ONE experimental leaf —
window END 235->340, parity GATED; X1_WINDOW_OK; NEVER -> 330; the
245 row INVERTS (refused_work_ok -> work_start); the w340 cell is
BYTE-IDENTICAL to delegated timeout40 (aea8db40…): the HANDOVER
BOUNDARY is the CAUSE, the patience only STAGED it; §12.7 weighed
the three HANDOFF rules with ZERO implementation; the failure LEFT
STANDING, zero policy code touched — the author's law). Before it,
SAME DAY, the STREAM-PROVEN
+ SWEEP-AXES + Q-SHUTDOWN session (entry 15: the THIRD stream
session PLAYED THE
MISSION THROUGH TO COMPLETION through the Streaming Client — the
author's remote eyes are REAL. What that session handed back was
two log lines, both answered with EVIDENCE: Q raised AttributeError
— this build has NO SimulationApp.quit() (its own source names
close/is_running/is_exiting) — Q now calls the SUPPORTED
omni.kit.app.get_app().post_quit() with a carb fallback, main()
still owns the ONE close(), and --ui-check 16->20 READS the
shutdown law off the installed stubs BEFORE the next session (the
9/10/13 guard series covered names, returns and OUR calls — the
shutdown path was the hole left, and a real session found it);
NVST_R_BUSY = NVIDIA's own disconnect-spam (10.1.2 changelog
downgraded it to info), DOCUMENTED, stack UNTOUCHED per the
author's law. The x1 sweep grew THREE PARAMETER AXES — 12 cells
-> 30: hello_s (comms INTERVAL), max_fix_age_s (observation
FRESHNESS), answer_timeout_s (the tasking law's PATIENCE) — each
axis on top of the SHIPPED fault pair, the SAME value into EVERY
arm (equivalent conditions), every finding explained from the
cell's own rows: the centralized digest is BYTE-IDENTICAL under
the age/timeout axes (the tasker's knobs cannot move an arm that
tasks on its OWN fix; its only axis is beacon freshness —
170/180/200 at hello_s 5/10/30, PRICED 6.8k->37.6k tx bytes);
delegated's timeout axis is a LITERAL patience budget (270/290/330
at 10/20/40, medlat 11.4/21.4/41.4 ~= timeout+1.4 — the medlat
JUMP is the signature of the doomed-hand detour); age15 SKIPS the
doomed task and lands 250 (stricter freshness FASTER — a measured
accident of this fault pair, reported as found); adaptive ≡
delegated on 29/30 cells EXCEPT timeout40 = honest NEVER: the slow
rescue delivers uav-issued work AFTER the [10,235) grant window
closes, the work law obeys the ISSUER'S CURRENT hold, the rover
REFUSES its own accepted task (note refused_work_ok) and c2's own
rescue hits the BANNED stale hand — slow handovers colliding with
authority handoffs is a STRUCTURAL risk of this policy, left
standing exactly as measured ("Don't adjust policy behavior just
to make adaptive autonomy win"). viz/x1_charts.py BUILT §10's
first charts (PIL only, palette validated with the dataviz
skill's checker, unfinished cells = honest NEVER bars, CHARTS_OK
gate, charts read summary.json — a VIEW, never a second
measurement); observe 10->12 (the merged feed carries NON-HELLO
LANDINGS with send stamps; the panel's heard line cites what
actually LANDED — knowledge starts at delivery); TAB/I/L/V audited
against the six viewer requirements — ENOUGH, nothing else added;
DESIGN §12.6 WRITES the live-Isaac integration as a PROPOSAL ONLY
(one isaac-side seam through the comms net, the loop as brain
clock, stage A = isaac-in-the-loop REPLAY with NO brain running —
NOT built; the strata/isaac never-concurrently constraint stands).
pytest 172->173 — the FULL sweep is now a test, so no axis finding
can drift silently. Before it, the SAME-DAY KNOWLEDGE-LAYER + x1
SWEEP session (entry 14: the `instrument: true` knob + notes.jsonl
— a SEVENTH ledger digest() cannot see, all pinned digests
byte-identical ON vs OFF; src/observe.py answering the seven
why-questions from rows ONLY with honest UNKNOWNs; the window's
TAB/V/panel/feed/ events-sidecar; and the 12-cell x1 PARAMETER
SWEEP whose shipped cells re-digest the pinned trio exactly —
MEASURING that the entry-6 "centralized wins" result is a comms-
condition artifact: centralized t=180 in ALL FOUR conditions,
delegated/adaptive 290/200/120/120, faults COMBINE for +170 s,
adaptive ≡ delegated except under the shipped pair — plus TWO
sweep-FOUND laws FIXED: named-kind-without-brain now RAISES
instead of scripting, and the audit scores the EARLIEST landing
of a reused mid; both pinned, pytest 162->172). Before THAT, the
isaac TRANSFORM-COMPAT session (the
SECOND stream session CRASHED before any client could connect — at
apply()'s FIRST frame, on OUR OWN constructor: "Boost.Python.
ArgumentError: Quatf.__init__(Quatf, Vec3d, float)" — the heading
cones entry 12 had just added spoke an axis-angle Gf.Quatf, a ctor
these installed pxr bindings DO NOT HAVE. Fixed by cone_orient(),
every fact MEASURED against the installed bindings BEFORE writing
the fix (DESIGN §12.5 entry 13): the shipped axis-angle tool is
Gf.Rotation(axis, DEGREES) — the yaw stream is ALREADY degrees, so
radians-vs-degrees is answered with evidence, no conversion
anywhere; pxr's Rotation operator* applies the LEFT rotation FIRST
to a vector (VERIFIED numerically — opposite of the math
convention); and the SECOND trap: GetQuaternion() returns the
DOUBLE quaternion that UsdGeom's orient op REJECTS ("expected
'GfQuatf'") — the convert is an explicit Quatf(real, Vec3f(imag)).
Every OTHER new transform from entry 12 (cam optics + Gf.Vec2f
clip ranges, marker prims + attrs, translates, materials,
visibility ops) probed on an in-memory Usd stage: CLEAN, no second
landmine; a bonus fact surfaced: MakeVisible RESETS visibility to
'inherited' (visible by default), NOT a 'visible' token. The probe
became the GATE isaac/visual_playback.py --gfx-check (venv python,
pxr only, NO Kit kernel/GPU/Isaac launch — runs with strata UP):
--ui-check/--stream-check READ shipped text and were GREEN while
OUR call was dying — text guards cannot catch a bad call in OUR
code; only EXECUTING the installed bindings can. self-check 22->25
(crash-ctor ban SCOPED to the window code — the probe inside
_gfx_check EXECUTES it deliberately). PAINT + PROBE only: clock,
lifecycle, ledgers, physics, streaming, src/, pinned digests
UNTOUCHED; the asset_converter startup noise stays pre-existing
and untouched, as ruled.). Before it, the same-day VIEW-FIX
session (the stream CONNECTED — the author confirmed the client —
and what it exposed was the VIEW, not the wire: all-black rover
cams (the window's own markers occluded its own eye cameras — the
camera sits inside its own single-sided sphere) and an overhead
framing the 1000 m stage instead of the ~350 m mission. Both fixed
on the CPU + pinned (DESIGN §12.5 entry 12): own_vis hides the
viewer's own paint in its eye view; overhead frames the ACTION box
with explicit 24/24 optics; F follows one agent on the SAME
scripted ops; distinct palette per agent + yaw cones + ground
rings + legend; 90 m green beacons at the scenario's OWN task_cap
sites; the edited boxes painted AMBER with one [edit] line per
cleared time. Before it, the STREAM session
(entry 11: --stream WebRTC-serves the SAME picture for the author's
SSH-only access — an ENABLE of the livestream stack this 6.2 wheel
ships, not a feature we built) — before that, the VISUAL-COMPAT
steps (TWO author runs, same day, both CPU-fixed after) —
the visual window
proved the stage law on the GPU ("law swap: 778 map prims hidden
behind 778 cubes; 0 names unresolvable") and then, run after run,
died on the PLATFORM, never on the story (DESIGN §12.5 entries 9+10;
compatibility steps): run 1 on UI API drift — the installed Isaac
Sim 6.2 build's
omni.ui Label has no model-attribute path (text is a PROPERTY) and
omni.appwindow 1.2.2 dropped its old module getter + per-window
keyboard-interface pair (law now: get_default_app_window().
get_keyboard() + carb.input.acquire_input_interface().
subscribe_to_keyboard_events; event kinds KEY_PRESS / KEY_REPEAT /
KEY_RELEASE — KEY_REPEAT is autorepeat's OWN kind, so ignoring it
IS the autorepeat kill the old held-set hack faked — pinned against
the code NVIDIA ships IN this venv). main() now owns the ONE close call
every path takes (a crash prints the traceback, exits 1, releases
the GPU, and a crashed recording's meta says clean_exit:false);
NEW `python3 isaac/visual_playback.py --ui-check` reads the VENV's
OWN shipped API declarations on the CPU (strata up, no kernel) and
catches API-shape drift BEFORE a window burns; and the
asset_converter/asset_importer startup errors got an evidence
VERDICT — this wheel's bundled libassimp wants libxml2.so.2 while
wheel+system ship libxml2.so.16, they were ALREADY in the pinned
batch logs with every gate green, they convert FBX/CAD no playback
path imports, and the system libraries stay UNTOUCHED absent an
author decision. run 2 then booted CLEAN (entry 9's fixes HELD) and
died ~10 real s in with ONE HUD line printed: the installed
SimulationApp's update call RETURNS None — the loop's truthiness
test on it broke the loop on the FIRST rendered frame (entry 10).
Fixed + pinned (self-check 9->12): the update call is a STATEMENT,
the loop lives on is_running alone, the ONLY quit path is Q/Esc,
the window STAYS OPEN at the final frame until the HUMAN quits
(every control works there), one frame's dt is CLAMPED (0.5 s x
speed — first-frame warmup froze ~10 s once; unrendered wall time
never buys playback time), and the console ANSWERS instead of
shrugging: ETA banner, a t=NN/400 heartbeat every 10 SIM s while
playing, PLAYBACK_ENDED with wall time, SESSION_ENDED naming the
exit reason + playback COMPLETE vs NOT COMPLETE; an early end
nobody asked for EXITS 1. (--speed 40 over a 400 s mission being
~10 REAL s is ARITHMETIC — the banner says it UP FRONT now.) the
mode itself, from the same-day prior close:
`./isaac/visual.sh out/<dir>` opens
an interactive isaac WINDOW — 3D overview + agent-pov cams,
agents moving on the recorded ledger rows, a HUD naming which
agent acts, what task it has and WHO authorized it (the run's own
dumped authority map at each decision's t), pause/step/seek/
inspect, and optional recording whose every frame carries the HUD
burned in. TWO execution modes now coexist, both needing NO
Claude and NO local model: the headless pinned BATCH (entry 7,
unchanged — still the ONLY path to GPU evidence) and VISUAL
(watching). physics, src/, scenarios/, the pinned batch and the
renderer's offline path UNTOUCHED — s1/s2/s4/x1 digests stand BY
CONSTRUCTION. the honesty line the directive demanded is IN THE
CODE: the window preflights before any GPU boot, the HUD's own
text shouts PLAYBACK (overlay, console, every recorded frame),
and level 3 (isaac feeding observations to deciding agents)
remains NOT BUILT (its §12.6 stage-A readiness gate is SATISFIED
since entry 21 — opening it is the author's call). the offline
batch's GPU session RAN and is CLOSED GREEN (entries 19-21:
re-render on the FIXED law + audit 4/4, 88/88 pixel agreement);
the window RAN (the author's attempts)
— the GPU geometry, preflight and clean-boot path are
PROVEN; run 1's UI-law death (entry 9) and run 2's lifecycle death
(entry 10) are both fixed + pinned, and the author's LATEST run
CONFIRMS entry 10 end to end: heartbeats, the clock advances to
t=400, PLAYBACK_ENDED, the window STAYS OPEN. and the STREAM RUN
HAPPENED — the Streaming Client connected over SSH, the paused-until-
connect gate and serve held. What that session exposed was the VIEW
(entry 12, fixed + pinned the same day): all-black rover cams (each
eye cam sits inside its own single-sided body sphere — the window's
own paint occluded its own cameras) and an overhead framing the
1000 m stage bounds, not the ~350 m mission; now own_vis, an action-
box overhead fit, F-follow, per-agent colors/cones/rings, green
task-site beacons and the amber pile with [edit] callouts. the RE-LOOK HAS
HAPPENED (entry 15, THIRD stream session 2026-11-23): the client
connected, cams switched, the mission played THROUGH TO
COMPLETION — the fixed views were SEEN; Q's shutdown bug and the
NVST_R_BUSY noise came back from that session, both answered with
evidence (post_quit + --ui-check 16->20; NVST documented as
NVIDIA's own disconnect spam, stack untouched). still owed live:
the overlay + recorder exercised in front of a human.

## the one-line state

THE PROJECT HAS ITS FIRST MEASURED COMPARISON — AND NOW ITS FIRST
MEASURED CURVE (x1 entry 6: centralized WON the shipped stage 180
vs 290/290; entry 14's SWEEP — 3 arms × 4 comms conditions, 12
instrumented cells, shipped three re-digesting the pinned trio
exactly — showed that WIN IS A COMMS ARTIFACT: centralized t=180
in ALL FOUR conditions, delegated/adaptive 290 shipped / 200
cut_only / 120 dead_a_only / 120 clean_sky: the two faults COMBINE
for +170 s, either alone costs 80 or nothing; adaptive ≡ delegated
byte-identically EXCEPT under the shipped pair), AND THE WHY IS
NOW ON LEDGER: the `instrument: true` knob grows notes.jsonl (the
seventh ledger — actual candidates with fix age/distance/cap/ban/
grade at the six real decision sites) that digest() cannot see
(all pinned digests byte-identical ON vs OFF, pinned twice), and
src/observe.py answers the seven why-questions from rows ONLY,
UNKNOWN where nothing was recorded (entry 14; OBSERVE_CHECK_OK
21 since entry 20; the window shows it: TAB focus, V clean view,
M research card, panel on I, merged feed on L, recording events
sidecar + AUTOMATIC event screenshots while recording). The isaac
validation cycle is ONE pinned offline command + ONE CPU checker
(entry 7; and it is now GREEN end to end — the fixed-law
re-render out/isaac_batch_20261123_193341 audits 22/22 in EVERY
arm, 88/88 pixel agreement, BATCH_CHECK OK: entry 19 flung the
law cubes and fixed them, entry 21 measured out the auditor's own
whole-frame law, the last false claim; the §12.6 stage-A gate is
SATISFIED and STAGE A IS OPENED + CPU-GREEN — entry 22: the same
frames, the SIBLING DIRECTION — isaac/isaac_observations.py
derives observations from the PIXELS ONLY (five honest verdicts,
every row associated with agent/site/t/pose/frame+sha256) and
compares with the recorded saw/confirmed/REPORT rows: 88/88
AGREE, first positive == sim saw for both camera agents, every
sim flip inside the pixel bracket, timing gaps named by their
laws (saw-act REPORT, +0.4 s measured latency, 40 s dwell, tempo
grid); REPORT-shaped seam candidates written, UNROUTED, NEVER
fed — stage B's input shape, no brain acts yet; scope line baked
in: TARGET-PLACED marker visibility, NOT object detection or
independent discovery; the six ledgers byte-frozen) — and entry 23
(2026-11-24) made its RECORDINGS a real VIDEO: the viewer session
RAN and reported its defects, all four were measured out and
fixed WITHOUT touching the validated evidence — isaac/encode_video.
py (CPU) turns a recording dir into a playable H.264 mp4 whose
sidecar maps EVERY frame to its sim t and MEASURES the uneven
spacing (pause/seek named, never smoothed; chapters only when
monotonic; ffmpeg via the imageio-ffmpeg wheel, no sudo) —
EXECUTED on the real 331-frame recording (6.6 MB, 1280x720); the
M card is SECTIONED and legible (TrueType burned captions sized
to the frame, --rec-res 960, --hud-font); event shots now fire ONE
per instant from the event agent's OWN eye cam; and the dark-POV
question was ANSWERED with measurements — the map's OWN lighting,
luma 4.2–13.5 on the pinned blind controls, a VALID perspective,
raw evidence and geometry UNTOUCHED (--present-light is a labeled
presentation aid, meta names which lighting rode). The GPU owes
that ONE live window PLUS the encode step in it; then the viewer
track CLOSES and stage B is the author's move), and the replayed
missions are WATCHABLE:
isaac/replay_law.py derives "the state at t" from the ledgers
alone (30-item law now: +the knowledge panel/feed DELEGATED to
observe; task chains via msg cites + handoff windows,
authority seat = the run's own map's map_at(t), faults/mode/
battery/edits/goal from their rows, missing links say NONE), and
isaac/visual_playback.py paints exactly that state in an
interactive window using the RENDERER'S OWN stage law imported
(law_world/law_visible/look_at_orient/preview_material — one
world, not two pretending to match) — and author runs proved
THAT stage law and the clean boot path on the GPU (778/0 swap; no
API errors on run 2) while each exposed a platform bug since FIXED +
pinned: entry 9's API drift (Label.text, the installed keyboard law,
--ui-check guarding the venv's shapes before any window) and entry
10's lifecycle break (update()-returns-None truth test; now a
statement-only loop on is_running, the window STAYS OPEN at the
final frame, dt clamp, COMPLETE/NOT-COMPLETE exit logging — the
author's LATEST run CONFIRMS it: the clock reaches t=400 and the
window stays open). and because SSH means the author can never SEE
that window, --stream now WebRTC-SERVES the SAME picture (entry 11:
the ext that owns the framebuffer capture is ENABLED — HUD + cams +
every key ride it; starts PAUSED until the Streaming Client
connects; nothing physics-side changed; its own CPU guard is
--stream-check — and the client DID connect; what that first stream
session exposed was the VIEW itself, now fixed + pinned (entry 12:
own-marker eye blindness, action-box overhead, F follow, readable
agents, beacons, amber pile — all paint, no physics; and the
SECOND stream session then died BEFORE connect on OUR OWN
Gf.Quatf axis-angle ctor — no such constructor exists in these
bindings — fixed by cone_orient + --gfx-check, the gate that
EXECUTES the installed pxr bindings on an in-memory stage instead
of reading their text (entry 13; paint + probe, digests stand by
construction)). what
isaac still cannot
say: ANYTHING about policy — pixels and windows see geometry +
replayed poses; the ledgers remain the only judge. what x1 now
HAS (entry 15): the PARAMETER CURVES — three axes (comms
interval / fix freshness / ANSWER timeout), 30 cells, shipped
fault pair under every cell, same value into every arm;
centralization is INERT to the tasker's knobs (digest byte-
identical under the age/timeout axes), the timeout is the low
tiers' LITERAL patience budget (goal and medlat both track it),
stricter freshness can SKIP a doomed task (age15 -> 250), and a
slow rescue can collide with an authority handoff (adaptive
timeout40 = honest NEVER — left standing, NOT tuned); the three
§10 charts (viz/x1_charts.py) print it, and tests/ pin every
number. And SINCE ENTRY 20 every run also carries its PACKAGE —
events index + human summary + hashed inventory + multi-run
compare by DIGEST + WORLD fingerprint — beside PACKAGE charts,
and the window answers "what does THIS agent know/do/why/spend/
hear right now" on M: all derived by the SAME laws that paint the
HUD and score the audit, ZERO new ledgers, every label row-backed
or UNKNOWN-with-reason.

## HEAD

this commit (the STAGE-A VIEWER close — the video ENCODER
isaac/encode_video.py EXECUTED on the real recording, the
readable burned caption + sectioned M card + --rec-res/--hud-font,
the one-shot-per-instant event law from the event agent's own cam,
the measured lighting forensics + gated --present-light, the
key_event sidecar label fix, the package video lines, entry 23;
the visualization track CLOSES here — stage B is the author's
next move) sits on `2eb8d73` (STAGE A OPENED — isaac_observations,
88/88, ISAAC_DETECTIONS 17, entry 22) on `520b8fc` (the stale LIVE
lines made honest — docs only) on `f52e4a4` (the AUDIT-GREEN close
— the pixel audit's POSITION law, the AUDIT PREMISE MOVED guard,
batch_check's verdict-flip cross-arm probe, the real-frame
regression, the §12.6 stage-A gate SATISFIED, entry 21) on
`8a13a14` (the RESEARCH
INSTRUMENT + the PACKAGE layer — the observe research layer, M
mode + event screenshots, tools/experiment_package.py,
viz/run_charts.py, the §12.8 roadmap, entry 20) on `14a00f4`
(the batch AUDIT + the TRANSFORM fix
+ --law-check, entry 19) on `4d1edaa` (the FOURTH stream
session's keyboard-CALLBACK fix, entry 18) on `86ebf57` (the band
MEASURED + the release law, entry 17) on `d2bcbbc` (the grant-
window FALSIFICATION, entry 16) on `192e22b` (the stream PROOF +
the sweep AXES + the Q shutdown law + the charts + the live-
integration PROPOSAL, entry 15) on `8d56646` (the KNOWLEDGE layer +
the x1 PARAMETER SWEEP, entry 14) on `bbea701` (isaac TRANSFORM compat + the
--gfx-check gate, entry 13) on `82f6749` (isaac VIEW fixes,
entry 12) on
`f53e3fc` (isaac STREAM serve, entry 11) on `b9bae02` (isaac
visual compat LIFECYCLE, entry 10) on
`ab79203` (isaac visual COMPAT, entry 9) on `603000b` (isaac
visual mode, entry 8) on `2b088a4` (isaac
offline cycle, entry 7) on `e4b3251` (x1, entry 6) on `aaaa6b8`
(s4 discovery response, entry 5), `d3c1088` (capability, step 3),
`1acc702` (brains execute the map, step 2), `bdf2f43` (authority,
step 1), `a74bc65` (the realignment), `0b13cb3` (isaac trap 4),
`f4f60b0`, `c84f1d4`, `ef798ce`, `ec2a198`. KNOWN-GOOD tag
`checkpoint-2026-11-04` still untouched.

## what the visual mode IS (one paragraph — so no future session
oversells it)

the user: "I want to be able to watch our Isaac Sim experiments in
real time, like we could with the original environment … Don't
describe it as live agent decision-making until the policies are
actually running against Isaac Sim observations." WHAT THE WINDOW
SHOWS: the trap-4-swapped law's world (same law_world() the
evidence renders run — imported, test-pinned), marker cubes, every
fleet body on the RECORDED positions.jsonl rows, law cubes
clearing at each world_edits t, an overhead cam plus one cam per
EYE agent at the manifest's rig — an agent's eyes look ALONG THE
MOTION (yaw derived from motion; the ledgers hold no heading, and
the window never re-stages the marker-aim, which belongs to
evidence frames where the aim IS the claim). WHAT THE HUD SAYS
(isaac/replay_law, CPU law — overlay/console/recording captions
print the SAME text): t, active scenario faults, per agent mode +
battery + last decision row, task chains (issuer tier, TASK msg
delivered?, YES/NO/TIMED OUT, work start/done) and WHO
AUTHORIZED = the tier the run's OWN dumped map seated the class
on at that row's t (grant windows included — the same keys
check.py scores, so HUD and auditor cannot disagree). CONTROLS:
SPACE pause · C next cam · , . step one LEDGER row · [ ] seek
±10 s · - = speed · R record · I inspect · L log · Q quit; the
viewport orbits/zooms like any isaac viewport. RECORDING: PNG
sequence + meta.json naming the manifest digest replayed, first 4
HUD lines BURNED top-left of every frame. WHAT IT IS NOT: live
simulation of decisions — the brains ran headless BEFORE the
window; level 3 would need isaac observations as brain INPUT (the
KNOWN py-vs-isaac differences becoming the research subject),
isaac-side action execution replacing scripted AABB clears, a
brain clock on isaac time, fresh digests/audits. listed in RUN.md,
not pretended at.

## the replay law's hard parts (the real bugs the REAL traces
caught — don't relearn them)

* work rows are `work_start:<kind>:<site>` — SITE LAST (a
  `:stale` task suffix rides AFTER site); matching p[1] read KIND
  as site and matched nothing.
* the tasker's retry/timeout rows cite the HELLO fix the dispatch
  rode, NOT the TASK mid — they bind by hand+site + the HANDOFF
  WINDOW (up to the next `task:` for the same hand+site); the
  rover's work rows DO cite the TASK mid. x1's adaptive arm tasks
  rover_b:crash_w TWICE (uav@132, c2@240) — cite/window bounding
  keeps one handoff's work off the other's HUD (the first draft
  bled rows across handoffs; pinned by test now).
* rover_a's x1 chain shows what comms-blindness hides: the TASK
  LANDED (delivered 100.3 — node_down kills its TRANSMISSION, not
  its reception), the hand accepted, the ANSWER never came back —
  the tasker's task_timed_out row is the only visible rescue.
* nothing after t may show early (a chain AT issue t shows the
  TASK sent, nothing delivered/answered); a chain with no msg on
  record says NO TASK MSG — never a fiction.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13) UNCHANGED
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (14) NEW entry
                                # 22 (was 12): the ONE marker law —
                                # blob_maxdim now DELEGATES to
                                # centered_marker, so the audit and the
                                # stage-A observer can NEVER diverge
                                # about what "the marker" is; the
                                # entry-21 POSITION law stands UNDER it
                                # (was 7): the batch-2
                                # rust leak REPRODUCED synthetically (whole-
                                # frame law counts an off-center blob, the
                                # center-window law ignores it and the control
                                # AGREES), a centered blob counts EVEN rust-
                                # hued, and aim_at != marker pos FAILS LOUDLY
python3 -I isaac/pixel_audit.py out/<arm-dir>  # x4 REAL on the FIXED-law
                                # batch: PIXEL_AUDIT_OK 22/22 in EVERY arm —
                                # 88/88 captures agree (entry 21 verdict)
python3 -I isaac/isaac_observations.py  # ISAAC_DETECTIONS_CHECK_OK (17)
                                # NEW (entry 22): the STAGE-A gate — five
                                # evidence verdicts, AGREE BOTH ways, three
                                # forgeries each FAIL LOUDLY (a painted
                                # control -> the DISAGREE tracks the pixels
                                # when restored; a missing frame -> NAMED
                                # unavailable; a moved aim -> AUDIT PREMISE
                                # MOVED), the pixel flip bracket CONTAINS
                                # the sim's edit t, CANDIDATE payload keys
                                # == agent.py's contact law with bytes ==
                                # len(json.dumps(payload,sort_keys=True))
                                # == a real comms row's, the ledgers +
                                # scenario + manifest byte-FROZEN across a
                                # derive, re-derive byte-identical
python3 -I isaac/isaac_observations.py out/<arm-dir>  # x4 REAL on the
                                # SAME 193341 frames (no re-render — the
                                # observer re-scores EXISTING PNGs):
                                # ISAAC_DETECTIONS_OK 22/22 in EVERY arm —
                                # 88/88 pixel-derived observations AGREE
                                # with the recorded saw/REPORT claims
                                # (per arm detected 10 / not_detected 12;
                                # entry 22's MEASURED stage-A verdict)
python3 -I isaac/batch_check.py latest  # BATCH_CHECK OK on out/
                                # isaac_batch_20261123_193341 (entry 21):
                                # render 4/4 + audit 4/4 + ENV AGREEMENT +
                                # cross-arm probe with ZERO verdict flips
                                # (<=3 px AA jitter reported, not gated) —
                                # the §12.6 stage-A readiness gate SATISFIED
python3 -I isaac/offline_batch.py --self-check   # OFFLINE_BATCH_CHECK_OK (9) UNCHANGED
python3 -I isaac/batch_check.py --self-check     # BATCH_CHECK_CHECK_OK (7, TOOTHER
                                # entry 21: the forgery must be caught AS A
                                # VERDICT FLIP; synthetic captures carry
                                # aim_at because the audit now REFUSES one
                                # with no aim at all)
$V/bin/python isaac/render_playback.py --law-check  # LAW_CHECK_OK (8) NEW entry
                                # 19 — $V = the batch's OWN venv (venv_python in
                                # isaac/offline_batch.json): EXECUTES the shipped
                                # law_world/law_visible on an in-memory stage and
                                # MEASURES the occluder cubes' REAL corners onto
                                # their AABBs (the audit-failure cause: [Scale,
                                # Translate] puts centers at center×size), marker
                                # at pos±size/2, earliest-edit-t wins, shove's own
                                # t = CLEAR side; RED-VERIFIED: re-injected bug
                                # fails exactly the 2 corner checks (2/8). pxr
                                # only — no Kit kernel, no GPU, no Isaac launch.
python3 -I src/observe.py  # OBSERVE_CHECK_OK (21 items — COUNT
                                # UNCHANGED by entry 22, which grew the
                                # research CARD by one honest line:
                                # `processing : unknown (not in ledger)`
                                # WITH REASON (no CPU/processing-cost row
                                # exists — rule-based brains, the sim
                                # bills MOVE + TX only; the HUD honesty
                                # law: UNKNOWN with a reason, never a
                                # silent absence — pinned in
                                # test_observe); 12->21
                                # entry 20: the RESEARCH layer —
                                # energy_at/energy_split (TWO billing
                                # paths measured EQUAL: rover_b
                                # 85.405 == 83.585 + 1.82; c2 honest
                                # None), comms_tally (bytes +
                                # measured latency), key_events (the
                                # ONE event law feeding card +
                                # window shots + packages; GROUND-
                                # labeled edges/faults), research_card
                                # (model version UNKNOWN WITH REASON,
                                # camera WINDOW state, next recd
                                # LEDGER FUTURE); 10->12, entry 15: the
                                # NON-HELLO LANDINGS — the merged feed
                                # carries relayed TASK/ORDER deliveries
                                # with their send stamps, and the panel
                                # heard-line cites the TASK that landed
                                # at the accepting rover at 132.4 beside
                                # its accept at 133 — knowledge starts
                                # at DELIVERY; UNKNOWN for c2 at t=0.5)
                                # NEW (entry 14): the
                                # knowledge layer answers the seven why-
                                # questions from ROWS ONLY — beliefs
                                # replayed by each brain's own consumption
                                # law, ages graded by the agent's own
                                # window, ground truth LABELED, UNKNOWN
                                # where nothing was recorded; a run
                                # without notes answers UNKNOWN.
python3 -I tools/x1_sweep.py  # X1_SWEEP_OK (12->30 cells, entry 15;
                                # entry 17 adds COMPOUND axes joined
                                # with "+" — timeout40+win245,
                                # timeout40+revoke — every part
                                # through the SAME mutator, plus the
                                # win<v> (ONE declared window's END;
                                # loud refusal otherwise) and revoke
                                # (fleet knob into every work-
                                # declaring spec) branches):
                                # 3 arms × (4 comms conditions + SIX
                                # POINTS on THREE AXES — hello_s 5/30,
                                # max_fix_age_s 15/60, answer_timeout_s
                                # 10/40; axes ride the shipped fault
                                # pair, same value into every arm),
                                # instrument ON, all 30 audits clean,
                                # the three shipped cells MUST re-digest
                                # the pinned trio (exit 1 if a hash
                                # moves). MEASURED: centralized t=180
                                # in all four conditions AND digest-
                                # INERT under the age/timeout axes;
                                # hello_s moves it 170/180/200 (tx
                                # 6.8k->37.6k prices freshness);
                                # delegated's timeout 270/290/330 with
                                # medlat 11.4/21.4/41.4; age15 -> 250
                                # (skips the doomed task); adaptive ≡
                                # delegated EXCEPT timeout40 = NEVER
                                # (grant-window collision, see
                                # SCENARIOS x1 for the row-by-row why).
python3 -I tools/x1_window_falsify.py
                                # REAL (entry 16): the GRANT-WINDOW
                                # falsification — 3 cells, ONE code path
                                # (x1_sweep.run_cell) + the SAME timeout40
                                # axis: baseline adaptive (digest MUST
                                # re-measure 3723de5d… — shipped path
                                # intact), experimental w340 (window END
                                # 340; parsed-parity GATED at 2 leaves),
                                # delegated REFERENCE (uav seated all
                                # through). Comparison via observe.Trace:
                                # rows, delivery truth, the rover's OWN
                                # authority notes, seats at 172/235/245.
                                # MEASURED (out/x1_window_20261123_
                                # 122829): NEVER -> 330; the 245 row
                                # INVERTS (refused_work_ok/issuer FALSE ->
                                # work_start/TRUE); variant's six ledgers
                                # BYTE-IDENTICAL to delegated timeout40
                                # (aea8db40…) — the HANDOVER, not the
                                # patience, is the cause. X1_WINDOW_OK
                                # gates all four claims LIVE.
                                # --band (entry 17): six cells
                                # "timeout40+win{200,220,235,244,245,
                                # 260}"; each REPLAYS the half-open
                                # seat at 244.999/245.0 from its OWN
                                # dumped map; win235 anchor MUST re-
                                # digest 3723de5d…; X1_BAND_OK +
                                # BAND_PIN. MEASURED (out/
                                # x1_window_band_20261123_145132):
                                # TWOFOLD flip (<=220 issuer-swap 330;
                                # 235/244/245 NEVER; 260 uav-seated
                                # 330); half-open CONFIRMED (refusal
                                # AT 245.0; win244 ≡ win245 47418054…).
                                # --revoke (entry 17): baseline +
                                # timeout40+revoke + w340+revoke (the
                                # knob MUST be INERT there: digest
                                # aea8db40…); X1_REVOKE_OK +
                                # REVOKE_PIN. MEASURED (out/
                                # x1_window_revoke_20261123_145142):
                                # release AT 235.0 citing m000107;
                                # c2's 240 TASK LANDS (it never could
                                # while the hand chased); NEVER ->
                                # 340, 10 s behind w340, authority
                                # moved by NOBODY.
python3 -I viz/x1_charts.py --check  # CHARTS_OK NEW (entry 15): the
                                # §10 charts read a sweep dir's
                                # summary.json ONLY (never re-simulate)
                                # -> charts/{completion,latency,comms}.
                                # png; unfinished cells are NEVER bars;
                                # palette passed the dataviz validator
                                # (first amber FAILED 3:1 -> re-stepped).
python3 -I isaac/replay_law.py  # REPLAY_LAW_CHECK_OK (25->30 entry
                                # 20: card_lines + key_events are
                                # what the WINDOW FETCHES (M overlay,
                                # event shots) — index merge/sort +
                                # no-fabrication (no world_edits ->
                                # no debris_cleared), GROUND labels,
                                # declared-window re-seat pair via
                                # map_at ±eps, LEDGER FUTURE, no
                                # PLAYBACK inside the card, fresh-
                                # load determinism; 21->25, entry 14
                                # knowledge view: panel/feed DELEGATED to
                                # observe, unknowns keep their tag, the
                                # feed merges decisions + net rows in t
                                # order and HELLOs ride the fix view,
                                # deterministic across fresh loads) — the
                                # 21 from before stand: chain rebuild from
                                # msg facts ONLY, handoff
                                # windows, map_at authority seat, faults/
                                # edits/goal from rows, NONE not fiction,
                                # deterministic HUD, PLAYBACK line rides text
python3 isaac/visual_playback.py --self-check
                                # entry 18 LESSON: this gate + ui-check
                                # + stream-check + gfx-check ALL stayed
                                # GREEN while the FOURTH stream session's
                                # EVERY keystroke died on a local `carb`
                                # SHADOW inside on_key (the Q branch's
                                # bare `import carb.app` bound the root
                                # name; line 659 read an unbound local
                                # on EVERY event) — text guards read
                                # NAMES, gfx-check EXECUTES our pxr
                                # constructs, NEITHER sees SCOPING. One-
                                # line fix (`import carb.app as
                                # _carb_app`); the proof is a NEW test
                                # that INVOKES the shipped callback:
                                # tests/test_visual_keyboard.py ast-
                                # extracts on_key, calls it with
                                # KEY_REPEAT (the crash line) FIRST then
                                # every bound key incl. TAB/I/L/V/C/
                                # SPACE/Q on BOTH shutdown paths, fake
                                # isaac modules in sys.modules ONLY —
                                # RED-VERIFIED by re-injecting the bare
                                # import (author's verbatim
                                # UnboundLocalError, all 3 red). USD
                                # timecode warning: ZERO timeCode refs,
                                # playback never samples the timeline —
                                # harmless today, level 3 only (§12.6).
                                # VISUAL_PLAYBACK_CHECK_OK (34->45
                                # ENTRY 23: the readable-caption law —
                                # the burn now runs through
                                # _burn_caption (TrueType sized
                                # max(12, width//40), getlength-wrapped,
                                # max 6 rows over a black band; the
                                # PIL default bitmap font at fixed 16
                                # px was the author's "tiny text"
                                # complaint) and the EXACTLY-twice
                                # burn pin is re-ANCHORED to CALL
                                # sites by indentation (the def line
                                # could otherwise masquerade as a
                                # call — it did, briefly, in the
                                # draft); wall-clock rows (rec_step
                                # carries sim t AND wall + view —
                                # the encoder needs the real capture
                                # tempo, the sim rows stay the time
                                # law); the event-shot law (crossings
                                # BATCHED, capture_event(batch) ONCE
                                # per instant, the EVENT AGENT's own
                                # eye cam when one exists + own_vis
                                # save/RESTORE, shares_shot twins,
                                # _safe names); the key_event label
                                # FIX ({**e, kind: "key_event",
                                # event_kind: e["kind"]} — entry 20's
                                # merge let each event's OWN kind
                                # OVERWRITE the label; the real dirs
                                # carry 45 unlabeled rows; the source
                                # pin was GREEN the whole time, the
                                # WRITTEN file was the truth); the
                                # --present-light GATE + meta
                                # stage_lighting + THREE named encode
                                # handoffs (isaac/encode_video.py
                                # count == 3) + --rec-res 960 +
                                # --hud-font; 29->34
                                # entry 20: M's BOUND_KEYS entry +
                                # the research flag, ONE overlay TWO
                                # texts (HUD or card, both FETCHED
                                # via replay_law -> observe — the
                                # window never authors a HUD fact),
                                # the event law (key_events fetch,
                                # capture_event, sidecar row_t beside
                                # the frame's crossing t, meta
                                # event_shots), and the caption law
                                # counted EXACTLY twice (routine
                                # frame + event shot burn the SAME
                                # PLAYBACK caption); 25->29, entry
                                # 14: TAB/V on the SAME keyboard law +
                                # BOUND_KEYS, panel/feed CALLED here but
                                # DERIVED in replay_law->observe, clean
                                # view flips the OVERLAY only (caption
                                # law untouched), recording events sidecar
                                # + ledger counts in meta; 6->9->12
                                # ->17->22->25 over the two isaac days) —
                                # run-1 items pin the
                                # INSTALLED API shapes: Label.text (no
                                # model path), the 6.2 keyboard law (old
                                # pair must NEVER return), ONE close call
                                # in main() on every path; run-2 items
                                # pin the LIFECYCLE: update call appears
                                # EXACTLY ONCE as a STATEMENT, truthiness
                                # NEVER tested (this build's returns
                                # None!), loop lives on is_running alone,
                                # ONE quit path (Q/Esc), dt CLAMP present,
                                # SESSION_ENDED + NOT COMPLETE + STAYS
                                # OPEN logged. pins written with SPLIT
                                # literals — a check that spells its own
                                # forbidden token is no check, and the
                                # gate caught exactly that draft. the
                                # 5 stream items: settings-BEFORE-enable
                                # on the installed ext; ONE-picture law
                                # (no Server(, no stream_video, no
                                # livestream imports — the ext owns the
                                # capture); the two client_* carb events
                                # + type_from_string; stream_wait /
                                # --stream-nowait (paused-until-connect,
                                # wait DROPPED never hung); the device-
                                # agnostic subscribe_to_input_events +
                                # DeviceType.KEYBOARD keyboard law. the
                                # 5 view items (entry 12): own_vis hides
                                # the viewer's OWN markers in its eye
                                # view (inside a single-sided sphere =
                                # the all-black rover views); overhead
                                # frames the ACTION box (act_x0.. +
                                # fit_z), not the stage bounds; F-follow
                                # on the SAME scripted overhead ops;
                                # beacons at the scenario's OWN
                                # task_cap sites (never an invented
                                # position); amber DebrisMat + one
                                # [edit] line per cleared edit time.
                                # the 3 CRASH items (entry 13): NO
                                # axis-angle Gf.Quatf in the WINDOW
                                # code (ban SCOPED before _gfx_check
                                # — its probe EXECUTES the bad ctor
                                # on purpose to keep the proof
                                # live); ONE heading law,
                                # cone_orient(p[3], Gf), degrees
                                # end-to-end, ctor-verified calls
                                # only; and --gfx-check EXISTS and
                                # its body carries NO
                                # SimulationApp/isaacsim/carb — it
                                # CANNOT launch isaac.
python3 isaac/visual_playback.py --ui-check
                                # UI_COMPAT_CHECK_OK (16->20, entry 15:
                                # the SHUTDOWN law read off installed
                                # stubs — _app.pyi DECLARES post_quit;
                                # the simulation_app source is readable;
                                # SimulationApp has close/is_running/
                                # is_exiting and NO quit( at all — the
                                # third session hit app.quit() on Q)
                                # NEW: reads the
                                # VENV's OWN shipped declarations CPU-side
                                # (omni.appwindow python_api.md, carb/
                                # input.pyi kinds + every bound key, omni.
                                # ui _ui.pyi Label.text setter + no model,
                                # viewport utility present) + prints the
                                # asset_converter libxml2 packaging verdict.
                                # the class-guard BEFORE a GPU session.
python3 isaac/visual_playback.py --stream-check
                                # STREAM_COMPAT_CHECK_OK (16) NEW: the
                                # --stream class-guard, same law (CPU,
                                # reads the venv's OWN files + the webrtc
                                # plugin's BYTES): livestream 10.x family
                                # is what THIS wheel ships (no 5.x
                                # streamsdk leftovers); the app ext's
                                # toml declares the primaryStream
                                # settings; its docs say PostPresent-
                                # Buffer framebuffer capture (why HUD +
                                # cams ride the stream and an offscreen
                                # SSH present still streams); the binary
                                # carries the client_connected/-
                                # disconnected events AND the NvstKey-
                                # Code->KeyboardInput map; carb/events
                                # pyi ships type_from_string + by-type
                                # pop; carb/input.pyi ships
                                # subscribe_to_input_events + DeviceType.
                                # KEYBOARD; core bindings carry
                                # ovls_isClientConnected; shipped
                                # SimulationApp adds --no-window when no
                                # DISPLAY + documents hide_ui for live
                                # streaming. NAMES proven — the wire
                                # (firewall/NAT, first real client) is
                                # the author's SSH run, never claimed.
$V/bin/python isaac/visual_playback.py --gfx-check
                                # VENV python (the VENV= line in
                                # isaac/visual.sh), strata UP — VIEW_
                                # GFX_CHECK_OK (10; 9->10 ENTRY 23: it
                                # now CONSTRUCTS UsdLux.DomeLight + an
                                # intensity round-trip on the in-memory
                                # stage — the --present-light aid is a
                                # PROVEN installed call BEFORE the next
                                # GPU session, lesson 19 applied again)
                                # NEW (entry 13): the
                                # gate that EXECUTES the installed pxr
                                # bindings on an in-memory Usd stage
                                # (no Kit kernel, no GPU, NO isaac
                                # launch): crash ctor re-checked STILL
                                # rejected (measured, not remembered);
                                # cone law VERIFIED at yaws 0/90/
                                # 137.5/-60 against (cos, sin, 0) —
                                # degrees in, LEFT rotation first, the
                                # orient op REJECTS GetQuaternion()'s
                                # double quat so the Quatf convert is
                                # load-bearing; every OTHER new
                                # transform constructed for real
                                # (marker prims + attrs, 24/24 optics
                                # + Vec2f clip ranges, look_at_orient
                                # through a real op, materials incl.
                                # the opacity knob + Bind, own_vis
                                # round-trip — logged fact: MakeVisible
                                # RESETS to 'inherited'). NOTE, never
                                # FAIL, if a future wheel ACCEPTS a
                                # shape this code avoids: drift to
                                # re-read, not our break.
python3 -I isaac/encode_video.py --self-check  # ENCODE_CHECK_OK (9) NEW
                                # (entry 23 — THE step that never
                                # existed: the 2026-11-24 GPU session
                                # recorded 331 frames + screenshots
                                # and the header said "encode later
                                # with ffmpeg if wanted"; NOTHING
                                # ever encoded, so the author got NO
                                # playable video. smallest reliable
                                # fix, NOT a new recording system:
                                # one CPU tool that READS a recording
                                # dir as-is (the six ledgers, the
                                # playback laws, the audited evidence
                                # all UNCHANGED) and writes video.mp4
                                # + a frame->sim-time sidecar; ffmpeg
                                # resolves --ffmpeg > $FFMPEG > PATH >
                                # the imageio-ffmpeg wheel (static
                                # ffmpeg n9.0.2 w/ libx264, pip-
                                # installed into the user env WITHOUT
                                # sudo); H.264 (libx264 crf18 yuv420p
                                # +faststart); capture-order mode =
                                # constant VIDEO fps (the encoder's
                                # OWN tempo, labeled) + MEASURED
                                # sim_dt stats (monotonic /
                                # pause_holds / seek_steps / min-max-
                                # median FROM the rows — the author's
                                # law: NO constant-interval claim
                                # when frames rode uneven times);
                                # chapters ONLY when monotonic,
                                # REFUSED loudly otherwise; --sim-
                                # paced rides the sim clock via
                                # concat per-entry duration and
                                # REFUSES non-monotonic unless
                                # --segments splits AT the seek;
                                # mixed rig sizes letterboxed onto
                                # ONE canvas — source PNGs UNTOUCHED;
                                # missing PNG NAMED, no partial mp4)
python3 -I isaac/encode_video.py out/x1_adaptive_base_20261122_134046/isaac/visual_recording/20261123_221210  # REAL, strata UP: 331 frames (sim t
                                # 37.2->399.3, dt 1.0-3.316 MEASURED
                                # NON-constant) -> 6.6 MB H.264
                                # video.mp4 on a letterboxed 1280x720
                                # canvas + 331 per-frame sidecar rows
                                # + chapters (entry 23's proof the
                                # missing step now RUNS; the b"avc1"
                                # check lives in test_encode_video)
python3 isaac/visual_playback.py /tmp/nope   # REFUSED, nothing opened —
                                # preflight BEFORE any GPU boot (real check)
python3 -I tools/experiment_package.py out/s2_confirm40_base_20261122_132447 \
    out/x1_centralized_base_20261122_134043 \
    out/x1_delegated_base_20261122_134044 \
    out/x1_adaptive_base_20261122_134046  # EXPERIMENT_PACKAGE_OK (4 runs)
                                # re-ran on ALL FOUR arms (entry 22): each
                                # package now CARRIES the derived layer —
                                # isaac/observations.jsonl + compare +
                                # candidates hashed in files.txt, summary
                                # REPORTS "22/22 AGREE ... 0 DISAGREE" +
                                # the per-pair flip-bracket line + the
                                # seam + scope lines (the package REPORTS
                                # the derived layer, NEVER re-measures
                                # pixels); the trio's compare.txt still
                                # SAME WORLD x3; exit 0 needs every gate
                                # green AND every demanded frame present
                                # — no bypass flag exists. ENTRY 23:
                                # summary.txt now REFERENCES the video
                                # per recording stamp — frames@fps +
                                # the sim span + the MEASURED dt
                                # spread + the mp4 sha (or "the frame->
                                # sim-time mapping is UNKNOWN here"
                                # when an mp4 has no sidecar beside
                                # it), or UNKNOWN + the ONE encode
                                # command when there is no video; the
                                # walk hashes mp4 + sidecar into
                                # files.txt. The package REPORTS,
                                # NEVER re-measures — no duplicate logs
python3 -I viz/run_charts.py out/x1_adaptive_base_20261122_134046
                                # RUN_CHARTS_OK (4 charts) UNCHANGED by
                                # entry 22 — charts are a VIEW of the
                                # ledgers, the stage-A files join the
                                # run dir but NO new chart was earned (no
                                # row supports one; the honesty rule holds)
ALL TEN src gates re-ran (physics/comms/authority law untouched
all entry — authority.py UNTOUCHED; entry 17's one policy change
is a fleet knob DEFAULT OFF in agent.py, digests stand BY
CONSTRUCTION; entry 15 touched only observe.py inside src/, entry
16 touched NO file inside src/, entry 21 touched NO src/ file at
all — the fix lives entirely in the isaac AUDITOR; entry 22 touched
observe.py ONLY inside src/ — one research-CARD line, processing
UNKNOWN WITH REASON, no law moved; ENTRY 23 touched observe.py ONLY
inside src/ — the research CARD re-SECTIONED into the author's
field list (== MISSION == .. == ENERGY & DATA == + RECENT EVENTS)
with every field line kept VERBATIM and a new mission line ANSWERS
AT t; OBSERVE_CHECK_OK stays 21, no law moved): world 17, comms 11, rollout 19,
capability 11, agent 38 (36->38: the RELEASE — ONE revoke row
citing the delivered TASK + a CLEAN release, zero joules/edits/
confirms after), uav 44, c2 23, authority 26, run_mission 44,
check 13 (12->13: forge_revoke — a revoke_task row on a knob-free
fleet spec is FORGERY). x1_sweep --quick re-proof: 3x PINNED-MATCH
(the knob is OFF in every shipped arm).
PYTHONHASHSEED=0 python3 -m pytest tests/ -q    # 197 passed (was 191;
                                # ENTRY 23 adds test_encode_video.py
                                # (5 tests EXECUTING the offline
                                # encoder on SYNTHETIC recordings: a
                                # PAUSE hold + a SEEK MEASURED into
                                # the sidecar (pause_holds 1,
                                # seek_steps 1, sim_dt min -4.0 — the
                                # NON-constant interval STATED, never
                                # smoothed), mixed 64x64/128x64
                                # letterboxed onto ONE canvas, event
                                # STILLS excluded from video frames,
                                # b"avc1" in the bytes = H.264, a
                                # missing PNG NAMED + NO partial mp4,
                                # --sim-paced REFUSES non-monotonic
                                # then --segments splits AT the seek,
                                # chapters embed "sight @ t=12" on a
                                # monotonic ride; the EXECUTION tests
                                # skip CLEANLY where no ffmpeg
                                # resolves — the imageio-ffmpeg wheel
                                # is how this box got an encoder
                                # WITHOUT sudo) +1 test_experiment_
                                # package video-line BOTH directions
                                # (stripped recording -> UNKNOWN +
                                # the ONE encode command; mp4 without
                                # sidecar -> "the frame->sim-time
                                # mapping is UNKNOWN here"; files.txt
                                # still hashes mp4 + sidecar);
                                # test_observe + test_isaac pin the
                                # SECTIONED card IN PLACE (index
                                # order + the mission line ANSWERING
                                # AT t) — no new tests. Before it,
                                # entry 22 adds test_isaac's STAGE-A
                                # REGRESSION on the PINNED real frames:
                                # ISAAC_DETECTIONS_OK 22/22 on the
                                # adaptive arm (detected 10 /
                                # not_detected 12), rover_b t=245
                                # detected blob 145 with frame_sha256
                                # == the sha of the actual PNG bytes,
                                # uav t=100.66 not_detected blob 0 (the
                                # entry-21 phantom STAYS scenery under
                                # the observer law too), association
                                # fields on all 22 rows, 10 CANDIDATE
                                # rows to:null/mid:null with bytes ==
                                # len(json.dumps(payload)), and the 6
                                # ledgers + scenario + manifest
                                # sha-frozen across the whole run —
                                # skipping cleanly where the gitignored
                                # frames are not local). Before it,
                                # entry 21 adds test_isaac's POSITION-LAW
                                # REGRESSION on the REAL batch frames: the
                                # uav t=100.66 phantom pinned (whole-frame
                                # blob == 45, the audit disagreement), the
                                # centered window == 0 (genuinely hidden),
                                # center pixel grey, rover_b t=245 centered
                                # == 144 (resolvable), the aim premise
                                # asserted on all 22 captures, a moved aim
                                # FAILS AUDIT PREMISE MOVED — skipping
                                # cleanly where the gitignored frames are
                                # not local). Before it, entry 20 adds test_experiment_
                                # package.py (the PINNED adaptive
                                # arm's whole package: kinds +
                                # GROUND labels + pinned moments
                                # 235/245/290, frame inventory,
                                # index determinism; a FORGED
                                # revoke_task copy -> exit != 0
                                # citing revoke_on_unseat; the x1
                                # trio -> SAME WORLD x3 under ONE
                                # world fingerprint) and
                                # test_run_charts.py (the validated
                                # trio hexes re-pinned, a 4th
                                # series FAILS the cap, four charts
                                # on the pinned dir with the series
                                # colors ON the canvas, delegated's
                                # no-window chart SKIPPED-with-
                                # reason; plus card/event pins
                                # inside test_observe + test_isaac
                                # and the M presses in the keyboard
                                # battery); 179->180 entry 19: the
                                # --law-check wrapper
                                # test: runs the guard under the batch's
                                # OWN venv python (skips cleanly where
                                # absent) + an always-ON TRANSLATE-
                                # before-SCALE occluder-order pin;
                                # entry 18 added test_visual_keyboard.py:
                                # the SHIPPED on_key ast-extracted and
                                # INVOKED (KEY_REPEAT first — the crash
                                # line — then every bound key on both
                                # shutdown paths; fake isaac modules in
                                # sys.modules only, no kernel no GPU no
                                # Isaac launch; RED-VERIFIED by re-
                                # injecting the bare `import carb.app`:
                                # all three fail with the author's
                                # verbatim UnboundLocalError) + the
                                # compiler-mechanism pin on co_varnames;
                                # test_x1_window.py 1->3: the
                                # falsification contrast pinned as
                                # before, PLUS the band pinned (all
                                # six win{} goals, the win235 anchor
                                # re-digesting 3723de5d…, the
                                # half-open seat replay + the 245.0
                                # refusal vs the 245.0 work_start,
                                # c2's mid-drive landing at low
                                # ends), PLUS the revocation pinned
                                # (baseline preserved, the ONE
                                # revoke row AT 235.0 citing the
                                # TASK, no refusal + work_start 251
                                # once released, c2's TASK landing
                                # ONLY in the revoke cell, goal
                                # pair None/340, w340+revoke INERT
                                # at aea8db40…, and check.py's FIVE
                                # gates RUN on the live revoke dump)
                                # )
```

the five new tests read the REAL pinned dirs (from offline_batch.
json): the centralized HUD == issuer c2@20.0 / m000020 delivered
20.7 / YES 21.4 / shove 133.0 / goal 180.0 / "radio dead: rover_a
since t=75.0"; the adaptive HUD == three chains {uav@92, uav@132,
c2@240}, the rover_a chain TIMED OUT with ANSWER never back, the
re-seat's TASK delivered only AFTER the shove (245.7 > 245.0),
goal 290.0, map_at(20)=uav/map_at(240)=c2.

## the isaac track (NOT blocking anything — levels stay SEPARATE)

(1) pytest + layer self-checks: always CPU, never needs isaac.
(2) isaac PLAYBACK + validation, TWO execution modes, both
model-free, author-run in strata-down windows: HEADLESS BATCH
(./isaac/offline_batch.sh -> isaac/batch_check.py latest — the
ONLY path to GPU evidence; the FIRST batch ran 2026-11-22/23 and
its audit FAILED 4/4 (law cubes stood off-map — reversed op
order, entry 19, fixed + guarded by --law-check); THE RE-RENDER ON
THE FIXED LAW RAN (out/isaac_batch_20261123_193341, 22/22 frames
per arm) and its FIRST audit still failed 0/4 — the SECOND cause
was the AUDITOR itself (whole-frame chroma counting the map's
unhidden rust rocks ~510 px off the principal point where the
marker projects; entry 21 measured it out and fixed the audit's
POSITION law); NOW batch_check latest = BATCH_CHECK OK, 88/88
pixel agreement, zero verdict flips — the occlusion claims are
PAID FOR in pixels, for the LAW's solids (rubble caveat stands);
AND STAGE A IS OPENED + CPU-GREEN (entry 22, 2026-11-23 —
isaac/isaac_observations.py, the audit's SIBLING DIRECTION:
pixels -> five honest verdicts derived WITHOUT the claim in
scope, every observation associated (agent/site/t/pose/
frame+sha256/bbox), then compared with the recorded saw/
confirmed/REPORT rows — ISAAC_DETECTIONS_OK 22/22 in EVERY arm,
88/88 AGREE, first positive == sim saw for both camera agents,
every sim flip inside the pixel bracket, timing gaps NAMED by
their laws; REPORT-shaped seam candidates unrouted, NEVER fed
(stage B's shape); writes only isaac/{observations,
observation_compare,observation_candidates}.jsonl, six ledgers
byte-frozen, pinned digests cannot move; scope baked into every
output: TARGET-PLACED marker visibility, NOT object detection or
independent discovery; the gate ISAAC_DETECTIONS_CHECK_OK 17
carries the three forgery classes; the live-GPU M-card/recording
CHECKLIST window RAN (2026-11-23, the author: mission reached
the goal, screenshots generated) and REPORTED its defects — no
playable video, tiny text, a dark inspected POV; entry 23 (2026-
11-24) measured all four out and fixed them, BUILT the missing
encode step and EXECUTED it on that session's real 331-frame
recording (6.6 MB H.264 + 331-row frame->sim-time sidecar +
chapters); the ONE thing still owed to CLOSE the viewer track is
ONE more checklist window ending with python3 -I isaac/
encode_video.py <rec_dir> + the package COUNTING + HASHING the
video — exact commands in RUN.md, UNVERIFIED until the author
runs it; with that, stage A's viewer side is DONE and the next
isaac move is STAGE B (brains consume the seam candidates))
and VISUAL (./isaac/
visual.sh out/<prepped-dir> — watch/scrub/inspect/record; makes
NO claims; its HUD shouts PLAYBACK; RAN TWICE 2026-11-22: both
runs booted, law swap 778/0 — boot + swap MECHANICS proven on the
box, but entry 19 found the swapped cubes STOOD OFF-MAP, so the
windows proved watching, never physics;
run 1 died on UI API drift (entry 9), run 2 booted clean and died
~10 s in on the LIFECYCLE bug — the update call returns None and
the loop tested it (entry 10); NOW the loop is statement-only on
is_running, the window STAYS OPEN at the end, dt is clamped, and
the console prints ETA/heartbeat/PLAYBACK_ENDED/SESSION_ENDED
(COMPLETE vs NOT COMPLETE) — and the author's LATEST run CONFIRMED
that fix end to end: heartbeats rode, the clock reached t=400, the
window STAYED OPEN; since then --stream (entry 11) WebRTC-serves
that SAME picture for SSH sessions — an ENABLE of the livestream
stack this 6.2 wheel ships (the ext owns the framebuffer capture,
so HUD + cams ride for free; the webrtc ext injects client keys as
real keyboard events, so the SAME controls answer both sides;
starts PAUSED until the Streaming Client connects — and the author's
client DID connect: the wire works); the stream session then exposed
the VIEW (entry 12, fixed + pinned same day): eye cams sat inside
their own body spheres (black), the overhead framed the stage bounds
not the action, agents were same-colored and the crash site small —
now own_vis, action-box fit, F-follow, colors/cones/rings, green
beacons, amber pile + [edit] callouts (all window paint, physics
untouched); then the SECOND stream session CRASHED before connect
on our OWN heading-cone ctor (entry 13 — fixed the same seam:
cone_orient + the EXECUTING gate --gfx-check; the retry now
preflights with it, physics and digests never touched); the RE-LOOK
HAPPENED (entry 15, THIRD stream session): client connected, cams
switched, the mission played THROUGH TO COMPLETION — remote
viewing is REAL. Its two log lines, both evidence-first: Q's
AttributeError (no quit() in this build — now the supported
post_quit + --ui-check pins the shutdown law up front, 16->20;
the lesson: the 9/10/13 guard series covered NAMES, RETURNS and
OUR calls — the shutdown path was the remaining hole, found only
by a session), and NVST_R_BUSY (NVIDIA's own changelog downgraded
it to disconnect-spam; one client at a time; DOCUMENTED, stack
untouched). still owed live: the overlay + recorder exercised in
front of a human — and entry 20's M research card + AUTOMATIC
event screenshots (CPU-guarded, --ui-check already proves the M
key name exists in the installed enum; no session has SEEN them
yet) ride that same next window. (3) INTERACTIVE isaac
experiments (isaac feeds observations, the agents decide): NOT
BUILT, and no frame, window or recording sells it — but as of
entry 15 it is DESIGNED on paper (DESIGN §12.6): ONE isaac-side
seam feeding the SAME REPORT/HELLO shapes through the comms net
(audit/observe/digest keep working untouched), the is_running
loop becomes the brain clock, stage A = isaac-in-the-loop REPLAY
(detections only, no brain acts — the sensor seam validated while
the model stays off, honoring the never-concurrently constraint).
ENTRY 19 ADDED THE HARD PRECONDITION (2026-11-23): the first-ever
audit of the pinned offline frames FAILED every pre-shove
occlusion control in all four arms — the trap-4 swap's law cubes
stood off-map (reversed op order; fixed + guarded by --law-check).
stage A's comparison baseline IS those law solids, so stage A
opens ONLY the session batch_check reports 4/4 pixel audits GREEN
on the FIXED renderer (one author command: ./isaac/offline_batch.sh
with Strata down, then batch_check on the CPU). ENTRY 21 MET THE
GATE the same day: the fixed-law re-render RAN (out/
isaac_batch_20261123_193341), the second round's 0/4 was measured
out as the auditor's POSITION law (not physics — bounds 778/778,
rays slab-hit, grey solids at the projection center), and after
the audit fix batch_check reports 4/4 PIXEL_AUDIT_OK, 88/88 agree,
BATCH_CHECK OK. stage A is PERMITTED; opening it — and building
the §12.6 seam — is the author's call. the three
launchers the author owns — run.sh, offline_batch.sh, visual.sh —
are the ONLY places the EULA is set; isaac is NEVER launched from
chat.

## standing constraints (do not relearn the hard way)

- Strata stays UNTOUCHED by the assistant (~15.2/16.3 GB VRAM);
  the assistant works CPU/API only; isaac launches are AUTHOR-run
  only, strata-down, NEVER from chat.
- never set/accept the EULA outside the THREE author-side
  launchers: isaac/run.sh, isaac/offline_batch.sh, isaac/
  visual.sh.
- GPU-evidence law (entry 7) unchanged by entry 8: the pinned
  batch is the ONLY way this repo asks for isaac GPU TIME for
  evidence; visual mode takes a GPU WINDOW for watching, renders
  NO evidence frames, and its recordings are review artifacts
  (meta.json names the digest; no research claim rides them).
- ONE stage law: anything that builds an isaac stage IMPORTS
  render_playback.law_world/law_visible + look_at_orient +
  preview_material (test-pinned) — never re-fake the trap-4 swap,
  the session-stage law, or the material law.
- INSTALLED-API law (entry 9, 2026-11-22): what an author-run venv
  file may CALL is pinned CPU-side TWO ways — the module's own
  self-check (pin literals SPLIT — a check that spells its own
  forbidden token is no check) and isaac/visual_playback.py
  --ui-check reading the VENV's shipped declarations before any GPU
  cycle. omni.ui Label.text is a PROPERTY (no model path); the
  keyboard law is get_default_app_window().get_keyboard() +
  carb.input.acquire_input_interface().subscribe_to_keyboard_events
  (kinds KEY_PRESS/KEY_REPEAT/KEY_RELEASE). main() owns the ONE
  close call on EVERY path: a crash prints, exits 1, releases the
  GPU, and a partial recording's meta says clean_exit:false.
  ACCEPTED noise with an evidence verdict: the asset_converter/
  asset_importer startup errors (this wheel's bundled libassimp
  wants libxml2.so.2; wheel+system ship libxml2.so.16) are on NO
  playback path — already in the pinned batch logs with all gates
  green — and system libraries stay untouched absent an author
  decision. ENTRY 13 EXTENDS this law: text guards were GREEN
  while OUR OWN call died — these pxr bindings have NO Gf.Quatf
  axis-angle ctor, and --ui-check/--stream-check cannot see that
  because they READ declarations. --gfx-check is the third guard
  and it CONSTRUCTS: it EXECUTES the installed bindings on an
  in-memory Usd stage (venv python, no Kit/GPU/isaac, strata up) —
  run it before any visual/stream session. Facts this build
  etched: Gf.Rotation(axis, DEGREES) — the yaw stream is degrees,
  no radians anywhere; its operator* applies the LEFT rotation
  first to a vector; GetQuaternion() returns the DOUBLE quat the
  orient op REJECTS (convert via Quatf(real, Vec3f(imag)));
  MakeVisible RESETS visibility to 'inherited', not 'visible';
  ONE heading law — cone_orient(p[3], Gf) — rides the same yaw
  stream the eye cams use.
- PLAYBACK LIFECYCLE law (entry 10, same day): the app-update call
  is a STATEMENT — this build's returns None, and a truthiness test
  on it silently killed the loop on the FIRST frame; the loop lives
  on is_running() alone; the ONLY quit path is Q/Esc; the window
  STAYS OPEN at the final frame until the HUMAN quits (a playback
  viewer, not a script that quits when the timeline ends); one
  frame's real dt is CLAMPED (0.5 s x speed) — unrendered wall time
  never buys playback time, and the first-frame warmup freeze is
  the reason; and the console must ANSWER, not shrug: ETA up
  front, a t=NN/400 heartbeat while playing, PLAYBACK_ENDED with
  wall time, SESSION_ENDED naming the reason + COMPLETE/NOT
  COMPLETE; an unrequested early end exits 1.
- ONE yaw law (manifest._yaw_stream), ONE mission-state law
  (isaac/replay_law) — overlay, console and recording captions all
  print the same hud_lines text; a HUD fact with no ledger row
  behind it says NONE.
- determinism religion: digests s1 f9c1cde0… / s2 056dce25… /
  s4 8d73528fa79d… / x1 2d091e69…+87173d8e…+cf50e659…; six
  ledgers; zero RNG; PYTHONHASHSEED-tested.
- RUN.md is the copy-paste menu — edit it in the SAME commit
  whenever how-to-run changes. NEXT_SESSION.md is the journal:
  APPEND-ONLY, newest first. tests/ tools/ isaac/ stay separate
  folders. no zones/areas. every top-level md is ALL CAPS.
- commits end `Co-Authored-By: Claude Code <noreply@anthropic.com>`;
  PR bodies end the 🤖 line. KNOWN-GOOD checkpoint = tag
  `checkpoint-2026-11-04`.
- Bash cwd resets to /home/michael/projects/direction-2-agent-sim
  every call — absolute paths.
- the isaac track is NEVER a blocking dependency; no research
  claim without a run that printed it; s1/s2/s4/x1's measured
  chains are preserved data.
- authority NEVER reads comms state (structural); a decision site
  asks ctx.holds BEFORE it acts; capability NEVER answers
  authority; an enabled_by cite may ONLY name msgs that LANDED on
  the decider — the same audit law the HUD's chain-binding rides.
- `:stale` rows only behind stale_task_ok_s with stale_s riding
  the TASK; task_retry:/task_timed_out: rows only behind the
  tasker's answer_timeout_s (gate-scored, forged timeout =
  tamper catch #10); with NO knob an unanswered TASK pends
  forever — pinned, never hidden.
- PINNED, not fixed: comms.py's mid-collision quirk (a HELLO
  right after a point-send REUSES that mid) sits inside EVERY
  shipped digest; fixing means re-baselining all — never silent.

## next queue (the realigned order — design one module BEFORE coding it)

THE FOUNDATION IS CLOSED (entry 20, 2026-11-23): the viewer shows
one agent's whole recorded state (M), fires its own event
screenshots while recording, and every run carries its package
(index + summary + hashes + compare) with charts built from the
same rows — DESIGN §12.8 is now the stage-by-stage roadmap. AND
THE VISIBILITY VALIDATION IS CLOSED THE SAME DAY (entry 21): the
pinned re-render RAN on the FIXED law and batch_check latest now
says BATCH_CHECK OK — 88/88 pixel agreement, zero verdict flips —
so item 5's FIRST half is DONE and the §12.6 stage-A readiness
gate is SATISFIED (opening stage A + building the §12.6 seam =
the author's decision, next up in §12.8 stage 1). The queue below
is otherwise UNCHANGED.

1. x1's OTHER half — the PARAMETER SWEEP: FULLY LANDED 2026-11-23
   (entry 14 the comms grid, entry 15 the THREE AXES — comms
   interval / fix freshness / ANSWER timeout — + §10's three
   charts): 30 instrumented cells, pinned-digest backstop, every
   axis goal pinned in tests/test_x1_sweep.py so nothing drifts
   silently. The measured answers: the ranking does NOT invert
   (centralized stays t=180 on every fault condition); the
   centralized digest is INERT to the tasker's knobs (it tasks on
   its OWN fix — the strongest separation of authority-cost from
   comms-cost the sweep can state); the ANSWER timeout is the low
   tiers' LITERAL patience (270/290/330 with medlat ≈ timeout +
   1.4); age15 SKIPS the doomed task (250 — stricter freshness
   faster, reported as found); and adaptive's ONE honest NEVER
   (timeout40) is a GRANT-WINDOW COLLISION — a slow handover
   crossing an authority handoff invalidates itself. THAT
   falsification RAN 2026-11-23 (entry 16, one leaf of scenario
   DATA — the window END 235->340 — in tools/x1_window_falsify.py):
   CONFIRMED as TIMING, not wisdom. NEVER -> 330; the t=245 row
   inverts (refused_work_ok/issuer-unseated -> work_start/issuer
   seated); and the variant's six ledgers are BYTE-IDENTICAL to
   delegated's timeout40 cell — remove the boundary from the
   decisive span and the two maps trace the SAME run. The patience
   knob STAGED it; the HANDOVER BOUNDARY is the CAUSE. The law is
   NOT made safe (w340 outpaced the boundary by drive-time luck),
   and the terminal lock COMPOUNDS refusal + c2's self-ban (its
   rescue TASKs never land) + the absence of any REVOKE. THE TWO
   QUEUED PROBES RAN THE SAME DAY (entry 17): (i) THE WINDOW-END
   BAND {200,220,235,244,245,260} (scenario DATA, compound axis
   "timeout40+win<v>", each cell REPLAYS the half-open seat at
   244.999/245.0 from its OWN map; out/x1_window_band_20261123_
   145132, BAND_PIN + tests pin it): the flip is TWOFOLD — low
   ends <=220 SUCCESS 330 via a lawful ISSUER SWAP (c2 seated AND
   in radio reach, its TASK lands mid-drive), high end 260
   SUCCESS via NO handover in flight (uav seated AT the joule),
   and the shipped 235 sits in the ONE band where NEITHER rescue
   reaches (the hand parks ~244.5 INSIDE the pile's radio shadow
   before c2's 250 grid act). The HALF-OPEN definition VERIFIED
   at the joule (seat uav@244.999 -> GONE@245.0, refusal AT 245.0;
   a CLOSED-window reading would have called 245 a success;
   win244 ≡ win245 byte-identical). (ii) THE REVOCATION PROTOTYPE
   — the smallest law §12.7's "smaller sibling" allowed: fleet
   knob revoke_on_unseat (DEFAULT OFF), the agent RE-RUNS THE SAME
   ctx.holds seam at its OWN act and RELEASES an accepted-not-
   started task whose issuer the current map unsealed (revoke_task
   row citing the delivered TASK; its own note names issuer +
   reason; LOCAL detection, no remote revoke assumed; never
   aborts a RUNNING push; re-seats nobody) — check.py REQUIRES
   the knob behind every revoke row (11th tamper catch). MEASURED
   (out/x1_window_revoke_20261123_145142, REVOKE_PIN + tests pin
   it): release AT 235.0 exactly; the wheels stop OUTSIDE the
   shadow; c2's next grid TASK LANDS for the first time (240 ->
   240.7, accept 241, work 251-291): NEVER -> goal 340, TEN SECONDS
   behind w340's 330, authority moved by NOBODY; INERT where
   nothing breaks (w340+revoke ≡ aea8db40…, zero revoke rows).
   THE STUCK CONDITION WAS ITSELF THE RADIO BLOCKER — the honest
   answer to the author's "don't expect success" prior, reported
   as found. SO THE §12.7 CHOICE IS NOW MEASURED-INFORMED:
   (a)+REVOKE PROTOTYPED and pinned (and for scenario-DECLARED
   windows NO executor-side handoff is NEEDED — the agent detects
   locally through the same seam); explicit handoff stays LAST
   (it mutates the issuer; every gate scores that from day one;
   it becomes MANDATORY only if authority changes as a REMOTE
   runtime fact the declared map cannot express — not asked by
   this scenario); issue-time STILL UNPROBED (the two-issuer
   double-tasking probe, or its toothlessness goes unmeasured).
   NEXT if this seam gets more probes (all cheap, scenario DATA
   or the existing knob): the RELEASE x BAND cell — revoke with
   the window ending 244/245, when the hand is ALREADY parked AT
   the site inside the shadow: does the release still reopen the
   rescue, or does the radio half of the band stand? THEN the
   author's CHOICE on §12.7, if any rule gets SHIPPED.
2. s3 uplink_cut — s3's OWN mechanisms: mesh `vote`, `auto`,
   comms-loss HOLD on a cut (two candidate sites, decoy scoring).
   the authority map, fault injection and the timeout law RUN;
   what s3 still needs is s3.
3. s4's OWN follow-ups: the hello_s/R SWEEP, and the gap/
   enter_gap variant (enter_gap still has no code).
4. the delegation LOOSE ENDS when a run needs them: battery-aware
   judging, should-clear as a decision class, rover→rover lateral
   proposals. un-mark each in the commit that implements it.
5. the author's isaac windows, in order: the pinned offline
   batch (`./isaac/offline_batch.sh`, then `isaac/batch_check.py
   latest`) is DONE and GREEN 2026-11-23 (out/
   isaac_batch_20261123_193341: 4/4 arms, 88/88 agree, BATCH_CHECK
   OK, entry 21; an optional CONFIRMATION rerender of one arm is
   `./isaac/offline_batch.sh --only x1_delegated`, strata down —
   the frames did NOT need re-rendering for the detector fix), and
   §12.6 STAGE A ITSELF IS RUN and CPU-GREEN (entry 22, same day —
   `python3 -I isaac/isaac_observations.py out/<arm>` over the
   SAME pinned frames: 88/88 pixel-derived observations AGREE with
   the recorded saw/REPORT claims, five evidence verdicts,
   REPORT-shaped unrouted CANDIDATE rows byte-lawful to the comms
   schema; NO new render was needed — the detector law re-scores
   existing PNGs). THE STAGE-A CHECKLIST WINDOW RAN (2026-11-23,
   the author's own session: the mission REACHED the goal,
   screenshots were generated, a 331-frame recording exists — and
   the session REPORTED its defects: no playable video, tiny
   illegible text, a dark inspected POV). ENTRY 23 (2026-11-24)
   measured every defect out and fixed it (the ENCODER built +
   EXECUTED on that real recording: 6.6 MB H.264 + 331-row frame->
   sim-time sidecar + chapters; TrueType captions; sectioned leg-
   ible card; event shots from the event agent's own cam; the
   darkness ANSWERED as the map's own lighting — valid perspective,
   evidence UNTOUCHED). what the isaac track now OWES is ONE final
   live-GPU window: the visual PROVING RUN that doubles as the
   CLOSED STAGE-A CHECKLIST
   (`./isaac/visual.sh out/x1_adaptive_base_20261122_134046
   --speed 40 --stream`) — geometry and the clean boot are ALREADY
   proven (runs 1+2: swap 778/0, no API errors); what the window
   must show: the SECTIONED M research card readable live over
   the feed at --hud-font 17 (every field incl. the processing
   UNKNOWN row), the burned caption now a wrapped DejaVu-Bold band
   (no tiny bitmap text), V clean-camera + M bringing
   the card back, TAB focus, C cams, SPACE pause with the burned
   caption's sim-time t vs the live HUD t (the sidecar rows, NOT
   wall-clock, are the time law — the author's rule), , . [ ]
   scrub, then R recording THROUGH goal t=290 — the event shots
   now ONE per instant from the event agent's OWN eye cam (the
   discovery shot SHOWS the discovery) — optional --present-light
   4000 replay of one stretch to SEE raw vs presentation side by
   side (meta names which lighting rode); then CPU-side, strata
   back UP: `python3 -I isaac/encode_video.py <rec_dir>` — the
   video.mp4 + video_sidecar.jsonl + chapters MUST exist — and
   the package must COUNT + HASH the video; the older proving-run beats still
   stand (ETA line, t-heartbeats every 10 sim s, PLAYBACK_ENDED
   then the window STILL OPEN with pause/resume/cams/stepping/
   seek/recorder AT the end, SESSION_ENDED naming your exit).
   BEFORE burning the window, the CPU guards (all with
   strata UP): `python3 isaac/visual_playback.py --ui-check`,
   `python3 -I isaac/visual_playback.py --stream-check`,
   `$V/bin/python isaac/visual_playback.py --gfx-check` (VENV
   python — the view's transforms EXECUTED against the installed
   bindings, entry 13, and entry 23's DomeLight too; the session
   that skipped it died on exactly
   that), `python3 isaac/visual_playback.py --self-check` and
   `python3 -I isaac/encode_video.py --self-check`. only THEN does any isaac
   pixel claim count LIVE, and Stage B (a brain acting on the
   Isaac-derived observations) and multi-cam/level-3 ideas wait
   their turn. never the other way around. AND BY THE AUTHOR'S LAW
   THIS IS THE LAST VIEWER BUILD: after this window the
   visualization track is CLOSED; the next isaac move is STAGE B.

## the next command to give you

per the author's law of 2026-11-24 ("stop developing the viewer,
move into Stage B closed-loop autonomy") the next build is STAGE
B — and per the §12.8 gate-before-experiment rule it OPENS with
the ONE final viewer window stage B itself gates on. So the
command is two parts, in order:

```
run the final stage-A checklist window (RUN.md, strata down, CPU
guards first), then go ahead with §12.6 STAGE B — the brains
consume the pixel-derived isaac observations through the ONE
existing comms seam (seeded + stamped live runs, NEVER
rebaselined)
```

(or `run the release x band probe` — the ONE cheap cell queue 1
still owes this seam: the revoke knob ON with the window ending
244/245, when the hand is ALREADY parked AT the site inside the
pile's radio shadow — does the release still reopen the rescue,
or does the radio half of the band stand? (scenario DATA + the
existing knob, 2 cells; the band and revocation themselves RAN
2026-11-23, entry 17, pinned). THEN the DESIGN §12.7 handoff
CHOICE is the author's, now measured-informed — (a)+REVOKE
prototyped, issue-time unprobed (needs the two-issuer double-
tasking probe), explicit handoff last); and whenever the GPU
window comes: the STAGE-A window ALREADY RAN (2026-11-23) and
entry 23 fixed + EXECUTED everything it reported — the ENCODER
turned that session's real 331-frame recording into a playable
H.264 video with the frame->sim-time sidecar — so what is OWED
now is ONE final checklist window, and it is STAGE B's GATE:
CPU guards first (strata UP: --ui-check, --stream-check, the
VENV --gfx-check, both --self-checks incl. encode_video), then
`./isaac/visual.sh out/x1_adaptive_base_20261122_134046 --speed 40
--stream` (the sectioned readable M card, the readable wrapped
caption, the pause/scrub sim-time law, event shots from each
event agent's own cam, R recording through t=290), then CPU-side
`python3 -I isaac/encode_video.py <rec_dir>` (video.mp4 +
video_sidecar.jsonl + chapters MUST exist) and
`python3 -I tools/experiment_package.py out/<dir>` must COUNT +
HASH the video — RUN.md names the exact set. With that window the
VIEWER TRACK IS CLOSED — the visualization track does not reopen
(author's law, 2026-11-24: "our priority is the PhD research, not
endlessly polishing the visualization"). `./isaac/offline_batch.sh`
then `python3 -I isaac/batch_check.py
latest` stay there for any future re-render (GREEN end to end
since entry 21). THE NEXT ISAAC BUILD IS STAGE B — the author's
stated next move — a brain
acting on the pixel-derived observations through the ONE existing
comms seam (the CANDIDATE rows in isaac/observation_candidates.
jsonl are already REPORT-shaped and byte-lawful, but UNROUTED and
NEVER fed — entry 22's scope line; stage B's own gate: seeded,
stamped live runs, NEVER rebaselined) — and it waits on that one
final gate window, per the §12.8 gate-before-experiment rule:
never measure on a stage you have not proven. none of the
remaining isaac items blocks the non-isaac queue (s3, s4's
follow-ups, the loose ends).)
