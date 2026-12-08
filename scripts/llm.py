#!/usr/bin/env python3
"""Groq client for the rubric experiment.

Uses the exact same credential-surrogate mechanism, endpoint and browser UA
as ~/workspace/custom-connectors/custom.groq/bin/groq_call.py, but supports
multi-turn message lists and temperature (groq_call.py's CLI only sends a
single user message with default temperature, which the experiment protocol
cannot use). Same free-tier channel, zero paid fallback.
"""
import json, sys, time, urllib.request, urllib.error

sys.path.insert(0, "/home/hatch/workspace/custom-connectors/custom.groq/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://api.groq.com"
HOSTS = ["api.groq.com"]
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")


class RateLimited(Exception):
    pass


def chat(messages, model="openai/gpt-oss-120b", temperature=0.7, max_retries=6):
    """One chat completion. On HTTP 429: wait 60s and retry the same call.
    Returns (content, usage_dict). Raises RateLimited after max_retries."""
    body = {"model": model, "messages": messages, "temperature": temperature}
    data = json.dumps(body).encode()
    last_err = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(BASE + "/openai/v1/chat/completions", data=data, method="POST")
        req.add_header("User-Agent", UA)
        req.add_header("Accept", "application/json")
        req.add_header("Content-Type", "application/json")
        add_surrogate_to_request(req, "custom.groq", allowed_hosts=HOSTS)
        try:
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
                out = read_json_response(r)
            msg = out["choices"][0]["message"]
            content = msg.get("content") or ""
            if not content and msg.get("reasoning"):
                content = msg["reasoning"]
            return content, out.get("usage", {})
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429:
                if attempt < max_retries:
                    wait = 60
                    ra = e.headers.get("Retry-After") if e.headers else None
                    if ra:
                        try:
                            wait = max(5, min(300, float(ra)))
                        except ValueError:
                            pass
                    print(f"[llm] 429 rate limited, waiting {wait}s (retry {attempt+1}/{max_retries})", flush=True)
                    time.sleep(wait)
                    continue
                raise RateLimited(f"429 persisted after {max_retries} retries")
            raise
    raise RateLimited(str(last_err))
