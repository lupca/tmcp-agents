## 2024-04-03 - N+1 Latency in Async Generators via MCP calls
**Learning:** Sequential MCP tool calls inside an async generator block create an N+1 performance bottleneck. Furthermore, `yield` statements cannot be used directly inside concurrent tasks using `asyncio.gather`.
**Action:** Extract the I/O operations into helper coroutines. Emit all required SSE 'start' statuses synchronously before calling `asyncio.gather` on the list of tasks.
