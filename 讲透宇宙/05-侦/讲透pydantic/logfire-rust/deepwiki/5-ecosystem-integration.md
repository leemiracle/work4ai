<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 5 Ecosystem Integration · fetched 2026-11-25 -->

# Ecosystem Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/actix-web.rs](examples/actix-web.rs)
- [examples/axum.rs](examples/axum.rs)
- [src/bridges/log.rs](src/bridges/log.rs)
- [src/bridges/tracing.rs](src/bridges/tracing.rs)

</details>



## Purpose and Scope

This document explains how logfire-rust integrates with the existing Rust observability ecosystem. The SDK acts as a bridge layer that connects established libraries (`tracing`, `log`) and web framework middleware to OpenTelemetry and the Logfire platform. This allows existing instrumented codebases to work with Logfire without modification.

For detailed implementation of specific bridges, see:
- [Tracing Crate Integration](#5.1) for `LogfireTracingLayer` internals
- [Log Crate Integration](#5.2) for `LogfireLogger` implementation
- [Web Framework Integration](#5.3) for axum and actix-web patterns

## Integration Philosophy

Logfire-rust follows a **bridge pattern** rather than creating competing APIs. The SDK does not ask users to replace their existing `tracing::span!` or `log::info!` calls. Instead, it provides adapter layers that transparently forward telemetry from these established libraries into the Logfire ecosystem.

This design decision provides several benefits:

| Benefit | Description |
|---------|-------------|
| **Ecosystem Compatibility** | Code instrumented with `tracing` or `log` automatically works with Logfire |
| **Incremental Adoption** | Teams can add Logfire to existing projects without refactoring |
| **Framework Support** | Web frameworks with built-in `tracing` support (axum, actix-web) work immediately |
| **Community Middleware** | Third-party OpenTelemetry middleware integrates seamlessly |

The integration architecture ensures that telemetry flows from multiple sources through unified bridges into OpenTelemetry providers.

Sources: [src/bridges/tracing.rs:1-50](), [src/bridges/log.rs:1-56]()

## Core Bridge Architecture

```mermaid
graph TB
    subgraph "User Code"
        TracingMacros["tracing::span!<br/>tracing::info!<br/>tracing::debug!"]
        LogMacros["log::info!<br/>log::warn!<br/>log::error!"]
        LogfireMacros["logfire::span!<br/>logfire::info!"]
    end
    
    subgraph "Bridge Layer"
        TracingLayer["LogfireTracingLayer&lt;S&gt;<br/>(src/bridges/tracing.rs:20-49)"]
        LogBridge["LogfireLogger<br/>(src/bridges/log.rs:8-21)"]
        LogfireTracer["LogfireTracer<br/>(internal/logfire_tracer.rs)"]
    end
    
    subgraph "OpenTelemetry Layer"
        OtelTracingLayer["tracing_opentelemetry::OpenTelemetryLayer"]
        OtelMetricsLayer["tracing_opentelemetry::MetricsLayer"]
        TracerProvider["SdkTracerProvider"]
        LoggerProvider["SdkLoggerProvider"]
        MeterProvider["SdkMeterProvider"]
    end
    
    TracingMacros --> TracingLayer
    LogMacros --> LogBridge
    LogfireMacros --> LogfireTracer
    
    TracingLayer --> OtelTracingLayer
    TracingLayer --> OtelMetricsLayer
    TracingLayer --> LogfireTracer
    LogBridge --> LogfireTracer
    
    OtelTracingLayer --> TracerProvider
    OtelMetricsLayer --> MeterProvider
    LogfireTracer --> TracerProvider
    LogfireTracer --> LoggerProvider
```

**Bridge Architecture Diagram**

The bridge layer consists of three primary components:

1. **`LogfireTracingLayer<S>`** - A `tracing_subscriber::Layer` implementation that intercepts tracing spans and events, adds Logfire-specific attributes, and forwards them to OpenTelemetry
2. **`LogfireLogger`** - Implements `log::Log` trait to bridge `log` crate records into OpenTelemetry logs
3. **`LogfireTracer`** - Internal component that provides common functionality for both bridges, including span context management and log emission

Sources: [src/bridges/tracing.rs:15-50](), [src/bridges/log.rs:8-45]()

## Bridge Component Details

### LogfireTracingLayer Structure

```mermaid
graph LR
    subgraph "LogfireTracingLayer"
        Outer["LogfireTracingLayer&lt;S&gt;<br/>Filtered wrapper"]
        Inner["LogfireTracingLayerInner&lt;S&gt;<br/>Core implementation"]
        OtelLayer["otel_layer<br/>tracing_opentelemetry::OpenTelemetryLayer"]
        MetricsLayer["metrics_layer<br/>Option&lt;MetricsLayer&lt;S&gt;&gt;"]
        Tracer["tracer: LogfireTracer"]
        Filter["EnvFilter<br/>Runtime filtering"]
    end
    
    Outer --> Filter
    Outer --> Inner
    Inner --> OtelLayer
    Inner --> MetricsLayer
    Inner --> Tracer
```

**LogfireTracingLayer Component Structure**

The tracing bridge uses a layered architecture:

- **Outer Layer**: Applies `EnvFilter` for runtime filtering (controlled by `RUST_LOG` environment variable)
- **Inner Layer**: Contains core logic for span creation, event handling, and pending span emission
- **OtelLayer**: Delegates standard OpenTelemetry span operations to `tracing-opentelemetry`
- **MetricsLayer**: Optionally enabled for extracting metrics from tracing events
- **Tracer**: Shared `LogfireTracer` instance for log emission and span context management

Sources: [src/bridges/tracing.rs:20-57](), [src/bridges/tracing.rs:155-336]()

### LogfireLogger Structure

```mermaid
graph LR
    subgraph "LogfireLogger"
        Logger["LogfireLogger<br/>Implements log::Log"]
        Tracer["tracer: LogfireTracer"]
        Export["export_log()<br/>Emits OpenTelemetry logs"]
        Context["tracing::Span::current()<br/>Correlation with spans"]
    end
    
    Logger --> Tracer
    Tracer --> Export
    Export --> Context
```

**LogfireLogger Component Structure**

The log bridge is simpler than the tracing bridge:

- **Logger**: Implements `log::Log` trait, registered globally via `log::set_logger()`
- **Tracer**: Reuses `LogfireTracer` for consistent log formatting and emission
- **Context Correlation**: Queries current tracing span to attach trace context to log records

Sources: [src/bridges/log.rs:8-55]()

## Data Flow Through Bridges

```mermaid
sequenceDiagram
    participant App as Application Code
    participant TracingBridge as LogfireTracingLayer
    participant LogBridge as LogfireLogger
    participant Tracer as LogfireTracer
    participant OTel as OpenTelemetry Providers
    
    Note over App,OTel: Span Creation Flow
    App->>TracingBridge: tracing::span!(Level::INFO, "request")
    TracingBridge->>TracingBridge: on_new_span()<br/>Add logfire.span_type="span"<br/>Add logfire.level_num
    TracingBridge->>OTel: Forward to TracerProvider
    
    Note over App,OTel: Pending Span Flow
    App->>TracingBridge: span.enter()
    TracingBridge->>TracingBridge: on_enter()<br/>Check if first entry
    TracingBridge->>Tracer: emit_pending_span()<br/>Create child span with span_type="pending_span"
    Tracer->>OTel: Export pending span immediately
    
    Note over App,OTel: Event as Log Flow
    App->>TracingBridge: tracing::info!("message")
    TracingBridge->>TracingBridge: on_event()<br/>Convert to log (not span event)
    TracingBridge->>Tracer: export_log()<br/>with parent span context
    Tracer->>OTel: Forward to LoggerProvider
    
    Note over App,OTel: Log Bridge Flow
    App->>LogBridge: log::info!("message")
    LogBridge->>LogBridge: Get tracing::Span::current()
    LogBridge->>Tracer: export_log()<br/>with trace context
    Tracer->>OTel: Forward to LoggerProvider
```

**Telemetry Data Flow Through Bridges**

Key flow patterns:

1. **Span Creation**: `tracing::span!` calls trigger `on_new_span()` which adds Logfire-specific attributes (`logfire.span_type`, `logfire.level_num`) before delegating to OpenTelemetry
2. **Pending Spans**: On first `span.enter()`, a "pending span" is emitted immediately with `span_type="pending_span"` to provide real-time visibility
3. **Events as Logs**: `tracing::info!` and similar event macros are converted to OpenTelemetry logs (not span events) for better visibility in the Logfire UI
4. **Log Bridge Correlation**: `log::info!` calls query the current tracing span context to ensure logs are correlated with active spans

Sources: [src/bridges/tracing.rs:159-211](), [src/bridges/tracing.rs:216-247](), [src/bridges/log.rs:23-45]()

## Pending Span Mechanism

The pending span mechanism is a unique feature that addresses a common observability problem: long-running spans don't appear in monitoring systems until they complete.

```mermaid
graph TB
    subgraph "Timeline"
        T0["T0: Span Created"]
        T1["T1: Span Entered<br/>(Pending Span Emitted)"]
        T2["T2: Span Processing..."]
        T3["T3: Span Closed<br/>(Full Span Emitted)"]
    end
    
    subgraph "Emitted Telemetry"
        PendingSpan["Pending Span<br/>span_id: generated<br/>span_type: 'pending_span'<br/>logfire.pending_parent_id: parent_id<br/>end_time = start_time"]
        FullSpan["Full Span<br/>span_id: original<br/>span_type: 'span'<br/>end_time: actual<br/>busy_ns, idle_ns attributes"]
    end
    
    T1 --> PendingSpan
    T3 --> FullSpan
```

**Pending Span Emission Timeline**

Implementation details:

- **Emission Point**: Pending span is emitted in `on_enter()` on the first entry, not at creation, to allow parent span context to be set by middleware
- **Span ID**: Pending span gets a new `span_id` (child of the actual span) with attribute `logfire.pending_parent_id` pointing to the real parent
- **Deduplication**: Span processors can deduplicate pending spans when the full span arrives (console processor removes them)
- **Sampling**: Pending spans respect sampling decisions; only sampled spans emit pending versions

Sources: [src/bridges/tracing.rs:188-211](), [src/bridges/tracing.rs:341-407]()

## Event Handling: Logs vs Span Events

A critical design decision is how `tracing` events are handled:

| Approach | Used By | Visibility | Rationale |
|----------|---------|------------|-----------|
| **Span Events** | Standard `tracing-opentelemetry` | Hidden inside spans | Follows OpenTelemetry convention |
| **Logs** | Logfire-rust | Standalone log records | Better visibility in Logfire UI |

Logfire-rust explicitly does **not** forward `tracing::info!` and similar macros to the OpenTelemetry layer's `on_event()` method. Instead, it converts them to OpenTelemetry logs:

```
tracing::info!("hello world")
  ↓
on_event() intercepted
  ↓
emit_event_as_log_span()
  ↓
LogfireTracer::export_log()
  ↓
OpenTelemetry LogRecord with trace context
```

This ensures events appear as first-class log entries in the Logfire platform rather than being buried inside span details. The span context is still preserved via `TraceContext` fields in the log record.

**Exception**: Metrics events (fields starting with `counter.`, `histogram.`, etc.) are forwarded to `MetricsLayer` for metrics extraction while being suppressed from log output.

Sources: [src/bridges/tracing.rs:216-247](), [src/bridges/tracing.rs:429-477]()

## Web Framework Integration

Web frameworks integrate with Logfire through existing OpenTelemetry middleware packages:

```mermaid
graph TB
    subgraph "Axum Application"
        AxumApp["Router"]
        AxumOtelLayer["OtelAxumLayer<br/>(axum-tracing-opentelemetry)"]
        AxumMetrics["HttpMetricsLayerBuilder<br/>(axum-otel-metrics)"]
        AxumHandler["Route Handler"]
    end
    
    subgraph "Actix Web Application"
        ActixApp["HttpServer"]
        ActixTracing["RequestTracing<br/>(opentelemetry-instrumentation-actix-web)"]
        ActixMetrics["RequestMetrics<br/>(opentelemetry-instrumentation-actix-web)"]
        ActixHandler["Route Handler"]
    end
    
    subgraph "Logfire SDK"
        TracingLayer["LogfireTracingLayer<br/>Registered globally"]
        MeterProvider["MeterProvider<br/>Registered globally"]
    end
    
    AxumApp --> AxumOtelLayer
    AxumApp --> AxumMetrics
    AxumApp --> AxumHandler
    AxumOtelLayer --> TracingLayer
    AxumMetrics --> MeterProvider
    AxumHandler --> TracingLayer
    
    ActixApp --> ActixTracing
    ActixApp --> ActixMetrics
    ActixApp --> ActixHandler
    ActixTracing --> TracingLayer
    ActixMetrics --> MeterProvider
    ActixHandler --> TracingLayer
```

**Web Framework Integration Architecture**

Framework integration works through global registration:

1. **Logfire Configuration**: Call `logfire::configure().finish()` to register `LogfireTracingLayer` globally via `tracing_subscriber::set_global_default()`
2. **Framework Middleware**: Add OpenTelemetry middleware that creates spans using the `tracing` crate APIs
3. **Automatic Bridging**: Middleware-created spans flow through `LogfireTracingLayer` automatically
4. **Handler Instrumentation**: Application code uses `logfire::span!` or `tracing::span!` - both work seamlessly

### Axum Integration Pattern

```rust
// examples/axum.rs:59-92
HttpServer::new(|| {
    App::new()
        .wrap(OtelAxumLayer::default())           // Creates request spans via tracing
        .wrap(OtelInResponseLayer::default())     // Injects trace context in responses
        .wrap(HttpMetricsLayerBuilder::new().build())  // Records HTTP metrics
        .layer(middleware::from_fn(metrics_middleware))
})
```

- **`OtelAxumLayer`**: Creates a tracing span for each HTTP request with standard semantic conventions
- **`OtelInResponseLayer`**: Adds trace context headers to responses for distributed tracing
- **`HttpMetricsLayerBuilder`**: Records HTTP metrics (duration, count) to the OpenTelemetry meter provider

Sources: [examples/axum.rs:59-92](), [examples/axum.rs:14-32]()

### Actix Web Integration Pattern

```rust
// examples/actix-web.rs:59-70
HttpServer::new(|| {
    App::new()
        .wrap(RequestTracing::new())        // Creates request spans via tracing
        .wrap(RequestMetrics::default())    // Records HTTP metrics
        .wrap(CustomRequestCount)           // Custom metrics middleware
        .wrap(Logger::default())
})
```

- **`RequestTracing`**: Creates a tracing span for each HTTP request with semantic conventions
- **`RequestMetrics`**: Records HTTP metrics to the OpenTelemetry meter provider
- **Custom Middleware**: Applications can add additional middleware that interacts with `logfire::u64_counter()` and similar APIs

Sources: [examples/actix-web.rs:59-78](), [examples/actix-web.rs:14-28]()

## Span Context Propagation

A key feature of the bridge architecture is automatic span context propagation:

```mermaid
graph LR
    subgraph "Request Span"
        Middleware["Framework Middleware<br/>Creates tracing::span!"]
        Enter["span.enter()"]
    end
    
    subgraph "Application Code"
        Handler["Route Handler"]
        LogCall["log::info!('message')"]
        SpanCall["logfire::span!('query')"]
    end
    
    subgraph "Bridge Layer"
        LogBridge["LogfireLogger"]
        TracingLayer["LogfireTracingLayer"]
        CurrentSpan["tracing::Span::current()"]
    end
    
    subgraph "OpenTelemetry"
        TraceContext["TraceContext<br/>trace_id + span_id"]
    end
    
    Middleware --> Enter
    Enter --> Handler
    Handler --> LogCall
    Handler --> SpanCall
    
    LogCall --> LogBridge
    LogBridge --> CurrentSpan
    CurrentSpan --> TraceContext
    
    SpanCall --> TracingLayer
    TracingLayer --> TraceContext
```

**Span Context Propagation Flow**

Context propagation mechanism:

1. **Framework Middleware**: Creates a tracing span using `tracing::span!` and enters it
2. **Thread-Local Storage**: The `tracing` crate maintains a thread-local span stack
3. **Log Bridge**: `LogfireLogger` calls `tracing::Span::current()` to query the active span, then extracts `TraceContext` via `span.context()`
4. **Tracing Bridge**: `LogfireTracingLayer` receives the parent span through `tracing_subscriber` APIs
5. **Automatic Correlation**: All logs and child spans automatically inherit the parent's `trace_id` and use the parent's `span_id`

This ensures logs and spans created within HTTP request handlers are automatically associated with the request's trace context without manual propagation.

Sources: [src/bridges/log.rs:28-41](), [src/bridges/tracing.rs:234-246]()

## Level Filtering and Performance

The bridge architecture implements efficient filtering to minimize overhead:

```mermaid
graph TB
    Event["tracing::info!()"]
    StaticFilter["Compile-time check<br/>tracing::max_level_info!"]
    EnvFilter["Runtime EnvFilter<br/>RUST_LOG env var"]
    Enabled["enabled() check<br/>LogfireLogger::enabled()"]
    Process["Process event"]
    Skip["Skip processing"]
    
    Event --> StaticFilter
    StaticFilter -->|"enabled"| EnvFilter
    StaticFilter -->|"disabled"| Skip
    EnvFilter -->|"matches"| Enabled
    EnvFilter -->|"no match"| Skip
    Enabled -->|"true"| Process
    Enabled -->|"false"| Skip
```

**Multi-Level Filtering Architecture**

Filtering happens at three levels:

1. **Compile-Time**: The `tracing` crate provides `max_level_*` features to disable log levels at compile time
2. **Runtime EnvFilter**: `LogfireTracingLayer` wraps the inner layer with `EnvFilter`, enabling dynamic filtering via `RUST_LOG` environment variable
3. **Logger-Level**: `LogfireLogger::enabled()` checks against configured level filters before processing

This multi-level approach ensures minimal overhead for disabled log levels while maintaining runtime configurability for production debugging.

Sources: [src/bridges/tracing.rs:28-49](), [src/bridges/log.rs:18-26]()

## Summary

The ecosystem integration architecture achieves several goals:

| Goal | Implementation |
|------|----------------|
| **Compatibility** | Bridges existing `tracing` and `log` APIs without modification |
| **Visibility** | Converts events to logs for better UI presentation |
| **Real-time Monitoring** | Pending spans provide immediate visibility into long-running operations |
| **Framework Support** | Works with standard OpenTelemetry middleware (axum, actix-web) |
| **Performance** | Multi-level filtering minimizes overhead for disabled log levels |
| **Context Propagation** | Automatic span correlation via `tracing::Span::current()` |

The bridge pattern allows Logfire to integrate seamlessly with the Rust ecosystem while maintaining OpenTelemetry compatibility and providing enhanced features like pending spans and events-as-logs conversion.

Sources: [src/bridges/tracing.rs:1-502](), [src/bridges/log.rs:1-108](), [examples/axum.rs:1-223](), [examples/actix-web.rs:1-244]()

---

