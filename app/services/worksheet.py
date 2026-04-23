import asyncio
import logging
import json
from typing import AsyncGenerator

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.llm_factory import get_llm_from_config
from marketing_team.prompts import WORKSHEET_PROMPT
from app.utils.sse import sse_event
from app.utils.llm import get_text_content
from app.tools.mcp_bridge import execute_mcp_tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def worksheet_event_generator(
    brand_ids: list[str],
    customer_ids: list[str],
    language: str = "Vietnamese",
    auth_token: str = "",
    workspace_id: str = "",
) -> AsyncGenerator[str, None]:
    """
    Generates SSE events for worksheet creation using a direct LLM call.
    """
    from app.tools.mcp_bridge import auth_token_var
    auth_token_var.set(auth_token)
    try:
        def _mcp_args(collection: str, record_id: str) -> dict:
            args = {"collection": collection, "record_id": record_id}
            if auth_token:
                args["auth_token"] = auth_token
            return args

        # Fetch Brands
        # Optimization: Parallelize independent MCP tool requests to eliminate N+1 bottleneck.
        # Impact: Reduces total latency from O(N) sequential calls to O(1) concurrent calls per type.
        brand_contexts = []
        if brand_ids:
            yield sse_event("status", status="fetching_brands", agent="MarketingStrategist")
            brand_tasks = [execute_mcp_tool("get_record", _mcp_args("brand_identities", bid)) for bid in brand_ids]
            brand_results = await asyncio.gather(*brand_tasks, return_exceptions=True)
            for bid, res in zip(brand_ids, brand_results):
                if isinstance(res, Exception):
                    logger.warning(f"Failed to fetch brand {bid}: {res}")
                else:
                    try:
                        brand_contexts.append(json.loads(res.content[0].text))
                    except Exception as e:
                        logger.warning(f"Failed to parse brand {bid}: {e}")

        # Fetch Customers
        # Optimization: Parallelize independent MCP tool requests to eliminate N+1 bottleneck.
        customer_contexts = []
        if customer_ids:
            yield sse_event("status", status="fetching_customers", agent="MarketingStrategist")
            customer_tasks = [execute_mcp_tool("get_record", _mcp_args("customer_personas", cid)) for cid in customer_ids]
            customer_results = await asyncio.gather(*customer_tasks, return_exceptions=True)
            for cid, res in zip(customer_ids, customer_results):
                if isinstance(res, Exception):
                    logger.warning(f"Failed to fetch customer {cid}: {res}")
                else:
                    try:
                        customer_contexts.append(json.loads(res.content[0].text))
                    except Exception as e:
                        logger.warning(f"Failed to parse customer {cid}: {e}")

        yield sse_event("status", status="thinking", agent="MarketingStrategist")

        brand_context_str = json.dumps(brand_contexts, ensure_ascii=False, indent=2) if brand_contexts else "No specific brand data provided."
        customer_context_str = json.dumps(customer_contexts, ensure_ascii=False, indent=2) if customer_contexts else "No specific customer data provided."

        llm = await get_llm_from_config(workspace_id, temperature=0.7)

        prompt = WORKSHEET_PROMPT.format(
            brandContext=brand_context_str,
            customerContext=customer_context_str,
            language=language,
        )

        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content="Please generate the Strategic Worksheet now based on the provided context."),
        ]

        # Stream tokens
        full_content = ""
        async for chunk in llm.astream(messages):
            content = get_text_content(chunk.content)
            if content:
                full_content += content
                yield sse_event("chunk", content=content)

        yield sse_event("done", worksheet=full_content)

    except Exception as e:
        logger.error(f"Error in worksheet generator: {e}")
        yield sse_event("error", error=str(e))
