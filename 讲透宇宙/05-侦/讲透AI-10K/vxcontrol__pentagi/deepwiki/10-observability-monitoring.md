<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 10 Observability & Monitoring · fetched 2026-11-19 -->

# Observability & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/observability/obs.go](backend/pkg/observability/obs.go)
- [backend/pkg/observability/obs_test.go](backend/pkg/observability/obs_test.go)

</details>



## Purpose and Scope

This document provides an overview of PentAGI's comprehensive observability and monitoring infrastructure, which tracks system behavior, LLM interactions, performance metrics, and operational health across all components. The observability stack enables detailed analysis of AI agent execution, cost tracking, performance debugging, and system health monitoring.

For specific implementation details, see:
- **LLM-specific tracing and analytics**: [Langfuse LLM Analytics](#10.1) — Explains the integration with Langfuse for tracing agent chains, retrievers, and token costs.
- **System metrics and distributed tracing**: [OpenTelemetry & Metrics Stack](#10.2) — Documents the OTEL Collector, VictoriaMetrics, and Grafana dashboards for infrastructure monitoring.
- **Usage Analytics & Cost Tracking**: [Usage Analytics & Cost Tracking](#10.3) — Details how token usage and provider costs are aggregated and reported.

Sources: [backend/pkg/observability/obs.go:80-123]()

## Architecture Overview

PentAGI implements a multi-layered observability architecture combining LLM-specific analytics with traditional infrastructure monitoring via OpenTelemetry. The system captures three primary data streams: LLM interactions (prompts, completions, reasoning), application metrics (latency, throughput, resource usage), and system logs (errors, warnings, debug traces).

### Observability Data Flow

The following diagram bridges the high-level observability concepts to the specific code entities responsible for data generation and collection.

```mermaid
graph TB
    subgraph "Application Layer (Code Entity Space)"
        Observer["Observer Instance<br/>backend/pkg/observability/obs.go"]
        InitObs["InitObserver()<br/>backend/pkg/observability/obs.go"]
    end
    
    subgraph "Observability Abstraction"
        ObserverInt["Observability Interface<br/>backend/pkg/observability/obs.go"]
        Tracer["Tracer Interface<br/>backend/pkg/observability/obs.go"]
        Meter["Meter Interface<br/>backend/pkg/observability/obs.go"]
        LangfuseInf["Langfuse Interface<br/>backend/pkg/observability/obs.go"]
    end
    
    subgraph "Export & Collection"
        TelemetryClient["Telemetry Client<br/>backend/pkg/observability/obs.go"]
        LangfuseClient["Langfuse Client<br/>backend/pkg/observability/obs.go"]
    end
    
    InitObs --> Observer
    Observer --> ObserverInt
    ObserverInt --> Tracer
    ObserverInt --> Meter
    ObserverInt --> LangfuseInf
    
    Tracer --> TelemetryClient
    Meter --> TelemetryClient
    LangfuseInf --> LangfuseClient
```

Sources: [backend/pkg/observability/obs.go:80-143]()

## Observability Stack Components

### Core Components

The system relies on a set of specialized backends to handle different telemetry types. The observer orchestrates logging, tracing, and metrics collection through a unified interface definition [backend/pkg/observability/obs.go:80-88]().

| Component | Purpose | Implementation | Default Port |
|-----------|---------|-----------------|--------------|
| **Langfuse** | LLM tracing, prompt versioning, and cost analytics | `Langfuse` interface | 3000, 4000 |
| **OpenTelemetry** | Unified collection of traces, metrics, and logs | `Tracer`, `Meter`, `Collector` | 8148 |
| **VictoriaMetrics** | High-performance storage for time-series metrics | TSDB | - |
| **Grafana** | Centralized dashboard for infrastructure metrics | Visualization | 3000 |
| **Jaeger** | Distributed tracing backend for request flow visualization | Tracing Backend | - |

### Deployment Configuration

The observability stack is modular and managed via Docker Compose profiles. Users can enable specific monitoring profiles for local or production deployments, initializing telemetry sinks through `InitObserver` [backend/pkg/observability/obs.go:149-189]().

Sources: [backend/pkg/observability/obs.go:80-88](), [backend/pkg/observability/obs.go:149-189]()

## Integration Points

### Observer Pattern Implementation

PentAGI uses a unified `Observability` interface in `backend/pkg/observability/obs.go` that combines `Meter`, `Tracer`, `Collector`, and `Langfuse` capabilities [backend/pkg/observability/obs.go:80-88](). This interface is initialized via `InitObserver`, which sets up global OpenTelemetry providers and the Langfuse observer [backend/pkg/observability/obs.go:149-189]().

```mermaid
graph LR
    subgraph "Instrumentation Points"
        Agent["Agent Logic"]
        Tool["Tool Execution"]
        API["API Requests"]
    end

    subgraph "Observability Interface"
        NewSpan["NewSpan()"]
        NewObs["NewObservation()"]
        Meter["Meter Providers"]
    end

    Agent --> NewObs
    Tool --> NewSpan
    API --> NewSpan

    NewObs --> Langfuse["Langfuse Ingestion"]
    NewSpan --> OTEL["OTLP Exporter"]
```

### Context Management

The system tracks observations through Go's `context.Context`. 
- **OTEL Tracing**: Spans are managed via `NewSpan` and `NewSpanWithParent`, allowing distributed tracing across service boundaries [backend/pkg/observability/obs.go:95-103]().
- **Langfuse Tracing**: Observations are instantiated via `NewObservation` to capture agent and tool execution metadata [backend/pkg/observability/obs.go:90-92]().
- **Graceful Shutdown**: The observer provides `Flush`, `Drain`, and `Shutdown` methods to ensure all buffered telemetry is safely exported before process termination [backend/pkg/observability/obs.go:81-83]().

Sources: [backend/pkg/observability/obs.go:80-123](), [backend/pkg/observability/obs.go:149-189]()

## Observability Data Types

### Captured Metrics

PentAGI captures comprehensive observability data across multiple dimensions through its metric and trace interfaces:

**LLM Interaction & Tracing**
- **Observations**: Managed via the `Langfuse` interface supporting custom observation contexts [backend/pkg/observability/obs.go:90-92]().
- **Tracing Spans**: Created using `Tracer` with support for different `SpanKind` values (Internal, Server, Client, Producer, Consumer) [backend/pkg/observability/obs.go:49-76]().

**Application Metrics**
- **Counters, Gauges, and Histograms**: Provided via the `Meter` interface for int64 and float64 metrics [backend/pkg/observability/obs.go:108-123]().
- **Resource Collectors**: System and Go runtime metric collection handled via `Collector` [backend/pkg/observability/obs.go:125-133]().

Sources: [backend/pkg/observability/obs.go:49-133]()

---

