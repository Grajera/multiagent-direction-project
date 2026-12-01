#!/bin/bash
# entry-40 STRATA SERVING PROBE (DESIGN §12.9.18 PART 7): Strata is
# NEVER stopped this entry — its serving impact is MEASURED. A tiny
# OpenAI-compatible request to the local server (the server reports
# prompt/predicted tokens/s in .timings) run BEFORE the training
# pool, periodically DURING, and AFTER; one line per probe into
# out/e40_strata_probe.log. Read-only usage of the author's own
# local model server: no config change, no restart, tiny prompt.
cd "$(dirname "$0")/.."
TAG="${1:-probe}"
out=out/e40_strata_probe.log
start=$(date +%s.%N)
resp=$(curl -s -m 120 localhost:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen3.8-flash-next-iq3_s","messages":[{"role":"user","content":"Reply with exactly: OK"}],"max_tokens":8,"temperature":0}')
end=$(date +%s.%N)
echo "$resp" | python3 -c "
import sys, json
tag, t0, t1 = '$TAG', float('$start'), float('$end')
try:
    d = json.load(sys.stdin)
    t = d.get('timings', {})
    print(f'{tag}: wall {t1-t0:.2f}s predicted {t.get(\"predicted_per_second\",0):.1f} tok/s prompt {t.get(\"prompt_per_second\",0):.1f} tok/s tokens {t.get(\"predicted_n\",\"?\")}')
except Exception as e:
    print(f'{tag}: PROBE ERROR {e}')
" >> "$out"
tail -1 "$out"
