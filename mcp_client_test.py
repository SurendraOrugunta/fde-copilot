import asyncio
from mcp import Client
from mcp_server import mcp          # import YOUR server object from mcp_server.py

async def main():
    async with Client(mcp) as client:
        tools = await client.list_tools()                 # "What tools do you have?"
        for tool in tools.tools:
            print("Tool:", tool.name)
            print("  Description:", tool.description)
            print("  Input schema:", tool.input_schema)

        result = await client.call_tool("get_ticket_details", {"ticket_id": "T-102"})
        print("Result:", result.content[0].text)
        result = await client.call_tool("search_help_docs", {"query": "reset password"})
        print("Result:", result.content[0].text)

asyncio.run(main())