<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 3 Core API · fetched 2026-11-25 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [logfire-api/logfire_api/_internal/config.pyi](logfire-api/logfire_api/_internal/config.pyi)
- [logfire-api/logfire_api/_internal/config_params.pyi](logfire-api/logfire_api/_internal/config_params.pyi)
- [logfire-api/logfire_api/_internal/constants.pyi](logfire-api/logfire_api/_internal/constants.pyi)
- [logfire-api/logfire_api/_internal/integrations/httpx.pyi](logfire-api/logfire_api/_internal/integrations/httpx.pyi)
- [logfire-api/logfire_api/_internal/main.pyi](logfire-api/logfire_api/_internal/main.pyi)
- [logfire-api/logfire_api/_internal/metrics.pyi](logfire-api/logfire_api/_internal/metrics.pyi)
- [logfire-api/logfire_api/_internal/tracer.pyi](logfire-api/logfire_api/_internal/tracer.pyi)
- [logfire-api/pyproject.toml](logfire-api/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_configure.py](tests/test_configure.py)
- [tests/test_console_exporter.py](tests/test_console_exporter.py)
- [tests/test_json_args.py](tests/test_json_args.py)
- [tests/test_logfire.py](tests/test_logfire.py)
- [tests/test_pydantic_plugin.py](tests/test_pydantic_plugin.py)
- [uv.lock](uv.lock)

</details>



This document covers the main `Logfire` class and its core methods for logging, tracing, and instrumentation. The Core API provides the primary interface that developers use to emit telemetry data from their applications.

For information about configuration options, see [Configuration System](#4). For automatic instrumentation of third-party libraries, see [Auto-Tracing](#6). For metrics functionality, see [Metrics API](#3.4).

## The Logfire Class Architecture

The core of Logfire's API is built around the `Logfire` class, which provides methods for logging, span creation, and instrumentation. The system uses a default instance pattern where module-level functions delegate to a shared instance.

```mermaid
classDiagram
    class Logfire {
        +trace(msg_template, **attributes)
        +debug(msg_template, **attributes)
        +info(msg_template, **attributes)
        +notice(msg_template, **attributes)
        +warning(msg_template, **attributes)
        +error(msg_template, **attributes)
        +fatal(msg_template, **attributes)
        +exception(msg_template, **attributes)
        +span(msg_template, **attributes) LogfireSpan
        +instrument(msg_template) decorator
        +log(level, msg_template, attributes)
        +with_tags(*tags) Logfire
        +with_settings(**kwargs) Logfire
        +force_flush(timeout_millis) bool
        -_span(msg_template, attributes) LogfireSpan
        -_fast_span(name, attributes) FastLogfireSpan
        -_logs_tracer Tracer
        -_spans_tracer Tracer
    }
    
    class LogfireSpan {
        +set_attribute(key, value)
        +__enter__()
        +__exit__(exc_type, exc_val, exc_tb)
        +message_template str
        +tags tuple
        +message str
    }
    
    class DEFAULT_LOGFIRE_INSTANCE["DEFAULT_LOGFIRE_INSTANCE: Logfire"] {
    }
    
    Logfire --> LogfireSpan : creates
    DEFAULT_LOGFIRE_INSTANCE --|> Logfire : instance of
```

**Default Instance Pattern**

The module exposes all logging and instrumentation functions through a default instance, allowing users to call `logfire.info()` instead of creating their own instance.

```mermaid
graph TB
    subgraph "Module Level Functions"
        trace["trace()"]
        debug["debug()"]
        info["info()"]
        warning["warning()"]
        error["error()"]
        span["span()"]
        instrument["instrument()"]
    end
    
    subgraph "Default Instance"
        DEFAULT["DEFAULT_LOGFIRE_INSTANCE"]
    end
    
    subgraph "Logfire Class Methods"
        trace_method["Logfire.trace()"]
        debug_method["Logfire.debug()"]
        info_method["Logfire.info()"]
        warning_method["Logfire.warning()"]
        error_method["Logfire.error()"]
        span_method["Logfire.span()"]
        instrument_method["Logfire.instrument()"]
    end
    
    trace --> DEFAULT
    debug --> DEFAULT
    info --> DEFAULT
    warning --> DEFAULT
    error --> DEFAULT
    span --> DEFAULT
    instrument --> DEFAULT
    
    DEFAULT --> trace_method
    DEFAULT --> debug_method
    DEFAULT --> info_method
    DEFAULT --> warning_method
    DEFAULT --> error_method
    DEFAULT --> span_method
    DEFAULT --> instrument_method
```

Sources: [logfire-api/logfire_api/_internal/main.pyi:71-72](), [logfire-api/logfire_api/_internal/main.pyi:78-113]()

## Logging Methods

The `Logfire` class provides logging methods for different severity levels. All logging methods ultimately delegate to the core `log()` method, which handles message formatting, attribute processing, and OpenTelemetry span creation. For details, see [Logging Methods](#3.1).

| Method | Level | Description |
|--------|-------|-------------|
| `trace()` | trace | Lowest level, detailed diagnostic information |
| `debug()` | debug | Debugging information |
| `info()` | info | General informational messages |
| `notice()` | notice | Important but normal events |
| `warning()` | warn | Warning conditions |
| `error()` | error | Error conditions |
| `fatal()` | fatal | Critical errors |
| `exception()` | error | Error with automatic exception capture |

**Message Flow Architecture**

```mermaid
flowchart TD
    user_call["User calls logfire.info()"]
    level_method["Logfire.info()"]
    core_log["Logfire.log()"]
    message_format["logfire_format_with_magic()"]
    span_creation["_logs_tracer.start_span()"]
    otlp_export["OTLP Export"]
    
    user_call --> level_method
    level_method --> core_log
    core_log --> message_format
    core_log --> span_creation
    span_creation --> otlp_export
    
    subgraph "Message Processing"
        message_format --> stack_info["get_user_stack_info()"]
        message_format --> scrubbing["Data Scrubbing"]
        message_format --> json_schema["JSON Schema Generation"]
    end
```

**Core Log Method Implementation**

The `log()` method performs several key operations:

1.  **Level Filtering**: Checks if the log level meets the minimum threshold [tests/test_logfire.py:97-99]()
2.  **Stack Inspection**: Captures caller information for debugging
3.  **Message Formatting**: Processes f-string templates and arguments [logfire-api/logfire_api/_internal/main.pyi:23]()
4.  **Attribute Processing**: Handles JSON schema generation and data scrubbing [logfire-api/logfire_api/_internal/json_schema.pyi:22]()
5.  **Span Creation**: Creates an OpenTelemetry span with the processed data

Sources: [logfire-api/logfire_api/_internal/main.pyi:78-113](), [tests/test_logfire.py:97-99](), [logfire-api/logfire_api/_internal/main.pyi:23](), [logfire-api/logfire_api/_internal/json_schema.pyi:22]()

## Span Creation and Management

Spans represent units of work in distributed tracing. The `Logfire` class provides the `span()` method to create spans that can be used as context managers. For details, see [Spans and Context Managers](#3.2).

```mermaid
sequenceDiagram
    participant User
    participant Logfire
    participant LogfireSpan
    participant OpenTelemetry
    
    User->>Logfire: span("Processing {item=}", item="data")
    Logfire->>Logfire: _span(msg_template, attributes)
    Logfire->>Logfire: logfire_format_with_magic()
    Logfire->>LogfireSpan: LogfireSpan(name, attributes, tracer)
    LogfireSpan->>OpenTelemetry: tracer.start_span()
    LogfireSpan-->>User: return context manager
    
    User->>LogfireSpan: __enter__()
    LogfireSpan->>OpenTelemetry: span.start()
    
    Note over User: User code executes
    
    User->>LogfireSpan: __exit__()
    LogfireSpan->>OpenTelemetry: span.end()
```

**Span Implementation Details**

The `_span()` method handles:

-   **Message Template Processing**: Uses f-string magic to extract variables [logfire-api/logfire_api/_internal/main.pyi:23]()
-   **Attribute Merging**: Combines user attributes with stack information
-   **JSON Schema Generation**: Creates schemas for complex attributes [logfire-api/logfire_api/_internal/json_schema.pyi:22]()
-   **Tag Management**: Applies instance and span-specific tags [logfire-api/logfire_api/_internal/constants.pyi:22]()
-   **Sampling**: Applies sampling rates for performance optimization [logfire-api/logfire_api/_internal/constants.pyi:22]()

**Fast Span Optimization**

For high-performance scenarios like auto-tracing, Logfire provides `_fast_span()` which bypasses message formatting for better performance.

Sources: [logfire-api/logfire_api/_internal/main.pyi:23](), [logfire-api/logfire_api/_internal/json_schema.pyi:22](), [logfire-api/logfire_api/_internal/constants.pyi:22]()

## Instrumentation Decorator

The `instrument()` method provides a decorator for automatically creating spans around function calls. It supports both simple decoration and parametrized decoration with custom options. For details, see [Function Instrumentation](#3.3).

```mermaid
graph TD
    subgraph "Instrumentation Flow"
        decorator_call["@logfire.instrument()"]
        instrument_func["Logfire.instrument()"]
        instrument_helper["instrument() helper function"]
        wrapper_creation["Create function wrapper"]
        span_creation["Create span on each call"]
    end
    
    subgraph "Function Execution"
        original_func["Original Function"]
        wrapped_func["Wrapped Function"]
        span_context["Span Context Manager"]
    end
    
    decorator_call --> instrument_func
    instrument_func --> instrument_helper
    instrument_helper --> wrapper_creation
    wrapper_creation --> wrapped_func
    
    wrapped_func --> span_context
    span_context --> original_func
```

**Instrumentation Features**

The decorator supports several configuration options:

-   **Message Templates**: Custom span names and messages [tests/test_logfire.py:70]()
-   **Argument Extraction**: Automatic capture of function arguments [tests/test_logfire.py:175]()
-   **Return Value Recording**: Optional capture of return values [tests/test_logfire.py:113]()
-   **Generator Support**: Special handling for generator functions

The implementation delegates to the `instrument()` function which creates a wrapper that:

1.  Extracts function arguments based on configuration
2.  Creates a span with the function name and arguments
3.  Handles exceptions and return values appropriately
4.  Manages the span lifecycle around function execution

Sources: [tests/test_logfire.py:70](), [tests/test_logfire.py:175](), [tests/test_logfire.py:113]()

## Instance Management and Configuration

The `Logfire` class supports creating new instances with modified settings through `with_tags()` and `with_settings()` methods. This allows for context-specific configuration without affecting the global instance. For details, see [Context Management](#3.5).

```mermaid
graph TB
    subgraph "Instance Creation Pattern"
        base_instance["Base Logfire Instance"]
        with_tags["with_tags('user', 'auth')"]
        with_settings["with_settings(console_log=False)"]
        new_instance["New Logfire Instance"]
    end
    
    subgraph "Shared Configuration"
        logfire_config["LogfireConfig"]
        tracer_provider["ProxyTracerProvider"]
        meter_provider["ProxyMeterProvider"]
    end
    
    base_instance --> with_tags
    base_instance --> with_settings
    with_tags --> new_instance
    with_settings --> new_instance
    
    base_instance --> logfire_config
    new_instance --> logfire_config
    logfire_config --> tracer_provider
    logfire_config --> meter_provider
```

**Instance Configuration Options**

| Method | Purpose | Immutability |
|--------|---------|--------------|
| `with_tags(*tags)` | Add tags to all spans and logs | Creates new instance |
| `with_settings(**kwargs)` | Modify console logging, scope, etc. | Creates new instance |
| `with_trace_sample_rate(rate)` | Set sampling rate | Creates new instance |

The instance management pattern ensures that:
-   Configuration changes don't affect other instances
-   The underlying `LogfireConfig` is shared for efficiency [logfire-api/logfire_api/_internal/config.pyi:20]()
-   Each instance maintains its own tags and settings
-   Thread safety is preserved through immutable instance creation

Sources: [logfire-api/logfire_api/_internal/config.pyi:20]()

## Integration with OpenTelemetry

The `Logfire` class integrates deeply with OpenTelemetry through proxy providers that allow for dynamic reconfiguration and proper instrumentation lifecycle management.

```mermaid
graph TB
    subgraph "Logfire Layer"
        logfire_instance["Logfire Instance"]
        logfire_span["LogfireSpan"]
        logfire_config["LogfireConfig"]
    end
    
    subgraph "Proxy Layer"
        proxy_tracer["ProxyTracerProvider"]
        proxy_meter["ProxyMeterProvider"]
        proxy_logger["ProxyLoggerProvider"]
    end
    
    subgraph "OpenTelemetry SDK"
        tracer_provider["TracerProvider"]
        meter_provider["MeterProvider"]
        logger_provider["LoggerProvider"]
        batch_processor["BatchSpanProcessor"]
    end
    
    subgraph "Exporters"
        console_exporter["ConsoleSpanExporter"]
        otlp_exporter["OTLPSpanExporter"]
    end
    
    logfire_instance --> logfire_config
    logfire_instance --> logfire_span
    logfire_config --> proxy_tracer
    logfire_config --> proxy_meter
    logfire_config --> proxy_logger
    
    proxy_tracer --> tracer_provider
    proxy_meter --> meter_provider
    proxy_logger --> logger_provider
    
    tracer_provider --> batch_processor
    batch_processor --> console_exporter
    batch_processor --> otlp_exporter
```

**Tracer and Provider Management**

The `Logfire` class uses cached properties to manage OpenTelemetry components:

-   `_tracer_provider`: Returns the configured `ProxyTracerProvider` [logfire-api/logfire_api/_internal/tracer.pyi:37]()
-   `_logs_tracer`: Tracer for log-style spans
-   `_spans_tracer`: Tracer for traditional spans
-   `_meter_provider`: For metrics functionality [logfire-api/logfire_api/_internal/metrics.pyi:35]()

The proxy pattern allows Logfire to:
-   Defer initialization until first use
-   Reconfigure providers dynamically
-   Provide warnings when not properly configured
-   Maintain compatibility with OpenTelemetry standards

Sources: [logfire-api/logfire_api/_internal/tracer.pyi:37](), [logfire-api/logfire_api/_internal/metrics.pyi:35]()

---

