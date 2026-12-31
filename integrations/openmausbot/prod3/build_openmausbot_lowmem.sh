#!/bin/bash
# Memory-optimized sequential build for OpenMausBot (official `pnpm build` = tsc -b && tsc server && vite build, OOMed).
# Same steps, one at a time, capped heap, single-threaded libuv/rollup. No source changes.
set -u
REPO=~
cd "$REPO" || exit 2
export NODE_OPTIONS="--max-old-space-size=3072"  # 640/1536 abort vite (134); 3072 fits the 6GiB cell when run alone UV_THREADPOOL_SIZE=1
# tsc here is the native (Go) build: NODE_OPTIONS does not cap it, GOMEMLIMIT does
export GOMEMLIMIT=1200MiB GOGC=30 GOMAXPROCS=1
export VITE_CJS_TRACE=0 CI=1
step() { echo "== $1 $(date -Is) avail_kb=$(awk '/MemAvailable/{print $2}' /proc/meminfo)"; shift; timeout 900 nice -n 10 "$@"; echo "exit=$?"; }
step "tsc -b" ./node_modules/.bin/tsc -b
step "tsc server" ./node_modules/.bin/tsc -p tsconfig.server.json
step "vite build" ./node_modules/.bin/vite build --minify esbuild
echo "LOWMEM_BUILD_DONE avail_kb=$(awk '/MemAvailable/{print $2}' /proc/meminfo)"
