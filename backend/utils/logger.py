"""
Logging configuration for Jarvis Assistant
"""
import sys
from loguru import logger
from pathlib import Path
from backend.config.settings import settings


def setup_logger():
    """Configure logger with file and console output"""

    # Remove default logger
    logger.remove()

    # Add console logger with colored output
    logger.add(
        sys.stdout,
        colorize=True,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=settings.log_level
    )

    # Add file logger
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        settings.log_file,
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
        level=settings.log_level
    )

    return logger


# Initialize logger
log = setup_logger()
