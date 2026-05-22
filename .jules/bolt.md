## 2024-05-22 - [Batch MCP queries to avoid N+1 issues]
**Learning:** When fetching multiple records by ID through the MCP bridge (e.g. PocketBase), doing sequential `get_record` fetches incurs an N+1 performance bottleneck.
**Action:** Instead of iterating through IDs with `get_record`, combine them into a single filter string (e.g., `id="id1" || id="id2"`) and perform a single `list_records` tool call to get all records in one API request. Remember to always escape double quotes in the IDs to prevent filter injection.
