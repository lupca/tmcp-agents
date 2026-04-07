
## 2024-04-12 - Sequential Iterative MCP Operations vs Concurrency
**Learning:** Sequential await loops, like iterating and saving variants to PocketBase via MCP tooling sequentially over a list of items (`for item in results: result = await _create_record(...)`), block subsequent record saves and result in inefficient N+1 query bottlenecks and network latency inside generator flows.
**Action:** When mapping array lists of objects into a database inside Python async generators, I should structure the loops to append their awaited tool functions into a `save_tasks` array, and resolve them efficiently in parallel executing `await asyncio.gather(*save_tasks)`.
