"""Deterministic loopback API for load tests."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, value):
        body = json.dumps(value).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"ok": True})
        elif self.path == "/api/items":
            self.send_json(200, {"items": ["alpha", "beta", "gamma"]})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/echo":
            self.send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 4096:
                raise ValueError("invalid body length")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or not isinstance(data.get("message"), str) or not data["message"].strip():
                raise ValueError("message required")
            self.send_json(200, {"message": data["message"]})
        except (ValueError, TypeError, json.JSONDecodeError):
            self.send_json(400, {"error": "invalid message"})

    def log_message(self, *args):
        return


def serve(port=8790):
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    serve(int(os.getenv("LOADFORGE_PORT", "8790")))
