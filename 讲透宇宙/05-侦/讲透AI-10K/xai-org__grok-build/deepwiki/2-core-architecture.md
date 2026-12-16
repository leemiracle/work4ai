<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



The Grok Build system is architected as a layered, agent-driven framework designed to unify user interfaces with a sophisticated backend orchestration layer. It bridges multiple operational modes—including an interactive terminal user interface (TUI), headless command-line usage, and IDE extensions—through robust protocols and modular components. At its core, the system provides persistent, stateful agents that control conversational workflows, tool invocations, and workspace interactions.

---

## System-Level Layering Overview

The system is segmented into key layers:

- **Shell/Session Layer:** Hosts active sessions, maintaining conversation history and managing runtime state.
- **Agent Layer:** Handles prompt assembly, tool dispatching, and multi-agent coordination.
- **Workspace Layer:** Abstracts filesystem and git worktrees, enforcing sandboxing and security constraints.
- **TUI Pager:** Provides the terminal-based interactive UI to users, managing event dispatch and rendering.

Communication among these layers is primarily driven by two crucial protocols: the **Agent Client Protocol (ACP)** for client-agent communication and the **Model Context Protocol (MCP)** for tool integrations and external service interactions.

```mermaid
%% Title: System-Level Layering: Clients and Core Actors
graph TD

subgraph ClientSide["Client Space"]
  Pager["xai-grok-pager (TUI)"]
  Headless["Headless CLI"]
  IDEExts["IDE Extensions"]
end

subgraph ShellAgentLayer["Shell/Agent Layer"]
  Gateway["AcpAgentGatewayReceiver"]
  Session["SessionActor"]
  Sampler["xai-grok-sampler"]
end

subgraph WorkspaceLayer["Workspace and Tools"]
  Workspace["xai-workspace-server"]
  ToolRuntime["xai-tool-runtime"]
  Sandbox["xai-grok-sandbox"]
end

Pager -->|ACP (JSON-RPC)| Gateway
Headless -->|ACP (JSON-RPC)| Gateway
IDEExts -->|ACP (JSON-RPC)| Gateway

Gateway --> Session
Session --> Sampler
Session --> Workspace
Workspace --> ToolRuntime
ToolRuntime --> Sandbox
```

Sources:  
[crates/codegen/xai-grok-shell/src/agent/app.rs:1-2042](), [crates/codegen/xai-grok-pager-bin/src/main.rs:38-38]()

---

## Architectural Layers

### 1. Shell and Session Layer

The shell/session layer serves as the main entry point for interactive use and programmatic control. It manages session lifecycles through the `SessionActor`, which represents a stateful unit of work holding extensive conversation context, prompt input, task status, and history persistence. History is saved as JSONL for replay and session resume functionality. This layer multiplexes inputs from different clients, routing requests via the ACL gateway to the appropriate session actor.

The `SessionActor` coordinates prompt processing, enforces policies, and drives integrations with downstream agent and tool layers.

For a detailed description of lifecycle and session management, see [Session Actor and Lifecycle](#2.2).

Sources:  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:75-78]()

---

### 2. Agent Client Protocol (ACP)

ACP is the foundational protocol enabling communication between diverse client frontends—including the interactive TUI pager, headless CLI runs, and IDE extensions—and the shell agent. It implements JSON-RPC 2.0 over stdio or IPC streams to provide request/response and streaming update semantics.

ACP supports typical session commands such as `initialize`, `session/new`, and `session/prompt` with intermediate incremental state updates streamed back to clients. Core types `AcpAgentGatewayReceiver` and `AcpAgentGatewaySender` manage inbound and outbound protocol messages, including message normalization and stdin line reading.

ACP decouples client layers from the agent core, facilitating extensible frontends and multi-client collaboration.

For in-depth protocol architecture and message handling, consult [Agent Client Protocol (ACP)](#2.1).

Sources:  
[crates/codegen/xai-grok-shell/src/agent/app.rs:23-23](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:90-93]()

---

### 3. Agent and Tool Layer

The agent layer transforms natural language inputs into orchestrated tool invocations and multi-agent workflows. The `xai-grok-agent` crate constructs agents from system prompt templates, persona configurations, and session context to generate prompt completions.

The main Rust struct implementing agent functionality is `MvpAgent`, which handles prompt assembly, sampling, and orchestration of sub-agents and skills. Tools—like bash shell commands, file operations, and web search—are invoked using the `xai-tool-runtime` crate. The tooling system abstracts synchronous and asynchronous command dispatch, managing tool lifecycles transparently.

This layer enables extensible multi-agent strategies with plugins and skill sets and integrates tightly with the sampler actor.

For a full feature analysis, see [Agent System](#4) and [Tool System](#5).

Sources:  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:29-29](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:80-80]()

---

### 4. Workspace and Sandbox Layer

The workspace layer abstracts the underlying filesystem and version control views, mainly through `xai-workspace-server` which manages filesystem access, git worktrees, and integration with the sandbox enforcement subsystem. It supports the creation of isolated “worktree” views for subagents, enabling concurrent experimental edits and file states.

The sandbox subsystem, implemented in `xai-grok-sandbox`, applies OS-level restrictions to tool processes (e.g., files, network access) using kernel mechanisms such as Landlock on Linux and Seatbelt on macOS. This layer ensures secure and controlled execution of potentially harmful tools launched by agents.

For architecture and enforcement detail, refer to [Workspace and Sandbox](#6).

Sources:  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:108-110]()

---

## Data Flow: From Prompt to Execution

The following sequence diagram illustrates the typical end-to-end data flow starting from the user prompt submission down to tool execution and the response streaming back to the user.

```mermaid
%% Title: Natural Language Space to Code Entity Space: Prompt Dispatch Pipeline
sequenceDiagram
    participant User as "User via xai-grok-pager / CLI / IDE"
    participant Gateway as "AcpAgentGatewayReceiver (app.rs)"
    participant Session as "SessionActor (mvp_agent/mod.rs)"
    participant Sampler as "xai-grok-sampler (sampler.rs)"
    participant Tools as "xai-tool-runtime (tool_dispatch.rs)"
    participant FS as "xai-workspace-server (file_system.rs)"

    User->>Gateway: ACP request: session/prompt
    Gateway->>Session: Forward prompt event
    Session->>Sampler: Request completion, start sampling loop
    Sampler-->>Session: Return partial / full completions
    Session->>Tools: Invoke tool calls (e.g., read_file, bash)
    Tools->>FS: Access file system, git state
    FS-->>Tools: Return file contents / status
    Tools-->>Session: Tool call results
    Session->>Sampler: Update context with tool results
    Sampler-->>User: Stream final completed response
```

Sources:  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:31-78](), [crates/codegen/xai-grok-shell/src/session/acp_session_tests/prompt_queue_actor_tests.rs:76-135]()

---

## Key Protocols: ACP and MCP

| Protocol                 | Purpose                                                                                     | Implementation Highlights                          |
|--------------------------|---------------------------------------------------------------------------------------------|--------------------------------------------------|
| **Agent Client Protocol (ACP)** | JSON-RPC 2.0 based interaction protocol for client-to-shell agent communication.           | Handled in `xai-grok-shell::agent::app` and `xai-acp-lib`. Manages session lifecycle, prompt submission, and streaming updates with `AcpAgentGatewayReceiver` and `MvpAgent`. |
| **Model Context Protocol (MCP)** | Protocol for integrating external services/tools as MCP "tools" accessible during sessions. | Implemented by `xai-grok-mcp` and managed via `McpMetaConfigMap`. Enables client registration of tools and event notification for dynamic UI updates. |

ACP operates over stdio or IPC, while MCP integrates with backend service tooling, enabling extensible toolsets and external integrations.

Sources:  
[crates/codegen/xai-grok-shell/src/agent/app.rs:23-23](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:70-70]()

---

## High-Level Code Entity Mapping Diagram

This diagram maps broad system concepts to exact code entities and crates, serving as a developer orientation aid to locate key modules.

```mermaid
%% Title: Mapping System Components to Code Entities
graph TD

Shell["Shell / Session Layer"]
Shell -->|Core Actor| SessionActor["SessionActor (session/mod.rs)"]
Shell -->|Gateway| AcpGateway["AcpAgentGatewayReceiver (app.rs)"]

Agent["Agent Layer"]
Agent -->|Sampler Actor| Sampler["xai-grok-sampler (sampling/mod.rs)"]
Agent -->|Agent Logic| MvpAgent["MvpAgent (mvp_agent/mod.rs)"]
Agent -->|Tool Runtime| ToolContext["ToolContext (tools/mod.rs)"]

Workspace["Workspace Layer"]
Workspace -->|Filesystem Abstraction| LocalFs["LocalFs (workspace/file_system.rs)"]
Workspace -->|Sandbox| SandboxManager["SandboxManager (workspace/permission.rs)"]

TUI["TUI Pager"]
TUI --> PagerApp["xai-grok-pager (pager-bin/main.rs)"]

PagerApp --ACP--> AcpGateway
AcpGateway --> MvpAgent
MvpAgent --> SessionActor
SessionActor --> Sampler
SessionActor --> LocalFs
LocalFs --> ToolContext
ToolContext --> SandboxManager
```

Sources:  
[crates/codegen/xai-grok-shell/src/agent/app.rs:23-23](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:75-78](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:81-81](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:68-68](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:80-80](), [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:66-67](), [crates/codegen/xai-grok-pager-bin/src/main.rs:38-38]()

---

## Summary of Core Subsystems and Their Responsibilities

| Subsystem                    | Primary Crate / Module                  | Responsibility Summary                                            |
|-----------------------------|---------------------------------------|------------------------------------------------------------------|
| **Shell & Session**          | `xai-grok-shell::session`             | Stateful session management, chat context, JSONL-based persistence. |
| **Agent Client Protocol (ACP)** | `xai-grok-shell::agent::app`, `xai-acp-lib` | JSON-RPC over stdio for client-shell communication and multiplexing. |
| **Agent Layer**              | `xai-grok-agent`, `xai-grok-shell::agent::mvp_agent` | Agent prompt composition, multi-agent orchestration, and sampling. |
| **Tool System**              | `xai-tool-runtime`, `xai-grok-shell::tools` | Invocation and management of shell, file, web, and external tools. |
| **Workspace Layer**          | `xai-grok-workspace`, `xai-fast-worktree` | Filesystem abstraction, git worktree management, async operations. |
| **Sandbox Layer**            | `xai-grok-workspace::permission`     | OS-level sandboxing and permission enforcement for tools.         |
| **TUI Pager**                | `xai-grok-pager-bin::main`            | Terminal UI state management, event dispatch, rendering pipeline. |

---

## Navigating to Child Topics

This page provides a high-level architectural overview. Detailed technical explanations and code walkthroughs are available in the following child pages:

- [Agent Client Protocol (ACP)](#2.1) — Deep dive into JSON-RPC-over-stdio communication for prompt submission, session control, and update streaming.
- [Session Actor and Lifecycle](#2.2) — Stateful session actor design, JSONL persistence, replay buffer, and multi-client coordination with LeaderServer.
- [Conversation Compaction](#2.3) — Compaction algorithms including two-pass strategies, sticky suppression, and summarization utilities.
- [LLM Sampling Layer](#2.4) — Sampling actor managing HTTP SSE streaming, retry logic, timeouts, and multi-backend completion handling.
- [Configuration System](#2.5) — Multilayer configuration, managed configs, policy enforcement, and environment expansion mechanisms.

---

This layered design offers a scalable foundation for integrating user interaction, persistent conversation management, agent-driven tool execution, and secure workspace management, all coordinated via well-defined protocols and modular components.

Sources:  
- [crates/codegen/xai-grok-shell/src/agent/app.rs:1-2042]()  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:1-2716]()  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:1-2450]()  
- [crates/codegen/xai-grok-pager-bin/src/main.rs:1-3624]()  
- [crates/codegen/xai-grok-shell/src/session/acp_session_tests/prompt_queue_actor_tests.rs:1-4088]()

---

