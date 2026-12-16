<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 9 Observability & Telemetry · fetched 2026-11-13 -->

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)

</details>



The observability and telemetry subsystem across both the Python (`strands-py`) and TypeScript (`strands-ts`) SDKs provides unified tracing, metrics collection, and structured logging. Designed around OpenTelemetry (OTel) standards, the architecture monitors agent loops, model invocations, tool executions, and memory operations while maintaining zero-overhead local trace structures for immediate programmatic access [strands-py/src/strands/telemetry/tracer.py:1-5](), [strands-ts/src/telemetry/tracer.ts:140-164]().

As a parent page, this document provides a high-level overview of tracing principles, token accounting, and metrics components. For deep-dive specifications, see the child pages:
- **[TypeScript Telemetry (Tracer, Meter, Logging)](#9.1)**
- **[Python Telemetry & Metrics](#9.2)**

---

## Observability Architecture & Flow

The system captures telemetry signals at core execution boundaries. When an agent processes input, the event loop interacts with `Tracer` to propagate OTel spans and with `EventLoopMetrics` / `MetricsClient` to accumulate token usage and duration histograms [strands-py/src/strands/agent/agent.py:171-182](), [strands-py/src/strands/telemetry/metrics.py:108-154]().

Title: Telemetry Data Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Agent Invocation"] --> NL2["Model Reasoning & Tool Execution"]
        NL2 --> NL3["Execution Results & Metrics"]
    end

    subgraph "Code Entity Space"
        CE1["Agent (strands-py/src/strands/agent/agent.py)"] --> CE2["Tracer (strands-py/src/strands/telemetry/tracer.py)"]
        CE1 --> CE3["EventLoopMetrics (strands-py/src/strands/telemetry/metrics.py)"]
        CE2 --> CE4["AgentTrace (strands-ts/src/telemetry/tracer.ts)"]
        CE3 --> CE5["MetricsClient (strands-py/src/strands/telemetry/metrics.py)"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE5
```
Sources: [strands-py/src/strands/agent/agent.py:171-182](), [strands-py/src/strands/telemetry/tracer.py:84-115](), [strands-py/src/strands/telemetry/metrics.py:108-183](), [strands-ts/src/telemetry/tracer.ts:82-101]()

---

## TypeScript Telemetry Overview

The TypeScript SDK telemetry stack centers around the `Tracer` class, which manages OpenTelemetry context propagation and constructs lightweight, in-memory `AgentTrace` trees [strands-ts/src/telemetry/tracer.ts:155-168](). These local traces are returned directly in `AgentResult.traces` for runtime analysis independent of external OTLP exporters [strands-ts/src/telemetry/tracer.ts:140-164]().

Key capabilities managed by `Tracer` and `Meter` in TypeScript include:
- Spans for agent invocations (`startAgentSpan`), model calls (`startModelInvokeSpan`), and tool executions (`startToolCallSpan`) [strands-ts/src/telemetry/tracer.ts:63]()
- Support for experimental `gen_ai.*` semantic conventions via `OTEL_SEMCONV_STABILITY_OPT_IN` [strands-ts/src/telemetry/tracer.ts:171-181]()
- Local performance metrics tracking cycle counts, token usage, and tool durations [strands-ts/src/telemetry/meter.ts:166-222]()

For complete implementation details, configuration flags, and structured logging, refer to **[TypeScript Telemetry (Tracer, Meter, Logging)](#9.1)**.

Sources: [strands-ts/src/telemetry/tracer.ts:140-194]()

---

## Python Telemetry & Metrics Overview

The Python SDK wraps OpenTelemetry trace APIs within the `Tracer` class to record span hierarchies across tool execution and model generation [strands-py/src/strands/telemetry/tracer.py:83-110](). 

Title: Telemetry Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Tracing"] --> B["Token Accounting"]
        B --> C["Semantic Redaction"]
    end

    subgraph "Code Entity Space"
        D["Tracer.startAgentSpan (strands-ts/src/telemetry/tracer.ts)"] --> E["Usage (strands-py/src/strands/telemetry/metrics.py)"]
        E --> F["_parse_semconv_opt_in (strands-py/src/strands/telemetry/tracer.py)"]
    end
```
Sources: [strands-ts/src/telemetry/tracer.ts:63-82](), [strands-py/src/strands/telemetry/metrics.py:184-197](), [strands-py/src/strands/telemetry/tracer.py:141-149]()

Key capabilities in Python include:
- **Token Accounting**: Handled via `Usage` and `_total_prompt_tokens()`, accounting for cached and uncached input tokens [strands-py/src/strands/telemetry/metrics.py:184-197]()
- **Attribute Redaction**: Configurable via environment options (`gen_ai_unredacted_attributes`) to mask sensitive message content and system instructions [strands-py/src/strands/telemetry/tracer.py:99-139]()
- **Serialization**: `JSONEncoder` utility to safely encode complex payloads and non-serializable objects (such as `datetime` and binary blocks) into traces [strands-py/src/strands/telemetry/tracer.py:35-82]()

For detailed documentation on token metrics, event loop metrics, and attribute redaction policies, see **[Python Telemetry & Metrics](#9.2)**.

Sources: [strands-py/src/strands/telemetry/tracer.py:35-139](), [strands-py/src/strands/telemetry/metrics.py:184-197]()

---

