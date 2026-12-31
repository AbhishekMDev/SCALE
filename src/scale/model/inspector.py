# The inspector translates raw configuration into normalized ModelMetadata,
# without assuming that every model uses the same architecture or field names.
from typing import Any, Literal

from scale.model.metadata import ModelMetadata

AttentionType = Literal["mha", "mqa", "gqa"]


class ModelInspector:
    """Normalize raw model configuration into ModelMetadata."""

    @staticmethod
    def _get_config_value(config: dict[str, Any], primary_key: str, *aliases: str) -> Any:
        """Get a configuration value with primary key and aliases."""
        for key in (primary_key, *aliases):
            if key in config and config[key] is not None:
                return config[key]
        return None

    @staticmethod
    def inspect(
        config: dict[str, Any],
        model_name: str,
        metadata_source: str | None = None,
    ) -> ModelMetadata:
        """Normalize raw model configuration into ModelMetadata.

        Args:
            config: Raw model configuration dictionary.
            model_name: Name of the model.
            metadata_source: Source of metadata (e.g., "config", "database", "api").

        Returns:
            Normalized model metadata.
        """
        num_attention_heads = ModelInspector._get_config_value(
            config, "num_attention_heads", "num_heads"
        )
        num_key_value_heads = ModelInspector._get_config_value(config, "num_key_value_heads")

        attention_type = ModelInspector._detect_attention_type(
            num_attention_heads,
            num_key_value_heads,
        )
        is_encoder_decoder = config.get("is_encoder_decoder")

        return ModelMetadata(
            model_name=model_name,
            model_type=config.get("model_type"),
            architectures=config.get("architectures", []),
            num_hidden_layers=ModelInspector._get_config_value(config, "num_hidden_layers"),
            num_encoder_layers=ModelInspector._get_config_value(
                config,
                "num_encoder_layers",
                *(("num_layers",) if is_encoder_decoder is True else ()),
            ),
            num_decoder_layers=ModelInspector._get_config_value(
                config,
                "num_decoder_layers",
            ),
            hidden_size=ModelInspector._get_config_value(config, "hidden_size", "d_model"),
            intermediate_size=ModelInspector._get_config_value(config, "intermediate_size", "d_ff"),
            vocab_size=config.get("vocab_size"),
            num_attention_heads=num_attention_heads,
            num_key_value_heads=num_key_value_heads,
            head_dim=config.get("head_dim"),
            attention_type=attention_type,
            attention_bias=config.get("attention_bias"),
            max_position_embeddings=ModelInspector._get_config_value(
                config, "max_position_embeddings", "n_positions"
            ),
            sliding_window=config.get("sliding_window"),
            rope_theta=config.get("rope_theta"),
            rope_scaling=config.get("rope_scaling"),
            total_expert_count=config.get("num_local_experts"),
            experts_per_token=config.get("num_experts_per_tok"),
            parameter_dtype=config.get("torch_dtype"),
            quantization_config=config.get("quantization_config"),
            is_encoder_decoder=config.get("is_encoder_decoder"),
            is_causal=config.get("is_causal"),
            tie_word_embeddings=config.get("tie_word_embeddings"),
            raw_config=config,
            metadata_source=metadata_source,
        )

    @staticmethod
    def _detect_attention_type(
        num_attention_heads: int | None,
        num_key_value_heads: int | None,
    ) -> AttentionType | None:
        """Infer MHA, MQA, or GQA when the head counts provide enough evidence."""
        if num_attention_heads is None or num_key_value_heads is None:
            return None
        if num_attention_heads < 1 or num_key_value_heads < 1:
            return None
        if num_key_value_heads > num_attention_heads:
            return None
        if num_attention_heads % num_key_value_heads != 0:
            return None
        if num_attention_heads == num_key_value_heads:
            return "mha"
        if num_key_value_heads == 1:
            return "mqa"
        return "gqa"
