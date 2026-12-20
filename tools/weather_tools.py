import requests


def get_city():
    return "Delhi"


def get_weather(city: str):
    try:
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

        geo_response = requests.get(
            geo_url,
            params={"name": city, "count": 1},
            timeout=15
        )

        geo_response.raise_for_status()

        geo = geo_response.json()

        if not geo.get("results"):
            return {"error": f"City '{city}' not found."}

        location = geo["results"][0]

        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "wind_speed_10m"
                )
            },
            timeout=15
        )

        weather_response.raise_for_status()

        data = weather_response.json()

        current = data.get("current")

        if not current:
            return {"error": "Weather data unavailable."}

        return {
            "city": city,
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"]
        }

    except Exception as e:
        return {"error": f"Weather request failed: {str(e)}"}
