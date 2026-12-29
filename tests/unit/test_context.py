import pytest

from scale.inference.context import InferenceContext
from scale.inference.lifecycle import InferencePhase
from scale.inference.request import InferenceRequest


def create_context():
    request = InferenceRequest(
        model_name="llama-3",
        prompt="Explain attention",
    )
    return InferenceContext(request=request)


def test_initial_context():
    context = create_context()

    assert context.lifecycle.current_phase == InferencePhase.CREATED
    assert context.started_at is None
    assert context.completed_at is None
    assert context.ended_at is None
    assert context.created_at.tzinfo is not None


def test_start_records_timestamp():
    context = create_context()

    context.start()

    assert context.lifecycle.current_phase == InferencePhase.PREFILL
    assert context.started_at is not None


def test_begin_decode():
    context = create_context()

    context.start()
    context.begin_decode()

    assert context.lifecycle.current_phase == InferencePhase.DECODE


def test_complete_records_timestamp():
    context = create_context()

    context.start()
    context.begin_decode()
    context.complete()

    assert context.lifecycle.current_phase == InferencePhase.COMPLETED
    assert context.completed_at is not None
    assert context.completed_at >= context.started_at
    assert context.ended_at == context.completed_at


def test_fail_records_failed_phase():
    context = create_context()

    context.start()
    context.fail()

    assert context.lifecycle.current_phase == InferencePhase.FAILED
    assert context.ended_at is not None
    assert context.completed_at is None


def test_contexts_have_independent_lifecycles():
    context_a = create_context()
    context_b = create_context()

    context_a.start()

    assert context_a.lifecycle.current_phase == InferencePhase.PREFILL
    assert context_b.lifecycle.current_phase == InferencePhase.CREATED


def test_invalid_completion_transition():
    context = create_context()

    with pytest.raises(ValueError):
        context.complete()

    assert context.lifecycle.current_phase == InferencePhase.CREATED
    assert context.completed_at is None
    assert context.ended_at is None
