import json

from .registry import FUNCTION_NAME_TO_FUNCTION_MAPPING


def run_tool(tool_call):
    function_name = tool_call.function.name

    try:
        function_arguments = json.loads(tool_call.function.arguments)
        function = FUNCTION_NAME_TO_FUNCTION_MAPPING.get(function_name)

        if function is None:
            raise ValueError(f"Unknown function: {function_name}")

        result = function(**function_arguments)

    except Exception as e:
        result = {"error": f"Tool execution error: {str(e)}"}

    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": json.dumps(result)
    }


def run_tools(tool_calls):
    return [run_tool(tool_call) for tool_call in tool_calls]
