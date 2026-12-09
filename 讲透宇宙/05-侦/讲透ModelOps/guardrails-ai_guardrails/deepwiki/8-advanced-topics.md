<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 8 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-compatibility.yml](.github/workflows/cli-compatibility.yml)
- [.github/workflows/examples_check.yml](.github/workflows/examples_check.yml)
- [Makefile](Makefile)
- [guardrails/actions/reask.py](guardrails/actions/reask.py)
- [guardrails/classes/history/call.py](guardrails/classes/history/call.py)
- [guardrails/classes/history/call_inputs.py](guardrails/classes/history/call_inputs.py)
- [guardrails/classes/history/inputs.py](guardrails/classes/history/inputs.py)
- [guardrails/classes/history/iteration.py](guardrails/classes/history/iteration.py)
- [guardrails/classes/history/outputs.py](guardrails/classes/history/outputs.py)
- [guardrails/classes/llm/llm_response.py](guardrails/classes/llm/llm_response.py)
- [guardrails/classes/validation/validation_result.py](guardrails/classes/validation/validation_result.py)
- [guardrails/classes/validation/validator_logs.py](guardrails/classes/validation/validator_logs.py)
- [guardrails/classes/validation_outcome.py](guardrails/classes/validation_outcome.py)
- [guardrails/stores/context.py](guardrails/stores/context.py)
- [guardrails/utils/telemetry_utils.py](guardrails/utils/telemetry_utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [test_spec.rail](test_spec.rail)

</details>



This section covers advanced features and internal architecture for power users who need deep integration with Guardrails, performance tuning, observability, or detailed execution tracking. These topics are not required for basic usage but provide critical capabilities for production deployments and debugging complex validation scenarios.

For information about basic Guard usage and validation, see [Core Validation System](#2). For deployment and server configuration, see [CLI and Server](#5).

## Overview

Guardrails provides several advanced subsystems that extend beyond basic validation:

1. **History and Call Tracking** - Detailed execution history including token consumption, validator results, and serialization for persistence
2. **Telemetry and Tracing** - OpenTelemetry integration for distributed tracing and anonymous metrics collection
3. **Context Management** - Thread-safe state propagation using Python's `ContextVar` for async execution
4. **Text Processing Utilities** - Utility functions for text manipulation, chunking, sentence splitting, and prompt generation

These systems work together to provide observability, debugging capabilities, and production-ready performance characteristics.

## Advanced Architecture Overview

```mermaid
graph TB
    subgraph "Execution Layer"
        Guard["Guard/AsyncGuard"]
        Runner["Runner/StreamRunner"]
    end
    
    subgraph "History Tracking"
        Call["Call<br/>guardrails/classes/history/call.py"]
        Iteration["Iteration<br/>guardrails/classes/history/iteration.py"]
        Outputs["Outputs<br/>guardrails/classes/history/outputs.py"]
        ValidatorLogs["ValidatorLogs<br/>guardrails/classes/validation/validator_logs.py"]
    end
    
    subgraph "Context Management"
        ContextStore["ContextVar Store<br/>guardrails/stores/context.py"]
        GuardName["GUARD_NAME_KEY"]
        TracerContext["TRACER_CONTEXT_KEY"]
        CallKwargs["CALL_KWARGS_KEY"]
    end
    
    subgraph "Telemetry"
        Tracer["OpenTelemetry Tracer"]
        Metrics["Metrics Collection"]
        TelemetryUtils["guardrails/utils/telemetry_utils.py"]
    end
    
    subgraph "Serialization"
        ICall["ICall Interface<br/>guardrails_api_client"]
        ApiClient["GuardrailsApiClient<br/>guardrails/api_client.py"]
        RemoteHistory["Remote History Storage"]
    end
    
    Guard --> Runner
    Runner --> Call
    Call --> Iteration
    Iteration --> Outputs
    Outputs --> ValidatorLogs
    
    Guard --> ContextStore
    ContextStore --> GuardName
    ContextStore --> TracerContext
    ContextStore --> CallKwargs
    
    Guard --> Tracer
    Tracer --> Metrics
    Tracer --> TelemetryUtils
    
    Call --> ICall
    ICall --> ApiClient
    ApiClient --> RemoteHistory
```

**Diagram: Advanced Guardrails Architecture**

This diagram shows how advanced subsystems integrate with the core execution layer. The `Call` object serves as the central tracking mechanism, aggregating `Iteration` objects that each contain `Outputs` and `ValidatorLogs`. Context management uses `ContextVar` to propagate state across async boundaries. Telemetry integrates via OpenTelemetry, and serialization enables persistence through the API client.

Sources: [guardrails/classes/history/call.py:1-435](), [guardrails/classes/history/iteration.py:1-266](), [guardrails/stores/context.py:1-78](), [guardrails/api_client.py:1-121]()

---

## History and Call Tracking System

The history tracking system maintains comprehensive records of every Guard execution through a three-tier hierarchy:

```mermaid
graph LR
    subgraph "Call Hierarchy"
        Call["Call<br/>One per Guard.__call__"]
        Iterations["Stack&lt;Iteration&gt;<br/>One per LLM call"]
        Outputs["Outputs<br/>Validation results"]
        ValidatorLogs["List&lt;ValidatorLogs&gt;<br/>Per-validator execution"]
    end
    
    subgraph "Inputs"
        CallInputs["CallInputs<br/>User-provided params"]
        IterationInputs["Inputs<br/>LLM call params"]
    end
    
    subgraph "Token Tracking"
        PromptTokens["prompt_tokens_consumed"]
        CompletionTokens["completion_tokens_consumed"]
        TotalTokens["tokens_consumed"]
    end
    
    subgraph "Status Propagation"
        ValidationResult["ValidationResult<br/>pass/fail"]
        OutputsStatus["Outputs.status<br/>pass/fail/error/not_run"]
        CallStatus["Call.status<br/>Aggregated status"]
    end
    
    Call --> Iterations
    Iterations --> Outputs
    Outputs --> ValidatorLogs
    
    CallInputs --> Call
    IterationInputs --> Iterations
    
    Iterations --> PromptTokens
    Iterations --> CompletionTokens
    Call --> TotalTokens
    
    ValidatorLogs --> ValidationResult
    Outputs --> OutputsStatus
    Call --> CallStatus
```

**Diagram: History Tracking Data Flow**

The `Call` object ([guardrails/classes/history/call.py:31-435]()) is the root of the execution history. It contains a `Stack[Iteration]` where each `Iteration` ([guardrails/classes/history/iteration.py:21-266]()) represents one LLM interaction. Each `Iteration` contains `Outputs` ([guardrails/classes/history/outputs.py:22-244]()) with the raw LLM response, parsed output, validation results, and a list of `ValidatorLogs` ([guardrails/classes/validation/validator_logs.py:14-106]()).

### Key Components

**Call Object Properties:**
- `iterations: Stack[Iteration]` - All validation rounds including reasks
- `inputs: CallInputs` - User-provided parameters from `Guard.__call__`
- `tokens_consumed: Optional[int]` - Total tokens across all iterations
- `status: str` - One of `pass`, `fail`, `error`, `not_run`
- `guarded_output: Optional[Union[str, List, Dict]]` - Final validated output
- `reasks: Stack[ReAsk]` - Unresolved validation failures

**Token Counting:**
Token consumption is aggregated at the `Call` level:
```python
# Call.tokens_consumed aggregates from iterations
iteration_tokens = [i.tokens_consumed for i in self.iterations 
                   if i.tokens_consumed is not None]
return sum(iteration_tokens) if len(iteration_tokens) > 0 else None
```

**Status Propagation:**
Status flows from individual validators → outputs → iterations → call:
1. Each `ValidatorLogs` contains a `ValidationResult` with outcome `"pass"` or `"fail"`
2. `Outputs.status` ([guardrails/classes/history/outputs.py:142-166]()) aggregates validator results
3. `Call.status` ([guardrails/classes/history/call.py:364-373]()) checks for unresolved failures and errors

### Serialization

The history system supports serialization for persistence and remote execution:

```mermaid
graph LR
    subgraph "In-Memory"
        Call["Call"]
        Iteration["Iteration"]
        Outputs["Outputs"]
    end
    
    subgraph "API Interface"
        ICall["ICall<br/>guardrails_api_client"]
        IIteration["IIteration"]
        IOutputs["IOutputs"]
    end
    
    subgraph "Storage"
        JSON["JSON Dict"]
        RemoteAPI["Remote API<br/>GET /guards/{name}/history/{id}"]
    end
    
    Call -->|to_interface| ICall
    Iteration -->|to_interface| IIteration
    Outputs -->|to_interface| IOutputs
    
    ICall -->|to_dict| JSON
    JSON -->|from_dict| ICall
    
    ICall -->|HTTP| RemoteAPI
    RemoteAPI -->|HTTP| ICall
    
    ICall -->|from_interface| Call
```

**Diagram: History Serialization Pipeline**

Each history class implements `to_interface()`, `to_dict()`, `from_interface()`, and `from_dict()` methods ([guardrails/classes/history/call.py:403-434]()) to convert between in-memory objects and API-compatible representations. The `GuardrailsApiClient.get_history()` method ([guardrails/api_client.py:119-120]()) retrieves serialized history from remote Guard deployments.

Sources: [guardrails/classes/history/call.py:31-435](), [guardrails/classes/history/iteration.py:21-266](), [guardrails/classes/history/outputs.py:22-244](), [guardrails/classes/validation/validator_logs.py:14-106](), [guardrails/api_client.py:23-121]()

---

## Telemetry and Observability

Guardrails integrates with OpenTelemetry for distributed tracing and metrics collection. The telemetry system is optional and respects user privacy through anonymous metrics and opt-out mechanisms.

```mermaid
graph TB
    subgraph "Tracer Setup"
        TelemetryUtils["guardrails/utils/telemetry_utils.py"]
        DefaultOTLP["default_otlp_tracer"]
        DefaultCollector["default_otel_collector_tracer"]
    end
    
    subgraph "Context Storage"
        SetTracer["set_tracer<br/>guardrails/stores/context.py"]
        GetTracer["get_tracer"]
        TracerContextVar["TRACER_KEY ContextVar"]
        TracerContext["TRACER_CONTEXT_KEY"]
    end
    
    subgraph "Execution Points"
        Guard["Guard.__call__"]
        Runner["Runner.step"]
        Validators["Validator.validate"]
    end
    
    subgraph "Telemetry Backends"
        OTLP["OTLP Exporter<br/>opentelemetry-exporter-otlp"]
        Collector["OpenTelemetry Collector"]
        MetricsBackend["Metrics Service"]
    end
    
    TelemetryUtils --> DefaultOTLP
    TelemetryUtils --> DefaultCollector
    
    DefaultOTLP --> SetTracer
    SetTracer --> TracerContextVar
    TracerContextVar --> GetTracer
    
    Guard --> GetTracer
    Runner --> GetTracer
    Validators --> GetTracer
    
    GetTracer --> OTLP
    GetTracer --> Collector
    OTLP --> MetricsBackend
    Collector --> MetricsBackend
```

**Diagram: Telemetry Integration Architecture**

Tracers are configured using `default_otlp_tracer()` or `default_otel_collector_tracer()` functions ([guardrails/utils/telemetry_utils.py:1-8]()). The tracer is stored in a `ContextVar` ([guardrails/stores/context.py:23-31]()) and retrieved during execution to create spans.

### OpenTelemetry Configuration

The telemetry system uses the OpenTelemetry SDK with OTLP exporters:

**Dependencies:**
- `opentelemetry-sdk>=1.24.0,<2.0.0` ([pyproject.toml:41]())
- `opentelemetry-exporter-otlp-proto-grpc>=1.24.0,<2.0.0` ([pyproject.toml:42]())
- `opentelemetry-exporter-otlp-proto-http>=1.24.0,<2.0.0` ([pyproject.toml:43]())

**Tracer Setup:**
Tracers are set at the Guard level and propagated through context:
```python
# Store tracer in context
set_tracer(tracer)  # guardrails/stores/context.py:23-24

# Retrieve during execution
tracer = get_tracer()  # guardrails/stores/context.py:27-31
if tracer:
    with tracer.start_as_current_span("validation"):
        # Execute validation
```

**Context Propagation:**
The tracer context is stored separately from the tracer instance:
```python
set_tracer_context(tracer_context)  # guardrails/stores/context.py:34-40
current_context = get_tracer_context()  # guardrails/stores/context.py:43-44
```

This enables distributed tracing across async boundaries and remote API calls.

### Metrics Collection

Guardrails collects anonymous usage metrics when enabled. Configuration is managed through the `.guardrailsrc` file:

**Configuration Options:**
- `enable_metrics=false` - Disables metrics collection ([.github/workflows/ci.yml:131]())
- `no_metrics=false` - Alternative flag for disabling metrics ([.github/workflows/examples_check.yml:35]())

The metrics system respects user privacy by:
1. Collecting only aggregate usage statistics
2. Providing clear opt-out mechanisms
3. Not transmitting sensitive data like prompts or outputs

Sources: [guardrails/utils/telemetry_utils.py:1-8](), [guardrails/stores/context.py:1-78](), [pyproject.toml:41-43](), [.github/workflows/ci.yml:128-131]()

---

## Context Management

Guardrails uses Python's `ContextVar` to maintain thread-safe state across synchronous and asynchronous execution boundaries. This is critical for tracking execution context in multi-threaded or async environments.

```mermaid
graph TB
    subgraph "Context Variables"
        GuardName["GUARD_NAME_KEY<br/>'gr.reserved.guard.name'"]
        Tracer["TRACER_KEY<br/>'gr.reserved.tracer'"]
        TracerCtx["TRACER_CONTEXT_KEY<br/>'gr.reserved.tracer.context'"]
        DocStore["DOCUMENT_STORE_KEY<br/>'gr.reserved.document_store'"]
        CallKwargs["CALL_KWARGS_KEY<br/>'gr.reserved.call_kwargs'"]
    end
    
    subgraph "Setter Functions"
        SetGuardName["set_guard_name"]
        SetTracer["set_tracer"]
        SetTracerContext["set_tracer_context"]
        SetCallKwargs["set_call_kwargs"]
    end
    
    subgraph "Getter Functions"
        GetGuardName["get_guard_name"]
        GetTracer["get_tracer"]
        GetTracerContext["get_tracer_context"]
        GetCallKwargs["get_call_kwargs"]
    end
    
    subgraph "Internal Operations"
        GetContextVar["_get_contextvar"]
        SetContextVar["set_context_var"]
        GetContextVarValue["get_context_var"]
    end
    
    SetGuardName --> SetContextVar
    SetTracer --> SetContextVar
    SetTracerContext --> SetContextVar
    SetCallKwargs --> SetContextVar
    
    SetContextVar --> GuardName
    SetContextVar --> Tracer
    SetContextVar --> TracerCtx
    SetContextVar --> CallKwargs
    
    GetGuardName --> GetContextVarValue
    GetTracer --> GetContextVarValue
    GetTracerContext --> GetContextVarValue
    GetCallKwargs --> GetContextVarValue
    
    GetContextVarValue --> GetContextVar
```

**Diagram: Context Variable Management**

The context store ([guardrails/stores/context.py:1-78]()) defines constants for reserved context keys and provides getter/setter functions for accessing them safely. The internal `_get_contextvar()` function ([guardrails/stores/context.py:60-67]()) looks up `ContextVar` instances by name from the current context.

### ContextVar Implementation

**Core Functions:**
```python
# Set a context variable
def set_context_var(key, value):
    context_var = _get_contextvar(key) or ContextVar(key)
    context_var.set(value)

# Get a context variable
def get_context_var(key):
    context_var = _get_contextvar(key)
    return context_var.get() if context_var else None

# Internal: Find ContextVar by name
def _get_contextvar(key):
    context = copy_context()
    for c_key in context.keys():
        if c_key.name == key:
            return c_key
    return None
```

Sources: [guardrails/stores/context.py:60-77]()

### Reserved Context Keys

| Key | Type | Purpose |
|-----|------|---------|
| `GUARD_NAME_KEY` | `str` | Identifies which Guard instance is executing |
| `TRACER_KEY` | `Optional[Tracer]` | OpenTelemetry tracer for the current execution |
| `TRACER_CONTEXT_KEY` | `Optional[Context]` | OpenTelemetry context for distributed tracing |
| `DOCUMENT_STORE_KEY` | - | Reserved for document storage |
| `CALL_KWARGS_KEY` | `Dict[str, Any]` | Additional keyword arguments from Guard call |

Sources: [guardrails/stores/context.py:8-12]()

### Usage Pattern

Context variables are set at the beginning of Guard execution:
```python
# At Guard initialization or execution start
set_guard_name("my_guard")
set_tracer(tracer_instance)
set_tracer_context(context.get_current())
set_call_kwargs(kwargs)

# During execution, anywhere in the call stack
guard_name = get_guard_name()
tracer = get_tracer()
kwargs = get_call_kwargs()
```

This pattern works across:
- Synchronous function calls
- Asynchronous coroutines
- Thread pool executors
- Multiprocessing (with limitations - contexts don't cross process boundaries)

Sources: [guardrails/stores/context.py:15-57]()

---

## Performance and Optimization

The Guardrails system provides several mechanisms for optimizing performance in production deployments. Key strategies include streaming validation, remote inferencing, and careful management of LLM calls.

### Streaming Validation

Streaming validation processes LLM output as it arrives rather than waiting for complete responses:

```mermaid
graph LR
    subgraph "Stream Source"
        LLMStream["LLM Streaming API"]
        AsyncIterator["AsyncIterator[str]"]
    end
    
    subgraph "Accumulation"
        ContextVarAccum["ContextVar Accumulator"]
        ChunkBuffer["Chunk Buffer"]
    end
    
    subgraph "Validation"
        StreamValidator["Validator.validate_stream"]
        PassResult["PassResult with chunks"]
        FailResult["FailResult with error_spans"]
    end
    
    subgraph "Output"
        StreamRunner["StreamRunner/AsyncStreamRunner"]
        PartialOutput["Partial validated output"]
    end
    
    LLMStream --> AsyncIterator
    AsyncIterator --> ContextVarAccum
    ContextVarAccum --> ChunkBuffer
    
    ChunkBuffer --> StreamValidator
    StreamValidator --> PassResult
    StreamValidator --> FailResult
    
    PassResult --> StreamRunner
    FailResult --> StreamRunner
    StreamRunner --> PartialOutput
```

**Diagram: Streaming Validation Pipeline**

Streaming uses `ContextVar` to maintain state across async chunk processing. The `StreamRunner` passes chunks through validators that implement `validate_stream()` methods. Results include `ErrorSpan` objects ([guardrails/classes/validation/validation_result.py:173-189]()) indicating precise failure locations within the stream.

### Token Optimization

Token consumption tracking helps optimize costs:

**Token Tracking Hierarchy:**
1. `LLMResponse` captures raw token counts from providers ([guardrails/classes/llm/llm_response.py:35-36]())
2. `Iteration` exposes `prompt_tokens_consumed` and `completion_tokens_consumed` ([guardrails/classes/history/iteration.py:82-95]())
3. `Call` aggregates total consumption across reasks ([guardrails/classes/history/call.py:155-189]())

**Example Usage:**
```python
outcome = guard(llm_api, ...)
print(f"Total tokens: {outcome.call.tokens_consumed}")
print(f"Prompt tokens: {outcome.call.prompt_tokens_consumed}")
print(f"Completion tokens: {outcome.call.completion_tokens_consumed}")
```

### Remote Inferencing

The `GuardrailsApiClient` ([guardrails/api_client.py:23-121]()) enables remote validation execution:

**Benefits:**
- Offload compute to dedicated validation servers
- Centralize validator management
- Share validation history across clients

**API Methods:**
```python
client = GuardrailsApiClient(base_url="...", api_key="...")

# Synchronous validation
outcome = client.validate(guard, payload, openai_api_key="...")

# Streaming validation
for chunk in client.stream_validate(guard, payload, openai_api_key="..."):
    process_chunk(chunk)

# Retrieve history
history = client.get_history(guard_name="my_guard", call_id="...")
```

Sources: [guardrails/api_client.py:54-120]()

### Validation Outcome Serialization

The `ValidationOutcome` class ([guardrails/classes/validation_outcome.py:19-136]()) provides the final output with serialization support:

**Key Properties:**
- `validated_output: Optional[OT]` - Final validated output after all stages
- `validation_passed: bool` - Whether validation succeeded
- `reask: Optional[ReAsk]` - Final reask if validation failed
- `validation_summaries: Optional[List[ValidationSummary]]` - Summary of validation results
- `error: Optional[str]` - Error message if validation was interrupted

**Usage:**
```python
outcome = guard(...)

# Iterate over fields
raw, validated, reask, passed, error = outcome

# Access specific fields
if outcome.validation_passed:
    use_output(outcome.validated_output)
else:
    handle_reask(outcome.reask)

# Serialize for transmission
outcome_dict = outcome.to_dict()
```

Sources: [guardrails/classes/validation_outcome.py:19-136](), [guardrails/classes/history/call.py:155-189](), [guardrails/classes/llm/llm_response.py:16-105]()

---

## Integration with Build and Test Systems

Advanced features integrate with the CI/CD pipeline:

### Testing Infrastructure

**Test Coverage:**
- `pytest tests/ --cov=./guardrails/ --cov-report=xml` generates coverage reports ([Makefile:24-25]())
- Coverage uploaded to codecov.io ([.github/workflows/ci.yml:170-177]())
- Matrix testing across Python 3.9-3.12 ([.github/workflows/ci.yml:121]())

**Notebook Validation:**
Example notebooks are executed daily to verify advanced features work end-to-end ([.github/workflows/examples_check.yml:1-70]()). This includes:
- History tracking in interactive environments
- Streaming validation examples
- Remote API integration examples

### CLI Compatibility Testing

Advanced features maintain compatibility across CLI dependency versions:
- Typer versions 0.16.0-0.19.2
- Click versions 8.1.0-8.2.0
- Python versions 3.9-3.12

Sources: [.github/workflows/cli-compatibility.yml:10-87](), [.github/workflows/ci.yml:117-177](), [.github/workflows/examples_check.yml:13-70]()

---

## Summary

The advanced Guardrails subsystems provide production-ready capabilities:

1. **History Tracking** - Complete execution audit trail with token counting and serialization
2. **Telemetry** - OpenTelemetry integration for distributed tracing and metrics
3. **Context Management** - Thread-safe state propagation using `ContextVar`
4. **Performance** - Streaming validation, remote inferencing, and optimization strategies

These systems work together to enable sophisticated use cases like multi-stage validation pipelines, cost tracking, debugging production issues, and integration with enterprise observability platforms.

For detailed documentation on each subsystem, see the individual subsection pages: [History and Call Tracking](#8.1), [Telemetry and Tracing](#8.2), [Context Management](#8.3), and [Performance and Optimization](#8.4).

Sources: [guardrails/classes/history/call.py:1-435](), [guardrails/classes/history/iteration.py:1-266](), [guardrails/stores/context.py:1-78](), [guardrails/utils/telemetry_utils.py:1-8](), [guardrails/api_client.py:1-121](), [guardrails/classes/validation_outcome.py:1-136]()

---

