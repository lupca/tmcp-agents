
## 2024-05-20 - [Fix N+1 query in worksheet generator]
**Learning:** Sequential MCP query calls (e.g. fetching lists of `brand_identities` and `customer_personas` in `worksheet.py`) create an N+1 bottleneck, slowing down batch initialization. However, globally parallelizing them without boundaries could break the UX-Performance Balancing Pattern.
**Action:** When working with iterating over lists and performing independent backend tools/API queries, use `asyncio.gather()` to fetch records concurrently, while keeping these fetch stages separate to preserve sequential status updates (SSE emissions) for the UI.
