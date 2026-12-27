import asyncio
import json
import sys
import threading
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from utilities.utilities import log

SERVER_FILES = {
    "utility": Path(__file__).parent / "mcp_servers" / "utility_server.py",
    "weather": Path(__file__).parent / "mcp_servers" / "weather_server.py",
    "web": Path(__file__).parent / "mcp_servers" / "web_search.py",
    "calculation": (
        Path(__file__).parent / "mcp_servers" / "calculation_server.py"
    ),
}

TOOLS = []        # the MCP tools, in the format our model reads
NAMES = set()     # the names of those tools, for the router

# Global variables
_loop   = None
_thread = None
_clients = {}
_tool_clients = {}


# Hand a job to the helper thread, and wait here for the answer
def _run(coroutine):
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()


# Pull the plain text out of a tool result
def _result_to_text(result):
    parts = []
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
    return "\n".join(parts).strip()


# Turn an MCP tool into the format our model expects
def _to_openai_tool(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        },
    }


async def _connect(server_file):
    transport = StdioTransport(
        command=sys.executable,
        args=[str(server_file.resolve())],
        keep_alive=False,
    )
    client = Client(transport)
    await client.__aenter__()
    return client


# Start the helper thread, connect to each server, and discover its tools
def start():
    global _loop, _thread

    if _loop is not None:
        raise RuntimeError("MCP clients are already running; call stop() first.")

    TOOLS.clear()
    NAMES.clear()
    _clients.clear()
    _tool_clients.clear()
    _loop = asyncio.new_event_loop()
    _thread = threading.Thread(target=_loop.run_forever, daemon=True)
    _thread.start()

    try:
        for server_name, server_file in SERVER_FILES.items():
            client = _run(_connect(server_file))
            _clients[server_name] = client

            for tool in _run(client.list_tools()):
                if tool.name in _tool_clients:
                    raise ValueError(
                        f"Multiple MCP servers expose the tool name "
                        f"'{tool.name}'. Rename tools to keep names unique."
                    )

                TOOLS.append(_to_openai_tool(tool))
                NAMES.add(tool.name)
                _tool_clients[tool.name] = client
    except Exception:
        stop()
        raise


# Run one tool on the server, the same job tools.run_tool does for local tools
def run_tool(tool_call):
    func_name = tool_call.function.name

    try:
        arguments = json.loads(tool_call.function.arguments or "{}")
        log(f"🔌 {func_name}({arguments})  [via MCP]")
        client = _tool_clients.get(func_name)
        if client is None:
            raise ValueError(f"No connected MCP server provides '{func_name}'.")
        result = _run(client.call_tool(func_name, arguments))
        text = _result_to_text(result)
        if result.is_error:
            text = f"Error while running {func_name} : {text}"
    except Exception as e:
        text = f"Error while running {func_name} : {e}"

    log(f"   ↳ {text}")
    return text


# Close the connection, so the server stops
def stop():
    global _loop, _thread

    if _loop is None:
        return

    async def close_clients():
        for name, client in reversed(list(_clients.items())):
            try:
                await client.__aexit__(None, None, None)
            except Exception as error:
                log(f"Could not close MCP server '{name}' cleanly: {error}")

    try:
        _run(close_clients())
    finally:
        _loop.call_soon_threadsafe(_loop.stop)
        if _thread is not None:
            _thread.join()
        _loop.close()
        _loop = None
        _thread = None
        _clients.clear()
        _tool_clients.clear()
        TOOLS.clear()
        NAMES.clear()