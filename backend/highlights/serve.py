"""Serve the feed on the local network and refresh it on a timer.

GET /feed.json answers with gzip when the client accepts it, and honours
If-None-Match, so the app's refresh on every resume is usually a 304 with no body.
"""

from __future__ import annotations

import hashlib
import logging
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

log = logging.getLogger(__name__)


def make_handler(out_dir: str):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/health":
                return self._send(200, b"ok", "text/plain")
            if path not in ("/", "/feed.json"):
                return self._send(404, b"not found", "text/plain")
            try:
                with open(os.path.join(out_dir, "feed.json"), "rb") as f:
                    body = f.read()
                with open(os.path.join(out_dir, "feed.json.gz"), "rb") as f:
                    gz = f.read()
            except FileNotFoundError:
                return self._send(503, b"feed not built yet", "text/plain")
            etag = '"' + hashlib.sha1(body).hexdigest()[:16] + '"'
            if self.headers.get("If-None-Match") == etag:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.end_headers()
                return
            use_gz = "gzip" in (self.headers.get("Accept-Encoding") or "")
            self._send(200, gz if use_gz else body, "application/json; charset=utf-8",
                       {"ETag": etag, "Cache-Control": "no-cache",
                        **({"Content-Encoding": "gzip"} if use_gz else {})})

        def _send(self, code, body, ctype, headers=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            log.debug("%s %s", self.address_string(), fmt % args)

    return Handler


def serve(out_dir: str, host: str, port: int, refresh, interval: int):
    def loop():
        while True:
            try:
                refresh()
            except Exception:  # keep serving the last good feed
                log.exception("refresh failed")
            time.sleep(interval)

    threading.Thread(target=loop, daemon=True).start()
    server = ThreadingHTTPServer((host, port), make_handler(out_dir))
    log.info("serving http://%s:%d/feed.json (refresh every %ds)", host, port, interval)
    server.serve_forever()
