<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 11 OpenTelemetry Integration · fetched 2026-11-25 -->

# OpenTelemetry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/how-to-guides/alternative-clients.md](docs/how-to-guides/alternative-clients.md)
- [docs/languages/dotnet.md](docs/languages/dotnet.md)
- [docs/languages/go.md](docs/languages/go.md)
- [docs/languages/java.md](docs/languages/java.md)
- [docs/migrating/aws.md](docs/migrating/aws.md)
- [docs/migrating/datadog.md](docs/migrating/datadog.md)
- [docs/migrating/dynatrace.md](docs/migrating/dynatrace.md)
- [docs/migrating/elastic.md](docs/migrating/elastic.md)
- [docs/migrating/grafana.md](docs/migrating/grafana.md)
- [docs/migrating/honeycomb.md](docs/migrating/honeycomb.md)
- [docs/migrating/new-relic.md](docs/migrating/new-relic.md)
- [docs/migrating/overview.md](docs/migrating/overview.md)
- [logfire-api/logfire_api/_internal/config.pyi](logfire-api/logfire_api/_internal/config.pyi)
- [logfire-api/logfire_api/_internal/config_params.pyi](logfire-api/logfire_api/_internal/config_params.pyi)
- [logfire-api/logfire_api/_internal/constants.pyi](logfire-api/logfire_api/_internal/constants.pyi)
- [logfire-api/logfire_api/_internal/integrations/httpx.pyi](logfire-api/logfire_api/_internal/integrations/httpx.pyi)
- [logfire-api/logfire_api/_internal/main.pyi](logfire-api/logfire_api/_internal/main.pyi)
- [logfire-api/logfire_api/_internal/metrics.pyi](logfire-api/logfire_api/_internal/metrics.pyi)
- [logfire-api/logfire_api/_internal/tracer.pyi](logfire-api/logfire_api/_internal/tracer.pyi)
- [logfire-api/pyproject.toml](logfire-api/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



Logfire is built as an OpenTelemetry distribution that extends the standard OpenTelemetry SDK with a proxy provider architecture. This enables dynamic reconfiguration, enhanced span processing, and a simplified API while maintaining full compatibility with OpenTelemetry standards and third-party OTEL backends.

## Architecture Overview

Logfire's OpenTelemetry integration is implemented through three proxy provider classes that wrap the standard OpenTelemetry SDK providers. These proxies act as indirection layers that enable runtime reconfiguration without requiring application restart.

### Diagram: Logfire OpenTelemetry Provider Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["Application Code"]
        LogfireAPI["logfire.Logfire"]
    end

    subgraph "Proxy Provider Layer"
        ProxyTracerProvider["ProxyTracerProvider<br/>logfire_api._internal.tracer.ProxyTracerProvider"]
        ProxyMeterProvider["ProxyMeterProvider<br/>logfire_api._internal.metrics.ProxyMeterProvider"]
        ProxyLoggerProvider["ProxyLoggerProvider<br/>logfire_api._internal.logs.ProxyLoggerProvider"]
    end

    subgraph "OpenTelemetry SDK Layer"
        SDKTracerProvider["SDKTracerProvider<br/>opentelemetry.sdk.trace.TracerProvider"]
        SDKMeterProvider["SDKMeterProvider<br/>opentelemetry.sdk.metrics.MeterProvider"]
        SDKLoggerProvider["SDKLoggerProvider<br/>opentelemetry.sdk._logs.LoggerProvider"]
    end

    subgraph "Export Layer"
        OTLPSpanExporter["BodySizeCheckingOTLPSpanExporter<br/>logfire_api._internal.exporters.otlp.BodySizeCheckingOTLPSpanExporter"]
        ConsoleSpanExporter["ConsoleSpanExporter<br/>logfire_api._internal.exporters.console.ConsoleSpanExporter"]
        OTLPMetricExporter["OTLPMetricExporter<br/>opentelemetry.exporter.otlp.proto.http.metric_exporter.OTLPMetricExporter"]
        OTLPLogExporter["QuietLogExporter<br/>logfire_api._internal.exporters.otlp.QuietLogExporter"]
    end

    UserCode --> LogfireAPI
    LogfireAPI --> ProxyTracerProvider
    LogfireAPI --> ProxyMeterProvider
    LogfireAPI --> ProxyLoggerProvider
    
    ProxyTracerProvider --> SDKTracerProvider
    ProxyMeterProvider --> SDKMeterProvider
    ProxyLoggerProvider --> SDKLoggerProvider
    
    SDKTracerProvider --> OTLPSpanExporter
    SDKTracerProvider --> ConsoleSpanExporter
    SDKMeterProvider --> OTLPMetricExporter
    SDKLoggerProvider --> OTLPLogExporter
```

**Sources:** [logfire-api/logfire_api/_internal/tracer.pyi:24-39](), [logfire-api/logfire_api/_internal/metrics.pyi:11-21](), [logfire-api/logfire_api/_internal/config.pyi:20]()

The proxy architecture provides:
- **Dynamic Reconfiguration**: Providers can be swapped without restarting the application
- **Enhanced Processing**: Logfire-specific span processors and log processors are injected into the pipeline
- **Scope Suppression**: Individual instrumenting modules can be suppressed via `suppress_scopes()`
- **Backward Compatibility**: Full compliance with OpenTelemetry standards and APIs

## Proxy Providers Implementation

Logfire implements three proxy provider classes that wrap OpenTelemetry SDK providers. Each proxy maintains a reference to the real provider and a registry of created instruments/tracers that can be updated when the provider changes.

### ProxyTracerProvider

The `ProxyTracerProvider` class wraps `TracerProvider` and manages `_ProxyTracer` instances.

```mermaid
classDiagram
    class "ProxyTracerProvider" {
        +provider: TracerProvider
        +config: LogfireConfig
        +tracers: WeakKeyDictionary
        +lock: Lock
        +suppressed_scopes: set[str]
        +set_provider(provider: SDKTracerProvider)
        +suppress_scopes(*scopes: str)
        +get_tracer(instrumenting_module_name: str) _ProxyTracer
        +force_flush(timeout_millis: int) bool
    }
    class "_ProxyTracer" {
        +instrumenting_module_name: str
        +tracer: Tracer
        +provider: ProxyTracerProvider
        +is_span_tracer: bool
        +set_tracer(tracer: Tracer)
        +start_span(name: str, ...) _LogfireWrappedSpan
    }
    class "_LogfireWrappedSpan" {
        +span: Span
        +ns_timestamp_generator: Callable
        +record_metrics: bool
        +metrics: dict[str, SpanMetric]
        +exception_callback: ExceptionCallback
        +end(end_time: int)
        +increment_metric(name: str, ...)
        +record_exception(exception: BaseException, ...)
    }
    class "SuppressedTracer" {
        +start_span(...) NonRecordingSpan
    }
    
    ProxyTracerProvider --> _ProxyTracer : "get_tracer()"
    ProxyTracerProvider --> SuppressedTracer : "for suppressed scopes"
    _ProxyTracer --> _LogfireWrappedSpan : "start_span()"
```

**Sources:** [logfire-api/logfire_api/_internal/tracer.pyi:24-39](), [logfire-api/logfire_api/_internal/tracer.pyi:78-88](), [logfire-api/logfire_api/_internal/tracer.pyi:46-72]()

Key implementation details:

- **Lock-Protected Updates**: The `lock` field ensures thread-safe provider updates via `set_provider()` [logfire-api/logfire_api/_internal/tracer.pyi:31]()
- **Weak References**: `tracers` is a `WeakKeyDictionary` that automatically cleans up unused tracers [logfire-api/logfire_api/_internal/tracer.pyi:30]()
- **Scope Suppression**: `suppress_scopes()` replaces tracers for specified modules with `SuppressedTracer` instances that create non-recording spans [logfire-api/logfire_api/_internal/tracer.pyi:32]()
- **Wrapped Spans**: All spans are wrapped in `_LogfireWrappedSpan` which adds metric collection and custom exception recording [logfire-api/logfire_api/_internal/tracer.pyi:46-72]()

### ProxyMeterProvider

The `ProxyMeterProvider` wraps `MeterProvider` and manages `_ProxyMeter` instances.

```mermaid
classDiagram
    class "ProxyMeterProvider" {
        +provider: MeterProvider
        +meters: WeakSet
        +lock: Lock
        +suppressed_scopes: set[str]
        +get_meter(name: str, ...) _ProxyMeter
        +set_meter_provider(meter_provider: MeterProvider)
        +suppress_scopes(*scopes: str)
    }
    class "_ProxyMeter" {
        +_meter: Meter
        +_instruments: WeakSet
        +set_meter(meter_provider: MeterProvider)
        +create_counter(...) Counter
        +create_histogram(...) Histogram
    }
    class "_ProxyCounter" {
        +_instrument: Counter
        +add(amount: float, attributes: Attributes)
    }
    class "_ProxyHistogram" {
        +_instrument: Histogram
        +record(amount: float, attributes: Attributes)
    }
    
    ProxyMeterProvider --> _ProxyMeter : "get_meter()"
    _ProxyMeter --> _ProxyCounter : "create_counter()"
    _ProxyMeter --> _ProxyHistogram : "create_histogram()"
```

**Sources:** [logfire-api/logfire_api/_internal/metrics.pyi:11-21](), [logfire-api/logfire_api/_internal/metrics.pyi:23-37](), [logfire-api/logfire_api/_internal/metrics.pyi:45-47]()

Key implementation details:

- **Instrument Proxies**: Each metric instrument type (`Counter`, `Histogram`, `Gauge`, etc.) has a proxy class that wraps the real instrument [logfire-api/logfire_api/_internal/metrics.pyi:40-59]()
- **Dynamic Updates**: When `set_meter_provider()` is called, all proxy meters and instruments are notified to create new backing instruments [logfire-api/logfire_api/_internal/metrics.pyi:19]()

### ProxyLoggerProvider

The `ProxyLoggerProvider` wraps OpenTelemetry's `LoggerProvider` for log record processing.

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:20]()

The proxy pattern enables:
- **Runtime Reconfiguration**: New providers can be injected without restarting
- **Enhanced Processing**: Logfire adds custom processors for scrubbing, sampling, and formatting
- **Scope Management**: Individual scopes can be suppressed to disable specific instrumentations
- **Backward Compatibility**: Full OpenTelemetry API compliance

## Configuration and Initialization Flow

Logfire's configuration system orchestrates the setup of OpenTelemetry providers, processors, and exporters. The configuration is hierarchical, supporting runtime arguments, environment variables, `pyproject.toml`, and defaults.

### Diagram: Configuration and Provider Initialization

```mermaid
sequenceDiagram
    participant "User" as "User Code"
    participant "logfire.configure()" as "logfire.configure()"
    participant "ParamManager" as "ParamManager"
    participant "LogfireConfig" as "LogfireConfig"
    participant "ProxyTracerProvider" as "ProxyTracerProvider"
    participant "ProxyMeterProvider" as "ProxyMeterProvider"
    participant "ProxyLoggerProvider" as "ProxyLoggerProvider"
    participant "SDKTracerProvider" as "SDKTracerProvider"
    participant "SDKMeterProvider" as "SDKMeterProvider"
    participant "SDKLoggerProvider" as "SDKLoggerProvider"

    "User"->>"logfire.configure()": "configure(token, ...)"
    "logfire.configure()"->>"ParamManager": "resolve config"
    "ParamManager"->>"LogfireConfig": "LogfireConfig(...)"
    "LogfireConfig"->>"ProxyTracerProvider": "init (provider=None)"
    "LogfireConfig"->>"ProxyMeterProvider": "init (provider=None)"
    "LogfireConfig"->>"ProxyLoggerProvider": "init (provider=None)"
    "LogfireConfig"->>"SDKTracerProvider": "create real provider"
    "LogfireConfig"->>"ProxyTracerProvider": "set_provider(SDKTracerProvider)"
    "LogfireConfig"->>"SDKMeterProvider": "create real provider"
    "LogfireConfig"->>"ProxyMeterProvider": "set_meter_provider(SDKMeterProvider)"
    "LogfireConfig"->>"SDKLoggerProvider": "create real provider"
    "LogfireConfig"->>"ProxyLoggerProvider": "set_provider(SDKLoggerProvider)"
    "logfire.configure()"->>"User": "return Logfire instance"
```

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:94-164](), [logfire-api/logfire_api/_internal/main.pyi:71]()

Key steps:
1. Configuration is resolved from runtime, environment, and config files.
2. Proxy providers are initialized immediately, enabling early instrumentation.
3. Real OpenTelemetry providers are created and injected into proxies after configuration is complete.
4. Span processors, log processors, and exporters are set up according to configuration.

## Span and Log Processing Pipeline

Logfire enhances OpenTelemetry spans and logs through a configurable processing pipeline. This pipeline is implemented using wrapper classes and processors that add features suchs as scrubbing, sampling, and framework-specific tweaks.

### Diagram: Span Processing Pipeline (Code Entity Mapping)

```mermaid
graph LR
    "SDKSpan[opentelemetry.sdk.trace.ReadableSpan]" --> "PendingSpanProcessor[logfire_api._internal.tracer.PendingSpanProcessor]"
    "PendingSpanProcessor[logfire_api._internal.tracer.PendingSpanProcessor]" --> "CheckSuppressInstrumentationProcessorWrapper[logfire_api._internal.exporters.processor_wrapper.CheckSuppressInstrumentationProcessorWrapper]"
    "CheckSuppressInstrumentationProcessorWrapper[logfire_api._internal.exporters.processor_wrapper.CheckSuppressInstrumentationProcessorWrapper]" --> "MainSpanProcessorWrapper[logfire_api._internal.exporters.processor_wrapper.MainSpanProcessorWrapper]"
    "MainSpanProcessorWrapper[logfire_api._internal.exporters.processor_wrapper.MainSpanProcessorWrapper]" --> "TailSamplingProcessor[logfire_api._internal.sampling._tail_sampling.TailSamplingProcessor]"
    "TailSamplingProcessor[logfire_api._internal.sampling._tail_sampling.TailSamplingProcessor]" --> "DynamicBatchSpanProcessor[logfire_api._internal.exporters.dynamic_batch.DynamicBatchSpanProcessor]"
    "DynamicBatchSpanProcessor[logfire_api._internal.exporters.dynamic_batch.DynamicBatchSpanProcessor]" --> "BodySizeCheckingOTLPSpanExporter[logfire_api._internal.exporters.otlp.BodySizeCheckingOTLPSpanExporter]"
    "DynamicBatchSpanProcessor[logfire_api._internal.exporters.dynamic_batch.DynamicBatchSpanProcessor]" --> "ConsoleSpanExporter[logfire_api._internal.exporters.console.ConsoleSpanExporter]"
```

| Processor Class | File | Purpose |
|-----------------|------|---------|
| `PendingSpanProcessor` | [logfire-api/logfire_api/_internal/tracer.pyi:97-108]() | Emits pending spans for immediate visibility |
| `MainSpanProcessorWrapper` | [logfire-api/logfire_api/_internal/config.pyi:13]() | Applies span enhancements and scrubbing |
| `TailSamplingProcessor` | [logfire-api/logfire_api/_internal/config.pyi:37]() | Implements tail-based sampling |
| `DynamicBatchSpanProcessor` | [logfire-api/logfire_api/_internal/config.pyi:10]() | Adaptive batching for export |
| `BodySizeCheckingOTLPSpanExporter` | [logfire-api/logfire_api/_internal/config.pyi:12]() | Validates and exports spans to OTLP endpoint |
| `ConsoleSpanExporter` | [logfire-api/logfire_api/_internal/config.pyi:9]() | Exports spans to human-readable console output |

**Sources:** [logfire-api/logfire_api/_internal/tracer.pyi](), [logfire-api/logfire_api/_internal/config.pyi]()

This processing chain allows Logfire to:
- Scrub sensitive data from spans and logs
- Apply framework-specific enhancements (e.g., HTTP, ASGI, database)
- Support sampling and batching strategies
- Export to multiple backends (console, OTLP)

## Metrics Integration

Logfire exposes OpenTelemetry-compatible metrics via proxy classes and convenience methods. Metrics are managed through the `ProxyMeterProvider` and `_ProxyMeter` classes, which wrap the OpenTelemetry meter provider and instruments.

### Diagram: Metrics Proxy Class Hierarchy

```mermaid
classDiagram
    class "ProxyMeterProvider" {
        +provider: MeterProvider
        +meters: WeakSet
        +get_meter(name: str, version: str)
        +set_meter_provider(meter_provider: MeterProvider)
    }
    class "_ProxyMeter" {
        +_meter: Meter
        +create_counter(name: str)
        +create_histogram(name: str)
        +create_up_down_counter(name: str)
        +create_gauge(name: str)
    }
    ProxyMeterProvider --> _ProxyMeter : "get_meter()"
```

| Method | Returns | OpenTelemetry Equivalent |
|--------|---------|-------------------------|
| `logfire.metric_counter()` | `Counter` | `meter.create_counter()` |
| `logfire.metric_histogram()` | `Histogram` | `meter.create_histogram()` |
| `logfire.metric_up_down_counter()` | `UpDownCounter` | `meter.create_up_down_counter()` |
| `logfire.metric_gauge()` | `_Gauge` | `meter.create_gauge()` |

**Sources:** [logfire-api/logfire_api/_internal/metrics.pyi:11-21](), [logfire-api/logfire_api/_internal/config.pyi:98-101]()

Logfire can also collect metrics from spans when enabled via `MetricsOptions(collect_in_spans=True)`. The `_LogfireWrappedSpan` class supports metric collection within span contexts.

**Sources:** [logfire-api/logfire_api/_internal/tracer.pyi:46-72]()

## OpenTelemetry Logs Integration

Logfire supports OpenTelemetry logs via the `ProxyLoggerProvider` and associated log processors and exporters. This enables log events to be processed, scrubbed, and exported in a manner consistent with spans and metrics.

### Diagram: Log and Span Processing (Code Entity Mapping)

```mermaid
graph TD
    "logfire.info()" --> "ProxyLoggerProvider[logfire_api._internal.logs.ProxyLoggerProvider]"
    "ProxyLoggerProvider[logfire_api._internal.logs.ProxyLoggerProvider]" --> "LogRecordProcessor"
    "LogRecordProcessor" --> "MainLogProcessorWrapper[logfire_api._internal.exporters.logs.MainLogProcessorWrapper]"
    "MainLogProcessorWrapper[logfire_api._internal.exporters.logs.MainLogProcessorWrapper]" --> "QuietLogExporter[logfire_api._internal.exporters.otlp.QuietLogExporter]"
    "MainLogProcessorWrapper[logfire_api._internal.exporters.logs.MainLogProcessorWrapper]" --> "ConsoleLogExporter[logfire_api._internal.exporters.console.ConsoleLogExporter]"
    "MainLogProcessorWrapper[logfire_api._internal.exporters.logs.MainLogProcessorWrapper]" --> "OTLPExporterHttpSession[logfire_api._internal.exporters.otlp.OTLPExporterHttpSession]"
```

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:11-12](), [logfire-api/logfire_api/_internal/main.pyi:78-113]()

Logfire log events can be processed and exported using the same pipeline as spans, supporting scrubbing, sampling, and multi-backend export.

## OpenTelemetry Instrumentation Integration

Logfire uses OpenTelemetry instrumentation packages as the foundation for framework and library integrations. These instrumentations are enhanced with request/response hooks, body capture, and context enrichment.

### Instrumentation Dependencies

Logfire declares OpenTelemetry instrumentation packages as optional dependencies:

| Logfire Extra | OpenTelemetry Package | Version |
|---------------|----------------------|---------|
| `fastapi` | `opentelemetry-instrumentation-fastapi` | `>=0.42b0` |
| `django` | `opentelemetry-instrumentation-django` | `>=0.42b0` |
| `httpx` | `opentelemetry-instrumentation-httpx` | `>=0.42b0` |
| `sqlalchemy` | `opentelemetry-instrumentation-sqlalchemy` | `>=0.42b0` |
| `redis` | `opentelemetry-instrumentation-redis` | `>=0.42b0` |
| `psycopg` | `opentelemetry-instrumentation-psycopg` | `>=0.42b0` |
| `celery` | `opentelemetry-instrumentation-celery` | `>=0.42b0` |
| `system-metrics` | `opentelemetry-instrumentation-system-metrics` | `>=0.42b0` |

**Sources:** [pyproject.toml:47-64]()

### Instrumentation Enhancement Pattern

Logfire enhances OpenTelemetry instrumentations by wrapping them with hooks and processors that add Logfire-specific features:

```mermaid
graph LR
    UserApp["Application Code"] --> InstrumentAPI["logfire.instrument_httpx()"]
    InstrumentAPI --> LogfireIntegration["instrument_httpx()<br/>logfire_api._internal.integrations.httpx.instrument_httpx"]
    LogfireIntegration --> OTelInstrumentor["HTTPXClientInstrumentor<br/>opentelemetry-instrumentation-httpx"]
    OTelInstrumentor --> Hooks["request_hook<br/>response_hook"]
    Hooks --> EnhancedInfo["LogfireHttpxRequestInfo<br/>logfire_api._internal.integrations.httpx.LogfireHttpxRequestInfo"]
    Hooks --> EnhancedInfo2["LogfireHttpxResponseInfo<br/>logfire_api._internal.integrations.httpx.LogfireHttpxResponseInfo"]
    EnhancedInfo --> SpanAttributes["Enriched Span Attributes"]
    EnhancedInfo2 --> SpanAttributes
    SpanAttributes --> Processors["MainSpanProcessorWrapper<br/>logfire_api._internal.exporters.processor_wrapper.MainSpanProcessorWrapper"]
```

**Sources:** [logfire-api/logfire_api/_internal/integrations/httpx.pyi:22](), [logfire-api/logfire_api/_internal/integrations/httpx.pyi:35-54]()

Example enhancement features:

- **Request/Response Body Capture**: `LogfireHttpxRequestInfo` and `LogfireHttpxResponseInfo` provide methods to capture and parse request/response bodies [logfire-api/logfire_api/_internal/integrations/httpx.pyi:35-54]()
- **Header Capture**: `capture_headers()` method adds HTTP headers to span attributes [logfire-api/logfire_api/_internal/integrations/httpx.pyi:37]()
- **Content-Type Detection**: JSON and form data are automatically parsed and attached as structured attributes [logfire-api/logfire_api/_internal/integrations/httpx.pyi:41-42]()
- **Async Support**: Both sync and async hooks are supported [logfire-api/logfire_api/_internal/integrations/httpx.pyi:68-70]()

This pattern is used across all Logfire integrations, allowing OpenTelemetry instrumentations to be enhanced without modifying upstream packages.

## Compatibility with Other OpenTelemetry Backends

Logfire is designed to export telemetry data to any OpenTelemetry-compatible backend, not just Logfire's hosted service. This is achieved through the standard OTLP protocol and configurable exporters.

### OTLP Export Configuration

Logfire uses OpenTelemetry's OTLP exporters for spans, metrics, and logs:

- **`BodySizeCheckingOTLPSpanExporter`**: Wraps the standard OTLP span exporter with body size validation [logfire-api/logfire_api/_internal/config.pyi:12]()
- **`QuietMetricExporter`**: Wraps OTLP metric exporter with error suppression [logfire-api/logfire_api/_internal/config.pyi:14]()
- **`QuietLogExporter`**: Wraps OTLP log exporter with error suppression [logfire-api/logfire_api/_internal/config.pyi:12]()

The OTLP endpoint can be configured via:
- `base_url` parameter in `logfire.configure()`
- `LOGFIRE_BASE_URL` environment variable
- `OTEL_EXPORTER_OTLP_ENDPOINT` environment variable

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:72-86](), [logfire-api/logfire_api/_internal/config_params.pyi:56]()

### Custom Span Processors

Custom OpenTelemetry span processors can be added via the `additional_span_processors` parameter:

```python
from opentelemetry.sdk.trace import SpanProcessor

class CustomProcessor(SpanProcessor):
    def on_start(self, span, parent_context):
        # Custom logic
        pass

logfire.configure(
    additional_span_processors=[CustomProcessor()]
)
```

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:135]()

These processors are inserted into the processing pipeline alongside Logfire's built-in processors.

### Custom Metric Readers

Custom metric readers can be added via `MetricsOptions`:

```python
from opentelemetry.sdk.metrics.export import MetricReader

logfire.configure(
    metrics=logfire.MetricsOptions(
        additional_readers=[custom_reader]
    )
)
```

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:101]()

Custom readers receive metrics alongside Logfire's default periodic exporting reader.

### Exporting to Multiple Backends

The `additional_span_processors` feature enables simultaneous export to multiple backends:

```python
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# Export to Logfire and a custom OTLP endpoint
logfire.configure(
    additional_span_processors=[
        BatchSpanProcessor(
            OTLPSpanExporter(endpoint="https://custom-backend:4317")
        )
    ]
)
```

This pattern allows Logfire to be used alongside other observability platforms without vendor lock-in.

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:135]()

## OpenTelemetry Standards Compliance

Logfire is built as an OpenTelemetry distribution that fully complies with OpenTelemetry standards and specifications.

### SDK Version Requirements

Logfire requires specific versions of the OpenTelemetry SDK:

```toml
dependencies = [
    "opentelemetry-sdk >= 1.39.0, < 1.40.0",
    "opentelemetry-exporter-otlp-proto-http >= 1.39.0, < 1.40.0",
    "opentelemetry-instrumentation >= 0.41b0",
]
```

**Sources:** [pyproject.toml:44-46]()

The version constraint ensures compatibility with specific OpenTelemetry APIs and prevents breaking changes. Recent releases have upgraded to support OpenTelemetry 1.39.0 [CHANGELOG.md:39]().

### Semantic Conventions

Logfire adheres to OpenTelemetry semantic conventions for resource attributes, span attributes, and metric names.

#### Standard Resource Attributes

| Attribute | Constant | Purpose |
|-----------|----------|---------|
| `service.name` | `OTEL_SERVICE_NAME` | Service identification |
| `service.version` | - | Service version (auto-detected from git) |
| `deployment.environment.name` | `RESOURCE_ATTRIBUTES_DEPLOYMENT_ENVIRONMENT_NAME` | Environment (e.g., staging, prod) |
| `code.root.path` | `RESOURCE_ATTRIBUTES_CODE_ROOT_PATH` | Project root path |
| `code.work.dir` | `RESOURCE_ATTRIBUTES_CODE_WORK_DIR` | Working directory |
| `vcs.repository.url` | `RESOURCE_ATTRIBUTES_VCS_REPOSITORY_URL` | Repository URL |
| `vcs.repository.ref.revision` | `RESOURCE_ATTRIBUTES_VCS_REPOSITORY_REF_REVISION` | Git commit hash |

**Sources:** [logfire-api/logfire_api/_internal/constants.pyi:27-32]()

#### Gen AI Semantic Conventions

Logfire implements OpenTelemetry's Gen AI semantic conventions for LLM instrumentation. Recent updates have added Gen AI scalar attributes to LLM spans:

- `gen_ai.request.model`
- `gen_ai.request.temperature`
- `gen_ai.request.top_p`
- `gen_ai.request.max_tokens`
- `gen_ai.response.finish_reasons`
- `gen_ai.response.id`
- `gen_ai.usage.input_tokens`
- `gen_ai.usage.output_tokens`

**Sources:** [CHANGELOG.md:38-39]()

These conventions ensure that Logfire-instrumented LLM applications are compatible with other OpenTelemetry Gen AI tools and backends.

### Environment Variables

Logfire respects standard OpenTelemetry environment variables alongside Logfire-specific variables:

| Category | OpenTelemetry Variable | Logfire Variable | Priority |
|----------|------------------------|------------------|----------|
| Service Name | `OTEL_SERVICE_NAME` | `LOGFIRE_SERVICE_NAME` | Logfire-specific takes precedence |
| OTLP Endpoint | `OTEL_EXPORTER_OTLP_ENDPOINT` | - | Supported |
| OTLP Headers | `OTEL_EXPORTER_OTLP_HEADERS` | - | Supported (but doesn't override token) |
| Resource Attributes | `OTEL_RESOURCE_ATTRIBUTES` | - | Supported |
| Traces Sampler | `OTEL_TRACES_SAMPLER` | - | Supported |

**Sources:** [docs/how-to-guides/alternative-clients.md:12-21](), [logfire-api/logfire_api/_internal/config_params.pyi:32-57]()

Logfire ensures that `OTEL_EXPORTER_OTLP_HEADERS` does not override the Logfire token for security [docs/how-to-guides/alternative-clients.md:19]().

### Context Propagation

Logfire implements W3C Trace Context propagation for distributed tracing. The `distributed_tracing` configuration parameter controls trace context extraction:

- **Default Behavior**: Extract incoming trace context with a warning (to prevent unintentional distributed tracing)
- **`distributed_tracing=True`**: Extract trace context without warning
- **`distributed_tracing=False`**: Do not extract incoming trace context

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:159-164]()

### Metrics Temporality

Logfire uses DELTA aggregation temporality for metrics export by default, which is preferred for stateless metric backends:

```python
METRICS_PREFERRED_TEMPORALITY = {
    Counter: AggregationTemporality.DELTA,
    Histogram: AggregationTemporality.DELTA,
}
```

**Sources:** [logfire-api/logfire_api/_internal/config.pyi:55]()

This differs from the OpenTelemetry default (CUMULATIVE), but is configurable via metric readers.

## Troubleshooting 

If you encounter issues with OpenTelemetry integration:

1. **Missing spans**: Ensure you've properly configured `logfire.configure()` with the appropriate token and service name.

2. **Missing instrumentations**: Check that you've installed the required OpenTelemetry instrumentation packages. For example:
   ```
   pip install "logfire[fastapi]"   # Installs opentelemetry-instrumentation-fastapi
   pip install "logfire[httpx]"     # Installs opentelemetry-instrumentation-httpx
   ```

3. **Performance issues**: Consider adjusting sampling configuration through the `sampling` parameter in `logfire.configure()` or using environment variables like `OTEL_TRACES_SAMPLER`.

4. **Compatibility issues**: Ensure you're using compatible versions of OpenTelemetry packages. Logfire has dependencies on specific version ranges as defined in `pyproject.toml`.

Sources: [pyproject.toml:44-64]()

---

