<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 2 Core SDK Architecture · fetched 2026-11-13 -->

# Core SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agentscope/agent/_agent.py](src/agentscope/agent/_agent.py)
- [src/agentscope/event/_event.py](src/agentscope/event/_event.py)
- [src/agentscope/message/_base.py](src/agentscope/message/_base.py)
- [tests/agent_basic_test.py](tests/agent_basic_test.py)
- [tests/agent_interrupt_test.py](tests/agent_interrupt_test.py)
- [tests/compress_context_test.py](tests/compress_context_test.py)
- [tests/event_test.py](tests/event_test.py)
- [tests/event_to_message_test.py](tests/event_to_message_test.py)
- [tests/hitl_external_execution_test.py](tests/hitl_external_execution_test.py)
- [tests/hitl_user_confirmation_test.py](tests/hitl_user_confirmation_test.py)

</details>



The AgentScope SDK layer provides the fundamental building blocks for creating autonomous agents. It defines the core `Agent` class [src/agentscope/agent/_agent.py:125-135](), the reasoning-acting loop, a sophisticated middleware system for intercepting execution, state management, permission enforcement [src/agentscope/agent/_agent.py:202-204](), and a robust message/event bus [src/agentscope/event/_event.py:25-68]().

As a parent page, this section offers a high-level overview of the SDK architecture. For deep technical details, refer to the child pages linked throughout.

Sources: [src/agentscope/agent/_agent.py:125-135](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:25-68]()

## Agent & ReAct Loop

The `Agent` class [src/agentscope/agent/_agent.py:125-135]() is the primary entity in the SDK. It orchestrates the interaction between a language model, a toolkit, internal state, and optional middlewares. The core of its execution is the **Reasoning-Acting (ReAct)** loop, which allows the agent to iteratively think, call tools, and process results until a task is completed or interrupted.

Key configurations and interfaces include:
*   `reply` and `reply_stream`: High-level coroutines and async generators for generating full responses and streaming events [src/agentscope/agent/_agent.py:128-187]().
*   `ReActConfig`: Controls loop parameters such as maximum iterations [src/agentscope/agent/_agent.py:140-140]().
*   `ContextConfig`: Manages trigger ratios, compression prompts, and tool result limits [src/agentscope/agent/_config.py:51-165]().
*   `InjectionConfig`: Controls runtime state injection like wall-clock time and task context [src/agentscope/agent/_agent.py:141-141]().

For details, see [Agent & ReAct Loop](#2.1).

Sources: [src/agentscope/agent/_agent.py:125-187]()

### SDK Component Interaction Diagram
```mermaid
graph TD
    subgraph "Code Entity Space"
        AgentNode["Agent"]
        MiddlewareNode["MiddlewareBase"]
        StateNode["AgentState"]
        ToolkitNode["Toolkit"]
        PermissionEngineNode["PermissionEngine"]
    end

    AgentNode -->|"wraps execution with"| MiddlewareNode
    AgentNode -->|"persists/loads"| StateNode
    AgentNode -->|"executes tools via"| ToolkitNode
    AgentNode -->|"validates actions with"| PermissionEngineNode
```
Sources: [src/agentscope/agent/_agent.py:125-204](), [src/agentscope/state/_state.py:1-21]()

## Middleware System

AgentScope employs an interception system based on `MiddlewareBase`. Middlewares can be injected into an agent to modify its behavior (e.g., adding RAG, logging, TTS, or long-term memory) without altering the core agent source code. Supported patterns include:
1.  **Onion Pattern**: Wraps execution points such as `on_reply`, `on_reasoning`, `on_acting`, and `on_model_call`.
2.  **Transformer Pattern**: Sequentially modifies data payloads like system prompts.

For details, see [Middleware System](#2.2).

Sources: [src/agentscope/agent/_agent.py:134-134]()

## Messages & Events

Communication and streaming updates in AgentScope are handled via structured message objects and agent events:
*   **Messages**: Structured objects (`Msg`, `AssistantMsg`, `UserMsg`, `SystemMsg`) representing conversation history and outputs, containing typed `ContentBlock` elements [src/agentscope/message/_base.py:70-98]().
*   **Events**: Fine-grained signals defined in the `AgentEvent` hierarchy (e.g., `TextBlockDeltaEvent`, `ToolCallStartEvent`, `ModelCallEndEvent`) emitted during `reply_stream` execution [src/agentscope/event/_event.py:25-68]().

For details, see [Messages & Events](#2.3).

Sources: [src/agentscope/message/_base.py:70-98](), [src/agentscope/event/_event.py:25-68]()

## State Management

The `AgentState` class encapsulates all persistent data for an agent, enabling seamless serialization and session resumption. It includes:
*   **Context**: The uncompressed conversation history (`list[Msg]`).
*   **Summary**: Compressed memory for long-running sessions governed by `ContextConfig` [src/agentscope/agent/_agent.py:139-139]().
*   **ToolContext**: Caches for file tools and activated tool groups.
*   **ReplyContext**: Metadata for the active reply, tracking iteration counts and structured output schemas [src/agentscope/agent/_agent.py:35-35]().

Sources: [src/agentscope/agent/_agent.py:34-35](), [src/agentscope/agent/_agent.py:139-139]()

## Permission Engine & HITL

The `PermissionEngine` governs tool execution safety [src/agentscope/agent/_agent.py:202-204](). It evaluates rules to determine if an action should be allowed, denied, or require **Human-In-The-Loop (HITL)** confirmation.
*   **HITL Flow**: When a rule returns a prompt requirement, the agent emits a `RequireUserConfirmEvent` [src/agentscope/event/_event.py:59-60]() and pauses execution until a `UserConfirmResultEvent` is received [src/agentscope/event/_event.py:62-62]().
*   **File Permissions**: Built-in tools integrate with the permission context to enforce safe path boundaries and sensitive file checks.

For details, see [Permission Engine & HITL](#2.4).

Sources: [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:59-62]()

## Pipelines, Console & A2A

Beyond individual agents, the SDK offers higher-level orchestration and interaction channels:
*   **Pipelines**: `PipelineProtocol` and workflow pipelines manage multi-step goals.
*   **Interactive Console**: Terminal-based rendering handles event streams and HITL prompt handling.
*   **A2A Integration**: Agent-to-agent protocol client-server communication.

For details, see [Pipelines, Console & A2A](#2.5).

Sources: [src/agentscope/agent/_agent.py:125-135]()

### Natural Language to Code Entity Space Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_A["TheAgent"]
        NL_M["AgentMemory"]
        NL_P["HumanApproval"]
        NL_E["RealtimeEvents"]
        NL_T["FileTools"]
    end

    subgraph "CodeEntitySpace"
        C_A["Agent"]
        C_M["AgentState"]
        C_P["PermissionEngine"]
        C_E["AgentEvent"]
        C_T["Toolkit"]
    end

    NL_A --- C_A
    NL_M --- C_M
    NL_P --- C_P
    NL_E --- C_E
    NL_T --- C_T
```
Sources: [src/agentscope/agent/_agent.py:125-135](), [src/agentscope/state/_state.py:1-21](), [src/agentscope/agent/_agent.py:202-204](), [src/agentscope/event/_event.py:25-68]()

### Execution Pipeline Space Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageConcepts"
        NL_Loop["ReasoningActingLoop"]
        NL_Middleware["CustomInterception"]
    end

    subgraph "CodeEntities"
        C_Agent["Agent"]
        C_Middleware["MiddlewareBase"]
    end

    NL_Loop -->|"implemented by"| C_Agent
    NL_Middleware -->|"subclassed from"| C_Middleware
```
Sources: [src/agentscope/agent/_agent.py:125-135]()

---

