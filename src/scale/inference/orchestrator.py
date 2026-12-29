from time import perf_counter_ns

from scale.inference.backend import InferenceBackend
from scale.inference.context import InferenceContext
from scale.inference.lifecycle import InferencePhase
from scale.inference.metrics import InferenceMetrics
from scale.inference.request import InferenceRequest
from scale.inference.result import InferenceResult


class InferenceExecutionError(RuntimeError):
    """Exception raised when an inference execution fails."""

    def __init__(self, context: InferenceContext) -> None:
        phase = context.lifecycle.current_phase.value
        super().__init__(
            f"Inference request {context.request.request_id} failed during phase: {phase}"
        )
        self.context = context


class InferenceOrchestrator:
    """Coordinates inference execution across request lifecycle phases."""

    def __init__(self, backend: InferenceBackend) -> None:
        self._backend = backend

    def execute(self, request: InferenceRequest) -> InferenceResult:
        """
        Execute an inference request using the configured backend.

        Args:
            request: The inference request to execute

        Returns:
            The validated inference result

        Raises:
            InferenceExecutionError: If the execution fails
        """
        execution_start = perf_counter_ns()
        context = InferenceContext(request=request)
        try:
            # start execution.
            context.start()
            # process the input prompt
            prefill_start = perf_counter_ns()
            prefill_output = self._backend.prefill(request)
            prefill_end = perf_counter_ns()
            # begin the token generations
            context.begin_decode()
            generation_start = perf_counter_ns()
            decode_output = self._backend.decode(request, prefill_output)
            generations_end = perf_counter_ns()
            # construct validate infernce result.
            execution_end = perf_counter_ns()
            metrics = InferenceMetrics(
                input_tokens=prefill_output.input_tokens,
                output_tokens=decode_output.output_tokens,
                prefill_time_ms=(prefill_end - prefill_start) / 1_000_000,
                generation_time_ms=(generations_end - generation_start) / 1_000_000,
                latency_ms=(execution_end - execution_start) / 1_000_000,
            )
            result = InferenceResult(
                request_id=request.request_id,
                model_name=request.model_name,
                generated_text=decode_output.generated_text,
                finish_reason=decode_output.finish_reason,
                metrics=metrics,
            )
            # marks executions as complete
            context.complete()
            return result
        except Exception as exc:
            # preserve the failure state and the original exceptions
            if context.lifecycle.current_phase not in {
                InferencePhase.COMPLETED,
                InferencePhase.FAILED,
            }:
                context.fail()
            raise InferenceExecutionError(context) from exc
