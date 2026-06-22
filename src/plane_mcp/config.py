"""Configuration loaded from environment / .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or malformed."""


@dataclass(frozen=True)
class Config:
    base_url: str
    api_key: str
    workspace_slug: str
    default_project_id: str | None
    timeout: float
    allow_delete: bool

    @property
    def api_root(self) -> str:
        """Full REST v1 root, e.g. https://plane.nzminds.com/api/v1"""
        return f"{self.base_url}/api/v1"


def load_config() -> Config:
    base_url = os.environ.get("PLANE_BASE_URL", "").strip().rstrip("/")
    api_key = os.environ.get("PLANE_API_KEY", "").strip()
    workspace = os.environ.get("PLANE_WORKSPACE_SLUG", "").strip()
    project = os.environ.get("PLANE_DEFAULT_PROJECT_ID", "").strip() or None

    try:
        timeout = float(os.environ.get("PLANE_TIMEOUT", "30"))
    except ValueError:
        timeout = 30.0

    allow_delete = os.environ.get("PLANE_ALLOW_DELETE", "").strip().lower() in (
        "1", "true", "yes", "on"
    )

    missing = [
        name
        for name, val in (
            ("PLANE_BASE_URL", base_url),
            ("PLANE_API_KEY", api_key),
            ("PLANE_WORKSPACE_SLUG", workspace),
        )
        if not val
    ]
    if missing:
        raise ConfigError(
            "Missing required environment variables: "
            + ", ".join(missing)
            + ". Copy .env.example to .env and fill it in (see SETUP.md)."
        )

    return Config(
        base_url=base_url,
        api_key=api_key,
        workspace_slug=workspace,
        default_project_id=project,
        timeout=timeout,
        allow_delete=allow_delete,
    )
