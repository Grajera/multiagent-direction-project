# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-20, closing the AUTHORITY session — the realignment's
first CODE commit: `src/authority.py` NEW + `src/run_mission.py`
edited + `tests/test_authority.py` NEW (+41 tests) + the six docs,
one commit. scenarios/, isaac/ and the physics laws untouched.

## the one-line state

WHO-MAY-DECIDE-WHAT is now an experimental VARIABLE, not hardcoded
brain trivia: authority.py holds the map as DATA (named policies
control / delegated / centralized + scenario-declared grant windows
obeying the comms law by construction), the s1/s2 digests survived
BYTE-IDENTICALLY, and the missing piece for s3/x1 is no longer map
machinery — it is the BRAINS that run a non-control map, and behind
them the capability registry.

## HEAD

this commit (authority.py) sits on `a74bc65` (the realignment, docs
only). before it: `0b13cb3` (isaac trap 4, the occluder 1:1 swap),
`f4f60b0`, `c84f1d4`, `ef798ce`, `ec2a198`. KNOWN-GOOD tag
`checkpoint-2026-11-04` still untouched.

## what authority.py is (one paragraph — the whole design is data
plus ONE seam, zero new physics)

six DECISION_KLASSES (the ledgers' own) x three TIERS ("c2","uav",
"agent"); CONTROL = the shipped literal, pinned to the digests
(BRAINS_IMPLEMENT *is* CONTROL); POLICIES = control / delegated (*is*
control by name — §12.2's arm 2) / centralized (control + EXACTLY
assignment & work_action to c2; route and local distinction cannot
centralize); adaptive = base + named half-open [t0,t1) grant
windows. THE COMMS LAW holds BY CONSTRUCTION: no Policy method or
resolve() even accepts comms state (signature-pinned), grants are
scenario-declared TIME windows, and a grant row naming a comms
trigger refuses — losing comms changes what you know, never what
you may decide. THE DELEGATION SPLIT: may_delegate answers
permission only, never an executor (vocabulary-pinned) — the
capability registry lives behind that seam. run_mission VALIDATES
any arm's map, then refuses to RUN a divergent one ("brains that RUN
it land with s3/x1"). NO brain consults a Policy yet: every decision
site still executes the control map — that is the honest boundary
this commit draws.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (12)
python3 -I src/agent.py       # AGENT_CHECK_OK (30)
python3 -I src/uav.py         # UAV_CHECK_OK (27)
python3 -I src/c2.py          # C2_CHECK_OK (14)
python3 -I src/authority.py   # AUTHORITY_CHECK_OK (23)      NEW
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (39)    was 36
python3 -I src/check.py       # CHECK_CHECK_OK (7)
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 125 passed (was 84)
python3 -I src/run_mission.py --scenario s2_confirm40
    # digest 056dce251d0fdaba…  goal_met YES accepted by c2 at t=170
    # audit clean — UNCHANGED by the authority work
```

reproducibility PROVEN, not hoped: all twelve ledger files (s1 x6 +
s2 x6) re-run post-change diff BYTE-IDENTICAL against the pre-change
captures; digests s1 f9c1cde0… / s2 056dce25… stand; the only
scenario.json delta is the digest-invisible `authority_policy` key
(digest() covers the six ledgers only). the arms-are-configs
identity is pinned by code twice more: run_mission gate item 38
re-runs REAL s2 under `authority: {policy: delegated}` to the SAME
digest, and test_authority.py does the same with real s1. s3's stub
still refuses honestly (now earlier — its `confirm_accept: auto`
fails tier validation).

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
- NEW (authority, 2026-11-20): authority NEVER reads comms state —
  the comms law is STRUCTURAL in authority.py (no method signature
  takes it; grants are scenario-declared time windows; a trigger row
  refuses). every future mechanism (s3's variants, x1's adaptive
  arm) must keep it that way, and a divergent map stays REFUSED to
  RUN until the brains that execute it exist.

## next queue (the realigned order — design one module BEFORE coding it)

1. s4 adhoc_tasking — the stale-fix decision law in uav.py +
   time_to_first_command (pure discovery, NO authority change) —
   still first in the agreed build order.
2. the BRAINS that run a non-control map — decision sites consult
   Policy.holds() / map_at(t) one klass at a time with s3's
   variants, never a big-bang decision rewrite (DESIGN §12.5). the
   map machinery + gate + 41 tests are DONE as of 2026-11-20.
3. capability registry + the delegation law — §12.1-C's four
   questions as decision classes on the existing msg kinds, behind
   the may_delegate seam.
4. a real scenario with FAULTS — comms.py already implements
   uplink_cut/node_down/partitions; s1/s2 ship faults: [].
5. x1 — the three arms on one world + `tools/sweep.py` + the
   scoreboard: the seven metrics read OUT of the ledgers.
6. charts (load the dataviz skill FIRST; PIL only, no matplotlib).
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
