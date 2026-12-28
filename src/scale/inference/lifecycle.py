from enum import StrEnum


class InferencePhase(StrEnum):  # it defines the possible states.
    CREATED = "created"
    PREFILL = "prefill"
    DECODE = "decode"
    COMPLETED = "completed"
    FAILED = "failed"


ALLOWED_TRANSITIONS = {  # defines legal state changes.
    InferencePhase.CREATED: {
        InferencePhase.PREFILL,
        InferencePhase.FAILED,
    },
    InferencePhase.PREFILL: {
        InferencePhase.DECODE,
        InferencePhase.FAILED,
    },
    InferencePhase.DECODE: {
        InferencePhase.COMPLETED,
        InferencePhase.FAILED,
    },
    InferencePhase.COMPLETED: set(),
    InferencePhase.FAILED: set(),
}


class InferenceLifecycle:
    """Manages the state transitions of a single inference request."""

    def __init__(self) -> None:
        self._current_phase = InferencePhase.CREATED

    @property
    def current_phase(self) -> InferencePhase:
        return self._current_phase

    def transition_to(self, next_phase: InferencePhase) -> None:
        allowed = ALLOWED_TRANSITIONS[self._current_phase]
        if next_phase not in allowed:
            raise ValueError(
                f"Invalid transition: {self._current_phase.value} -> {next_phase.value}"
            )
        self._current_phase = next_phase
