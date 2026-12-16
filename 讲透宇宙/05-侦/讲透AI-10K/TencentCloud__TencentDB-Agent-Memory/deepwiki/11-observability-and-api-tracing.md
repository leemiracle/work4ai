<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 11 Observability and API Tracing · fetched 2026-11-19 -->

# Observability and API Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



TencentDB Agent Memory implements a comprehensive observability infrastructure designed to provide visibility into the multi-layered memory pipeline and the complex metadata operations across the distributed system. This infrastructure is shared across the MemoryCore services to ensure consistent metric tracking, request correlation, and audit logging.

The system is divided into two primary subsystems:
1.  **OpenTelemetry & Metrics**: Focuses on performance monitoring, latency tracking across the L1/L2/L3 pipeline layers, and exporting structured metrics to backends like ClickHouse or Kafka.
2.  **API Trace Subsystem**: Focuses on request-level tracing for metadata operations, providing detailed logs of HTTP, Service, and Store layer interactions with sensitive data sanitization.

### Observability Architecture Overview

The following diagram illustrates how observability components wrap the core service logic to capture execution data.

**Observability Integration Flow**
```mermaid
graph TD
    subgraph "Request_Entry"
        [HTTP_Request] --> [runWithApiRequestContext]
        [runWithApiRequestContext] --> ["apiRequestStorage (AsyncLocalStorage)"]
    end

    subgraph "Logic_Layers"
        ["wrapApiServiceForTrace (Proxy)"] --> ["MetadataService"]
        ["wrapApiStoreForTrace (Proxy)"] --> ["IMetadataStore"]
        ["MetadataService"] --> ["IMetadataStore"]
        ["IMetadataStore"] --> [Database_Remote]
    end

    subgraph "Observability_Output"
        ["MetadataService"] -- "Spans/Metrics" --> [OTel_SDK]
        ["IMetadataStore"] -- "Spans/Metrics" --> [OTel_SDK]
        ["wrapApiServiceForTrace"] -- "JSON Logs" --> [logApiTrace]
        [logApiTrace] --> [writeApiTraceStdout]
        [OTel_SDK] --> [ClickHouse_Langfuse]
        [writeApiTraceStdout] --> ["Stdout (tdai-metadata-api)"]
    end

    ["apiRequestStorage (AsyncLocalStorage)"] -- "requestId/userId" --> [logApiTrace]
    ["apiRequestStorage (AsyncLocalStorage)"] -- "Correlation ID" --> [OTel_SDK]
```
**Sources:** [MemoryCore/src/api-trace/api-request-context.ts:6-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:20-50](), [MemoryCore/src/api-trace/api-trace-stdout.ts:28-40](), [MemoryCore/src/api-trace/api-traced-proxy.ts:122-152]()

---

## OpenTelemetry and Metrics
The system utilizes the OpenTelemetry (OTel) SDK to instrument the memory pipeline. This allows for precise measurement of latency and success rates at every stage of the memory lifecycle: from L0 capture to L3 persona synthesis.

Key features include:
*   **Per-Layer Tracking**: Dedicated metrics for L1 extraction, L2 scene organization, and L3 persona generation.
*   **TracedTaskExecutor**: A wrapper for asynchronous tasks that ensures spans are correctly propagated and timed.
*   **Multi-Backend Support**: Support for OTLP exporters, ClickHouse for long-term metric storage, and Langfuse for LLM-specific span processing.

For technical details on SDK initialization and metric exporters, see **[OpenTelemetry and Metrics](#11.1)**.

---

## API Trace Subsystem
The API Trace subsystem provides a structured logging mechanism specifically for the Metadata and Service layers. It is designed to produce single-line JSON logs (interface: `tdai-metadata-api`) that can be easily ingested by log aggregation systems.

### Request Correlation and Context
The `ApiRequestContext` uses `AsyncLocalStorage` via the `apiRequestStorage` constant to maintain a consistent `requestId` across asynchronous calls [MemoryCore/src/api-trace/api-request-context.ts:4-15](). This ensures that every log entry, from the initial HTTP entry to the final database query, can be correlated back to the original user request. The context also tracks the `module`, `route`, and whether the request is `internal` [MemoryCore/src/api-trace/api-request-context.ts:6-13]().

### Traced Proxies
Instead of manual logging in every function, the system uses the `Proxy` pattern to wrap services. Functions like `wrapApiServiceForTrace` and `wrapApiStoreForTrace` automatically log `.enter`, `.exit`, and `.error` events [MemoryCore/src/api-trace/api-traced-proxy.ts:122-152](). These proxies capture execution duration and argument summaries via `summarizeArgs` [MemoryCore/src/api-trace/api-traced-proxy.ts:26-38](). The `logApiTrace` function handles the actual emission, inferring the layer (e.g., `http`, `service`, `store`, `db`, `remote`) based on the event prefix [MemoryCore/src/api-trace/api-trace-logger.ts:8-18]().

### Sanitization and Policy
To protect user privacy, the system redacts sensitive fields (e.g., `api_key`, `user_key`, `token`) using `sanitizeApiPayload` before they are written to logs [MemoryCore/src/api-trace/api-sanitize.ts:6-47](). The `ApiTraceRuntimeConfig` determines the verbosity of the traces—such as whether to include full HTTP bodies or service layer details—based on the `MetadataBackend` in use (e.g., `sqlite` vs `mongodb`) [MemoryCore/src/api-trace/api-log-config.ts:22-30](). This policy is resolved during initialization via `initApiTraceConfig` [MemoryCore/src/api-trace/api-log-config.ts:33-38]().

For details on the logging format and sanitization rules, see **[API Trace Logger](#11.2)**.

**Sources:** [MemoryCore/src/api-trace/api-log-config.ts:15-30](), [MemoryCore/src/api-trace/api-request-context.ts:15-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:11-46](), [MemoryCore/src/api-trace/api-sanitize.ts:6-20](), [MemoryCore/src/api-trace/api-traced-proxy.ts:52-120]()

---

## Code Entity Map

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Context Storage** | `apiRequestStorage` | Stores `requestId`, `userId`, and `module` in `AsyncLocalStorage`. [MemoryCore/src/api-trace/api-request-context.ts:15]() |
| **Context Wrapper** | `runWithApiRequestContext` | Runs a function within a specific API request context. [MemoryCore/src/api-trace/api-request-context.ts:17]() |
| **Config Manager** | `initApiTraceConfig` | Initializes trace policy based on the metadata backend. [MemoryCore/src/api-trace/api-log-config.ts:33]() |
| **Logger** | `logApiTrace` | Formats and sends trace events to the output stream. [MemoryCore/src/api-trace/api-trace-logger.ts:20]() |
| **Layer Inference** | `inferLayer` | Maps event strings to layers like `remote`, `http`, or `db`. [MemoryCore/src/api-trace/api-trace-logger.ts:11]() |
| **Output Builder** | `buildStdoutPayload` | Constructs the final JSON object for stdout emission. [MemoryCore/src/api-trace/api-trace-stdout.ts:13]() |
| **Proxy Wrapper** | `wrapApiServiceForTrace` | Wraps `MetadataService` with a Proxy for automatic tracing. [MemoryCore/src/api-trace/api-traced-proxy.ts:122]() |
| **Sanitization** | `sanitizeApiPayload` | Redacts sensitive keys defined in `API_TRACE_SENSITIVE_KEYS`. [MemoryCore/src/api-trace/api-sanitize.ts:27]() |

**Sources:** [MemoryCore/src/api-trace/api-request-context.ts:15-17](), [MemoryCore/src/api-trace/api-log-config.ts:33](), [MemoryCore/src/api-trace/api-trace-logger.ts:11-20](), [MemoryCore/src/api-trace/api-trace-stdout.ts:13](), [MemoryCore/src/api-trace/api-traced-proxy.ts:122](), [MemoryCore/src/api-trace/api-sanitize.ts:6-27]()

---

