"""Work item (issue) tools — the core of the server."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient

PRIORITIES = {"none", "urgent", "high", "medium", "low"}


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, *rest: str) -> str:
        return client.project_path(project_id, "issues", *rest)

    @mcp.tool()
    async def list_work_items(
        project_id: str | None = None,
        expand: str | None = "state,assignees,labels",
    ) -> list[dict[str, Any]]:
        """List all work items in a project (paginated automatically).
        `expand` inlines related objects; default expands state/assignees/labels.
        Omit project_id to use PLANE_DEFAULT_PROJECT_ID."""
        return await client.get_all(_seg(project_id), expand=expand)

    @mcp.tool()
    async def get_work_item(issue_id: str, project_id: str | None = None,
                            expand: str | None = "state,assignees,labels") -> dict[str, Any]:
        """Get a single work item by its UUID."""
        return await client.get(_seg(project_id, issue_id), expand=expand)

    @mcp.tool()
    async def get_work_item_by_number(sequence_id: int, project_id: str | None = None) -> Any:
        """Look up a work item by its human number (e.g. 391 for TRAVELXS-391)."""
        return await client.get(_seg(project_id), sequence_id=sequence_id)

    @mcp.tool()
    async def search_work_items(query: str, project_id: str | None = None) -> Any:
        """Full-text search work items in a project by name/content."""
        return await client.get(_seg(project_id, "search"), search=query)

    @mcp.tool()
    async def create_work_item(
        name: str,
        project_id: str | None = None,
        description_html: str | None = None,
        priority: str | None = None,
        state: str | None = None,
        assignees: list[str] | None = None,
        labels: list[str] | None = None,
        start_date: str | None = None,
        target_date: str | None = None,
        parent: str | None = None,
        estimate_point: int | None = None,
    ) -> dict[str, Any]:
        """Create a work item. Only `name` is required.
        - priority: none|urgent|high|medium|low
        - state: a STATE UUID (use list_states to find it)
        - assignees/labels: lists of UUIDs (use list_members / list_labels)
        - dates: 'YYYY-MM-DD'"""
        if priority and priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {sorted(PRIORITIES)}")
        body = {
            "name": name,
            "description_html": description_html,
            "priority": priority,
            "state": state,
            "assignees": assignees,
            "labels": labels,
            "start_date": start_date,
            "target_date": target_date,
            "parent": parent,
            "estimate_point": estimate_point,
        }
        return await client.post(_seg(project_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_work_item(
        issue_id: str,
        project_id: str | None = None,
        name: str | None = None,
        description_html: str | None = None,
        priority: str | None = None,
        state: str | None = None,
        assignees: list[str] | None = None,
        labels: list[str] | None = None,
        start_date: str | None = None,
        target_date: str | None = None,
        parent: str | None = None,
        estimate_point: int | None = None,
    ) -> dict[str, Any]:
        """Update any fields of a work item. Only provided fields change.
        To change STATUS, pass `state` with the target state's UUID.
        To clear assignees/labels, pass an empty list []."""
        if priority and priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {sorted(PRIORITIES)}")
        body = {
            "name": name,
            "description_html": description_html,
            "priority": priority,
            "state": state,
            "assignees": assignees,
            "labels": labels,
            "start_date": start_date,
            "target_date": target_date,
            "parent": parent,
            "estimate_point": estimate_point,
        }
        return await client.patch(_seg(project_id, issue_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def set_work_item_status(issue_id: str, state: str, project_id: str | None = None) -> dict[str, Any]:
        """Change a work item's status by setting its state UUID.
        Convenience wrapper around update_work_item. Use list_states to map a
        status name (Backlog/Todo/In Progress/Done...) to its UUID."""
        return await client.patch(_seg(project_id, issue_id), {"state": state})

    @mcp.tool()
    async def delete_work_item(issue_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Permanently delete a work item."""
        return await client.delete(_seg(project_id, issue_id))
