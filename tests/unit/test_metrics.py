import pytest
from pydantic import ValidationError

from scale.inference.metrics import InferenceMetrics


def create_metrics():
    return InferenceMetrics(
        input_tokens=100,
        output_tokens=60,
        prefill_time_ms=250,
        generation_time_ms=600,
        latency_ms=900,
    )


def test_valid_inference_metrics():
    metrics = create_metrics()

    assert metrics.prefill_time_ms == 250
    assert metrics.generation_time_ms == 600
    assert metrics.latency_ms == 900
    assert metrics.input_tokens == 100
    assert metrics.output_tokens == 60
    assert metrics.total_tokens == 160


def test_tokens_per_second_calculation():
    metrics = create_metrics()

    assert metrics.tokens_per_second == 100


def test_average_time_per_output_token():
    metrics = create_metrics()

    assert metrics.time_per_output_token_ms == 10


def test_zero_generation_time_returns_none():
    metrics = InferenceMetrics(
        input_tokens=50,
        output_tokens=10,
        prefill_time_ms=100,
        generation_time_ms=0,
        latency_ms=100,
    )

    assert metrics.tokens_per_second is None


def test_zero_output_tokens_returns_none():
    metrics = InferenceMetrics(
        input_tokens=50,
        output_tokens=0,
        prefill_time_ms=100,
        generation_time_ms=50,
        latency_ms=150,
    )

    assert metrics.time_per_output_token_ms is None


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf")])
def test_invalid_prefill_time_rejected(value):
    with pytest.raises(ValidationError):
        InferenceMetrics(
            input_tokens=50,
            output_tokens=10,
            prefill_time_ms=value,
            generation_time_ms=100,
            latency_ms=300,
        )


def test_phase_duration_cannot_exceed_total_latency():
    with pytest.raises(ValidationError):
        InferenceMetrics(
            input_tokens=100,
            output_tokens=60,
            prefill_time_ms=500,
            generation_time_ms=600,
            latency_ms=900,
        )


def test_unknown_fields_rejected():
    with pytest.raises(ValidationError):
        InferenceMetrics(
            input_tokens=100,
            output_tokens=60,
            prefill_time_ms=250,
            generation_time_ms=600,
            latency_ms=900,
            unknown_field=123,
        )


def test_assignment_validation():
    metrics = create_metrics()

    with pytest.raises(ValidationError):
        metrics.prefill_time_ms = -10
