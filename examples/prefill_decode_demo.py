from scale.inference.demo_backend import DemoInferenceBackend, DemoPrefillState
from scale.inference.request import InferenceRequest


def display_generated_token(token: str, state: DemoPrefillState) -> None:
    """Display each generated token and the updated simulated cache."""
    print(f"Step {state.decode_steps}: generated '{token}'")
    print(f"cache size: {len(state.cached_tokens)}")
    print("-" * 50)


def main() -> None:
    backend = DemoInferenceBackend()
    request = InferenceRequest(
        model_name="demo-model",
        prompt="Explain how transformer attention works",
        max_new_tokens=20,
    )

    print("=================== INFERENCE REQUEST =====================")
    print(f"Model: {request.model_name}")
    print(f"Prompt: {request.prompt}")

    # Prefill phase
    print("\n=================== PREFILL PHASE =====================")
    prefill_output = backend.prefill(request)
    state = prefill_output.state

    print(f"input tokens: {prefill_output.input_tokens}")
    print(f"Prompt tokens: {state.prompt_tokens}")
    print(f"Initial cache size: {len(state.cached_tokens)}")

    # Decode phase
    print("\n=================== DECODE PHASE =====================")
    decode_output = backend.decode(
        request,
        prefill_output,
        on_token=display_generated_token,
    )

    print("\n=================== FINAL STATE =====================")
    print(f"Generated text: {decode_output.generated_text}")
    print(f"output tokens: {decode_output.output_tokens}")
    print(f"Finish reason: {decode_output.finish_reason.value}")
    print(f"Final cache size: {len(state.cached_tokens)}")


if __name__ == "__main__":
    main()
