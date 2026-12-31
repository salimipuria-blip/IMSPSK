#!/usr/bin/env bash
# Sleep/wake simulation + hardening tests for ensure-opencode.sh.
# Fake server only, loopback only, scratch dir only. Cleans up its PIDs.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
SCRATCH="$(mktemp -d)"
PORT=14098
export OPENCODE_PORT=$PORT
export OPENCODE_LOG="$SCRATCH/serve.log"
export OPENCODE_LOCK="$SCRATCH/serve.lock"
export OPENCODE_HEALTH_URL="http://127.0.0.1:$PORT/health"
export OPENCODE_HEALTH_MARKER="opencode-ok"
export OPENCODE_WAIT_SECS=15
FAILS=0
say() { if [ "$2" = 0 ]; then echo "PASS $1"; else echo "FAIL $1"; FAILS=$((FAILS+1)); fi; }
cleanup() { pkill -f "fake_server.py $PORT" 2>/dev/null; rm -rf "$SCRATCH"; }
trap cleanup EXIT

cat > "$SCRATCH/fake_server.py" <<'PY'
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"opencode-ok" if self.path == "/health" else b"other"
        self.send_response(200); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
PY
export OPENCODE_CMD="python3 $SCRATCH/fake_server.py $PORT"

# 1) Cold start (wake) + health marker
out="$(bash "$HERE/ensure-opencode.sh")"; rc=$?
say "cold start exit 0" "$([ $rc = 0 ] && echo 0 || echo 1)"
curl -fsS --noproxy '*' "http://127.0.0.1:$PORT/health" | grep -q opencode-ok
say "health 200 with marker" "$?"

# 2) Idempotent second wake
out="$(bash "$HERE/ensure-opencode.sh")"
echo "$out" | grep -q already-listening; say "second wake already-listening" "$?"

# 3) Concurrent wakes after simulated sleep (kill server): exactly one start
pkill -f "fake_server.py $PORT"; sleep 1
bash "$HERE/ensure-opencode.sh" >"$SCRATCH/a.out" 2>&1 &
bash "$HERE/ensure-opencode.sh" >"$SCRATCH/b.out" 2>&1 &
wait
starts="$(cat "$SCRATCH/a.out" "$SCRATCH/b.out" | grep -c '^started' || true)"
say "concurrent wakes: exactly one start ($starts)" "$([ "$starts" = 1 ] && echo 0 || echo 1)"
curl -fsS --noproxy '*' "http://127.0.0.1:$PORT/health" >/dev/null
say "server healthy after sleep/wake cycle" "$?"

# 4) Guards: each must exit 2 and start nothing
guard() { # name, env assignments...
  local name="$1"; shift
  env "$@" bash "$HERE/ensure-opencode.sh" >/dev/null 2>&1; local rc=$?
  say "guard: $name (exit $rc)" "$([ $rc = 2 ] && echo 0 || echo 1)"
}
guard "non-numeric port" OPENCODE_PORT=abc
guard "port overflow" OPENCODE_PORT=99999999999999999999
guard "privileged port" OPENCODE_PORT=80
guard "health userinfo bypass" OPENCODE_HEALTH_URL="http://127.0.0.1:$PORT@evil.example/health"
guard "health external host" OPENCODE_HEALTH_URL="http://evil.example:$PORT/health"
guard "health port mismatch" OPENCODE_HEALTH_URL="http://127.0.0.1:9999/health"
guard "health https loopback rejected (shape)" OPENCODE_HEALTH_URL="https://127.0.0.1:$PORT/health"
guard "public bind refused" OPENCODE_CMD="opencode serve --port $PORT --hostname 0.0.0.0"
ln -s "$SCRATCH/target" "$SCRATCH/link.lock"
guard "symlinked lock refused" OPENCODE_LOCK="$SCRATCH/link.lock"
ln -s "$SCRATCH/target2" "$SCRATCH/link.log"
guard "symlinked log refused" OPENCODE_LOG="$SCRATCH/link.log"

# 5) Foreign process on port without marker is NOT accepted as OpenCode:
#    health probe must fail, starter tries to start, child cannot bind and
#    dies -> fast fail exit 1 (not false already-listening).
pkill -f "fake_server.py $PORT"; sleep 1
python3 -c "
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b'foreign')
    def log_message(self,*a): pass
HTTPServer(('127.0.0.1',$PORT),H).serve_forever()" &
FOREIGN=$!
sleep 1
bash "$HERE/ensure-opencode.sh" >"$SCRATCH/foreign.out" 2>&1; rc=$?
say "foreign process not mistaken for OpenCode (exit $rc)" "$([ $rc = 1 ] && echo 0 || echo 1)"
kill $FOREIGN 2>/dev/null; sleep 1

# 6) Immediate-crash command fast-fails (well under WAIT_SECS)
t0=$(date +%s)
OPENCODE_CMD="false" OPENCODE_WAIT_SECS=15 bash "$HERE/ensure-opencode.sh" >/dev/null 2>&1; rc=$?
t1=$(date +%s)
say "crashing server fast-fail exit $rc in $((t1-t0))s" \
  "$([ $rc = 1 ] && [ $((t1-t0)) -lt 10 ] && echo 0 || echo 1)"

# 7) Proxy env must not divert loopback health probe
bash "$HERE/ensure-opencode.sh" >/dev/null 2>&1
http_proxy="http://127.0.0.1:9" https_proxy="http://127.0.0.1:9" \
  bash "$HERE/ensure-opencode.sh" | grep -q already-listening
say "proxy env ignored for loopback probe" "$?"

pkill -f "fake_server.py $PORT"; sleep 1
curl -fsS --max-time 2 --noproxy '*' "http://127.0.0.1:$PORT/health" >/dev/null 2>&1
say "port closed at end" "$([ $? != 0 ] && echo 0 || echo 1)"
echo; echo "$FAILS failures"
[ "$FAILS" = 0 ]
