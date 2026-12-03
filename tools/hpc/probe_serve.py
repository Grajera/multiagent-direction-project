#!/usr/bin/env python3
"""tools/hpc/probe_serve.py — one REAL chat completion through a
llama-server endpoint, measured through the sim's own door
(src/llm_client.LLMClient). Used by setup.slurm: "the server answers"
is proven by an executed request, never by a version print. Prints
PROBE_SERVE_OK / model-observed facts; exits nonzero otherwise.
This is a SERVING probe (trivial prompt), not mission inference."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "src"))
import llm_client  # noqa: E402

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8100/v1/chat/completions"
model = os.environ.get("E42_PROBE_MODEL", "probe")
c = llm_client.LLMClient(url, model, timeout_s=120.0, retries=1,
                         max_tokens=64)
r = c.chat([{"role": "user",
             "content": 'Reply with EXACTLY this JSON and nothing else: '
                        '{"action": "wait", "confidence": 1.0, "reason": "probe"}'}])
print("raw:", r["content"][:200].replace("\n", " "))
print(f"latency_ms={r['latency_ms']} tok_in={r['usage_prompt']} "
      f"tok_out={r['usage_completion']} tries={r['n_http_tries']}")
ok = bool(r["content"].strip()) and (r["usage_completion"] or 0) > 0
print("PROBE_SERVE_OK" if ok else "PROBE_SERVE_FAILED")
sys.exit(0 if ok else 1)
