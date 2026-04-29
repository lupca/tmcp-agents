## 2024-05-18 - [Parallelize database inserts in batch operations]
**Learning:** Sequential MCP tool invocations for N database inserts create significant overhead due to asynchronous N+1 delay latency.
**Action:** Use `asyncio.gather()` to concurrently execute identical parallel MCP tool interactions in batch generators, significantly reducing turnaround time for tasks like saving generated variants.
