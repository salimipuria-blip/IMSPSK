#!/usr/bin/env bash
# Idempotent OpenCode starter for Codespaces devcontainer lifecycle (postStartCommand).
# Starts the server only when nothing listens on the approved port. Never widens
# port visibility, never grants permanent approval, never reads/prints a provider
# key (keys stay in the platform secret store, referenced via environment).
# A lock file serializes concurrent lifecycle runs so two wakes cannot start
# two servers; an optional OPENCODE_HEALTH_URL turns the TCP probe into an
# HTTP health check when the deployment exposes one on loopback.
set -euo pipefail
PORT="${OPENCODE_PORT:-4096}"
LOG="${OPENCODE_LOG:-$HOME/.opencode-serve.log}"
LOCK="${OPENCODE_LOCK:-$HOME/.opencode-serve.lock}"
CMD="${OPENCODE_CMD:-opencode serve --port $PORT --hostname 127.0.0.1}"
HEALTH_URL="${OPENCODE_HEALTH_URL:-}"
case "$PORT" in
  ''|*[!0-9]*) echo "FAILED: OPENCODE_PORT must be numeric" >&2; exit 2 ;;
esac
if [ "$PORT" -lt 1024 ] || [ "$PORT" -gt 65535 ]; then
  echo "FAILED: OPENCODE_PORT out of range: $PORT" >&2; exit 2
fi
case "$HEALTH_URL" in
  ''|http://127.0.0.1:*|http://localhost:*) ;;
  *) echo "FAILED: OPENCODE_HEALTH_URL must be loopback http" >&2; exit 2 ;;
esac
listening() {
  if [ -n "$HEALTH_URL" ]; then
    curl -fsS --max-time 2 "$HEALTH_URL" >/dev/null 2>&1
  else
    (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null
  fi
}
exec 9>"$LOCK"
if command -v flock >/dev/null 2>&1; then flock 9; fi
if listening; then echo "already-listening port=$PORT"; exit 0; fi
# 9>&- : the server must not inherit the lock fd, or it would hold the
# flock for its whole lifetime and every later wake would block forever.
nohup bash -c "$CMD" >>"$LOG" 2>&1 9>&- &
echo "started pid=$! port=$PORT log=$LOG"
for _ in $(seq 1 30); do
  if listening; then echo "listening port=$PORT"; exit 0; fi
  sleep 1
done
echo "FAILED: not listening on $PORT after 30s; see $LOG" >&2
exit 1
