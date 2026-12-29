from collections.abc import Callable
from dataclasses import dataclass, field

from scale.inference.backend import DecodeOutput, PrefillOutput
from scale.inference.request import InferenceRequest
from scale.inference.result import FinishReason


@dataclass(slots=True)
class DemoPrefillState:
    """Maintains the simulated token cache between prefill and decode."""

    prompt_tokens: tuple[str, ...]
    cached_tokens: list[str] = field(default_factory=list)
    generated_tokens: list[str] = field(default_factory=list)
    decode_steps: int = 0


class DemoInferenceBackend:
    """Demonstrates autoregressive inference without loading a real model.

    Uses whitespace-separated words as demonstration tokens.
    The cached_tokens collection simulates the role of a KV cache.
    """

    def prefill(self, request: InferenceRequest) -> PrefillOutput:
        """Process the complete input prompt and initialize the cache."""

        prompt_tokens = tuple(request.prompt.split())

        state = DemoPrefillState(
            prompt_tokens=prompt_tokens,
            cached_tokens=list(prompt_tokens),
        )

        return PrefillOutput(
            input_tokens=len(prompt_tokens),
            state=state,
        )

    def decode(
        self,
        request: InferenceRequest,
        prefill_output: PrefillOutput,
        on_token: Callable[[str, DemoPrefillState], None] | None = None,
    ) -> DecodeOutput:
        """Generate output tokens sequentially using the existing cache."""

        state = prefill_output.state

        if not isinstance(state, DemoPrefillState):
            raise TypeError("Invalid prefill state supplied to decode")

        response_tokens = ("This is a demonstration of autoregressive token generation.").split()

        generated_tokens = response_tokens[: request.max_new_tokens]

        for token in generated_tokens:
            state.generated_tokens.append(token)
            state.cached_tokens.append(token)
            state.decode_steps += 1

            if on_token is not None:
                on_token(token, state)

        finish_reason = (
            FinishReason.LENGTH
            if len(generated_tokens) < len(response_tokens)
            else FinishReason.STOP
        )

        return DecodeOutput(
            generated_text=" ".join(generated_tokens),
            output_tokens=len(generated_tokens),
            finish_reason=finish_reason,
        )
