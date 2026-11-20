# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-20, closing the AUTHORITY-EXECUTION session — DESIGN
§12.5 step 2, landed the SAME EVENING as step 1 (authority.py): the
brains now ASK their scenario's map before they act. one commit:
`src/agent.py` `src/authority.py` `src/c2.py` `src/check.py`
`src/rollout.py` `src/run_mission.py` `src/uav.py` edited +
`tests/test_authority_behavior.py` NEW (+4 tests) +
`tests/test_authority.py` updated + the six docs. scenarios/, isaac/
and the physics laws untouched.

## the one-line state

AUTHORITY POLICIES ARE NOW EXECUTABLE, not labels: on ONE twin stage
the centralized arm moves every order from uav to c2 and BOTH arms
finish, an adaptive grant window moves the issuer mid-run at runtime,
the rover REFUSES a work_ok flag whose issuer the map unseats, and an
unreachable hand never self-grants on any map — while s1/s2 under the
control map stay BYTE-IDENTICAL (f9c1cde0… / 056dce25…). the missing
piece for x1 is no longer the brains: it is the x1 scenario itself +
the scoreboard + each scenario's own remaining mechanisms.

## HEAD

this commit (brains execute the map) sits on `bdf2f43` (authority.py,
step 1). before it: `a74bc65` (the realignment, docs only),
`0b13cb3` (isaac trap 4, the occluder 1:1 swap), `f4f60b0`,
`c84f1d4`, `ef798ce`, `ec2a198`. KNOWN-GOOD tag
`checkpoint-2026-11-04` still untouched.

## what step 2 is (one paragraph — the map is consulted, never copied)

rollout builds the scenario's Policy and hands every brain the ONE
seam ctx.holds(name, klass, t); NO brain imports authority for a
ruling. c2 issues a TASK and answers forwarded QUERYs only where its
map seats assignment on it, citing a HELLO delivered TO IT (its own
fresh-fix law); the uav's dispatcher sits BEHIND ctx.holds — unseated,
it stops tasking but keeps the relay law (forwards QUERY, relays
ANSWER, both ledgered as its own decisions); at the park instant the
shovel checks WHO issued the work_ok flag against the map seated AT
that t and refuses an unauthorized issuer EXACTLY ONCE (no shove, no
edit, no joule, no confirm; the refusal row audits clean). check.py's
AUTHORITY gate now re-scores DUMPED TRACES: task:/answer_yes:/
answer_no: rows must match the tier the map seats assignment on at
that row's t (grant windows replayed) — relabeling s2's task row to
c2 is CAUGHT, not believed; asking/obeying/relaying is not deciding
and is not scored. every new branch is UNREACHABLE under the control
map, because holds() answers exactly what the brains hardcoded —
which is why the digests survived. scenario.json now also carries
`authority_grants` (digest-invisible; needed so determinism replay
re-runs a windowed map).

## measured THIS EVENING (the twin stage, printed not promised)

c2._wrecktwin(): mini-wreck (slab buries the marker, only a rover
push resolves it), rover_b's radio LIFTED to r_m 1500 so a c2<->rover
link CAN form — the documented dependency (link law: min(r_m_a,
r_m_b)); the shipped-radio stall is pinned separately, not hidden.
  * delegated/control: TASKs all frm uav; centralized: EVERY task
    send row frm c2, uav sends NONE; both arms finish (blind drive,
    one push, one confirm over the air), audit clean, digests differ.
  * adaptive [0,15) window on assignment: uav tasks at t=12, c2
    re-tasks at t=20 — issuer moves LIVE; c2's re-issue is the honest
    artifact of its `tasked` guard seeing only its own orders; both
    issuers score lawful at their own t.
  * isolated rover (r_m 10, no link to uav OR c2 possible): on BOTH
    maps zero TASK sent, zero work, zero joule, zero :granted, no
    comply, mission WAITS (goal None) — the stall is REACHABILITY,
    not authority; no preauthorized fallback was invented.
  * the honest STALL on SHIPPED radios: centralized on real s2
    LOADS, RUNS, zero-TASKs (c2 r_m 1500 can never lawful-HELLO the
    250 m rovers), goal_met None, digest differs, audit clean. the
    ANSWER legs idle too — s2's marker is buried, no rover ever SAW
    it, so there is no QUERY to forward: knowledge legs precede
    authority legs.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (13)     was 12
python3 -I src/agent.py       # AGENT_CHECK_OK (32)       was 30
python3 -I src/uav.py         # UAV_CHECK_OK (31)         was 27
python3 -I src/c2.py          # C2_CHECK_OK (18)          was 14
python3 -I src/authority.py   # AUTHORITY_CHECK_OK (26)   was 23
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (40) was 39
python3 -I src/check.py       # CHECK_CHECK_OK (8)        was 7
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 130 passed (was 125)
python3 -I src/run_mission.py --scenario s2_confirm40
    # digest 056dce251d0fdaba…  goal_met YES accepted by c2 at t=170
    # audit clean — UNCHANGED by the authority-execution work
```

reproducibility PROVEN, not hoped: all twelve ledger files (s1 x6 +
s2 x6) re-run post-change diff BYTE-IDENTICAL against the pre-change
captures (out/s1_hier_control_base_20261120_122545,
out/s2_confirm40_base_20261120_122547); digests s1 f9c1cde0… /
s2 056dce25… stand; the only scenario.json delta is the digest-
invisible `authority_grants: []` passthrough. the arms-are-configs
identity still pinned twice: run_mission re-runs REAL s2 under
`authority: {policy: delegated}` to the SAME digest, and
test_authority.py does the same with real s1. s3's stub still refuses
at load, honestly — its `auto`/`vote` owners are not even tiers.

## the isaac track (NOT blocking anything — state measured 2026-11-20,
unchanged since the realignment commit)

the renderer HAS run — four strata-down author sessions on
2026-11-20, four traps fixed (dotted shader prim name -> child prim;
Usd.Stage.Open -> the kit SESSION stage; the law's 778 AABB cubes
invisible while the map's porous rubble drew + an INVERTED
law_visible(t); trap 4 = the 1:1 swap: hide each occluder's real
mesh prim by obs_name, stand the law cube in its AABB). trap 4's fix
is COMMITTED BUT NOT YET RE-RENDERED: the 22 frames on disk
(out/s2_confirm40_base_20261109_175734/isaac/frames/, mtime
2026-11-20 11:26) predate it, and the audit on them is
PIXEL_AUDIT_FAILED — 10 of 22 disagree: all 10 window captures PASS
and 2 controls pass, while all 10 pre-shove controls FAIL with blobs
of 5 to 131 px — the map's own rocks, exactly the trap-4 diagnosis.
the audit is RIGHT; the frames are OLD. the verification ritual
(manifest CPU, then run.sh in a strata-down window, then the audit)
is in RUN.md's isaac section; acceptance is PIXEL_AUDIT_OK.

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
- Bash cwd resets to tri-agent-camera-sim every call — always
  `cd /home/michael/projects/direction-2-agent-sim &&` first.
- the isaac pixel audit is NOT a blocking dependency — validation
  track only; never spend a session chasing frames while DESIGN §12's
  gaps stand. no research claim without a run that printed it;
  s1/s2's measured chains and corrections are preserved data, not
  prose.
- authority NEVER reads comms state — the comms law is STRUCTURAL in
  authority.py (no method signature takes it; grants are scenario-
  declared time windows; a trigger row refuses). every future
  mechanism (s3's variants, x1's adaptive arm) must keep it that way.
- NEW (2026-11-20 evening): a decision site asks ctx.holds BEFORE it
  acts — any new decision mechanism must route through that ONE seam,
  never re-hardcode a tier. the loader's refusal now targets only
  seatings NO site implements (an unknown owner, or a klass on an
  owner outside its ALLOWED_OWNERS); do not fake behavior to satisfy
  a test — a stall a map causes is pinned as a stall.

## next queue (the realigned order — design one module BEFORE coding it)

1. s4 adhoc_tasking — the stale-fix decision law in uav.py +
   time_to_first_command (pure discovery, NO authority change) —
   still first in the agreed build order.
2. capability registry + the delegation law — §12.1-C's four
   questions as decision classes on the existing msg kinds, behind
   the may_delegate seam.
3. a real scenario with FAULTS — comms.py already implements
   uplink_cut/node_down/partitions; s1/s2 ship faults: [].
4. x1 — the three arms on one world + `tools/sweep.py` + the
   scoreboard: the seven metrics read OUT of the ledgers. NOTE for
   x1's author: the arms EXECUTE now, but on shipped radio geometry
   the centralized arm STALLS (no c2<->rover link can form) — x1
   must give c2 real reach or score the stall as arm 1's result.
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
