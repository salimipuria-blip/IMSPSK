#!/usr/bin/env bash
# Idempotent OpenCode starter for Codespaces devcontainer lifecycle
# (postStartCommand). Hardened 2026-12-29 (prod3):
#  - strict loopback health URL (rejects userinfo bypass 127.0.0.1:80@evil)
#  - health probe ignores proxy env, follows no redirects, optional body marker
#    so a foreign process on the port is not mistaken for OpenCode
#  - refuses public bind (0.0.0.0/::) in the start command: no unauthenticated
#    public exposure by accident
#  - lock/log symlink refusal, umask 077, flock required (fail closed),
#    bounded flock wait, fast-fail when the child dies, port overflow guard
# Never widens port visibility, never grants permanent approval, never
# reads/prints a provider key (platform secret store via environment only).
set -euo pipefail
umask 077
PORT="${OPENCODE_PORT:-4096}"
LOG="${OPENCODE_LOG:-$HOME/.opencode-serve.log}"
LOCK="${OPENCODE_LOCK:-$HOME/.opencode-serve.lock}"
CMD="${OPENCODE_CMD:-opencode serve --port $PORT --hostname 127.0.0.1}"
HEALTH_URL="${OPENCODE_HEALTH_URL:-}"
HEALTH_MARKER="${OPENCODE_HEALTH_MARKER:-}"
WAIT_SECS="${OPENCODE_WAIT_SECS:-30}"

fail() { echo "FAILED: $*" >&2; exit 2; }

case "$PORT" in ''|*[!0-9]*) fail "OPENCODE_PORT must be numeric";; esac
[ "${#PORT}" -le 5 ] || fail "OPENCODE_PORT out of range"
PORT=$((10#$PORT))
{ [ "$PORT" -ge 1024 ] && [ "$PORT" -le 65535 ]; } || fail "OPENCODE_PORT out of range: $PORT"
case "$WAIT_SECS" in ''|*[!0-9]*) fail "OPENCODE_WAIT_SECS must be numeric";; esac
[ "${#WAIT_SECS}" -le 3 ] || fail "OPENCODE_WAIT_SECS out of range"

if [ -n "$HEALTH_URL" ]; then
  # Exact shape only: http://127.0.0.1:PORT/path or http://localhost:PORT/path
  # No userinfo (@), no fragment, port must equal OPENCODE_PORT.
  if ! printf '%s' "$HEALTH_URL" | grep -Eq "^http://(127\.0\.0\.1|localhost):${PORT}(/[A-Za-z0-9._~/-]*)?$"; then
    fail "OPENCODE_HEALTH_URL must be loopback http on port $PORT without userinfo"
  fi
fi
case " $CMD " in
  *" 0.0.0.0 "*|*" --hostname=0.0.0.0 "*|*" :: "*|*" --hostname=:: "*)
    fail "refusing public bind in OPENCODE_CMD (unauthenticated exposure)";;
esac
for p in "$LOCK" "$LOG"; do
  [ -L "$p" ] && fail "refusing symlinked path: $p"
  mkdir -p "$(dirname "$p")"
done
command -v flock >/dev/null 2>&1 || fail "flock required for safe concurrent wakes"

listening() {
  if [ -n "$HEALTH_URL" ]; then
    local body
    body="$(curl -fsS --noproxy '*' --max-redirs 0 --max-time 2 \
      "$HEALTH_URL" 2>/dev/null)" || return 1
    [ -z "$HEALTH_MARKER" ] || printf '%s' "$body" | grep -qF "$HEALTH_MARKER"
  else
    (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null
  fi
}

exec 9>"$LOCK"
flock -w 60 9 || fail "could not acquire wake lock within 60s"
if listening; then echo "already-listening port=$PORT"; exit 0; fi
# 9>&- : child must not inherit the lock fd or it holds flock for life.
nohup bash -c "$CMD" >>"$LOG" 2>&1 9>&- &
PID=$!
echo "started pid=$PID port=$PORT log=$LOG"
for _ in $(seq 1 "$WAIT_SECS"); do
  if listening; then echo "listening port=$PORT pid=$PID"; exit 0; fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "FAILED: server exited during startup; see $LOG" >&2; exit 1
  fi
  sleep 1
done
echo "FAILED: not listening on $PORT after ${WAIT_SECS}s; see $LOG" >&2
exit 1
