<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 10 Observability · fetched 2026-11-22 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/cel/mod.rs](crates/agentgateway/src/cel/mod.rs)
- [crates/agentgateway/src/cel/tests.rs](crates/agentgateway/src/cel/tests.rs)
- [crates/agentgateway/src/cel/types.rs](crates/agentgateway/src/cel/types.rs)
- [crates/agentgateway/src/cel/types_test.rs](crates/agentgateway/src/cel/types_test.rs)
- [crates/agentgateway/src/http/transformation_cel.rs](crates/agentgateway/src/http/transformation_cel.rs)
- [crates/agentgateway/src/http/transformation_cel_tests.rs](crates/agentgateway/src/http/transformation_cel_tests.rs)
- [crates/agentgateway/src/telemetry/log.rs](crates/agentgateway/src/telemetry/log.rs)
- [crates/agentgateway/src/telemetry/trc.rs](crates/agentgateway/src/telemetry/trc.rs)
- [schema/README.md](schema/README.md)
- [schema/cel.json](schema/cel.json)
- [schema/cel.md](schema/cel.md)

</details>



Agentgateway provides comprehensive observability through metrics, distributed tracing, and structured logging. The telemetry system is designed to capture detailed information about request processing, LLM interactions, MCP operations, and TCP connections, with CEL-based customization for fields and filtering [crates/agentgateway/src/telemetry/log.rs:1-51](). This page serves as a high-level parent guide to the observability subsystem; for detailed technical specifications, refer to the child pages linked below.

---

## Observability Subsystems Overview

The observability architecture is divided into specialized subsystems handling real-time telemetry lifecycles, Prometheus metrics via `prometheus_client` integration [crates/agentgateway/src/telemetry/metrics.rs:40-44](), OpenTelemetry distributed tracing via `Tracer` [crates/agentgateway/src/telemetry/trc.rs:25-30](), CEL-expressed structured logs, persistent log storage backends [crates/agentgateway/src/telemetry/log.rs:142-203](), and runtime per-request debug tracing (`dtrace`) [crates/agentgateway/src/telemetry/log.rs:39]().

Title: "Observability Subsystem Architecture"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        A["Observability Subsystem"]
    end
    
    subgraph "Code_Entity_Space"
        B["Telemetry Architecture\nRequestLog\ncrates/agentgateway/src/telemetry/log.rs"]
        C["Metrics Collection\nMetrics & HTTPLabels\ncrates/agentgateway/src/telemetry/metrics.rs"]
        D["Distributed Tracing\nTracer & SharedSpanProcessor\ncrates/agentgateway/src/telemetry/trc.rs"]
        E["Structured Logging with CEL\nLoggingFields\ncrates/agentgateway/src/telemetry/trc.rs"]
        F["Log Storage Backends\ndatabase_llm_payload\ncrates/agentgateway/src/telemetry/log.rs"]
        G["Debug Tracing dtrace\ncrates/agentgateway/src/proxy/dtrace.rs"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```
Sources: [crates/agentgateway/src/telemetry/log.rs:1-203](), [crates/agentgateway/src/telemetry/trc.rs:22-44](), [crates/agentgateway/src/telemetry/metrics.rs:40-44]()

---

## 10.1 Telemetry Architecture

The telemetry architecture centers on the `RequestLog` structure, which accumulates data throughout request processing and emits it upon completion [crates/agentgateway/src/telemetry/log.rs:78-141](). The system uses RAII wrapper types and asynchronous log handlers to manage payloads (such as LLM token usage or response bodies) that arrive after the primary request path completes [crates/agentgateway/src/telemetry/log.rs:142-203]().

This design enables capturing rich, detailed telemetry in a request lifecycle including TCP connection details, HTTP semantics (via `HttpSemconvAttributes`), and payload capture for AI/LLM interactions [crates/agentgateway/src/telemetry/log.rs:67-141](). The RAII pattern ensures logs are finalized reliably on request completion or drop scenarios.

For detailed information on the request log lifecycle and drop patterns, see [Telemetry Architecture](#10.1).

Title: "Telemetry Lifecycle & RAII Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Ingress["Request Ingress"] --> Processing["Proxy & LLM Execution"] --> Completion["Response Completion"]
    end
    
    subgraph "Code_Entity_Space"
        HttpSemconvAttributes["HttpSemconvAttributes\ncrates/agentgateway/src/telemetry/log.rs"]
        database_llm_payload["database_llm_payload\ncrates/agentgateway/src/telemetry/log.rs"]
        RequestLog["RequestLog\ncrates/agentgateway/src/telemetry/log.rs"]
    end
    
    Ingress --> HttpSemconvAttributes
    Processing --> database_llm_payload
    Completion --> RequestLog
```
Sources: [crates/agentgateway/src/telemetry/log.rs:67-141](), [crates/agentgateway/src/telemetry/log.rs:142-203]()

---

## 10.2 Metrics Collection

Agentgateway exports Prometheus metrics covering HTTP requests, LLM token usage, MCP operations, and TCP connections using metric families managed via filtered registries [crates/agentgateway/src/telemetry/metrics.rs:40-44](). Metrics use strongly-typed label sets like `HTTPLabels`, `GenAILabels`, and `MCPCall` [crates/agentgateway/src/telemetry/metrics.rs:40-44]().

This design supports flexible, extensible metrics instrumentation supporting detailed breakdowns by route, backend, and request attributes. Metrics are exposed for scraping by Prometheus and visualized via Grafana dashboards.

For detailed metric definitions, label evaluation, and Grafana dashboard configurations, see [Metrics Collection](#10.2).

Title: "Metrics Collection Entity Mapping"
```mermaid
graph TB
    subgraph "Metrics_Code_Entities"
        HTTPLabels["HTTPLabels\ncrates/agentgateway/src/telemetry/metrics.rs"]
        GenAILabels["GenAILabels\ncrates/agentgateway/src/telemetry/metrics.rs"]
        MCPCall["MCPCall\ncrates/agentgateway/src/telemetry/metrics.rs"]
    end
    
    HTTPLabels --> GenAILabels
    GenAILabels --> MCPCall
```
Sources: [crates/agentgateway/src/telemetry/metrics.rs:40-44]()

---

## 10.3 Distributed Tracing

Distributed tracing integrates with OpenTelemetry using the `Tracer` type which encapsulates the tracer provider and span processing logic [crates/agentgateway/src/telemetry/trc.rs:25-30](). Span export is managed via a `SharedSpanProcessor` wrapper around OpenTelemetry span processors [crates/agentgateway/src/telemetry/trc.rs:43-59](). The system supports trace context propagation with `TraceParent` identifiers [crates/agentgateway/src/telemetry/trc.rs:18]().

Trace export filtering is performed with CEL expressions via `should_export_span()`, allowing selective tracing of requests based on dynamic request attributes or sampling [crates/agentgateway/src/telemetry/trc.rs:36-41]().

For configuration, OTLP exporter setup, and example usage (including Datadog), see [Distributed Tracing](#10.3).

Title: "Tracing Execution Flow"
```mermaid
graph LR
    subgraph "Tracing_Code_Entities"
        TraceParent["TraceParent\ncrates/agentgateway/src/telemetry/trc.rs"]
        Tracer["Tracer\ncrates/agentgateway/src/telemetry/trc.rs"]
        SharedSpanProcessor["SharedSpanProcessor\ncrates/agentgateway/src/telemetry/trc.rs"]
    end
    
    TraceParent --> Tracer
    Tracer --> SharedSpanProcessor
```
Sources: [crates/agentgateway/src/telemetry/trc.rs:18-59](), [crates/agentgateway/src/telemetry/trc.rs:36-41]()

---

## 10.4 Structured Logging with CEL

Structured logging leverages CEL (Common Expression Language) to filter and enrich logs with dynamic expressions and custom fields. Logs embed a rich context from request and proxy data, accessible as CEL variables such as `request`, `response`, `proxy`, and `llm` contexts [crates/agentgateway/src/cel/types.rs:40-87](). This context enables precise log filtering and formatting decisions.

The logging subsystem uses `LoggingFields` and execution context builders to evaluate log expressions and serialize output in structured formats [crates/agentgateway/src/cel/mod.rs:39-78](). Custom field extraction and CEL-based evaluations are integral for log control and observability insight.

For CEL log filtering rules, expression schemas, and log output customization, see [Structured Logging with CEL](#10.4).

Title: "Structured Logging Flow"
```mermaid
graph TB
    subgraph "Logging_Code_Entities"
        LoggingFields["LoggingFields\ncrates/agentgateway/src/telemetry/trc.rs"]
        RequestLog["RequestLog\ncrates/agentgateway/src/telemetry/log.rs"]
    end
    
    RequestLog --> LoggingFields
```
Sources: [crates/agentgateway/src/cel/types.rs:40-87](), [crates/cel/mod.rs:39-78]()

---

## 10.5 Log Storage Backends

Agentgateway supports persisting request logs to SQLite or Postgres databases, enabling a historical and queryable log store used by the Web UI log viewer and audit tooling [crates/agentgateway/src/telemetry/log.rs:142-203](). The persistence subsystem implements conversion routines like `database_llm_payload` that transform in-memory LLM data to storable JSON payloads [crates/agentgateway/src/telemetry/log.rs:142-203]().

These backends provide migration support and schema synchronization for reliable log storage and retrieval, facilitating long-term observability pipelines.

For backend configuration, schema details, and storage options, see [Log Storage Backends](#10.5).

Title: "Log Storage Architecture"
```mermaid
graph TB
    subgraph "Storage_Code_Entities"
        StoredRequestLogPayload["StoredRequestLogPayload\ncrates/agentgateway/src/telemetry/log.rs"]
        database_llm_payload["database_llm_payload\ncrates/agentgateway/src/telemetry/log.rs"]
    end
    
    database_llm_payload --> StoredRequestLogPayload
```
Sources: [crates/agentgateway/src/telemetry/log.rs:142-203]()

---

## 10.6 Debug Tracing (dtrace)

For advanced operational debugging, agentgateway provides runtime per-request debug tracing (`dtrace`) [crates/agentgateway/src/telemetry/log.rs:39](). This facility integrates with LLM and proxy components to collect detailed execution flows and event streams for diagnostic purposes. Traces can be streamed over Server-Sent Events (SSE) and controlled via management tooling [crates/agentgateway/src/telemetry/log.rs:39]().

This approach empowers interactive, fine-grained observability and fault analysis during development and production support.

For usage instructions and CLI references, see [Debug Tracing (dtrace)](#10.6).

Title: "Debug Tracing Flow"
```mermaid
graph LR
    subgraph "DTrace_Code_Entities"
        dtrace["dtrace\ncrates/agentgateway/src/proxy/dtrace.rs"]
    end
    
    dtrace --> dtrace
```
Sources: [crates/agentgateway/src/telemetry/log.rs:39]()

---

