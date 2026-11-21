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
world 17, comms 11, rollout 15, capability 11, agent 36, uav 44,
c2 20, authority 26, run_mission 42), check.py passes its own
(CHECK_CHECK_OK, 11 checks: clean s1 + clean s2 + 9 tamper catches),
`isaac/` now bridges out dirs to Isaac — `isaac/manifest.py` (claims
-> evidence-frame CAPTURES + the 778 occluder boxes with their real
obs_names) and `isaac/pixel_audit.py` (pixels vs ledger, independent
law mirror) are CPU gates already run against the REAL s1/s2 out dirs
(s2: 22 captures); `isaac/render_playback.py` + `isaac/run.sh` are
AUTHOR-run machinery and HAVE RUN — four strata-down sessions on
2026-11-20, four renderer traps fixed — but the 22 frames now on
disk predate the LAST fix (the 1:1 occluder swap), and the audit on
them is PIXEL_AUDIT_FAILED (10 of 22): all 10 window captures pass,
the 10 pre-shove controls show the map's own rocks where the law
demands blindness. one more strata-down run is owed before the
render is trusted — and per the 2026-11-20 realignment this is a
VALIDATION track, NOT a research blocker (DESIGN §12.4),
and the 143-test pytest battery is green, all CPU-only. s1 on the REAL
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
branch is UNREACHABLE on them. what is STILL
planned (the 2026-11-20 realignment — DESIGN §12, SCENARIOS.md x1):
the x1 arms SWEEP + scoreboard (the three named arms EXECUTE now;
no experiment has RUN one end-to-end yet), s3's own mechanisms
(`--variant vote` etc. still refuse at load: their owners are not
even tiers, and the mesh-vote/auto/comms-HOLD machinery is s3's
work), the delegation LOOSE ENDS (no ANSWER timeout — a lost
answer leaves the delegate pending, pinned not retried on a
timer; judge never looks at battery headroom), s3/s5, s4's own
hello_s/R parameter SWEEP + gap/enter_gap variant (the discovery
LAW RUNS on the real map — the SWEEP never has), the
enter_gap law
(only push_debris is shipped), the sweep and charts, and the isaac
render's FINAL verification (trap-4's fix is committed but NOT yet
re-rendered; video only after the frames prove the law) — each gets
un-marked as-stated, in the commit that makes it work. the isaac
pixel audit is NOT a blocking dependency for the research track.

## the layer self-checks (REAL — run after ANY change)

```bash
python3 -I src/world.py      # WORLD_CHECK_OK (17 items): grid 201x201, 778 AABBs, slab LOS
                             # (incl. axis-aligned regression), terrain occlusion,
                             # resolve algebra ~440 m at res_x 1920
python3 -I src/comms.py      # COMMS_CHECK_OK (11 items): latency never bypassed, delivered
                             # exactly once, range/hold caps, uplink_cut,
                             # store-and-forward, one-shot beacons, fix_age truth,
                             # double run byte-identical
python3 -I src/rollout.py    # ROLLOUT_CHECK_OK (15 items): double-run digest identical over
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
python3 -I src/agent.py      # AGENT_CHECK_OK (36 items): tier-3 rover — sees only what its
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
                             # the CAP-AWARE TASK half: a capped TASK is JUDGED at
                             # arrival — YES: an accept_task row citing the DELIVERED
                             # TASK (the rover ACCEPTED, not ordered blindly) and the
                             # normal comply chain runs; NO: a reject_task row naming
                             # WHY (no_cap / unarmed / busy) and zero work; accepting
                             # and being-permitted stay SEPARATE: one trace can hold
                             # accept_task AND refused_work_ok and nothing shoves;
                             # double-run digest
python3 -I src/uav.py        # UAV_CHECK_OK (44 items): mini-hierarchy alive — order->task->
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
python3 -I src/c2.py         # C2_CHECK_OK (20 items): exactly ONE order ever leaves tier 1;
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
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (42 items): loads the REAL s1 AND s2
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
python3 -I src/check.py $(ls -td out/*/ | head -1)   # REAL: score the newest run's
                             # five gates from its own trace (six ledgers; CONFIRM_LAW
                             # pairs each edit with its work_done decision and REPLAYS
                             # edits before re-detecting confirm windows); exit 1 if any
                             # gate fails
# PLANNED, not implemented:
python3 src/run_mission.py --scenario s3_uplink_cut --variant vote   # refuses AT LOAD,
                             # honestly: "vote" is not even a tier in authority.py, and
                             # the mesh-vote/auto/comms-HOLD machinery s3's variants
                             # need is s3's own work to build — the three NAMED
                             # policies all RUN now (centralized included; its stall
                             # on shipped radios is measured, see the gate)
python3 tools/sweep.py --scenario s3_uplink_cut        # all variants, one seed -> scoreboard rows
python3 tools/sweep.py --scenario x1_search_delegate   # the three policy arms (SCENARIOS.md x1) -> the seven-metric scoreboard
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
```

## the gates (all CPU, deterministic, re-run after ANY change)

```bash
python3 -I -m pytest tests/ -q      # REAL (143 tests): world LOS/camera law,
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
                                    # EULA stays in run.sh, nowhere else).
python3 -I isaac/manifest.py        # REAL: gate — ISAAC_MANIFEST_CHECK_OK (13 items):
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
python3 -I isaac/pixel_audit.py     # REAL: gate — PIXEL_AUDIT_CHECK_OK (7 items): the
                                    # total verdict matrix — blob/resolvable ok, tiny
                                    # blob/resolvable FAIL, blank/control ok, blob on a
                                    # control FAIL (that is the geometry-lying catch),
                                    # missing frame FAIL, the blob measurer, the px law.
python3 -I src/check.py             # REAL: no args = CHECK_CHECK_OK (11 checks:
                                    # clean s1 + clean s2 scored from their own
                                    # dumps + 9 tamper catches — incl. a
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
                                    # needs its `:stale` row); exit 1
                                    # if any fails. Re-runs the
                                    # saved scenario, REPLAYS its world_edits,
                                    # re-detects the confirms by geometry on
                                    # the OPENED world, re-derives every Wh.
```

## the charts (planned — offline, PIL only; no matplotlib on this box)

```bash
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
                             # (emissive red, largest component, bbox).
                             # every claim must agree with the pixels. the
                             # controls are the payoff: s2 claims the pile
                             # hides crash_w from every angle before the
                             # shove — if a control frame shows the blob,
                             # the GEOMETRY lied. PIXEL_AUDIT_OK / exit 1.
# the render itself — AUTHOR-run in a strata-down window, NEVER from
# chat; the EULA acceptance lives in isaac/run.sh, the human's own file:
tmux kill-session -t strata
./isaac/run.sh $(ls -td out/*/ | head -1)  # renders ONLY the manifest's captures,
                             # into isaac/frames/ (isaac/render_playback.py,
                             # isaaclab venv)
tmux new -s strata -d ~/Strata/run-iq3_s.sh
python3 -I isaac/pixel_audit.py $(ls -td out/*/ | head -1)  # ...then THIS must go green
```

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
prim and stands the law cube in its AABB. trap 4 is COMMITTED BUT
NOT YET RE-RENDERED: the frames on disk (mtime 2026-11-20 11:26) are
pre-trap-4, and the audit on them is PIXEL_AUDIT_FAILED (10 of 22):
every window capture PASSES (blob 145-146 px rover / 47-48 uav vs
pred 57.89 / 14.4 px) and the 10 pre-shove controls FAIL with 5-131
px blobs that are the map's own rocks — the audit refusing the
GEOMETRY, correctly. the audit is RIGHT and the frames are OLD; the
next strata-down author run is the day the render gets trusted. per
the 2026-11-20 realignment the research track does NOT block on it.
Video stays PLANNED: the capture list is the contract; a clip writer
is a later consumer of the same manifest.

## keep this menu honest

if a command in this file fails and is NOT marked PLANNED, that's a
bug in the repo, not a typo here.
