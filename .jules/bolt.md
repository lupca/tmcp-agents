## 2024-05-24 - [UX-Performance Balancing Pattern]
**Learning:** For batch operations yielding progress events (SSE), parallelizing tasks natively breaks sequential status reporting, which degrades user experience.
**Action:** When refactoring sequential database fetches (like MCP context fetching) into `asyncio.gather()`, consolidate the granular sequential progress events into a unified status (e.g., "fetching_dependencies"). This preserves UI reporting integrity while delivering the concurrency speedup.
