"""
Configuration package for medical analysis system.
Provides access to YAML configuration and default settings.
"""

import os
from typing import Any, Dict
import yaml


class ConfigLoader:
    """Configuration loader for YAML files."""

    _config: Dict[str, Any] = None
    _config_path: str = os.path.join(os.path.dirname(__file__), "config.yaml")

    @classmethod
    def load_config(cls) -> Dict[str, Any]:
        """
        Load configuration from YAML file.

        Returns:
            Dictionary containing configuration values
        """
        if cls._config is None:
            with open(cls._config_path, "r", encoding="utf-8") as f:
                cls._config = yaml.safe_load(f)
        return cls._config

    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated key.

        Args:
            key: Dot-separated configuration key (e.g., "data_generation.default_records")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        config = cls.load_config()
        keys = key.split(".")
        value = config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value


config = ConfigLoader()
