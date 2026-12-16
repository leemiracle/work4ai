<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent.rs](crates/jcode-app-core/src/agent.rs)
- [crates/jcode-app-core/src/agent/response_recovery.rs](crates/jcode-app-core/src/agent/response_recovery.rs)
- [crates/jcode-app-core/src/agent/turn_execution.rs](crates/jcode-app-core/src/agent/turn_execution.rs)
- [crates/jcode-app-core/src/agent/turn_loops.rs](crates/jcode-app-core/src/agent/turn_loops.rs)
- [crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs](crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs)
- [crates/jcode-app-core/src/agent_tests.rs](crates/jcode-app-core/src/agent_tests.rs)
- [crates/jcode-app-core/src/server.rs](crates/jcode-app-core/src/server.rs)
- [crates/jcode-app-core/src/server/client_session.rs](crates/jcode-app-core/src/server/client_session.rs)
- [crates/jcode-app-core/src/server/client_session_tests.rs](crates/jcode-app-core/src/server/client_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_session.rs](crates/jcode-app-core/src/server/comm_session.rs)
- [crates/jcode-app-core/src/server/comm_session_tests.rs](crates/jcode-app-core/src/server/comm_session_tests.rs)
- [crates/jcode-app-core/src/server/debug_session_admin.rs](crates/jcode-app-core/src/server/debug_session_admin.rs)
- [crates/jcode-app-core/src/server/headless.rs](crates/jcode-app-core/src/server/headless.rs)
- [crates/jcode-app-core/src/server/swarm.rs](crates/jcode-app-core/src/server/swarm.rs)
- [crates/jcode-app-core/src/tool/communicate.rs](crates/jcode-app-core/src/tool/communicate.rs)
- [crates/jcode-app-core/src/tool/communicate_tests.rs](crates/jcode-app-core/src/tool/communicate_tests.rs)
- [crates/jcode-base/src/prompt/swarm_prompt.md](crates/jcode-base/src/prompt/swarm_prompt.md)
- [crates/jcode-message-types/src/lib.rs](crates/jcode-message-types/src/lib.rs)
- [crates/jcode-tui/src/tui/app/tests/reasoning_region.rs](crates/jcode-tui/src/tui/app/tests/reasoning_region.rs)
- [crates/jcode-tui/src/tui/app/turn.rs](crates/jcode-tui/src/tui/app/turn.rs)
- [crates/jcode-tui/src/tui/ui_tests/prepare.rs](crates/jcode-tui/src/tui/ui_tests/prepare.rs)

</details>



The `jcode` system is built on a high-performance, single-server multi-client architecture designed for long-running agentic workflows [docs/SERVER_ARCHITECTURE.md:11-13](). It separates heavy background tasks—such as LLM interaction via `crates/jcode-app-core/src/agent/turn_execution.rs`, tool execution, and session state management—from user interfaces, enabling multiple TUI clients, web gateways, or background processes to interact concurrently with shared agent sessions [crates/jcode-app-core/src/server.rs:63-124]().

### System Overview

The architecture centers around a central `ServerRuntime` managed within `crates/jcode-app-core/src/server/runtime.rs` that coordinates a registry of `Agent` instances (`SessionAgents`) [crates/jcode-app-core/src/server.rs:63-124](). Each `Agent` represents an independent conversation session equipped with its own history, tool registry, and memory context [crates/jcode-app-core/src/server.rs:84](). The workspace is decomposed into modular crates to enforce strict compilation-isolation and manage memory footprints [docs/MODULAR_ARCHITECTURE_RFC.md:37-43]().

#### Key Architectural Components
*   **Server/Client Split**: A background daemon manages session persistence and IPC routing over Unix domain sockets [docs/SERVER_ARCHITECTURE.md:11-20]() [crates/jcode-app-core/src/server.rs:111]().
*   **Agent Runtime**: Manages the turn-based state machine, context compaction, and LLM streaming via `crates/jcode-app-core/src/agent.rs` and `crates/jcode-app-core/src/agent/turn_loops.rs`.
*   **Tool Registry**: A modular system (`crates/jcode-app-core/src/tool.rs`) registering built-in tools, session skills, and dynamic Model Context Protocol (MCP) clients (`SharedMcpPool`) [crates/jcode-app-core/src/server.rs:83]() [crates/jcode-app-core/src/server/util.rs:98]().
*   **Provider Abstraction**: A unified `Provider` trait interface implemented across multiple backends with failover support [crates/jcode-app-core/src/server.rs:88]() [crates/jcode-app-core/src/server/turn_failover.rs]().
*   **Swarm Coordination**: Coordinates multi-agent topologies where coordinator agents (`SwarmState`) spawn worker sessions and distribute plans (`VersionedPlan`) [crates/jcode-app-core/src/server.rs:79-86]() [crates/jcode-app-core/src/server/client_session.rs:6-14]().

### Structural Diagram: System Connectivity

Title: System Connectivity Architecture

```mermaid
graph TD
    User["User(NaturalLanguageSpace)"] -- "Request::Message" --> Client["RemoteConnection(jcode-tui)"]
    Client -- "Stream(UnixSocket)" --> Srv["ServerRuntime(crates/jcode-app-core/src/server/runtime.rs)"]
    
    subgraph "ServerSpace"
        Srv -- "SessionAgents" --> Agt["Agent(crates/jcode-app-core/src/agent.rs)"]
        Agt -- "run_once_streaming_mpsc()" --> Loop["ClientLifecycle(crates/jcode-app-core/src/server/client_lifecycle.rs)"]
        
        subgraph "AgentRuntime"
            Loop -- "Provider::complete" --> LLM["ProviderTrait(crates/jcode-app-core/src/server.rs:88)"]
            Loop -- "Registry::execute" --> Tools["Registry(crates/jcode-app-core/src/server/headless.rs:61)"]
        end
        
        Tools -- "Tool::execute" --> Disk["Filesystem/Shell/Swarm"]
    end
    
    LLM -- "StreamEvent" --> Loop
    Loop -- "ServerEvent" --> Client
    Client -- "ratatui" --> UI["TerminalDisplay"]
```
Sources: [crates/jcode-app-core/src/server.rs:63-111](), [crates/jcode-app-core/src/agent.rs:1-57](), [crates/jcode-app-core/src/server/client_lifecycle.rs:1]()

---

### 2.1 Server and Client Lifecycle

The server lifecycle is managed by a persistent background daemon accepting client connections over Unix domain sockets [docs/SERVER_ARCHITECTURE.md:11-20](). The `client_lifecycle` module handles connection loops, session attachment, takeover semantics, and disconnect cleanup graces [crates/jcode-app-core/src/server.rs:13](). The server supports seamless hot-reloading (`/reload`), executing `exec()` into an updated binary while preserving active client sockets and session state [docs/SERVER_ARCHITECTURE.md:143-150]() [crates/jcode-app-core/src/server/reload.rs](). A separate debug socket facilitates out-of-band administration [docs/SERVER_ARCHITECTURE.md:21]() [crates/jcode-app-core/src/server/debug.rs]().

For details, see [Server and Client Lifecycle](#2.1).

Sources: [docs/SERVER_ARCHITECTURE.md:11-150](), [crates/jcode-app-core/src/server.rs:11-55]()

---

### 2.2 Agent Runtime

The agent runtime revolves around the `Agent` struct and its asynchronous state machine execution implemented across `crates/jcode-app-core/src/agent/turn_execution.rs`, `crates/jcode-app-core/src/agent/turn_loops.rs`, and `crates/jcode-app-core/src/agent/turn_streaming_mpsc.rs`. It handles turn execution loops, multi-producer single-consumer (mpsc) streaming channels, response error recovery, status tracking, and process cancellation through the global turn cancel registry [crates/jcode-app-core/src/server/client_session.rs:130](). It also processes asynchronous interrupts and subagent dispatch routines [crates/jcode-app-core/src/agent.rs:10]().

For details, see [Agent Runtime](#2.2).

Sources: [crates/jcode-app-core/src/agent.rs:1-63](), [crates/jcode-app-core/src/server/client_session.rs:110-131]()

---

### 2.3 Tool Registry and Built-in Tools

The tool system utilizes a central `Registry` that handles base tools, per-session additions, and Model Context Protocol (MCP) tool aggregation [crates/jcode-app-core/src/server.rs:83]() [crates/jcode-app-core/src/tool/communicate.rs](). Tools implement the `Tool` trait taking a `ToolContext` struct for environment inspection, output truncation, and batch execution discovery [crates/jcode-app-core/src/tool.rs:47](). Built-in tooling spans file manipulation, shell execution (`crates/jcode-app-core/src/tool/communicate.rs`), and browser automation.

For details, see [Tool Registry and Built-in Tools](#2.3).

Sources: [crates/jcode-app-core/src/server.rs:83](), [crates/jcode-app-core/src/tool/communicate.rs:1-17]()

---

### 2.4 Client-Server Protocol

Communication between clients and the daemon is governed by the `jcode-protocol` crate, defining typed request and server event enums [docs/MODULAR_ARCHITECTURE_RFC.md:114](). It standardizes communication formats, history synchronization payloads, and transport framing tested by rigorous randomized protocol test suites [docs/MODULAR_ARCHITECTURE_RFC.md:114]().

For details, see [Client-Server Protocol](#2.4).

Sources: [docs/MODULAR_ARCHITECTURE_RFC.md:114]()

---

### 2.5 Task State, Todos and Quality Gates

Task tracking, structured plans, and goals are modeled inside `jcode-task-types` and `crates/jcode-base/src/todo.rs` [docs/MODULAR_ARCHITECTURE_RFC.md:119](). The `TodoTool` allows agents to dynamically update progress, while quality-gate observations, auto-poke digests, and real-time TUI status renderers provide continuous feedback on task execution [crates/jcode-tui/src/tui/app/commands_overnight.rs:48]().

For details, see [Task State, Todos and Quality Gates](#2.5).

Sources: [docs/MODULAR_ARCHITECTURE_RFC.md:119](), [crates/jcode-tui/src/tui/app/commands_overnight.rs:48]()

---

### Core Data Flow: Message Processing

Title: Message Processing Data Flow

```mermaid
sequenceDiagram
    participant C as "Client(jcode-tui)"
    participant S as "ServerRuntime(crates/jcode-app-core/src/server/runtime.rs)"
    participant A as "Agent(crates/jcode-app-core/src/agent.rs)"
    participant P as "Provider(jcode-provider-core)"
    participant T as "Registry(jcode-app-core/src/tool.rs)"

    C->>S: "Request::Message(JSON)"
    S->>A: "run_once_streaming_mpsc()"
    A->>P: "Provider::complete()"
    P-->>A: "StreamEvent::TextDelta"
    A-->>C: "ServerEvent::TextDelta"
    P-->>A: "StreamEvent::ToolCall"
    A->>T: "Tool::execute()"
    T-->>A: "ToolOutput"
    A-->>C: "ServerEvent::ToolDone"
    A->>P: "(Recursive turn loop)"
    A-->>C: "ServerEvent::MessageEnd"
```
Sources: [crates/jcode-app-core/src/server/runtime.rs](), [crates/jcode-app-core/src/agent.rs:1-57]()

---

