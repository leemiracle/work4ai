<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 9 Observability & Operations · fetched 2026-11-24 -->

# Observability & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/docs/pages/community/forks.mdx](fern/docs/pages/community/forks.mdx)
- [fern/docs/pages/installation/docker.mdx](fern/docs/pages/installation/docker.mdx)
- [fern/docs/pages/observability/observability.mdx](fern/docs/pages/observability/observability.mdx)
- [private_gpt/observability/__init__.py](private_gpt/observability/__init__.py)

</details>



The Observability & Operations subsystem of PrivateGPT provides vendor-neutral telemetry, distributed tracing, context propagation, cross-cutting runtime utilities, and error-handling primitives. It is designed to capture telemetry across chat loops, tool executions, background workers, and document ingestion tasks without adding latency or strict vendor dependencies to core application logic.

---

## 9.1 Observability & Trizing

PrivateGPT integrates OpenTelemetry to emit traces for API requests, chat turns, LLM invocations, tools, sandbox executions, retrieval steps, and ingestion operations [fern/docs/pages/observability/observability.mdx:1-6](). Tracing is managed via a vendor-neutral API layer defined in `private_gpt.observability` [private_gpt/observability/__init__.py:1-10]().

When the observability module is enabled (via the `observability-otel` extra), tracing operations use standard OpenTelemetry primitives [private_gpt/observability/__init__.py:8-10](). If disabled, all tracing functions degrade gracefully to no-ops, ensuring that instrumented application code requires no manual conditional guards [private_gpt/observability/__init__.py:8-10]().

Traces are routed to configured **exporters** [fern/docs/pages/observability/observability.mdx:5-6](). The default implementation supports a `jsonl` file exporter that batches OTLP-compliant JSON lines locally with automatic rotation, as well as a `console` exporter [fern/docs/pages/observability/observability.mdx:26-32](). Custom exporters can be registered dynamically via `private_gpt.observability.exporters.register_exporter` [fern/docs/pages/observability/observability.mdx:33](). Traces are tagged by domain (`ai` or `ingestion`) to allow fine-grained filtering per exporter [fern/docs/pages/observability/observability.mdx:75-84]().

```mermaid
graph TD
    A["APIRequestsAndChatTurns"] -->|Calls| B["private_gpt.observability.tracing"]
    B -->|EmitsSpans| C["OpenTelemetryCollector"]
    C -->|ExportsBatches| D["JsonlExporter"]
    D -->|WritesFiles| E["local_data/traces/traces.jsonl"]
    
    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:#000,stroke-dasharray: 5 5
    B --- F["private_gpt.observability.tracing.traced"]
    B --- G["private_gpt.observability.tracing.start_span"]
    D --- H["private_gpt.observability.exporters"]
```
*Figure 1: Mapping natural language tracing concepts to code entities in the observability subsystem.*

Sources: [fern/docs/pages/observability/observability.mdx:1-108](), [private_gpt/observability/__init__.py:1-38]()

For full details on setup, jsonl rotation, trace tagging, sandbox instrumentation, and content capture configurations, see [Observability & Tracing](#9.1).

---

## 9.2 Utilities & Cross-Cutting Concerns

Cross-cutting operational concerns—such as execution retries, unicode normalization, version management, path resolution, caching helpers, and execution context propagation—are housed within utility modules. These components support the chat engine, background workers, and HTTP layers by providing robust infrastructure primitives.

Context propagation ensures that request IDs, tenant metadata, and trace contexts flow cleanly across asynchronous execution boundaries, background Celery tasks, and worker threads. Caching and concurrency helpers manage shared state safely across concurrent API requests.

```mermaid
graph TD
    A["BackgroundTasksAndRequests"] -->|PropagatesContext| B["private_gpt.utils.context"]
    A -->|ExecutesWithRetry| C["private_gpt.utils.retry"]
    A -->|ResolvesPaths| D["private_gpt.utils.constants"]
    
    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:#000,stroke-dasharray: 5 5
    C --- E["private_gpt.utils.retry.retry_with_backoff"]
    D --- F["private_gpt.utils.constants.PROJECT_ROOT_DIR"]
```
*Figure 2: Mapping cross-cutting operational requirements to utility modules.*

Sources: [private_gpt/observability/__init__.py:1-38]()

For complete documentation on retry decorators, unicode helpers, path resolution, and context propagation utilities, see [Utilities & Cross-Cutting Concerns](#9.2).

---

