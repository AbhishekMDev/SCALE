from pathlib import Path

import pytest

from scale.model.config_reader import ModelConfigReader
from scale.model.inspector import ModelInspector

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "model_configs"


@pytest.mark.parametrize(
    ("fixture_name", "expected"),
    [
        (
            "llama_config.json",
            {
                "hidden_size": 4096,
                "num_hidden_layers": 32,
                "num_attention_heads": 32,
                "num_key_value_heads": 8,
                "attention_type": "gqa",
            },
        ),
        (
            "qwen_config.json",
            {
                "hidden_size": 3584,
                "num_hidden_layers": 28,
                "num_attention_heads": 28,
                "num_key_value_heads": 4,
                "attention_type": "gqa",
            },
        ),
        (
            "mistral_config.json",
            {
                "hidden_size": 4096,
                "num_hidden_layers": 32,
                "sliding_window": 4096,
                "attention_type": "gqa",
            },
        ),
        (
            "mixtral_config.json",
            {
                "hidden_size": 4096,
                "num_hidden_layers": 32,
                "total_expert_count": 8,
                "experts_per_token": 2,
                "attention_type": "gqa",
            },
        ),
        (
            "t5_config.json",
            {
                "hidden_size": 768,
                "intermediate_size": 2048,
                "num_encoder_layers": 12,
                "num_decoder_layers": 12,
                "num_attention_heads": 12,
                "is_encoder_decoder": True,
                "attention_type": None,
            },
        ),
    ],
)
def test_inspect_representative_model_configurations(
    fixture_name: str,
    expected: dict,
) -> None:
    config_path = FIXTURE_DIR / fixture_name

    # Stage 1: Read the configuration.
    raw_config = ModelConfigReader.read(config_path)

    # Stage 2: Normalize the configuration.
    metadata = ModelInspector.inspect(
        config=raw_config,
        model_name=config_path.stem,
        metadata_source=str(config_path),
    )

    # Stage 3: Verify normalized metadata.
    for field, expected_value in expected.items():
        assert getattr(metadata, field) == expected_value

    # Stage 4: Verify original configuration preservation.
    assert metadata.raw_config == raw_config
    assert metadata.model_name == config_path.stem
    assert metadata.metadata_source == str(config_path)
