import asyncio
import json
import logging
from unittest.mock import patch, MagicMock

from app.services.worksheet import worksheet_event_generator

logging.basicConfig(level=logging.DEBUG)

async def test_worksheet_generator():
    mock_llm = MagicMock()
    mock_chunk = MagicMock()
    mock_chunk.content = "Test content"

    async def mock_astream(*args, **kwargs):
        yield mock_chunk

    mock_llm.astream = mock_astream

    async def mock_execute_mcp_tool(tool_name, args):
        print(f"Called {tool_name} with args {args}")
        mock_result = MagicMock()

        if tool_name == "list_records":
            collection = args.get("collection")
            if collection == "brand_identities":
                mock_result.content = [MagicMock(text=json.dumps({"items": [{"id": "b1", "name": "Brand 1"}, {"id": "b2", "name": "Brand 2"}]}))]
            elif collection == "customer_personas":
                mock_result.content = [MagicMock(text=json.dumps({"items": [{"id": "c1", "name": "Customer 1"}, {"id": "c2", "name": "Customer 2"}]}))]
            else:
                mock_result.content = [MagicMock(text=json.dumps({"items": []}))]
        return mock_result

    with patch("app.services.worksheet.execute_mcp_tool", side_effect=mock_execute_mcp_tool), \
         patch("app.services.worksheet.get_llm_from_config", return_value=mock_llm):

         gen = worksheet_event_generator(
             brand_ids=["b1", "b2"],
             customer_ids=["c1", "c2"],
             language="English",
             auth_token="test_token",
             workspace_id="test_workspace"
         )

         events = []
         async for event in gen:
             events.append(event)

         print("Generated events:")
         for e in events:
             print(e)

         assert any("fetching_brands" in e for e in events)
         assert any("fetching_customers" in e for e in events)
         assert any("Test content" in e for e in events)
         print("Test passed!")

if __name__ == "__main__":
    asyncio.run(test_worksheet_generator())
