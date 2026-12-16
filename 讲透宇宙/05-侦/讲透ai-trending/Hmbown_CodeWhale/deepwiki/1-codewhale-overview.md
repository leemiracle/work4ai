<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 1 CodeWhale Overview · fetched 2026-11-19 -->

# CodeWhale Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CODEWHALE_0_8_68_TRACKER.md](CODEWHALE_0_8_68_TRACKER.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [HANDOFF_v0.8.68_completion.md](HANDOFF_v0.8.68_completion.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/agent/Cargo.toml](crates/agent/Cargo.toml)
- [crates/app-server/Cargo.toml](crates/app-server/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/execpolicy/Cargo.toml](crates/execpolicy/Cargo.toml)
- [crates/hooks/Cargo.toml](crates/hooks/Cargo.toml)
- [crates/tools/Cargo.toml](crates/tools/Cargo.toml)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [docs/AGENT_RUNTIME.md](docs/AGENT_RUNTIME.md)
- [docs/AGENT_WORKFLOWS_0868.md](docs/AGENT_WORKFLOWS_0868.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/LOCALIZATION.md](docs/LOCALIZATION.md)
- [docs/REBRAND.md](docs/REBRAND.md)
- [docs/rfcs/3209-workrooms.md](docs/rfcs/3209-workrooms.md)
- [docs/rfcs/FILE_DECOMPOSITION_0_9_0.md](docs/rfcs/FILE_DECOMPOSITION_0_9_0.md)
- [docs/rfcs/REMOTE_SETUP_DESIGN.md](docs/rfcs/REMOTE_SETUP_DESIGN.md)
- [npm/deepseek-tui/package.json](npm/deepseek-tui/package.json)
- [web/lib/facts.generated.ts](web/lib/facts.generated.ts)

</details>



CodeWhale is an open-source, terminal-native coding agent built to bring high-performance LLM capabilities to the command line. It functions as a "harness" for models, providing a structured environment where agents can read code, execute shell commands, manage sub-agents, and perform multi-step reasoning with explicit user oversight [README.md:5-15]().

The project emphasizes a "Constitution-first" approach, where agent behavior is governed by a strict hierarchy of authority rather than loose prompting [README.zh-CN.md:41-42](). It supports 30+ providers, treating open-weight models (via DeepSeek, vLLM, Ollama) and closed-source models (Anthropic, OpenAI) as first-class peers [README.md:10-12](), [README.zh-CN.md:8-9]().

## High-Level Architecture

CodeWhale is built in Rust as a decoupled system where the interactive TUI or headless CLI communicates with an asynchronous background engine.

### The System Harness
The "Harness" refers to the collective subsystems that keep the LLM oriented and safe:
*   **The Constitution:** A layered hierarchy of authority (Global → Project → User Intent) that resolves conflicts between instructions [README.zh-CN.md:41-42]().
*   **Engine & Turn Loop:** The core state machine that manages LLM request construction, streaming, and tool execution [README.zh-CN.md:38-40]().
*   **Sandbox & Approval:** A multi-layered security model using OS-level sandboxing (Landlock, Seatbelt, seccomp) and an explicit approval gate for destructive actions [README.md:60-63]().

### Crate Relationship Diagram
CodeWhale is organized into a Cargo workspace with 20 crates [Cargo.toml:1-21]().

**System Component Map**
```mermaid
graph TD
    subgraph "User Interface Space"
        CLI["codewhale-cli (crates/cli)"]
        TUI["codewhale-tui (crates/tui)"]
        AppServer["codewhale-app-server (crates/app-server)"]
    end

    subgraph "Core Logic Space"
        Engine["Engine (crates/core)"]
        State["RuntimeThreadStore (crates/state)"]
        Tools["ToolRegistry (crates/tools)"]
        Config["ProviderMetadata (crates/config)"]
        ExecPolicy["ApprovalRequirement (crates/execpolicy)"]
        Protocol["EventFrame (crates/protocol)"]
        Secrets["Keyring (crates/secrets)"]
        Hooks["LifecycleHooks (crates/hooks)"]
        MCP["McpPool (crates/mcp)"]
        Workflow["WorkflowJS (crates/workflow-js)"]
    end

    CLI -->|spawns| TUI
    CLI -->|can run| AppServer
    TUI --> Engine
    AppServer --> Engine
    Engine --> State
    Engine --> Tools
    Engine --> Config
    Engine --> ExecPolicy
    Engine --> Protocol
    Engine --> Secrets
    Engine --> Hooks
    Tools --> MCP
    CLI --> Workflow
```
Sources: [Cargo.toml:1-21](), [crates/cli/Cargo.toml:22-31](), [crates/app-server/Cargo.toml:15-24](), [crates/tui/Cargo.toml:26-34]()

## Key Concepts

### 1. Operational Modes
CodeWhale operates in three primary modes that define the agent's autonomy and tool access:
*   **Plan Mode:** Read-only exploration for architectural mapping and planning [README.md:41-44]().
*   **Act Mode:** The default mode where tool execution (edits, shell) requires manual approval [README.md:41-44]().
*   **Operate Mode:** High-velocity orchestration mode focusing on sub-agent fan-out and delegation [CHANGELOG.md:123-125]().
*   **YOLO Mode:** High-velocity mode where tools are auto-approved [README.zh-CN.md:41-42]().

### 2. Multi-Agent Orchestration & Fleet
The system allows for parallel investigation and implementation via sub-agents. Routing is provider-aware; the system resolves a real route including endpoint, wire protocol, and context limits [README.md:48-51](). The **Agent Fleet** provides a local-first control plane for durable multi-worker runs [CHANGELOG.md:51-54]().
Sources: [README.md:48-51](), [CHANGELOG.md:51-54]()

### 3. Context Management & Persistence
The system is optimized for prefix-cache efficiency and durable runs. Workflow plans bigger jobs into resumable, verifiable lanes [README.md:57-58](). Sessions are durable and can survive system sleep; the engine manages streaming with transparent retry [README.zh-CN.md:38-40]().
Sources: [README.md:57-58](), [README.zh-CN.md:38-40]()

## Data Flow: From User Input to Code Change
This diagram bridges the Natural Language Space (User prompts) to the Code Entity Space (specific crates and behaviors).

**Execution Pipeline**
```mermaid
sequenceDiagram
    participant U as User
    participant C as ComposerWidget (crates/tui)
    participant E as Engine (crates/core)
    participant T as ToolRegistry (crates/tools)
    participant FS as FileSystem
    participant H as LifecycleHooks (crates/hooks)

    U->>C: Types "fix the failing test"
    C->>E: Op::Send(prompt)
    Note over E: System Prompt Assembly<br/>(Constitution hierarchy)
    E->>H: tool_call_before
    H-->>E: allow / deny / ask
    E->>T: call_tool("edit_file")
    T->>FS: write_file()
    FS-->>T: Success
    T-->>E: ToolResult
    E-->>C: EngineEvent::TurnComplete
```
Sources: [README.md:60-63](), [crates/hooks/Cargo.toml:13-14](), [CHANGELOG.md:27-31]()

## Migration and Rebranding
CodeWhale was formerly known as `deepseek-tui`. The project underwent a full rebrand to reflect its support for a diverse range of models [README.md:10-13]().
*   **Binaries:** `deepseek` became `codewhale`; `deepseek-tui` became `codewhale-tui`; a short `codew` shim was added [crates/cli/Cargo.toml:13-16]().
*   **Config:** Legacy configurations and sessions carry over from the previous identity [README.md:30-31]().
*   **NPM:** The `codewhale` package is the current distribution; `deepseek-tui` is a deprecated legacy shim [npm/deepseek-tui/package.json:1-5]().
Sources: [README.md:10-13](), [crates/cli/Cargo.toml:13-16](), [npm/deepseek-tui/package.json:1-5]()

## Further Reading
For more detailed information, please refer to the child pages:

*   **[Getting Started & Installation](#1.1)**: How to install via npm, cargo, or binaries; platform support; and first-run setup.
*   **[Workspace Architecture & Crate Layout](#1.2)**: Detailed map of the 20 crates and their internal responsibilities.

Sources: [Cargo.toml:1-21](), [README.md:22-31]()

---

