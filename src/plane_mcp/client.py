"""Async HTTP client for the Plane REST v1 API.

Handles authentication, cursor pagination, rate-limit (429) retry with backoff,
and turns Plane error responses into clean exceptions.
"""

from __future__ import annotations

import asyncio
import time
from typing import Any
from urllib.parse import quote

import httpx

from .config import Config
from .logging_setup import get_logger

log = get_logger()


class PlaneAPIError(RuntimeError):
    """A non-success response from the Plane API."""

    def __init__(self, status: int, detail: Any, url: str):
        self.status = status
        self.detail = detail
        self.url = url
        super().__init__(f"Plane API {status} for {url}: {detail}")


class PlaneClient:
    """Thin async wrapper around the Plane workspace-scoped REST API."""

    def __init__(self, config: Config):
        self._config = config
        self._client = httpx.AsyncClient(
            base_url=config.api_root,
            headers={
                "X-API-Key": config.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=config.timeout,
        )

    @property
    def workspace(self) -> str:
        return self._config.workspace_slug

    def resolve_project(self, project_id: str | None) -> str:
        pid = project_id or self._config.default_project_id
        if not pid:
            raise ValueError(
                "No project_id given and PLANE_DEFAULT_PROJECT_ID is not set. "
                "Pass project_id explicitly or set a default in .env."
            )
        return pid

    def ws_path(self, *segments: str) -> str:
        """Build a workspace-scoped path, URL-encoding each segment."""
        parts = ["workspaces", self.workspace, *segments]
        return "/" + "/".join(quote(str(p), safe="") for p in parts) + "/"

    def project_path(self, project_id: str | None, *segments: str) -> str:
        pid = self.resolve_project(project_id)
        return self.ws_path("projects", pid, *segments)

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        _max_retries: int = 3,
    ) -> Any:
        """Make a request with 429 backoff. Returns parsed JSON (or None for 204)."""
        params = {k: v for k, v in (params or {}).items() if v is not None}
        attempt = 0
        while True:
            log.info("→ %s %s", method, path)
            if params:
                log.debug("  params: %s", params)
            if json is not None:
                log.debug("  body: %s", json)
            start = time.perf_counter()
            resp = await self._client.request(method, path, params=params, json=json)
            ms = (time.perf_counter() - start) * 1000
            remaining = resp.headers.get("X-RateLimit-Remaining")
            rl = f" rate-limit-remaining={remaining}" if remaining else ""
            log.info("← %s %s  %d  (%.0f ms)%s", method, path, resp.status_code, ms, rl)

            if resp.status_code == 429 and attempt < _max_retries:
                attempt += 1
                reset = resp.headers.get("Retry-After")
                delay = float(reset) if reset and reset.isdigit() else 2.0 * attempt
                log.warning("429 throttled — retry %d/%d after %.1fs", attempt, _max_retries, delay)
                await asyncio.sleep(delay)
                continue
            return self._handle(resp)

    @staticmethod
    def _handle(resp: httpx.Response) -> Any:
        if resp.status_code == 204 or not resp.content:
            if resp.is_success:
                return {"ok": True, "status": resp.status_code}
        try:
            body: Any = resp.json()
        except ValueError:
            body = resp.text
        if not resp.is_success:
            log.error("API error %d: %s", resp.status_code, body)
            raise PlaneAPIError(resp.status_code, body, str(resp.url))
        return body

    async def get(self, path: str, **params: Any) -> Any:
        return await self.request("GET", path, params=params)

    async def post(self, path: str, json: Any = None) -> Any:
        return await self.request("POST", path, json=json)

    async def patch(self, path: str, json: Any = None) -> Any:
        return await self.request("PATCH", path, json=json)

    async def delete(self, path: str) -> Any:
        return await self.request("DELETE", path)

    async def get_all(self, path: str, per_page: int = 100, **params: Any) -> list[Any]:
        """Follow cursor pagination and return every result across pages.

        Works with both paginated (cursor/results) and plain-list responses.
        """
        out: list[Any] = []
        cursor: str | None = None
        while True:
            page = await self.get(path, per_page=per_page, cursor=cursor, **params)
            if isinstance(page, list):
                return page  # endpoint returns a plain list, not paginated
            results = page.get("results", [])
            out.extend(results)
            if page.get("next_page_results") and page.get("next_cursor"):
                cursor = page["next_cursor"]
            else:
                return out

    async def aclose(self) -> None:
        await self._client.aclose()
