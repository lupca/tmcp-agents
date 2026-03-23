## 2024-03-23 - Concurrent MCP Fetching in Worksheets
**Learning:** In the worksheet generation service, fetching multiple brand and customer contexts sequentially from MCP creates an N+1 query bottleneck because these API requests do not depend on each other.
**Action:** Always replace sequential data fetching loops (e.g. iterating over `brand_ids` or `customer_ids`) with an internal helper coroutine and run all operations concurrently using `asyncio.gather`. Crucially, to provide a smooth UX, yield all necessary "starting" SSE events sequentially *before* awaiting the gathered tasks.
