## 2024-05-19 - [Parallelizing MCP database writes for Content Briefs]
**Learning:** Sequential calls to `execute_mcp_tool` for database writes create a significant N+1 I/O bottleneck when saving multiple records in batch generators (like `content_briefs_event_generator`).
**Action:** Always refactor sequential `execute_mcp_tool` calls inside a loop into an inner async function that captures the item and returns a success status (1 or 0), then use `asyncio.gather` to execute them concurrently and sum the results to accurately track progress.
