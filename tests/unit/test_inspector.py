import pytest
from pydantic import ValidationError

from scale.model.inspector import ModelInspector


def test_inspect_extracts_basic_metadata() -> None:
    config = {
        "model_type": "example",
        "architectures": ["ExampleForCausalLM"],
        "num_hidden_layers": 32,
        "hidden_size": 4096,
        "intermediate_size": 14336,
        "vocab_size": 32000,
        "max_position_embeddings": 8192,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="example-model",
    )

    assert metadata.model_name == "example-model"
    assert metadata.model_type == "example"
    assert metadata.architectures == ["ExampleForCausalLM"]
    assert metadata.num_hidden_layers == 32
    assert metadata.hidden_size == 4096
    assert metadata.intermediate_size == 14336
    assert metadata.vocab_size == 32000
    assert metadata.max_position_embeddings == 8192


@pytest.mark.parametrize(
    ("query_heads", "kv_heads", "expected"),
    [
        (32, 32, "mha"),
        (32, 8, "gqa"),
        (32, 1, "mqa"),
    ],
)
def test_detect_attention_type(
    query_heads: int,
    kv_heads: int,
    expected: str,
) -> None:
    config = {
        "num_attention_heads": query_heads,
        "num_key_value_heads": kv_heads,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="attention-test-model",
    )

    assert metadata.attention_type == expected


@pytest.mark.parametrize(
    ("query_heads", "kv_heads"),
    [
        (None, 8),
        (32, None),
        (None, None),
        (32, 40),
        (32, 7),
    ],
)
def test_attention_type_unknown_when_information_is_insufficient_or_invalid(
    query_heads: int | None,
    kv_heads: int | None,
) -> None:
    config = {
        "num_attention_heads": query_heads,
        "num_key_value_heads": kv_heads,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="attention-test-model",
    )

    assert metadata.attention_type is None


def test_inspect_extracts_moe_metadata() -> None:
    config = {
        "num_local_experts": 8,
        "num_experts_per_tok": 2,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="moe-model",
    )

    assert metadata.total_expert_count == 8
    assert metadata.experts_per_token == 2


def test_inspect_extracts_precision_metadata() -> None:
    config = {
        "torch_dtype": "bfloat16",
        "quantization_config": {
            "quant_method": "gptq",
            "bits": 4,
        },
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="quantized-model",
    )

    assert metadata.parameter_dtype == "bfloat16"
    assert metadata.quantization_config == config["quantization_config"]


def test_inspect_preserves_original_configuration() -> None:
    config = {
        "model_type": "custom",
        "custom_architecture_field": 123,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="custom-model",
    )

    assert metadata.raw_config == config
    assert metadata.raw_config["custom_architecture_field"] == 123


def test_inspect_preserves_metadata_source() -> None:
    config = {"model_type": "example"}

    metadata = ModelInspector.inspect(
        config=config,
        model_name="example-model",
        metadata_source="/models/example/config.json",
    )

    assert metadata.metadata_source == "/models/example/config.json"


def test_inspect_handles_minimal_configuration() -> None:
    metadata = ModelInspector.inspect(
        config={},
        model_name="minimal-model",
    )

    assert metadata.model_name == "minimal-model"
    assert metadata.model_type is None
    assert metadata.hidden_size is None
    assert metadata.num_attention_heads is None
    assert metadata.attention_type is None
    assert metadata.raw_config == {}


def test_inspect_rejects_zero_key_value_heads() -> None:
    config = {
        "num_attention_heads": 32,
        "num_key_value_heads": 0,
    }

    with pytest.raises(ValidationError):
        ModelInspector.inspect(
            config=config,
            model_name="invalid-attention-model",
        )


def test_inspect_normalizes_encoder_decoder_aliases() -> None:
    config = {
        "model_type": "t5",
        "architectures": ["T5ForConditionalGeneration"],
        "d_model": 768,
        "d_ff": 2048,
        "num_layers": 12,
        "num_decoder_layers": 12,
        "num_heads": 12,
        "vocab_size": 32128,
        "n_positions": 512,
        "is_encoder_decoder": True,
        "tie_word_embeddings": True,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="t5-test",
    )

    assert metadata.hidden_size == 768
    assert metadata.intermediate_size == 2048
    assert metadata.num_encoder_layers == 12
    assert metadata.num_decoder_layers == 12
    assert metadata.num_attention_heads == 12
    assert metadata.max_position_embeddings == 512
    assert metadata.is_encoder_decoder is True
    assert metadata.tie_word_embeddings is True
    assert metadata.attention_type is None


def test_primary_config_key_takes_precedence_over_alias() -> None:
    config = {
        "hidden_size": 4096,
        "d_model": 768,
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="alias-precedence-test",
    )

    assert metadata.hidden_size == 4096


def test_inspect_extracts_rotary_position_metadata() -> None:
    config = {
        "rope_theta": 500000.0,
        "rope_scaling": {
            "rope_type": "linear",
            "factor": 2.0,
        },
    }

    metadata = ModelInspector.inspect(
        config=config,
        model_name="rotary-test-model",
    )

    assert metadata.rope_theta == 500000.0
    assert metadata.rope_scaling == config["rope_scaling"]
