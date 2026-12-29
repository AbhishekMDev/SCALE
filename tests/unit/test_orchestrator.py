import pytest
from pydantic import ValidationError

from scale.inference.backend import DecodeOutput, PrefillOutput
from scale.inference.lifecycle import InferencePhase
from scale.inference.orchestrator import (
    InferenceExecutionError,
    InferenceOrchestrator,
)
from scale.inference.request import InferenceRequest
from scale.inference.result import FinishReason


class FakeBackend:
    """Simulates a successful inference backend."""

    def prefill(self, request):
        return PrefillOutput(
            input_tokens=10,
            state={"prompt_processed": True},
        )

    def decode(self, request, prefill_output):
        assert prefill_output.state["prompt_processed"] is True

        return DecodeOutput(
            generated_text="Transformer attention explained.",
            output_tokens=20,
            finish_reason=FinishReason.STOP,
        )


class FailingPrefillBackend:
    """Simulates a backend failure during prefill."""

    def prefill(self, request):
        raise RuntimeError("Prefill failed")

    def decode(self, request, prefill_output):
        raise AssertionError("Decode must not execute")


class FailingDecodeBackend:
    """Simulates a backend failure during decode."""

    def prefill(self, request):
        return PrefillOutput(
            input_tokens=10,
            state=None,
        )

    def decode(self, request, prefill_output):
        raise RuntimeError("Decode failed")


class InvalidOutputBackend:
    """Simulates a backend returning invalid output metadata."""

    def prefill(self, request):
        return PrefillOutput(
            input_tokens=10,
            state=None,
        )

    def decode(self, request, prefill_output):
        return DecodeOutput(
            generated_text="Test",
            output_tokens=-1,
            finish_reason=FinishReason.STOP,
        )


def create_request():
    return InferenceRequest(
        model_name="llama-3",
        prompt="Explain Transformer attention",
    )


def test_successful_inference_execution():
    orchestrator = InferenceOrchestrator(
        backend=FakeBackend(),
    )

    result = orchestrator.execute(create_request())

    assert result.generated_text == "Transformer attention explained."
    assert result.metrics.input_tokens == 10
    assert result.metrics.output_tokens == 20
    assert result.metrics.total_tokens == 30
    assert result.finish_reason == FinishReason.STOP


def test_request_id_is_preserved():
    request = create_request()

    orchestrator = InferenceOrchestrator(
        backend=FakeBackend(),
    )

    result = orchestrator.execute(request)

    assert result.request_id == request.request_id


def test_latency_metrics_are_valid():
    orchestrator = InferenceOrchestrator(
        backend=FakeBackend(),
    )

    result = orchestrator.execute(create_request())

    assert result.metrics.latency_ms >= 0
    assert result.metrics.generation_time_ms >= 0
    assert result.metrics.generation_time_ms <= result.metrics.latency_ms


def test_prefill_failure_marks_context_failed():
    orchestrator = InferenceOrchestrator(
        backend=FailingPrefillBackend(),
    )

    with pytest.raises(InferenceExecutionError) as exc_info:
        orchestrator.execute(create_request())

    error = exc_info.value

    assert error.context.lifecycle.current_phase == InferencePhase.FAILED
    assert error.context.ended_at is not None
    assert error.context.completed_at is None
    assert isinstance(error.__cause__, RuntimeError)


def test_decode_failure_marks_context_failed():
    orchestrator = InferenceOrchestrator(
        backend=FailingDecodeBackend(),
    )

    with pytest.raises(InferenceExecutionError) as exc_info:
        orchestrator.execute(create_request())

    error = exc_info.value

    assert error.context.lifecycle.current_phase == InferencePhase.FAILED
    assert error.context.ended_at is not None
    assert error.context.completed_at is None
    assert isinstance(error.__cause__, RuntimeError)


def test_invalid_backend_output_marks_context_failed():
    orchestrator = InferenceOrchestrator(
        backend=InvalidOutputBackend(),
    )

    with pytest.raises(InferenceExecutionError) as exc_info:
        orchestrator.execute(create_request())

    error = exc_info.value

    assert error.context.lifecycle.current_phase == InferencePhase.FAILED
    assert isinstance(error.__cause__, ValidationError)


def test_orchestrator_supports_independent_requests():
    orchestrator = InferenceOrchestrator(
        backend=FakeBackend(),
    )

    request_a = create_request()
    request_b = create_request()

    result_a = orchestrator.execute(request_a)
    result_b = orchestrator.execute(request_b)

    assert result_a.request_id == request_a.request_id
    assert result_b.request_id == request_b.request_id
    assert result_a.request_id != result_b.request_id


def test_execution_error_includes_failed_phase():
    orchestrator = InferenceOrchestrator(
        backend=FailingPrefillBackend(),
    )

    with pytest.raises(InferenceExecutionError) as exc_info:
        orchestrator.execute(create_request())

    assert "failed during phase: failed" in str(exc_info.value)
