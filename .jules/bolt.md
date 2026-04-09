## 2024-05-19 - Eliminate N+1 DB Write Bottleneck in Variant Creation
**Learning:** In `app/services/batch_generator.py`, the `_generate_variants_for_master` function was sequentially awaiting database creations for each generated platform variant. Sequential awaits cause an N+1 bottleneck, slowing down the final step of variant generation significantly.
**Action:** Always extract sequential database write tasks inside loops into a list of tasks and execute them concurrently using `asyncio.gather(*tasks)` to parallelize operations and improve performance.
