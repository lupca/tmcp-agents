## 2024-05-19 - Parallelize Worksheet Fetching
**Learning:** Sequential `for` loops with `await` fetching from MCP (e.g., retrieving brand and customer records) introduce unnecessary N+1 query delays. Since the requests are independent, they should be executed concurrently.
**Action:** Extract single-record creation or fetching logic into a helper coroutine and execute the batch concurrently using `asyncio.gather` for MCP data operations to reduce overall latency.
