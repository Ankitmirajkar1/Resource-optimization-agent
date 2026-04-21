"""Centralized logging setup for the Resource Optimization Agent."""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional

from config.config_loader import get_config


class LoggerSetup:
    """Setup and configure logging for the application."""

    _logger: Optional[logging.Logger] = None

    @staticmethod
    def setup(name: str = "resource-optimizer") -> logging.Logger:
        """
        Setup logging configuration.

        Args:
            name: Logger name

        Returns:
            Configured logger instance
        """
        config = get_config()
        logging_config = config.get_logging_config()

        logger = logging.getLogger(name)
        logger.setLevel(logging_config.get("level", "INFO"))

        # Remove existing handlers
        logger.handlers = []

        # Create formatters
        detailed_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        simple_formatter = logging.Formatter(
            "%(levelname)-8s | %(message)s"
        )

        # Console handler (simple format)
        # Use UTF-8 encoding to support emoji/unicode on Windows
        import sys
        import io
        if sys.platform == 'win32':
            console_handler = logging.StreamHandler(io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8'))
        else:
            console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        logger.addHandler(console_handler)

        # File handler (detailed format)
        log_file = logging_config.get("file", "./logs/agent.log")
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=logging_config.get("max_file_size_mb", 100) * 1024 * 1024,
            backupCount=logging_config.get("backup_count", 5),
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)

        LoggerSetup._logger = logger
        return logger

    @staticmethod
    def get_logger(name: str = "resource-optimizer") -> logging.Logger:
        """Get or create a logger instance."""
        if LoggerSetup._logger is None:
            LoggerSetup.setup(name)
        return logging.getLogger(name)
