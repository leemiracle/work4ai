<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 8 Observability · fetched 2026-11-16 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx](docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx)
- [docs-site/content/docs/(documentation)/reference/telemetry.mdx](docs-site/content/docs/(documentation)/reference/telemetry.mdx)
- [src/otel-impl.ts](src/otel-impl.ts)
- [src/otel.ts](src/otel.ts)
- [src/server-runtime-counters.ts](src/server-runtime-counters.ts)
- [src/telemetry.ts](src/telemetry.ts)
- [src/tests/http-semconv-attributes.test.ts](src/tests/http-semconv-attributes.test.ts)
- [src/tests/otel-impl-secret-scrubbing.test.ts](src/tests/otel-impl-secret-scrubbing.test.ts)
- [src/tests/otel-session-cost-metrics.test.ts](src/tests/otel-session-cost-metrics.test.ts)
- [src/tests/runner-tool-spans.test.ts](src/tests/runner-tool-spans.test.ts)
- [src/tests/telemetry-init.test.ts](src/tests/telemetry-init.test.ts)
- [src/tests/tool-registrar-no-input.test.ts](src/tests/tool-registrar-no-input.test.ts)
- [src/tools/utils.ts](src/tools/utils.ts)

</details>



This page provides an overview of the **agent-swarm** observability system, which encompasses logging, cost tracking, system event monitoring, and OpenTelemetry tracing. The system is designed to provide high-fidelity insights into agent execution, financial performance, and system health across distributed worker nodes.

For detailed technical implementation of each subsystem, refer to the child pages linked in each section.

---

## Observability Architecture

The observability stack bridges the gap between raw execution output and structured telemetry. It operates across both the API server and worker runners, utilizing a shared SQLite database for persistence and the OpenTelemetry protocol for distributed tracing.

```mermaid
graph TD
    subgraph "Natural Language Space (Context)"
        Task["Agent Task Description"]
        Prompt["System Prompts"]
    end

    subgraph "Code Entity Space (Observability)"
        subgraph "src/telemetry.ts"
            Track["track() function"]
            InitT["initTelemetry()"]
        end
        subgraph "src/otel.ts & src/otel-impl.ts"
            WithS["withSpan()"]
            Boot["boot()"]
            Scrub["scrubSecrets()"]
        end
        subgraph "src/be/db.ts"
            SLogs["session_logs table"]
            SCosts["session_costs table"]
            ALogs["agent_log table"]
        end
    end

    Task -.->|"Triggers"| WithS
    Track -->|"Writes to"| ALogs
    WithS -->|"Emits"| OTLP["OTLP Backend (SigNoz/Jaeger)"]
    Scrub -->|"Protects"| OTLP
    SLogs -->|"Visualized in"| UI["Web Dashboard"]
```

**Sources:** [src/telemetry.ts:1-20](), [src/otel.ts:61-79](), [src/be/db.ts:167-198]()

---

## Session Logs

Session logs capture the real-time, line-by-line output from agent execution harnesses (e.g., Claude CLI). This system provides the most granular view of an agent's "thinking" process and tool interactions.

- **Real-time Streaming**: Logs are captured via `stdout` from `Bun.spawn` processes and buffered before being flushed to the API.
- **Buffering Strategy**: To balance performance and latency, logs are batched (default 50 lines or 5 seconds) using a `LogBuffer` structure.
- **Parsing**: The UI parses raw JSON lines to distinguish between thinking blocks, tool calls, and system messages.

For details, see [Session Logs](#8.1).

**Sources:** [src/commands/runner.ts:385-442](), [ui/src/components/SessionLogPanel.tsx:53-677]()

---

## Cost Tracking

The cost tracking system aggregates token usage and financial impact for every agent session. It ensures that the "Agent Swarm" remains economically observable.

- **Token Classes**: Tracks `input`, `output`, `cacheRead`, `cacheWrite`, `reasoning`, and `thinking` tokens separately.
- **Pricing Logic**: Costs are calculated based on a pricing cache (populated from `models.dev` or local seeds) and stored in the `session_costs` table.
- **Aggregation**: Provides system-wide, agent-specific, and task-specific usage statistics via HTTP API endpoints.

For details, see [Cost Tracking](#8.2).

**Sources:** [src/be/db.ts:180-198](), [src/otel-impl.ts:34-35](), [src/tests/otel-session-cost-metrics.test.ts:153-192]()

---

## System Event Logs

Structured event logging tracks high-level state changes across the swarm. Unlike session logs, these are atomic events representing the lifecycle of system entities.

- **Event Types**: 19 distinct types including `task_created`, `agent_status_change`, and `workflow_failed`.
- **Anonymized Telemetry**: Optional, anonymized operational metadata can be sent to an external proxy to help maintainers understand usage patterns.
- **PII Protection**: Content such as prompts, task descriptions, and error messages are excluded from external telemetry.

For details, see [System Event Logs](#8.3).

**Sources:** [src/telemetry.ts:179-200](), [src/be/db.ts:90-101](), [docs-site/content/docs/(documentation)/reference/telemetry.mdx:12-29]()

---

## OpenTelemetry Tracing

Distributed tracing provides a visual timeline of requests as they flow through the API server, worker runners, and MCP tools.

- **Service Separation**: The API reports as `agent-swarm-api` while workers report as `agent-swarm`.
- **Context Propagation**: Trace contexts (W3C `traceparent`) are injected into HTTP headers and passed to agent subprocesses to maintain trace continuity.
- **Secret Scrubbing**: A mandatory `scrubSecrets` utility is applied to all span attributes and exception messages before they are exported to an OTLP backend.

For details, see [OpenTelemetry Tracing](#8.4).

**Sources:** [src/otel-impl.ts:122-136](), [src/otel.ts:116-121](), [docs-site/content/docs/(documentation)/guides/observability-opentelemetry.mdx:94-113]()

---

## Trace and Event Correlation

The system correlates diverse observability data using shared identifiers across the code and database.

| Identity Field | Code Symbol | Database Table |
|:---|:---|:---|
| **Session ID** | `sessionId` | `session_logs`, `session_costs` |
| **Agent ID** | `agentId` | `agents`, `agent_log`, `session_costs` |
| **Task ID** | `taskId` | `agent_tasks`, `agent_log`, `session_costs` |
| **Trace ID** | `traceparent` | (OpenTelemetry Spans) |

```mermaid
graph LR
    subgraph "Correlation Logic"
        TR["src/tools/utils.ts: getRequestInfo()"]
        OT["src/otel.ts: injectTraceContext()"]
    end

    subgraph "Context Headers"
        H1["x-agent-id"]
        H2["x-source-task-id"]
        H3["traceparent"]
    end

    TR --> H1
    TR --> H2
    OT --> H3
    
    H1 & H2 & H3 -->|"Linked in"| Span["OTel Span Attributes"]
```

**Sources:** [src/tools/utils.ts:27-59](), [src/otel.ts:116-121](), [src/otel-impl.ts:145-155]()

---

