#!/bin/sh
# سندباکس rootless جایگزین openshell روی VM بدون Docker/Podman:
# bwrap (namespace کاربر/شبکه/پروسه/IPC/UTS) + سقف منابع ulimit + timeout دیواری.
# فقط پوشه کاری قابل نوشتن است؛ بقیه فقط‌خواندنی؛ شبکه قطع؛ env پاک؛ HOME جعلی.
# محدودیت صادقانه: cgroup ندارد، uid داخل namespace صفر دیده می‌شود،
# سیاست گیت‌وی/راز openshell را ندارد — معادل کامل openshell نیست.
# کاربرد: sandbox-run.sh <workdir> <command...>
set -u
WORK="$1"; shift
mkdir -p "$WORK"
# سقف‌ها: CPU ‏10s، حافظه مجازی 512MB، فایل 16MB، پروسه 64، دیواری 15s
exec timeout -k 2 15 bwrap --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /work \
  --unshare-user-try --unshare-net --unshare-pid --unshare-ipc --unshare-uts \
  --hostname sandbox --die-with-parent --new-session \
  --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 \
  --ro-bind /bin /bin --ro-bind /etc /etc \
  --dev /dev --tmpfs /tmp --bind "$WORK" /work --chdir /work \
  /bin/bash -c 'ulimit -t 10; ulimit -v 524288; ulimit -f 16384; ulimit -u 256; exec "$@"' bash "$@"
