## 2024-05-29 - [Optimizing MCP Fetch Bottlenecks]
**Learning:** Sequential multiple `get_record` tool calls over the MCP bridge incur significant HTTP latency and network overhead per call, causing an N+1 query problem during generative strategy contexts like `worksheet_event_generator`.
**Action:** When fetching multiple records by ID (e.g. `brand_identities` or `customer_personas`), always use a single `list_records` call with an OR (`||`) filter string formatted dynamically, reducing N+1 API overhead to a single (O(1)) I/O roundtrip.
