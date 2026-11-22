# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-22, closing the ISAAC VISUAL-MODE session — the
level-2 PLAYBACK track gets EYES (DESIGN §12.5 entry 8; a
visualization/inspection step): `./isaac/visual.sh out/<dir>` opens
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
remains NOT BUILT. the offline batch's GPU session is still the
author's PENDING one command; the window itself is built + CPU-
pinned but UNRUN until the author's window.

## the one-line state

THE PROJECT HAS ITS FIRST MEASURED COMPARISON (x1: centralized
WON this stage 180 vs 290/290 on ONE comms leg — PROGRESS/journal
entry 6, unchanged), the isaac validation cycle is ONE pinned
offline command + ONE CPU checker (entry 7, GPU session PENDING),
AND SINCE TODAY the replayed missions are WATCHABLE: isaac/
replay_law.py derives "the state at t" from the ledgers alone
(21-item law: task chains via msg cites + handoff windows,
authority seat = the run's own map's map_at(t), faults/mode/
battery/edits/goal from their rows, missing links say NONE), and
isaac/visual_playback.py paints exactly that state in an
interactive window using the RENDERER'S OWN stage law imported
(law_world/law_visible/look_at_orient/preview_material — one
world, not two pretending to match). what isaac still cannot
say: ANYTHING about policy — pixels and windows see geometry +
replayed poses; the ledgers remain the only judge. what x1 still
lacks: the PARAMETER SWEEP (each arm ran ONCE at ONE setting).

## HEAD

this commit (isaac visual mode, entry 8) sits on `2b088a4` (isaac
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
python3 -I isaac/pixel_audit.py  # PIXEL_AUDIT_CHECK_OK (7) UNCHANGED
python3 -I isaac/offline_batch.py --self-check   # OFFLINE_BATCH_CHECK_OK (9) UNCHANGED
python3 -I isaac/batch_check.py --self-check     # BATCH_CHECK_CHECK_OK (7) UNCHANGED
python3 -I isaac/replay_law.py  # REPLAY_LAW_CHECK_OK (21)  NEW: chain
                                # rebuild from msg facts ONLY, handoff
                                # windows, map_at authority seat, faults/
                                # edits/goal from rows, NONE not fiction,
                                # deterministic HUD, PLAYBACK line rides text
python3 isaac/visual_playback.py --self-check
                                # VISUAL_PLAYBACK_CHECK_OK (6) NEW: stage law
                                # IMPORTED from render_playback (never
                                # redefined), mission truth only from
                                # replay_law, honesty line in code, caption law
python3 isaac/visual_playback.py /tmp/nope   # REFUSED, nothing opened —
                                # preflight BEFORE any GPU boot (real check)
ALL TEN src gates re-ran UNCHANGED (src/ untouched): world 17,
comms 11, rollout 15, capability 11, agent 36, uav 44, c2 23,
authority 26, run_mission 42, check 12.
PYTHONHASHSEED=0 python3 -m pytest tests/ -q    # 159 passed (was 154)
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
ONLY path to GPU evidence; PREPPED with digests pinned, GPU
session PENDING, the 22 old frames' audit still stands FAILED —
the audit is RIGHT, the frames are OLD) and VISUAL (./isaac/
visual.sh out/<prepped-dir> — watch/scrub/inspect/record; makes
NO claims; its HUD shouts PLAYBACK; UNRUN until the author's
window; first smoke test: visual.sh on
out/x1_centralized_base_20261122_134043). (3) INTERACTIVE isaac
experiments (isaac feeds observations, the agents decide): NOT
BUILT, and no frame, window or recording sells it. the three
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

1. x1's OTHER half — the PARAMETER SWEEP: walk the window / fault
   / hello_s settings per arm and print the metric CURVES (a
   `tools/x1_sweep.py` over the shipped trio), then §10's charts.
   the arms RAN once each at one setting; the ranking may invert
   at other settings — that is the actual experiment.
2. s3 uplink_cut — s3's OWN mechanisms: mesh `vote`, `auto`,
   comms-loss HOLD on a cut (two candidate sites, decoy scoring).
   the authority map, fault injection and the timeout law RUN;
   what s3 still needs is s3.
3. s4's OWN follow-ups: the hello_s/R SWEEP, and the gap/
   enter_gap variant (enter_gap still has no code).
4. the delegation LOOSE ENDS when a run needs them: battery-aware
   judging, should-clear as a decision class, rover→rover lateral
   proposals. un-mark each in the commit that implements it.
5. the author's isaac windows, in order: FIRST the pinned offline
   batch (`./isaac/offline_batch.sh`, then `isaac/batch_check.py
   latest`) — the owed evidence; THEN the visual smoke test
   (`./isaac/visual.sh out/x1_centralized_base_20261122_134043`)
   to prove the window on real geometry; only THEN does any isaac
   pixel claim count, and multi-cam/level-3 ideas wait their turn.
   never the other way around.

## the next command to give you

to start the next build per the queue above:

```
go ahead with s3
```

(or `go ahead with x1's sweep` if the curves come before s3's mesh
machinery — both unblocked; and whenever the GPU window comes:
`./isaac/offline_batch.sh` then `python3 -I isaac/batch_check.py
latest` — the evidence cycle, one command each way — and to just
WATCH a prepped run: `./isaac/visual.sh out/<dir>` in the same
strata-down window. none of them is required before the next
research build.)
