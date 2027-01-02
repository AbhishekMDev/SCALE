# SCALE — Request Telemetry Model

**Document Type:** Component Specification  
**Component:** Request Telemetry  
**Status:** Initial Implementation Completed  
**Implementation:** src/scale/workload/telemetry.py  
**Tests:** tests/unit/test_telemetry.py

---

## 1. Purpose

The Request Telemetry component defines a standardized representation of an individual inference request's execution information.

It captures the information required to understand workload characteristics, including:

- Which model handled the request.
- When the request arrived.
- When the request finished.
- How many input tokens it processed.
- How many output tokens it generated.
- Whether the request is running, completed, or failed.

This component provides the request-level data foundation for historical workload profiling.

## 2. Core Design

SCALE uses `RequestTelemetry` to represent an individual request independently of the inference backend.

The model stores normalized telemetry rather than executing inference or collecting measurements itself.

The initial implementation supports three request statuses:

| Status | Meaning |
|--------|---------|
| `RUNNING` | Request has arrived but has not finished. |
| `COMPLETED` | Request finished successfully. |
| `FAILED` | Request execution failed. |

These statuses describe request execution, not the inference lifecycle phases.

## 3. Data Model

### 3.1 RequestStatus

The `RequestStatus` enum is defined using Python's `StrEnum`.

```python
class RequestStatus(StrEnum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
```

It ensures that request status values remain consistent across the workload profiling system.

### 3.2 RequestTelemetry

The `RequestTelemetry` Pydantic model represents one inference request.

| Field | Type | Description |
|-------|------|-------------|
| `request_id` | `UUID` | Unique identifier for the request. |
| `model_name` | `str` | Model associated with the request. |
| `arrival_time` | `datetime` | Time when the request arrived. |
| `finished_at` | `datetime` or `None` | Time when execution finished. |
| `input_tokens` | `int` or `None` | Number of input tokens. |
| `output_tokens` | `int` or `None` | Number of generated output tokens. |
| `status` | `RequestStatus` | Current execution status. |

Token counts are optional because a running or failed request may not have complete token measurements.

`max_new_tokens` from an inference request is a generation limit, not the actual number of output tokens. `output_tokens` represents the measured output count.

## 4. Validation Rules

The model uses Pydantic validation to protect telemetry consistency.

### 4.1 Model Configuration

The implementation enables:

- `extra="forbid"`: Rejects unexpected fields.
- `validate_assignment=True`: Validates field assignments after model creation.
- `str_strip_whitespace=True`: Removes leading and trailing whitespace from string fields.

### 4.2 Field Constraints

- `request_id` must be a UUID.
- `model_name` must contain between 1 and 256 characters after whitespace stripping.
- `input_tokens` cannot be negative.
- `output_tokens` cannot be negative.

### 4.3 Timestamp Validation

Both timestamps, when provided, must be timezone-aware.

A completion timestamp cannot precede the arrival timestamp.

This ensures that request execution intervals are chronologically valid.

### 4.4 Status Consistency

The following rules apply:

| Status | `finished_at` | Token measurements |
|--------|---------------|---------------------|
| `RUNNING` | Must be `None` | Optional |
| `COMPLETED` | Required | Optional |
| `FAILED` | Required | Optional |

The model does not require token counts for completed or failed requests. This allows incomplete measurements to be represented without inventing values.

## 5. Example Request Records

### 5.1 Running Request

```python
RequestTelemetry(
    request_id=request_id,
    model_name="model-a",
    arrival_time=arrival_time,
    status=RequestStatus.RUNNING,
)
```

The request has arrived, but its execution has not finished.

### 5.2 Completed Request

```python
RequestTelemetry(
    request_id=request_id,
    model_name="model-a",
    arrival_time=arrival_time,
    finished_at=finished_at,
    input_tokens=512,
    output_tokens=128,
    status=RequestStatus.COMPLETED,
)
```

The request finished successfully, and token measurements are available.

### 5.3 Failed Request

```python
RequestTelemetry(
    request_id=request_id,
    model_name="model-a",
    arrival_time=arrival_time,
    finished_at=finished_at,
    status=RequestStatus.FAILED,
)
```

The request failed. Token measurements are unavailable in this example.

## 6. Historical Workload Analysis

`RequestTelemetry` is designed to support historical workload analysis.

Given a collection of request records, a future `WorkloadProfiler` can derive:

- Total request count.
- Per-model request distribution.
- Input and output token distributions.
- Request arrival rate.
- Request execution duration.
- Average and peak concurrency.
- Failed request count and failure rate.

For concurrency analysis, each request's execution interval is represented by:

```
[arrival_time, finished_at]
```

Running requests do not yet have a complete execution interval. The initial historical profiler must define how incomplete records are handled.

Requests that overlap an observation window must be considered when calculating concurrency, including requests that arrived before the window began but remained active during it.

## 7. Relationship to Other SCALE Components

| Component | Responsibility |
|-----------|----------------|
| `InferenceRequest` | Defines the input submitted for inference. |
| `InferenceLifecycle` | Tracks inference execution phases. |
| `RequestTelemetry` | Stores normalized request-level execution information. |
| `WorkloadProfiler` | Will aggregate request records into workload characteristics. |
| Benchmark Engine | Will execute controlled performance experiments. |
| Performance Analyzer | Will analyze measured performance results. |

`RequestTelemetry` does not replace `InferenceRequest` or `InferenceLifecycle`.

Each component has a separate responsibility.

## 8. Current Scope and Limitations

The initial implementation:

- Defines request-level telemetry.
- Validates request identifiers, model names, timestamps, token counts, and status consistency.
- Supports running, completed, and failed request records.
- Allows missing token measurements.

It does not currently:

- Collect telemetry from an inference backend.
- Automatically update request status.
- Record individual token-generation timestamps.
- Store failure reasons or error classifications.
- Calculate concurrency or request arrival rates.
- Aggregate records into workload profiles.
- Provide live telemetry ingestion.

These capabilities belong to future components or extensions.

## 9. Testing

Unit tests are maintained in:

`tests/unit/test_telemetry.py`

The tests cover:

- Running request validation.
- Completed request validation.
- Failed request validation.
- Negative token-count rejection.
- Timezone-aware timestamp requirements.
- Chronological timestamp consistency.
- Running request completion-time restrictions.
- Terminal request completion-time requirements.

## 10. Future Extension Direction

The `RequestTelemetry` model provides the foundation for the `WorkloadProfiler`.

Future extensions may introduce:

- Backend-specific telemetry adapters.
- Historical trace ingestion.
- Live request telemetry ingestion.
- More detailed failure information.
- Token-generation timing data.
- Additional workload dimensions when justified by real profiling requirements.

Extensions should preserve the normalized, backend-independent design of the core telemetry model.

---

**Document Maintenance:** Update this specification whenever the `RequestTelemetry` implementation or its validation rules change.

