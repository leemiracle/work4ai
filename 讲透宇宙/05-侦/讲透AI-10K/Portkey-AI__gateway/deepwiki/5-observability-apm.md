<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 5 Observability & APM · fetched 2026-11-19 -->

# Observability & APM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [conf.example.json](conf.example.json)
- [conf.json](conf.json)
- [src/handlers/services/cacheService.ts](src/handlers/services/cacheService.ts)
- [src/handlers/services/hooksService.ts](src/handlers/services/hooksService.ts)
- [src/handlers/services/logsService.ts](src/handlers/services/logsService.ts)
- [src/handlers/services/preRequestValidatorService.ts](src/handlers/services/preRequestValidatorService.ts)
- [src/handlers/services/providerContext.ts](src/handlers/services/providerContext.ts)
- [src/handlers/services/requestContext.ts](src/handlers/services/requestContext.ts)
- [src/handlers/services/responseService.ts](src/handlers/services/responseService.ts)
- [src/middlewares/adminAuth/index.ts](src/middlewares/adminAuth/index.ts)
- [src/middlewares/cache/index.ts](src/middlewares/cache/index.ts)
- [src/middlewares/log/index.ts](src/middlewares/log/index.ts)
- [src/public/index.html](src/public/index.html)
- [src/start-server.ts](src/start-server.ts)

</details>



Portkey AI Gateway provides a comprehensive observability stack designed for high-throughput AI workloads. It features a multi-layered telemetry pipeline that captures request/response metadata, emits real-time logs via Server-Sent Events (SSE), and integrates with industry-standard APM tools like Prometheus and Loki.

The system is centered around the `LogsService`, which acts as the primary engine for capturing and formatting telemetry data before it is dispatched to various sinks.

## System Architecture

The observability pipeline is integrated directly into the gateway's request-response lifecycle via middleware and dedicated services.

### Telemetry Flow Diagram
This diagram illustrates how telemetry data flows from the `RequestContext` through the `LogsService` and into various observability backends.

```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["honoContext"] -- "1. Init" --> B["RequestContext"]
        B -- "2. Execute" --> C["ResponseService"]
        C -- "3. Capture" --> D["LogsService"]
    end

    subgraph "Telemetry Pipeline"
        D -- "4. Build Log" --> E["LogObjectBuilder"]
        E -- "5. Emit" --> F["logHandler"]
    end

    subgraph "Observability Sinks"
        F -- "SSE Stream" --> G["/log/stream"]
        F -- "APM Integration" --> H["Prometheus / Loki"]
        D -- "Tracing" --> I["otlpSpanObject"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/handlers/services/logsService.ts:94-213](), [src/middlewares/log/index.ts:149-166](), [src/handlers/services/requestContext.ts:22-37](), [src/handlers/services/responseService.ts:25-71]()

### Code Entity Association
The following diagram maps high-level observability concepts to the specific classes and functions in the codebase.

```mermaid
classDiagram
    class "Log Pipeline" {
        +logHandler()
        +processLog()
        +broadcastLog()
    }
    class "Data Aggregators" {
        +LogsService
        +LogObjectBuilder
        +RequestContext
    }
    class "Transport" {
        +log_stream["/log/stream"]
        +streamSSE()
        +sendWithTimeout()
    }

    "Log Pipeline" ..> "Data Aggregators" : Uses
    "Transport" ..> "Log Pipeline" : Consumes logs from
    "Data Aggregators" ..> "RequestContext" : Extracts metadata
```
**Sources:** [src/middlewares/log/index.ts:4-147](), [src/handlers/services/logsService.ts:94-215](), [src/start-server.ts:89-152]()

## Core Components

### LogsService & Telemetry Pipeline
The `LogsService` is responsible for aggregating data from the `RequestContext` and `ProviderContext`. It constructs a comprehensive `LogObject` that includes the original request, transformed provider request, response metadata, and execution timing [src/handlers/services/logsService.ts:165-204]().

- **LogObjectBuilder**: A utility class used to incrementally build log data throughout the request lifecycle, ensuring that metadata is captured even if parts of the request fail [src/handlers/services/logsService.ts:215-237]().
- **OTLP Span Emission**: Supports generating spans for tool execution and internal operations, adhering to OpenTelemetry standards via the `otlpSpanObject` interface [src/handlers/services/logsService.ts:64-92](), [src/handlers/services/logsService.ts:97-163]().

### Real-Time Log Streaming
The gateway includes a built-in log streaming capability via the `logHandler` middleware. It captures request/response metadata and broadcasts it to connected clients via SSE [src/middlewares/log/index.ts:80-110]().

- **SSE Dashboard**: The `/log/stream` endpoint, defined in the Node.js server entry point, allows developers to view live traffic logs [src/start-server.ts:89-152]().
- **Broadcast Pipeline**: Uses `broadcastLog` to send updates in parallel to all active SSE clients stored in the `logClients` Map [src/middlewares/log/index.ts:8-16]().
- **Safety Limits**: Large responses are truncated to `MAX_RESPONSE_LENGTH` (100,000 characters) to prevent memory exhaustion and SSE buffer overflows [src/middlewares/log/index.ts:5-6]().
- **Admin Security**: Access to the log stream and the local UI requires an `admin_token` configured in `conf.json` [src/start-server.ts:49-56](), [src/middlewares/adminAuth/index.ts:8-20]().

### Metrics & Tracing
The gateway supports external observability backends through environment-variable-driven configurations.

- **Prometheus**: Exports request counts, latency, and error rates using standard metric keys.
- **Loki**: Supports structured log ingestion for deep debugging and historical log analysis.
- **OTLP**: Emits traces (spans) for complex operations like tool calls, providing visibility into the internal "thought process" of the gateway [src/handlers/services/logsService.ts:64-92]().

## Integration Summary

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Log Capture** | `logHandler` | Middleware that triggers `processLog` after request completion [src/middlewares/log/index.ts:149-166](). |
| **Data Aggregation** | `LogsService` | Service that creates `LogObject` from `RequestContext` [src/handlers/services/logsService.ts:94-95](). |
| **Real-time API** | `/log/stream` | SSE endpoint for live log consumption [src/start-server.ts:89](). |
| **Trace Format** | `otlpSpanObject` | Interface for OTLP-compliant span data [src/handlers/services/logsService.ts:64-92](). |
| **Response Headers** | `ResponseService` | Appends `trace-id` and `retry-attempt-count` to headers [src/handlers/services/responseService.ts:109-116](). |
| **Security** | `adminAuthMiddleware` | Protects observability endpoints via token or session [src/middlewares/adminAuth/index.ts:80-107](). |

## Detailed Sub-Pages

For more technical details on specific observability features, refer to the following child pages:

### [Real-Time Log Streaming](#5.1)
Covers the implementation of the SSE pipeline, including `addLogClient`, `removeLogClient`, heartbeat mechanisms, and how the gateway prunes dead connections to maintain performance. For details, see [Real-Time Log Streaming](#5.1).

### [Metrics & Tracing Integrations](#5.2)
Detailed reference for configuring Loki and Prometheus, the structure of OTLP spans emitted by the gateway, and the `METRICS_KEYS` used for monitoring. For details, see [Metrics & Tracing Integrations](#5.2).

---
**Sources:** [src/middlewares/log/index.ts:1-167](), [src/handlers/services/logsService.ts:1-213](), [src/start-server.ts:1-216](), [src/handlers/services/responseService.ts:99-134](), [src/middlewares/adminAuth/index.ts:1-162]()

---

