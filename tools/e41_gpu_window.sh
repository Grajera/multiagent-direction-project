#!/usr/bin/env bash
# entry 41 (DESIGN 12.9.19 phase 4) — THE author-side GPU window, ONE
# command, trap-guarded so Strata NEVER stays down.
#
# WHY author-side (this is a FACT, not a cover story): on this box the
# agent conversation itself is served by Strata (model
# qwen3.8-flash-next-iq3_s = ~/Strata/run-iq3_s.sh; the tmux pane shows
# this session's own "[strata] writing a tool call" lines). Killing
# Strata from inside the conversation would interrupt an ACTIVE
# request — the session's own — and sever the agent before the
# restore step could run. The brief's own laws decide it: "check that
# Strata is idle (do not interrupt active requests)" and "Do not claim
# GPU execution or successful Isaac capture unless it actually
# happened". So: the CPU side (this entry) PREPARES and HANDS OVER;
# only the author's own terminal pulls the trigger. isaac/run.sh,
# isaac/offline_batch.sh and isaac/visual.sh say the same, in their
# own headers, about who starts an Isaac process.
#
# WHAT THIS SCRIPT DOES, in order, logging EVERYTHING to
# out/e41_gpu_window_<stamp>/window.log (single writer — the
# interleaved-log incident law):
#   0. refuse to start unless Strata is UP and healthy (probe) and no
#      other Isaac process is running; snapshot tmux/GPU state;
#   1. kill the strata tmux session (documented, reversible: same
#      command RUN.md has always printed);
#   2. TRAP: any exit after this point RE-STARTS strata and probes it
#      (never leave Strata stopped because rendering failed);
#   3. the ONE owed targeted probe (entry 29 debt): render_playback
#      --probe on the dead-render-product capture, writes ONLY
#      out/render_probe_* (RUN.md line ~3801);
#   4. ./isaac/offline_batch.sh --only x1_adaptive_live (stage-B
#      re-render of the ten live dirs);
#   5. ./isaac/visual.sh --offscreen --record on the THREE D2 story
#      dirs (base, v2_cut, v2_blind_r) — headless review recordings,
#      NO display needed (entry 41's --offscreen mode);
#   6. restart strata + verify (the trap also fires on any earlier
#      abort); then the CPU aftermath chain (observations x10,
#      packages x10, batch_check latest) runs WITH strata back up.
#   Prints the exact reproduce lines with every verdict line beside
#   them; NOTHING here re-pins or mutates a digest.
set -uo pipefail
cd "$(dirname "$0")/.."
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
STAMP=$(date +%Y%m%d_%H%M%S)
LOGD="out/e41_gpu_window_$STAMP"
mkdir -p "$LOGD"
LOG="$LOGD/window.log"
exec > >(tee -a "$LOG") 2>&1
say() { echo "[$(date +%H:%M:%S)] $*"; }

say "e41 GPU window — log single writer: $LOG"

# ---- HARD GUARD: this script KILLS the model server that serves the
# agent conversations ON THIS BOX (model qwen3.8-flash-next-iq3_s =
# run-iq3_s.sh). An agent session that runs it severs its own next
# inference call. A guard that only checks "is strata healthy" PASSES
# in exactly the wrong place — the agent's own session IS healthy and
# IS the requester. So execution requires a deliberate author opt-in:
if [ "${E41_AUTHOR_WINDOW:-}" != "yes" ]; then
    say "REFUSED: E41_AUTHOR_WINDOW=yes is not set. This window stops"
    say "the server serving this machine's agent sessions. Run it ONLY"
    say "from the AUTHOR's own terminal, interactively:"
    say "  E41_AUTHOR_WINDOW=yes tools/e41_gpu_window.sh"
    exit 1
fi

# ---- 0. preflight, BEFORE any kill (fail cheap while Strata is up)
if ! tmux has-session -t strata 2>/dev/null; then
    say "ABORT: no strata session to preserve — refusing (state unknown)"
    exit 1
fi
if pgrep -f "isaacsim|kit -/apps" >/dev/null; then
    say "ABORT: an Isaac process is ALREADY running — do not stack sessions"
    exit 1
fi
PROBE=$(curl -s -m 120 localhost:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen3.8-flash-next-iq3_s","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":8,"temperature":0}')
if ! echo "$PROBE" | grep -q '"content"'; then
    say "ABORT: Strata probe FAILED — do not kill a server that is not answering; investigate first"
    exit 1
fi
say "preflight probe OK: $(echo "$PROBE" | python3 -c 'import sys,json; print(json.load(sys.stdin)["choices"][0]["message"]["content"])')"
nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_before.txt"
say "GPU before:"; cat "$LOGD/gpu_before.txt"

STRATA_UP=1
restore_strata() {
    if [ "$STRATA_UP" = "0" ]; then
        say "RESTORE (trap): restarting strata NOW — it never stays down"
        tmux new -s strata -d ~/Strata/run-iq3_s.sh
        sleep 30
        for i in 1 2 3 4 5 6; do
            if curl -s -m 120 localhost:8080/v1/chat/completions \
              -H 'Content-Type: application/json' \
              -d '{"model":"qwen3.8-flash-next-iq3_s","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":8,"temperature":0}' \
              | grep -q '"content"'; then
                say "STRATA_VERIFIED_UP (probe healthy)"
                STRATA_UP=1
                return
            fi
            say "restore probe retry $i (server still warming)"
            sleep 30
        done
        say "STRATA_RESTORE_UNVERIFIED — the session was RE-STARTED but the probe never answered: CHECK BY HAND: tmux attach -t strata"
    fi
}
trap 'say "WINDOW ABORTED (rc $?)"; restore_strata; say "post-abort: strata status above; nothing else ran"' EXIT

# ---- 1. stop Strata (author's own documented command)
say "stopping strata (GPU window begins)"
tmux kill-session -t strata
STRATA_UP=0
sleep 5
nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_freed.txt"
say "GPU freed:"; cat "$LOGD/gpu_freed.txt"

# ---- 2. the ONE owed targeted probe (entry 29 debt; writes only out/render_probe_*)
say "targeted probe: the dead render feed capture (debt since entry 29)"
"$VENV/bin/python" isaac/render_playback.py out/x1_adaptive_live_cam2_d0 \
    --probe --probe-capture rover_b/crash_w_t00243.00.png \
    2>&1 | tee "$LOGD/render_probe.log" || say "PROBE exited non-zero — record stands, gate will judge"

# ---- 3. stage-B re-render: the ten live dirs
say "offline batch --only x1_adaptive_live"
./isaac/offline_batch.sh --only x1_adaptive_live 2>&1 | tee "$LOGD/offline_batch.log" || say "offline_batch exited non-zero — batch_check will judge"

# ---- 4. the D2 story recordings, OFFSCREEN (no display needed)
for d in x1_adaptive_base_20261122_134046 x1_adaptive_live_v2_cut x1_adaptive_live_v2_blind_r; do
    say "offscreen recording: $d"
    ./isaac/visual.sh "out/$d" --offscreen --record --speed 10 \
        2>&1 | tee "$LOGD/visual_$d.log" || say "visual session for $d exited non-zero — the meta.json clean_exit law will tell whether it ended or was cut"
done

# ---- 5. Strata BACK UP, verified, BEFORE the CPU aftermath
restore_strata

# ---- 6. CPU aftermath (strata up; safe)
say "batch_check latest"
python3 -I isaac/batch_check.py latest 2>&1 | tee "$LOGD/batch_check.log" | tail -3
say "isaac_observations x10"
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d0 2>&1 | tail -1
python3 -I isaac/isaac_observations.py out/x1_adaptive_live_d10 2>&1 | tail -1
for c in cam2_d0 cam2_blind_r cam2_blind_u cam2_blind_both v2_d0 v2_blind_r v2_delay_u v2_cut; do
    python3 -I isaac/isaac_observations.py "out/x1_adaptive_live_$c" 2>&1 | tail -1
done
say "experiment_package x10 (exit 0 ONLY after a good render — that is by design)"
python3 -I tools/experiment_package.py out/x1_adaptive_live_d0 out/x1_adaptive_live_d10 2>&1 | tail -2
python3 -I tools/experiment_package.py out/x1_adaptive_live_cam2_d0 out/x1_adaptive_live_cam2_blind_r out/x1_adaptive_live_cam2_blind_u out/x1_adaptive_live_cam2_blind_both out/x1_adaptive_live_v2_d0 out/x1_adaptive_live_v2_blind_r out/x1_adaptive_live_v2_delay_u out/x1_adaptive_live_v2_cut 2>&1 | tail -2

trap - EXIT
say "WINDOW COMPLETE — strata up: $(tmux has-session -t strata 2>&1 && echo yes)"
say "after this, the CPU ENCODE side (with strata up, no GPU):"
say "  \$VENV/bin/python isaac/encode_video.py <the new visual_recording dirs> --present --hud"
say "  python3 -I tools/e41_hud_audit.py <those dirs>   # HUD_AUDIT_OK expected: fresh rows match the CURRENT law"
