"""Module tools. Sub-resource path verified live: /module-issues/."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient

STATUSES = {"backlog", "planned", "in-progress", "paused", "completed", "cancelled"}


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, *rest: str) -> str:
        return client.project_path(project_id, "modules", *rest)

    @mcp.tool()
    async def list_modules(project_id: str | None = None) -> list[dict[str, Any]]:
        """List a project's modules with their UUIDs."""
        return await client.get_all(_seg(project_id))

    @mcp.tool()
    async def get_module(module_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Get a single module by UUID."""
        return await client.get(_seg(project_id, module_id))

    @mcp.tool()
    async def create_module(
        name: str,
        project_id: str | None = None,
        description: str | None = None,
        start_date: str | None = None,
        target_date: str | None = None,
        status: str | None = None,
        lead: str | None = None,
        members: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a module. status: backlog|planned|in-progress|paused|completed|cancelled.
        lead/members are member UUIDs."""
        if status and status not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}")
        body = {
            "name": name, "description": description, "start_date": start_date,
            "target_date": target_date, "status": status, "lead": lead, "members": members,
        }
        return await client.post(_seg(project_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_module(
        module_id: str,
        project_id: str | None = None,
        name: str | None = None,
        description: str | None = None,
        start_date: str | None = None,
        target_date: str | None = None,
        status: str | None = None,
        lead: str | None = None,
        members: list[str] | None = None,
    ) -> dict[str, Any]:
        """Update a module. Only provided fields change."""
        if status and status not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}")
        body = {
            "name": name, "description": description, "start_date": start_date,
            "target_date": target_date, "status": status, "lead": lead, "members": members,
        }
        return await client.patch(_seg(project_id, module_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def delete_module(module_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Delete a module."""
        return await client.delete(_seg(project_id, module_id))

    @mcp.tool()
    async def list_module_work_items(module_id: str, project_id: str | None = None) -> list[dict[str, Any]]:
        """List the work items assigned to a module."""
        return await client.get_all(_seg(project_id, module_id, "module-issues"))

    @mcp.tool()
    async def add_work_items_to_module(
        module_id: str, issue_ids: list[str], project_id: str | None = None
    ) -> dict[str, Any]:
        """Add one or more work items (by UUID) to a module."""
        return await client.post(_seg(project_id, module_id, "module-issues"), {"issues": issue_ids})

    @mcp.tool()
    async def remove_work_item_from_module(
        module_id: str, issue_id: str, project_id: str | None = None
    ) -> dict[str, Any]:
        """Remove a single work item from a module."""
        return await client.delete(_seg(project_id, module_id, "module-issues", issue_id))
