
## 2024-05-18 - [Optimizing Sequential MCP Fetch in SSE Generators]
**Learning:** Using `asyncio.gather()` in streaming/SSE context for parallelizing independent MCP tool fetches requires consolidating granular SSE statuses into a single unified status (like `fetching_dependencies`) to reflect the concurrent batch operation rather than misleading individual sequential statuses.
**Action:** When parallelizing I/O fetch requests inside SSE generators, ensure that both the `asyncio.gather` logic handles exception aggregation properly, and that progress status reporting appropriately matches the batched nature.
