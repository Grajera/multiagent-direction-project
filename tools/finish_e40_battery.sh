#!/bin/bash
# entry-40 close battery — REMAINDER (the original chain died at the
# rl_energy_audit header with an EMPTY audit section — a CHAIN
# INCIDENT recorded here and in the log: nothing quoted rides an
# interrupted run; this script re-executes the remaining sections
# ONCE, cleanly, appending to the SAME log with an in-log correction
# note — the entry-37/38 precedent for truncating-and-re-executing a
# section). The sections BEFORE the energy audit (src gates, RL
# self-checks, cert re-derivation, report self-check) are GREEN and
# NOT re-run — their verdicts are already in the log, single-writer.
cd "$(dirname "$0")/.."
G=$(ls out/gates_e40_*.log | head -1)
{
echo
echo "== CORRECTION (in-log): the chain that ran this battery died"
echo "   at the rl_energy_audit header (empty section, zero output);"
echo "   everything above is complete and UNCHANGED. Sections below"
echo "   re-executed ONCE via tools/finish_e40_battery.sh. Recorded,"
echo "   never silent (entry-37/38 chain-incident precedent)."
echo
echo "== rl_energy_audit (default run: its real gate — BARE VENV"
echo "   python; entry-38 correction rides verbatim)"
} >> "$G"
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

echo "== rl_ppo --self-check (venv, LONG: trains tiny runs in" >> "$G"
echo "   TEMP dirs — new checkpoints CANNOT shift its verdict)" >> "$G"
.venv-rl/bin/python3 tools/rl_ppo.py --self-check >> "$G" 2>&1

echo
grep -nE "_CHECK_OK \([0-9]+ items\)|_OK \([0-9]+ items\)|CERT_OK \([0-9]+ items\)|SELFCHECK_OK|CHECK_FAILED|_FAILED|Traceback|Error" "$G"
