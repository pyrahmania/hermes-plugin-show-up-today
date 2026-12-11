"""show-up-today plugin — /gym returns workout app links (no LLM)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Optional
from urllib.parse import urljoin

_DEFAULTS = {
    "base_url": "http://127.0.0.1:8765",
    "app_path": "/",
    "progress_path": "/progress.html",
    "title": "Show Up Today",
}

# Filled in register(); kept module-level so handlers stay simple callables.
_ctx = None


def _cfg(key: str) -> str:
    """Resolve config: plugin config → env → defaults."""
    env_map = {
        "base_url": "SHOW_UP_BASE_URL",
        "app_path": "SHOW_UP_APP_PATH",
        "progress_path": "SHOW_UP_PROGRESS_PATH",
        "title": "SHOW_UP_TITLE",
    }
    if _ctx is not None:
        val = _ctx.get_config(key, None)
        if isinstance(val, str) and val.strip():
            return val.strip().rstrip("/") if key == "base_url" else val.strip()
    env_key = env_map.get(key)
    if env_key:
        env_val = os.environ.get(env_key, "").strip()
        if env_val:
            return env_val.rstrip("/") if key == "base_url" else env_val
    default = _DEFAULTS[key]
    return default.rstrip("/") if key == "base_url" else default


def _join(base: str, path: str) -> str:
    if not path:
        path = "/"
    if not path.startswith("/"):
        path = "/" + path
    # urljoin needs a trailing slash on base for absolute path replace
    return urljoin(base.rstrip("/") + "/", path.lstrip("/"))


def _links() -> tuple[str, str, str]:
    base = _cfg("base_url")
    title = _cfg("title")
    app = _join(base, _cfg("app_path") or "/")
    progress = _join(base, _cfg("progress_path") or "/progress.html")
    return title, app, progress


def _format_links() -> str:
    title, app, progress = _links()
    return f"{title}\n{app}\nProgress: {progress}"


def _probe(url: str, timeout: float = 3.0) -> str:
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "hermes-show-up-today/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = getattr(resp, "status", None) or resp.getcode()
            return f"OK {code}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:
        return f"DOWN ({e.__class__.__name__}: {e})"


def _handle_status(_argv: list[str]) -> str:
    title, app, progress = _links()
    app_st = _probe(app)
    prog_st = _probe(progress)
    return (
        f"{title} status\n"
        f"base: {_cfg('base_url')}\n"
        f"app: {app} → {app_st}\n"
        f"progress: {progress} → {prog_st}\n"
        f"config: plugin config / SHOW_UP_BASE_URL / default"
    )


def _handle_set(argv: list[str]) -> str:
    if len(argv) < 2 or argv[0] != "set":
        return "Usage: /gym set base_url <url>"
    if argv[1] != "base_url" or len(argv) < 3:
        return "Usage: /gym set base_url <url>"
    url = argv[2].strip().rstrip("/")
    if not url.startswith(("http://", "https://")):
        return "base_url must start with http:// or https://"
    if _ctx is None:
        return "Plugin context unavailable"
    _ctx.set_config("base_url", url)
    return f"base_url set to {url}\n\n{_format_links()}"


_HELP = """\
/gym — Show Up Today links
  /gym              app + progress URLs
  /gym progress     progress dashboard only
  /gym status       HTTP health check
  /gym set base_url <url>   persist public base URL
  /gym help

Env override: SHOW_UP_BASE_URL
"""


def _handle_gym(raw_args: str) -> str:
    argv = raw_args.strip().split()
    if not argv:
        return _format_links()
    cmd = argv[0].lower()
    if cmd in {"help", "-h", "--help"}:
        return _HELP
    if cmd in {"progress", "prog", "dashboard"}:
        _t, _app, progress = _links()
        return progress
    if cmd in {"status", "health", "check"}:
        return _handle_status(argv)
    if cmd == "set":
        return _handle_set(argv)
    if cmd in {"link", "url", "open", "app"}:
        return _format_links()
    return f"Unknown subcommand: {argv[0]}\n\n{_HELP}"


def register(ctx: Any) -> None:
    global _ctx
    _ctx = ctx
    ctx.register_command(
        "gym",
        handler=_handle_gym,
        description="Show Up Today — gym app + progress links",
        args_hint="[progress|status|set base_url <url>|help]",
    )
