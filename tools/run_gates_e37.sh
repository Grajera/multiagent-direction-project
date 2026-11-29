#!/bin/bash
# entry-37 gate battery (RUN.md's layer self-checks + the RL-thread
# gates + every isaac CPU gate — none of whose files entry 37
# touched; the isaac run PROVES they are unchanged). CPU-only; no
# GPU; the pxr law-check runs in-memory with strata semantics
# preserved (RUN.md). Full outputs logged; verdict lines printed.
cd "$(dirname "$0")/.."
G="out/gates_e37_$(date +%Y%m%d).log"
: > "$G"

echo "== src layer gates" >> "$G"
for m in world comms rollout capability agent uav c2 authority \
         run_mission policy observe check; do
  echo "== src/$m.py" >> "$G"
  python3 -I "src/$m.py" >> "$G" 2>&1
done

echo "== RL-thread gates (bare python)" >> "$G"
for t in rl_experiment rl_train rl_b_probe rl_energy_audit; do
  echo "== tools/$t.py --self-check" >> "$G"
  python3 -I "tools/$t.py" --self-check >> "$G" 2>&1
done

echo "== isaac CPU gates (files UNTOUCHED by entry 37)" >> "$G"
run () { echo "== $*" >> "$G"; "$@" >> "$G" 2>&1; }
run python3 -I isaac/manifest.py
run python3 -I isaac/pixel_audit.py
run python3 -I isaac/isaac_observations.py
run python3 -I isaac/offline_batch.py --self-check
run python3 -I isaac/batch_check.py --self-check
run /home/michael/projects/Class/FinalProject/.venv-isaaclab/bin/python \
    isaac/render_playback.py --law-check
run python3 -I isaac/replay_law.py
run python3 isaac/visual_playback.py --self-check
run python3 isaac/visual_playback.py --ui-check
run python3 isaac/visual_playback.py --stream-check
# (entry-37 gate-log correction: --gfx-check EXECUTES pxr calls —
# bare python has no pxr; the gate itself says so. Run it with the
# batch's pxr-only venv python, same as --law-check. The FIRST e37
# battery line shows the FAIL it replaces.)
run /home/michael/projects/Class/FinalProject/.venv-isaaclab/bin/python \
    isaac/visual_playback.py --gfx-check
run python3 -I isaac/encode_video.py --self-check
run python3 -I isaac/presentation.py
run python3 -I isaac/live_seam.py

if [ "${E37_SKIP_PPO:-0}" = 0 ]; then
  echo "== rl_ppo --self-check (venv, LONG: trains tiny runs)" >> "$G"
  .venv-rl/bin/python3 tools/rl_ppo.py --self-check >> "$G" 2>&1
fi

echo
grep -nE "_CHECK_OK \([0-9]+ items\)|LAW_CHECK_OK|_OK \([0-9]+ items\)|CHECK_FAILED|FAILED|Traceback|Error" "$G"
