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
        brand_contexts = []
        if brand_ids:
            yield sse_event("status", status="fetching_brands", agent="MarketingStrategist")
            try:
                # Build an OR filter string: id="id1" || id="id2"
                filter_str = " || ".join([f'id="{bid.replace(chr(34), chr(92) + chr(34))}"' for bid in brand_ids])
                list_args = {"collection": "brand_identities", "filter": filter_str}
                if auth_token:
                    list_args["auth_token"] = auth_token

                res = await execute_mcp_tool("list_records", list_args)
                result_data = json.loads(res.content[0].text)

                # list_records returns items in 'items' key
                if isinstance(result_data, dict) and "items" in result_data:
                    brand_contexts = result_data["items"]
            except Exception as e:
                logger.warning(f"Failed to fetch brands with list_records: {e}")

        # Fetch Customers
        customer_contexts = []
        if customer_ids:
            yield sse_event("status", status="fetching_customers", agent="MarketingStrategist")
            try:
                # Build an OR filter string: id="id1" || id="id2"
                filter_str = " || ".join([f'id="{cid.replace(chr(34), chr(92) + chr(34))}"' for cid in customer_ids])
                list_args = {"collection": "customer_personas", "filter": filter_str}
                if auth_token:
                    list_args["auth_token"] = auth_token

                res = await execute_mcp_tool("list_records", list_args)
                result_data = json.loads(res.content[0].text)

                if isinstance(result_data, dict) and "items" in result_data:
                    customer_contexts = result_data["items"]
            except Exception as e:
                logger.warning(f"Failed to fetch customers with list_records: {e}")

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
