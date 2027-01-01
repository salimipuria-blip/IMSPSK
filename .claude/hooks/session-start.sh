#!/bin/bash
# Cloud-session setup: install lithos dev dependencies (vite) so
# `npm test && npm run build` work from the first command. psk has none.
set -euo pipefail

if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/lithos"

# lithos/package-lock.json is tracked (and carries the pinned vite version the security audit
# checks), so install exactly that: `npm install` would re-resolve ranges and could pull a
# different vite than the audited one.
npm ci --ignore-scripts --no-audit --no-fund --loglevel=error
