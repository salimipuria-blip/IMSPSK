#!/usr/bin/env python3
"""تست واقعی t3 v0.1.18 + پروکسی احراز: بک‌اند loopback، بدون توکن 401،
توکن اشتباه 401، توکن درست 200، سقف نرخ 429. لاگین ایجنت ارائه‌دهنده تست نمی‌شود."""
import os
import secrets
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
T3 = os.path.expanduser("~/.cache/t3-prod-fix-b/runtime/t3")
HOME = os.path.expanduser("~/.cache/t3-prod-fix-b/home")
WORK = os.path.expanduser("~/.cache/t3-prod-fix-b/work")
BACKEND, PROXY = 15718, 15719
token = secrets.token_hex(24)  # فقط در حافظه همین تست؛ چاپ نمی‌شود


def get(port, path, tok=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read()[:200], dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:200], dict(e.headers)
    except Exception as e:
        return 0, str(e).encode(), {}


env = dict(os.environ, T3CODE_HOME=HOME)
log = open(os.path.join(HERE, "work", "t3-test.log"), "w")
backend = subprocess.Popen([T3, "serve", "--host", "127.0.0.1", "--port", str(BACKEND), "--no-browser"],
                           cwd=WORK, env=env, stdout=log, stderr=subprocess.STDOUT)
proxy = None
fails = []
try:
    ready = False
    for _ in range(90):
        st, _, _ = get(BACKEND, "/")
        if st and st != 503:
            ready = True
            break
        if backend.poll() is not None:
            break
        time.sleep(1)
    print(f"backend-ready={ready} root-status={st}")
    if not ready:
        fails.append("backend-not-ready")

    penv = dict(os.environ, T3_PROXY_TOKEN=token, T3_BACKEND_PORT=str(BACKEND),
                T3_PROXY_PORT=str(PROXY), T3_PROXY_RATE="30")
    proxy = subprocess.Popen([sys.executable, os.path.join(HERE, "t3-auth-proxy.py")],
                             env=penv, stdout=log, stderr=subprocess.STDOUT)
    time.sleep(1.5)

    st, _, _ = get(PROXY, "/")
    print(f"proxy-no-token={st} (want 401)")
    if st != 401: fails.append("no-token-not-401")
    st, _, _ = get(PROXY, "/", tok="wrong-token-value-000000")
    print(f"proxy-wrong-token={st} (want 401)")
    if st != 401: fails.append("wrong-token-not-401")
    st, body, hdrs = get(PROXY, "/", tok=token)
    print(f"proxy-good-token={st} (want 200) nosniff={hdrs.get('X-Content-Type-Options')}")
    if st != 200: fails.append("good-token-not-200")
    if hdrs.get("X-Content-Type-Options") != "nosniff": fails.append("missing-nosniff")

    # سقف نرخ ۳۰/دقیقه: درخواست‌های بعدی باید 429 شوند
    codes = [get(PROXY, "/", tok=token)[0] for _ in range(35)]
    print(f"rate-limit: 200s={codes.count(200)} 429s={codes.count(429)}")
    if codes.count(429) == 0: fails.append("no-429")
finally:
    for p, name in ((proxy, "proxy"), (backend, "backend")):
        if p and p.poll() is None:
            p.send_signal(signal.SIGINT)
            try:
                print(f"{name} exit={p.wait(timeout=20)}")
            except Exception:
                p.kill(); print(f"{name} killed")
    log.close()
    for port in (BACKEND, PROXY):
        st, _, _ = get(port, "/")
        print(f"port-{port}-after-stop status={st} (want 0=closed)")
        if st != 0: fails.append(f"port-{port}-open")

print("ALL-T3-TESTS:PASS" if not fails else f"T3-TESTS:FAIL {fails}")
sys.exit(1 if fails else 0)
