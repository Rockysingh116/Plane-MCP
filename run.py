#!/usr/bin/env python
"""Easy launcher for the Plane MCP server.

Just run:  python run.py

It loads your .env, checks the config, and starts the MCP server over stdio.
(Equivalent to `plane-mcp` or `python -m plane_mcp`, but works without install.)
"""

import os
import sys

# Make sure src/ is importable even without `pip install -e .`
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from plane_mcp.config import ConfigError  # noqa: E402
from plane_mcp.server import build_server  # noqa: E402


def main() -> None:
    try:
        server = build_server()
    except ConfigError as exc:
        print(f"[plane-mcp] Configuration error: {exc}", file=sys.stderr)
        print("Copy .env.example to .env and fill it in (see SETUP.md).", file=sys.stderr)
        sys.exit(1)

    print("[plane-mcp] starting server over stdio (Ctrl+C to stop)...", file=sys.stderr)
    try:
        server.run()
    except KeyboardInterrupt:
        print("\n[plane-mcp] stopped.", file=sys.stderr)
        sys.exit(0)


if __name__ == "__main__":
    main()
