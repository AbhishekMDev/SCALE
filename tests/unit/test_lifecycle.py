import pytest

from scale.inference.lifecycle import InferenceLifecycle, InferencePhase


def test_initial_phase_is_created():
    lifecycle = InferenceLifecycle()

    assert lifecycle.current_phase == InferencePhase.CREATED


def test_valid_transition():
    lifecycle = InferenceLifecycle()

    lifecycle.transition_to(InferencePhase.PREFILL)

    assert lifecycle.current_phase == InferencePhase.PREFILL


def test_complete_inference_lifecycle():
    lifecycle = InferenceLifecycle()

    lifecycle.transition_to(InferencePhase.PREFILL)
    lifecycle.transition_to(InferencePhase.DECODE)
    lifecycle.transition_to(InferencePhase.COMPLETED)

    assert lifecycle.current_phase == InferencePhase.COMPLETED


def test_invalid_transition_raises_error():
    lifecycle = InferenceLifecycle()

    with pytest.raises(ValueError, match="created -> completed"):
        lifecycle.transition_to(InferencePhase.COMPLETED)


def test_failed_phase_is_terminal():
    lifecycle = InferenceLifecycle()

    lifecycle.transition_to(InferencePhase.FAILED)

    with pytest.raises(ValueError):
        lifecycle.transition_to(InferencePhase.PREFILL)

    assert lifecycle.current_phase == InferencePhase.FAILED
