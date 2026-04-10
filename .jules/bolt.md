
## 2024-04-10 - Concurrent Context Fetching with graceful error handling
**Learning:** Sequential MCP data fetches inside SSE generators cause N+1 bottlenecks. When parallelizing mixed critical and optional context fetches (e.g. Brand, ICP vs Product), `asyncio.gather(..., return_exceptions=True)` must be used instead of standard gather. This prevents one optional failure (like a missing product) from bringing down the entire gather execution, allowing explicit instance checks and robust logging post-resolution.
**Action:** Always extract sequential MCP data fetching into internal async helpers, emit all sequential "start" status events before the gather, and use `return_exceptions=True` when dealing with mixed critical/optional data dependencies.
