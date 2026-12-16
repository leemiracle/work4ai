<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 7 Tracing and Observability · fetched 2026-11-13 -->

# Tracing and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/clint/src/clint/rules/forbidden_deprecation_warning.py](dev/clint/src/clint/rules/forbidden_deprecation_warning.py)
- [dev/clint/tests/rules/test_forbidden_deprecation_warning.py](dev/clint/tests/rules/test_forbidden_deprecation_warning.py)
- [mlflow/entities/assessment.py](mlflow/entities/assessment.py)
- [mlflow/entities/assessment_error.py](mlflow/entities/assessment_error.py)
- [mlflow/entities/assessment_source.py](mlflow/entities/assessment_source.py)
- [mlflow/entities/span.py](mlflow/entities/span.py)
- [mlflow/entities/span_event.py](mlflow/entities/span_event.py)
- [mlflow/entities/span_status.py](mlflow/entities/span_status.py)
- [mlflow/entities/trace.py](mlflow/entities/trace.py)
- [mlflow/entities/trace_data.py](mlflow/entities/trace_data.py)
- [mlflow/entities/trace_info.py](mlflow/entities/trace_info.py)
- [mlflow/entities/trace_status.py](mlflow/entities/trace_status.py)
- [mlflow/genai/utils/display_utils.py](mlflow/genai/utils/display_utils.py)
- [mlflow/java/client/src/main/java/org/mlflow/api/proto/Assessments.java](mlflow/java/client/src/main/java/org/mlflow/api/proto/Assessments.java)
- [mlflow/models/__init__.py](mlflow/models/__init__.py)
- [mlflow/models/dependencies_schemas.py](mlflow/models/dependencies_schemas.py)
- [mlflow/protos/assessments.proto](mlflow/protos/assessments.proto)
- [mlflow/protos/assessments_pb2.py](mlflow/protos/assessments_pb2.py)
- [mlflow/pyfunc/context.py](mlflow/pyfunc/context.py)
- [mlflow/tracing/assessment.py](mlflow/tracing/assessment.py)
- [mlflow/tracing/client.py](mlflow/tracing/client.py)
- [mlflow/tracing/constant.py](mlflow/tracing/constant.py)
- [mlflow/tracing/destination.py](mlflow/tracing/destination.py)
- [mlflow/tracing/export/inference_table.py](mlflow/tracing/export/inference_table.py)
- [mlflow/tracing/export/mlflow_v3.py](mlflow/tracing/export/mlflow_v3.py)
- [mlflow/tracing/fluent.py](mlflow/tracing/fluent.py)
- [mlflow/tracing/processor/base_mlflow.py](mlflow/tracing/processor/base_mlflow.py)
- [mlflow/tracing/processor/inference_table.py](mlflow/tracing/processor/inference_table.py)
- [mlflow/tracing/processor/mlflow_v3.py](mlflow/tracing/processor/mlflow_v3.py)
- [mlflow/tracing/provider.py](mlflow/tracing/provider.py)
- [mlflow/tracing/trace_manager.py](mlflow/tracing/trace_manager.py)
- [mlflow/tracing/utils/__init__.py](mlflow/tracing/utils/__init__.py)
- [mlflow/tracing/utils/warning.py](mlflow/tracing/utils/warning.py)
- [tests/entities/test_assessment.py](tests/entities/test_assessment.py)
- [tests/entities/test_assessment_source.py](tests/entities/test_assessment_source.py)
- [tests/entities/test_span.py](tests/entities/test_span.py)
- [tests/entities/test_span_auto_extract_attachments.py](tests/entities/test_span_auto_extract_attachments.py)
- [tests/entities/test_span_event.py](tests/entities/test_span_event.py)
- [tests/entities/test_span_status.py](tests/entities/test_span_status.py)
- [tests/entities/test_trace.py](tests/entities/test_trace.py)
- [tests/entities/test_trace_data.py](tests/entities/test_trace_data.py)
- [tests/entities/test_trace_info.py](tests/entities/test_trace_info.py)
- [tests/genai/utils/test_display_utils.py](tests/genai/utils/test_display_utils.py)
- [tests/models/test_dependencies_schema.py](tests/models/test_dependencies_schema.py)
- [tests/tracing/export/test_inference_table_exporter.py](tests/tracing/export/test_inference_table_exporter.py)
- [tests/tracing/export/test_mlflow_v3_exporter.py](tests/tracing/export/test_mlflow_v3_exporter.py)
- [tests/tracing/helper.py](tests/tracing/helper.py)
- [tests/tracing/processor/test_inference_table_processor.py](tests/tracing/processor/test_inference_table_processor.py)
- [tests/tracing/processor/test_mlflow_v3_processor.py](tests/tracing/processor/test_mlflow_v3_processor.py)
- [tests/tracing/test_assessment.py](tests/tracing/test_assessment.py)
- [tests/tracing/test_fluent.py](tests/tracing/test_fluent.py)
- [tests/tracing/test_provider.py](tests/tracing/test_provider.py)
- [tests/tracing/test_trace_manager.py](tests/tracing/test_trace_manager.py)
- [tests/tracing/test_tracing_client.py](tests/tracing/test_tracing_client.py)
- [tests/tracing/utils/test_utils.py](tests/tracing/utils/test_utils.py)

</details>



## Purpose and Scope

This document covers MLflow's tracing and observability system, which captures execution flows of ML applications—particularly large language model (LLM) based applications—as **traces** composed of **spans**. The tracing system builds on the OpenTelemetry framework but extends it with MLflow-specific abstractions that support detailed ML-related metadata, handle non-JSON-serializable types, and integrate deeply with the MLflow platform.

This page serves as a high-level parent overview. Detailed mechanics and internals are covered in these child pages:

- **Tracing Architecture**: Explores the core APIs including `@mlflow.trace` decorator, `start_span`, `LiveSpan`, `Trace`, `TraceInfo`, `InMemoryTraceManager`, span types, assessments, and IPython display handlers. See [Tracing Architecture](#7.1).
- **OpenTelemetry Integration**: Covers the setup and configuration of the tracer provider, sampling strategies, OTLP export pipeline, the `otel_api.py` bridge, attribute translation layers, and interoperability with third-party OTel frameworks. See [OpenTelemetry Integration](#7.2).
- **Trace Processors and Exporters**: Documents span processors, exporters, destination configuration, async logging, span batching, trace rollups/archival, and attachment management. See [Trace Processors and Exporters](#7.3).
- **LangChain Tracing Integration**: Details integration with LangChain framework using `MlflowLangchainTracer`, span-with-token capture, parent resolution logic, multimodal audio normalization, and streaming token capture. See [LangChain Tracing Integration](#7.4).
- **Traces UI and Issue Detection**: Describes the web UI components for trace visualization including `TracesV3/V4`, GenAI traces table, ModelTraceExplorer, ExperimentGenAIOverviewPage, and automated issue detection capabilities. See [Traces UI and Issue Detection](#7.5).
- **TypeScript Tracing SDK**: Documents the `libs/typescript` monorepo containing `@mlflow/core` tracing API (`init`, `trace`, `startSpan`), third-party AI integration packages (openai, anthropic, gemini, vercel, claude-code, codex, opencode, qwen-code), build/test tooling, and npm publishing. See [TypeScript Tracing SDK](#7.6).

Sources: [mlflow/tracing/fluent.py:123-198](), [mlflow/tracing/provider.py:90-152]()

---

## Architecture Overview

MLflow's tracing system is architected with layered concerns enabling flexible instrumentation, efficient processing, and extensible export to multiple storage destinations.

### Layered System Components

```mermaid
graph TB
    subgraph "InstrumentationLayer"
        TraceDecorator["@mlflow.trace decorator<br/>[mlflow/tracing/fluent.py:123]"]
        StartSpan["mlflow.start_span context manager<br/>[mlflow/tracing/fluent.py:532]"]
    end
    
    subgraph "OpenTelemetryBridge"
        TracerWrapper["_TracerProviderWrapper for OTel<br/>[mlflow/tracing/provider.py:121]"]
        OTelTracer["OpenTelemetry TracerProvider instance"]
        Sampler["_MlflowSampler for sampling decisions<br/>[mlflow/tracing/sampling.py:47]"]
        IdGen["_IsolatedRandomIdGenerator<br/>[mlflow/tracing/provider.py:90]"]
    end
    
    subgraph "ProcessingLayer"
        TraceManager["InMemoryTraceManager (Caching)<br/>[mlflow/tracing/trace_manager.py:45]"]
        V3Processor["MlflowV3SpanProcessor (Batch Processor)<br/>[mlflow/tracing/processor/mlflow_v3.py:31]"]
        InfTableProcessor["InferenceTableSpanProcessor (Serving Buffer)<br/>[mlflow/tracing/processor/inference_table.py:30]"]
        UCTableProcessor["DatabricksUCTableSpanProcessor<br/>[mlflow/tracing/processor/uc_table.py:33]"]
    end
    
    subgraph "ExportLayer"
        V3Exporter["MlflowV3SpanExporter (Logs spans via TracingClient)<br/>[mlflow/tracing/export/mlflow_v3.py:77]"]
        InfTableExporter["InferenceTableExporter (Exports to Serving Buffer)<br/>[mlflow/tracing/export/inference_table.py:25]"]
        UCExporter["DatabricksUCTableSpanExporter (Exports to UC Tables)<br/>[mlflow/tracing/export/uc_table.py]"]
    end
    
    subgraph "StorageDestinations"
        MLflowExp["MLflow Experiment Storage (TrackingStore)"]
        InfTable["Inference Table buffer (TTLCache)"]
        UCTable["Unity Catalog Tables (DatabricksTracingRestStore)"]
    end
    
    TraceDecorator --> TracerWrapper
    StartSpan --> TracerWrapper
    
    TracerWrapper --> OTelTracer
    TracerWrapper --> Sampler
    TracerWrapper --> IdGen
    
    OTelTracer --> TraceManager
    OTelTracer --> V3Processor
    OTelTracer --> InfTableProcessor
    OTelTracer --> UCTableProcessor
    
    V3Processor --> V3Exporter
    InfTableProcessor --> InfTableExporter
    UCTableProcessor --> UCExporter
    
    V3Exporter --> MLflowExp
    InfTableExporter --> InfTable
    UCExporter --> UCTable
```

This structure highlights:

- **Instrumentation Layer**: User APIs (`@mlflow.trace`, `start_span`) for marking code regions to trace [mlflow/tracing/fluent.py:123-133]().
- **OpenTelemetry Bridge**: MLflow-controlled tracer provider instances and ID generators ensure isolation and reliability [mlflow/tracing/provider.py:90-121]().
- **Processing Layer**: Multiple span processors manage buffering, transformation, and routing [mlflow/tracing/processor/mlflow_v3.py:31-36]().
- **Export Layer**: Exporters send trace data to MLflow backend, inference tables, or Unity Catalog tables [mlflow/tracing/export/mlflow_v3.py:77-81]().
- **Storage Destinations**: Trace storage varies by use case, supporting experiment tracking, serving, and unified catalogs [mlflow/tracing/client.py:79-112]().

Sources: [mlflow/tracing/fluent.py:123-133](), [mlflow/tracing/provider.py:90-182](), [mlflow/tracing/processor/inference_table.py:30-35](), [mlflow/tracing/export/inference_table.py:25-30](), [mlflow/entities/trace_location.py:28-32](), [mlflow/tracing/export/mlflow_v3.py:77-81]()

---

## Core Concepts

### Traces and Spans Overview

| Term        | Description                                                  | Key Class / API                           |
|-------------|--------------------------------------------------------------|------------------------------------------|
| **Trace**   | Complete execution flow, identified by unique trace ID, containing metadata and spans. | `Trace` [mlflow/entities/trace.py:26-35]() |
| **TraceInfo** | Metadata including trace ID, provenance, timestamps, and state. | `TraceInfo` [mlflow/entities/trace_info.py:20-44]() |
| **TraceData** | Data container holding spans and request/response payloads. | `TraceData` [mlflow/entities/trace_data.py:11-20]() |
| **Span**    | Immutable, finished unit of work within a trace.             | `Span` [mlflow/entities/span.py:120-135]() |
| **LiveSpan** | Mutable span during trace lifecycle for updates and instrumentation. | `LiveSpan` [mlflow/entities/span.py:87-130]() |
| **NoOpSpan** | No-operation span for disabled or no-trace scenarios.       | `NoOpSpan` [mlflow/entities/span.py:84-94]() |

Spans are classified by **span types** defined in `SpanType` such as:

- `LLM`, `CHAIN`, `AGENT`, `TOOL`, `CHAT_MODEL`, `RETRIEVER`, `PARSER`, `EMBEDDING`, `RERANKER`, `MEMORY`, `WORKFLOW`, `TASK`, `GUARDRAIL`, `EVALUATOR`, `UNKNOWN` [mlflow/entities/span.py:73-93]().

These types enable semantic grouping and visualization tailored to ML workflows.

### Entity Relationship Diagram of Core Trace Classes

```mermaid
classDiagram
    class Trace {
        +TraceInfo info
        +TraceData data
        +to_json()
    }
    class TraceInfo {
        +str trace_id
        +TraceLocation trace_location
        +TraceState state
        +dict tags
    }
    class TraceData {
        +list spans
        +str request
        +str response
    }
    class LiveSpan {
        +OTelSpan _span
        +set_inputs()
        +set_outputs()
        +end()
    }
    class Span {
        +OTelReadableSpan _span
        +str span_id
        +str parent_id
    }

    Trace *-- TraceInfo : contains
    Trace *-- TraceData : contains
    TraceData o-- Span : holds
    LiveSpan ..> Span : via create_mlflow_span()
    Span --|> OTelReadableSpan : wraps OTel span
```

This diagram shows `Trace` aggregates metadata (`TraceInfo`) and span data (`TraceData`). `LiveSpan` derives from `Span` but supports mutability during execution. All span representations wrap underlying OpenTelemetry span objects [mlflow/entities/span.py:95-135]().

Sources: [mlflow/entities/trace.py:26-45](), [mlflow/entities/trace_data.py:11-25](), [mlflow/entities/span.py:73-135]()

---

## Fluent API and Instrumentation

### `@mlflow.trace` Decorator

The primary user-facing instrumentation feature is the `@mlflow.trace` decorator. It transparently:

- Wraps functions (sync, async, generator, and async generator) [mlflow/tracing/fluent.py:181-197]().
- Creates a new span with customizable name, span type (defaulting to `UNKNOWN`), and attributes [mlflow/tracing/fluent.py:95-136]().
- Captures input arguments (excluding `self` and `cls`), outputs, and exceptions [mlflow/tracing/utils/__init__.py:45-64]().
- Sets span status to `ERROR` on exceptions with message and stacktrace captured [mlflow/tracing/fluent.py:145]().
- Supports defining output reducers to aggregate generator outputs [mlflow/tracing/fluent.py:101]().

Example usage:

```python
import mlflow
from mlflow.entities import SpanType

@mlflow.trace(name="add", span_type=SpanType.TOOL)
def add(x, y):
    return x + y
```

For deep technical details and examples, see the [Tracing Architecture](#7.1) page.

Sources: [mlflow/tracing/fluent.py:123-198](), [mlflow/tracing/utils/__init__.py:45-64]()

---

## OpenTelemetry and Processing Pipeline

### Tracer Provider and ID Generation

MLflow manages OpenTelemetry tracer providers using `_TracerProviderWrapper` which:

- By default instantiates an **isolated tracer provider** isolated from other OTel users in the environment, avoiding interference [mlflow/tracing/provider.py:121-128]().
- Optionally uses the global OTel tracer provider when `MLFLOW_USE_DEFAULT_TRACER_PROVIDER` is enabled [mlflow/tracing/provider.py:145-147]().
- Uses `_IsolatedRandomIdGenerator` to produce span and trace IDs from a private random instance, ensuring IDs are robust to user code reseeding and multiprocessing forks [mlflow/tracing/provider.py:90-119]().

### Span Processing and Export

Spans are processed in real-time or batched fashion through multiple processors:

- `InMemoryTraceManager`: caches spans and traces, supporting immediate retrieval and search [mlflow/tracing/trace_manager.py:45-50]().
- `MlflowV3SpanProcessor`: batch processor exporting the V3 trace schema to MLflow backend using `MlflowV3SpanExporter` [mlflow/tracing/processor/mlflow_v3.py:31-36]().
- `InferenceTableSpanProcessor`: handles spans destined for serving inference buffers leveraging `InferenceTableSpanExporter` [mlflow/tracing/processor/inference_table.py:30-35]().
- `DatabricksUCTableSpanProcessor`: specialized processor exporting span data to Unity Catalog tables on Databricks environments [mlflow/tracing/processor/uc_table.py:33-38]().

For further technical details, see [OpenTelemetry Integration](#7.2) and [Trace Processors and Exporters](#7.3).

Sources: [mlflow/tracing/provider.py:90-182](), [mlflow/tracing/processor/inference_table.py:30-35](), [mlflow/tracing/export/mlflow_v3.py:77-81]()

---

## Framework Integrations and Trace UI

### LangChain Integration

MLflow integrates seamlessly with LangChain through `MlflowLangchainTracer`. For details, see [LangChain Tracing Integration](#7.4).

### Traces UI and Automated Issue Detection

MLflow provides a web-based UI to explore trace data, including TracesV3/V4, GenAI trace tables, `ModelTraceExplorer`, and automated issue detection pipelines. For details, see [Traces UI and Issue Detection](#7.5).

Sources: [mlflow/tracing/export/mlflow_v3.py:77-81]()

---

