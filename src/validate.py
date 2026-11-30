import math
from typing import Any, Dict, List


_REQUIRED_FIELDS = (
    "location",
    "latitude",
    "longitude",
    "timezone",
    "observation_time",
    "temperature_c",
    "humidity_pct",
    "precipitation_mm",
    "wind_speed_kmh",
)


def validate_weather_data(weather_data: Dict[str, Any]) -> List[str]:
    """Return validation errors for transformed weather data."""
    errors = []

    for field in _REQUIRED_FIELDS:
        if field not in weather_data:
            errors.append(f"Missing required field: {field}.")
        elif weather_data[field] is None:
            errors.append(f"Required field must not be None: {field}.")

    temperature = weather_data.get("temperature_c")
    if temperature is not None:
        if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
            errors.append("temperature_c must be a finite number.")
        elif not math.isfinite(temperature):
            errors.append("temperature_c must be finite.")

    range_rules = {
        "latitude": (-90, 90),
        "longitude": (-180, 180),
        "humidity_pct": (0, 100),
    }
    for field, (minimum, maximum) in range_rules.items():
        if field not in weather_data or weather_data[field] is None:
            continue

        value = weather_data[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(
                f"{field} must be a number between {minimum} and {maximum}."
            )
        elif not math.isfinite(value):
            errors.append(f"{field} must be finite.")
        elif not minimum <= value <= maximum:
            errors.append(f"{field} must be between {minimum} and {maximum}.")

    for field in ("precipitation_mm", "wind_speed_kmh"):
        if field not in weather_data or weather_data[field] is None:
            continue

        value = weather_data[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{field} must be a non-negative number.")
        elif not math.isfinite(value):
            errors.append(f"{field} must be finite.")
        elif value < 0:
            errors.append(f"{field} must not be negative.")

    return errors
