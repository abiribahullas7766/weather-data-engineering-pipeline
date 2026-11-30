from unittest.mock import Mock, patch

import pytest
import requests

from src.weather_api import API_URL, fetch_weather


def test_fetch_weather_returns_json_and_sends_expected_request():
    response = Mock()
    expected_data = {
        "current": {
            "temperature_2m": 27.7,
            "relative_humidity_2m": 51,
            "precipitation": 0.0,
            "wind_speed_10m": 6.9,
        }
    }
    response.json.return_value = expected_data

    with patch(
        "src.weather_api.requests.get",
        return_value=response,
    ) as get_mock:
        result = fetch_weather(latitude=23.9985, longitude=89.2335)

    assert result == expected_data
    get_mock.assert_called_once_with(
        API_URL,
        params={
            "latitude": 23.9985,
            "longitude": 89.2335,
            "current": (
                "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
            ),
        },
        timeout=30,
    )
    response.raise_for_status.assert_called_once_with()
    response.json.assert_called_once_with()


def test_fetch_weather_propagates_http_errors():
    response = Mock()
    response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "simulated HTTP error"
    )

    with patch("src.weather_api.requests.get", return_value=response):
        with pytest.raises(requests.exceptions.HTTPError):
            fetch_weather(latitude=23.9985, longitude=89.2335)

    response.json.assert_not_called()
