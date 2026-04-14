## 2024-04-14 - Worksheet Generation Context Fetching Optimization
**Learning:** Sequential MCP query calls using `for` loops create N+1 bottlenecks.
**Action:** Extract the query logic into a helper coroutine and use `asyncio.gather` to execute the database requests concurrently, significantly reducing network latency for multi-record operations.
