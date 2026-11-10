#!/usr/bin/env bash
# Isaac run policy (inherited verbatim from the baseline's run.sh):
# this box runs Strata continuously (~15.2/16.3 GB VRAM), and the
# AUTHOR launches Isaac only in a Strata-down window:
#     tmux kill-session -t strata
#     ./isaac/run.sh out/<stamp>
#     tmux new -s strata -d ~/Strata/run-iq3_s.sh
# The EULA acceptance below is the AUTHOR's decision, made in this file
# and nowhere else: the CPU gates (isaac/manifest.py, isaac/pixel_audit.py)
# never import isaacsim and need no EULA. Never run this from chat.
set -euo pipefail
cd "$(dirname "$0")/.."
export OMNI_KIT_ACCEPT_EULA=YES
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
exec "$VENV/bin/python" isaac/render_playback.py "$@"
