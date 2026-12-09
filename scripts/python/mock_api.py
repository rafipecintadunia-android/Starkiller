#!/usr/bin/env python3
"""
Starkiller v4 Local Mock API Server (Port 1337)
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 1337


class StarkillerMockHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _send_json(self, data, status=200):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        print(f"[GET] {path}", flush=True)

        if "version" in path:
            self._send_json({"version": "5.12.0"})
        elif "users/me" in path:
            self._send_json({
                "id": 1,
                "username": "empireadmin",
                "admin": True,
                "enabled": True,
                "avatar": None
            })
        elif any(k in path for k in ["listeners", "agents", "modules", "plugins", "credentials", "tags", "users", "bypasses", "malleable"]):
            self._send_json({"records": [], "total": 0, "limit": 50, "page": 1})
        else:
            self._send_json({"records": [], "status": "ok"})

    def do_POST(self):
        path = self.path.split("?")[0]
        print(f"[POST] {path}", flush=True)

        # Menangani semua kemungkinan endpoint login/token Starkiller
        if any(k in path for k in ["token", "login", "auth"]):
            self._send_json({
                "access_token": "mock-starkiller-jwt-token-2026",
                "token_type": "bearer",
                "token": "mock-starkiller-jwt-token-2026"
            })
        else:
            self._send_json({"status": "ok", "id": 1})

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), StarkillerMockHandler)
    print(f"[+] Mock API Server v2 berjalan di http://localhost:{PORT}", flush=True)
    server.serve_forever()
