from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_SEARCH_RESULTS = 5
MAX_FETCH_CHARS = 16_000
APPROVED_CLASSIFICATIONS = {"public", "internal"}
STRICT_VISIBILITIES = {"public", "organization"}
PUBLIC_TOOLS = ("context_snapshot", "search", "fetch_document")
WRITE_VERBS = ("write", "delete", "remove", "execute", "approve", "submit", "mutate", "update")


@dataclass(frozen=True)
class Document:
    source_id: str
    source_uri: str
    title: str
    revision: str
    modified_at: str
    classification: str
    visibility: str
    acl_complete: bool
    anonymous_link: bool
    principal_scope: str
    published: bool
    tags: tuple[str, ...]
    content: str

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.content.encode("utf-8")).hexdigest()

    @property
    def generally_eligible(self) -> bool:
        return (
            self.published
            and self.classification in APPROVED_CLASSIFICATIONS
            and not self.anonymous_link
            and self.principal_scope != "specific"
        )

    @property
    def strict_acl_eligible(self) -> bool:
        return self.generally_eligible and self.acl_complete and self.visibility in STRICT_VISIBILITIES


class DocumentStore:
    def __init__(self, documents: list[Document], *, dataset_revision: str, observed_at: str) -> None:
        self._documents = tuple(documents)
        self.dataset_revision = dataset_revision
        self.observed_at = observed_at

    @classmethod
    def from_path(cls, path: str | Path) -> "DocumentStore":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        documents = []
        for item in raw.get("documents", []):
            documents.append(Document(
                source_id=str(item["source_id"]),
                source_uri=str(item["source_uri"]),
                title=str(item["title"]),
                revision=str(item["revision"]),
                modified_at=str(item["modified_at"]),
                classification=str(item["classification"]),
                visibility=str(item["visibility"]),
                acl_complete=bool(item["acl_complete"]),
                anonymous_link=bool(item["anonymous_link"]),
                principal_scope=str(item["principal_scope"]),
                published=bool(item["published"]),
                tags=tuple(map(str, item.get("tags", []))),
                content=str(item["content"]),
            ))
        source_ids = [doc.source_id for doc in documents]
        if len(source_ids) != len(set(source_ids)):
            raise ValueError("source_id values must be unique")
        return cls(
            documents,
            dataset_revision=str(raw.get("dataset_revision", "unknown")),
            observed_at=str(raw.get("observed_at", "unknown")),
        )

    def _eligible(self, require_strict_acl: bool) -> tuple[Document, ...]:
        return tuple(
            doc for doc in self._documents
            if (doc.strict_acl_eligible if require_strict_acl else doc.generally_eligible)
        )

    def context_snapshot(self) -> dict[str, Any]:
        published = self._eligible(False)
        strict = self._eligible(True)
        return {
            "ok": True,
            "service": "mcp-operations-context-demo",
            "dataset_revision": self.dataset_revision,
            "observed_at": self.observed_at,
            "read_only": True,
            "tools": list(PUBLIC_TOOLS),
            "counts": {
                "documents_total": len(self._documents),
                "documents_published": len(published),
                "documents_strict_acl_eligible": len(strict),
                "documents_excluded": len(self._documents) - len(published),
                "messages_cached": 0,
                "write_tools": 0,
            },
            "policy": {
                "max_search_results": MAX_SEARCH_RESULTS,
                "max_fetch_chars": MAX_FETCH_CHARS,
                "anonymous_links_allowed": False,
                "specific_principals_allowed": False,
                "strict_acl_default": False,
            },
        }

    def search(self, query: str, *, limit: int = 5, require_strict_acl: bool = False) -> dict[str, Any]:
        query = str(query).strip()
        if not query:
            raise ValueError("query must not be empty")
        if len(query) > 300:
            raise ValueError("query exceeds 300 characters")
        if not 1 <= int(limit) <= MAX_SEARCH_RESULTS:
            raise ValueError(f"limit must be between 1 and {MAX_SEARCH_RESULTS}")
        tokens = tuple(dict.fromkeys(re.findall(r"[a-z0-9_-]+", query.casefold())))
        ranked: list[tuple[int, Document]] = []
        for doc in self._eligible(require_strict_acl):
            title = doc.title.casefold()
            haystack = " ".join((doc.title, doc.content, " ".join(doc.tags))).casefold()
            score = sum(haystack.count(token) for token in tokens)
            score += sum(3 for token in tokens if token in title)
            if score:
                ranked.append((score, doc))
        ranked.sort(key=lambda item: (-item[0], item[1].source_id))
        hits = [
            {
                "source_id": doc.source_id,
                "source_uri": doc.source_uri,
                "title": doc.title,
                "source_revision": doc.revision,
                "content_hash": doc.content_hash,
                "modified_at": doc.modified_at,
                "classification": doc.classification,
                "visibility": doc.visibility,
                "acl_complete": doc.acl_complete,
                "score": score,
                "snippet": doc.content[:280],
            }
            for score, doc in ranked[: int(limit)]
        ]
        return {
            "ok": True,
            "query": query,
            "limit": int(limit),
            "require_strict_acl": bool(require_strict_acl),
            "hit_count": len(hits),
            "hits": hits,
            "read_only": True,
        }

    def fetch_document(
        self,
        source_id: str,
        *,
        source_revision: str | None = None,
        max_chars: int = MAX_FETCH_CHARS,
        require_strict_acl: bool = False,
    ) -> dict[str, Any]:
        source_id = str(source_id).strip()
        if not source_id or len(source_id) > 120:
            raise ValueError("source_id must contain 1 to 120 characters")
        if not 1 <= int(max_chars) <= MAX_FETCH_CHARS:
            raise ValueError(f"max_chars must be between 1 and {MAX_FETCH_CHARS}")
        document = next((doc for doc in self._eligible(require_strict_acl) if doc.source_id == source_id), None)
        if document is None:
            raise LookupError("source is unavailable under the requested publication policy")
        if source_revision is not None and str(source_revision) != document.revision:
            raise LookupError("source revision mismatch")
        content = document.content[: int(max_chars)]
        return {
            "ok": True,
            "source_id": document.source_id,
            "source_uri": document.source_uri,
            "title": document.title,
            "source_revision": document.revision,
            "content_hash": document.content_hash,
            "modified_at": document.modified_at,
            "classification": document.classification,
            "visibility": document.visibility,
            "acl_complete": document.acl_complete,
            "content": content,
            "truncated": len(content) < len(document.content),
            "returned_chars": len(content),
            "read_only": True,
        }


def tool_catalog_audit() -> dict[str, Any]:
    forbidden = [name for name in PUBLIC_TOOLS if any(verb in name.casefold() for verb in WRITE_VERBS)]
    return {
        "ok": not forbidden,
        "public_tools": list(PUBLIC_TOOLS),
        "write_like_tools": forbidden,
        "read_only": True,
    }
