## 2024-05-24 - [Parallelize MCP dependencies fetch]
**Learning:** In LLM event generators, subsequent dependencies (like Brand Identity, Customer Profile, Product) fetched via MCP are often independent of each other after an initial routing/identifier fetch (like Worksheet). Fetching them sequentially causes an N+1 I/O delay.
**Action:** When refactoring sequential fetches to use `asyncio.gather` to boost performance, remember to consolidate UI progress states (e.g., `fetching_brand`, `fetching_icp` into `fetching_dependencies`) and update tests that assert exact status progressions.
