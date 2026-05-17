## 2024-05-24 - Async Concurrency in Marketing Strategy Generator
**Learning:** Sequential MCP database record fetches (`get_record`) in generator services create unnecessary N+1 bottlenecks.
**Action:** Use `asyncio.gather()` with inner async closures to parallelize these independent fetches, ensuring to combine granular SSE status events into a unified event like `fetching_dependencies` to match the concurrent execution.
