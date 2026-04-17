## 2024-05-24 - [N+1 Bottleneck in MCP Operations]
**Learning:** Sequential calls to `execute_mcp_tool` (like `_create_record`) inside loops, especially during batch operations like `_generate_variants_for_master`, cause severe N+1 latency bottlenecks.
**Action:** Always extract single-record MCP tool operations into an async helper function and execute the batch concurrently using `asyncio.gather` over an array of tasks.
