import runpy
from unittest.mock import Mock, patch

import pytest
from requests.exceptions import RequestException

with patch("src.logger.configure_logger", return_value=Mock()):
    import src.main as main_module

from src.transform import transform_weather_data as real_transform_weather_data
from src.validate import validate_weather_data as real_validate_weather_data


SAMPLE_RAW_RESPONSE = {
    "latitude": 24.007029,
    "longitude": 89.23648,
    "timezone": "GMT",
    "current": {
        "time": "2026-11-30T08:45",
        "temperature_2m": 27.7,
        "relative_humidity_2m": 51,
        "precipitation": 0.0,
        "wind_speed_10m": 6.9,
    },
}


def has_log(method, message):
    return any(
        call.args and call.args[0] == message
        for call in getattr(main_module.logger, method).call_args_list
    )


@pytest.fixture(autouse=True)
def clear_pipeline_logs():
    main_module.logger.reset_mock()


@pytest.fixture
def mocked_file_operations():
    with (
        patch.object(main_module.Path, "mkdir") as mkdir_mock,
        patch.object(main_module.Path, "open") as open_mock,
        patch.object(main_module.json, "dump") as dump_mock,
    ):
        yield mkdir_mock, open_mock, dump_mock


@pytest.fixture
def pipeline_stage_spies():
    with (
        patch.object(
            main_module,
            "transform_weather_data",
            wraps=real_transform_weather_data,
        ) as transform_mock,
        patch.object(
            main_module,
            "validate_weather_data",
            wraps=real_validate_weather_data,
        ) as validate_mock,
    ):
        yield transform_mock, validate_mock


def test_main_completes_successfully(
    mocked_file_operations, pipeline_stage_spies
):
    mkdir_mock, open_mock, dump_mock = mocked_file_operations
    transform_mock, validate_mock = pipeline_stage_spies
    expected_transformed_data = real_transform_weather_data(SAMPLE_RAW_RESPONSE)

    with patch.object(
        main_module, "fetch_weather", return_value=SAMPLE_RAW_RESPONSE
    ) as fetch_mock:
        exit_code = main_module.main()

    assert exit_code == 0
    fetch_mock.assert_called_once_with(latitude=23.9985, longitude=89.2335)
    assert transform_mock.call_count == 1
    assert validate_mock.call_count == 1
    assert mkdir_mock.call_count == 2
    assert open_mock.call_count == 2
    assert dump_mock.call_count == 2
    assert dump_mock.call_args_list[0].args[0] == SAMPLE_RAW_RESPONSE
    assert dump_mock.call_args_list[1].args[0] == expected_transformed_data
    assert all(call.kwargs["indent"] == 4 for call in dump_mock.call_args_list)
    assert has_log("info", "Raw weather data saved successfully to %s")
    assert has_log("info", "Data quality validation passed.")
    assert has_log(
        "info",
        "Processed weather data saved successfully to %s",
    )
    assert has_log("info", "Weather data pipeline completed successfully.")


def test_main_handles_api_failure_without_processing_or_success(
    mocked_file_operations, pipeline_stage_spies
):
    mkdir_mock, open_mock, dump_mock = mocked_file_operations
    transform_mock, validate_mock = pipeline_stage_spies

    with patch.object(
        main_module,
        "fetch_weather",
        side_effect=RequestException("simulated API failure"),
    ) as fetch_mock:
        exit_code = main_module.main()

    assert exit_code == 1
    fetch_mock.assert_called_once_with(latitude=23.9985, longitude=89.2335)
    main_module.logger.exception.assert_called_once_with(
        "Could not retrieve weather data."
    )
    assert transform_mock.call_count == 0
    assert validate_mock.call_count == 0
    assert mkdir_mock.call_count == 0
    assert open_mock.call_count == 0
    assert dump_mock.call_count == 0
    assert not has_log("info", "Weather data pipeline completed successfully.")


def test_main_stops_when_data_validation_fails(
    mocked_file_operations, pipeline_stage_spies
):
    mkdir_mock, open_mock, dump_mock = mocked_file_operations
    transform_mock, validate_mock = pipeline_stage_spies
    invalid_raw_data = dict(SAMPLE_RAW_RESPONSE)
    invalid_raw_data["current"] = dict(SAMPLE_RAW_RESPONSE["current"])
    invalid_raw_data["current"]["relative_humidity_2m"] = 150

    with patch.object(
        main_module, "fetch_weather", return_value=invalid_raw_data
    ):
        exit_code = main_module.main()

    assert exit_code == 1
    assert transform_mock.call_count == 1
    assert validate_mock.call_count == 1
    assert mkdir_mock.call_count == 1
    assert open_mock.call_count == 1
    assert dump_mock.call_count == 1
    assert any(
        call.args[0] == "Data quality validation error: %s"
        and "humidity_pct" in call.args[1]
        for call in main_module.logger.error.call_args_list
    )
    assert has_log(
        "error",
        "Weather data pipeline failed due to data quality issues.",
    )
    assert not has_log("info", "Weather data pipeline completed successfully.")


def test_main_stops_after_raw_persistence_failure(
    mocked_file_operations, pipeline_stage_spies
):
    mkdir_mock, open_mock, dump_mock = mocked_file_operations
    transform_mock, validate_mock = pipeline_stage_spies
    mkdir_mock.side_effect = OSError("simulated raw storage failure")

    with patch.object(
        main_module, "fetch_weather", return_value=SAMPLE_RAW_RESPONSE
    ):
        exit_code = main_module.main()

    assert exit_code == 1
    main_module.logger.exception.assert_called_once_with(
        "Could not save raw weather data."
    )
    assert transform_mock.call_count == 0
    assert validate_mock.call_count == 0
    assert mkdir_mock.call_count == 1
    assert open_mock.call_count == 0
    assert dump_mock.call_count == 0
    assert not has_log("info", "Weather data pipeline completed successfully.")


def test_main_stops_after_processed_persistence_failure(
    mocked_file_operations, pipeline_stage_spies
):
    mkdir_mock, open_mock, dump_mock = mocked_file_operations
    transform_mock, validate_mock = pipeline_stage_spies
    mkdir_mock.side_effect = [None, OSError("simulated processed storage failure")]

    with patch.object(
        main_module, "fetch_weather", return_value=SAMPLE_RAW_RESPONSE
    ):
        exit_code = main_module.main()

    assert exit_code == 1
    assert transform_mock.call_count == 1
    assert validate_mock.call_count == 1
    assert mkdir_mock.call_count == 2
    assert open_mock.call_count == 1
    assert dump_mock.call_count == 1
    main_module.logger.exception.assert_called_once_with(
        "Could not save processed weather data."
    )
    assert not has_log("info", "Weather data pipeline completed successfully.")


@pytest.mark.parametrize(
    ("api_side_effect", "expected_exit_code"),
    [(None, 0), (RequestException("simulated API failure"), 1)],
)
def test_module_entry_point_exits_with_pipeline_status(
    mocked_file_operations, api_side_effect, expected_exit_code
):
    with (
        patch("src.logger.configure_logger", return_value=Mock()),
        patch(
            "src.weather_api.fetch_weather",
            return_value=SAMPLE_RAW_RESPONSE,
            side_effect=api_side_effect,
        ),
    ):
        with pytest.raises(SystemExit) as exc_info:
            runpy.run_path(main_module.__file__, run_name="__main__")

    assert exc_info.value.code == expected_exit_code
