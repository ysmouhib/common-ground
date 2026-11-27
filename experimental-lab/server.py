#!/usr/bin/env python3
"""One-command launcher for Common Ground Lab (v3 Open-Source Experimental Website).

Usage:
    python experimental-lab/server.py
    python experimental-lab/server.py --port 8765 --host 127.0.0.1
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE_DIR = HERE.parent / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from commonground.v3.web_server import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
