"""Project discovery and management tools."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient


def register(mcp, client: PlaneClient) -> None:
    @mcp.tool()
    async def list_projects() -> list[dict[str, Any]]:
        """List all projects in the workspace. Use this to discover project IDs,
        names, and identifiers (the short code like 'TRAVELXS')."""
        return await client.get_all(client.ws_path("projects"))

    @mcp.tool()
    async def get_project(project_id: str) -> dict[str, Any]:
        """Get full details of a single project by its UUID."""
        return await client.get(client.ws_path("projects", project_id))

    @mcp.tool()
    async def find_project(query: str) -> list[dict[str, Any]]:
        """Find projects whose name or identifier contains `query`
        (case-insensitive). Handy when you only know the project name."""
        q = query.lower()
        projects = await client.get_all(client.ws_path("projects"))
        return [
            p
            for p in projects
            if q in (p.get("name") or "").lower()
            or q in (p.get("identifier") or "").lower()
        ]

    @mcp.tool()
    async def create_project(
        name: str,
        identifier: str,
        description: str | None = None,
        network: int = 2,
        project_lead: str | None = None,
        default_assignee: str | None = None,
    ) -> dict[str, Any]:
        """Create a project. `identifier` is the short code (e.g. 'WEB'),
        uppercase and unique in the workspace. network: 0=secret, 2=public."""
        body = {
            "name": name,
            "identifier": identifier,
            "description": description,
            "network": network,
            "project_lead": project_lead,
            "default_assignee": default_assignee,
        }
        return await client.post(client.ws_path("projects"), {k: v for k, v in body.items() if v is not None})

    @mcp.tool()
    async def update_project(
        project_id: str,
        name: str | None = None,
        description: str | None = None,
        project_lead: str | None = None,
        default_assignee: str | None = None,
    ) -> dict[str, Any]:
        """Update a project's editable fields. Only provided fields change."""
        body = {
            "name": name,
            "description": description,
            "project_lead": project_lead,
            "default_assignee": default_assignee,
        }
        return await client.patch(
            client.ws_path("projects", project_id),
            {k: v for k, v in body.items() if v is not None},
        )

    @mcp.tool()
    async def delete_project(project_id: str) -> dict[str, Any]:
        """Permanently delete a project. This is destructive and irreversible."""
        return await client.delete(client.ws_path("projects", project_id))
