## 2024-05-18 - [Parallelize Independent MCP Calls]
**Learning:** Sequential MCP database calls for independent records (e.g. context entities) can be parallelized via asyncio.gather() to avoid latency.
**Action:** Always fetch contextual records concurrently instead of sequentially.
