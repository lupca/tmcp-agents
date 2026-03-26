
## 2024-05-18 - Replacing Sequential Saves in Variant Generation
**Learning:** In worker processes (like batch variant generation), sequential `await _create_record` loops for multiple generated items cause severe N+1 bottlenecks due to the network latency of individual MCP tool execution. This app handles parallelization well with `asyncio.gather`.
**Action:** Extract database/MCP writing operations into an async helper coroutine and queue them into a list, executing them concurrently with `asyncio.gather` rather than waiting for each to complete inside a loop.
