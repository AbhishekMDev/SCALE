# SCALE — Inference Lifecycle State Machine

**Document Type:** Technical Specification
**Component:** Inference Lifecycle
**Status:** Initial Implementation Completed
**Scope:** Inference request execution lifecycle
**Owner:** SCALE

---

## 1. Purpose

This document defines the lifecycle states of an inference request in SCALE and the rules governing transitions between those states.

An inference request progresses through multiple execution stages. SCALE represents this progression using a finite state machine.

The state machine provides:

- Explicit request execution states.
- Validation of allowed state transitions.
- Prevention of invalid execution paths.
- A consistent foundation for future observability and performance analysis.
- Backend-independent lifecycle management.

The lifecycle is designed to remain independent of specific model architectures and inference backends.

## 2. Core Concept: State Machine

A state machine is a computational model in which an entity:

1. Occupies exactly one state at a time.
2. Transitions between states only through explicitly defined rules.
3. Cannot perform transitions that violate its defined execution flow.

For SCALE, the state machine represents the execution progress of an individual inference request.

It answers questions such as:

| Question | State |
|---|---|
| Has the request been created? | CREATED |
| Is prompt processing underway? | PREFILL |
| Is token generation underway? | DECODE |
| Has generation completed successfully? | COMPLETED |
| Has execution failed? | FAILED |

The lifecycle enforces the ordering of inference execution.

For example:

- A request cannot enter DECODE before PREFILL.
- A request cannot transition directly from PREFILL to COMPLETED.
- A completed request cannot return to an earlier state.
- A failed request cannot resume execution through an ordinary state transition.

## 3. Lifecycle States

SCALE currently defines five lifecycle states.

| State | Description |
|---|---|
| CREATED | The inference request has been created and is awaiting execution. |
| PREFILL | The model processes the input prompt and prepares the inference context. |
| DECODE | The model generates output tokens. |
| COMPLETED | The inference request finishes successfully. |
| FAILED | The inference request terminates unsuccessfully. |

### Terminal States

The following states are terminal:

- COMPLETED
- FAILED

Once a request reaches either terminal state, no further lifecycle transitions are permitted.

## 4. Detailed State Definitions

### 4.1 CREATED

The request has been initialized but inference execution has not started.

Typical activities:

- Request initialization.
- Request identification.
- Input validation.
- Execution preparation.

### 4.2 PREFILL

The inference backend processes the input prompt.

During this phase, the model processes input tokens and prepares the context required for autoregressive generation.

Related performance concepts:

- Prompt processing latency.
- Time to First Token (TTFT).

### 4.3 DECODE

The inference backend generates output tokens using the prepared context.

This stage represents autoregressive token generation.

Related performance concepts:

- Inter-Token Latency (ITL).
- Time Per Output Token (TPOT).
- Generation throughput.

### 4.4 COMPLETED

The inference request has finished successfully.

This is a terminal state.

No transition from COMPLETED to another lifecycle state is allowed.

### 4.5 FAILED

The inference request has terminated unsuccessfully.

Possible failure sources include:

- Invalid execution input.
- Model execution errors.
- Backend failures.
- Resource-related failures.
- Runtime exceptions.

This is a terminal state for the current request instance.

A retry should be represented as a new request or handled through a separately defined retry mechanism.

## 5. Allowed State Transitions

The initial SCALE lifecycle defines the following transitions.

| Current State | Next State | Condition |
|---|---|---|
| CREATED | PREFILL | Inference execution begins. |
| CREATED | FAILED | Request execution cannot begin. |
| PREFILL | DECODE | Prompt processing completes successfully. |
| PREFILL | FAILED | Prompt processing fails. |
| DECODE | COMPLETED | Generation finishes successfully. |
| DECODE | FAILED | Generation fails. |

COMPLETED and FAILED have no outgoing transitions.

## 6. Invalid State Transitions

The following transitions must be rejected:

| Current State | Invalid Next State |
|---|---|
| COMPLETED | PREFILL, DECODE, FAILED |
| FAILED | PREFILL, DECODE, COMPLETED |
| DECODE | PREFILL |
| PREFILL | COMPLETED |

Any transition not explicitly defined in the allowed-transition rules is invalid.

The implementation rejects invalid transitions using `ValueError`.

## 7. State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> CREATED

    CREATED --> PREFILL
    CREATED --> FAILED

    PREFILL --> DECODE
    PREFILL --> FAILED

    DECODE --> COMPLETED
    DECODE --> FAILED

    COMPLETED --> [*]
    FAILED --> [*]
```

The diagram represents the initial lifecycle model. The allowed-transition table remains the authoritative specification.

## 8. Implementation in SCALE

The lifecycle implementation is located at:

`src/scale/inference/lifecycle.py`

The implementation uses Python's `StrEnum` to represent lifecycle phases.

The defined states are:

- `CREATED`
- `PREFILL`
- `DECODE`
- `COMPLETED`
- `FAILED`

### 8.1 Transition Validation

The lifecycle implementation validates transitions against the allowed-transition rules.

A valid transition updates the current lifecycle phase.

An invalid transition raises `ValueError`.

### 8.2 Terminal-State Protection

COMPLETED and FAILED are terminal states.

The implementation prevents further transitions from these states.

### 8.3 Backend Independence

The lifecycle state machine does not perform model execution.

It does not depend on a specific:

- Model architecture.
- Tokenizer.
- Inference framework.
- GPU vendor.
- Inference backend.

Its responsibility is limited to managing and validating request execution phases.

## 9. Relationship to SCALE Performance Metrics

Lifecycle phases provide useful execution context for future performance measurement.

| Lifecycle Phase | Related Performance Concepts |
|---|---|
| CREATED | Request arrival and queue waiting time |
| PREFILL | Prompt processing latency and TTFT |
| DECODE | ITL, TPOT and generation throughput |
| COMPLETED | End-to-end latency and successful request count |
| FAILED | Failure rate and failure classification |

Important distinction:

The lifecycle state machine defines execution phases. It does not independently calculate or collect these performance metrics.

Dedicated metrics and profiling components are responsible for measurement.

## 10. Relationship to Other SCALE Components

The inference lifecycle is one part of the broader SCALE architecture.

| Component | Responsibility |
|---|---|
| InferenceRequest | Defines the input required for inference. |
| InferenceLifecycle | Manages and validates execution phases. |
| InferenceContext | Maintains request execution context. |
| InferenceBackend | Defines the backend execution interface. |
| InferenceOrchestrator | Coordinates inference execution. |
| InferenceMetrics | Handles inference-related measurements. |
| RequestTelemetry | Captures request-level workload information. |

These components have separate responsibilities and should not be tightly coupled.

## 11. Current Scope and Limitations

The initial lifecycle implementation provides:

- Explicit execution states.
- Allowed-transition validation.
- Invalid-transition rejection.
- Terminal-state protection.

The following capabilities are not yet implemented by the lifecycle state machine:

- Transition history.
- Per-transition timestamps.
- Failure-reason storage.
- Cancellation states.
- Queueing states.
- Retry policies.
- Backend-specific execution states.
- Multi-request batch lifecycle management.

These capabilities may be introduced through future architectural extensions.

## 12. Future Extension Direction

Future lifecycle extensions should preserve the existing state machine's correctness.

Potential extensions include:

- Request queueing and scheduling.
- Cancellation and timeout handling.
- Retry and recovery workflows.
- Transition event logging.
- Failure classification.
- Integration with workload and benchmark profiling.

Any new state or transition must be explicitly documented and covered by automated tests.

---

**Document Maintenance**

This specification must be updated whenever lifecycle behavior changes in the implementation.

The Python implementation and its automated tests are the authoritative sources for implemented behavior.
