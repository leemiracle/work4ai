<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-rust · page 2 Getting Started · fetched 2026-11-25 -->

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

