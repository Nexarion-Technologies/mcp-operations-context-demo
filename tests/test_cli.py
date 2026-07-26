import json
from pathlib import Path

from ops_context.cli import main


def test_smoke_writes_evidence(tmp_path: Path):
    result = main(["smoke", "--data", "data/documents.json", "--out", str(tmp_path)])
    assert result == 0
    payload = json.loads((tmp_path / "mcp-context-smoke.json").read_text())
    assert payload["snapshot"]["read_only"] is True
    assert payload["fetch"]["ok"] is True
    assert payload["tool_catalog_audit"]["ok"] is True
    assert all(item["passed"] for item in payload["negative_tests"].values())
