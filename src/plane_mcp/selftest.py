"""Quick connectivity check: `python -m plane_mcp.selftest`.

Confirms config + auth by listing projects and the default project's states.
Does NOT modify anything.
"""

from __future__ import annotations

import asyncio
import sys

from .client import PlaneClient
from .config import ConfigError, load_config


async def _run() -> int:
    try:
        config = load_config()
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        return 1

    client = PlaneClient(config)
    try:
        projects = await client.get_all(client.ws_path("projects"))
        print(f"OK — authenticated to {config.base_url} (workspace '{config.workspace_slug}')")
        print(f"Found {len(projects)} project(s):")
        for p in projects:
            print(f"  - {p.get('identifier')}  {p.get('name')}  [{p.get('id')}]")

        pid = config.default_project_id or (projects[0]["id"] if projects else None)
        if pid:
            states = await client.get_all(client.ws_path("projects", pid, "states"))
            print(f"\nStates in project {pid}:")
            for s in states:
                print(f"  - {s.get('name'):<14} group={s.get('group'):<10} [{s.get('id')}]")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    finally:
        await client.aclose()


def main() -> None:
    sys.exit(asyncio.run(_run()))


if __name__ == "__main__":
    main()
