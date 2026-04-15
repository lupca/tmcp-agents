
## 2024-04-15 - [Sequential MCP Tools for Records]
**Learning:** Sequential calls to `execute_mcp_tool("create_record")` in generator functions block asynchronous iterations, causing significant N+1 performance degradation on DB writes.
**Action:** Always wrap single-record creation in a helper coroutine and execute large batches (like multiple angle briefs) using `asyncio.gather`. Do this carefully within chunked or stage-based processing to maintain sensible incremental SSE progress.
