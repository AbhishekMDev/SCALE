import pytest

from scale.inference.backend import PrefillOutput
from scale.inference.demo_backend import DemoInferenceBackend, DemoPrefillState
from scale.inference.orchestrator import InferenceOrchestrator
from scale.inference.request import InferenceRequest
from scale.inference.result import FinishReason


@pytest.fixture
def backend() -> DemoInferenceBackend:
    return DemoInferenceBackend()


@pytest.fixture
def inference_request() -> InferenceRequest:
    return InferenceRequest(
        model_name="demo-model",
        prompt="Explain transformer attention",
        max_new_tokens=10,
    )


def test_prefill_processes_prompt_tokens(
    backend: DemoInferenceBackend,
    inference_request: InferenceRequest,
) -> None:
    output = backend.prefill(inference_request)

    assert output.input_tokens == 3
    assert isinstance(output.state, DemoPrefillState)
    assert output.state.prompt_tokens == (
        "Explain",
        "transformer",
        "attention",
    )


def test_prefill_initializes_cache_with_prompt_tokens(
    backend: DemoInferenceBackend,
    inference_request: InferenceRequest,
) -> None:
    output = backend.prefill(inference_request)

    assert output.state.cached_tokens == [
        "Explain",
        "transformer",
        "attention",
    ]
    assert output.state.generated_tokens == []


def test_decode_appends_generated_tokens_to_cache(
    backend: DemoInferenceBackend,
    inference_request: InferenceRequest,
) -> None:
    prefill_output = backend.prefill(inference_request)

    decode_output = backend.decode(inference_request, prefill_output)
    state = prefill_output.state

    assert len(state.generated_tokens) == decode_output.output_tokens
    assert state.cached_tokens == [
        *state.prompt_tokens,
        *state.generated_tokens,
    ]
    assert state.decode_steps == decode_output.output_tokens


def test_decode_respects_max_new_tokens(
    backend: DemoInferenceBackend,
) -> None:
    request = InferenceRequest(
        model_name="demo-model",
        prompt="Explain transformer attention",
        max_new_tokens=5,
    )
    prefill_output = backend.prefill(request)

    output = backend.decode(request, prefill_output)

    assert output.output_tokens == 5
    assert output.finish_reason == FinishReason.LENGTH


def test_decode_returns_stop_when_response_finishes(
    backend: DemoInferenceBackend,
) -> None:
    request = InferenceRequest(
        model_name="demo-model",
        prompt="Explain attention",
        max_new_tokens=100,
    )
    prefill_output = backend.prefill(request)

    output = backend.decode(request, prefill_output)

    assert output.finish_reason == FinishReason.STOP


def test_decode_rejects_invalid_prefill_state(
    backend: DemoInferenceBackend,
    inference_request: InferenceRequest,
) -> None:
    invalid_output = PrefillOutput(
        input_tokens=3,
        state="invalid-state",
    )

    with pytest.raises(TypeError, match="Invalid prefill state"):
        backend.decode(inference_request, invalid_output)


def test_demo_backend_integrates_with_orchestrator(
    backend: DemoInferenceBackend,
    inference_request: InferenceRequest,
) -> None:
    orchestrator = InferenceOrchestrator(backend)

    result = orchestrator.execute(inference_request)

    assert result.request_id == inference_request.request_id
    assert result.model_name == inference_request.model_name

    assert result.generated_text == ("This is a demonstration of autoregressive token generation.")
    assert result.finish_reason == FinishReason.STOP

    assert result.metrics.input_tokens == 3
    assert result.metrics.output_tokens == 8
    assert result.metrics.total_tokens == 11

    assert result.metrics.prefill_time_ms >= 0
    assert result.metrics.generation_time_ms >= 0
    assert result.metrics.latency_ms >= 0
