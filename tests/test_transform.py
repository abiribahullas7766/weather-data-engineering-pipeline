import pytest

from src.transform import transform_weather_data


SAMPLE_RAW_RESPONSE = {
    "latitude": 24.007029,
    "longitude": 89.23648,
    "timezone": "GMT",
    "timezone_abbreviation": "GMT",
    "current_units": {
        "time": "iso8601",
        "interval": "seconds",
        "temperature_2m": "\u00b0C",
        "relative_humidity_2m": "%",
        "precipitation": "mm",
        "wind_speed_10m": "km/h",
    },
    "current": {
        "time": "2026-11-30T08:45",
        "interval": 900,
        "temperature_2m": 27.7,
        "relative_humidity_2m": 51,
        "precipitation": 0.0,
        "wind_speed_10m": 6.9,
    },
}


def test_transform_weather_data_returns_expected_flat_dictionary():
    transformed = transform_weather_data(SAMPLE_RAW_RESPONSE)

    assert transformed == {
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


def test_transform_weather_data_raises_key_error_when_current_is_missing():
    raw_data = dict(SAMPLE_RAW_RESPONSE)
    raw_data.pop("current")

    with pytest.raises(KeyError):
        transform_weather_data(raw_data)


@pytest.mark.parametrize(
    ("section", "field"),
    [
        (None, "latitude"),
        (None, "longitude"),
        (None, "timezone"),
        ("current", "time"),
        ("current", "temperature_2m"),
        ("current", "relative_humidity_2m"),
        ("current", "precipitation"),
        ("current", "wind_speed_10m"),
    ],
)
def test_transform_weather_data_raises_key_error_for_missing_required_fields(
    section, field
):
    raw_data = dict(SAMPLE_RAW_RESPONSE)
    raw_data["current"] = dict(SAMPLE_RAW_RESPONSE["current"])

    if section is None:
        raw_data.pop(field)
    else:
        raw_data[section].pop(field)

    with pytest.raises(KeyError):
        transform_weather_data(raw_data)
