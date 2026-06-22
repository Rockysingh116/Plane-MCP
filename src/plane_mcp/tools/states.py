"""Work item state (status) tools."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient

GROUPS = {"backlog", "unstarted", "started", "completed", "cancelled"}


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, *rest: str) -> str:
        return client.project_path(project_id, "states", *rest)

    @mcp.tool()
    async def list_states(project_id: str | None = None) -> list[dict[str, Any]]:
        """List a project's states (statuses) with their UUIDs, names, and groups.
        Call this first to map a status name like 'In Progress' to its UUID
        before creating/updating work items."""
        return await client.get_all(_seg(project_id))

    @mcp.tool()
    async def find_state(name: str, project_id: str | None = None) -> dict[str, Any] | None:
        """Find a state by (case-insensitive) name and return it, or None."""
        n = name.lower()
        for s in await client.get_all(_seg(project_id)):
            if (s.get("name") or "").lower() == n:
                return s
        return None

    @mcp.tool()
    async def create_state(
        name: str,
        color: str,
        group: str,
        project_id: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Create a state. color is a hex like '#60646C'.
        group must be one of: backlog, unstarted, started, completed, cancelled."""
        if group not in GROUPS:
            raise ValueError(f"group must be one of {sorted(GROUPS)}")
        body = {"name": name, "color": color, "group": group, "description": description}
        return await client.post(_seg(project_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_state(
        state_id: str,
        project_id: str | None = None,
        name: str | None = None,
        color: str | None = None,
        group: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Update a state. Only provided fields change."""
        if group and group not in GROUPS:
            raise ValueError(f"group must be one of {sorted(GROUPS)}")
        body = {"name": name, "color": color, "group": group, "description": description}
        return await client.patch(_seg(project_id, state_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def delete_state(state_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Delete a state. Fails if work items still use it."""
        return await client.delete(_seg(project_id, state_id))
