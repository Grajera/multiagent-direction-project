#!/usr/bin/env bash
# ENTRY 8F — the LOCAL stage-b spectator recording window, ONE author
# command, trap-guarded so Basalt NEVER stays down. (Presentation Asset
# 8F: harden the 8E window after the 2026-12-05 11:17 incident; CPU
# prep unchanged: tools/e8e_prep_check.py, out/e8e_prep/ OK.)
#
# WHY author-side (FACT, not cover story): on this box the agent
# conversation itself is served by Basalt —
#   tmux session "basalt": an interactive shell whose foreground child is
#     ~/Basalt/run-basalt.sh -> bin/basalt serve
#       -> .venv/bin/python -m serve.server --engine-bin .../bin/basalt
#          --config basalt_config.json  (:8080)
#       -> child engine bin/basalt --serve --model
#          Qwen3.8-FN-GSQ-RCO-IQ3_S-v2.basalt (~14.9/16.3 GiB VRAM)
#          alias qwen3.8-flash-next-iq3_s
# Stopping Basalt from inside a conversation would sever that
# conversation's own next inference call mid-window. So the CPU side
# PREPARED and HANDS OVER; only the author's terminal pulls the trigger.
#
# THE 8F FIXES, from the 2026-12-05 11:17 incident (window log
# out/e8e_window_20261205_111706: render SUCCEEDED, restore FAILED —
# "duplicate session: basalt", 40 failed probes, BASALT stayed down ~23
# min until the author re-ran the launcher BY HAND in the idle session):
#   1. the stop's Ctrl-C kills the FOREGROUND GROUP inside the basalt
#      pane — the pane's login SHELL survives (proven live: pane pid
#      898809 stayed). The 8E restore then did `tmux new-session -d -s
#      basalt` -> duplicate session -> nothing restarted. THE FRESH-
#      SESSION LAW (author decision 2026-12-05, replacing an earlier
#      decision tree): the `basalt` session is owned by THIS workflow,
#      so stop ALWAYS terminates it (idempotent kill-session, leftover
#      panes printed first), stop is CONFIRMED (engine gone + :8080
#      refused) before any render, and restore ALWAYS creates exactly
#      ONE fresh `basalt` session running ~/Basalt/run-basalt.sh —
#      never reuses an idle shell, never respawns a pane, and replaces
#      a manual restart made during the window (exact pids first, then
#      the fresh session). The same fresh-session law runs on every
#      failure/interrupt via the traps.
#   2. cleanup is limited to processes THIS WINDOW owns: Isaac runs are
#      launched under their own process group (set -m) and only that
#      PGID is ever TERM'd/KILL'd. The old broad `pkill -f
#      "isaacsim|kit -/apps"` could hit unrelated readers (a tail on a
#      kit log matches "isaacsim"); such patterns are now DETECTION AND
#      REPORTING ONLY, never a kill target. Basalt escalation kills
#      EXACT pids from a path-anchored pattern (serve\.server
#      --engine-bin|bin/basalt (serve|--serve)), prints them first, and
#      can never match this wrapper, tmux, Sunshine, ollama, or GNOME.
#   3. the RAM guard can no longer "wait and then reload anyway": a
#      model reload while Kit holds its ~51 GiB RSS is an OOM class, so
#      restore ALWAYS waits for our Isaac PGIDs to exit first — including
#      the trap path (Ctrl+C mid-render now kills OUR isaac group, then
#      restores, in that order).
#   4. flock -n on out/e8e_render.lock: two simultaneous windows cannot
#      stack (the second refuses while the first holds the lock).
#   5. the health/verify probes PARSE the chat response (a content that
#      is null is NOT "answering" — the 8E grep of the raw string passed
#      even the odd 'content: "None"' incident case; now a str is
#      required and its repr is logged).
#   6. traps on EXIT/INT/TERM/HUP all run ONE idempotent finalize():
#      kill our Isaac groups -> wait -> restore+verify Basalt. The log
#      tee is setsid'd so Ctrl+C cannot kill the log writer mid-trap.
#
# HOW TO RUN IT (independent of the Claude session BY CONSTRUCTION —
# the script is pure bash + isaac; once Basalt is down this session may
# error/retry, the script does not care, and when the server comes back
# the session's next call simply succeeds again):
#   from the AUTHOR's own terminal (ANY terminal, SSH fine):
#     tmux new-session -d -s e8e_render \
#       'cd /home/michael/projects/multiagent-direction-project && \
#        E8E_AUTHOR_WINDOW=yes E8E_DIRS=<space-separated run dirs> \
#        E8E_PRESENT_LIGHT=800 bash tools/e8e_local_spectator_window.sh'
#   then watch:  tmux attach -t e8e_render   (detach: C-b d)
#   Env knobs: E8E_DIRS (default: BOTH pinned stage-b runs), E8E_SPEED
#   (default 10 sim-s per real-s -> a 300 s mission in ~30 real s),
#   E8E_PRESENT_LIGHT (author's viewer-aid lighting, e.g. 800 lux dome;
#   absent = evidence lighting only), E8E_CINE (entry 8G: =yes adds the
#   cinematic viewer path — recognizable robot bodies + event-cut
#   review cam; absent = the overhead-only window, byte-identical to
#   8E/8F), E8E_CINE_DT (nominal SIM s between --cine frames; visual.
#   sh default 0.5 = ~600 frames for a 300 s mission -> use e.g. 2 for
#   a short preview), E8E_CINE_INTERVAL (entry 8N: "T0:T1" SIM seconds
#   — a PRESENTATION window ON the playback, e.g. 0:150; the 300 s
#   data, the sidecar and the HUD denominator stay FULL and meta
#   records the interval; ABSENT = the full mission plays, nothing
#   auto-cuts at 60 s), E8E_FOLLOW (ASSET 8W: an AGENT NAME switches
#   the window to ONE continuous hover-follow camera — isaac/
#   follow_law, the author's answer to "jittery, confusing cuts,
#   robots too small" — over E8E_FOLLOW_INTERVAL "T0:T1" SIM s at
#   E8E_FOLLOW_DT SIM s/frame (default 0.25). Default interval
#   39.3:45.3 = the CPU-CERTIFIED continuous Rover A path (25 ticks,
#   out/e8w/follow_cert_rule_based_rover_a_39.3_45.3_dt0.25.json =
#   E8W_FOLLOW_CERT_OK); the brief's nominal 45.8 TAIL is REFUSED by
#   the transition trees at 45.55/45.80 — rover_a drives into the
#   stand there (refusal artifact kept at
#   follow_cert_..._39.3_45.8_dt0.25.json, E8W_FOLLOW_CERT_FAILED).
#   The path is CERTIFIED
#   CPU-side by tools/e8w_certify.py (stdlib replay of the 8R
#   production stage scan) for EVERY dir BEFORE Basalt is touched, and
#   the session itself REFUSES with a named table if any grid tick has
#   no clear candidate — there is NO silent distant overview in this
#   mode. E8E_FOLLOW + E8E_CINE = ABORT (one camera law per window).
#   The window survives this Claude session dying:
#   nothing it runs depends on :8080.
#
# ORDER OF OPERATIONS (everything to one log — the interleaved-log
# incident law):
#   0. refuse unless E8E_AUTHOR_WINDOW=yes; take the single-window lock;
#      run dirs exist WITH their isaac manifests + ledgers; the Isaac
#      venv + kit stage + nvidia-smi + the Basalt launcher exist; no
#      Isaac process is running (detected + printed, then abort); Basalt
#      state known: engine running WITH its pane session, or fully down
#      (then this window IS the recovery — stop phase reduces to purge +
#      confirm); engine running with NO session ABORTS (unsignalable);
#      the CPU gates re-pass RIGHT NOW (law-check, gfx-check, prep
#      check, + the e8w hover-follow cert when E8E_FOLLOW is set); an
#      UP engine must ANSWER (models + chat probe) before it
#      gets stopped — fail cheap while the model server is still up;
#   1. stop Basalt CLEANLY: Ctrl-C to the basalt PANE (SIGINT to its
#      foreground group: wrapper + serve.server + engine), then ALWAYS
#      tmux kill-session -t basalt (the pane's login shell survives
#      Ctrl-C — under the fresh-session law it is REMOVED, never kept),
#      then CONFIRM: engine pids gone (exact-pid TERM/KILL escalation
#      for strays, printed first) and :8080 refuses — rendering may not
#      start until that confirmation passes;
#   2. TRAPS armed before the kill: ANY exit after that point runs
#      finalize() = kill our Isaac groups -> wait -> RE-START + VERIFY
#      Basalt. Basalt never stays down because a render failed;
#   3. the recordings: ./isaac/visual.sh <run> --offscreen --record
#      (headless, auto-exit at the final row) on the stage-b runs the
#      approved 2-D video (Asset 8) cites; the OVERHEAD spectator cam
#      (its action-fit law is verified CPU-side at z=540 m over center
#      (-200,190)). ENTRY 8G: --cine is now an OPT-IN author knob
#      (E8E_CINE=yes [+ E8E_CINE_DT=<sim s/frame>]); its placement
#      law no longer reads world.terrain_npy blindly — the world
#      arrives through the manifest's loader mirror (map -> World
#      (terrain, geom) UNCHANGED; empty -> World.empty() + the
#      planted slab), CPU-gated by --gfx-check item 15 and the prep
#      check; footage of an empty-grid run labels itself "stage-b
#      TEST GRID, NOT world_v1" in its meta;
#   4. every Isaac pid THIS WINDOW started is TERM'd (then KILL'd) and
#      EXITED BEFORE the model reload (the ~51 GiB RSS case); residue
#      from a FOREIGN session is detected + reported, never killed;
#   5. restart + VERIFY (fresh-session law): purge any leftover basalt
#      session and stray engine (a manual restart made during the
#      window is REPLACED, exact pids first), then tmux new-session -d
#      -s basalt "$RUNNER" — exactly ONE fresh session, never a second
#      instance next to a living engine. Poll /v1/models for the alias
#      AND one chat completion with real inference evidence (content,
#      reasoning, or generated tokens); print the engine identity
#      (pgrep -af) plus BASALT_VERIFIED_UP or
#      BASALT_RESTORE_UNVERIFIED + by-hand commands;
#   6. print (never auto-run) the CPU encode chain + the exact frame
#      paths + the human eyeball lines. NOTHING here re-pins or mutates
#      a digest or a ledger.
set -uo pipefail

# ---------- config (pure constants: sourcing this file for the
# ---------- self-test must stay side-effect-free — see main() guard)
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
MODEL=qwen3.8-flash-next-iq3_s
API=localhost:8080
BASALT_SESSION=basalt
RUNNER="$HOME/Basalt/run-basalt.sh"
RENDER_LOCK=out/e8e_render.lock
DIRS_DEFAULT="out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/rule_based \
out/rl_experiment_20261127_ppo_eval1/runs/rl_coord_b/ppo_0"
DIRS=${E8E_DIRS:-$DIRS_DEFAULT}
SPEED=${E8E_SPEED:-10}          # sim s per REAL s (e41 used 10; a 300 s
                                # mission finishes in >= 30 real s)
# ASSET 8W: the continuous hover-follow camera (author brief
# 2026-12-06). E8E_FOLLOW=<agent> records ONE continuous path over
# E8E_FOLLOW_INTERVAL at E8E_FOLLOW_DT s/frame through isaac/
# follow_law's law — NOT the event-cut plan (E8E_CINE is refused in
# the same window). The interval is REQUIRED by the mode: a bounded
# path has a stated frame count computed BEFORE the GPU is touched.
FOLLOW=${E8E_FOLLOW:-}
# default = the CPU-CERTIFIED continuous Rover A interval (25 ticks,
# E8W_FOLLOW_CERT_OK); the brief's nominal 45.8 tail hits trees and
# gate 4 below ABORTS before Basalt is touched (measured 2026-12-06,
# out/e8w/ artifacts).
FOLLOW_INTERVAL=${E8E_FOLLOW_INTERVAL:-39.3:45.3}
FOLLOW_DT=${E8E_FOLLOW_DT:-0.25}

# BASALT_PAT is PATH-ANCHORED on purpose: it matches the real Basalt
# processes (serve.server + engine + launcher exec) and can NEVER match
# this wrapper, `tmux ... run-basalt.sh`, sunshine, gnome-shell, ollama,
# or the isaac visual session. Used for detection AND for the exact-pid
# escalation — never as a pkill pattern.
BASALT_PAT='serve\.server --engine-bin|bin/basalt (serve|--serve)'
# ISAAC_PAT is broad ON PURPOSE and DETECTION/REPORTING ONLY: it is
# meant to refuse to stack windows even when a foreign isaac was started
# by another tool. It is never a kill target (see 8F fix 2).
ISAAC_PAT='isaac/(visual_playback|render_playback|offline_batch)\.py|isaacsim|kit .*/apps'

# ---------- state (main fills LOGD/LOG; self-test sets its own)
BASALT_UP=1
SKIP_STOP=0
CLEANED=0
INTERRUPTED=0
RESTORE_ATTEMPTED=0
ISAAC_PGIDS=()
ISAAC_PIDS=()

say() { echo "[$(date +%H:%M:%S)] $*"; }

models_listed() {
    curl -s -m 30 "http://$API/v1/models" | grep -q "$MODEL"
}

chat_ok() {
    # the response text rides RESP (no interpolation into python code).
    # Basalt serves a REASONING model: at this probe's max_tokens=8 the
    # whole budget lands in reasoning_content with content=null and
    # finish_reason=length (captured live 2026-12-05) — the first 8F run
    # read that as dead and aborted the preflight of a HEALTHY server.
    # Healthy = a parsed chat.completion showing AT LEAST ONE real-
    # inference evidence: non-empty content, non-empty reasoning/
    # reasoning_content, or usage.completion_tokens >= 1. HTTP failure,
    # empty body, malformed JSON, an error field, missing choices, or
    # ZERO evidence stays UNHEALTHY.
    local resp
    resp=$(curl -s -m 120 "http://$API/v1/chat/completions" \
        -H 'Content-Type: application/json' \
        -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with exactly: OK\"}],\"max_tokens\":8,\"temperature\":0}")
    [ -n "$resp" ] || { say "chat probe: EMPTY response"; return 1; }
    RESP="$resp" python3 -c '
import json, os, sys
def txt(v):
    return isinstance(v, str) and v.strip() != ""
try:
    j = json.loads(os.environ["RESP"])
except Exception as e:
    sys.stderr.write("chat probe: unparseable JSON (%s)\n" % e)
    sys.exit(1)
if not isinstance(j, dict) or j.get("error"):
    sys.stderr.write("chat probe: error response: %r\n"
                     % (j.get("error") if isinstance(j, dict) else j,))
    sys.exit(1)
ch = j.get("choices")
if not (isinstance(ch, list) and ch):
    sys.stderr.write("chat probe: no choices in response\n")
    sys.exit(1)
msg = ch[0].get("message") or {}
c, r = msg.get("content"), msg.get("reasoning_content") or msg.get("reasoning")
tok = (j.get("usage") or {}).get("completion_tokens")
fr = ch[0].get("finish_reason")
if txt(c):
    sys.stderr.write("chat probe OK: content=%r finish=%r\n" % (c[:60], fr))
    sys.exit(0)
if txt(r):
    sys.stderr.write("chat probe OK (reasoning-format response, content=null"
                     " expected at small max_tokens): reasoning=%r finish=%r"
                     " completion_tokens=%r\n" % (r[:60], fr, tok))
    sys.exit(0)
if isinstance(tok, int) and tok >= 1:
    sys.stderr.write("chat probe OK: %d completion tokens generated\n" % tok)
    sys.exit(0)
sys.stderr.write("chat probe DEAD: content=%r reasoning=%r completion_tokens=%r"
                 " finish=%r\n" % (c, r, tok, fr))
sys.exit(1)'
}

basalt_pids() { pgrep -f "$BASALT_PAT" || true; }
basalt_running() { [ -n "$(basalt_pids)" ]; }

isaac_foreign_lines() { pgrep -af "$ISAAC_PAT" || true; }

# ---------- the basalt session belongs to THIS workflow (fresh-session
# ---------- law): a leftover one is REMOVED, never reused. Scoped to
# ---------- that one session name; Sunshine, the Claude session,
# ---------- GNOME and every other process stand. ----------
purge_basalt_session() {
    if tmux has-session -t "$BASALT_SESSION" 2>/dev/null; then
        say "terminating '$BASALT_SESSION' tmux session ($1); its panes were:"
        tmux list-panes -t "$BASALT_SESSION" \
            -F '    #{window_index}.#{pane_index} dead=#{pane_dead} cmd=#{pane_current_command} pid=#{pane_pid}' \
            2>/dev/null
        tmux kill-session -t "$BASALT_SESSION" 2>/dev/null || true
        sleep 2
    fi
}

verify_basalt_wait() {
    # poll models-listed + chat probe; reload is ~1-2 min, budget ~11 min
    sleep 30
    local i
    for i in $(seq 1 40); do
        if models_listed && chat_ok 2>>"$LOG"; then
            say "BASALT_VERIFIED_UP (alias listed + chat probe healthy)"
            say "engine identity (unchanged config):"
            basalt_pids | xargs -r ps -o pid,args -p | tee -a "$LOG"
            BASALT_UP=1
            return 0
        fi
        say "restore probe $i/40 (server still warming)"
        sleep 15
    done
    say "BASALT_RESTORE_UNVERIFIED — the fresh session was CREATED but the"
    say "  probe never answered in ~11 min. CHECK BY HAND:"
    say "    tmux attach -t $BASALT_SESSION        (watch the loader)"
    say "    curl -s http://$API/v1/models"
    say "    if no loader is running there, start one in ANY terminal:"
    say "      $RUNNER"
    return 1
}

restore_basalt() {
    if [ "$BASALT_UP" = "1" ]; then return 0; fi
    if [ "$RESTORE_ATTEMPTED" = "1" ]; then
        say "restore ALREADY attempted this window — not repeating the"
        say "  full cycle; BY-HAND lines were printed above."
        return 1
    fi
    RESTORE_ATTEMPTED=1
    say "RESTORE (fresh-session law): restarting Basalt NOW — never stays down"
    # RAM law: never reload the model while Kit is still holding memory
    # (this covers the trap path too — Ctrl+C mid-render lands HERE).
    wait_our_isaac_gone
    # a manual restart made DURING the window is replaced, not reused:
    # stop the live engine (EXACT pids, printed first) — never start a
    # second instance next to it.
    if basalt_running; then
        local pids p
        pids=$(basalt_pids)
        say "a live Basalt engine exists (manual restart during the"
        say "  window?) — replacing it; TERM/KILL of these EXACT pids:"
        echo "$pids" | xargs -r ps -o pid,pgid,args -p | tee -a "$LOG"
        for p in $pids; do
            [ "$p" = "$$" ] && continue
            kill -TERM "$p" 2>/dev/null || true
        done
        sleep 5
        for p in $(basalt_pids); do
            [ "$p" = "$$" ] && continue
            kill -KILL "$p" 2>/dev/null || true
        done
        if basalt_running; then
            say "BASALT_RESTORE_UNVERIFIED — could not stop the live engine;"
            say "  refusing to start a second instance beside it. BY HAND:"
            say "    tmux kill-session -t $BASALT_SESSION"
            say "    (then in ANY terminal)  $RUNNER"
            return 1
        fi
    fi
    # remove any leftover basalt session belonging to this workflow
    purge_basalt_session "before the fresh launch"
    say "creating ONE FRESH '$BASALT_SESSION' tmux session: $RUNNER"
    if ! tmux new-session -d -s "$BASALT_SESSION" "$RUNNER"; then
        say "BASALT_RESTORE_UNVERIFIED — tmux new-session FAILED. BY HAND,"
        say "  in ANY terminal:  $RUNNER"
        return 1
    fi
    say "restarted; the engine reloads ~51 GiB — this can take several minutes"
    verify_basalt_wait
}

# ---------- our Isaac runs: own PGID, own cleanup ----------
wait_our_isaac_gone() {
    local i pgid left
    for i in $(seq 1 24); do
        left=0
        for pgid in ${ISAAC_PGIDS[@]+"${ISAAC_PGIDS[@]}"}; do
            kill -0 -- "-$pgid" 2>/dev/null && left=1
        done
        [ "$left" = "0" ] && { say "all Isaac processes THIS WINDOW started exited — RAM free for the model reload"; break; }
        say "waiting for our Isaac exit ($i/24) — the ~51 GiB model reload needs the RAM"
        sleep 5
    done
    # report (NEVER kill) any isaac-ish residue, ours or foreign
    local lines
    lines=$(isaac_foreign_lines)
    printf '%s\n' "$lines" > "${LOGD:-/tmp}/isaac_after.txt"
    if [ -n "$lines" ]; then
        say "WARNING: isaac-pattern processes still alive (list in ${LOGD:-/tmp}/isaac_after.txt) — NOT killed (may belong to another operation):"
        printf '%s\n' "$lines" | head -3 | sed 's/^/    /'
    else
        say "isaac residue after our cleanup: none"
    fi
}

kill_our_isaac() {
    # TERM then KILL, ONLY PGIDs this window created — never a pattern
    local pgid i
    for pgid in ${ISAAC_PGIDS[@]+"${ISAAC_PGIDS[@]}"}; do
        kill -0 -- "-$pgid" 2>/dev/null || continue
        say "TERM our Isaac process group -$pgid (list:)"
        ps -o pid,pgid,args -g "$pgid" 2>/dev/null | sed 's/^/    /'
        kill -TERM -- "-$pgid" 2>/dev/null || true
    done
    for i in $(seq 1 10); do
        local left=0
        for pgid in ${ISAAC_PGIDS[@]+"${ISAAC_PGIDS[@]}"}; do
            kill -0 -- "-$pgid" 2>/dev/null && left=1
        done
        [ "$left" = "0" ] && break
        sleep 2
    done
    for pgid in ${ISAAC_PGIDS[@]+"${ISAAC_PGIDS[@]}"}; do
        if kill -0 -- "-$pgid" 2>/dev/null; then
            say "KILL our Isaac process group -$pgid (still alive after TERM)"
            kill -KILL -- "-$pgid" 2>/dev/null || true
        fi
    done
}

finalize() {
    [ "$CLEANED" = "1" ] && return 0
    CLEANED=1
    kill_our_isaac          # ours only
    restore_basalt          # idempotent; waits for isaac inside
    return 0
}

# ---------- stop Basalt: pane-scoped ladder ----------
stop_basalt() {
    if [ "$SKIP_STOP" = "1" ]; then
        say "stop phase: no live engine to signal (already DOWN at preflight);"
        say "  the session purge + CONFIRMATION below still run before render"
    else
        say "stopping Basalt (GPU window begins): Ctrl-C to the basalt pane"
        tmux send-keys -t "$BASALT_SESSION" C-c
        local i
        for i in $(seq 1 10); do
            if ! basalt_running; then
                say "engine + wrapper exited on SIGINT (clean) after ${i}x2 s"
                break
            fi
            sleep 2
        done
    fi
    BASALT_UP=0
    # ALWAYS terminate the basalt session (idempotent): its login shell
    # survives Ctrl-C, and fresh-session law never keeps a leftover one.
    purge_basalt_session "after the SIGINT rung"
    # CONFIRM before ANY rendering: engine gone (exact-pid escalation for
    # strays, list printed first), then :8080 refuses.
    if basalt_running; then
        local pids p
        pids=$(basalt_pids)
        say "strays outlived the session — TERM these EXACT pids, then KILL"
        echo "$pids" | xargs -r ps -o pid,pgid,args -p | tee -a "$LOG"
        for p in $pids; do
            [ "$p" = "$$" ] && continue
            kill -TERM "$p" 2>/dev/null || true
        done
        sleep 5
        for p in $(basalt_pids); do
            [ "$p" = "$$" ] && continue
            kill -KILL "$p" 2>/dev/null || true
        done
    fi
    if basalt_running; then
        say "ABORT: basalt processes survived EVERY rung — refusing to render"
        say "  on an unknown GPU state; finalize() restores fresh anyway"
        return 1
    fi
    if curl -s -m 5 "http://$API/v1/models" >/dev/null 2>&1; then
        say "ABORT: :8080 STILL answers with no matching engine process —"
        say "  refusing to stack a GPU session on a loaded model"
        return 1
    fi
    say "CONFIRMED stopped: no engine process, :8080 refuses — GPU window safe"
    sleep 5
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_freed.txt"
    say "GPU freed:"; cat "$LOGD/gpu_freed.txt"
    local used
    used=$(awk -F, 'NR==2 {gsub(/[^0-9]/,"",$1); print $1}' "$LOGD/gpu_freed.txt")
    if [ "${used:-0}" -gt 8000 ]; then
        say "WARNING: GPU still shows ${used} MiB used — something else holds VRAM;"
        say "  the recordings may fail on memory; finalize still restores Basalt."
    fi
    return 0
}

# ---------- the recordings ----------
record_run() {
    local d="$1" base rc pid pgid
    base=$(basename "$d")
    local args=("$d" --offscreen --record --speed "$SPEED")
    if [ -n "${E8E_PRESENT_LIGHT:-}" ]; then
        args+=(--present-light "$E8E_PRESENT_LIGHT")
    fi
    # ENTRY 8G opt-in: E8E_CINE=yes adds the CINEMATIC viewer path
    # (recognizable geometric robot bodies + the event-cut review
    # cam). Absent = the byte-identical overhead-only window the 8E/8F
    # sessions ran. The --cine empty-world law (cine_world -> the
    # manifest loader mirror) is CPU-gated by --gfx-check item 15 and
    # the prep check BEFORE the GPU minute is ever bought.
    if [ -n "${E8E_CINE:-}" ]; then
        args+=(--cine)
        if [ -n "${E8E_CINE_DT:-}" ]; then
            args+=(--cine-dt "$E8E_CINE_DT")
        fi
        # ENTRY 8N: optional PRESENTATION interval (SIM seconds
        # "T0:T1") — a window ON the playback, never a cut of the
        # 300 s data: the ledgers, sidecar and HUD denominator keep
        # the full span, and meta.json records the interval. Absent
        # = the FULL mission plays (nothing auto-cuts at 60 s, so
        # post-goal rover work stays showable).
        if [ -n "${E8E_CINE_INTERVAL:-}" ]; then
            args+=(--cine-interval "$E8E_CINE_INTERVAL")
        fi
    fi
    # ASSET 8W opt-in: E8E_FOLLOW=<agent> — ONE continuous hover-follow
    # path over E8E_FOLLOW_INTERVAL at E8E_FOLLOW_DT (isaac/follow_law
    # computes the WHOLE track before the first frame; any failing tick
    # makes the session print FOLLOW PATH REFUSED and exit nonzero —
    # labelled PARTIAL by the rc law below, and the preflight CPU gate
    # 4 should have caught it before Basalt was ever stopped). No
    # --cine here: the modes are mutually refused.
    if [ -n "$FOLLOW" ]; then
        args+=(--follow-agent "$FOLLOW"
               --follow-interval "$FOLLOW_INTERVAL"
               --follow-dt "$FOLLOW_DT")
    fi
    say "RECORD: ./isaac/visual.sh ${args[*]}"
    # set -m: the job gets ITS OWN process group -> ISAAC_PGID is exactly
    # the set of processes this window started (visual.sh execs into the
    # isaac python, so pid == group leader), and it never receives the
    # pane's Ctrl+C (finalize() signals it deliberately instead).
    set -m
    "$ROOT_DIR/isaac/visual.sh" "${args[@]}" \
        > "$LOGD/visual_$base.log" 2>&1 &
    pid=$!
    pgid=$(ps -o pgid= -p "$pid" 2>/dev/null | tr -d ' ')
    [ -n "$pgid" ] || pgid=$pid
    ISAAC_PIDS+=("$pid"); ISAAC_PGIDS+=("$pgid")
    wait "$pid"; rc=$?
    set +m
    if [ "$INTERRUPTED" = "1" ]; then return "$rc"; fi
    if [ "$rc" != "0" ]; then
        say "NOTE: visual session for $base exited rc=$rc — its meta.json"
        say "  clean_exit law says whether it ENDED or was CUT; labeled PARTIAL."
        FAILED="$FAILED $base"
    fi
    grep -E "PLAYBACK_ENDED|RECORDING:|frames recorded|VISUAL_SESSION_FAILED|REFUSED" \
        "$LOGD/visual_$base.log" | tail -3
    return "$rc"
}

# ---------- the report ----------
summary() {
    say "WINDOW COMPLETE — basalt session: $(tmux has-session -t "$BASALT_SESSION" 2>&1 && echo up) / BASALT_UP=$BASALT_UP"
    local d rec n first last
    for d in $DIRS; do
        rec=$(ls -1dt "$d/isaac/visual_recording/"*/ 2>/dev/null | head -1)
        if [ -n "${rec:-}" ]; then
            # ENTRY 8M: --cine frames are frame_NNNNN_cine.png, the 8E
            # overhead law names them frame_NNNNN_overhead.png — count
            # ANY recorded frame so a cine window's summary is truthful.
            n=$(find "$rec" -maxdepth 1 -name 'frame_*.png' | wc -l)
            first=$(find "$rec" -maxdepth 1 -name 'frame_*.png' | sort | head -1)
            last=$(find "$rec" -maxdepth 1 -name 'frame_*.png' | sort | tail -1)
            say "recording: $rec"
            say "  frames: $n (first: $first  last: $last)"
            say "  event shots: $(find "$rec/events" -type f 2>/dev/null | wc -l) in $rec/events/  (index: $rec/events.jsonl)"
            say "  meta: $rec/meta.json  clean_exit: $(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("clean_exit"))' "$rec/meta.json" 2>/dev/null || echo UNREADABLE)"
            say "  encode when the frames passed YOUR eyes:"
            say "    \"\$VENV/bin/python\" isaac/encode_video.py '$rec'   # or add --present"
        else
            say "no visual_recording dir under $d — check $LOGD/visual_*.log"
        fi
    done
    if [ -n "$FAILED" ]; then
        say "runs that exited non-zero:$FAILED (meta clean_exit judges, never this script)"
    fi
    say "diagnostic logs: $LOGD/ (window.log, visual_*.log, tmux_before/after,"
    say "  gpu_*.txt, isaac_after.txt)"
    say "HUMAN VISUAL INSPECTION: PENDING on every recorded frame set."
}

# ---------- main ----------
main() {
    ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
    cd "$ROOT_DIR" || exit 1
    local STAMP
    STAMP=$(date +%Y%m%d_%H%M%S)
    LOGD="out/e8e_window_$STAMP"
    mkdir -p "$LOGD"
    LOG="$LOGD/window.log"
    # the log tee rides its own session so a Ctrl+C to this window
    # cannot kill the writer mid-trap (8F fix 6)
    local TEE=""
    command -v setsid >/dev/null 2>&1 && TEE=setsid
    exec > >(${TEE:+$TEE} tee -a "$LOG") 2>&1
    say "e8e local spectator window — log single writer: $LOG"

    # HARD GUARD: this window stops the server serving this machine's
    # agent conversations. A health check is NOT a guard — the agent's
    # own session IS the requester. Author opt-in only.
    if [ "${E8E_AUTHOR_WINDOW:-}" != "yes" ]; then
        say "REFUSED: E8E_AUTHOR_WINDOW=yes is not set. This window stops"
        say "Basalt, the server serving this machine's agent sessions."
        say "Run it ONLY from the AUTHOR's own terminal, e.g.:"
        say "  tmux new-session -d -s e8e_render"
        say "    'cd $ROOT_DIR && E8E_AUTHOR_WINDOW=yes bash tools/e8e_local_spectator_window.sh'"
        exit 1
    fi

    # single-window lock (8F fix 4): released automatically at exit
    exec 9>"$RENDER_LOCK"
    if ! flock -n 9; then
        say "ABORT: another e8e window holds $RENDER_LOCK — do not stack"
        say "  windows; check its log (ls -1dt out/e8e_window_*/ | head -1)"
        exit 1
    fi

    # ---- 0. preflight BEFORE any kill (fail cheap while Basalt is up)
    local d missing
    for d in $DIRS; do
        missing=""
        local f
        for f in isaac_manifest.json positions.jsonl decisions.jsonl scenario.json; do
            [ -f "$d/$f" ] || missing="$missing $f"
        done
        if [ -n "$missing" ]; then
            say "ABORT: $d is missing$missing — PREP first (CPU,"
            say "  Basalt up): python3 -I isaac/manifest.py $d"
            exit 1
        fi
    done
    say "run dirs + ledgers + manifests present for: $(echo $DIRS | tr ' ' ,)"
    local e
    for e in "$RUNNER" "$VENV/bin/python"; do
        if [ ! -x "$e" ] && [ ! -f "$e" ]; then
            say "ABORT: required file missing: $e"; exit 1
        fi
    done
    if [ ! -d "$VENV/lib/python3.12/site-packages/isaacsim/kit" ]; then
        say "ABORT: isaacsim kit stage missing under $VENV — the render cannot start"
        exit 1
    fi
    command -v nvidia-smi >/dev/null 2>&1 || { say "ABORT: nvidia-smi missing"; exit 1; }
    say "env OK: isaac venv + kit stage + nvidia-smi + $RUNNER"
    local foreign
    foreign=$(isaac_foreign_lines)
    if [ -n "$foreign" ]; then
        say "ABORT: isaac-pattern processes ALREADY running (do not stack):"
        printf '%s\n' "$foreign" | sed 's/^/    /'
        exit 1
    fi
    if basalt_running; then
        if ! tmux has-session -t "$BASALT_SESSION" 2>/dev/null; then
            say "ABORT: basalt processes run but NO '$BASALT_SESSION' session"
            say "  exists — a Basalt this workflow cannot signal through its"
            say "  pane; investigate first (pgrep -af basalt, tmux ls)"
            exit 1
        fi
    else
        say "NOTE: no basalt engine process at preflight — Basalt is ALREADY"
        say "  DOWN (post-incident or manual stop). Stop phase = purge +"
        say "  confirm only; restore creates the ONE fresh session."
        SKIP_STOP=1
        BASALT_UP=0
    fi
    if [ -n "$FOLLOW" ] && [ -n "${E8E_CINE:-}" ]; then
        say "ABORT: E8E_FOLLOW and E8E_CINE cannot share one window —"
        say "  the hover-follow mode exists precisely to NOT ride the"
        say "  event-cut plan (visual_playback refuses the flags too)."
        say "  Nothing was stopped."
        exit 1
    fi
    say "CPU gate 1/3: law-check"
    "$VENV/bin/python" isaac/render_playback.py --law-check 2>&1 | tee "$LOGD/law_check.log" | tail -1
    [ "${PIPESTATUS[0]}" = "0" ] || { say "ABORT: LAW_CHECK failed — nothing was stopped"; exit 1; }
    say "CPU gate 2/3: gfx-check (pxr only, no Isaac launch)"
    "$VENV/bin/python" isaac/visual_playback.py --gfx-check 2>&1 | tee "$LOGD/gfx_check.log" | tail -1
    [ "${PIPESTATUS[0]}" = "0" ] || { say "ABORT: GFX_CHECK failed — nothing was stopped"; exit 1; }
    say "CPU gate 3/3: e8e prep check (ledgers, world law, framing law — ON THE RUN SET THIS WINDOW RECORDS; ENTRY 8M: $DIRS is passed to the check, whose stage laws branch on each manifest's world kind; the default DIRS keep the 8E stage-b check byte-equivalent)"
    # shellcheck disable=SC2086  # word-splitting $DIRS is intentional
    python3 -I tools/e8e_prep_check.py $DIRS > "$LOGD/prep_check.log" 2>&1 \
        || { say "ABORT: E8E_PREP_CHECK failed — nothing was stopped"; tail -5 "$LOGD/prep_check.log"; exit 1; }
    grep -E "E8E_PREP_CHECK_OK|overhead fit" "$LOGD/prep_check.log"
    if [ -n "$FOLLOW" ]; then
        # ASSET 8W: certify the CONTINUOUS path for EVERY dir THIS
        # window will record, before Basalt is stopped. The cert is a
        # stdlib replay of the shipped hover law over the 8R production
        # stage scan (out/e8r/scan_<arm>.json) — no pxr, no GPU. A
        # FAILED cert means the session itself would print FOLLOW PATH
        # REFUSED and render nothing: buying the GPU minute + a Basalt
        # stop to learn that from the renderer is exactly what the CPU
        # gate law exists to prevent. No silent fallback, no distant
        # overview — the brief's explicit-report law.
        say "CPU gate 4 (E8E_FOLLOW=$FOLLOW): e8w hover-follow cert — CONTINUOUS path over $FOLLOW_INTERVAL at $FOLLOW_DT SIM s/frame, stdlib replay of the production stage scan, NO pixels rendered"
        for d in $DIRS; do
            local clog="$LOGD/e8w_cert_$(basename "$d").log"
            python3 -I tools/e8w_certify.py --dir "$d" --agent "$FOLLOW" \
                --interval "$FOLLOW_INTERVAL" --dt "$FOLLOW_DT" \
                > "$clog" 2>&1 \
                || { say "ABORT: E8W_FOLLOW_CERT_FAILED for $d — NO usable continuous hover-follow path there; the session would have rendered NOTHING. Nothing was stopped; tail:"; tail -12 "$clog"; exit 1; }
            grep -E "E8W_FOLLOW_CERT_OK|max camera step" "$clog" | sed 's/^/    /'
        done
    fi
    if [ "$SKIP_STOP" = "0" ]; then
        if ! models_listed; then
            say "ABORT: /v1/models does not list $MODEL — do not stop a server"
            say "  that is not answering; investigate first (tmux attach -t $BASALT_SESSION)"
            exit 1
        fi
        if ! chat_ok 2>&1 | tee "$LOGD/chat_probe.log"; then
            say "ABORT: Basalt chat probe FAILED — nothing was stopped"
            exit 1
        fi
        say "preflight chat probe OK (raw content repr in $LOGD/chat_probe.log)"
    fi
    tmux ls > "$LOGD/tmux_before.txt" 2>&1
    tmux list-panes -a -F '#{session_name} #{window_index}.#{pane_index} dead=#{pane_dead} cmd=#{pane_current_command} pid=#{pane_pid}' > "$LOGD/tmux_panes_before.txt" 2>&1
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_before.txt"
    say "GPU before:"; cat "$LOGD/gpu_before.txt"

    # ---- traps armed BEFORE the kill (8F fix 6): every exit path
    # ---- finalizes; finalize is idempotent
    trap 'say "WINDOW ABORTED (rc $?)"; finalize; say "post-abort: Basalt status above; nothing else ran"' EXIT
    trap 'INTERRUPTED=1; say "WINDOW ABORTED (SIGINT)"; finalize; trap - EXIT; exit 130' INT
    trap 'say "WINDOW ABORTED (SIGTERM)"; finalize; trap - EXIT; exit 143' TERM
    trap 'say "WINDOW ABORTED (SIGHUP)"; finalize; trap - EXIT; exit 129' HUP

    # ---- 1. stop Basalt cleanly (pane-scoped ladder)
    stop_basalt || { exit 1; }

    # ---- 2. the recordings (overhead spectator cam, headless, auto-exit)
    FAILED=""
    for d in $DIRS; do
        record_run "$d"
    done

    # ---- 3. our Isaac groups down + Basalt back up, verified
    kill_our_isaac
    wait_our_isaac_gone
    tmux list-panes -a -F '#{session_name} #{window_index}.#{pane_index} dead=#{pane_dead} cmd=#{pane_current_command} pid=#{pane_pid}' > "$LOGD/tmux_panes_after.txt" 2>&1
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv > "$LOGD/gpu_after.txt" 2>&1
    restore_basalt

    # ---- 4. CPU aftermath: PRINTED, not auto-run (the encode is the
    # next reviewable artifact; the human eyeballs frames first anyway)
    summary

    trap - EXIT
}

# ---------- self-test seam: E8F_SOURCE_ONLY=1 sources ONLY the
# ---------- functions/constants above (tools/e8f_window_selftest.sh);
# ---------- no side effects, no execution ----------
if [ "${E8F_SOURCE_ONLY:-0}" = "1" ]; then
    ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
    return 0
fi

main "$@"
