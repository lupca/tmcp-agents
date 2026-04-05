
## 2024-05-15 - Concurrent MCP Fetches with SSE Generators
**Learning:** Sequential `await execute_mcp_tool` data fetching inside service generator functions creates critical N+1 bottlenecks. However, refactoring these to use `asyncio.gather` requires care because `yield` statements (for SSE events) cannot be used directly inside gathered concurrent tasks.
**Action:** Extract the individual fetch logic into helper coroutines (e.g. `_fetch_record`). Sequentially emit all necessary UI 'start' status events (e.g. `yield sse_event(...)`) *before* calling `await asyncio.gather(...)` to trigger the concurrent fetching. Ensure to handle exceptions gracefully, possibly using `return_exceptions=True` depending on context.
