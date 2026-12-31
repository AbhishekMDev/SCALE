import pytest
from pydantic import ValidationError

from scale.model.metadata import ModelMetadata


def test_metadata_creation_with_defaults() -> None:
    metadata = ModelMetadata(model_name="test-model")

    assert metadata.model_name == "test-model"
    assert metadata.architectures == []
    assert metadata.model_modalities == []
    assert metadata.raw_config == {}
    assert metadata.inspection_warnings == []
    assert metadata.hidden_size is None
    assert metadata.num_hidden_layers is None


def test_metadata_creation_with_architecture_details() -> None:
    metadata = ModelMetadata(
        model_name="example-model",
        model_type="example",
        architectures=["ExampleForCausalLM"],
        num_hidden_layers=32,
        hidden_size=4096,
        intermediate_size=14336,
        vocab_size=32000,
        num_attention_heads=32,
        num_key_value_heads=8,
        head_dim=128,
        attention_type="gqa",
        max_position_embeddings=8192,
    )

    assert metadata.num_hidden_layers == 32
    assert metadata.hidden_size == 4096
    assert metadata.num_attention_heads == 32
    assert metadata.num_key_value_heads == 8
    assert metadata.attention_type == "gqa"


@pytest.mark.parametrize(
    "field",
    [
        "num_hidden_layers",
        "hidden_size",
        "intermediate_size",
        "vocab_size",
        "num_attention_heads",
        "num_key_value_heads",
        "head_dim",
        "max_position_embeddings",
        "sliding_window",
        "parameter_count",
        "active_parameter_count",
        "total_expert_count",
        "experts_per_token",
    ],
)
def test_metadata_rejects_zero_dimensions(field: str) -> None:
    with pytest.raises(ValidationError):
        ModelMetadata(model_name="test-model", **{field: 0})


def test_metadata_rejects_invalid_attention_type() -> None:
    with pytest.raises(ValidationError):
        ModelMetadata(
            model_name="test-model",
            attention_type="invalid",
        )


def test_metadata_rejects_empty_model_name() -> None:
    with pytest.raises(ValidationError):
        ModelMetadata(model_name="")


def test_metadata_validates_assignment() -> None:
    metadata = ModelMetadata(model_name="test-model")

    with pytest.raises(ValidationError):
        metadata.hidden_size = 0


def test_metadata_preserves_raw_configuration() -> None:
    raw_config = {
        "model_type": "example",
        "custom_architecture_parameter": 128,
    }

    metadata = ModelMetadata(
        model_name="test-model",
        raw_config=raw_config,
    )

    assert metadata.raw_config == raw_config
    assert metadata.raw_config["custom_architecture_parameter"] == 128


def test_metadata_mutable_defaults_are_independent() -> None:
    first = ModelMetadata(model_name="model-a")
    second = ModelMetadata(model_name="model-b")

    first.architectures.append("ExampleArchitecture")

    assert second.architectures == []
