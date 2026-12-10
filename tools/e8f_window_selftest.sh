#!/usr/bin/env bash
# ENTRY 8F self-test for tools/e8e_local_spectator_window.sh.
# CPU-ONLY, SIDE-EFFECT-FREE: the wrapper is SOURCED through its
# E8F_SOURCE_ONLY seam (functions + constants only — main never runs)
# and every external it would touch (tmux, pgrep, curl, kill, ps,
# xargs, sleep, nvidia-smi) is shadowed by a mock INSIDE this bash
# process. No real tmux session, process, port, or GPU is touched.
#
# What it proves (each scenario prints ok/FAIL):
#   A. process-pattern law: BASALT_PAT matches the THREE real Basalt
#      command lines (serve.server / engine / launcher exec) and can
#      NOT match the wrapper itself, the tmux command naming
#      run-basalt.sh, sunshine, ollama, gnome-shell, claude, or a bare
#      run-basalt.sh line; ISAAC_PAT (detection-only) matches the real
#      isaac session line and a kit-log tail, but not the wrapper.
#   B. stop law (fresh-session model, author decision 2026-12-05):
#      graceful SIGINT, then the basalt session is ALWAYS terminated
#      (idempotent purge, panes printed first); the clean path fires NO
#      kill signal; stray engines get EXACT pids only; if anything
#      survives confirmation, RENDERING IS REFUSED (stop returns
#      failure) — never render on an unknown GPU state.
#   C. restore law: exactly ONE fresh 'basalt' session running
#      ~/Basalt/run-basalt.sh — leftover sessions purged BEFORE the
#      launch, a live engine (manual restart during the window)
#      replaced via EXACT pids first, a kill-resistant engine BLOCKS
#      the fresh launch (never two instances). No idle-shell reuse, no
#      respawn: the sourced wrapper contains no send-keys-launcher and
#      no respawn-pane path at all.
#   D. idempotence: restore is attempted ONCE per window; finalize and
#      a second call change nothing after success.
#   E. kill_our_isaac signals ONLY the PGIDs this window recorded,
#      TERM-then-KILL, and wait_our_isaac_gone REPORTS (never kills)
#      isaac-pattern residue.
#   F. chat_ok's response-shape law, including the LIVE-CAPTURED
#      Basalt reasoning-model reply (content=null + reasoning_content
#      + completion_tokens=8 + finish_reason=length — the shape that
#      false-failed the 2026-12-05 manual run on a HEALTHY server)
#      plus every class that must stay UNHEALTHY (empty body, junk
#      JSON, error field, zero-evidence nulls, connection refused).
set -uo pipefail
cd "$(dirname "$0")/.."

ok_n=0; fail_n=0
say() { :; }
check() {  # check <cond-cmd-string> <label>
    if eval "$1"; then ok_n=$((ok_n+1)); echo "  ok   $2";
    else fail_n=$((fail_n+1)); echo "  FAIL $2"; fi
}

# ---------- source the wrapper's functions/constants ONLY ----------
E8F_SOURCE_ONLY=1
# shellcheck source=tools/e8e_local_spectator_window.sh
. tools/e8e_local_spectator_window.sh
[ "${ROOT_DIR:-}" = "$(pwd)" ] || { echo "source seam did not set ROOT_DIR"; exit 1; }

# ---------- mocks (functions shadow externals in THIS process) ----------
LOGD=$(mktemp -d); LOG="$LOGD/w.log"; : > "$LOG"
TMUX_CALLS=(); KILL_CALLS=()
MOCK_SESSION=1 MOCK_BASALT_RUNNING=0 MOCK_BASALT_PIDS="978503"
MOCK_PANE="0|bash|0|0" MOCK_SERVE=0 MOCK_ISAAC=0 MOCK_CCLEAN=1
# the EXACT shape Basalt returned live on 2026-12-05 (content null,
# reasoning_content filled, finish_reason=length) — see section F:
CHAT_OBSERVED='{"id":"chatcmpl-x","object":"chat.completion","model":"qwen3.8-flash-next-iq3_s","choices":[{"index":0,"message":{"role":"assistant","content":null,"reasoning_content":"We need to respond to user: \""},"finish_reason":"length"}],"usage":{"prompt_tokens":57,"completion_tokens":8,"total_tokens":65}}'
CHAT_BODY="$CHAT_OBSERVED"
declare -A MOCK_ALIVE=()

tmux() {
    case "$1" in
        has-session)
            # MUST return the test's status (a trailing return 0 here
            # would fake "session exists" — the 8E incident itself)
            if [ "$MOCK_SESSION" = "1" ]; then return 0; else return 1; fi ;;
        list-panes)   printf '%s\n' "$MOCK_PANE"; return 0 ;;
        send-keys)
            TMUX_CALLS+=("send-keys $*")
            # C-c to a pane whose foreground basalt dies cleanly:
            if [[ "$*" == *"C-c"* && "$MOCK_CCLEAN" = "1" ]]; then
                MOCK_BASALT_RUNNING=0
            fi ;;
        kill-session)
            TMUX_CALLS+=("kill-session $*")
            MOCK_SESSION=0 ;;
        new-session)
            TMUX_CALLS+=("new-session $*"); MOCK_SESSION=1; MOCK_SERVE=1 ;;
        respawn-pane)
            TMUX_CALLS+=("respawn-pane $*"); MOCK_SERVE=1 ;;
    esac
    return 0
}
pgrep() {
    case "$1" in
        -f)   if [ "$MOCK_BASALT_RUNNING" = "1" ]; then
                  printf '%s\n' "$MOCK_BASALT_PIDS"; fi ;;
        -af)  if [ "$MOCK_ISAAC" = "1" ]; then
                  echo "42424 42424 tail -f .../site-packages/isaacsim/kit/logs/x.log"; fi ;;
    esac
    return 0
}
curl() {
    local url="$*"
    if [ "$MOCK_SERVE" != "1" ]; then return 7; fi
    case "$url" in
        *chat/completions*) printf '%s' "$CHAT_BODY" ;;
        *v1/models*)        echo '{"data":[{"id":"qwen3.8-flash-next-iq3_s"}]}' ;;
    esac
    return 0
}
kill() {
    KILL_CALLS+=("kill $*")
    local sig="$1" t="$2"
    [ "$t" = "--" ] && t="$3"
    if [ "$sig" = "-0" ]; then
        local g="${t#-}"
        [ "${MOCK_ALIVE[$g]:-0}" = "1" ] && return 0
        return 1
    fi
    if [ "$sig" = "-TERM" ] || [ "$sig" = "-KILL" ]; then
        MOCK_ALIVE["${t#-}"]=0
    fi
    return 0
}
ps()     { :; }
xargs()  { :; }
sleep()  { :; }
nvidia-smi() { printf 'memory.used [MiB], memory.total [MiB]\n695 MiB, 16303 MiB\n'; }

echo "== A. process-pattern law"
LIVE1=".venv/bin/python -m serve.server --engine-bin /home/michael/Basalt/basalt-v0.6.2-linux-x64/bin/basalt --config /home/michael/Basalt/basalt-v0.6.2-linux-x64/basalt_config.json"
LIVE2="/home/michael/Basalt/basalt-v0.6.2-linux-x64/bin/basalt --serve --model /home/michael/Basalt/basalt-v0.6.2-linux-x64/models/Qwen3.8-FN-GSQ-RCO-IQ3_S-v2.basalt --resident-experts --gpu 0"
LIVE3="/home/michael/Basalt/basalt-v0.6.2-linux-x64/bin/basalt serve --config basalt_config.json --python .venv/bin/python"
check '[[ "$LIVE1" =~ $BASALT_PAT ]]' "BASALT_PAT matches the live serve.server line"
check '[[ "$LIVE2" =~ $BASALT_PAT ]]' "BASALT_PAT matches the live engine line"
check '[[ "$LIVE3" =~ $BASALT_PAT ]]' "BASALT_PAT matches the launcher exec line"
check '[[ ! "bash tools/e8e_local_spectator_window.sh" =~ $BASALT_PAT ]]' "BASALT_PAT cannot match the wrapper itself"
check '[[ ! "tmux new-session -d -s basalt /home/michael/Basalt/run-basalt.sh" =~ $BASALT_PAT ]]' "BASALT_PAT cannot match the tmux command"
check '[[ ! "bash /home/michael/Basalt/run-basalt.sh" =~ $BASALT_PAT ]]' "BASALT_PAT cannot match a bare launcher shell"
check '[[ ! "/usr/bin/sunshine" =~ $BASALT_PAT ]]'            "BASALT_PAT cannot match sunshine"
check '[[ ! "/usr/local/bin/ollama serve" =~ $BASALT_PAT ]]'  "BASALT_PAT cannot match ollama serve"
check '[[ ! "gnome-shell --mode=ubuntu" =~ $BASALT_PAT ]]'    "BASALT_PAT cannot match GNOME"
check '[[ ! "node /usr/lib/node_modules/@anthropic-ai/claude-code/cli.js" =~ $BASALT_PAT ]]' "BASALT_PAT cannot match Claude"
check '[[ "isaac/visual_playback.py out/dir --offscreen --record" =~ $ISAAC_PAT ]]' "ISAAC_PAT detects the real isaac session line"
check '[[ "tail -f /x/site-packages/isaacsim/kit/logs/x.log" =~ $ISAAC_PAT ]]' "ISAAC_PAT also catches log tails -> why it is DETECTION-ONLY"
check '[[ ! "bash tools/e8e_local_spectator_window.sh" =~ $ISAAC_PAT ]]' "ISAAC_PAT cannot match the wrapper"

echo "== B. stop law (fresh-session model: SIGINT -> ALWAYS kill-session -> CONFIRM)"
restore_reset() { BASALT_UP=0; RESTORE_ATTEMPTED=0; TMUX_CALLS=(); KILL_CALLS=(); }
restore_reset; MOCK_BASALT_RUNNING=1 MOCK_CCLEAN=1 MOCK_SERVE=0 MOCK_SESSION=1
stop_basalt >/dev/null 2>&1; B1_RC=$?
check '[ "$B1_RC" = 0 ]' "clean SIGINT: CONFIRMED stopped (engine gone + :8080 refuses)"
check '[[ " ${TMUX_CALLS[*]} " == *"C-c"* ]]' "graceful rung first: C-c to the basalt pane"
check '[[ " ${TMUX_CALLS[*]} " == *"kill-session -t basalt"* ]]' "fresh-session law: the basalt session is ALWAYS terminated, even on the clean path"
check '[ "${#KILL_CALLS[@]}" = 0 ]' "clean path fired NO kill signal at all"
check '[ "$BASALT_UP" = 0 ]' "BASALT_UP cleared before any risk"
check '[ -s "$LOGD/gpu_freed.txt" ]' "post-stop GPU snapshot written for the record"
restore_reset; MOCK_CCLEAN=0 MOCK_BASALT_RUNNING=1 MOCK_BASALT_PIDS="12345" MOCK_SESSION=1 MOCK_SERVE=0
kill() { KILL_CALLS+=("kill $*")
    if [ "$1" = "-TERM" ] || [ "$1" = "-KILL" ]; then MOCK_BASALT_RUNNING=0; fi
    return 0; }
stop_basalt >/dev/null 2>&1; B2_RC=$?
check '[ "$B2_RC" = 0 ]' "stray engine TERM'd -> confirmation passes anyway"
check '[[ " ${TMUX_CALLS[*]} " == *"kill-session -t basalt"* ]]' "session terminated even when the engine is stuck"
check '[[ " ${KILL_CALLS[*]} " == *"kill -TERM 12345"* ]]' "stray TERM'd by EXACT pid (list printed; never a pattern)"
check '! printf "%s\n" "${KILL_CALLS[@]}" | grep -qE " $$| 1$"' "no kill ever targets this shell or pid 1"
restore_reset; MOCK_BASALT_RUNNING=1 MOCK_BASALT_PIDS="12345" MOCK_SESSION=1 MOCK_SERVE=1
kill() { KILL_CALLS+=("kill $*"); return 0; }   # NOTHING dies
stop_basalt >/dev/null 2>&1; B3_RC=$?
check '[ "$B3_RC" != 0 ]' "engine surviving EVERY rung -> stop FAILS, rendering refused"
restore_reset; MOCK_BASALT_RUNNING=0 MOCK_SESSION=1 MOCK_SERVE=1
stop_basalt >/dev/null 2>&1; B4_RC=$?
check '[ "$B4_RC" != 0 ]' ":8080 answering with no engine -> rendering refused"
check '[[ " ${TMUX_CALLS[*]} " == *"kill-session -t basalt"* ]]' "the session is still purged on that path"
restore_reset; MOCK_SESSION=0
purge_basalt_session "idempotence probe" >/dev/null 2>&1
check '[[ "${TMUX_CALLS[*]+x}" != x ]]' "purge is idempotent: no session -> no kill-session call"

echo "== C. restore law: exactly ONE fresh basalt session, always"
first_idx_of() {  # first recorded tmux call matching $1 glob, -1 if none
    local pat="$1" i
    for i in "${!TMUX_CALLS[@]}"; do
        [[ "${TMUX_CALLS[$i]}" == $pat ]] && { echo "$i"; return; }
    done
    echo "-1"
}
# generic mocks again (section B swapped in stop-specific ones):
tmux() {
    case "$1" in
        has-session)
            if [ "$MOCK_SESSION" = "1" ]; then return 0; else return 1; fi ;;
        list-panes)   printf '%s\n' "$MOCK_PANE"; return 0 ;;
        send-keys)
            TMUX_CALLS+=("send-keys $*")
            if [[ "$*" == *"C-c"* && "$MOCK_CCLEAN" = "1" ]]; then
                MOCK_BASALT_RUNNING=0
            fi ;;
        kill-session) TMUX_CALLS+=("kill-session $*"); MOCK_SESSION=0 ;;
        new-session)
            TMUX_CALLS+=("new-session $*"); MOCK_SESSION=1; MOCK_SERVE=1 ;;
    esac
    return 0
}
kill() { KILL_CALLS+=("kill $*")
    if [ "$1" = "-TERM" ] || [ "$1" = "-KILL" ]; then
        local t="$2"; [ "$t" = "--" ] && t="$3"
        MOCK_BASALT_RUNNING=0; MOCK_ALIVE["${t#-}"]=0
    fi
    return 0; }
restore_reset; MOCK_BASALT_RUNNING=0 MOCK_SESSION=0 MOCK_SERVE=0
restore_basalt >/dev/null 2>&1
check '[ "$BASALT_UP" = 1 ]' "fresh session created + verified (models + reasoning-format chat probe)"
check '[[ " ${TMUX_CALLS[*]} " == *"new-session -d -s basalt $RUNNER"* ]]' "the fresh session runs the pinned launcher as its pane command"
check '[[ " ${TMUX_CALLS[*]} " != *send-keys* && " ${TMUX_CALLS[*]} " != *respawn* ]]' "NO idle-shell reuse, NO respawn anywhere in restore"
check '[ -z "$(grep -vE "^[[:space:]]*#" tools/e8e_local_spectator_window.sh | grep -E "respawn-pane|C-m")" ]' "the removed decision tree cannot regress: no respawn/C-m code outside comments"
restore_reset; MOCK_SESSION=1 MOCK_SERVE=0
restore_basalt >/dev/null 2>&1
check '[ "$(first_idx_of "kill-session*")" != "-1" ] && [ "$(first_idx_of "kill-session*")" -lt "$(first_idx_of "new-session*")" ]' "leftover basalt session (e.g. from an interrupt) purged BEFORE the fresh launch"
check '[ "$BASALT_UP" = 1 ]' "and the fresh session verifies"
restore_reset; MOCK_SESSION=1 MOCK_BASALT_RUNNING=1 MOCK_BASALT_PIDS="55555" MOCK_SERVE=1
restore_basalt >/dev/null 2>&1
check '[[ " ${KILL_CALLS[*]} " == *"kill -TERM 55555"* ]]' "engine live from a manual restart DURING the window: stopped by EXACT pid first"
check '[ "$BASALT_UP" = 1 ]' "then replaced by the fresh session and verified"
restore_reset; MOCK_SESSION=1 MOCK_BASALT_RUNNING=1 MOCK_BASALT_PIDS="55555" MOCK_SERVE=1
kill() { KILL_CALLS+=("kill $*"); return 0; }   # unkillable
restore_basalt >/dev/null 2>&1
check '[ "$BASALT_UP" = 0 ]' "unkillable live engine -> BASALT_RESTORE_UNVERIFIED + BY-HAND lines"
check '[[ " ${TMUX_CALLS[*]} " != *new-session* ]]' "NEVER a second instance beside a live engine"

echo "== D. restore is idempotent"
kill() { KILL_CALLS+=("kill $*")
    if [ "$1" = "-TERM" ] || [ "$1" = "-KILL" ]; then MOCK_BASALT_RUNNING=0; fi
    return 0; }
restore_reset; MOCK_SESSION=0 MOCK_SERVE=0
restore_basalt >/dev/null 2>&1
tmux_calls_after=${#TMUX_CALLS[@]}
finalize >/dev/null 2>&1
check '[ "${#TMUX_CALLS[@]}" = "$tmux_calls_after" ]' "finalize after a verified restore is a NO-OP (idempotent)"
BASALT_UP=0
restore_basalt >/dev/null 2>&1
check '[ "${#TMUX_CALLS[@]}" = "$tmux_calls_after" ]' "a second full restore is NOT re-run 11 more minutes; BY-HAND lines stand"

echo "== E. isaac cleanup is OURS only"
restore_reset
ISAAC_PGIDS=(11111 22222); MOCK_ALIVE[11111]=1; MOCK_ALIVE[22222]=1
# restore the generic kill mock from section A/B (pgid-aware):
kill() {
    KILL_CALLS+=("kill $*")
    local sig="$1" t="$2"
    [ "$t" = "--" ] && t="$3"
    if [ "$sig" = "-0" ]; then
        local g="${t#-}"
        [ "${MOCK_ALIVE[$g]:-0}" = "1" ] && return 0
        return 1
    fi
    if [ "$sig" = "-TERM" ] || [ "$sig" = "-KILL" ]; then MOCK_ALIVE["${t#-}"]=0; fi
    return 0
}
kill_our_isaac > /dev/null 2>&1
check '[[ " ${KILL_CALLS[*]} " == *"kill -TERM -- -11111"* && " ${KILL_CALLS[*]} " == *"kill -TERM -- -22222"* ]]' "our two process groups get TERM"
check '[[ " ${KILL_CALLS[*]}" != *"-KILL"* ]]' "already dead after TERM -> no KILL rung"
check '! printf "%s\n" "${KILL_CALLS[@]}" | grep -qvE "kill -(TERM|KILL|0) -- -(11111|22222)$"' "EVERY signal targeted ONLY our recorded PGIDs — no pattern kills, no strangers"
MOCK_ISAAC=1
wait_our_isaac_gone > /dev/null 2>&1
check '[ -s "$LOGD/isaac_after.txt" ]' "isaac-pattern residue is DETECTED + written to isaac_after.txt"
# only counting real signals here — kill -0 liveness probes are allowed:
check '[ "$(printf "%s\n" "${KILL_CALLS[@]}" | grep -cE "kill -(TERM|KILL)")" = 2 ]' "...and NEVER killed: still exactly the two TERMs, zero KILLs"

echo "== F. chat_ok response-shape law (2026-12-05 false-failure)"
MOCK_SERVE=1
CHAT_BODY="$CHAT_OBSERVED"
check 'chat_ok >/dev/null 2>&1' "LIVE-CAPTURED Basalt reasoning reply (content=null, reasoning filled, 8 tokens) -> HEALTHY (the shape that false-aborted the manual run)"
CHAT_BODY='{"choices":[{"message":{"role":"assistant","content":"OK"},"finish_reason":"stop"}],"usage":{"completion_tokens":1}}'
check 'chat_ok >/dev/null 2>&1' "plain content answer -> HEALTHY"
CHAT_BODY='{"choices":[{"message":{"role":"assistant","content":"","reasoning_content":"because the task needs a plan first..."},"finish_reason":"length"}]}'
check 'chat_ok >/dev/null 2>&1' "content empty-string but reasoning present -> HEALTHY"
CHAT_BODY='{"choices":[{"message":{"role":"assistant","content":null},"finish_reason":"length"}],"usage":{"completion_tokens":12}}'
check 'chat_ok >/dev/null 2>&1' "content=null, no reasoning text, but 12 tokens generated -> HEALTHY (engine inferred)"
CHAT_BODY='{"choices":[{"message":{"role":"assistant","content":null,"reasoning_content":null},"finish_reason":"length"}],"usage":{"completion_tokens":0}}'
check '! chat_ok >/dev/null 2>&1' "ZERO evidence (all null, 0 tokens) -> UNHEALTHY"
CHAT_BODY='{"error":{"message":"model not loaded"}}'
check '! chat_ok >/dev/null 2>&1' "error-field response -> UNHEALTHY"
CHAT_BODY='not json at all {'
check '! chat_ok >/dev/null 2>&1' "malformed JSON -> UNHEALTHY"
CHAT_BODY='{"model":"qwen3.8-flash-next-iq3_s"}'
check '! chat_ok >/dev/null 2>&1' "no choices -> UNHEALTHY"
CHAT_BODY=''
check '! chat_ok >/dev/null 2>&1' "empty body (server answered nothing) -> UNHEALTHY"
MOCK_SERVE=0
check '! chat_ok >/dev/null 2>&1' "connection refused -> UNHEALTHY"
CHAT_BODY="$CHAT_OBSERVED" MOCK_SERVE=1

rm -rf "$LOGD"
echo
if [ "$fail_n" != 0 ]; then
    echo "E8F_SELFTEST_FAILED ($fail_n/$((ok_n+fail_n)))"
    exit 1
fi
echo "E8F_SELFTEST_OK ($ok_n items; mocked tmux/pgrep/curl/kill only — no real process, session, port, or GPU was touched)"
