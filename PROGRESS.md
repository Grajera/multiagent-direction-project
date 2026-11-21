# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-21, closing the DISCOVERY-RESPONSE session — the
s4 item, DESIGN §12.5 entry 5: a REPORT of a site nobody was tasked
to find now becomes a GRADED tasking decision at the dispatcher —
current / outdated-behind-a-knob / insufficient — and the arms that
never command get a ROW naming why. ZERO new modules, ZERO new msg
kinds, ZERO new ledgers: the law lives inside the dispatcher steps
2+3 seated. one commit: `src/uav.py` `src/check.py` `src/
capability.py` edited + `scenarios/s4_adhoc_tasking.yaml` REWRITTEN
as the loadable law + `tests/test_discovery_response.py` NEW (+6
tests) + the six docs. isaac/ and the physics laws untouched.

## the one-line state

THE FLEET RESPONDS TO A DISCOVERY IT WAS NEVER TASKED TO MAKE, on
the REAL map, with a fault injected: rover_a sees an unassigned
crash at t~1 and REPORTs; the UAV — blind from home by pinhole —
learns over the radio; the discovery cannot reach c2 (LOS-blocked)
and the uplink is cut until t=110, so the relay delivers it exactly
when the cut ENDS; the dispatcher then GRADES the fix it would act
on — 32 s old, outside max_fix_age_s 30, inside stale_task_ok_s 60 —
and tasks with the age on the payload (`:stale`, stale_s 32.0) to
the hand that DECLARES survey (the nearer rover_b declaring only
push/enter is never touched); goal t=160, ZERO edits, ZERO work
joules (the survey was a LOOK), whole out dir CLEAN. The knob-UNSET
arm WAITS once (none_fix) and commands on a fresh fix instead; the
never-HELLOed arm never commands at all (one none_eligible, zero
TASKs); the busy arm's honest NO -> cited reject -> ban + re-pick
the same tick. time_to_first_command measures all of it INCLUDING
the never-command cases. s1/s2 stay BYTE-IDENTICAL (f9c1cde0… /
056dce25…) — whole fresh out dirs diff clean vs the 20261120
captures. what x1 still lacks: its own yaml and the sweep +
scoreboard (fault injection is REAL now — s4 ships one).

## HEAD

this commit (s4 discovery response) sits on `d3c1088` (capability
selection, step 3), `1acc702` (brains execute the map, step 2),
`bdf2f43` (authority.py, step 1), `a74bc65` (the realignment, docs
only), `0b13cb3` (isaac trap 4, the occluder 1:1 swap), `f4f60b0`,
`c84f1d4`, `ef798ce`, `ec2a198`. KNOWN-GOOD tag
`checkpoint-2026-11-04` still untouched.

## what s4 is (one paragraph — the decision to RESPOND is graded,
the choice of WHO is a separate one)

the s4 directive: "how agents respond to unexpected discoveries
while carrying out their existing missions … a UAV is coordinating
a search when another agent reports a possible crash site outside
its assigned area. The system should evaluate that discovery and
determine whether to investigate, reassign an agent, or continue
the current mission", with "don't force s4 to succeed" as law.
`uav.py`'s `_pick_rover` — the shipped fresh-fix nearest law —
becomes a three-grade law: CURRENT (fix age <= max_fix_age_s — the
s1 law VERBATIM, cap-free sites byte-identical); OUTDATED (taskable
ONLY when the scenario SETS stale_task_ok_s: the decision row gets
the `:stale` suffix and the age rides the TASK payload as stale_s —
never silently "fresh"); INSUFFICIENT (no fix, or older than the
knob: the site WAITS — exactly ONE none_fix/none_eligible row, zero
doomed orders; the step-2 wait law again). RESPOND stays SEPARATE
from WHO: the map seats the tasker (step 2's holds), the registry
answers who can execute (step 3's cap), availability answers at
arrival — the step-3 accept/reject IS the redirect rule for a hand
already working (busy NO -> the requester's task_rejected cites the
DELIVERED ANSWER -> ban + re-pick the SAME tick; causality in the
cites, not the clock). `uav.time_to_first_command(r)` returns
{site, contact_s, command_s, ttf_s, stale, wait} — the never-
commanded arm is a ROW with command_s None + the wait reason, never
an absence. capability.py's judge gains work_required (default
True — old traces byte-identical): a LOOK task (work_ok False) is
judged without the armed-lane fact, so a declared-but-unarmed hand
accepts a survey with zero joules behind it. check.py's AUTHORITY
gate scores the stale law FROM THE DUMPS BOTH DIRECTIONS (`:stale`
row <-> a TASK send carrying stale_s INSIDE its own tasker's window
read from its fleet spec), and a 9th tamper catch FORGES a `:stale`
suffix onto s2's cap-free trace — CAUGHT, not believed (gate
10->11).

## measured TODAY (printed not promised)

s4 on the REAL map (`scenarios/s4_adhoc_tasking.yaml`, digest
8d73528fa79def5a78bbe7a7a2fbc8992567ad0a9475c4f1301c492abd7c956f,
double-run byte-identical). the geometry was SOLVED by a full-map
sweep against the real cache, not guessed: crash_y at (-60,120);
rover_a at (-208,268) resolves it at 210.7 m (px 2.09, LOS clear);
the UAV from home (-375,435) is 455.5 m = px 1.93 — BLIND BY
PINHOLE; rover_b (-450,300) px 1.02 blind; rover_a<->c2 LOS FALSE
(the map's own occluders — the discovery CANNOT reach c2 directly);
uav@site<->c2 367.6 <= 450 so the RELAY survives the block. the
chain: rover_a saw:crash_y t=1.0 -> its contact REPORT lands on the
UAV t=1.4 (RADIO-FIRST: the UAV never had the pixels) -> the relay
queues behind the uplink_cut and reaches c2 t=110.3, EXACTLY when
the cut ends -> c2's ORDER lands on the UAV t=110.6 -> the
dispatcher grades its fix (freshest HELLO fix 32 s old, hello_s 40,
max_fix_age_s 30, knob 60) -> `task:rover_a:crash_y:stale` t=112.0,
stale_s 32.0, cap survey, work_ok False -> rover_a accepts citing
the delivered TASK, walks, holds its 40 s lock, confirms t=153; the
UAV — having chased into resolution range, its own saw row TRAILING
the tasking — confirms too; c2 accepts; goal t=160. rover_b —
HELLOed and NEARER the UAV at spawn (173.6 m vs 246.5) — is never
tasked: capability, not proximity. ZERO world edits, ZERO work
joules; energy left rover_a 593.42 / rover_b 592.68 / uav 223.96 Wh
(drive + radio only); comms 995 rows, 3 partition events. the out
dir scores CLEAN from the dump: COMMS_AUDIT_OK 15 decisions every
cite landed first, AUTHORITY_OK 15 incl. the stale-flag law,
CONFIRM_LAW_OK (2 confirms, 0 edits replayed), ENERGY_OK. ttf =
{contact_s 1.3090625, command_s 112.0, ttf_s 110.6909, stale 32.0,
wait None}.

the "don't force s4 to succeed" arms (uav gate's `_s4_twin` twin
stage + the new pytest; pairwise-distinct digests, every arm
double-run identical): knob-UNSET -> exactly ONE none_fix wait row,
zero stale_s payloads anywhere, the TASK rides the NEXT HELLO
refresh (~10 s later on the twin); never-HELLOed hand -> exactly
ONE none_eligible row and ZERO TASKs on the air; BUSY hand -> one
honest busy NO citing the TASK, the requester's task_rejected
citing the delivered ANSWER, the re-pick onto the OTHER rover the
SAME tick, and the refused rover never comply:/confirmed: that job.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (15)
python3 -I src/capability.py  # CAPABILITY_CHECK_OK (11)
python3 -I src/agent.py       # AGENT_CHECK_OK (36)
python3 -I src/uav.py         # UAV_CHECK_OK (44)         was 37
python3 -I src/c2.py          # C2_CHECK_OK (20)
python3 -I src/authority.py   # AUTHORITY_CHECK_OK (26)
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (42)
python3 -I src/check.py       # CHECK_CHECK_OK (11)       was 10
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 143 passed (was 137)
python3 -I src/run_mission.py --scenario s1_hier_control
    # digest f9c1cde0… — UNCHANGED
python3 -I src/run_mission.py --scenario s2_confirm40
    # digest 056dce251d0fdaba…  goal_met YES accepted by c2 at t=170
    # — UNCHANGED by the discovery work
python3 -I src/run_mission.py --scenario s4_adhoc_tasking
    # digest 8d73528fa79def5a…  goal_met YES accepted by c2 at t=160
    # out dir scores CLEAN incl. the stale-flag law
```

reproducibility PROVEN, not hoped: fresh s1/s2 out dirs
(20261121_004640/_004642) diff BYTE-IDENTICAL, WHOLE directories
scenario.json included, against the 20261120_170526/_170528
captures; digests s1 f9c1cde0… / s2 056dce25… stand; no shipped
s1/s2 site carries `task_cap` or a stale knob, so EVERY new branch
is UNREACHABLE there. s3's stub still refuses at load, honestly.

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
  s4 8d73528fa79d…; six ledgers; zero RNG; PYTHONHASHSEED-tested.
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
  s1/s2/s4's measured chains and corrections are preserved data, not
  prose.
- authority NEVER reads comms state — the comms law is STRUCTURAL in
  authority.py (no method signature takes it; grants are scenario-
  declared time windows; a trigger row refuses). every future
  mechanism (s3's variants, x1's adaptive arm) must keep it that way.
- a decision site asks ctx.holds BEFORE it acts — any new decision
  mechanism routes through that ONE seam, never re-hardcode a tier;
  do not fake behavior to satisfy a test — a stall a map causes is
  pinned as a stall.
- capability NEVER answers authority — no signature in capability.py
  names policy/authority/holds/link/comms (inspect-pinned); caps
  gate SELECTION only, authority still rules at the joule instant;
  an enabled_by cite may ONLY name msgs that LANDED on the deciding
  agent (never your own outbound msg — the audit law that caught
  c2's self-cite); reject/none_eligible rows are never authority-
  scored.
- NEW (2026-11-21, s4): the `:stale` suffix exists ONLY behind the
  scenario's stale_task_ok_s knob and the age MUST ride the TASK
  payload (stale_s) — check.py scores the pairing BOTH directions
  and a forged suffix is a tamper catch; a WAIT is one honest row
  (none_fix/none_eligible), never a doomed order and never a silent
  degradation; a discovery's ttf row exists even when no command
  ever lands; relay-through-outage is COMMS law, not authority — the
  cut changed what c2 KNEW, never who may decide.

## next queue (the realigned order — design one module BEFORE coding it)

1. s3 uplink_cut — s3's OWN mechanisms: a mesh `vote`, an `auto`
   that decides for itself, and the comms-loss HOLD behavior on a
   cut (two candidate sites, decoy scoring). the authority map
   machinery is DONE and FAULT INJECTION now runs (s4 ships
   uplink_cut + reconnect); what s3 still needs is s3.
2. x1 — the three arms on one world + `tools/sweep.py` + the
   scoreboard: the seven metrics read OUT of the ledgers. legs
   landed: s2's work law, step-3 capability, s4's discovery + ttf,
   faults for real. NOTE for x1's author: on shipped radio geometry
   the centralized arm STALLS (no c2<->rover link can form) — x1
   must give c2 real reach or score the stall as arm 1's result.
3. s4's OWN follow-ups, deliberately deferred: the hello_s/R SWEEP
   that turns stale-tasking-vs-waiting into a measured curve, and
   the gap/enter_gap variant (enter_gap still has no code).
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
go ahead with s3
```

(or `go ahead with x1` if the sweep+scoreboard is wanted before
s3's mesh machinery — both are unblocked now; and pasting the isaac
verification output whenever the strata-down window comes is
welcome but never required before the next research build.)
