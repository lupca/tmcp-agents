import asyncio
import unittest
from unittest.mock import patch, MagicMock

# Mock sys.modules for missing dependencies
import sys

# Mock out EVERYTHING external to avoid trying to load things like langchain_core.tools
class MagicMockWithAsync(MagicMock):
    async def __call__(self, *args, **kwargs):
        return super().__call__(*args, **kwargs)

sys.modules['fastapi'] = MagicMock()
sys.modules['fastapi.testclient'] = MagicMock()
sys.modules['dotenv'] = MagicMock()
sys.modules['langchain_core'] = MagicMock()
sys.modules['langchain_core.messages'] = MagicMock()
sys.modules['langchain_core.tools'] = MagicMock()

def mock_tool(*args, **kwargs):
    def decorator(f):
        return f
    if len(args) == 1 and callable(args[0]):
        return args[0]
    return decorator
sys.modules['langchain_core.tools'].tool = mock_tool

sys.modules['mcp'] = MagicMock()
sys.modules['mcp.client'] = MagicMock()
sys.modules['mcp.client.stdio'] = MagicMock()
sys.modules['mcp.client.sse'] = MagicMock()
sys.modules['pydantic'] = MagicMock()

# Needed for our mock testing
import json

class MockResult:
    def __init__(self, data):
        class MockContent:
            def __init__(self, text):
                self.text = text
        self.content = [MockContent(json.dumps(data))]

async def mock_execute_mcp_tool(tool_name, args):
    if args.get('collection') == 'brand_identities':
        if args.get('record_id') == 'b1':
            return MockResult({"id": "b1", "name": "Brand 1"})
        elif args.get('record_id') == 'b2':
            return MockResult({"id": "b2", "name": "Brand 2"})
        else:
            raise Exception("Brand not found")

    if args.get('collection') == 'customer_personas':
        if args.get('record_id') == 'c1':
            return MockResult({"id": "c1", "name": "Customer 1"})
        elif args.get('record_id') == 'c2':
            return MockResult({"id": "c2", "name": "Customer 2"})
        else:
            raise Exception("Customer not found")

    return MockResult({})

class TestWorksheetGenerator(unittest.IsolatedAsyncioTestCase):
    async def test_worksheet_event_generator(self):
        # Import inside the test to allow sys.modules mocking to take effect
        import app.services.worksheet

        with patch('app.services.worksheet.execute_mcp_tool', side_effect=mock_execute_mcp_tool) as mock_mcp_tool, \
             patch('app.services.worksheet.get_llm_from_config') as mock_get_llm, \
             patch('app.tools.mcp_bridge.auth_token_var') as mock_auth_token:

            from app.services.worksheet import worksheet_event_generator

            # Mock LLM
            mock_llm = MagicMock()
            async def mock_astream(*args, **kwargs):
                class MockChunk:
                    def __init__(self, content):
                        self.content = content
                yield MockChunk("test worksheet content")
            mock_llm.astream = mock_astream
            mock_get_llm.return_value = mock_llm

            brand_ids = ["b1", "b2", "invalid_b"]
            customer_ids = ["c1", "c2", "invalid_c"]

            events = []
            async for event in worksheet_event_generator(brand_ids, customer_ids):
                events.append(event)

            # Verify status events
            status_events = [json.loads(e.split("data: ")[1])['status'] for e in events if 'status' in e]
            self.assertIn("fetching_brands", status_events)
            self.assertIn("fetching_customers", status_events)
            self.assertIn("thinking", status_events)

            # Verify we got done event
            done_events = [json.loads(e.split("data: ")[1]) for e in events if 'worksheet' in e]
            self.assertTrue(len(done_events) > 0)

            # Verify MCP tool was called for valid and invalid records
            calls = mock_mcp_tool.call_args_list
            brand_calls = [c for c in calls if c[0][1].get('collection') == 'brand_identities']
            customer_calls = [c for c in calls if c[0][1].get('collection') == 'customer_personas']

            self.assertEqual(len(brand_calls), 3)
            self.assertEqual(len(customer_calls), 3)

if __name__ == '__main__':
    unittest.main()
