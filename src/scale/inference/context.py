from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field

from scale.inference.lifecycle import InferenceLifecycle, InferencePhase
from scale.inference.request import InferenceRequest


class InferenceContext(BaseModel):
    """Coordinates a single inference request and its execution lifecycle.

    Maintains request data, lifecycle state, and execution timestamps
    for monitoring and performance profiling.
    """

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        validate_assignment=True,
    )
    request: InferenceRequest
    lifecycle: InferenceLifecycle = Field(default_factory=InferenceLifecycle)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    started_at: datetime | None = None
    ended_at: datetime | None = None
    completed_at: datetime | None = None

    def start(self) -> None:
        """Starts the inference request execution."""
        self.lifecycle.transition_to(InferencePhase.PREFILL)
        self.started_at = datetime.now(UTC)

    def begin_decode(self) -> None:
        """Begins the decode phase of the inference request execution."""
        self.lifecycle.transition_to(InferencePhase.DECODE)

    def complete(self) -> None:
        """Completes the inference request execution."""
        self.lifecycle.transition_to(InferencePhase.COMPLETED)
        now = datetime.now(UTC)
        self.ended_at = now
        self.completed_at = now

    def fail(self) -> None:
        """Marks the inference request execution as failed."""
        self.lifecycle.transition_to(InferencePhase.FAILED)
        self.ended_at = datetime.now(UTC)
