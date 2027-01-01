#!/usr/bin/env python3
"""پروکسی احراز جلوی t3code: بک‌اند فقط loopback، پروکسی فقط loopback،
Bearer توکن محلی (env، هرگز چاپ/ثبت نمی‌شود) با مقایسه hmac، سقف نرخ،
هدرهای امنیتی، بدون لاگ هدر/بدنه. دسترسی غیرمحلی فقط پشت همین احراز مجاز است؛
عمومی‌کردن بدون احراز ممنوع."""
import hmac
import http.client
import os
import sys
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ.get("T3_PROXY_TOKEN", "")
BACKEND = ("127.0.0.1", int(os.environ.get("T3_BACKEND_PORT", "15718")))
PORT = int(os.environ.get("T3_PROXY_PORT", "15719"))
RATE_PER_MIN = int(os.environ.get("T3_PROXY_RATE", "120"))
_hits = deque()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, status, body=b"", ctype="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _gate(self):
        now = time.time()
        while _hits and now - _hits[0] > 60:
            _hits.popleft()
        if len(_hits) >= RATE_PER_MIN:
            self._send(429, b'{"error":"rate limited"}')
            return False
        _hits.append(now)
        got = self.headers.get("Authorization", "")
        if not TOKEN or not hmac.compare_digest(got, f"Bearer {TOKEN}"):
            self._send(401, b'{"error":"unauthorized"}')
            return False
        return True

    def _proxy(self, method):
        if not self._gate():
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > 1_048_576:
            return self._send(413, b'{"error":"too large"}')
        body = self.rfile.read(length) if length else None
        headers = {k: v for k, v in self.headers.items()
                   if k.lower() not in ("authorization", "host", "content-length")}
        conn = http.client.HTTPConnection(*BACKEND, timeout=10)
        try:
            conn.request(method, self.path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read()
            self._send(resp.status, data, resp.getheader("Content-Type") or "application/octet-stream")
        except Exception:
            self._send(502, b'{"error":"backend unavailable"}')
        finally:
            conn.close()

    def do_GET(self):
        self._proxy("GET")

    def do_POST(self):
        self._proxy("POST")


if __name__ == "__main__":
    if len(TOKEN) < 16:
        sys.exit("T3_PROXY_TOKEN (local, >=16 chars) is required")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
