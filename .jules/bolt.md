
## 2024-05-18 - Optimize sequential MCP tool calls with asyncio.gather
**Learning:** In the MCP bridge architecture, executing sequential MCP tool calls (`execute_mcp_tool`) inside a loop (like for fetching multiple records) creates a severe N+1 bottleneck. Network overhead and inter-process communication amplify the delay.
**Action:** Always extract single-record fetching logic into a helper coroutine and use `asyncio.gather` to run the calls concurrently when fetching multiple independent records from the database via MCP.
