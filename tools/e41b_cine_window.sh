#!/usr/bin/env bash
# entry 41b (the author's FINAL visual correction) — the ONE targeted
# GPU window that produces the corrected cinematic recording of
# out/x1_adaptive_live_v2_cut, plus the render-product A/B probe the
# batch-check investigation owes. ONE command, trap-guarded so Strata
# NEVER stays down — same shape as tools/e41_gpu_window.sh, which this
# file does NOT replace (that one re-rendered the ten live dirs).
#
# WHY author-side (the fact, restated because it binds here): on this
# box the agent conversation itself is served by Strata
# (~/Strata/run-iq3_s.sh), so a kill from inside the session would
# interrupt an ACTIVE request — the agent's own. The author's brief
# says it twice: "Do not stop Strata from the current Claude session"
# and "we will run one targeted GPU recording". The CPU side (entry
# 41b) PREPARED and TESTED everything (--cine plan self-check, the
# 58-pin VISUAL_PLAYBACK_CHECK, the 13-item VIEW_GFX_CHECK executed
# on the installed pxr, the new pytest file); only the author's own
# terminal pulls the trigger.
#
# WHAT RUNS, in order, single writer -> out/e41b_cine_window_<stamp>/window.log:
#   0. hard author guard (E41B_AUTHOR_WINDOW=yes) + CPU PREFLIGHTS of
#      the NEW code, all with Strata UP (nothing is killed to find an
#      API typo — the --gfx-check law):
#        python3 -I isaac/cine_law.py --self-check
#        python3     isaac/visual_playback.py --self-check
#        python3     isaac/visual_playback.py --ui-check
#        "$VENV/bin/python" isaac/visual_playback.py --gfx-check
#      then the pre-kill probes (strata healthy; no Isaac already up).
#   1. stop Strata; TRAP re-starts + verifies it on ANY exit.
#   2. the entry-29/41b A/B probe, CPU-cheap question, GPU answer:
#      re-render the SAME dead capture (rover_b/crash_w_t00243.00.png)
#      through the warm law in the TWO dirs that carried the frozen
#      feed hash in batch isaac_batch_20261201_135643 (cam2_blind_u +
#      x1_adaptive_live_d0). Writes ONLY out/render_probe_* — no
#      pinned dir is touched. This is investigation, not suppression:
#      dead in the batch process, alive in the probe process =
#      render-product flakiness, and it also discharges the targeted-
#      probe debt DESIGN has tracked since entry 29.
#   3. THE one recording: ./isaac/visual.sh out/x1_adaptive_live_v2_cut
#      --offscreen --cine --speed 8 --cine-dt 0.5
#      (~400 sim s / 0.5 s = ~800 frames at 1280x720; the 2026-12-01
#      window rendered ~0.7 s/frame overhead, so budget ~10-13 min).
#      meta.json will carry the WHOLE cut plan + laws.
#      THE 41c EXIT LAW (ported from the post-mortem): NO pipe on this
#      line — tee owns the pipeline exit, and the pre-41c `| tee log
#      || say` CONTINUED past a dead Isaac (the 23:17 window's exact
#      class). rc is captured into VIS_RC, echoed INTO the log as
#      ISAAC_PROCESS_RC, and a NONZERO rc ENDS the window (the trap
#      still restores strata). The encode step must never run on a
#      corpse of a recording.
#   4. Strata BACK UP, verified, BEFORE anything CPU-side runs. The
#      chosen recording dir must be NEWER than this window's STAMP and
#      carry meta clean_exit=true with frames>0 — an older dir (or a
#      cut one) is not "the final demo", and the e41c orphan-artifact
#      class says a stale newest-dir is exactly how a failed render
#      gets laundered into a success line.
#   5. CPU encode (Strata up, no GPU): fps that turns ~800 frames into
#      a ~64 s demo (800 / 12.5 fps; stated PRESENTATION acceleration
#      ~6.2x, every frame's real sim t rides the sidecar), SHORT cards:
#        "$VENV/bin/python" isaac/encode_video.py <newdir> \
#            --fps 12.5 --present --compact-cards --card-seconds 2
#      then the entry-41 auditor on the fresh rows (the technical
#      caption law is UNMOVED by --cine, so HUD_AUDIT_OK is expected —
#      if it FAILS, the presentation HUD drifted the audit chain and
#      the entry is NOT done):
#        python3 -I tools/e41_hud_audit.py <newdir>
#      and the honest frame/time accounting:
#        python3 -I - <<'EOF'  (prints frame count + t span)
set -uo pipefail
cd "$(dirname "$0")/.."
VENV=/home/michael/projects/Class/FinalProject/.venv-isaaclab
STAMP=$(date +%Y%m%d_%H%M%S)
LOGD="out/e41b_cine_window_$STAMP"
mkdir -p "$LOGD"
LOG="$LOGD/window.log"
exec > >(tee -a "$LOG") 2>&1
say() { echo "[$(date +%H:%M:%S)] $*"; }

say "e41b cine GPU window — log single writer: $LOG"

if [ "${E41B_AUTHOR_WINDOW:-}" != "yes" ]; then
    say "REFUSED: E41B_AUTHOR_WINDOW=yes is not set. This window stops"
    say "the server serving this machine's agent sessions. Run it ONLY"
    say "from the AUTHOR's own terminal, interactively:"
    say "  E41B_AUTHOR_WINDOW=yes tools/e41b_cine_window.sh"
    exit 1
fi

# ---- 0. CPU preflights of the NEW code, strata UP, nothing killed
say "preflight A: cine law self-check"
python3 -I isaac/cine_law.py --self-check > "$LOGD/cine_selfcheck.log" 2>&1 \
    || { say "ABORT: CINE_LAW_SELFCHECK_FAILED — refusing the window"; exit 1; }
say "preflight B: window static gate"
python3 isaac/visual_playback.py --self-check > "$LOGD/vp_selfcheck.log" 2>&1 \
    || { say "ABORT: VISUAL_PLAYBACK_CHECK failed"; exit 1; }
say "preflight C: UI compat (installed build declarations)"
python3 isaac/visual_playback.py --ui-check > "$LOGD/ui_check.log" 2>&1 \
    || { say "ABORT: UI_COMPAT_CHECK failed"; exit 1; }
say "preflight D: gfx check (installed pxr, NO Isaac launch)"
"$VENV/bin/python" isaac/visual_playback.py --gfx-check > "$LOGD/gfx_check.log" 2>&1 \
    || { say "ABORT: VIEW_GFX_CHECK failed — an API typo is not worth a GPU minute"; exit 1; }
say "all CPU preflights green"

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
say "preflight probe OK"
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

# ---- 2. the A/B probe, BOTH 2026-12-01 casualties (writes only
#           out/render_probe_*; pinned dirs untouched). The batch
#           process died on this capture in BOTH dirs (frozen feed
#           hash 771fa16b shared); a CLEAN convergence here is the
#           measurement that separates render flakiness from content.
for d in x1_adaptive_live_cam2_blind_u x1_adaptive_live_d0; do
    say "A/B probe: $d rover_b/crash_w_t00243.00.png"
    "$VENV/bin/python" isaac/render_playback.py "out/$d" \
        --probe --probe-capture rover_b/crash_w_t00243.00.png \
        2>&1 | tee "$LOGD/probe_$d.log" | tail -2 \
        || say "PROBE for $d exited non-zero — record stands, the A/B reads the jsonl"
done

# ---- 3. THE one targeted cinematic recording. NO PIPE (the 41c exit
# law): tee owns a pipeline's exit, so the pre-41c `| tee … || say`
# renamed a dead Isaac as a warning and went on to ENCODE the corpse.
# isaac/visual.sh ends in exec, so its rc IS python's; capture it,
# echo it INTO the log, nonzero ENDS the window (the trap restores).
say "CINE recording: out/x1_adaptive_live_v2_cut --offscreen --cine --speed 8 --cine-dt 0.5"
./isaac/visual.sh out/x1_adaptive_live_v2_cut --offscreen --cine \
    --speed 8 --cine-dt 0.5 > "$LOGD/visual_cine.log" 2>&1
VIS_RC=$?
echo "ISAAC_PROCESS_RC=$VIS_RC" >> "$LOGD/visual_cine.log"
say "visual --cine process exit: rc=$VIS_RC (single writer, no pipe — nothing downstream can rename it)"
if [ "$VIS_RC" -ne 0 ]; then
    say "VISUAL_CINE_FAILED (rc=$VIS_RC) — the Isaac process exited NON-ZERO."
    say "The window ENDS here; strata restores via the trap. The encode"
    say "must never run on a corpse of a recording (e41c post-mortem)."
    exit 1
fi

# ---- 4. strata back up, verified, BEFORE anything CPU-side
restore_strata
trap - EXIT

# ---- 5. CPU encode + audit (strata up, no GPU). The dir must be NEW
# to THIS window and meta must say the render ENDED, not was cut —
# otherwise an older pinned recording would be silently re-encoded and
# called the final demo (the e41c orphan-artifact class).
NEW=$(ls -1dt out/x1_adaptive_live_v2_cut/isaac/visual_recording/*/ 2>/dev/null | head -1)
NEW=${NEW%/}
NEWBASE=${NEW##*/}
if [ -z "$NEW" ] || [[ ! "$NEWBASE" > "$STAMP" ]]; then
    say "NO NEW recording dir (newest='${NEWBASE:-none}', window STAMP=$STAMP)"
    say "— the render produced nothing after this window began; window ends"
    exit 1
fi
python3 -I - "$NEW" <<'EOF' || { say "RENDER_META_GATE_FAILED — meta.json does not prove a complete clean render; window ends"; exit 1; }
import json, sys
from pathlib import Path
meta = json.loads((Path(sys.argv[1]) / "meta.json").read_text())
ok = bool(meta.get("clean_exit")) and int(meta.get("frames") or 0) > 0
print(f"render meta: clean_exit={meta.get('clean_exit')} frames={meta.get('frames')}")
sys.exit(0 if ok else 1)
EOF

# run_step NAME EXPECTED_TOKEN cmd... — green ONLY when the child's
# OWN rc is 0 AND its named verdict token is in its log (RC echoed
# INTO the log; a tee/wrapper exit is not the child's — 41c law).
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
say "encode (video duration = frames/fps; ~800/12.5 = ~64 s of the 400 s mission at ~6.2x — a STATED presentation acceleration, every frame's sim t rides the sidecar):"
run_step encode ENCODE_OK \
    "$VENV/bin/python" isaac/encode_video.py "$NEW" --fps 12.5 \
    --present --compact-cards --card-seconds 2
say "audit (the technical caption law is UNMOVED by --cine — HUD_AUDIT_OK expected):"
run_step hud_audit HUD_AUDIT_OK python3 -I tools/e41_hud_audit.py "$NEW"
say "accounting:"
python3 -I - "$NEW" <<'EOF'
import json, sys
from pathlib import Path
rec = Path(sys.argv[1])
rows = [json.loads(l) for l in (rec / "events.jsonl").read_text().splitlines() if l.strip()]
fr = [r for r in rows if r.get("kind") == "frame"]
ts = [r["t"] for r in fr]
print(f"frames {len(fr)}  sim t {min(ts):g}..{max(ts):g} s  "
      f"monotonic {all(b > a for a, b in zip(ts, ts[1:]))}")
meta = json.loads((rec / "meta.json").read_text())
print(f"clean_exit={meta['clean_exit']}  frames={meta['frames']}  "
      f"cine segments={len(meta['cine']['plan'])}  cadence={meta['cine']['cadence_s_sim_nominal']} s")
print("video_s =", len(fr) / 12.5, "at --fps 12.5")
EOF
say "WINDOW COMPLETE — strata up: $(tmux has-session -t strata 2>&1 && echo yes)"
say "then the author eyeballs the mp4s BY HAND (no image encoder in-session — the"
say "eyeball pass has been OWED since entry 35 and now covers the cine reel too)."
