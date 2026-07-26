from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .store import DocumentStore, tool_catalog_audit


def _dump(value: object) -> None:
    print(json.dumps(value, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ops-context")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("snapshot", "catalog"):
        item = sub.add_parser(name)
        item.add_argument("--data", default="data/documents.json", type=Path)
    search = sub.add_parser("search")
    search.add_argument("--data", default="data/documents.json", type=Path)
    search.add_argument("--query", required=True)
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--strict-acl", action="store_true")
    fetch = sub.add_parser("fetch")
    fetch.add_argument("--data", default="data/documents.json", type=Path)
    fetch.add_argument("--source-id", required=True)
    fetch.add_argument("--revision")
    fetch.add_argument("--max-chars", type=int, default=16000)
    fetch.add_argument("--strict-acl", action="store_true")
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--data", default="data/documents.json", type=Path)
    smoke.add_argument("--out", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = DocumentStore.from_path(args.data)
    if args.command == "snapshot":
        _dump(store.context_snapshot())
        return 0
    if args.command == "catalog":
        _dump(tool_catalog_audit())
        return 0
    if args.command == "search":
        _dump(store.search(args.query, limit=args.limit, require_strict_acl=args.strict_acl))
        return 0
    if args.command == "fetch":
        _dump(store.fetch_document(args.source_id, source_revision=args.revision, max_chars=args.max_chars, require_strict_acl=args.strict_acl))
        return 0
    if args.command == "smoke":
        args.out.mkdir(parents=True, exist_ok=True)
        search = store.search("readiness evidence", limit=3)
        first = search["hits"][0]
        fetch = store.fetch_document(first["source_id"], source_revision=first["source_revision"], max_chars=1200)
        negative_tests = {}
        try:
            store.fetch_document("src_restricted_001")
            negative_tests["specific_principal_denied"] = {"passed": False, "detail": "restricted source was unexpectedly returned"}
        except LookupError as exc:
            negative_tests["specific_principal_denied"] = {"passed": True, "detail": str(exc)}
        try:
            store.fetch_document("src_ops_003", require_strict_acl=True)
            negative_tests["unknown_visibility_denied_in_strict_mode"] = {"passed": False, "detail": "unknown visibility was unexpectedly returned"}
        except LookupError as exc:
            negative_tests["unknown_visibility_denied_in_strict_mode"] = {"passed": True, "detail": str(exc)}
        evidence = {
            "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "snapshot": store.context_snapshot(),
            "search": search,
            "fetch": fetch,
            "tool_catalog_audit": tool_catalog_audit(),
            "negative_tests": negative_tests,
        }
        path = args.out / "mcp-context-smoke.json"
        path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print(path)
        return 0 if evidence["tool_catalog_audit"]["ok"] and fetch["ok"] and all(item["passed"] for item in negative_tests.values()) else 1
    return 2
