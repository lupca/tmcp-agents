
## 2024-05-18 - [Parallelized Database Context Fetching in Worksheet Generator]
**Learning:** This codebase often fetches related context objects (e.g., brand identities, customer personas) from the MCP database sequentially using standard `for` loops inside the generator initializations. This leads to an N+1 performance bottleneck that gets progressively worse the more ids need to be fetched.
**Action:** Always identify arrays/lists of entities that are iterated over synchronously during initialization (especially for MCP `.get_record` tools). Refactor them using `[execute_mcp_tool(...) for item in items]` and `asyncio.gather(*tasks, return_exceptions=True)` to parallelize data retrieval and speed up the pre-LLM processing phase without changing the output.
