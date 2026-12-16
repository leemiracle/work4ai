<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 7 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test_utils.rs](src/test_utils.rs)
- [src/usage/lambda.md](src/usage/lambda.md)
- [src/usage/mod.rs](src/usage/mod.rs)

</details>



This document covers specialized use cases and advanced patterns for the logfire-rust SDK. These topics are intended for users who need to:
- Deploy in specialized environments like AWS Lambda (#7.1)
- Write comprehensive tests for instrumented code (#7.2)
- Understand internal span processing mechanisms (#7.3)

For basic configuration and usage, see [Getting Started](#2). For ecosystem integration patterns, see [Ecosystem Integration](#5).

## Scope of Advanced Topics

The advanced topics covered in this document address three distinct concerns:

| Topic | Purpose | Primary Use Case |
|-------|---------|------------------|
| AWS Lambda Integration | Ensure telemetry export before process freezing | Serverless deployments |
| Testing Utilities | Enable deterministic, reproducible tests | Test suites and CI/CD |
| Internal Span Processing | Extend or customize span lifecycle | Advanced instrumentation |

Each topic has its own dedicated sub-page with detailed documentation.

## Testing Infrastructure Overview

The SDK provides comprehensive testing utilities in the `test_utils` module to support deterministic testing of instrumented code.

### Testing Utilities Architecture

```mermaid
graph TB
    subgraph "Test Utilities Module"
        DeterministicID["DeterministicIdGenerator<br/>predictable TraceId/SpanId"]
        DeterministicExporter["DeterministicExporter&lt;Inner&gt;<br/>normalizes timestamps & attributes"]
        TimestampRemap["TimestampRemapper<br/>maps real times to sequential values"]
        FindHelpers["Helper Functions<br/>find_span(), find_log(), find_attr()"]
    end
    
    subgraph "Test Configuration"
        LocalConfig[".local() method<br/>avoids global state pollution"]
        SendToLogfireFalse["send_to_logfire(false)<br/>skips backend exporters"]
        CustomProcs["with_additional_span_processor()<br/>inject test exporters"]
    end
    
    subgraph "InMemory Exporters"
        InMemorySpan["InMemorySpanExporter<br/>Vec&lt;SpanData&gt;"]
        InMemoryLog["InMemoryLogExporter<br/>Vec&lt;LogDataWithResource&gt;"]
        InMemoryMetric["InMemoryMetricReader<br/>Vec&lt;ResourceMetrics&gt;"]
    end
    
    subgraph "Assertion Utilities"
        MakeDeterministic["make_deterministic_*()<br/>normalize for comparison"]
        FindFunctions["find_span/log/attr()<br/>query captured data"]
        SnapshotTests["insta snapshots<br/>regression testing"]
    end
    
    DeterministicID --> InMemorySpan
    DeterministicExporter --> TimestampRemap
    DeterministicExporter --> InMemorySpan
    
    LocalConfig --> CustomProcs
    SendToLogfireFalse --> CustomProcs
    CustomProcs --> InMemorySpan
    CustomProcs --> InMemoryLog
    CustomProcs --> InMemoryMetric
    
    InMemorySpan --> FindFunctions
    InMemoryLog --> FindFunctions
    FindFunctions --> MakeDeterministic
    MakeDeterministic --> SnapshotTests
```

**Sources:** [src/test_utils.rs:1-511]()

### Key Testing Components

The testing infrastructure consists of several interconnected components:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `DeterministicIdGenerator` | `struct` | Generates sequential IDs instead of random | [src/test_utils.rs:31-56]() |
| `DeterministicExporter<Inner>` | `struct` | Wraps exporters to normalize output | [src/test_utils.rs:58-144]() |
| `TimestampRemapper` | `struct` | Maps real timestamps to sequential values | [src/test_utils.rs:147-180]() |
| `find_span()` | `fn` | Queries spans by name | [src/test_utils.rs:286-292]() |
| `find_log()` | `fn` | Queries logs by event name | [src/test_utils.rs:306-314]() |
| `find_attr()` | `fn` | Queries span attributes by key | [src/test_utils.rs:295-303]() |

These utilities enable tests to:
1. Generate predictable trace and span IDs (starting at `0xF0`)
2. Normalize timestamps to sequential values (starting at Unix epoch)
3. Zero out non-deterministic fields like `thread.id`, `busy_ns`, `idle_ns`
4. Adjust line numbers relative to test function location
5. Query captured telemetry data with ergonomic helpers

**Sources:** [src/test_utils.rs:31-144](), [src/test_utils.rs:286-326]()

### Deterministic Output Normalization

```mermaid
graph LR
    subgraph "Non-Deterministic Input"
        RealSpan["SpanData<br/>random IDs<br/>actual timestamps<br/>thread.id: 12345"]
        RealLog["LogRecord<br/>random IDs<br/>actual timestamps<br/>thread.id: 12345"]
    end
    
    subgraph "DeterministicExporter Processing"
        RemapIDs["Remap to<br/>sequential IDs<br/>0xF0, 0xF1..."]
        RemapTime["Remap to<br/>sequential times<br/>epoch + 0s, +1s..."]
        ZeroThreadID["Zero out<br/>thread.id<br/>busy_ns, idle_ns"]
        AdjustLines["Adjust line numbers<br/>relative to test fn"]
    end
    
    subgraph "Deterministic Output"
        DetSpan["SpanData<br/>ID: 0xF0<br/>time: epoch + 0s<br/>thread.id: 0"]
        DetLog["LogRecord<br/>ID: 0xF0<br/>time: epoch + 0s<br/>thread.id: 0"]
    end
    
    RealSpan --> RemapIDs
    RealLog --> RemapIDs
    RemapIDs --> RemapTime
    RemapTime --> ZeroThreadID
    ZeroThreadID --> AdjustLines
    AdjustLines --> DetSpan
    AdjustLines --> DetLog
```

**Sources:** [src/test_utils.rs:73-128](), [src/test_utils.rs:329-422]()

The `DeterministicExporter` wraps any inner exporter (typically an `InMemoryExporter`) and normalizes data before passing it through. This enables snapshot testing with the `insta` crate, as output remains consistent across test runs.

For detailed testing patterns, see [Testing with Logfire](#7.2).

**Sources:** [src/test_utils.rs:58-144]()

## AWS Lambda Integration Pattern

AWS Lambda presents a unique challenge: the runtime freezes processes immediately after the response is delivered, which can interrupt background telemetry export threads.

### Lambda Flush Mechanism

```mermaid
graph TB
    subgraph "Lambda Runtime"
        LambdaEvent["LambdaEvent<br/>incoming request"]
        FunctionHandler["function_handler()<br/>business logic"]
        Response["Response<br/>lambda output"]
    end
    
    subgraph "Tower Middleware Stack"
        TracingLayer["TracingLayer<br/>from lambda_runtime"]
        LogfireFlushLayer["LogfireFlushLayer<br/>custom Layer impl"]
        LogfireFlushService["LogfireFlushService<br/>custom Service impl"]
        LogfireFlushFuture["LogfireFlushFuture<br/>custom Future impl"]
    end
    
    subgraph "Flush Logic"
        InnerPoll["inner.poll(cx)<br/>drive business logic"]
        DropInner["inner.set(None)<br/>drop spans"]
        ForceFlush["logfire.force_flush()<br/>blocking flush"]
        ReturnResult["Poll::Ready(result)<br/>return to runtime"]
    end
    
    LambdaEvent --> TracingLayer
    TracingLayer --> LogfireFlushLayer
    LogfireFlushLayer --> LogfireFlushService
    LogfireFlushService --> LogfireFlushFuture
    LogfireFlushFuture --> FunctionHandler
    FunctionHandler --> InnerPoll
    InnerPoll --> DropInner
    DropInner --> ForceFlush
    ForceFlush --> ReturnResult
    ReturnResult --> Response
```

**Sources:** [src/usage/lambda.md:1-162]()

### Implementation Components

The Lambda integration is implemented using the Tower middleware pattern:

| Component | Type | Responsibility | Location |
|-----------|------|----------------|----------|
| `LogfireFlushLayer` | `tower::Layer` | Creates flush services for each request | [src/usage/lambda.md:24-38]() |
| `LogfireFlushService` | `tower::Service` | Wraps inner service with flush logic | [src/usage/lambda.md:42-65]() |
| `LogfireFlushFuture` | `Future` | Ensures flush happens before completion | [src/usage/lambda.md:70-101]() |

The key insight is in the `LogfireFlushFuture::poll()` implementation:

1. Poll the inner future (business logic)
2. On `Poll::Ready`, drop the inner future to close any open spans
3. Call `logfire.force_flush()` synchronously to ensure export
4. Return the result

This pattern ensures telemetry is fully exported before the Lambda runtime freezes the process.

**Sources:** [src/usage/lambda.md:70-101]()

### Graceful Shutdown Integration

```mermaid
sequenceDiagram
    participant Runtime as "lambda_runtime::Runtime"
    participant Guard as "ShutdownGuard"
    participant Lambda as "Lambda Invocation"
    participant Flush as "LogfireFlushFuture"
    participant Logfire as "Logfire"
    
    Note over Runtime: Process startup
    Runtime->>Logfire: configure()
    Logfire->>Guard: shutdown_guard()
    Runtime->>Runtime: spawn_graceful_shutdown_handler()
    
    Note over Lambda: Per-invocation cycle
    Lambda->>Flush: Handle request
    Flush->>Flush: Execute business logic
    Flush->>Logfire: force_flush()
    Flush->>Lambda: Return response
    
    Note over Runtime: Process idle timeout
    Runtime->>Guard: Trigger shutdown
    Guard->>Logfire: shutdown()
    Logfire->>Logfire: Flush providers
```

**Sources:** [src/usage/lambda.md:132-160]()

The Lambda integration also integrates with the runtime's graceful shutdown handler. The `ShutdownGuard` is passed to `lambda_runtime::spawn_graceful_shutdown_handler()` to ensure telemetry is flushed when idle Lambda processes are terminated.

For complete implementation details and working examples, see [AWS Lambda Integration](#7.1).

**Sources:** [src/usage/lambda.md:1-162]()

## Integration with Existing Tracing Applications

For applications that already use `tracing` with a custom subscriber, the SDK provides a local configuration mode that avoids modifying global state.

### Local Configuration Pattern

```mermaid
graph TB
    subgraph "Existing Application"
        TracingSubscriber["tracing_subscriber::Registry"]
        CustomLayers["Existing Layers<br/>fmt, EnvFilter, etc."]
    end
    
    subgraph "Logfire Configuration"
        ConfigureLocal["configure().local()"]
        LogfireInstance["Logfire instance"]
        TracingLayer["logfire.tracing_layer()"]
    end
    
    subgraph "Composed Subscriber"
        Registry["Registry"]
        Layer1["Layer 1"]
        Layer2["Layer 2"]
        LogfireLayer["LogfireTracingLayer"]
    end
    
    subgraph "Global State"
        NoGlobalTracing["❌ No global tracing"]
        NoGlobalLog["❌ No global log"]
        NoGlobalMetrics["❌ No global metrics"]
        NoPanicHook["❌ No panic hook"]
    end
    
    ConfigureLocal --> LogfireInstance
    LogfireInstance --> TracingLayer
    
    TracingSubscriber --> Registry
    CustomLayers --> Layer1
    CustomLayers --> Layer2
    TracingLayer --> LogfireLayer
    
    Registry --> Layer1
    Layer1 --> Layer2
    Layer2 --> LogfireLayer
    
    ConfigureLocal --> NoGlobalTracing
    ConfigureLocal --> NoGlobalLog
    ConfigureLocal --> NoGlobalMetrics
    ConfigureLocal --> NoPanicHook
```

**Sources:** [src/usage/mod.rs:76-104]()

The `.local()` configuration method prevents Logfire from:
- Setting the global tracing subscriber
- Setting the global log logger
- Setting the global meter provider
- Installing a panic hook

This allows Logfire to be used as one layer among many in an existing `tracing_subscriber::Registry`.

### Usage Pattern

The typical pattern for local configuration is:

1. Configure logfire with `.local()`
2. Create a `ShutdownGuard` for cleanup
3. Add `logfire.tracing_layer()` to the subscriber
4. Set the subscriber as global
5. Call `logfire.shutdown()` on exit

**Sources:** [src/usage/mod.rs:76-104]()

## Internal Processing Considerations

For advanced users who need to understand or extend internal span processing mechanisms, several key concepts are important:

### Pending Spans

The SDK emits "pending spans" immediately when a span is created, before it completes. This provides real-time visibility in the Logfire UI. When the span actually completes, a full span is emitted with timing information.

The pending span mechanism is implemented in `LogfireTracingLayer` and involves:
- Immediate emission on span creation
- Tracking of emitted pending spans
- Removal of pending span attributes when the full span is emitted

For detailed information, see [Internal Span Processing](#7.3).

**Sources:** [src/usage/mod.rs:1-114]()

### Custom Processors

The SDK allows injecting custom processors for advanced use cases:

| Method | Purpose | Signal Type |
|--------|---------|-------------|
| `with_additional_span_processor()` | Add custom span processing | Traces |
| `with_log_processor()` | Add custom log processing | Logs |
| `with_additional_reader()` | Add custom metric collection | Metrics |

These methods allow extending the SDK's telemetry pipeline without forking the codebase.

**Sources:** Not directly shown in provided files, but referenced in testing context

## Summary

Advanced topics in logfire-rust cover specialized deployment scenarios, testing strategies, and internal mechanisms:

- **Lambda Integration (#7.1)**: Tower middleware pattern ensures telemetry export before process freezing
- **Testing Utilities (#7.2)**: Deterministic ID generation, timestamp normalization, and query helpers enable reliable tests
- **Internal Span Processing (#7.3)**: Pending span mechanism and custom processor hooks for advanced instrumentation

Each topic is covered in depth in its respective sub-page.

**Sources:** [src/test_utils.rs:1-511](), [src/usage/lambda.md:1-162](), [src/usage/mod.rs:1-114]()

---

