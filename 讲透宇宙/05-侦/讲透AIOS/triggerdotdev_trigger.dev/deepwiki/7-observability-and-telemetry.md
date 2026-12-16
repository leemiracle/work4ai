<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 7 Observability and Telemetry · fetched 2026-11-16 -->

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/presenters/v3/liveTailGate.ts](apps/webapp/app/presenters/v3/liveTailGate.ts)
- [apps/webapp/app/routes/otel.v1.logs.ts](apps/webapp/app/routes/otel.v1.logs.ts)
- [apps/webapp/app/routes/otel.v1.metrics.ts](apps/webapp/app/routes/otel.v1.metrics.ts)
- [apps/webapp/app/routes/otel.v1.traces.ts](apps/webapp/app/routes/otel.v1.traces.ts)
- [apps/webapp/app/services/clickhouse/clickhouseFactory.server.ts](apps/webapp/app/services/clickhouse/clickhouseFactory.server.ts)
- [apps/webapp/app/v3/otlpExporter.server.ts](apps/webapp/app/v3/otlpExporter.server.ts)
- [apps/webapp/test/clickhouseEventRepositoryReaderLimits.test.ts](apps/webapp/test/clickhouseEventRepositoryReaderLimits.test.ts)
- [apps/webapp/test/clickhouseFactory.test.ts](apps/webapp/test/clickhouseFactory.test.ts)
- [apps/webapp/test/liveTailGate.test.ts](apps/webapp/test/liveTailGate.test.ts)
- [internal-packages/clickhouse/src/readerSettings.test.ts](internal-packages/clickhouse/src/readerSettings.test.ts)

</details>



## Purpose and scope

This page gives a high-level map of Trigger.dev’s observability infrastructure and how OTLP traces, logs, and metrics enter the webapp. It focuses on the ingestion routes and `OTLPExporter` behavior visible in the codebase; the child pages cover the other observability topics in detail [apps/webapp/app/routes/otel.v1.traces.ts:1-52](), [apps/webapp/app/routes/otel.v1.logs.ts:1-52](), [apps/webapp/app/routes/otel.v1.metrics.ts:1-56](), [apps/webapp/app/v3/otlpExporter.server.ts:60-101]().

For execution lifecycle context, see [Task Execution Engine](#4). For dashboard run visualization, see [Run Monitoring and Visualization](#6.4).

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:1-52](), [apps/webapp/app/routes/otel.v1.logs.ts:1-52](), [apps/webapp/app/routes/otel.v1.metrics.ts:1-56](), [apps/webapp/app/v3/otlpExporter.server.ts:60-101]()

## Architecture Overview

The webapp exposes separate OTLP routes for traces, logs, and metrics. Each route accepts JSON or protobuf requests and delegates processing to `OTLPExporter`. The exporter converts trace and log data into creatable events and metric data into ClickHouse rows; the repository and query layers are covered in the child pages [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:110-164]().

For details, see [OTLP Ingestion Pipeline](#7.1), [Event Repository Architecture](#7.2), and [Trace and Span Management](#7.3).

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:110-164]()

### OTLP routes and processing

| Signal | Route file | Exporter method |
|---|---|---|
| Traces | `otel.v1.traces.ts` | `exportTraces` |
| Logs | `otel.v1.logs.ts` | `exportLogs` |
| Metrics | `otel.v1.metrics.ts` | `exportMetrics` |

The routes accept `application/json` and `application/x-protobuf`; protobuf requests are decoded and encoded in the route unless the configured raw-transform worker-pool path is enabled [apps/webapp/app/routes/otel.v1.traces.ts:9-40](), [apps/webapp/app/routes/otel.v1.logs.ts:9-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:11-45]().

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:9-40](), [apps/webapp/app/routes/otel.v1.logs.ts:9-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:11-45]()

**Diagram: OTLP route names mapped to exporter code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        TraceSignal["Trace export"]
        LogSignal["Log export"]
        MetricSignal["Metric export"]
    end
    subgraph CodeEntities["Code Entity Space"]
        TraceRoute["otel.v1.traces.ts"]
        LogRoute["otel.v1.logs.ts"]
        MetricRoute["otel.v1.metrics.ts"]
        ExportTraces["OTLPExporter.exportTraces"]
        ExportLogs["OTLPExporter.exportLogs"]
        ExportMetrics["OTLPExporter.exportMetrics"]
    end
    TraceSignal --> TraceRoute --> ExportTraces
    LogSignal --> LogRoute --> ExportLogs
    MetricSignal --> MetricRoute --> ExportMetrics
```

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:110-164]()

### Exporter responsibilities

`OTLPExporter` creates ingestion instruments for request counts, received bytes, duration, produced events, and produced metric rows. Its trace path converts resource spans into events and exports them; its metrics path converts resource metrics into rows and exports non-empty batches [apps/webapp/app/v3/otlpExporter.server.ts:60-100](), [apps/webapp/app/v3/otlpExporter.server.ts:110-163]().

The exporter is configured to use a transform worker pool for raw requests when enabled; the route handlers select that path for protobuf payloads. For detailed decoding, conversion, and storage behavior, see [OTLP Ingestion Pipeline](#7.1) [apps/webapp/app/v3/otlpExporter.server.ts:41-50](), [apps/webapp/app/routes/otel.v1.traces.ts:17-28](), [apps/webapp/app/routes/otel.v1.logs.ts:17-28](), [apps/webapp/app/routes/otel.v1.metrics.ts:20-33]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:41-50](), [apps/webapp/app/v3/otlpExporter.server.ts:60-100](), [apps/webapp/app/v3/otlpExporter.server.ts:110-163](), [apps/webapp/app/routes/otel.v1.traces.ts:17-28](), [apps/webapp/app/routes/otel.v1.logs.ts:17-28](), [apps/webapp/app/routes/otel.v1.metrics.ts:20-33]()

**Diagram: Exporter conversions mapped to code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        TraceEvents["Trace data to events"]
        LogEvents["Log data to events"]
        MetricRows["Metric data to ClickHouse rows"]
        IngestStats["Ingestion counters and duration"]
    end
    subgraph CodeEntities["Code Entity Space"]
        ConvertSpans["convertSpansToCreateableEvents"]
        ConvertLogs["convertLogsToCreateableEvents"]
        ConvertMetrics["convertMetricsToClickhouseRows"]
        ExportEvents["OTLPExporter.#exportEvents"]
        ExportMetricRows["OTLPExporter.#exportMetricRows"]
        Instruments["ingest.requests / ingest.bytes / ingest.duration"]
    end
    TraceEvents --> ConvertSpans --> ExportEvents
    LogEvents --> ConvertLogs --> ExportEvents
    MetricRows --> ConvertMetrics --> ExportMetricRows
    IngestStats --> Instruments
```

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:67-100](), [apps/webapp/app/v3/otlpExporter.server.ts:110-163]()

## 7.1. OTLP Ingestion Pipeline

The OTLP routes accept JSON or protobuf payloads for traces, logs, and metrics and dispatch them to the corresponding `OTLPExporter` method. Raw protobuf requests can use the worker-pool path when `otlpTransformWorkerPoolEnabled` is enabled; otherwise the route decodes the request before calling the exporter [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:41-50]().

For details, see [OTLP Ingestion Pipeline](#7.1).

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:41-50]()

## 7.2. Event Repository Architecture

The exporter imports the event repository instance and its repository types, and uses the configured default event store when converting spans. Repository implementations, storage routing, and flush scheduling are documented in [Event Repository Architecture](#7.2) [apps/webapp/app/v3/otlpExporter.server.ts:18-23](), [apps/webapp/app/v3/otlpExporter.server.ts:116-123]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:18-23](), [apps/webapp/app/v3/otlpExporter.server.ts:116-123]()

## 7.3. Trace and Span Management

The trace export path converts resource spans into creatable events, exports those events, and records an event count on the ingestion span. Trace storage, span linkage, export, and visualization are covered in [Trace and Span Management](#7.3) [apps/webapp/app/v3/otlpExporter.server.ts:110-137]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:110-137]()

## 7.4. Logging System

The logs route delegates JSON and protobuf log requests to `OTLPExporter.exportLogs`. Structured logging, filtering, log search, and Sentry integration are covered in [Logging System](#7.4) [apps/webapp/app/routes/otel.v1.logs.ts:6-40]().

Sources: [apps/webapp/app/routes/otel.v1.logs.ts:6-40]()

## 7.5. Metrics Collection

The exporter converts OTLP resource metrics into ClickHouse metric rows, writes them when the conversion produces rows, and records the number produced. Other process and runtime metrics, aggregation, and the metrics-pipeline package are covered in [Metrics Collection](#7.5) [apps/webapp/app/v3/otlpExporter.server.ts:140-163]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:140-163]()

## 7.6. Error Tracking and Monitoring

Error grouping, alert channels, Sentry integration, and monitoring dashboards are covered in [Error Tracking and Monitoring](#7.6) [apps/webapp/app/routes/otel.v1.traces.ts:47-50]().

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:47-50]()

## 7.7. TSQL Query Engine

TSQL parsing, query editing, and chart visualization are covered in [TSQL Query Engine](#7.7) [apps/webapp/app/v3/otlpExporter.server.ts:18-23]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:18-23]()

## 7.8. AI Metrics and LLM Model Catalog

The exporter imports `llmPricingRegistry` and pricing-readiness/reload helpers. AI span details, prompt management, model pricing, and cost tracking are covered in [AI Metrics and LLM Model Catalog](#7.8) [apps/webapp/app/v3/otlpExporter.server.ts:35-39]().

Sources: [apps/webapp/app/v3/otlpExporter.server.ts:35-39]()

## 7.9. Observability Map and Route Coverage

The checks, scoring model, and CI integration for route coverage are covered in [Observability Map and Route Coverage](#7.9) [apps/webapp/app/routes/otel.v1.traces.ts:6-8]().

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:6-8]()

## Summary

The observable entry point shown here is the webapp’s set of OTLP signal routes. Those handlers select JSON or protobuf processing and call `OTLPExporter`; the exporter transforms traces, logs, and metrics and records ingestion measurements. The child pages describe the storage, query, presentation, and monitoring systems beyond this ingestion boundary [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:60-100](), [apps/webapp/app/v3/otlpExporter.server.ts:110-163]().

Sources: [apps/webapp/app/routes/otel.v1.traces.ts:6-40](), [apps/webapp/app/routes/otel.v1.logs.ts:6-40](), [apps/webapp/app/routes/otel.v1.metrics.ts:9-45](), [apps/webapp/app/v3/otlpExporter.server.ts:60-100](), [apps/webapp/app/v3/otlpExporter.server.ts:110-163]()

---

