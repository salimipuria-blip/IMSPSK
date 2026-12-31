#!/usr/bin/env python3
import json, os, pathlib, queue, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safe_defaults import JCODEMUNCH_SAFE_ENV, jcodemunch_gate
base = pathlib.Path.home() / "managed-runtime"
work = pathlib.Path(__file__).resolve().parent.parent / "work"
sample, home = str(work / "multilang"), work / "jcm-home"; home.mkdir(exist_ok=True)
env = {"PATH": os.environ["PATH"], "HOME": str(home), "CODE_INDEX_PATH": str(home / ".code-index"),
       "JCODEMUNCH_TRANSPORT": "stdio", "PYTHONDONTWRITEBYTECODE": "1", **JCODEMUNCH_SAFE_ENV}
gate = jcodemunch_gate(env, commercial=False, paid_license=False, home_isolated=True)
assert gate["ok"], gate
proc = subprocess.Popen([str(base / "venv/bin/jcodemunch-mcp")], stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1, env=env, cwd=sample)
q, errs = queue.Queue(), []
threading.Thread(target=lambda: [q.put(l) for l in proc.stdout], daemon=True).start()
threading.Thread(target=lambda: [errs.append(l.rstrip()) for l in proc.stderr], daemon=True).start()
def send(o): proc.stdin.write(json.dumps(o) + "\n"); proc.stdin.flush()
def recv(want, timeout=90):
    end = time.time() + timeout
    while time.time() < end:
        try: line = q.get(timeout=max(0.1, end - time.time())).strip()
        except queue.Empty: break
        if not line: continue
        try: obj = json.loads(line)
        except Exception: continue
        if obj.get("id") == want: return obj
    raise TimeoutError(f"id={want} stderr={errs[-10:]} poll={proc.poll()}")
try:
    send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"prod3","version":"1"}}})
    init = recv(1); print("server:", init["result"]["serverInfo"])
    send({"jsonrpc":"2.0","method":"notifications/initialized","params":{}})
    send({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"index_folder","arguments":{"path":sample}}})
    idx = recv(3); texts = [c.get("text","") for c in idx["result"]["content"] if c.get("type")=="text"]
    print("index:", texts[0][:400] if texts else idx)
    repo = None
    for t in texts:
        try:
            d = json.loads(t); repo = d.get("repo") or d.get("repo_id") or d.get("id")
            if repo: break
        except Exception: pass
    send({"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"search_symbols",
          "arguments":{"query":"zanzibar","repo":repo} if repo else {"query":"zanzibar"}}})
    srch = recv(4); stext = json.dumps(srch)
    langs = {ext: (ext in stext) for ext in (".go", ".java", ".rs", ".ts")}
    print("search file hits:", langs)
    print(stext[:600])
    ok = sum(langs.values()) >= 3
    print("MULTILANG", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)
finally:
    proc.terminate()
    try: proc.wait(timeout=10)
    except Exception: proc.kill()
