# Architecture

## Retrieval sequence

1. `context_snapshot` reports bounded service and policy facts.
2. `search` returns source IDs, revisions, hashes, metadata, and short snippets.
3. `fetch_document` accepts one opaque source ID and optionally the exact
   revision returned by search.
4. The caller can reject a changed source rather than silently fetching a newer
   document under an older decision.

## Read-only enforcement layers

- only three read tools are registered;
- arguments are length- and count-bounded;
- only operator-defined synthetic sources are loaded;
- anonymous links, specific-principal records, secrets, and unpublished records
  are excluded;
- strict ACL mode fails closed when ACL evidence or visibility is incomplete;
- outputs carry source URI, revision, content hash, and read-only posture.

A real deployment still requires authenticated transport, network policy,
source-native least privilege, rate limits, logging, and negative mutation tests.
