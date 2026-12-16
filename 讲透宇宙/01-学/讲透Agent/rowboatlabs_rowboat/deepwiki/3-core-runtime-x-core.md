<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 3 Core Runtime (@x/core) · fetched 2026-11-13 -->

# Core Runtime (@x/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/renderer/src/lib/spaces-rowboat.ts](apps/x/apps/renderer/src/lib/spaces-rowboat.ts)
- [apps/x/packages/core/docs/session-design.md](apps/x/packages/core/docs/session-design.md)
- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.test.ts](apps/x/packages/core/src/runtime/assembly/registry.test.ts)
- [apps/x/packages/core/src/runtime/assembly/registry.ts](apps/x/packages/core/src/runtime/assembly/registry.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/assembly/traits.ts](apps/x/packages/core/src/runtime/assembly/traits.ts)
- [apps/x/packages/core/src/runtime/sessions/api.ts](apps/x/packages/core/src/runtime/sessions/api.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.test.ts](apps/x/packages/core/src/runtime/sessions/sessions.test.ts)
- [apps/x/packages/core/src/runtime/sessions/sessions.ts](apps/x/packages/core/src/runtime/sessions/sessions.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/core/src/spaces/topic-agent.test.ts](apps/x/packages/core/src/spaces/topic-agent.test.ts)
- [apps/x/packages/core/src/spaces/topic-agent.ts](apps/x/packages/core/src/spaces/topic-agent.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/sessions.ts](apps/x/packages/shared/src/sessions.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



The `@x/core` package encapsulates the fundamental agent execution logic within Rowboat. It defines how agents process user input, interact with models and tools, manage conversational state, and handle various operational concerns like persistence and recovery. This page provides a high-level overview of the core components and their interrelationships, with links to child pages for in-depth technical specifications.

At its heart, the core runtime is built around an event-sourced model, where every significant action during an agent's "turn" is recorded as an immutable event. This design ensures durability, recoverability, and auditability of agent interactions.

## Turn Runtime

The `TurnRuntime` is the central orchestrator for executing a single agent turn. A turn begins with a user input and encompasses all subsequent agent activities, including model calls, tool invocations, and permission checks, until a final outcome (completion, failure, cancellation, or suspension) is reached. Each turn is durably persisted as an append-only JSONL event log, enabling deterministic recovery from crashes. The `reduceTurn` function, defined in [`@x/shared/src/turns.ts`](apps/x/packages/shared/src/turns.ts:32-33)(), reconstructs the current state of a turn by replaying its event log. The runtime also handles steering (accepting additional user messages mid-turn), sub-agent spawning, and enforcing turn limits.

For details, see [Turn Runtime](#3.1).

```mermaid
graph TD
    UserMessage["User Input (e.g., 'turn_created' event)"] --> TurnRuntime["TurnRuntime.createTurn()"]
    TurnRuntime --> TurnRepo["ITurnRepo.create()"]
    TurnRepo --> JSONLFile["Turn JSONL File"]
    TurnRuntime --> AdvanceTurn["TurnRuntime.advanceTurn()"]
    AdvanceTurn --> ModelRegistry["IModelRegistry.stream()"]
    ModelRegistry --> LLM["LLM (e.g., OpenAI, local)"]
    LLM --> ModelCallEvents["'model_call_requested', 'model_call_completed'"]
    ModelCallEvents --> ToolRegistry["IToolRegistry.resolve()"]
    ToolRegistry --> ToolInvocationEvents["'tool_invocation_requested'"]
    ToolInvocationEvents --> PermissionChecker["IPermissionChecker.check()"]
    PermissionChecker --> PermissionEvents["'tool_permission_required', 'tool_permission_resolved'"]
    PermissionEvents --> JSONLFile
    JSONLFile --> reduceTurn["reduceTurn() (state reconstruction)"]
    reduceTurn --> TurnOutcome["Turn Outcome (Completed, Failed, Suspended, Cancelled)"]

    subgraph "Turn Execution Flow"
        TurnRuntime
        AdvanceTurn
        ModelRegistry
        LLM
        ToolRegistry
        PermissionChecker
    end

    subgraph "Durable Storage"
        TurnRepo
        JSONLFile
        reduceTurn
    end

    style TurnRuntime fill:#ace,stroke:#333,stroke-width:2px
    style AdvanceTurn fill:#ace,stroke:#333,stroke-width:2px
    style ModelRegistry fill:#ace,stroke:#333,stroke-width:2px
    style ToolRegistry fill:#ace,stroke:#333,stroke-width:2px
    style PermissionChecker fill:#ace,stroke:#333,stroke-width:2px
    style TurnRepo fill:#f9f,stroke:#333,stroke-width:2px
    style JSONLFile fill:#f9f,stroke:#333,stroke-width:2px
    style reduceTurn fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Turn Runtime Core Flow
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:1-171](), [apps/x/packages/core/src/runtime/turns/runtime.ts:1-177](), [apps/x/packages/shared/src/turns.ts:1-185]()

## Sessions and Context

While the `TurnRuntime` manages individual turns, the session layer, implemented by `SessionsImpl`, provides a higher-level conversational context. A session is an ordered chain of turns, persisting as its own append-only JSONL file. It enforces the "one active turn per session" rule, manages queued user messages, and constructs the conversational context for each new turn by referencing previous turns. The session layer also handles routing external inputs (like human permission decisions or async tool results) to the correct active turn.

For details, see [Sessions and Context](#3.2).

```mermaid
graph TD
    UserMessage["User Message"] --> SessionsImpl["SessionsImpl.sendMessage()"]
    SessionsImpl --> SessionRepo["ISessionRepo.create()/append()"]
    SessionRepo --> SessionJSONL["Session JSONL File"]
    SessionsImpl --> TurnRuntime["ITurnRuntime.createTurn()"]
    TurnRuntime --> TurnJSONL["Turn JSONL File"]
    TurnRuntime --> TurnExecution["Turn Execution"]
    TurnExecution --> SessionsImpl_Update["SessionsImpl (updates session state)"]
    SessionsImpl_Update --> SessionJSONL
    SessionsImpl_Update --> SessionBus["ISessionBus (publishes events)"]
    SessionBus --> RendererUI["Renderer UI (e.g., chat view)"]

    subgraph "Session Management"
        SessionsImpl
        SessionRepo
        SessionJSONL
        SessionBus
    end

    subgraph "Turn Execution (delegated)"
        TurnRuntime
        TurnJSONL
        TurnExecution
    end

    style SessionsImpl fill:#ace,stroke:#333,stroke-width:2px
    style SessionRepo fill:#f9f,stroke:#333,stroke-width:2px
    style SessionJSONL fill:#f9f,stroke:#333,stroke-width:2px
    style TurnRuntime fill:#ace,stroke:#333,stroke-width:2px
    style TurnJSONL fill:#f9f,stroke:#333,stroke-width:2px
    style SessionBus fill:#ace,stroke:#333,stroke-width:2px
```
Title: Session Layer Interaction with Turn Runtime
Sources: [apps/x/packages/core/docs/session-design.md:1-191](), [apps/x/packages/core/src/runtime/sessions/sessions.ts:1-179](), [apps/x/packages/shared/src/sessions.ts]()

## Agent Assembly and Skills

Agents in Rowboat are defined by a system prompt, a model selection, and a set of tools. The `IAgentResolver` interface, implemented by `RealAgentResolver` and `InlineAgentResolver`, is responsible for resolving an agent request into an immutable `ResolvedAgentSnapshot` at the start of a turn. This snapshot includes the agent's `systemPrompt`, `model`, and `tools`. The system supports both predefined agents and inline agents, which can be constructed dynamically. The concept of "skills" refers to specialized capabilities (e.g., code-with-agents, spaces, voice) that can be composed into an agent's instruction set, often influencing the tools available or the system prompt.

For details, see [Agent Assembly and Skills](#3.3).

## Tool Catalog and Permissions

Agents interact with the external world through "tools." The `IToolRegistry` (implemented by `RealToolRegistry`) manages a catalog of available tools, each described by a `ToolDescriptor` that specifies its `toolId`, `name`, `description`, `inputSchema`, `execution` type (sync/async), and whether it `requiresHuman` permission. Before a tool is executed, the `IPermissionChecker` and `IPermissionClassifier` evaluate whether human approval is needed, based on the tool's metadata and the current turn's configuration. This ensures that sensitive operations are not performed without explicit user consent.

For details, see [Tool Catalog and Permissions](#3.4).

## Models and Providers

The `IModelRegistry` (implemented by `RealModelRegistry`) is responsible for managing and providing access to various language models. It handles model selection, including local models (Ollama/LM Studio) and cloud-based providers (Rowboat/ChatGPT). The registry resolves a `ModelDescriptor` into a `ResolvedModel` that can stream responses. Configuration for API keys and default model settings are managed through environment variables and configuration files.

For details, see [Models and Providers](#3.5).

## Background Agents and Schedules

Beyond interactive chat, `@x/core` supports background agents that operate on schedules or in response to specific events. This includes pre-built agents for tasks like email drafting or meeting preparation, as well as inline tasks. A background task runner and scheduler manage the execution of these agents, often leveraging the same `TurnRuntime` for their operations. Agent notes and live-note runners are also part of this system, allowing agents to record information or interact with live documents.

For details, see [Background Agents and Schedules](#3.6).

Sources:
- [apps/x/packages/core/docs/turn-runtime-design.md:1-171]()
- [apps/x/packages/core/docs/session-design.md:1-191]()
- [apps/x/packages/core/src/runtime/turns/runtime.ts:1-177]()
- [apps/x/packages/core/src/runtime/sessions/sessions.ts:1-179]()
- [apps/x/packages/shared/src/turns.ts:1-185]()
- [apps/x/packages/shared/src/sessions.ts]()
- [apps/x/packages/core/src/di/container.ts:1-110]()
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts:1-218]()
- [apps/x/packages/core/src/runtime/sessions/sessions.test.ts:1-210]()
- [apps/x/packages/shared/src/index.ts:1-39]()
- [apps/x/packages/core/src/spaces/topic-agent.ts:1-161]()
- [apps/x/packages/shared/src/turns.test.ts:1-254]()
- [apps/x/packages/core/src/spaces/topic-agent.test.ts:1-119]()

---

