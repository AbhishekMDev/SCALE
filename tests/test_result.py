from uuid import uuid4

import pytest
from pydantic import ValidationError

from scale.inference.result import FinishReason, InferenceResult


def create_result():
    return InferenceResult(
        request_id=uuid4(),
        model_name="llama-3",
        generated_text="Transformer attention explained.",
        input_tokens=100,
        output_tokens=200,
        finish_reason=FinishReason.STOP,
        latency_ms=1500.0,
        generation_time_ms=1000.0,
    )


def test_valid_inference_result():
    """Verifies that a valid InferenceResult preserves its core fields."""
    result = create_result()

    assert result.model_name == "llama-3"
    assert result.generated_text == "Transformer attention explained."
    assert result.finish_reason == FinishReason.STOP


def test_total_tokens_calculation():
    """Verifies that total_tokens sums input and output token counts."""
    result = create_result()

    assert result.total_tokens == 300


def test_tokens_per_second_calculation():
    """Verifies that tokens_per_second computes output tokens over generation time."""
    result = create_result()

    assert result.tokens_per_second == 200.0


def test_zero_generation_time_returns_none():
    """Verifies that tokens_per_second returns None when generation time is zero."""
    result = create_result()
    result.generation_time_ms = 0.0

    assert result.tokens_per_second is None


@pytest.mark.parametrize("token_count", [-1, -100])
def test_negative_token_counts_rejected(token_count):
    """Verifies that negative token counts are rejected by validation."""
    with pytest.raises(ValidationError):
        InferenceResult(
            request_id=uuid4(),
            model_name="llama-3",
            generated_text="Test",
            input_tokens=token_count,
            output_tokens=100,
            finish_reason=FinishReason.STOP,
            latency_ms=100.0,
            generation_time_ms=50.0,
        )


@pytest.mark.parametrize("latency", [-1.0, float("nan"), float("inf")])
def test_invalid_latency_rejected(latency):
    """Verifies that negative, NaN, or infinite latency values are rejected."""
    with pytest.raises(ValidationError):
        InferenceResult(
            request_id=uuid4(),
            model_name="llama-3",
            generated_text="Test",
            input_tokens=10,
            output_tokens=20,
            finish_reason=FinishReason.STOP,
            latency_ms=latency,
            generation_time_ms=50.0,
        )


def test_invalid_finish_reason_rejected():
    """Verifies that an unknown finish_reason string is rejected."""
    with pytest.raises(ValidationError):
        InferenceResult(
            request_id=uuid4(),
            model_name="llama-3",
            generated_text="Test",
            input_tokens=10,
            output_tokens=20,
            finish_reason="unknown",
            latency_ms=100.0,
            generation_time_ms=50.0,
        )


def test_unknown_fields_rejected():
    """Verifies that extra fields are rejected by the model configuration."""
    with pytest.raises(ValidationError):
        InferenceResult(
            request_id=uuid4(),
            model_name="llama-3",
            generated_text="Test",
            input_tokens=10,
            output_tokens=20,
            finish_reason=FinishReason.STOP,
            latency_ms=100.0,
            generation_time_ms=50.0,
            unexpected_field="invalid",
        )


def test_assignment_validation():
    """Verifies that assigning an invalid value after creation is rejected."""
    result = create_result()

    with pytest.raises(ValidationError):
        result.output_tokens = -10

    assert result.output_tokens == 200


def test_computed_fields_in_serialization():
    """Verifies that computed fields are included in model serialization."""
    result = create_result()

    data = result.model_dump()

    assert data["total_tokens"] == 300
    assert data["tokens_per_second"] == 200.0


def test_request_id_is_preserved():
    """Verifies that the provided request_id is preserved on the result."""
    request_id = uuid4()

    result = InferenceResult(
        request_id=request_id,
        model_name="llama-3",
        generated_text="Test",
        input_tokens=10,
        output_tokens=20,
        finish_reason=FinishReason.STOP,
        latency_ms=100.0,
        generation_time_ms=50.0,
    )
    assert result.request_id == request_id


def test_generation_time_cannot_exceed_latency():
    """Verifies that generation time cannot exceed total request latency."""

    with pytest.raises(
        ValidationError, match="Generation time cannot exceed total request latency"
    ):
        InferenceResult(
            request_id=uuid4(),
            model_name="llama-3",
            generated_text="Test",
            input_tokens=10,
            output_tokens=20,
            finish_reason=FinishReason.STOP,
            latency_ms=100.0,
            generation_time_ms=200.0,
        )
