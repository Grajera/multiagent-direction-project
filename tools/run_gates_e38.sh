#!/bin/bash
# entry-38 gate battery — THE CLASS-SUBMISSION FINALIZATION CLOSE.
# Entry 38 touches NO src/isaac/tools CODE (docs + deliverables only,
# plus the class-report tail repair), so this battery is a RE-PROOF
# that nothing moved: RUN.md's layer self-checks + the RL-thread
# gates + every isaac CPU gate + the class-critical rl_ppo
# --self-check (the Gymnasium env + PPO seam gate). CPU-only; no
# GPU; sequential single writer to ONE log (the entry-37 gate-log
# incident — a DUPLICATE writer interleaving the PPO section — is
# respected by construction: this script is the ONLY writer).
cd "$(dirname "$0")/.."
G="out/gates_e38_$(date +%Y%m%d).log"
: > "$G"

echo "== src layer gates" >> "$G"
for m in world comms rollout capability agent uav c2 authority \
         run_mission policy observe check; do
  echo "== src/$m.py" >> "$G"
  python3 -I "src/$m.py" >> "$G" 2>&1
done

echo "== RL-thread gates (bare python)" >> "$G"
for t in rl_experiment rl_train rl_b_probe; do
  echo "== tools/$t.py --self-check" >> "$G"
  python3 -I "tools/$t.py" --self-check >> "$G" 2>&1
done
# ENTRY-38 AUDIT FINDING (carried, not silent): the entry-37 script
# ran rl_energy_audit with --self-check — the tool has NO
# --self-check flag (usage: --evidence/--out); the committed
# gates_e37 log carries the same harmless argparse error (lines
# 375-377) that the verdict-grep never surfaced. The audit's REAL
# gate is its DEFAULT run: RL_ENERGY_AUDIT_OK (5), which re-runs
# entry 34's 100 rows byte-identical. It runs correctly here.
echo "== rl_energy_audit (default run: its real gate; BARE VENV python —" >> "$G"
echo "   its docstring says so; the entry-38 attempt-1 used python3 -I" >> "$G"
echo "   (copied from RUN.md's wrong reproduce line) and ImportError'd on" >> "$G"
echo "   the ppo arms; corrected here AND in RUN.md/report §9" >> "$G"
.venv-rl/bin/python3 tools/rl_energy_audit.py >> "$G" 2>&1

echo "== isaac CPU gates (files UNTOUCHED by entry 38)" >> "$G"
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
run /home/michael/projects/Class/FinalProject/.venv-isaaclab/bin/python \
    isaac/visual_playback.py --gfx-check
run python3 -I isaac/encode_video.py --self-check
run python3 -I isaac/presentation.py
run python3 -I isaac/live_seam.py

if [ "${E38_SKIP_PPO:-0}" = 0 ]; then
  echo "== rl_ppo --self-check (venv, LONG: trains tiny runs)" >> "$G"
  .venv-rl/bin/python3 tools/rl_ppo.py --self-check >> "$G" 2>&1
fi

echo
grep -nE "_CHECK_OK \([0-9]+ items\)|LAW_CHECK_OK|_OK \([0-9]+ items\)|CHECK_FAILED|FAILED|Traceback|Error" "$G"
