from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from scale.workload.telemetry import RequestStatus, RequestTelemetry


@pytest.fixture
def request_timestamps():
    arrival = datetime.now(UTC)
    finished = arrival + timedelta(seconds=5)
    return arrival, finished


def test_running_request_accepts_missing_measurements(request_timestamps):
    arrival, _ = request_timestamps

    telemetry = RequestTelemetry(
        request_id=uuid4(),
        model_name="test-model",
        arrival_time=arrival,
    )

    assert telemetry.status == RequestStatus.RUNNING
    assert telemetry.finished_at is None
    assert telemetry.input_tokens is None
    assert telemetry.output_tokens is None


def test_completed_request_accepts_token_measurements(request_timestamps):
    arrival, finished = request_timestamps

    telemetry = RequestTelemetry(
        request_id=uuid4(),
        model_name="test-model",
        arrival_time=arrival,
        finished_at=finished,
        input_tokens=100,
        output_tokens=50,
        status=RequestStatus.COMPLETED,
    )

    assert telemetry.status == RequestStatus.COMPLETED
    assert telemetry.input_tokens == 100
    assert telemetry.output_tokens == 50


def test_failed_request_accepts_missing_token_measurements(request_timestamps):
    arrival, finished = request_timestamps

    telemetry = RequestTelemetry(
        request_id=uuid4(),
        model_name="test-model",
        arrival_time=arrival,
        finished_at=finished,
        status=RequestStatus.FAILED,
    )

    assert telemetry.status == RequestStatus.FAILED
    assert telemetry.input_tokens is None
    assert telemetry.output_tokens is None


def test_rejects_negative_input_tokens(request_timestamps):
    arrival, _ = request_timestamps

    with pytest.raises(ValidationError):
        RequestTelemetry(
            request_id=uuid4(),
            model_name="test-model",
            arrival_time=arrival,
            input_tokens=-1,
        )


def test_rejects_naive_arrival_timestamp():
    with pytest.raises(ValidationError):
        RequestTelemetry(
            request_id=uuid4(),
            model_name="test-model",
            arrival_time=datetime.now(),
        )


def test_rejects_completion_before_arrival(request_timestamps):
    arrival, _ = request_timestamps

    with pytest.raises(ValidationError):
        RequestTelemetry(
            request_id=uuid4(),
            model_name="test-model",
            arrival_time=arrival,
            finished_at=arrival - timedelta(seconds=1),
            status=RequestStatus.COMPLETED,
        )


def test_rejects_running_request_with_finished_at(request_timestamps):
    arrival, finished = request_timestamps

    with pytest.raises(ValidationError):
        RequestTelemetry(
            request_id=uuid4(),
            model_name="test-model",
            arrival_time=arrival,
            finished_at=finished,
            status=RequestStatus.RUNNING,
        )


def test_rejects_terminal_request_without_finished_at(request_timestamps):
    arrival, _ = request_timestamps

    with pytest.raises(ValidationError):
        RequestTelemetry(
            request_id=uuid4(),
            model_name="test-model",
            arrival_time=arrival,
            status=RequestStatus.COMPLETED,
        )
