## 2024-05-24 - Parallelize MCP Data Fetching in Strategy Generator
**Learning:** Sequential MCP data operations create bottlenecks. Async generators cannot directly yield inside `asyncio.gather`.
**Action:** Extracted fetch logic into helper coroutines, emitted SSE events sequentially before gathering, and parallelized the fetch of Brand Identity, Customer Profile, and Product.
