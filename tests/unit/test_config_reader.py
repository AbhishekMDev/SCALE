import json

import pytest

from scale.model.config_reader import ModelConfigReader


def test_read_valid_config(tmp_path) -> None:
    config_data = {
        "model_type": "example",
        "hidden_size": 4096,
        "num_hidden_layers": 32,
        "architectures": ["ExampleForCausalLM"],
    }

    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    result = ModelConfigReader.read(config_path)

    assert result == config_data
    assert result["hidden_size"] == 4096


def test_read_missing_config() -> None:
    with pytest.raises(FileNotFoundError):
        ModelConfigReader.read("missing_config.json")


def test_read_directory_instead_of_file(tmp_path) -> None:
    with pytest.raises(IsADirectoryError):
        ModelConfigReader.read(tmp_path)


def test_read_invalid_json(tmp_path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text('{"hidden_size": 4096,}', encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        ModelConfigReader.read(config_path)


def test_read_json_root_must_be_object(tmp_path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text('["not", "an", "object"]', encoding="utf-8")

    with pytest.raises(ValueError, match="JSON object"):
        ModelConfigReader.read(config_path)


def test_read_preserves_unknown_fields(tmp_path) -> None:
    config_data = {
        "model_type": "custom",
        "custom_architecture_field": {"nested_value": 123},
    }

    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    result = ModelConfigReader.read(config_path)

    assert result == config_data
    assert result["custom_architecture_field"]["nested_value"] == 123
