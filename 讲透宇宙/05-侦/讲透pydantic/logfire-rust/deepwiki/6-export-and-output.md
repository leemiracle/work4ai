<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 6 Export and Output · fetched 2026-11-25 -->

# Export and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/internal/exporters/console.rs](src/internal/exporters/console.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



This page documents how telemetry data (spans, logs, and metrics) is exported from the logfire-rust SDK to various destinations. It covers the three primary export mechanisms: OTLP exporters for sending data to the Logfire platform or compatible backends, console output for local development, and custom exporters for extensibility.

For information about how telemetry is created and processed before export, see [Core Concepts](#3). For details on testing with in-memory exporters, see [Testing with Logfire](#7.2).

## Export Architecture Overview

The SDK follows a pipeline architecture where telemetry data flows through processors before being exported:

```mermaid
graph TB
    subgraph "Signal Creation"
        Spans["Spans<br/>(LogfireTracingLayer)"]
        Logs["Logs<br/>(LogfireTracer)"]
        Metrics["Metrics<br/>(MeterProvider)"]
    end
    
    subgraph "Batch Processing"
        BatchSpan["BatchSpanProcessor<br/>async, 500ms delay"]
        BatchLog["BatchLogProcessor<br/>async"]
        PeriodicMetric["PeriodicReader<br/>async, periodic"]
    end
    
    subgraph "Console Processing"
        ConsoleSP["SimpleConsoleSpanProcessor"]
        ConsoleLP["SimpleConsoleLogProcessor"]
        ConsoleWriter["ConsoleWriter<br/>shared background thread"]
    end
    
    subgraph "Exporters"
        SpanExp["span_exporter()"]
        LogExp["log_exporter()"]
        MetricExp["metric_exporter()"]
    end
    
    subgraph "Destinations"
        LogfireBackend["Logfire Backend<br/>logfire-us.pydantic.dev<br/>logfire-eu.pydantic.dev"]
        Terminal["Terminal Output<br/>stdout/stderr"]
    end
    
    Spans --> BatchSpan
    Spans --> ConsoleSP
    Logs --> BatchLog
    Logs --> ConsoleLP
    Metrics --> PeriodicMetric
    
    ConsoleSP --> ConsoleWriter
    ConsoleLP --> ConsoleWriter
    
    BatchSpan --> SpanExp
    BatchLog --> LogExp
    PeriodicMetric --> MetricExp
    
    SpanExp --> LogfireBackend
    LogExp --> LogfireBackend
    MetricExp --> LogfireBackend
    
    ConsoleWriter --> Terminal
```

**Sources:** [src/logfire.rs:276-504](), [src/internal/exporters/console.rs:56-82](), [Diagram 1 from overview]

The export system consists of:

1. **Processors**: Batch telemetry data before export (`BatchSpanProcessor`, `BatchLogProcessor`, `PeriodicReader`)
2. **Exporters**: Send batched data to destinations (OTLP exporters, console writer)
3. **Background Runtime**: A dedicated tokio runtime in a separate thread handles async export operations
4. **Destinations**: Logfire platform endpoints or local console output

## Processor Configuration

### Batch Processors

Span and log data flows through batch processors that accumulate telemetry before export:

| Processor Type | Implementation | Configuration | Purpose |
|---------------|----------------|---------------|---------|
| Span Processor | `BatchSpanProcessor<runtime::Tokio>` | 500ms delay | Batches completed spans |
| Log Processor | `BatchLogProcessor<runtime::Tokio>` | Default delay | Batches log records |
| Metric Reader | `PeriodicReader<runtime::Tokio>` | Periodic collection | Collects metrics at intervals |

The batch configuration is set in [src/logfire.rs:745-754]():

```rust
BatchSpanProcessor::builder(
    span_exporter,
    runtime::Tokio,
)
.with_batch_config(
    BatchConfigBuilder::default()
        .with_scheduled_delay(Duration::from_millis(500)) // 500 matches Python
        .build(),
)
.build()
```

**Sources:** [src/logfire.rs:745-754](), [src/logfire.rs:756-762](), [src/logfire.rs:764-774]()

### Console Processors

Console output uses simple processors that immediately forward telemetry to a shared writer:

```mermaid
graph LR
    subgraph "Processors"
        SSP["SimpleConsoleSpanProcessor"]
        SLP["SimpleConsoleLogProcessor"]
    end
    
    subgraph "Shared State"
        Channel["mpsc::Sender<ConsoleItem>"]
        Thread["Background Thread<br/>ConsoleSharedState"]
    end
    
    subgraph "Output"
        Writer["ConsoleWriter<br/>format and write"]
        Target["Target<br/>Stdout/Stderr/Pipe"]
    end
    
    SSP -->|"send(Span)"| Channel
    SLP -->|"send(Log)"| Channel
    Channel --> Thread
    Thread -->|"write_batch()"| Writer
    Writer --> Target
```

**Sources:** [src/internal/exporters/console.rs:56-82](), [src/internal/exporters/console.rs:26-53]()

The console processors share a single background thread to avoid blocking the main thread during I/O operations. This design prevents deadlocks when export operations are called from async contexts [src/internal/exporters/console.rs:700-722]().

## Background Export Runtime

All OTLP exporters run on a dedicated background runtime created by [src/logfire.rs:686-788]():

```mermaid
sequenceDiagram
    participant Config as LogfireConfigBuilder
    participant Spawn as spawn_runtime_and_exporters()
    participant Runtime as Tokio Runtime Thread
    participant Exporters as OTLP Exporters
    participant Processors as Batch Processors
    
    Config->>Spawn: Create exporters
    Spawn->>Runtime: spawn background thread
    Note over Runtime: Telemetry suppression enabled
    Spawn->>Exporters: Create span/log/metric exporters
    Note over Exporters: Constructed inside runtime context
    Spawn->>Processors: Create processors with exporters
    Processors-->>Config: Return configured processors
    
    Note over Runtime: Runs until shutdown signal
    Config->>Runtime: Send shutdown via oneshot channel
    Runtime->>Runtime: Exit gracefully
```

**Sources:** [src/logfire.rs:686-788]()

Key aspects of the background runtime:

1. **Thread Isolation**: Runs in a dedicated thread named `"logfire-export-runtime"` [src/logfire.rs:729-738]()
2. **Telemetry Suppression**: Uses `Context::enter_telemetry_suppressed_scope()` to prevent export operations from generating telemetry [src/logfire.rs:707-719]()
3. **Graceful Shutdown**: Listens on a oneshot channel for shutdown signals [src/logfire.rs:726-727](), [src/logfire.rs:129-136]()
4. **Runtime Context**: Exporters are created with `handle.enter()` to bind them to the background runtime [src/logfire.rs:743]()

## OTLP Export Configuration

### Feature Flags and Protocols

The SDK supports three OTLP export protocols via feature flags in [Cargo.toml:97-115]():

| Feature Flag | Protocol | Transport | Default | Use Case |
|--------------|----------|-----------|---------|----------|
| `export-http-protobuf` | HTTP | Protobuf | ✓ | Default, smaller binary size |
| `export-grpc` | gRPC | Protobuf | | Bi-directional streaming, advanced features |
| `export-http-json` | HTTP | JSON | | Debugging, human-readable |

```mermaid
graph TB
    subgraph "Feature Flags"
        HTTPProto["export-http-protobuf<br/>(default)"]
        GRPC["export-grpc"]
        HTTPJSON["export-http-json"]
    end
    
    subgraph "Dependencies"
        HTTPProto --> ReqwestProto["opentelemetry-otlp/http-proto<br/>opentelemetry-otlp/reqwest-client"]
        GRPC --> TonicDeps["opentelemetry-otlp/grpc-tonic<br/>dep:tonic<br/>dep:http"]
        HTTPJSON --> ReqwestJSON["opentelemetry-otlp/http-json<br/>opentelemetry-otlp/reqwest-client"]
    end
    
    subgraph "Runtime Requirements"
        ReqwestProto --> NoAsync["Works in any context"]
        TonicDeps --> RequireTokio["Requires tokio runtime"]
        ReqwestJSON --> NoAsync2["Works in any context"]
    end
```

**Sources:** [Cargo.toml:97-115]()

### Exporter Creation

Exporters are created by helper functions in the `crate::exporters` module (referenced but not shown in provided files):

- `span_exporter(logfire_base_url, http_headers)` - Creates span exporter [src/logfire.rs:746]()
- `log_exporter(logfire_base_url, http_headers)` - Creates log exporter [src/logfire.rs:758]()
- `metric_exporter(logfire_base_url, http_headers)` - Creates metric exporter [src/logfire.rs:767]()

All exporters are configured with:
- Base URL determined by token region or explicit configuration
- Authorization header with bearer token [src/logfire.rs:362-365]()

### Region Detection

The SDK automatically detects the Logfire region from the token format:

```mermaid
graph TD
    Token["Token Configuration"]
    
    Token --> HasToken{Token<br/>provided?}
    HasToken -->|No| NoExport["Skip OTLP export"]
    HasToken -->|Yes| CheckBaseURL{Base URL<br/>configured?}
    
    CheckBaseURL -->|Yes| UseConfigured["Use configured base_url"]
    CheckBaseURL -->|No| InferRegion["get_base_url_from_token(token)"]
    
    InferRegion --> USRegion["logfire-us.pydantic.dev"]
    InferRegion --> EURegion["logfire-eu.pydantic.dev"]
    
    UseConfigured --> SendData["Configure OTLP exporters"]
    USRegion --> SendData
    EURegion --> SendData
```

**Sources:** [src/logfire.rs:358-375](), [src/config:get_base_url_from_token referenced]

The region detection logic is in `get_base_url_from_token()` (not shown in provided files but referenced in [src/logfire.rs:371]()).

### Shutdown and Flushing

The SDK provides mechanisms to ensure data is exported before shutdown:

| Method | Behavior | Use Case |
|--------|----------|----------|
| `force_flush()` | Synchronously flushes all providers | AWS Lambda, explicit checkpoints [src/logfire.rs:98-112]() |
| `shutdown()` | Flushes and closes all resources | Application exit [src/logfire.rs:122-138]() |
| `ShutdownGuard` | RAII guard, automatic on drop | Recommended pattern [src/logfire.rs:69-96]() |

Example usage:
```rust
// Recommended: automatic shutdown
let guard = logfire.shutdown_guard();
// ... application logic ...
guard.shutdown()?; // Explicit shutdown

// Or rely on Drop
{
    let _guard = logfire.shutdown_guard();
    // ... application logic ...
} // Automatic shutdown on scope exit
```

The shutdown process [src/logfire.rs:122-138]():
1. Enters telemetry suppression context (prevents shutdown logs)
2. Shuts down tracer provider
3. Shuts down meter provider
4. Shuts down logger provider
5. Signals background runtime thread to exit

**Sources:** [src/logfire.rs:98-138](), [src/logfire.rs:507-543]()

## Console Output

Console output provides formatted, human-readable telemetry for local development. It supports both spans and logs with customizable formatting.

### ConsoleWriter Configuration

The `ConsoleWriter` is configured via `ConsoleOptions`:

```mermaid
graph TB
    ConsoleOpts["ConsoleOptions"]
    
    ConsoleOpts --> Target["target<br/>Stdout/Stderr/Pipe"]
    ConsoleOpts --> Colors["colors<br/>Always/Never/Auto"]
    ConsoleOpts --> MinLevel["min_log_level<br/>Level filter"]
    ConsoleOpts --> Timestamps["include_timestamps<br/>bool (deprecated)"]
    
    Target --> Stdout["Target::Stdout"]
    Target --> Stderr["Target::Stderr"]
    Target --> Pipe["Target::Pipe(Arc<Mutex<Vec<u8>>>)"]
    
    Colors --> Auto["Auto: detect terminal"]
    Colors --> Always["Always: force colors"]
    Colors --> Never["Never: plain text"]
```

**Sources:** [src/internal/exporters/console.rs:231-253](), [src/config/ConsoleOptions referenced]

### Output Formatting

The console writer formats output with the following structure:

```
[timestamp] LEVEL target message key1=value1, key2=value2
```

| Component | Description | Example | Code Reference |
|-----------|-------------|---------|----------------|
| Timestamp | ISO 8601 format | `1970-01-01T00:00:00.000000Z` | [src/internal/exporters/console.rs:332-339]() |
| Level | Severity level | `INFO`, `DEBUG`, `ERROR` | [src/internal/exporters/console.rs:220-229]() |
| Target | Module path | `my_app::handlers` | [src/internal/exporters/console.rs:308]() |
| Message | Log/span message | `Processing request` | [src/internal/exporters/console.rs:295-296]() |
| Attributes | Key-value pairs | `user_id=42, status=200` | [src/internal/exporters/console.rs:354-363]() |

### Theme and Styling

The console writer supports two themes controlled by the `colors` configuration:

```mermaid
graph LR
    subgraph "THEME_COLORS"
        TC_Trace["TRACE: Purple"]
        TC_Debug["DEBUG: Blue"]
        TC_Info["INFO: Green"]
        TC_Warn["WARN: Yellow"]
        TC_Error["ERROR: Red"]
        TC_Dimmed["Timestamps/Target: Dimmed"]
        TC_Bold["Message: Bold"]
    end
    
    subgraph "THEME_PLAIN"
        TP_All["All levels: No styling"]
    end
    
    Detection["Color Detection"] --> IsTerminal{Is Terminal?}
    IsTerminal -->|Yes| THEME_COLORS
    IsTerminal -->|No| THEME_PLAIN
    
    Force["colors = Always"] --> THEME_COLORS
    Disable["colors = Never"] --> THEME_PLAIN
```

**Sources:** [src/internal/exporters/console.rs:164-218](), [src/internal/exporters/console.rs:238-252]()

The themes are defined as static constants:
- `THEME_COLORS` [src/internal/exporters/console.rs:193-204]() - Colored output with ANSI codes
- `THEME_PLAIN` [src/internal/exporters/console.rs:206-218]() - Plain text output

### Filtering

Console output is filtered at two levels:

1. **EnvFilter**: Applied before console processing (controlled by `RUST_LOG` or `default_level_filter`)
2. **min_log_level**: Applied during console formatting [src/internal/exporters/console.rs:299-305]()

```rust
// Check if level passes min_log_level threshold
if level_num < tracing_level_to_severity(self.options.min_log_level) as i64 {
    return Ok(()); // Skip output
}
```

**Sources:** [src/internal/exporters/console.rs:299-305](), [src/internal/exporters/console.rs:656-696]()

### Attribute Filtering

Certain internal attributes are filtered from console output to reduce noise:

| Filtered Attribute | Purpose |
|-------------------|---------|
| `logfire.span_type` | Internal span classification |
| `logfire.json_schema` | Schema metadata |
| `logfire.pending_parent_id` | Pending span tracking |
| `code.filepath` | Source location |
| `code.lineno` | Source location |
| `thread.id` | Thread information |
| `thread.name` | Thread information |
| `logfire.null_args` | Null argument tracking |
| `busy_ns` / `idle_ns` | Performance metrics |

**Sources:** [src/internal/exporters/console.rs:310-319](), [src/internal/exporters/console.rs:386-394]()

### Background Processing

Console output uses a shared background thread to prevent blocking:

```mermaid
sequenceDiagram
    participant App as Application Thread
    participant SSP as SimpleConsoleSpanProcessor
    participant Channel as mpsc::channel
    participant BG as Background Thread
    participant Writer as ConsoleWriter
    participant Terminal as stdout/stderr
    
    App->>SSP: on_end(span)
    SSP->>Channel: send(ConsoleItem::Span)
    Note over Channel: Non-blocking send
    
    par Async Processing
        BG->>Channel: recv() - blocks
        Channel-->>BG: ConsoleItem::Span
        BG->>Writer: write_batch(&[span])
        Writer->>Terminal: formatted output
    end
    
    App->>App: Continue without blocking
```

**Sources:** [src/internal/exporters/console.rs:56-82](), [src/internal/exporters/console.rs:62-69]()

This design prevents deadlocks when console output is triggered from async contexts [src/internal/exporters/console.rs:700-722]().

## Custom Exporters

The SDK supports adding custom processors and readers for extensibility.

### Adding Custom Span Processors

Custom span processors can be added via `with_additional_span_processor()`:

```rust
use opentelemetry_sdk::trace::SpanProcessor;

let custom_processor = MyCustomSpanProcessor::new();

let logfire = logfire::configure()
    .with_additional_span_processor(custom_processor)
    .finish()?;
```

**Sources:** [src/logfire.rs:405-407]()

All span processors receive:
1. Resource attributes from the provider [src/logfire.rs:347-354]()
2. Span events via `on_start()` and `on_end()` callbacks
3. Shutdown signals via `shutdown_with_timeout()`

### Adding Custom Log Processors

Custom log processors are added via `AdvancedOptions::with_log_processor()`:

```rust
use opentelemetry_sdk::logs::LogProcessor;
use logfire::config::AdvancedOptions;

let custom_log_processor = MyCustomLogProcessor::new();

let logfire = logfire::configure()
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(custom_log_processor)
    )
    .finish()?;
```

**Sources:** [src/logfire.rs:440-442]()

### Adding Custom Metric Readers

Custom metric readers are added via `MetricsOptions`:

```rust
use opentelemetry_sdk::metrics::reader::MetricReader;
use logfire::config::{MetricsOptions, BoxedMetricReader};

let custom_reader = MyCustomMetricReader::new();

let logfire = logfire::configure()
    .with_metrics(Some(MetricsOptions {
        additional_readers: vec![BoxedMetricReader::new(Box::new(custom_reader))],
    }))
    .finish()?;
```

**Sources:** [src/logfire.rs:412-416]()

### In-Memory Exporters for Testing

For testing, the SDK supports in-memory exporters:

```mermaid
graph TB
    subgraph "Test Configuration"
        Config["configure()"]
        Local["local()"]
        NoBackend["send_to_logfire(false)"]
    end
    
    subgraph "In-Memory Exporters"
        SpanExporter["InMemorySpanExporter"]
        LogExporter["InMemoryLogExporter"]
        MetricExporter["InMemoryMetricExporter"]
    end
    
    subgraph "Test Verification"
        GetSpans["get_finished_spans()"]
        GetLogs["get_emitted_logs()"]
        GetMetrics["get_finished_metrics()"]
    end
    
    Config --> Local
    Local --> NoBackend
    NoBackend --> SpanExporter
    NoBackend --> LogExporter
    NoBackend --> MetricExporter
    
    SpanExporter --> GetSpans
    LogExporter --> GetLogs
    MetricExporter --> GetMetrics
```

**Sources:** [src/logfire.rs:1116-1146]() (test example), [opentelemetry_sdk testing features]

For detailed information about testing utilities, see [Testing with Logfire](#7.2).

### Processor Lifecycle

All processors implement the lifecycle pattern:

| Method | Purpose | Called When |
|--------|---------|-------------|
| `on_start()` | Initialize span state | Span begins |
| `on_end()` / `emit()` | Process completed telemetry | Span/log completes |
| `force_flush()` | Synchronously export buffered data | Explicit flush request |
| `shutdown_with_timeout()` | Clean up resources | SDK shutdown |

The shutdown sequence ensures all processors are properly terminated [src/logfire.rs:122-138]():

```rust
pub fn shutdown(&self) -> Result<(), ShutdownError> {
    let _guard = Context::enter_telemetry_suppressed_scope();
    
    self.tracer_provider.shutdown()?;
    self.meter_provider.shutdown()?;
    self.logger_provider.shutdown()?;
    
    // Signal background runtime
    if let Ok(mut sender_guard) = self.shutdown_sender.lock() {
        if let Some(sender) = sender_guard.take() {
            let _ = sender.send(());
        }
    }
    
    Ok(())
}
```

**Sources:** [src/logfire.rs:122-138]()

---

