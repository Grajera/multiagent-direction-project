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
#      THE Isaac process exit is captured OUTSIDE any pipe
#      (ISAAC_PROCESS_RC echoed into the log); a NONZERO rc ENDS the
#      window there — no tee/tail/cp/`|| say` may rename a dead
#      process into success (the author's 2026-12-01 failed attempt:
#      the old line piped through tee and CONTINUED, and the crash was
#      an ill-formed prim name — see DESIGN 12.9.19d post-mortem).
#      ROUND TWO (23:17 attempt): the python raised, printed
#      VISUAL_SESSION_FAILED, and STILL exited 0 — the installed
#      SimulationApp's fast-shutdown teardown terminates the process
#      inside its close() call with status 0 unless handed the rc via
#      close(exit_code=rc) (visual_playback now passes rc through;
#      pinned by its --self-check + the installed-source probe). Even
#      if a future build renames success again, the artifact gates
#      below refuse a success the files do not prove.
#   3. Strata BACK UP, verified, BEFORE anything CPU-side runs.
#   4. CPU, Strata up: locate the newest diag dir (must contain ALL
#      of report.json, report.md, meta.json AND events.jsonl — the
#      23:17 crash left an orphan png and none of them) -> DIAG_RECHECK
#      -> HUD_AUDIT -> copy
#      (cmp-verified byte-identical) to deliverables/entry41_diag/
#      <stamp>/ -> LABELED contact sheet -> print exact paths +
#      PENDING. Every step is green ONLY on its OWN rc=0 AND its named
#      verdict token in its log; anything else stops BEFORE the
#      WINDOW COMPLETE line. NO encode_video call ANYWHERE.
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
# --diag forces --cine + --offscreen and record OFF inside main()).
# THE EXIT-CODE LAW (the 2026-12-01 post-mortem, the author's item 7):
# the FIRST version of this line was
#     ./isaac/visual.sh ... | tee log || say "…will tell what survived"
# — a pipe whose status is TEE'S, and an `|| say` that CONTINUED the
# script after a dead Isaac process: a nonzero GPU-process exit was
# one shell gesture away from printing "WINDOW COMPLETE" over an empty
# dir. (isaac/visual.sh itself is clean — it ends in `exec python`, so
# its rc IS the python rc.) Now: NO pipe on the Isaac line, the rc is
# captured into VIS_RC on its own, echoed INTO the log, and a nonzero
# rc ends the window there — the EXIT trap still restores strata, and
# no audit, copy, sheet or COMPLETE line can run behind it.
say "DIAG window: ./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag"
./isaac/visual.sh out/x1_adaptive_live_v2_cut --diag \
    > "$LOGD/visual_diag.log" 2>&1
VIS_RC=$?
echo "ISAAC_PROCESS_RC=$VIS_RC" >> "$LOGD/visual_diag.log"
tail -6 "$LOGD/visual_diag.log"
say "visual --diag process exit: rc=$VIS_RC (single writer, no pipe — nothing downstream can rename it)"
if [ "$VIS_RC" -ne 0 ]; then
    say "VISUAL_DIAG_FAILED (rc=$VIS_RC) — the Isaac process exited NON-ZERO."
    say "NOTHING downstream runs: no recheck, no HUD audit, no copy, no"
    say "contact sheet, no WINDOW COMPLETE. The python traceback rides"
    say "the '[py stderr]' lines of $LOGD/visual_diag.log"
    say "(the EXIT trap restores strata BEFORE this exit — it already"
    say "did on the failed 2026-12-01 attempt: STRATA_VERIFIED_UP)."
    exit 1
fi

# ---- 3. strata back up, VERIFIED, before any CPU step
restore_strata
trap - EXIT

# ---- 4. CPU audits + accessible deliverables (strata up, no GPU).
# run_step NAME EXPECTED_TOKEN cmd... — a step is green ONLY when its
# OWN rc is 0 AND its named verdict line is in its log (the rc echo is
# written INTO the log, entry-40's law: a wrapper's exit is not the
# child's). Anything else stops the window BEFORE the COMPLETE line.
run_step() {
    local name=$1 tok=$2; shift 2
    "$@" > "$LOGD/$name.log" 2>&1
    local rc=$?
    echo "RC=$rc" >> "$LOGD/$name.log"
    tail -3 "$LOGD/$name.log"
    if [ "$rc" -ne 0 ] || ! grep -q "$tok" "$LOGD/$name.log"; then
        say "FAIL: $name (rc=$rc; verdict token '$tok' absent) — WINDOW"
        say "INCOMPLETE, nothing further runs. Read $LOGD/$name.log"
        exit 1
    fi
    say "  $name green: $(grep "$tok" "$LOGD/$name.log" | tail -1)"
}
NEW=$(ls -1dt out/x1_adaptive_live_v2_cut/isaac/diag_shots/*/ 2>/dev/null | head -1)
NEW=${NEW%/}
if [ -z "$NEW" ]; then
    say "NO diag dir found although the Isaac process exited 0 — the"
    say "process claimed success without producing evidence; treating"
    say "that as a FAILURE (a success line is not an artifact)"
    exit 1
fi
# EVERY required diagnostic artifact must EXIST, not just two of them
# (the 23:17 window wrote a dir holding ONE orphan png and no report,
# no meta, no events — the python died after rendering still #1):
for f in report.json report.md meta.json events.jsonl; do
    if [ ! -f "$NEW/$f" ]; then
        say "FAIL: $NEW holds no $f — the window wrote a dir but no"
        say "evidence; a success line is not an artifact. WINDOW INCOMPLETE"
        exit 1
    fi
done
say "diag dir: $NEW"
say "recheck (every stored number re-derived from the ledgers):"
run_step recheck DIAG_RECHECK_OK python3 -I tools/e41_diag_report.py "$NEW"
say "HUD audit (the burned-caption byte law rides the same rows):"
run_step hud_audit HUD_AUDIT_OK python3 -I tools/e41_hud_audit.py "$NEW"
DEST="deliverables/entry41_diag/$STAMP"
mkdir -p "$DEST"
cp -a "$NEW"/. "$DEST"/
say "copy verified byte-identical (a cp that copies nothing is not success):"
for f in report.json report.md meta.json events.jsonl; do
    if [ -f "$NEW/$f" ]; then
        cmp -s "$NEW/$f" "$DEST/$f" \
            || { say "FAIL: $f differs between $NEW and $DEST"; exit 1; }
    fi
done
say "  report.json/report.md/meta.json/events.jsonl cmp-clean"
say "contact sheet (labeled mosaic; self-check proves label ink IN bytes):"
run_step contact_sheet CONTACT_SHEET_OK \
    python3 -I tools/e41_diag_contact_sheet.py "$NEW" \
    --out "$DEST/contact_sheet.png"
# a printed verdict token is not an ARTIFACT — the sheet files must
# exist and be non-empty before anything counts as complete:
for f in contact_sheet.png contact_sheet.meta.json; do
    if [ ! -s "$DEST/$f" ]; then
        say "FAIL: $DEST has no non-empty $f — the step printed its"
        say "token but wrote nothing; WINDOW INCOMPLETE"
        exit 1
    fi
done
# BRIEF COMPLETION = FIVE valid diagnostic stills. A partial batch is
# an honest STATE (report.json names every refusal and why) but it is
# NOT this window's success: zero-or-more was the old gate, and the
# 23:17 attempt would have passed "at least one still" with an orphan
# png while the audit chain never ran.
NSHOTS=$(find "$DEST" -maxdepth 1 -name '*.png' ! -name 'contact_sheet*' | wc -l)
if [ "$NSHOTS" -ne 5 ]; then
    say "FAIL: $NSHOTS/5 stills in $DEST — this brief's completion is"
    say "FIVE valid diagnostic PNGs for human inspection; report.json"
    say "names the refusals, but a partial batch never reaches the"
    say "ChatGPT upload as done. WINDOW INCOMPLETE"
    exit 1
fi
say "=============================================================="
say "ARTIFACTS (accessible): $DEST/"
say "  contact_sheet.png + contact_sheet.meta.json   <- upload FIRST"
say "  stills present: $NSHOTS/5 (report.json + report.md name any"
say "  refusal and why — a refusal is the honest state, never a stand-in)"
say "  $(find "$DEST" -maxdepth 1 -name '*.png' ! -name 'contact_sheet*' | sort | tr '\n' ' ')"
say "  report.md report.json meta.json events.jsonl"
say "=============================================================="
say "WINDOW COMPLETE — strata up: $(tmux has-session -t strata 2>/dev/null && echo yes)"
say "NO FINAL VIDEO RENDERED (brief item 8) — no encode_video call exists"
say "in this window. HUMAN VISUAL INSPECTION: PENDING — upload the sheet"
say "+ stills to ChatGPT; the author's feedback decides the corrections;"
say "only THEN is the final video render authorized."
