#!/usr/bin/env python3
"""Sandboxed executor (bwrap) replacing raw ctx_execute-style host execution.

Invariants: no network namespace, no host HOME, minimal env, read-only system,
only the workdir is writable, capabilities dropped, rlimits + timeout enforced.
Usage: sandbox_exec.py --workdir DIR [--ro PATH]... -- CMD [ARGS...]
"""
import argparse, os, resource, subprocess, sys

def build_cmd(workdir, ro_paths, argv):
    workdir = os.path.realpath(workdir)
    cmd = ["bwrap", "--die-with-parent", "--new-session", "--unshare-user", "--unshare-ipc", "--unshare-net", "--unshare-uts", "--unshare-cgroup", "--uid", str(os.getuid()), "--gid", str(os.getgid()),
           "--cap-drop", "ALL", "--clearenv",
           "--setenv", "HOME", "/work", "--setenv", "PATH", "/usr/bin:/bin",
           "--setenv", "TMPDIR", "/tmp", "--setenv", "LANG", "C.UTF-8",
           "--dev", "/dev", "--tmpfs", "/tmp",
           "--ro-bind", "/usr", "/usr"]
    for p in ("/lib", "/lib64", "/bin", "/sbin", "/etc/ssl", "/etc/ca-certificates"):
        if os.path.exists(p) and not os.path.islink(p):
            cmd += ["--ro-bind", p, p]
        elif os.path.islink(p):
            cmd += ["--symlink", os.path.realpath(p), p]
    for p in ro_paths:
        rp = os.path.realpath(p)
        if rp == workdir or rp.startswith(workdir + os.sep):
            raise SystemExit("ro path inside workdir is already writable; refusing ambiguity")
        cmd += ["--ro-bind", rp, rp]
    cmd += ["--bind", workdir, "/work", "--chdir", "/work", "--"] + argv
    return cmd

def _limits(cpu_s, mem_mb, fsize_mb):
    def apply():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))
        resource.setrlimit(resource.RLIMIT_AS, (mem_mb << 20, mem_mb << 20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (fsize_mb << 20, fsize_mb << 20))
        resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
        resource.setrlimit(resource.RLIMIT_NPROC, (128, 128))
    return apply

def run(workdir, argv, ro_paths=(), timeout=30, cpu_s=10, mem_mb=1024, fsize_mb=64):
    cmd = build_cmd(workdir, list(ro_paths), argv)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           preexec_fn=_limits(cpu_s, mem_mb, fsize_mb))
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        return 124, (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workdir", required=True)
    ap.add_argument("--ro", action="append", default=[]); ap.add_argument("--timeout", type=int, default=30)
    a, rest = ap.parse_known_args()
    if rest and rest[0] == "--": rest = rest[1:]
    if not rest: ap.error("command required after --")
    rc, out, err = run(a.workdir, rest, a.ro, timeout=a.timeout)
    sys.stdout.write(out); sys.stderr.write(err); raise SystemExit(rc)
