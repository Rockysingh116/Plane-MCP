"""Project label tools."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, *rest: str) -> str:
        return client.project_path(project_id, "labels", *rest)

    @mcp.tool()
    async def list_labels(project_id: str | None = None) -> list[dict[str, Any]]:
        """List a project's labels with their UUIDs (needed to tag work items)."""
        return await client.get_all(_seg(project_id))

    @mcp.tool()
    async def create_label(
        name: str,
        project_id: str | None = None,
        color: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Create a label. color is a hex like '#FF0000'."""
        body = {"name": name, "color": color, "description": description}
        return await client.post(_seg(project_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_label(
        label_id: str,
        project_id: str | None = None,
        name: str | None = None,
        color: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Update a label. Only provided fields change."""
        body = {"name": name, "color": color, "description": description}
        return await client.patch(_seg(project_id, label_id), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def delete_label(label_id: str, project_id: str | None = None) -> dict[str, Any]:
        """Delete a label."""
        return await client.delete(_seg(project_id, label_id))
