import sys
from unittest.mock import MagicMock, patch

class AsyncMagicMock(MagicMock):
    async def __call__(self, *args, **kwargs):
        return super(AsyncMagicMock, self).__call__(*args, **kwargs)

# Mock everything before importing
sys.modules['mcp'] = MagicMock()
sys.modules['mcp.client'] = MagicMock()
sys.modules['mcp.client.stdio'] = MagicMock()
sys.modules['mcp.client.sse'] = MagicMock()
sys.modules['langchain_core'] = MagicMock()
sys.modules['langchain_core.messages'] = MagicMock()
sys.modules['langchain_core.tools'] = MagicMock()
sys.modules['app.core.llm_factory'] = MagicMock()

import asyncio
import unittest

# Provide mock implementations
async def mock_get_llm_from_config(*args, **kwargs):
    mock_llm = MagicMock()

    async def mock_astream(*args, **kwargs):
        class MockChunk:
            content = "chunk"
        yield MockChunk()

    mock_llm.astream = mock_astream
    return mock_llm

import app.services.worksheet

app.services.worksheet.get_llm_from_config = mock_get_llm_from_config
app.services.worksheet.WORKSHEET_PROMPT = MagicMock()
app.services.worksheet.WORKSHEET_PROMPT.format.return_value = "Mocked Prompt"
app.services.worksheet.get_text_content = lambda x: x

class TestWorksheetGenerator(unittest.IsolatedAsyncioTestCase):
    @patch('app.services.worksheet.execute_mcp_tool')
    async def test_worksheet_event_generator_parallel_fetching(self, mock_execute_mcp):
        # Setup mock MCP responses
        mock_brand_response = MagicMock()
        mock_brand_response.content = [MagicMock(text='{"name": "Brand X"}')]

        mock_customer_response = MagicMock()
        mock_customer_response.content = [MagicMock(text='{"name": "Customer Y"}')]

        async def side_effect(tool_name, args):
            if args.get("collection") == "brand_identities":
                # simulate network delay to verify parallel execution works
                await asyncio.sleep(0.1)
                return mock_brand_response
            elif args.get("collection") == "customer_personas":
                await asyncio.sleep(0.1)
                return mock_customer_response
            return None

        mock_execute_mcp.side_effect = side_effect

        from app.services.worksheet import worksheet_event_generator

        brand_ids = ["brand1", "brand2", "brand3"]
        customer_ids = ["cust1", "cust2"]

        start_time = asyncio.get_event_loop().time()

        events = []
        async for event in worksheet_event_generator(brand_ids, customer_ids):
            events.append(event)

        end_time = asyncio.get_event_loop().time()
        elapsed = end_time - start_time

        print(f"Elapsed time for generation: {elapsed}s")
        # Sequential execution would take: 3 brands * 0.1s + 2 customers * 0.1s = 0.5s + overhead
        # Parallel execution should take approx: max(0.1, 0.1, 0.1) + max(0.1, 0.1) = 0.2s + overhead
        self.assertLess(elapsed, 0.4, "Parallel execution seems to be taking too long, possibly still sequential")

        self.assertEqual(mock_execute_mcp.call_count, 5)

        # Print events for debugging
        print(events)

        # Check events
        event_statuses = []
        for e in events:
            if '"status": ' in e:
                import json
                try:
                    # e looks like "data: {...}\n\n"
                    data_str = e.split('data: ')[1].strip()
                    parsed = json.loads(data_str)
                    event_statuses.append(parsed.get('status'))
                except Exception:
                    pass

        self.assertIn("fetching_brands", event_statuses)
        self.assertIn("fetching_customers", event_statuses)
        self.assertIn("thinking", event_statuses)

        print("All tests passed.")

if __name__ == "__main__":
    unittest.main()
