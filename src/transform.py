from typing import Any, Dict


def transform_weather_data(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten the current-weather fields from a raw Open-Meteo response.

    Missing required keys raise KeyError rather than receiving default values.
    """
    current = raw_data["current"]

    return {
        "location": "Pabna",
        "latitude": raw_data["latitude"],
        "longitude": raw_data["longitude"],
        "timezone": raw_data["timezone"],
        "observation_time": current["time"],
        "temperature_c": current["temperature_2m"],
        "humidity_pct": current["relative_humidity_2m"],
        "precipitation_mm": current["precipitation"],
        "wind_speed_kmh": current["wind_speed_10m"],
    }
