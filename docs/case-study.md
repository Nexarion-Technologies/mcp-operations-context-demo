# Case Study: Source-Grounded Operations Context

## Problem

An AI assistant needs useful operational context without becoming a raw data
browser or an execution path. The assistant must be able to explain where a
fact came from and must not mistake uncertain visibility for authorization.

## Demonstrated approach

The demo separates discovery from fetch. Search returns an opaque ID, revision,
and SHA-256 hash. Fetch can require that exact revision. Publication policy
excludes secret, anonymous-link, and specific-principal records. Strict ACL mode
requires complete evidence and approved visibility.

## Acceptance evidence

- unit tests prove bounds and exclusions;
- the tool catalog audit proves no write-like tool is public;
- the smoke report contains snapshot, search, exact fetch, and policy evidence;
- a negative test proves `visibility=unknown` fails under strict ACL mode.

## Private-system extension

A production implementation can replace the JSON store with bounded database
functions or a cache, while preserving source-native permissions, immutable
provenance, deletion propagation, ACL freshness, and a separate public gateway.
