<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 4 API Reference · fetched 2026-11-25 -->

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

