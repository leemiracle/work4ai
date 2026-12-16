<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 13 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/dojo/e2e/aimock-setup.ts](apps/dojo/e2e/aimock-setup.ts)
- [apps/dojo/package.json](apps/dojo/package.json)
- [apps/dojo/scripts/generate-content-json.ts](apps/dojo/scripts/generate-content-json.ts)
- [apps/dojo/src/agents.ts](apps/dojo/src/agents.ts)
- [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts](apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts)
- [apps/dojo/src/config.ts](apps/dojo/src/config.ts)
- [apps/dojo/src/files.json](apps/dojo/src/files.json)
- [apps/dojo/src/menu.ts](apps/dojo/src/menu.ts)
- [apps/dojo/src/types/integration.ts](apps/dojo/src/types/integration.ts)
- [docs/agentic-protocols.mdx](docs/agentic-protocols.mdx)
- [docs/concepts/generative-ui-specs.mdx](docs/concepts/generative-ui-specs.mdx)
- [docs/integrations.mdx](docs/integrations.mdx)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/quickstart/clients.mdx](docs/quickstart/clients.mdx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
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



This glossary defines technical terms, protocol-specific jargon, and architectural concepts used within the AG-UI repository. It serves as a reference for onboarding engineers to understand the mapping between high-level domain concepts and their concrete implementations across the TypeScript, Python, and multi-language SDKs.

---

## 1. Core Protocol Concepts

### AG-UI Protocol
The Agent-User Interaction (AG-UI) protocol is an open, lightweight, event-based standard designed to connect AI agents to user-facing applications. It standardizes how agent state, UI intents, and user interactions flow between a model/agent runtime and frontend applications. AG-UI fits at the top of the agentic protocol stack and complements MCP (Model Context Protocol for agent-to-tools) and A2A (Agent to Agent communication) protocols, facilitating direct agent-user interfaces without duplicating other layers' concerns.

**Implementation Highlights:**
- Protocol events conform to a set of standard event types (e.g., `RUN_STARTED`, `TEXT_MESSAGE_START`, `TOOL_CALL_START`, etc.) which carry streaming session data [README.md:42-48](), [docs/introduction.mdx:30-37]()
- Flexible middleware architecture on the TypeScript SDK enables extensible compatibility and event processing [README.md:48-52]()
- Supports multiple transport patterns like Server-Sent Events (SSE) and WebSockets for bi-directional updates [README.md:52-53]()

Sources: [README.md:2-55](), [docs/introduction.mdx:6-37]()

### Event System
AG-UI's architecture is grounded on a streaming event model, where an agent backend emits and consumes typed events.
- **Event Types**: Enumerated in the `EventType` enum, representing agent lifecycle states, user/assistant messages, tool invocations, state snapshots and patches, reasoning progression, and interrupts [sdks/python/ag_ui/core/events.py:42-131]().
- **Event Schemas**: Typed classes defining the structure of each event type, e.g., `RunStartedEvent`, `ToolCallResultEvent`, `MessagesSnapshotEvent` [sdks/python/ag_ui/core/events.py:42-131]().
- **Event Factories & Encoders**: Utilities to create, aggregate, and serialize events into consumable formats [README.md:42-48]().

Sources: [sdks/python/ag_ui/core/events.py:42-131](), [README.md:42-48]()

### AbstractAgent
`AbstractAgent` is the foundational class for all agents in the TypeScript SDK. It defines the interface contract for running agents, emitting event streams, and integrating middleware.
- It exposes the `.run()` method accepting `RunAgentInput`, returning an async iterator of events.
- Middleware can be composed using the `.use()` pattern to augment or intercept event flows for tools, verification, or UI enhancements.

Sources: [README.md:31-40](), [apps/dojo/src/agents.ts:3-11]()

Sources for Section 1: [README.md:2-55](), [docs/introduction.mdx:6-37](), [sdks/python/ag_ui/core/events.py:42-131](), [apps/dojo/src/agents.ts:3-11]()

---

## 2. Event Type Definitions

| Term | Definition | Implementation Reference |
|-------|------------|--------------------------|
| **RunStartedEvent** | Marks the start of an agent execution with run and thread IDs. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **RunFinishedEvent** | Marks the successful completion of a run, optionally with summary data. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **RunErrorEvent** | Conveys errors during agent execution with error codes and messages. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **TextMessageStart** | Signals the start of an assistant text response stream. | Python: [sdks/python/ag_ui/core/events.py:90-98]() |
| **TextMessageContent** | Represents a partial text chunk in the assistant response. | Python: [sdks/python/ag_ui/core/events.py:99-106]() |
| **ToolCallStart** | Signals that agent is initiating a tool call with identifiers. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **ToolCallResult** | Contains the data resulting from a tool invocation. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **MessagesSnapshotEvent** | A snapshot of all messages in the conversation, useful for state recovery. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **StateSnapshot** | Full agent state serialization for recovery and synchronization. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **StateDelta** | JSON Patch representing incremental changes to the agent state. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **ReasoningStart** | Indicates the start of the agent's internal reasoning process. | Python: [sdks/python/ag_ui/core/events.py:131]() |
| **Interrupt** | Indicates a pause requiring external user resolution (e.g., HITL). | Used in interrupt handling middleware [apps/dojo/src/agents.ts:129-152](). |

Sources for Section 2: [sdks/python/ag_ui/core/events.py:42-131](), [apps/dojo/src/agents.ts:129-152]()

---

## 3. Domain Jargon & Abbreviations

### A2UI (Agent-to-UI)
A generative UI specification designed for agents to describe rich user interface widgets declaratively. Unlike AG-UI, which standardizes interaction at the event level, A2UI defines the UI language and primitives [docs/introduction.mdx:27-28]().
- AG-UI middleware provides integration support using subagent tool wrappers to inject generative UI streams into application surfaces [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:55-107]().

### HITL (Human-in-the-Loop)
Execution pattern where agent processing is paused awaiting human input or approval, enabling safe and controlled workflows.
- Managed via deferring queues that hold tool calls until results or approvals are persisted [apps/dojo/src/agents.ts:125-152]().
- Interruptions carry metadata and are communicated back to clients as `Interrupt` events.

### LRO (Long Running Operation)
Typical of Google ADK or cloud model tools, LROs represent asynchronous operations that may yield partial progress and eventually a final result.
- Middleware tracks tool calls' LRO identifiers internally using remap state keys to map frontend call IDs to backend operation IDs transparently.

### Predictive State Updates
A feature allowing the protocol to optimistically update UI state based on tool arguments during streaming, improving perceived latencies and responsiveness.
- Configured via state mapping settings in integration modules [apps/dojo/src/agents.ts:148-148]().

Sources for Section 3: [docs/introduction.mdx:27-28](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:55-107](), [apps/dojo/src/agents.ts:125-152]()

---

## 4. System Architecture Diagrams

### Bridging Natural Language Space to Code Entity Space: Event Translation

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_ADK["Google ADK Agent Execution Stream"]
        NL_Protocol["Standardized AG-UI Protocol Event Stream"]
    end

    subgraph "Code_Entity_Space"
        ADKRunner["google.adk.Runner"] --> ADKEvent["google.adk.events.Event"]
        ADKEvent --> EventTranslator["EventTranslator"]
        EventTranslator --> AGUIEvents["RunStartedEvent / TextMessageContentEvent"]
    end

    NL_ADK --> ADKRunner
    AGUIEvents --> NL_Protocol
```
*Figure 1: Mapping high-level Google ADK event flows to concrete classes like `google.adk.Runner`, `EventTranslator`, and protocol event classes.*

Sources: [apps/dojo/src/agents.ts:138-154](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:70-80]()

### Bridging Natural Language Space to Code Entity Space: LangGraph Execution Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Client["Client Application Interaction & Run Request"]
        NL_Stream["Streamed Protocol Events & Messages"]
    end

    subgraph "Code_Entity_Space"
        RunCall["LangGraphAgent.run(RunAgentInput)"] --> CompiledGraph["CompiledStateGraph"]
        CompiledGraph --> EventStream["LangGraphEventTypes"]
        EventStream --> EventMapping["Map to AG-UI Protocol Events"]
        EventMapping --> ClientAppEvents["Protocol Events Stream"]
    end

    NL_Client --> RunCall
    ClientAppEvents --> NL_Stream
```
*Figure 2: Mapping client interaction concepts to `LangGraphAgent.run()`, `RunAgentInput`, and compiled state graph routines.*

Sources: [apps/dojo/src/agents.ts:21-24](), [apps/dojo/src/menu.ts:39-62]()

---

## 5. Framework-Specific Terms

### Dojo
The AG-UI demonstration and testing playground. It hosts multiple integrated agent frameworks and feature demos like real-time chat, tool approval, human-in-the-loop flows, and shared state syncing [apps/dojo/src/menu.ts:15-251]().
- A multi-service architecture exposing interactive routes for rapid feature validation [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:120-137]().

### SessionManager
Responsible for managing the mapping between the AG-UI `thread_id` (the client-visible conversation ID) and backend session identifiers [apps/dojo/src/agents.ts:138-154]().
- Manages session lifetime, timeout, cleanup, and optional memory persistence.

### MessagesInProgressRecord
A dictionary keyed by message ID to track partially streamed text messages during agent execution [apps/dojo/src/agents.ts:3-11]().
- Holds state for messages currently being constructed from event chunks.

### SubagentContext
A structure used to track execution boundaries when an event originates inside a subagent of a nested agent graph [apps/dojo/src/menu.ts:52-58]().
- Enables concurrency handling and subgraph visibility control [apps/dojo/src/menu.ts:52-58]().

Sources for Section 5: [apps/dojo/src/menu.ts:15-251](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:120-137](), [apps/dojo/src/agents.ts:3-154]()

---

## 6. Summary Table: Key Terms & Code Entities

| Term | Description | Code Reference |
|------|-------------|----------------|
| **AG-UI Protocol** | Event-based agent-user communication protocol | [README.md:2-68]() |
| **EventType enum** | Enumerates standard AG-UI event types | [sdks/python/ag_ui/core/events.py:42-79]() |
| **AbstractAgent** | Base class for TS agents defining run interface | [apps/dojo/src/agents.ts:3-11]() |
| **RunStartedEvent** | Initial event emitting run/thread IDs | [sdks/python/ag_ui/core/events.py:131]() |
| **ADKAgent** | Bridge agent implementation integrating Google ADK with AG-UI | [apps/dojo/src/agents.ts:34-34]() |
| **SessionManager** | Manages thread-to-session mapping and cleanup | [apps/dojo/src/agents.ts:138-154]() |
| **EventTranslator** | Converts native events into AG-UI protocol events | [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:55-107]() |
| **LangGraphAgent** | Agent providing LangGraph integration and streaming | [apps/dojo/src/agents.ts:21-21]() |

Sources for Section 6: [README.md:2-68](), [sdks/python/ag_ui/core/events.py:42-131](), [apps/dojo/src/agents.ts:3-154](), [apps/dojo/src/app/api/copilotkit/[integrationId]/[[...slug]]/route.ts:55-107]()