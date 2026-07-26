import pytest

from ops_context.store import DocumentStore, PUBLIC_TOOLS, tool_catalog_audit


@pytest.fixture()
def store():
    return DocumentStore.from_path("data/documents.json")


def test_snapshot_exposes_no_write_tools(store):
    snapshot = store.context_snapshot()
    assert snapshot["read_only"] is True
    assert snapshot["counts"]["write_tools"] == 0
    assert snapshot["counts"]["messages_cached"] == 0
    assert snapshot["tools"] == list(PUBLIC_TOOLS)


def test_search_is_bounded_and_source_attributed(store):
    result = store.search("readiness evidence", limit=2)
    assert result["ok"] is True
    assert 1 <= result["hit_count"] <= 2
    assert result["hits"][0]["source_id"] == "src_ops_001"
    assert len(result["hits"][0]["content_hash"]) == 64


def test_specific_principal_and_secret_are_excluded(store):
    result = store.search("operator secret", limit=5)
    ids = {hit["source_id"] for hit in result["hits"]}
    assert "src_restricted_001" not in ids
    assert "src_secret_001" not in ids
    with pytest.raises(LookupError):
        store.fetch_document("src_restricted_001")
    with pytest.raises(LookupError):
        store.fetch_document("src_secret_001")


def test_fetch_can_be_revision_bound(store):
    document = store.fetch_document("src_ops_001", source_revision="rev-3", max_chars=80)
    assert document["source_revision"] == "rev-3"
    assert document["truncated"] is True
    with pytest.raises(LookupError, match="revision mismatch"):
        store.fetch_document("src_ops_001", source_revision="rev-2")


def test_strict_acl_fails_closed_for_unknown_visibility(store):
    non_strict = store.fetch_document("src_ops_003", require_strict_acl=False)
    assert non_strict["visibility"] == "unknown"
    with pytest.raises(LookupError):
        store.fetch_document("src_ops_003", require_strict_acl=True)


def test_bounds_are_enforced(store):
    with pytest.raises(ValueError):
        store.search("x", limit=6)
    with pytest.raises(ValueError):
        store.fetch_document("src_ops_001", max_chars=16001)
    with pytest.raises(ValueError):
        store.search("x" * 301)


def test_catalog_audit_has_no_write_like_tools():
    audit = tool_catalog_audit()
    assert audit["ok"] is True
    assert audit["write_like_tools"] == []
