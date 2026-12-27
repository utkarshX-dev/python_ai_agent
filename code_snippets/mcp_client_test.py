from fastmcp import Client
import asyncio
from pathlib import Path

server_file = "mcp_servers/utility_server.py"

def result_to_response(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "\n".join(parts).strip()

async def main():

    async with Client(Path(server_file)) as client:

        tools = await client.list_tools()

        print(f"Available server has {len(tools)} tools")

        for tool in tools:
            print(f"\nTool: {tool.name}")
            print(f"Description: {tool.description}")
            print(f"Parameters: {tool.input_schema}")

            result = await client.call_tool(tool.name, {})
            result = result_to_response(result)
            print(f"Result: {result}")

asyncio.run(main())