"""Unified CLI entrypoint for Common Ground v3 & Common Ground Lab (`python -m commonground.v3`).

Subcommands:
  serve                Start the local Common Ground Lab interactive web server
  analyze <file.json>  Run full v3 root-abduction, coherence, 4-tier common ground & PSL/ABA analysis
  validate-benchmarks  Validate all community benchmark JSON files in experimental-lab/community-benchmarks
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import web_server
from .lab_api import (
    resolve_default_benchmarks_dir,
    run_full_lab_experiment,
    validate_fol_expression,
)


def _cmd_analyze(args: argparse.Namespace) -> int:
    doc = json.loads(Path(args.input).read_text(encoding="utf-8"))
    payload = doc.get("payload", doc)
    if args.lean:
        payload.setdefault("config", {})["use_lean"] = True
    res = run_full_lab_experiment(payload)
    out_txt = json.dumps(res, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(out_txt + "\n", encoding="utf-8")
        print(f"Wrote certified v3 report to {args.out}", file=sys.stderr)
    else:
        print(out_txt)
    return 0 if res.get("ok") else 1


def _cmd_validate(args: argparse.Namespace) -> int:
    bdir = Path(args.dir) if args.dir else resolve_default_benchmarks_dir()
    files = sorted(bdir.glob("*.json"))
    if not files:
        print(f"No benchmark JSON files found in {bdir}", file=sys.stderr)
        return 1
    failures = 0
    for fpath in files:
        try:
            doc = json.loads(fpath.read_text(encoding="utf-8"))
            payload = json.loads(json.dumps(doc["payload"]))
            for u in payload.get("utterances") or []:
                if u.get("fol_text") and not validate_fol_expression(u["fol_text"])["valid"]:
                    raise ValueError(f"Invalid FOL on {u.get('id')}")
            payload.setdefault("config", {})["use_lean"] = bool(args.lean)
            res = run_full_lab_experiment(payload)
            if not res.get("ok"):
                raise ValueError("Engine returned ok=False")
            print(f"[PASS] {fpath.name} ({res['total_runtime_ms']} ms)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] {fpath.name}: {exc}", file=sys.stderr)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m commonground.v3", description="Common Ground v3 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_serve = sub.add_parser("serve", help="Start the Common Ground Lab web server")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8765)
    p_serve.add_argument("--static-dir", default=None)
    p_serve.add_argument("--benchmarks-dir", default=None)

    p_an = sub.add_parser("analyze", help="Analyze a JSON debate/monologue payload")
    p_an.add_argument("input", help="Path to JSON payload or community benchmark file")
    p_an.add_argument("--lean", action="store_true", help="Certify proofs with Lean 4.35.0 kernel")
    p_an.add_argument("--out", default=None, help="Optional output JSON path")

    p_val = sub.add_parser("validate-benchmarks", help="Validate community-benchmarks/*.json")
    p_val.add_argument("--dir", default=None)
    p_val.add_argument("--lean", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "serve":
        srv_args = ["--host", args.host, "--port", str(args.port)]
        if args.static_dir:
            srv_args += ["--static-dir", args.static_dir]
        if args.benchmarks_dir:
            srv_args += ["--benchmarks-dir", args.benchmarks_dir]
        return web_server.main(srv_args)
    if args.cmd == "analyze":
        return _cmd_analyze(args)
    if args.cmd == "validate-benchmarks":
        return _cmd_validate(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
