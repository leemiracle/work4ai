<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 9 Span and Log Processing · fetched 2026-11-25 -->

# Span and Log Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi](logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi)

</details>



## Purpose and Scope

This page documents the span and log processing pipeline in Logfire—the chain of processors that intercept, modify, filter, and enhance telemetry data between span creation and export. This includes:

- The architecture of the processor chain
- Individual processor implementations and their responsibilities
- Framework-specific span enhancements
- The wrapper pattern used to compose processors

For information about exporting spans after processing, see [Exporters](#10). For details on data scrubbing within the processing pipeline, see [Data Scrubbing and Security](#8.3). For sampling decisions, see [Sampling](#8.4).

---

## Processing Pipeline Architecture

The span and log processing pipeline consists of a chain of processors, each adding specific functionality. Every span/log passes through this chain in order before being exported.

### Pipeline Diagram

```mermaid
graph TB
    SpanCreation["Span/Log Created<br/>(via logfire.span, logfire.info, etc.)"]

    Pending["PendingSpanProcessor<br/>Immediate visibility for long-running spans"]

    SuppressCheck["CheckSuppressInstrumentationProcessorWrapper<br/>Skip if instrumentation suppressed"]

    MainWrapper["MainSpanProcessorWrapper<br/>Scrubbing + Framework-specific tweaks"]

    TailSample["TailSamplingProcessor<br/>Sampling decisions"]

    DynamicBatch["DynamicBatchSpanProcessor<br/>Adaptive batching"]

    Export["Exporters<br/>(Console, OTLP, etc.)"]

    SpanCreation --> Pending
    Pending --> SuppressCheck
    SuppressCheck --> MainWrapper
    MainWrapper --> TailSample
    TailSample --> DynamicBatch
    DynamicBatch --> Export

    style Pending fill:#f9f9f9
    style SuppressCheck fill:#f9f9f9
    style MainWrapper fill:#f9f9f9
    style TailSample fill:#f9f9f9
    style DynamicBatch fill:#f9f9f9
```

**Sources:** [logfire/_internal/config.py:718-800](), [tests/test_configure.py:576-622]()

### Processor Configuration

The processor chain is configured during `logfire.configure()`:

```mermaid
graph LR
    Config["LogfireConfig.configure()"]

    Setup["_setup_trace_provider()"]

    Processors["Create Processor Chain"]

    Provider["Set on TracerProvider"]

    Config --> Setup
    Setup --> Processors
    Processors --> Provider

    Processors --> P1["PendingSpanProcessor"]
    Processors --> P2["CheckSuppressInstrumentation..."]
    Processors --> P3["MainSpanProcessorWrapper"]
    Processors --> P4["TailSamplingProcessor"]
    Processors --> P5["DynamicBatchSpanProcessor"]
```

**Sources:** [logfire/_internal/config.py:718-800]()

---

## PendingSpanProcessor

The `PendingSpanProcessor` provides immediate visibility for spans by exporting a "pending" version when the span starts, before it completes. This is crucial for monitoring long-running operations.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Purpose** | Export spans immediately on start for real-time visibility |
| **Location** | First processor in chain |
| **Span Type** | Creates `pending_span` attribute on exported spans |
| **Use Case** | Long-running operations (HTTP requests, background tasks) |

### How It Works

When a span starts:
1. Exports a "pending" version with `logfire.span_type = 'pending_span'`
2. Adds `logfire.pending_parent_id` to track relationships
3. When the span ends, exports the complete span (normal processing continues)

The UI distinguishes pending spans from completed spans, showing updates in real-time.

**Sources:** [logfire/_internal/tracer.py:1-100](), [tests/test_configure.py:84-442]()

---

## CheckSuppressInstrumentationProcessorWrapper

This processor checks whether instrumentation is currently suppressed and prevents infinite recursion by suppressing instrumentation during processing itself. For details, see [Processing Pipeline Architecture](#9.1).

### Implementation

```mermaid
graph TB
    Start["on_start() or on_end() called"]

    Check{"is_instrumentation_suppressed()?"}

    Return["Return immediately"]

    Suppress["Enter suppress_instrumentation()"]

    Process["Call next processor"]

    Start --> Check
    Check -->|Yes| Return
    Check -->|No| Suppress
    Suppress --> Process

    style Check fill:#f9f9f9
```

Key methods:
- `on_start()` - Checks suppression before starting span processing [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:17]()
- `on_end()` - Checks suppression before ending span processing [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:18]()
- Uses `logfire.suppress_instrumentation()` context manager to prevent recursion

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:12-18](), [logfire/_internal/utils.py:264-283]()

---

## MainSpanProcessorWrapper

The `MainSpanProcessorWrapper` is the core enhancement processor, responsible for scrubbing sensitive data and applying framework-specific transformations. For details, see [Processing Pipeline Architecture](#9.1).

### Responsibilities

| Function | Purpose |
|----------|---------|
| **Scrubbing** | Redacts sensitive data using configured patterns |
| **HTTP Span Enhancement** | Standardizes span names, adds query params to messages |
| **ASGI Send/Receive** | Improves span names for ASGI middleware |
| **Database Statement Summary** | Creates human-readable summaries from SQL |
| **Error Level Setting** | Ensures error spans have correct log level |
| **Framework Tweaks** | FastAPI, LangChain, Google GenAI, LiteLLM specific enhancements |

### Processing Flow

```mermaid
graph TB
    OnEnd["on_end(span)"]

    Convert["span_to_dict(span)"]

    TweakASGI["_tweak_asgi_send_receive_spans()"]
    TweakSQL["_tweak_sqlalchemy_connect_spans()"]
    TweakHTTP["_tweak_http_spans()"]
    TweakFastAPI["_tweak_fastapi_span()"]
    SummarizeDB["_summarize_db_statement()"]
    SetError["_set_error_level_and_status()"]
    TransformLC["_transform_langchain_span()"]
    TransformGG["_transform_google_genai_span()"]
    TransformLL["_transform_litellm_span()"]
    DefaultModel["_default_gen_ai_response_model()"]

    Scrub["scrubber.scrub_span()"]

    Reconstruct["ReadableSpan(**span_dict)"]

    Next["Call next processor"]

    OnEnd --> Convert
    Convert --> TweakASGI
    TweakASGI --> TweakSQL
    TweakSQL --> TweakHTTP
    TweakHTTP --> TweakFastAPI
    TweakFastAPI --> SummarizeDB
    SummarizeDB --> SetError
    SetError --> TransformLC
    TransformLC --> TransformGG
    TransformGG --> TransformLL
    TransformLL --> DefaultModel
    DefaultModel --> Scrub
    Scrub --> Reconstruct
    Reconstruct --> Next
```

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:28]()

### ASGI Send/Receive Span Enhancement

ASGI middleware generates spans like `GET /foo http send` for every request. The processor enhances these with event type information. For details, see [Framework-Specific Enhancements](#9.3).

**Before:**
- `GET /foo http send` (multiple spans with identical names)

**After:**
- `GET /foo http send response.start`
- `GET /foo http send response.body`

This makes the span names unique and more informative.

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:6]()

### HTTP Span Enhancement

OpenTelemetry HTTP instrumentations produce inconsistent span names. The processor standardizes them. For details, see [Framework-Specific Enhancements](#9.3).

**Enhancements:**
1. Sets span name to: `{method} {route}` (low cardinality)
2. Sets message to: `{method} {target}` (includes path params)
3. Adds query parameters to message for visibility
4. Derives `http.target` from `http.url` if missing

**Example:**

| Original | Enhanced Name | Enhanced Message |
|----------|---------------|------------------|
| `GET /user/123` | `GET /user/{id}` | `GET /user/123 ? foo='bar'` |

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:6]()

### Database Statement Summary

SQL statements can be long and repetitive. The processor creates concise summaries. For details, see [Framework-Specific Enhancements](#9.3).

**Original:** `SELECT users.id, users.name, users.email FROM users WHERE users.id = ?`

**Summary:** `SELECT FROM users WHERE`

This makes database spans more readable while preserving the full statement in attributes.

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:2]()

### Error Level and Status Synchronization

Ensures consistency between OpenTelemetry status codes and Logfire log levels:

- If span has `StatusCode.ERROR` but no log level → Set level to `error`
- If span has log level ≥ `error` but status is unset → Set status to `ERROR`

This makes querying for errors consistent across both dimensions.

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:1]()

### FastAPI Span Enhancement

FastAPI instrumentation records some exceptions directly on request spans. These may appear twice (once from FastAPI, once from OTEL middleware). The processor deduplicates them. For details, see [Framework-Specific Enhancements](#9.3).

1. Groups exception events by `(exception.type, exception.message)`
2. Removes duplicates marked with `recorded_by_logfire_fastapi`
3. Keeps the latter event (which has fuller traceback)

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:1]()

### LangChain Span Transformation

LangChain spans (from LangSmith) need transformation for Logfire UI compatibility. For details, see [Framework-Specific Enhancements](#9.3).

**Transformations:**
1. Parse JSON-encoded attributes to proper JSON
2. Add OTel semconv attributes (`gen_ai.request.model`, `gen_ai.response.model`)
3. Create `all_messages_events` attribute for conversation display
4. Infer `gen_ai.system` from model name if not present [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:3]()
5. Remove duplicate usage attributes to prevent double-counting costs

**Example message transformation:**

```mermaid
graph LR
    Input["LangSmith Message<br/>{type: 'human', content: 'Hi'}"]

    Transform["Transform"]

    Output["Logfire Event<br/>{role: 'user', content: 'Hi'}"]

    Input --> Transform --> Output
```

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:1]()

### Google GenAI Span Transformation

Similar transformations for Google Generative AI spans. For details, see [Framework-Specific Enhancements](#9.3).

1. Parse event bodies into message format
2. Add `all_messages_events` for UI display
3. Transform inline data (base64 encode bytes)
4. Standardize message structure

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:1]()

---

## Wrapper Pattern

The `WrapperSpanProcessor` and `WrapperLogProcessor` classes implement the decorator pattern for composing processors. For details, see [Processing Pipeline Architecture](#9.1).

### Architecture

```mermaid
classDiagram
    class SpanProcessor {
        <<interface>>
        +on_start(span, parent_context)
        +on_end(span)
        +shutdown()
        +force_flush()
    }

    class WrapperSpanProcessor {
        -processor: SpanProcessor
        +on_start(span, parent_context)
        +on_end(span)
        +shutdown()
        +force_flush()
    }

    class MainSpanProcessorWrapper {
        -scrubber: BaseScrubber
        +on_end(span)
    }

    class CheckSuppressInstrumentationProcessorWrapper {
        +on_start(span, parent_context)
        +on_end(span)
    }

    SpanProcessor <|-- WrapperSpanProcessor
    WrapperSpanProcessor <|-- MainSpanProcessorWrapper
    WrapperSpanProcessor <|-- CheckSuppressInstrumentationProcessorWrapper
```

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Delegation** | Calls wrapped processor after custom logic |
| **Composition** | Allows chaining multiple wrappers |
| **Override Pattern** | Subclasses override `on_start`/`on_end` selectively |
| **Transparency** | Forwards `shutdown()` and `force_flush()` automatically |

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:7]()

---

## TailSamplingProcessor

The `TailSamplingProcessor` implements trace-level sampling decisions after span completion. Unlike head sampling (which decides at trace start), tail sampling can make intelligent decisions based on complete trace information.

### Sampling Strategy

1. Examines finished spans to make sampling decision
2. Considers factors like:
   - Span status (errors are always kept)
   - Trace duration
   - Presence of specific attributes
3. Drops entire trace if not sampled
4. Preserves all spans in sampled traces

**Sources:** [logfire/sampling/_tail_sampling.py:1-200](), [tests/test_configure.py:1-100]()

---

## DynamicBatchSpanProcessor

The `DynamicBatchSpanProcessor` implements adaptive batching to optimize export performance while maintaining responsiveness.

### Adaptive Behavior

| Metric | Initial | After 10 Spans | Purpose |
|--------|---------|----------------|---------|
| **Delay** | 100ms | 500ms | Batch more spans together |
| **Max Queue** | Dynamic | Dynamic | Prevent memory issues |
| **Max Batch** | Dynamic | Dynamic | Limit payload size |

### How It Works

1. Starts with short delay (100ms) for low-latency initial exports
2. After first 10 spans, increases to 500ms to batch more efficiently
3. Respects `OTEL_BSP_SCHEDULE_DELAY` environment variable if set
4. Prevents memory buildup during high-volume periods

**Sources:** [logfire/_internal/exporters/dynamic_batch.py:1-200](), [tests/test_configure.py:590-652]()

---

## Log Processing Pipeline

Log processing follows a similar but simpler pipeline:

```mermaid
graph TB
    LogCreation["LogRecord Created<br/>(via logfire.info, etc.)"]

    SuppressCheck["CheckSuppressInstrumentationLogProcessorWrapper"]

    MainWrapper["MainLogProcessorWrapper<br/>Scrubbing only"]

    Batch["BatchLogRecordProcessor"]

    Export["Log Exporters"]

    LogCreation --> SuppressCheck
    SuppressCheck --> MainWrapper
    MainWrapper --> Batch
    Batch --> Export
```

### Key Differences from Span Processing

- No pending logs (logs are instantaneous)
- No tail sampling (logs are sampled at creation)
- Simpler transformations (logs don't have as many framework-specific patterns)
- Still includes suppression check and scrubbing

**Sources:** [logfire/_internal/exporters/logs.py:1-100](), [logfire/_internal/config.py:800-850]()

---

## ReadableSpan Dictionary Pattern

The `MainSpanProcessorWrapper` uses a dictionary pattern to efficiently modify immutable `ReadableSpan` objects:

### Pattern

1. Convert `ReadableSpan` → `ReadableSpanDict` (mutable dictionary) [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:6]()
2. Apply all transformations to dictionary
3. Reconstruct `ReadableSpan(**span_dict)` from dictionary [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:10]()
4. Pass to next processor

### Benefits

| Benefit | Description |
|---------|-------------|
| **Performance** | Avoids creating many intermediate `ReadableSpan` objects |
| **Flexibility** | Easy to add/remove/modify attributes |
| **Safety** | Still maintains OpenTelemetry's immutability contract |

**Sources:** [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:6](), [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:10]()

---

## Extension Points

Developers can extend the processing pipeline through:

### Additional Span Processors

```python
# Custom processor
class MyCustomProcessor(SpanProcessor):
    def on_end(self, span: ReadableSpan) -> None:
        # Custom logic
        pass

# Add during configuration
logfire.configure(
    additional_span_processors=[MyCustomProcessor()]
)
```

### Request Attributes Mappers

For framework integrations (e.g., FastAPI):

```python
def custom_mapper(
    request: Request,
    attributes: dict[str, Any]
) -> dict[str, Any] | None:
    # Modify or filter attributes
    attributes['custom_key'] = 'custom_value'
    return attributes

logfire.instrument_fastapi(
    app,
    request_attributes_mapper=custom_mapper
)
```

**Sources:** [logfire/_internal/config.py:266-493](), [logfire/_internal/integrations/fastapi.py:51-118]()

---

