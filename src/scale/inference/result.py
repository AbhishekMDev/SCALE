from enum import StrEnum
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator


class FinishReason(StrEnum):
    """Defines the possible termination conditions of an inference request.

    Identifies why the language model stopped generating tokens and
    completed its response. This information helps SCALE distinguish
    between normal completion, generation-limit termination, tool
    invocation, content-policy restrictions, and request cancellation."""

    STOP = "stop"
    LENGTH = "length"
    TOOL_CALLS = "tool_calls"
    CONTENT_FILTER = "content_filter"
    CANCELLED = "cancelled"


class InferenceResult(BaseModel):
    """Represents the final output and performance metrics of an inference request.

    Stores the generated response returned by the language model along
    with its associated request identifier, model information, token
    usage, and execution timing measurements.

    Provides validated fields for tracking input and output token counts,
    total token consumption, generation latency, and token-generation
    throughput. Also records the reason why text generation terminated."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
    )

    request_id: UUID
    model_name: str = Field(
        min_length=1,
        max_length=256,
    )
    generated_text: str
    input_tokens: int = Field(
        ge=0,
        description="Number of input tokens",
    )
    output_tokens: int = Field(
        ge=0,
        description="Number of output tokens",
    )

    finish_reason: FinishReason
    latency_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="End-to-end request latency in milliseconds",
    )
    generation_time_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Generation time in milliseconds",
    )

    @computed_field
    @property
    def total_tokens(self) -> int:
        """Calculates and returns the total number of tokens consumed by an inference request.

        Combines the number of input tokens processed during the prompt
        prefill phase with the number of output tokens generated during
        the decode phase.

        This computed value provides a unified measurement of token usage
        for analyzing inference workloads, estimating computational
        requirements, monitoring resource consumption, and evaluating
        model inference efficiency.
        """
        return self.input_tokens + self.output_tokens

    @computed_field
    @property
    def tokens_per_second(self) -> float | None:
        """Calculates the token generation throughput in tokens per second."""
        if self.generation_time_ms == 0:
            return None
        return self.output_tokens / (self.generation_time_ms / 1000)

    @model_validator(mode="after")
    def validate_generation_time(self) -> Self:
        """Ensures generation time does not exceed total request latency."""
        if self.generation_time_ms > self.latency_ms:
            raise ValueError("Generation time cannot exceed total request latency")
        return self
