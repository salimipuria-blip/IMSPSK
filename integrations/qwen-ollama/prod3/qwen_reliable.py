#!/usr/bin/env python3
"""Reliability harness for small local models (Qwen 1.5B via Ollama loopback).

Small models are not trusted free-form: temperature 0, JSON-schema-shaped prompt,
deterministic verifier, bounded retries, then escalate (raise) instead of guessing.
Transport is injectable for unit tests; default is loopback Ollama only.
"""
import json, urllib.request
from safe_defaults import verify_structured

def ollama_generate(prompt, model="qwen2.5:1.5b", host="127.0.0.1:21434", num_ctx=2048):
    if not host.startswith("127.0.0.1:"): raise ValueError("loopback only")
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json",
                       "options": {"num_ctx": num_ctx, "temperature": 0}}).encode()
    req = urllib.request.Request(f"http://{host}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())["response"]

def reliable_json(task, required_keys, generate=ollama_generate, max_retries=2):
    prompt = (f"{task}\nReply with ONLY a JSON object with keys: {required_keys}. No prose.")
    last = None
    for attempt in range(max_retries + 1):
        text = generate(prompt)
        v = verify_structured(text, required_keys)
        if v["ok"]: return {"obj": v["obj"], "attempts": attempt + 1}
        last = v["reason"]
        prompt += f"\nPrevious reply was invalid ({last}). Reply with ONLY the JSON object."
    raise RuntimeError(f"model output unverifiable after {max_retries+1} attempts: {last}; escalate, do not guess")

if __name__ == "__main__":
    import sys
    print(json.dumps(reliable_json(sys.argv[1] if len(sys.argv) > 1 else "Return answer OK",
                                   ["answer"]), ensure_ascii=False))
