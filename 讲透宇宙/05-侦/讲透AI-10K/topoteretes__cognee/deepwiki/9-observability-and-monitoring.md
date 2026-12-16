<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 9 Observability and Monitoring · fetched 2026-11-19 -->

# Observability and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cognee/base_config.py](cognee/base_config.py)
- [cognee/modules/observability/__init__.py](cognee/modules/observability/__init__.py)
- [cognee/modules/observability/exceptions/__init__.py](cognee/modules/observability/exceptions/__init__.py)
- [cognee/modules/observability/exceptions/exceptions.py](cognee/modules/observability/exceptions/exceptions.py)
- [cognee/modules/observability/get_observe.py](cognee/modules/observability/get_observe.py)
- [cognee/modules/observability/logs.py](cognee/modules/observability/logs.py)
- [cognee/modules/observability/metrics.py](cognee/modules/observability/metrics.py)
- [cognee/modules/observability/observers.py](cognee/modules/observability/observers.py)
- [cognee/modules/observability/trace_context.py](cognee/modules/observability/trace_context.py)
- [cognee/modules/observability/tracing.py](cognee/modules/observability/tracing.py)
- [cognee/tests/unit/modules/observability/test_get_observe.py](cognee/tests/unit/modules/observability/test_get_observe.py)
- [cognee/tests/unit/modules/observability/test_langfuse_otel.py](cognee/tests/unit/modules/observability/test_langfuse_otel.py)
- [cognee/tests/unit/modules/observability/test_memory_semconv.py](cognee/tests/unit/modules/observability/test_memory_semconv.py)
- [cognee/tests/unit/modules/observability/test_tracing_kill_switch_and_batching.py](cognee/tests/unit/modules/observability/test_tracing_kill_switch_and_batching.py)

</details>



This page provides an overview of Cognee's observability and monitoring infrastructure, designed to track system performance, data lineage, and operational metrics. Cognee implements three primary observability pillars: **telemetry** for anonymous usage analytics, **OpenTelemetry (OTel) tracing** for distributed execution monitoring, and **data provenance** for tracking lineage and versioning across pipelines. 

For deep technical details, implementation specifics, and advanced configurations, refer to the respective child pages linked throughout this document.

---

## System Architecture Overview

Cognee's observability layer bridges execution tasks with telemetry exporters, structured log bridges, and OpenTelemetry tracing providers defined in `cognee/modules/observability/` [cognee/modules/observability/__init__.py:1-82](). Configuration settings are managed via `BaseConfig` in `cognee/base_config.py` [cognee/base_config.py:23-36]().

Title: "Cognee Observability Architecture"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserExecutionTask["UserExecutionTask"]
    end

    subgraph "Code Entity Space [cognee/modules/observability]"
        get_observe["get_observe.py"]
        new_span["new_span"]
        metrics["metrics.py"]
        CogneeSpanExporter["CogneeSpanExporter"]
    end

    subgraph "Configuration Space [cognee/base_config.py]"
        BaseConfig["BaseConfig"]
        cognee_tracing_enabled["cognee_tracing_enabled"]
    end

    UserExecutionTask -->|"invokes"| get_observe
    UserExecutionTask -->|"invokes"| new_span
    BaseConfig --> cognee_tracing_enabled
    cognee_tracing_enabled --> new_span
    new_span --> CogneeSpanExporter
    metrics --> CogneeSpanExporter
```
**Sources:** [cognee/modules/observability/__init__.py:1-82](), [cognee/base_config.py:23-36]()

---

## Telemetry System

Cognee collects anonymous usage analytics to assist with engine improvements. This mechanism is governed by configuration options and helper utilities that generate persistent identifiers and scrub sensitive payloads.

- **Identification**: Generates anonymous and persistent identifiers stored locally to correlate installation events [cognee/base_config.py:27]().
- **Data Sanitization**: Automatically hashes or scrubs sensitive data elements like URLs and file paths prior to analytics transmission.
- **Opt-Out**: Telemetry tracking can be disabled entirely via environment flags.

For details, see [Telemetry System](#9.1).

**Sources:** [cognee/base_config.py:23-36](), [cognee/modules/observability/observers.py:1-9]()

---

## OpenTelemetry Tracing

Cognee provides native OpenTelemetry tracing to monitor memory operations, LLM calls, and database transactions. Tracing is managed via `enable_tracing()` and `disable_tracing()` functions in `trace_context.py` [cognee/modules/observability/trace_context.py:1-60]().

### Core Tracing Components
- **CogneeSpanExporter**: An in-memory span buffer that captures completed execution traces grouped by `trace_id`, bounded by `_MAX_TRACES` [cognee/modules/observability/tracing.py:119-162]().
- **Secret Redaction**: `redact_secrets()` automatically filters API keys, bearer tokens, and passwords from traced payloads [cognee/modules/observability/tracing.py:80-97]().
- **OTLP and Langfuse Integration**: Automatically detects Langfuse credentials (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`) or custom OTLP endpoints to export telemetry data [cognee/base_config.py:100-128]().

Title: "Natural Language Space to Code Entity Tracing Pipeline"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserTraceRequest["UserTraceRequest"]
    end

    subgraph "Code Entity Space [cognee/modules/observability]"
        trace_context["trace_context.py"]
        tracing["tracing.py"]
        CogneeSpanExporter["CogneeSpanExporter"]
    end

    UserTraceRequest -->|"enable_tracing()"| trace_context
    trace_context -->|"setup_tracing()"| tracing
    tracing -->|"export()"| CogneeSpanExporter
```
**Sources:** [cognee/modules/observability/trace_context.py:1-60](), [cognee/modules/observability/tracing.py:119-162](), [cognee/base_config.py:100-128]()

For details, see [OpenTelemetry Tracing](#9.2).

---

## Data Provenance and Lineage

Data provenance tracks the origin, pipeline state, and lifecycle of entities created during knowledge graph generation (`cognify`). 

- **Lineage Stamping**: Automatically stamps pipeline items with metadata (`source_pipeline`, `source_task`) to identify creation origin.
- **Version Tracking**: Maintains version identifiers to support incremental refresh and update cycles.
- **Metrics Collection**: Exposes pre-built OpenTelemetry instruments for tracking store, retrieve, process, and delete operations via `metrics.py` [cognee/modules/observability/metrics.py:1-50]().

For details, see [Data Provenance and Lineage](#9.3).

**Sources:** [cognee/modules/observability/metrics.py:1-50]()

---

## Logging and Health Checks

Cognee integrates structured logging with OpenTelemetry's logging bridge, forwarding standard library log events to connected OTel collectors.

- **Log Bridge**: `setup_log_bridge()` attaches an OTel logging handler to core `cognee` namespaces (`cognee.api`, `cognee.modules`, `cognee.tasks`) [cognee/modules/observability/logs.py:30-88]().
- **Log Files**: Logs are written locally to the path specified by `logs_root_directory` [cognee/base_config.py:27]().
- **Health Endpoints**: Built-in endpoints provide status checks on system components.

For details, see [Logging and Health Checks](#9.4).

**Sources:** [cognee/base_config.py:23-36](), [cognee/modules/observability/logs.py:30-88]()

---

## Child Pages

- **[Telemetry System](#9.1)** — Document `send_telemetry`, anonymous/persistent ID generation, data sanitization, usage analytics, and telemetry disabling.
- **[OpenTelemetry Tracing](#9.2)** — Document `enable_tracing`/`disable_tracing`, `CogneeSpanExporter`, trace retrieval API, OTLP export, Langfuse integration.
- **[Data Provenance and Lineage](#9.3)** — Document provenance stamping in pipelines, `source_*` field propagation, version tracking, and visualization color-coding.
- **[Logging and Health Checks](#9.4)** — Document `logging_utils` structured logging, log file locations, usage logger, and the `/health` endpoints.

**Sources:** [cognee/modules/observability/__init__.py:1-82](), [cognee/modules/observability/trace_context.py:1-60]()

---

