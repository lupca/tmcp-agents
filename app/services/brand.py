import json
import logging
from typing import AsyncGenerator

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.llm_factory import get_llm_from_config
from app.utils.llm import parse_json_response, get_text_content
from marketing_team.prompts import BRAND_IDENTITY_PROMPT
from app.tools.mcp_bridge import execute_mcp_tool
from app.utils.sse import sse_event

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def brand_identity_event_generator(
    worksheet_id: str,
    language: str = "Vietnamese",
    auth_token: str = "",
    workspace_id: str = "",
) -> AsyncGenerator[str, None]:
    """
    Generates SSE events for brand identity creation.

    Flow:
    1. Fetch worksheet content via MCP (using user's auth token)
    2. Build prompt with worksheet content + language
    3. Stream LLM tokens
    4. Parse JSON result and emit done event
    """
    from app.tools.mcp_bridge import auth_token_var
    auth_token_var.set(auth_token)
    try:
        # --- Step 1: Fetch worksheet via MCP ---
        yield sse_event("status", status="fetching_worksheet", agent="BrandExpert")

        try:
            mcp_args = {"collection": "worksheets", "record_id": worksheet_id}
            if auth_token:
                mcp_args["auth_token"] = auth_token
            result = await execute_mcp_tool("get_record", mcp_args)
            worksheet_data = result.content[0].text
        except Exception as e:
            logger.error(f"MCP fetch failed: {e}")
            yield sse_event("error", error=f"Failed to fetch worksheet: {e}")
            return

        # Extract the content field from worksheet JSON
        try:
            ws_parsed = json.loads(worksheet_data)
            worksheet_content = ws_parsed.get("content", "") or ws_parsed.get("title", "")
            if not worksheet_content:
                # Fallback: use full JSON as context
                worksheet_content = worksheet_data
        except (json.JSONDecodeError, TypeError):
            worksheet_content = worksheet_data

        # --- Step 2: Build prompt and call LLM ---
        yield sse_event("status", status="analyzing", agent="BrandExpert")

        llm = await get_llm_from_config(workspace_id, temperature=0.7)

        prompt = BRAND_IDENTITY_PROMPT.format(
            worksheetContent=worksheet_content,
            language=language,
        )

        messages = [
            SystemMessage(content=prompt),
            HumanMessage(
                content="Please generate the brand identity based on the worksheet now."
            ),
        ]

        # --- Step 3: Stream tokens ---
        full_content = ""
        async for chunk in llm.astream(messages):
            content = get_text_content(chunk.content)
            if content:
                full_content += content
                yield sse_event("chunk", content=content)

        # --- Step 4: Parse JSON and emit done ---
        try:
            brand_data = parse_json_response(full_content)
            yield sse_event("done", brandIdentity=brand_data)
        except ValueError as e:
            logger.error(f"JSON parsing failed: {e}")
            yield sse_event(
                "error",
                error="AI returned an invalid response format. Please try again.",
            )

    except Exception as e:
        logger.error(f"Error in brand identity generator: {e}")
        yield sse_event("error", error=str(e))

