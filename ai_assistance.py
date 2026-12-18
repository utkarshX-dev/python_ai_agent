import os

from openai import OpenAI
from dotenv import load_dotenv

from tools import TOOLS, run_tools
from utilities.utilities import log
from prompts.system_prompt import SYSTEM_PROMPT
    
load_dotenv()
MAX_STEPS = int(os.getenv("MAX_STEPS", "5"))


client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY")
)

messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


while True:

    userInput = input("Enter your message (or type 'exit' to quit): ")

    if userInput.lower() == "exit":
        break

    messages.append({
        "role": "user",
        "content": userInput
    })

    for step in range(MAX_STEPS):

        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL"),
            messages=messages,
            tools=TOOLS,
        )

        msg = response.choices[0].message

        # Case 1: Final response
        if not msg.tool_calls:

            messages.append(msg.model_dump(exclude_none=True))

            print("Assistant:", msg.content)
            log("Final response generated.")
            break

        # Case 2: Tool execution
        messages.append(msg.model_dump(exclude_none=True))

        log(f"Step {step + 1}: model requested {len(msg.tool_calls)} tool calls.")

        tool_results = run_tools(msg.tool_calls)

        for result in tool_results:
            messages.append(result)
            log(f"Tool result: {result['content']}")

    else:

        fallback = (
            "I'm sorry, but I couldn't provide a final response "
            "within the maximum number of steps."
        )

        print("Assistant:", fallback)

        messages.append({
            "role": "assistant",
            "content": fallback
        })
