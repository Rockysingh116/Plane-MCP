"""FastMCP server wiring: load config, build client, register all tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .client import PlaneClient
from .config import load_config
from .logging_setup import get_logger
from .tools import register_all

log = get_logger()


def build_server() -> FastMCP:
    config = load_config()
    log.info(
        "Config loaded: base_url=%s workspace=%s default_project=%s allow_delete=%s",
        config.base_url,
        config.workspace_slug,
        config.default_project_id or "(none)",
        config.allow_delete,
    )
    client = PlaneClient(config)

    mcp = FastMCP(
        "plane-mcp",
        instructions=(
            "Tools for managing a Plane workspace: projects, work items (issues), "
            "states (statuses), labels, cycles, modules, comments, and members.\n\n"
            "Typical flow:\n"
            "1. Use list_projects / find_project to get a project_id (UUID).\n"
            "2. Use list_states to map a status name (Backlog/Todo/In Progress/Done) "
            "to its UUID, and list_members / list_labels for assignee & label UUIDs.\n"
            "3. Create/update/delete work items. To change status, set the work item's "
            "`state` to the target state UUID (or use set_work_item_status).\n\n"
            "If a tool omits project_id, the PLANE_DEFAULT_PROJECT_ID from config is used. "
            "All IDs in request bodies are UUIDs, not names — always resolve names first."
        ),
    )

    register_all(mcp, client, allow_delete=config.allow_delete)
    log.info("Server ready — waiting for MCP client over stdio.")
    return mcp
