#!/bin/sh
# تست اثباتی سندباکس: هر ادعا با assert و exit code جدا سنجیده می‌شود.
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
WORK="$DIR/work/sandbox"
mkdir -p "$WORK"
echo "seed-data" > "$WORK/in.txt"
FAIL=0
check() { if [ "$2" = "$3" ]; then echo "PASS $1"; else echo "FAIL $1 got=[$2] want=[$3]"; FAIL=1; fi; }

OUT="$(FAKE_SECRET=should-not-leak "$DIR/sandbox-run.sh" "$WORK" /bin/sh -c '
echo "in:$(cat in.txt)"
echo ok > out.txt && echo "work-write:ok"
touch /etc/pwn 2>/dev/null && echo "etc-write:ALLOWED" || echo "etc-write:blocked"
ls /home >/dev/null 2>&1 && echo "home:visible" || echo "home:hidden"
ls /root >/dev/null 2>&1 && echo "root:visible" || echo "root:hidden"
echo "secret-env:$(env | grep -c FAKE_SECRET || true)"
echo "hostname:$(hostname)"
timeout 4 curl -s -o /dev/null https://example.com 2>/dev/null && echo "net:allowed" || echo "net:blocked"
echo "ulimit-t:$(ulimit -t) ulimit-v:$(ulimit -v) ulimit-f:$(ulimit -f)"
')"
echo "$OUT"
check "read-seed"    "$(echo "$OUT" | grep -c 'in:seed-data')" "1"
check "work-write"   "$(echo "$OUT" | grep -c 'work-write:ok')" "1"
check "etc-blocked"  "$(echo "$OUT" | grep -c 'etc-write:blocked')" "1"
check "home-hidden"  "$(echo "$OUT" | grep -c 'home:hidden')" "1"
check "root-hidden"  "$(echo "$OUT" | grep -c 'root:hidden')" "1"
check "env-scrubbed" "$(echo "$OUT" | grep -c 'secret-env:0')" "1"
check "hostname"     "$(echo "$OUT" | grep -c 'hostname:sandbox')" "1"
check "net-blocked"  "$(echo "$OUT" | grep -c 'net:blocked')" "1"
check "out-file"     "$(cat "$WORK/out.txt")" "ok"

# سقف CPU/دیواری: حلقه بی‌پایان باید کشته شود، نه اینکه آویزان بماند
START=$(date +%s)
"$DIR/sandbox-run.sh" "$WORK" /bin/sh -c 'while :; do :; done' >/dev/null 2>&1
CODE=$?
ELAPSED=$(( $(date +%s) - START ))
echo "cpu-loop killed exit=$CODE elapsed=${ELAPSED}s"
if [ "$CODE" -ne 0 ] && [ "$ELAPSED" -le 20 ]; then echo "PASS cpu-cap"; else echo "FAIL cpu-cap"; FAIL=1; fi

# سقف اندازه فایل: نوشتن 64MB باید شکست بخورد (ulimit -f ‏16MB)
"$DIR/sandbox-run.sh" "$WORK" /bin/sh -c 'dd if=/dev/zero of=big.bin bs=1048576 count=64 2>/dev/null' >/dev/null 2>&1
CODE=$?
SIZE=$(stat -c%s "$WORK/big.bin" 2>/dev/null || echo 0)
echo "file-cap exit=$CODE size=$SIZE"
if [ "$SIZE" -le 17825792 ]; then echo "PASS file-cap"; else echo "FAIL file-cap"; FAIL=1; fi

if [ "$FAIL" -eq 0 ]; then echo "ALL-SANDBOX-TESTS:PASS"; else echo "SANDBOX-TESTS:FAIL"; fi
exit "$FAIL"
