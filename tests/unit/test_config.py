import pytest
from pydantic import ValidationError

from scale.core.config import Environment, ScaleSettings


# for the configuration test
def test_default_configuration():
    settings = ScaleSettings()

    assert settings.app_name == "SCALE"
    assert settings.environment == Environment.DEV
    assert settings.debug is False
    assert settings.api_port == 8000


# for the environment test
def test_environment_variable_override(monkeypatch):
    monkeypatch.setenv("SCALE_ENVIRONMENT", "staging")
    monkeypatch.setenv("SCALE_DEBUG", "true")
    monkeypatch.setenv("SCALE_API_PORT", "9000")
    settings = ScaleSettings()

    assert settings.environment == Environment.STAGING
    assert settings.debug is True
    assert settings.api_port == 9000


# for the invalid port or the validations test
def test_invalid_api_port():
    with pytest.raises(ValidationError):
        ScaleSettings(api_port=70000)
