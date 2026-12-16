<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/faq.md](docs/faq.md)
- [docs/first-trace.md](docs/first-trace.md)
- [docs/images/concepts/spans.png](docs/images/concepts/spans.png)
- [docs/images/concepts/trace.png](docs/images/concepts/trace.png)
- [docs/index.md](docs/index.md)
- [docs/why.md](docs/why.md)
- [logfire-api/logfire_api/_internal/config.pyi](logfire-api/logfire_api/_internal/config.pyi)
- [logfire-api/logfire_api/_internal/config_params.pyi](logfire-api/logfire_api/_internal/config_params.pyi)
- [logfire-api/logfire_api/_internal/constants.pyi](logfire-api/logfire_api/_internal/constants.pyi)
- [logfire-api/logfire_api/_internal/integrations/httpx.pyi](logfire-api/logfire_api/_internal/integrations/httpx.pyi)
- [logfire-api/logfire_api/_internal/main.pyi](logfire-api/logfire_api/_internal/main.pyi)
- [logfire-api/logfire_api/_internal/metrics.pyi](logfire-api/logfire_api/_internal/metrics.pyi)
- [logfire-api/logfire_api/_internal/tracer.pyi](logfire-api/logfire_api/_internal/tracer.pyi)
- [logfire-api/pyproject.toml](logfire-api/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/build_offline_skill_prompt.py](scripts/build_offline_skill_prompt.py)
- [tests/test_agent_setup_prompt.py](tests/test_agent_setup_prompt.py)
- [tests/test_build_offline_skill_prompt.py](tests/test_build_offline_skill_prompt.py)
- [uv.lock](uv.lock)

</details>



Logfire is a Python observability platform built as an opinionated wrapper around OpenTelemetry. It provides structured logging, distributed tracing, and metrics collection with a focus on developer experience and ease of use.

**Purpose**: Logfire is Pydantic's end-to-end AI engineering platform, designed to provide comprehensive visibility into AI applications, services, and infrastructure. It helps users understand the full context of their AI agents, including LLM calls, requests, and queries, and how they interact with databases and servers [docs/index.md:8]().

**Relationship to OpenTelemetry**: Logfire is not a replacement for OpenTelemetry but rather a distribution that simplifies its usage while maintaining full compatibility with the OpenTelemetry ecosystem. All telemetry data follows OpenTelemetry standards (OTLP protocol, semantic conventions, W3C Trace Context) and can be exported to any OTLP-compatible backend, not just the Logfire platform at `logfire.pydantic.dev`. For details, see [OpenTelemetry Integration](#11).

For detailed information about specific subsystems:
- For configuration details, see [Configuration System](#4)
- For instrumentation strategies, see [Framework and Library Integrations](#5) and [Auto-Tracing](#6)
- For data processing, see [Data Processing Pipeline](#8)
- For OpenTelemetry integration details, see [OpenTelemetry Integration](#11)

**Sources**: [pyproject.toml:1-5](), [docs/index.md:8](), [docs/faq.md:12-22]()

---

## Layered Architecture

Logfire implements a layered architecture that separates concerns and enables flexible configuration. This architecture ensures that telemetry data is collected, processed, and exported efficiently and reliably. For details, see [Architecture Overview](#1.1).

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
        API["logfire-api Package<br/>Lightweight Shim"]
    end
    
    subgraph "SDK Core"
        SDK["logfire-sdk Package<br/>Full Implementation"]
        MainClass["Logfire Class<br/>DEFAULT_LOGFIRE_INSTANCE"]
        Config["LogfireConfig<br/>Configuration Manager"]
    end
    
    subgraph "Instrumentation Layer"
        AutoTrace["install_auto_tracing()<br/>AST Rewriting"]
        Integrations["instrument_*() Functions<br/>50+ Framework Integrations"]
        PydanticPlugin["LogfirePydanticPlugin<br/>Validation Hooks"]
    end
    
    subgraph "OpenTelemetry Providers"
        TracerProvider["ProxyTracerProvider"]
        MeterProvider["ProxyMeterProvider"]
        LoggerProvider["ProxyLoggerProvider"]
    end
    
    subgraph "Processing Pipeline"
        Processors["Span/Log Processors<br/>PendingSpanProcessor<br/>MainSpanProcessorWrapper<br/>TailSamplingProcessor<br/>DynamicBatchSpanProcessor"]
    end
    
    subgraph "Export Layer"
        ConsoleExporter["Console Exporters<br/>IndentedConsoleSpanExporter<br/>ConsoleLogExporter"]
        OTLPExporter["OTLP Exporters<br/>BodySizeCheckingOTLPSpanExporter<br/>OTLPExporterHttpSession"]
    end
    
    subgraph "Backend"
        LogfireBackend["Logfire Platform<br/>logfire.pydantic.dev"]
        SelfHosted["OTLP-Compatible Backends<br/>Jaeger, Grafana, etc."]
    end
    
    UserCode --> API
    API -.->|"if installed"| SDK
    API -.->|"if not installed"| NoOp["No-op Mocks"]
    
    SDK --> MainClass
    MainClass --> Config
    
    UserCode --> AutoTrace
    UserCode --> Integrations
    UserCode --> PydanticPlugin
    
    AutoTrace --> TracerProvider
    Integrations --> TracerProvider
    PydanticPlugin --> TracerProvider
    
    MainClass --> TracerProvider
    MainClass --> MeterProvider
    MainClass --> LoggerProvider
    
    TracerProvider --> Processors
    LoggerProvider --> Processors
    
    Processors --> ConsoleExporter
    Processors --> OTLPExporter
    
    ConsoleExporter --> Terminal["Terminal/stdout"]
    OTLPExporter --> LogfireBackend
    OTLPExporter --> SelfHosted
```

### Layer Descriptions

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application Layer** | User-facing API surface | `logfire-api` (shim), `logfire-sdk` (full SDK) |
| **SDK Core** | Configuration and lifecycle management | `Logfire` class, `LogfireConfig`, `configure()` |
| **Instrumentation Layer** | Automatic and manual instrumentation | `install_auto_tracing()`, `instrument_*()` functions, Pydantic plugin |
| **OpenTelemetry Providers** | Tracer/Meter/Logger creation | `ProxyTracerProvider`, `ProxyMeterProvider`, `ProxyLoggerProvider` |
| **Processing Pipeline** | Span/log enhancement and batching | `PendingSpanProcessor`, `MainSpanProcessorWrapper`, `TailSamplingProcessor` |
| **Export Layer** | Telemetry serialization and transmission | Console exporters, OTLP exporters with retry logic |
| **Backend** | Telemetry storage and visualization | Logfire platform or self-hosted OTLP backends |

**Sources**: [pyproject.toml:5](), [CHANGELOG.md:5](), [logfire-api/logfire_api/_internal/main.pyi:71-73](), [logfire-api/logfire_api/_internal/config.pyi:21-22](), [logfire-api/logfire_api/_internal/tracer.pyi:26-38](), [logfire-api/logfire_api/_internal/metrics.pyi:13-25](), [logfire-api/logfire_api/_internal/logs.pyi:13-25](), [logfire-api/logfire_api/_internal/exporters/console.pyi:9-12](), [logfire-api/logfire_api/_internal/exporters/otlp.pyi:10-12](), [logfire-api/logfire_api/_internal/tracer.pyi:95-105](), [logfire-api/logfire_api/_internal/exporters/processor_wrapper.pyi:10-11](), [logfire-api/logfire_api/_internal/exporters/dynamic_batch.pyi:10-11](), [logfire-api/logfire_api/_internal/config.pyi:37]()

---

## Package Structure: logfire vs logfire-api

Logfire uses a **shim pattern** to enable optional observability without forcing dependencies. Two separate packages are distributed: `logfire-sdk` (the actual SDK source) and `logfire-api` (a lightweight shim). The `logfire` package acts as a meta-package that installs both [pyproject.toml:5](), [CHANGELOG.md:5](). For details, see [logfire vs logfire-api Packages](#1.3).

```mermaid
graph TB
    subgraph "PyPI Distribution"
        LogfireMetaPkg["logfire<br/>Meta-package<br/>Installs logfire-sdk and logfire-cli"]
        LogfireSDKPkg["logfire-sdk<br/>Full SDK Implementation<br/>~10MB with dependencies<br/>Requires: opentelemetry-sdk,<br/>rich, protobuf, etc."]
        LogfireAPIPkg["logfire-api<br/>Shim Package<br/>~100KB<br/>No dependencies"]
    end
    
    subgraph "Runtime Behavior - Full SDK Installed"
        Import1["import logfire_api"]
        Check1{"logfire-sdk<br/>installed?"}
        Replace1["sys.modules['logfire_api']<br/>= logfire_sdk"]
        RealImpl["All calls route to<br/>real logfire-sdk implementation"]
    end
    
    subgraph "Runtime Behavior - SDK Not Installed"
        Import2["import logfire_api"]
        Check2{"logfire-sdk<br/>installed?"}
        Mocks["Mock implementations:<br/>Logfire → MagicMock<br/>LogfireSpan → EmptyContextManager<br/>instrument_* → nullcontext"]
        NoOp["Graceful no-ops<br/>Zero runtime overhead"]
    end
    
    LogfireMetaPkg --> LogfireSDKPkg
    LogfireSDKPkg --> Import1
    LogfireAPIPkg --> Import2
    
    Import1 --> Check1
    Check1 -->|"Yes"| Replace1
    Replace1 --> RealImpl
    
    Import2 --> Check2
    Check2 -->|"No"| Mocks
    Mocks --> NoOp
```

### When to Use Each Package

| Use Case | Install | Behavior |
|----------|---------|----------|
| **Application with observability** | `pip install logfire` | Full instrumentation and telemetry export |
| **Application with optional observability** | `pip install logfire-api`, optionally `logfire-sdk` | No-ops if SDK not installed, active if installed |
| **Library development** | Depend on `logfire-api` only | Library can instrument itself; users opt-in by installing `logfire` |

### Implementation Details

The shim pattern works through module replacement at import time:

1.  **With SDK**: `logfire-api` attempts to import `logfire-sdk` and, if successful, replaces `sys.modules['logfire_api']` with the full `logfire-sdk` module.
2.  **Without SDK**: `logfire-api` provides mock implementations that return `MagicMock`, empty context managers, or no-op functions [logfire-api/logfire_api/_internal/main.pyi:71-73]().

This ensures:
-   **Type safety**: Both packages maintain identical `.pyi` stub files.
-   **Zero overhead**: No-op implementations have minimal runtime cost.
-   **Transparent delegation**: When SDK is present, there's no performance penalty.

**Sources**: [pyproject.toml:5](), [CHANGELOG.md:5](), [logfire-api/pyproject.toml:6-8](), [logfire-api/logfire_api/_internal/main.pyi:71-73]()

---

## Core Components

### The Logfire Class and Default Instance

The primary user interface is the `Logfire` class [logfire-api/logfire_api/_internal/main.pyi:71-73](), with a default global instance exposed at module level. This instance is configured via `logfire.configure()` [logfire-api/logfire_api/_internal/main.pyi:84](). For details, see [Core API](#3).

```mermaid
graph LR
    UserCode["User Code"]
    DefaultInstance["DEFAULT_LOGFIRE_INSTANCE<br/>Logfire()"]
    ModuleLevel["Module-level Functions<br/>logfire.info()<br/>logfire.span()<br/>logfire.instrument()"]
    Config["LogfireConfig"]
    Providers["OpenTelemetry Providers<br/>ProxyTracerProvider<br/>ProxyMeterProvider<br/>ProxyLoggerProvider"]
    
    UserCode --> ModuleLevel
    ModuleLevel --> DefaultInstance
    DefaultInstance --> Config
    Config --> Providers
```

**Key design**: All module-level functions (`logfire.info()`, `logfire.span()`, etc.) delegate to `DEFAULT_LOGFIRE_INSTANCE`, allowing a consistent API while supporting multiple independent instances via `configure(local=True)`.

**Sources**: [logfire-api/logfire_api/_internal/main.pyi:71-73](), [logfire-api/logfire_api/_internal/main.pyi:84](), [logfire-api/logfire_api/_internal/tracer.pyi:26-40](), [logfire-api/logfire_api/_internal/metrics.pyi:13-25](), [logfire-api/logfire_api/_internal/logs.pyi:13-25]()

### Configuration System

Configuration follows a priority hierarchy managed by `ParamManager` [logfire-api/logfire_api/_internal/config.pyi:7](). The `LogfireConfig` class [logfire-api/logfire_api/_internal/config.pyi:20](), [logfire-api/logfire_api/_internal/config.pyi:192-245]() manages the overall configuration. For details, see [Configuration System](#4).

| Priority | Source | Example |
|----------|--------|---------|
| 1 (Highest) | Runtime arguments to `configure()` | `logfire.configure(token='...')` |
| 2 | Environment variables | `LOGFIRE_TOKEN`, `LOGFIRE_SEND_TO_LOGFIRE` |
| 3 | `pyproject.toml` | `[tool.logfire]` section |
| 4 (Lowest) | Defaults | Computed from system state |

The `LogfireConfig` class [logfire-api/logfire_api/_internal/config.pyi:192-245]() manages:
-   Authentication credentials (`LogfireCredentials`)
-   Export destinations (console, OTLP)
-   Processing options (scrubbing, sampling, metrics)
-   Provider initialization and lifecycle

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:7](), [logfire-api/logfire_api/_internal/config.pyi:20](), [logfire-api/logfire_api/_internal/config.pyi:192-245]()

### Instrumentation Strategies

Logfire provides multiple instrumentation approaches, including manual, automatic, and framework-specific integrations. For details, see [Framework and Library Integrations](#5) and [Auto-Tracing](#6).

```mermaid
graph TB
    UserCode["Application Code"]
    
    subgraph "Manual Instrumentation"
        Decorator["@logfire.instrument<br/>Function decorator"]
        Context["with logfire.span():<br/>Context manager"]
        Logging["logfire.info()<br/>Log methods"]
    end
    
    subgraph "Automatic Instrumentation"
        AutoTrace["install_auto_tracing()<br/>AST rewriting of modules"]
        PydanticPlugin["Pydantic Plugin<br/>Validation hooks"]
    end
    
    subgraph "Framework Integrations"
        WebFrameworks["instrument_fastapi()<br/>instrument_django()<br/>instrument_flask()"]
        Databases["instrument_sqlalchemy()<br/>instrument_asyncpg()<br/>instrument_psycopg()"]
        HTTPClients["instrument_httpx()<br/>instrument_requests()"]
        LLMs["instrument_openai()<br/>instrument_anthropic()<br/>instrument_pydantic_ai()"]
    end
    
    UserCode --> Decorator
    UserCode --> Context
    UserCode --> Logging
    UserCode --> AutoTrace
    UserCode --> PydanticPlugin
    UserCode --> WebFrameworks
    UserCode --> Databases
    UserCode --> HTTPClients
    UserCode --> LLMs
    
    Decorator --> Tracers["OpenTelemetry Providers<br/>ProxyTracerProvider<br/>ProxyMeterProvider<br/>ProxyLoggerProvider"]
    Context --> Tracers
    Logging --> Tracers
    AutoTrace --> Tracers
    PydanticPlugin --> Tracers
    WebFrameworks --> Tracers
    Databases --> Tracers
    HTTPClients --> Tracers
    LLMs --> Tracers
```

All instrumentation strategies converge on OpenTelemetry providers, ensuring consistent telemetry format regardless of how spans are created.

**Sources**: [logfire-api/logfire_api/_internal/main.pyi:19](), [logfire-api/logfire_api/_internal/main.pyi:25](), [logfire-api/logfire_api/_internal/main.pyi:78](), [logfire-api/logfire_api/_internal/main.pyi:98](), [logfire-api/logfire_api/_internal/main.pyi:110](), [logfire-api/logfire_api/_internal/main.pyi:26-31](), [logfire-api/logfire_api/_internal/integrations/httpx.pyi:22-26]()

### Proxy Provider Pattern

Logfire uses proxy providers (`ProxyTracerProvider`, `ProxyMeterProvider`, `ProxyLoggerProvider`) to enable runtime reconfiguration. This pattern allows instrumentation to occur before `logfire.configure()` is called, with spans becoming no-ops until configuration is complete. For details, see [OpenTelemetry Integration](#11).

```mermaid
graph LR
    UserInstrumentation["User Instrumentation<br/>@logfire.instrument<br/>with logfire.span()"]
    ProxyProvider["ProxyTracerProvider<br/>provider: TracerProvider<br/>set_provider()"]
    NoOpProvider["NoOpTracerProvider<br/>Initial state"]
    SDKProvider["SDKTracerProvider<br/>After configure()"]
    
    UserInstrumentation --> ProxyProvider
    ProxyProvider -.->|"Before configure()"| NoOpProvider
    ProxyProvider -.->|"After configure()"| SDKProvider
    
    ConfigureCall["logfire.configure()"]
    ConfigureCall --> ProxyProvider
```

**Sources**: [logfire-api/logfire_api/_internal/tracer.pyi:26-40](), [logfire-api/logfire_api/_internal/metrics.pyi:13-25](), [logfire-api/logfire_api/_internal/logs.pyi:13-25](), [logfire-api/logfire_api/_internal/main.pyi:84]()

---

## Data Flow Pipeline

Telemetry data flows through multiple processing stages before export. For details, see [Data Processing Pipeline](#8) and [Span and Log Processing](#9).

```mermaid
graph LR
    subgraph "Creation"
        UserCode["logfire.info()<br/>@logfire.instrument<br/>with logfire.span()"]
        Format["logfire_format_with_magic()<br/>F-string inspection<br/>Variable extraction"]
        Serialize["to_json_value()<br/>JSON serialization<br/>create_json_schema()"]
    end
    
    subgraph "Span/Log Creation"
        WrapSpan["_LogfireWrappedSpan<br/>Wraps OTEL Span<br/>ReadableSpan"]
        LogRecord["LogRecord<br/>OTEL Log Entry"]
    end
    
    subgraph "Processing"
        Pending["PendingSpanProcessor<br/>Immediate visibility"]
        Suppress["CheckSuppressInstrumentation<br/>Avoid infinite loops"]
        Main["MainSpanProcessorWrapper<br/>Scrubbing, tweaking,<br/>framework-specific logic"]
        Sampling["TailSamplingProcessor<br/>Sampling decisions"]
        Batch["DynamicBatchSpanProcessor<br/>Adaptive batching"]
    end
    
    subgraph "Export"
        Console["ConsoleSpanExporter<br/>IndentedConsoleSpanExporter"]
        Retry["RetryFewerSpansExporter<br/>Split large batches"]
        BodyCheck["BodySizeCheckingExporter<br/>Validate payload size"]
        OTLP["OTLPExporterHttpSession<br/>HTTP + disk retry"]
    end
    
    UserCode --> Format
    Format --> Serialize
    Serialize --> WrapSpan
    Serialize --> LogRecord
    
    WrapSpan --> Pending
    LogRecord --> Suppress
    
    Pending --> Suppress
    Suppress --> Main
    Main --> Sampling
    Sampling --> Batch
    
    Batch --> Console
    Batch --> Retry
    Retry --> BodyCheck
    BodyCheck --> OTLP
    
    Console --> Terminal["Terminal"]
    OTLP --> Backend["Backend"]
```

### Processing Stages

| Stage | Component | Purpose |
|-------|-----------|---------|
| **Creation** | `logfire_format_with_magic()` | Extract f-string variables, serialize Python objects to JSON |
| **Wrapping** | `_LogfireWrappedSpan` | Wrap OTEL spans with Logfire-specific enhancements [logfire-api/logfire_api/_internal/tracer.pyi:46-54]() |
| **Pending** | `PendingSpanProcessor` | Export "pending" spans immediately for real-time visibility [logfire-api/logfire_api/_internal/tracer.pyi:95-105]() |
| **Suppression** | `CheckSuppressInstrumentationProcessorWrapper` | Prevent infinite loops in instrumentation [logfire-api/logfire_api/_internal/config.pyi:13]() |
| **Enhancement** | `MainSpanProcessorWrapper` | Apply scrubbing, add framework-specific attributes [logfire-api/logfire_api/_internal/config.pyi:13]() |
| **Sampling** | `TailSamplingProcessor` | Make trace-level sampling decisions [logfire-api/logfire_api/_internal/config.pyi:37]() |
| **Batching** | `DynamicBatchSpanProcessor` | Adaptively batch spans for efficient export [logfire-api/logfire_api/_internal/config.pyi:11]() |
| **Retry** | `RetryFewerSpansSpanExporter` | Handle body size errors by splitting batches [logfire-api/logfire_api/_internal/config.pyi:12]() |
| **Export** | `OTLPExporterHttpSession` | Send via HTTP with disk-based retry on failure [logfire-api/logfire_api/_internal/config.pyi:12]() |

**Sources**: [logfire-api/logfire_api/_internal/main.pyi:23](), [logfire-api/logfire_api/_internal/main.pyi:34](), [logfire-api/logfire_api/_internal/tracer.pyi:46-54](), [logfire-api/logfire_api/_internal/tracer.pyi:95-105](), [logfire-api/logfire_api/_internal/config.pyi:11-13](), [logfire-api/logfire_api/_internal/config.pyi:37]()

---

## Key Design Principles

### 1. OpenTelemetry Standards Compliance

All telemetry follows OpenTelemetry standards:
-   **OTLP Protocol**: Logfire leverages `opentelemetry-sdk` and `opentelemetry-exporter-otlp-proto-http` for exporting data [pyproject.toml:42-56]().
-   **Semantic Conventions**: HTTP, database, and RPC spans use standard attribute names, including Gen AI conventions [logfire-api/logfire_api/_internal/main.pyi:28]().
-   **W3C Trace Context**: Distributed tracing via standard `traceparent` headers.

### 2. Developer Experience Focus

-   **F-string Magic**: Automatic variable inspection in f-strings (Python 3.11+) via `logfire_format_with_magic()` [logfire-api/logfire_api/_internal/main.pyi:23]().
-   **Rich Console Output**: Human-readable terminal display with color and indentation [logfire-api/logfire_api/_internal/config.pyi:58-67]().
-   **Minimal Configuration**: Works with zero configuration for local development.

### 3. Production-Ready Resilience

-   **Retry Logic**: Disk-based persistence and exponential backoff for network failures using `RetryFewerSpansSpanExporter` [logfire-api/logfire_api/_internal/config.pyi:12]().
-   **Scrubbing**: Automatic redaction of sensitive data (passwords, tokens, etc.) via `Scrubber` [logfire-api/logfire_api/_internal/config.pyi:23]().
-   **Sampling**: Configurable head and tail sampling to control data volume using `TailSamplingProcessor` [logfire-api/logfire_api/_internal/config.pyi:37]() and `SamplingOptions` [logfire-api/logfire_api/_internal/config.pyi:36]().
-   **Error Handling**: Internal errors never crash user code, handled by `handle_internal_errors` [logfire-api/logfire_api/_internal/main.pyi:38]().

### 4. Extensibility

-   **Custom Exporters**: Add span/log processors via `LogfireConfig`'s `span_processors` and `log_record_processors` [logfire-api/logfire_api/_internal/config.pyi:75]().
-   **Custom Metrics**: Additional metric readers via `MetricsOptions` [logfire-api/logfire_api/_internal/config.pyi:99-101]().
-   **Pluggable Backends**: Export to any OTLP-compatible backend.

**Sources**: [pyproject.toml:42-56](), [logfire-api/logfire_api/_internal/main.pyi:23](), [logfire-api/logfire_api/_internal/main.pyi:28](), [logfire-api/logfire_api/_internal/main.pyi:38](), [logfire-api/logfire_api/_internal/config.pyi:12](), [logfire-api/logfire_api/_internal/config.pyi:23](), [logfire-api/logfire_api/_internal/config.pyi:36](), [logfire-api/logfire_api/_internal/config.pyi:37](), [logfire-api/logfire_api/_internal/config.pyi:58-67](), [logfire-api/logfire_api/_internal/config.pyi:75](), [logfire-api/logfire_api/_internal/config.pyi:99-101]()

---

