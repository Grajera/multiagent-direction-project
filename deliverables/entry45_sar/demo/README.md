# entry-45 demo — replay clips, and why the 3-D Isaac clip is author-run

Both clips are built by `tools/ppo_demo.py` (entry 34's pipeline, the
accepted D1/D3 precedent for the `rl_coord` family) from the SIX
committed ledgers of two named benchmark row dirs. The footer printed
on every frame states the law: this is a **REPLAY of SIM LEDGERS with
ABSTRACT sensors and task abstractions** — no rendering physics, no
camera model, no closed-loop control, no Isaac. No frame shows a state
the simulator never recorded; positions come from `positions.jsonl`,
decision markers from the uav's recorded task/HOLD rows, the goal
latch from `world_edits.jsonl`.

- `e45_parent_rule_vs_ppo0.mp4` — identical geometry, two committed
  rows: the shipped law closes at 290 s; blind PPO seed 0 closes at
  200 s. The CHOICE is the whole time difference.
- `e45_la_rule_vs_ppo0.mp4` — twin `la`: the law still closes at 290 s;
  blind PPO seed 0 tasks the 65 Wh near hand and dies mid-shove at
  t=143 (SHUTDOWN row, slab intact, NEVER).
- `still_parent_*.png` / `still_la_*.png` — frames extracted from the
  clips at recorded t ≈ 10/150/230/300 s (1104×560: ffmpeg macro-block
  pad from 1100 px, no other resize).

`manifest.json` pins every file's sha256 + the source row dirs.

## Why there is no Isaac 3-D clip (law, not omission)

`isaac/manifest.py` (entry-39 law) requires MAP-based scenarios —
declared `terrain_heights_npy`, `geom_npz`, bounds, and the composed
`world_v1` USD. The `rl_coord_e45` stage is a planted empty world:
feeding it to the Isaac replay pipeline would require inventing a
terrain story the sim never recorded — exactly what the replay law
forbids. The honest route to a 3-D clip is a MAP-TWIN stage (real
terrain, the same decision elements) replayed in an Isaac window, and
**that window is author-run only**: the agent's own model is served by
the Strata server on this box, so an in-session GPU/Isaac window would
sever the session itself. Procedure for the author:

1. build a map-twin of `rl_coord_e45` the way `x1_adaptive_*` twins
   carry real terrain (scenario declares terrain/geom/blocks);
2. run the benchmark grid on the twin (CPU);
3. open the Isaac window yourself: `tmux kill-session -t strata`, run
   the Isaac replay per `RUN.md` (the e41c bracket: `tmux new -s strata
   -d ~/Strata/run-iq3_s.sh` to restore the server afterwards);
4. build/verify the Isaac manifest (`isaac/manifest.py`,
   `tools/e41_demo_manifest.py --build/--verify` pattern) — and label
   the clip LEVEL-2 LEDGER-DRIVEN PLAYBACK, never closed-loop.

HUMAN VISUAL INSPECTION: PENDING for every item above — the in-session
tooling has no image encoder; nothing here was eyeballed by the agent.
