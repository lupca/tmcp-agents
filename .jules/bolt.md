
## 2024-05-18 - Fix N+1 database write bottlenecks when creating multiple records
**Learning:** In service generators like `batch_generator.py` and `content_briefs.py`, loops that dynamically save generated data directly via `await execute_mcp_tool("create_record")` introduce significant N+1 write bottlenecks, heavily impacting latency for batch workflows.
**Action:** Always extract single-record creation or fetching logic into a helper coroutine and execute the batch concurrently using `asyncio.gather` for operations that do not have inter-dependencies.
