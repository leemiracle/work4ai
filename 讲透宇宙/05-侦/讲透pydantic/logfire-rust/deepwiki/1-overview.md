<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [examples/basic.rs](examples/basic.rs)
- [src/lib.rs](src/lib.rs)

</details>



This document provides a high-level architectural overview of the `logfire-rust` SDK, explaining its purpose, core components, and how they interact. For detailed configuration options, see [Configuration](#2.1). For specific API usage patterns, see [Basic Usage](#2.2). For understanding the three telemetry signal types in depth, see [Core Concepts](#3).

## Purpose and Scope

**logfire-rust** is an observability SDK that provides a Rust interface to the Pydantic Logfire platform. It is built as an opinionated wrapper around OpenTelemetry, designed to make telemetry instrumentation straightforward while maintaining compatibility with the broader OpenTelemetry and Rust observability ecosystems.

The SDK serves three primary functions:

1. **Simplified instrumentation API**: Provides ergonomic macros and functions for creating spans, emitting logs, and recording metrics with minimal boilerplate
2. **Ecosystem integration**: Automatically bridges existing instrumentation using the `tracing` and `log` crates to Logfire without code changes
3. **OpenTelemetry configuration**: Manages the complex setup of OpenTelemetry providers, processors, and exporters with sensible defaults

**Sources:** [src/lib.rs:6-23](), [README.md:12-18](), [Cargo.toml:7]()

## Layered Architecture

The SDK follows a clear layered architecture where each layer has distinct responsibilities:

### Architecture Layers Diagram

```mermaid
graph TB
    subgraph "User_Code_Layer" ["User Code Layer"]
        AppCode["Application Code"]
        TracingInst["Existing tracing! code"]
        LogInst["Existing log! code"]
    end
    
    subgraph "Public_API_Layer" ["Public API Layer"]
        ConfigureFn["logfire::configure()"]
        SpanMacro["logfire::span!"]
        LogMacros["logfire::info/debug/error!"]
        MetricsFns["logfire::u64_counter()"]
    end
    
    subgraph "Bridge_Layer" ["Bridge Layer"]
        TracingBridge["LogfireTracingLayer"]
        LogBridge["LogfireLogger"]
    end
    
    subgraph "Core_Layer" ["Core Layer"]
        ConfigBuilder["LogfireConfigBuilder"]
        LogfireInst["Logfire"]
        Tracer["LogfireTracer"]
    end
    
    subgraph "OpenTelemetry_Layer" ["OpenTelemetry SDK Layer"]
        TracerProvider["SdkTracerProvider"]
        MeterProvider["SdkMeterProvider"]
        LoggerProvider["SdkLoggerProvider"]
        Processors["BatchSpanProcessor<br/>BatchLogProcessor<br/>PeriodicReader"]
    end
    
    subgraph "Export_Layer" ["Export Layer"]
        ConsoleExp["Console Exporters"]
        OTLPExp["OTLP Exporters"]
        CustomExp["Custom Processors"]
    end
    
    AppCode --> SpanMacro
    AppCode --> LogMacros
    AppCode --> MetricsFns
    TracingInst --> TracingBridge
    LogInst --> LogBridge
    
    ConfigureFn --> ConfigBuilder
    ConfigBuilder --> LogfireInst
    
    SpanMacro --> TracingBridge
    LogMacros --> Tracer
    MetricsFns --> MeterProvider
    
    TracingBridge --> Tracer
    LogBridge --> Tracer
    
    Tracer --> TracerProvider
    Tracer --> LoggerProvider
    LogfireInst --> TracerProvider
    LogfireInst --> MeterProvider
    LogfireInst --> LoggerProvider
    
    TracerProvider --> Processors
    MeterProvider --> Processors
    LoggerProvider --> Processors
    
    Processors --> ConsoleExp
    Processors --> OTLPExp
    Processors --> CustomExp
```

**Sources:** [src/lib.rs:84-102](), [src/config/mod.rs](), [src/logfire.rs](), [src/bridges/]()

## Core Components

### Configuration System

The configuration entry point is the [`logfire::configure()`](src/lib.rs:203-205) function, which returns a [`LogfireConfigBuilder`](src/config/config.rs). This builder provides a fluent API for setting up the SDK:

| Component | Type | Purpose |
|-----------|------|---------|
| `configure()` | Function | Entry point returning `LogfireConfigBuilder` |
| `LogfireConfigBuilder` | Builder struct | Collects configuration options before initialization |
| `AdvancedOptions` | Configuration struct | Advanced OpenTelemetry settings |
| `ConsoleOptions` | Configuration struct | Local development console output settings |
| `MetricsOptions` | Configuration struct | Metrics collection configuration |

The builder resolves configuration from multiple sources in priority order: programmatic API calls, environment variables, and credential files in `.logfire/` directory.

**Sources:** [src/lib.rs:181-205](), [src/config/config.rs](), [src/config/advanced_options.rs](), [src/config/console_options.rs](), [src/config/metrics_options.rs]()

### Core Instance Types

```mermaid
graph LR
    subgraph "Instance_Lifecycle" ["Instance Lifecycle"]
        Builder["LogfireConfigBuilder"]
        Instance["Logfire"]
        Guard["ShutdownGuard"]
    end
    
    subgraph "Internal_Components" ["Internal Components"]
        Tracer["LogfireTracer"]
        Runtime["BackgroundRuntime"]
        Shutdown["ShutdownHandler"]
    end
    
    subgraph "Global_State" ["Global State"]
        TracingSub["Global tracing subscriber"]
        LogLogger["Global log logger"]
        MeterProv["Global meter provider"]
    end
    
    Builder -->|"finish()"| Instance
    Instance -->|"shutdown_guard()"| Guard
    Instance --> Tracer
    Instance --> Runtime
    Instance --> Shutdown
    
    Instance -.->|"if !local"| TracingSub
    Instance -.->|"if !local"| LogLogger
    Instance -.->|"if !local"| MeterProv
    
    Guard -->|"Drop or shutdown()"| Shutdown
```

The [`Logfire`](src/logfire.rs) type is the main instance that manages the SDK's lifecycle. It holds references to:
- OpenTelemetry providers (`SdkTracerProvider`, `SdkMeterProvider`, `SdkLoggerProvider`)
- A background tokio runtime for async export operations
- A shutdown handler for cleanup

The [`ShutdownGuard`](src/logfire.rs) implements RAII-based cleanup, ensuring telemetry is flushed and resources are released when dropped.

**Sources:** [src/logfire.rs:1-200](), [src/config/config.rs:200-400]()

### Bridge Components

The SDK provides two bridge types that integrate existing Rust observability instrumentation:

**`LogfireTracingLayer`**: A `tracing::Subscriber` layer that processes spans and events from the `tracing` crate. Key responsibilities:
- Convert `tracing::Span` to OpenTelemetry spans
- Emit "pending spans" immediately upon creation for real-time visibility
- Convert `tracing::Event` to OpenTelemetry log records (not span events)
- Apply filtering via `env_filter`

**`LogfireLogger`**: A `log::Log` implementation that processes log records. Key responsibilities:
- Convert `log::Record` to OpenTelemetry log records
- Associate logs with the current span context
- Convert log severity levels to OpenTelemetry severity numbers

**Sources:** [src/bridges/tracing.rs](), [src/bridges/log.rs](), [src/lib.rs:101]()

## Initialization and Configuration Flow

The configuration pipeline resolves settings from multiple sources and initializes all OpenTelemetry components:

```mermaid
sequenceDiagram
    participant User
    participant configure
    participant Builder as LogfireConfigBuilder
    participant Resolver as Config Resolution
    participant Providers as OpenTelemetry Providers
    participant Runtime as Background Runtime
    participant Global as Global State
    participant Logfire
    
    User->>configure: logfire::configure()
    configure->>Builder: return builder
    
    User->>Builder: with_token()
    User->>Builder: with_service_name()
    User->>Builder: with_console()
    User->>Builder: send_to_logfire()
    
    User->>Builder: finish()
    
    Builder->>Resolver: resolve token
    Note over Resolver: Priority: programmatic<br/>→ LOGFIRE_TOKEN<br/>→ .logfire/credentials.json
    
    Builder->>Resolver: resolve send_to_logfire
    Note over Resolver: Check SendToLogfire enum<br/>LOGFIRE_SEND_TO_LOGFIRE
    
    alt send_to_logfire == true
        Builder->>Runtime: spawn background thread
        Note over Runtime: tokio::runtime::Runtime
        Builder->>Providers: create OTLP exporters
        Note over Providers: HTTP/gRPC based on features
    end
    
    Builder->>Providers: SdkTracerProvider::builder()
    Builder->>Providers: SdkMeterProvider::builder()
    Builder->>Providers: SdkLoggerProvider::builder()
    Builder->>Providers: configure batch processors
    
    alt config.local == false
        Builder->>Global: set_global_default subscriber
        Builder->>Global: set_logger LogfireLogger
        Builder->>Global: set_meter_provider
        Builder->>Global: install panic handler
    end
    
    Builder->>Logfire: create instance
    Logfire->>User: return Logfire
    
    User->>Logfire: shutdown_guard()
    Logfire->>User: return ShutdownGuard
```

**Configuration resolution order:**
1. Programmatic API calls on `LogfireConfigBuilder` (highest priority)
2. Environment variables (`LOGFIRE_TOKEN`, `RUST_LOG`, `LOGFIRE_SEND_TO_LOGFIRE`, etc.)
3. Credential file at `.logfire/credentials.json` (lowest priority)

**Sources:** [src/config/config.rs:200-600](), [src/config/credentials.rs](), [src/config/token.rs]()

## Telemetry Data Flow

Telemetry signals (spans, logs, metrics) flow through parallel processing pipelines:

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Signal_Sources" ["Signal Sources"]
        SpanMacro["logfire::span!"]
        TracingSpan["tracing::span!"]
        LogMacro["logfire::info!"]
        LogCrate["log::info!"]
        MetricFn["logfire::u64_counter"]
        PanicHook["panic! hook"]
    end
    
    subgraph "Processing_Layer" ["Processing Layer"]
        TracingLayer["LogfireTracingLayer"]
        Logger["LogfireLogger"]
        Instruments["Metric Instruments"]
    end
    
    subgraph "Conversion" ["Conversion & Enrichment"]
        SpanConv["Span Processing<br/>+ pending span emission<br/>+ logfire.* attributes"]
        LogConv["Log Processing<br/>+ span context attachment<br/>+ severity mapping"]
        MetricConv["Metric Collection<br/>+ periodic reads"]
    end
    
    subgraph "Batch_Processing" ["Batch Processing"]
        SpanBatch["BatchSpanProcessor<br/>async, configurable delay"]
        LogBatch["BatchLogProcessor<br/>async"]
        MetricReader["PeriodicReader<br/>async"]
    end
    
    subgraph "Exporters" ["Exporters"]
        ConsoleSpan["ConsoleSpanProcessor"]
        ConsoleLog["ConsoleLogProcessor"]
        OTLPSpan["OTLP Span Exporter"]
        OTLPLog["OTLP Log Exporter"]
        OTLPMetric["OTLP Metric Exporter"]
    end
    
    SpanMacro --> TracingSpan
    TracingSpan --> TracingLayer
    LogMacro --> LogConv
    LogCrate --> Logger
    MetricFn --> Instruments
    PanicHook --> Logger
    
    TracingLayer --> SpanConv
    TracingLayer --> LogConv
    Logger --> LogConv
    Instruments --> MetricConv
    
    SpanConv --> SpanBatch
    SpanConv --> ConsoleSpan
    LogConv --> LogBatch
    LogConv --> ConsoleLog
    MetricConv --> MetricReader
    
    SpanBatch --> OTLPSpan
    LogBatch --> OTLPLog
    MetricReader --> OTLPMetric
```

**Key architectural decisions in the data flow:**

1. **Tracing events become logs**: Events created with `tracing::info!`, `tracing::error!`, etc. are converted to OpenTelemetry log records rather than span events. This provides better visibility in the Logfire platform.

2. **Pending span emission**: When a span is created, a "pending span" is immediately emitted as a log record. This allows real-time monitoring of in-progress operations.

3. **Async batch processing**: All processors use async batch processing with configurable delays to minimize performance impact on the application.

4. **Dual output**: Telemetry can simultaneously go to console (for local development) and OTLP exporters (for production).

**Sources:** [src/bridges/tracing.rs:100-400](), [src/bridges/log.rs:50-150](), [src/config/config.rs:400-800]()

## Export Configuration

The SDK supports multiple export protocols through Cargo feature flags:

| Feature | Protocol | Use Case |
|---------|----------|----------|
| `export-http-protobuf` (default) | HTTP + Protobuf | Production - smaller binary size |
| `export-grpc` | gRPC + Tonic | Production - bi-directional streaming |
| `export-http-json` | HTTP + JSON | Development - human-readable debugging |

Export destinations are determined by configuration:

```mermaid
graph LR
    subgraph "Configuration" ["Configuration"]
        SendToLogfire["send_to_logfire setting"]
        Token["token resolution"]
        BaseURL["base_url detection"]
    end
    
    subgraph "Region_Detection" ["Region Detection"]
        TokenFormat["Token format check"]
        USRegion["logfire-us.pydantic.dev"]
        EURegion["logfire-eu.pydantic.dev"]
    end
    
    subgraph "Exporters" ["Exporters"]
        OTLP["OTLP Exporters<br/>spans/logs/metrics"]
        Console["Console Exporters<br/>spans/logs"]
        InMemory["InMemory Exporters<br/>testing"]
    end
    
    SendToLogfire -->|"true"| Token
    Token --> TokenFormat
    TokenFormat --> BaseURL
    BaseURL --> USRegion
    BaseURL --> EURegion
    
    USRegion --> OTLP
    EURegion --> OTLP
    
    SendToLogfire -.->|"with_console()"| Console
    SendToLogfire -.->|"test mode"| InMemory
```

The SDK automatically detects the Logfire region (US or EU) from the token format, simplifying multi-region deployments.

**Sources:** [src/config/config.rs:500-700](), [src/config/token.rs](), [Cargo.toml:97-116]()

## Integration with Rust Ecosystem

The SDK integrates seamlessly with existing Rust observability and web framework ecosystems:

### Ecosystem Integration Map

```mermaid
graph TB
    subgraph "Rust_Observability" ["Rust Observability Ecosystem"]
        TracingCrate["tracing crate"]
        LogCrate["log crate"]
        OTelSDK["opentelemetry-sdk"]
    end
    
    subgraph "Logfire_SDK" ["Logfire SDK"]
        TracingLayer["LogfireTracingLayer"]
        LoggerBridge["LogfireLogger"]
        ConfigAPI["LogfireConfigBuilder"]
        Macros["logfire::span!<br/>logfire::info!"]
    end
    
    subgraph "Web_Frameworks" ["Web Framework Middleware"]
        AxumOTel["axum-tracing-opentelemetry"]
        AxumMetrics["axum-otel-metrics"]
        ActixOTel["opentelemetry-instrumentation-actix-web"]
    end
    
    subgraph "Specialized" ["Specialized Components"]
        FlushLayer["LogfireFlushLayer<br/>AWS Lambda"]
        PanicHandler["Panic Handler"]
    end
    
    TracingCrate --> TracingLayer
    LogCrate --> LoggerBridge
    OTelSDK --> ConfigAPI
    
    TracingLayer --> Macros
    LoggerBridge --> Macros
    ConfigAPI --> Macros
    
    Macros --> AxumOTel
    Macros --> AxumMetrics
    Macros --> ActixOTel
    
    ConfigAPI --> FlushLayer
    ConfigAPI --> PanicHandler
```

**Key integration points:**

- **tracing crate**: Any code instrumented with `tracing` macros automatically works with Logfire after calling `configure().finish()`
- **log crate**: Any code using `log::info!`, `log::error!`, etc. is captured without modification
- **Web frameworks**: Standard OpenTelemetry middleware for axum and actix-web works out of the box
- **AWS Lambda**: Special `LogfireFlushLayer` ensures telemetry is exported before Lambda process freezing

**Sources:** [src/bridges/](), [examples/axum.rs](), [examples/actix-web.rs](), [src/usage/lambda.rs]()

## Testing and Development Support

The SDK includes specialized components for testing and local development:

| Component | Purpose |
|-----------|---------|
| `test_utils` module | Deterministic test fixtures for reproducible tests |
| `InMemory` exporters | Capture telemetry in memory for programmatic verification |
| `DeterministicIdGenerator` | Generate predictable trace/span IDs for snapshot testing |
| `DeterministicExporter` | Normalize timestamps and ordering for snapshot tests |
| Console exporters | Human-readable output for local development |
| `.local()` configuration | Prevent global state modification in tests |

The console exporters run in a background thread to prevent blocking application code on I/O operations.

**Sources:** [src/test_utils/](), [src/exporters/console/](), [src/config/config.rs:100-200]()

---

