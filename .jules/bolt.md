
## 2024-05-19 - Parallelize context fetching
**Learning:** Sequential MCP data operations create unnecessary bottlenecks when data can be fetched independently. The `context_fetcher.py` was fetching 4 items sequentially (worksheet, product, brandIdentity, customerProfile).
**Action:** When orchestrating data fetches, always analyze the dependency graph. Group independent fetches (e.g., worksheet & product; brand & customer profile) into helper coroutines and execute them concurrently using `asyncio.gather`.
