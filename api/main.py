#!/usr/bin/env python3
"""Small API service using only the Python standard library.

Endpoints:
  GET /        service info
  GET /health  liveness plus optional TCP reachability of Postgres/Redis

The dependency check is a plain TCP connect (no Postgres or Redis protocol,
no third-party driver). It reports "not_configured" when the corresponding
host environment variable is not set, which is the case when running this
file directly outside Docker Compose.
"""

import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def tcp_reachable(host_env: str, port_env: str, default_port: int) -> str:
    host = os.environ.get(host_env)
    if not host:
        return "not_configured"
    port = int(os.environ.get(port_env, str(default_port)))
    try:
        with socket.create_connection((host, port), timeout=1.0):
            return "reachable"
    except OSError:
        return "unreachable"


class Handler(BaseHTTPRequestHandler):
    server_version = "docker-postgres-infra-api/0.1.0"

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - http.server API
        if self.path == "/":
            self._send_json(
                200,
                {
                    "service": "docker-postgres-infra-api",
                    "version": "0.1.0",
                    "endpoints": ["/", "/health"],
                },
            )
        elif self.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "dependencies": {
                        "postgres": tcp_reachable(
                            "POSTGRES_HOST", "POSTGRES_PORT", 5432
                        ),
                        "redis": tcp_reachable("REDIS_HOST", "REDIS_PORT", 6379),
                    },
                },
            )
        else:
            self._send_json(404, {"error": "not found", "path": self.path})

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}", flush=True)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"listening on 0.0.0.0:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
