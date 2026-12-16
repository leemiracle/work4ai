<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



The **Grok Build** codebase is SpaceXAI's terminal-based AI coding agent designed to assist developers by integrating Large Language Models (LLMs) with interactive coding workflows. It provides a tool-augmented, stateful environment for exploring codebases, editing files, executing shell commands, performing web searches, and managing long-running tasks. Grok can run as a full Terminal User Interface (TUI), a headless CLI tool for automation and scripting, or as an embedded backend service employing the Agent Client Protocol (ACP) for IDE integration [crates/codegen/xai-grok-shell/README.md:3-19]().

---

## Primary Operational Modes

- **Interactive TUI**: The default Grok experience is a full-screen terminal UI that supports conversational coding with multi-line input, rich syntax highlighting, and live display of tool executions. This mode is launched by running the `grok` CLI without arguments [crates/codegen/xai-grok-shell/README.md:14-15]().

- **Headless Mode**: Enables scripted, non-interactive usage for CI or batch prompts by running Grok commands with prompt flags, returning output on stdout. Example: `grok -p "Explain this code"` [crates/codegen/xai-grok-shell/README.md:16-17]().

- **Agent Mode (ACP)**: Runs Grok as a service controlled remotely via the JSON-RPC-based Agent Client Protocol over stdio. This allows external IDE clients or other apps to manage sessions and interact programmatically. Typical invocation is `grok agent stdio` [crates/codegen/xai-grok-shell/README.md:18-19]().

---

## Major Subsystems

The codebase is organized as a layered Rust monorepo with modular crates segmented by responsibilities:

### 1. Shell and Session Management

Implemented primarily in the `xai-grok-shell` crate, this layer manages session lifecycles, persistent state, and runtime orchestration. It acts as the bridge between user interfaces or ACP clients and the core agent logic, handling session spawning, I/O, and state persistence [crates/codegen/xai-grok-shell/README.md:3-19]().

### 2. Agent and Prompt Orchestration

The core AI functionality lives in the `xai-grok-agent` crate. It assembles system prompts, manages multiple subagents, skill discovery, and advanced modes including goal planning and workflows for multi-agent coordination [crates/codegen/xai-grok-agent/README.md] (linked from repo structure).

### 3. Tool Runtime and Security Sandbox

Tool executions and commands are routed through `xai-tool-runtime` and orchestrated via the `xai-tool-protocol`. Concrete tools for shell commands, file operations, web queries etc. are implemented in `xai-grok-tools`. Execution runs under strict sandboxing policies enforced by `xai-grok-sandbox` to ensure filesystem isolation and network restrictions [crates/codegen/xai-grok-tools/README.md] (linked from repo structure).

### 4. Workspace and Filesystem Integration

Filesystem management, git-backed worktrees, and sandbox enforcement are handled via `xai-grok-workspace` and `xai-fast-worktree`. This enables ephemeral, snapshot-based project views, safe editing, and undo capabilities critical for coding workflows [crates/codegen/xai-grok-workspace/README.md] (linked).

### 5. Terminal User Interface (TUI) Layer

The interactive UI pager, implemented in `xai-grok-pager`, manages scrollback buffers, text input with slash commands, markdown and mermaid diagram rendering, and event dispatching—all crucial for user interactions [crates/codegen/xai-grok-pager/README.md] (linked).

---

## Code-to-System Mapping: Bridging Natural Language Concepts to Code Entities

### Client-to-Agent Communication via ACP

```mermaid
graph TD
    subgraph "ClientSpace"
        TUI_grok_bin["grok (binary/main CLI)"]
        IDE_ExternalApp["IDE or External Application"]
    end

    subgraph "ProtocolLayer"
        ACP_Protocol["Agent Client Protocol (ACP)"]
        ACPLib_xai_acp_lib["xai-acp-lib (Protocol Library)"]
    end

    subgraph "AgentLayer"
        Shell_xai_grok_shell["xai-grok-shell (Shell & Session Manager)"]
        SessionSupport["xai-grok-shell-session-support"]
        Agent_xai_grok_agent["xai-grok-agent (Agent Core)"]
    end

    TUI_grok_bin --> ACP_Protocol
    IDE_ExternalApp --> ACP_Protocol
    ACP_Protocol --> ACPLib_xai_acp_lib
    ACPLib_xai_acp_lib --> Shell_xai_grok_shell
    Shell_xai_grok_shell --> SessionSupport
    SessionSupport --> Agent_xai_grok_agent
    Agent_xai_grok_agent -- "Tool Calls & Results" --> Shell_xai_grok_shell
```

This shows how user-facing clients—the interactive TUI or IDE plugins—communicate with Grok via the ACP protocol, implemented in the `xai-acp-lib`. The protocol's requests are handled by the shell crate which manages sessions and delegates tasks to the agent core. The agent sends tool invocation commands back to the shell for execution and response management.

---

### Tool Execution and Sandbox Enforcement

```mermaid
graph LR
    subgraph "ToolRuntime"
        TR_xai_tool_runtime["xai-tool-runtime (Executor)"]
        TP_xai_tool_protocol["xai-tool-protocol (Transport Layer)"]
    end

    subgraph "ToolImplementations"
        Tools_xai_grok_tools["xai-grok-tools (Concrete Tools)"]
    end

    subgraph "SecuritySandbox"
        SB_xai_grok_sandbox["xai-grok-sandbox (Sandboxing & Policy)"]
        HT_xai_hunk_tracker["xai-hunk-tracker (File Change Tracker)"]
    end

    subgraph "Workspace"
        WS_xai_grok_workspace["xai-grok-workspace (Filesystem & Worktrees)"]
        FW_xai_fast_worktree["xai-fast-worktree (Git Worktree Sync)"]
    end

    TR_xai_tool_runtime --> TP_xai_tool_protocol
    TP_xai_tool_protocol --> Tools_xai_grok_tools
    Tools_xai_grok_tools --> SB_xai_grok_sandbox
    SB_xai_grok_sandbox --> WS_xai_grok_workspace
    WS_xai_grok_workspace --> FW_xai_fast_worktree
    FW_xai_fast_worktree --> HT_xai_hunk_tracker
```

In this flow, the agent-originated tool commands are dispatched by the tool runtime through the protocol layer to concrete tool implementations. These executions are sandboxed using the policies in `xai-grok-sandbox` to enforce security. All filesystem interactions occur within `xai-grok-workspace`, which manages git worktrees and syncs using `xai-fast-worktree`. File changes are tracked with `xai-hunk-tracker` allowing undo and review functionality.

---

## Repository Organization

The codebase is a Rust workspace composed of hundreds of crates but is logically structured into several groups reflecting major functionality layers:

| Directory | Description |
|----------|-------------|
| `crates/codegen/xai-grok-shell` | Agent runtime, session and lifecycle management, ACP protocol server, and headless mode support. Contains main CLI logic and session state persistence. |
| `crates/codegen/xai-grok-pager` | Terminal UI pager: scrollback management, prompt input, slash command support, modal dialogs, and rendering engine. |
| `crates/codegen/xai-grok-agent` | Core AI agent logic: prompt assembly, multi-agent orchestration, subagent lifecycle, skills, and workflows. |
| `crates/codegen/xai-grok-tools` | Contains implementations of various tools: shell command execution, file reading, web search, and custom utilities. |
| `crates/codegen/xai-grok-sandbox` | Security sandbox enforcing filesystem and network restrictions for tool execution. |
| `crates/codegen/xai-grok-workspace` | Workspace filesystem abstraction, Git worktree management, sandbox integration, and environmental control. |
| `crates/common/` | Collection of shared utility crates, small protocol libraries, telemetry, circuit breaker, and supporting infrastructure. |
| `third_party/` | Vendored source dependencies including the Mermaid diagram rendering stack and graph layout crates. |

The root workspace `Cargo.toml` manages dependency versions, crate membership, and build profiles but is generated from monorepo tooling and is treated as read-only [Cargo.toml:3-110]().

---

## Child Sections

This page serves as the starting point with high-level context. Detailed information is available in the following child pages, which dive into individual subsystems, usage, and architecture:

- **[Getting Started](#1.1)** — Installation instructions, launching the `grok` CLI, authentication, and basic usage in all modes including interactive, headless, and agent (ACP).

- **[Repository Structure](#1.2)** — Comprehensive view of the monorepo layout, detailed roles of crate groups, and relationships among components.

- **[Build System, Toolchain, and Licensing](#1.3)** — Overview of Cargo workspace profiles, build tooling configuration (including `dotslash` usage for hermetic toolchain operation), code generation tooling, and licensing policies.

Further sections delve into the architecture of the agent layer, terminal UI, tool system, sandboxing, workspace handling, external integrations, observability, testing, third-party libraries, and foundational utilities.

---

**Sources:**

- [crates/codegen/xai-grok-shell/README.md:3-19]()
- [Cargo.toml:3-110]()
- [README.md:13-36, 95-111]()

---

