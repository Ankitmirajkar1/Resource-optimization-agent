"""Configuration loader for the Resource Optimization Agent."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv


class ConfigLoader:
    """Load and manage configuration from YAML and environment variables."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the config loader.

        Args:
            config_path: Path to config.yaml. Defaults to ./config/config.yaml
        """
        # Load environment variables from .env file
        load_dotenv()

        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"
        else:
            config_path = Path(config_path)

        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        self.config_path = config_path
        self.config = self._load_yaml()

    def _load_yaml(self) -> Dict[str, Any]:
        """Load YAML configuration file."""
        with open(self.config_path, "r") as f:
            return yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., "azure.subscription_id")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split(".")
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_azure_config(self) -> Dict[str, Any]:
        """Get Azure configuration."""
        return self.get("azure", {})

    def get_scan_config(self) -> Dict[str, Any]:
        """Get scan configuration."""
        return self.get("scan", {})

    def get_storage_config(self) -> Dict[str, Any]:
        """Get storage configuration."""
        return self.get("storage", {})

    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.get("logging", {})

    def get_thresholds_config(self) -> Dict[str, Any]:
        """Get thresholds configuration."""
        return self.get("thresholds", {})

    def get_preferences_config(self) -> Dict[str, Any]:
        """Get user preferences configuration."""
        return self.get("preferences", {})

    def get_cost_config(self) -> Dict[str, Any]:
        """Get cost calculation configuration."""
        return self.get("cost", {})

    def get_seasonality_config(self) -> Dict[str, Any]:
        """Get seasonality configuration."""
        return self.get("seasonality", {})

    def get_anomaly_detection_config(self) -> Dict[str, Any]:
        """Get anomaly detection configuration."""
        return self.get("anomaly_detection", {})

    def get_env(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get an environment variable.

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value or default
        """
        return os.getenv(key, default)


# Global config instance
_config: Optional[ConfigLoader] = None


def get_config(config_path: Optional[str] = None) -> ConfigLoader:
    """Get or create the global config instance."""
    global _config
    if _config is None:
        _config = ConfigLoader(config_path)
    return _config


def reload_config(config_path: Optional[str] = None) -> ConfigLoader:
    """Reload the configuration (useful for testing)."""
    global _config
    _config = ConfigLoader(config_path)
    return _config
