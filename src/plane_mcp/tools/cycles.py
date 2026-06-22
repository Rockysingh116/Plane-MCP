"""Cycle (sprint) tools. Sub-resource path verified live: /cycle-issues/."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, *rest: str) -> str:
        return client.project_path(project_id, "cycles", *rest)

    @mcp.tool()
    async def list_cycles(project_id: str | None = None) -> list[dict[str, Any]]:
        """List a project's cycles (sprints) with their UUIDs and dates."""
        return await client.get_all(_seg(project_id))

    @mcp.tool()
    async def get_cycle(cycle_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Get a single cycle by UUID."""
        return await client.get(_seg(project_id, cycle_id))

    @mcp.tool()
    async def create_cycle(
        name: str,
        project_id: str | None = None,
        description: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        owned_by: str | None = None,
    ) -> dict[str, Any]:
        """Create a cycle. Dates are 'YYYY-MM-DD'. owned_by is a member UUID."""
        body = {
            "name": name, "description": description,
            "start_date": start_date, "end_date": end_date, "owned_by": owned_by,
        }
        return await client.post(_seg(project_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_cycle(
        cycle_id: str,
        project_id: str | None = None,
        name: str | None = None,
        description: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict[str, Any]:
        """Update a cycle. Only provided fields change."""
        body = {"name": name, "description": description, "start_date": start_date, "end_date": end_date}
        return await client.patch(_seg(project_id, cycle_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def delete_cycle(cycle_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Delete a cycle."""
        return await client.delete(_seg(project_id, cycle_id))

    @mcp.tool()
    async def list_cycle_work_items(cycle_id: str, project_id: str | None = None) -> list[dict[str, Any]]:
        """List the work items assigned to a cycle."""
        return await client.get_all(_seg(project_id, cycle_id, "cycle-issues"))

    @mcp.tool()
    async def add_work_items_to_cycle(
        cycle_id: str, issue_ids: list[str], project_id: str | None = None
    ) -> dict[str, Any]:
        """Add one or more work items (by UUID) to a cycle."""
        return await client.post(_seg(project_id, cycle_id, "cycle-issues"), {"issues": issue_ids})

    @mcp.tool()
    async def remove_work_item_from_cycle(
        cycle_id: str, issue_id: str, project_id: str | None = None
    ) -> dict[str, Any]:
        """Remove a single work item from a cycle."""
        return await client.delete(_seg(project_id, cycle_id, "cycle-issues", issue_id))
