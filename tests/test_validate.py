from math import inf, nan

import pytest

from src.validate import validate_weather_data


VALID_WEATHER_DATA = {
    "location": "Pabna",
    "latitude": 24.007029,
    "longitude": 89.23648,
    "timezone": "GMT",
    "observation_time": "2026-11-30T08:45",
    "temperature_c": 27.7,
    "humidity_pct": 51,
    "precipitation_mm": 0.0,
    "wind_speed_kmh": 6.9,
}


def test_valid_weather_data_returns_no_errors():
    assert validate_weather_data(VALID_WEATHER_DATA.copy()) == []


def test_humidity_above_100_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["humidity_pct"] = 150

    errors = validate_weather_data(weather_data)

    assert "humidity_pct must be between 0 and 100." in errors


@pytest.mark.parametrize("latitude", [-91, 91])
def test_latitude_outside_valid_range_is_rejected(latitude):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["latitude"] = latitude

    errors = validate_weather_data(weather_data)

    assert any("latitude must be between" in error for error in errors)


@pytest.mark.parametrize("longitude", [-181, 181])
def test_longitude_outside_valid_range_is_rejected(longitude):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["longitude"] = longitude

    errors = validate_weather_data(weather_data)

    assert any("longitude must be between" in error for error in errors)


def test_negative_wind_speed_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["wind_speed_kmh"] = -0.1

    errors = validate_weather_data(weather_data)

    assert "wind_speed_kmh must not be negative." in errors


def test_negative_precipitation_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["precipitation_mm"] = -0.1

    errors = validate_weather_data(weather_data)

    assert "precipitation_mm must not be negative." in errors


def test_temperature_none_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["temperature_c"] = None

    errors = validate_weather_data(weather_data)

    assert "Required field must not be None: temperature_c." in errors


def test_nan_temperature_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data["temperature_c"] = nan

    errors = validate_weather_data(weather_data)

    assert "temperature_c must be finite." in errors


def test_missing_timezone_is_rejected():
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data.pop("timezone")

    errors = validate_weather_data(weather_data)

    assert "Missing required field: timezone." in errors


@pytest.mark.parametrize(
    "field",
    [
        "latitude",
        "longitude",
        "temperature_c",
        "humidity_pct",
        "precipitation_mm",
        "wind_speed_kmh",
    ],
)
def test_boolean_values_are_not_accepted_as_numeric(field):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data[field] = True

    errors = validate_weather_data(weather_data)

    assert any(field in error for error in errors)


@pytest.mark.parametrize(
    "field",
    [
        "location",
        "latitude",
        "longitude",
        "observation_time",
        "temperature_c",
        "humidity_pct",
        "precipitation_mm",
        "wind_speed_kmh",
    ],
)
def test_missing_required_fields_are_reported(field):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data.pop(field)

    errors = validate_weather_data(weather_data)

    assert f"Missing required field: {field}." in errors


@pytest.mark.parametrize("field", ["latitude", "longitude", "humidity_pct"])
@pytest.mark.parametrize(
    "value",
    [nan, inf, -inf],
    ids=["nan", "positive-infinity", "negative-infinity"],
)
def test_non_finite_range_values_are_rejected(field, value):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data[field] = value

    errors = validate_weather_data(weather_data)

    assert f"{field} must be finite." in errors


@pytest.mark.parametrize("field", ["precipitation_mm", "wind_speed_kmh"])
@pytest.mark.parametrize(
    "value",
    [nan, inf, -inf],
    ids=["nan", "positive-infinity", "negative-infinity"],
)
def test_non_finite_measurements_are_rejected(field, value):
    weather_data = VALID_WEATHER_DATA.copy()
    weather_data[field] = value

    errors = validate_weather_data(weather_data)

    assert f"{field} must be finite." in errors
