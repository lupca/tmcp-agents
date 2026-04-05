"""Shared utilities for parsing LLM responses."""

import json


def parse_json_response(text: any) -> dict:
    """Extract and parse JSON from an LLM response that may contain extra text."""
    if not isinstance(text, str):
        text = get_text_content(text)
    
    stripped = text.strip()

    # Strategy 1: direct parse
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    # Strategy 2: markdown code fences
    if "```" in stripped:
        for block in stripped.split("```"):
            block = block.strip()
            if block.startswith("json"):
                block = block[4:].strip()
            try:
                return json.loads(block)
            except json.JSONDecodeError:
                continue

    # Strategy 3: outermost braces
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(stripped[start : end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse valid JSON from output: {text}")


def get_text_content(content: any) -> str:
    """Extract string content from LangChain message content (which can be a list or dict)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(get_text_content(part) for part in content)
    if isinstance(content, dict):
        return content.get("text", "")
    return str(content) if content is not None else ""
