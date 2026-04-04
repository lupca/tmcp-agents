## 2024-05-15 - [Database N+1 Writes Optimization]
**Learning:** Sequential calls to `execute_mcp_tool("create_record")` in generator loops (like in `content_briefs_event_generator`) cause significant I/O bottlenecks and block the event loop, acting as an N+1 performance anti-pattern.
**Action:** Extract the creation logic into a helper coroutine and use `asyncio.gather` to execute the database writes concurrently. Ensure Server-Sent Events (SSE) that cannot run within gather are yielded sequentially before invoking `asyncio.gather`.
