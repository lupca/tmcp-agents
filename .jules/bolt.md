## 2024-06-11 - UX-Performance Balancing for Event Streams
**Learning:** When batching operations that yield progress events (like SSE streams for a UI), parallelizing globally can break the sequential progress reporting the UI expects. In `content_briefs.py`, iterating sequentially over funnel stages while parallelizing saves *within* each stage offers a good balance between concurrency speedup and meaningful UI updates.
**Action:** Default to parallelizing tasks within logical stages/chunks rather than globally for operations yielding intermediate progress states.
