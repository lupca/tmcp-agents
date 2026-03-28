import logging
import asyncio
from typing import Dict, Any, Tuple

from app.tools.mcp_bridge import execute_mcp_tool, parse_mcp_result

logger = logging.getLogger(__name__)

async def fetch_campaign_context(campaign_id: str) -> Tuple[Dict[str, Any], Dict[str, str]]:
    """
    Fetches the full context for a campaign including:
    - Campaign details
    - Product (via product_id on campaign)
    - Brand Identity (via product_id.brand_id or worksheet.brandRefs)
    - Worksheet (via worksheet_id on campaign)
    - Ideal Customer Profile (via worksheet.customerRefs)
    
    Returns:
        Tuple of (context_data, errors)
    """
    context: Dict[str, Any] = {}
    errors: Dict[str, str] = {}

    # 1. Fetch Campaign with expand to get product->brand chain
    try:
        result = await execute_mcp_tool(
            "get_record",
            {
                "collection": "marketing_campaigns",
                "record_id": campaign_id,
                "expand": "product_id,product_id.brand_id,worksheet_id",
            },
        )
        campaign, err = parse_mcp_result(result)
        if campaign:
            context["campaign"] = campaign
        else:
            logger.error(f"Campaign fetch error: {err}")
            context["campaign"] = {}
            errors["campaign"] = err or "Unknown error"
    except Exception as e:
        logger.error(f"Failed to fetch campaign: {e}")
        context["campaign"] = {}
        errors["campaign"] = str(e)

    campaign_data = context.get("campaign", {})
    expand = campaign_data.get("expand", {})

    # Helper functions for fetching to use with asyncio.gather
    async def get_worksheet():
        worksheet_data = expand.get("worksheet_id")
        if worksheet_data:
            return worksheet_data, None

        worksheet_id = campaign_data.get("worksheet_id")
        if not worksheet_id:
            return {}, None

        try:
            result = await execute_mcp_tool(
                "get_record",
                {"collection": "worksheets", "record_id": worksheet_id},
            )
            return parse_mcp_result(result)
        except Exception as e:
            logger.warning(f"Failed to fetch worksheet: {e}")
            return {}, str(e)

    async def get_product():
        product_data = expand.get("product_id")
        if product_data:
            return product_data, None

        product_id = campaign_data.get("product_id")
        if not product_id:
            return {}, None

        try:
            result = await execute_mcp_tool(
                "get_record",
                {
                    "collection": "products_services",
                    "record_id": product_id,
                    "expand": "brand_id",
                },
            )
            return parse_mcp_result(result)
        except Exception as e:
            logger.warning(f"Failed to fetch product: {e}")
            return {}, str(e)

    # Phase 1: Fetch Worksheet and Product concurrently
    worksheet_result, product_result = await asyncio.gather(
        get_worksheet(),
        get_product()
    )

    ws, err_ws = worksheet_result
    context["worksheet"] = ws or {}
    if err_ws:
        errors["worksheet"] = err_ws

    prod, err_prod = product_result
    context["product"] = prod or {}
    if err_prod:
        errors["product"] = err_prod

    # Helpers for the next parallel phase
    async def get_brand():
        brand_data = None
        # Try product.expand.brand_id first
        product = context.get("product", {})
        if product:
            brand_data = product.get("expand", {}).get("brand_id")
        # Also try campaign.expand.product_id.expand.brand_id
        if not brand_data and expand.get("product_id"):
            brand_data = expand["product_id"].get("expand", {}).get("brand_id")

        if brand_data:
            return brand_data, None

        # Fallback: fetch first brandRef from worksheet
        worksheet = context.get("worksheet", {})
        brand_refs = worksheet.get("brandRefs", [])
        if brand_refs and len(brand_refs) > 0:
            try:
                result = await execute_mcp_tool(
                    "get_record",
                    {"collection": "brand_identities", "record_id": brand_refs[0]},
                )
                return parse_mcp_result(result)
            except Exception as e:
                logger.warning(f"Failed to fetch brand identity: {e}")
                return {}, str(e)
        return {}, None

    async def get_customer_profile():
        worksheet = context.get("worksheet", {})
        customer_refs = worksheet.get("customerRefs", [])
        if customer_refs and len(customer_refs) > 0:
            try:
                result = await execute_mcp_tool(
                    "get_record",
                    {"collection": "customer_personas", "record_id": customer_refs[0]},
                )
                return parse_mcp_result(result)
            except Exception as e:
                logger.warning(f"Failed to fetch customer profile: {e}")
                return {}, str(e)
        return {}, None

    # Phase 2: Fetch Brand Identity and Customer Profile concurrently
    brand_result, customer_result = await asyncio.gather(
        get_brand(),
        get_customer_profile()
    )

    brand, err_brand = brand_result
    context["brandIdentity"] = brand or {}
    if err_brand:
        errors["brandIdentity"] = err_brand

    profile, err_profile = customer_result
    context["customerProfile"] = profile or {}
    if err_profile:
        errors["customerProfile"] = err_profile

    return context, errors
