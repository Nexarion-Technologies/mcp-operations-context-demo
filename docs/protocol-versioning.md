# MCP SDK Versioning

This repository pins `mcp>=1.27,<2` because the 1.x SDK is the stable line used
by this demonstration. A major-version migration should be handled as a reviewed
change with updated server code, tests, transport security, and evidence.

Do not broaden the dependency to an unbounded major version merely to silence a
dependency tool. Protocol and SDK transitions deserve explicit review because
transport, lifecycle, and tool semantics may change.

mcp 2.x is intentionally excluded: it renames `mcp.server.fastmcp.FastMCP` to
`MCPServer`, so `mcp>=1.27,<3` installs a version this server cannot import.
Dependabot is configured to skip mcp major-version updates for that reason.
