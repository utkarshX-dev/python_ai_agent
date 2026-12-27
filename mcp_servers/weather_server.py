import requests
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")


@mcp.tool()
def get_weather(city: str) -> dict:
    """Get current temperature, humidity, and wind speed for a city.

    Args:
        city: Name of the city to look up.
    """
    try:
        geo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=15,
        )
        geo_response.raise_for_status()
        geo = geo_response.json()

        if not geo.get("results"):
            return {"error": f"City '{city}' not found."}

        location = geo["results"][0]
        weather_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "wind_speed_10m"
                ),
            },
            timeout=15,
        )
        weather_response.raise_for_status()
        current = weather_response.json().get("current")

        if not current:
            return {"error": "Weather data unavailable."}

        return {
            "city": city,
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
        }
    except Exception as error:
        return {"error": f"Weather request failed: {error}"}


if __name__ == "__main__":
    mcp.run(show_banner=False)