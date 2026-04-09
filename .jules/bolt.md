
## 2026-04-01 - Parallelizing MCP Fetches in Async Generators
**Learning:** When parallelizing synchronous-looking tasks like fetching MCP data inside an async generator, we can't yield directly from gathered tasks. We must extract and execute all SSE event yields sequentially before invoking `asyncio.gather`.
**Action:** Yield start events sequentially first, then gather the tasks with `return_exceptions=True` and handle the results/errors after the await.
