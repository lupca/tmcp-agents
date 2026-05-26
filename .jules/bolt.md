## 2024-06-19 - [Resolve MCP Bridge N+1 Bottleneck in worksheet.py]
**Learning:** Sequential `get_record` calls iterating over ID lists trigger an N+1 query performance bottleneck via the SSE-based MCP bridge, heavily impacting API latency due to multiple network requests.
**Action:** Always batch fetch operations by constructing an OR (`||`) PocketBase filter string (`id="id1" || id="id2"`) and using the `list_records` tool instead of multiple `get_record` tool calls. Remember to escape double quotes to prevent injection and parse the `items` key from the result.
