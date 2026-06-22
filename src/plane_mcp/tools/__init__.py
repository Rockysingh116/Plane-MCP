"""Tool modules. Each exposes a register(mcp, client) function."""

import functools
import time

from ..logging_setup import get_logger
from . import comments, cycles, issues, labels, members, modules, projects, states

log = get_logger()

REGISTRARS = [
    projects.register,
    issues.register,
    states.register,
    labels.register,
    cycles.register,
    modules.register,
    comments.register,
    members.register,
]


def register_all(mcp, client, allow_delete: bool = False):
    """Register every tool. When allow_delete is False, hard `delete_*` tools are
    not exposed to the client. Every registered tool is wrapped so each call is
    logged (start, finish with duration, or error)."""
    target = _ToolProxy(mcp, allow_delete=allow_delete)
    for register in REGISTRARS:
        register(target, client)
    log.info("Registered %d tools (allow_delete=%s)", len(target.registered), allow_delete)
    log.debug("Tools: %s", ", ".join(sorted(target.registered)))


def _wrap_logging(fn):
    name = fn.__name__

    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        shown = {k: v for k, v in kwargs.items() if v is not None}
        log.info("⚙ tool %s(%s)", name, ", ".join(f"{k}={v!r}" for k, v in shown.items()))
        start = time.perf_counter()
        try:
            result = await fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            ms = (time.perf_counter() - start) * 1000
            log.exception("✗ tool %s failed after %.0f ms: %s", name, ms, exc)
            raise
        ms = (time.perf_counter() - start) * 1000
        n = len(result) if isinstance(result, (list, dict)) else "?"
        log.info("✓ tool %s done (%.0f ms, size=%s)", name, ms, n)
        return result

    return wrapper


class _ToolProxy:
    """Proxy over a FastMCP instance: logs every tool call and gates hard deletes."""

    def __init__(self, mcp, allow_delete: bool):
        self._mcp = mcp
        self._allow_delete = allow_delete
        self.registered: list[str] = []

    def tool(self, *args, **kwargs):
        real = self._mcp.tool(*args, **kwargs)

        def decorator(fn):
            if fn.__name__.startswith("delete_") and not self._allow_delete:
                return fn  # gated off while PLANE_ALLOW_DELETE is disabled
            self.registered.append(fn.__name__)
            return real(_wrap_logging(fn))

        return decorator

    def __getattr__(self, name):
        return getattr(self._mcp, name)
