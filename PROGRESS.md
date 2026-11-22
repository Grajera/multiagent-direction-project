# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-22, closing the x1 session — the FIRST RESEARCH
COMPARISON, DESIGN §12.5 entry 6: the same mission run under
centralized / delegated / adaptive authority on ONE real map with
real faults, and the scoreboard PRINTED the seven metrics off the
dumps. The last missing leg landed with it: the ANSWER timeout
(`answer_timeout_s` — one retry, then timed_out + ban + same-step
re-pick, ONE law at BOTH tasking tiers). one commit: `src/c2.py`
(timeout law mirrored + gate arm 10, 20->23) `src/uav.py`
(timeout law + knob) `src/check.py` (timeout rows scored behind
the knob + 10th tamper catch, self-check 11->12) +
`scenarios/x1_{centralized,delegated,adaptive}.yaml` NEW +
`tests/test_x1.py` NEW (+6 tests) + `tools/x1_probe.py` +
`tools/x1_scoreboard.py` NEW + the six docs. isaac/ and the physics
laws untouched.

## the one-line state

THE PROJECT HAS ITS FIRST MEASURED COMPARISON, and the hypothesis
got HALF killed: on this stage **centralized WON by 110 s**
(completion t=180 vs 290/290; first command 20 vs 92/92) — on ONE
leg, c2's direct HELLO fix on rover_b (487.8 m, LOS clear), while
the [c2,uav] uplink cut [10,90) starved the low tiers' ORDER 80 s.
The delegated/adaptive arms first task the NEAREST hand, rover_a,
on a fix that was CURRENT when chosen — its radio has been dead
since t=75 and the tasker cannot know that (its only belief is the
HELLO fix): comms-blindness, not capability. The ANSWER-timeout law
is the ONLY rescue (retry 112 / timed_out 132 / ban + same-step
re-pick onto rover_b); the knob-stripped twin pends forever, goal
None — pinned as a stall. adaptive did NOT win: its declared
window [10,235) re-ran the delegated chain, and the designed
re-seat collision was ABSORBED BY THE MAP (the occluder that hid
the marker hid the rover's radio too — c2's t=240 TASK delivers
245.6 after the shove, zero extra work). digests 2d091e6918e2… /
87173d8e68a8… / cf50e65936ef… — double-run whole-dir BYTE-
IDENTICAL, pairwise distinct, every out dir ALL GATES OK. s1
f9c1cde0… / s2 056dce25… / s4 8d73528fa79d… UNTOUCHED — no shipped
fleet sets the new knob, every new branch unreachable there. what
x1 still lacks: the PARAMETER SWEEP (each arm ran ONCE at ONE
setting — a data point, not a curve) and the charts.

## HEAD

this commit (x1) sits on `aaaa6b8` (s4 discovery response, entry 5),
`d3c1088` (capability selection, step 3), `1acc702` (brains execute
the map, step 2), `bdf2f43` (authority.py, step 1), `a74bc65` (the
realignment, docs only), `0b13cb3` (isaac trap 4, the occluder 1:1
swap), `f4f60b0`, `c84f1d4`, `ef798ce`, `ec2a198`. KNOWN-GOOD tag
`checkpoint-2026-11-04` still untouched.

## what x1 is (one paragraph — the arms differ ONLY in where the
map seats the decisions)

the user's x1 directive: "run the same mission under centralized,
delegated, and adaptive authority policies and measure how each
performs … I don't want a scenario that simply scripts the expected
result. The authority policies and communication conditions should
produce the differences naturally." THREE yamls, BYTE-IDENTICAL
bodies except the `authority:` block (pinned on the parsed dicts by
test_x1.py): s2's real map, crash_w unchanged (`task_cap:
push_debris`, pile occludes every spawn's sensor line — no pre-
shove lock, mission cannot end early); rover_a moved to (90,235) —
nearest shovel, in the UAV's ring, c2-INVISIBLE; rover_b keeps s2's
spot with r_m 550 — the ONE rover c2 hears DIRECTLY. FAULTS, the
first injected in a real scenario beyond s4's cut, IDENTICAL in all
arms: uplink_cut [c2,uav] [10,90) + node_down rover_a @75
(permanent). The 2026-11-20 arm sketches simplified honestly: all
arms keep s2's ROE rungs (comms-triggered holds stay s3); adaptive
= base centralized + ONE scenario-declared time window [10,235) —
comms never grants, authority.py law. The NEW leg: `answer_timeout_s`
on the tasker's fleet spec — first expiry re-sends the IDENTICAL
payload (fresh mid, delegates re-key) + a task_retry row citing the
HELLO fix the dispatch rode; second expiry rows task_timed_out,
BANs the hand, rule 4 re-picks the SAME step; unset knob = the
branch unreachable. `tools/x1_probe.py` searched the geometry
against the real cache at the link law's OWN points (radio
ground+3.5, sensor plane ground+2.0); `tools/x1_scoreboard.py`
reads the seven metrics off the DUMPS — failures and timeouts
COUNTED, never hidden — and re-scores check.py per dir (it IMPORTS
check.py: the table can't disagree with the auditor).

## measured TODAY (printed not promised)

the scoreboard, verbatim off the 20261122_13404x dirs:

```
metric                centralized  delegated    adaptive
completion t          180.0        290.0        290.0
first command t       20.0         92.0         92.0
latency min/med/max s 9.7/9.7/9.7  1.4/41.4/41.4 1.4/41.4/59.7
sends/delivers        204/165      206/164      208/166
bytes                 13644        13950        14147
task: / retry: / timed_out:  1/0/0  2/1/1        3/1/1
accepted/rejected     1/0          1/0          2/0
none_eligible/none_fix 1/0         0/0          0/0
world_edits           1            1            1
Wh used uav / rover_a / rover_b    7.1-7.2 / 2.1 / 85.4 (c2 unpowered)
digest                2d091e6918e2… 87173d8e68a8… cf50e65936ef…
```

every out dir ALL GATES OK: DETERMINISM (replay==trace),
COMMS_AUDIT (17/19/23 decisions, every cite landed first),
AUTHORITY (same counts — map owners, legal bases, capped TASKs name
declaring hands, and every retry/timeout row sits behind its knob),
CONFIRM_LAW (2 confirms, 1 edit replayed+paired), ENERGY (batteries
balanced, tx Wh == ledger sends). the c2 gate's NEW dead-hand twin
measured the mirror law where the real map never starves c2:
task t=10 (fix CURRENT when chosen) -> radio died t=8 -> ONE retry
t=30 (identical payload, fresh mid, BOTH TASK sends undelivered) ->
timed_out t=50 -> cap-filtered re-pick lands ONE none_eligible
t=50 citing NOTHING (c2 can never cite its own outbound ORDER) ->
honest STALL, goal None, audit clean; knob OFF on the SAME stage:
ONE TASK send, zero retry/timeout/wait rows; ON/OFF digests DIFFER,
each byte-reproducible.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (15)
python3 -I src/capability.py  # CAPABILITY_CHECK_OK (11)
python3 -I src/agent.py       # AGENT_CHECK_OK (36)
python3 -I src/uav.py         # UAV_CHECK_OK (44)
python3 -I src/c2.py          # C2_CHECK_OK (23)        was 20
python3 -I src/authority.py   # AUTHORITY_CHECK_OK (26)
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (42)  re-runs
                              # s1/s2 digests INSIDE the gate
python3 -I src/check.py       # CHECK_CHECK_OK (12)     was 11
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 149 passed (was 143)
python3 -I src/run_mission.py --scenario x1_centralized
python3 -I src/run_mission.py --scenario x1_delegated
python3 -I src/run_mission.py --scenario x1_adaptive
    # goals t=180 / 290 / 290; digests 2d091e6918e2… /
    # 87173d8e68a8… / cf50e65936ef… — each arm's fresh dir
    # diff -r BYTE-IDENTICAL against its earlier today capture,
    # and the three digests pairwise DISTINCT
python3 -I tools/x1_scoreboard.py   # the table above + the five
                                    # verdicts per dir, verbatim
```

reproducibility PROVEN, not hoped: the x1 trio double-runs whole-dir
byte-identical (20261122_13404x dirs vs the 1308xx captures),
scenario.json included; s1 f9c1cde0… / s2 056dce25… stand byte-
identical through the run_mission gate + check.py + pytest (no
shipped fleet sets `answer_timeout_s` — every new branch
UNREACHABLE there); s4 8d73528fa79d… likewise. the comments-only
edits to the x1 yamls after the first captures left the digests
identical (comments never reach the parsed dict). s3's stub still
refuses at load, honestly.

## the isaac track (NOT blocking anything — state unchanged since
the realignment commit)

the renderer HAS run — four strata-down author sessions on
2026-11-20, four traps fixed (trap 4 = the 1:1 swap: hide each
occluder's real mesh prim by obs_name, stand the law cube in its
AABB). trap 4's fix is COMMITTED BUT NOT YET RE-RENDERED: the 22
frames on disk predate it, and the audit on them is
PIXEL_AUDIT_FAILED — 10 of 22 disagree (all 10 window captures
PASS, all 10 pre-shove controls fail on the map's own rocks —
exactly the trap-4 diagnosis). the audit is RIGHT; the frames are
OLD. the verification ritual (manifest CPU, then run.sh in a
strata-down window, then the audit) is in RUN.md's isaac section;
acceptance is PIXEL_AUDIT_OK.

## standing constraints (do not relearn the hard way)

- Strata stays UNTOUCHED by the assistant (~15.2/16.3 GB VRAM); the
  assistant works CPU/API only; isaac launches are AUTHOR-run only.
- never set/accept the EULA outside isaac/run.sh.
- determinism religion: digests s1 f9c1cde0… / s2 056dce25… /
  s4 8d73528fa79d… / x1 2d091e69…+87173d8e…+cf50e659…; six
  ledgers; zero RNG; PYTHONHASHSEED-tested.
- RUN.md is the copy-paste menu — edit it in the SAME commit whenever
  how-to-run changes. NEXT_SESSION.md is the journal: APPEND-ONLY,
  newest first — history is never rewritten, only corrected forward
  in current-state docs. tests/ tools/ isaac/ stay separate folders
  (anti-monolith rule). no zones/areas.
- every top-level md file is ALL CAPS; README.md's docs index lists
  them all.
- commits end `Co-Authored-By: Claude Code <noreply@anthropic.com>`;
  PR bodies end the 🤖 line. KNOWN-GOOD checkpoint = tag
  `checkpoint-2026-11-04` (don't touch that memory note or tag).
- Bash cwd resets to /home/michael/projects/direction-2-agent-sim
  every call — absolute paths.
- the isaac pixel audit is NOT a blocking dependency — validation
  track only; never spend a session chasing frames while DESIGN §12's
  gaps stand. no research claim without a run that printed it;
  s1/s2/s4/x1's measured chains and corrections are preserved data,
  not prose.
- authority NEVER reads comms state — the comms law is STRUCTURAL in
  authority.py (no method signature takes it; grants are scenario-
  declared time windows; a trigger row refuses). s3's variants must
  keep it that way.
- a decision site asks ctx.holds BEFORE it acts — any new decision
  mechanism routes through that ONE seam, never re-hardcode a tier;
  do not fake behavior to satisfy a test — a stall a map causes is
  pinned as a stall.
- capability NEVER answers authority — no signature in capability.py
  names policy/authority/holds/link/comms (inspect-pinned); caps
  gate SELECTION only, authority still rules at the joule instant;
  an enabled_by cite may ONLY name msgs that LANDED on the deciding
  agent (never your own outbound msg — the audit law that caught
  c2's self-cite, and why the dead-hand re-pick's none_eligible
  cites NOTHING); reject/none_eligible rows are never authority-
  scored.
- the `:stale` suffix (2026-11-21, s4) exists ONLY behind the
  scenario's stale_task_ok_s knob and the age MUST ride the TASK
  payload (stale_s) — check.py scores the pairing BOTH directions
  and a forged suffix is a tamper catch; a WAIT is one honest row
  (none_fix/none_eligible), never a doomed order and never a silent
  degradation; a discovery's ttf row exists even when no command
  ever lands; relay-through-outage is COMMS law, not authority.
- NEW (2026-11-22, x1): `task_retry:`/`task_timed_out:` rows exist
  ONLY behind the tasker's OWN fleet-spec knob `answer_timeout_s`;
  the retry re-sends the IDENTICAL payload with a FRESH mid and
  cites the HELLO fix the dispatch rode; the AUTHORITY gate scores
  every such row against that knob and a forged timeout on a
  knob-free fleet is tamper catch #10. with NO knob an unanswered
  TASK pends forever — that stall is pinned, never hidden and never
  "rescued" without permission.
- PINNED, not fixed: comms.py's mid-collision quirk — point send()
  PRE-increments `_mid` while HELLO beacons take the CURRENT value
  then post-increment, so a HELLO right after a point-send REUSES
  that mid. it sits inside EVERY shipped digest; fixing it means
  re-baselining all of them — never silently.

## next queue (the realigned order — design one module BEFORE coding it)

1. x1's OTHER half — the PARAMETER SWEEP: walk the window / fault /
   hello_s settings per arm and print the metric CURVES (a
   `tools/x1_sweep.py` over the shipped trio), then §10's charts.
   the arms RAN once each at one setting; the ranking may invert at
   other settings — that is the actual experiment.
2. s3 uplink_cut — s3's OWN mechanisms: a mesh `vote`, an `auto`
   that decides for itself, and the comms-loss HOLD behavior on a
   cut (two candidate sites, decoy scoring). the authority map,
   fault injection and now the timeout law all RUN; what s3 still
   needs is s3.
3. s4's OWN follow-ups, deliberately deferred: the hello_s/R SWEEP
   that turns stale-tasking-vs-waiting into a measured curve, and
   the gap/enter_gap variant (enter_gap still has no code).
4. the delegation LOOSE ENDS when a run needs them: battery-aware
   judging, should-clear as a decision class, rover→rover lateral
   proposals (the ANSWER timeout CLOSED 2026-11-22). un-mark each
   in the commit that implements it.
5. isaac verification re-render + video only when the author's
   window allows — never the other way around.

## the next command to give you

to start the next build per the queue above:

```
go ahead with s3
```

(or `go ahead with x1's sweep` if the curves are wanted before s3's
mesh machinery — both are unblocked; and pasting the isaac
verification output whenever the strata-down window comes is
welcome but never required before the next research build.)
