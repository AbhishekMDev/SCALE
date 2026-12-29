from dataclasses import dataclass
from typing import Protocol

from scale.inference.request import InferenceRequest
from scale.inference.result import FinishReason


@dataclass(frozen=True, slots=True)
class PrefillOutput:
    """Stores the outputs of prompt processing during the prefill phase.

    Contains the number of input tokens processed and the intermediate
    execution state required by the decode phase to generate new tokens.
    """

    input_tokens: int
    state: object


@dataclass(frozen=True, slots=True)
class DecodeOutput:
    """Stores the outputs of token generation during the decode phase.

    Contains the generated text, the number of output tokens produced,
    and the reason why generation terminated.
    """

    generated_text: str
    output_tokens: int
    finish_reason: FinishReason


class InferenceBackend(Protocol):
    """Contract for interchangeable inference backends"""

    def prefill(self, request: InferenceRequest) -> PrefillOutput:
        """Process the input prompt and return initial state for decoding."""
        ...

    def decode(self, request: InferenceRequest, prefill_output: PrefillOutput) -> DecodeOutput:
        """Generate the next token based on the current state."""
        ...
