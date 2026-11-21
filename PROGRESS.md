# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-20, closing the CAPABILITY-DELEGATION session —
DESIGN §12.5 step 3, landed the SAME DAY as steps 1+2: delegation
now has its other half — capability picks the hand, the executor
accepts or declines honestly, and the wait is rowed when no hand is
eligible. one commit: `src/capability.py` NEW + `src/agent.py`
`src/c2.py` `src/check.py` `src/rollout.py` `src/run_mission.py`
`src/uav.py` edited + `tests/test_capability_delegation.py` NEW
(+7 tests) + `tests/test_check.py` docstring + the six docs.
scenarios/, isaac/ and the physics laws untouched.

## the one-line state

CAPABILITY-BASED DELEGATION IS NOW BEHAVIOR: on one tagged twin
stage the UAV skips a NEARER lawful-fixed rover that declares
nothing for the job, tasks the far declaring hand with the cap on
the payload, gets a citable accept (or an honest NO — then bans,
re-picks and retries), and when NO hand is eligible (nobody
declared, or the capable hand is out of radio reach) the task
WAITS with one none_eligible row. capability and authority stay
separate IN ONE TRACE: rover_b accepts a capped TASK and refuses
the shove when a grant window unseats its issuer at the park
instant. s1/s2 under the control map stay BYTE-IDENTICAL
(f9c1cde0… / 056dce25…). what x1 still lacks: its own yaml, FAULT
injection, and the sweep + scoreboard.

## HEAD

this commit (capability delegation) sits on `1acc702` (brains
execute the map, step 2), `bdf2f43` (authority.py, step 1),
`a74bc65` (the realignment, docs only), `0b13cb3` (isaac trap 4,
the occluder 1:1 swap), `f4f60b0`, `c84f1d4`, `ef798ce`, `ec2a198`.
KNOWN-GOOD tag `checkpoint-2026-11-04` still untouched.

## what step 3 is (one paragraph — capability is a FACT, never a
permission)

`src/capability.py` (NEW) is the SIMPLE registry the directive
asked for — capsets DERIVED from the work/work_action blocks the
fleet yaml already has (the work block IS the declaration;
work_action ARMS it; no parallel config to rot, no discovery
service). `pick`: cap=None reproduces the shipped strict-< nearest
law VERBATIM; a site's `task_cap` filters, and a filtered field
NEVER silently falls back. `judge`: the EXECUTOR's availability
facts — no_cap / unarmed / busy. rollout builds the registry ONCE
from the scenario and hands every brain ctx.capable/capset. at
BOTH tasking tiers (uav + c2) the nearest law is replaced by
cap-aware pick; the cap rides the TASK payload; the tasker
TRACKS (task_accepted:/task_rejected: rows cite ANSWERs delivered
to it) and after a reject it BANS + re-picks; with no eligible
hand it rows none_eligible: EXACTLY ONCE and waits — no doomed
order invented. the rover JUDGES a capped TASK at arrival: YES ->
accept_task row citing the DELIVERED TASK, then the normal comply
chain; NO -> reject_task naming why, zero work. check.py's
AUTHORITY gate now also scores capability from DUMPS against the
SAME registry the brains consult (forged legs caught: a capped
TASK to a non-declarer, an accept naming an undeclared cap;
reject/track/wait rows deliberately unscored — declining and
waiting are not deciding). no signature in capability.py names
policy/authority/holds/link/comms (inspect-pinned): WHO CAN never
answers WHO MAY, and authority still rules at the joule instant —
which is why accept_task and refused_work_ok can COEXIST in one
trace. cap-free sites — every shipped s1/s2 site — take the
shipped path verbatim; that is why the digests survived.

## measured TODAY (printed not promised)

uav._deleg_wreck(): the mini-wreck, crash_w tagged
task_cap=push_debris, rover_a parked NEARER the hovering UAV
(54 m vs rover_b's 140) — shipped nearest-first would task
rover_a; every test reads TRACES, never config labels.
  * rover_a's HELLO LANDS on the UAV (lawful fix exists — the skip
    is capability, not comms) yet every TASK rides its cap to
    rover_b. the handshake is citable BOTH directions: rover_b's
    accept cites the delivered TASK's mid, the ANSWER cites that
    mid as q_mid, the UAV's task_accepted cites an ANSWER
    delivered to IT. mission completes, audit clean.
  * declared-but-UNARMED rover_a gets asked and answers NO
    ("unarmed"); the UAV bans + re-picks: the second TASK lands
    on rover_b, accept, shove, done. rover_a never obeys what it
    refused.
  * nobody declares -> ZERO TASKs, exactly ONE none_eligible row;
    capable hand out of radio reach (r_m 100 < 140 m) -> the SAME
    wait, no tier self-grants across the silence (step 2's law).
  * capability is NOT authority, one trace: TASK stamps work_ok
    True under the live map (dispatch ~t=12); a grant window
    seats work_action on c2 from t=30, before the rover parks
    (~t=74); rover_b ACCEPTS (capability) then REFUSES the shove
    EXACTLY ONCE citing the TASK (the MAP at the instant); no
    edit, no joule, mission waits.
  * CENTRALIZED delegates too: on c2._wrecktwin, c2 SKIPS the
    nearer declaring-nothing rover INSIDE its own ring, tasks
    rover_b with the cap, tracks the ANSWER landing back at c2,
    mission completes — the capability law rides the authority
    knob, not one map.
  * a REAL bug caught by an OLD test: c2's none_eligible cited
    its own outbound ORDER (enabled_by=[order_mid]) — the audit
    credits only msgs LANDED on the decider; test_authority_
    behavior's audit assert caught it same-day; fixed to the
    legal standing basis (cites NOTHING).
  * zero-RNG: all three delegation arms double-run identical,
    pairwise DIFFERENT digests.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (15)     was 13
python3 -I src/capability.py  # CAPABILITY_CHECK_OK (11)  NEW
python3 -I src/agent.py       # AGENT_CHECK_OK (36)       was 32
python3 -I src/uav.py         # UAV_CHECK_OK (37)         was 31
python3 -I src/c2.py          # C2_CHECK_OK (20)          was 18
python3 -I src/authority.py   # AUTHORITY_CHECK_OK (26)
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (42) was 40
                              # (capability + run_mission print their
                              #  *_CHECK_OK line BEFORE the item list)
python3 -I src/check.py       # CHECK_CHECK_OK (10)       was 8
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 137 passed (was 130)
python3 -I src/run_mission.py --scenario s2_confirm40
    # digest 056dce251d0fdaba…  goal_met YES accepted by c2 at t=170
    # audit clean — UNCHANGED by the delegation work
```

reproducibility PROVEN, not hoped: all twelve ledger files (s1 x6 +
s2 x6) re-run post-change diff BYTE-IDENTICAL against the
pre-change captures (out/s1_hier_control_base_20261120_122545,
out/s2_confirm40_base_20261120_122547; fresh re-verify dirs
_170526/_170509 and _170528/_170511); digests s1 f9c1cde0… /
s2 056dce25… stand; the only scenario.json delta remains the
digest-invisible `authority_grants: []` passthrough — no shipped
site carries task_cap, so every cap-aware branch is UNREACHABLE on
s1/s2. s3's stub still refuses at load, honestly.

## the isaac track (NOT blocking anything — state unchanged since
the realignment commit)

the renderer HAS run — four strata-down author sessions on
2026-11-20, four traps fixed (dotted shader prim name -> child
prim; Usd.Stage.Open -> the kit SESSION stage; the law's 778 AABB
cubes invisible while the map's porous rubble drew + an INVERTED
law_visible(t); trap 4 = the 1:1 swap: hide each occluder's real
mesh prim by obs_name, stand the law cube in its AABB). trap 4's
fix is COMMITTED BUT NOT YET RE-RENDERED: the 22 frames on disk
(out/s2_confirm40_base_20261109_175734/isaac/frames/, mtime
2026-11-20 11:26) predate it, and the audit on them is
PIXEL_AUDIT_FAILED — 10 of 22 disagree: all 10 window captures
PASS while all 10 pre-shove controls FAIL with 5-131 px blobs that
are the map's own rocks, exactly the trap-4 diagnosis. the audit
is RIGHT; the frames are OLD. the verification ritual (manifest
CPU, then run.sh in a strata-down window, then the audit) is in
RUN.md's isaac section; acceptance is PIXEL_AUDIT_OK.

## standing constraints (do not relearn the hard way)

- Strata stays UNTOUCHED by the assistant (~15.2/16.3 GB VRAM); the
  assistant works CPU/API only; isaac launches are AUTHOR-run only.
- never set/accept the EULA outside isaac/run.sh.
- determinism religion: digests s1 f9c1cde0… / s2 056dce25…; six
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
  every call — absolute paths; (the old note in this file named the
  sibling repo — corrected forward).
- the isaac pixel audit is NOT a blocking dependency — validation
  track only; never spend a session chasing frames while DESIGN §12's
  gaps stand. no research claim without a run that printed it;
  s1/s2's measured chains and corrections are preserved data, not
  prose.
- authority NEVER reads comms state — the comms law is STRUCTURAL in
  authority.py (no method signature takes it; grants are scenario-
  declared time windows; a trigger row refuses). every future
  mechanism (s3's variants, x1's adaptive arm) must keep it that way.
- a decision site asks ctx.holds BEFORE it acts — any new decision
  mechanism routes through that ONE seam, never re-hardcode a tier;
  do not fake behavior to satisfy a test — a stall a map causes is
  pinned as a stall.
- NEW (2026-11-20, step 3): capability NEVER answers authority —
  no signature in capability.py names policy/authority/holds/
  link/comms (inspect-pinned); caps gate SELECTION only, authority
  still rules at the joule instant; an enabled_by cite may ONLY
  name msgs that LANDED on the deciding agent (never your own
  outbound msg — the audit law that caught c2's self-cite);
  reject/none_eligible rows are never authority-scored.

## next queue (the realigned order — design one module BEFORE coding it)

1. s4 adhoc_tasking — the stale-fix decision law in uav.py +
   time_to_first_command (pure discovery, NO authority change) —
   still first in the agreed build order.
2. a real scenario with FAULTS — comms.py already implements
   uplink_cut/node_down/partitions; s1/s2 ship faults: [].
3. x1 — the three arms on one world + `tools/sweep.py` + the
   scoreboard: the seven metrics read OUT of the ledgers. capability-
   aware selection is FREE for every arm since step 3; what x1 must
   still author is the fault + the yaml. NOTE for x1's author: the
   arms EXECUTE, but on shipped radio geometry the centralized arm
   STALLS (no c2<->rover link can form) — x1 must give c2 real
   reach or score the stall as arm 1's result.
4. the delegation LOOSE ENDS when a run needs them: ANSWER timeout,
   battery-aware judging, should-clear as a decision class,
   rover→rover lateral proposals. un-mark each in the commit that
   implements it.
5. charts (load the dataviz skill FIRST; PIL only, no matplotlib).
   isaac verification re-render + video only when the author's
   window allows — never the other way around.

## the next command to give you

to start the next build per the queue above:

```
yea go ahead with s4
```

(or paste the output of the isaac verification run whenever you get
the strata-down window — it is not required before the next research
build.)
