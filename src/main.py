import json
from datetime import datetime
from pathlib import Path

from requests.exceptions import RequestException

from src.logger import configure_logger
from src.transform import transform_weather_data
from src.validate import validate_weather_data
from src.weather_api import fetch_weather


logger = configure_logger()


def main() -> int:
    """Fetch current weather data for Pabna, Bangladesh."""
    logger.info("Weather data pipeline started.")
    try:
        logger.info("Starting weather API extraction.")
        weather_data = fetch_weather(latitude=23.9985, longitude=89.2335)
        logger.info("Weather data extracted successfully.")
        logger.info("Current weather data: %s", weather_data)
    except RequestException:
        logger.exception("Could not retrieve weather data.")
        return 1

    raw_data_dir = (
        Path(__file__).resolve().parent.parent / "data" / "raw" / "weather"
    )
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    raw_data_file = raw_data_dir / f"weather_{timestamp}.json"

    logger.info("Saving raw weather data to %s", raw_data_file)
    try:
        raw_data_dir.mkdir(parents=True, exist_ok=True)
        with raw_data_file.open("x", encoding="utf-8") as file:
            json.dump(weather_data, file, indent=4)
    except (OSError, TypeError, ValueError):
        logger.exception("Could not save raw weather data.")
        return 1

    logger.info("Raw weather data saved successfully to %s", raw_data_file)

    transformed_data = transform_weather_data(weather_data)
    validation_errors = validate_weather_data(transformed_data)
    if validation_errors:
        for error in validation_errors:
            logger.error("Data quality validation error: %s", error)
        logger.error("Weather data pipeline failed due to data quality issues.")
        return 1

    logger.info("Weather data transformation completed successfully.")
    logger.info("Data quality validation passed.")
    logger.info("Transformed weather data: %s", transformed_data)

    processed_data_dir = (
        Path(__file__).resolve().parent.parent / "data" / "processed" / "weather"
    )
    processed_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    processed_data_file = (
        processed_data_dir / f"weather_{processed_timestamp}.json"
    )

    logger.info("Saving processed weather data to %s", processed_data_file)
    try:
        processed_data_dir.mkdir(parents=True, exist_ok=True)
        with processed_data_file.open("x", encoding="utf-8") as file:
            json.dump(transformed_data, file, indent=4)
    except (OSError, TypeError, ValueError):
        logger.exception("Could not save processed weather data.")
        return 1

    logger.info("Processed weather data saved successfully to %s", processed_data_file)
    logger.info("Weather data pipeline completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
