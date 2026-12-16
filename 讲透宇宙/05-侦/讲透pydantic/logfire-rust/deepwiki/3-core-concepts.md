<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 3 Core Concepts · fetched 2026-11-25 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/lib.rs](src/lib.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)

</details>



This page explains the three pillars of observability in logfire-rust: **traces** (spans), **logs**, and **metrics**. It describes how these telemetry signals are represented in the codebase, what attributes logfire adds to them, and how they flow through the system. For detailed usage patterns of each signal type, see [Spans and Tracing](#3.1), [Logging](#3.2), and [Metrics](#3.3).

## Observability Signal Types

Logfire-rust implements the three core observability signal types defined by OpenTelemetry:

| Signal Type | Primary Use Case | Key Characteristics | Entry Points |
|-------------|-----------------|---------------------|--------------|
| **Traces (Spans)** | Track execution flow and timing | Hierarchical, have duration, can be nested | `logfire::span!()`, `tracing::span!()` |
| **Logs** | Record discrete events | Point-in-time, associated with span context | `logfire::info!()`, `log::info!()` |
| **Metrics** | Aggregate measurements | Numerical, support aggregation over time | `logfire::u64_counter()`, `logfire::f64_histogram()` |

All three signal types support **structured attributes** (key-value pairs) for filtering and analysis.

**Sources:** [src/lib.rs:14-18](), [Cargo.toml:22-40]()

## Telemetry Signal Flow

```mermaid
graph TB
    subgraph "Signal Creation"
        SpanMacro["logfire::span!()"]
        TracingSpan["tracing::span!()"]
        LogfireLog["logfire::info!()"]
        StdLog["log::info!()"]
        MetricAPI["logfire::u64_counter()"]
    end
    
    subgraph "Signal Processing"
        TracingLayer["LogfireTracingLayer"]
        LogBridge["LogfireLogger"]
        MeterProvider["SdkMeterProvider"]
    end
    
    subgraph "OpenTelemetry SDK Layer"
        Tracer["SdkTracerProvider"]
        Logger["SdkLoggerProvider"]
        Meter["SdkMeterProvider"]
    end
    
    subgraph "Batch Processors"
        SpanProc["BatchSpanProcessor"]
        LogProc["BatchLogProcessor"]
        MetricProc["PeriodicReader"]
    end
    
    subgraph "Exporters"
        OTLPExport["OTLP Exporters"]
        ConsoleExport["Console Exporters"]
    end
    
    SpanMacro --> TracingLayer
    TracingSpan --> TracingLayer
    LogfireLog --> LogBridge
    StdLog --> LogBridge
    MetricAPI --> MeterProvider
    
    TracingLayer --> Tracer
    TracingLayer --> Logger
    LogBridge --> Logger
    MeterProvider --> Meter
    
    Tracer --> SpanProc
    Logger --> LogProc
    Meter --> MetricProc
    
    SpanProc --> OTLPExport
    SpanProc --> ConsoleExport
    LogProc --> OTLPExport
    LogProc --> ConsoleExport
    MetricProc --> OTLPExport
```

**Key Components:**

- **`LogfireTracingLayer`**: Bridges the `tracing` crate to OpenTelemetry, converting `tracing` events to logs and spans
- **`LogfireLogger`**: Bridges the `log` crate to OpenTelemetry logs
- **`BatchSpanProcessor`** / **`BatchLogProcessor`**: Collect telemetry in batches for efficient export
- **`PeriodicReader`**: Periodically collects and exports metrics

**Sources:** [src/bridges/tracing.rs](), [src/bridges/log.rs](), [src/config.rs]()

## Spans: Hierarchical Execution Tracking

Spans represent units of work with a start and end time. Logfire implements a **pending span** mechanism where spans are emitted twice:

1. **Pending Span**: Emitted immediately when the span is created (for real-time monitoring)
2. **Completed Span**: Emitted when the span ends (with final timing information)

```mermaid
graph LR
    subgraph "Span Lifecycle"
        Create["span!() called"]
        Pending["Pending span exported"]
        Work["Work executes"]
        Complete["Span closed"]
        Final["Final span exported"]
    end
    
    Create --> Pending
    Pending --> Work
    Work --> Complete
    Complete --> Final
```

### Span Attributes

All spans include the following logfire-specific attributes:

| Attribute Key | Type | Purpose | Example Value |
|---------------|------|---------|---------------|
| `logfire.msg` | String | Human-readable span name | `"Processing request"` |
| `logfire.json_schema` | String | JSON schema for structured attributes | `{"type":"object","properties":{...}}` |
| `logfire.level_num` | Integer | Log level (5=DEBUG, 9=INFO, etc.) | `9` |
| `logfire.span_type` | String | Span lifecycle stage | `"pending_span"` or `"span"` |
| `logfire.pending_parent_id` | String | Parent span ID (pending spans only) | `"00000000000000f0"` |
| `busy_ns` | Integer | Time spent executing (final spans only) | `1000000` |
| `idle_ns` | Integer | Time spent waiting (final spans only) | `500000` |

Standard OpenTelemetry attributes are also included:

| Attribute Key | Purpose | Example Value |
|---------------|---------|---------------|
| `code.filepath` | Source file location | `"src/main.rs"` |
| `code.lineno` | Source line number | `42` |
| `code.namespace` | Module path | `"my_app::handler"` |
| `thread.id` | Thread identifier | `1` |
| `thread.name` | Thread name | `"tokio-runtime-worker"` |

**Sources:** [tests/test_basic_exports.rs:104-205](), [tests/test_basic_exports.rs:386-507]()

## Logs: Point-in-Time Events

Logs represent discrete events without duration. In logfire-rust, logs are always associated with the active span context.

### Log Record Structure

```mermaid
graph TB
    subgraph "Log Record (SdkLogRecord)"
        EventName["event_name: Option<String>"]
        Timestamp["timestamp: SystemTime"]
        TraceContext["trace_context: TraceContext"]
        Severity["severity_number: Severity"]
        Body["body: String"]
        Attributes["attributes: KeyValue pairs"]
    end
    
    subgraph "Trace Context"
        TraceID["trace_id: TraceId"]
        SpanID["span_id: SpanId"]
        TraceFlags["trace_flags: TraceFlags"]
    end
    
    TraceContext --> TraceID
    TraceContext --> SpanID
    TraceContext --> TraceFlags
```

### Log Attributes

Logs include similar attributes to spans:

| Attribute Key | Purpose | Example Value |
|---------------|---------|---------------|
| `logfire.json_schema` | Schema for structured attributes | `{"type":"object","properties":{...}}` |
| `code.filepath` | Source file location | `"src/main.rs"` |
| `code.lineno` | Source line number | `42` |
| `code.namespace` | Module path | `"my_app::handler"` |
| `thread.id` | Thread identifier | `1` |
| `thread.name` | Thread name | `"tokio-runtime-worker"` |

Note that logs do **not** include `logfire.msg` - the message is stored in the `body` field and optionally in `event_name`.

**Sources:** [tests/test_basic_exports.rs:1226-1519]()

## Metrics: Numerical Aggregation

Metrics provide numerical measurements that can be aggregated over time. Logfire supports the following metric types:

| Metric Type | Function | Use Case |
|-------------|----------|----------|
| Counter (u64) | `logfire::u64_counter()` | Monotonically increasing values (e.g., request count) |
| Counter (f64) | `logfire::f64_counter()` | Monotonically increasing floating-point values |
| UpDownCounter (i64) | `logfire::i64_up_down_counter()` | Values that can increase or decrease (e.g., active connections) |
| UpDownCounter (f64) | `logfire::f64_up_down_counter()` | Floating-point values that can increase or decrease |
| Histogram (u64) | `logfire::u64_histogram()` | Distribution of values (e.g., request sizes) |
| Histogram (f64) | `logfire::f64_histogram()` | Distribution of floating-point values |
| Exponential Histogram (u64) | `logfire::u64_exponential_histogram()` | High-resolution distributions with exponential bucket boundaries |
| Exponential Histogram (f64) | `logfire::f64_exponential_histogram()` | High-resolution floating-point distributions |
| Gauge (u64) | `logfire::u64_gauge()` | Current value (e.g., memory usage) |
| Gauge (f64) | `logfire::f64_gauge()` | Current floating-point value |
| Gauge (i64) | `logfire::i64_gauge()` | Current signed integer value |

### Metric Collection

Metrics are collected through the OpenTelemetry `MeterProvider`:

```mermaid
graph LR
    subgraph "Metric Creation"
        Counter["u64_counter()"]
        Histogram["f64_histogram()"]
        Gauge["i64_gauge()"]
    end
    
    subgraph "Instruments"
        CounterInst["Counter Instrument"]
        HistoInst["Histogram Instrument"]
        GaugeInst["Gauge Instrument"]
    end
    
    subgraph "Aggregation"
        Reader["PeriodicReader"]
        Pipeline["Metrics Pipeline"]
    end
    
    subgraph "Export"
        Exporter["OTLP Exporter"]
    end
    
    Counter --> CounterInst
    Histogram --> HistoInst
    Gauge --> GaugeInst
    
    CounterInst --> Reader
    HistoInst --> Reader
    GaugeInst --> Reader
    
    Reader --> Pipeline
    Pipeline --> Exporter
```

Metrics are periodically collected by the `PeriodicReader` and exported through the configured exporters.

**Sources:** [src/metrics.rs](), [tests/test_basic_exports.rs:1576-1787](), [Cargo.toml:26-35]()

## Tracing Events as Logs

A key architectural decision in logfire-rust is that **tracing events are converted to logs**, not to OpenTelemetry span events. This provides better visibility in the Logfire platform.

When the `tracing` crate emits an event:

```mermaid
graph LR
    TracingEvent["tracing::info!()"]
    Layer["LogfireTracingLayer::on_event()"]
    LogExporter["LoggerProvider"]
    
    TracingEvent --> Layer
    Layer --> LogExporter
```

The `LogfireTracingLayer` converts the event to an OpenTelemetry log record with:
- The event's span context (trace_id, span_id)
- The event's level mapped to severity
- The event's fields as log attributes

**Sources:** [src/bridges/tracing.rs](), [CHANGELOG.md:58]()

## OpenTelemetry Integration

Logfire-rust is built as an opinionated wrapper around the OpenTelemetry SDK. The relationship between logfire types and OpenTelemetry types is:

| Logfire Type | OpenTelemetry Type | Purpose |
|--------------|-------------------|---------|
| `Logfire` | N/A | Main instance holding providers and lifecycle management |
| `LogfireTracingLayer` | `tracing_subscriber::Layer` | Bridge to convert `tracing` data to OpenTelemetry |
| `LogfireLogger` | `log::Log` | Bridge to convert `log` data to OpenTelemetry |
| N/A | `SdkTracerProvider` | OpenTelemetry span collection |
| N/A | `SdkLoggerProvider` | OpenTelemetry log collection |
| N/A | `SdkMeterProvider` | OpenTelemetry metric collection |

The SDK provides simplified configuration through `LogfireConfigBuilder`, which internally creates and configures all OpenTelemetry providers.

**Sources:** [src/config.rs](), [src/logfire.rs](), [Cargo.toml:22-40]()

## Resource Attributes

All telemetry signals (spans, logs, metrics) share a common `Resource` that describes the service emitting the telemetry:

| Attribute | Configuration Method | Default |
|-----------|---------------------|---------|
| `service.name` | `.with_service_name()` | Binary name |
| `service.version` | `.with_service_version()` | None |
| `deployment.environment.name` | `.with_environment()` | None |
| `telemetry.sdk.name` | Automatic | `"opentelemetry"` |
| `telemetry.sdk.language` | Automatic | `"rust"` |
| `telemetry.sdk.version` | Automatic | OpenTelemetry SDK version |

Additional resource attributes can be set through `AdvancedOptions::with_resource()`.

**Sources:** [tests/test_basic_exports.rs:54-57](), [tests/test_basic_exports.rs:1622-1682]()

## Filtering and Levels

Logfire supports filtering telemetry at multiple levels:

1. **`RUST_LOG` environment variable**: Controls which spans/logs are captured (uses `env_filter` syntax)
2. **`LogfireConfigBuilder::with_default_level_filter()`**: Sets the minimum level for telemetry
3. **`EnvFilter` in `LogfireTracingLayer`**: Runtime filtering of tracing events

The default level is `TRACE`, meaning all telemetry is captured unless filtered.

**Sources:** [src/lib.rs:65-67](), [src/config.rs]()

## Next Steps

For detailed information about each signal type:
- **Spans**: See [Spans and Tracing](#3.1) for span creation, nesting, pending spans, and distributed tracing
- **Logs**: See [Logging](#3.2) for log macros, severity levels, and span correlation
- **Metrics**: See [Metrics](#3.3) for metric types, instruments, and aggregation configuration

---

