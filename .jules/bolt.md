## 2024-05-18 - [Parallelize MCP operations in initialization]
**Learning:** Sequential calls to `execute_mcp_tool` (like fetching records or creating records) within a `for` loop present a significant N+1 query bottleneck.
**Action:** Use `asyncio.gather(*tasks, return_exceptions=True)` to convert these sequential `for` loops into parallel execution blocks. This yields substantial performance gains, especially since MCP tool operations are independent network requests.
