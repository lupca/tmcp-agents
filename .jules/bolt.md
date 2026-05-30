## 2024-05-30 - N+1 query problems in database calls
**Learning:** Using `asyncio.gather` on individual `get_record` HTTP calls causes unnecessary latency and sequential API execution per connection.
**Action:** Replace `asyncio.gather` on `get_record` with a single `list_records` tool call utilizing PocketBase OR (`||`) filter conditions (like `id = "id1" || id = "id2"`) to resolve N+1 queries.
