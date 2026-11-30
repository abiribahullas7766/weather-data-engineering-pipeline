from typing import Any, Dict

import requests


API_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch current weather data for the provided coordinates.

    Request and HTTP errors are allowed to propagate to the caller.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
    }

    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()
