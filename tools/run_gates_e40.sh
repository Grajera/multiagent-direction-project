#!/bin/bash
# entry-40 CLOSE battery. Entry 40 moved: FOUR new scenario yamls,
# tests/test_rl_e2v.py, and FIVE new tools (rl_e40_cert,
# rl_e40_report, rl_e40_figures, rl_e40_figcheck, run_* shells) —
# src/ and isaac/ are UNTOUCHED, so the src + isaac sections here are
# a RE-PROOF that nothing moved (same lists as entry 38's committed
# battery). The RL section adds this entry's gates: rl_e40_cert
# RE-DERIVED from the committed cert rows (facts re-checked, zero
# sim), rl_e40_report --self-check (exact-stats identities), and the
# energy audit's real gate (its DEFAULT run, entry-38 correction
# riding). Sequential SINGLE writer (entry-37 log incident). Run
# AFTER the training pool and the grids finish — it competes for
# cores with neither. CPU-only; GPU NEVER; Strata NEVER touched.
cd "$(dirname "$0")/.."
G="out/gates_e40_$(date +%Y%m%d)${E40_LOG_SUFFIX:-}.log"
                                    # ^ suffix var ADDED after the
                                    # first run's log was spoiled by
                                    # TWO CONCURRENT batteries writing
                                    # it (my process-watch raced the
                                    # >120 s energy audit into a
                                    # duplicate chain — entry-37's
                                    # double-writer incident rhyme;
                                    # the spoiled log rides as
                                    # *_interleaved_incident.log)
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
echo "== rl_e40_cert (RE-DERIVE the 25 cert facts from the COMMITTED" >> "$G"
echo "   cert rows — zero sim re-run; the e100 M-death fact included)" >> "$G"
python3 -I tools/rl_e40_cert.py --manifest out/e40_cert_dirs.txt \
  >> "$G" 2>&1
echo "== rl_e40_report --self-check (exact stats machinery, grid-" >> "$G"
echo "   independent identities)" >> "$G"
python3 -I tools/rl_e40_report.py --self-check >> "$G" 2>&1
echo "== rl_energy_audit (default run: its real gate — BARE VENV" >> "$G"
echo "   python; entry-38 correction rides verbatim)" >> "$G"
.venv-rl/bin/python3 tools/rl_energy_audit.py >> "$G" 2>&1

echo "== isaac CPU gates (files UNTOUCHED by entry 40)" >> "$G"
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

if [ "${E40_SKIP_PPO:-0}" = 0 ]; then
  echo "== rl_ppo --self-check (venv, LONG: trains tiny runs in" >> "$G"
  echo "   TEMP dirs — new checkpoints CANNOT shift its verdict)" >> "$G"
  .venv-rl/bin/python3 tools/rl_ppo.py --self-check >> "$G" 2>&1
fi

echo
grep -nE "_CHECK_OK \([0-9]+ items\)|_OK \([0-9]+ items\)|CERT_OK \([0-9]+ items\)|SELFCHECK_OK|CHECK_FAILED|_FAILED|Traceback|Error" "$G"
