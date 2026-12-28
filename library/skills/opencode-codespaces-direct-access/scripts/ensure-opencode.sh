#!/usr/bin/env bash
# Idempotent OpenCode starter for Codespaces devcontainer lifecycle (postStartCommand).
# Starts the server only when nothing listens on the approved port. Never widens
# port visibility, never grants permanent approval, never reads/prints a provider
# key (keys stay in the platform secret store, referenced via environment).
set -euo pipefail
PORT="${OPENCODE_PORT:-4096}"
LOG="${OPENCODE_LOG:-$HOME/.opencode-serve.log}"
CMD="${OPENCODE_CMD:-opencode serve --port $PORT --hostname 127.0.0.1}"
if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then
  exec 3>&- 3<&- || true
  echo "already-listening port=$PORT"
  exit 0
fi
nohup bash -c "$CMD" >>"$LOG" 2>&1 &
echo "started pid=$! port=$PORT log=$LOG"
for _ in $(seq 1 30); do
  if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then exec 3>&- 3<&- || true; echo "listening port=$PORT"; exit 0; fi
  sleep 1
done
echo "FAILED: not listening on $PORT after 30s; see $LOG" >&2
exit 1
