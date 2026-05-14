## 2024-06-12 - Replaced sequential async tasks with gather in generator

**Learning:** When refactoring independent, blocking network calls inside an async generator (like SSE generators), using `asyncio.gather()` is a safe and high-impact optimization to prevent I/O bottlenecks. However, exception handling must be explicitly managed within helper coroutines, and UI-facing state changes (like sequential `fetching_x` status events) may need to be consolidated to accurately reflect the concurrent execution.

**Action:** Whenever identifying multiple sequential `execute_mcp_tool` calls that don't depend on each other's outputs, parallelize them with `asyncio.gather()` and carefully migrate the associated event stream statuses to prevent confusing the frontend.
