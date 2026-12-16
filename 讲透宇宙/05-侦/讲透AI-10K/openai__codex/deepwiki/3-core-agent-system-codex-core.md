<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 3 Core Agent System (codex-core) · fetched 2026-11-19 -->

# Core Agent System (codex-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_delegate_tests.rs](codex-rs/core/src/codex_delegate_tests.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/compact.rs](codex-rs/core/src/compact.rs)
- [codex-rs/core/src/compact_remote_v2.rs](codex-rs/core/src/compact_remote_v2.rs)
- [codex-rs/core/src/compact_remote_v2_attempt.rs](codex-rs/core/src/compact_remote_v2_attempt.rs)
- [codex-rs/core/src/compact_tests.rs](codex-rs/core/src/compact_tests.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn.rs](codex-rs/core/src/session/turn.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/turn.rs](codex-rs/core/src/state/turn.rs)
- [codex-rs/core/src/tasks/compact.rs](codex-rs/core/src/tasks/compact.rs)
- [codex-rs/core/src/tasks/mod.rs](codex-rs/core/src/tasks/mod.rs)
- [codex-rs/core/src/tasks/regular.rs](codex-rs/core/src/tasks/regular.rs)
- [codex-rs/core/src/tasks/review.rs](codex-rs/core/src/tasks/review.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/tests/suite/compact.rs](codex-rs/core/tests/suite/compact.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)

</details>



The Core Agent System is the central orchestration layer of Codex, responsible for managing conversation turns, coordinating model API interactions, and maintaining session state. This document provides a high-level overview of the core engine that drives the Codex AI agent, focusing on the key abstractions, execution patterns, and relationships between subsystems.

For details on user interfaces interacting with this system, see [User Interfaces](#4). For information on tool execution and approval workflows, see [Tool System](#5). For configuration and permissions management, see [Sandbox and Approval Policies](#2.4).

## Architecture Overview

The Core Agent System implements a **Submission Queue (SQ) / Event Queue (EQ)** asynchronous communication pattern between frontends and the agent, as defined in the protocol crate [codex-rs/protocol/src/protocol.rs:1-4]().

Users issue requests such as prompts or approvals by submitting operations (`Op`) to the `CodexThread` interface [codex-rs/core/src/codex_thread.rs:51](). The agent processes these via internal `Session` objects [codex-rs/core/src/session/session.rs:74]() and emits events (`EventMsg`) back to the thread, which streams them to the UI.

Title: Core Agent Submission and Execution Flow
```mermaid
graph TB
    subgraph "Natural Language Space (Client)"
        UI["User Interface"] -->|"submit(Op)"| CodexThread["CodexThread"]
    end

    subgraph "Code Entity Space (codex-core)"
        CodexThread -->|"submission channel"| Session["Session"]
        ThreadManager["ThreadManager"] -->|"spawn()"| Session
        Session -->|"control messages"| AgentControl["AgentControl"]
    end

    subgraph "Model Communication"
        Session -->|"request"| ModelClientSession["ModelClientSession"]
        ModelClientSession -->|"response stream"| ModelAPI["Model API (OpenAI, LM Studio, Ollama)"]
    end

    ModelAPI -->|"ResponseEvent"| Session
    Session -->|"event channel"| CodexThread
    CodexThread -->|"rx_event"| UI

    style CodexThread stroke-dasharray: 5 5
    style Session stroke-width: 2px
```

This diagram highlights the core flow: user commands enter through `CodexThread` as ops, sessions execute turns interacting with model clients, and events stream back for UI consumption.

**Sources:**  
[codex-rs/protocol/src/protocol.rs:1-4](),  
[codex-rs/core/src/session/mod.rs:60-61](),  
[codex-rs/core/src/codex_thread.rs:51](),  
[codex-rs/core/src/thread_manager.rs:32-34]()

### Key Components Overview

| Component               | Role                                                                                | Location (lines)                     |
|-------------------------|-------------------------------------------------------------------------------------|------------------------------------|
| `Op`                    | Submission queue entries for user actions (prompts, approvals, interrupts).         | [codex-rs/protocol/src/protocol.rs:2325-2350]() |
| `EventMsg`              | Event queue entries for agent notifications (text, tool start/stop, errors).        | [codex-rs/protocol/src/protocol.rs:2075-2120]() |
| `Session`               | Core orchestrator managing turns, state, tools, and task lifecycle.                 | [codex-rs/core/src/session/session.rs:74-121]()|
| `TurnContext`           | Per-turn data such as environment, model settings, and permissions.                 | [codex-rs/core/src/session/turn_context.rs:68-85]() |
| `SessionTask`           | Trait for async tasks performing session work (Regular turn, Review, Compaction).   | [codex-rs/core/src/tasks/mod.rs:186-196]()    |
| `ThreadManager`         | Oversees threads, handling thread lifecycle, forks, and sub-agent sessions.         | [codex-rs/core/src/thread_manager.rs:1-168]()  |
| `AgentControl`          | Support for multi-agent coordination and inter-agent messaging.                     | [codex-rs/core/src/agent/api.rs:1-10]()      |
| `SharedModelProvider`    | Handles communication with language model providers via streaming APIs.            | [codex-rs/core/src/session/session.rs:126]()     |

**Sources:**  
[codex-rs/core/src/session/session.rs:74-121](),  
[codex-rs/core/src/tasks/mod.rs:186-196](),  
[codex-rs/core/src/thread_manager.rs:1-168](),  
[codex-rs/core/src/session/turn_context.rs:68-85](),  
[codex-rs/core/src/agent/api.rs:1-10](),  
[codex-rs/core/src/session/session.rs:126]()

## Session Lifecycle

At the heart of Codex execution is the `Session` entity, representing a single agent's stateful context tied to a conversation thread. The session manages one active task at a time, such as processing user input or running a review [codex-rs/core/src/session/session.rs:73-74]().

Title: Session Task Execution and Turn Lifecycle
```mermaid
stateDiagram-v2
    [*] --> ThreadManager_Start_Thread: "ThreadManager::start_thread()"
    ThreadManager_Start_Thread --> Session_Spawn: "Session::spawn()"
    Session_Spawn --> Session_Idle: "Begin session loop"
    Session_Idle --> Session_Receive_User_Op: "Op::UserInput received"
    Session_Receive_User_Op --> Session_Run_Task: "SessionTask::run()"
    Session_Run_Task --> ToolExec: "ToolRouter::call()"
    ToolExec --> Session_Run_Task: "DynamicToolResponse"
    Session_Run_Task --> Session_Idle: "TurnCompleteEvent / TaskFinished"
    Session_Idle --> Session_Terminated: "Cancelled (CancellationToken)"
    Session_Terminated --> [*]
```

- The `ThreadManager` starts or resumes threads, which wrap a `Session` [codex-rs/core/src/thread_manager.rs:32-38]().
- The `Session` listens on a submission queue and drives turn execution tasks implementing the `SessionTask` trait [codex-rs/core/src/tasks/mod.rs:186-196]().
- Each `SessionTask` instance ties to a workflow (regular chat turn, compaction, review) [codex-rs/core/src/tasks/mod.rs:183-185]().
- During turns, `Session` routes tool calls via `ToolRouter`, handles model streaming, and emits events [codex-rs/core/src/session/turn.rs:60-64]().
- The session serializes state changes and observes cancellation tokens allowing user interrupts [codex-rs/core/src/session/session.rs:107-108]().

This lifecycle ensures resource-efficient serialization of agent work and responsiveness to user requests [codex-rs/core/src/session/session.rs:74-121]().

### Multi-Agent Coordination

Codex supports multi-agent setups where a main agent may spawn specialized sub-agents (e.g., review, guardian). Key facets include:

- **Multi-Agent Versions:** Codex supports versioned multi-agent protocols (e.g., `MultiAgentVersion::V2`) that influence agent interactions, interruption signals, and turn rendering [codex-rs/protocol/src/protocol.rs:145-146]().
- **Inter-Agent Communication:** Agents communicate via structured messages (`InterAgentCommunication`) mediated by `AgentControl`, enabling messages and requests to cross agent boundaries [codex-rs/core/src/thread_manager.rs:159-165]().
- **Thread Graph Persistence:** The `codex_agent_graph_store` crate maintains parent/child thread relationships to archive session lineage and enable UI navigation and debugging [codex-rs/core/src/thread_manager.rs:43-44]().

These multi-agent constructs enable advanced workflows, such as background checks and layered review processes, enhancing Codex’s safety and extensibility.

**Sources:**  
[codex-rs/protocol/src/protocol.rs:145-146](),  
[codex-rs/core/src/thread_manager.rs:43-44](),  
[codex-rs/core/src/thread_manager.rs:159-165](),  
[codex-rs/core/src/session/session.rs:73-121](),  
[codex-rs/core/src/tasks/mod.rs:183-196]()

## Model Client and API Communication

The Core Agent System communicates with language models via the `SharedModelProvider` abstraction, managing streaming request/responses with retry logic and local model provider integrations [codex-rs/core/src/session/session.rs:126]().

- The `Session`'s `provider` field holds the `SharedModelProvider` [codex-rs/core/src/session/session.rs:126]() for configuration.
- The `SharedModelsManager` handles model discovery, caching, TTL-based refresh, and metadata overrides to reflect dynamic configuration [codex-rs/core/src/session/mod.rs:102-104]().
- Model clients connect to different backends like OpenAI, LM Studio or Ollama via pluggable session clients with either HTTP or websocket transports.
- Specialized support covers delta events for reasoning content and section breaks, supporting structured and interactive assistant outputs [codex-rs/core/src/session/turn.rs:113-122]().

This layered client abstraction supports modular addition of new model providers and transport mechanisms.

**Sources:**  
[codex-rs/core/src/session/session.rs:126](),  
[codex-rs/core/src/session/mod.rs:102-104](),  
[codex-rs/core/src/session/turn.rs:113-122]()

## Turn Execution and Prompt Construction

The agent executes turns asynchronously, transforming user input into model calls and processing streamed outputs.

### Turn Execution Flow

1. **Turn Context Setup:** Each turn initializes a `TurnContext` instance capturing the model, environments, developer and enforcement instructions, and permissions [codex-rs/core/src/session/turn_context.rs:69-85]().
2. **Hooks Execution:** Pre-turn and pre-tool-use hooks run in the hooks engine to support telemetry, input validation, or modifications [codex-rs/core/src/session/turn.rs:23-32]().
3. **Auto-Compaction:** Token budget limits trigger inline compaction tasks to reduce history token count before sending prompts [codex-rs/core/src/session/turn.rs:13-15]().
4. **Tool Routing & Execution:** If the model output requests tool operations, `ToolRouter` dispatches to appropriate handlers asynchronously [codex-rs/core/src/session/turn.rs:60-64]().

### State Tracking and Persistence

- The session state is incrementally updated via streaming event flow, providing fine-grained turn progress.
- Events propagate through `ResponseEvent → EventMsg` translation layers, synchronizing with the session for persistence and UI updates [codex-rs/core/src/session/turn.rs:116]().
- Rollout persistence logs full turn event histories for recovery and replay [codex-rs/core/src/codex_thread.rs:27]().
- Token usage per turn is tracked for budgeting and analytics [codex-rs/core/src/tasks/mod.rs:46]().

These layers enable responsive, interruptible turn execution while safeguarding token budgets and state integrity.

**Sources:**  
[codex-rs/core/src/session/turn_context.rs:69-85](),  
[codex-rs/core/src/session/turn.rs:13-32](),  
[codex-rs/core/src/session/turn.rs:60-64](),  
[codex-rs/core/src/session/turn.rs:116](),  
[codex-rs/core/src/codex_thread.rs:27](),  
[codex-rs/core/src/tasks/mod.rs:46]()

## Core Subsystems and Related Documentation

The Core Agent System spans multiple specialized subsystems. These are documented in dedicated child pages, linked below:

- **[Codex Interface and Session Lifecycle](#3.1)**: Describes the `CodexThread` API implementing submission and event processing loops, session spawn/resume/fork semantics, and thread lifecycle management [codex-rs/core/src/codex_thread.rs:51-70]().
- **[Model Client and API Communication](#3.2)**: Details the `ModelClient` abstraction, differences between session-scoped and turn-scoped clients, websocket vs HTTP transports, retry strategies, and integrations with LM Studio/Ollama providers.
- **[Turn Execution and Prompt Construction](#3.3)**: Covers `TurnContext` lifecycle, prompt construction with cached prefixes, override patterns, authentication headers, and the `prompts` crate which provides template systems for compact, review, goals, permissions, and realtime prompts [codex-rs/core/src/session/turn_context.rs:69-85]().
- **[Event Processing and State Management](#3.4)**: Explains the translation of `ResponseEvent` stream items into agent `EventMsg`s, event emission, and how session state is synchronized and persisted [codex-rs/core/src/session/turn.rs:116]().
- **[Conversation History Management](#3.5)**: Details the `ContextManager`, storage and normalization of `ResponseItem`s, token estimation, and the history lifecycle. Includes child pages for compaction and rollout persistence.
- **[Thread Management and Multi-Agent](#3.6)**: Describes the `ThreadManager`, handling primary and sub-agent threads (review, guardian, custom), thread switching, and use of the `agent-graph-store` crate to persist thread topology [codex-rs/core/src/thread_manager.rs:32-44]().
- **[Session Tasks and Turn State](#3.7)**: Documents the `SessionTask` trait, asynchronous task lifecycles including spawn and abort operations, and token usage tracking within `TurnState` [codex-rs/core/src/tasks/mod.rs:186-196]().
- **[Models Manager](#3.8)**: Covers model discovery, remote fetch, caching with TTL, and `ModelInfo` resolution including overrides. Explains the `models-manager` crate and collaboration mode presets [codex-rs/core/src/session/mod.rs:102-104]().
- **[Memories System](#3.9)**: Describes the multi-phase conversation memory extraction and consolidation system, storage, and memory injection at startup.
- **[Realtime Conversation](#3.10)**: Details realtime interaction APIs (WebSocket, WebRTC) for low-latency audio and text, session lifecycle management, protocol versions, and native WebRTC support through the `realtime-webrtc` crate [codex-rs/core/src/session/mod.rs:54]().
- **[Hooks System](#3.11)**: Documents the hooks engine, supporting hook event types like pre/post tool use, session start/stop, and prompt submit. Explains `HooksConfig`, event discovery, dispatch pipeline, and abort semantics [codex-rs/core/src/session/mod.rs:93-94]().
- **[Network Proxy](#3.12)**: Explains the sandboxed network proxy enforcing HTTP/SOCKS5 policies, allow/deny configuration, read-only limited mode, MITM capability, and integration with permission profiles [codex-rs/core/src/session/mod.rs:105-106]().
- **[Goal Extension and State Runtime](#3.13)**: Documents the goal tracking framework with objectives, token budgets, status management for threads, and the SQLite-backed runtime managing goals, logs, memories, jobs, and remote control enrollment.

---

This page is intended to provide engineers with a high-level understanding of the core agent engine foundation. For deep technical detail, please refer to each subsystem’s dedicated child page.

**Sources:**  
[codex-rs/protocol/src/protocol.rs:1-152](),  
[codex-rs/core/src/session/session.rs:74-121](),  
[codex-rs/core/src/tasks/mod.rs:183-196](),  
[codex-rs/core/src/session/turn_context.rs:69-85](),  
[codex-rs/core/src/thread_manager.rs:32-44](),  
[codex-rs/core/src/codex_thread.rs:27-51](),  
[codex-rs/core/src/session/mod.rs:54-106](),  
[codex-rs/core/src/session/turn.rs:13-116]()

---

