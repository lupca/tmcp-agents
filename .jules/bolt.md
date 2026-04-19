## 2024-04-19 - Removed N+1 Query in worksheet generator
**Learning:** Sequential MCP tool executions (like fetching multiple brand and customer records in a for-loop) create serious N+1 performance bottlenecks during generator initialization.
**Action:** Always inspect array iterations that call async tools or database layers and refactor them to use `asyncio.gather` for parallelized execution where independent.
