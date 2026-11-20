# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-20, closing the REALIGNMENT session: six docs updated,
ZERO code touched (src/, tests/, scenarios/, isaac/ untouched), one
docs commit.

## the one-line state

the project is re-centered on its actual research — **adaptive
hierarchical multi-agent autonomy under communication constraints**
(the map is DESIGN §12) — the isaac pixel audit is explicitly NO
LONGER the critical path, and the next build is the authority /
capability / policy machinery the first three-armed experiment
(SCENARIOS.md x1) needs.

## HEAD

this commit (the realignment, docs only) sits on top of `0b13cb3`
(isaac trap 4, the occluder 1:1 swap) — the last CODE commit. before
them: `f4f60b0` (trap 3), `c84f1d4` (trap 2), `ef798ce` (trap 1),
`ec2a198` (PROGRESS rename). KNOWN-GOOD tag `checkpoint-2026-11-04`
still untouched.

## verified TODAY (all CPU, safe while strata runs) — the exact lines

```bash
cd ~/projects/direction-2-agent-sim
python3 -I src/world.py       # WORLD_CHECK_OK (17)
python3 -I src/comms.py       # COMMS_CHECK_OK (11)
python3 -I src/rollout.py     # ROLLOUT_CHECK_OK (12)
python3 -I src/agent.py       # AGENT_CHECK_OK (30)
python3 -I src/uav.py         # UAV_CHECK_OK (27)
python3 -I src/c2.py          # C2_CHECK_OK (14)
python3 -I src/run_mission.py # RUN_MISSION_CHECK_OK (36)
python3 -I src/check.py       # CHECK_CHECK_OK (7)
python3 -I isaac/manifest.py  # ISAAC_MANIFEST_CHECK_OK (13)
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7)
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q   # 84 passed
python3 -I src/run_mission.py --scenario s2_confirm40
    # digest 056dce251d0fdaba…  goal_met YES accepted by c2 at t=170
    # audit clean
```

## the isaac track (NOT blocking anything, and now honestly measured)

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
(blob 145-146 rover / 47-48 uav vs pred 57.89 / 14.4 px) and 2
controls pass, while all 10 pre-shove controls FAIL with blobs of 5
to 131 px — the map's own rocks, exactly the trap-4 diagnosis. the
audit is RIGHT; the frames are OLD.

the author's ritual for the verification run (ONLY this on the GPU
box, strata down):

```bash
cd ~/projects/direction-2-agent-sim
python3 -I isaac/manifest.py out/s2_confirm40_base_20261109_175734   # CPU
tmux kill-session -t strata
./isaac/run.sh out/s2_confirm40_base_20261109_175734   # trap-4 build
tmux new -s strata -d ~/Strata/run-iq3_s.sh
python3 -I isaac/pixel_audit.py out/s2_confirm40_base_20261109_175734
# acceptance: PIXEL_AUDIT_OK — expected to FINALLY fail the shove
# controls the other way: pre-shove = pile boxes standing = blob
# absent at the marker, post-shove = shoveled box 569 gone = blob.
```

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
- NEW (2026-11-20 realignment): the isaac pixel audit is NOT a
  blocking dependency — validation track only; never spend a session
  chasing frames while DESIGN §12's gaps stand. no research claim
  without a run that printed it; s1/s2's measured chains and
  corrections are preserved data, not prose.

## next queue (the realigned order — design one module BEFORE coding
it, per §12.5's smallest-change route)

1. `src/authority.py` — the control map extracted from the brains
   into data + the variant maps the loader refuses today
   (NotImplementedError by design). smallest real architectural
   change; check.py's AUTHORITY gate already scores any map in force.
2. capability registry + the delegation law — §12.1-C's four
   questions as DECISION classes on the existing msg kinds.
3. s4 adhoc_tasking — the stale-fix decision law in uav.py +
   time_to_first_command (pure discovery, no authority change).
4. a real scenario with FAULTS — comms.py already implements
   uplink_cut/node_down/partitions; s1/s2 ship faults: [].
5. x1 — the three arms (centralized / delegated / adaptive) on one
   world + `tools/sweep.py` + the scoreboard: the seven metrics read
   OUT of the ledgers.
6. charts (load the dataviz skill FIRST; PIL only, no matplotlib).
   isaac verification re-render + video only when the author's
   window allows — never the other way around.

## the next command to give you

to start the first build of the realigned plan:

```
yea go ahead with authority.py
```

(or paste the output of the isaac verification run whenever you get
the strata-down window — it is no longer required before the next
research build.)
