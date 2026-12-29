from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from scale.inference.metrics import InferenceMetrics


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
    finish_reason: FinishReason
    metrics: InferenceMetrics
