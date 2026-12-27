SCALE — Inference Lifecycle State Machine
Document type: Specification
Scope: Inference request lifecycle
Status: Initial model
Owner: SCALE


Table of Contents
Purpose
Core Concept: State Machine
Lifecycle Stat
State Meanings
Allowed Transitions
Invalid Transitions
Transition Diagram
Why the State Machine Matters
Implementation Direction
Relationship to SCALE Metrics
Scope Boundary

1. Purpose
This document defines the lifecycle states for a SCALE inference request and the rules governing transitions between them.

An LLM inference request moves through a sequence of execution stages. Modeling that sequence as a state machine:

Makes the lifecycle explicit.

Prevents invalid transitions.

Gives SCALE a consistent way to track progress, failures, and performance measurements.

2. Core Concept: State Machine
A state machine is a model in which an entity:

Occupies exactly one state at a time, and

Moves between states only through defined transitions.

For SCALE inference requests, the state machine answers questions such as:

Question	                    Answered by
Has the request been received?	CREATED
Has prompt processing started?	PREFILL
Is token generation in progress?DECODE
Has generation completed successfully?COMPLETED
Did the request fail, and from which stage?	FAILED + failure stage
This matters because inference execution is ordered:

A request must not decode tokens before prefill completes.

A completed request must not return to an earlier execution state.

3. Lifecycle States
State	Meaning
CREATED	The inference request has been received and accepted for processing.
PREFILL	The model is processing the input prompt and building the initial inference context.
DECODE	The model is generating output tokens.
COMPLETED	The requested generation finished successfully.
FAILED	The inference request failed before reaching COMPLETED.
Terminal states: COMPLETED, FAILED

4. State Meanings
4.1 CREATED
The request exists, but model execution has not started.

Useful for:

Validating the request.

Assigning identifiers.

Recording arrival time.

Preparing execution context.

4.2 PREFILL
The inference engine is processing the input prompt.

During prefill, the system prepares the model context required for generation. Performance measurements such as Time to First Token (TTFT) are closely related to this stage.

4.3 DECODE
The model is producing output tokens after prefill completes.

This state represents the main token-generation loop. Metrics such as Inter-Token Latency (ITL), throughput, and end-to-end latency are primarily observed here.

4.4 COMPLETED
The request finished successfully.

COMPLETED is a terminal state. A completed request must not transition back to PREFILL, DECODE, or any other execution state.

4.5 FAILED
The request could not complete successfully.

FAILED is also a terminal state for that request instance. Failures should preserve the stage in which the failure occurred so diagnostics and reports can identify whether prefill or decode failed.

5. Allowed Transitions
From State	To State	Condition
CREATED	PREFILL	Request validation succeeds and inference execution begins.
CREATED	FAILED	Request cannot start because of invalid input, configuration, or runtime failure.
PREFILL	DECODE	Prompt processing completes successfully and generation can begin.
PREFILL	FAILED	Prefill fails due to model, runtime, resource, or request errors.
DECODE	COMPLETED	The requested generation finishes successfully.
DECODE	FAILED	Token generation fails before completion.
COMPLETED	—	Terminal state. No outgoing transitions.
FAILED	—	Terminal state. No outgoing transitions for the same request instance.

6. Invalid Transitions
The following transitions must be rejected:
COMPLETED → PREFILL
COMPLETED → DECODE
COMPLETED → FAILED
FAILED → PREFILL
FAILED → DECODE
FAILED → COMPLETED
DECODE → PREFILL
PREFILL → COMPLETED without entering DECODE
Any transition that skips a required earlier stage
Note: If a request must be retried after failure, the retry should be modeled as a new request or an explicitly defined recovery flow — not as a silent backward move of the same request through the lifecycle.

7. Transition Diagram

![Inference lifecycle state machine](assets/inference-lifecycle.png)

The diagram is intentionally simplified. The authoritative rules are the allowed-transition table in §5.

8. Why the State Machine Matters
8.1 Correctness
Prevents impossible execution paths, such as generating tokens before prompt processing completes.

8.2 Observability
Each transition can be logged with timestamps, supporting latency analysis and identifying where time is spent.

8.3 Failure Diagnosis
Recording the transition into FAILED preserves the lifecycle stage that caused the failure.

8.4 Benchmark Integrity
SCALE measures inference performance. A well-defined lifecycle ensures benchmark measurements correspond to known execution stages rather than ambiguous request states.

8.5 Extensibility
Future states — cancellation, queueing, retry, backend handoff — can be added without changing the basic request lifecycle model.

9. Implementation Direction
The Python implementation should represent lifecycle states explicitly, for example with an enum:

python
class InferenceState(Enum):
    CREATED = "CREATED"
    PREFILL = "PREFILL"
    DECODE = "DECODE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
Transition logic should:

Accept only transitions defined in the allowed-transition table.

Reject invalid transitions with a specific exception.

Record the previous state, new state, timestamp, and failure reason when applicable.

Keep COMPLETED and FAILED terminal unless a separate retry mechanism is introduced.

Avoid coupling lifecycle rules to a specific inference backend.

10. Relationship to SCALE Metrics
The lifecycle states align with SCALE's performance focus:
Lifecycle Stage	Relevant Metrics
CREATED	Request arrival time, queue wait time (if added later)
PREFILL	Time to First Token, prompt-processing latency
DECODE	Inter-Token Latency, token throughput, generation latency
COMPLETED	End-to-end latency, successful request count
FAILED	Failure rate, failure stage, error classification
11. Scope Boundary
This document defines the initial lifecycle model only.

It does not yet define:

Cancellation behavior

Retry policy

Queueing states

Multi-request batching states

Backend-specific execution details

Those behaviors should be introduced only when required by implementation needs and documented as extensions to this model.