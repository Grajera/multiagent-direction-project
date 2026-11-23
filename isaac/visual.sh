#!/usr/bin/env bash
# THE one VISUAL-mode command (level-2 playback made visible — author-run,
# NEVER from chat, only in a Strata-down window):
#     tmux kill-session -t strata           # free the GPU FIRST
#     ./isaac/visual.sh out/<dir>           # <- this file; no Claude, no
#                                           #    local model; a WINDOW opens
#     ./isaac/visual.sh out/<dir> --stream  # ... AND WebRTC-serves the
#                                           #    framebuffer (SSH eyes: the
#                                           #    NVIDIA Streaming Client
#                                           #    connects; starts PAUSED)
#     tmux new -s strata -d ~/Strata/run-iq3_s.sh
# The out dir must be PREPPED first (CPU, model up):
#     python3 -I isaac/manifest.py out/<dir>
# BEFORE burning the GPU window, the CPU guards (all run with strata UP;
# the second uses THIS venv's python — pxr only, it never launches Isaac):
#     python3 isaac/visual_playback.py --ui-check
#     python3 isaac/visual_playback.py --stream-check
#     "$VENV/bin/python" isaac/visual_playback.py --gfx-check
# visual_playback.py PREFLIGHTS that (the Mission load happens BEFORE any
# GPU work) and refuses a dir with no isaac_manifest.json — no window on a
# broken story. The HEADLESS batch mode for automated validation is the
# other mode, untouched: ./isaac/offline_batch.sh. This window is for
# WATCHING (see RUN.md's Isaac section for what it honestly shows:
# PLAYBACK of decisions made headless — NOT live agent control).
# The EULA acceptance lives HERE (the author's own launcher), same law
# as isaac/run.sh and isaac/offline_batch.sh. set -uo pipefail; this
# launcher runs ONE process, so no continue-on-failure semantics needed.
set -uo pipefail
cd "$(dirname "$0")/.."
export OMNI_KIT_ACCEPT_EULA=YES
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
exec "$VENV/bin/python" isaac/visual_playback.py "$@"
