#!/usr/bin/env python3
"""llm_client.py — entry 42 (DESIGN §12.10): the ONLY network door in
the sim core, and it is stdlib-only. An OpenAI-compatible chat endpoint
(llama.cpp llama-server / vLLM / any OpenAI-shape server) behind one
function; every other module reaches LLM inference ONLY through this
file plus the policy seam in src/policy.py.

NO FAKERY LAW (the brief's own words: "Do not create scripted model
conversations or claim mock inference is real inference"):
  * the live path posts real prompts to a real endpoint and records
    what the model ACTUALLY returned (raw text included, ledgered).
  * the REPLAY path is for AUDIT re-runs only: check.py's DETERMINISM
    gate re-runs a live LLM run from scenario.json, and the recorded
    model outputs ride that file as scenario DATA (the isaac_feed
    precedent — agent.py's eye law does exactly this for pixels).
    A replay row whose (agent, legal mask, obs hash) does not match
    the re-run RAISES — replay can confirm, never invent.
  * a run is LIVE iff the spec has no `rows`; the ledger file names
    which is which; the runner rewrites the spec at dump time, so a
    live run's scenario.json (the trace's self-contained truth)
    always carries replay rows — the live endpoint spec lives in the
    llm ledger + the run's E42 notes.

shape:
  * chat(messages) -> dict(content, usage_prompt, usage_completion,
    latency_ms, n_http_tries). transport injectable for tests; default
    urllib (zero new dependencies — the sim core's zero-dep law).
  * retries cover TRANSPORT only (connect/timeout/5xx): a model that
    answers badly is a MODEL fact and is recorded, not retried away.

run `python3 -I src/llm_client.py` for LLM_CLIENT_CHECK_OK / _FAILED —
executed against a LOCAL stdlib http.server (a canned OpenAI-shape
reply — the gate's transport, clearly labeled stub, never a run's
evidence), both retry arms (500 then 200; connect-refused exhausted),
the timeout arm, and the missing-content refusal.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

OPENAI_PATH_HINT = "/v1/chat/completions"


class LLMError(Exception):
    """transport/protocol failure. The policy layer decides the
    fallback; this file never silently returns a default action."""


class LLMClient:
    def __init__(self, endpoint: str, model: str, timeout_s: float = 45.0,
                 temperature: float = 0.0, max_tokens: int = 160,
                 retries: int = 2):
        if not endpoint.startswith(("http://", "https://")):
            raise LLMError(f"endpoint {endpoint!r} is not an http(s) URL")
        self.endpoint = endpoint
        self.model = str(model)
        self.timeout_s = float(timeout_s)
        self.temperature = float(temperature)
        self.max_tokens = int(max_tokens)
        self.retries = int(retries)
        self.transport = None   # test seam: fn(url, payload, timeout)->dict

    def chat(self, messages: list[dict]) -> dict:
        payload = {"model": self.model, "messages": messages,
                   "temperature": self.temperature,
                   "max_tokens": self.max_tokens, "stream": False}
        t0 = time.perf_counter()
        last_err = None
        tries = 0
        for attempt in range(1, self.retries + 2):
            tries = attempt
            try:
                if self.transport is not None:
                    body = self.transport(self.endpoint, payload,
                                          self.timeout_s)
                else:
                    req = urllib.request.Request(
                        self.endpoint,
                        data=json.dumps(payload).encode(),
                        headers={"Content-Type": "application/json"},
                        method="POST")
                    with urllib.request.urlopen(req,
                                                timeout=self.timeout_s) as r:
                        body = json.loads(r.read().decode())
                if not isinstance(body, dict):
                    raise LLMError(f"non-dict response from {self.endpoint}")
                break
            except LLMError:
                raise                       # protocol — do not retry
            except (urllib.error.URLError, TimeoutError, ConnectionError,
                    json.JSONDecodeError, OSError) as e:
                last_err = e
                if attempt <= self.retries:
                    time.sleep(min(2.0 * attempt, 6.0))
        else:
            raise LLMError(
                f"endpoint {self.endpoint} unreachable after {tries} tries: "
                f"{last_err}")
        try:
            choice = body["choices"][0]
            content = choice["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise LLMError(f"malformed chat-completion body from "
                           f"{self.endpoint}: {e}")
        if content is None:
            raise LLMError("null content — server answered nothing")
        usage = body.get("usage") or {}
        return {"content": str(content),
                "usage_prompt": usage.get("prompt_tokens"),
                "usage_completion": usage.get("completion_tokens"),
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 3),
                "n_http_tries": tries}


# ------------------------------------------------------------------ gate

def _check() -> bool:
    import http.server
    import threading

    ok = True

    def say(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  {'ok ' if cond else 'FAIL'} {what}")

    # STUB endpoint for the GATE ONLY — a canned reply, clearly a
    # transport test, never evidence of model behavior.
    state = {"calls": 0}

    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n))
            assert body["model"] == "stub-model", "model name must ride"
            state["calls"] += 1
            if state["calls"] == 1:
                self.send_response(500)      # retry arm fires here
                self.end_headers()
                return
            out = json.dumps({
                "choices": [{"message": {
                    "role": "assistant", "content": '{"action": "wait"}'}}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 4}
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        c = LLMClient(f"http://127.0.0.1:{port}{OPENAI_PATH_HINT}",
                      "stub-model", timeout_s=5.0, retries=1)
        r = c.chat([{"role": "user", "content": "pick"}])
        say(r["content"] == '{"action": "wait"}' and state["calls"] == 2
            and r["n_http_tries"] == 2,
            "500 then 200: TRANSPORT retried, content returned verbatim, "
            "usage recorded")
        say(r["usage_prompt"] == 12 and r["usage_completion"] == 4
            and r["latency_ms"] >= 0.0,
            "server-stated token usage rides (measured, not counted-by-hand)")

        refused = LLMClient("http://127.0.0.1:1/nope", "stub-model",
                            timeout_s=2.0, retries=1)
        try:
            refused.chat([{"role": "user", "content": "x"}])
            say(False, "connect-refused must RAISE LLMError")
        except LLMError:
            say(True, "connect-refused raises LLMError (policy decides fallback)")

        slow = LLMClient("http://10.255.255.1:9/sink", "stub-model",
                         timeout_s=0.3, retries=0)
        t0 = time.perf_counter()
        try:
            slow.chat([{"role": "user", "content": "x"}])
            say(False, "unreachable host must RAISE")
        except LLMError:
            say(time.perf_counter() - t0 < 30.0,
                "timeout path bounded (no infinite wait inside a mission)")

        def bad_transport(url, payload, timeout):
            return {"nope": 1}
        c.transport = bad_transport
        try:
            c.chat([{"role": "user", "content": "x"}])
            say(False, "malformed body must RAISE, never default")
        except LLMError as e:
            say("malformed" in str(e),
                "malformed body REFUSES loudly (protocol errors are not retried)")
    finally:
        srv.shutdown()

    print("LLM_CLIENT_CHECK_OK" if ok else "LLM_CLIENT_CHECK_FAILED")
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if _check() else 1)
