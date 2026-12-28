import pytest
from pydantic import ValidationError

from scale.inference.request import InferenceRequest


def test_default_request_values():
    request = InferenceRequest(
        model_name="llama-3",
        prompt="Explain Transformer attention",
    )

    assert request.model_name == "llama-3"
    assert request.max_new_tokens == 256
    assert request.temperature == 0.7
    assert request.request_id is not None


def test_request_ids_are_unique():
    request_a = InferenceRequest(
        model_name="llama-3",
        prompt="Explain attention",
    )
    request_b = InferenceRequest(
        model_name="llama-3",
        prompt="Explain attention",
    )

    assert request_a.request_id != request_b.request_id


def test_custom_request_parameters():
    request = InferenceRequest(
        model_name="llama-3",
        prompt="Explain attention",
        max_new_tokens=512,
        temperature=0.5,
    )

    assert request.max_new_tokens == 512
    assert request.temperature == 0.5


@pytest.mark.parametrize("model_name", ["", "   "])
def test_empty_model_name_rejected(model_name):
    with pytest.raises(ValidationError):
        InferenceRequest(
            model_name=model_name,
            prompt="Explain attention",
        )


def test_empty_prompt_rejected():
    with pytest.raises(ValidationError):
        InferenceRequest(
            model_name="llama-3",
            prompt="",
        )


@pytest.mark.parametrize("token_limit", [0, -1, 8193])
def test_invalid_max_new_tokens_rejected(token_limit):
    with pytest.raises(ValidationError):
        InferenceRequest(
            model_name="llama-3",
            prompt="Explain attention",
            max_new_tokens=token_limit,
        )


@pytest.mark.parametrize("temperature", [-0.1, 2.1, float("nan"), float("inf")])
def test_invalid_temperature_rejected(temperature):
    with pytest.raises(ValidationError):
        InferenceRequest(
            model_name="llama-3",
            prompt="Explain attention",
            temperature=temperature,
        )


def test_unknown_fields_rejected():
    with pytest.raises(ValidationError):
        InferenceRequest(
            model_name="llama-3",
            prompt="Explain attention",
            unknown_parameter="unexpected",
        )


def test_assignment_validation():
    request = InferenceRequest(
        model_name="llama-3",
        prompt="Explain attention",
    )

    with pytest.raises(ValidationError):
        request.temperature = 3.0

    assert request.temperature == 0.7
