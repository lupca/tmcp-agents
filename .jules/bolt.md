## 2024-06-25 - Parallelizing MCP Database Inserts
**Learning:** Found N+1 query bottlenecks in batch data creation tasks (`batch_generator.py` and `content_briefs.py`) where MCP `create_record` tool was called sequentially in a loop.
**Action:** Utilized `asyncio.gather` for concurrent database insertions instead of sequential operations. It significantly reduces DB wait time for items like generating variants and briefs.
