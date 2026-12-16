<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 5 Python SDK · fetched 2026-11-13 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/python/ag_ui/core/__init__.py](sdks/python/ag_ui/core/__init__.py)
- [sdks/python/ag_ui/core/capabilities.py](sdks/python/ag_ui/core/capabilities.py)
- [sdks/python/ag_ui/core/events.py](sdks/python/ag_ui/core/events.py)
- [sdks/python/ag_ui/core/types.py](sdks/python/ag_ui/core/types.py)
- [sdks/python/tests/test_capabilities.py](sdks/python/tests/test_capabilities.py)
- [sdks/python/tests/test_events.py](sdks/python/tests/test_events.py)
- [sdks/python/tests/test_run_event_usage.py](sdks/python/tests/test_run_event_usage.py)
- [sdks/python/tests/test_subagent.py](sdks/python/tests/test_subagent.py)
- [sdks/python/tests/test_text_roles.py](sdks/python/tests/test_text_roles.py)
- [sdks/typescript/packages/client/src/apply/__tests__/default.text-message.test.ts](sdks/typescript/packages/client/src/apply/__tests__/default.text-message.test.ts)
- [sdks/typescript/packages/client/src/chunks/__tests__/transform.test.ts](sdks/typescript/packages/client/src/chunks/__tests__/transform.test.ts)
- [sdks/typescript/packages/core/src/__tests__/event-factories.test.ts](sdks/typescript/packages/core/src/__tests__/event-factories.test.ts)
- [sdks/typescript/packages/core/src/__tests__/events-role-defaults.test.ts](sdks/typescript/packages/core/src/__tests__/events-role-defaults.test.ts)
- [sdks/typescript/packages/proto/__tests__/message-events.test.ts](sdks/typescript/packages/proto/__tests__/message-events.test.ts)

</details>



Purpose and Scope: This page provides a high-level overview of the AG-UI Python SDK (`ag-ui-protocol`), which offers Pydantic-based core types, event serialization, and FastAPI server integration patterns. As a parent page, it introduces the core architecture and sub-packages while linking to dedicated child pages for detailed specifications.

---

### SDK Architecture Overview

The Python SDK mirrors the core concepts and wire compatibility of the TypeScript SDK, maintaining strict alignment via **Pydantic** validation models to ensure interoperability.

| Component | Responsibility | Key Classes / Functions |
| --- | --- | --- |
| **Core Package** | Protocol types, event classes, and message models | `RunAgentInput`, `Message`, `Event`, `EventType` |
| **Capabilities** | Agent metadata and capability declarations | `AgentCapabilities`, `IdentityCapabilities` |
| **Event Encoder** | Serialization of events into SSE stream format | `EventEncoder`, `encode_sse_event` |
| **Integrations** | Framework bridges and endpoint helpers | `add_agui_endpoint`, `add_adk_fastapi_endpoint` |

```mermaid
graph TD
    title "Natural Language to Code Entity Space - Python SDK"
    subgraph "NaturalLanguageSpace"
        AL["Agent Input Request"]
        PE["Protocol Event Object"]
        SSE["SSE Stream Output"]
        FE["FastAPI Endpoint"]
        AM["Agent Capabilities Metadata"]
    end

    subgraph "CodeEntitySpace(PythonSDK)"
        AL1["ag_ui.core.types.RunAgentInput"]
        PE1["ag_ui.core.events.BaseEvent"]
        SSE1["ag_ui.encoder.EventEncoder"]
        FE1["add_adk_fastapi_endpoint"]
        AM1["ag_ui.core.capabilities.AgentCapabilities"]
    end

    AL --- AL1
    PE --- PE1
    SSE --- SSE1
    FE --- FE1
    AM --- AM1
```
Sources: [sdks/python/ag_ui/core/types.py:26-59](), [sdks/python/ag_ui/core/events.py:18-63](), [sdks/python/ag_ui/core/capabilities.py:26-41]()

---

### Python SDK Internal Module Structure

The package organizes its modules around distinct protocol concerns:

```mermaid
graph LR
    title "Module Dependency Graph"
    subgraph "ag_ui (Python SDK)"
        CORE["ag_ui.core"]
        TYPES["ag_ui.core.types"]
        EVENTS["ag_ui.core.events"]
        CAPS["ag_ui.core.capabilities"]
        TOKEN_USAGE["ag_ui.core.token_usage"]
        ENCODER["ag_ui.encoder"]
        FASTAPI["FastAPI Integration helpers"]
    end

    CORE --> TYPES
    CORE --> EVENTS
    CORE --> CAPS
    CORE --> TOKEN_USAGE
    ENCODER --> CORE
    FASTAPI --> ENCODER
    FASTAPI --> CORE
```
Sources: [sdks/python/ag_ui/core/__init__.py:1-101](), [sdks/python/ag_ui/core/types.py:1-59](), [sdks/python/ag_ui/core/events.py:1-63](), [sdks/python/ag_ui/core/capabilities.py:1-42]()

---

## Sub-Packages

### 5.1. Core Package (`ag_ui.core`)

The core package [sdks/python/ag_ui/core/__init__.py:1-126]() defines all Pydantic data models for the AG-UI protocol in Python. It encapsulates agent invocation input via `RunAgentInput`, provides comprehensive message and role definitions (`Message`, `UserMessage`, `AssistantMessage`, `ToolMessage`), exposes protocol event types through `EventType` and corresponding event classes, and manages agent capabilities and token usage utilities.

For details, see [Core Package (ag_ui.core)](#5.1).  
Sources: [sdks/python/ag_ui/core/__init__.py:5-101](), [sdks/python/ag_ui/core/events.py:1-131](), [sdks/python/ag_ui/core/types.py:1-162]()

---

### 5.2. Python Event Encoder (`ag_ui.encoder`)

To support streaming responses, the Python SDK offers encoding utilities that serialize Pydantic event objects into the line-based Server-Sent Events (SSE) format mandated by the AG-UI protocol. This ensures that Python backend producers emit streams perfectly matching the wire expectations of TypeScript and other frontend clients.

For details, see [Python Event Encoder (ag_ui.encoder)](#5.2).  
Sources: [sdks/python/ag_ui/core/events.py:18-63]()

---

### 5.3. FastAPI Integration Patterns

The Python SDK integrates seamlessly with FastAPI to expose agents via HTTP streaming endpoints [sdks/python/ag_ui/core/types.py:26-59](). It provides routing helpers, session state management, and error handling patterns that bridge native Python agent frameworks (such as LangGraph, CrewAI, and Google ADK) with AG-UI clients.

For details, see [FastAPI Integration Patterns](#5.3).  
Sources: [sdks/python/ag_ui/core/events.py:70-125]()

---

# References

- `sdks/python/ag_ui/core/events.py:1-131`  
- `sdks/python/ag_ui/core/__init__.py:1-101`  
- `sdks/python/ag_ui/core/types.py:1-163`  
- `sdks/python/ag_ui/core/capabilities.py:1-42`

---

