# MCP Operations Context Demo

A minimal, read-only Model Context Protocol server backed by synthetic
operational documents. It demonstrates bounded context snapshots, lexical
search, revision-bound document fetch, traceable source identifiers, SHA-256
content hashes, and conservative publication rules.

## Public tools

| Tool | Contract |
|---|---|
| `context_snapshot` | Returns bounded health, inventory, and policy facts |
| `search` | Searches approved synthetic documents; maximum 5 results |
| `fetch_document` | Fetches one approved source by ID and optional revision; maximum 16,000 characters |

No write, delete, execute, approval, credential, or arbitrary URL tool exists.

## See it running

Real run of the server and the MCP Python SDK client over stdio. All documents are synthetic.

![A small MCP client (scripts/mcp_client_demo](docs/images/screenshots/mcp-client-session.png)
*A small MCP client (scripts/mcp_client_demo.py) starts the server over stdio, initializes, lists the three tools and calls search.*

![Secret, restricted and unknown-visibility records are refused; an approved record returns with revision and hash provenance (scripts/mcp_client_policy](docs/images/screenshots/publication-policy.png)
*Secret, restricted and unknown-visibility records are refused; an approved record returns with revision and hash provenance (scripts/mcp_client_policy.py).*

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
python -m ops_context smoke --data data/documents.json --out evidence/generated
python -m ops_context.server
```

The server uses the stable MCP Python SDK 1.x API and is deliberately pinned
below 2.0 until the major-version transition is reviewed.

## Example direct smoke

```bash
python -m ops_context search --data data/documents.json --query "readiness evidence"
python -m ops_context fetch --data data/documents.json --source-id src_ops_001 --revision rev-3
```

## Publication policy demonstrated

A document is eligible only when it is explicitly published, is not secret,
has no anonymous link, and is not scoped to a specific principal. Strict ACL
mode additionally requires complete ACL evidence and an approved visibility
classification. `visibility=unknown` is not treated as strict authorization.

## Architecture

```mermaid
flowchart LR
    D[Synthetic documents] --> P[Publication policy]
    P --> S[Bounded search]
    P --> F[Revision-bound fetch]
    P --> C[Context snapshot]
    S --> M[MCP tools]
    F --> M
    C --> M
```

## What this proves

- read-only tool design;
- bounded and validated arguments;
- source ID, URI, revision, and content-hash provenance;
- separation of discovery from exact fetch;
- conservative ACL/publication behavior;
- negative tests showing restricted and secret records are not exposed.

It does not connect to a real tenant, database, object store, or private MCP
service. All records are synthetic.
