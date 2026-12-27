
import atexit
import os
import json
from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv

import mcp_client as mcp_tools
from tools import TOOLS as LOCAL_TOOLS, run_tools
from utilities.utilities import log
from prompts.system_prompt import SYSTEM_PROMPT


load_dotenv()

mcp_tools.start()
atexit.register(mcp_tools.stop)

MCP_TOOL_NAMES = mcp_tools.NAMES
AVAILABLE_TOOLS = mcp_tools.TOOLS + LOCAL_TOOLS

MAX_STEPS = int(os.getenv("MAX_STEPS", "5"))

client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)


messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


while True:

    try:

        userInput = input(
            "\n👦 Enter your message (or type 'exit' to quit): "
        )

        if userInput.lower().strip() in ["exit", "quit", "bye"]:
            break

        messages.append({
            "role": "user",
            "content": userInput
        })

        for step in range(MAX_STEPS):

            full_response = ""
            calls = {}

            try:

                stream = client.chat.completions.create(
                    model=os.getenv("OPENAI_MODEL"),
                    messages=messages,
                    tools=AVAILABLE_TOOLS,
                    extra_body={"think": False},
                    stream=True
                )

                # Process streaming response
                for chunk in stream:

                    if not chunk.choices:
                        continue

                    delta = chunk.choices[0].delta

                    # Stream assistant text
                    if delta.content:
                        print(delta.content, end="", flush=True)
                        full_response += delta.content

                    # Accumulate tool calls
                    for tc in (delta.tool_calls or []):

                        obj = calls.setdefault(
                            tc.index,
                            SimpleNamespace(
                                id=None,
                                type="function",
                                function=SimpleNamespace(
                                    name="",
                                    arguments=""
                                )
                            )
                        )

                        if tc.id:
                            obj.id = tc.id

                        if tc.type:
                            obj.type = tc.type

                        if tc.function and tc.function.name:
                            obj.function.name += tc.function.name

                        if tc.function and tc.function.arguments:
                            obj.function.arguments += tc.function.arguments

                print()

            except KeyboardInterrupt:

                print("\n\n🛑 Stopped by you.")

                if full_response:
                    messages.append({
                        "role": "assistant",
                        "content": full_response
                    })

                break

            except Exception as e:

                print(f"\n\n❌ API Error: {e}")

                if full_response:
                    messages.append({
                        "role": "assistant",
                        "content": full_response
                    })

                break

            # Collect completed tool calls
            tool_calls = [
                calls[i] for i in sorted(calls)
            ]

            # CASE 1: Final response
            if not tool_calls:

                messages.append({
                    "role": "assistant",
                    "content": full_response
                })

                log("Final response generated.")
                break

            # CASE 2: Tool execution
            messages.append({
                "role": "assistant",
                "content": full_response or None,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in tool_calls
                ]
            })

            log(
                f"Step {step + 1}: Executing "
                f"{len(tool_calls)} tool(s)."
            )

            try:

                tool_results = []
                for tool_call in tool_calls:
                    if tool_call.function.name in MCP_TOOL_NAMES:
                        tool_results.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": mcp_tools.run_tool(tool_call),
                        })
                    else:
                        tool_results.extend(run_tools([tool_call]))

                # Append tool results to conversation
                for result in tool_results:
                    messages.append(result)

            except Exception as e:

                print(f"\n❌ Tool execution error: {e}")
                break

        else:

            fallback = (
                "I'm sorry, but I couldn't provide a final response "
                "within the maximum number of steps."
            )

            print("\n🤖 Assistant:", fallback)

            messages.append({
                "role": "assistant",
                "content": fallback
            })

    except KeyboardInterrupt:

        print("\n\n🛑 Stopped by you.")
        continue


print("\n👋 Goodbye!")
