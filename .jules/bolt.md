
## 2024-04-23 - [Parallelizing MCP data fetching with asyncio.gather]
**Learning:** Sequential calls to `execute_mcp_tool` inside `for` loops in service generators (like `worksheet_event_generator`) cause significant N+1 query performance bottlenecks during initialization.
**Action:** Always parallelize independent async database/MCP tool fetches using `asyncio.gather(*tasks, return_exceptions=True)`. Also ensure the list of input task arguments is safely coalesced (`e.g., brand_ids or []`) prior to executing `asyncio.gather` to prevent `TypeError` when inputs are null.
