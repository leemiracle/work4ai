<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 5 Observability and Instrumentation · fetched 2026-11-13 -->

# Observability and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/logfire.md](docs/logfire.md)
- [pydantic_ai_slim/pydantic_ai/_instrumentation.py](pydantic_ai_slim/pydantic_ai/_instrumentation.py)
- [pydantic_ai_slim/pydantic_ai/_otel_messages.py](pydantic_ai_slim/pydantic_ai/_otel_messages.py)
- [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py](pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py)
- [pydantic_ai_slim/pydantic_ai/models/fallback.py](pydantic_ai_slim/pydantic_ai/models/fallback.py)
- [pydantic_ai_slim/pydantic_ai/models/instrumented.py](pydantic_ai_slim/pydantic_ai/models/instrumented.py)
- [pydantic_ai_slim/pydantic_ai/models/wrapper.py](pydantic_ai_slim/pydantic_ai/models/wrapper.py)
- [tests/models/test_fallback.py](tests/models/test_fallback.py)
- [tests/models/test_instrumented.py](tests/models/test_instrumented.py)
- [tests/test_logfire.py](tests/test_logfire.py)

</details>



This document provides a high-level overview of the observability and instrumentation infrastructure in Pydantic AI. The system integrates with Pydantic Logfire and OpenTelemetry to capture distributed traces, logs, events, and metrics across agent runs, model requests, and tool executions [pydantic_ai_slim/pydantic_ai/models/instrumented.py:52-60](), [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:1-3]().

As a parent page, this section introduces the core concepts and links to detailed child pages for specific implementation details:
- **Instrumentation Architecture ([Instrumentation Architecture](#5.1))** — Detailed documentation of `InstrumentedModel`, `InstrumentationSettings`, spans, and metrics.
- **Message and Event Tracking ([Message and Event Tracking](#5.2))** — Explanation of message-to-event conversion, version evolution, cache health detection, and multimodal content handling.

---

## 1. Overview and Big Picture

Pydantic AI treats observability as a first-class citizen through native OpenTelemetry compliance. When enabled, agent executions automatically emit telemetry data that can be consumed by [Pydantic Logfire](https://pydantic.dev/logfire) or any standard OpenTelemetry collector [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:1-3]().

Below is a system-to-code mapping diagram linking high-level observability concepts to their implementing entities in the repository:

### Diagram: Observability System to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace ["Observability and Telemetry Concepts"]"
        AgentRun["Agent Execution Trace"]
        ModelReq["Model Request Span"]
        ToolExec["Tool Execution Span"]
        Metrics["Token Usage and Cost Metrics"]
    end

    subgraph "CodeEntitySpace ["Pydantic AI Instrumentation Classes and Modules"]"
        InstCap["pydantic_ai.capabilities.instrumentation.Instrumentation"]
        InstModel["pydantic_ai.models.instrumented.InstrumentedModel"]
        InstSettings["pydantic_ai.models.instrumented.InstrumentationSettings"]
        OtelModule["pydantic_ai._instrumentation"]
    end

    AgentRun -->|"wrapped by"| InstCap
    ModelReq -->|"executed via"| InstModel
    ToolExec -->|"traced by"| InstCap
    Metrics -->|"recorded via"| OtelModule
    InstModel -->|"configured by"| InstSettings
```

Sources: [pydantic_ai_slim/pydantic_ai/models/instrumented.py:81-147](), [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:112-145]()

---

## 2. Integration with Pydantic Logfire and OpenTelemetry

Pydantic Logfire is the recommended observability platform, providing native support for Pydantic AI agents, HTTP clients, and web frameworks [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:1-3](). Because the instrumentation is built on standard OpenTelemetry APIs, any OTel-compatible backend can be used [pydantic_ai_slim/pydantic_ai/models/instrumented.py:114-120]().

To enable Logfire instrumentation in an application, the `Instrumentation` capability can be added to an `Agent` [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:112-116]().

```python
import logfire
from pydantic_ai import Agent
from pydantic_ai.capabilities.instrumentation import Instrumentation

logfire.configure()

agent = Agent(
    'openai:gpt-4o',
    capabilities=[Instrumentation()]
)
result = agent.run_sync('Hello, world!')
```

Sources: [tests/test_logfire.py:169-183](), [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:112-116]()

---

## 3. Instrumentation Architecture

The instrumentation architecture centers around `InstrumentedModel` and `InstrumentationSettings` [pydantic_ai_slim/pydantic_ai/models/instrumented.py:67-147](). `InstrumentedModel` wraps any underlying `Model` implementation to transparently open tracing spans and record usage metrics during `request()` and `request_stream()` calls [pydantic_ai_slim/pydantic_ai/models/instrumented.py:70-78](). The `Instrumentation` capability orchestrates the overall agent run tracing and tool execution tracing [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:112-116]().

For detailed coverage of `InstrumentedModel`, `InstrumentationSettings` configuration options (`version`, `include_content`, `include_binary_content`), and metric histogram boundaries, see [Instrumentation Architecture](#5.1).

### Diagram: OpenTelemetry Span Hierarchy and Code Entities

```mermaid
graph TD
    subgraph "SpanHierarchy ["OpenTelemetry Span Tree"]"
        RunSpan["Agent Run Span\nInstrumentation.wrap_run"]
        ModelSpan["Model Request Span\nInstrumentedModel.request"]
        ToolSpan["Tool Execution Span\nInstrumentation.wrap_tool_execute"]
        UserTool["User Tool Function Call"]
    end

    RunSpan -->|"contains"| ModelSpan
    RunSpan -->|"contains"| ToolSpan
    ToolSpan -->|"invokes"| UserTool
```

Sources: [pydantic_ai_slim/pydantic_ai/models/instrumented.py:42-135](), [pydantic_ai_slim/pydantic_ai/capabilities/instrumentation.py:67-69]()

---

## 4. Message and Event Tracking

Pydantic AI serializes `ModelMessage` structures and parts into OpenTelemetry events attached to request spans [pydantic_ai_slim/pydantic_ai/_instrumentation.py:12-18](). The serialization format evolves across versions (v2 through v6) to support reasoning tokens (`ThinkingPart`), multimodal content (URIs and binary blobs), cache health metrics, and role mappings [pydantic_ai_slim/pydantic_ai/models/instrumented.py:98-147]().

For full details on message-to-event conversion, version evolution, and cache health detection, see [Message and Event Tracking](#5.2).

Sources: [pydantic_ai_slim/pydantic_ai/models/instrumented.py:98-147](), [pydantic_ai_slim/pydantic_ai/_instrumentation.py:1-50]()

---

