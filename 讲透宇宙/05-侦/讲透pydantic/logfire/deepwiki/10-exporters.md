<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 10 Exporters · fetched 2026-11-25 -->

# Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logfire-api/logfire_api/_internal/exporters/console.pyi](logfire-api/logfire_api/_internal/exporters/console.pyi)
- [logfire-api/logfire_api/_internal/exporters/logs.pyi](logfire-api/logfire_api/_internal/exporters/logs.pyi)
- [logfire-api/logfire_api/_internal/exporters/wrapper.pyi](logfire-api/logfire_api/_internal/exporters/wrapper.pyi)
- [tests/exporters/test_otlp_session.py](tests/exporters/test_otlp_session.py)
- [tests/exporters/test_retry_fewer_spans.py](tests/exporters/test_retry_fewer_spans.py)

</details>



Exporters are components responsible for sending telemetry data (spans, logs, and metrics) from the Logfire SDK to various destinations. The exporter system provides multiple backends including console output for development and OTLP (OpenTelemetry Protocol) exporters for production use with the Logfire backend.

For details on how exporters fit into the span processing pipeline, see [Span and Log Processing](#9). For testing utilities that use exporters, see [Test Fixtures and Exporters](#13.1).

## Overview

The exporter architecture follows the OpenTelemetry specification, implementing the `SpanExporter`, `LogRecordExporter`, and `MetricExporter` interfaces. Exporters receive processed telemetry data and handle the final step of sending it to destinations.

### Exporter Types

Logfire provides several categories of exporters:

| Exporter Type | Purpose | Primary Classes |
|--------------|---------|----------------|
| **Console** | Terminal output for development | `SimpleConsoleSpanExporter`, `IndentedConsoleSpanExporter`, `ShowParentsConsoleSpanExporter` |
| **OTLP** | Production backend communication | `BodySizeCheckingOTLPSpanExporter`, `OTLPMetricExporter` |
| **Resilience** | Error handling and retry logic | `RetryFewerSpansSpanExporter`, `QuietMetricExporter` |
| **Testing** | Capture data for test assertions | `TestExporter`, `TestLogExporter` |

Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:32-69](), [logfire-api/logfire_api/_internal/exporters/wrapper.pyi:13-20]()

## Exporter Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        SPANS["Spans<br/>(ReadableSpan)"]
        LOGS["Logs<br/>(ReadableLogRecord)"]
        METRICS["Metrics<br/>(MetricsData)"]
    end
    
    subgraph "Span Processors"
        BATCH["BatchSpanProcessor"]
        DYNAMIC["DynamicBatchSpanProcessor"]
        MAIN["MainSpanProcessorWrapper"]
    end
    
    subgraph "Exporters Layer"
        CONSOLE_SPAN["Console Span Exporters<br/>SimpleConsoleSpanExporter<br/>IndentedConsoleSpanExporter<br/>ShowParentsConsoleSpanExporter"]
        OTLP_SPAN["OTLP Span Exporters<br/>BodySizeCheckingOTLPSpanExporter<br/>QuietSpanExporter"]
        RETRY["RetryFewerSpansSpanExporter<br/>Exponential backoff"]
        
        CONSOLE_LOG["ConsoleLogExporter"]
        OTLP_LOG["QuietLogExporter"]
        
        METRIC_EXPORT["OTLPMetricExporter<br/>QuietMetricExporter"]
    end
    
    subgraph "Destinations"
        TERMINAL["Terminal Output<br/>stdout/stderr"]
        BACKEND["Logfire Backend<br/>logfire.dev API"]
        TEST["Test Capture<br/>In-memory storage"]
    end
    
    SPANS --> BATCH
    BATCH --> MAIN
    MAIN --> CONSOLE_SPAN
    MAIN --> OTLP_SPAN
    
    OTLP_SPAN --> RETRY
    
    LOGS --> CONSOLE_LOG
    LOGS --> OTLP_LOG
    
    METRICS --> METRIC_EXPORT
    
    CONSOLE_SPAN --> TERMINAL
    CONSOLE_LOG --> TERMINAL
    
    RETRY --> BACKEND
    OTLP_LOG --> BACKEND
    METRIC_EXPORT --> BACKEND
    
    CONSOLE_SPAN -.test mode.-> TEST
    OTLP_SPAN -.test mode.-> TEST
```

Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:32-69](), [logfire-api/logfire_api/_internal/exporters/wrapper.pyi:13-20]()

## Configuration Integration

Exporters are configured through the `LogfireConfig` class and instantiated based on configuration parameters:

```mermaid
graph LR
    subgraph "Configuration"
        CONFIG["LogfireConfig"]
        CONSOLE_OPTS["ConsoleOptions<br/>colors, span_style,<br/>verbose, min_log_level"]
        SEND_FLAG["send_to_logfire<br/>bool | 'if-token-present'"]
    end
    
    subgraph "Exporter Instantiation"
        CONSOLE_FACTORY["Console Exporter Factory<br/>_get_console_exporters()"]
        OTLP_FACTORY["OTLP Exporter Factory<br/>_get_otlp_exporters()"]
    end
    
    subgraph "Span Processor Setup"
        PROCESSORS["Span Processors<br/>BatchSpanProcessor"]
    end
    
    CONFIG --> CONSOLE_OPTS
    CONFIG --> SEND_FLAG
    
    CONSOLE_OPTS --> CONSOLE_FACTORY
    SEND_FLAG --> OTLP_FACTORY
    
    CONSOLE_FACTORY --> PROCESSORS
    OTLP_FACTORY --> PROCESSORS
```

The configuration system determines which exporters to instantiate based on parameters like `console`, `send_to_logfire`, and `token`. When `console=False`, console exporters are not created. When `send_to_logfire=False` or no token is present with `send_to_logfire='if-token-present'`, OTLP exporters are not created.

Sources: [logfire/_internal/config.py:1-200]()

## Record Abstraction

Console exporters use a unified `Record` abstraction that can be created from either spans or logs:

```mermaid
graph TB
    subgraph "Input Types"
        SPAN["ReadableSpan<br/>OpenTelemetry SDK"]
        LOG["ReadableLogRecord<br/>OpenTelemetry SDK"]
    end
    
    subgraph "Record Abstraction"
        RECORD["Record<br/>attributes, timestamp,<br/>message, events,<br/>span_id, parent_span_id,<br/>kind, level"]
        FROM_SPAN["Record.from_span()"]
        FROM_LOG["Record.from_log()"]
    end
    
    subgraph "Console Processing"
        PRINT["_print_span()<br/>Format and output"]
        TEXT_PARTS["_span_text_parts()<br/>Build text with styles"]
        DETAILS["_details_parts()<br/>Add verbose info"]
        ARGS["_print_arguments()<br/>Format attributes"]
        EXC["_print_exc_info()<br/>Format exceptions"]
    end
    
    SPAN --> FROM_SPAN
    LOG --> FROM_LOG
    FROM_SPAN --> RECORD
    FROM_LOG --> RECORD
    
    RECORD --> PRINT
    PRINT --> TEXT_PARTS
    PRINT --> DETAILS
    PRINT --> ARGS
    PRINT --> EXC
```

The `Record` class is a dataclass that normalizes the structure of spans and logs for consistent console output. It extracts key information such as attributes, timestamp, message, events, span and parent IDs, kind, and log level.
Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:17-30]()

## Console Output Modes

The console exporters support different indentation strategies controlled by `ConsoleOptions.span_style`:

### Simple Mode

`SimpleConsoleSpanExporter` outputs spans as a flat list without indentation, showing only the start of each span (pending spans) and log events.
For details, see [Console Exporters](#10.1).

```mermaid
graph LR
    SIMPLE["SimpleConsoleSpanExporter<br/>span_style='simple'"]
    OUTPUT1["00:00:01.000 rootSpan"]
    OUTPUT2["00:00:02.000 childSpan"]
    OUTPUT3["00:00:03.000 logMessage"]
    
    SIMPLE --> OUTPUT1
    SIMPLE --> OUTPUT2
    SIMPLE --> OUTPUT3
```

Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:32-48]()

### Indented Mode

`IndentedConsoleSpanExporter` maintains an `_indent_level` dictionary tracking nesting depth based on span parent relationships.
For details, see [Console Exporters](#10.1).

```mermaid
graph TB
    INDENTED["IndentedConsoleSpanExporter<br/>span_style='indented'"]
    INDENT_DICT["_indent_level: dict[int, int]<br/>Maps span_id to depth"]
    
    OUTPUT1["00:00:01.000 rootSpan"]
    OUTPUT2["00:00:02.000   childSpan"]
    OUTPUT3["00:00:03.000     logMessage"]
    
    INDENTED --> INDENT_DICT
    INDENT_DICT --> OUTPUT1
    INDENT_DICT --> OUTPUT2
    INDENT_DICT --> OUTPUT3
```

Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:49-58]()

### Show Parents Mode

`ShowParentsConsoleSpanExporter` displays the span hierarchy by reprinting parent span names when context switches occur.
For details, see [Console Exporters](#10.1).

```mermaid
graph TB
    SHOW["ShowParentsConsoleSpanExporter<br/>span_style='show-parents'"]
    HISTORY["_span_history: dict<br/>Tracks (trace_id, name, depth)"]
    STACK["_span_stack: list<br/>Current span hierarchy"]
    
    OUTPUT1["00:00:01.000 spanA<br/>00:00:02.000   logA1"]
    OUTPUT2["00:00:03.000 spanB<br/>             spanA<br/>00:00:04.000   logA2"]
    
    SHOW --> HISTORY
    SHOW --> STACK
    HISTORY --> OUTPUT1
    STACK --> OUTPUT2
```

Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:59-69]()

## Verbose Mode Features

When `ConsoleOptions.verbose=True`, console exporters include additional details:

| Feature | Attribute Source | Formatting |
|---------|-----------------|------------|
| File location | `code.filepath`, `code.lineno` | `test_file.py:123` |
| Log level | `logfire.level_num` | `info`, `warn`, `error` |
| Arguments | `logfire.json_schema` properties | Syntax-highlighted Python |
| Exception info | `exception` events | Stack traces with context |

The `_print_arguments()` method uses `json_args_value_formatter` to reconstruct Python-like representations from JSON-encoded span attributes.
Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:2]()

## OTLP Exporter Chain

OTLP exporters handle communication with the Logfire backend through a chain of wrappers:

```mermaid
graph TB
    START["Span from Processor"]
    
    BODY_CHECK["BodySizeCheckingOTLPSpanExporter<br/>Validates size constraints"]
    QUIET["QuietSpanExporter<br/>Suppresses error logging"]
    RETRY["RetryFewerSpansSpanExporter<br/>Handles failures with retry"]
    OTLP["OTLPSpanExporter<br/>HTTP/GRPC transport"]
    
    BACKEND["Logfire Backend<br/>logfire.dev API"]
    
    START --> BODY_CHECK
    BODY_CHECK --> QUIET
    QUIET --> RETRY
    RETRY --> OTLP
    OTLP --> BACKEND
    
    RETRY -.on failure.-> RETRY_LOGIC["Split batch<br/>Exponential backoff<br/>Max attempts"]
```

**BodySizeCheckingOTLPSpanExporter** validates that spans don't exceed OTLP payload size limits before attempting export. This exporter raises a `BodyTooLargeError` if the serialized payload exceeds `max_body_size`.
Sources: [tests/exporters/test_otlp_session.py:110-119]()

**QuietSpanExporter** wraps exporters to suppress verbose error logging that would otherwise clutter output.

**RetryFewerSpansSpanExporter** implements resilience by splitting large batches and retrying with exponential backoff when exports fail. This exporter handles `BodyTooLargeError` by attempting to export smaller batches of spans. If a single span is too large, it exports a diagnostic span instead.
For details, see [Resilience and Retry Logic](#10.3).
Sources: [logfire/_internal/exporters/otlp.py:34](), [tests/exporters/test_otlp_session.py:122-143](), [tests/exporters/test_retry_fewer_spans.py:17-20](), [tests/exporters/test_retry_fewer_spans.py:75-81](), [tests/exporters/test_retry_fewer_spans.py:118-148]()

For more details on OTLP exporters, including dynamic batching and configuration for `logfire.dev`, see [OTLP Exporters](#10.2).

## Test Exporters

Test exporters capture telemetry data in memory for test assertions:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        TEST_EXP["TestExporter<br/>Captures spans"]
        TEST_LOG["TestLogExporter<br/>Captures logs"]
        MEMORY_METRICS["InMemoryMetricReader<br/>Captures metrics"]
    end
    
    subgraph "Test Fixture"
        CAPFIRE["capfire<br/>pytest fixture"]
        CAPTURE["CaptureLogfire<br/>Context manager"]
    end
    
    subgraph "Assertions"
        EXPORTED["exported_spans_as_models()"]
        MODELS["List[ReadableSpanModel]"]
        SNAPSHOT["inline_snapshot<br/>comparison"]
    end
    
    CAPFIRE --> TEST_EXP
    CAPFIRE --> TEST_LOG
    CAPFIRE --> MEMORY_METRICS
    
    CAPTURE --> TEST_EXP
    
    TEST_EXP --> EXPORTED
    EXPORTED --> MODELS
    MODELS --> SNAPSHOT
```

`TestExporter` and `TestLogExporter` implement the standard OpenTelemetry exporter interfaces but store data in lists rather than sending it to external systems. This enables deterministic testing of instrumentation behavior.
Sources: [logfire.testing:1-100]()

## Color Support

Console exporters support configurable color output through the `ConsoleOptions.colors` parameter:

| Value | Behavior | Detection Method |
|-------|----------|------------------|
| `'auto'` | Detect terminal capability | `Console.is_terminal` |
| `'always'` | Force color codes | `force_terminal=True` |
| `'never'` | Plain text output | Use `print()` instead of Rich |

When colors are disabled (`'never'`) or not supported (non-TTY), the exporters use plain `print()` statements instead of the Rich console library to avoid ANSI escape codes in output.
Sources: [logfire-api/logfire_api/_internal/exporters/console.pyi:38]()

## Exporter Lifecycle

Exporters must implement lifecycle methods defined by the OpenTelemetry specification:

```mermaid
graph LR
    INIT["__init__<br/>Configure exporter"]
    EXPORT["export()<br/>Process batch"]
    FLUSH["force_flush()<br/>Send pending"]
    SHUTDOWN["shutdown()<br/>Cleanup resources"]
    
    INIT --> EXPORT
    EXPORT --> EXPORT
    EXPORT --> FLUSH
    FLUSH --> SHUTDOWN
```

**export()** is called by span processors with batches of telemetry data and must return `SpanExportResult.SUCCESS` or `SpanExportResult.FAILURE`.
Sources: [logfire-api/logfire_api/_internal/exporters/wrapper.pyi:17]()

**force_flush()** ensures all pending data is exported, typically called before application shutdown.
Sources: [logfire-api/logfire_api/_internal/exporters/wrapper.pyi:18]()

**shutdown()** releases resources and performs final cleanup. For console exporters, this is typically a no-op since they don't hold persistent connections.
Sources: [logfire-api/logfire_api/_internal/exporters/wrapper.pyi:19]()

---

