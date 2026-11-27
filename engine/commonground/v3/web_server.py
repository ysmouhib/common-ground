"""Zero-dependency HTTP server for Common Ground Lab (v3.3 Open-Source Experimental Website).

Usage:
    python -m commonground.v3.web_server --host 127.0.0.1 --port 8765

Serves the static workbench from `experimental-lab/static/` (or `--static-dir`) and
exposes bounded, local-first JSON endpoints under `/api/*`.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from . import lab_api

MAX_BODY_BYTES = 65_536

CSP_HEADER = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'"
)


def resolve_default_static_dir() -> Path:
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "experimental-lab" / "static",
        here.parents[2] / "experimental-lab" / "static",
        Path.cwd() / "experimental-lab" / "static",
    ]
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]


def make_handler(static_dir: Path, bench_dir: Path | None = None):
    static_root = static_dir.resolve()
    bdir = (bench_dir or lab_api.resolve_default_benchmarks_dir()).resolve()

    class LabHandler(BaseHTTPRequestHandler):
        server_version = "CommonGroundLab/0.3.3"

        def log_message(self, fmt: str, *args) -> None:
            pass

        def _send_security_headers(self) -> None:
            self.send_header("Content-Security-Policy", CSP_HEADER)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")

        def _send_json(self, status: int, payload: dict) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self._send_security_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict:
            length = int(self.headers.get("Content-Length") or "0")
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError(f"Request body must be between 1 and {MAX_BODY_BYTES} bytes.")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object.")
            return data

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            route = parsed.path

            if route == "/api/status":
                self._send_json(HTTPStatus.OK, lab_api.get_runtime_status(bdir))
                return
            if route == "/api/presets":
                self._send_json(HTTPStatus.OK, {"presets": lab_api.get_presets()})
                return
            if route == "/api/community-benchmarks":
                self._send_json(HTTPStatus.OK, {"benchmarks": lab_api.list_community_benchmarks(bdir)})
                return

            rel = "index.html" if route in ("", "/") else route.lstrip("/")
            target = (static_root / rel).resolve()
            if not str(target).startswith(str(static_root)) or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found"})
                return

            ctype, _ = mimetypes.guess_type(str(target))
            ctype = ctype or "application/octet-stream"
            if ctype.startswith(("text/", "application/javascript", "application/json", "image/svg")):
                ctype += "; charset=utf-8"
            body = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self._send_security_headers()
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            route = urlparse(self.path).path
            try:
                body = self._read_json_body()
                if route == "/api/validate-fol":
                    out = lab_api.validate_fol_expression(str(body.get("fol_text") or ""))
                    self._send_json(HTTPStatus.OK, out)
                    return
                if route == "/api/synthesize-bridges":
                    out = lab_api.synthesize_candidates_from_discourse(body)
                    self._send_json(HTTPStatus.OK, {"ok": True, **out})
                    return
                if route == "/api/auto-psl":
                    out = lab_api.synthesize_psl_and_aba_from_discourse(body)
                    self._send_json(HTTPStatus.OK, {"ok": True, **out})
                    return
                if route == "/api/pareto-grid":
                    out = lab_api.run_pareto_sensitivity_grid(body)
                    self._send_json(HTTPStatus.OK, out)
                    return
                if route == "/api/heuristic-split":
                    out = lab_api.heuristic_split_raw_text(str(body.get("raw_text") or ""))
                    self._send_json(HTTPStatus.OK, {"ok": True, **out})
                    return
                if route == "/api/llm-draft":
                    out = lab_api.assist_formalize_with_llm(body)
                    self._send_json(HTTPStatus.OK, out)
                    return
                if route == "/api/save-local-benchmark":
                    client_ip = self.client_address[0] if self.client_address else ""
                    if client_ip not in ("127.0.0.1", "::1"):
                        self._send_json(
                            HTTPStatus.FORBIDDEN,
                            {"ok": False, "error": "Local disk save is allowed only from loopback (127.0.0.1); use Download JSON or GitHub Submission instead."},
                        )
                        return
                    out = lab_api.save_community_benchmark(body, bdir)
                    self._send_json(HTTPStatus.OK, {"ok": True, **out})
                    return
                if route == "/api/analyze":
                    out = lab_api.run_full_lab_experiment(body)
                    self._send_json(HTTPStatus.OK, out)
                    return
                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": f"Unknown endpoint {route}"})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
            except RuntimeError as exc:
                self._send_json(HTTPStatus.TOO_MANY_REQUESTS, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": f"Engine error: {exc}"})

    return LabHandler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start Common Ground Lab open-source experimental web server")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default 8765)")
    parser.add_argument("--static-dir", default=None, help="Path to static assets directory")
    parser.add_argument("--benchmarks-dir", default=None, help="Path to community-benchmarks directory")
    args = parser.parse_args(argv)

    sdir = Path(args.static_dir) if args.static_dir else resolve_default_static_dir()
    bdir = Path(args.benchmarks_dir) if args.benchmarks_dir else lab_api.resolve_default_benchmarks_dir()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(sdir, bdir))
    status = lab_api.get_runtime_status(bdir)
    print(
        f"Common Ground Lab v3.3 listening on http://{args.host}:{args.port} "
        f"(Lean 4.35 available: {status['lean_available']}, community benchmarks: {status['community_benchmark_count']})",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
