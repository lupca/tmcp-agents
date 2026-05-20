## 2024-05-24 - N+1 query pattern via MCP
**Learning:** This codebase frequently fetches multiple records sequentially via MCP tool calls (e.g., `get_record` in loops). This is a major bottleneck because it forces serial network overhead over the bridge.
**Action:** Replace `for id in ids: await execute_mcp_tool("get_record", id)` with a single `list_records` tool call utilizing PocketBase's `||` filter operator (`id = "id1" || id = "id2"`).
