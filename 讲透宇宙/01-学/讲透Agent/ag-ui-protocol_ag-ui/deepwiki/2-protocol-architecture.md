<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 2 Protocol Architecture · fetched 2026-11-13 -->

# Protocol Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agentic-protocols.mdx](docs/agentic-protocols.mdx)
- [docs/concepts/generative-ui-specs.mdx](docs/concepts/generative-ui-specs.mdx)
- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/quickstart/clients.mdx](docs/quickstart/clients.mdx)
- [sdks/community/c++/CMakeLists.txt](sdks/community/c++/CMakeLists.txt)
- [sdks/community/c++/README.md](sdks/community/c++/README.md)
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



## Purpose and Scope

This page provides a high-level overview of the AG-UI protocol architecture, designed to standardize bidirectional communication between AI agents and user-facing applications. As a parent page, it introduces the core architectural pillars and links to dedicated child sections for deep dives:
- **Protocol Design and Philosophy**: For design principles, vendor neutrality, and the complementary relationship with MCP and A2A, see [Protocol Design and Philosophy](#2.1).
- **Event System**: For event schemas, event types, event factories, and the streaming event model, see [Event System](#2.2).
- **Communication Patterns**: For transport layers including HTTP, Server-Sent Events (SSE), WebSockets, and bi-directional flows, see [Communication Patterns](#2.3).
- **Messages and State Management**: For message roles, multimodal parts, state snapshots, and JSON Patch deltas, see [Messages and State Management](#2.4).

Sources: [docs/introduction.mdx:6-14](), [README.md:5-7]()

---

## Protocol Positioning and Stack

AG-UI (Agent-User Interaction Protocol) positions itself as the user interaction layer in the agentic protocol stack, bridging frontends with agent frameworks while remaining fully complementary to the Model Context Protocol (MCP) and Agent-to-Agent (A2A) specifications.

### Protocol Stack Architecture
```mermaid
graph TB
    subgraph "User Layer"
        UI["UserFacingApplications<br/>(CopilotKit, Terminal, Custom UIs)"]
    end
    
    subgraph "AG-UI Protocol Layer (ag_ui.core)"
        AGUI["EventType / BaseEvent<br/>sdks/python/ag_ui/core/events.py:18-63"]
    end
    
    subgraph "Agent Runtime Layer"
        Agent["RunAgentInput<br/>sdks/python/ag_ui/core/types.py:47-48"]
    end
    
    subgraph "Complementary Protocols"
        MCP["MCPProtocol<br/>Agent to Tools & Data"]
        A2A["A2AProtocol<br/>Agent to Agent"]
    end
    
    UI <-->|"SSE / WebSocket"| AGUI
    AGUI <--> Agent
    Agent <--> MCP
    Agent <--> A2A
```
Sources: [README.md:64-72](), [docs/introduction.mdx:30-37](), [sdks/python/ag_ui/core/events.py:18-63](), [sdks/python/ag_ui/core/types.py:47-48]()

For a comprehensive exploration of design principles and vendor neutrality, see [Protocol Design and Philosophy](#2.1).

---

## Event-Driven Architecture

AG-UI relies entirely on a streaming event-driven architecture. Agent backends emit structured events belonging to standard functional categories defined by the `EventType` enum, allowing clients to incrementally render text, tool calls, reasoning traces, and state updates.

### Event Streaming Pipeline
```mermaid
graph LR
    AgentRuntime["AgentBackend<br/>sdks/python/ag_ui/core/types.py:47-48"]
    ClientApp["EventSubscriber<br/>sdks/python/ag_ui/core/events.py:18-63"]
    
    subgraph "Event Streaming Space"
        EventTypeEnum["EventType<br/>sdks/python/ag_ui/core/events.py:19"]
        BaseEventStruct["BaseEvent<br/>sdks/python/ag_ui/core/events.py:20"]
    end
    
    AgentRuntime -->|"Emits Events"| EventTypeEnum
    EventTypeEnum --> BaseEventStruct
    BaseEventStruct --> ClientApp
```
Sources: [README.md:43-47](), [sdks/python/ag_ui/core/events.py:18-63](), [sdks/python/ag_ui/core/types.py:47-48]()

For full documentation on event types, schemas, and event factories, see [Event System](#2.2).

---

## Communication and Transport Patterns

Communication between clients and servers utilizes standard transport mechanisms optimized for streaming. The protocol primarily leverages HTTP POST requests for initiating runs via `RunAgentInput` payloads and Server-Sent Events (SSE) for streaming responses back to the client.

For detailed breakdowns of SSE streaming, HTTP transport bindings, WebSocket support, and bi-directional communication patterns, see [Communication Patterns](#2.3).

Sources: [README.md:52-53](), [sdks/python/ag_ui/core/types.py:47-48]()

---

## Messages and State Management

Conversation history in AG-UI is represented through vendor-neutral message objects supporting multiple participant roles (`user`, `assistant`, `system`, `tool`, `developer`, `activity`, and `reasoning`). State synchronization is handled efficiently via full `STATE_SNAPSHOT` events or incremental `STATE_DELTA` JSON Patch updates.

For deep dives into message structures, role semantics, activity tracking, and state management rules, see [Messages and State Management](#2.4).

Sources: [sdks/python/ag_ui/core/types.py:33-41](), [sdks/python/ag_ui/core/events.py:30-34]()

---

