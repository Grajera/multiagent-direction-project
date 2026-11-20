# PROGRESS.md — where we left off (write this file fresh each close)

written 2026-11-13, reflecting the close of the 2026-11-09 session.
verified since: `git log` head is still `70f37c2`, working tree clean,
NO `out/*/isaac/frames/` exists anywhere — the renderer has literally
never executed.

## the one-line state

the isaac BRIDGE is shipped and CPU-verified; the isaac RENDER is
written but un-run — it can only run on the author's box in a
strata-down window, and that window hasn't happened yet.

## HEAD

`70f37c2  feat: the isaac bridge — the sim's claims become EVIDENCE
FRAMES, and the pixels must now agree with the ledger` (master, 8
files, +1023/-13). Before it: `02dd897` (s2 WRECK), `40b086c`
(check.py), `ffd3bcb` (run_mission/yaml loader).

## what the last session built (isaac/)

contract (the baseline's): the offline rollout is the deterministic
BRAIN; Isaac only plays back what the ledgers already claimed; CPU
gates hold the renderer to the law. frames are EVIDENCE, not movies —
video is PLANNED, the capture list is the contract.

- `isaac/manifest.py` (CPU gate): out dir -> isaac_manifest.json —
  marker cubes on the loader's own ground+0.6 law (imports
  src/world.py), rigs from the yaml, pose stream with yaw DERIVED
  from motion (never invented for a hover), CAPTURES = one frame per
  ledger claim: saw->confirmed sampled every 10 s ("resolvable") +
  pre-saw controls ("not_resolvable"). Measured: s2 -> 22 captures
  (10 window + 12 controls), s1 -> 8.
- `isaac/pixel_audit.py` (CPU gate): INDEPENDENT copy of the resolve
  law (no import from world.py on purpose) + emissive-red blob on the
  PNGs; missing frame = FAIL; a blob on a CONTROL frame fails the
  GEOMETRY. On real dirs pre-frames: honest PIXEL_AUDIT_FAILED
  (22/22 MISSING) — that is correct behavior, not a bug.
- `isaac/render_playback.py` + `isaac/run.sh` (AUTHOR-run, never from
  chat): renders ONLY the manifest's captures. pxr/isaacsim imports
  inside main() (a bare `import isaacsim` prompts the EULA and
  refuses); the EULA lives ONLY in run.sh. Mirrors every proven
  baseline trap: orchestrator.step not app.update, look_at_orient +
  Shepperd quat, translate BEFORE orient Xform, emissive
  UsdPreviewSurface, pose-seeded black-frame probe.

gates that day: ISAAC_MANIFEST_CHECK_OK (9), PIXEL_AUDIT_CHECK_OK
(7), tests 78 -> 84 green, s2 digest 056dce25 re-measured
byte-identical (src/ untouched), 5/5 check.py gates on a fresh dir,
all 8 layer gates green. RUN.md's Isaac section is now a real menu +
ritual; DESIGN §9/§10 and NEXT_SESSION.md topped in the same commit.

## what was happening at the exact close

commit landed, report given, and the ball is in the AUTHOR's court:
the first strata-down Isaac run — its acceptance is PIXEL_AUDIT_OK.
My last words were "paste me whatever it prints and we'll fix it"
(expect first-run fixes in render_playback.py, NOT in the laws).

## re-verify where things stand (30 s, CPU, safe while strata runs)

```bash
cd ~/projects/direction-2-agent-sim
python3 -I isaac/manifest.py && python3 -I isaac/pixel_audit.py   # *_CHECK_OK lines
PYTHONHASHSEED=0 python3 -I -m pytest tests/ -q                   # expect 84 passed
python3 -I src/run_mission.py --scenario s2_confirm40             # digest 056dce25…
```

## the author's Isaac ritual (ONLY this happens on the GPU box, strata down)

```bash
cd ~/projects/direction-2-agent-sim
python3 -I isaac/manifest.py $(ls -td out/*/ | head -1)   # CPU — fine while strata runs
tmux kill-session -t strata
./isaac/run.sh $(ls -td out/*/ | head -1)                 # frames land in out/<dir>/isaac/frames/
tmux new -s strata -d ~/Strata/run-iq3_s.sh
python3 -I isaac/pixel_audit.py $(ls -td out/*/ | head -1) # acceptance: PIXEL_AUDIT_OK
```

## standing constraints (do not relearn the hard way)

- Strata stays UNTOUCHED by the assistant (~15.2/16.3 GB VRAM); the
  assistant works CPU/API only; isaac launches are AUTHOR-run only.
- never set/accept the EULA outside isaac/run.sh.
- determinism religion: digests s1 f9c1cde0… / s2 056dce25…; six
  ledgers; zero RNG; PYTHONHASHSEED-tested.
- RUN.md is the copy-paste menu — edit it in the SAME commit whenever
  how-to-run changes. tests/ tools/ isaac/ stay separate folders
  (anti-monolith rule). no zones/areas.
- every top-level md file is ALL CAPS (this one included — renamed
  from progress.md 2026-11-20); README.md's docs index lists them all.
- commits end `Co-Authored-By: Claude Code <noreply@anthropic.com>`;
  PR bodies end the 🤖 line. KNOWN-GOOD checkpoint = tag
  `checkpoint-2026-11-04` (don't touch that memory note or tag).
- Bash cwd resets to tri-agent-camera-sim every call — always
  `cd /home/michael/projects/direction-2-agent-sim &&` first.

## next queue (agreed order)

1. the author's FIRST isaac run above -> paste its output to me; the
   acceptance is PIXEL_AUDIT_OK (fix render_playback.py as needed).
2. s4 adhoc_tasking — the stale-fix decision law in uav.py +
   time_to_first_command metric.
3. authority.py + s3 variants (vote/nearest_n/uav_commands).
4. charts (load the dataviz skill FIRST; PIL only, no matplotlib).
5. video clips — only AFTER the frames prove the law.

## the next command to give you

if you have run the Isaac ritual (or want me to start the next build
while you wait for a strata-down window), paste ONE of these:

```
here is what ./isaac/run.sh printed — get me to PIXEL_AUDIT_OK:
<paste the run.sh output + the pixel_audit output>
```

or, to skip ahead to the next build:

```
yea go ahead with s4 adhoc_tasking
```
