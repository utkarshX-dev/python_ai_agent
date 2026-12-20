
import os
from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv

from tools import TOOLS, run_tools
from utilities.utilities import log
from prompts.system_prompt import SYSTEM_PROMPT

load_dotenv()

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

        if userInput.lower() in ["exit", "quit", "bye"]:
            break

        messages.append({
            "role": "user",
            "content": userInput
        })

        for step in range(MAX_STEPS):

            try:

                stream = client.chat.completions.create(
                    model=os.getenv("OPENAI_MODEL"),
                    messages=messages,
                    tools=TOOLS,
                    extra_body={"think": False},
                    stream=True
                )

                full_response = ""
                calls = {}

                # Process streaming chunks
                for chunk in stream:

                    if not chunk.choices:
                        continue

                    delta = chunk.choices[0].delta

                    # 1. Stream content
                    if delta.content:
                        print(delta.content, end="", flush=True)
                        full_response += delta.content

                    # 2. Accumulate tool calls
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

                # Preserve already received text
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

            tool_calls = [
                calls[i] for i in sorted(calls)
            ]

            # Case 1: Final response
            if not tool_calls:

                messages.append({
                    "role": "assistant",
                    "content": full_response
                })

                log("Final response generated.")
                break

            # Case 2: Tool execution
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
                f"Step {step + 1}: Model requested "
                f"{len(tool_calls)} tool calls."
            )

            try:
                tool_results = run_tools(tool_calls)

                for result in tool_results:
                    messages.append(result)
                    log(f"Tool result: {result['content']}")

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
