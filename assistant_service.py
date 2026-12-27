import os
from types import SimpleNamespace

from dotenv import load_dotenv
from openai import OpenAI

import mcp_client as mcp_tools
from prompts.system_prompt import SYSTEM_PROMPT
from tools import TOOLS as LOCAL_TOOLS, run_tools
from utilities.utilities import log


load_dotenv()

MAX_STEPS = int(os.getenv("MAX_STEPS", "5"))
BASE_URL = os.getenv("OPENAI_BASE_URL")
MODEL = os.getenv("OPENAI_MODEL")
if not BASE_URL:
    raise RuntimeError(
        "OPENAI_BASE_URL is required; set it to your local model endpoint."
    )
if not MODEL:
    raise RuntimeError("OPENAI_MODEL is required; set it to your local model.")

client = OpenAI(
    base_url=BASE_URL,
    api_key=os.getenv("OPENAI_API_KEY") or "local",
)


def start_tools():
    if not mcp_tools.NAMES:
        mcp_tools.start()


def stop_tools():
    mcp_tools.stop()


def generate_response(history, user_input):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {"role": "user", "content": user_input},
    ]

    for step in range(MAX_STEPS):
        response_text = ""
        calls = {}

        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=mcp_tools.TOOLS + LOCAL_TOOLS,
            extra_body={"think": False},
            stream=True,
        )

        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta
            if delta.content:
                response_text += delta.content

            for tool_call in delta.tool_calls or []:
                call = calls.setdefault(
                    tool_call.index,
                    SimpleNamespace(
                        id=None,
                        type="function",
                        function=SimpleNamespace(name="", arguments=""),
                    ),
                )
                if tool_call.id:
                    call.id = tool_call.id
                if tool_call.type:
                    call.type = tool_call.type
                if tool_call.function and tool_call.function.name:
                    call.function.name += tool_call.function.name
                if tool_call.function and tool_call.function.arguments:
                    call.function.arguments += tool_call.function.arguments

        tool_calls = [calls[index] for index in sorted(calls)]
        if not tool_calls:
            if not response_text:
                raise RuntimeError("The model returned an empty response.")
            log("Final response generated.")
            return response_text

        if any(not call.id or not call.function.name for call in tool_calls):
            raise RuntimeError("The model returned an incomplete tool call.")

        messages.append({
            "role": "assistant",
            "content": response_text or None,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": call.type,
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments,
                    },
                }
                for call in tool_calls
            ],
        })

        log(f"Step {step + 1}: Executing {len(tool_calls)} tool(s).")
        tool_results = []
        for call in tool_calls:
            if call.function.name in mcp_tools.NAMES:
                tool_results.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": mcp_tools.run_tool(call),
                })
            else:
                tool_results.extend(run_tools([call]))
        messages.extend(tool_results)

    return (
        "I'm sorry, but I couldn't provide a final response "
        "within the maximum number of steps."
    )
