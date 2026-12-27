import asyncio
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

from fastmcp import Client


SERVER_PATHS = {
    "utility": Path(__file__).with_name("utility_server.py"),
    "weather": Path(__file__).with_name("weather_server.py"),
    "knowledge_base": (
        Path(__file__).resolve().parent / "knowledgebase" / "server.py"
    ),
    "web": Path(__file__).with_name("web_search.py"),
    "calculation": Path(__file__).with_name("calculation_server.py"),
}


class MCPToolsClient:
    """Connect to the utility, weather, knowledge-base, and web servers."""

    def __init__(self) -> None:
        self._exit_stack = AsyncExitStack()
        self._clients: dict[str, Client] = {}
        self._tool_routes: dict[
            str, tuple[str, str, dict[str, Any], str]
        ] = {}

    async def __aenter__(self) -> "MCPToolsClient":
        try:
            for server_name, server_path in SERVER_PATHS.items():
                client = await self._exit_stack.enter_async_context(
                    Client(server_path.resolve())
                )
                self._clients[server_name] = client

                for tool in await client.list_tools():
                    exposed_name = f"{server_name}__{tool.name}"
                    self._tool_routes[exposed_name] = (
                        server_name,
                        tool.name,
                        tool.input_schema,
                        tool.description or tool.name,
                    )
        except BaseException:
            await self._exit_stack.aclose()
            raise

        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self._exit_stack.__aexit__(exc_type, exc_value, traceback)

    def list_tools(self) -> list[dict[str, Any]]:
        """Return the connected MCP tools as OpenAI chat-completion tools."""
        return [
            {
                "type": "function",
                "function": {
                    "name": exposed_name,
                    "description": description,
                    "parameters": input_schema,
                },
            }
            for exposed_name, (_, _, input_schema, description)
            in self._tool_routes.items()
        ]

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any] | None = None,
    ) -> Any:
        """Call a discovered tool by its server-qualified name."""
        route = self._tool_routes.get(name)
        if route is None:
            raise ValueError(f"Unknown MCP tool: {name}")

        server_name, tool_name, _, _ = route
        result = await self._clients[server_name].call_tool(
            tool_name,
            arguments or {},
        )

        if result.is_error:
            message = "\n".join(
                item.text
                for item in result.content
                if getattr(item, "text", None)
            )
            raise RuntimeError(message or f"MCP tool '{name}' failed.")

        if result.structured_content is not None:
            return result.structured_content

        return "\n".join(
            item.text
            for item in result.content
            if getattr(item, "text", None)
        )


async def main() -> None:
    async with MCPToolsClient() as client:
        for tool in client.list_tools():
            function = tool["function"]
            print(f"{function['name']}: {function['description']}")

        current_time = await client.call_tool("utility__get_current_time")
        print(f"\nCurrent time: {current_time}")


if __name__ == "__main__":
    asyncio.run(main())
