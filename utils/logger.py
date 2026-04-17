"""
Logging configuration for medical analysis system.
Provides standardized logging to both console and file.
"""

import logging
import os
from typing import Optional

from config import config


def setup_logger(
    name: str = "medical_analysis",
    level: str = None,
    log_format: str = None,
    date_format: str = None,
    log_file: str = None
) -> logging.Logger:
    """
    Set up and configure logger with console and file handlers.

    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Log message format
        date_format: Date format for log messages
        log_file: Path to log file

    Returns:
        Configured logger instance
    """
    level = level or config.get("logging.level", "INFO")
    log_format = log_format or config.get("logging.format")
    date_format = date_format or config.get("logging.date_format")
    log_file = log_file or config.get("logging.file", "medical_analysis.log")

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    logger.handlers.clear()

    formatter = logging.Formatter(log_format, datefmt=date_format)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.

    Args:
        name: Name of the logger (usually __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)
