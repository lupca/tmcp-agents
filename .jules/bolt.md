## 2024-04-25 - [Batch Content Briefs N+1 Query Fix]
**Learning:** Parallelizing synchronous loops calling `execute_mcp_tool` for DB inserts (`create_record`) yields a massive performance improvement, moving I/O bound bottlenecks from O(N) to O(1) in the `content_briefs_event_generator` stage.
**Action:** Always scan sequential item DB writes/updates inside batch generations and refactor them with `asyncio.gather` for concurrent MCP executions where items are independent.
