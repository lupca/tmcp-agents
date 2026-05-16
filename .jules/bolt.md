## 2024-05-16 - Optimizing PocketBase MCP record fetching
**Learning:** When fetching multiple records by ID through the MCP bridge, sequential `get_record` loops cause severe N+1 HTTP/latency bottlenecks. Parallelizing with `asyncio.gather` is also an anti-pattern as it still incurs unnecessary HTTP overhead.
**Action:** Always prefer a single `list_records` MCP tool call using a filter string formatted with the `||` operator (e.g., `id="id1" || id="id2"`) to perform the retrieval efficiently in one database pass. The records will be found in the `items` key of the parsed response JSON.
