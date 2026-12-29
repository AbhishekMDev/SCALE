from typing import Self

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator


class InferenceMetrics(BaseModel):
    """Stores validated performance measurements for an inference request.

    Captures prompt-processing duration, output-generation duration,
    total execution latency, and token usage.

    Provides derived measurements for total token consumption,
    generation throughput, and average generation time per output token.
    """

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )

    input_tokens: int = Field(
        ge=0,
        description="Number of input tokens processed during prefill.",
    )

    output_tokens: int = Field(
        ge=0,
        description="Number of output tokens generated during decoding.",
    )

    prefill_time_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Time spent processing the input prompt in milliseconds.",
    )

    generation_time_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Time spent generating output tokens in milliseconds.",
    )

    latency_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Total measured inference execution time in milliseconds.",
    )

    @model_validator(mode="after")
    def validate_execution_times(self) -> Self:
        """Ensures measured phase durations do not exceed total latency."""
        if self.prefill_time_ms + self.generation_time_ms > self.latency_ms:
            raise ValueError("Combined prefill and generation time cannot exceed total latency")

        return self

    @computed_field
    @property
    def total_tokens(self) -> int:
        """Returns the combined input and output token count."""
        return self.input_tokens + self.output_tokens

    @computed_field
    @property
    def tokens_per_second(self) -> float | None:
        """Calculates output-token generation throughput."""
        if self.generation_time_ms == 0:
            return None

        return self.output_tokens / (self.generation_time_ms / 1000)

    @computed_field
    @property
    def time_per_output_token_ms(self) -> float | None:
        """Calcultes average generation time per output token."""
        if self.output_tokens == 0:
            return None

        return self.generation_time_ms / self.output_tokens
