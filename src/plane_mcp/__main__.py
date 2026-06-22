"""Entry point: `plane-mcp` or `python -m plane_mcp`.

Runs the MCP server over stdio (the transport used by Claude Desktop,
Claude Code, Cursor, and most MCP clients).
"""

from __future__ import annotations

import sys

from .config import ConfigError
from .server import build_server


def main() -> None:
    try:
        server = build_server()
    except ConfigError as exc:
        print(f"[plane-mcp] Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)
    server.run()  # stdio transport by default


if __name__ == "__main__":
    main()
