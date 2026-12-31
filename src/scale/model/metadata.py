from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ModelMetadata(BaseModel):
    """Normalized metadata describing a machine learning model.

    Stores architecture dimensions, attention configuration, parameter
    information, precision, context limits, and model capabilities.

    Architecture-specific fields are optional because different model
    architectures expose different configuration attributes.

    The original configuration is preserved in raw_config so that
    unsupported or newly introduced architecture attributes are not lost.
    """

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
    )
    # model identities
    ##it defines which type of model if found like lama or deepseak either None =None
    model_name: str = Field(min_length=1, max_length=512)
    model_type: str | None = None
    architectures: list[str] = Field(default_factory=list)

    # Architecture dimensions
    # Minimum allowed value is 1 for ge=1.
    num_hidden_layers: int | None = Field(default=None, ge=1)
    hidden_size: int | None = Field(default=None, ge=1)
    intermediate_size: int | None = Field(default=None, ge=1)
    vocab_size: int | None = Field(default=None, ge=1)

    # Attentions configuration
    num_attention_heads: int | None = Field(default=None, ge=1)
    num_key_value_heads: int | None = Field(default=None, ge=1)
    head_dim: int | None = Field(default=None, ge=1)
    attention_type: Literal["mha", "mqa", "gqa"] | None = None
    attention_bias: bool | None = None

    # Contex Configuration
    max_position_embeddings: int | None = Field(default=None, ge=1)
    sliding_window: int | None = Field(default=None, ge=1)
    rope_theta: float | None = Field(default=None, gt=0)
    rope_scaling: dict[str, Any] | None = None

    # parameter and MOE information
    parameter_count: int | None = Field(default=None, ge=1)
    active_parameter_count: int | None = Field(default=None, ge=1)
    experts_per_token: int | None = Field(default=None, ge=1)
    total_expert_count: int | None = Field(default=None, ge=1)

    # preccision and quantization
    parameter_dtype: str | None = None
    quantization_config: dict[str, Any] | None = None

    # Model structure and capabilites
    is_encoder_decoder: bool | None = None
    is_causal: bool | None = None
    model_modalities: list[str] = Field(default_factory=list)

    # Original configuration and inspection information
    raw_config: dict[str, Any] = Field(default_factory=dict)
    metadata_source: str | None = None
    inspection_warnings: list[str] = Field(default_factory=list)

    # Encoder- decoder architecture dimension
    num_encoder_layers: int | None = Field(default=None, ge=1)
    num_decoder_layers: int | None = Field(default=None, ge=1)

    # model configuration
    tie_word_embeddings: bool | None = None
