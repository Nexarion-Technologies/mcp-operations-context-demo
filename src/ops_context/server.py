from __future__ import annotations

import os
from functools import lru_cache

from mcp.server.fastmcp import FastMCP

from .store import DocumentStore

mcp = FastMCP("Synthetic Operations Context")


@lru_cache(maxsize=1)
def _store() -> DocumentStore:
    return DocumentStore.from_path(os.getenv("OPS_CONTEXT_DATA_PATH", "data/documents.json"))


@mcp.tool()
def context_snapshot() -> dict:
    """Return bounded synthetic context health and publication-policy facts."""
    return _store().context_snapshot()


@mcp.tool()
def search(query: str, limit: int = 5, require_strict_acl: bool = False) -> dict:
    """Search approved synthetic operational documents. Maximum five results."""
    return _store().search(query, limit=limit, require_strict_acl=require_strict_acl)


@mcp.tool()
def fetch_document(
    source_id: str,
    source_revision: str | None = None,
    max_chars: int = 16_000,
    require_strict_acl: bool = False,
) -> dict:
    """Fetch one approved source by opaque ID and optional exact revision."""
    return _store().fetch_document(
        source_id,
        source_revision=source_revision,
        max_chars=max_chars,
        require_strict_acl=require_strict_acl,
    )


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
