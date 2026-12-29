from uuid import uuid4

import pytest
from pydantic import ValidationError

from scale.inference.metrics import InferenceMetrics
from scale.inference.result import FinishReason, InferenceResult


def create_metrics(**overrides):
    values = {
        "input_tokens": 100,
        "output_tokens": 200,
        "prefill_time_ms": 250.0,
        "generation_time_ms": 1000.0,
        "latency_ms": 1500.0,
    }
    values.update(overrides)
    return InferenceMetrics(**values)


def create_result(**overrides):
    values = {
        "request_id": uuid4(),
        "model_name": "llama-3",
        "generated_text": "Transformer attention explained.",
        "finish_reason": FinishReason.STOP,
        "metrics": create_metrics(),
    }
    values.update(overrides)
    return InferenceResult(**values)


def test_valid_inference_result():
    result = create_result()

    assert result.model_name == "llama-3"
    assert result.generated_text == "Transformer attention explained."
    assert result.finish_reason == FinishReason.STOP
    assert isinstance(result.metrics, InferenceMetrics)


def test_total_tokens_calculation():
    result = create_result()

    assert result.metrics.total_tokens == 300


def test_tokens_per_second_calculation():
    result = create_result()

    assert result.metrics.tokens_per_second == 200.0


def test_zero_generation_time_returns_none():
    result = create_result(metrics=create_metrics(generation_time_ms=0.0))

    assert result.metrics.tokens_per_second is None


@pytest.mark.parametrize("token_count", [-1, -100])
def test_negative_token_counts_rejected(token_count):
    with pytest.raises(ValidationError):
        create_metrics(input_tokens=token_count)


@pytest.mark.parametrize("latency", [-1.0, float("nan"), float("inf")])
def test_invalid_latency_rejected(latency):
    with pytest.raises(ValidationError):
        create_metrics(
            prefill_time_ms=10.0,
            generation_time_ms=20.0,
            latency_ms=latency,
        )


def test_invalid_finish_reason_rejected():
    with pytest.raises(ValidationError):
        create_result(finish_reason="unknown")


def test_unknown_fields_rejected():
    with pytest.raises(ValidationError):
        create_result(unexpected_field="invalid")


def test_assignment_validation():
    result = create_result()

    with pytest.raises(ValidationError):
        result.metrics.output_tokens = -10

    assert result.metrics.output_tokens == 200


def test_computed_fields_in_serialization():
    result = create_result()

    data = result.model_dump()

    assert data["metrics"]["total_tokens"] == 300
    assert data["metrics"]["tokens_per_second"] == 200.0


def test_request_id_is_preserved():
    request_id = uuid4()

    result = create_result(request_id=request_id)

    assert result.request_id == request_id


def test_generation_time_cannot_exceed_latency():
    with pytest.raises(
        ValidationError,
        match="Combined prefill and generation time cannot exceed total latency",
    ):
        create_metrics(
            prefill_time_ms=50.0,
            generation_time_ms=200.0,
            latency_ms=100.0,
        )
