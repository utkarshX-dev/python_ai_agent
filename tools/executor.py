
import json

from .registry import FUNCTION_NAME_TO_FUNCTION_MAPPING


def run_tool(tool_call):
    """Execute a single tool call."""

    function_name = tool_call.function.name

    try:
        function_arguments = json.loads(
            tool_call.function.arguments
        )

        function = FUNCTION_NAME_TO_FUNCTION_MAPPING.get(
            function_name
        )

        if function is None:
            raise ValueError(f"Unknown function: {function_name}")

        result = function(**function_arguments)

        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result, default=str),
            "success": True
        }

    except Exception as e:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps({
                "error": f"Tool execution error: {str(e)}"
            }),
            "success": False
        }


def run_tools(tool_calls):
    """Execute multiple tool calls with minimal logging."""

    results = []

    for tool_call in tool_calls:

        function_name = tool_call.function.name

        print(f"\n    -> Tool: {function_name}")

        result = run_tool(tool_call)

        if result["success"]:
            print("    -> Status: Completed")
        else:
            print("    -> Status: Failed")

        # Remove internal flag before sending to LLM
        result.pop("success")

        results.append(result)

    return results
