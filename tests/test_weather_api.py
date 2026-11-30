from unittest.mock import Mock, patch

import pytest
import requests

from src.weather_api import API_URL, fetch_weather


def test_fetch_weather_returns_json_and_sends_request_parameters():
    response = Mock()
    expected_data = {"current": {"temperature_2m": 27.7}}
    response.json.return_value = expected_data

    with patch(
        "src.weather_api.requests.get",
        return_value=response,
    ) as get_mock:
        result = fetch_weather(latitude=24.007029, longitude=89.23648)

    assert result == expected_data
    response.raise_for_status.assert_called_once_with()
    response.json.assert_called_once_with()
    get_mock.assert_called_once_with(
        API_URL,
        params={
            "latitude": 24.007029,
            "longitude": 89.23648,
            "current": (
                "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
            ),
        },
        timeout=30,
    )


def test_fetch_weather_propagates_http_errors():
    response = Mock()
    response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "simulated HTTP error"
    )

    with patch("src.weather_api.requests.get", return_value=response):
        with pytest.raises(requests.exceptions.HTTPError):
            fetch_weather(latitude=24.007029, longitude=89.23648)

    response.json.assert_not_called()


def test_fetch_weather_propagates_connection_errors():
    with patch(
        "src.weather_api.requests.get",
        side_effect=requests.exceptions.ConnectionError("simulated connection error"),
    ):
        with pytest.raises(requests.exceptions.ConnectionError):
            fetch_weather(latitude=24.007029, longitude=89.23648)


def test_fetch_weather_propagates_timeout_errors():
    with patch(
        "src.weather_api.requests.get",
        side_effect=requests.exceptions.Timeout("simulated timeout"),
    ):
        with pytest.raises(requests.exceptions.Timeout):
            fetch_weather(latitude=24.007029, longitude=89.23648)


def test_fetch_weather_propagates_invalid_json_errors():
    response = Mock()
    response.json.side_effect = requests.exceptions.JSONDecodeError(
        "invalid JSON", "<html>", 0
    )

    with patch("src.weather_api.requests.get", return_value=response):
        with pytest.raises(requests.exceptions.JSONDecodeError):
            fetch_weather(latitude=24.007029, longitude=89.23648)
