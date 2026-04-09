
## 2024-04-09 - [Reduce N+1 query bottleneck using asyncio.gather]
**Learning:** Sequential calls to MCP APIs for saving data records inside a loop cause significant N+1 latencies. However, using `asyncio.gather` for parallelizing these calls within an async generator stream requires caution. We cannot directly `yield` SSE events from within gathered concurrent tasks.
**Action:** Extract the individual record-saving logic into a helper coroutine. In the main async generator, first synchronously `yield` the required start/status SSE events, and then dispatch the `asyncio.gather` to execute the data-saving helper coroutines concurrently.
