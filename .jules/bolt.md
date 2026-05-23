## 2024-05-18 - [Fix LLM Json parsing]
**Learning:** `parse_json_response` might return `None` on invalid JSON.
**Action:** When validating, explicitly check `is None` to prevent TypeError or downstream issues.
