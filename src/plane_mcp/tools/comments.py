"""Work item comment tools."""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient

ACCESS = {"INTERNAL", "EXTERNAL"}


def register(mcp, client: PlaneClient) -> None:
    def _seg(project_id: str | None, issue_id: str, *rest: str) -> str:
        return client.project_path(project_id, "issues", issue_id, "comments", *rest)

    @mcp.tool()
    async def list_comments(issue_id: str, project_id: str | None = None) -> list[dict[str, Any]]:
        """List all comments on a work item."""
        return await client.get_all(_seg(project_id, issue_id))

    @mcp.tool()
    async def add_comment(
        issue_id: str,
        comment_html: str,
        project_id: str | None = None,
        access: str = "INTERNAL",
    ) -> dict[str, Any]:
        """Add a comment to a work item. comment_html accepts HTML, e.g.
        '<p>Looks good</p>'. access: INTERNAL or EXTERNAL."""
        if access not in ACCESS:
            raise ValueError(f"access must be one of {sorted(ACCESS)}")
        return await client.post(_seg(project_id, issue_id), {"comment_html": comment_html, "access": access})

    @mcp.tool()
    async def update_comment(
        issue_id: str, comment_id: str, comment_html: str, project_id: str | None = None
    ) -> dict[str, Any]:
        """Edit an existing comment."""
        return await client.patch(_seg(project_id, issue_id, comment_id), {"comment_html": comment_html})

    @mcp.tool()
    async def delete_comment(
        issue_id: str, comment_id: str, project_id: str | None = None
    ) -> dict[str, Any]:
        """Delete a comment."""
        return await client.delete(_seg(project_id, issue_id, comment_id))
