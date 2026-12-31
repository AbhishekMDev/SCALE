# Read a local Hugging Face config.json and return its contents as a Python dictionary.
# It will not:
# - Download model files.
# - Load model weights.
# - Import PyTorch or Transformers.
# - Infer architecture metadata.
import json
from pathlib import Path
from typing import Any


class ModelConfigReader:
    """Read a local Hugging Face config.json and return its contents as a Python dictionary."""

    @staticmethod
    def read(config_path: str | Path) -> dict[str, Any]:
        """Read a JSON model configuration file.

        Args:
            config_path: Path to the local config.json file.

        Returns:
            Parsed configuration as a dictionary.

        Raises:
            FileNotFoundError: If the configuration file does not exist.
            IsADirectoryError: If the supplied path is a directory.
            ValueError: If the JSON is invalid or its root is not an object.
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"configuration file not found: {path}")
        if not path.is_file():
            raise IsADirectoryError(f"Expected a file, received a directory: {path}")
        with path.open("r", encoding="utf-8") as config_file:
            try:
                config = json.load(config_file)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in configuration file {path}") from exc
        if not isinstance(config, dict):
            raise ValueError(f"Configuration file {path} must contain a JSON object at its root")
        return config
