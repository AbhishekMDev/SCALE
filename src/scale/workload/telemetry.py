
# Request-level telemetry models for workload profiling

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RequestStatus(StrEnum):
    """Execution status of an individual inference request."""

    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class RequestTelemetry(BaseModel):
    """Capture request-level telemetry for workload profiling."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        str_strip_whitespace=True,
    )

    request_id: UUID
    model_name: str = Field(min_length=1, max_length=256)

    arrival_time: datetime
    finished_at: datetime | None = None

    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)

    status: RequestStatus = RequestStatus.RUNNING

    @model_validator(mode="after")
    def validate_request_timing(self):
        """Validate timestamps and request status consistency."""

        if self.arrival_time.tzinfo is None or self.arrival_time.utcoffset() is None:
            raise ValueError("arrival_time must be timezone-aware")

        if self.finished_at is not None:
            if self.finished_at.tzinfo is None or self.finished_at.utcoffset() is None:
                raise ValueError("finished_at must be timezone-aware")

            if self.finished_at < self.arrival_time:
                raise ValueError("finished_at cannot precede arrival_time")

        if self.status == RequestStatus.RUNNING and self.finished_at is not None:
            raise ValueError("Running requests cannot have finished_at")

        if self.status in (RequestStatus.COMPLETED, RequestStatus.FAILED):
            if self.finished_at is None:
                raise ValueError("Terminal requests must have finished_at")

        return self
