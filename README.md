# Weather Data Engineering Pipeline

A small Python pipeline that fetches current weather observations from the
[Open-Meteo API](https://open-meteo.com/) for Pabna, Bangladesh, validates and
transforms the response, and stores raw and processed JSON files locally.

## Pipeline workflow

```text
Open-Meteo API -> Raw JSON -> Transformation -> Data validation -> Processed JSON
```

1. **Extract:** Request current weather for latitude `23.9985` and longitude
   `89.2335`. The request asks for temperature, relative humidity,
   precipitation, and wind speed, with a 30-second timeout.
2. **Store raw data:** Save the API response under `data/raw/weather/` before
   transformation and validation.
3. **Transform:** Flatten the current-weather response into a record containing
   location, coordinates, timezone, observation time, temperature, humidity,
   precipitation, and wind speed.
4. **Validate:** Check required fields, finite numeric values, coordinate
   bounds, humidity range, and non-negative precipitation and wind speed.
5. **Store processed data:** Write the transformed record under
   `data/processed/weather/` only when validation passes.

Output filenames include a timestamp. The pipeline creates the output
directories as needed. A raw file may remain if a later transformation or
validation stage fails.

## Data quality and error handling

The validator requires all transformed fields to be present and non-null. It
also checks that numeric values are finite, latitude is between -90 and 90,
longitude is between -180 and 180, humidity is between 0 and 100, and
precipitation and wind speed are non-negative. Boolean values are not accepted
as numeric measurements.

Request and HTTP failures are logged with a traceback. Raw or processed file
write failures are also logged with a traceback. Validation errors are logged
and prevent processed output and the successful-completion message. Unexpected
transformation errors are not swallowed and propagate to the caller. For
recognized failures, `main()` logs the problem and returns status `1`; the
module entry point passes that status to `SystemExit`, so the process exits
non-zero. A successful run returns status `0`.

## Logging

`src/logger.py` configures an INFO-level logger with console and file handlers.
The file log is written to `logs/weather_pipeline.log`; the directory is
created when the logger is configured.

## Technologies

- Python
- Requests for HTTP requests
- Open-Meteo current weather API
- Pytest for automated tests
- Pytest-cov for coverage reports

The dependency ranges are listed in `requirements.txt`. The project does not
currently declare a supported Python-version range.

## Project structure

```text
weather-data-engineering-pipeline/
├── .gitignore
├── README.md
├── requirements.txt
├── src/
│   ├── logger.py
│   ├── main.py
│   ├── transform.py
│   ├── validate.py
│   └── weather_api.py
├── tests/
│   ├── test_api_connection.py
│   ├── test_logger.py
│   ├── test_main.py
│   ├── test_transform.py
│   ├── test_validate.py
│   └── test_weather_api.py
├── data/                       # Pipeline output; generated locally
│   ├── raw/weather/
│   └── processed/weather/
└── logs/                       # Generated log output
```

The API and pipeline tests use mocks; running the test suite does not require
calling the live API. Generated data and log files are excluded from Git by
`.gitignore`.

## Setup on Windows

Run these commands from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the pipeline

From the repository root, run:

```powershell
python -m src.main
```

The pipeline makes a request to the Open-Meteo API and writes output files
locally.

## Run tests and coverage

Run all tests:

```powershell
python -m pytest
```

Show coverage in the terminal and generate an HTML report in `htmlcov/`:

```powershell
python -m pytest --cov=src --cov-report=term-missing --cov-report=html
```

Open `htmlcov/index.html` in a browser to view the HTML report.

## Current limitations

- Fetches current weather only.
- Stores data as local JSON files; there is no database.
- No cloud deployment.
- No orchestration or scheduling.
- No monitoring or alerting.
