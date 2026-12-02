#!/usr/bin/env bash
# entry 41c (DESIGN 12.9.19d) — the ONE author-guarded GPU window that
# produces the FIVE DIAGNOSTIC STILLS the 2026-12-01 brief asks for
# (overview / UAV / camera-rover / push-rover / crash-site close-ups),
# then runs every CPU auditor on them and stages an accessible
# deliverables dir for the author's ChatGPT upload. NO video is
# encoded — brief item 8: the final video WAITS for human feedback on
# these stills.
#
# WHY author-side (unchanged law, restated because it binds): Strata
# serves THIS machine's agent sessions — a kill from inside a session
# interrupts an ACTIVE request (the agent's own). The preflight gates
# below run ALL 41c code CPU-side with Strata UP; only the author's
# own terminal pulls the GPU trigger.
#
# ONE command, trap-guarded so Strata NEVER stays down:
#   E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh
#
# ORDER (single writer -> out/e41c_diag_window_<stamp>/window.log):
#   0. hard author guard + EIGHT CPU preflights, Strata UP (an API
#      typo must never cost a GPU minute — the --gfx-check law):
#        CINE_LAW / DIAG_LAW / VISUAL_PLAYBACK --self-check, --ui-check,
#        --gfx-check (venv pxr, no Isaac), DIAG_RECHECK --self-check,
#        CONTACT_SHEET --self-check, HUD_AUDIT --self-check
#      then pre-kill probes (strata session present + answering; no
#      Isaac already up).
#   1. stop Strata; the TRAP re-starts + probe-verifies it on ANY exit.
#   2. THE window: ./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag
#      (one Isaac session, five STATES of the --cine camera at
#      event-plan times; --diag forces --cine + --offscreen and turns
#      recording OFF — no mission mp4 is produced by this process).
#   3. Strata BACK UP, verified, BEFORE anything CPU-side runs.
#   4. CPU, Strata up: locate the newest diag dir -> DIAG_RECHECK
#      (re-derives every stored number from the ledgers) -> HUD_AUDIT
#      (the burned-caption byte law) -> copy stills + reports to
#      deliverables/entry41_diag/<stamp>/ -> LABELED contact sheet ->
#      print exact paths + PENDING. NO encode_video call ANYWHERE.
set -uo pipefail
cd "$(dirname "$0")/.."
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
STAMP=$(date +%Y%m%d_%H%M%S)
LOGD="out/e41c_diag_window_$STAMP"
mkdir -p "$LOGD"
LOG="$LOGD/window.log"
exec > >(tee -a "$LOG") 2>&1
say() { echo "[$(date +%H:%M:%S)] $*"; }

say "e41c diag GPU window — log single writer: $LOG"

if [ "${E41C_AUTHOR_WINDOW:-}" != "yes" ]; then
    say "REFUSED: E41C_AUTHOR_WINDOW=yes is not set. This window stops"
    say "the server serving this machine's agent sessions. Run it ONLY"
    say "from the AUTHOR's own terminal, interactively:"
    say "  E41C_AUTHOR_WINDOW=yes tools/e41c_diag_window.sh"
    say "(in a Claude Code session, prefix the line with '!' to run it"
    say " in-session as the author's own command.)"
    exit 1
fi

pf() {  # name, command... — any preflight failure aborts BEFORE any kill
    local name=$1; shift
    say "preflight $name"
    if ! "$@" > "$LOGD/preflight_${name}.log" 2>&1; then
        say "ABORT: preflight $name FAILED — see $LOGD/preflight_${name}.log"
        say "nothing was killed; Strata is untouched"
        exit 1
    fi
    say "  $(tail -1 "$LOGD/preflight_${name}.log")"
}
pf A python3 -I isaac/cine_law.py --self-check
pf B python3 -I isaac/diag_law.py --self-check
pf C python3 isaac/visual_playback.py --self-check
pf D python3 isaac/visual_playback.py --ui-check
pf E "$VENV/bin/python" isaac/visual_playback.py --gfx-check
pf F python3 -I tools/e41_diag_report.py --self-check
pf G python3 -I tools/e41_diag_contact_sheet.py --self-check
pf H python3 -I tools/e41_hud_audit.py --self-check
say "all eight CPU preflights green — the GPU minute is now worth buying"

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
    say "ABORT: Strata probe FAILED — do not kill a server that is not answering"
    exit 1
fi
say "pre-kill probes OK"
nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_before.txt"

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
        say "STRATA_RESTORE_UNVERIFIED — re-STARTED but probe never answered: CHECK BY HAND: tmux attach -t strata"
    fi
}
trap 'say "WINDOW ABORTED (rc $?)"; restore_strata; say "post-abort: strata status above"' EXIT

# ---- 1. stop Strata (author's documented command)
say "stopping strata (GPU window begins)"
tmux kill-session -t strata
STRATA_UP=0
sleep 5

# ---- 2. THE five-still diagnostic window (no recording, no encode —
# --diag forces --cine + --offscreen and record OFF inside main())
say "DIAG window: ./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag"
./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag 2>&1 \
    | tee "$LOGD/visual_diag.log" \
    || say "visual --diag exited non-zero — meta.json clean_exit + the recheck below will tell what survived"

# ---- 3. strata back up, VERIFIED, before any CPU step
restore_strata
trap - EXIT

# ---- 4. CPU audits + accessible deliverables (strata up, no GPU)
NEW=$(ls -1dt out/x1_adaptive_live_v2_cut/isaac/diag_shots/*/ 2>/dev/null | head -1)
NEW=${NEW%/}
if [ -z "$NEW" ]; then
    say "NO diag dir found — the window produced nothing; ending"
    exit 1
fi
say "diag dir: $NEW"
say "recheck (every stored number re-derived from the ledgers):"
python3 -I tools/e41_diag_report.py "$NEW" 2>&1 | tee "$LOGD/recheck.log" | tail -3
say "HUD audit (the burned-caption byte law rides the same rows):"
python3 -I tools/e41_hud_audit.py "$NEW" 2>&1 | tee "$LOGD/hud_audit.log" | tail -3
DEST="deliverables/entry41_diag/$STAMP"
mkdir -p "$DEST"
cp -a "$NEW"/. "$DEST"/
say "contact sheet (labeled mosaic; self-check proves label ink IN bytes):"
python3 -I tools/e41_diag_contact_sheet.py "$NEW" \
    --out "$DEST/contact_sheet.png" 2>&1 | tee "$LOGD/contact_sheet.log" | tail -2
say "=============================================================="
say "ARTIFACTS (accessible): $DEST/"
say "  contact_sheet.png + contact_sheet.meta.json   <- upload FIRST"
say "  $(ls "$DEST"/*.png | grep -v contact | tr '\n' ' ')"
say "  report.md report.json meta.json events.jsonl"
say "=============================================================="
say "WINDOW COMPLETE — strata up: $(tmux has-session -t strata 2>/dev/null && echo yes)"
say "NO FINAL VIDEO RENDERED (brief item 8) — no encode_video call exists"
say "in this window. HUMAN VISUAL INSPECTION: PENDING — upload the sheet"
say "+ stills to ChatGPT; the author's feedback decides the corrections;"
say "only THEN is the final video render authorized."
