## 2024-05-26 - [Concurrent Dependency Fetching]
**Learning:** Sequential HTTP requests for related but independent context objects (brand, ICP, product) create an N+1 latency bottleneck.
**Action:** Use `asyncio.gather()` to fetch these resources concurrently after obtaining their IDs from the initial parent record (worksheet). Replace granular sequential status events (fetching_brand, fetching_icp) with a unified event (fetching_dependencies) and update unit tests accordingly.
