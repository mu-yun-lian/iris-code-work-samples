"""Local mock HTTP server for retry/error-handling tests.

Synthetic only. Listens on 127.0.0.1 and never calls an external service.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


class MockState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.hits: dict[str, int] = {}
        self.side_effects: list[str] = []

    def bump(self, path: str) -> int:
        with self.lock:
            self.hits[path] = self.hits.get(path, 0) + 1
            return self.hits[path]


def make_handler(state: MockState, fail_until: int = 2):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):  # keep test output quiet
            return

        def _send(self, status: int, body: dict, headers: dict | None = None) -> None:
            raw = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for key, value in (headers or {}).items():
                self.send_header(key, str(value))
            self.end_headers()
            self.wfile.write(raw)

        def _route(self, method: str) -> None:
            path = urlparse(self.path).path
            length = int(self.headers.get("Content-Length") or 0)
            payload = self.rfile.read(length) if length else b""
            count = state.bump(path)
            if path == "/ok":
                self._send(200, {"ok": True, "hits": count})
            elif path == "/bad-request":
                self._send(400, {"error": "bad_request", "hits": count})
            elif path == "/unauthorized":
                self._send(401, {"error": "unauthorized", "hits": count})
            elif path == "/rate-limit":
                if count <= fail_until:
                    self._send(429, {"error": "rate_limited", "hits": count}, {"Retry-After": "0"})
                else:
                    self._send(200, {"ok": True, "hits": count})
            elif path == "/server-error":
                if count <= fail_until:
                    self._send(500, {"error": "server_error", "hits": count})
                else:
                    self._send(200, {"ok": True, "hits": count})
            elif path == "/side-effect":
                key = self.headers.get("Idempotency-Key", "")
                with state.lock:
                    if key and key in state.side_effects:
                        self._send(200, {"ok": True, "replayed": True, "key": key})
                    else:
                        if key:
                            state.side_effects.append(key)
                        self._send(200, {"ok": True, "replayed": False, "key": key})
            else:
                self._send(404, {"error": "not_found", "path": path})

        def do_GET(self):  # noqa: N802
            self._route("GET")

        def do_POST(self):  # noqa: N802
            self._route("POST")

    return Handler


class MockServer:
    def __init__(self, fail_until: int = 2):
        self.state = MockState()
        self.fail_until = fail_until
        self.httpd: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        if not self.httpd:
            raise RuntimeError("server not started")
        host, port = self.httpd.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> "MockServer":
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.state, self.fail_until))
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        return self

    def stop(self) -> None:
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
        if self.thread:
            self.thread.join(timeout=2)
            self.thread = None

    def __enter__(self) -> "MockServer":
        return self.start()

    def __exit__(self, exc_type, exc, tb) -> None:
        self.stop()
