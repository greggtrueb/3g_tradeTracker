"""
Configuration management for the CSV importer.
"""
import json
from pathlib import Path
from typing import Dict, Any, Optional


class Config:
    """Handles loading and managing configuration from files."""

    def __init__(self):
        self.config = {}

    def load_config_file(self, config_path: str) -> Dict[str, Any]:
        """
        Load configuration from a JSON file.

        Args:
            config_path: Path to the configuration file

        Returns:
            Dictionary with configuration settings

        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
            ValueError: If required fields are missing
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Invalid JSON in config file: {e.msg}", e.doc, e.pos
            )

        self._validate_config()
        return self.config

    def _validate_config(self) -> None:
        """
        Validate that required configuration fields are present.

        Raises:
            ValueError: If required fields are missing or invalid
        """
        if not isinstance(self.config, dict):
            raise ValueError("Config must be a JSON object")

        # Database section is required
        if "database" not in self.config:
            raise ValueError("Config must contain 'database' section")

        db_config = self.config["database"]
        if not isinstance(db_config, dict):
            raise ValueError("'database' section must be an object")

        # At least db_type must be specified if database section exists
        if "db_type" not in db_config and "type" not in db_config:
            # Default to sqlite if not specified
            db_config["db_type"] = "sqlite"

    def get_database_config(self) -> Dict[str, Any]:
        """
        Get the database configuration section.

        Returns:
            Dictionary with database settings
        """
        return self.config.get("database", {})

    def get_import_config(self) -> Dict[str, Any]:
        """
        Get the import configuration section.

        Returns:
            Dictionary with import settings
        """
        return self.config.get("import", {})

    @staticmethod
    def create_example_config(output_path: str) -> None:
        """
        Create an example configuration file.

        Args:
            output_path: Path where to save the example config
        """
        example_config = {
            "database": {
                "type": "sqlite",
                "path": "data/database.db",
            },
            "import": {
                "auto_create": True,
            },
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(example_config, f, indent=2)
