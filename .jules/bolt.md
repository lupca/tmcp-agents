
## 2024-05-13 - Replace N+1 Queries with List Records and Filters
**Learning:** In the `worksheet_event_generator`, fetching multiple related entities by their IDs in a `for` loop using sequential `get_record` MCP calls results in an N+1 HTTP latency bottleneck.
**Action:** When needing to retrieve multiple records by ID through the MCP bridge, replace sequential `get_record` queries with a single `list_records` tool call using an OR (`||`) filter string formatted like `id = "id1" || id = "id2"`. This reduces N HTTP round-trips to just 1.
