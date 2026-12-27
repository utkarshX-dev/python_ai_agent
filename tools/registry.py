from .time_tools import get_current_time
from .weather_tools import get_city, get_weather
from .web_tools import web_fetch, web_search
from .search_knowledge_base import search_knowledge_base 

# commented out the tools that are already available in mcp server

TOOLS = [
    # {
    #     "type": "function", 
    #     "function": {
    #         "name": "get_current_time",
    #         "description": "Get the current date and time.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {},
    #             "required": []
    #         }
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "get_weather",
    #         "description": "Get current weather information for a city.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "city": {
    #                     "type": "string",
    #                     "description": "Name of the city."
    #                 }
    #             },
    #             "required": ["city"]
    #         }
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "get_city",
    #         "description": "Get the configured default city.",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {},
    #             "required": []
    #         }
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "web_search",
    #         "description": (
    #             "Search the internet for current information, "
    #             "recent events, news, and research."
    #         ),
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "query": {
    #                     "type": "string",
    #                     "description": "Search query."
    #                 },
    #                 "max_results": {
    #                     "type": "integer",
    #                     "description": "Maximum number of results.",
    #                     "default": 5
    #                 }
    #             },
    #             "required": ["query"]
    #         }
    #     }
    # },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "web_fetch",
    #         "description": (
    #             "Fetch and extract readable webpage content. "
    #             "Use after web_search when detailed information "
    #             "from a result is required."
    #         ),
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "url": {
    #                     "type": "string",
    #                     "description": "Absolute webpage URL."
    #                 }
    #             },
    #             "required": ["url"]
    #         }
    #     }
    # },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": (
            "Search the internal knowledge base of Zorvex Technologies. "
            "The knowledge base contains company-specific documents "
            "covering HR policies, leave policies, medical benefits, "
            "hiring and recruitment, technical documentation, "
            "root cause analysis (RCA), and travel expense reports. "
            "Use this tool whenever the user asks about Zorvex Technologies, "
            "its employees, internal policies, benefits, procedures, "
            "or company-specific information. "
            "Do not use it for general knowledge questions."
        ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": ("A short, self-contained search query. "
                        "Rewrite the user's question to capture "
                        "the relevant company-specific information.")
                    }
                },
                "required": ["query"]
            }
        }
    }           
]


FUNCTION_NAME_TO_FUNCTION_MAPPING = {
    # "get_current_time": get_current_time,
    # "get_weather": get_weather,
    # "get_city": get_city,
    # "web_search": web_search,
    # "web_fetch": web_fetch,
    "search_knowledge_base": search_knowledge_base
}
