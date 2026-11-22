#!/usr/bin/env bash
# THE one GPU-session command (the offline cycle, end to end):
#     tmux kill-session -t strata          # free the GPU FIRST
#     ./isaac/offline_batch.sh             # <- this file; NO interaction,
#                                          #    no Claude, no local model
#     tmux new -s strata -d ~/Strata/run-iq3_s.sh
#   ...model back, CPU analysis (safe with strata up):
#     python3 -I isaac/batch_check.py latest
# isaac/offline_batch.py drives isaac/render_playback.py (the proven
# renderer, unchanged) over the dirs PINNED in isaac/offline_batch.json;
# every failure/timeout/incomplete run is recorded in
# out/isaac_batch_<stamp>/summary.json, never swallowed.
# Deliberately NOT "set -e": one failed render must not strand the rest
# of the batch — the driver records failures instead. NEVER run this
# while strata owns the GPU; never run it from chat. The EULA
# acceptance lives HERE (the author's own launcher), same law as
# isaac/run.sh.
set -uo pipefail
cd "$(dirname "$0")/.."
export OMNI_KIT_ACCEPT_EULA=YES
exec python3 isaac/offline_batch.py "$@"
