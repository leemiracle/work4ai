<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 8 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridges/tracing.rs](src/bridges/tracing.rs)
- [src/config.rs](src/config.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the logfire-rust SDK's internal architecture, explaining the layered design, component relationships, and key architectural decisions. It serves as an entry point for understanding how the SDK is structured and why specific design choices were made.

For detailed information about specific subsystems, see:
- [Internal Architecture](#8.1) - Provider architecture, background runtime, and batch processors
- [OpenTelemetry Integration](#8.2) - OpenTelemetry SDK wrapping and compatibility
- [Configuration](#2.1) - Configuration API and options
- [Ecosystem Integration](#5) - Integration with tracing, log, and web frameworks

---

## Architectural Overview

The logfire-rust SDK follows a **layered architecture** where each layer has well-defined responsibilities and clear boundaries. The design prioritizes ecosystem compatibility over creating a standalone observability solution.

```mermaid
graph TB
    subgraph "Layer 1: User API"
        UserMacros["span!<br/>info!/debug!/error!<br/>u64_counter/histogram"]
        UserCode["Application Code"]
    end
    
    subgraph "Layer 2: Integration Bridges"
        TracingBridge["LogfireTracingLayer<br/>(src/bridges/tracing.rs)"]
        LogBridge["LogfireLogger<br/>(src/bridges/log.rs)"]
    end
    
    subgraph "Layer 3: Core SDK"
        ConfigBuilder["LogfireConfigBuilder<br/>(src/config.rs)"]
        LogfireInstance["Logfire<br/>(src/logfire.rs)"]
        LogfireTracer["LogfireTracer<br/>(src/internal/logfire_tracer.rs)"]
    end
    
    subgraph "Layer 4: OpenTelemetry SDK"
        SdkTracerProvider["SdkTracerProvider"]
        SdkMeterProvider["SdkMeterProvider"]
        SdkLoggerProvider["SdkLoggerProvider"]
        Processors["BatchSpanProcessor<br/>BatchLogProcessor<br/>PeriodicReader"]
    end
    
    subgraph "Layer 5: Export"
        OTLPExporters["OTLP Exporters<br/>(HTTP/gRPC/JSON)"]
        ConsoleExporters["Console Processors"]
        CustomExporters["Custom Processors"]
    end
    
    subgraph "Layer 6: Destinations"
        LogfireBackend["Logfire Platform"]
        Console["Console/Terminal"]
        CustomDest["Custom Destinations"]
    end
    
    UserMacros --> TracingBridge
    UserMacros --> LogfireTracer
    UserCode --> TracingBridge
    UserCode --> LogBridge
    
    TracingBridge --> LogfireTracer
    LogBridge --> LogfireTracer
    
    ConfigBuilder --> LogfireInstance
    LogfireInstance --> SdkTracerProvider
    LogfireInstance --> SdkMeterProvider
    LogfireInstance --> SdkLoggerProvider
    
    LogfireTracer --> SdkTracerProvider
    LogfireTracer --> SdkLoggerProvider
    
    SdkTracerProvider --> Processors
    SdkMeterProvider --> Processors
    SdkLoggerProvider --> Processors
    
    Processors --> OTLPExporters
    Processors --> ConsoleExporters
    Processors --> CustomExporters
    
    OTLPExporters --> LogfireBackend
    ConsoleExporters --> Console
    CustomExporters --> CustomDest
```

**Architectural Principles**

| Principle | Implementation |
|-----------|----------------|
| **Ecosystem Integration** | Wraps existing Rust observability libraries rather than replacing them |
| **Layered Separation** | Each layer depends only on layers below it |
| **OpenTelemetry First** | Built on OpenTelemetry SDK as the foundation |
| **Async Export Isolation** | Background runtime prevents blocking application code |
| **Flexible Configuration** | Builder pattern with multiple configuration sources |
| **RAII Lifecycle** | Automatic cleanup through Rust ownership semantics |

Sources: [src/logfire.rs:1-234](), [src/config.rs:25-202](), [src/bridges/tracing.rs:15-48]()

---

## Component Architecture

The following diagram shows the key components and their relationships, using actual code entity names to bridge natural language descriptions to concrete code symbols.

```mermaid
graph TB
    subgraph "Configuration System"
        LogfireConfigBuilder["LogfireConfigBuilder"]
        ConsoleOptions["ConsoleOptions"]
        AdvancedOptions["AdvancedOptions"]
        MetricsOptions["MetricsOptions"]
        SendToLogfire["SendToLogfire enum"]
    end
    
    subgraph "Core Instance"
        Logfire["Logfire struct"]
        ShutdownGuard["ShutdownGuard<br/>RAII cleanup"]
        LOCAL_TRACER["LOCAL_TRACER<br/>thread_local"]
        GLOBAL_TRACER["GLOBAL_TRACER<br/>static OnceLock"]
    end
    
    subgraph "Tracer and Providers"
        LogfireTracer["LogfireTracer"]
        TracerInner["opentelemetry_sdk::trace::Tracer"]
        MeterProvider["SdkMeterProvider"]
        LoggerProvider["SdkLoggerProvider"]
    end
    
    subgraph "Bridge Components"
        LogfireTracingLayer["LogfireTracingLayer<S>"]
        LogfireTracingLayerInner["LogfireTracingLayerInner<S>"]
        OpenTelemetryLayer["tracing_opentelemetry::OpenTelemetryLayer"]
        MetricsLayer["tracing_opentelemetry::MetricsLayer"]
        LogfireLogger["LogfireLogger"]
    end
    
    subgraph "Processing Pipeline"
        BatchSpanProcessor["BatchSpanProcessor<runtime::Tokio>"]
        BatchLogProcessor["BatchLogProcessor<runtime::Tokio>"]
        PeriodicReader["PeriodicReader<runtime::Tokio>"]
        ConsoleSpanProcessor["SimpleConsoleSpanProcessor"]
        ConsoleLogProcessor["SimpleConsoleLogProcessor"]
    end
    
    subgraph "Background Runtime"
        TokioRuntime["tokio::Runtime<br/>current_thread"]
        ShutdownChannel["oneshot::Sender<br/>oneshot::Receiver"]
        TelemetrySuppression["Context::enter_telemetry_suppressed_scope"]
    end
    
    LogfireConfigBuilder --> |"finish()"| Logfire
    LogfireConfigBuilder --> ConsoleOptions
    LogfireConfigBuilder --> AdvancedOptions
    LogfireConfigBuilder --> MetricsOptions
    
    Logfire --> LogfireTracer
    Logfire --> TracerInner
    Logfire --> MeterProvider
    Logfire --> LoggerProvider
    Logfire --> ShutdownChannel
    Logfire --> |"creates"| ShutdownGuard
    
    LogfireTracer --> |"wraps"| TracerInner
    LogfireTracer --> MeterProvider
    LogfireTracer --> LoggerProvider
    
    LogfireTracingLayer --> |"contains"| LogfireTracingLayerInner
    LogfireTracingLayerInner --> OpenTelemetryLayer
    LogfireTracingLayerInner --> MetricsLayer
    LogfireTracingLayerInner --> LogfireTracer
    
    LogfireLogger --> LogfireTracer
    
    LogfireTracer --> |"uses"| BatchSpanProcessor
    LogfireTracer --> |"uses"| BatchLogProcessor
    LogfireTracer --> |"uses"| ConsoleSpanProcessor
    LogfireTracer --> |"uses"| ConsoleLogProcessor
    
    MeterProvider --> PeriodicReader
    
    BatchSpanProcessor --> TokioRuntime
    BatchLogProcessor --> TokioRuntime
    PeriodicReader --> TokioRuntime
    
    TokioRuntime --> TelemetrySuppression
    TokioRuntime --> ShutdownChannel
    
    GLOBAL_TRACER --> |"stores"| LogfireTracer
    LOCAL_TRACER --> |"stores"| LogfireTracer
```

**Component Responsibilities**

| Component | Responsibility | Location |
|-----------|----------------|----------|
| `LogfireConfigBuilder` | Configuration gathering and validation | [src/config.rs:27-202]() |
| `Logfire` | Main SDK instance, provider management | [src/logfire.rs:58-234]() |
| `LogfireTracer` | Internal telemetry handler, exports spans/logs | [src/internal/logfire_tracer.rs]() |
| `LogfireTracingLayer` | Bridge to `tracing` crate | [src/bridges/tracing.rs:20-48]() |
| `LogfireLogger` | Bridge to `log` crate | [src/bridges/log.rs]() |
| `ShutdownGuard` | RAII-based cleanup on drop | [src/logfire.rs:512-543]() |

Sources: [src/logfire.rs:58-67](), [src/config.rs:27-75](), [src/bridges/tracing.rs:15-58]()

---

## Runtime Model

The SDK uses a **dedicated background thread with a single-threaded Tokio runtime** for all async export operations. This architectural decision isolates async operations from the application's runtime and prevents telemetry from generating its own telemetry.

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant Builder as "LogfireConfigBuilder::finish()"
    participant SpawnFn as "spawn_runtime_and_exporters()"
    participant BGThread as "Background Thread<br/>(logfire-export-runtime)"
    participant TokioRT as "Tokio Runtime<br/>(current_thread)"
    participant Exporters as "OTLP Exporters"
    
    App->>Builder: configure().finish()
    Builder->>SpawnFn: call with base_url, headers
    
    Note over SpawnFn: Create runtime with<br/>on_thread_start/stop hooks
    SpawnFn->>TokioRT: Builder::new_current_thread()
    SpawnFn->>TokioRT: on_thread_start(enter_telemetry_suppressed_scope)
    
    SpawnFn->>BGThread: spawn thread
    BGThread->>TokioRT: Enter suppressed context
    BGThread->>TokioRT: rt.block_on(shutdown_rx)
    
    Note over SpawnFn: Create processors within<br/>runtime context
    SpawnFn->>TokioRT: handle.enter()
    SpawnFn->>Exporters: Create OTLP exporters
    SpawnFn->>SpawnFn: BatchSpanProcessor::builder()
    SpawnFn->>SpawnFn: BatchLogProcessor::builder()
    SpawnFn->>SpawnFn: PeriodicReader::builder()
    
    SpawnFn-->>Builder: Return processors + shutdown_tx
    Builder-->>App: Return Logfire instance
    
    Note over App,BGThread: Application runs...<br/>processors batch telemetry
    
    App->>Exporters: Processors export in batches
    Exporters->>BGThread: Async operations on runtime
    
    Note over App: Application shutdown
    App->>Builder: logfire.shutdown()
    Builder->>BGThread: Send shutdown signal
    BGThread->>TokioRT: Exit block_on(shutdown_rx)
    BGThread->>BGThread: Thread exits
```

**Runtime Configuration**

| Aspect | Configuration | Rationale |
|--------|--------------|-----------|
| **Thread Model** | Single dedicated background thread | Isolation, predictable resource usage |
| **Tokio Flavor** | `current_thread` | Simpler, no need for work-stealing |
| **Telemetry Suppression** | `on_thread_start` hook | Prevent infinite recursion of telemetry |
| **Shutdown** | `oneshot` channel | Clean shutdown signal propagation |
| **Batch Delay** | 500ms (spans) | Matches Python SDK, balances latency/throughput |

Sources: [src/logfire.rs:686-788](), [src/logfire.rs:377-394]()

---

## Processor Architecture

The SDK uses **batch processors** for all telemetry signals to optimize network usage and reduce overhead. Each processor type has specific configuration parameters.

```mermaid
graph LR
    subgraph "Span Processing"
        SpanData["Span Data"]
        SpanProcessor["BatchSpanProcessor<br/>500ms delay<br/>async batching"]
        SpanExporter["OTLP Span Exporter"]
    end
    
    subgraph "Log Processing"
        LogRecord["Log Records"]
        LogProcessor["BatchLogProcessor<br/>async batching"]
        LogExporter["OTLP Log Exporter"]
    end
    
    subgraph "Metric Processing"
        MetricData["Metric Data"]
        MetricReader["PeriodicReader<br/>periodic collection"]
        MetricExporter["OTLP Metric Exporter"]
    end
    
    subgraph "Console Processing"
        ConsoleSpan["Console Spans"]
        ConsoleLog["Console Logs"]
        ConsoleSpanProc["SimpleConsoleSpanProcessor<br/>non-blocking write"]
        ConsoleLogProc["SimpleConsoleLogProcessor<br/>non-blocking write"]
        ConsoleWriter["ConsoleWriter<br/>formatted output"]
    end
    
    SpanData --> SpanProcessor
    SpanProcessor --> SpanExporter
    
    LogRecord --> LogProcessor
    LogProcessor --> LogExporter
    
    MetricData --> MetricReader
    MetricReader --> MetricExporter
    
    ConsoleSpan --> ConsoleSpanProc
    ConsoleSpanProc --> ConsoleWriter
    
    ConsoleLog --> ConsoleLogProc
    ConsoleLogProc --> ConsoleWriter
```

**Processor Configuration**

| Processor Type | Batch Config | Runtime | Purpose |
|----------------|-------------|---------|----------|
| `BatchSpanProcessor` | 500ms scheduled delay | `runtime::Tokio` | Span export to OTLP |
| `BatchLogProcessor` | Default config | `runtime::Tokio` | Log export to OTLP |
| `PeriodicReader` | Default interval | `runtime::Tokio` | Metric export to OTLP |
| `SimpleConsoleSpanProcessor` | Immediate | Background thread | Console output |
| `SimpleConsoleLogProcessor` | Immediate | Background thread | Console output |

Sources: [src/logfire.rs:745-774](), [src/internal/exporters/console.rs]()

---

## Configuration Architecture

Configuration follows a **builder pattern with multi-source resolution**, allowing values to come from code, environment variables, or credential files with a defined precedence order.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CodeConfig["Programmatic<br/>builder methods"]
        EnvVars["Environment Variables<br/>LOGFIRE_TOKEN, RUST_LOG"]
        CredFile[".logfire/logfire_credentials.json"]
    end
    
    subgraph "Resolution Logic"
        OptionalConfigValue["OptionalConfigValue<T>"]
        ConfigValue["ConfigValue<T>"]
        ParseConfigValue["ParseConfigValue trait"]
    end
    
    subgraph "Configuration Values"
        Token["token: Option<String>"]
        ServiceName["service_name: Option<String>"]
        SendToLogfireEnum["send_to_logfire: Option<SendToLogfire>"]
        ConsoleOpts["console_options: Option<ConsoleOptions>"]
    end
    
    subgraph "Builder Processing"
        Validate["Validation"]
        TokenResolution["Token Resolution<br/>code → env → file"]
        BaseURLDetection["Base URL Detection<br/>from token region"]
        ProviderCreation["Provider Creation"]
    end
    
    CodeConfig --> Token
    CodeConfig --> ServiceName
    CodeConfig --> SendToLogfireEnum
    CodeConfig --> ConsoleOpts
    
    EnvVars --> OptionalConfigValue
    EnvVars --> ConfigValue
    CredFile --> Token
    
    OptionalConfigValue --> ParseConfigValue
    ConfigValue --> ParseConfigValue
    
    Token --> TokenResolution
    ServiceName --> Validate
    SendToLogfireEnum --> Validate
    
    TokenResolution --> BaseURLDetection
    Validate --> ProviderCreation
    BaseURLDetection --> ProviderCreation
```

**Configuration Precedence (Highest to Lowest)**

1. **Programmatic** - Values set via builder methods
2. **Environment Variables** - `LOGFIRE_TOKEN`, `LOGFIRE_SERVICE_NAME`, etc.
3. **Credential File** - `.logfire/logfire_credentials.json`
4. **Defaults** - Built-in default values

**Multi-Source Resolution Implementation**

The resolution is implemented through helper types:

- `ConfigValue<T>` - Required configuration with default value [src/config.rs:662-688]()
- `OptionalConfigValue<T>` - Optional configuration [src/config.rs:690-713]()
- `try_resolve_from_env()` - Generic resolution function [src/config.rs:715-734]()

Sources: [src/config.rs:662-753](), [src/logfire.rs:236-274](), [src/logfire.rs:277-504]()

---

## Lifecycle Management

The SDK uses **RAII (Resource Acquisition Is Initialization)** principles for automatic cleanup, combined with explicit shutdown methods for control.

```mermaid
stateDiagram-v2
    [*] --> Unconfigured
    
    Unconfigured --> Building: configure()
    
    Building --> Building: with_token()<br/>with_service_name()<br/>with_console()<br/>etc.
    
    Building --> Configuring: finish()
    
    Configuring --> RuntimeSpawn: send_to_logfire=true
    Configuring --> ProviderInit: send_to_logfire=false
    
    RuntimeSpawn --> ProviderInit: Background thread started
    
    ProviderInit --> GlobalState: local=false
    ProviderInit --> LocalState: local=true
    
    GlobalState --> Active: Logfire instance
    LocalState --> Active: Logfire instance
    
    Active --> GuardCreated: shutdown_guard()
    GuardCreated --> Active: Guard held
    
    Active --> Flushing: force_flush()
    Flushing --> Active: Flush complete
    
    Active --> ShuttingDown: shutdown() or Drop(ShutdownGuard)
    GuardCreated --> ShuttingDown: Drop(ShutdownGuard)
    
    ShuttingDown --> ProviderShutdown: tracer_provider.shutdown()
    ProviderShutdown --> MeterShutdown: meter_provider.shutdown()
    MeterShutdown --> LoggerShutdown: logger_provider.shutdown()
    LoggerShutdown --> RuntimeShutdown: Send shutdown signal
    RuntimeShutdown --> [*]
```

**Lifecycle Phases**

| Phase | Key Operations | Code Location |
|-------|---------------|---------------|
| **Configuration** | Builder pattern, value resolution | [src/config.rs:77-202]() |
| **Initialization** | Provider creation, runtime spawn | [src/logfire.rs:277-504]() |
| **Active** | Telemetry collection and export | Throughout |
| **Flushing** | Force export of buffered data | [src/logfire.rs:107-112]() |
| **Shutdown** | Provider cleanup, thread join | [src/logfire.rs:122-138]() |

**RAII Pattern**

The `ShutdownGuard` ensures cleanup even during panics:

```rust
// From src/logfire.rs:512-543
pub struct ShutdownGuard {
    logfire: Option<Logfire>,
}

impl Drop for ShutdownGuard {
    fn drop(&mut self) {
        if let Err(error) = self.shutdown_inner() {
            eprintln!("failed to shutdown logfire cleanly: {error:#?}");
        }
    }
}
```

Sources: [src/logfire.rs:92-96](), [src/logfire.rs:122-138](), [src/logfire.rs:512-543]()

---

## Global vs Local Configuration

The SDK supports two configuration modes to handle different use cases, particularly testing scenarios where global state can cause issues.

```mermaid
graph TB
    subgraph "Global Mode (local=false)"
        GlobalConfig["LogfireConfigBuilder<br/>local=false"]
        GlobalInit["Initialize Providers"]
        SetGlobalTracing["tracing::subscriber::set_global_default"]
        SetGlobalLog["log::set_logger"]
        SetGlobalMeter["opentelemetry::global::set_meter_provider"]
        SetGlobalPropagator["set_text_map_propagator"]
        GlobalTracerStore["GLOBAL_TRACER.set()"]
        GlobalTracerAccess["Access via GLOBAL_TRACER"]
    end
    
    subgraph "Local Mode (local=true)"
        LocalConfig["LogfireConfigBuilder<br/>local=true"]
        LocalInit["Initialize Providers"]
        NoGlobalState["Skip global state"]
        LocalTracerStore["LOCAL_TRACER thread_local"]
        LocalTracerAccess["Access via LOCAL_TRACER"]
        LocalGuard["LocalLogfireGuard<br/>RAII cleanup"]
    end
    
    GlobalConfig --> GlobalInit
    GlobalInit --> SetGlobalTracing
    GlobalInit --> SetGlobalLog
    GlobalInit --> SetGlobalMeter
    GlobalInit --> SetGlobalPropagator
    GlobalInit --> GlobalTracerStore
    GlobalTracerStore --> GlobalTracerAccess
    
    LocalConfig --> LocalInit
    LocalInit --> NoGlobalState
    LocalInit --> LocalTracerStore
    LocalTracerStore --> LocalTracerAccess
    LocalTracerAccess --> LocalGuard
```

**Mode Comparison**

| Aspect | Global Mode | Local Mode |
|--------|------------|------------|
| **Global State** | Sets tracing, log, meter providers | No global state modification |
| **Access Pattern** | `GLOBAL_TRACER` static | `LOCAL_TRACER` thread_local |
| **Use Case** | Production applications | Testing, isolated usage |
| **Macro Behavior** | Uses global tracer | Uses local tracer if set |
| **Lifecycle** | Manual shutdown or `ShutdownGuard` | `LocalLogfireGuard` RAII |
| **Configuration** | `.local()` not called | `.local()` called |

**Global Tracer Storage**

```rust
// From src/internal/logfire_tracer.rs
pub(crate) static GLOBAL_TRACER: OnceLock<LogfireTracer> = OnceLock::new();

thread_local! {
    pub(crate) static LOCAL_TRACER: RefCell<Option<LogfireTracer>> = const { RefCell::new(None) };
}
```

**Tracer Resolution Strategy**

Macros use this priority:
1. Check `LOCAL_TRACER` for thread-local instance
2. Fall back to `GLOBAL_TRACER` if local not set
3. No-op if neither is configured

Sources: [src/logfire.rs:200-222](), [src/logfire.rs:614-662](), [src/internal/logfire_tracer.rs]()

---

## Key Design Decisions

### 1. Background Async Runtime

**Decision**: Use a dedicated background thread with a single-threaded Tokio runtime for all OTLP export operations.

**Rationale**:
- Prevents blocking application code during export
- Isolates telemetry operations from application's async runtime
- Enables telemetry suppression to avoid infinite recursion
- Simplifies initialization (no requirement for app to be in async context)

**Implementation**: [src/logfire.rs:686-788]()

---

### 2. Tracing Events as Logs

**Decision**: Convert `tracing::event!` calls to log records rather than span events.

**Rationale**:
- Better visibility in the Logfire UI
- Log records have first-class support for severity levels
- Allows independent filtering of events vs spans
- Matches Python SDK behavior for consistency

**Implementation**: [src/bridges/tracing.rs:216-247]()

---

### 3. Pending Span Emission

**Decision**: Emit a "pending span" immediately when a span is first entered, before it completes.

**Rationale**:
- Provides real-time visibility into long-running operations
- Helps debug hanging operations
- Allows immediate correlation with child spans
- Backend can deduplicate with actual span

**Implementation**: [src/bridges/tracing.rs:188-211](), [src/bridges/tracing.rs:342-407]()

---

### 4. Multi-Layer Tracing Bridge

**Decision**: Use nested structure with `LogfireTracingLayer` wrapping `LogfireTracingLayerInner` with filter.

**Rationale**:
- Allows filtering at the outer layer before expensive processing
- Enables `EnvFilter` integration for `RUST_LOG` support
- Maintains compatibility with `tracing-opentelemetry` patterns
- Supports both regular spans and metrics events

**Implementation**: [src/bridges/tracing.rs:20-58](), [src/bridges/tracing.rs:155-336]()

---

### 5. ULID-based ID Generation

**Decision**: Use ULID (Universally Unique Lexicographically Sortable Identifier) for trace and span IDs by default.

**Rationale**:
- Preserves temporal ordering
- Compatible with OpenTelemetry TraceId/SpanId formats
- Better for distributed tracing scenarios
- Can be overridden via `AdvancedOptions`

**Implementation**: [src/ulid_id_generator.rs](), [src/logfire.rs:317-322]()

---

### 6. Builder Pattern Configuration

**Decision**: Use a builder pattern with multi-source resolution (code → env → file → defaults).

**Rationale**:
- Provides flexible configuration options
- Supports multiple deployment scenarios
- Clear precedence rules
- Type-safe at compile time

**Implementation**: [src/config.rs:27-202](), [src/config.rs:662-753]()

---

Sources: [src/logfire.rs:277-788](), [src/bridges/tracing.rs:20-407](), [src/config.rs:27-753]()

---

