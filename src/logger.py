import logging
from pathlib import Path


LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "weather_pipeline.log"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(module)s - %(message)s"


def configure_logger(name: str = "weather_pipeline") -> logging.Logger:
    """Configure and return a logger with console and file handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        formatter = logging.Formatter(LOG_FORMAT)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger
