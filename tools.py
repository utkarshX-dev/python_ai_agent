
from datetime import datetime
from ddgs import DDGS
import socket
import ipaddress
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def web_fetch(url: str):
    """
    Fetch a webpage and extract its readable text content.
    """

    try:
        # 1. Validate URL
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https"):
            return {"error": "Only HTTP and HTTPS URLs are allowed."}

        if not parsed_url.hostname:
            return {"error": "Invalid URL."}

        # 2. Basic protection against private/internal network access
       

        hostname = parsed_url.hostname

        try:
            ipaddress.ip_address(hostname)
            addresses = [hostname]
        except ValueError:
            addresses = list({
                info[4][0]
                for info in socket.getaddrinfo(hostname, None)
            })

        for address in addresses:
            ip = ipaddress.ip_address(address)

            if not ip.is_global:
                return {"error": "Private or internal URLs are not allowed."}

        # 3. Send HTTP request
        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            allow_redirects=False
        )

        if 300 <= response.status_code < 400:
            return {
                "error": "The webpage redirected. Redirect handling is not enabled."
            }

        response.raise_for_status()

        # 4. Parse HTML
        soup = BeautifulSoup(response.text, "html.parser")

        # 5. Remove unnecessary HTML elements
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "svg"
        ]):
            tag.decompose()

        # 6. Extract readable text
        content = soup.get_text(
            separator=" ",
            strip=True
        )

        # 7. Return structured data
        return {
            "url": url,
            "title": soup.title.string.strip() if soup.title and soup.title.string else None,
            "content": content[:12000]
        }

    except Exception as e:
        return {
            "error": f"Web fetch failed: {str(e)}"
        }


def get_city():
    return "New York"

def web_search(query: str, max_results: int = 5):
    """
    Search the web and return relevant results.
    """

    try:
        results = DDGS().text(
            query,
            max_results=max_results
        )

        formatted_results = []

        for result in results:
            formatted_results.append({
                "title": result.get("title"),
                "url": result.get("href"),
                "snippet": result.get("body")
            })

        return formatted_results

    except Exception as e:
        return {
            "error": f"Web search failed: {str(e)}"
        }

def get_weather(city: str):
    # Get city coordinates
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo = requests.get(
        geo_url,
        params={"name": city, "count": 1}
    ).json()

    location = geo["results"][0]

    # Get weather
    weather_url = "https://api.open-meteo.com/v1/forecast"

    data = requests.get(
        weather_url,
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
        }
    ).json()

    return {
        "city": city,
        "temperature": data["current"]["temperature_2m"],
        "humidity": data["current"]["relative_humidity_2m"],
        "wind_speed": data["current"]["wind_speed_10m"]
    }


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city",
            "description": "Get the name of the city",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
     {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the internet for current information. "
                "Use this tool when the user asks about recent "
                "events, latest information, or information "
                "that requires web access."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        }
    },
    
{
    "type": "function",
    "function": {
        "name": "web_fetch",
        "description": (
            "Fetch and extract readable content from a webpage URL. "
            "Use this after web_search when you need to read or "
            "analyze the actual content of a webpage."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL of the webpage to fetch"
                }
            },
            "required": ["url"]
        }
    }
}

]


FUNCTION_NAME_TO_FUNCTION_MAPPING = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
    "get_city": get_city,
    "web_search": web_search,
    "web_fetch": web_fetch
}



# Execute a single tool call
def run_tool(tool_call):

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

    except Exception as e:
        result = f"Tool execution error: {str(e)}"

    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": json.dumps(result) if isinstance(result, (dict, list)) else str(result)
    }


# Execute multiple tool calls
def run_tools(tool_calls):
    results = []

    for tool_call in tool_calls:
        results.append(run_tool(tool_call))

    return results
