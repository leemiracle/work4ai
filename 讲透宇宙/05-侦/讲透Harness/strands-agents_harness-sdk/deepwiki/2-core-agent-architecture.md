<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 2 Core Agent Architecture · fetched 2026-11-13 -->

# Core Agent Architecture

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
- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)

</details>



This page provides a high-level overview of the `Agent` abstraction shared across both the TypeScript (`strands-ts`) and Python (`strands-py`) SDKs. The core architecture centers on a managed execution loop (ReAct pattern), a dynamic hook and event system, extensible middleware pipelines, tool execution strategies, and robust conversation and context management. 

Because this is a parent page, it covers high-level concepts and relationships. For deep technical details, refer to the language-specific and subsystem child pages:
- **TypeScript Agent & Hook System**: See [TypeScript Agent & Hook System](#2.1) (covers `Agent` class, stream/invoke API, `HookableEvent` hierarchy, `InvocationState`, `AgentResult`, `ToolCaller`, and middleware).
- **Python Agent & Event Loop**: See [Python Agent & Event Loop](#2.2) (covers `Agent.__call__`, `invoke_async`, `stream_async`, `event_loop_cycle`, `TypedEvent` hierarchy, and `_middleware`).
- **Tool System**: See [Tool System](#2.3) (covers `@tool`, `FunctionTool`, `ToolRegistry`, executors, and delegation).
- **Conversation Management**: See [Conversation Management](#2.4) (covers `SlidingWindow`, `Summarizing`, and `Null` conversation managers).
- **Context Manager & Stash**: See [Context Manager & Stash](#2.5) (covers offloading strategies, stash persistence, retrieval tool, and agentic context mode).
- **Message & Content Types**: See [Message & Content Types](#2.6) (covers text, image, document, reasoning, and citation block type systems).

Sources: [strands-ts/src/agent/agent.ts:1-158](), [strands-py/src/strands/agent/agent.py:1-115]()

---

## The Agent Loop

The `Agent` class orchestrates the interaction between user input, model reasoning, and tool execution. It follows a cyclic pattern where the model generates content or tool calls, and the agent executes those tools before returning control to the model for further reasoning.

### Execution Flow
1. **Initialization**: The agent initializes its `Model`, `ToolRegistry`, and `ConversationManager` [strands-ts/src/agent/agent.ts:33-49]().
2. **Input Processing**: User prompts are accepted via `InvokeArgs` (string, messages, or content blocks) and appended to the history [strands-ts/src/types/agent.ts:59-68]().
3. **Model Inference**: The agent calls the model, utilizing streaming to provide real-time feedback through events like `ModelStreamUpdateEvent` [strands-ts/src/hooks/events.ts:81-89]().
4. **Tool Execution**: If the model emits tool calls, the agent dispatches them via a `ToolExecutor` supporting `concurrent` or `sequential` strategies [strands-ts/src/agent/agent.ts:153-153]().
5. **Recurrence**: Results are fed back into history, and the loop repeats until a `StopReason` (such as `endTurn`, `limitTurns`, or `cancelled`) is reached [strands-ts/src/types/agent.ts:155-180]().

**Diagram: Agent Loop Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt"]
        Output["Assistant Response"]
    end

    subgraph "Code Entity Space"
        Loop["event_loop_cycle"]
        AgentClass["Agent"]
        Registry["ToolRegistry"]
        ModelBase["Model"]
    end

    Input --> AgentClass
    AgentClass --> Loop
    Loop --> ModelBase
    Loop --> Registry
    ModelBase --> Output
    
    style AgentClass stroke-dasharray: 5 5
    style Loop stroke-dasharray: 5 5
```
Sources: [strands-ts/src/agent/agent.ts:130-153](), [strands-py/src/strands/agent/agent.py:145-185](), [strands-py/src/strands/event_loop/event_loop.py:30-40]()

---

## Hooks and Event System

The SDK uses a sophisticated event-driven architecture to allow developers to observe, modify, or interrupt agent behavior without subclassing the core `Agent`.

- **TypeScript Hooks**: Manages callbacks for specific `HookableEvent` types such as `BeforeToolCallEvent` or `AfterModelCallEvent` via `HookRegistry` [strands-ts/src/hooks/events.ts:75-98]().
- **Python Events**: Emits `TypedEvent` objects (e.g., `ModelMessageEvent`, `AgentResultEvent`) through an async generator in the event loop [strands-py/src/strands/types/_events.py:26-37]().

### Lifecycle Events Matrix
| Event Category | Purpose | Key Entities |
| :--- | :--- | :--- |
| **Lifecycle** | Brackets operations (Before/After) | `BeforeInvocationEvent`, `AfterInvocationEvent` [strands-ts/src/hooks/events.ts:139-164]() |
| **State-Change** | Signals mutation | `MessageAddedEvent`, `InitializedEvent` [strands-ts/src/hooks/events.ts:117-133]() |
| **Data/Update** | Wraps streaming or final data | `ModelStreamUpdateEvent`, `AgentResultEvent` [strands-ts/src/hooks/events.ts:81-89]() |

Sources: [strands-ts/src/hooks/events.ts:73-98](), [strands-py/src/strands/types/_events.py:26-37]()

---

## Tool Execution and Registration

Agents are augmented by tools registered in a `ToolRegistry`. Tools can be simple functions, Model Context Protocol (MCP) clients, or other agents wrapped as tools.

- **Registration**: Tools are gathered during initialization from decorators, modules, or explicit lists [strands-py/src/strands/agent/agent.py:189-198]().
- **Execution**: The agent manages `ToolUseBlock` objects emitted by the model, handles execution via `ToolCaller`, and returns `ToolResultBlock` entries to conversation history [strands-ts/src/agent/agent.ts:22-25]().
- **Structured Output**: A specialized `StructuredOutputTool` forces the model to return data conforming to a specific schema [strands-ts/src/agent/agent.ts:90-90]().

Sources: [strands-ts/src/agent/agent.ts:38-96](), [strands-py/src/strands/agent/agent.py:83-88]()

---

## State and Conversation Management

Managing context windows and persisting agent state is critical for long-running or durable agent workflows.

**Diagram: State Management Entity Mapping**
```mermaid
graph LR
    subgraph "Context Management"
        CM["ConversationManager"]
        SWCM["SlidingWindowConversationManager"]
    end

    subgraph "Persistence"
        SM["SessionManager"]
        CKPT["Checkpoint"]
    end

    subgraph "State Containers"
        AS["AgentState"]
        IS["InvocationState"]
    end

    CM -- implements --> SWCM
    SM -- manages --> AS
    CKPT -- pauses --> IS
```
Sources: [strands-ts/src/agent/agent.ts:47-49](), [strands-py/src/strands/agent/agent.py:108-112](), [strands-ts/src/session/session-manager.ts:124-128]()

- **Conversation Managers**: Handle history truncation or summarization when context limits are approached [strands-ts/src/agent/agent.ts:47-49]().
- **Checkpoints**: Provide pause points at cycle boundaries for durable execution, allowing agents to be rehydrated via a `SessionManager` [strands-ts/src/experimental/checkpoint.ts:8-12]().
- **Session Managers**: Handle serialization and storage of messages and agent state across executions [strands-ts/src/session/session-manager.ts:124-160]().

Sources: [strands-ts/src/agent/agent.ts:47-49](), [strands-ts/src/session/session-manager.ts:124-160]()

---

