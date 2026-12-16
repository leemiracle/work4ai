# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/basic.rs](examples/basic.rs)
- [src/config.rs](src/config.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page guides you through installing the logfire-rust SDK, obtaining credentials, and writing your first instrumented application. By the end, you will have telemetry data flowing from your Rust application to the Logfire platform.

For detailed configuration options, see [Configuration](#2.1). For comprehensive usage patterns beyond the basics, see [Basic Usage](#2.2). For architectural context, see [Overview](#1).

---

## Purpose and Scope

This guide covers:
- Adding the SDK to your project
- Obtaining a Logfire token
- Minimal configuration to initialize the SDK
- Creating spans and logs
- Proper shutdown handling

This page focuses on the fastest path to working telemetry. Advanced topics like custom exporters, framework integration, and testing are covered in later sections.

---

## Installation

Add the `logfire` crate to your `Cargo.toml`:

```toml
[dependencies]
logfire = "0.6"
```

The SDK has minimal required dependencies. Optional features for specific export protocols are documented in [OTLP Exporters](#6.1).

**Sources:** [README.md:35-40]()

---

## Obtaining Credentials

Before your application can send data to Logfire, you need a write token. There are two methods:

### Method 1: Manual Token Creation

1. Create a Logfire account at https://logfire.pydantic.dev
2. Create a project through the web interface
3. Generate a write token in the project settings
4. Set the token as an environment variable:

```bash
export LOGFIRE_TOKEN="your-token-here"
```

### Method 2: CLI Authentication

The Python Logfire CLI can authenticate and store credentials locally:

```bash
pip install logfire
logfire auth
logfire projects use your-project-name
```

This creates a `.logfire/credentials.json` file in your current directory or home directory. The Rust SDK will automatically discover and use this file.

**Token Format and Region Detection**

Tokens follow the format `pylf_v{version}_{region}_{random}`. The SDK automatically extracts the region from the token and uses the appropriate endpoint:
- `us` region tokens → `https://logfire-us.pydantic.dev`
- `eu` region tokens → `https://logfire-eu.pydantic.dev`

**Sources:** [src/config.rs:467-483](), [README.md:31-33](), [src/lib.rs:64]()

---

## Minimal Configuration

The simplest working configuration requires just three lines:

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    // Your application code
    logfire::info!("Hello from Logfire");
    
    Ok(())
}
```

### Configuration Flow Diagram

```mermaid
flowchart TD
    Start["Application starts"] --> Configure["logfire::configure()"]
    Configure --> Builder["LogfireConfigBuilder"]
    Builder --> Finish["builder.finish()"]
    Finish --> Resolve["Token resolution:<br/>1. with_token()<br/>2. LOGFIRE_TOKEN env<br/>3. .logfire/credentials.json"]
    Resolve --> SendCheck{"send_to_logfire?"}
    SendCheck -->|Yes| CreateProviders["Create SdkTracerProvider<br/>SdkMeterProvider<br/>SdkLoggerProvider"]
    SendCheck -->|No| LocalOnly["Console-only mode"]
    CreateProviders --> SetGlobal["Set global subscribers:<br/>LogfireTracingLayer<br/>LogfireLogger"]
    LocalOnly --> SetGlobal
    SetGlobal --> ReturnInstance["Return Logfire instance"]
    ReturnInstance --> ShutdownGuard["logfire.shutdown_guard()"]
    ShutdownGuard --> App["Application runs with<br/>tracing/log integration"]
    App --> GuardDrop["Guard drops at scope end"]
    GuardDrop --> Flush["Force flush all providers"]
    Flush --> Shutdown["Shutdown all exporters"]
```

**Sources:** [src/lib.rs:181-205](), [src/config.rs:77-202](), [src/logfire.rs:1-300]() (from diagram 2)

---

## Core Configuration Methods

The `LogfireConfigBuilder` provides methods to customize initialization:

| Method | Purpose | Environment Variable | Default |
|--------|---------|---------------------|---------|
| `with_token(token)` | Set Logfire API token | `LOGFIRE_TOKEN` | None (error if missing) |
| `with_service_name(name)` | Set service name resource attribute | `LOGFIRE_SERVICE_NAME`, `OTEL_SERVICE_NAME` | Current binary name |
| `with_service_version(ver)` | Set service version | `LOGFIRE_SERVICE_VERSION`, `OTEL_SERVICE_VERSION` | None |
| `with_environment(env)` | Set deployment environment | `LOGFIRE_ENVIRONMENT` | None |
| `send_to_logfire(mode)` | Control backend export | `LOGFIRE_SEND_TO_LOGFIRE` | `Yes` |
| `with_console(options)` | Configure local console output | N/A | Enabled with defaults |
| `with_metrics(options)` | Enable metrics collection | N/A | Enabled by default |

### Send To Logfire Modes

The `send_to_logfire()` method accepts three values:

```rust
pub enum SendToLogfire {
    Yes,              // Always send (requires token)
    No,               // Never send (console only)
    IfTokenPresent,   // Send only if token available
}
```

Use `IfTokenPresent` for code that should work both locally and in production without configuration changes.

**Sources:** [src/config.rs:77-202](), [src/config.rs:204-250](), [src/config.rs:742-752]()

---

## First Instrumented Application

Here's a complete example that demonstrates spans, logs, and metrics:

```rust
use std::fs;
use opentelemetry::{KeyValue, metrics::Counter};
use std::sync::LazyLock;

static FILES_COUNTER: LazyLock<Counter<u64>> = LazyLock::new(|| {
    logfire::u64_counter("files_processed")
        .with_description("Number of files processed")
        .build()
});

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Initialize Logfire
    let logfire = logfire::configure()
        .with_service_name("file-counter")
        .finish()?;
    let _guard = logfire.shutdown_guard();
    
    let cwd = std::env::current_dir()?;
    
    // Create a span for the entire operation
    logfire::span!("counting files in {cwd}", cwd = cwd.display()).in_scope(|| {
        let entries = fs::read_dir(&cwd)?;
        
        for entry in entries {
            let entry = entry?;
            let path = entry.path();
            
            // Create a child span for each file
            let _span = logfire::span!(
                "processing {file}",
                file = path.file_name().unwrap().to_str().unwrap()
            ).entered();
            
            if entry.metadata()?.is_file() {
                FILES_COUNTER.add(1, &[KeyValue::new("directory", "cwd")]);
            }
        }
        Ok::<(), Box<dyn std::error::Error>>(())
    })?;
    
    // Log a summary
    logfire::info!("Finished counting files in {cwd}", cwd = cwd.display());
    
    Ok(())
}
```

**Sources:** [examples/basic.rs:1-59](), [README.md:42-91]()

---

## Initialization Sequence

This diagram shows the internal initialization process when `finish()` is called:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Builder as "LogfireConfigBuilder"
    participant Logfire as "Logfire::from_config_builder()"
    participant Resolve as "Token Resolution"
    participant Runtime as "Background Runtime"
    participant Providers as "OpenTelemetry Providers"
    participant Global as "Global State"
    
    App->>Builder: configure().finish()
    Builder->>Logfire: from_config_builder(self)
    
    Logfire->>Resolve: Check builder.token
    alt Token in builder
        Resolve-->>Logfire: Use provided token
    else Check LOGFIRE_TOKEN env
        Resolve->>Resolve: get_optional_env("LOGFIRE_TOKEN")
        Resolve-->>Logfire: Use env token
    else Check credentials file
        Resolve->>Resolve: Read .logfire/credentials.json
        Resolve-->>Logfire: Use file token
    else send_to_logfire != Yes
        Resolve-->>Logfire: No token needed
    else
        Resolve-->>Logfire: ConfigureError::TokenRequired
    end
    
    alt send_to_logfire != No
        Logfire->>Runtime: Spawn tokio runtime thread
        Runtime-->>Runtime: Create Runtime::new()
        Logfire->>Providers: Create OTLP exporters
        Note over Providers: HTTP/Protobuf by default
    end
    
    Logfire->>Providers: Initialize SdkTracerProvider
    Logfire->>Providers: Initialize SdkMeterProvider
    Logfire->>Providers: Initialize SdkLoggerProvider
    
    alt builder.local == false
        Logfire->>Global: set_global_default(subscriber)
        Logfire->>Global: log::set_boxed_logger()
        Logfire->>Global: metrics::set_meter_provider()
        Logfire->>Global: Install panic handler
    end
    
    Providers-->>Logfire: Initialized providers
    Logfire-->>Builder: Return Logfire instance
    Builder-->>App: Return Result<Logfire>
```

**Key Implementation Details:**

- **Token Resolution**: Implemented in [src/logfire.rs:100-150]() (approximately), checks in order: builder, env vars, credentials file
- **Background Runtime**: Created in [src/logfire.rs:200-250]() for async OTLP export operations
- **Provider Initialization**: Configured in [src/logfire.rs:250-400]() with batch processors
- **Global State**: Set in [src/logfire.rs:400-450]() unless `.local()` mode is enabled

**Sources:** [src/config.rs:199-201](), [src/logfire.rs:1-500]() (from diagram 2)

---

## Instrumentation APIs

Once configured, the SDK provides three main instrumentation APIs:

### Spans (Traces)

```rust
// Create and enter a span
logfire::span!("operation_name", key = "value").in_scope(|| {
    // Work happens here
});

// Or hold the guard
let _span = logfire::span!("operation_name").entered();
```

Spans are compatible with the `tracing` crate - any code using `tracing::span!` will automatically work.

### Logs

```rust
logfire::info!("User logged in", user_id = 123, ip = "1.2.3.4");
logfire::debug!("Cache hit", key = "config");
logfire::warn!("Rate limit approaching", current = 95, limit = 100);
logfire::error!("Database connection failed", error = ?err);
```

Log macros accept structured key-value pairs that become searchable attributes in Logfire.

### Metrics

```rust
use std::sync::LazyLock;

static REQUEST_COUNTER: LazyLock<Counter<u64>> = LazyLock::new(|| {
    logfire::u64_counter("http_requests")
        .with_description("Total HTTP requests")
        .with_unit("request")
        .build()
});

// Record a value
REQUEST_COUNTER.add(1, &[KeyValue::new("method", "GET")]);
```

**Sources:** [src/lib.rs:14-19](), [src/macros.rs:1-200]() (inferred), [examples/basic.rs:8-13]()

---

## Shutdown and Cleanup

The `Logfire` instance must be properly shut down to ensure all telemetry is exported. There are two patterns:

### Pattern 1: RAII Guard (Recommended)

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    // Application code
    
    // Guard automatically calls shutdown when dropped
    Ok(())
}
```

The `ShutdownGuard` implements `Drop` and calls `shutdown()` automatically.

### Pattern 2: Explicit Shutdown

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    
    // Application code
    
    logfire.shutdown()?;
    Ok(())
}
```

### Shutdown Behavior

When shutdown occurs:
1. All pending spans are completed and exported
2. All pending logs are exported
3. Metrics are collected and exported one final time
4. All batch processors are flushed
5. Background runtime is terminated
6. OTLP connections are closed

**Important:** Telemetry created after shutdown will not be exported. Ensure shutdown happens at the very end of your application.

**Sources:** [src/lib.rs:52](), [src/lib.rs:195](), [src/logfire.rs:350-450]() (inferred)

---

## Environment Variables Reference

These environment variables are automatically recognized:

| Variable | Purpose | Default |
|----------|---------|---------|
| `LOGFIRE_TOKEN` | Authentication token | None (required) |
| `LOGFIRE_SEND_TO_LOGFIRE` | Enable/disable backend export (`yes`, `no`, `if-token-present`) | `yes` |
| `LOGFIRE_SERVICE_NAME` | Service name resource attribute | Binary name |
| `LOGFIRE_SERVICE_VERSION` | Service version resource attribute | None |
| `LOGFIRE_ENVIRONMENT` | Deployment environment | None |
| `LOGFIRE_CREDENTIALS_DIR` | Directory containing credentials.json | `.logfire` |
| `RUST_LOG` | Filter for log/trace verbosity (e.g., `debug`, `myapp=trace`) | `trace` if sending to Logfire, `info` otherwise |

The SDK also respects standard OpenTelemetry environment variables like `OTEL_SERVICE_NAME` and `OTEL_SERVICE_VERSION`.

**Sources:** [src/config.rs:742-752](), [src/lib.rs:64-67](), [src/internal/env.rs:1-100]() (inferred)

---

## Verification

To verify your setup is working:

### 1. Check Console Output

By default, telemetry is printed to stderr. You should see:

```
INFO operation_name: key="value"
```

### 2. Check Logfire Platform

1. Navigate to your project at https://logfire.pydantic.dev
2. You should see spans and logs appearing in real-time
3. The service name should match your configuration

### 3. Common Issues

**"Token Required" Error**

```rust
Error: A logfire token is required from either `logfire::configure().with_token()` 
or the `LOGFIRE_TOKEN` environment variable
```

**Solution:** Set `LOGFIRE_TOKEN` environment variable or call `.send_to_logfire(false)` for local-only testing.

**No Data in Logfire Platform**

- Verify token is correct
- Check that `send_to_logfire` is not disabled
- Ensure application runs long enough for batch export (default 500ms delay)
- Verify `shutdown()` or `shutdown_guard()` is called before exit

**Global Subscriber Already Set**

```rust
Error: Logfire has already been configured
```

**Solution:** Call `configure().finish()` only once per process. For testing, use `.local()` mode.

**Sources:** [src/lib.rs:107-119](), [src/config.rs:199-201]()

---

## Integration with Existing Code

The SDK automatically integrates with existing Rust observability crates:

### Tracing Crate

Any code using `tracing` macros works without modification:

```rust
use tracing::{info, span, Level};

fn my_function() {
    let span = span!(Level::INFO, "my_operation");
    let _guard = span.enter();
    
    info!("This will appear in Logfire");
}
```

The `LogfireTracingLayer` is automatically installed as a global subscriber.

### Log Crate

Similarly, `log` macros are captured:

```rust
use log::{info, warn};

fn my_function() {
    info!("This log will appear in Logfire");
    warn!("So will this warning");
}
```

The `LogfireLogger` is automatically installed as the global logger.

For details on these integrations, see [Tracing Crate Integration](#5.1) and [Log Crate Integration](#5.2).

**Sources:** [src/lib.rs:11-13](), [src/bridges/tracing.rs:1-100]() (inferred), [src/bridges/log.rs:1-100]() (inferred)

---

## Next Steps

Now that you have basic telemetry working:

- **[Configuration](#2.1)** - Learn about all configuration options including advanced settings, console customization, and metrics configuration
- **[Basic Usage](#2.2)** - Explore span creation, structured logging, metric instruments, and shutdown patterns in depth
- **[Spans and Tracing](#3.1)** - Understand parent-child relationships, span attributes, and distributed tracing
- **[Logging](#3.2)** - Learn about log levels, structured attributes, and log-span correlation
- **[Metrics](#3.3)** - Work with counters, histograms, gauges, and metric attributes
- **[Web Framework Integration](#5.3)** - Add automatic instrumentation for axum and actix-web applications
- **[Testing with Logfire](#7.2)** - Use test utilities for deterministic testing

**Sources:** [src/lib.rs:72-79](), [README.md:95-100]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



This document describes the configuration system for the logfire-rust SDK, including the builder API, environment variables, credential files, and all available configuration options. Configuration determines how telemetry data is collected, filtered, and exported.

For information about using the configured `Logfire` instance to emit telemetry, see [Basic Usage](#2.2). For details on OTLP export configuration, see [OTLP Exporters](#6.1).

## Overview

The logfire-rust SDK uses a builder pattern for configuration through `LogfireConfigBuilder`. Configuration values are resolved from multiple sources with a defined precedence: programmatic API calls take priority over environment variables, which take priority over credential files, which take priority over defaults.

The configuration system handles:
- **Authentication**: Token resolution from multiple sources
- **Export destinations**: Logfire platform, console output, or custom exporters  
- **Service metadata**: Service name, version, and environment
- **Filtering**: Log level and trace filtering via `RUST_LOG`
- **Advanced options**: Custom ID generators, resources, and processors

Sources: [src/config.rs:25-56](), [src/logfire.rs:176-234]()

## Configuration Builder API

### Basic Builder Pattern

The configuration process starts with `logfire::configure()` which returns a `LogfireConfigBuilder`:

```rust
let logfire = logfire::configure()
    .with_token("your-token")
    .with_service_name("my-service")
    .send_to_logfire(true)
    .finish()?;
```

The builder follows a fluent API pattern where each method returns `Self`, allowing method chaining. The `finish()` method consumes the builder and returns a `Result<Logfire, ConfigureError>`.

Sources: [src/config.rs:77-202]()

### Core Configuration Methods

| Method | Description | Default |
|--------|-------------|---------|
| `with_token(token)` | Set authentication token | `LOGFIRE_TOKEN` env var or credential file |
| `send_to_logfire(bool/SendToLogfire)` | Control export to Logfire platform | `SendToLogfire::Yes` |
| `with_service_name(name)` | Set service name resource attribute | `LOGFIRE_SERVICE_NAME` or `OTEL_SERVICE_NAME` |
| `with_service_version(version)` | Set service version resource attribute | `LOGFIRE_SERVICE_VERSION` or `OTEL_SERVICE_VERSION` |
| `with_environment(env)` | Set deployment environment | `LOGFIRE_ENVIRONMENT` |
| `with_console(options)` | Configure console output | `Some(ConsoleOptions::default())` |
| `with_data_dir(path)` | Set credential file directory | `LOGFIRE_CREDENTIALS_DIR` or `.logfire` |
| `with_default_level_filter(filter)` | Override default filter level | `TRACE` if sending to Logfire, `INFO` otherwise |
| `with_install_panic_handler(bool)` | Install panic handler | `true` |

Sources: [src/config.rs:101-190]()

### SendToLogfire Enum

The `send_to_logfire()` method accepts a `SendToLogfire` enum or a boolean:

```mermaid
graph TD
    SendToLogfireEnum["SendToLogfire enum"]
    Yes["Yes: Always send"]
    No["No: Never send"]
    IfTokenPresent["IfTokenPresent: Send if token available"]
    
    SendToLogfireEnum --> Yes
    SendToLogfireEnum --> No
    SendToLogfireEnum --> IfTokenPresent
    
    Yes --> TokenRequired["Requires token, fails without it"]
    No --> LocalOnly["Local console/custom exporters only"]
    IfTokenPresent --> Conditional["Sends if token present, otherwise local only"]
```

Sources: [src/config.rs:204-250]()

## Token Resolution

### Resolution Sources and Precedence

Tokens are resolved from multiple sources in order of precedence:

```mermaid
flowchart TD
    Start["configure().finish()"]
    CheckProgram["Check config.token\n(with_token() call)"]
    CheckEnv["Check LOGFIRE_TOKEN\nenvironment variable"]
    CheckFile["Check credential file\n.logfire/logfire_credentials.json"]
    NoToken["No token found"]
    HasToken["Token available"]
    
    Start --> CheckProgram
    CheckProgram -->|"Some(token)"| HasToken
    CheckProgram -->|None| CheckEnv
    CheckEnv -->|"Some(token)"| HasToken
    CheckEnv -->|None| CheckFile
    CheckFile -->|"Some(token)"| HasToken
    CheckFile -->|None| NoToken
    
    NoToken --> EvaluateSend["Evaluate send_to_logfire"]
    HasToken --> EvaluateSend
    
    EvaluateSend --> Yes["SendToLogfire::Yes"]
    EvaluateSend --> No["SendToLogfire::No"]
    EvaluateSend --> IfPresent["SendToLogfire::IfTokenPresent"]
    
    Yes --> RequireToken{"Token present?"}
    RequireToken -->|Yes| SendTrue["send_to_logfire = true"]
    RequireToken -->|No| Error["ConfigureError::TokenRequired"]
    
    No --> SendFalse["send_to_logfire = false"]
    
    IfPresent --> CheckToken{"Token present?"}
    CheckToken -->|Yes| SendTrue
    CheckToken -->|No| SendFalse
```

Sources: [src/logfire.rs:276-311](), [src/config.rs:101-107]()

### Base URL Detection

When a token is present, the base URL for the Logfire API is automatically detected from the token's region prefix:

| Token Prefix | Region | Base URL |
|--------------|--------|----------|
| `pylf_v*_us_*` | US | `https://logfire-us.pydantic.dev` |
| `pylf_v*_eu_*` | EU | `https://logfire-eu.pydantic.dev` |
| Other formats | US (fallback) | `https://logfire-us.pydantic.dev` |

The detection logic uses a regex pattern to parse the token structure. Users can override this with `AdvancedOptions::with_base_url()`.

Sources: [src/config.rs:466-483](), [src/logfire.rs:358-375]()

## Environment Variables

### Configuration Environment Variables

The SDK supports several environment variables that map to builder configuration:

| Environment Variable | Type | Builder Method | Default |
|---------------------|------|----------------|---------|
| `LOGFIRE_TOKEN` | String | `with_token()` | None |
| `LOGFIRE_SEND_TO_LOGFIRE` | `yes`\|`no`\|`if-token-present` | `send_to_logfire()` | `yes` |
| `LOGFIRE_SERVICE_NAME` | String | `with_service_name()` | None |
| `OTEL_SERVICE_NAME` | String | `with_service_name()` (fallback) | None |
| `LOGFIRE_SERVICE_VERSION` | String | `with_service_version()` | None |
| `OTEL_SERVICE_VERSION` | String | `with_service_version()` (fallback) | None |
| `LOGFIRE_ENVIRONMENT` | String | `with_environment()` | None |
| `LOGFIRE_CREDENTIALS_DIR` | Path | `with_data_dir()` | `.logfire` |
| `RUST_LOG` | Filter directive | (overrides `with_default_level_filter()`) | See below |

The `RUST_LOG` environment variable follows the [`env_filter`](https://docs.rs/env_filter) syntax and takes precedence over `with_default_level_filter()`.

Sources: [src/config.rs:742-752](), [src/logfire.rs:447-475]()

### Environment Variable Resolution Pattern

```mermaid
graph LR
    subgraph "ConfigValue/OptionalConfigValue"
        Resolve["resolve(value, env)"]
    end
    
    subgraph "Resolution Order"
        ProvidedValue["1. Provided value\n(builder method)"]
        EnvVars["2. Environment variables\n(in priority order)"]
        Default["3. Default value\n(or None for optional)"]
    end
    
    Resolve --> ProvidedValue
    ProvidedValue -->|None| EnvVars
    EnvVars -->|None| Default
    ProvidedValue -->|"Some(v)"| Return["Return value"]
    EnvVars -->|"Some(v)"| Return
    Default --> Return
```

The `ConfigValue` and `OptionalConfigValue` types implement this resolution pattern internally.

Sources: [src/config.rs:662-734]()

## Credential Files

### Credential File Format

When the `data-dir` feature is enabled (default), the SDK can load credentials from a JSON file. The file location is resolved as:

1. `with_data_dir()` if specified
2. `LOGFIRE_CREDENTIALS_DIR` environment variable if set
3. `.logfire` in the current directory (default)

The credential file must be named `logfire_credentials.json` and have this structure:

```json
{
  "token": "pylf_v1_us_xxxxxxxxxxxxx",
  "project_name": "my-project",
  "project_url": "https://logfire-us.pydantic.dev/org/project",
  "logfire_api_url": "https://logfire-us.pydantic.dev"
}
```

The `token` and `logfire_api_url` fields are used by the SDK. Other fields are present for compatibility with the Python SDK but are currently ignored.

Sources: [src/logfire.rs:236-274]()

### Credential Loading Flow

```mermaid
sequenceDiagram
    participant Builder as LogfireConfigBuilder
    participant Loader as load_token_from_credentials_file
    participant FS as File System
    participant JSON as JSON Parser
    
    Builder->>Builder: Check config.token
    alt token is Some
        Builder->>Builder: Use provided token
    else token is None
        Builder->>Builder: Check LOGFIRE_TOKEN env
        alt env var set
            Builder->>Builder: Use env token
        else env var not set
            Builder->>Loader: Load from file
            Loader->>Loader: Resolve credentials dir
            Loader->>FS: Check if file exists
            alt file exists
                FS-->>Loader: File found
                Loader->>FS: Read file contents
                FS-->>Loader: JSON string
                Loader->>JSON: Parse JSON
                alt parse success
                    JSON-->>Loader: LogfireCredentials
                    Loader-->>Builder: Some(credentials)
                    Builder->>Builder: Use token and base_url
                else parse error
                    JSON-->>Loader: Error
                    Loader-->>Builder: ConfigureError::CredentialFileError
                end
            else file not exists
                FS-->>Loader: Not found
                Loader-->>Builder: None
            end
        end
    end
```

If the credential file does not exist, this is not an error - the SDK simply proceeds without a token. However, JSON parse errors or I/O errors are returned as `ConfigureError::CredentialFileError`.

Sources: [src/logfire.rs:236-274]()

## Console Configuration

### ConsoleOptions Structure

Console output is controlled by `ConsoleOptions`, which configures local development logging:

```mermaid
graph TB
    ConsoleOptions["ConsoleOptions"]
    
    ConsoleOptions --> Colors["colors: ConsoleColors"]
    ConsoleOptions --> Target["target: Target"]
    ConsoleOptions --> Timestamps["include_timestamps: bool"]
    ConsoleOptions --> MinLevel["min_log_level: Level"]
    
    Colors --> Auto["Auto: Detect TTY"]
    Colors --> Always["Always: Force colors"]
    Colors --> Never["Never: No colors"]
    
    Target --> Stdout["Stdout"]
    Target --> Stderr["Stderr (default)"]
    Target --> Pipe["Pipe(Arc<Mutex<Write>>)"]
```

Sources: [src/config.rs:252-308]()

### ConsoleOptions Builder Methods

```rust
let console_options = ConsoleOptions::default()
    .with_colors(ConsoleColors::Auto)
    .with_target(Target::Stderr)
    .with_include_timestamps(true)
    .with_min_log_level(Level::INFO);

let logfire = logfire::configure()
    .with_console(Some(console_options))
    .finish()?;
```

To disable console output entirely, pass `None`:

```rust
let logfire = logfire::configure()
    .with_console(None)
    .finish()?;
```

| Method | Type | Description | Default |
|--------|------|-------------|---------|
| `with_colors()` | `ConsoleColors` | Color output control | `Auto` |
| `with_target()` | `Target` | Output destination | `Stderr` |
| `with_include_timestamps()` | `bool` | Include timestamps | `true` |
| `with_min_log_level()` | `Level` | Minimum log level | `INFO` |

Sources: [src/config.rs:301-333]()

### Target Types

The `Target` enum supports three output destinations:

- **`Stdout`**: Standard output stream
- **`Stderr`**: Standard error stream (default)
- **`Pipe(Arc<Mutex<dyn Write>>)`**: Custom writer for testing or custom output handling

The `Pipe` variant is particularly useful in tests to capture console output for assertions.

Sources: [src/config.rs:359-387]()

## Advanced Options

### AdvancedOptions Structure

`AdvancedOptions` provides fine-grained control over SDK internals:

```mermaid
graph TD
    AdvancedOptions["AdvancedOptions"]
    
    AdvancedOptions --> BaseURL["base_url: Option<String>"]
    AdvancedOptions --> IDGen["id_generator: Option<BoxedIdGenerator>"]
    AdvancedOptions --> Resources["resources: Vec<Resource>"]
    AdvancedOptions --> LogProcs["log_record_processors: Vec<BoxedLogProcessor>"]
    AdvancedOptions --> TracingMetrics["enable_tracing_metrics: bool"]
    
    BaseURL --> Override["Override region detection"]
    IDGen --> Custom["Custom trace/span IDs"]
    IDGen --> Default["Default: UlidIdGenerator"]
    Resources --> OTEL["OpenTelemetry Resource attributes"]
    LogProcs --> Additional["Additional log processors"]
    TracingMetrics --> MetricsLayer["Enable tracing_opentelemetry::MetricsLayer"]
```

Sources: [src/config.rs:389-448]()

### AdvancedOptions Methods

| Method | Parameter Type | Description |
|--------|----------------|-------------|
| `with_base_url()` | `String` | Override Logfire API base URL |
| `with_id_generator()` | `T: IdGenerator` | Custom trace and span ID generator |
| `with_resource()` | `Resource` | Add OpenTelemetry resource attributes |
| `with_log_processor()` | `T: LogProcessor` | Add additional log processor |
| `with_tracing_metrics()` | `bool` | Enable/disable tracing metrics integration |

Example usage:

```rust
let advanced = AdvancedOptions::default()
    .with_base_url("https://custom-endpoint.com")
    .with_resource(
        Resource::new(vec![
            KeyValue::new("custom.attribute", "value")
        ])
    )
    .with_tracing_metrics(true);

let logfire = logfire::configure()
    .with_advanced_options(advanced)
    .finish()?;
```

Sources: [src/config.rs:405-448]()

### Custom ID Generator

By default, the SDK uses `UlidIdGenerator` for generating trace and span IDs. This can be replaced with any type implementing `opentelemetry_sdk::trace::IdGenerator`:

```rust
use opentelemetry_sdk::trace::IdGenerator;

struct CustomIdGenerator;

impl IdGenerator for CustomIdGenerator {
    fn new_trace_id(&self) -> TraceId { /* ... */ }
    fn new_span_id(&self) -> SpanId { /* ... */ }
}

let advanced = AdvancedOptions::default()
    .with_id_generator(CustomIdGenerator);
```

Sources: [src/config.rs:543-561](), [src/logfire.rs:317-322]()

## Metrics Configuration

### MetricsOptions Structure

Metrics are controlled by `MetricsOptions`, which defaults to being enabled when sending to Logfire:

```mermaid
graph LR
    MetricsOptions["MetricsOptions"]
    AdditionalReaders["additional_readers: Vec<BoxedMetricReader>"]
    
    MetricsOptions --> AdditionalReaders
    
    AdditionalReaders --> Custom1["Custom MetricReader 1"]
    AdditionalReaders --> Custom2["Custom MetricReader 2"]
    AdditionalReaders --> CustomN["Custom MetricReader N"]
```

To disable metrics entirely, pass `None` to `with_metrics()`:

```rust
let logfire = logfire::configure()
    .with_metrics(None)  // Disable metrics
    .finish()?;
```

To add additional metric readers alongside the default Logfire exporter:

```rust
use opentelemetry_sdk::metrics::PeriodicReader;

let custom_reader = PeriodicReader::builder(custom_exporter).build();

let metrics = MetricsOptions::default()
    .with_additional_reader(custom_reader);

let logfire = logfire::configure()
    .with_metrics(Some(metrics))
    .finish()?;
```

Sources: [src/config.rs:485-502](), [src/logfire.rs:412-416]()

### Exponential Histogram Configuration

The SDK automatically configures exponential histograms for metrics registered via the `u64_exponential_histogram` and `f64_exponential_histogram` functions. This is handled through a view function that inspects instrument names.

Sources: [src/logfire.rs:418-437]()

## Additional Processors and Exporters

### Span Processors

Additional span processors can be added alongside the main Logfire exporter:

```rust
use opentelemetry_sdk::trace::SpanProcessor;

struct CustomSpanProcessor;

impl SpanProcessor for CustomSpanProcessor {
    // Implement trait methods
}

let logfire = logfire::configure()
    .with_additional_span_processor(CustomSpanProcessor)
    .finish()?;
```

This is useful for:
- Testing with in-memory exporters
- Exporting to multiple backends simultaneously
- Custom span processing logic (filtering, transformation, etc.)

Sources: [src/config.rs:166-176](), [src/logfire.rs:405-407]()

### Log Processors

Log processors can be added via `AdvancedOptions`:

```rust
use opentelemetry_sdk::logs::LogProcessor;

let advanced = AdvancedOptions::default()
    .with_log_processor(custom_log_processor);

let logfire = logfire::configure()
    .with_advanced_options(advanced)
    .finish()?;
```

Sources: [src/config.rs:431-440](), [src/logfire.rs:440-442]()

## Local Mode Configuration

The `.local()` method prevents the SDK from setting global state:

```rust
let logfire = logfire::configure()
    .local()  // Don't set global tracing/log/metrics
    .finish()?;
```

In local mode:
- `tracing::subscriber::set_global_default()` is NOT called
- `log::set_logger()` is NOT called  
- `opentelemetry::global::set_meter_provider()` is NOT called
- Panic handler is still installed (unless disabled)

This is primarily used for:
- **Testing**: Multiple tests can configure separate Logfire instances
- **Library code**: Libraries that want to use Logfire without affecting application-level configuration
- **Advanced integration**: When manually managing the tracing subscriber hierarchy

Sources: [src/config.rs:78-85](), [src/logfire.rs:201-222]()

## Configuration Resolution and Initialization

### Complete Resolution Flow

```mermaid
flowchart TD
    Start["logfire::configure()"]
    Builder["LogfireConfigBuilder::default()"]
    
    Start --> Builder
    
    Builder --> Methods["Builder method calls:\n- with_token()\n- with_service_name()\n- send_to_logfire()\n- etc."]
    
    Methods --> Finish["finish()"]
    
    Finish --> BuildParts["Logfire::build_parts()"]
    
    BuildParts --> ResolveToken["Resolve token:\n1. config.token\n2. LOGFIRE_TOKEN\n3. credential file"]
    
    ResolveToken --> ResolveService["Resolve service metadata:\n- service_name\n- service_version\n- environment"]
    
    ResolveService --> EvaluateSend["Evaluate send_to_logfire"]
    
    EvaluateSend -->|true| CreateExporters["Create OTLP exporters\nSpawn background runtime"]
    EvaluateSend -->|false| SkipExporters["Skip OTLP exporters"]
    
    CreateExporters --> BuildProviders["Build OpenTelemetry providers"]
    SkipExporters --> BuildProviders
    
    BuildProviders --> CreateTracer["Create LogfireTracer"]
    CreateTracer --> BuildSubscriber["Build tracing subscriber"]
    
    BuildSubscriber -->|local=false| SetGlobal["Set global state:\n- tracing subscriber\n- log logger\n- meter provider\n- panic handler"]
    BuildSubscriber -->|local=true| SkipGlobal["Skip global state"]
    
    SetGlobal --> ReturnLogfire["Return Logfire instance"]
    SkipGlobal --> ReturnLogfire
```

Sources: [src/logfire.rs:176-504]()

### Provider Initialization

The initialization process creates three OpenTelemetry providers:

```mermaid
graph TB
    subgraph "TracerProvider"
        TracerBuilder["SdkTracerProvider::builder()"]
        TracerID["with_id_generator(UlidIdGenerator)"]
        TracerRes["with_resource(service_resource)"]
        TracerSpan["with_span_processor(BatchSpanProcessor)"]
        TracerConsole["with_span_processor(ConsoleSpanProcessor)"]
        TracerCustom["with_span_processor(custom processors)"]
        TracerBuild["build()"]
        
        TracerBuilder --> TracerID --> TracerRes
        TracerRes --> TracerSpan --> TracerConsole --> TracerCustom --> TracerBuild
    end
    
    subgraph "LoggerProvider"
        LoggerBuilder["SdkLoggerProvider::builder()"]
        LoggerRes["with_resource(service_resource)"]
        LoggerProc["with_log_processor(BatchLogProcessor)"]
        LoggerConsole["with_log_processor(ConsoleLogProcessor)"]
        LoggerCustom["with_log_processor(custom processors)"]
        LoggerBuild["build()"]
        
        LoggerBuilder --> LoggerRes --> LoggerProc
        LoggerProc --> LoggerConsole --> LoggerCustom --> LoggerBuild
    end
    
    subgraph "MeterProvider"
        MeterBuilder["SdkMeterProvider::builder()"]
        MeterRes["with_resource(service_resource)"]
        MeterReader["with_reader(PeriodicReader)"]
        MeterCustom["with_reader(custom readers)"]
        MeterView["with_view(exponential_histogram_view)"]
        MeterBuild["build()"]
        
        MeterBuilder --> MeterRes --> MeterReader
        MeterReader --> MeterCustom --> MeterView --> MeterBuild
    end
```

Sources: [src/logfire.rs:313-438]()

### Background Runtime Creation

When `send_to_logfire=true`, the SDK spawns a background Tokio runtime for async export operations:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Spawn as spawn_runtime_and_exporters
    participant Runtime as Tokio Runtime
    participant Thread as Background Thread
    participant Exporters as OTLP Exporters
    
    Config->>Spawn: logfire_base_url, headers
    Spawn->>Runtime: Build tokio runtime
    Note over Runtime: Single-threaded<br/>with suppression
    
    Spawn->>Thread: Spawn background thread
    Thread->>Runtime: Block on shutdown signal
    
    Spawn->>Exporters: Create with runtime handle
    Note over Exporters: BatchSpanProcessor<br/>BatchLogProcessor<br/>PeriodicReader
    
    Spawn-->>Config: Return processors + shutdown_tx
    
    Config->>Config: Configure providers with processors
    
    Note over Thread: Thread waits for shutdown
    
    Config->>Config: shutdown() called
    Config->>Thread: Send shutdown signal
    Thread->>Runtime: Unblock and exit
```

The background runtime is created with `on_thread_start` and `on_thread_stop` hooks that manage telemetry suppression to prevent infinite loops from export telemetry.

Sources: [src/logfire.rs:676-788]()

### Configuration Validation

The `finish()` method performs validation before creating the Logfire instance:

| Validation | Condition | Error |
|------------|-----------|-------|
| Token required | `send_to_logfire=Yes` && no token | `ConfigureError::TokenRequired` |
| Credential file invalid | File exists but invalid JSON | `ConfigureError::CredentialFileError` |
| Tracing subscriber conflict | Global subscriber already set && !local | `ConfigureError::AlreadyConfigured` |

Sources: [src/logfire.rs:358-361](), [src/logfire.rs:210-213]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/basic.rs](examples/basic.rs)
- [src/lib.rs](src/lib.rs)
- [src/macros/mod.rs](src/macros/mod.rs)

</details>



This page demonstrates fundamental usage patterns for instrumenting code with Logfire. It covers the three core observability signals—traces (spans), logs, and metrics—and proper lifecycle management.

For detailed configuration options, see [Configuration](#2.1). For in-depth information about each signal type, see [Spans and Tracing](#3.1), [Logging](#3.2), and [Metrics](#3.3). For comprehensive API documentation, see [Instrumentation Macros](#4.1).

## The Three Pillars of Observability

Logfire provides three complementary ways to instrument your code:

| Signal Type | Primary API | Purpose |
|------------|-------------|---------|
| **Traces** | `logfire::span!()` | Track operations over time with structured context |
| **Logs** | `logfire::info!()`, `logfire::debug!()`, etc. | Record discrete events with structured data |
| **Metrics** | `logfire::u64_counter()`, `logfire::f64_histogram()`, etc. | Aggregate measurements over time |

All three signals support structured attributes and are automatically correlated when emitted within the same execution context.

**Sources:** [src/lib.rs:14-18](), [README.md:93]()

## Core Workflow Pattern

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Logfire as "Logfire Instance"
    participant Guard as "ShutdownGuard"
    participant Signals as "Spans/Logs/Metrics"
    
    App->>Logfire: configure().finish()
    Logfire-->>App: Returns Logfire instance
    App->>Logfire: shutdown_guard()
    Logfire-->>Guard: Creates guard
    
    Note over App,Signals: Application lifetime
    
    App->>Signals: logfire::span!()
    App->>Signals: logfire::info!()
    App->>Signals: logfire::u64_counter()
    
    Note over Guard: Guard goes out of scope
    Guard->>Logfire: Automatic shutdown()
    Logfire->>Signals: Flush all data
```

The typical pattern follows three steps:
1. Initialize Logfire with `logfire::configure().finish()`
2. Create a shutdown guard with `shutdown_guard()`
3. Instrument code with spans, logs, and metrics

The `ShutdownGuard` ensures telemetry is properly flushed when it goes out of scope, typically at the end of `main()`.

**Sources:** [src/lib.rs:46-59](), [examples/basic.rs:18-19]()

## Creating Spans

Spans represent operations with a duration. They form the backbone of distributed tracing and provide context for logs and metrics.

### Basic Span Creation

```rust
// Simple span with a message
let span = logfire::span!("processing request");

// Span with structured attributes
let span = logfire::span!(
    "processing user request",
    user_id = user.id,
    request_type = "api"
);

// Enter the span to make it the current context
span.in_scope(|| {
    // Operations here are children of this span
    logfire::info!("Starting processing");
});
```

The `span!` macro creates a `tracing::Span` instance. Calling `.in_scope()` or `.entered()` sets it as the current parent for subsequent telemetry.

**Sources:** [src/macros/mod.rs:5-84](), [examples/basic.rs:25-39]()

### Span Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: logfire::span!()
    Created --> Entered: .entered() or .in_scope()
    Entered --> Active: Becomes current parent
    Active --> Active: Child spans/logs created
    Active --> Closed: Dropped or scope exits
    Closed --> [*]: Data exported
    
    note right of Active
        While active, all logfire::info!()
        and child spans are associated
        with this span
    end note
```

Spans automatically close when they are dropped or when their scope exits. The SDK handles batching and export asynchronously.

**Sources:** [src/macros/mod.rs:42-84](), [examples/basic.rs:31-39]()

### Span Attributes and Formatting

Attributes are key-value pairs attached to spans. They appear in the Logfire UI and can be queried with SQL.

```rust
let user_id = 42;
let email = "user@example.com";

// Attributes can be referenced in the format string
let span = logfire::span!(
    "user {user_id} logged in",
    user_id = user_id,
    user.email = email
);

// Dotted names for namespacing (recommended by OpenTelemetry)
let span = logfire::span!(
    "database query",
    db.operation = "SELECT",
    db.table = "users"
);
```

Dotted attribute names (e.g., `user.email`, `db.operation`) follow OpenTelemetry semantic conventions but cannot be used directly in Rust format strings.

**Sources:** [src/macros/mod.rs:26-84]()

## Emitting Logs

Logs are discrete events with a timestamp and severity level. Unlike spans, they don't have duration.

### Log Levels

Logfire provides five log level macros:

```rust
logfire::error!("Critical failure", error_code = 500);
logfire::warn!("Deprecated API used", api_version = "1.0");
logfire::info!("User logged in", user_id = 42);
logfire::debug!("Cache hit", cache_key = "user:42");
logfire::trace!("Function entry", function = "process_request");
```

Each macro corresponds to a `tracing::Level` (ERROR, WARN, INFO, DEBUG, TRACE).

**Sources:** [src/macros/mod.rs:103-166](), [src/lib.rs:16-17]()

### Log Attributes and Context

```mermaid
graph TD
    CurrentSpan["Current Span Context"]
    LogCall["logfire::info!()"]
    LogRecord["Log Record"]
    
    CurrentSpan -->|"Automatically attached"| LogRecord
    LogCall -->|"Message + attributes"| LogRecord
    
    LogRecord -->|"span_id"| SpanID["Span ID"]
    LogRecord -->|"trace_id"| TraceID["Trace ID"]
    LogRecord -->|"severity"| Severity["INFO/DEBUG/etc"]
    LogRecord -->|"body"| Message["Formatted message"]
    LogRecord -->|"attributes"| Attrs["user_id, etc"]
    
    style LogRecord fill:#f9f9f9
```

Logs inherit context from the current span automatically, enabling correlation in the Logfire UI.

```rust
let span = logfire::span!("processing request", request_id = "abc123");
span.in_scope(|| {
    // This log is automatically associated with the span
    logfire::info!("Starting validation", field_count = 5);
    
    // Can also specify parent explicitly
    logfire::info!(
        parent: &span,
        "Validation complete",
        result = "success"
    );
});
```

**Sources:** [src/macros/mod.rs:168-270](), [src/macros/mod.rs:407-436]()

## Recording Metrics

Metrics provide aggregated measurements over time windows. They are more efficient than logs for tracking counters, gauges, and histograms.

### Creating Metric Instruments

```rust
use std::sync::LazyLock;
use opentelemetry::{KeyValue, metrics::Counter};

// Define metrics as static globals
static FILES_PROCESSED: LazyLock<Counter<u64>> = LazyLock::new(|| {
    logfire::u64_counter("files_processed")
        .with_description("Number of files processed")
        .with_unit("files")
        .build()
});

fn main() {
    let logfire = logfire::configure().finish().unwrap();
    let _guard = logfire.shutdown_guard();
    
    // Record measurements
    FILES_PROCESSED.add(1, &[
        KeyValue::new("status", "success"),
        KeyValue::new("type", "csv")
    ]);
}
```

Metric instruments are typically created once and reused throughout the application lifetime. The `LazyLock` pattern ensures thread-safe initialization.

**Sources:** [examples/basic.rs:6-13](), [examples/basic.rs:41](), [src/lib.rs:18]()

### Available Metric Types

| Function | Metric Type | Use Case |
|----------|-------------|----------|
| `u64_counter()` | Counter | Monotonically increasing values (requests, errors) |
| `f64_counter()` | Counter | Monotonically increasing floating-point values |
| `u64_up_down_counter()` | UpDownCounter | Values that can increase or decrease (queue size) |
| `f64_up_down_counter()` | UpDownCounter | Floating-point values that fluctuate |
| `u64_histogram()` | Histogram | Distribution of values (latency, request sizes) |
| `f64_histogram()` | Histogram | Floating-point distributions |
| `u64_gauge()` | Gauge | Point-in-time measurements (CPU usage, memory) |
| `f64_gauge()` | Gauge | Floating-point gauges |

**Sources:** [src/metrics.rs]() (inferred from API documentation)

## Lifecycle Management

Proper shutdown ensures all telemetry data is exported before the application exits.

### Using ShutdownGuard (Recommended)

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    // Instrumentation code here
    logfire::info!("Application started");
    
    // Guard automatically calls shutdown() when dropped
    Ok(())
}
```

The `ShutdownGuard` implements RAII (Resource Acquisition Is Initialization), ensuring shutdown happens even if the function exits early due to an error.

**Sources:** [src/lib.rs:52](), [examples/basic.rs:19]()

### Manual Shutdown

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    
    logfire::info!("Application started");
    
    // Explicit shutdown with error handling
    logfire.shutdown()?;
    Ok(())
}
```

Manual shutdown provides more control but requires explicit error handling and doesn't protect against early returns.

**Sources:** [src/logfire.rs]() (inferred from API)

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Guard as "ShutdownGuard"
    participant Logfire as "Logfire Instance"
    participant Processors as "Batch Processors"
    participant Exporters as "OTLP Exporters"
    
    Note over App: End of main()
    App->>Guard: Drop (out of scope)
    Guard->>Logfire: shutdown()
    
    Logfire->>Processors: force_flush()
    Note over Processors: Wait for pending batches
    
    Processors->>Exporters: Export spans
    Processors->>Exporters: Export logs
    Processors->>Exporters: Export metrics
    
    Exporters-->>Processors: ACK
    Processors-->>Logfire: Flush complete
    
    Logfire->>Processors: shutdown()
    Note over Processors: Stop background threads
    
    Logfire-->>Guard: shutdown() returns
    Guard-->>App: Drop complete
```

The shutdown sequence ensures all buffered telemetry is exported before the application terminates.

**Sources:** [src/logfire.rs]() (inferred from implementation)

## Complete Example

Here is a complete working example demonstrating all three signal types:

```rust
use std::fs;
use std::sync::LazyLock;
use opentelemetry::{KeyValue, metrics::Counter};

// Define metrics as static globals
static FILES_COUNTER: LazyLock<Counter<u64>> = LazyLock::new(|| {
    logfire::u64_counter("FILES_COUNTER")
        .with_description("Files processed counter")
        .with_unit("files")
        .build()
});

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn main() -> Result<()> {
    // Initialize Logfire
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    let cwd = std::env::current_dir()?;
    let mut total_size = 0u64;
    
    // Create a root span for the operation
    logfire::span!(
        "counting size of {cwd}",
        cwd = cwd.display().to_string()
    ).in_scope(|| {
        let entries = fs::read_dir(&cwd)?;
        
        for entry in entries {
            let entry = entry?;
            let path = entry.path();
            
            // Create a child span for each file
            let _span = logfire::span!(
                "reading {path}",
                path = path.strip_prefix(&cwd)
                    .unwrap_or(&path)
                    .display()
                    .to_string()
            ).entered();
            
            // Record a metric
            FILES_COUNTER.add(1, &[
                KeyValue::new("directory", cwd.display().to_string())
            ]);
            
            let metadata = entry.metadata()?;
            if metadata.is_file() {
                total_size += metadata.len();
            }
        }
        Result::Ok(())
    })?;
    
    // Emit a summary log
    logfire::info!(
        "total size of {cwd} is {size} bytes",
        cwd = cwd.display().to_string(),
        size = total_size
    );
    
    Ok(())
}
```

This example demonstrates:
- **Configuration**: Initialize with `configure().finish()`
- **Lifecycle**: Use `shutdown_guard()` for automatic cleanup
- **Spans**: Create hierarchical spans with `.in_scope()` and `.entered()`
- **Logs**: Emit structured logs with `logfire::info!()`
- **Metrics**: Record counter values with attribute dimensions

**Sources:** [examples/basic.rs:1-58](), [README.md:45-91]()

## Relationship to Code Entities

```mermaid
graph TB
    subgraph "Public API Entry Points"
        configure["logfire::configure()"]
        span_macro["logfire::span!()"]
        info_macro["logfire::info!()"]
        counter_fn["logfire::u64_counter()"]
    end
    
    subgraph "Configuration Types"
        LogfireConfigBuilder["LogfireConfigBuilder"]
        Logfire["Logfire"]
        ShutdownGuard["ShutdownGuard"]
    end
    
    subgraph "Internal Implementation"
        tracing_span["__macros_impl::tracing_span!()"]
        log_macro["__macros_impl::log!()"]
        LogfireTracer["LogfireTracer"]
        LogfireTracingLayer["LogfireTracingLayer"]
    end
    
    subgraph "OpenTelemetry SDK"
        TracerProvider["SdkTracerProvider"]
        LoggerProvider["SdkLoggerProvider"]
        MeterProvider["SdkMeterProvider"]
    end
    
    configure --> LogfireConfigBuilder
    LogfireConfigBuilder --> Logfire
    Logfire --> ShutdownGuard
    Logfire --> TracerProvider
    Logfire --> LoggerProvider
    Logfire --> MeterProvider
    
    span_macro --> tracing_span
    info_macro --> log_macro
    
    tracing_span --> LogfireTracingLayer
    log_macro --> LogfireTracer
    counter_fn --> MeterProvider
    
    LogfireTracingLayer --> TracerProvider
    LogfireTracer --> LoggerProvider
```

This diagram maps the user-facing APIs to their underlying implementations, showing how the public macros and functions connect to the OpenTelemetry SDK layer.

**Sources:** [src/lib.rs:84-205](), [src/macros/mod.rs:1-270](), [src/logfire.rs]()

---

# Page: Core Concepts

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

# Page: Spans and Tracing

# Spans and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridges/tracing.rs](src/bridges/tracing.rs)
- [src/macros/mod.rs](src/macros/mod.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)

</details>



This page explains how distributed tracing works in logfire-rust, covering span creation, lifecycle management, the pending span mechanism, and integration with the Rust `tracing` ecosystem. For information about how logs are associated with spans, see [Logging](#3.2). For integration with web frameworks, see [Web Framework Integration](#5.3).

## Overview

Spans represent units of work in distributed tracing. In logfire-rust, spans can be created through two primary mechanisms:

1. The `logfire::span!` macro - a simplified API with Logfire-specific metadata
2. The standard `tracing::span!` macro - automatic compatibility with existing instrumentation

Both approaches produce OpenTelemetry spans that are processed through the same pipeline, with Logfire-specific attributes automatically added.

Sources: [src/macros/mod.rs:1-101](), [src/bridges/tracing.rs:1-50]()

## Span Creation APIs

### The span! Macro

The `logfire::span!` macro provides a simplified interface for creating spans with automatic metadata enrichment.

**Basic syntax:**

```rust
// Simple span
let span = logfire::span!("operation name");

// With attributes
let span = logfire::span!("operation", user_id = 42, status = "active");

// With explicit level
let span = logfire::span!(level: Level::DEBUG, "debug operation");

// With explicit parent
let span = logfire::span!(parent: &parent_span, "child operation");
```

The macro supports:
- **Dotted attribute names**: `dotted.name = value` for namespace organization
- **Identifier shorthand**: `foo` captures the variable as an attribute
- **Struct field shorthand**: `user.email` captures the field value
- **Format string interpolation**: Values can be included in the message without being attributes

Sources: [src/macros/mod.rs:5-101]()

### Integration with tracing Crate

All `tracing::span!` invocations automatically work with logfire-rust when the `LogfireTracingLayer` is installed. The layer intercepts span creation and enriches them with Logfire-specific metadata.

```rust
// This works automatically after configuration
let span = tracing::span!(Level::INFO, "database query", table = "users");
```

Sources: [src/bridges/tracing.rs:15-23]()

## Span Data Structure

### OpenTelemetry Span Representation

```mermaid
graph TB
    subgraph "SpanData Structure"
        SpanContext["SpanContext<br/>trace_id + span_id"]
        Timing["Timing<br/>start_time + end_time"]
        Attributes["Attributes<br/>Key-Value pairs"]
        Events["SpanEvents<br/>event list"]
        Links["SpanLinks<br/>cross-trace refs"]
        Status["Status<br/>Unset/Ok/Error"]
    end
    
    SpanContext --> TraceID["trace_id: 128-bit"]
    SpanContext --> SpanID["span_id: 64-bit"]
    SpanContext --> TraceFlags["trace_flags"]
    
    Attributes --> Standard["Standard OTel<br/>code.filepath<br/>code.lineno<br/>thread.id"]
    Attributes --> Logfire["Logfire-specific<br/>logfire.level_num<br/>logfire.span_type<br/>logfire.msg"]
    
    SpanID --> ParentID["parent_span_id"]
```

**Standard Attributes (added by tracing-opentelemetry):**
- `code.filepath` - source file location
- `code.namespace` - module path
- `code.lineno` - line number
- `thread.id` - thread identifier
- `thread.name` - thread name

**Logfire-specific Attributes (added by LogfireTracingLayer):**
- `logfire.level_num` - numeric log level (5=DEBUG, 9=INFO, etc.)
- `logfire.span_type` - either "span" or "pending_span"
- `logfire.msg` - formatted message template
- `logfire.json_schema` - JSON schema for attributes
- `logfire.pending_parent_id` - for pending spans, the actual parent span ID

Sources: [tests/test_basic_exports.rs:79-1224](), [src/bridges/tracing.rs:159-186]()

## Span Lifecycle

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: on_new_span()
    Created --> FirstEntry: on_enter()
    FirstEntry --> Entered: emit pending span
    Entered --> Exited: on_exit()
    Exited --> Entered: on_enter()
    Exited --> Closed: on_close()
    Created --> Closed: on_close()<br/>(never entered)
    Closed --> [*]: span completed
    
    note right of FirstEntry
        Pending span emitted here
        Only on first entry
    end note
    
    note right of Created
        Span created but not active
        Parent may not be set yet
    end note
```

### Key Lifecycle Hooks

| Hook | Purpose | Operations |
|------|---------|------------|
| `on_new_span` | Span creation | Add `logfire.level_num` and `logfire.span_type` attributes |
| `on_enter` | First activation | Emit pending span (first time only), mark as entered |
| `on_exit` | Deactivation | No special processing |
| `on_close` | Completion | Emit pending span if never entered, finalize span |

Sources: [src/bridges/tracing.rs:159-272]()

## Pending Spans

### Purpose and Motivation

Pending spans provide immediate visibility into operations before they complete. Without pending spans, a long-running operation would not appear in monitoring until it finishes, making it impossible to observe ongoing work.

**The Problem:**
```
Operation starts at T0 → [no visibility] → Operation ends at T100 → Span exported
```

**With Pending Spans:**
```
Operation starts at T0 → Pending span exported immediately → [visible in UI] → Actual span exported at T100
```

### Pending Span Implementation

```mermaid
sequenceDiagram
    participant App as Application
    participant Layer as LogfireTracingLayer
    participant Builder as SpanBuilder
    participant Tracer as LogfireTracer
    participant Backend as Logfire Backend
    
    App->>Layer: span!(name, attrs)
    Layer->>Builder: Create SpanBuilder
    Note over Builder: span_id assigned<br/>attributes set<br/>parent context set
    
    App->>Layer: .entered() / on_enter()
    
    alt First Enter
        Layer->>Layer: Check LogfirePendingSpanSent
        Note over Layer: Not found = first enter
        Layer->>Layer: Mark LogfirePendingSpanSent
        Layer->>Builder: Clone SpanBuilder
        Note over Builder: Modify cloned builder:<br/>- Set span_type=pending_span<br/>- Add pending_parent_id<br/>- Generate new span_id
        Layer->>Tracer: Start pending span
        Tracer->>Backend: Export pending span<br/>(zero duration)
    end
    
    Note over App: Work happens...
    
    App->>Layer: on_close()
    Layer->>Tracer: Export actual span
    Tracer->>Backend: Export span with duration
```

### Pending Span Attributes

A pending span is a modified clone of the actual span:

| Attribute | Pending Span Value | Actual Span Value |
|-----------|-------------------|-------------------|
| `span_id` | New unique ID | Original span ID |
| `parent_span_id` | Actual span's ID | Actual parent's ID |
| `logfire.span_type` | "pending_span" | "span" |
| `logfire.pending_parent_id` | Actual parent's span ID | Not present |
| `end_time` | Same as `start_time` (zero duration) | Actual end time |

**Example from test snapshot:**

```rust
// Pending span (emitted on first enter)
SpanData {
    span_id: 00000000000000f3,
    parent_span_id: 00000000000000f2,  // Points to actual span
    name: "hello world span",
    start_time: tv_sec: 1,
    end_time: tv_sec: 1,  // Zero duration
    attributes: [
        KeyValue { key: "logfire.span_type", value: "pending_span" },
        KeyValue { key: "logfire.pending_parent_id", value: "00000000000000f0" }
    ]
}

// Actual span (emitted on close)
SpanData {
    span_id: 00000000000000f2,
    parent_span_id: 00000000000000f0,  // Actual parent
    name: "hello world span",
    start_time: tv_sec: 1,
    end_time: tv_sec: 2,  // Non-zero duration
    attributes: [
        KeyValue { key: "logfire.span_type", value: "span" },
        KeyValue { key: "busy_ns", value: 0 },
        KeyValue { key: "idle_ns", value: 0 }
    ]
}
```

Sources: [tests/test_basic_exports.rs:207-362](), [src/bridges/tracing.rs:341-407]()

### Pending Span Edge Cases

**Span Never Entered:**
If a span is created but never entered (e.g., just dropped without calling `.entered()`), the pending span is still emitted during `on_close()` to ensure visibility.

```rust
fn on_close(&self, id: tracing::span::Id, ctx: Context<'_, S>) {
    let span = ctx.span(&id).expect("span not found");
    let mut extensions = span.extensions_mut();

    // If pending span was never sent (span never entered)
    if extensions.get_mut::<LogfirePendingSpanSent>().is_none() {
        if let Some(otel_data) = extensions.get_mut::<OtelData>() {
            emit_pending_span(&self.tracer, otel_data);
        }
    }
    // ... then emit actual span
}
```

**Sampling Decisions:**
Pending spans are only emitted if the actual span is sampled. The sampling decision is made during the first call to `sampled_context()`.

Sources: [src/bridges/tracing.rs:253-272](), [src/bridges/tracing.rs:341-359]()

## Parent-Child Relationships

### Relationship Formation

```mermaid
graph TB
    subgraph "Explicit Parent"
        EP1["span!(parent: &root, ...)"]
        EP2["Parent span ID explicitly set"]
        EP3["parent_span_id in SpanData"]
    end
    
    subgraph "Implicit Parent"
        IP1["root.in_scope(|| {...})"]
        IP2["Span::current() is root"]
        IP3["Child inherits context"]
        IP4["parent_span_id automatically set"]
    end
    
    subgraph "No Parent"
        NP1["No parent specified"]
        NP2["No active span"]
        NP3["parent_span_id = 0x00...00"]
    end
    
    EP1 --> EP2 --> EP3
    IP1 --> IP2 --> IP3 --> IP4
    NP1 --> NP2 --> NP3
```

### Trace Hierarchy Example

```mermaid
graph TB
    Root["root span<br/>span_id: f0<br/>parent: 0x00"]
    
    Child1["hello world span<br/>span_id: f2<br/>parent: f0"]
    
    Child2["debug span<br/>span_id: f4<br/>parent: f0"]
    
    Child3["debug span (explicit)<br/>span_id: f6<br/>parent: f0"]
    
    Pending1["pending_span<br/>span_id: f1<br/>parent: f0<br/>pending_parent_id: None"]
    
    Pending2["pending_span<br/>span_id: f3<br/>parent: f2<br/>pending_parent_id: f0"]
    
    Root --> Pending1
    Root --> Child1
    Root --> Child2
    Root --> Child3
    
    Child1 --> Pending2
    
    style Pending1 stroke-dasharray: 5 5
    style Pending2 stroke-dasharray: 5 5
```

**All spans share the same `trace_id`** (e.g., `000000000000000000000000000000f0`), forming a single distributed trace. The `span_id` and `parent_span_id` establish the tree structure.

Sources: [tests/test_basic_exports.rs:79-1224]()

## The LogfireTracingLayer

### Layer Architecture

```mermaid
graph TB
    subgraph "Public API"
        Public["LogfireTracingLayer<S>"]
    end
    
    subgraph "Implementation"
        Filtered["Filtered<<br/>LogfireTracingLayerInner,<br/>EnvFilter,<br/>S>"]
        
        Inner["LogfireTracingLayerInner"]
        OtelLayer["tracing_opentelemetry::<br/>OpenTelemetryLayer"]
        MetricsLayer["tracing_opentelemetry::<br/>MetricsLayer"]
        
        Tracer["LogfireTracer"]
    end
    
    Public --> Filtered
    Filtered --> Inner
    Inner --> OtelLayer
    Inner --> MetricsLayer
    Inner --> Tracer
    
    OtelLayer --> TracerProvider["SdkTracerProvider"]
    MetricsLayer --> MeterProvider["SdkMeterProvider"]
```

### Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| `LogfireTracingLayer<S>` | Public-facing type, applies filtering via `EnvFilter` |
| `LogfireTracingLayerInner<S>` | Core implementation, delegates to OpenTelemetry layers |
| `OpenTelemetryLayer` | Standard tracing-to-OpenTelemetry bridge, handles spans |
| `MetricsLayer` | Extracts metrics from tracing events (optional) |
| `LogfireTracer` | Logfire-specific tracer with pending span support |

Sources: [src/bridges/tracing.rs:15-57]()

### Layer Hook Processing

```mermaid
sequenceDiagram
    participant App as Application
    participant Public as LogfireTracingLayer
    participant Filter as EnvFilter
    participant Inner as LogfireTracingLayerInner
    participant Otel as OpenTelemetryLayer
    participant Metrics as MetricsLayer
    participant Tracer as LogfireTracer
    
    App->>Public: on_new_span()
    Public->>Filter: Check enabled?
    
    alt Span Enabled
        Filter->>Inner: on_new_span()
        Inner->>Otel: on_new_span()
        Note over Otel: Create OtelData<br/>Set up span builder
        Inner->>Metrics: on_new_span()
        Inner->>Inner: Add logfire attributes
        Note over Inner: logfire.level_num<br/>logfire.span_type
    end
    
    App->>Public: on_enter()
    Public->>Filter: Check enabled?
    
    alt First Enter
        Filter->>Inner: on_enter()
        Inner->>Otel: on_enter()
        Inner->>Inner: Check LogfirePendingSpanSent
        Inner->>Tracer: emit_pending_span()
    end
```

Sources: [src/bridges/tracing.rs:59-153](), [src/bridges/tracing.rs:155-336]()

## Event Processing

### Events vs Spans

The `LogfireTracingLayer` handles tracing events differently from spans:

- **Spans**: Processed normally through the OpenTelemetry layer
- **Events**: Converted to log records instead of span events
- **Metrics Events**: Delegated to the metrics layer

```mermaid
graph LR
    TracingEvent["tracing::info!()"]
    
    TracingEvent --> EventHandler["on_event()"]
    
    EventHandler --> IsMetrics{"Is metrics event?"}
    
    IsMetrics -->|Yes| MetricsLayer["MetricsLayer::on_event()"]
    IsMetrics -->|No| ConvertLog["emit_event_as_log_span()"]
    
    ConvertLog --> FieldVisitor["Extract message & fields"]
    FieldVisitor --> LogExport["LogfireTracer::export_log()"]
    
    LogExport --> LogRecord["OpenTelemetry LogRecord"]
```

**Why not span events?**

Events are converted to log records rather than span events for better visibility in the Logfire UI. This design decision is documented in the code:

> "Tracing events currently are recorded as span events, so do not get printed by the span emitter. Instead we need to handle them here and write them to the logfire writer."

Sources: [src/bridges/tracing.rs:213-247](), [src/bridges/tracing.rs:429-477]()

## Level Mapping

### tracing::Level to OpenTelemetry Severity

The `tracing_level_to_severity` function maps Rust log levels to OpenTelemetry severity values:

| tracing::Level | Severity | Numeric Value (logfire.level_num) |
|----------------|----------|-----------------------------------|
| ERROR | Severity::Error | 17 |
| WARN | Severity::Warn | 13 |
| INFO | Severity::Info | 9 |
| DEBUG | Severity::Debug | 5 |
| TRACE | Severity::Trace | 1 |

The `logfire.level_num` attribute uses these numeric values and is added to all spans for consistent level representation in the Logfire backend.

Sources: [src/bridges/tracing.rs:409-427]()

## Distributed Tracing Context

### Context Propagation

Spans participate in distributed tracing through the OpenTelemetry context mechanism. The `LogfireTracer` maintains context propagation:

```rust
let context = if let Some(otel_data) = event_span_extensions
    .as_mut()
    .and_then(|e| e.get_mut::<OtelData>())
{
    self.tracer.inner.sampled_context(otel_data)
} else {
    Context::new()
};
```

When a span is active:
1. Its `trace_id` and `span_id` are available in the current context
2. Child spans automatically inherit the `trace_id`
3. Child spans set their `parent_span_id` to the active span's `span_id`
4. Logs emitted within the span are tagged with the span's trace context

Sources: [src/bridges/tracing.rs:234-246]()

## Integration with OpenTelemetry SDK

### Span Export Pipeline

```mermaid
graph TB
    Layer["LogfireTracingLayer"]
    OtelData["OtelData Extension"]
    SpanBuilder["SpanBuilder"]
    
    Layer --> OtelData
    OtelData --> SpanBuilder
    
    SpanBuilder --> Sampler["Sampler<br/>SamplingDecision"]
    
    Sampler --> Drop["Drop: Not exported"]
    Sampler --> RecordOnly["RecordOnly: Not exported"]
    Sampler --> RecordAndSample["RecordAndSample: Exported"]
    
    RecordAndSample --> SpanData["SpanData"]
    SpanData --> Processor["BatchSpanProcessor"]
    Processor --> Exporter["OTLP Exporter"]
    Exporter --> Backend["Logfire Backend"]
```

The layer uses the `tracing-opentelemetry` crate's `OpenTelemetryLayer` as the foundation, which stores span data in an `OtelData` extension. Logfire enriches this data with additional attributes and implements the pending span mechanism on top of this base functionality.

Sources: [src/bridges/tracing.rs:29-49]()

## Usage Examples

### Basic Span Usage

```rust
// Create and enter a span
let span = logfire::span!("database operation", table = "users");
let _guard = span.entered();

// Nested spans
{
    let query_span = logfire::span!("execute query", sql = "SELECT * FROM users");
    let _query_guard = query_span.entered();
    // Work happens here
}
```

### Explicit Parent

```rust
let parent = logfire::span!("batch job");
let _parent_guard = parent.entered();

// Process items in parallel
for item in items {
    std::thread::spawn(move || {
        // Explicitly set parent for cross-thread span
        let span = logfire::span!(parent: &parent, "process item", item_id = item.id);
        // ...
    });
}
```

### With Existing tracing Code

```rust
// This works automatically after configure().finish()
#[tracing::instrument]
async fn fetch_user(id: u64) -> User {
    // Span automatically created with function name and arguments
}

tracing::info!("Processing request");  // Converted to log
```

Sources: [src/macros/mod.rs:40-84]()

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macros/impl_.rs](src/macros/impl_.rs)
- [src/macros/mod.rs](src/macros/mod.rs)
- [tests/test_log_attributes.rs](tests/test_log_attributes.rs)

</details>



## Purpose and Scope

This document describes the structured logging system in logfire-rust, which provides macros for emitting log records with typed attributes. The logging system integrates with OpenTelemetry's logging specification and automatically correlates logs with active spans.

For information about how logs are bridged from the standard `log` crate, see [Log Crate Integration](#5.2). For information about spans and tracing, see [Spans and Tracing](#3.1). For information about how logs are exported to destinations, see [Export and Output](#6).

Sources: [src/macros/mod.rs:168-270]()

---

## Log Levels

logfire-rust provides five log levels, each with a dedicated convenience macro:

| Level | Macro | Use Case |
|-------|-------|----------|
| ERROR | `error!` | Errors that require immediate attention |
| WARN | `warn!` | Warnings about potential issues |
| INFO | `info!` | Informational messages about normal operation |
| DEBUG | `debug!` | Detailed diagnostic information |
| TRACE | `trace!` | Very fine-grained diagnostic information |

All convenience macros are wrappers around the base `log!` macro, which accepts an explicit `tracing::Level` parameter. The convenience macros automatically set the level to their corresponding value.

**Implementation Details:**

```mermaid
graph TB
    error["error!()"]
    warn["warn!()"]
    info["info!()"]
    debug["debug!()"]
    trace["trace!()"]
    log["log!(Level, ...)"]
    
    error --> log
    warn --> log
    info --> log
    debug --> log
    trace --> log
    
    log --> export_log["export_log()"]
    export_log --> LogfireTracer["LogfireTracer::export_log()"]
```

Sources: [src/macros/mod.rs:103-166](), [src/macros/impl_.rs:224-249]()

---

## Basic Usage

### Simple Log Messages

The simplest form of logging is emitting a message without attributes:

```rust
logfire::info!("Application started");
logfire::error!("Connection failed");
```

### Logs with Attributes

Attributes are key-value pairs attached to log records:

```rust
logfire::info!("User logged in", user_id = 12345, session = "abc-123");
logfire::error!("Database query failed", query = "SELECT ...", duration_ms = 150);
```

### Parent Span Association

Logs are automatically associated with the current active span. You can also explicitly specify a parent span:

```rust
let span = logfire::span!("my-operation");
logfire::info!(parent: &span, "Step completed", step = 1);
```

Sources: [src/macros/mod.rs:199-259](), [tests/test_log_attributes.rs:26-38]()

---

## Macro Syntax

### Format String Requirements

All log macros require a format string as the first argument (after optional `parent:` and level):

```rust
// Syntax for log! macro:
logfire::log!(
   parent: tracing::Span::current(), // optional
   tracing::Level::INFO,              // required (omitted in convenience macros)
   "format string",                   // required
   attr = value,                      // optional attributes
   // ... additional attributes
);
```

### Convenience Macro Syntax

The level-specific macros omit the explicit level parameter:

```rust
logfire::info!(
   parent: &span,    // optional
   "format string",  // required
   attr = value,     // optional
);
```

Sources: [src/macros/mod.rs:168-184]()

---

## Attributes

### Attribute Syntax Forms

logfire logging macros support three forms for specifying attributes:

#### Explicit Key-Value Pairs

```rust
logfire::info!("Message", key = value);
```

#### Single Identifier (Shorthand)

When just an identifier is provided, it's captured both as a format argument and as an attribute:

```rust
let user_id = 42;
logfire::info!("User {user_id} logged in", user_id);
```

#### Dotted Names

OpenTelemetry encourages namespaced attributes using dot notation. These are supported as attribute keys but cannot be used in format strings:

```rust
logfire::info!("Message with x = {x}", x = 10, service.name = "my-app");
```

#### Struct Field Access

Multi-segment paths are supported for accessing struct fields:

```rust
struct User {
    email: &'static str,
}
let user = User { email: "user@example.com" };
logfire::info!("User info", user.email);
```

**Attribute Processing Flow:**

```mermaid
graph LR
    Input["Macro Arguments"]
    BindSingle["__bind_single_ident_args!"]
    EvaluateArg["__evaluate_arg!"]
    Converter["LogfireConverter"]
    LogfireValue["LogfireValue"]
    Export["export_log()"]
    
    Input --> BindSingle
    BindSingle --> EvaluateArg
    EvaluateArg --> Converter
    Converter --> LogfireValue
    LogfireValue --> Export
```

Sources: [src/macros/impl_.rs:280-325](), [tests/test_log_attributes.rs:74-151]()

---

## Type Conversion System

### Supported Types

The logging system automatically converts Rust types to OpenTelemetry `Value` types. The conversion system is implemented through the `LogfireConverter` trait.

#### Primitive Integer Types

| Rust Type | Conversion Strategy |
|-----------|---------------------|
| `u8`, `u16`, `u32`, `i8`, `i16`, `i32` | Convert to `i64` via `From` trait |
| `u64`, `u128`, `usize`, `i64`, `i128`, `isize` | Try converting to `i64`; fallback to string on overflow |

**Overflow Handling:**

For types larger than `i64` (the OpenTelemetry maximum), values that exceed `i64::MAX` are automatically converted to strings:

```rust
logfire::info!("Large number", value = 10_000_000_000_000_000_001u64);
// Attribute will be: value = "10000000000000000001" (as string)
```

#### Floating Point Types

| Rust Type | Conversion |
|-----------|------------|
| `f32` | Convert to `f64` |
| `f64` | Direct conversion |

#### Other Types

| Rust Type | Conversion |
|-----------|------------|
| `bool` | Direct conversion to Boolean |
| `char` | Convert to String |
| `&String` | Convert to owned String |
| Types implementing `Into<Value>` | Use `Into<Value>` trait |

### Option Handling

The system automatically unwraps `Option<T>` values:
- `Some(value)` → converts the inner value
- `None` → omits the attribute entirely

```rust
let optional_value: Option<i32> = Some(42);
logfire::info!("Optional value", value = optional_value);
// Attribute included: value = 42

let optional_value: Option<i32> = None;
logfire::info!("Optional value", value = optional_value);
// Attribute omitted
```

**Type Conversion Implementation:**

```mermaid
graph TB
    Attr["Attribute Value"]
    Converter["converter(&value)"]
    TypeInfer["handle_type_inference()"]
    UnpackOpt["unpack_option()"]
    Convert["convert_value()"]
    
    Attr --> Converter
    Converter --> TypeInfer
    TypeInfer --> UnpackOpt
    
    UnpackOpt -->|"Some(value)"| Convert
    UnpackOpt -->|None| Omit["Omit Attribute"]
    
    Convert --> i64Check{"Fits in i64?"}
    i64Check -->|Yes| IntValue["Int(i64)"]
    i64Check -->|No| StringValue["String(value.to_string())"]
    
    Convert --> OtherTypes["f64, bool, String, etc."]
```

Sources: [src/macros/impl_.rs:69-209](), [src/macros/mod.rs:439-747]()

---

## Format Strings

### Named Arguments Only

Format strings in logfire macros only accept **named arguments**:

```rust
let x = 42;
let y = "hello";
logfire::info!("Log with x = {x}, y = {y}", y = "hello");
// x is captured from scope
// y is explicitly passed as attribute
```

### Capture from Scope

Variables can be captured from the surrounding scope without explicit passing:

```rust
let x = 42;
logfire::info!("Value is {x}");
// x is captured for formatting but NOT exported as an attribute
```

To export a captured variable as an attribute, include it in the attribute list:

```rust
let foo = "bar";
logfire::info!("Log with foo = {foo}", foo);
// foo is both formatted AND exported as an attribute
```

### Macro Expansion Prevention

To prevent multiple evaluation of expressions, single-identifier arguments are bound early in macro expansion via the `__bind_single_ident_args!` macro. This ensures that expressions like function calls are only evaluated once:

```rust
logfire::info!("Value", result = expensive_computation());
// expensive_computation() called exactly once
```

Sources: [src/macros/mod.rs:192-197](), [src/macros/impl_.rs:280-325]()

---

## Span Context Association

### Automatic Parent Detection

By default, logs are automatically associated with the **current active span** in the tracing context:

```rust
let span = logfire::span!("operation");
span.in_scope(|| {
    logfire::info!("This log is a child of 'operation'");
});
```

### Explicit Parent Specification

You can explicitly specify a parent span using the `parent:` parameter:

```rust
let parent = logfire::span!("parent");
logfire::info!(parent: &parent, "Explicitly attached to parent");
```

### Span Context Extraction

The log emission system extracts the OpenTelemetry span context from the tracing span:

```rust
// In export_log function:
tracer.export_log(
    Some(name),
    &parent_span.context(),  // Extract OTel context
    message,
    severity,
    // ...
);
```

**Context Flow:**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Macro as "info! Macro"
    participant Impl as "export_log()"
    participant Tracer as "LogfireTracer"
    participant OTel as "OpenTelemetry LoggerProvider"
    
    App->>Macro: info!("message", attr = val)
    Macro->>Macro: Get Span::current()
    Macro->>Impl: export_log(name, parent_span, ...)
    Impl->>Impl: parent_span.context()
    Impl->>Tracer: LogfireTracer::export_log(ctx, ...)
    Tracer->>OTel: Emit log with span context
```

Sources: [src/macros/impl_.rs:224-249](), [src/macros/mod.rs:264-269]()

---

## JSON Schema Generation

### Automatic Schema Metadata

The logging macros automatically generate a JSON schema describing the attributes on each log record. This schema is attached as metadata to help the Logfire UI render logs appropriately.

### Schema Generation

The `__json_schema!` macro generates a JSON object schema with properties for each attribute:

```rust
logfire::info!("Message", x = 1, y = "hello");
// Generates schema: {"type":"object","properties":{"x":{},"y":{}}}
```

The schema is intentionally minimal—it only records which attributes exist, not their types. Type information is preserved in the actual attribute values.

**Schema Generation Flow:**

```mermaid
graph LR
    Attrs["Attribute List"]
    SchemaArgs["__schema_args! macro"]
    JsonSchema["__json_schema! macro"]
    Export["Passed to export_log()"]
    
    Attrs --> SchemaArgs
    SchemaArgs --> JsonSchema
    JsonSchema --> Export
```

Sources: [src/macros/impl_.rs:251-278]()

---

## Log Emission Flow

### Complete Data Path

The following diagram shows how log data flows from the macro invocation to the OpenTelemetry exporter:

```mermaid
graph TB
    MacroCall["logfire::info!(...)"]
    EnabledCheck["enabled() check"]
    BindArgs["__bind_single_ident_args!"]
    FormatMsg["format!() message"]
    GenSchema["__json_schema!"]
    ConvertAttrs["Convert attributes"]
    ExportLog["export_log()"]
    LogfireTracer["LogfireTracer::try_with()"]
    ExportLogImpl["tracer.export_log()"]
    BuildLogRecord["Build LogRecord"]
    OTelLogger["OTel Logger::emit()"]
    LogProcessor["LogProcessor"]
    Exporter["Log Exporter"]
    
    MacroCall --> EnabledCheck
    EnabledCheck -->|Enabled| BindArgs
    EnabledCheck -->|Disabled| Skip["Skip"]
    
    BindArgs --> FormatMsg
    BindArgs --> GenSchema
    BindArgs --> ConvertAttrs
    
    FormatMsg --> ExportLog
    GenSchema --> ExportLog
    ConvertAttrs --> ExportLog
    
    ExportLog --> LogfireTracer
    LogfireTracer --> ExportLogImpl
    
    ExportLogImpl --> BuildLogRecord
    BuildLogRecord --> OTelLogger
    OTelLogger --> LogProcessor
    LogProcessor --> Exporter
```

### Enabled Check

Before processing any log arguments, the macro first checks if logging is enabled for the given level and module path:

```rust
if enabled(level, module_path!()) {
    // ... process and emit log
}
```

This check prevents expensive operations (formatting, attribute conversion) when the log would be filtered out anyway.

### Log Record Construction

The `export_log` function receives:
- **name**: The format string (used as the log name)
- **parent_span**: Current tracing span for context
- **message**: Formatted message string
- **level**: Tracing level (converted to severity)
- **schema**: Generated JSON schema
- **file**, **line**, **module_path**: Source location metadata
- **args**: Iterator of `LogfireValue` attributes

Sources: [src/macros/impl_.rs:211-249](), [src/macros/impl_.rs:327-361]()

---

## Testing

### InMemory Log Exporter

Tests use the `InMemoryLogExporter` from OpenTelemetry SDK to capture emitted logs:

```rust
let log_exporter = InMemoryLogExporter::default();
let logfire = logfire::configure()
    .local()
    .send_to_logfire(false)
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(SimpleLogProcessor::new(log_exporter.clone())),
    )
    .finish()
    .unwrap();
```

### Test Utilities

The `test_utils` module provides helper functions:
- `find_log(&logs, message)`: Find a log by message content
- `find_log_attr(log, key)`: Extract an attribute value by key

### Type Conversion Tests

Extensive tests verify correct conversion of all Rust primitive types, including overflow scenarios for large integers.

Sources: [tests/test_log_attributes.rs:12-72](), [src/macros/mod.rs:439-747]()

---

# Page: Metrics

# Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/config.rs](src/config.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)

</details>



This page documents metrics collection in logfire-rust. Metrics provide numerical measurements of application behavior over time, such as request counts, response times, and resource utilization. This is one of the three pillars of observability supported by logfire-rust, alongside traces ([3.1](#3.1)) and logs ([3.2](#3.2)).

For information about exporting metrics to destinations, see [OTLP Exporters](#6.1). For information about testing with metrics, see [Testing with Logfire](#7.2).

## Overview

Metrics in logfire-rust are built on OpenTelemetry's metrics SDK. The SDK creates a `MeterProvider` that applications use to create metric instruments. These instruments record measurements, which are collected by metric readers and exported to configured destinations.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Application Code"
        App["Application"]
        Counter["Counter.add()"]
        Histogram["Histogram.record()"]
    end
    
    subgraph "Meter Provider"
        Meter["Meter<br/>(from meter_provider())"]
        Instruments["Metric Instruments<br/>u64_counter, f64_histogram, etc."]
    end
    
    subgraph "Collection Layer"
        Pipeline["Metrics Pipeline"]
        PeriodicReader["PeriodicReader<br/>(async collection)"]
        CustomReaders["Additional Readers<br/>(via MetricsOptions)"]
    end
    
    subgraph "Export Layer"
        OTLPExporter["OTLP Metric Exporter<br/>(HTTP/gRPC)"]
        CustomExport["Custom Exporters"]
    end
    
    subgraph "Destinations"
        LogfireBackend["Logfire Platform"]
        CustomDest["Custom Backends"]
    end
    
    App --> Meter
    Meter --> Instruments
    Instruments --> Counter
    Instruments --> Histogram
    
    Counter --> Pipeline
    Histogram --> Pipeline
    
    Pipeline --> PeriodicReader
    Pipeline --> CustomReaders
    
    PeriodicReader --> OTLPExporter
    CustomReaders --> CustomExport
    
    OTLPExporter --> LogfireBackend
    CustomExport --> CustomDest
```

Sources: [Cargo.toml:26-35](), [src/config.rs:485-502](), [tests/test_basic_exports.rs:1576-1787]()

## Configuration

Metrics are configured via the `MetricsOptions` type and the `with_metrics()` configuration method.

**Enabling Metrics**

By default, metrics are enabled and exported to the Logfire platform if `send_to_logfire` is true. To configure metrics:

```rust
use logfire::config::MetricsOptions;

logfire::configure()
    .with_metrics(Some(MetricsOptions::default()))
    .finish()
    .unwrap();
```

**Disabling Metrics**

To disable metrics collection entirely:

```rust
logfire::configure()
    .with_metrics(None)
    .finish()
    .unwrap();
```

Sources: [src/config.rs:184-190]()

### Additional Metric Readers

The `MetricsOptions` type supports adding custom metric readers alongside the default reader that exports to Logfire. This is useful for sending metrics to multiple destinations or for testing.

```rust
use opentelemetry_sdk::metrics::ManualReader;
use logfire::config::MetricsOptions;

let custom_reader = ManualReader::builder().build();

logfire::configure()
    .with_metrics(Some(
        MetricsOptions::default()
            .with_additional_reader(custom_reader)
    ))
    .finish()
    .unwrap();
```

The `with_additional_reader()` method accepts any type implementing `opentelemetry_sdk::metrics::reader::MetricReader`.

Sources: [src/config.rs:488-502](), [tests/test_basic_exports.rs:1580-1593]()

## Metric Types

OpenTelemetry defines several metric instrument types. Each type serves a specific purpose for measuring different aspects of application behavior.

| Instrument Type | Description | Use Case | Example |
|----------------|-------------|----------|---------|
| Counter | Monotonically increasing value | Request counts, bytes sent | `u64_counter`, `f64_counter` |
| UpDownCounter | Value that can increase or decrease | Active connections, queue size | `i64_up_down_counter`, `f64_up_down_counter` |
| Histogram | Distribution of values | Request latency, response sizes | `u64_histogram`, `f64_histogram` |
| Gauge | Point-in-time measurement | CPU usage, memory consumption | `u64_gauge`, `f64_gauge` |
| Exponential Histogram | More efficient histogram with exponential buckets | Latency distributions | Created via SDK utilities |

### Counters

Counters represent monotonically increasing values. They are useful for tracking cumulative metrics like total requests or total bytes processed.

Example from test suite:

```rust
let counter = meter_provider
    .meter("logfire")
    .u64_counter("basic_counter")
    .build();

counter.add(1, &[]);
counter.add(2, &[]);
```

Sources: [tests/test_basic_exports.rs:1601-1611]()

### Exponential Histograms

The SDK provides utilities for creating exponential histograms, which use exponential bucket boundaries for more efficient representation of distributions. This feature was added in version 0.8.0.

Exponential histograms are particularly useful for measuring latency and other metrics where values span multiple orders of magnitude.

Sources: [CHANGELOG.md:32]()

## Creating and Using Metrics

**Metrics Creation Flow**

```mermaid
graph LR
    subgraph "Configuration"
        Config["logfire::configure()"]
        Finish["finish()"]
        Logfire["Logfire instance"]
    end
    
    subgraph "Obtaining Meter"
        MeterProvider["meter_provider()"]
        Meter["meter(name)"]
    end
    
    subgraph "Creating Instruments"
        Builder["u64_counter(name)<br/>f64_histogram(name)<br/>etc."]
        Instrument["Built Instrument"]
    end
    
    subgraph "Recording Data"
        Record["add() / record()"]
        Attributes["with attributes"]
    end
    
    Config --> Finish
    Finish --> Logfire
    Logfire --> MeterProvider
    MeterProvider --> Meter
    Meter --> Builder
    Builder --> Instrument
    Instrument --> Record
    Record --> Attributes
```

Sources: [tests/test_basic_exports.rs:1599-1611]()

### Step 1: Access the Meter Provider

After configuring logfire, access the `MeterProvider` through the `Logfire` instance:

```rust
use opentelemetry::metrics::MeterProvider;

let logfire = logfire::configure()
    .with_service_name("my-service")
    .finish()
    .unwrap();

let provider = logfire.meter_provider();
```

The `meter_provider()` method returns a reference to the OpenTelemetry `SdkMeterProvider`.

### Step 2: Create a Meter

From the meter provider, create a meter with an instrumentation scope name:

```rust
let meter = provider.meter("my-application");
```

The meter name typically identifies the component or library that is recording metrics.

### Step 3: Build Metric Instruments

Use the meter to create specific metric instruments:

```rust
let request_counter = meter
    .u64_counter("http_requests_total")
    .with_description("Total HTTP requests")
    .build();

let latency_histogram = meter
    .f64_histogram("http_request_duration_seconds")
    .with_description("HTTP request latency")
    .with_unit("s")
    .build();
```

### Step 4: Record Measurements

Record values with optional attributes:

```rust
use opentelemetry::KeyValue;

request_counter.add(1, &[
    KeyValue::new("method", "GET"),
    KeyValue::new("status", "200"),
]);

latency_histogram.record(0.042, &[
    KeyValue::new("endpoint", "/api/users"),
]);
```

Sources: [tests/test_basic_exports.rs:1599-1611]()

## Metric Collection Architecture

**Collection and Export Pipeline**

```mermaid
graph TB
    subgraph "Instruments"
        Counter["Counter"]
        Histogram["Histogram"]
        Gauge["Gauge"]
    end
    
    subgraph "Pipeline"
        Views["Views<br/>(aggregation rules)"]
        Aggregation["Aggregation"]
        Temporality["Temporality<br/>(Delta/Cumulative)"]
    end
    
    subgraph "Readers"
        PeriodicReader["PeriodicReader<br/>(default, periodic export)"]
        ManualReader["ManualReader<br/>(testing, manual trigger)"]
        CustomReader["Custom Readers<br/>(additional_readers)"]
    end
    
    subgraph "Exporters"
        OTLPExporter["OTLPMetricExporter"]
        InMemoryExporter["InMemoryMetricExporter<br/>(testing)"]
    end
    
    Counter --> Views
    Histogram --> Views
    Gauge --> Views
    
    Views --> Aggregation
    Aggregation --> Temporality
    
    Temporality --> PeriodicReader
    Temporality --> ManualReader
    Temporality --> CustomReader
    
    PeriodicReader --> OTLPExporter
    ManualReader --> InMemoryExporter
    CustomReader --> OTLPExporter
```

Sources: [Cargo.toml:28-35](), [src/config.rs:563-606](), [tests/test_basic_exports.rs:1522-1574]()

### Metric Readers

Metric readers are responsible for collecting and exporting metrics data. The SDK uses two main types:

**PeriodicReader** (default): Automatically collects and exports metrics at regular intervals using an async runtime. This is configured automatically when metrics are enabled.

**ManualReader**: Allows programmatic triggering of metric collection. Useful for testing or custom export scenarios.

The `BoxedMetricReader` wrapper type implements dynamic dispatch for metric readers, allowing multiple readers to be configured simultaneously.

Sources: [src/config.rs:563-606]()

### Temporality

Metric temporality defines how measurements are reported:

- **Delta**: Reports only the change since the last export (e.g., "5 new requests")
- **Cumulative**: Reports the total accumulated value (e.g., "100 total requests")

Different metric readers can use different temporality settings. The test suite demonstrates using delta temporality:

```rust
ManualReader::builder()
    .with_temporality(opentelemetry_sdk::metrics::Temporality::Delta)
    .build()
```

Sources: [tests/test_basic_exports.rs:1581-1583](), [src/config.rs:600-605]()

### Background Runtime

The default `PeriodicReader` uses Tokio's async runtime for periodic collection and export. This is configured via the SDK's feature flags:

- `experimental_metrics_periodicreader_with_async_runtime`
- `rt-tokio`

The async runtime is spawned during configuration and runs in the background until shutdown.

Sources: [Cargo.toml:31-32]()

## Integration with Tracing Metrics

Logfire supports capturing tracing events as metrics via OpenTelemetry's `MetricsLayer`. This feature was added in version 0.7.0 and is enabled via the `AdvancedOptions`:

```rust
use logfire::config::AdvancedOptions;

logfire::configure()
    .with_advanced_options(
        AdvancedOptions::default()
            .with_tracing_metrics(true)
    )
    .finish()
    .unwrap();
```

When enabled, tracing spans and events can be automatically converted to metric measurements. Refer to the [`tracing-opentelemetry` MetricsLayer documentation](https://docs.rs/tracing-opentelemetry/latest/tracing_opentelemetry/struct.MetricsLayer.html) for details on how to annotate spans for metric collection.

Sources: [src/config.rs:442-447](), [CHANGELOG.md:45]()

## Testing with Metrics

For testing scenarios, use `InMemoryMetricExporter` and `ManualReader` to capture and verify metrics without network calls:

```rust
use opentelemetry_sdk::metrics::{
    InMemoryMetricExporterBuilder, ManualReader
};

let exporter = InMemoryMetricExporterBuilder::new().build();
let reader = ManualReader::builder().build();

let logfire = logfire::configure()
    .send_to_logfire(false)
    .with_metrics(Some(
        MetricsOptions::default()
            .with_additional_reader(reader.clone())
    ))
    .finish()
    .unwrap();

// Record metrics...

// Manually trigger collection
let mut metrics = ResourceMetrics::default();
reader.collect(&mut metrics).unwrap();

// Verify metrics
let finished_metrics = exporter.get_finished_metrics().unwrap();
```

The test suite demonstrates this pattern with `SharedManualReader` wrapper for easier testing.

Sources: [tests/test_basic_exports.rs:1522-1574](), [tests/test_basic_exports.rs:1576-1787]()

## Resource Attributes

Metrics include resource attributes configured via the SDK, such as:

- `service.name` (from `with_service_name()`)
- `service.version` (from `with_service_version()`)
- `deployment.environment.name` (from `with_environment()`)
- `telemetry.sdk.language` (automatically set to "rust")
- `telemetry.sdk.name` (automatically set to "opentelemetry")
- `telemetry.sdk.version`

These attributes are attached to all exported metrics and help identify the source of the telemetry data.

Sources: [tests/test_basic_exports.rs:1622-1683](), [src/config.rs:120-138]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [src/lib.rs](src/lib.rs)
- [src/macros/mod.rs](src/macros/mod.rs)

</details>



This document provides comprehensive reference documentation for all public APIs, types, and macros exposed by the `logfire` crate. It covers the configuration system, instrumentation interfaces, lifecycle management, and error types.

For detailed information about specific API categories:
- **Instrumentation macros** (`span!`, `info!`, etc.) - see [#4.1](#4.1)
- **Configuration system** (`LogfireConfigBuilder`, options types) - see [#4.2](#4.2)
- **Lifecycle management** (`Logfire`, `ShutdownGuard`, shutdown) - see [#4.3](#4.3)

For usage patterns and examples beyond the reference material, see [Basic Usage](#2.2).

## API Overview

The logfire-rust SDK exposes its functionality through several layers of API surface:

```mermaid
graph TB
    subgraph "Entry Point"
        configure["logfire::configure()"]
    end
    
    subgraph "Configuration Types"
        LogfireConfigBuilder["LogfireConfigBuilder"]
        ConsoleOptions["ConsoleOptions"]
        AdvancedOptions["AdvancedOptions"]
        MetricsOptions["MetricsOptions"]
        SendToLogfire["SendToLogfire enum"]
    end
    
    subgraph "Instance Types"
        Logfire["Logfire"]
        ShutdownGuard["ShutdownGuard"]
    end
    
    subgraph "Instrumentation Macros"
        span_macro["span!"]
        log_macro["log!"]
        info_macro["info!"]
        debug_macro["debug!"]
        warn_macro["warn!"]
        error_macro["error!"]
        trace_macro["trace!"]
    end
    
    subgraph "Metrics Functions"
        u64_counter["u64_counter()"]
        f64_counter["f64_counter()"]
        i64_up_down_counter["i64_up_down_counter()"]
        f64_up_down_counter["f64_up_down_counter()"]
        u64_histogram["u64_histogram()"]
        f64_histogram["f64_histogram()"]
        i64_histogram["i64_histogram()"]
    end
    
    subgraph "Bridge Types"
        LogfireTracingLayer["LogfireTracingLayer"]
        set_local_logfire["set_local_logfire()"]
    end
    
    subgraph "Error Types"
        ConfigureError["ConfigureError"]
        ShutdownError["ShutdownError"]
    end
    
    configure --> LogfireConfigBuilder
    LogfireConfigBuilder --> ConsoleOptions
    LogfireConfigBuilder --> AdvancedOptions
    LogfireConfigBuilder --> MetricsOptions
    LogfireConfigBuilder --> SendToLogfire
    LogfireConfigBuilder --> Logfire
    Logfire --> ShutdownGuard
    Logfire --> LogfireTracingLayer
    
    span_macro -.-> LogfireTracingLayer
    log_macro -.-> LogfireTracingLayer
    info_macro -.-> log_macro
    debug_macro -.-> log_macro
    warn_macro -.-> log_macro
    error_macro -.-> log_macro
    trace_macro -.-> log_macro
    
    u64_counter -.-> Logfire
    f64_counter -.-> Logfire
    i64_up_down_counter -.-> Logfire
    f64_up_down_counter -.-> Logfire
    u64_histogram -.-> Logfire
    f64_histogram -.-> Logfire
    i64_histogram -.-> Logfire
    
    configure --> ConfigureError
    Logfire --> ShutdownError
```

**Diagram: Complete Public API Surface**

Sources: [src/lib.rs:1-211](), [src/config.rs:1-783](), [src/macros/mod.rs:1-270]()

## Configuration Entry Point

### `logfire::configure()`

The primary entry point for initializing the SDK. Returns a `LogfireConfigBuilder` for configuration.

| Function | Return Type | Description |
|----------|-------------|-------------|
| `configure()` | `LogfireConfigBuilder` | Creates a new configuration builder with default settings |

```mermaid
graph LR
    app["Application Code"] --> configure["logfire::configure()"]
    configure --> builder["LogfireConfigBuilder"]
    builder --> methods["Configuration Methods"]
    methods --> finish[".finish()"]
    finish --> result["Result<Logfire, ConfigureError>"]
    result --> logfire["Logfire Instance"]
    result --> error["ConfigureError"]
```

**Diagram: Configuration Entry Point Flow**

Sources: [src/lib.rs:181-205](), [src/config.rs:25-76]()

## Core Types Reference

### Configuration Types

| Type | Purpose | File Location |
|------|---------|---------------|
| `LogfireConfigBuilder` | Builder pattern for SDK configuration | [src/config.rs:27-55]() |
| `SendToLogfire` | Enum controlling whether to send telemetry to Logfire platform | [src/config.rs:204-250]() |
| `ConsoleOptions` | Controls console output formatting and behavior | [src/config.rs:253-333]() |
| `ConsoleColors` | Enum for console color configuration | [src/config.rs:336-345]() |
| `SpanStyle` | Enum for console span rendering style | [src/config.rs:348-357]() |
| `Target` | Enum specifying console output target (stdout/stderr/pipe) | [src/config.rs:360-387]() |
| `AdvancedOptions` | Fine-grained control over SDK internals | [src/config.rs:390-448]() |
| `MetricsOptions` | Configuration for metrics collection | [src/config.rs:488-502]() |

### Instance Types

| Type | Purpose | File Location |
|------|---------|---------------|
| `Logfire` | Main SDK instance managing telemetry providers | [src/logfire.rs]() |
| `ShutdownGuard` | RAII guard for automatic shutdown | [src/logfire.rs]() |
| `LocalLogfireGuard` | Guard for local-only configuration | [src/logfire.rs]() |

### Bridge Types

| Type | Purpose | File Location |
|------|---------|---------------|
| `LogfireTracingLayer` | Bridge layer for `tracing` crate integration | [src/bridges/tracing.rs]() |

### Error Types

| Type | Variants | File Location |
|------|----------|---------------|
| `ConfigureError` | `TokenRequired`, `AlreadyConfigured`, `Logging`, `Trace`, `ExporterBuildError`, `TracingAlreadySetup`, `RustLogInvalid`, `LogfireFeatureRequired`, `InvalidConfigurationValue`, `CredentialFileError`, `Other` | [src/lib.rs:106-170]() |
| `ShutdownError` | `OtelError` | [src/lib.rs:172-179]() |

Sources: [src/lib.rs:82-179](), [src/config.rs:25-646]()

## Type Relationships

```mermaid
classDiagram
    class LogfireConfigBuilder {
        +local: bool
        +send_to_logfire: Option~SendToLogfire~
        +token: Option~String~
        +service_name: Option~String~
        +console_options: Option~ConsoleOptions~
        +advanced: Option~AdvancedOptions~
        +metrics: Option~MetricsOptions~
        +finish() Result~Logfire ConfigureError~
    }
    
    class SendToLogfire {
        <<enumeration>>
        Yes
        No
        IfTokenPresent
    }
    
    class ConsoleOptions {
        +colors: ConsoleColors
        +target: Target
        +with_target() Self
        +with_colors() Self
        +with_include_timestamps() Self
        +with_min_log_level() Self
    }
    
    class ConsoleColors {
        <<enumeration>>
        Auto
        Always
        Never
    }
    
    class Target {
        <<enumeration>>
        Stdout
        Stderr
        Pipe
    }
    
    class AdvancedOptions {
        +base_url: Option~String~
        +id_generator: Option~BoxedIdGenerator~
        +resources: Vec~Resource~
        +log_record_processors: Vec~BoxedLogProcessor~
        +with_base_url() Self
        +with_id_generator() Self
        +with_resource() Self
        +with_log_processor() Self
    }
    
    class MetricsOptions {
        +additional_readers: Vec~BoxedMetricReader~
        +with_additional_reader() Self
    }
    
    class Logfire {
        +shutdown() Result~ShutdownError~
        +force_flush() Result~ShutdownError~
        +shutdown_guard() ShutdownGuard
    }
    
    class ShutdownGuard {
        +shutdown() Result~ShutdownError~
    }
    
    class ConfigureError {
        <<enumeration>>
        TokenRequired
        AlreadyConfigured
        Logging
        Trace
        ExporterBuildError
        TracingAlreadySetup
        RustLogInvalid
        LogfireFeatureRequired
        InvalidConfigurationValue
        CredentialFileError
        Other
    }
    
    class ShutdownError {
        <<enumeration>>
        OtelError
    }
    
    LogfireConfigBuilder --> SendToLogfire
    LogfireConfigBuilder --> ConsoleOptions
    LogfireConfigBuilder --> AdvancedOptions
    LogfireConfigBuilder --> MetricsOptions
    LogfireConfigBuilder --> Logfire : creates
    LogfireConfigBuilder --> ConfigureError : may return
    ConsoleOptions --> ConsoleColors
    ConsoleOptions --> Target
    Logfire --> ShutdownGuard : creates
    Logfire --> ShutdownError : may return
    ShutdownGuard --> ShutdownError : may return
```

**Diagram: Type Relationships in Configuration and Lifecycle**

Sources: [src/config.rs:27-646](), [src/lib.rs:102-179]()

## Macro Reference Summary

The SDK provides declarative macros for instrumentation. All macros accept similar syntax patterns with format strings and structured attributes.

| Macro | Level | Purpose | Detail Page |
|-------|-------|---------|-------------|
| `span!` | Configurable (default: INFO) | Create a new tracing span | [#4.1](#4.1) |
| `log!` | Explicit argument | Emit a log at specified level | [#4.1](#4.1) |
| `info!` | INFO | Emit INFO-level log | [#4.1](#4.1) |
| `debug!` | DEBUG | Emit DEBUG-level log | [#4.1](#4.1) |
| `warn!` | WARN | Emit WARN-level log | [#4.1](#4.1) |
| `error!` | ERROR | Emit ERROR-level log | [#4.1](#4.1) |
| `trace!` | TRACE | Emit TRACE-level log | [#4.1](#4.1) |

### Common Macro Syntax Pattern

All instrumentation macros share a common syntax structure:

```
macro_name!(
    parent: <span>,        // optional
    level: <level>,        // optional (span! and log! only)
    "format {string}",     // required format string
    attribute = value,     // optional structured data
    dotted.name = value,   // optional namespaced attributes
    identifier,            // optional shorthand for identifier
    struct.field,          // optional shorthand for struct fields
)
```

Sources: [src/macros/mod.rs:1-270]()

## Metrics API Summary

The SDK exposes functions for creating metric instruments following OpenTelemetry conventions.

| Function | Return Type | Description | Instrument Kind |
|----------|-------------|-------------|-----------------|
| `u64_counter()` | `Counter<u64>` | Monotonic unsigned 64-bit counter | Counter |
| `f64_counter()` | `Counter<f64>` | Monotonic 64-bit float counter | Counter |
| `i64_up_down_counter()` | `UpDownCounter<i64>` | Signed 64-bit counter (can decrease) | UpDownCounter |
| `f64_up_down_counter()` | `UpDownCounter<f64>` | Float counter (can decrease) | UpDownCounter |
| `u64_histogram()` | `Histogram<u64>` | Unsigned 64-bit histogram | Histogram |
| `f64_histogram()` | `Histogram<f64>` | Float histogram | Histogram |
| `i64_histogram()` | `Histogram<i64>` | Signed 64-bit histogram | Histogram |

All metric functions take a name parameter and return the corresponding OpenTelemetry instrument.

Sources: [src/metrics.rs]()

## Environment Variables

The SDK reads configuration from environment variables following OpenTelemetry conventions.

| Variable | Type | Purpose | Default | Resolver Location |
|----------|------|---------|---------|-------------------|
| `LOGFIRE_TOKEN` | String | Authentication token for Logfire platform | None (required if sending to Logfire) | Token resolution in config |
| `LOGFIRE_SEND_TO_LOGFIRE` | `SendToLogfire` | Whether to send telemetry to platform | `Yes` | [src/config.rs:742-743]() |
| `LOGFIRE_SERVICE_NAME` | String | OpenTelemetry service name | None | [src/config.rs:745-746]() |
| `OTEL_SERVICE_NAME` | String | Alternative service name (OpenTelemetry standard) | None | [src/config.rs:745-746]() |
| `LOGFIRE_SERVICE_VERSION` | String | Service version | None | [src/config.rs:748-749]() |
| `OTEL_SERVICE_VERSION` | String | Alternative service version | None | [src/config.rs:748-749]() |
| `LOGFIRE_ENVIRONMENT` | String | Deployment environment | None | [src/config.rs:751-752]() |
| `RUST_LOG` | String | Log level filter (env_logger format) | `TRACE` if sending to Logfire, `INFO` otherwise | tracing-subscriber EnvFilter |
| `LOGFIRE_CREDENTIALS_DIR` | PathBuf | Directory for credential files | `.logfire` | Config builder |

Sources: [src/config.rs:742-752](), [src/lib.rs:63-68]()

## Configuration Resolution

```mermaid
graph TB
    builder["LogfireConfigBuilder"]
    
    builder --> token_resolution["Token Resolution"]
    builder --> send_resolution["SendToLogfire Resolution"]
    builder --> service_resolution["Service Name Resolution"]
    builder --> version_resolution["Service Version Resolution"]
    builder --> env_resolution["Environment Resolution"]
    
    token_resolution --> token_explicit["Explicit: with_token()"]
    token_resolution --> token_env["LOGFIRE_TOKEN env var"]
    token_resolution --> token_file[".logfire/credentials.json"]
    token_resolution --> token_error["ConfigureError::TokenRequired"]
    
    send_resolution --> send_explicit["Explicit: send_to_logfire()"]
    send_resolution --> send_env["LOGFIRE_SEND_TO_LOGFIRE"]
    send_resolution --> send_default["Default: SendToLogfire::Yes"]
    
    service_resolution --> service_explicit["Explicit: with_service_name()"]
    service_resolution --> service_env1["LOGFIRE_SERVICE_NAME"]
    service_resolution --> service_env2["OTEL_SERVICE_NAME"]
    service_resolution --> service_default["Default: None"]
    
    version_resolution --> version_explicit["Explicit: with_service_version()"]
    version_resolution --> version_env1["LOGFIRE_SERVICE_VERSION"]
    version_resolution --> version_env2["OTEL_SERVICE_VERSION"]
    version_resolution --> version_default["Default: None"]
    
    env_resolution --> env_explicit["Explicit: with_environment()"]
    env_resolution --> env_env["LOGFIRE_ENVIRONMENT"]
    env_resolution --> env_default["Default: None"]
    
    token_explicit -.->|priority 1| token_final["Final Token Value"]
    token_env -.->|priority 2| token_final
    token_file -.->|priority 3| token_final
    token_error -.->|if SendToLogfire::Yes| token_final
    
    send_explicit -.->|priority 1| send_final["Final SendToLogfire"]
    send_env -.->|priority 2| send_final
    send_default -.->|priority 3| send_final
    
    service_explicit -.->|priority 1| service_final["Final Service Name"]
    service_env1 -.->|priority 2| service_final
    service_env2 -.->|priority 3| service_final
    service_default -.->|priority 4| service_final
    
    version_explicit -.->|priority 1| version_final["Final Service Version"]
    version_env1 -.->|priority 2| version_final
    version_env2 -.->|priority 3| version_final
    version_default -.->|priority 4| version_final
    
    env_explicit -.->|priority 1| env_final["Final Environment"]
    env_env -.->|priority 2| env_final
    env_default -.->|priority 3| env_final
```

**Diagram: Configuration Value Resolution Priority**

The SDK resolves configuration values using a priority system: explicit builder methods override environment variables, which override defaults.

Sources: [src/config.rs:662-733]()

## Feature Flags

The SDK uses Cargo feature flags to control optional functionality and export formats.

| Feature | Default | Purpose |
|---------|---------|---------|
| `export-grpc` | No | Enable OTLP export via gRPC (requires tonic) |
| `export-http-protobuf` | Yes | Enable OTLP export via HTTP with protobuf encoding |
| `export-http-json` | No | Enable OTLP export via HTTP with JSON encoding |

When no export features are enabled, the SDK can only export to console and custom processors.

Sources: [Cargo.toml]()

## Error Handling Patterns

All configuration and lifecycle operations return `Result` types for error handling.

```mermaid
graph LR
    configure["configure()"] --> builder["LogfireConfigBuilder"]
    builder --> finish[".finish()"]
    finish --> result["Result<Logfire, ConfigureError>"]
    
    result --> success["Ok(Logfire)"]
    result --> failure["Err(ConfigureError)"]
    
    success --> shutdown["shutdown()"]
    success --> force_flush["force_flush()"]
    success --> shutdown_guard["shutdown_guard()"]
    
    shutdown --> shutdown_result["Result<(), ShutdownError>"]
    force_flush --> flush_result["Result<(), ShutdownError>"]
    shutdown_guard --> guard["ShutdownGuard"]
    guard --> guard_drop["Drop / shutdown()"]
    guard_drop --> guard_result["Result<(), ShutdownError>"]
```

**Diagram: Error Handling Flow**

Sources: [src/lib.rs:106-179]()

## Thread Safety and Global State

The SDK manages global OpenTelemetry state and provides both global and local configuration modes.

| API | Global State | Thread Safety | Use Case |
|-----|--------------|---------------|----------|
| `configure().finish()` | Sets global tracing subscriber, log logger, meter provider | Thread-safe initialization (once) | Production applications |
| `configure().local().finish()` | No global state modification | Thread-safe, isolated | Testing, libraries |
| `set_local_logfire()` | Thread-local storage | Thread-safe | Manual control in special cases |

Sources: [src/lib.rs:77-85](), [src/config.rs:78-85]()

---

# Page: Instrumentation Macros

# Instrumentation Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macros/impl_.rs](src/macros/impl_.rs)
- [src/macros/mod.rs](src/macros/mod.rs)

</details>



This page documents the instrumentation macros provided by logfire-rust: `span!`, `log!`, and the level-specific logging macros (`error!`, `warn!`, `info!`, `debug!`, `trace!`). These macros provide the primary API for emitting telemetry data from application code.

For information about how these macros integrate with the `tracing` crate ecosystem, see [Tracing Crate Integration](#5.1). For details on how logs are processed and exported, see [Logging](#3.2).

## Macro Overview

logfire-rust provides two primary macros and five convenience variants:

| Macro | Purpose | Level |
|-------|---------|-------|
| `span!` | Create a tracing span | INFO (default) |
| `log!` | Emit a log record | Specified |
| `error!` | Emit an ERROR-level log | ERROR |
| `warn!` | Emit a WARN-level log | WARN |
| `info!` | Emit an INFO-level log | INFO |
| `debug!` | Emit a DEBUG-level log | DEBUG |
| `trace!` | Emit a TRACE-level log | TRACE |

All macros share a similar syntax and automatically add metadata for proper display in the Pydantic Logfire UI.

**Sources:** [src/macros/mod.rs:1-270]()

## Macro Architecture

```mermaid
graph TB
    subgraph "Public API Macros"
        span["span!<br/>macro_rules"]
        log["log!<br/>macro_rules"]
        error["error!<br/>macro_rules"]
        warn["warn!<br/>macro_rules"]
        info["info!<br/>macro_rules"]
        debug["debug!<br/>macro_rules"]
        trace["trace!<br/>macro_rules"]
    end
    
    subgraph "Internal Implementation"
        tracing_span["__tracing_span<br/>internal macro"]
        log_impl["__log<br/>internal macro"]
        bind_args["__bind_single_ident_args<br/>argument binding"]
        evaluate_arg["__evaluate_arg<br/>argument evaluation"]
        json_schema["__json_schema<br/>schema generation"]
    end
    
    subgraph "Helper Types"
        logfire_value["LogfireValue<br/>struct"]
        logfire_converter["LogfireConverter<T><br/>type converter"]
        convert_value["ConvertValue<T><br/>base converter"]
    end
    
    subgraph "Backend Integration"
        tracing_span_impl["tracing::span!<br/>tracing crate"]
        export_log_fn["export_log()<br/>function"]
        logfire_tracer["LogfireTracer"]
    end
    
    span --> tracing_span
    log --> log_impl
    error --> log
    warn --> log
    info --> log
    debug --> log
    trace --> log
    
    tracing_span --> bind_args
    tracing_span --> evaluate_arg
    tracing_span --> json_schema
    tracing_span --> tracing_span_impl
    
    log_impl --> bind_args
    log_impl --> evaluate_arg
    log_impl --> json_schema
    log_impl --> export_log_fn
    
    log_impl --> logfire_value
    logfire_value --> logfire_converter
    logfire_converter --> convert_value
    
    export_log_fn --> logfire_tracer
```

**Title:** Macro Layer Architecture

This diagram shows how the public macros expand through internal implementation macros and helper types before reaching the backend integration layer. The level-specific macros (`error!`, `warn!`, etc.) are thin wrappers around `log!` that provide convenient defaults.

**Sources:** [src/macros/mod.rs:88-166](), [src/macros/impl_.rs:1-370]()

## span! Macro

The `span!` macro creates a new [`tracing::Span`](https://docs.rs/tracing/latest/tracing/struct.Span.html) with additional metadata for Logfire display.

### Syntax

```rust
span!(
    parent: <span>,      // optional: parent span (tracing::Span)
    level: <level>,      // optional: tracing::Level (default: INFO)
    "<format string>",   // required: format string
    attr = value,        // optional: attributes
    // ... more attributes
)
```

### Arguments

| Component | Description | Required |
|-----------|-------------|----------|
| `parent:` | Parent span (type: `tracing::Span`) | No |
| `level:` | Span level (type: `tracing::Level`) | No (default: INFO) |
| Format string | Message template with named placeholders | Yes |
| Attributes | Key-value pairs captured as span attributes | No |

### Attribute Syntax

Attributes can be specified in three forms:

1. **Simple name with value**: `attr = value`
2. **Dotted name with value**: `dotted.name = value` (OpenTelemetry convention)
3. **Identifier shorthand**: `foo` (captures variable `foo` as attribute)
4. **Struct field shorthand**: `user.email` (captures `user.email` as attribute)

**Note:** Dotted names are stored as attributes but cannot be used in the format string since Rust format syntax doesn't support dots in identifiers.

### Examples

```rust
// Basic span
let root = logfire::span!("Processing request");

// Span with attributes
let span = logfire::span!("User action", user_id = 42, action = "login");

// Span with parent and level
let child = logfire::span!(
    parent: &root,
    level: tracing::Level::DEBUG,
    "Database query",
    query = "SELECT * FROM users"
);

// Using format string with captured variable
let x = 42;
let span = logfire::span!("Value is {x}, result is {y}", y = 100);

// Dotted attribute names (OpenTelemetry convention)
let span = logfire::span!("HTTP request", http.method = "GET", http.status_code = 200);

// Identifier shorthand
let user_id = "abc123";
let span = logfire::span!("User: {user_id}", user_id);
```

**Sources:** [src/macros/mod.rs:5-101](), [src/macros/impl_.rs:22-48]()

## log! Macro and Level-Specific Variants

The `log!` macro emits a log record at a specified level. The level-specific macros (`error!`, `warn!`, `info!`, `debug!`, `trace!`) are convenience wrappers that preset the level.

### Syntax

```rust
// Generic log! macro
log!(
    parent: <span>,      // optional: parent span
    <level>,             // required: tracing::Level
    "<format string>",   // required: format string
    attr = value,        // optional: attributes
)

// Level-specific macros (error!, warn!, info!, debug!, trace!)
info!(
    parent: <span>,      // optional: parent span
    "<format string>",   // required: format string
    attr = value,        // optional: attributes
)
```

### Level Mapping

The macros map to these `tracing::Level` values:

| Macro | tracing::Level |
|-------|----------------|
| `error!` | `Level::ERROR` |
| `warn!` | `Level::WARN` |
| `info!` | `Level::INFO` |
| `debug!` | `Level::DEBUG` |
| `trace!` | `Level::TRACE` |

### Examples

```rust
// Using log! with explicit level
logfire::log!(tracing::Level::INFO, "Processing started");

// Using level-specific macros
logfire::error!("Database connection failed", error = "timeout");
logfire::warn!("Retry attempt", attempt = 3);
logfire::info!("Request completed", duration_ms = 42);
logfire::debug!("Cache state", size = 100);
logfire::trace!("Function entry", args = "test");

// With parent span
let span = logfire::span!("Request");
logfire::info!(parent: &span, "Step completed", step = 1);

// Format string with attributes
let user_id = 123;
logfire::info!("User {user_id} logged in", session_id = "abc");
```

**Sources:** [src/macros/mod.rs:103-270](), [src/macros/impl_.rs:327-361]()

## Format String Processing

```mermaid
graph LR
    subgraph "Macro Invocation"
        user_code["User Code:<br/>info!(\"x={x}, y={y}\", x, y=10)"]
    end
    
    subgraph "Argument Binding"
        bind["__bind_single_ident_args<br/>Binds: let x = x;<br/>(prevents double eval)"]
    end
    
    subgraph "Format Expansion"
        format_msg["std::format!(...)<br/>Creates message string"]
        format_args["format_args!(...)<br/>Creates logfire.msg attribute"]
    end
    
    subgraph "Attribute Processing"
        evaluate["__evaluate_arg<br/>x -> x (already bound)<br/>y=10 -> 10"]
        convert["LogfireConverter<br/>Type conversion"]
        value_creation["LogfireValue::new()"]
    end
    
    subgraph "Schema Generation"
        schema["__json_schema!<br/>Generates JSON schema<br/>for attributes"]
    end
    
    user_code --> bind
    bind --> format_msg
    bind --> format_args
    bind --> evaluate
    evaluate --> convert
    convert --> value_creation
    user_code --> schema
    
    format_msg --> export["export_log()"]
    format_args --> export
    value_creation --> export
    schema --> export
```

**Title:** Format String and Attribute Processing Pipeline

The format string supports named arguments only. Arguments can either be:
1. **Explicitly passed** as attributes: `info!("Message {x}", x = 42)`
2. **Captured from scope**: `let x = 42; info!("Message {x}")` (not stored as attribute)
3. **Passed without format reference**: `info!("Message", x = 42)` (stored as attribute only)

Single-identifier arguments are bound early to prevent multiple evaluation of expressions.

**Sources:** [src/macros/impl_.rs:280-325]()

## Type Conversion System

The macros convert Rust types to OpenTelemetry `Value` types through a sophisticated conversion system.

### Conversion Architecture

```mermaid
graph TB
    subgraph "User Types"
        primitives["Primitives:<br/>u8, i32, f32, bool, char"]
        large_ints["Large Integers:<br/>u64, u128, i128, usize, isize"]
        strings["Strings:<br/>&str, String, &String"]
        options["Option<T>:<br/>Any Optional Type"]
    end
    
    subgraph "Converter Layer"
        converter["converter(&value)<br/>Creates LogfireConverter<T>"]
        type_inference["handle_type_inference()<br/>Resolves ambiguous literals"]
        unpack_option["unpack_option()<br/>Handles Option types"]
    end
    
    subgraph "Conversion Methods"
        convert_small["convert_value()<br/>for u8, u16, u32, i8, i16, i32<br/>Uses i64::from()"]
        convert_large["convert_value()<br/>for u64, u128, i128, usize, isize<br/>Uses i64::try_from() + fallback"]
        convert_float["convert_value()<br/>for f32<br/>Uses f64::from()"]
        convert_char["convert_value()<br/>for char<br/>Uses to_string()"]
        convert_generic["convert_value()<br/>for T: Into<Value><br/>Uses Into trait"]
    end
    
    subgraph "OpenTelemetry Types"
        value_int["Value::Int(i64)"]
        value_double["Value::Double(f64)"]
        value_string["Value::String(String)"]
        value_bool["Value::Boolean(bool)"]
    end
    
    primitives --> converter
    large_ints --> converter
    strings --> converter
    options --> converter
    
    converter --> type_inference
    type_inference --> unpack_option
    
    unpack_option --> convert_small
    unpack_option --> convert_large
    unpack_option --> convert_float
    unpack_option --> convert_char
    unpack_option --> convert_generic
    
    convert_small --> value_int
    convert_large --> value_int
    convert_large --> value_string
    convert_float --> value_double
    convert_char --> value_string
    convert_generic --> value_int
    convert_generic --> value_double
    convert_generic --> value_string
    convert_generic --> value_bool
```

**Title:** Type Conversion System Architecture

### Conversion Rules

| Rust Type | OpenTelemetry Type | Notes |
|-----------|-------------------|-------|
| `u8`, `u16`, `u32` | `Value::Int(i64)` | Direct conversion via `i64::from()` |
| `i8`, `i16`, `i32` | `Value::Int(i64)` | Direct conversion via `i64::from()` |
| `u64`, `u128`, `usize` | `Value::Int(i64)` or `Value::String` | Try `i64::try_from()`, fall back to string on overflow |
| `i64` | `Value::Int(i64)` | Direct |
| `i128`, `isize` | `Value::Int(i64)` or `Value::String` | Try `i64::try_from()`, fall back to string on overflow |
| `f32` | `Value::Double(f64)` | Convert via `f64::from()` |
| `f64` | `Value::Double(f64)` | Direct |
| `bool` | `Value::Boolean(bool)` | Direct |
| `char` | `Value::String` | Convert via `to_string()` |
| `&str`, `String` | `Value::String` | Direct |
| `Option<T>` | `Value` or `None` | Unpacks option, converts inner value if `Some`, skips attribute if `None` |

### Overflow Handling

Large integer types that cannot fit into `i64` are automatically converted to strings to preserve precision:

```rust
// Fits in i64: stored as Int(42)
logfire::info!("Small value", x = 42u64);

// Overflows i64: stored as String("10000000000000000001")
logfire::info!("Large value", x = 10_000_000_000_000_000_001u64);
```

**Sources:** [src/macros/impl_.rs:65-209](), [src/macros/mod.rs:439-748]()

## Type Inference Handling

The conversion system includes special handling for type inference with integer and float literals:

```rust
// Without type annotation, 42 defaults to i32
logfire::info!("Value: {x}", x = 42);

// With type annotation, explicit type is used
logfire::info!("Value: {x}", x = 42u64);
```

The `handle_type_inference()` method ensures that:
1. Literal integers like `42` are treated as `i32`
2. Literal floats like `3.14` are treated as `f32` (then converted to `f64`)
3. `Option<i32>` and `Option<f32>` literals are handled correctly

**Sources:** [src/macros/impl_.rs:90-106]()

## Option<T> Support

The system automatically handles `Option<T>` values through the `unpack_option()` method:

```rust
let maybe_value: Option<i32> = Some(42);
logfire::info!("Optional value", x = maybe_value);  // Stores as Int(42)

let no_value: Option<i32> = None;
logfire::info!("No value", x = no_value);  // Attribute is skipped
```

The `unpack_option()` method returns `Option<(T, LogfireConverter<T>)>`, allowing the conversion chain to short-circuit when the option is `None`.

**Sources:** [src/macros/impl_.rs:81-88](), [src/macros/impl_.rs:99-106](), [src/macros/impl_.rs:116-123]()

## JSON Schema Generation

The macros automatically generate a JSON schema for the attributes, stored in the `logfire.json_schema` attribute:

```mermaid
graph LR
    subgraph "Macro Arguments"
        args["info!(\"msg\", user.id, user.name, count=10)"]
    end
    
    subgraph "Schema Macro Expansion"
        json_schema["__json_schema!<br/>(user.id, user.name, count)"]
        schema_args["__schema_args!<br/>Recursive expansion"]
    end
    
    subgraph "Generated Schema"
        schema_json["{<br/>  \"type\": \"object\",<br/>  \"properties\": {<br/>    \"user.id\": {},<br/>    \"user.name\": {},<br/>    \"count\": {}<br/>  }<br/>}"]
    end
    
    args --> json_schema
    json_schema --> schema_args
    schema_args --> schema_json
    schema_json --> span_attr["Stored as<br/>logfire.json_schema<br/>attribute"]
```

**Title:** JSON Schema Generation Flow

The schema generation process:
1. Extracts attribute names from macro arguments
2. Recursively builds a comma-separated list via `__schema_args!`
3. Wraps the list in a JSON object structure
4. Stores the result as the `logfire.json_schema` attribute

Currently, all properties have an empty schema (`{}`), but this provides a foundation for future type information.

**Sources:** [src/macros/impl_.rs:251-278]()

## Implementation Details

### Macro Expansion Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Macro as "Public Macro"
    participant Impl as "Implementation Macro"
    participant Helpers as "Helper Macros"
    participant Backend as "Backend Functions"
    
    User->>Macro: span!("msg", x=1, y=2)
    Macro->>Impl: __tracing_span!
    
    Impl->>Helpers: __bind_single_ident_args!
    Note over Helpers: Binds single-ident<br/>args to prevent<br/>double evaluation
    
    Impl->>Helpers: __evaluate_arg! (for each arg)
    Note over Helpers: Returns bound value<br/>or evaluates expression
    
    Impl->>Helpers: __json_schema!
    Note over Helpers: Generates schema<br/>string literal
    
    Impl->>Backend: tracing::span!
    Backend->>Backend: Creates tracing::Span<br/>with logfire.msg and<br/>logfire.json_schema
    Backend-->>User: Return Span
    
    Note over User,Backend: For log! macros
    
    User->>Macro: info!("msg", x=1)
    Macro->>Impl: __log!
    
    Impl->>Helpers: __bind_single_ident_args!
    Impl->>Backend: enabled() check
    
    alt Enabled
        Impl->>Helpers: __evaluate_arg!
        Impl->>Helpers: __json_schema!
        Impl->>Backend: converter().handle_type_inference()
        Backend->>Backend: Create LogfireValue instances
        Impl->>Backend: export_log()
        Backend->>Backend: Write to LogfireTracer
    else Not Enabled
        Note over Impl: Skip processing
    end
```

**Title:** Macro Expansion and Execution Sequence

### Key Implementation Components

| Component | File | Purpose |
|-----------|------|---------|
| `span!` | [src/macros/mod.rs:88-101]() | Public span creation macro |
| `log!` | [src/macros/mod.rs:263-270]() | Public logging macro |
| `error!`, `warn!`, `info!`, `debug!`, `trace!` | [src/macros/mod.rs:106-166]() | Level-specific logging macros |
| `__tracing_span` | [src/macros/impl_.rs:22-48]() | Internal span creation implementation |
| `__log` | [src/macros/impl_.rs:327-361]() | Internal logging implementation |
| `__bind_single_ident_args` | [src/macros/impl_.rs:285-304]() | Binds arguments to prevent multiple evaluation |
| `__evaluate_arg` | [src/macros/impl_.rs:310-325]() | Evaluates bound or multi-ident arguments |
| `__json_schema` | [src/macros/impl_.rs:251-263]() | Generates JSON schema for attributes |
| `LogfireValue` | [src/macros/impl_.rs:50-63]() | Wraps attribute name and value |
| `LogfireConverter<T>` | [src/macros/impl_.rs:69-199]() | Type-specific conversion logic |
| `converter()` | [src/macros/impl_.rs:76-79]() | Creates converter instance |
| `enabled()` | [src/macros/impl_.rs:211-222]() | Checks if logging is enabled at level |
| `export_log()` | [src/macros/impl_.rs:224-249]() | Exports log record to tracer |

**Sources:** [src/macros/mod.rs:1-270](), [src/macros/impl_.rs:1-370]()

## Automatic Metadata Addition

Both `span!` and `log!` macros automatically add metadata:

1. **For spans**: 
   - `logfire.msg` - The formatted message from `format_args!()`
   - `logfire.json_schema` - JSON schema for span attributes

2. **For logs**:
   - Message body - The formatted message string
   - `logfire.json_schema` - JSON schema for log attributes
   - Source location (`file!()`, `line!()`, `module_path!()`)
   - Span context (from parent span)

This metadata ensures proper display and querying in the Pydantic Logfire UI.

**Sources:** [src/macros/impl_.rs:28-46](), [src/macros/impl_.rs:335-358]()

## Performance Considerations

### Early Binding

Single-identifier arguments are bound early to prevent multiple evaluation:

```rust
let x = expensive_computation();
// x is only evaluated once, bound as `let x = expensive_computation();`
logfire::info!("Result: {x}, doubled: {y}", x, y = x * 2);
```

### Lazy Evaluation

The `enabled()` check occurs before any formatting or conversion work:

```rust
logfire::debug!("Expensive debug info: {data}", data = expensive_debug_format());
// If DEBUG level is not enabled, expensive_debug_format() is never called
```

### Zero-Cost Abstractions

The conversion system uses inlining and compiler optimizations to achieve zero-cost abstractions. The `LogfireConverter` types exist only at compile time and are optimized away.

**Sources:** [src/macros/impl_.rs:285-304](), [src/macros/impl_.rs:331]()

---

# Page: Configuration API

# Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)

</details>



This page provides comprehensive reference documentation for the logfire-rust configuration API. It covers all builder methods, configuration options, and customization points exposed by the SDK for controlling telemetry behavior.

For basic configuration examples and quickstart patterns, see [Configuration](#2.1). For information on lifecycle management and shutdown, see [Lifecycle Management](#4.3).

---

## Overview

The configuration API is centered around `LogfireConfigBuilder`, which provides a fluent interface for configuring all aspects of the SDK. Configuration follows a builder pattern where methods are chained together before calling `.finish()` to create a `Logfire` instance.

**Configuration Flow Diagram**

```mermaid
graph LR
    configure["logfire::configure()"]
    builder["LogfireConfigBuilder"]
    basic["Basic Methods<br/>with_token()<br/>with_service_name()"]
    console["Console Methods<br/>with_console()"]
    advanced["Advanced Methods<br/>with_advanced_options()"]
    metrics["Metrics Methods<br/>with_metrics()"]
    finish["finish()"]
    logfire["Logfire Instance"]
    
    configure --> builder
    builder --> basic
    builder --> console
    builder --> advanced
    builder --> metrics
    basic --> finish
    console --> finish
    advanced --> finish
    metrics --> finish
    finish --> logfire
```

Sources: [src/config.rs:25-202]()

---

## LogfireConfigBuilder

`LogfireConfigBuilder` is returned by `logfire::configure()` and provides methods to configure all aspects of the SDK before initialization.

### Core Configuration Methods

| Method | Parameter Type | Purpose | Environment Variable |
|--------|---------------|---------|---------------------|
| `send_to_logfire()` | `SendToLogfire` or `bool` | Controls whether to export to Logfire platform | `LOGFIRE_SEND_TO_LOGFIRE` |
| `with_token()` | `String` | Sets authentication token for Logfire platform | `LOGFIRE_TOKEN` |
| `with_service_name()` | `String` | Sets service name resource attribute | `LOGFIRE_SERVICE_NAME`, `OTEL_SERVICE_NAME` |
| `with_service_version()` | `String` | Sets service version resource attribute | `LOGFIRE_SERVICE_VERSION`, `OTEL_SERVICE_VERSION` |
| `with_environment()` | `String` | Sets deployment environment attribute | `LOGFIRE_ENVIRONMENT` |
| `with_data_dir()` | `PathBuf` | Sets directory for credentials storage | `LOGFIRE_CREDENTIALS_DIR` |

Sources: [src/config.rs:101-164]()

### Filtering Configuration

```rust
// Example usage pattern
let logfire = logfire::configure()
    .with_default_level_filter(LevelFilter::DEBUG)
    .finish()?;
```

| Method | Parameter Type | Default Behavior |
|--------|---------------|------------------|
| `with_default_level_filter()` | `tracing::level_filters::LevelFilter` | `TRACE` if sending to logfire, `INFO` otherwise |

The level filter is overridden by the `RUST_LOG` environment variable if present.

Sources: [src/config.rs:156-164]()

### Console Configuration

| Method | Parameter Type | Purpose |
|--------|---------------|---------|
| `with_console()` | `Option<ConsoleOptions>` | Configures console output; `None` disables console logging |

Defaults to `ConsoleOptions::default()` if not set. Console output is sent to a background thread for non-blocking I/O.

Sources: [src/config.rs:141-147]()

### Extension Points

| Method | Parameter Type | Purpose |
|--------|---------------|---------|
| `with_additional_span_processor()` | `impl SpanProcessor + 'static` | Adds custom span processors alongside the main exporter |
| `with_advanced_options()` | `AdvancedOptions` | Configures advanced SDK behavior |
| `with_metrics()` | `Option<MetricsOptions>` | Configures metrics collection; `None` disables metrics |

Sources: [src/config.rs:166-190]()

### Special Modes

| Method | Parameter Type | Purpose |
|--------|---------------|---------|
| `local()` | None | Prevents setting global tracing/logging state (for testing) |
| `with_install_panic_handler()` | `bool` | Controls panic handler installation (default: `true`) |

The `.local()` method is useful when you want to configure logfire without interfering with existing global tracing subscribers or log implementations.

Sources: [src/config.rs:78-99]()

### Finalization

```rust
pub fn finish(self) -> Result<Logfire, ConfigureError>
```

Consumes the builder and returns a configured `Logfire` instance. This method:
1. Resolves configuration values from environment variables and files
2. Creates OpenTelemetry providers
3. Initializes exporters and processors
4. Sets global state (unless `.local()` was called)

Sources: [src/config.rs:192-202]()

---

## SendToLogfire Enum

**SendToLogfire Variants and Resolution**

```mermaid
graph TD
    Input["Configuration Input"]
    
    BoolTrue["bool: true"]
    BoolFalse["bool: false"]
    EnumYes["SendToLogfire::Yes"]
    EnumNo["SendToLogfire::No"]
    EnumIfToken["SendToLogfire::IfTokenPresent"]
    
    CheckToken{"Token<br/>Available?"}
    
    SendYes["Export to Logfire"]
    SendNo["Local Only"]
    
    Input --> BoolTrue
    Input --> BoolFalse
    Input --> EnumYes
    Input --> EnumNo
    Input --> EnumIfToken
    
    BoolTrue --> SendYes
    BoolFalse --> SendNo
    EnumYes --> SendYes
    EnumNo --> SendNo
    EnumIfToken --> CheckToken
    CheckToken -->|"Yes"| SendYes
    CheckToken -->|"No"| SendNo
```

The `SendToLogfire` enum controls whether telemetry data is exported to the Logfire platform:

| Variant | Behavior | Environment Variable Format |
|---------|----------|---------------------------|
| `Yes` | Always export to Logfire | `"yes"` |
| `No` | Never export to Logfire | `"no"` |
| `IfTokenPresent` | Export only if token is available | `"if-token-present"` |

**Type Conversions:**
- `bool` converts to `Yes` (true) or `No` (false)
- String values `"yes"`, `"no"`, `"if-token-present"` parse to respective variants

Sources: [src/config.rs:204-250]()

---

## ConsoleOptions

`ConsoleOptions` controls formatted console output for local development and debugging.

**ConsoleOptions Configuration Structure**

```mermaid
graph TB
    ConsoleOptions["ConsoleOptions"]
    
    Colors["colors<br/>ConsoleColors"]
    Target["target<br/>Target"]
    Timestamps["include_timestamps<br/>bool (deprecated)"]
    MinLevel["min_log_level<br/>Level (deprecated)"]
    
    AutoColors["Auto"]
    AlwaysColors["Always"]
    NeverColors["Never"]
    
    Stdout["Stdout"]
    Stderr["Stderr"]
    Pipe["Pipe(Arc<Mutex<Write>>)"]
    
    ConsoleOptions --> Colors
    ConsoleOptions --> Target
    ConsoleOptions --> Timestamps
    ConsoleOptions --> MinLevel
    
    Colors --> AutoColors
    Colors --> AlwaysColors
    Colors --> NeverColors
    
    Target --> Stdout
    Target --> Stderr
    Target --> Pipe
```

### Builder Methods

| Method | Parameter | Default Value | Purpose |
|--------|-----------|--------------|---------|
| `with_colors()` | `ConsoleColors` | `ConsoleColors::Auto` | Controls ANSI color output |
| `with_target()` | `Target` | `Target::Stderr` | Sets output destination |
| `with_include_timestamps()` | `bool` | `true` | Shows/hides timestamps (deprecated field access) |
| `with_min_log_level()` | `Level` | `Level::INFO` | Filters console output by level (deprecated field access) |

Sources: [src/config.rs:252-333]()

### ConsoleColors Enum

| Variant | Behavior |
|---------|----------|
| `Auto` | Detects terminal color support automatically |
| `Always` | Force ANSI colors even if terminal doesn't support them |
| `Never` | Disable all ANSI colors |

Sources: [src/config.rs:335-345]()

### Target Enum

| Variant | Output Destination | Use Case |
|---------|-------------------|----------|
| `Stdout` | Standard output stream | When console output is primary application output |
| `Stderr` | Standard error stream (default) | Standard practice for diagnostic output |
| `Pipe(Arc<Mutex<dyn Write>>)` | Custom writer | Testing or redirecting to files |

The `Pipe` variant allows capturing console output programmatically, useful for testing.

Sources: [src/config.rs:359-387]()

---

## AdvancedOptions

`AdvancedOptions` provides fine-grained control over internal SDK behavior and OpenTelemetry integration.

**AdvancedOptions Component Diagram**

```mermaid
graph TB
    AdvancedOptions["AdvancedOptions"]
    
    BaseURL["base_url<br/>Option<String>"]
    IDGen["id_generator<br/>BoxedIdGenerator"]
    Resources["resources<br/>Vec<Resource>"]
    LogProc["log_record_processors<br/>Vec<BoxedLogProcessor>"]
    TracingMetrics["enable_tracing_metrics<br/>bool"]
    
    Region["Region Detection"]
    CustomID["Custom ID Generation"]
    ResourceAttrs["Additional Attributes"]
    CustomLogProc["Custom Log Processing"]
    MetricsLayer["MetricsLayer Support"]
    
    AdvancedOptions --> BaseURL
    AdvancedOptions --> IDGen
    AdvancedOptions --> Resources
    AdvancedOptions --> LogProc
    AdvancedOptions --> TracingMetrics
    
    BaseURL --> Region
    IDGen --> CustomID
    Resources --> ResourceAttrs
    LogProc --> CustomLogProc
    TracingMetrics --> MetricsLayer
```

### Builder Methods

| Method | Parameter Type | Purpose |
|--------|---------------|---------|
| `with_base_url()` | `impl AsRef<str>` | Overrides Logfire API endpoint URL |
| `with_id_generator()` | `impl IdGenerator` | Custom trace and span ID generation |
| `with_resource()` | `opentelemetry_sdk::Resource` | Adds resource attributes to all telemetry |
| `with_log_processor()` | `impl LogProcessor` | Adds custom log processing pipeline |
| `with_tracing_metrics()` | `bool` | Enables `tracing_opentelemetry::MetricsLayer` |

Sources: [src/config.rs:389-448]()

### Base URL and Region Detection

By default, the base URL is determined from the token's region prefix:

| Token Pattern | Region | Base URL |
|--------------|--------|----------|
| `pylf_v*_us_*` | US | `https://logfire-us.pydantic.dev` |
| `pylf_v*_eu_*` | EU | `https://logfire-eu.pydantic.dev` |
| Other | US (fallback) | `https://logfire-us.pydantic.dev` |

The region detection uses a regex pattern to extract the region from the token format.

Sources: [src/config.rs:450-483]()

### ID Generator Customization

Custom ID generators must implement `opentelemetry_sdk::trace::IdGenerator`:

```rust
trait IdGenerator {
    fn new_trace_id(&self) -> TraceId;
    fn new_span_id(&self) -> SpanId;
}
```

This is useful for:
- Deterministic testing with predictable IDs
- Custom distributed tracing schemes
- Integration with existing trace ID formats

Sources: [src/config.rs:543-561]()

### Resource Attributes

Resources are key-value pairs attached to all telemetry signals. Common use cases:
- Service instance identification
- Host metadata
- Container and Kubernetes information
- Custom business context

Multiple resources can be added; they are merged during initialization.

Sources: [src/config.rs:423-429]()

### Tracing Metrics

When enabled, `enable_tracing_metrics` activates the `tracing_opentelemetry::MetricsLayer`, which converts tracing events into OpenTelemetry metrics. This is separate from the metrics API documented in [Metrics](#3.3).

Sources: [src/config.rs:442-447]()

---

## MetricsOptions

`MetricsOptions` configures the metrics collection subsystem.

### Structure

| Field | Type | Purpose |
|-------|------|---------|
| `additional_readers` | `Vec<BoxedMetricReader>` | Metric readers beyond the default OTLP exporter |

### Builder Methods

```rust
pub fn with_additional_reader<T: MetricReader>(self, reader: T) -> Self
```

Adds a custom metric reader to the metrics pipeline. Multiple readers can be attached to:
- Export to multiple backends simultaneously
- Implement custom aggregation logic
- Add in-memory metrics for testing

Sources: [src/config.rs:485-502]()

### Metric Reader Interface

Custom readers must implement `opentelemetry_sdk::metrics::reader::MetricReader`:

```rust
trait MetricReader {
    fn register_pipeline(&self, pipeline: Weak<Pipeline>);
    fn collect(&self, rm: &mut ResourceMetrics) -> OTelSdkResult;
    fn force_flush(&self) -> OTelSdkResult;
    fn shutdown(&self) -> OTelSdkResult;
    fn shutdown_with_timeout(&self, timeout: Duration) -> OTelSdkResult;
    fn temporality(&self, kind: InstrumentKind) -> Temporality;
}
```

Sources: [src/config.rs:563-606]()

---

## Configuration Resolution

**Configuration Value Resolution Flowchart**

```mermaid
graph TD
    Start["Configuration Value Needed"]
    
    CheckBuilder{"Builder Method<br/>Called?"}
    UseBuilder["Use Builder Value"]
    
    CheckEnv{"Environment<br/>Variable Set?"}
    UseEnv["Use Environment Value"]
    
    CheckDefault{"Default<br/>Available?"}
    UseDefault["Use Default Value"]
    
    Error["Configuration Error"]
    
    Start --> CheckBuilder
    CheckBuilder -->|"Yes"| UseBuilder
    CheckBuilder -->|"No"| CheckEnv
    
    CheckEnv -->|"Yes"| UseEnv
    CheckEnv -->|"No"| CheckDefault
    
    CheckDefault -->|"Yes"| UseDefault
    CheckDefault -->|"No"| Error
```

Configuration values follow a resolution priority:

1. **Explicit builder methods** (highest priority)
2. **Environment variables** (multiple variables checked in order)
3. **Default values** (lowest priority)

### Environment Variable Resolution

The SDK checks multiple environment variables for each configuration parameter, using the first one found:

| Configuration | Primary Variable | Secondary Variables |
|--------------|-----------------|-------------------|
| Service Name | `LOGFIRE_SERVICE_NAME` | `OTEL_SERVICE_NAME` |
| Service Version | `LOGFIRE_SERVICE_VERSION` | `OTEL_SERVICE_VERSION` |
| Send to Logfire | `LOGFIRE_SEND_TO_LOGFIRE` | None |
| Environment | `LOGFIRE_ENVIRONMENT` | None |

Sources: [src/config.rs:742-752]()

### ConfigValue and OptionalConfigValue

The resolution logic is implemented through generic types:

**ConfigValue\<T\>**: Required values with defaults
- Checks builder value → environment variables → default function
- Always returns a value

**OptionalConfigValue\<T\>**: Optional values without defaults
- Checks builder value → environment variables → `None`
- May return `None`

Sources: [src/config.rs:648-734]()

---

## Wrapper Types

The configuration API uses wrapper types to enable dynamic dispatch for trait-based customization points.

### BoxedSpanProcessor

Wraps `SpanProcessor` implementations for storage in `Vec<BoxedSpanProcessor>`. Implements all `SpanProcessor` trait methods by delegating to the inner boxed processor.

Sources: [src/config.rs:504-541]()

### BoxedIdGenerator

Wraps `IdGenerator` implementations. Delegates `new_trace_id()` and `new_span_id()` to the inner generator.

Sources: [src/config.rs:543-561]()

### BoxedMetricReader

Wraps `MetricReader` implementations. Delegates all metric reader operations including collection, flushing, and temporality configuration.

Sources: [src/config.rs:563-606]()

### BoxedLogProcessor

Wraps `LogProcessor` implementations with `Send + Sync` bounds for thread-safe log processing pipelines.

Sources: [src/config.rs:608-646]()

---

## Complete Configuration Example

```rust
use logfire::{configure, ConsoleOptions, ConsoleColors, Target};
use logfire::config::{AdvancedOptions, MetricsOptions, SendToLogfire};
use tracing::level_filters::LevelFilter;

let logfire = configure()
    // Core configuration
    .send_to_logfire(SendToLogfire::IfTokenPresent)
    .with_token("pylf_v1_us_...")
    .with_service_name("my-service")
    .with_service_version("1.0.0")
    .with_environment("production")
    
    // Console configuration
    .with_console(Some(
        ConsoleOptions::default()
            .with_colors(ConsoleColors::Auto)
            .with_target(Target::Stderr)
    ))
    
    // Filtering
    .with_default_level_filter(LevelFilter::DEBUG)
    
    // Advanced options
    .with_advanced_options(
        AdvancedOptions::default()
            .with_base_url("https://custom-endpoint.example.com")
            .with_tracing_metrics(true)
    )
    
    // Metrics configuration
    .with_metrics(Some(MetricsOptions::default()))
    
    // Finalize
    .finish()?;
```

This example demonstrates the complete configuration surface area, though most applications only need a subset of these options.

Sources: [src/config.rs:1-783]()

---

# Page: Lifecycle Management

# Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



This page documents the lifecycle management APIs exposed by the `Logfire` instance, including shutdown mechanisms, flush operations, and proper cleanup patterns. These APIs ensure that telemetry data is reliably exported before program termination.

For information about initial configuration and setup, see [Configuration API](#4.2). For internal architecture details about provider lifecycle and background runtimes, see [Internal Architecture](#8.1).

## Overview

The logfire-rust SDK manages complex resources including OpenTelemetry providers, batch processors, and a background tokio runtime for async export operations. Proper lifecycle management ensures:

1. All buffered telemetry data is flushed to exporters
2. Background export tasks complete before process termination
3. Provider resources are cleanly released
4. No data loss occurs during shutdown

The SDK provides two shutdown mechanisms: automatic cleanup via `ShutdownGuard` (recommended) and manual shutdown via the `shutdown()` method.

Sources: [src/logfire.rs:53-67](), [src/lib.rs:181-206]()

## The Logfire Instance

The `Logfire` struct represents a fully configured instance of the SDK. It is created by calling [`logfire::configure()`][src/lib.rs:203-205]() followed by [`finish()`][src/config.rs]().

```mermaid
graph TB
    subgraph "Logfire Instance Components"
        Logfire["Logfire"]
        TracerProvider["tracer_provider<br/>SdkTracerProvider"]
        MeterProvider["meter_provider<br/>SdkMeterProvider"]
        LoggerProvider["logger_provider<br/>SdkLoggerProvider"]
        Tracer["tracer<br/>LogfireTracer"]
        EnvFilter["env_filter<br/>Arc&lt;EnvFilter&gt;"]
        Subscriber["subscriber<br/>Arc&lt;dyn Subscriber&gt;"]
        ShutdownSender["shutdown_sender<br/>Arc&lt;Mutex&lt;Option&lt;Sender&gt;&gt;&gt;"]
    end
    
    Logfire --> TracerProvider
    Logfire --> MeterProvider
    Logfire --> LoggerProvider
    Logfire --> Tracer
    Logfire --> EnvFilter
    Logfire --> Subscriber
    Logfire --> ShutdownSender
    
    TracerProvider --> BatchSpanProcessor
    LoggerProvider --> BatchLogProcessor
    MeterProvider --> PeriodicReader
    
    ShutdownSender -.->|"signals"| BackgroundRuntime["Background Tokio Runtime"]
    
    BatchSpanProcessor --> BackgroundRuntime
    BatchLogProcessor --> BackgroundRuntime
    PeriodicReader --> BackgroundRuntime
```

**Logfire Instance Structure**

The `Logfire` instance is cheaply cloneable (all fields are `Arc` or `Clone`) and can be shared across threads. Each component serves a specific role:

| Field | Type | Purpose |
|-------|------|---------|
| `tracer_provider` | `SdkTracerProvider` | Manages span creation and export |
| `meter_provider` | `SdkMeterProvider` | Manages metrics collection and export |
| `logger_provider` | `SdkLoggerProvider` | Manages log record export |
| `tracer` | `LogfireTracer` | Internal tracer for SDK instrumentation |
| `env_filter` | `Arc<EnvFilter>` | Runtime filtering configuration |
| `subscriber` | `Arc<dyn Subscriber>` | Tracing subscriber implementation |
| `shutdown_sender` | `Arc<Mutex<Option<Sender>>>` | Channel to signal background runtime shutdown |

Sources: [src/logfire.rs:53-67]()

## ShutdownGuard: RAII-Based Cleanup

The `ShutdownGuard` provides automatic cleanup using Rust's RAII (Resource Acquisition Is Initialization) pattern. When the guard goes out of scope, it automatically calls `shutdown()` on the `Logfire` instance.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Configure as "logfire::configure()"
    participant Logfire as "Logfire"
    participant Guard as "ShutdownGuard"
    participant Providers as "OpenTelemetry Providers"
    
    Main->>Configure: configure().finish()
    Configure->>Logfire: create instance
    Logfire->>Main: return Logfire
    
    Main->>Logfire: shutdown_guard()
    Logfire->>Guard: create guard
    Guard->>Main: return guard
    
    Note over Main: Application code executes<br/>Telemetry is captured
    
    Note over Guard: Guard goes out of scope
    Guard->>Guard: Drop::drop() called
    Guard->>Logfire: shutdown()
    Logfire->>Providers: flush & shutdown
    Providers->>Guard: complete
```

**Creating a ShutdownGuard**

The recommended pattern is to create a guard at the start of your application:

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    // Application code here
    logfire::info!("Application running");
    
    // Guard automatically shuts down when it goes out of scope
    Ok(())
}
```

**ShutdownGuard Implementation**

The guard stores an `Option<Logfire>` internally and calls `shutdown()` in its `Drop` implementation:

- [`ShutdownGuard::shutdown()`][src/logfire.rs:524-526]() - Consumes the guard and shuts down explicitly
- [`Drop::drop()`][src/logfire.rs:537-542]() - Automatically called when guard goes out of scope
- Error handling: Errors during drop are printed to stderr

**Multiple Guards**

Multiple `ShutdownGuard` instances can exist for the same `Logfire` instance (since `Logfire` is `Clone`). The first guard to be dropped will perform the shutdown. Subsequent guards will attempt to shut down already-shutdown providers, which may result in errors (specifically `OTelSdkError::AlreadyShutdown`).

Sources: [src/logfire.rs:507-543](), [src/lib.rs:46-59]()

## Manual Shutdown

The `shutdown()` method provides explicit control over the shutdown process. This is useful when you need to handle shutdown errors or perform cleanup in a specific order.

```mermaid
graph TB
    subgraph "Shutdown Sequence"
        Start["Logfire::shutdown()"]
        Suppress["Enter telemetry suppression scope"]
        ShutdownTracer["tracer_provider.shutdown()"]
        ShutdownMeter["meter_provider.shutdown()"]
        ShutdownLogger["logger_provider.shutdown()"]
        SignalRuntime["Signal background runtime"]
        Complete["Return Result"]
    end
    
    Start --> Suppress
    Suppress --> ShutdownTracer
    ShutdownTracer --> ShutdownMeter
    ShutdownMeter --> ShutdownLogger
    ShutdownLogger --> SignalRuntime
    SignalRuntime --> Complete
    
    subgraph "Each Provider Shutdown"
        Flush["Flush buffered data"]
        Export["Wait for export completion"]
        Release["Release resources"]
    end
    
    ShutdownTracer -.-> Flush
    ShutdownMeter -.-> Flush
    ShutdownLogger -.-> Flush
```

**Shutdown Method Signature**

```rust
impl Logfire {
    pub fn shutdown(&self) -> Result<(), ShutdownError>
}
```

The method is defined at [src/logfire.rs:122-138]() and performs the following steps:

1. **Telemetry Suppression**: Enters a suppressed context to prevent the shutdown process itself from generating telemetry logs
2. **Provider Shutdown**: Calls `shutdown()` on each provider in sequence:
   - `tracer_provider.shutdown()` - Flushes spans
   - `meter_provider.shutdown()` - Flushes metrics
   - `logger_provider.shutdown()` - Flushes logs
3. **Runtime Shutdown**: Signals the background tokio runtime thread to terminate
4. **Error Handling**: Returns `ShutdownError` if any provider fails to shut down

**Shutdown Errors**

The `ShutdownError` enum wraps OpenTelemetry SDK errors:

```rust
#[derive(Debug, Error)]
pub enum ShutdownError {
    #[error("Failed to shutdown Otel SDK: {0}")]
    OtelError(#[from] opentelemetry_sdk::error::OTelSdkError),
}
```

Common error scenarios:
- `AlreadyShutdown`: Called `shutdown()` multiple times
- Export failures: Network errors during final flush

**Multiple Shutdown Calls**

Calling `shutdown()` multiple times on the same `Logfire` instance will fail on the second call with `OTelSdkError::AlreadyShutdown`. The test at [src/logfire.rs:984-999]() demonstrates this behavior.

Sources: [src/logfire.rs:114-138](), [src/lib.rs:172-179]()

## Force Flush

The `force_flush()` method synchronously flushes all buffered telemetry data to exporters without shutting down the SDK. This is useful for ensuring data is exported at critical points in your application.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Logfire as "Logfire"
    participant TracerProvider as "SdkTracerProvider"
    participant MeterProvider as "SdkMeterProvider"
    participant LoggerProvider as "SdkLoggerProvider"
    participant Exporters as "OTLP Exporters"
    
    Note over App: Critical operation completed
    App->>Logfire: force_flush()
    
    Logfire->>TracerProvider: force_flush()
    TracerProvider->>Exporters: export pending spans
    Exporters-->>TracerProvider: complete
    
    Logfire->>MeterProvider: force_flush()
    MeterProvider->>Exporters: export pending metrics
    Exporters-->>MeterProvider: complete
    
    Logfire->>LoggerProvider: force_flush()
    LoggerProvider->>Exporters: export pending logs
    Exporters-->>LoggerProvider: complete
    
    Logfire-->>App: Ok(())
    
    Note over App: Continue execution
```

**Force Flush Method**

```rust
impl Logfire {
    pub fn force_flush(&self) -> Result<(), opentelemetry_sdk::error::OTelSdkError>
}
```

The method is defined at [src/logfire.rs:98-112]() and:

1. Calls `force_flush()` on the tracer provider
2. Calls `force_flush()` on the meter provider  
3. Calls `force_flush()` on the logger provider
4. Returns an error if any provider fails to flush

**Blocking Behavior**

The `force_flush()` method is **synchronous and blocking**. It will wait until all buffered data has been exported or a timeout occurs. The documentation warns:

> Note: this will block until data is flushed. If called from an async context, consider using `tokio::task::spawn_blocking` or similar to avoid blocking the async runtime.

**Use Cases**

| Scenario | Reason to Force Flush |
|----------|----------------------|
| AWS Lambda | Ensure data is exported before process freeze (see [LogfireFlushLayer](#7.1)) |
| Critical checkpoints | Export data before long-running operations |
| Testing | Ensure data is available for verification |
| Periodic guarantees | Supplement automatic batch export with explicit flushes |

Sources: [src/logfire.rs:98-112]()

## Background Runtime Management

The SDK spawns a dedicated background tokio runtime for async export operations. This runtime must be properly shut down to avoid resource leaks and ensure all data is exported.

```mermaid
graph TB
    subgraph "Main Thread"
        Configure["LogfireConfigBuilder::finish()"]
        Logfire["Logfire Instance"]
        ShutdownCall["Logfire::shutdown()"]
    end
    
    subgraph "Background Thread: logfire-export-runtime"
        RuntimeStart["Tokio Runtime Created"]
        SuppressGuard["Telemetry Suppression Active"]
        ExportTasks["Export Tasks Running"]
        ShutdownRx["Await shutdown signal"]
        RuntimeComplete["Runtime Terminates"]
    end
    
    subgraph "OpenTelemetry Processors"
        BatchSpan["BatchSpanProcessor"]
        BatchLog["BatchLogProcessor"]
        PeriodicMetric["PeriodicReader"]
    end
    
    Configure -->|"spawn_runtime_and_exporters()"| RuntimeStart
    RuntimeStart --> SuppressGuard
    SuppressGuard --> ShutdownRx
    
    Configure --> Logfire
    Logfire -->|"stores shutdown_sender"| ShutdownChannel["shutdown_sender: Sender"]
    
    BatchSpan -->|"spawns tasks on"| RuntimeStart
    BatchLog -->|"spawns tasks on"| RuntimeStart
    PeriodicMetric -->|"spawns tasks on"| RuntimeStart
    
    BatchSpan -.-> ExportTasks
    BatchLog -.-> ExportTasks
    PeriodicMetric -.-> ExportTasks
    
    ShutdownCall -->|"send()"| ShutdownChannel
    ShutdownChannel -.->|"signals"| ShutdownRx
    ShutdownRx --> RuntimeComplete
```

**Runtime Creation**

The background runtime is created by [`spawn_runtime_and_exporters()`][src/logfire.rs:687-788]() when `send_to_logfire` is enabled. Key characteristics:

- **Thread Name**: `logfire-export-runtime`
- **Runtime Type**: Current-thread tokio runtime with `enable_all()`
- **Telemetry Suppression**: Automatic suppression of telemetry generated by export operations
- **Lifecycle**: Remains alive until shutdown signal received

**Telemetry Suppression**

The runtime uses OpenTelemetry's telemetry suppression mechanism to prevent export operations from generating their own telemetry (which would cause infinite loops and noise):

```rust
.on_thread_start(|| {
    let suppress_guard = Context::enter_telemetry_suppressed_scope();
    SUPPRESS_GUARD.with(|guard| {
        *guard.borrow_mut() = Some(suppress_guard);
    });
})
```

This is set up at [src/logfire.rs:707-712]().

**Shutdown Signal**

The shutdown mechanism uses a `tokio::sync::oneshot` channel:

1. Sender stored in `Logfire::shutdown_sender` [src/logfire.rs:66]()
2. Receiver awaited in background thread [src/logfire.rs:734]()
3. Signal sent during `Logfire::shutdown()` [src/logfire.rs:130-135]()

**Processor Registration**

All async processors/readers must be created with the background runtime's handle:

- `BatchSpanProcessor` - registered at [src/logfire.rs:745-754]()
- `BatchLogProcessor` - registered at [src/logfire.rs:756-762]()
- `PeriodicReader` - registered at [src/logfire.rs:764-774]()

Sources: [src/logfire.rs:676-788]()

## Local Mode Lifecycle

The SDK supports a "local" mode (via `.local()` configuration) which changes lifecycle behavior to avoid global state modifications. This is primarily used in testing scenarios.

```mermaid
graph TB
    subgraph "Global Mode (Default)"
        GlobalConfig["configure().finish()"]
        SetGlobalSub["Set global tracing subscriber"]
        SetGlobalLog["Set global log logger"]
        SetGlobalMeter["Set global meter provider"]
        GlobalTracer["Set GLOBAL_TRACER"]
        SetPropagator["Set global propagator"]
    end
    
    subgraph "Local Mode"
        LocalConfig["configure().local().finish()"]
        SkipGlobal["Skip all global state"]
        LocalTracer["Use LOCAL_TRACER only"]
        ManualSub["Manual subscriber management"]
    end
    
    subgraph "Shutdown (Both Modes)"
        ShutdownProviders["Shutdown providers"]
        ShutdownRuntime["Shutdown background runtime"]
    end
    
    GlobalConfig --> SetGlobalSub
    SetGlobalSub --> SetGlobalLog
    SetGlobalLog --> SetGlobalMeter
    SetGlobalMeter --> GlobalTracer
    GlobalTracer --> SetPropagator
    
    LocalConfig --> SkipGlobal
    SkipGlobal --> LocalTracer
    LocalTracer --> ManualSub
    
    SetPropagator --> ShutdownProviders
    ManualSub --> ShutdownProviders
    
    ShutdownProviders --> ShutdownRuntime
```

**Local Mode Configuration**

Local mode is enabled by calling `.local()` on the configuration builder. The implementation at [src/logfire.rs:201-222]() shows that when `local == true`:

- Global tracing subscriber is NOT set
- Global log logger is NOT set
- Global meter provider is NOT set  
- Global propagator is NOT set
- `GLOBAL_TRACER` static is NOT initialized

**LocalLogfireGuard**

For local mode, the SDK provides `LocalLogfireGuard` [src/logfire.rs:615-645]() which:

1. Stores the current `Logfire` instance in thread-local storage
2. Sets the tracing subscriber as thread-default (not global)
3. Automatically restores the previous state when dropped

**Usage Pattern**

```rust
let logfire = logfire::configure()
    .local()
    .finish()?;

let _guard = logfire::set_local_logfire(logfire);

// Instrumentation works within this scope
logfire::info!("Local logging");

// Guard restores previous state on drop
```

Sources: [src/logfire.rs:184-234](), [src/logfire.rs:615-662]()

## Shutdown Testing

The SDK includes comprehensive tests for shutdown behavior to ensure reliability across various scenarios.

```mermaid
graph LR
    subgraph "Test Scenarios"
        DropGuard["test_shutdown_guard_drop<br/>Verifies guard Drop calls shutdown"]
        MultiGuard["test_drop_multiple_shutdown_guard<br/>Verifies multiple guards work"]
        ManualShutdown["test_manual_shutdown<br/>Verifies explicit shutdown()"]
        MultiShutdown["test_multiple_shutdown_calls<br/>Verifies error on double shutdown"]
        PanicDisabled["test_panic_handler_disabled<br/>Verifies panic handler can be disabled"]
    end
    
    subgraph "Test Infrastructure"
        TestProcessor["TestShutdownProcessor<br/>Tracks shutdown calls"]
        AtomicBool["Arc&lt;AtomicBool&gt;<br/>shutdown_called flag"]
        InMemoryExporter["InMemoryLogExporter<br/>Verifies no logs generated"]
    end
    
    DropGuard --> TestProcessor
    MultiGuard --> TestProcessor
    ManualShutdown --> TestProcessor
    MultiShutdown -.->|"expects panic"| MultiShutdown
    PanicDisabled --> InMemoryExporter
    
    TestProcessor --> AtomicBool
```

**Key Test Cases**

| Test | File Location | Purpose |
|------|---------------|---------|
| `test_shutdown_guard_drop` | [src/logfire.rs:911-933]() | Verifies guard automatically calls shutdown on drop |
| `test_drop_multiple_shutdown_guard` | [src/logfire.rs:936-959]() | Verifies multiple guards don't cause issues |
| `test_manual_shutdown` | [src/logfire.rs:962-982]() | Verifies explicit shutdown() works |
| `test_multiple_shutdown_calls` | [src/logfire.rs:984-999]() | Verifies error on multiple shutdown calls |
| `test_panic_handler_disabled` | [src/logfire.rs:1117-1146]() | Verifies panic handler can be disabled |

**TestShutdownProcessor**

A custom span processor [src/logfire.rs:891-909]() that tracks whether `shutdown_with_timeout()` was called. This allows tests to verify shutdown behavior without actually shutting down global OpenTelemetry state.

Sources: [src/logfire.rs:790-1215]()

## Best Practices

### Recommended Patterns

**1. Use ShutdownGuard for Automatic Cleanup**

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    let _guard = logfire.shutdown_guard();
    
    // Application code - guard handles cleanup automatically
    run_application()?;
    
    Ok(())
}
```

**2. Handle Errors in Critical Paths**

```rust
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = logfire::configure().finish()?;
    
    let result = run_application();
    
    // Ensure shutdown happens even on error
    logfire.shutdown()?;
    
    result
}
```

**3. Use Force Flush Before Critical Operations**

```rust
fn checkpoint() -> Result<(), Box<dyn std::error::Error>> {
    logfire::info!("Checkpoint reached");
    
    // Ensure telemetry is exported before continuing
    logfire.force_flush()?;
    
    perform_critical_operation()?;
    Ok(())
}
```

### Patterns to Avoid

**❌ Ignoring Shutdown Errors**

```rust
// Bad - silently ignores shutdown failures
let _ = logfire.shutdown();
```

**❌ Calling Shutdown Multiple Times**

```rust
// Bad - second call will panic or error
logfire.shutdown()?;
logfire.shutdown()?; // Error: AlreadyShutdown
```

**❌ Blocking Async Runtime with Force Flush**

```rust
// Bad - blocks the entire async runtime
async fn handler() {
    logfire.force_flush().unwrap(); // Blocks!
}

// Good - spawn blocking task
async fn handler() {
    tokio::task::spawn_blocking(|| {
        logfire.force_flush().unwrap();
    }).await.unwrap();
}
```

Sources: [src/lib.rs:46-59](), [src/logfire.rs:98-112]()

## Implementation Details

### Provider Shutdown Sequence

Each OpenTelemetry provider implements its own shutdown logic:

1. **TracerProvider** [src/logfire.rs:126]()
   - Stops accepting new spans
   - Flushes all span processors
   - Waits for batch processors to complete
   - Releases resources

2. **MeterProvider** [src/logfire.rs:127]()
   - Stops metric collection
   - Flushes all metric readers
   - Waits for periodic readers to complete
   - Releases resources

3. **LoggerProvider** [src/logfire.rs:128]()
   - Stops accepting new logs
   - Flushes all log processors
   - Waits for batch processors to complete
   - Releases resources

### Background Runtime Cleanup

The background runtime cleanup sequence [src/logfire.rs:130-135]():

1. Acquire lock on `shutdown_sender`
2. Take the `Option<Sender>` (replaces with `None`)
3. Send shutdown signal through channel
4. Background thread receives signal and exits
5. Runtime terminates gracefully

This ensures the background thread doesn't outlive the `Logfire` instance.

Sources: [src/logfire.rs:114-138](), [src/logfire.rs:676-788]()

---

# Page: Ecosystem Integration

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

# Page: Tracing Crate Integration

# Tracing Crate Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridges/tracing.rs](src/bridges/tracing.rs)
- [src/usage/lambda.md](src/usage/lambda.md)
- [src/usage/mod.rs](src/usage/mod.rs)

</details>



## Purpose and Scope

This page documents the integration between the `tracing` crate and logfire-rust. The `LogfireTracingLayer` serves as a bridge that allows existing `tracing` instrumentation to automatically send telemetry to Logfire through OpenTelemetry. This integration makes any code instrumented with `tracing::span!` and `tracing::event!` macros automatically compatible with Logfire without code changes.

For information about the `log` crate integration, see [Log Crate Integration](#5.2). For web framework-specific middleware patterns, see [Web Framework Integration](#5.3).

**Sources:** [src/bridges/tracing.rs:1-50](), [src/usage/mod.rs:14-27]()

---

## Architecture Overview

The tracing integration follows a layered architecture where `LogfireTracingLayer` acts as a `tracing_subscriber::Layer` that intercepts span and event lifecycle callbacks. Unlike standard OpenTelemetry bridges, this integration implements custom behaviors for pending spans and event-to-log conversion.

```mermaid
graph TB
    subgraph "Application Code"
        TracingSpan["tracing::span! macro"]
        TracingEvent["tracing::info! / event! macros"]
    end
    
    subgraph "LogfireTracingLayer [src/bridges/tracing.rs:20-22]"
        Filter["EnvFilter<br/>Runtime filtering"]
        Inner["LogfireTracingLayerInner<br/>Core processing logic"]
    end
    
    subgraph "LogfireTracingLayerInner [src/bridges/tracing.rs:51-57]"
        OtelLayer["tracing_opentelemetry::OpenTelemetryLayer<br/>Standard span handling"]
        MetricsLayer["tracing_opentelemetry::MetricsLayer<br/>Optional metrics collection"]
        Tracer["LogfireTracer<br/>Export handler"]
    end
    
    subgraph "Outputs"
        Spans["OpenTelemetry Spans<br/>+ pending spans"]
        Logs["OpenTelemetry Logs<br/>from events"]
        Metrics["OpenTelemetry Metrics<br/>from counter/histogram fields"]
    end
    
    TracingSpan --> Filter
    TracingEvent --> Filter
    Filter --> Inner
    
    Inner --> OtelLayer
    Inner --> MetricsLayer
    Inner --> Tracer
    
    OtelLayer --> Spans
    Tracer --> Spans
    Tracer --> Logs
    MetricsLayer --> Metrics
```

**Key Design Decisions:**

| Decision | Rationale |
|----------|-----------|
| Events become logs, not span events | Better visibility in Logfire UI; events are first-class entities |
| Pending spans emitted on first entry | Real-time monitoring before span completion |
| Separate metrics layer | Allows tracing-based metrics without span overhead |
| Filtered wrapper | Runtime filtering prevents expensive processing |

**Sources:** [src/bridges/tracing.rs:15-49](), [src/bridges/tracing.rs:51-57]()

---

## Component Structure

### LogfireTracingLayer

The public-facing type that wraps the implementation with filtering capabilities:

```mermaid
classDiagram
    class LogfireTracingLayer {
        -Filtered~LogfireTracingLayerInner, Filter~ inner
        +new(tracer, enable_metrics, filter) LogfireTracingLayer
    }
    
    class LogfireTracingLayerInner {
        -LogfireTracer tracer
        -OpenTelemetryLayer otel_layer
        -Option~MetricsLayer~ metrics_layer
        +on_new_span()
        +on_enter()
        +on_event()
        +on_close()
    }
    
    class LogfireTracer {
        +inner: Tracer
        +meter_provider: MeterProvider
        +export_log()
        +sampled_context()
    }
    
    LogfireTracingLayer --> LogfireTracingLayerInner
    LogfireTracingLayerInner --> LogfireTracer
    LogfireTracingLayerInner --> OpenTelemetryLayer
    LogfireTracingLayerInner --> MetricsLayer
```

The `LogfireTracingLayer` is constructed with:
- `tracer: LogfireTracer` - The Logfire tracer instance for span and log export
- `enable_tracing_metrics: bool` - Whether to enable metrics collection from tracing events
- `filter: Arc<EnvFilter>` - Runtime filter for controlling which spans/events are processed

**Sources:** [src/bridges/tracing.rs:20-49](), [src/bridges/tracing.rs:51-57]()

---

## Span Lifecycle Processing

The integration hooks into the tracing span lifecycle to add Logfire-specific behavior at each stage:

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Layer as LogfireTracingLayerInner
    participant OtelLayer as OpenTelemetryLayer
    participant Tracer as LogfireTracer
    participant Extensions as Span Extensions
    
    Note over App,Extensions: Span Creation
    App->>Layer: on_new_span(attrs, id)
    Layer->>OtelLayer: on_new_span(attrs, id)
    Layer->>Extensions: Get OtelData
    Layer->>Extensions: Add logfire.level_num attribute
    Layer->>Extensions: Add logfire.span_type = "span"
    
    Note over App,Extensions: First Entry (Pending Span)
    App->>Layer: on_enter(id)
    Layer->>OtelLayer: on_enter(id)
    Layer->>Extensions: Check LogfirePendingSpanSent
    alt Not sent yet
        Layer->>Extensions: Insert LogfirePendingSpanSent marker
        Layer->>Tracer: emit_pending_span(otel_data)
        Tracer->>Tracer: Clone span builder
        Tracer->>Tracer: Set span_type = "pending_span"
        Tracer->>Tracer: Add logfire.pending_parent_id
        Tracer->>Tracer: Start and immediately end span
    end
    
    Note over App,Extensions: Span Completion
    App->>Layer: on_close(id)
    Layer->>Extensions: Check LogfirePendingSpanSent
    alt Never entered
        Layer->>Tracer: emit_pending_span(otel_data)
    end
    Layer->>OtelLayer: on_close(id)
```

### on_new_span: Adding Logfire Attributes

When a new span is created, the layer adds two Logfire-specific attributes:

1. `logfire.level_num` - Numeric severity level (1-17) based on tracing level
2. `logfire.span_type` - Initially set to `"span"` (vs `"pending_span"` or `"log"`)

**Sources:** [src/bridges/tracing.rs:159-186]()

### on_enter: Pending Span Emission

On the first entry to a span (not creation, to handle SDKs that set parent after creation), the layer checks if the span will be sampled and emits a "pending span":

**Pending Span Characteristics:**
- Same span_id as the actual span
- Marked with `logfire.span_type = "pending_span"`
- Contains `logfire.pending_parent_id` attribute with the actual parent's span_id
- Start and end time are both set to the span's start time (zero-duration span)
- Only emitted if sampling decision is `RecordAndSample`

**Sources:** [src/bridges/tracing.rs:188-211](), [src/bridges/tracing.rs:341-407]()

### on_close: Fallback Pending Span

If a span is never entered (e.g., created but never used), the pending span is emitted during `on_close` to ensure visibility. The span processor is responsible for deduplicating if both were sent.

**Sources:** [src/bridges/tracing.rs:253-272]()

---

## Event Processing

A critical architectural decision: tracing events are NOT recorded as OpenTelemetry span events. Instead, they are converted to separate log records:

```mermaid
graph LR
    subgraph "Event Handling [src/bridges/tracing.rs:216-247]"
        Event["tracing::Event<br/>(info!, debug!, etc)"]
        Check{"Is metrics<br/>event?"}
        MetricsPath["metrics_layer.on_event()"]
        LogPath["emit_event_as_log_span()"]
    end
    
    subgraph "Log Conversion [src/bridges/tracing.rs:429-477]"
        Visitor["FieldsVisitor<br/>Extract message & fields"]
        NameCheck{"Has custom<br/>name?"}
        LogSpan["LogfireTracer.export_log()"]
    end
    
    Event --> Check
    Check -->|"Yes<br/>(counter.*, histogram.*)"| MetricsPath
    Check -->|No| LogPath
    
    LogPath --> Visitor
    Visitor --> NameCheck
    NameCheck -->|Yes| LogSpan
    NameCheck -->|"No<br/>(use message)"| LogSpan
```

### Event Detection and Routing

The `on_event` method distinguishes between metrics events and regular log events:

**Metrics Event Detection:** Events with fields starting with:
- `counter.`
- `monotonic_counter.`
- `histogram.`
- `monotonic_histogram.`

These events are routed to the `MetricsLayer` if enabled.

**Sources:** [src/bridges/tracing.rs:216-230]()

### Event-to-Log Conversion

Regular events are converted to logs through the `emit_event_as_log_span` function:

**Conversion Process:**

| Source | Destination |
|--------|-------------|
| `tracing::Level` | OpenTelemetry `Severity` |
| Event message or `"message"` field | Log body |
| Event name (if not default) | Log event_name |
| All other fields | Log attributes (as strings) |
| Event metadata (file, line, module) | Log code location attributes |
| Parent span context | Log trace_context |

**Default Event Name Filtering:** The default tracing event name format `"event <file>:<line>"` is considered ugly and is filtered out. Only explicitly set names are preserved.

**Sources:** [src/bridges/tracing.rs:429-477](), [src/bridges/tracing.rs:479-501]()

---

## Metrics Integration

When `enable_tracing_metrics` is enabled during configuration, the layer includes a `tracing_opentelemetry::MetricsLayer` that extracts metrics from tracing events:

```mermaid
graph TB
    subgraph "Application Code"
        MetricEvent["tracing::info_span!(<br/>  counter.requests = 1,<br/>  histogram.duration = 42<br/>)"]
    end
    
    subgraph "LogfireTracingLayerInner"
        EventCheck{"Field name<br/>starts with<br/>counter.*/<br/>histogram.*?"}
        MetricsLayer["tracing_opentelemetry::MetricsLayer"]
        Skip["Skip: not a metrics event"]
    end
    
    subgraph "OpenTelemetry"
        MeterProvider["MeterProvider<br/>Metric instruments"]
    end
    
    MetricEvent --> EventCheck
    EventCheck -->|Yes| MetricsLayer
    EventCheck -->|No| Skip
    MetricsLayer --> MeterProvider
```

**Metrics Layer Behavior:**
- Enabled via `enable_tracing_metrics` flag in configuration
- Processes events with metrics-prefixed fields
- Does NOT receive regular events (no performance overhead)
- Shares the same `MeterProvider` as the rest of the SDK

**Sources:** [src/bridges/tracing.rs:38-39](), [src/bridges/tracing.rs:217-230]()

---

## Attribute Enrichment

The integration adds several Logfire-specific attributes to spans and logs to enhance observability:

### Span Attributes

| Attribute | Value | Added When |
|-----------|-------|------------|
| `logfire.level_num` | 1-17 (TRACE=1, ERROR=17) | `on_new_span` |
| `logfire.span_type` | `"span"` or `"pending_span"` | `on_new_span` / pending emission |
| `logfire.pending_parent_id` | Parent span_id as string | Pending span emission |
| `code.filepath` | From tracing metadata | OpenTelemetry layer |
| `code.namespace` | Module path | OpenTelemetry layer |
| `code.lineno` | Line number | OpenTelemetry layer |
| `thread.id` | Thread ID | OpenTelemetry layer |
| `thread.name` | Thread name | OpenTelemetry layer |

### Log Attributes

| Attribute | Value | Source |
|-----------|-------|--------|
| `code.filepath` | Event file location | Event metadata |
| `code.lineno` | Event line number | Event metadata |
| `code.namespace` | Event module path | Event metadata |
| Event fields | String values | Field visitor |
| `logfire.json_schema` | `"{}"` (placeholder) | Export process |

**Sources:** [src/bridges/tracing.rs:171-185](), [src/bridges/tracing.rs:374-396](), [src/bridges/tracing.rs:466-476]()

---

## Level Conversion

The integration provides conversion functions between tracing and OpenTelemetry severity levels:

### Tracing Level to Severity

```
tracing::Level::ERROR  → Severity::Error  (17)
tracing::Level::WARN   → Severity::Warn   (13)
tracing::Level::INFO   → Severity::Info   (9)
tracing::Level::DEBUG  → Severity::Debug  (5)
tracing::Level::TRACE  → Severity::Trace  (1)
```

### Tracing Level to Log Level

A parallel conversion exists for the `log` crate integration, mapping tracing levels to `log::Level` values.

**Sources:** [src/bridges/tracing.rs:409-427]()

---

## Configuration and Usage

### Basic Setup with Global State

The most common pattern is to let Logfire configure the global tracing subscriber:

```rust
// Configure and install globally
let logfire = logfire::configure()
    .finish()?;

// Automatic tracing instrumentation works
tracing::info!("This goes to Logfire");
let span = tracing::span!(tracing::Level::INFO, "my span");
```

**Behavior:** The `LogfireTracingLayer` is installed as the global subscriber via `tracing::subscriber::set_global_default`.

### Local Configuration Pattern

For applications with existing tracing infrastructure, use `.local()` mode to avoid conflicting with global state:

```rust
// Create local instance
let logfire = logfire::configure()
    .local()  // Don't set global state
    .finish()?;

// Build custom subscriber with logfire layer
let subscriber = tracing_subscriber::registry()
    .with(logfire.tracing_layer());

tracing::subscriber::set_global_default(subscriber)?;
```

**Sources:** [src/usage/mod.rs:69-104]()

### Filter Configuration

The layer uses `EnvFilter` for runtime filtering:

```rust
// Set via environment variable
// RUST_LOG=info,my_crate::module=debug

// Or programmatically
let logfire = logfire::configure()
    .with_default_level_filter(LevelFilter::INFO)
    .finish()?;
```

The filter is evaluated before expensive span/event processing occurs, providing efficient runtime control.

**Sources:** [src/bridges/tracing.rs:32-33]()

---

## Testing Patterns

### Deterministic Testing

The test suite uses deterministic ID generation and timestamp normalization to produce stable snapshot tests:

**Test Configuration:**
```rust
let logfire = crate::configure()
    .local()
    .send_to_logfire(false)
    .with_additional_span_processor(SimpleSpanProcessor::new(
        DeterministicExporter::new(exporter.clone(), TEST_FILE, TEST_LINE)
    ))
    .with_advanced_options(
        AdvancedOptions::default()
            .with_id_generator(DeterministicIdGenerator::new())
    )
    .finish()?;
```

### Expected Output Structure

Test snapshots verify:
1. **Pending spans** are emitted before actual spans
2. **Span attributes** include Logfire-specific fields
3. **Events become logs** with proper context
4. **Parent-child relationships** are preserved

**Sources:** [src/bridges/tracing.rs:503-1510]()

---

## Implementation Details

### Span Extensions Usage

The integration stores state in tracing span extensions:

| Extension Type | Purpose |
|----------------|---------|
| `OtelData` | OpenTelemetry span builder and context (from `tracing-opentelemetry`) |
| `LogfirePendingSpanSent` | Marker to prevent duplicate pending span emission |

**Sources:** [src/bridges/tracing.rs:172-174](), [src/bridges/tracing.rs:199-205](), [src/bridges/tracing.rs:339]()

### Delegation Pattern

`LogfireTracingLayerInner` delegates most lifecycle methods to the underlying `OpenTelemetryLayer`, adding Logfire-specific behavior before or after:

**Method Delegation Order:**
1. `on_new_span`: Delegate first, then add attributes
2. `on_enter`: Delegate first, then emit pending span
3. `on_event`: Custom handling (no delegation)
4. `on_close`: Handle pending span, then delegate

This ensures compatibility with the standard OpenTelemetry tracing behavior while adding Logfire enhancements.

**Sources:** [src/bridges/tracing.rs:155-336]()

### Downcast Support

The layer implements `unsafe fn downcast_raw` to support runtime type inspection and dynamic layer composition:

```rust
unsafe fn downcast_raw(&self, id: TypeId) -> Option<*const ()> {
    if id == TypeId::of::<Self>() {
        Some(std::ptr::from_ref(self).cast())
    } else {
        unsafe { self.0.downcast_raw(id) }
    }
}
```

This allows layer users to query for specific layer types at runtime.

**Sources:** [src/bridges/tracing.rs:146-153](), [src/bridges/tracing.rs:292-298]()

---

## Key Architectural Patterns

### Pattern 1: Filtered Wrapper

```mermaid
graph LR
    Public["LogfireTracingLayer<br/>(public API)"]
    Filtered["Filtered wrapper<br/>with EnvFilter"]
    Inner["LogfireTracingLayerInner<br/>(implementation)"]
    
    Public --> Filtered
    Filtered --> Inner
```

**Rationale:** The `EnvFilter` is applied before the inner layer sees events, preventing expensive processing of filtered-out spans and events.

**Sources:** [src/bridges/tracing.rs:20-22](), [src/bridges/tracing.rs:29-48]()

### Pattern 2: Dual-Layer Composition

```mermaid
graph TB
    Inner["LogfireTracingLayerInner"]
    Otel["OpenTelemetryLayer<br/>(standard tracing-otel)"]
    Metrics["MetricsLayer<br/>(optional)"]
    
    Inner --> Otel
    Inner --> Metrics
    
    Note1["Otel: Gets all spans,<br/>NO events"]
    Note2["Metrics: Gets only<br/>metrics events"]
    
    Otel -.-> Note1
    Metrics -.-> Note2
```

**Rationale:** Separating concerns allows standard span handling via `tracing-opentelemetry` while custom-processing events for better Logfire integration.

**Sources:** [src/bridges/tracing.rs:51-57]()

### Pattern 3: Context Preservation

Events are exported with the parent span's context, maintaining distributed tracing relationships:

```rust
let context = if let Some(otel_data) = /* get from extensions */ {
    self.tracer.inner.sampled_context(otel_data)
} else {
    Context::new()
};

emit_event_as_log_span(&self.tracer, event, &context);
```

**Sources:** [src/bridges/tracing.rs:237-246]()

---

# Page: Log Crate Integration

# Log Crate Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridges/log.rs](src/bridges/log.rs)

</details>



## Purpose and Scope

This page documents the `LogfireLogger` bridge that integrates Rust's ubiquitous `log` crate with the Logfire telemetry system. This bridge allows applications and libraries using `log::info!`, `log::debug!`, and other standard logging macros to automatically send their log records through Logfire's OpenTelemetry pipeline without code changes.

For integration with the `tracing` crate (spans and structured events), see [Tracing Crate Integration](#5.1). For Logfire's own logging macros (`logfire::info!`, etc.), see [Logging](#3.2).

**Sources:** [src/bridges/log.rs:1-56]()

---

## Architecture Overview

The log crate integration acts as a transparent bridge, converting `log::Record` instances into OpenTelemetry log records while maintaining span context correlation.

```mermaid
graph TB
    subgraph "Application Code"
        LogMacro["log::info!()<br/>log::debug!()<br/>log::error!()"]
        ThirdParty["Third-party libraries<br/>using log crate"]
    end
    
    subgraph "Log Crate Infrastructure"
        LogFacade["log crate facade"]
        LogSet["log::set_logger()"]
        LogFilter["log::set_max_level()"]
    end
    
    subgraph "Logfire Bridge"
        LogfireLogger["LogfireLogger<br/>(implements log::Log)"]
        OnceInit["OnceLock initialization"]
        LevelFilter["tracer.filter.filter()"]
    end
    
    subgraph "Internal Processing"
        LogfireTracer["LogfireTracer::export_log()"]
        SpanContext["tracing::Span::current()<br/>.context()"]
        SeverityConv["level_to_severity()"]
    end
    
    subgraph "Enrichment"
        Metadata["Code location:<br/>file, line, module"]
        ThreadInfo["Thread:<br/>id, name"]
        JsonSchema["logfire.json_schema"]
    end
    
    subgraph "OpenTelemetry Pipeline"
        LoggerProvider["SdkLoggerProvider"]
        LogProcessor["BatchLogProcessor"]
        Exporters["Console + OTLP Exporters"]
    end
    
    LogMacro --> LogFacade
    ThirdParty --> LogFacade
    
    LogFacade --> LogfireLogger
    LogSet --> OnceInit
    LogFilter --> LevelFilter
    
    OnceInit --> LogfireLogger
    LogfireLogger --> LevelFilter
    LevelFilter --> LogfireTracer
    
    LogfireLogger --> SeverityConv
    LogfireLogger --> SpanContext
    LogfireLogger --> Metadata
    LogfireLogger --> ThreadInfo
    
    LogfireTracer --> LoggerProvider
    SeverityConv --> LoggerProvider
    SpanContext --> LoggerProvider
    Metadata --> LoggerProvider
    ThreadInfo --> LoggerProvider
    JsonSchema --> LoggerProvider
    
    LoggerProvider --> LogProcessor
    LogProcessor --> Exporters
```

**Key Integration Points:**
- `LogfireLogger` is registered as the global logger via `log::set_logger()`
- `log::set_max_level()` is set to match the tracer's filter level
- All log records flow through `LogfireLogger::log()` method
- Current span context is extracted automatically for correlation
- Log records are converted to OpenTelemetry format and batched

**Sources:** [src/bridges/log.rs:8-45]()

---

## LogfireLogger Component

### Structure and Initialization

The `LogfireLogger` struct is a minimal wrapper around `LogfireTracer`:

```mermaid
classDiagram
    class LogfireLogger {
        -tracer: LogfireTracer
        +init(tracer: LogfireTracer) &'static Self
        +max_level() LevelFilter
        +enabled(metadata: &Metadata) bool
        +log(record: &Record)
        +flush()
    }
    
    class LogfireTracer {
        +filter: EnvFilter
        +export_log(...)
        +enabled(metadata: &Metadata) bool
    }
    
    class OnceLock~LogfireLogger~ {
        +get_or_init(f: impl FnOnce) &T
    }
    
    LogfireLogger --> LogfireTracer : contains
    LogfireLogger --> OnceLock : stored in
    
    note for LogfireLogger "Implements log::Log trait"
```

**Singleton Pattern:** The logger is stored in a `static OnceLock<LogfireLogger>` to ensure only one instance exists per process. This is initialized during Logfire configuration via `LogfireLogger::init()`.

**Sources:** [src/bridges/log.rs:8-21]()

### Log Processing Flow

When a `log!` macro is invoked, the record flows through several stages:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant LogCrate as "log crate"
    participant Logger as "LogfireLogger"
    participant Tracer as "LogfireTracer"
    participant TracingSpan as "tracing::Span"
    participant OTel as "OpenTelemetry<br/>LoggerProvider"
    
    App->>LogCrate: log::info!("message")
    LogCrate->>Logger: enabled(&metadata)?
    Logger->>Tracer: tracer.enabled(metadata)
    Tracer-->>Logger: true/false
    Logger-->>LogCrate: true/false
    
    alt enabled
        LogCrate->>Logger: log(&record)
        Logger->>TracingSpan: Span::current().context()
        TracingSpan-->>Logger: SpanContext
        
        Logger->>Logger: level_to_severity(record.level())
        
        Logger->>Tracer: export_log(<br/>  event_name,<br/>  span_context,<br/>  body,<br/>  severity,<br/>  json_schema,<br/>  file, line, module,<br/>  attributes<br/>)
        
        Tracer->>OTel: Logger::emit(LogRecord)
        OTel->>OTel: Queue in BatchLogProcessor
    end
    
    note over Logger,OTel: Empty attributes array - no key-value pairs from log record
```

**Important Implementation Details:**
- **Line 29-41:** The `log()` method first checks `enabled()` to avoid unnecessary processing
- **Line 32:** Current span context is extracted via `tracing::Span::current().context()`
- **Line 39:** The `attributes` parameter is an empty slice `[]` - log records don't carry structured attributes
- **Line 44:** The `flush()` method is a no-op; flushing is handled by OpenTelemetry batch processors

**Sources:** [src/bridges/log.rs:23-45]()

---

## Severity Level Conversion

The `level_to_severity()` function maps `log::Level` enum values to OpenTelemetry `Severity` enum:

| log::Level | OpenTelemetry Severity | Description |
|------------|------------------------|-------------|
| `log::Level::Error` | `Severity::Error` | Error conditions |
| `log::Level::Warn` | `Severity::Warn` | Warning conditions |
| `log::Level::Info` | `Severity::Info` | Informational messages |
| `log::Level::Debug` | `Severity::Debug` | Debug-level messages |
| `log::Level::Trace` | `Severity::Trace` | Trace-level messages |

**Implementation:** This is a straightforward match expression at [src/bridges/log.rs:47-55]().

The converted severity appears in both `severity_text` (e.g., "INFO") and `severity_number` fields of the OpenTelemetry log record.

**Sources:** [src/bridges/log.rs:47-55]()

---

## Span Context Correlation

A critical feature of the log bridge is automatic correlation of log records with active tracing spans. This creates a unified observability view where logs are nested under their corresponding spans.

### Context Extraction Mechanism

```mermaid
graph LR
    subgraph "Before log::info!()"
        TracingSpan["tracing::span!(...)<br/>.entered()"]
        SpanStack["Thread-local<br/>span stack"]
    end
    
    subgraph "During LogfireLogger::log()"
        CurrentSpan["tracing::Span::current()"]
        GetContext[".context()"]
        SpanContext["OpenTelemetry<br/>SpanContext:<br/>trace_id, span_id,<br/>trace_flags"]
    end
    
    subgraph "Result"
        LogRecord["OpenTelemetry LogRecord<br/>with trace_context"]
        Backend["Logfire Platform<br/>shows log nested<br/>under span"]
    end
    
    TracingSpan --> SpanStack
    SpanStack --> CurrentSpan
    CurrentSpan --> GetContext
    GetContext --> SpanContext
    SpanContext --> LogRecord
    LogRecord --> Backend
    
    note["Line 32:<br/>tracing::Span::current()<br/>.context()"]
```

**Key Details:**
- **Line 32:** `tracing::Span::current()` retrieves the active span from thread-local storage
- `OpenTelemetrySpanExt::context()` extracts the OpenTelemetry span context (trace ID, span ID, flags)
- If no span is active, an empty/invalid context is used (trace_id and span_id are zeros)
- This mechanism works seamlessly with `tracing`-instrumented code and `tracing_opentelemetry`

**Test Evidence:** The test at [src/bridges/log.rs:74-1054]() demonstrates this behavior:
- Logs outside spans have invalid trace context (all zeros)
- Logs inside the "root span" have matching trace_id `000000000000000000000000000000f0` and span_id `00000000000000f0`

**Sources:** [src/bridges/log.rs:28-42](), [src/bridges/log.rs:105-112]()

---

## Attributes and Metadata

The log bridge enriches each log record with structured metadata beyond the log message itself. These attributes enable powerful filtering and analysis in the Logfire platform.

### Standard Attributes

| Attribute Key | Type | Source | Example |
|--------------|------|--------|---------|
| `code.filepath` | String | `record.file()` | `"src/bridges/log.rs"` |
| `code.lineno` | Int | `record.line()` | `102` |
| `code.namespace` | String | `record.module_path()` | `"logfire::bridges::log::tests"` |
| `logfire.json_schema` | String | Fixed value | `"{}"` (empty schema) |
| `thread.id` | Int | Current thread ID | `0` |
| `thread.name` | String | Current thread name | `"main"` |

### Attribute Population

```mermaid
graph TB
    LogRecord["log::Record"]
    
    subgraph "Code Location"
        File["record.file()"]
        Line["record.line()"]
        Module["record.module_path()"]
    end
    
    subgraph "Thread Information"
        ThreadId["std::thread::current()<br/>.id()"]
        ThreadName["std::thread::current()<br/>.name()"]
    end
    
    subgraph "Logfire Attributes"
        JsonSchema["logfire.json_schema<br/>= '{}'"]
    end
    
    LogRecord --> File
    LogRecord --> Line
    LogRecord --> Module
    
    File --> CodeFilepath["code.filepath"]
    Line --> CodeLineno["code.lineno"]
    Module --> CodeNamespace["code.namespace"]
    
    ThreadId --> ThreadIdAttr["thread.id"]
    ThreadName --> ThreadNameAttr["thread.name"]
    
    CodeFilepath --> OTelAttributes["OpenTelemetry<br/>LogRecord attributes"]
    CodeLineno --> OTelAttributes
    CodeNamespace --> OTelAttributes
    JsonSchema --> OTelAttributes
    ThreadIdAttr --> OTelAttributes
    ThreadNameAttr --> OTelAttributes
```

**Implementation Notes:**
- **Line 36-38:** Code location is extracted from the log record's metadata
- `Option<Cow<str>>` types allow for borrowed or owned strings
- Empty attributes array (`[]`) is passed at line 39 - the log crate doesn't support structured key-value logging
- The `logfire.json_schema` is always `"{}"` since log records don't have typed fields

**Test Output:** The snapshot at [src/bridges/log.rs:119-1053]() shows the exact attribute structure for each log record.

**Sources:** [src/bridges/log.rs:30-40]()

---

## Level Filtering

The log bridge respects the same `EnvFilter` configuration used by the tracing integration, ensuring consistent filtering behavior across both systems.

### Filter Evaluation Flow

```mermaid
sequenceDiagram
    participant LogCrate as "log crate"
    participant Logger as "LogfireLogger"
    participant Tracer as "LogfireTracer"
    participant EnvFilter as "EnvFilter"
    
    Note over LogCrate: log::set_max_level(filter.filter())
    
    LogCrate->>LogCrate: Check static max_level
    
    alt level <= max_level
        LogCrate->>Logger: enabled(&metadata)?
        Logger->>Tracer: tracer.enabled(metadata)
        Tracer->>EnvFilter: matches(metadata.level(),<br/>metadata.target())
        EnvFilter-->>Tracer: bool
        Tracer-->>Logger: bool
        Logger-->>LogCrate: bool
    else level > max_level
        Note over LogCrate: Filtered at compile time/<br/>static level check
    end
```

**Two-Stage Filtering:**

1. **Static Max Level:** Set via `log::set_max_level()` using the value from `tracer.filter.filter()` ([src/bridges/log.rs:18-20]()). This provides fast rejection of disabled log levels without heap allocation.

2. **Dynamic Filter:** The `enabled()` method delegates to `tracer.enabled(metadata)`, which evaluates the full `EnvFilter` rules including target-specific filtering.

**Configuration Example:**
```rust
// Set via RUST_LOG environment variable or builder
RUST_LOG=info,my_module=debug

// The max_level will be Debug (to allow my_module=debug)
// But most modules will be filtered to Info
```

**Sources:** [src/bridges/log.rs:18-26]()

---

## Usage Patterns

### Basic Integration

Applications using the `log` crate automatically benefit from Logfire integration after configuration:

```rust
// Configure Logfire (this sets up the log bridge automatically)
let logfire = logfire::configure()
    .with_token("your_token")
    .finish()?;

// Existing log macros now send to Logfire
log::info!("Application started");
log::debug!("Debug information: {}", value);
log::error!("Error occurred: {}", err);
```

The log bridge is initialized automatically when `send_to_logfire(true)` is set (the default) and `.local()` is NOT used. In local mode, global state is not modified.

**Sources:** Related to configuration system in [Configuration](#2.1)

### Span-Correlated Logging

Logs emitted within tracing spans are automatically correlated:

```rust
use tracing::span;

let span = span!(tracing::Level::INFO, "request_handler", request_id = 123);
let _guard = span.enter();

// This log will be associated with the span
log::info!("Processing request");

// So will logs from third-party libraries
some_library_function(); // May call log::debug! internally
```

The test at [src/bridges/log.rs:105-112]() demonstrates this pattern, showing how logs inherit the trace_id and span_id from the active span.

**Sources:** [src/bridges/log.rs:105-112]()

### Testing with Custom Logger Instance

For testing, you can create a `LogfireLogger` directly without global registration:

```rust
let log_exporter = InMemoryLogExporter::default();

let logfire = logfire::configure()
    .local() // Don't set global state
    .send_to_logfire(false)
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(
                SimpleLogProcessor::new(log_exporter.clone())
            )
    )
    .finish()?;

// Create logger instance for testing
let lf_logger = LogfireLogger {
    tracer: logfire.tracer.clone(),
};

// Use logger parameter syntax
log::info!(logger: lf_logger, "test message");

// Verify
let logs = log_exporter.get_emitted_logs()?;
```

This pattern is used in tests to avoid global state pollution. See [src/bridges/log.rs:74-117]().

**Sources:** [src/bridges/log.rs:74-117]()

---

## Console Output

Log records processed by the bridge are formatted for console output when console export is enabled. The console output includes timestamps, severity level, target, and message.

### Console Format

The test at [src/bridges/log.rs:1056-1107]() shows the formatted output:

```
1970-01-01T00:00:00.000000Z  INFO logfire::bridges::log::tests root event
1970-01-01T00:00:00.000001Z  INFO logfire::bridges::log::tests root event with target
1970-01-01T00:00:00.000002Z  INFO logfire::bridges::log::tests root span
1970-01-01T00:00:00.000003Z  INFO logfire::bridges::log::tests hello world log
1970-01-01T00:00:00.000004Z  WARN logfire::bridges::log::tests warning log
1970-01-01T00:00:00.000005Z ERROR logfire::bridges::log::tests error log
1970-01-01T00:00:00.000006Z TRACE logfire::bridges::log::tests trace log
```

**Format Components:**
- ISO 8601 timestamp with microsecond precision
- Severity level (INFO, WARN, ERROR, DEBUG, TRACE)
- Target (module path from `record.module_path()`)
- Message body

The console output respects the `ConsoleOptions::with_min_log_level()` configuration for filtering.

**Sources:** [src/bridges/log.rs:1056-1107]()

---

## Testing Utilities

### InMemory Log Verification

Tests can capture and verify log records using `InMemoryLogExporter`:

```rust
let log_exporter = InMemoryLogExporter::default();

// Configure with in-memory exporter
let logfire = logfire::configure()
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(
                SimpleLogProcessor::new(log_exporter.clone())
            )
    )
    .finish()?;

// Emit logs...
log::info!("test");

// Retrieve and verify
let logs = log_exporter.get_emitted_logs()?;
assert_eq!(logs.len(), 1);
assert_eq!(logs[0].record.body, Some("test"));
```

### Deterministic Testing

The `test_utils` module provides utilities for deterministic log testing:

| Utility | Purpose |
|---------|---------|
| `DeterministicIdGenerator` | Generates predictable trace/span IDs |
| `make_deterministic_logs()` | Normalizes timestamps and thread IDs |
| `remap_timestamps_in_console_output()` | Replaces timestamps for snapshot testing |

Example from [src/bridges/log.rs:74-118]():

```rust
let logfire = configure()
    .with_advanced_options(
        AdvancedOptions::default()
            .with_id_generator(DeterministicIdGenerator::new())
            .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
    )
    .finish()?;

// ... emit logs ...

let logs = make_deterministic_logs(logs, TEST_FILE, TEST_LINE);
assert_debug_snapshot!(logs); // Stable snapshot comparison
```

**Sources:** [src/bridges/log.rs:74-118]()

---

## Limitations and Design Decisions

### No Structured Attributes from log Crate

The standard `log` crate does not support structured key-value attributes (unlike `tracing`). Therefore:

- The `attributes` parameter to `export_log()` is always an empty slice `[]` (line 39)
- Only metadata attributes (code location, thread info) are added
- For structured logging, use `tracing::info!` with fields or `logfire::info!` macros instead

### Empty JSON Schema

Log records always have `logfire.json_schema = "{}"` because:
- The log crate provides unstructured string messages
- No type information is available for validation or schema inference
- This differs from `logfire::info!` and `tracing::info!` which can include typed fields

### No Direct Flush Control

The `log::Log::flush()` method is implemented as a no-op (line 44) because:
- Flushing is controlled by OpenTelemetry's `BatchLogProcessor`
- Use `logfire.force_flush()` or `ShutdownGuard` for explicit flushing
- See [Lifecycle Management](#4.3) for proper shutdown patterns

**Sources:** [src/bridges/log.rs:28-45]()

---

## Integration with Configuration

The log bridge is automatically initialized during Logfire configuration when appropriate conditions are met:

**Automatic Initialization When:**
- `send_to_logfire(true)` is set (default behavior)
- `.local()` is NOT called (local mode skips global state registration)

**Manual Control:**
- Use `.local()` to prevent global logger registration (useful for testing)
- The `LogfireLogger` is still created but not registered as the global logger
- Applications can access it via `logfire.tracer` for manual usage

**Related Configuration Options:**
- `with_default_level_filter()` controls the `EnvFilter` used by the tracer
- `ConsoleOptions::with_min_log_level()` controls console output filtering
- See [Configuration API](#4.2) for complete reference

**Sources:** [src/bridges/log.rs:8-21](), related to configuration system

---

## Comparison with Other Logging Methods

| Method | Structured Attributes | Span Correlation | Source |
|--------|----------------------|------------------|---------|
| `log::info!()` via `LogfireLogger` | ❌ (metadata only) | ✅ Automatic | This page |
| `tracing::info!()` via `LogfireTracingLayer` | ✅ Full support | ✅ Automatic | [Tracing Integration](#5.1) |
| `logfire::info!()` macros | ✅ Full support | ✅ Automatic | [Logging](#3.2) |

**Recommendation:** Use `logfire::info!()` or `tracing::info!()` for new code. The log bridge exists primarily to support existing libraries and code that already uses the `log` crate.

**Sources:** [src/bridges/log.rs:1-56]()

---

# Page: Web Framework Integration

# Web Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/actix-web.rs](examples/actix-web.rs)
- [examples/axum.rs](examples/axum.rs)

</details>



## Purpose and Scope

This document explains how logfire-rust integrates with popular Rust web frameworks to provide automatic HTTP request instrumentation and telemetry collection. It covers middleware setup, automatic trace and metric generation, and patterns for custom instrumentation within request handlers.

The primary frameworks documented are:
- **Axum**: Using `axum-tracing-opentelemetry` and `axum-otel-metrics` middleware
- **Actix-web**: Using `opentelemetry-instrumentation-actix-web` middleware

For details on how the underlying tracing and logging integration works, see [Tracing Crate Integration](#5.1) and [Log Crate Integration](#5.2). For AWS Lambda-specific web service patterns, see [AWS Lambda Integration](#7.1).

## Architecture Overview

Web framework integration in logfire-rust follows a layered middleware pattern where OpenTelemetry-compatible middleware components automatically instrument HTTP requests. Logfire's configuration sets up the global OpenTelemetry providers that these middleware layers connect to.

### Integration Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        RouteHandlers["Route Handlers<br/>/users, /health, etc."]
        CustomSpans["logfire::span!<br/>Custom Business Logic"]
        CustomLogs["logfire::info!<br/>Custom Events"]
        CustomMetrics["logfire::u64_counter<br/>Application Metrics"]
    end
    
    subgraph "Framework Middleware Stack"
        TracingMW["Tracing Middleware<br/>OtelAxumLayer / RequestTracing"]
        MetricsMW["Metrics Middleware<br/>HttpMetricsLayerBuilder / RequestMetrics"]
        CustomMW["Custom Middleware<br/>metrics_middleware / CustomRequestCount"]
        FrameworkLogger["Framework Logger<br/>Logger::default()"]
    end
    
    subgraph "Logfire Global State"
        TracerProvider["SdkTracerProvider<br/>Configured by logfire::configure()"]
        MeterProvider["SdkMeterProvider<br/>Configured by logfire::configure()"]
        LoggerProvider["SdkLoggerProvider<br/>Configured by logfire::configure()"]
    end
    
    subgraph "OpenTelemetry Exporters"
        OTLPSpan["OTLP Span Exporter"]
        OTLPMetric["OTLP Metric Exporter"]
        OTLPLog["OTLP Log Exporter"]
        ConsoleOut["Console Exporter"]
    end
    
    RouteHandlers --> CustomSpans
    RouteHandlers --> CustomLogs
    RouteHandlers --> CustomMetrics
    
    CustomSpans --> TracingMW
    CustomLogs --> LoggerProvider
    CustomMetrics --> MeterProvider
    
    TracingMW --> TracerProvider
    MetricsMW --> MeterProvider
    CustomMW --> MeterProvider
    FrameworkLogger --> LoggerProvider
    
    TracerProvider --> OTLPSpan
    TracerProvider --> ConsoleOut
    MeterProvider --> OTLPMetric
    LoggerProvider --> OTLPLog
    LoggerProvider --> ConsoleOut
```

Sources: [examples/axum.rs:1-223](), [examples/actix-web.rs:1-244]()

The key architectural principle is that logfire initialization ([logfire::configure().finish()]) sets up global OpenTelemetry providers, which framework-specific middleware layers automatically connect to without requiring explicit wiring.

### Request Flow with Instrumentation

```mermaid
sequenceDiagram
    participant Client
    participant Framework as "Web Framework<br/>(Axum/Actix)"
    participant TracingMW as "Tracing Middleware"
    participant MetricsMW as "Metrics Middleware"
    participant Handler as "Route Handler"
    participant Logfire as "Logfire Tracer/Logger"
    participant OTel as "OpenTelemetry SDK"
    
    Client->>Framework: HTTP Request
    Framework->>TracingMW: Enter middleware
    TracingMW->>OTel: Create span<br/>"HTTP GET /users/123"
    TracingMW->>MetricsMW: Pass request
    
    MetricsMW->>Handler: Call handler
    
    Note over Handler: Business logic executes
    Handler->>Logfire: logfire::span!("Fetching user")
    Logfire->>OTel: Create child span
    
    Handler->>Logfire: logfire::info!("User found")
    Logfire->>OTel: Emit log with span context
    
    Handler->>Logfire: REQUEST_COUNTER.add(1)
    Logfire->>OTel: Record metric
    
    Handler-->>MetricsMW: Return response
    MetricsMW->>OTel: Record http.request.duration
    MetricsMW->>OTel: Record http.request.size
    MetricsMW-->>TracingMW: Pass response
    
    TracingMW->>OTel: End span<br/>Add http.status_code
    TracingMW-->>Framework: Return response
    Framework-->>Client: HTTP Response
    
    Note over OTel: Batch processor<br/>exports periodically
```

Sources: [examples/axum.rs:59-101](), [examples/actix-web.rs:49-87]()

## Axum Integration

### Setup and Configuration

Axum integration uses two primary middleware libraries that work with OpenTelemetry:

| Middleware | Purpose | Key Types |
|------------|---------|-----------|
| `axum-tracing-opentelemetry` | Automatic request tracing | `OtelAxumLayer`, `OtelInResponseLayer` |
| `axum-otel-metrics` | HTTP semantic conventions metrics | `HttpMetricsLayerBuilder` |

The initialization sequence follows this pattern:

```mermaid
graph LR
    Init["logfire::configure().finish()"]
    Guard["logfire.shutdown_guard()"]
    Router["Router::new()"]
    Routes["Add routes"]
    Layers["Apply middleware layers"]
    Serve["axum::serve()"]
    
    Init --> Guard
    Guard --> Router
    Router --> Routes
    Routes --> Layers
    Layers --> Serve
```

Sources: [examples/axum.rs:59-79]()

### Middleware Stack Construction

The middleware stack is applied in [examples/axum.rs:81-92]():

| Layer Order | Middleware | Function |
|-------------|------------|----------|
| 1 (outer) | `OtelAxumLayer` | Creates parent span for each HTTP request with filtering |
| 2 | `OtelInResponseLayer` | Injects trace context into response headers |
| 3 | `HttpMetricsLayerBuilder` | Records HTTP semantic convention metrics |
| 4 (inner) | Custom `metrics_middleware` | Records application-specific metrics |

The middleware is configured with:
- **Route filtering**: [examples/axum.rs:88]() excludes `/health` endpoint from tracing via `.filter(|path| !path.starts_with("/health"))`
- **Automatic metrics**: Includes `http.request.duration`, `http.request.size`, `http.response.size` following [OpenTelemetry HTTP semantic conventions](https://github.com/open-telemetry/semantic-conventions/blob/main/docs/http/http-metrics.md)

### Handler Instrumentation Pattern

Route handlers use the `.instrument()` pattern to attach custom spans:

```mermaid
graph TB
    HandlerFn["async fn get_user"]
    AsyncBlock["async block"]
    InstrumentCall[".instrument(logfire::span!)"]
    AwaitCall[".await"]
    
    HandlerFn --> AsyncBlock
    AsyncBlock --> InstrumentCall
    InstrumentCall --> AwaitCall
    
    subgraph "Span Context"
        ParentSpan["Parent: HTTP GET /users/{id}<br/>(from OtelAxumLayer)"]
        ChildSpan["Child: Fetching user {user_id}<br/>(from logfire::span!)"]
        GrandchildSpan["Grandchild: Database query<br/>(from nested .instrument())"]
    end
    
    InstrumentCall -.-> ChildSpan
    ChildSpan -.-> ParentSpan
    GrandchildSpan -.-> ChildSpan
```

Sources: [examples/axum.rs:103-136]()

Example from [examples/axum.rs:103-136]():
- Outer span created by middleware: `"HTTP GET /users/{id}"`
- Handler span: `logfire::span!("Fetching user {user_id}")`
- Nested operation span: `logfire::span!("Database query for user")`

### Custom Metrics Implementation

Custom metrics use OpenTelemetry instruments initialized via logfire:

```mermaid
graph LR
    LazyStatic["LazyLock<Counter<u64>>"]
    LogfireCounter["logfire::u64_counter()"]
    Builder["with_description()<br/>with_unit()"]
    Build["build()"]
    Middleware["metrics_middleware"]
    Add["REQUEST_COUNTER.add()"]
    
    LazyStatic --> LogfireCounter
    LogfireCounter --> Builder
    Builder --> Build
    Middleware --> Add
    Add --> LazyStatic
```

Sources: [examples/axum.rs:39-44](), [examples/axum.rs:204-222]()

The counter is defined in [examples/axum.rs:39-44]():
- Instrument type: `Counter<u64>`
- Name: `"http_requests_total"`
- Unit: `"{request}"`
- Attributes: `method`, `status_code`, `route`

## Actix-web Integration

### Setup and Configuration

Actix-web integration uses the `opentelemetry-instrumentation-actix-web` crate:

| Component | Type | Purpose |
|-----------|------|---------|
| `RequestTracing` | Middleware | Creates spans for HTTP requests |
| `RequestMetrics` | Middleware | Records HTTP semantic convention metrics |
| Custom middleware | Transform | Application-specific instrumentation |

The initialization in [examples/actix-web.rs:49-78]() follows this pattern:

```mermaid
graph TB
    Init["logfire::configure().finish()"]
    Guard["logfire.shutdown_guard()"]
    HttpServer["HttpServer::new()"]
    AppFactory["App::new()"]
    WrapLayers["Apply .wrap() layers"]
    Routes["Configure routes"]
    Bind["bind() + run()"]
    
    Init --> Guard
    Guard --> HttpServer
    HttpServer --> AppFactory
    AppFactory --> WrapLayers
    WrapLayers --> Routes
    Routes --> Bind
```

Sources: [examples/actix-web.rs:49-78]()

### Middleware Stack Composition

The middleware stack in [examples/actix-web.rs:59-70]() is applied in reverse order (outer to inner):

| Wrap Order | Middleware | Function |
|------------|------------|----------|
| 1 (first wrap) | `RequestTracing::new()` | OpenTelemetry request tracing |
| 2 | `RequestMetrics::default()` | HTTP semantic convention metrics |
| 3 | `CustomRequestCount` | Custom metric recording |
| 4 | `Logger::default()` | Actix-web request logging |
| 5 (last wrap) | `DefaultHeaders` | Response header injection |

### Custom Middleware Transform Pattern

Actix-web uses the `Transform` and `Service` traits for middleware implementation:

```mermaid
graph TB
    Transform["CustomRequestCount<br/>(Transform trait)"]
    NewTransform["new_transform()"]
    Service["CustomRequestCountMiddleware<br/>(Service trait)"]
    Call["call(req: ServiceRequest)"]
    Future["LocalBoxFuture"]
    Counter["REQUEST_COUNTER.add()"]
    
    Transform --> NewTransform
    NewTransform --> Service
    Service --> Call
    Call --> Future
    Future --> Counter
```

Sources: [examples/actix-web.rs:189-243]()

The implementation in [examples/actix-web.rs:189-243]() demonstrates:
1. **Transform implementation**: [examples/actix-web.rs:191-206]() creates the middleware service
2. **Service implementation**: [examples/actix-web.rs:212-243]() processes requests
3. **Metric recording**: [examples/actix-web.rs:232-239]() records counter after response completes

### Handler Instrumentation

Handler instrumentation follows the same `.instrument()` pattern as Axum:

```mermaid
graph LR
    Handler["async fn get_user"]
    PathExtract["web::Path<u32>"]
    AsyncBlock["async { ... }"]
    Instrument[".instrument(logfire::span!)"]
    Await[".await"]
    
    Handler --> PathExtract
    Handler --> AsyncBlock
    AsyncBlock --> Instrument
    Instrument --> Await
```

Sources: [examples/actix-web.rs:89-123]()

Example from [examples/actix-web.rs:89-123]():
- Middleware span: `"HTTP GET /users/{id}"` (automatic)
- Handler span: `logfire::span!("Fetching user {user_id}")` (manual)
- Nested span: `logfire::span!("Database query for user")` (manual)

## Common Patterns Across Frameworks

### Initialization Pattern

Both frameworks follow the same initialization pattern:

```mermaid
graph LR
    A["logfire::configure()"]
    B["Add configuration<br/>(optional)"]
    C["finish()"]
    D["shutdown_guard()"]
    E["Start server"]
    F["Server runs..."]
    G["Drop guard<br/>(automatic cleanup)"]
    
    A --> B --> C --> D --> E --> F --> G
```

Sources: [examples/axum.rs:59-63](), [examples/actix-web.rs:50-55]()

Key points:
- Logfire is initialized before server creation
- `shutdown_guard()` ensures proper cleanup on process exit
- No explicit wiring between logfire and middleware is required

### Span Hierarchy Construction

Both frameworks create consistent span hierarchies:

```mermaid
graph TD
    Request["Incoming HTTP Request"]
    FrameworkSpan["Framework Middleware Span<br/>GET /users/123<br/>http.method, http.route, etc."]
    HandlerSpan["Handler Span<br/>Fetching user {user_id}"]
    BusinessSpan["Business Logic Span<br/>Database query for user"]
    LogEvent["Log Events<br/>logfire::info!, logfire::error!"]
    
    Request --> FrameworkSpan
    FrameworkSpan --> HandlerSpan
    HandlerSpan --> BusinessSpan
    HandlerSpan --> LogEvent
    BusinessSpan --> LogEvent
    
    style FrameworkSpan fill:#f9f9f9
    style HandlerSpan fill:#f9f9f9
    style BusinessSpan fill:#f9f9f9
```

Sources: [examples/axum.rs:103-136](), [examples/actix-web.rs:89-123]()

### Metrics Collection Pattern

Both frameworks use identical metric collection patterns:

| Pattern Element | Implementation |
|----------------|----------------|
| Instrument initialization | `LazyLock<Counter<u64>>` static variable |
| Instrument creation | `logfire::u64_counter("name").with_description().build()` |
| Recording | `COUNTER.add(value, &[KeyValue::new(key, value)])` |
| Attribute keys | `"method"`, `"status_code"`, `"route"` |

Sources: [examples/axum.rs:39-44](), [examples/axum.rs:204-222](), [examples/actix-web.rs:29-34](), [examples/actix-web.rs:226-241]()

### Logging Pattern

Both frameworks use the same logging macros within handlers:

```mermaid
graph TD
    Handler["Route Handler Execution"]
    
    subgraph "Log Levels"
        Info["logfire::info!<br/>Normal operations"]
        Debug["logfire::debug!<br/>Detailed diagnostics"]
        Warn["logfire::warn!<br/>Warning conditions"]
        Error["logfire::error!<br/>Error conditions"]
    end
    
    Handler --> Info
    Handler --> Debug
    Handler --> Warn
    Handler --> Error
    
    Info --> SpanContext["Automatic Span Context<br/>Correlation"]
    Debug --> SpanContext
    Warn --> SpanContext
    Error --> SpanContext
```

Sources: [examples/axum.rs:96-120](), [examples/actix-web.rs:82-108]()

All logs automatically include the current span context, enabling correlation between logs and traces without manual context propagation.

## Middleware Stack Architecture

### Layer Composition Model

Web framework middleware in Rust follows an onion model where outer layers wrap inner layers:

```mermaid
graph TB
    subgraph "Request Path (Inbound)"
        ReqIn["HTTP Request"]
        Layer1In["Tracing Layer<br/>(creates parent span)"]
        Layer2In["Metrics Layer<br/>(starts timer)"]
        Layer3In["Custom Layer<br/>(app logic)"]
        HandlerIn["Route Handler<br/>(business logic)"]
    end
    
    subgraph "Response Path (Outbound)"
        HandlerOut["Route Handler<br/>(returns response)"]
        Layer3Out["Custom Layer<br/>(records metrics)"]
        Layer2Out["Metrics Layer<br/>(records duration)"]
        Layer1Out["Tracing Layer<br/>(ends span)"]
        ResOut["HTTP Response"]
    end
    
    ReqIn --> Layer1In --> Layer2In --> Layer3In --> HandlerIn
    HandlerIn -.-> HandlerOut
    HandlerOut --> Layer3Out --> Layer2Out --> Layer1Out --> ResOut
```

Sources: [examples/axum.rs:81-92](), [examples/actix-web.rs:59-70]()

### OpenTelemetry Context Propagation

The middleware stack maintains OpenTelemetry context through the request lifecycle:

| Phase | Context Action | Responsible Component |
|-------|---------------|----------------------|
| Request start | Extract trace context from headers | `OtelAxumLayer` / `RequestTracing` |
| Span creation | Set active span in context | Tracing middleware |
| Handler execution | Inherit parent context | `logfire::span!` macros |
| Response generation | Inject trace context into headers | `OtelInResponseLayer` |
| Request end | End span, flush to exporters | Batch processors |

Sources: [examples/axum.rs:88-89](), [examples/actix-web.rs:61-62]()

### Telemetry Data Flow

```mermaid
graph LR
    subgraph "Middleware Layer"
        AutoSpan["Automatic Span<br/>(middleware)"]
        AutoMetric["Automatic Metrics<br/>(HTTP conventions)"]
    end
    
    subgraph "Handler Layer"
        ManualSpan["Manual Spans<br/>(logfire::span!)"]
        ManualLog["Manual Logs<br/>(logfire::info!)"]
        ManualMetric["Manual Metrics<br/>(u64_counter)"]
    end
    
    subgraph "OpenTelemetry SDK"
        SpanProc["Batch Span Processor"]
        LogProc["Batch Log Processor"]
        MetricReader["Periodic Metric Reader"]
    end
    
    subgraph "Exporters"
        OTLP["OTLP Exporter"]
        Console["Console Exporter"]
    end
    
    AutoSpan --> SpanProc
    ManualSpan --> SpanProc
    
    ManualLog --> LogProc
    
    AutoMetric --> MetricReader
    ManualMetric --> MetricReader
    
    SpanProc --> OTLP
    SpanProc --> Console
    LogProc --> OTLP
    LogProc --> Console
    MetricReader --> OTLP
```

Sources: [examples/axum.rs:59-222](), [examples/actix-web.rs:49-243]()

All telemetry data (automatic and manual) flows through the same OpenTelemetry providers configured by `logfire::configure()`, ensuring consistent export configuration and processing behavior.

---

# Page: Export and Output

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

# Page: OTLP Exporters

# OTLP Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/config.rs](src/config.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



This document covers the OpenTelemetry Protocol (OTLP) exporters used by logfire-rust to send telemetry data to the Logfire platform. OTLP exporters handle the transmission of spans, logs, and metrics over HTTP or gRPC protocols.

For information about console output for local development, see [Console Output](#6.2). For custom exporters and processors, see [Custom Exporters](#6.3).

## Overview

The logfire-rust SDK uses OTLP exporters from the `opentelemetry-otlp` crate to transmit telemetry data to the Logfire backend. The SDK supports three different OTLP protocols through Cargo feature flags:
- **HTTP with Protocol Buffers** (default) - Smallest binary size, good performance
- **gRPC with Tonic** - Bi-directional streaming support
- **HTTP with JSON** - Human-readable format for debugging

All exporters are created and managed in a dedicated background tokio runtime to ensure non-blocking operation and proper telemetry suppression.

Sources: [Cargo.toml:98-115](), [src/logfire.rs:687-788]()

## Feature Flags

The OTLP export protocol is selected at compile time through Cargo features. Only one export protocol should be enabled at a time.

| Feature Flag | Protocol | Dependencies | Use Case |
|--------------|----------|--------------|----------|
| `export-http-protobuf` | HTTP + Protobuf | `reqwest-client`, `reqwest-rustls`, `http-proto` | Default, production use (smaller binaries) |
| `export-grpc` | gRPC + Tonic | `grpc-tonic`, `tls`, `http`, `tonic` | When bi-directional streaming is needed |
| `export-http-json` | HTTP + JSON | `reqwest-client`, `reqwest-rustls`, `http-json` | Debugging, human-readable payloads |

### Default Configuration

The default feature set includes `export-http-protobuf`:

```toml
[features]
default = ["data-dir", "export-http-protobuf"]
```

Sources: [Cargo.toml:98-115]()

### Enabling Alternative Protocols

To use gRPC instead of HTTP:

```toml
[dependencies]
logfire = { version = "0.9", default-features = false, features = ["export-grpc"] }
```

To use HTTP with JSON encoding:

```toml
[dependencies]
logfire = { version = "0.9", default-features = false, features = ["export-http-json"] }
```

Sources: [Cargo.toml:100-115]()

## Region Detection

The Logfire platform operates in multiple geographic regions. The SDK automatically detects the appropriate regional endpoint from the token format.

```mermaid
flowchart TD
    Token["Token: pylf_v1_us_abc123..."]
    Parse["Parse Token Pattern<br/>(get_base_url_from_token)"]
    Regex["Regex Pattern:<br/>pylf_v{version}_{region}_{token}"]
    
    US["US Region<br/>logfire-us.pydantic.dev"]
    EU["EU Region<br/>logfire-eu.pydantic.dev"]
    Default["Default to US<br/>(fallback)"]
    
    Token --> Parse
    Parse --> Regex
    Regex -->|"region = 'us'"| US
    Regex -->|"region = 'eu'"| EU
    Regex -->|"unrecognized"| Default
    
    US --> BaseURL["Base URL"]
    EU --> BaseURL
    Default --> BaseURL
```

**Token Format Detection**

The function `get_base_url_from_token` uses a regex pattern to extract the region from the token:

```
Pattern: pylf_v(?P<version>[0-9]+)_(?P<region>[a-z]+)_(?P<token>[a-zA-Z0-9]+)
```

Supported regions:
- `us` → `https://logfire-us.pydantic.dev`
- `eu` → `https://logfire-eu.pydantic.dev`
- Other/invalid → Defaults to US region

Sources: [src/config.rs:450-483]()

### Override Base URL

The automatically detected URL can be overridden using `AdvancedOptions`:

```rust
use logfire::config::AdvancedOptions;

let logfire = logfire::configure()
    .with_token("your_token")
    .with_advanced_options(
        AdvancedOptions::default()
            .with_base_url("https://custom-endpoint.example.com")
    )
    .finish()?;
```

Sources: [src/config.rs:406-411](), [src/logfire.rs:368-375]()

## Export Architecture

OTLP exporters are created inside a dedicated background tokio runtime to ensure proper async operation and telemetry suppression. The exporters are wrapped in batch processors that aggregate telemetry data before transmission.

```mermaid
flowchart TB
    subgraph MainThread["Main Thread"]
        Config["LogfireConfigBuilder"]
        SpawnRuntime["spawn_runtime_and_exporters()"]
    end
    
    subgraph BackgroundThread["Background Thread<br/>'logfire-export-runtime'"]
        TokioRT["Tokio Runtime<br/>(current_thread)"]
        SuppressGuard["Telemetry Suppression<br/>(Context Guard)"]
        
        CreateExporters["Create Exporters<br/>(in thread::scope)"]
        
        SpanExp["span_exporter()<br/>OTLP Span Exporter"]
        LogExp["log_exporter()<br/>OTLP Log Exporter"]
        MetricExp["metric_exporter()<br/>OTLP Metric Exporter"]
        
        SpanProc["BatchSpanProcessor<br/>(500ms delay)"]
        LogProc["BatchLogProcessor"]
        MetricReader["PeriodicReader"]
    end
    
    subgraph Providers["OpenTelemetry Providers"]
        TracerProvider["SdkTracerProvider"]
        LoggerProvider["SdkLoggerProvider"]
        MeterProvider["SdkMeterProvider"]
    end
    
    Config --> SpawnRuntime
    SpawnRuntime --> TokioRT
    TokioRT --> SuppressGuard
    TokioRT --> CreateExporters
    
    CreateExporters --> SpanExp
    CreateExporters --> LogExp
    CreateExporters --> MetricExp
    
    SpanExp --> SpanProc
    LogExp --> LogProc
    MetricExp --> MetricReader
    
    SpanProc --> TracerProvider
    LogProc --> LoggerProvider
    MetricReader --> MeterProvider
```

**Key Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `spawn_runtime_and_exporters()` | Function | Creates background runtime and all exporters |
| `tokio::runtime::Builder` | Runtime | Current-thread tokio runtime for async operations |
| `span_exporter()` | Function | Creates OTLP span exporter with configured endpoint |
| `log_exporter()` | Function | Creates OTLP log exporter with configured endpoint |
| `metric_exporter()` | Function | Creates OTLP metric exporter with configured endpoint |
| `BatchSpanProcessor` | Processor | Batches spans before export (500ms delay) |
| `BatchLogProcessor` | Processor | Batches log records before export |
| `PeriodicReader` | Reader | Periodically reads and exports metrics |

Sources: [src/logfire.rs:687-788]()

### Telemetry Suppression

The background runtime uses OpenTelemetry's telemetry suppression to prevent the export process itself from generating additional telemetry, which would create noise and potential infinite loops:

```rust
.on_thread_start(|| {
    let suppress_guard = Context::enter_telemetry_suppressed_scope();
    SUPPRESS_GUARD.with(|guard| {
        *guard.borrow_mut() = Some(suppress_guard);
    });
})
```

This ensures that internal HTTP requests and logging from the export process do not trigger new telemetry events.

Sources: [src/logfire.rs:707-719]()

## Batch Processing Configuration

Each telemetry signal uses a batch processor to aggregate data before export, reducing network overhead.

```mermaid
graph LR
    subgraph Spans["Span Processing"]
        SpanGen["Span Generation"]
        SpanBatch["BatchSpanProcessor<br/>Delay: 500ms<br/>Max Queue: 2048<br/>Max Export Batch: 512"]
        SpanExport["OTLP Export"]
        SpanGen --> SpanBatch
        SpanBatch --> SpanExport
    end
    
    subgraph Logs["Log Processing"]
        LogGen["Log Generation"]
        LogBatch["BatchLogProcessor<br/>Default Config"]
        LogExport["OTLP Export"]
        LogGen --> LogBatch
        LogBatch --> LogExport
    end
    
    subgraph Metrics["Metric Processing"]
        MetricGen["Metric Recording"]
        MetricReader["PeriodicReader<br/>Default Interval"]
        MetricExport["OTLP Export"]
        MetricGen --> MetricReader
        MetricReader --> MetricExport
    end
```

### Span Batch Configuration

Spans use a customized batch configuration with a 500ms scheduled delay to match the Python SDK's behavior:

```rust
BatchSpanProcessor::builder(exporter, runtime::Tokio)
    .with_batch_config(
        BatchConfigBuilder::default()
            .with_scheduled_delay(Duration::from_millis(500))
            .build(),
    )
    .build()
```

The default OpenTelemetry batch config provides:
- Max queue size: 2048 spans
- Max export batch size: 512 spans
- Export timeout: 30 seconds

Sources: [src/logfire.rs:745-754]()

### Log Batch Configuration

Logs use the default `BatchLogProcessor` configuration from OpenTelemetry, wrapped in a `LogProcessorShutdownHack` to work around shutdown ordering issues:

```rust
LogProcessorShutdownHack::new(
    BatchLogProcessor::builder(exporter, runtime::Tokio).build()
)
```

Sources: [src/logfire.rs:756-762]()

### Metrics Periodic Reader

Metrics use a `PeriodicReader` that collects and exports at regular intervals:

```rust
PeriodicReader::builder(exporter, runtime::Tokio).build()
```

The default collection interval is typically 60 seconds, though this is configurable through OpenTelemetry SDK settings.

Sources: [src/logfire.rs:764-771]()

## Authentication

All OTLP exporters authenticate using HTTP Authorization headers with the Logfire token.

```mermaid
flowchart LR
    Token["Logfire Token<br/>(from config/env/file)"]
    Headers["HTTP Headers<br/>HashMap<String, String>"]
    Bearer["Authorization:<br/>Bearer {token}"]
    
    SpanExp["Span Exporter"]
    LogExp["Log Exporter"]
    MetricExp["Metric Exporter"]
    
    Token --> Headers
    Headers --> Bearer
    
    Bearer --> SpanExp
    Bearer --> LogExp
    Bearer --> MetricExp
    
    SpanExp --> Endpoint1["POST /v1/traces"]
    LogExp --> Endpoint2["POST /v1/logs"]
    MetricExp --> Endpoint3["POST /v1/metrics"]
```

**Authentication Flow**

When `send_to_logfire` is enabled and a token is present, the SDK creates HTTP headers:

```rust
let mut http_headers: Option<HashMap<String, String>> = None;

if send_to_logfire {
    let Some(token) = &token else {
        return Err(ConfigureError::TokenRequired);
    };
    
    http_headers
        .get_or_insert_default()
        .insert("Authorization".to_string(), format!("Bearer {token}"));
}
```

These headers are passed to all three exporter creation functions and attached to every OTLP request.

Sources: [src/logfire.rs:356-375]()

## Runtime Management

The background tokio runtime is managed through a shutdown channel that allows graceful termination.

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Builder as spawn_runtime_and_exporters()
    participant BG as Background Thread
    participant RT as Tokio Runtime
    
    Main->>Builder: Create exporters
    Builder->>RT: Build current_thread runtime
    Builder->>BG: Spawn background thread
    
    Note over BG: Thread named<br/>'logfire-export-runtime'
    
    BG->>RT: Enter suppression scope
    BG->>RT: Block on shutdown_rx
    
    Builder->>Main: Return (shutdown_tx, processors)
    
    Note over Main: Application runs...<br/>Telemetry exported async
    
    Main->>Main: Logfire::shutdown()
    Main->>Builder: Send shutdown signal via shutdown_tx
    Builder->>BG: Signal received
    BG->>RT: Exit block_on
    BG->>BG: Thread terminates
```

**Shutdown Process**

The shutdown channel is stored in the `Logfire` instance:

```rust
pub(crate) shutdown_sender: Arc<Mutex<Option<tokio::sync::oneshot::Sender<()>>>>
```

When `Logfire::shutdown()` is called:

```rust
// Send shutdown signal to the background runtime thread
if let Ok(mut sender_guard) = self.shutdown_sender.lock() {
    if let Some(sender) = sender_guard.take() {
        let _ = sender.send(());
    }
}
```

This causes the background thread to exit cleanly after completing any in-flight exports.

Sources: [src/logfire.rs:66](), [src/logfire.rs:130-136](), [src/logfire.rs:726-738]()

## Export Endpoint URLs

Each telemetry signal is exported to a separate OTLP endpoint under the base URL.

| Signal | Endpoint Path | Content Type |
|--------|--------------|--------------|
| Spans | `/v1/traces` | `application/x-protobuf` (default) or `application/json` |
| Logs | `/v1/logs` | `application/x-protobuf` (default) or `application/json` |
| Metrics | `/v1/metrics` | `application/x-protobuf` (default) or `application/json` |

**Base URL Structure**

For a token with region `us`, the full URLs would be:
- Spans: `https://logfire-us.pydantic.dev/v1/traces`
- Logs: `https://logfire-us.pydantic.dev/v1/logs`
- Metrics: `https://logfire-us.pydantic.dev/v1/metrics`

The OTLP exporter functions (`span_exporter`, `log_exporter`, `metric_exporter`) append the appropriate path to the base URL automatically.

Sources: [src/logfire.rs:746-771]()

## Configuration Example

Putting it all together, here's how OTLP exporters are configured:

```rust
use logfire::{configure, config::{AdvancedOptions, SendToLogfire}};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let logfire = configure()
        .with_token("pylf_v1_us_yourtokenhere")
        .send_to_logfire(SendToLogfire::Yes)
        .with_service_name("my-service")
        .finish()?;
    
    let _guard = logfire.shutdown_guard();
    
    logfire::info!("This will be exported to Logfire via OTLP");
    
    Ok(())
}
```

This automatically:
1. Detects the US region from the token
2. Creates HTTP/Protobuf exporters (default feature)
3. Spawns a background tokio runtime
4. Configures batch processors with 500ms span delay
5. Adds Authorization headers to all requests
6. Exports to `https://logfire-us.pydantic.dev/v1/*`

Sources: [src/logfire.rs:179-234](), [src/config.rs:199-201]()

---

# Page: Console Output

# Console Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [src/internal/exporters/console.rs](src/internal/exporters/console.rs)

</details>



The console exporter provides human-readable, formatted output of telemetry data (spans and logs) to the terminal during local development. It supports colored output, timestamp formatting, log level filtering, and can write to stdout, stderr, or custom pipes. The console output is processed on a dedicated background thread to avoid blocking the application.

For information about exporting telemetry to the Logfire platform via OTLP, see [OTLP Exporters](#6.1). For custom exporters beyond console output, see [Custom Exporters](#6.3).

## Architecture Overview

```mermaid
graph TB
    subgraph "Configuration"
        ConsoleOptions["ConsoleOptions"]
        ConsoleColors["ConsoleColors enum<br/>(Auto/Always/Never)"]
        Target["Target enum<br/>(Stdout/Stderr/Pipe)"]
        MinLevel["min_log_level"]
        Timestamps["include_timestamps"]
    end
    
    subgraph "Processors"
        SpanProc["SimpleConsoleSpanProcessor"]
        LogProc["SimpleConsoleLogProcessor"]
        SharedState["ConsoleSharedState"]
        Channel["mpsc::channel"]
    end
    
    subgraph "Background Thread"
        Thread["std::thread::spawn"]
        ConsoleWriter["ConsoleWriter"]
        Theme["Theme struct<br/>(THEME_COLORS/THEME_PLAIN)"]
    end
    
    subgraph "Output Destinations"
        Stdout["stdout"]
        Stderr["stderr"]
        Pipe["Arc<Mutex<dyn Write>>"]
    end
    
    ConsoleOptions --> ConsoleColors
    ConsoleOptions --> Target
    ConsoleOptions --> MinLevel
    ConsoleOptions --> Timestamps
    
    ConsoleOptions --> ConsoleWriter
    ConsoleWriter --> Theme
    
    SpanProc --> SharedState
    LogProc --> SharedState
    SharedState --> Channel
    SharedState --> Thread
    
    Thread --> ConsoleWriter
    
    ConsoleWriter --> Stdout
    ConsoleWriter --> Stderr
    ConsoleWriter --> Pipe
    
    style SharedState fill:#f9f9f9
    style ConsoleWriter fill:#f9f9f9
```

**Diagram: Console Output System Architecture**

Sources: [src/config.rs:252-333](), [src/internal/exporters/console.rs:1-82](), [src/internal/exporters/console.rs:231-253]()

## Configuration

Console output is configured via the `ConsoleOptions` struct passed to `LogfireConfigBuilder::with_console()`. If no options are provided, console output is enabled with default settings.

### ConsoleOptions Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `colors` | `ConsoleColors` | `Auto` | Whether to use ANSI colors in output |
| `target` | `Target` | `Stderr` | Where to send console output |
| `include_timestamps` | `bool` | `true` | Whether to prefix lines with timestamps |
| `min_log_level` | `Level` | `INFO` | Minimum log level to display |

Sources: [src/config.rs:252-283]()

### ConsoleColors Enum

```mermaid
graph LR
    ConsoleColors["ConsoleColors"]
    Auto["Auto<br/>Detect terminal capability"]
    Always["Always<br/>Force ANSI colors"]
    Never["Never<br/>Plain text output"]
    
    ConsoleColors --> Auto
    ConsoleColors --> Always
    ConsoleColors --> Never
    
    Auto --> IsTerminal["stdout.is_terminal()<br/>stderr.is_terminal()"]
    Auto --> NoColor["Pipe: no colors"]
```

**Diagram: Color Detection Logic**

The `Auto` mode uses `std::io::IsTerminal` to detect if the output destination supports colors. Pipes always default to no colors.

Sources: [src/config.rs:335-345](), [src/internal/exporters/console.rs:238-246]()

### Target Enum

The `Target` enum determines where console output is written:

- **`Stdout`**: Standard output stream
- **`Stderr`**: Standard error stream (default)
- **`Pipe(Arc<Mutex<dyn Write>>)`**: Custom writer for testing or redirection

Sources: [src/config.rs:359-387]()

### Configuration Example

```rust
let console_options = ConsoleOptions::default()
    .with_colors(ConsoleColors::Always)
    .with_target(Target::Stdout)
    .with_include_timestamps(false)
    .with_min_log_level(Level::DEBUG);

let logfire = logfire::configure()
    .with_console(Some(console_options))
    .finish()?;
```

Sources: [src/config.rs:301-332]()

## Output Format

The console exporter formats telemetry data into a structured, human-readable format:

```
[timestamp] LEVEL target message key1=value1, key2=value2
```

### Format Components

| Component | Source Attribute | Formatting |
|-----------|-----------------|------------|
| Timestamp | `span.start_time` or `log_record.timestamp()` | ISO 8601 format: `%Y-%m-%dT%H:%M:%S%.6fZ` |
| Level | `logfire.level_num` or `severity_number` | Mapped to TRACE/DEBUG/INFO/WARN/ERROR |
| Target | `code.namespace` | Dimmed and italic style |
| Message | `logfire.msg` or span name | Bold style |
| Fields | Custom attributes | Italic keys, comma-separated |

Sources: [src/internal/exporters/console.rs:281-366](), [src/internal/exporters/console.rs:368-448]()

### Log Level Mapping

The console exporter maps numeric severity levels to text labels:

| Severity Range | Label | Color (if enabled) |
|----------------|-------|-------------------|
| 1 | TRACE | Purple |
| 2-5 | DEBUG | Blue |
| 6-9 | INFO | Green |
| 10-13 | WARN | Yellow |
| 14+ | ERROR | Red |
| < 1 | ----- | Dark Gray |

Sources: [src/internal/exporters/console.rs:220-229](), [src/internal/exporters/console.rs:193-218]()

### Filtered Attributes

The console exporter filters out internal logfire attributes to keep output clean:

**Filtered from spans:**
- `logfire.span_type`
- `logfire.json_schema`
- `logfire.pending_parent_id`
- `code.filepath`
- `code.lineno`
- `thread.id`
- `thread.name`
- `logfire.null_args`
- `busy_ns`
- `idle_ns`

**Filtered from logs:**
- Same as spans, minus `logfire.span_type`

Sources: [src/internal/exporters/console.rs:310-319](), [src/internal/exporters/console.rs:387-394]()

## Processing Pipeline

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SpanProc as "SimpleConsoleSpanProcessor"
    participant LogProc as "SimpleConsoleLogProcessor"
    participant Channel as "mpsc::channel"
    participant Thread as "Background Thread"
    participant Writer as "ConsoleWriter"
    participant Output as "stdout/stderr/pipe"
    
    Note over SpanProc,LogProc: Initialization
    SpanProc->>Channel: create channel
    LogProc->>Channel: share channel
    Channel->>Thread: spawn background thread
    
    Note over App: Application emits telemetry
    App->>SpanProc: on_end(span)
    SpanProc->>Channel: send(ConsoleItem::Span)
    
    App->>LogProc: emit(log_record)
    LogProc->>Channel: send(ConsoleItem::Log)
    
    Note over Thread: Background processing
    Thread->>Channel: recv()
    Channel-->>Thread: ConsoleItem::Span
    Thread->>Writer: write_batch(&[span])
    Writer->>Writer: span_to_writer()
    Writer->>Writer: filter by level
    Writer->>Writer: format output
    Writer->>Output: write formatted string
    
    Thread->>Channel: recv()
    Channel-->>Thread: ConsoleItem::Log
    Thread->>Writer: write_log_batch(&[log])
    Writer->>Writer: log_to_writer()
    Writer->>Writer: format output
    Writer->>Output: write formatted string
    
    Note over App: Shutdown
    App->>SpanProc: shutdown_with_timeout()
    SpanProc->>Channel: drop(tx)
    App->>LogProc: shutdown_with_timeout()
    LogProc->>Channel: confirm channel closed
    Thread->>Thread: recv() returns Err
    Thread->>Thread: exit
```

**Diagram: Console Output Processing Flow**

Sources: [src/internal/exporters/console.rs:56-82](), [src/internal/exporters/console.rs:90-121](), [src/internal/exporters/console.rs:123-162]()

### Shared Background Thread

The console exporter uses a single background thread shared by both the span processor and log processor. This design prevents blocking the application when writing to the console and avoids deadlocks that could occur with synchronous processing.

**Key components:**

1. **`ConsoleSharedState`**: Contains the channel sender and thread handle
2. **`ConsoleItem` enum**: Wraps either a span or log for unified processing
3. **`mpsc::channel`**: Non-blocking communication from processors to thread
4. **Background thread loop**: Receives items and writes them synchronously

The background thread runs until both processors shut down (indicated by the channel sender being dropped).

Sources: [src/internal/exporters/console.rs:18-53](), [src/internal/exporters/console.rs:56-82]()

## Span Type Filtering

The console exporter only displays certain types of spans to avoid cluttering output:

```mermaid
graph TD
    Span["Span received"]
    CheckType["Check logfire.span_type"]
    
    Span --> CheckType
    
    CheckType -->|"None or 'log'"| Display["Format and display"]
    CheckType -->|"'pending_span'"| Display
    CheckType -->|"'span'"| Skip["Skip output"]
    
    style Skip fill:#f9f9f9
```

**Diagram: Span Type Filtering Logic**

Regular spans (span_type = "span") are filtered out because they represent the completion of an operation. Only "pending_span" and "log" types are displayed, as these provide real-time feedback. If `logfire.span_type` is not set, the span is treated as a log and displayed.

Sources: [src/internal/exporters/console.rs:281-285]()

## Theme System

The console exporter uses a `Theme` struct to control text styling:

```mermaid
graph LR
    subgraph "Theme Selection"
        UseColors{"colors == Auto"}
        IsTerminal{"is_terminal()"}
        ThemeColors["THEME_COLORS"]
        ThemePlain["THEME_PLAIN"]
    end
    
    subgraph "Theme Styles"
        Dimmed["dimmed<br/>(timestamps, target)"]
        DimmedItalic["dimmed + italic<br/>(namespace)"]
        Bold["bold<br/>(message)"]
        Italic["italic<br/>(field keys)"]
        LevelColors["Level colors<br/>(Purple/Blue/Green/Yellow/Red)"]
    end
    
    UseColors -->|Yes| IsTerminal
    UseColors -->|Never| ThemePlain
    UseColors -->|Always| ThemeColors
    IsTerminal -->|Yes| ThemeColors
    IsTerminal -->|No| ThemePlain
    
    ThemeColors --> Dimmed
    ThemeColors --> DimmedItalic
    ThemeColors --> Bold
    ThemeColors --> Italic
    ThemeColors --> LevelColors
    
    ThemePlain --> Dimmed
    ThemePlain --> DimmedItalic
    ThemePlain --> Bold
    ThemePlain --> Italic
    ThemePlain --> LevelColors
```

**Diagram: Theme Selection and Application**

The theme system uses `nu-ansi-term` for ANSI styling. Two static themes are defined:
- **`THEME_COLORS`**: Full ANSI color and style support
- **`THEME_PLAIN`**: Blank styles (no formatting)

Sources: [src/internal/exporters/console.rs:164-218](), [src/internal/exporters/console.rs:236-253]()

## Value Formatting

The `write_any_value` function handles recursive formatting of `AnyValue` types:

| Value Type | Format |
|------------|--------|
| `Int` | Plain number |
| `Double` | Plain number with decimal |
| `String` | Plain string |
| `Boolean` | `true` or `false` |
| `Bytes` | `<bytes:N>` (dimmed) |
| `ListAny` | Comma-separated values |
| `Map` | `{key=value, ...}` with italic keys |

Maps and lists are formatted recursively to handle nested structures.

Sources: [src/internal/exporters/console.rs:451-500]()

## Writer Thread Safety

The `ConsoleWriter` accesses the output destination through `with_writer()`:

```mermaid
graph TD
    WithWriter["with_writer()"]
    
    WithWriter --> Stdout["Target::Stdout<br/>io::stdout().lock()"]
    WithWriter --> Stderr["Target::Stderr<br/>io::stderr().lock()"]
    WithWriter --> Pipe["Target::Pipe<br/>p.lock()"]
    
    Stdout --> BufWriter["BufWriter<br/>Buffered output"]
    Stderr --> BufWriter
    Pipe --> BufWriter
    
    BufWriter --> Format["Format span/log"]
    Format --> Write["Write to buffer"]
    Write --> Flush["Implicit flush on drop"]
```

**Diagram: Output Destination Access**

Each write operation:
1. Acquires the appropriate lock (stdout/stderr use standard library locks, pipes use a `Mutex`)
2. Wraps in a `BufWriter` for efficient I/O
3. Formats the telemetry data
4. Buffer automatically flushes when dropped

This approach ensures thread-safe access while maintaining good performance.

Sources: [src/internal/exporters/console.rs:255-279]()

## Shutdown Behavior

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Processor as "Span/Log Processor"
    participant SharedState as "ConsoleSharedState"
    participant Thread as "Background Thread"
    
    App->>Processor: shutdown_with_timeout(timeout)
    Processor->>SharedState: take() from Mutex
    Processor->>SharedState: Arc::into_inner()
    Note over Processor: Only last reference triggers shutdown
    
    alt Last reference
        Processor->>SharedState: drop(tx)
        Note over Thread: Channel sender dropped
        Thread->>Thread: recv() returns Err
        Thread->>Thread: exit loop
        
        Processor->>SharedState: wait for thread
        
        loop Every 10ms
            Processor->>Thread: is_finished()?
            alt Finished
                Processor->>Thread: join()
                Processor-->>App: Ok()
            else Timeout
                Processor-->>App: Err(Timeout)
            end
        end
    else Not last reference
        Processor-->>App: Ok()
    end
```

**Diagram: Shutdown Sequence**

The shutdown process uses `Arc::into_inner()` to ensure only the last processor reference triggers actual shutdown. This is important because both `SimpleConsoleSpanProcessor` and `SimpleConsoleLogProcessor` share the same `ConsoleSharedState`.

Sources: [src/internal/exporters/console.rs:33-53](), [src/internal/exporters/console.rs:106-120](), [src/internal/exporters/console.rs:147-161]()

## Usage Examples

### Basic Configuration

```rust
use logfire::{configure, config::ConsoleOptions};

let logfire = configure()
    .with_console(Some(ConsoleOptions::default()))
    .finish()?;
```

### Disable Console Output

```rust
let logfire = configure()
    .with_console(None)  // No console output
    .finish()?;
```

### Custom Output Target for Testing

```rust
use std::sync::{Arc, Mutex};
use logfire::config::{ConsoleOptions, Target};

let output = Arc::new(Mutex::new(Vec::new()));
let console_options = ConsoleOptions::default()
    .with_target(Target::Pipe(output.clone()));

let logfire = configure()
    .local()
    .send_to_logfire(false)
    .with_console(Some(console_options))
    .finish()?;

// ... application code ...

// Inspect captured output
let captured = output.lock().unwrap();
let text = std::str::from_utf8(&captured)?;
```

Sources: [src/internal/exporters/console.rs:514-528]()

## Implementation Details

### ConsoleWriter Structure

The `ConsoleWriter` struct maintains configuration and theme state:

```rust
pub struct ConsoleWriter {
    options: ConsoleOptions,
    theme: &'static Theme,
}
```

Key methods:
- **`new(options: ConsoleOptions) -> Self`**: Initializes writer with theme selection
- **`write_batch(&[SpanData])`**: Writes multiple spans
- **`write_log_batch(&[SdkLogRecord])`**: Writes multiple logs
- **`span_to_writer<W: Write>(&self, span, writer)`**: Formats a single span
- **`log_to_writer<W: Write>(&self, log, writer)`**: Formats a single log

Sources: [src/internal/exporters/console.rs:231-279]()

### Processor Initialization

The `create_console_processors` function creates both processors with shared state:

```rust
pub fn create_console_processors(
    writer: Arc<ConsoleWriter>,
) -> (SimpleConsoleSpanProcessor, SimpleConsoleLogProcessor)
```

This function:
1. Creates an `mpsc::channel` for communication
2. Spawns a background thread that loops on `rx.recv()`
3. Wraps the channel sender and thread handle in `Arc<ConsoleSharedState>`
4. Returns both processors sharing the same state

Sources: [src/internal/exporters/console.rs:56-82]()

### Thread Safety Considerations

The console exporter avoids the deadlock issue that affected earlier versions by:
1. Using a background thread instead of synchronous processing
2. Never calling `block_on` within a locked context
3. Using non-blocking channel sends from the processors

This design prevents deadlocks when panic handling (which emits telemetry) occurs during async operations.

Sources: [src/internal/exporters/console.rs:698-723]()

---

# Page: Custom Exporters

# Custom Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.rs](src/config.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)

</details>



This document explains how to extend the Logfire SDK with custom span processors, log processors, and metric readers. These extension points allow telemetry data to be processed or exported to additional destinations beyond the default OTLP exporters.

For information about the default OTLP exporters that send data to the Logfire platform, see [OTLP Exporters](#6.1). For local development console output, see [Console Output](#6.2).

---

## Extension Architecture

The Logfire SDK provides three primary extension points for custom telemetry processing:

```mermaid
graph TB
    subgraph "Configuration API"
        ConfigBuilder[LogfireConfigBuilder]
        AddSpan["with_additional_span_processor()"]
        AddLog["with_log_processor()"]
        AddMetric["with_additional_reader()"]
    end
    
    subgraph "Wrapper Types"
        BoxedSpan[BoxedSpanProcessor]
        BoxedLog[BoxedLogProcessor]
        BoxedMetric[BoxedMetricReader]
    end
    
    subgraph "OpenTelemetry Traits"
        SpanProc[SpanProcessor trait]
        LogProc[LogProcessor trait]
        MetricRead[MetricReader trait]
    end
    
    subgraph "User Implementations"
        CustomSpan[Custom Span Processor]
        CustomLog[Custom Log Processor]
        CustomMetric[Custom Metric Reader]
    end
    
    ConfigBuilder --> AddSpan
    ConfigBuilder --> AddLog
    ConfigBuilder --> AddMetric
    
    AddSpan --> BoxedSpan
    AddLog --> BoxedLog
    AddMetric --> BoxedMetric
    
    BoxedSpan -.implements.-> SpanProc
    BoxedLog -.implements.-> LogProc
    BoxedMetric -.implements.-> MetricRead
    
    CustomSpan -.implements.-> SpanProc
    CustomLog -.implements.-> LogProc
    CustomMetric -.implements.-> MetricRead
    
    CustomSpan --> AddSpan
    CustomLog --> AddLog
    CustomMetric --> AddMetric
```

Sources: [src/config.rs:169-176](), [src/config.rs:433-440](), [src/config.rs:496-501]()

---

## Span Processors

### Adding Custom Span Processors

Span processors are added via the `with_additional_span_processor` method on `LogfireConfigBuilder`. This method accepts any type implementing the OpenTelemetry `SpanProcessor` trait.

**Configuration Method:**

```rust
pub fn with_additional_span_processor<T: SpanProcessor + 'static>(
    mut self,
    span_processor: T,
) -> Self
```

Sources: [src/config.rs:169-176]()

### SpanProcessor Trait Requirements

The `SpanProcessor` trait from `opentelemetry_sdk::trace` requires implementation of:

| Method | Purpose |
|--------|---------|
| `on_start(&self, span: &mut Span, cx: &Context)` | Called when a span starts |
| `on_end(&self, span: SpanData)` | Called when a span completes |
| `force_flush(&self) -> OTelSdkResult` | Synchronously flush buffered spans |
| `shutdown(&self) -> OTelSdkResult` | Clean shutdown of processor |
| `shutdown_with_timeout(&self, timeout: Duration) -> OTelSdkResult` | Shutdown with timeout |
| `set_resource(&mut self, resource: &Resource)` | Update resource attributes |

Sources: [src/config.rs:514-541]()

### Example: In-Memory Span Exporter

```rust
use opentelemetry_sdk::trace::{InMemorySpanExporterBuilder, SimpleSpanProcessor};

let exporter = InMemorySpanExporterBuilder::new().build();
let processor = SimpleSpanProcessor::new(exporter.clone());

let logfire = logfire::configure()
    .send_to_logfire(false)
    .with_additional_span_processor(processor)
    .finish()
    .unwrap();

// Later: retrieve finished spans
let spans = exporter.get_finished_spans().unwrap();
```

Sources: [tests/test_basic_exports.rs:37-48]()

### BoxedSpanProcessor Implementation

The SDK uses `BoxedSpanProcessor` internally to enable dynamic dispatch and storage of heterogeneous processors:

```mermaid
graph LR
    User[User Processor] --> BoxedWrapper[BoxedSpanProcessor]
    BoxedWrapper --> Internal["Box<dyn SpanProcessor>"]
    Internal --> Delegate[Delegates all trait methods]
    
    Config[additional_span_processors] --> Vec["Vec<BoxedSpanProcessor>"]
```

Sources: [src/config.rs:504-541]()

The wrapper implements all `SpanProcessor` methods by delegating to the boxed implementation at [src/config.rs:514-541]().

---

## Log Processors

### Adding Custom Log Processors

Log processors are configured through the `AdvancedOptions` API using the `with_log_processor` method. This is marked as experimental and may be subject to change.

**Configuration Method:**

```rust
pub fn with_log_processor<T: LogProcessor + Send + Sync + 'static>(
    mut self,
    processor: T,
) -> Self
```

Sources: [src/config.rs:433-440]()

### LogProcessor Trait Requirements

The `LogProcessor` trait from `opentelemetry_sdk::logs` requires:

| Method | Purpose |
|--------|---------|
| `emit(&self, log_record: &mut SdkLogRecord, instrumentation_scope: &InstrumentationScope)` | Process a log record |
| `force_flush(&self) -> OTelSdkResult` | Flush buffered logs |
| `shutdown(&self) -> OTelSdkResult` | Clean shutdown |
| `shutdown_with_timeout(&self, timeout: Duration) -> OTelSdkResult` | Shutdown with timeout |
| `set_resource(&mut self, resource: &Resource)` | Update resource attributes |

Sources: [src/config.rs:619-646]()

### Example: In-Memory Log Exporter

```rust
use opentelemetry_sdk::logs::{InMemoryLogExporter, SimpleLogProcessor};
use logfire::config::AdvancedOptions;

let log_exporter = InMemoryLogExporter::default();

let logfire = logfire::configure()
    .send_to_logfire(false)
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
    )
    .finish()
    .unwrap();

// Later: retrieve emitted logs
let logs = log_exporter.get_emitted_logs().unwrap();
```

Sources: [tests/test_basic_exports.rs:38-52]()

### BoxedLogProcessor Implementation

Similar to span processors, log processors are wrapped in `BoxedLogProcessor` for dynamic dispatch:

```mermaid
graph TB
    AdvOpts[AdvancedOptions]
    WithLog["with_log_processor()"]
    BoxedLog[BoxedLogProcessor]
    Storage["log_record_processors: Vec<BoxedLogProcessor>"]
    
    AdvOpts --> WithLog
    WithLog --> BoxedLog
    BoxedLog --> Storage
    
    BoxedLog --> Delegate["Delegates to Box<dyn LogProcessor + Send + Sync>"]
```

Sources: [src/config.rs:608-646]()

---

## Metric Readers

### Adding Custom Metric Readers

Metric readers are configured through `MetricsOptions` using the `with_additional_reader` method. Readers control how metrics are collected and exported.

**Configuration Method:**

```rust
pub fn with_additional_reader<T: MetricReader>(mut self, reader: T) -> Self
```

Sources: [src/config.rs:496-501]()

### MetricReader Trait Requirements

The `MetricReader` trait from `opentelemetry_sdk::metrics::reader` requires:

| Method | Purpose |
|--------|---------|
| `register_pipeline(&self, pipeline: Weak<Pipeline>)` | Register with metrics pipeline |
| `collect(&self, rm: &mut ResourceMetrics) -> OTelSdkResult` | Collect current metrics |
| `force_flush(&self) -> OTelSdkResult` | Flush buffered metrics |
| `shutdown(&self) -> OTelSdkResult` | Clean shutdown |
| `shutdown_with_timeout(&self, timeout: Duration) -> OTelSdkResult` | Shutdown with timeout |
| `temporality(&self, kind: InstrumentKind) -> Temporality` | Define aggregation temporality |

Sources: [src/config.rs:573-606]()

### Example: Manual Metric Reader

```rust
use opentelemetry_sdk::metrics::ManualReader;
use logfire::config::MetricsOptions;

let reader = ManualReader::builder()
    .with_temporality(opentelemetry_sdk::metrics::Temporality::Delta)
    .build();

let logfire = logfire::configure()
    .send_to_logfire(false)
    .with_metrics(Some(
        MetricsOptions::default().with_additional_reader(reader.clone())
    ))
    .finish()
    .unwrap();

// Manually trigger collection
let mut metrics = ResourceMetrics::default();
reader.collect(&mut metrics).unwrap();
```

Sources: [tests/test_basic_exports.rs:1580-1594]()

### BoxedMetricReader Implementation

Metric readers are wrapped in `BoxedMetricReader` for storage:

```mermaid
graph TB
    MetricsOpts[MetricsOptions]
    WithReader["with_additional_reader()"]
    BoxedReader[BoxedMetricReader]
    Storage["additional_readers: Vec<BoxedMetricReader>"]
    
    MetricsOpts --> WithReader
    WithReader --> BoxedReader
    BoxedReader --> Storage
    
    BoxedReader --> Delegate["Delegates to Box<dyn MetricReader>"]
```

Sources: [src/config.rs:563-606]()

---

## Configuration Flow

The following diagram shows how custom exporters are integrated during configuration:

```mermaid
sequenceDiagram
    participant User
    participant Builder as LogfireConfigBuilder
    participant AdvOpts as AdvancedOptions
    participant MetricsOpts as MetricsOptions
    participant Logfire as Logfire Instance
    
    User->>Builder: configure()
    
    User->>Builder: with_additional_span_processor(processor)
    Builder->>Builder: additional_span_processors.push()
    
    User->>AdvOpts: AdvancedOptions::default()
    User->>AdvOpts: with_log_processor(processor)
    AdvOpts->>AdvOpts: log_record_processors.push()
    User->>Builder: with_advanced_options(advanced)
    
    User->>MetricsOpts: MetricsOptions::default()
    User->>MetricsOpts: with_additional_reader(reader)
    MetricsOpts->>MetricsOpts: additional_readers.push()
    User->>Builder: with_metrics(Some(metrics))
    
    User->>Builder: finish()
    Builder->>Logfire: Create providers with custom processors/readers
    Logfire->>User: Return configured instance
```

Sources: [src/config.rs:40-50](), [src/config.rs:169-176](), [src/config.rs:433-440](), [src/config.rs:496-501]()

---

## Type Wrapping Details

All three custom exporter types use a similar wrapper pattern for type erasure and dynamic dispatch:

| Wrapper Type | Inner Type | Purpose |
|--------------|------------|---------|
| `BoxedSpanProcessor` | `Box<dyn SpanProcessor>` | Store heterogeneous span processors in `Vec` |
| `BoxedLogProcessor` | `Box<dyn LogProcessor + Send + Sync>` | Store heterogeneous log processors in `Vec` |
| `BoxedMetricReader` | `Box<dyn MetricReader>` | Store heterogeneous metric readers in `Vec` |

Each wrapper type:
1. Implements the corresponding OpenTelemetry trait
2. Delegates all method calls to the inner boxed trait object
3. Provides a `new()` constructor that accepts a boxed implementation

Sources: [src/config.rs:504-541](), [src/config.rs:608-646](), [src/config.rs:563-606]()

---

## Common Use Cases

### Testing with In-Memory Exporters

In-memory exporters are commonly used in tests to capture and verify telemetry data:

```rust
use opentelemetry_sdk::{
    trace::{InMemorySpanExporterBuilder, SimpleSpanProcessor},
    logs::{InMemoryLogExporter, SimpleLogProcessor},
};

let span_exporter = InMemorySpanExporterBuilder::new().build();
let log_exporter = InMemoryLogExporter::default();

let logfire = logfire::configure()
    .local()
    .send_to_logfire(false)
    .with_additional_span_processor(SimpleSpanProcessor::new(span_exporter.clone()))
    .with_advanced_options(
        AdvancedOptions::default()
            .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
    )
    .finish()
    .unwrap();

// Test code...

let spans = span_exporter.get_finished_spans().unwrap();
let logs = log_exporter.get_emitted_logs().unwrap();
```

Sources: [tests/test_basic_exports.rs:37-60]()

### Multiple Export Destinations

Custom processors enable exporting to multiple backends simultaneously:

```mermaid
graph TB
    App[Application Code]
    Providers[OpenTelemetry Providers]
    
    subgraph "Span Export Pipeline"
        BatchProc1[BatchSpanProcessor 1]
        BatchProc2[BatchSpanProcessor 2]
        OTLP[OTLP Exporter]
        Custom[Custom Exporter]
    end
    
    App --> Providers
    Providers --> BatchProc1
    Providers --> BatchProc2
    
    BatchProc1 --> OTLP
    BatchProc2 --> Custom
    
    OTLP --> Logfire[Logfire Platform]
    Custom --> CustomDest[Custom Destination]
```

By setting `send_to_logfire(false)`, the default OTLP exporters can be disabled, making custom processors the only export mechanism.

Sources: [src/config.rs:101-107](), [tests/test_basic_exports.rs:42]()

### Manual Metrics Collection

Manual readers enable pull-based metrics collection patterns:

```rust
let reader = ManualReader::builder().build();

let logfire = logfire::configure()
    .with_metrics(Some(
        MetricsOptions::default().with_additional_reader(reader.clone())
    ))
    .finish()
    .unwrap();

// On demand: collect metrics
let mut metrics = ResourceMetrics::default();
reader.collect(&mut metrics).unwrap();
```

This pattern is useful for scenarios like serverless functions where metrics should be collected before the process terminates.

Sources: [tests/test_basic_exports.rs:1580-1612]()

---

## Relationship to Default Exporters

Custom processors and readers work **in addition to** the default OTLP exporters unless explicitly disabled:

| Configuration | Result |
|---------------|--------|
| Default (no custom exporters) | Only OTLP exporters to Logfire platform |
| `with_additional_span_processor()` | OTLP exporters + custom span processor |
| `with_additional_span_processor()` + `send_to_logfire(false)` | Only custom span processor |

The same pattern applies to log processors and metric readers. The `send_to_logfire` flag controls whether OTLP exporters are created, but custom exporters are always registered if provided.

Sources: [src/config.rs:101-107](), [src/config.rs:169-176]()

---

# Page: Advanced Topics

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

# Page: AWS Lambda Integration

# AWS Lambda Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/usage/lambda.md](src/usage/lambda.md)
- [src/usage/mod.rs](src/usage/mod.rs)

</details>



This page documents how to instrument AWS Lambda functions with Logfire, focusing on the special handling required to ensure telemetry is successfully exported before Lambda process freezing. The core challenge is that Lambda pauses background threads immediately after response delivery, which would normally prevent telemetry export. The solution involves implementing a `tower::Layer` that performs synchronous flushing at the end of each invocation.

For general configuration and setup, see [Configuration](#2.1). For shutdown handling in non-Lambda environments, see [Lifecycle Management](#4.3).

## The Lambda Process Freeze Problem

AWS Lambda has a unique execution model that creates challenges for background telemetry export:

| Phase | Lambda Behavior | Impact on Logfire |
|-------|----------------|-------------------|
| Invocation | Function code executes | Normal span and log creation works |
| Response delivery | Lambda returns response to caller | Function appears complete |
| **Process freeze** | **All threads paused immediately** | **Batch processors and exporters stop mid-export** |
| Cold shutdown | Process terminated after extended idle | Telemetry buffer lost if not flushed |

The standard Logfire configuration uses asynchronous batch processors that export telemetry on background threads. When Lambda freezes the process, these background threads stop executing, causing telemetry to be lost.

**Sources:** [src/usage/lambda.md:1-8]()

```mermaid
sequenceDiagram
    participant Lambda as "Lambda Runtime"
    participant Handler as "Function Handler"
    participant Logfire as "Logfire SDK"
    participant BG as "Background Exporter Thread"
    participant Backend as "Logfire Backend"
    
    Lambda->>Handler: Invoke with event
    activate Handler
    
    Handler->>Logfire: logfire::span!(...)
    Handler->>Logfire: logfire::info!(...)
    Logfire->>BG: Queue telemetry (async)
    
    Handler->>Lambda: Return response
    deactivate Handler
    
    Note over Lambda: Process FREEZES
    
    rect rgb(255, 240, 240)
        Note over BG,Backend: Background thread paused<br/>Telemetry in buffer, not exported
    end
    
    Note over Lambda: Minutes/hours later...
    Lambda->>Lambda: Cold shutdown
    Note over BG: Telemetry lost
```

**Diagram: Lambda Process Freeze Timeline - Without Flushing**

**Sources:** [src/usage/lambda.md:5-7]()

## Solution Architecture: LogfireFlushLayer Pattern

The solution uses the `tower::Layer` and `tower::Service` abstractions to wrap the Lambda handler with flush logic. This ensures that `Logfire::force_flush()` is called synchronously after the handler completes but before returning to the Lambda runtime.

```mermaid
graph TB
    Runtime["lambda_runtime::Runtime"]
    TracingLayer["lambda_runtime::layers::TracingLayer"]
    FlushLayer["LogfireFlushLayer"]
    FlushService["LogfireFlushService&lt;S&gt;"]
    FlushFuture["LogfireFlushFuture&lt;F&gt;"]
    Handler["service_fn(function_handler)"]
    
    Runtime -->|".layer()"| TracingLayer
    TracingLayer -->|".layer()"| FlushLayer
    FlushLayer -->|"Layer::layer()"| FlushService
    FlushService -->|wraps| Handler
    FlushService -->|".call()"| FlushFuture
    
    FlushFuture -->|"1. Poll inner future"| Handler
    FlushFuture -->|"2. Drop inner (closes spans)"| FlushFuture
    FlushFuture -->|"3. logfire.force_flush()"| FlushFuture
    FlushFuture -->|"4. Return result"| Runtime
```

**Diagram: Tower Layer Stack for Lambda Integration**

**Sources:** [src/usage/lambda.md:10-11](), [src/usage/lambda.md:152-156]()

## Implementation Components

The implementation consists of three interconnected types that form the `tower` pattern:

### LogfireFlushLayer

A `tower::Layer` implementation that holds a `Logfire` instance and wraps an inner service with flush logic.

| Field | Type | Purpose |
|-------|------|---------|
| `logfire` | `Logfire` | Instance used for flushing telemetry |

**Sources:** [src/usage/lambda.md:24-38]()

### LogfireFlushService

A `tower::Service` implementation that wraps an inner service and creates `LogfireFlushFuture` instances for each call.

| Field | Type | Purpose |
|-------|------|---------|
| `logfire` | `Logfire` | Cloned from layer, passed to each future |
| `service` | `S` | Inner service being wrapped (the actual handler) |

**Key Methods:**
- `poll_ready()` - Delegates to inner service
- `call()` - Creates `LogfireFlushFuture` wrapping inner future

**Sources:** [src/usage/lambda.md:40-65]()

### LogfireFlushFuture

A `Future` implementation that executes the inner future and then synchronously flushes Logfire before completing.

| Field | Type | Purpose |
|-------|------|---------|
| `inner` | `Option<F>` | Inner future; `None` after completion |
| `logfire` | `Logfire` | Instance used for final flush |

**Critical Implementation Detail:** The future drops the inner future before flushing (line 91 of lambda.md). This ensures that any spans held by the handler are closed and their telemetry is queued before the flush occurs.

**Sources:** [src/usage/lambda.md:67-101]()

```mermaid
stateDiagram-v2
    [*] --> Polling: call() creates future
    
    Polling --> Polling: inner.poll() returns Pending
    
    Polling --> Dropping: inner.poll() returns Ready
    note right of Dropping: this.inner.set(None)<br/>Closes handler spans
    
    Dropping --> Flushing: Inner future dropped
    note right of Flushing: logfire.force_flush()<br/>BLOCKING call
    
    Flushing --> Complete: Flush finished
    Complete --> [*]: Return result
```

**Diagram: LogfireFlushFuture State Machine**

**Sources:** [src/usage/lambda.md:83-100]()

## Integration with lambda_runtime

The `lambda_runtime` crate provides the execution environment for Lambda functions. Integration requires careful ordering of layers and proper shutdown handling.

### Layer Ordering

The order in which layers are applied is critical:

```
lambda_runtime::Runtime::new(service_fn(function_handler))
    .layer(lambda_runtime::layers::TracingLayer::new())  // 1. Applied first
    .layer(LogfireFlushLayer { logfire })                // 2. Applied second
```

**Why this order matters:**
1. `TracingLayer` is applied first (closest to handler) - creates request tracing spans
2. `LogfireFlushLayer` is applied second (outermost) - sees full request lifecycle including `TracingLayer` spans
3. When handler completes, `TracingLayer` spans are still open
4. `LogfireFlushFuture` drops inner future, closing `TracingLayer` spans
5. Then flush occurs, exporting all telemetry including those spans

**Sources:** [src/usage/lambda.md:151-156]()

### Graceful Shutdown Handling

Lambda processes may be shut down after extended idle periods. The `lambda_runtime` crate provides a graceful shutdown mechanism that should integrate with Logfire's `ShutdownGuard`:

```rust
let shutdown_guard = logfire.clone().shutdown_guard();
lambda_runtime::spawn_graceful_shutdown_handler(|| async move {
    logfire::info!("Shutting down");
    let _ = shutdown_guard.shutdown();
}).await;
```

This ensures telemetry is flushed when Lambda performs cold shutdown after idle timeout, not just after each invocation.

**Sources:** [src/usage/lambda.md:139-148]()

## Complete Example Walkthrough

The complete example in [src/usage/lambda.md:12-162]() demonstrates a fully instrumented Lambda function. Here's the execution flow:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Logfire as "logfire::configure()"
    participant Runtime as "lambda_runtime::Runtime"
    participant FlushLayer as "LogfireFlushLayer"
    participant Handler as "function_handler()"
    participant Flush as "force_flush()"
    
    Main->>Logfire: configure()
    Logfire->>Main: Return logfire instance
    
    Main->>Runtime: Runtime::new(service_fn(handler))
    Main->>Runtime: .layer(TracingLayer)
    Main->>FlushLayer: .layer(LogfireFlushLayer { logfire })
    
    Note over Runtime: Lambda runtime waits for event
    
    Runtime->>FlushLayer: Invoke with LambdaEvent
    FlushLayer->>Handler: Call wrapped handler
    activate Handler
    
    Handler->>Handler: tracing::instrument creates span
    Handler->>Handler: Business logic executes
    Handler->>Handler: Span drops
    Handler->>FlushLayer: Return OutgoingMessage
    deactivate Handler
    
    FlushLayer->>Flush: logfire.force_flush()
    activate Flush
    Note over Flush: BLOCKING synchronous flush<br/>Waits for all telemetry export
    Flush->>FlushLayer: Flush complete
    deactivate Flush
    
    FlushLayer->>Runtime: Return response
    
    Note over Runtime: NOW Lambda can freeze safely
```

**Diagram: Complete Lambda Invocation Lifecycle**

**Sources:** [src/usage/lambda.md:130-160]()

### Key Steps in main()

| Step | Code Location | Purpose |
|------|---------------|---------|
| 1. Configure Logfire | [src/usage/lambda.md:134-136]() | Initialize SDK with console output for debugging |
| 2. Create shutdown guard | [src/usage/lambda.md:143-148]() | Handle cold shutdown after idle timeout |
| 3. Create Runtime | [src/usage/lambda.md:151]() | Wrap handler with `service_fn` |
| 4. Add TracingLayer | [src/usage/lambda.md:153]() | Automatic request span creation |
| 5. Add LogfireFlushLayer | [src/usage/lambda.md:156]() | Ensure flush after each invocation |
| 6. Run | [src/usage/lambda.md:158-159]() | Start Lambda event loop |

### Handler Implementation

The `function_handler` in [src/usage/lambda.md:117-128]() is a standard async function with the `#[tracing::instrument(skip_all)]` attribute. This attribute automatically creates a span for the handler execution, which will be captured by Logfire.

**Sources:** [src/usage/lambda.md:117-128]()

## Best Practices and Considerations

### Performance Impact

The `force_flush()` call is **blocking and synchronous**. This is intentional and necessary in the Lambda context:

- Lambda charges by execution time, so slight flush overhead is acceptable
- The alternative (losing telemetry) provides no observability value
- Typical flush time is milliseconds for most workloads
- Only affects response time if telemetry buffer is large

**Sources:** [src/usage/lambda.md:93-94]()

### Error Handling

The example uses `let _ = this.logfire.force_flush()` to ignore flush errors. This is appropriate because:

- Handler result should not fail due to telemetry issues
- Flush errors are logged internally by Logfire
- Lambda should complete successfully even if telemetry export fails

**Sources:** [src/usage/lambda.md:95]()

### Configuration Options

When configuring Logfire for Lambda, consider these settings:

```rust
let logfire = logfire::configure()
    .with_console(Some(ConsoleOptions::default()))  // Optional: useful for debugging
    .finish()?;
```

- Console output appears in CloudWatch Logs (if enabled)
- OTLP export to Logfire backend is still active
- For production, console output may be disabled for performance

**Sources:** [src/usage/lambda.md:134-136]()

### Comparison with Other Deployment Scenarios

| Scenario | Shutdown Mechanism | Flush Timing |
|----------|-------------------|--------------|
| **Lambda** | `LogfireFlushLayer` + `spawn_graceful_shutdown_handler` | After each invocation (blocking) + cold shutdown |
| Long-running service | `ShutdownGuard` RAII | On process termination (async) |
| Web service | `ShutdownGuard` + signal handling | On graceful shutdown signal (async) |

Lambda requires **both** per-invocation flushing (via `LogfireFlushLayer`) and cold-shutdown handling (via graceful shutdown handler) for complete telemetry coverage.

**Sources:** [src/usage/lambda.md:139-156]()

### Dependencies

The example requires these crates:

| Crate | Purpose |
|-------|---------|
| `lambda_runtime` | AWS Lambda runtime for Rust |
| `logfire` | Pydantic Logfire SDK |
| `tower` | Service trait abstractions |
| `pin-project` | Safe pin projection for futures |
| `tokio` | Async runtime (required by `lambda_runtime`) |

**Sources:** [src/usage/lambda.md:13-22]()

## Code Entity Reference

| Entity | Location | Type | Purpose |
|--------|----------|------|---------|
| `LogfireFlushLayer` | [src/usage/lambda.md:24-38]() | `struct` | Tower layer for flush logic |
| `LogfireFlushService<S>` | [src/usage/lambda.md:42-65]() | `struct` | Tower service wrapper |
| `LogfireFlushFuture<F>` | [src/usage/lambda.md:70-101]() | `struct` | Future that flushes on completion |
| `function_handler` | [src/usage/lambda.md:118-128]() | `async fn` | Example Lambda handler |
| `main` | [src/usage/lambda.md:131-160]() | `async fn` | Lambda process entry point |
| `Logfire::force_flush()` | Referenced in [src/usage/lambda.md:95]() | Method | Synchronous telemetry flush |

**Sources:** [src/usage/lambda.md:1-163](), [src/usage/mod.rs:111-112]()

---

# Page: Testing with Logfire

# Testing with Logfire

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test_utils.rs](src/test_utils.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)
- [tests/test_log_attributes.rs](tests/test_log_attributes.rs)

</details>



## Purpose and Scope

This document covers the testing infrastructure provided by logfire-rust for writing reliable, deterministic tests. It explains how to configure the SDK for testing, capture telemetry data in-memory, make test output deterministic, and write assertions against spans, logs, and metrics. For integration with specific frameworks in production environments, see [AWS Lambda Integration](#7.1). For general configuration options, see [Configuration](#2.1).

---

## Test Configuration Patterns

### Local Configuration

When testing with logfire, use the `.local()` configuration option to prevent the SDK from modifying global state. This allows multiple tests to run in parallel without interfering with each other.

```rust
let logfire = logfire::configure()
    .local()                    // Prevents global state modification
    .send_to_logfire(false)     // Disables backend communication
    .finish()
    .unwrap();

let guard = logfire::set_local_logfire(logfire);
// ... test code ...
guard.shutdown().unwrap();
```

**Key Configuration Methods:**

| Method | Purpose |
|--------|---------|
| `.local()` | Prevents setting global tracing subscriber and logger |
| `.send_to_logfire(false)` | Disables OTLP exporter creation |
| `.with_additional_span_processor()` | Adds custom span processor (e.g., InMemory exporter) |
| `.with_log_processor()` | Sets log processor via AdvancedOptions |
| `.with_advanced_options()` | Configures advanced settings including ID generator |

Sources: [tests/test_basic_exports.rs:40-60]()

---

## Test Architecture Overview

```mermaid
graph TB
    subgraph "Test Setup"
        TestCode["Test Function"]
        ConfigBuilder["logfire::configure()<br/>.local()<br/>.send_to_logfire(false)"]
        DetIDGen["DeterministicIdGenerator<br/>(test_utils.rs)"]
        DetExporter["DeterministicExporter<br/>(test_utils.rs)"]
    end
    
    subgraph "InMemory Collection"
        InMemSpan["InMemorySpanExporter<br/>(opentelemetry-sdk)"]
        InMemLog["InMemoryLogExporter<br/>(opentelemetry-sdk)"]
        InMemMetric["InMemoryMetricExporter<br/>(opentelemetry-sdk)"]
    end
    
    subgraph "Telemetry Generation"
        SpanMacro["span! macro"]
        LogMacro["info! macro"]
        MetricAPI["Meter API"]
    end
    
    subgraph "Verification"
        FindHelpers["find_span()<br/>find_log()<br/>find_attr()"]
        DetHelpers["make_deterministic_logs()<br/>make_deterministic_resource_metrics()"]
        SnapshotTest["assert_debug_snapshot!<br/>(insta crate)"]
    end
    
    TestCode --> ConfigBuilder
    ConfigBuilder --> DetIDGen
    ConfigBuilder --> DetExporter
    DetExporter --> InMemSpan
    ConfigBuilder --> InMemLog
    ConfigBuilder --> InMemMetric
    
    TestCode --> SpanMacro
    TestCode --> LogMacro
    TestCode --> MetricAPI
    
    SpanMacro --> DetExporter
    LogMacro --> InMemLog
    MetricAPI --> InMemMetric
    
    InMemSpan --> FindHelpers
    InMemLog --> FindHelpers
    InMemMetric --> DetHelpers
    
    FindHelpers --> SnapshotTest
    DetHelpers --> SnapshotTest
```

Sources: [tests/test_basic_exports.rs:32-76](), [src/test_utils.rs:1-56]()

---

## Deterministic Testing Tools

### DeterministicIdGenerator

The `DeterministicIdGenerator` produces predictable trace and span IDs, making test output reproducible across runs. It starts at `0xF0` to ensure IDs are non-zero (which would be invalid) and to test hex formatting with multiple bytes.

```rust
pub struct DeterministicIdGenerator {
    next_trace_id: AtomicU64,
    next_span_id: AtomicU64,
}

impl DeterministicIdGenerator {
    pub fn new() -> Self {
        Self {
            next_trace_id: 0xF0.into(),
            next_span_id: 0xF0.into(),
        }
    }
}
```

**Usage in tests:**

```rust
.with_advanced_options(
    AdvancedOptions::default()
        .with_id_generator(DeterministicIdGenerator::new())
)
```

This ensures trace IDs like `000000000000000000000000000000f0` and span IDs like `00000000000000f0` that are consistent across test runs.

Sources: [src/test_utils.rs:30-56](), [tests/test_basic_exports.rs:49-51]()

---

### DeterministicExporter

The `DeterministicExporter` wraps any `SpanExporter` and normalizes timestamps, thread IDs, and line numbers to make snapshot tests stable.

```mermaid
graph LR
    SpanData["SpanData<br/>(from SDK)"]
    DetExporter["DeterministicExporter"]
    TimestampRemap["TimestampRemapper<br/>(internal)"]
    InnerExporter["InMemorySpanExporter<br/>(wrapped)"]
    
    SpanData --> DetExporter
    DetExporter --> TimestampRemap
    TimestampRemap --> DetExporter
    DetExporter --> InnerExporter
    
    Note1["Normalizes:<br/>- timestamps<br/>- thread.id<br/>- busy_ns/idle_ns<br/>- code.lineno"]
    DetExporter -.-> Note1
```

**Key normalization operations:**

| Field | Normalization |
|-------|---------------|
| `start_time`, `end_time` | Mapped to sequential epoch seconds (0, 1, 2...) |
| `thread.id` | Set to 0 |
| `busy_ns`, `idle_ns` | Set to 0 |
| `code.lineno` | Made relative to test function start line |

**Setup pattern:**

```rust
const TEST_FILE: &str = file!();
const TEST_LINE: u32 = line!();

let exporter = InMemorySpanExporterBuilder::new().build();
let deterministic = DeterministicExporter::new(
    exporter.clone(),
    TEST_FILE,
    TEST_LINE,
);

.with_additional_span_processor(SimpleSpanProcessor::new(deterministic))
```

Sources: [src/test_utils.rs:58-144](), [tests/test_basic_exports.rs:34-47]()

---

## InMemory Exporters

### Span Collection

The `InMemorySpanExporter` from OpenTelemetry SDK stores spans in memory for programmatic inspection.

```rust
use opentelemetry_sdk::trace::{InMemorySpanExporterBuilder, SimpleSpanProcessor};

let exporter = InMemorySpanExporterBuilder::new().build();

// Configure logfire with the exporter
.with_additional_span_processor(
    SimpleSpanProcessor::new(DeterministicExporter::new(
        exporter.clone(),
        TEST_FILE,
        TEST_LINE,
    ))
)

// After test execution, retrieve spans
let spans = exporter.get_finished_spans().unwrap();
```

Sources: [tests/test_basic_exports.rs:37-47](), [tests/test_basic_exports.rs:78]()

---

### Log Collection

The `InMemoryLogExporter` captures log records.

```rust
use opentelemetry_sdk::logs::{InMemoryLogExporter, SimpleLogProcessor};

let log_exporter = InMemoryLogExporter::default();

.with_advanced_options(
    AdvancedOptions::default()
        .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
)

// Retrieve logs with deterministic processing
let logs = log_exporter.get_emitted_logs().unwrap();
let logs = make_deterministic_logs(logs, TEST_FILE, TEST_LINE);
```

Sources: [tests/test_basic_exports.rs:38](), [tests/test_basic_exports.rs:52](), [tests/test_basic_exports.rs:1226-1227]()

---

### Metrics Collection

Metrics require a `ManualReader` to trigger collection on demand rather than periodic intervals.

```rust
use opentelemetry_sdk::metrics::{
    InMemoryMetricExporterBuilder, ManualReader,
    reader::MetricReader,
};

let mut exporter = InMemoryMetricExporterBuilder::new().build();
let reader = ManualReader::builder()
    .with_temporality(opentelemetry_sdk::metrics::Temporality::Delta)
    .build();

.with_metrics(Some(
    MetricsOptions::default().with_additional_reader(reader.clone())
))

// Manually trigger collection
let mut metrics = ResourceMetrics::default();
reader.collect(&mut metrics).unwrap();
exporter.export(&mut metrics).await.unwrap();

// Retrieve metrics
let metrics = exporter.get_finished_metrics().unwrap();
let metrics = make_deterministic_resource_metrics(metrics);
```

Sources: [tests/test_basic_exports.rs:1576-1617]()

---

## Test Helper Functions

### Finding Telemetry Items

The test utilities provide helper functions to locate specific telemetry items and extract attributes.

```mermaid
graph TB
    SpanArray["Vec&lt;SpanData&gt;"]
    LogArray["Vec&lt;LogDataWithResource&gt;"]
    
    FindSpan["find_span(spans, name)<br/>→ &SpanData"]
    FindLog["find_log(logs, event_name)<br/>→ &LogDataWithResource"]
    
    FindAttr["find_attr(span, key)<br/>→ &KeyValue"]
    FindLogAttr["find_log_attr(log, key)<br/>→ &AnyValue"]
    
    SpanArray --> FindSpan
    LogArray --> FindLog
    FindSpan --> FindAttr
    FindLog --> FindLogAttr
    
    Assertion["assert! / matches! macros"]
    FindAttr --> Assertion
    FindLogAttr --> Assertion
```

**Function signatures:**

```rust
pub fn find_span<'a>(
    spans: &'a [SpanData],
    name: &str,
) -> &'a SpanData

pub fn find_attr<'a>(
    span: &'a SpanData,
    key: &str,
) -> &'a KeyValue

pub fn find_log<'a>(
    logs: &'a [LogDataWithResource],
    name: &str,
) -> &'a LogDataWithResource

pub fn find_log_attr<'a>(
    log: &'a LogDataWithResource,
    key: &str,
) -> &'a AnyValue
```

**Usage example:**

```rust
let logs = log_exporter.get_emitted_logs().unwrap();

// Find log by event name
let log = find_log(&logs, "hello world log {value}");

// Extract and verify attribute
let attr = find_log_attr(log, "attr");
assert!(matches!(attr, AnyValue::String(s) if s.as_str() == "x"));
```

Sources: [src/test_utils.rs:285-326](), [tests/test_log_attributes.rs:43-45]()

---

### Deterministic Processing Functions

These functions normalize telemetry data for snapshot testing by sorting attributes and remapping timestamps.

| Function | Purpose |
|----------|---------|
| `make_deterministic_logs()` | Normalizes log records: timestamps, thread IDs, line numbers |
| `make_deterministic_resource_metrics()` | Converts metrics to sorted, deterministic format |
| `make_deterministic_resource()` | Sorts resource attributes by key |
| `remap_timestamps_in_console_output()` | Normalizes timestamps in console output strings |

**make_deterministic_logs example:**

```rust
let logs = log_exporter.get_emitted_logs().unwrap();
let logs = make_deterministic_logs(logs, TEST_FILE, TEST_LINE);

// Now safe for snapshot testing
assert_debug_snapshot!(logs, @r#"..."#);
```

Sources: [src/test_utils.rs:329-422](), [src/test_utils.rs:209-260](), [tests/test_basic_exports.rs:1227]()

---

## Snapshot Testing with Insta

Logfire-rust uses the [insta](https://insta.rs/) crate for snapshot testing. This allows capturing complex telemetry output and detecting regressions automatically.

### Basic Pattern

```rust
use insta::assert_debug_snapshot;

#[test]
fn test_basic_span() {
    // ... setup test with deterministic configuration ...
    
    let spans = exporter.get_finished_spans().unwrap();
    
    // Snapshot entire span array
    assert_debug_snapshot!(spans, @r#"
    [
        SpanData {
            span_context: SpanContext {
                trace_id: 000000000000000000000000000000f0,
                span_id: 00000000000000f1,
                ...
            },
            ...
        },
    ]
    "#);
}
```

### What Gets Snapshot Tested

The test suite captures snapshots of:

- **Span data structures**: Including all attributes, timestamps, parent relationships
- **Log records**: With severity levels, bodies, and attributes
- **Metrics**: Counter values and histogram data points
- **Resource attributes**: Service name, version, environment

Sources: [tests/test_basic_exports.rs:79-1224](), [tests/test_basic_exports.rs:1619-1786]()

---

## Complete Test Example

### Testing Spans and Logs Together

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Config as "logfire::configure()"
    participant Det as "DeterministicExporter"
    participant InMem as "InMemory Exporters"
    participant Code as "Test Code"
    participant Verify as "Verification"
    
    Test->>Config: .local().send_to_logfire(false)
    Test->>Config: .with_additional_span_processor(Det)
    Test->>Config: .with_log_processor(InMem)
    Test->>Config: .finish()
    Config-->>Test: guard
    
    Test->>Code: span!("root span")
    Test->>Code: info!("hello world")
    Test->>Code: panic!("oh no!")
    
    Test->>guard: shutdown()
    
    Test->>InMem: get_finished_spans()
    InMem-->>Test: Vec<SpanData>
    
    Test->>InMem: get_emitted_logs()
    InMem-->>Test: Vec<LogDataWithResource>
    
    Test->>Verify: make_deterministic_logs()
    Test->>Verify: assert_debug_snapshot!()
```

**Full test structure:**

```rust
#[test]
fn test_basic_span() {
    const TEST_FILE: &str = file!();
    const TEST_LINE: u32 = line!();

    // 1. Create in-memory exporters
    let exporter = InMemorySpanExporterBuilder::new().build();
    let log_exporter = InMemoryLogExporter::default();

    // 2. Configure logfire for testing
    let logfire = logfire::configure()
        .local()
        .send_to_logfire(false)
        .with_additional_span_processor(SimpleSpanProcessor::new(
            DeterministicExporter::new(exporter.clone(), TEST_FILE, TEST_LINE)
        ))
        .with_advanced_options(
            AdvancedOptions::default()
                .with_id_generator(DeterministicIdGenerator::new())
                .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
        )
        .finish()
        .unwrap();

    // 3. Set as thread-local instance
    let guard = logfire::set_local_logfire(logfire);

    // 4. Execute test code
    let root = span!("root span").entered();
    let _ = span!("hello world span", attr = "x").entered();
    info!("hello world log {value}", attr = "x");

    // 5. Shutdown and collect
    guard.shutdown().unwrap();

    // 6. Retrieve and normalize
    let spans = exporter.get_finished_spans().unwrap();
    let logs = log_exporter.get_emitted_logs().unwrap();
    let logs = make_deterministic_logs(logs, TEST_FILE, TEST_LINE);

    // 7. Snapshot assertions
    assert_debug_snapshot!(spans, @"...");
    assert_debug_snapshot!(logs, @"...");
}
```

Sources: [tests/test_basic_exports.rs:32-1520]()

---

## Testing Metrics

Metrics testing requires special handling due to their async nature and periodic collection.

```rust
#[tokio::test]
async fn test_basic_metrics() {
    // 1. Create exporter and manual reader
    let mut exporter = InMemoryMetricExporterBuilder::new().build();
    let reader = ManualReader::builder()
        .with_temporality(Temporality::Delta)
        .build();

    // 2. Configure with manual reader
    let logfire = logfire::configure()
        .send_to_logfire(false)
        .with_metrics(Some(
            MetricsOptions::default().with_additional_reader(reader.clone())
        ))
        .finish()
        .unwrap();

    let guard = logfire::set_local_logfire(logfire.clone());

    // 3. Create and use metric instruments
    use opentelemetry::metrics::MeterProvider;
    let counter = guard
        .meter_provider()
        .meter("logfire")
        .u64_counter("basic_counter")
        .build();

    // 4. Record metrics
    counter.add(1, &[]);
    
    // 5. Manually collect
    let mut metrics = ResourceMetrics::default();
    reader.collect(&mut metrics).unwrap();
    exporter.export(&mut metrics).await.unwrap();

    // 6. Shutdown
    logfire.shutdown().unwrap();

    // 7. Verify
    let metrics = exporter.get_finished_metrics().unwrap();
    let metrics = make_deterministic_resource_metrics(metrics);
    assert_debug_snapshot!(metrics, @"...");
}
```

Sources: [tests/test_basic_exports.rs:1576-1787]()

---

## Testing Attribute Forms

When testing macro attribute syntax, use helper functions to verify attribute presence and values.

```rust
#[test]
fn test_log_macro_attributes() {
    let log_exporter = InMemoryLogExporter::default();
    let logfire = logfire::configure()
        .local()
        .send_to_logfire(false)
        .with_advanced_options(
            AdvancedOptions::default()
                .with_log_processor(SimpleLogProcessor::new(log_exporter.clone()))
        )
        .finish()
        .unwrap();
    
    let guard = logfire::set_local_logfire(logfire);

    // Test various attribute forms
    let _ = log!(Level::INFO, "string_attr_log", foo = "bar");
    let _ = log!(Level::INFO, "int_attr_log", num = 42);
    let _ = log!(Level::INFO, "dotted_attr_log", dotted.key = "value");

    guard.shutdown().unwrap();
    let logs = log_exporter.get_emitted_logs().unwrap();

    // Verify each attribute
    let log = find_log(&logs, "string_attr_log");
    let value = find_log_attr(log, "foo");
    assert!(matches!(value, AnyValue::String(s) if s.as_str() == "bar"));

    let log = find_log(&logs, "dotted_attr_log");
    let value = find_log_attr(log, "dotted.key");
    assert!(matches!(value, AnyValue::String(s) if s.as_str() == "value"));
}
```

Sources: [tests/test_log_attributes.rs:12-72]()

---

## Summary Table

| Testing Component | Code Entity | Purpose |
|-------------------|-------------|---------|
| **Configuration** | `.local()` | Prevents global state modification |
| **Configuration** | `.send_to_logfire(false)` | Disables backend communication |
| **ID Generation** | `DeterministicIdGenerator` | Predictable trace/span IDs |
| **Normalization** | `DeterministicExporter` | Deterministic timestamps and attributes |
| **Collection** | `InMemorySpanExporter` | Captures spans in memory |
| **Collection** | `InMemoryLogExporter` | Captures logs in memory |
| **Collection** | `InMemoryMetricExporter` | Captures metrics in memory |
| **Querying** | `find_span()` | Locate span by name |
| **Querying** | `find_log()` | Locate log by event name |
| **Querying** | `find_attr()` | Extract span attribute |
| **Querying** | `find_log_attr()` | Extract log attribute |
| **Normalization** | `make_deterministic_logs()` | Normalize log records |
| **Normalization** | `make_deterministic_resource_metrics()` | Normalize metrics |
| **Verification** | `assert_debug_snapshot!()` | Snapshot testing with insta |

Sources: [src/test_utils.rs:1-511](), [tests/test_basic_exports.rs:1-1788](), [tests/test_log_attributes.rs:1-152]()

---

# Page: Internal Span Processing

# Internal Span Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridges/tracing.rs](src/bridges/tracing.rs)
- [src/internal/exporters/remove_pending.rs](src/internal/exporters/remove_pending.rs)
- [tests/test_span_attributes.rs](tests/test_span_attributes.rs)

</details>



This page documents advanced span processing mechanisms within logfire-rust, focusing on pending spans, span deduplication, and custom span processors. These features provide real-time visibility into long-running operations and enable extensibility of the span processing pipeline.

For information about basic span creation and usage, see [Spans and Tracing](#3.1). For testing utilities that interact with span processing, see [Testing with Logfire](#7.2).

## Purpose and Scope

Internal span processing handles the lifecycle of telemetry data between span creation and export. The primary features covered in this document are:

1. **Pending spans**: Immediate emission of span data when operations begin, enabling real-time monitoring
2. **Span deduplication**: Removal of pending spans when the corresponding complete span is available
3. **Custom processors**: Extension points for adding custom span processing logic
4. **Internal attributes**: Automatic enrichment of spans with logfire-specific metadata

## Pending Spans

Pending spans are a unique feature that provides immediate visibility into operations as they start, without waiting for completion.

### Why Pending Spans Exist

Traditional distributed tracing only exports spans when they complete. This creates a visibility gap: long-running operations are invisible until they finish. Pending spans solve this by emitting a preliminary span immediately when an operation begins, allowing real-time monitoring of in-progress work.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Layer as "LogfireTracingLayerInner"
    participant Tracer as "LogfireTracer"
    participant Processor as "SpanProcessor"
    
    App->>Layer: tracing::span! created
    Layer->>Layer: on_new_span()<br/>Add logfire attributes
    
    Note over Layer: Span not yet entered
    
    App->>Layer: .entered() - first enter
    Layer->>Layer: on_enter()<br/>Check LogfirePendingSpanSent
    
    alt First enter
        Layer->>Tracer: emit_pending_span()
        Tracer->>Tracer: Clone span builder<br/>Set span_type="pending_span"
        Tracer->>Processor: Export pending span
        Layer->>Layer: Mark LogfirePendingSpanSent
    end
    
    Note over App: Operation executes...
    
    App->>Layer: Span dropped
    Layer->>Layer: on_close()
    Layer->>Processor: Export real span<br/>span_type="span"
```

**Sources**: [src/bridges/tracing.rs:194-211](), [src/bridges/tracing.rs:341-407]()

### Pending Span Implementation

The pending span mechanism is implemented in the `LogfireTracingLayerInner` struct through several lifecycle hooks:

#### Span Creation (`on_new_span`)

When a span is created, logfire-specific attributes are added:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `logfire.level_num` | Numeric severity | Enables filtering by severity |
| `logfire.span_type` | `"span"` | Distinguishes from pending spans |

[src/bridges/tracing.rs:159-186]()

#### First Entry (`on_enter`)

When a span is first entered, the pending span is emitted:

```mermaid
flowchart TD
    Enter["on_enter() called"]
    CheckSent{"LogfirePendingSpanSent<br/>exists?"}
    Return["Return early"]
    MarkSent["Insert LogfirePendingSpanSent marker"]
    CheckOtel{"OtelData<br/>present?"}
    EmitPending["emit_pending_span()"]
    Done["Continue"]
    
    Enter --> CheckSent
    CheckSent -->|Yes| Return
    CheckSent -->|No| MarkSent
    MarkSent --> CheckOtel
    CheckOtel -->|Yes| EmitPending
    CheckOtel -->|No| Done
    EmitPending --> Done
```

The `LogfirePendingSpanSent` marker prevents duplicate pending spans if a span is entered multiple times.

**Sources**: [src/bridges/tracing.rs:194-211](), [src/bridges/tracing.rs:338-339]()

#### Pending Span Construction

The `emit_pending_span` function creates a modified copy of the span with specific attributes:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `logfire.span_type` | `"pending_span"` | Identifies as pending span |
| `logfire.pending_parent_id` | Parent span ID | Links to original parent |
| `span_id` | New generated ID | Unique identifier for pending span |
| `parent_span_id` | Original span ID | Makes pending span child of real span |

The pending span is emitted with zero duration (start time = end time) to indicate it's a snapshot, not a completed operation.

**Sources**: [src/bridges/tracing.rs:341-407]()

#### Span Closure Handling

If a span is closed without ever being entered (e.g., created but never used), the pending span is emitted during closure:

[src/bridges/tracing.rs:253-272]()

This ensures all spans have at least minimal visibility, even if they're dropped immediately.

### Pending Span Attributes

The pending span inherits most attributes from the original span builder but with key modifications:

```mermaid
graph LR
    subgraph "Original Span Builder"
        OriginalID["span_id: 0xABCD"]
        OriginalParent["parent_span_id: 0x1234"]
        OriginalType["logfire.span_type: 'span'"]
        OriginalAttrs["Other attributes"]
    end
    
    subgraph "Pending Span"
        NewID["span_id: 0xEF01<br/>(newly generated)"]
        PendingParent["parent_span_id: 0xABCD<br/>(original span)"]
        PendingType["logfire.span_type:<br/>'pending_span'"]
        PendingOrigParent["logfire.pending_parent_id:<br/>'0x1234'"]
        InheritedAttrs["Inherited attributes"]
    end
    
    OriginalID -.->|"Becomes parent"| PendingParent
    OriginalParent -.->|"Preserved"| PendingOrigParent
    OriginalType -->|"Modified"| PendingType
    OriginalAttrs -->|"Copied"| InheritedAttrs
```

**Sources**: [src/bridges/tracing.rs:361-406]()

## Span Deduplication

### The RemovePendingSpansExporter

The `RemovePendingSpansExporter` is a wrapper exporter that deduplicates pending spans when the corresponding real span is available. This prevents duplicate entries in the backend when both pending and completed spans are exported in the same batch.

```mermaid
flowchart TD
    Input["Vec&lt;SpanData&gt; received"]
    GroupByID["Group spans by<br/>(trace_id, span_id)"]
    Iterate["Iterate through spans"]
    CheckType{"span_type?"}
    Pending["'pending_span'"]
    Real["'span'"]
    Other["Other/None"]
    
    StorePending["Store in HashMap<br/>key = (trace_id, parent_span_id)"]
    StoreReal["Store in HashMap<br/>key = (trace_id, span_id)<br/>Overwrites pending if exists"]
    PassThrough["Add to output directly"]
    
    Collect["Collect HashMap values"]
    Export["Export deduplicated spans"]
    
    Input --> Iterate
    Iterate --> CheckType
    CheckType -->|"pending_span"| Pending
    CheckType -->|"span"| Real
    CheckType -->|"other"| Other
    
    Pending --> StorePending
    Real --> StoreReal
    Other --> PassThrough
    
    StorePending --> Iterate
    StoreReal --> Iterate
    PassThrough --> Iterate
    
    Iterate -->|Done| Collect
    Collect --> Export
```

**Sources**: [src/internal/exporters/remove_pending.rs:19-47]()

### Deduplication Logic

The deduplication algorithm uses a `HashMap` keyed by `(trace_id, span_id)`:

1. **Pending spans**: Stored with key `(trace_id, parent_span_id)` - the parent is the real span
2. **Real spans**: Stored with key `(trace_id, span_id)` - overwrites any pending span with matching ID
3. **Other spans**: Passed through without modification

This approach ensures that if both pending and real spans are in the same batch, only the real span is exported.

#### Example Scenario

```mermaid
sequenceDiagram
    participant Batch as "Batch Processor"
    participant Dedup as "RemovePendingSpansExporter"
    participant HashMap as "spans_by_id"
    participant Inner as "Inner Exporter"
    
    Note over Batch: Batch contains:<br/>- Pending span (0xABCD)<br/>- Real span (0xABCD)
    
    Batch->>Dedup: export([pending_span, real_span])
    Dedup->>HashMap: Insert pending<br/>key=(trace, 0xABCD)
    Dedup->>HashMap: Insert real<br/>key=(trace, 0xABCD)<br/>(overwrites pending)
    HashMap->>Dedup: Return [real_span]
    Dedup->>Inner: export([real_span])
```

**Sources**: [src/internal/exporters/remove_pending.rs:20-46]()

### Testing Deduplication

The test in [src/internal/exporters/remove_pending.rs:78-132]() demonstrates deduplication:

1. Configure batch processor with 1000-second delay to ensure all spans in one batch
2. Create multiple spans with pending spans enabled
3. Verify that only real spans (with `span_type = "span"`) are exported
4. Confirm pending spans are removed from the final output

## Custom Span Processors

Custom span processors can be added to extend the span processing pipeline beyond the default behavior.

### Adding Processors

Processors are added via the `LogfireConfigBuilder`:

```rust
// Example usage (not actual code)
logfire::configure()
    .with_additional_span_processor(my_processor)
    .finish()
```

The `with_additional_span_processor` method accepts any type implementing `opentelemetry_sdk::trace::SpanProcessor`.

**Sources**: Referenced in [src/internal/exporters/remove_pending.rs:85-98](), test usage in [tests/test_span_attributes.rs:17-19]()

### Processor Execution Order

```mermaid
graph TB
    SpanCreated["Span Created"]
    TracingLayer["LogfireTracingLayerInner<br/>Adds logfire attributes<br/>Emits pending spans"]
    
    subgraph "Configured Processors (parallel)"
        BatchProc["BatchSpanProcessor<br/>(default)"]
        SimpleProc["SimpleSpanProcessor<br/>(if configured)"]
        CustomProc["Custom Processors<br/>(if configured)"]
    end
    
    SpanCreated --> TracingLayer
    TracingLayer --> BatchProc
    TracingLayer --> SimpleProc
    TracingLayer --> CustomProc
    
    BatchProc --> Export1["To configured exporters"]
    SimpleProc --> Export2["To configured exporters"]
    CustomProc --> Export3["To custom logic"]
```

Multiple processors operate independently. Each receives all span data and can process it according to its own logic.

**Sources**: [src/bridges/tracing.rs:159-272]()

### Common Custom Processor Use Cases

| Use Case | Implementation | Example |
|----------|----------------|---------|
| **Testing** | `SimpleSpanProcessor` with `InMemorySpanExporter` | Capture spans for assertions |
| **Filtering** | Wrapper processor with filtering logic | Remove low-priority spans |
| **Enrichment** | Modify span attributes before export | Add environment metadata |
| **Deduplication** | `RemovePendingSpansExporter` | Remove pending spans |
| **Sampling** | Wrapper with sampling decision | Reduce data volume |

**Sources**: [tests/test_span_attributes.rs:17-19](), [src/internal/exporters/remove_pending.rs:78-98]()

## Internal Span Attributes

Logfire automatically adds several attributes to spans for internal tracking and visualization:

### Core Logfire Attributes

| Attribute | Type | Added When | Purpose |
|-----------|------|------------|---------|
| `logfire.level_num` | `i64` | Span creation | Numeric severity level (5=DEBUG, 9=INFO, etc.) |
| `logfire.span_type` | `String` | Span creation | `"span"` for real spans, `"pending_span"` for pending |
| `logfire.pending_parent_id` | `String` | Pending span emission | Original parent span ID (for pending spans only) |

**Sources**: [src/bridges/tracing.rs:180-184](), [src/bridges/tracing.rs:375-396]()

### OpenTelemetry Standard Attributes

These are added by the underlying `tracing-opentelemetry` layer:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `code.filepath` | `String` | Source file location |
| `code.namespace` | `String` | Module path |
| `code.lineno` | `i64` | Line number |
| `thread.id` | `i64` | Thread identifier |
| `thread.name` | `String` | Thread name |
| `busy_ns` | `i64` | Time span was active (for real spans) |
| `idle_ns` | `i64` | Time span was inactive (for real spans) |

**Sources**: Test snapshots in [src/bridges/tracing.rs:589-653]()

### Attribute Processing Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Macro as "span! macro"
    participant Layer as "LogfireTracingLayerInner"
    participant OtelLayer as "OpenTelemetryLayer"
    participant OtelData as "OtelData extension"
    
    App->>Macro: span!("name", attr1 = value1)
    Macro->>Layer: on_new_span(attrs)
    Layer->>OtelLayer: on_new_span(attrs)
    OtelLayer->>OtelData: Store user attributes
    Layer->>OtelData: Add logfire.level_num
    Layer->>OtelData: Add logfire.span_type
    
    Note over OtelData: Attributes now include:<br/>- User attributes<br/>- OTel standard attributes<br/>- Logfire attributes
    
    App->>Layer: .entered()
    Layer->>OtelData: Clone builder
    Layer->>OtelData: Modify span_type="pending_span"
    Layer->>OtelData: Add logfire.pending_parent_id
    Layer->>Layer: Export pending span
```

**Sources**: [src/bridges/tracing.rs:159-186](), [src/bridges/tracing.rs:361-396]()

## Sampling and Pending Spans

Pending spans respect OpenTelemetry sampling decisions. If a span is not sampled (sampling decision is `Drop` or `RecordOnly`), no pending span is emitted:

```mermaid
flowchart TD
    Enter["Span entered"]
    CheckSent{"Already sent<br/>pending span?"}
    Return1["Return"]
    GetContext["Get sampled context"]
    CheckSampling{"Sampling decision?"}
    Drop["Drop"]
    RecordOnly["RecordOnly"]
    RecordAndSample["RecordAndSample"]
    Skip["Skip pending span"]
    Emit["Emit pending span"]
    
    Enter --> CheckSent
    CheckSent -->|Yes| Return1
    CheckSent -->|No| GetContext
    GetContext --> CheckSampling
    CheckSampling --> Drop
    CheckSampling --> RecordOnly
    CheckSampling --> RecordAndSample
    Drop --> Skip
    RecordOnly --> Skip
    RecordAndSample --> Emit
```

This ensures that pending spans don't bypass sampling decisions, maintaining consistency with the configured sampling strategy.

**Sources**: [src/bridges/tracing.rs:342-359]()

## Configuration Example

A complete example showing how to configure span processing with custom processors:

```rust
use opentelemetry_sdk::trace::{BatchSpanProcessor, SimpleSpanProcessor};

let exporter = InMemorySpanExporterBuilder::new().build();

let logfire = logfire::configure()
    .local()  // Don't set global subscriber
    .send_to_logfire(false)  // No OTLP export
    .with_additional_span_processor(
        SimpleSpanProcessor::new(
            RemovePendingSpansExporter::new(exporter.clone())
        )
    )
    .finish()
    .unwrap();
```

This configuration:
1. Creates an in-memory exporter for testing
2. Wraps it with `RemovePendingSpansExporter` for deduplication
3. Uses `SimpleSpanProcessor` for synchronous processing
4. Disables global subscriber and OTLP export

**Sources**: [src/internal/exporters/remove_pending.rs:82-105](), [tests/test_span_attributes.rs:14-21]()

---

# Page: Architecture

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

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/logfire.rs](src/logfire.rs)

</details>



This document explains the internal implementation details of the logfire-rust SDK, focusing on how components are initialized, how telemetry data flows through the system, and how resources are managed throughout the application lifecycle.

For information about how the SDK integrates with OpenTelemetry components, see [OpenTelemetry Integration](#8.2). For configuration APIs exposed to users, see [Configuration API](#4.2).

## Provider Architecture

The core of logfire-rust is built around three OpenTelemetry SDK providers that manage different telemetry signal types. Each provider is independently configured but shares common resources.

### Provider Structure

```mermaid
graph TB
    subgraph "Logfire Instance"
        LogfireStruct["Logfire struct<br/>(src/logfire.rs:58)"]
    end
    
    subgraph "OpenTelemetry Providers"
        TracerProvider["SdkTracerProvider<br/>tracer_provider"]
        MeterProvider["SdkMeterProvider<br/>meter_provider"]
        LoggerProvider["SdkLoggerProvider<br/>logger_provider"]
    end
    
    subgraph "Internal Components"
        LogfireTracer["LogfireTracer<br/>tracer"]
        EnvFilter["EnvFilter<br/>env_filter"]
        Subscriber["tracing Subscriber<br/>subscriber"]
    end
    
    subgraph "Shared Resources"
        Resources["OpenTelemetry Resources<br/>service.name, service.version"]
        IdGenerator["UlidIdGenerator<br/>Trace/Span ID generation"]
    end
    
    LogfireStruct --> TracerProvider
    LogfireStruct --> MeterProvider
    LogfireStruct --> LoggerProvider
    LogfireStruct --> LogfireTracer
    LogfireStruct --> EnvFilter
    LogfireStruct --> Subscriber
    
    TracerProvider --> Resources
    MeterProvider --> Resources
    LoggerProvider --> Resources
    TracerProvider --> IdGenerator
    
    LogfireTracer --> TracerProvider
    LogfireTracer --> MeterProvider
    LogfireTracer --> LoggerProvider
```

**Sources:** [src/logfire.rs:58-67](), [src/logfire.rs:313-354]()

The `Logfire` struct holds references to all three providers:

| Field | Type | Purpose |
|-------|------|---------|
| `tracer_provider` | `SdkTracerProvider` | Manages span lifecycle and processors |
| `meter_provider` | `SdkMeterProvider` | Manages metric instruments and readers |
| `logger_provider` | `SdkLoggerProvider` | Manages log record processors |
| `tracer` | `LogfireTracer` | Internal handler wrapping OTel components |
| `env_filter` | `Arc<EnvFilter>` | Shared filtering configuration |
| `subscriber` | `Arc<dyn Subscriber>` | Tracing subscriber for spans |

### Resource Configuration

Resources are shared across all three providers and configured during initialization:

```mermaid
graph LR
    subgraph "Configuration Sources"
        ConfigAPI["LogfireConfigBuilder<br/>service_name, service_version"]
        EnvVars["Environment Variables<br/>LOGFIRE_SERVICE_NAME, etc."]
        CustomResources["advanced.resources<br/>User-provided resources"]
    end
    
    subgraph "Resource Builder"
        ResourceBuilder["Resource::builder()"]
        ServiceName["service.name attribute"]
        ServiceVersion["service.version attribute"]
        Environment["deployment.environment.name"]
    end
    
    ConfigAPI --> ResourceBuilder
    EnvVars --> ResourceBuilder
    CustomResources --> ResourceBuilder
    ResourceBuilder --> ServiceName
    ResourceBuilder --> ServiceVersion
    ResourceBuilder --> Environment
    
    ServiceName --> AllProviders["Applied to all 3 providers"]
    ServiceVersion --> AllProviders
    Environment --> AllProviders
```

**Sources:** [src/logfire.rs:324-354]()

Resources are built in a specific order where user-provided resources can override default values. The same resource configuration is applied to all three providers to ensure consistent metadata across all telemetry signals.

## Background Runtime System

logfire-rust spawns a dedicated background thread with a Tokio runtime to handle all asynchronous export operations. This design isolates telemetry operations from the application's runtime and prevents telemetry from generating its own telemetry (infinite loop).

### Runtime Thread Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        ConfigFinish["LogfireConfigBuilder::finish()"]
        SpawnCall["spawn_runtime_and_exporters()"]
    end
    
    subgraph "Background Thread"
        TokioRuntime["tokio::Runtime<br/>current_thread runtime"]
        TelemetrySuppression["Context::enter_telemetry_suppressed_scope()"]
        ShutdownRx["oneshot::Receiver<br/>Blocks until shutdown signal"]
    end
    
    subgraph "Runtime Configuration"
        ThreadStart["on_thread_start()<br/>Set suppression guard"]
        ThreadStop["on_thread_stop()<br/>Clear suppression guard"]
        ThreadName["Thread name:<br/>logfire-export-runtime"]
    end
    
    subgraph "Processors Created on Runtime"
        BatchSpanProc["BatchSpanProcessor<br/>Uses runtime::Tokio"]
        BatchLogProc["BatchLogProcessor<br/>Uses runtime::Tokio"]
        PeriodicReader["PeriodicReader<br/>Uses runtime::Tokio"]
    end
    
    ConfigFinish --> SpawnCall
    SpawnCall --> TokioRuntime
    TokioRuntime --> ThreadStart
    TokioRuntime --> ThreadStop
    TokioRuntime --> ShutdownRx
    
    TelemetrySuppression -.-> BatchSpanProc
    TelemetrySuppression -.-> BatchLogProc
    TelemetrySuppression -.-> PeriodicReader
    
    ShutdownRx --> ThreadExit["Thread exits on shutdown"]
```

**Sources:** [src/logfire.rs:687-788]()

### Telemetry Suppression Mechanism

The background runtime implements telemetry suppression using thread-local storage to prevent the export process from generating telemetry:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Spawn as Thread::spawn
    participant RT as Tokio Runtime
    participant TLS as Thread-Local SUPPRESS_GUARD
    participant Processors as Batch Processors
    
    Main->>Spawn: Create runtime thread
    Spawn->>RT: tokio::runtime::Builder::new()
    
    Note over RT: on_thread_start() hook
    RT->>TLS: Store Context::enter_telemetry_suppressed_scope()
    
    Note over Processors: Processors spawn tasks
    Processors->>RT: Export operations run
    
    Note over RT: Telemetry suppression active
    RT-->>Processors: Export calls don't create spans/logs
    
    Note over Main: Application calls shutdown()
    Main->>RT: Send oneshot signal
    
    Note over RT: on_thread_stop() hook
    RT->>TLS: Drop suppression guard
    RT->>Spawn: Thread exits
```

**Sources:** [src/logfire.rs:700-722]()

The `thread_local! { static SUPPRESS_GUARD }` pattern at [src/logfire.rs:700-701]() ensures that any OpenTelemetry operations performed by the export process itself do not create new telemetry, preventing infinite loops.

### Processor Creation Synchronization

Processors must be created on the background runtime's context to ensure they spawn tasks correctly:

```mermaid
graph LR
    subgraph "Scope Guard Pattern"
        ScopeSpawn["std::thread::scope()"]
        HandleEnter["handle.enter()"]
        CreateProcessors["Create processors<br/>while guard is active"]
    end
    
    subgraph "Processor Creation"
        SpanProc["BatchSpanProcessor::builder()"]
        LogProc["BatchLogProcessor::builder()"]
        MetricProc["PeriodicReader::builder()"]
    end
    
    ScopeSpawn --> HandleEnter
    HandleEnter --> CreateProcessors
    CreateProcessors --> SpanProc
    CreateProcessors --> LogProc
    CreateProcessors --> MetricProc
    
    SpanProc --> Tasks["Spawn async tasks<br/>on runtime handle"]
    LogProc --> Tasks
    MetricProc --> Tasks
```

**Sources:** [src/logfire.rs:740-780]()

The pattern at [src/logfire.rs:740-780]() uses `std::thread::scope()` and `handle.enter()` to ensure processors are created in the runtime's context, allowing them to spawn background tasks even though the main application thread may not have a Tokio runtime.

## Batch Processing Pipeline

All three telemetry signal types use batch processing to optimize export performance and reduce network overhead.

### Processor Configuration

```mermaid
graph TB
    subgraph "Span Processing"
        SpanGen["Span generated"]
        SpanProc["BatchSpanProcessor"]
        SpanBatch["Batch: 512 spans<br/>or 500ms delay"]
        SpanExport["OTLP Span Exporter"]
    end
    
    subgraph "Log Processing"
        LogGen["Log generated"]
        LogProc["BatchLogProcessor<br/>wrapped in LogProcessorShutdownHack"]
        LogBatch["Batch: default size<br/>async runtime"]
        LogExport["OTLP Log Exporter"]
    end
    
    subgraph "Metric Processing"
        MetricGen["Metric recorded"]
        MetricReader["PeriodicReader"]
        MetricCollect["Periodic collection<br/>default interval"]
        MetricExport["OTLP Metric Exporter"]
    end
    
    SpanGen --> SpanProc
    SpanProc --> SpanBatch
    SpanBatch --> SpanExport
    
    LogGen --> LogProc
    LogProc --> LogBatch
    LogBatch --> LogExport
    
    MetricGen --> MetricReader
    MetricReader --> MetricCollect
    MetricCollect --> MetricExport
```

**Sources:** [src/logfire.rs:745-774]()

| Processor | Type | Batch Configuration | Runtime |
|-----------|------|---------------------|---------|
| Span | `BatchSpanProcessor` | 500ms scheduled delay | `runtime::Tokio` |
| Log | `BatchLogProcessor` | Default batch config | `runtime::Tokio` |
| Metric | `PeriodicReader` | Default periodic interval | `runtime::Tokio` |

The span processor's 500ms delay at [src/logfire.rs:751]() matches the Python SDK's behavior for consistency across implementations.

### Processor Chain

Multiple processors can be registered for each signal type:

```mermaid
graph LR
    subgraph "Span Processor Chain"
        SpanEvent["Span Event"]
        OTLPSpanProc["OTLP BatchSpanProcessor"]
        ConsoleSpanProc["Console SimpleProcessor"]
        CustomSpanProc["Custom Processors<br/>from config"]
    end
    
    subgraph "Log Processor Chain"
        LogEvent["Log Event"]
        OTLPLogProc["OTLP BatchLogProcessor"]
        ConsoleLogProc["Console SimpleProcessor"]
        CustomLogProc["Custom Processors<br/>from advanced options"]
    end
    
    SpanEvent --> OTLPSpanProc
    SpanEvent --> ConsoleSpanProc
    SpanEvent --> CustomSpanProc
    
    LogEvent --> OTLPLogProc
    LogEvent --> ConsoleLogProc
    LogEvent --> CustomLogProc
```

**Sources:** [src/logfire.rs:385-407](), [src/logfire.rs:440-442]()

Processors are added in sequence:
1. OTLP exporters (if `send_to_logfire` is true) - [src/logfire.rs:378-390]()
2. Console processors (if configured) - [src/logfire.rs:396-403]()
3. Custom processors from configuration - [src/logfire.rs:405-407](), [src/logfire.rs:440-442]()

Each processor receives all telemetry events, allowing simultaneous export to multiple destinations.

## Lifecycle Management

The SDK implements a multi-stage lifecycle with careful resource management to ensure clean shutdown.

### Initialization State Machine

```mermaid
stateDiagram-v2
    [*] --> Unconfigured
    Unconfigured --> Building: configure()
    
    Building --> ResolvingConfig: finish()
    ResolvingConfig --> LoadingToken: Check env vars
    LoadingToken --> LoadingCredentials: No token found
    LoadingCredentials --> CreatingRuntime: Token resolved
    LoadingToken --> CreatingRuntime: Token found
    
    CreatingRuntime --> SpawningThread: spawn_runtime_and_exporters()
    SpawningThread --> CreatingProcessors: Thread running
    CreatingProcessors --> BuildingProviders: Processors created
    
    BuildingProviders --> InstallingGlobals: local = false
    BuildingProviders --> Ready: local = true
    InstallingGlobals --> Ready: Global state set
    
    Ready --> [*]: Logfire instance returned
```

**Sources:** [src/logfire.rs:178-234]()

The initialization flow at [src/logfire.rs:178-234]() shows two paths:
- **Global mode** (default): Sets global tracing subscriber, logger, and meter provider
- **Local mode** (`.local()` configuration): Returns instance without modifying global state

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant Guard as ShutdownGuard
    participant Logfire as Logfire Instance
    participant Providers as OTel Providers
    participant Runtime as Background Thread
    
    Note over App: Guard goes out of scope
    App->>Guard: Drop
    Guard->>Guard: shutdown_inner()
    
    Guard->>Logfire: shutdown()
    
    Note over Logfire: Enter telemetry suppression
    Logfire->>Logfire: Context::enter_telemetry_suppressed_scope()
    
    Logfire->>Providers: tracer_provider.shutdown()
    Providers-->>Logfire: Flush all spans
    
    Logfire->>Providers: meter_provider.shutdown()
    Providers-->>Logfire: Flush all metrics
    
    Logfire->>Providers: logger_provider.shutdown()
    Providers-->>Logfire: Flush all logs
    
    Logfire->>Runtime: Send oneshot shutdown signal
    Runtime-->>Logfire: Acknowledge
    
    Logfire-->>Guard: Shutdown complete
    Guard-->>App: Drop complete
```

**Sources:** [src/logfire.rs:122-138](), [src/logfire.rs:516-543]()

The `ShutdownGuard` at [src/logfire.rs:512-543]() implements RAII-based shutdown:
- Holds an `Option<Logfire>` 
- On drop, calls `shutdown_inner()` which invokes `Logfire::shutdown()`
- Errors during shutdown are printed to stderr but don't panic

### Shutdown Signal Channel

```mermaid
graph LR
    subgraph "Creation"
        SpawnExporters["spawn_runtime_and_exporters()"]
        CreateChannel["oneshot::channel()"]
        ReturnTx["Return Sender to Logfire"]
        PassRx["Pass Receiver to thread"]
    end
    
    subgraph "Storage"
        LogfireStruct["Logfire::shutdown_sender<br/>Arc<Mutex<Option<Sender>>>"]
    end
    
    subgraph "Shutdown"
        ShutdownCall["Logfire::shutdown()"]
        TakeSender["sender_guard.take()"]
        SendSignal["sender.send(())"]
    end
    
    subgraph "Background Thread"
        BlockOnRx["rt.block_on(shutdown_rx)"]
        ThreadExit["Thread exits"]
    end
    
    SpawnExporters --> CreateChannel
    CreateChannel --> ReturnTx
    CreateChannel --> PassRx
    ReturnTx --> LogfireStruct
    PassRx --> BlockOnRx
    
    ShutdownCall --> TakeSender
    TakeSender --> SendSignal
    SendSignal --> BlockOnRx
    BlockOnRx --> ThreadExit
```

**Sources:** [src/logfire.rs:726-738](), [src/logfire.rs:131-135]()

The shutdown sender is wrapped in `Arc<Mutex<Option<Sender>>>` at [src/logfire.rs:66]() to:
- Allow shared ownership between `Logfire` clones
- Ensure the signal is only sent once (via `Option::take()`)
- Provide thread-safe access to the sender

## Configuration Resolution

Configuration values are resolved from multiple sources with a specific precedence order.

### Token Resolution Flow

```mermaid
graph TD
    Start["Configuration Start"]
    CheckBuilder["Check LogfireConfigBuilder::token"]
    CheckEnv["Check LOGFIRE_TOKEN env var"]
    CheckCredFile["Check .logfire/logfire_credentials.json"]
    EvaluateSend["Evaluate send_to_logfire setting"]
    
    HasToken["Token Available"]
    NoToken["No Token"]
    
    RequireToken{"SendToLogfire::Yes?"}
    TokenError["Return TokenRequired error"]
    Success["Continue with token"]
    SuccessNoToken["Continue without token"]
    
    Start --> CheckBuilder
    CheckBuilder -->|token.is_some()| HasToken
    CheckBuilder -->|token.is_none()| CheckEnv
    
    CheckEnv -->|Found| HasToken
    CheckEnv -->|Not found| CheckCredFile
    
    CheckCredFile -->|Found| HasToken
    CheckCredFile -->|Not found| NoToken
    
    HasToken --> EvaluateSend
    NoToken --> EvaluateSend
    
    EvaluateSend --> RequireToken
    RequireToken -->|Yes + has token| Success
    RequireToken -->|Yes + no token| TokenError
    RequireToken -->|IfTokenPresent| Success
    RequireToken -->|IfTokenPresent + no token| SuccessNoToken
    RequireToken -->|No| SuccessNoToken
```

**Sources:** [src/logfire.rs:280-303](), [src/logfire.rs:305-311]()

Token resolution precedence:
1. `LogfireConfigBuilder.token` - programmatic configuration
2. `LOGFIRE_TOKEN` environment variable - [src/logfire.rs:283]()
3. `.logfire/logfire_credentials.json` file - [src/logfire.rs:236-274]() (requires `data-dir` feature)

### Base URL Determination

```mermaid
graph LR
    subgraph "Base URL Sources"
        AdvancedOpts["AdvancedOptions::base_url"]
        CredFileURL["logfire_credentials.json<br/>logfire_api_url field"]
        TokenDetect["get_base_url_from_token()"]
    end
    
    subgraph "Resolution Logic"
        CheckAdvanced["Check advanced.base_url"]
        CheckCredFile["Check credentials file"]
        DetectFromToken["Detect from token prefix"]
    end
    
    subgraph "Default URLs"
        USURL["https://logfire-us.pydantic.dev"]
        EUURL["https://logfire-eu.pydantic.dev"]
    end
    
    AdvancedOpts --> CheckAdvanced
    CheckAdvanced -->|Some| FinalURL["Use specified URL"]
    CheckAdvanced -->|None| CheckCredFile
    
    CredFileURL --> CheckCredFile
    CheckCredFile -->|Some| FinalURL
    CheckCredFile -->|None| DetectFromToken
    
    TokenDetect --> DetectFromToken
    DetectFromToken --> USURL
    DetectFromToken --> EUURL
```

**Sources:** [src/logfire.rs:367-375]()

Base URL resolution at [src/logfire.rs:367-375]():
1. `advanced_options.base_url` - explicit override
2. Credentials file `logfire_api_url` - [src/logfire.rs:299-301]()
3. Token-based detection via `get_base_url_from_token()` - determines US vs EU region

## Global vs Local State Management

The SDK supports two configuration modes that control how global state is managed.

### Global Configuration Mode

```mermaid
graph TB
    subgraph "Global State"
        GlobalTracer["GLOBAL_TRACER<br/>OnceLock<LogfireTracer>"]
        GlobalSubscriber["tracing::subscriber<br/>set_global_default()"]
        GlobalLogger["log::set_logger()"]
        GlobalMeter["opentelemetry::global<br/>set_meter_provider()"]
        GlobalPropagator["opentelemetry::global<br/>set_text_map_propagator()"]
    end
    
    subgraph "Configuration"
        FinishDefault["finish() with local=false"]
        SetGlobals["Set all global state"]
    end
    
    subgraph "Access Points"
        SpanMacro["logfire::span!"]
        InfoMacro["logfire::info!"]
        MetricFunc["logfire::u64_counter()"]
    end
    
    FinishDefault --> SetGlobals
    SetGlobals --> GlobalTracer
    SetGlobals --> GlobalSubscriber
    SetGlobals --> GlobalLogger
    SetGlobals --> GlobalMeter
    SetGlobals --> GlobalPropagator
    
    SpanMacro --> GlobalTracer
    InfoMacro --> GlobalTracer
    MetricFunc --> GlobalMeter
```

**Sources:** [src/logfire.rs:201-222]()

Global mode at [src/logfire.rs:201-222]() sets:
- Global tracing subscriber via `tracing::subscriber::set_global_default()`
- Global logger via `log::set_logger()`
- Global meter provider via `opentelemetry::global::set_meter_provider()`
- Global propagator (TraceContext + Baggage)
- Global tracer in `GLOBAL_TRACER` `OnceLock`

This allows macros like `logfire::info!` to work without explicit `Logfire` instance references.

### Local Configuration Mode

```mermaid
graph TB
    subgraph "Thread-Local State"
        LocalTracer["LOCAL_TRACER<br/>thread_local RefCell<Option<LogfireTracer>>"]
    end
    
    subgraph "Configuration"
        FinishLocal["finish() with .local()"]
        SkipGlobals["Skip global state setup"]
        ReturnInstance["Return Logfire instance"]
    end
    
    subgraph "Usage Pattern"
        SetLocal["set_local_logfire()"]
        LocalGuard["LocalLogfireGuard"]
        UseAPI["Use logfire APIs"]
        DropGuard["Guard drops"]
    end
    
    FinishLocal --> SkipGlobals
    SkipGlobals --> ReturnInstance
    ReturnInstance --> SetLocal
    SetLocal --> LocalGuard
    LocalGuard --> LocalTracer
    LocalTracer --> UseAPI
    UseAPI --> DropGuard
    DropGuard --> ClearLocal["Clear LOCAL_TRACER"]
```

**Sources:** [src/logfire.rs:615-662]()

Local mode:
- Does not set global state (check at [src/logfire.rs:201]())
- Uses `LOCAL_TRACER` thread-local storage
- Requires explicit `set_local_logfire()` call - [src/logfire.rs:648-662]()
- `LocalLogfireGuard` restores previous state on drop - [src/logfire.rs:637-645]()

This mode is essential for:
- Testing (avoid global state pollution)
- Multiple Logfire instances in one application
- Integration with existing tracing/logging setups

### Tracer Access Pattern

```mermaid
graph TD
    MacroCall["Macro invoked<br/>logfire::info!()"]
    TryGlobal["Try GLOBAL_TRACER.get()"]
    TryLocal["Try LOCAL_TRACER.with_borrow()"]
    
    HasGlobal{"Global set?"}
    HasLocal{"Local set?"}
    
    UseGlobal["Use global tracer"]
    UseLocal["Use local tracer"]
    NoOp["No-op / return"]
    
    MacroCall --> TryGlobal
    TryGlobal --> HasGlobal
    HasGlobal -->|Yes| UseGlobal
    HasGlobal -->|No| TryLocal
    
    TryLocal --> HasLocal
    HasLocal -->|Yes| UseLocal
    HasLocal -->|No| NoOp
```

**Sources:** Referenced in `internal/logfire_tracer.rs` (not shown in provided files)

The `LogfireTracer::try_with()` pattern checks:
1. `GLOBAL_TRACER` - set in global mode
2. `LOCAL_TRACER` - set via `set_local_logfire()`
3. Return early if neither is available (unconfigured SDK)

This design allows the SDK to work in both global and local modes with the same macro APIs.

---

# Page: OpenTelemetry Integration

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/logfire.rs](src/logfire.rs)
- [tests/test_basic_exports.rs](tests/test_basic_exports.rs)

</details>



This page details how logfire-rust wraps and extends the OpenTelemetry SDK to provide its observability functionality. It explains the provider architecture, signal processing pipeline, exporter configuration, and how the SDK maintains compatibility with the broader OpenTelemetry ecosystem.

For information about using the high-level logfire APIs (spans, logs, metrics), see [Core Concepts](#3). For details on internal architecture decisions, see [Internal Architecture](#8.1).

## Architecture Overview

Logfire-rust is built as an opinionated wrapper around the OpenTelemetry SDK for Rust. The codebase does not reimplement telemetry collection; instead, it configures and composes OpenTelemetry components to create a streamlined developer experience while maintaining full compatibility with the OpenTelemetry ecosystem.

The integration strategy consists of:
1. **Provider Management**: Initializing and managing `SdkTracerProvider`, `SdkMeterProvider`, and `SdkLoggerProvider` instances
2. **Processor Configuration**: Setting up batch processors for async export with sensible defaults
3. **Exporter Selection**: Conditionally creating OTLP exporters based on configuration
4. **Resource Enrichment**: Attaching service metadata and custom attributes to all signals
5. **Global State Management**: Optionally setting OpenTelemetry global providers for ecosystem compatibility

Sources: [Cargo.toml:22-40](), [src/logfire.rs:59-67](), [Diagram 1 (High-Level Architecture)]()

## Provider Initialization Pipeline

The following diagram shows how the three OpenTelemetry providers are constructed during `LogfireConfigBuilder::finish()`:

```mermaid
graph TB
    subgraph "Configuration Phase"
        ConfigBuilder["LogfireConfigBuilder"]
        ResolveToken["Token Resolution<br/>(env, file, explicit)"]
        ResolveConfig["SendToLogfire Resolution"]
    end
    
    subgraph "Builder Construction"
        TracerBuilder["SdkTracerProvider::builder()"]
        MeterBuilder["SdkMeterProvider::builder()"]
        LoggerBuilder["SdkLoggerProvider::builder()"]
    end
    
    subgraph "ID Generator"
        IDGen["UlidIdGenerator::new()"]
        CustomIDGen["Custom IdGenerator<br/>(via AdvancedOptions)"]
    end
    
    subgraph "Resource Assembly"
        ServiceResource["Resource::builder()<br/>service.name<br/>service.version<br/>deployment.environment.name"]
        CustomResources["Additional Resources<br/>(via AdvancedOptions)"]
        FinalResources["Combined Resource<br/>with_resource()"]
    end
    
    subgraph "Processor Attachment"
        SpanProcessors["BatchSpanProcessor<br/>SimpleConsoleSpanProcessor<br/>Custom processors"]
        LogProcessors["BatchLogProcessor<br/>SimpleConsoleLogProcessor<br/>Custom processors"]
        MetricReaders["PeriodicReader<br/>ManualReader<br/>Custom readers"]
    end
    
    subgraph "Provider Construction"
        TracerProvider["SdkTracerProvider"]
        MeterProvider["SdkMeterProvider"]
        LoggerProvider["SdkLoggerProvider"]
    end
    
    subgraph "Instrumentation"
        Tracer["tracer('logfire')"]
        Meter["meter('logfire')"]
        Logger["logger('logfire')"]
    end
    
    ConfigBuilder --> ResolveToken
    ConfigBuilder --> ResolveConfig
    
    ResolveToken --> TracerBuilder
    ResolveToken --> MeterBuilder
    ResolveToken --> LoggerBuilder
    
    IDGen --> TracerBuilder
    CustomIDGen --> TracerBuilder
    
    ServiceResource --> FinalResources
    CustomResources --> FinalResources
    
    FinalResources --> TracerBuilder
    FinalResources --> MeterBuilder
    FinalResources --> LoggerBuilder
    
    SpanProcessors --> TracerBuilder
    LogProcessors --> LoggerBuilder
    MetricReaders --> MeterBuilder
    
    TracerBuilder --> TracerProvider
    MeterBuilder --> MeterProvider
    LoggerBuilder --> LoggerProvider
    
    TracerProvider --> Tracer
    MeterProvider --> Meter
    LoggerProvider --> Logger
```

**Provider Initialization Sequence**

This diagram shows the complete initialization sequence from configuration to instrumented providers. The process ensures all three signal types (traces, logs, metrics) share consistent resource attributes and are configured with appropriate processors.

Sources: [src/logfire.rs:277-504](), [src/logfire.rs:313-438]()

### Provider Components

The `Logfire` struct holds references to all three OpenTelemetry providers:

| Component | Type | Purpose |
|-----------|------|---------|
| `tracer_provider` | `SdkTracerProvider` | Manages span collection and export |
| `meter_provider` | `SdkMeterProvider` | Manages metric instruments and aggregation |
| `logger_provider` | `SdkLoggerProvider` | Manages log record collection and export |
| `tracer` | `LogfireTracer` | Wrapper around OpenTelemetry `Tracer` |

Each provider is configured independently but shares:
- **Resource attributes**: Service name, version, environment
- **Export destination**: OTLP endpoint or console output
- **Lifecycle management**: Synchronized shutdown and flush operations

Sources: [src/logfire.rs:58-67](), [src/logfire.rs:224-233]()

## Signal Processing Pipeline

```mermaid
graph LR
    subgraph "Trace Pipeline"
        SpanCreation["Span Creation<br/>(opentelemetry::trace::Span)"]
        SpanProcessor["SpanProcessor<br/>on_start() / on_end()"]
        BatchSpan["BatchSpanProcessor<br/>500ms delay<br/>async runtime"]
        SpanExporter["SpanExporter<br/>(OTLP/Console/Custom)"]
    end
    
    subgraph "Log Pipeline"
        LogCreation["Log Record Creation<br/>(opentelemetry::logs::LogRecord)"]
        LogProcessor["LogProcessor<br/>emit()"]
        BatchLog["BatchLogProcessor<br/>async runtime"]
        LogExporter["LogExporter<br/>(OTLP/Console/Custom)"]
    end
    
    subgraph "Metric Pipeline"
        MetricCreation["Metric Recording<br/>(Counter/Histogram/etc)"]
        Aggregation["Aggregation<br/>per instrument"]
        MetricReader["MetricReader<br/>collect()"]
        PeriodicReader["PeriodicReader<br/>periodic collection"]
        MetricExporter["PushMetricExporter<br/>(OTLP/InMemory)"]
    end
    
    SpanCreation --> SpanProcessor
    SpanProcessor --> BatchSpan
    BatchSpan --> SpanExporter
    
    LogCreation --> LogProcessor
    LogProcessor --> BatchLog
    BatchLog --> LogExporter
    
    MetricCreation --> Aggregation
    Aggregation --> MetricReader
    MetricReader --> PeriodicReader
    PeriodicReader --> MetricExporter
```

**OpenTelemetry Signal Processing**

This diagram illustrates the three parallel processing pipelines for traces, logs, and metrics. Each signal type follows the OpenTelemetry processing model with processors/readers and exporters.

Sources: [src/logfire.rs:377-389](), [src/logfire.rs:405-407](), [src/logfire.rs:413-415]()

### Batch Processing Configuration

Logfire configures batch processors with specific parameters optimized for the Logfire platform:

**Span Processing** ([src/logfire.rs:745-754]()):
- Uses `BatchSpanProcessor` with `runtime::Tokio` async runtime
- Scheduled delay: 500ms (matching Python SDK)
- Configured via `BatchConfigBuilder`

**Log Processing** ([src/logfire.rs:756-762]()):
- Uses `BatchLogProcessor` with `runtime::Tokio` async runtime
- Wrapped in `LogProcessorShutdownHack` to work around SDK shutdown ordering issues

**Metric Processing** ([src/logfire.rs:764-774]()):
- Uses `PeriodicReader` for automatic collection
- Conditionally created only when `config.metrics.is_some()`
- Supports custom metric readers via `MetricsOptions.additional_readers`

Sources: [src/logfire.rs:745-774](), [Cargo.toml:26-35]()

## OTLP Export Configuration

Logfire supports multiple OTLP export protocols through Cargo feature flags:

```mermaid
graph TB
    subgraph "Feature Flags"
        DefaultFeature["default = export-http-protobuf"]
        HTTPProto["export-http-protobuf"]
        HTTPJSON["export-http-json"]
        GRPC["export-grpc"]
    end
    
    subgraph "OpenTelemetry OTLP Features"
        HTTPProtoImpl["opentelemetry-otlp/http-proto<br/>opentelemetry-otlp/reqwest-client<br/>opentelemetry-otlp/reqwest-rustls"]
        HTTPJSONImpl["opentelemetry-otlp/http-json<br/>opentelemetry-otlp/reqwest-client<br/>opentelemetry-otlp/reqwest-rustls"]
        GRPCImpl["opentelemetry-otlp/grpc-tonic<br/>opentelemetry-otlp/tls<br/>tonic dependency"]
    end
    
    subgraph "Exporter Creation"
        SpanExp["span_exporter()"]
        LogExp["log_exporter()"]
        MetricExp["metric_exporter()"]
    end
    
    subgraph "Export Destination"
        LogfireUS["Logfire US Region<br/>logfire-us.pydantic.dev"]
        LogfireEU["Logfire EU Region<br/>logfire-eu.pydantic.dev"]
        CustomEndpoint["Custom OTLP Endpoint<br/>(via base_url)"]
    end
    
    DefaultFeature --> HTTPProto
    HTTPProto --> HTTPProtoImpl
    HTTPJSON --> HTTPJSONImpl
    GRPC --> GRPCImpl
    
    HTTPProtoImpl --> SpanExp
    HTTPProtoImpl --> LogExp
    HTTPProtoImpl --> MetricExp
    
    HTTPJSONImpl --> SpanExp
    HTTPJSONImpl --> LogExp
    HTTPJSONImpl --> MetricExp
    
    GRPCImpl --> SpanExp
    GRPCImpl --> LogExp
    GRPCImpl --> MetricExp
    
    SpanExp --> LogfireUS
    SpanExp --> LogfireEU
    SpanExp --> CustomEndpoint
    
    LogExp --> LogfireUS
    LogExp --> LogfireEU
    LogExp --> CustomEndpoint
    
    MetricExp --> LogfireUS
    MetricExp --> LogfireEU
    MetricExp --> CustomEndpoint
```

**OTLP Export Protocol Selection**

This diagram shows how Cargo features control which OTLP protocol is compiled into the binary. The default uses HTTP with protobuf encoding for smaller binary size and simpler deployment.

Sources: [Cargo.toml:97-115](), [Cargo.toml:36-40]()

### Protocol Characteristics

| Protocol | Feature Flag | Binary Size | Use Case |
|----------|--------------|-------------|----------|
| HTTP/Protobuf | `export-http-protobuf` (default) | Smaller | Production deployments |
| HTTP/JSON | `export-http-json` | Smaller | Debugging, inspection |
| gRPC | `export-grpc` | Larger (includes tonic) | Bi-directional streaming |

The OTLP exporters are created conditionally based on `send_to_logfire` resolution ([src/logfire.rs:358-375]()):

```
if send_to_logfire:
    1. Resolve base URL from token region or explicit config
    2. Add Authorization header with bearer token
    3. Spawn background runtime thread
    4. Create BatchSpanProcessor with OTLP span exporter
    5. Create BatchLogProcessor with OTLP log exporter
    6. Create PeriodicReader with OTLP metric exporter (if metrics enabled)
```

Sources: [src/logfire.rs:358-394](), [src/logfire.rs:687-788]()

## Background Runtime Management

OTLP exporters require an async runtime for HTTP/gRPC communication. Logfire spawns a dedicated background thread with a tokio runtime to handle all export operations:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Builder as LogfireConfigBuilder
    participant Spawn as spawn_runtime_and_exporters()
    participant BG as Background Thread
    participant Runtime as tokio::runtime
    participant Exporters as OTLP Exporters
    
    Main->>Builder: finish()
    Builder->>Spawn: create exporters
    
    Spawn->>Runtime: Builder::new_current_thread()
    Spawn->>Runtime: .enable_all()
    Spawn->>Runtime: .on_thread_start(suppress guard)
    
    Spawn->>BG: std::thread::spawn(runtime)
    BG->>Runtime: enter telemetry suppressed scope
    
    Note over Runtime: Runtime active for export
    
    Spawn->>Runtime: handle.enter()
    Spawn->>Exporters: BatchSpanProcessor::builder()
    Spawn->>Exporters: BatchLogProcessor::builder()
    Spawn->>Exporters: PeriodicReader::builder()
    
    Runtime-->>Spawn: processors created
    Spawn-->>Builder: return processors + shutdown_tx
    
    Note over BG: Waits on shutdown_rx
    
    Main->>Builder: logfire.shutdown()
    Builder->>BG: send shutdown signal
    BG->>Runtime: exit
    BG-->>Main: thread completes
```

**Background Runtime Lifecycle**

This diagram shows the complete lifecycle of the background tokio runtime used for OTLP export. The runtime is created in a separate thread and remains active until `shutdown()` is called.

Sources: [src/logfire.rs:687-788](), [src/logfire.rs:704-738]()

### Runtime Configuration

The background runtime is configured with:

| Setting | Value | Rationale |
|---------|-------|-----------|
| Thread type | `new_current_thread()` | Single-threaded is sufficient for export |
| Thread name | `"logfire-export-runtime"` | Identifiable in debugging |
| Telemetry suppression | Enabled | Prevents export operations from generating their own telemetry |
| Shutdown signal | `oneshot::channel` | Clean shutdown coordination |

The telemetry suppression is critical to avoid infinite recursion where export operations generate new telemetry that needs to be exported ([src/logfire.rs:700-719]()).

Sources: [src/logfire.rs:700-738](), [src/logfire.rs:130-137]()

## ID Generation

Logfire uses a custom ID generator to create trace and span IDs that are compatible with the Logfire platform:

```mermaid
graph LR
    subgraph "Default ID Generator"
        ULID["UlidIdGenerator"]
        TraceID["128-bit Trace ID<br/>(ULID format)"]
        SpanID["64-bit Span ID<br/>(ULID format)"]
    end
    
    subgraph "Custom ID Generator"
        CustomGen["Custom IdGenerator<br/>(via AdvancedOptions)"]
        CustomTraceID["Custom Trace ID"]
        CustomSpanID["Custom Span ID"]
    end
    
    subgraph "Testing ID Generator"
        DeterministicGen["DeterministicIdGenerator"]
        PredictableID["Predictable IDs<br/>for snapshot testing"]
    end
    
    ULID --> TraceID
    ULID --> SpanID
    
    CustomGen --> CustomTraceID
    CustomGen --> CustomSpanID
    
    DeterministicGen --> PredictableID
```

**ID Generation Strategy**

This diagram shows the three ID generation strategies: default ULID-based IDs for production, custom generators for advanced use cases, and deterministic generators for testing.

Sources: [src/logfire.rs:317-322](), [src/ulid_id_generator.rs]()

The `UlidIdGenerator` is set by default ([src/logfire.rs:320-322]()):
```rust
tracer_provider_builder = tracer_provider_builder.with_id_generator(UlidIdGenerator::new());
```

Users can override this with a custom `IdGenerator` implementation via `AdvancedOptions::with_id_generator()` ([src/logfire.rs:317-319]()).

Sources: [src/logfire.rs:317-322](), [tests/test_basic_exports.rs:47-51]()

## Resource Management

Resources in OpenTelemetry represent metadata about the entity producing telemetry (service, host, environment, etc.). Logfire builds resources from multiple sources in priority order:

### Resource Assembly Priority

1. **Service-specific attributes** ([src/logfire.rs:325-343]())
   - `service.name` from `with_service_name()` or `LOGFIRE_SERVICE_NAME`
   - `service.version` from `with_service_version()` or `LOGFIRE_SERVICE_VERSION`
   - `deployment.environment.name` from `with_environment()` or `LOGFIRE_ENVIRONMENT`

2. **Custom resources** ([src/logfire.rs:347-354]())
   - Added via `AdvancedOptions::with_resources()`
   - Applied after service resources, allowing override

3. **Shared across providers** ([src/logfire.rs:347-354]())
   - Same resource attached to `SdkTracerProvider`, `SdkMeterProvider`, and `SdkLoggerProvider`
   - Ensures consistent metadata across all signal types

### Resource Structure in Exported Data

The resource appears in every exported span, log, and metric. From [tests/test_basic_exports.rs:1621-1683](), we can see the structure:

```
resource: [
    KeyValue { key: "deployment.environment.name", value: "test" },
    KeyValue { key: "service.name", value: "test-service" },
    KeyValue { key: "service.version", value: "1.2.3" },
    KeyValue { key: "telemetry.sdk.language", value: "rust" },
    KeyValue { key: "telemetry.sdk.name", value: "opentelemetry" },
    KeyValue { key: "telemetry.sdk.version", value: "0.0.0" },
]
```

The `telemetry.sdk.*` attributes are added automatically by the OpenTelemetry SDK.

Sources: [src/logfire.rs:325-354](), [tests/test_basic_exports.rs:1621-1683]()

## Global State Management

Logfire can optionally set global OpenTelemetry state for ecosystem compatibility. This is controlled by the `.local()` configuration option:

### Global State Operations

When `.local() == false` (default), Logfire sets:

| Global Component | Set Via | Purpose |
|------------------|---------|---------|
| Global Subscriber | `tracing::subscriber::set_global_default()` | Makes tracing events flow to logfire |
| Global Logger | `log::set_logger()` | Makes log records flow to logfire |
| Global Meter Provider | `opentelemetry::global::set_meter_provider()` | Makes metric instruments use logfire's meter |
| Text Map Propagator | `opentelemetry::global::set_text_map_propagator()` | Enables distributed tracing context propagation |

The propagator configuration ([src/logfire.rs:215-219]()) includes:
- `TraceContextPropagator`: W3C Trace Context standard (traceparent/tracestate headers)
- `BaggagePropagator`: W3C Baggage standard (baggage header)

### Local Mode

When `.local() == true`, Logfire skips global state configuration, allowing:
- Multiple Logfire instances in the same process
- Integration with existing tracing/logging setups
- Testing without side effects

The local mode is essential for testing and for applications that need fine-grained control over telemetry routing.

Sources: [src/logfire.rs:189-222](), [src/logfire.rs:649-662]()

## Instrumentation Scope

Every signal emitted by logfire has an associated instrumentation scope that identifies its origin:

```mermaid
graph TB
    subgraph "Logfire Instrumentation"
        TracerProvider["SdkTracerProvider"]
        MeterProvider["SdkMeterProvider"]
        LoggerProvider["SdkLoggerProvider"]
    end
    
    subgraph "Instrumentation Scopes"
        TracerScope["Tracer<br/>name: 'logfire'<br/>version: None"]
        MeterScope["Meter<br/>name: 'logfire'<br/>version: None"]
        LoggerScope["Logger<br/>name: 'logfire'<br/>version: None"]
    end
    
    subgraph "Signal Data"
        Spans["SpanData<br/>instrumentation_scope: logfire"]
        Logs["LogRecord<br/>instrumentation_scope: logfire"]
        Metrics["Metric<br/>instrumentation_scope: logfire"]
    end
    
    TracerProvider -->|"tracer('logfire')"| TracerScope
    MeterProvider -->|"meter('logfire')"| MeterScope
    LoggerProvider -->|"logger('logfire')"| LoggerScope
    
    TracerScope --> Spans
    MeterScope --> Metrics
    LoggerScope --> Logs
```

**Instrumentation Scope Assignment**

This diagram shows how all signals produced by logfire-rust are tagged with the same instrumentation scope name (`"logfire"`), making them easy to identify and filter in observability backends.

Sources: [src/logfire.rs:410](), [src/logfire.rs:445](), [tests/test_basic_exports.rs:200-205]()

From [src/logfire.rs:410](), the tracer is created as:
```rust
let tracer = tracer_provider.tracer("logfire");
```

This scope appears in every exported span ([tests/test_basic_exports.rs:200-205]()):
```
instrumentation_scope: InstrumentationScope {
    name: "logfire",
    version: None,
    schema_url: None,
    attributes: [],
}
```

Sources: [src/logfire.rs:410](), [src/logfire.rs:445](), [tests/test_basic_exports.rs:200-205]()

## Custom Component Integration

Logfire allows extending the OpenTelemetry pipeline with custom components:

### Custom Span Processors

```mermaid
graph LR
    subgraph "Configuration"
        ConfigBuilder["LogfireConfigBuilder"]
        AddProcessor["with_additional_span_processor()"]
    end
    
    subgraph "Custom Implementations"
        SimpleProcessor["SimpleSpanProcessor"]
        CustomProcessor["Custom SpanProcessor<br/>(implements trait)"]
        InMemoryExporter["InMemorySpanExporter<br/>(for testing)"]
    end
    
    subgraph "Provider Configuration"
        TracerBuilder["tracer_provider_builder<br/>.with_span_processor()"]
        TracerProvider["SdkTracerProvider"]
    end
    
    ConfigBuilder --> AddProcessor
    AddProcessor --> SimpleProcessor
    AddProcessor --> CustomProcessor
    AddProcessor --> InMemoryExporter
    
    SimpleProcessor --> TracerBuilder
    CustomProcessor --> TracerBuilder
    InMemoryExporter --> TracerBuilder
    
    TracerBuilder --> TracerProvider
```

**Custom Span Processor Integration**

This diagram shows how custom span processors are integrated into the provider configuration. Multiple processors can be attached, and they all receive span lifecycle events.

Sources: [src/logfire.rs:405-407](), [tests/test_basic_exports.rs:43-47]()

From [src/logfire.rs:405-407]():
```rust
for span_processor in config.additional_span_processors {
    tracer_provider_builder = tracer_provider_builder.with_span_processor(span_processor);
}
```

Example usage from [tests/test_basic_exports.rs:43-47]():
```rust
.with_additional_span_processor(SimpleSpanProcessor::new(DeterministicExporter::new(
    exporter.clone(),
    TEST_FILE,
    TEST_LINE,
)))
```

### Custom Log Processors

Similar to span processors, custom log processors can be added via `AdvancedOptions::with_log_processor()` ([src/logfire.rs:440-442]()).

### Custom Metric Readers

Metrics support custom readers via `MetricsOptions::with_additional_reader()` ([src/logfire.rs:413-415]()). This is used in testing to manually control metric collection:

```rust
let reader = ManualReader::builder().build();
.with_metrics(Some(MetricsOptions::default().with_additional_reader(reader.clone())))
```

Sources: [src/logfire.rs:405-407](), [src/logfire.rs:440-442](), [src/logfire.rs:413-415](), [tests/test_basic_exports.rs:1580-1593]()

## OpenTelemetry Compatibility

Logfire maintains full compatibility with the OpenTelemetry ecosystem:

### API Compatibility

| OpenTelemetry API | Logfire Usage | Notes |
|-------------------|---------------|-------|
| `opentelemetry::trace::Tracer` | Wrapped in `LogfireTracer` | Adds logfire-specific attributes |
| `opentelemetry::logs::Logger` | Direct usage | Via `LoggerProvider.logger()` |
| `opentelemetry::metrics::MeterProvider` | Direct usage | Accessible via `meter_provider()` |
| `opentelemetry::Context` | Used for span context propagation | Compatible with W3C Trace Context |

### SDK Compatibility

Logfire uses stable OpenTelemetry SDK features:

| Component | OpenTelemetry Version | Feature Flags |
|-----------|----------------------|---------------|
| Core SDK | 0.30 | `trace`, `logs` |
| Trace SDK | 0.30 | `experimental_trace_batch_span_processor_with_async_runtime` |
| Logs SDK | 0.30 | `experimental_logs_batch_log_processor_with_async_runtime` |
| Metrics SDK | 0.30 | `experimental_metrics_custom_reader`, `experimental_metrics_periodicreader_with_async_runtime` |
| OTLP | 0.30 | `trace`, `metrics`, `logs` |

Note that several experimental features are required due to async runtime support being experimental in OpenTelemetry SDK 0.30.

### Ecosystem Interoperability

Because Logfire uses standard OpenTelemetry components:

1. **Exporters are interchangeable**: Data can be sent to any OTLP-compatible backend (Jaeger, Zipkin, custom collectors)
2. **Context propagation works**: Distributed traces work with any OpenTelemetry-instrumented service
3. **Custom instrumentation integrates**: Libraries using OpenTelemetry APIs work without modification
4. **Testing tools work**: In-memory exporters, span matchers, and other testing utilities are compatible

Sources: [Cargo.toml:22-40](), [src/logfire.rs:14-32](), [CHANGELOG.md:57]()

## Metrics Views and Aggregation

Logfire configures a custom view function for histogram aggregation to support exponential histograms:

```mermaid
graph TB
    subgraph "Metric Registration"
        InstrumentDef["Instrument Definition<br/>u64_histogram(), f64_histogram(), etc"]
        InstrumentKind["InstrumentKind::Histogram"]
    end
    
    subgraph "View Function"
        CheckKind["if i.kind() == Histogram"]
        LookupScale["EXPONENTIAL_HISTOGRAMS.read()"]
        GetScale["histograms.get(i.name())"]
    end
    
    subgraph "Aggregation Configuration"
        DefaultAgg["Default Aggregation<br/>(explicit bucket histogram)"]
        ExponentialAgg["Aggregation::Base2ExponentialHistogram<br/>max_size: 160<br/>max_scale: user-defined<br/>record_min_max: true"]
    end
    
    subgraph "Meter Provider"
        MeterBuilder["meter_provider_builder<br/>.with_view()"]
        MeterProvider["SdkMeterProvider"]
    end
    
    InstrumentDef --> InstrumentKind
    InstrumentKind --> CheckKind
    CheckKind --> LookupScale
    LookupScale --> GetScale
    
    GetScale -->|"Some(scale)"| ExponentialAgg
    GetScale -->|None| DefaultAgg
    CheckKind -->|"not histogram"| DefaultAgg
    
    ExponentialAgg --> MeterBuilder
    DefaultAgg --> MeterBuilder
    MeterBuilder --> MeterProvider
```

**Histogram Aggregation Strategy**

This diagram shows how Logfire selectively applies exponential histogram aggregation based on instrument registration. Histograms registered via `u64_exponential_histogram()` or `f64_exponential_histogram()` receive exponential bucketing.

Sources: [src/logfire.rs:418-437](), [src/metrics.rs]()

The view function ([src/logfire.rs:418-437]()) checks:
1. Is the instrument a histogram?
2. Is it registered in the `EXPONENTIAL_HISTOGRAMS` global registry?
3. If yes, return an exponential histogram aggregation with the registered scale

This allows fine-grained control over which histograms use exponential vs. explicit bucket aggregation, optimizing for the expected distribution of values.

Sources: [src/logfire.rs:418-437](), [tests/test_basic_exports.rs:1150-1193]()

## Shutdown and Resource Cleanup

Logfire ensures proper cleanup of OpenTelemetry resources through coordinated shutdown:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Guard as ShutdownGuard
    participant Logfire as Logfire Instance
    participant Tracer as SdkTracerProvider
    participant Meter as SdkMeterProvider
    participant Logger as SdkLoggerProvider
    participant Runtime as Background Runtime
    
    User->>Guard: Drop guard or shutdown()
    Guard->>Logfire: shutdown()
    
    Note over Logfire: Enter telemetry suppressed scope
    
    Logfire->>Tracer: shutdown()
    Tracer-->>Tracer: Flush pending spans
    Tracer-->>Tracer: Close exporters
    Tracer-->>Logfire: Ok
    
    Logfire->>Meter: shutdown()
    Meter-->>Meter: Flush metrics
    Meter-->>Meter: Close readers
    Meter-->>Logfire: Ok
    
    Logfire->>Logger: shutdown()
    Logger-->>Logger: Flush pending logs
    Logger-->>Logger: Close exporters
    Logger-->>Logfire: Ok
    
    Logfire->>Runtime: Send shutdown signal
    Runtime-->>Runtime: Exit tokio runtime
    Runtime-->>Logfire: Thread terminates
    
    Logfire-->>Guard: Ok
    Guard-->>User: Ok
```

**Shutdown Sequence**

This diagram shows the coordinated shutdown of all OpenTelemetry components. The shutdown is synchronous and blocks until all data is flushed and all resources are released.

Sources: [src/logfire.rs:122-138](), [src/logfire.rs:524-533]()

The shutdown process ([src/logfire.rs:122-138]()):
1. Enters a telemetry-suppressed context to avoid generating logs during shutdown
2. Shuts down each provider sequentially (order matters for correctness)
3. Sends a shutdown signal to the background runtime thread
4. Waits for all resources to be released

The `ShutdownGuard` RAII wrapper ([src/logfire.rs:507-543]()) ensures shutdown is called even if the user forgets, preventing data loss on application exit.

Sources: [src/logfire.rs:122-138](), [src/logfire.rs:507-543](), [src/logfire.rs:536-543]()