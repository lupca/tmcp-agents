
## 2025-02-28 - Parallelize Data Fetches to Avoid N+1 Query Overheads
**Learning:** Sequential MCP database queries in internal application services can severely degrade performance by establishing a latency bottleneck in generators and async functions. The `worksheet_event_generator` pattern historically sequentially awaited fetching brand info, followed by customer info for all respective arrays.
**Action:** Extract parallelizable data fetching operations into standalone async wrapper functions (e.g. `fetch_record`) and orchestrate them concurrently using `asyncio.gather`. Wait and collect the full resolution of `asyncio.gather` tasks safely before iterating over results, effectively eliminating N+1 query overheads in batch data fetching.
