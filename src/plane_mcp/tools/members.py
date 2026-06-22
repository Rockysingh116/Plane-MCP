"""Workspace/project member tools — to resolve assignee UUIDs.

Verified live: /workspaces/{ws}/members/ returns 200 on this instance.
"""

from __future__ import annotations

from typing import Any

from ..client import PlaneClient


def register(mcp, client: PlaneClient) -> None:
    @mcp.tool()
    async def list_members() -> list[dict[str, Any]]:
        """List workspace members with their UUIDs, emails, and display names.
        Use the returned member UUID for `assignees`, `owned_by`, `lead`, etc."""
        return await client.get_all(client.ws_path("members"))

    @mcp.tool()
    async def find_member(query: str) -> list[dict[str, Any]]:
        """Find members whose email or display name contains `query`
        (case-insensitive). Returns matches so you can pick the right UUID."""
        q = query.lower()
        members = await client.get_all(client.ws_path("members"))
        out = []
        for m in members:
            blob = " ".join(
                str(m.get(k, "")) for k in ("email", "display_name", "first_name", "last_name")
            ).lower()
            # members are sometimes nested under a "member" key
            inner = m.get("member") or {}
            blob += " " + " ".join(
                str(inner.get(k, "")) for k in ("email", "display_name", "first_name", "last_name")
            ).lower()
            if q in blob:
                out.append(m)
        return out
