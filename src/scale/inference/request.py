# Inference Request Modeling
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class InferenceRequest(BaseModel):
    """Represents a single text-generation inference request submitted
    to the SCALE (Smart Compute & AI Latency Efficiency) platform.
    This model defines the structured input required to execute an
    inference operation using a Large Language Model (LLM)."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
    )
    request_id: UUID = Field(default_factory=uuid4)

    model_name: str = Field(
        min_length=1,
        max_length=256,
    )
    prompt: str = Field(
        min_length=1,
    )
    max_new_tokens: int = Field(
        default=256,
        ge=1,
        le=8192,
    )
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        allow_inf_nan=False,
    )
