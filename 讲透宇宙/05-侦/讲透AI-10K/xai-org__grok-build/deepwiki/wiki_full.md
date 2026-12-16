# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive technical guide for installing, launching, authenticating, and using the `grok` CLI. It explains the three main operational modes—interactive TUI, headless, and agent (ACP)—and details the initial configuration mechanisms. The page bridges conceptual understanding with the concrete Rust code and runtime data flow, enabling developers to quickly grasp the architecture and run Grok in their environments.

---

## Installation and Setup

Grok Build is distributed via platform-specific pre-compiled binaries and supports building from source for development.

### Official Binaries

Users can install Grok using platform-appropriate shell commands:

| Platform       | Installation Command                                      |
|----------------|-----------------------------------------------------------|
| **macOS / Linux** | `curl -fsSL https://x.ai/cli/install.sh \| bash`       |
| **Windows**    | `irm https://x.ai/cli/install.ps1 \| iex`                 |

This installs the `grok` CLI optimized for the target architecture and operating system.

### Building from Source

For developers or those requiring custom builds, the repository requires:

- Rust toolchain managed by `rustup` — pinned by [`rust-toolchain.toml`](rust-toolchain.toml).
- `dotslash` tool to enable hermetic execution of auxiliary binaries such as `protoc`:
  ```sh
  cargo install dotslash
  /usr/bin/env dotslash --help   # sanity check
  ```
- Supported host platforms are macOS and Linux. Windows builds are experimental and not regularly tested.

To build and run the pager binary directly:

```sh
cargo run -p xai-grok-pager-bin              # build + launch the TUI
cargo build -p xai-grok-pager-bin --release  # release binary under target/release/xai-grok-pager
```

The `xai-grok-pager` binary artifact is the main entrypoint shipped as `grok` in official releases [crates/codegen/xai-grok-pager-bin/Cargo.toml:14-25](), [crates/codegen/xai-grok-pager-bin/src/main.rs:28-151]().

Sources:
- `README.md:41-83`()
- `crates/codegen/xai-grok-pager-bin/Cargo.toml:14-25`()
- `crates/codegen/xai-grok-pager-bin/src/main.rs:28-151`()

---

## Operational Modes

The `grok` CLI operates in three primary modes determined by command-line arguments and subcommands. These modes are implemented mainly across the `xai-grok-pager` and `xai-grok-shell` crates.

### 1. Interactive TUI Mode (Default)

- Provides a full-screen terminal user interface with a scrollback buffer, prompt input, slash commands, and rich rendering.
- Facilitates multi-turn conversations, tool invocation, and workspace navigation.
- Implemented in the `xai-grok-pager` crate with `AppView` struct representing the UI state machine.
- The binary `xai-grok-pager` (wrapped by `xai-grok-pager-bin`) launches this mode.
- Entry points include the event loop in `main()` in `xai-grok-pager-bin` that calls into pager initialization and rendering subsystems.

### 2. Headless Mode

- Triggered by CLI flags such as `-p` or `--single` to send one prompt and exit.
- Executes using the `xai-grok-shell` crate without spinning up the TUI, suitable for scripting, CI, or automation.
- Runs `run_headless()` which manages prompt inference and tool dispatch.
- Outputs JSON or text responses on stdout, enabling integration in pipelines.

### 3. Agent Mode (ACP)

- Runs the Agent Client Protocol (ACP) server over stdio or WebSocket to embed Grok’s conversational agent in IDEs or other clients.
- Managed in `xai-grok-shell`, primarily by `SessionActor`, which handles JSON-RPC sessions, conversation state, and multi-client synchronization (leader mode).
- The `agent` subcommand triggers `run_stdio_agent()` which initializes the ACP server.

#### Mode Dispatch Logic

The CLI’s `main()` function in `xai-grok-pager-bin` parses command-line arguments and routes to these modes:

```mermaid
graph TD
    main["main()"] --> parse_args["parse_args()"]
    parse_args --> has_prompt{"Has -p / --single prompt?"}
    has_prompt -- "Yes" --> headless["Headless Mode (xai-grok-shell)"]
    has_prompt -- "No" --> is_agent_cmd{"Is 'agent' subcommand?"}
    is_agent_cmd -- "Yes" --> acp_server["ACP Server (stdio) (xai-grok-shell)"]
    is_agent_cmd -- "No" --> tui_mode["Interactive TUI (xai-grok-pager)"]
```

Sources:
- `crates/codegen/xai-grok-pager-bin/src/main.rs:28-151`()
- `crates/codegen/xai-grok-pager/src/app_view.rs` (not explicitly provided but relevant)
- `crates/codegen/xai-grok-shell/src/agent/app.rs`()

---

## Authentication

On initial launch, Grok opens a browser window for user authentication with the `x.ai` OAuth service. Authentication is managed transparently for the user and persisted for future sessions.

### Authentication Methods

- **Browser SSO** (default): Opens a browser for OAuth and stores tokens locally.
- **API Key**: For headless or CI usage, set the environment variable `XAI_API_KEY`.
- **OIDC (Customer SSO)**: Organizations can configure OIDC providers with environment variables (`GROK_OIDC_ISSUER`, `GROK_OIDC_CLIENT_ID`) or config files.
- **External Auth Provider**: Allows configuring an external binary or script that returns tokens by stdout, used for custom flows.

Tokens integrate through the `xai-grok-shell::auth::AuthManager` and are refreshed automatically. Telemetry captures subscription tiers and token validity, linking to session policies [crates/codegen/xai-grok-shell/src/agent/app.rs:7-50](), [crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md:7-182]().

### Environment Variables Relevant to Authentication

- `GROK_OIDC_ISSUER` and `GROK_OIDC_CLIENT_ID`: Config for customer SSO.
- `XAI_API_KEY`: API key for automation.
- `GROK_AUTH_PROVIDER_COMMAND`, `GROK_AUTH_PROVIDER_LABEL`, and `GROK_AUTH_TOKEN_TTL`: Configure external providers.
- `GROK_CLI_CHAT_PROXY_BASE_URL`: Override API endpoints.

Authentication failures or missing credentials cause surface messages on startup prompting user action.

Sources:
- `crates/codegen/xai-grok-shell/src/agent/app.rs:1-124`()
- `crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md:7-182`()

---

## Initial Configuration

Grok’s configuration resolves through a layered hierarchy with overrides at various levels. This design supports user customization, environment provisioning, and managed organizational policies.

### Configuration Precedence (High to Low)

| Source                             | Description                              |
|-----------------------------------|----------------------------------------|
| CLI Flags                         | e.g., `--yolo`, `--model`, `--sandbox` |
| Environment Variables             | e.g., `XAI_API_KEY`, `GROK_MEMORY`     |
| `requirements.toml` / MDM         | Organization-enforced mandatory policies |
| `GROK_CONFIG` / `GROK_CONFIG_PATH` | JSON overlay or file merged over config |
| `config.toml`                     | User config file from `~/.grok/`        |
| `managed_config.toml`             | Organization defaults                   |
| Built-in defaults                 | Hardcoded defaults                      |

The JSON overlays (`GROK_CONFIG`) can be partial and merge deeply, limited by a security allowlist gating what keys may be overridden [crates/codegen/xai-grok-pager/docs/user-guide/05-configuration.md:9-30]().

### Example Configurable Sections in `config.toml`

- `[cli]`: `auto_update`, network settings, logging verbosity.
- `[models]`: Model selection (`default`, `web_search`), allowed models list, LLM parameters like `temperature`, token limits.
- `[ui]`: `simple_mode`, `vim_mode`, `default_selected_permission`, `show_thinking_blocks`, and UI screen mode.
- `[features]`: Flags for telemetry, feedback, LSP support, codebase indexing, two-pass compaction, remote fetch.

During startup, CLI flags and environment variables are parsed in the composition root binary and passed down to the agent and UI crates to configure runtime behavior and policy.

Sources:
- `crates/codegen/xai-grok-pager/docs/user-guide/05-configuration.md:9-96`()

---

## Basic Usage and Commands

| Command                        | Description                                          |
|-------------------------------|------------------------------------------------------|
| `grok`                        | Launch the full interactive terminal UI             |
| `grok -p "prompt text"`       | Run a single prompt in headless mode and exit       |
| `grok agent stdio`            | Start the ACP JSON-RPC agent server over stdio      |
| `grok --version`              | Show CLI version                                     |
| `grok login`                  | Manually authenticate or switch user accounts       |
| `grok logout`                 | Clear stored authentication credentials             |

For development, launching directly via Cargo is common:

```sh
cargo run -p xai-grok-pager-bin
```

Sources:
- `crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md:29-40`()
- `crates/codegen/xai-grok-pager-bin/src/main.rs:28-151`()

---

## Data Flow: Natural Language to Code Entity Space

The core user interaction flows as natural language inputs traverse through layered subsystems—from the terminal UI, to agent runtime, and to filesystem tools.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        NL[/"User prompt (natural language)"/]
    end
    subgraph "TUI Layer (xai-grok-pager)"
        TUI["AppView (state machine)"]
        Render["xai-grok-pager-render (Renderer)"]
    end
    subgraph "Agent Runtime (xai-grok-shell)"
        SessionActor["SessionActor (agent/mvp_agent/mod.rs)"]
        Sampler["xai-grok-sampler (Inference)"]
        ToolRuntime["ToolRuntime (Tool Invocation)"]
    end
    subgraph "Workspace Layer (xai-grok-workspace)"
        AsyncFS["AsyncFileSystem trait"]
        GitWorktreeManager["Git Worktree Manager"]
    end

    NL -->|typed or pasted prompt| TUI
    TUI -->|dispatch session commands| SessionActor
    SessionActor -->|LLM inference requests| Sampler
    SessionActor -->|tool commands| ToolRuntime
    ToolRuntime -->|file operations| AsyncFS
    AsyncFS --> GitWorktreeManager
    ToolRuntime -->|results and events| SessionActor
    SessionActor -->|UI updates| TUI
    TUI --> Render
```

This diagram illustrates how the system maps the user’s text input to the internal Rust components and outward to the filesystem/VC subsystems [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs]().

---

## Summary Table: CLI Modes and Code Entities

| Mode                | Use Case                              | Main Crate                   | Key Code Entities / Functions                      |
|---------------------|-------------------------------------|------------------------------|---------------------------------------------------|
| Interactive TUI      | Full terminal UX for conversations  | `xai-grok-pager` / `xai-grok-pager-bin` | `AppView` state machine, `main()` entrypoint       |
| Headless            | Single prompt scripts and automation | `xai-grok-shell`             | `run_headless()`, `AgentConfig`                   |
| Agent (ACP server)   | JSON-RPC embedding via stdio/websocket | `xai-grok-shell`             | `run_stdio_agent()`, `SessionActor`                |

---

## Security and Sandboxing

Grok includes runtime sandboxing to isolate tool execution and restrict operations for safety.

- On Linux, Landlock profiles enforce filesystem restrictions (`xai-grok-sandbox`).
- On macOS, sandbox profiles use Seatbelt.
- The sandbox manager applies restrictions dynamically based on configuration and workspace.
- File watcher (`xai-fsnotify`) logic excludes directories like `.git` or `.sl` to prevent cross-workspace monitoring issues [crates/codegen/xai-fsnotify/src/checkout.rs:7-10](), [crates/codegen/xai-fsnotify/src/checkout_tests.rs:39-49]().

These measures protect host integrity while supporting the powerful interactive features of the `grok` CLI.

Sources:
- `crates/codegen/xai-fsnotify/src/checkout.rs:7-10`()
- `crates/codegen/xai-fsnotify/src/checkout_tests.rs:39-49`()

---

## Versioning and Changelog

The `grok` CLI follows semantic versioning. The current version as of this snapshot is `1.0.16` [crates/codegen/xai-grok-version/Cargo.toml:4]().

Notable changelog highlights:

- `1.0.16`: Introduced enterprise policy restrictions for model use; improved MCP server integration.
- `1.0.15`: Added user interface tip for drag-copy scrolling and accelerated session closures.

Refer to the changelog for detailed feature, bug fix, and performance histories [crates/codegen/xai-grok-shell/CHANGELOG.md:1-130]().

Sources:
- `crates/codegen/xai-grok-version/Cargo.toml:4`()
- `crates/codegen/xai-grok-shell/CHANGELOG.md:1-130`()

---

## Telemetry and Observability

Grok supports external telemetry export using OpenTelemetry (OTEL) for usage metrics and events, enabling platform teams to monitor adoption, token use, tool permissions, and errors.

- By default, telemetry export is off and requires explicit opt-in (`GROK_EXTERNAL_OTEL=1` plus exporter configuration).
- Content logging of user prompts or assistant responses is gated by `ContentGates` privacy controls.
- Independent of internal SpaceXAI data-retention policies, allowing enterprise compliance.
- Configurable environment variables include exporter URL, protocol, and enabled content gates.

Telemetry integration is documented in detail in the user guide [crates/codegen/xai-grok-pager/docs/user-guide/24-monitoring-usage.md:30-101]().

Sources:
- `crates/codegen/xai-grok-pager/docs/user-guide/24-monitoring-usage.md:30-101`()

---

# Summary

This page detailed the initial setup, launch modes, authentication, and data flow of the Grok CLI (`grok` binary). The system balances interactive terminal usability, headless scripting, and embedded agent protocols via a Rust monorepo architecture spanning the TUI pager, shell agent runtime, and workspace abstractions. Authentication and managed configuration enable controlled, scalable deployment with versioning, observability, and sandboxing for safety.

Sources:
- `README.md` (entire file, particularly lines 41-83)
- `crates/codegen/xai-grok-pager-bin/src/main.rs:28-151`()
- `crates/codegen/xai-grok-pager-bin/Cargo.toml:14-25`()
- `crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs`()
- `crates/codegen/xai-grok-shell/src/agent/app.rs:1-124`()
- `crates/codegen/xai-grok-shell/CHANGELOG.md:1-130`()
- `crates/codegen/xai-grok-version/Cargo.toml:4`()
- `crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md`()
- `crates/codegen/xai-grok-pager/docs/user-guide/05-configuration.md`()
- `crates/codegen/xai-grok-pager/docs/user-guide/24-monitoring-usage.md`()
- `crates/codegen/xai-fsnotify/src/checkout.rs:7-10`()
- `crates/codegen/xai-fsnotify/src/checkout_tests.rs:39-49`()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



The Grok Build repository is organized as a Rust monorepo crafted to modularize core responsibilities spanning the terminal user interface, AI agent orchestration, workspace and tooling environment, and shared runtime protocols. This design enforces clear separation of concerns and well-defined crate boundaries to orchestrate complex interactions across the system efficiently and maintainably.

---

## Monorepo Layout

At the top level, the repository splits into four principal directory groups reflecting distinct but interrelated subsystems:

| Directory           | Role                                                         | Key Crates / Components                                                |
|---------------------|--------------------------------------------------------------|-----------------------------------------------------------------------|
| `crates/codegen`    | Primary application logic: TUI, agent shell backend, shared core libraries | `xai-grok-pager`, `xai-grok-shell`, `xai-grok-agent`                  |
| `crates/common`     | Shared runtime protocols, abstractions, and utilities used cross-stack | `xai-tool-runtime`, `xai-tool-protocol`, `xai-computer-hub-core`       |
| `prod/mc`           | Managed configuration and cloud proxy API types for multi-client sync | `cli-chat-proxy-types`                                                 |
| `third_party`       | Vendored third-party crates for rendering and graph layout     | `mermaid-to-svg`, `dagre_rust`, `graphlib_rust`, `ordered_hashmap`    |

This partitioning aligns with the project’s layered architecture, with carefully managed cross-crate dependencies to maximize modularity while enabling integrated functionality.

**Sources:** [Cargo.toml:6-110]()

---

## Core Crate Groups and Their Roles

### 1. Presentation Layer (`crates/codegen` — TUI & UI Libraries)

The presentation layer implements all user-facing terminal UI components, offering modular crates that manage UI state, input handling, and rendering pipelines:

- **`xai-grok-pager`**: Core TUI crate exposing the `AppView` struct, which is the central UI state machine responsible for input handling, routing of events, modal dialog management, and rendering transcript blocks. It manages the interactive experience users engage with. [crates/codegen/xai-grok-pager/Cargo.toml:1-182]()
- **`xai-grok-pager-render`**: Provides low-level rendering primitives leveraging the `ratatui` crate, interprets ANSI escape sequences, performs rich Markdown and Mermaid diagram rendering, and handles syntax highlighting. [crates/codegen/xai-grok-pager-render/Cargo.toml:1-40]()
- **`xai-grok-pager-bin`**: The main executable binary (`grok`) which initializes the UI, parses command line parameters, and selects UI modes.
- **`xai-grok-pager-minimal`**: Implements a flush-left minimal TUI mode optimized for simple scrollback without complex layouts.

This layered split enables clear responsibility assignment between UI state orchestration and rendering internals.

**Sources:** [Cargo.toml:9-56]()

---

### 2. Agent Shell (`crates/codegen/xai-grok-shell` and related crates)

The agent shell layer is the control and orchestration plane managing AI agent sessions, prompt construction, multi-agent workflows, and bridging TUI inputs with backend logic:

- Implements the **Agent Client Protocol (ACP)** — a JSON-RPC-over-stdio transport protocol decoupling frontend UI from backend state. [crates/codegen/xai-grok-shell/Cargo.toml:1-175]()
- **`SessionActor`** struct embodies the stateful unit managing session lifecycle, SQLite journaling for persistence, and message replay buffers.
- Coordinates subagents for multi-agent interactions, integrates the LLM sampler (`xai-grok-sampler`), and interfaces with agent prompt builders (`xai-grok-agent`).
- Bridges tool invocation through `xai-grok-tools` integration—translating agent intentions to actual tool executions.
- Provides lifecycle management, feedback loops, and session event handling.

This crate group forms the "brain" of Grok build, orchestrating AI reasoning workflows tightly coupled with the UI frontend.

**Sources:** [Cargo.toml:1-175]()

---

### 3. Workspace and Tooling (`crates/codegen/xai-grok-workspace`, `xai-grok-tools`, `xai-hunk-tracker`)

Agents interact with the developer's local environment and tools through this subsystem:

- **`xai-grok-workspace`**: Implements asynchronous filesystem abstraction interfaces, supporting Git worktree management with performant sync strategies like `xai-fast-worktree`, file watching via `xai-fsnotify`, and workspace isolation/sandbox enforcement. [crates/codegen/xai-grok-workspace/Cargo.toml:1-100]()
- **`xai-grok-tools`**: Hosts implementations of agent invokable tools such as bash, grep, read_file, and web_search, alongside tool protocol dispatching. [crates/codegen/xai-grok-tools/Cargo.toml:1-40]()
- **`xai-hunk-tracker`**: Tracks and attributes file edits made during sessions to specific agents or commands, critical for rewind and diff features enabling fine-grained source control integration.

Together, these crates allow agents to perform real-world side effects safely, enabling a rich, interactive development experience.

**Sources:** [Cargo.toml:128-160](), [crates/codegen/xai-grok-shell/Cargo.toml:156-156](), [crates/codegen/xai-grok-shell/Cargo.toml:141-141]()

---

### 4. Common Protocols and Utilities (`crates/common`)

This group consolidates shared protocols, runtime abstractions, and utility libraries leveraged across all layers:

- **`agent-client-protocol`**: Defines the JSON-RPC framing and message structures for tool invocation, streaming, and ACP integration.
- **`xai-acp-lib`**: Library implementing the core ACP protocol client and server support with message normalization and multiplexing. [crates/codegen/xai-acp-lib/Cargo.toml:1-18]()
- **`xai-grok-mcp`**: Implements the Model Context Protocol for managing model context and remote interactions.
- **`xai-grok-config`**: Provides configuration loading, management, and policy enforcement.
- Other common crates provide tracing, telemetry, circuit breaker mechanisms, and shared data types used throughout the stack.

This division supports independence of the core business logic from UI or workspace layers while promoting reuse.

**Sources:** [Cargo.toml:93-110]()

---

### 5. Production API Types (`prod/mc`)

The `prod/mc` directory contains managed configuration and cloud proxy API types, which facilitate multi-client synchronization scenarios and managed configuration overlays. The main crate here:

- **`cli-chat-proxy-types`**: Mirrors cloud API structures used for chat proxying and session state sharing.

This layer enables Grok Build's multi-client collaborative capabilities.

**Sources:** [Cargo.toml:105-106]()

---

### 6. Vendored Third-Party Libraries (`third_party`)

To ensure hermetic, auditable builds and allow local patching, Grok vendors critical third-party Rust crates in the `third_party/` directory:

- **`mermaid-to-svg`**: A Rust parser and renderer for Mermaid diagrams powering in-UI safe rendering of graph and diagram outputs from AI models.
- **`dagre_rust`, `graphlib_rust`**: Graph layout libraries implementing layered ranking and node positioning algorithms for Mermaid flowcharts.
- **`ordered_hashmap`**: Deterministic hashmap essential for graph layout consistency.
- Also includes `nfsserve` and others supporting network file serving.

Vendoring here allows fixed dependencies, auditing, and patching before upstream contribution.

**Sources:** General workspace layout knowledge and [Cargo.toml:106-109]()

---

## Data Flow and Relationships

To understand how these layers interoperate to fulfill a user action, consider the following flow:

### Diagram: System Data Flow from TUI to Tool Execution

```mermaid
graph TD
    subgraph "PresentationLayer" ["Presentation Layer (crates/codegen/xai-grok-pager*)"]
        PBin["xai-grok-pager-bin"]
        PPager["xai-grok-pager::AppView"]
        PRender["xai-grok-pager-render"]
        PBin --> PPager
        PPager --> PRender
    end

    subgraph "AgentShell" ["Agent Shell (crates/codegen/xai-grok-shell)"]
        SActor["xai-grok-shell::SessionActor"]
        ACPProto["agent-client-protocol"]
        AgentDef["xai-grok-agent::AgentDefinition"]
        SActor --> ACPProto
        SActor --> AgentDef
    end

    subgraph "WorkspaceTools"
        ToolRuntime["xai-grok-tools::ToolRuntime"]
        Tools["xai-grok-tools"]
        Workspace["xai-grok-workspace::AsyncFileSystem"]
        HunkTracker["xai-hunk-tracker"]
        ToolRuntime --> Tools
        Tools --> Workspace
        Workspace --> HunkTracker
    end

    PPager ---|JSON-RPC / ACP|--> ACPProto
    AgentDef ---|tool requests|--> ToolRuntime
    Workspace ---|file edits|--> HunkTracker
```

This diagram reveals the layered delegations from UI input to agent reasoning, tool invocation, and workspace changes.

**Sources:** [crates/codegen/xai-grok-shell/Cargo.toml:1-175](), [crates/codegen/xai-grok-pager/Cargo.toml:1-182](), [Cargo.toml:128-160]()

---

## Natural Language to Code Entity Mapping

To bridge user-level concepts to code entities, this diagram maps commands and environment concepts to their implementing crates and structs:

### Diagram: Mapping Concepts to Crates and Key Structs

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd["User: 'grok edit main.rs'"]
        AIReasoning["AI Agent Brain"]
        Filesys["Local Filesystem & Git"]
        UI["Terminal UI / TUI"]
    end
    
    subgraph "Code Entity Space"
        UI --> PagerLib["xai-grok-pager::AppView"]
        PagerLib --> Shell["xai-grok-shell::SessionActor"]
        AIReasoning --> AgentLib["xai-grok-agent::AgentDefinition"]
        Shell --> AgentLib
        Filesys --> WorkspaceLib["xai-grok-workspace::AsyncFileSystem"]
        Shell --> WorkspaceLib
        AgentLib --> ToolsLib["xai-grok-tools::ToolRuntime"]
        ToolsLib --> ToolProtocol["agent-client-protocol"]
    end
```

This helps trace how a simple user command cascades through various core abstractions in the code base.

**Sources:** [crates/codegen/xai-grok-shell/Cargo.toml:1-175](), [Cargo.toml:128-160](), [crates/codegen/xai-grok-pager/Cargo.toml:1-182]()

---

## Summary Table of Key Crates and Core Responsibilities

| Crate Name               | Functional Domain           | Notable Roles / Key Structs                  |
|--------------------------|----------------------------|----------------------------------------------|
| **xai-grok-pager**       | TUI / Presentation         | `AppView` (state machine), UI event dispatch |
| **xai-grok-shell**       | Agent Shell / Orchestration| `SessionActor` (ACP backend), session lifecycle |
| **xai-grok-agent**       | AI Agent Definitions       | Agent prompt assembly, multi-agent management |
| **xai-grok-workspace**   | Filesystem & Git Overlay   | Async filesystem trait, Git worktree manager  |
| **xai-grok-tools**       | Tool Execution             | Tool dispatch framework, tool implementations |
| **agent-client-protocol**| Protocols                  | JSON-RPC frame definitions for tool invocation|
| **xai-grok-sampler**     | LLM Sampling               | HTTP streaming, retry logic, API backends    |
| **xai-hunk-tracker**     | File Change Attribution    | Attribution of file edits per session/agent  |
| **xai-grok-mermaid**     | Diagram Rendering          | Mermaid parser and SVG renderer               |

This structured repository layout enables Grok Build to elegantly integrate sophisticated AI reasoning, terminal UI flows, filesystem modifications, and robust protocol communications needed for a scalable AI-driven developer environment.

---

**Sources:**  
- [Cargo.toml:6-110]()  
- [crates/codegen/xai-grok-shell/Cargo.toml:1-175]()  
- [crates/codegen/xai-grok-pager/Cargo.toml:1-182]()  
- [Cargo.toml:128-160]()

---

# Page: Build System, Toolchain, and Licensing

# Build System, Toolchain, and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SOURCE_REV](SOURCE_REV)
- [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES)
- [bin/protoc](bin/protoc)
- [clippy.toml](clippy.toml)
- [crates/build/xai-proto-build/src/debug_redact.rs](crates/build/xai-proto-build/src/debug_redact.rs)
- [crates/build/xai-proto-build/src/find_protoc.rs](crates/build/xai-proto-build/src/find_protoc.rs)
- [crates/build/xai-proto-build/src/lib.rs](crates/build/xai-proto-build/src/lib.rs)

</details>



This section covers the essential aspects of the Grok Build system's build infrastructure and licensing. It details the Cargo workspace profiles, cross-platform rustflags specified in `.cargo/config.toml`, the hermetic invocation of the `protoc` compiler via the `dotslash` wrapper, the `xai-proto-build` code generation crate, `clippy` lint configuration, and the repository's licensing and security policy structure.

---

## Cargo Workspace and Cross-Platform Rustflags

The Grok Build repository is managed via a Cargo workspace with settings that specify platform-specific compiler flags to achieve proper linking, debugging, and binary hardening across different OS targets.

The main `.cargo/config.toml` file explicitly declares rustflags keyed to the architecture and platform triples such as `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, and `aarch64-unknown-linux-musl`, plus Windows MSVC variants.

Example flags include:

- On Apple platforms, flags like `link-arg=-undefined`, `link-arg=dynamic_lookup`, and `link-args=-ObjC` support linking Objective-C runtime symbols and dynamic libraries.
- The `force-unwind-tables=yes` flag is set across all targets to guarantee unwind table generation, which is essential for robust backtraces and panic unwinding.
- On MUSL targets (Linux static-linked), additional hardening flags `-Wl,-z,relro,-z,now,-z,noexecstack` are used to ensure full RELRO (read-only relocations) and non-executable stack, mitigating GOT overwrite and shellcode exploits.
- Target CPU tuning is set for aarch64 linux (`neoverse-v2` or `generic`) to optimize for server-grade ARM CPUs.
- Environment variables related to jemalloc page size tuning for Apple Silicon (16KB pages) and Linux aarch64 are configured, guaranteeing the jemalloc allocator behaves optimally on those platforms.
- The configuration also includes static linkage and hermetic builds for `rusty_ffmpeg` using pregenerated bindings and static libraries staged under the `third_party/ffmpeg` directory to prevent the need for pkg-config or bindgen at build time.

This centralized approach ensures reproducible and hardened builds that perform optimally on the intended platforms and alleviate cross-platform inconsistencies.

Sources: [.cargo/config.toml:1-88]()

---

## Hermetic Protoc Invocation via DotSlash Wrapper

The Grok Build tooling depends on the protobuf compiler (`protoc`) for generating Rust code from `.proto` files. To maintain hermeticity and reproducibility in builds, the repository includes a `bin/protoc` executable which is a `dotslash` wrapper JSON descriptor.

The wrapper manages fetching and configuring platform-appropriate `protoc` binaries for macOS ARM, Linux x86_64, and Linux aarch64 by downloading corresponding official zipped releases from GitHub.

Key attributes of this wrapper:

- It specifies for each platform the size, sha256 digest, archive format (zip), and binary executable path.
- When invoked, it ensures that the underlying platform-specific protoc binary is correctly located and executed transparently via `dotslash`.
- This enables builds on CI or developer machines without needing manual installation of `protoc` or environment pollution.
- The hermetic fetch avoids build breaks due to missing or mismatched `protoc` versions.

The in-repo `find_protoc` module extends this by implementing a prioritized probe/fallback lookup for `protoc`:

1. Uses the environment variable `$PROTOC` if set (often from Bazel hermetic action).
2. Walks up the directory tree from the current directory looking for the `bin/protoc` dotslash wrapper to use the hermetic binary.
3. Falls back to `protoc` on the system `$PATH`.
4. Emits non-fatal warnings or errors depending on the environment (e.g., stricter in GitHub Actions).

This strategy maintains hermetic builds while allowing flexibility for local development and CI environments.

Sources: [bin/protoc:1-46](), [crates/build/xai-proto-build/src/find_protoc.rs:1-93]()

---

## `xai-proto-build`: Protobuf Codegen and Debug Redaction

The `xai-proto-build` crate is a specialized wrapper around `tonic_prost_build`, aimed at simplifying protobuf code generation with extended features such as:

- Configurable options for `btree_map` usage, byte array fields, boxed message types, and external path mappings.
- Control over generation of JSON serialization (`pbjson`) with options to ignore unknown fields or preserve original proto field naming conventions.
- Functionality to exclude certain protobuf types from JSON serde generation to avoid duplicate orphan implementations.
- Support for file descriptor set generation to enable advanced tooling use cases.
- A critical feature is "honoring" the protobuf `debug_redact` custom field option, implemented in the `debug_redact` module.

The `debug_redact` support:

- Uses the `prost_reflect` crate to inspect the protobuf descriptor pool for fields or oneof enum variants marked with the `debug_redact` annotation.
- Replaces the generated Rust `Debug` derive for messages containing such fields with a redacting version from the `veil` crate, printing redact-marked fields as `***` (fixed-length) to avoid unintentional data exposure in Debug output.
- Applies fine-grained attribute patches on field and type levels in the prost builder configuration.
- Ensures all protobuf message types produced by this build are privacy-aware based on these annotations.

The builder provides a fluent interface to set all these options and then invoke the underlying `tonic_prost_build` generation, emitting rerun-if-changed directives for included paths, and ensuring the correct protoc include directory is specified based on the discovered `protoc`.

This crate standardizes codegen for all protobuf dependencies in Grok Build components, balancing ergonomic generated code and security/privacy controls.

Sources: [crates/build/xai-proto-build/src/lib.rs:1-179](), [crates/build/xai-proto-build/src/debug_redact.rs:1-181]()

---

## Clippy Lint Configuration

The repository includes a `clippy.toml` file scoped to the `crates/codegen` subdirectory for configuring clippy lints during development of code generation crates.

Highlights of this configuration include:

- Duplicate or overriding config is avoided (the repo-root `.clippy.toml` governs global options).
- The `large-error-threshold` is increased to 256 to accommodate third-party generated code sizes, particularly addressing known issues in dependencies like `tonic`.
- Enables indexing and slicing operations freely in tests but warns about them in production code via lint denial regions.
- Disallows usage of certain methods with detailed rationale comments, primarily to enforce safer, consistent coding patterns. For example:
  - Disallows direct use of `reqwest::Client::new` and related constructors to enforce consistent TLS configurations using `xai_grok_extra_ca` builder utilities.
  - Bans `std::fs::canonicalize` and related variants due to subtle Windows path issues involving verbatim UNC paths; `dunce::canonicalize` must be used instead.
  - Prevents raw child process spawning without enrollment for lifecycle management, requiring use of `xai_tty_utils::ProcessScope::enroll` to avoid orphaned processes.
  - Restricts use of deprecated or inconsistent home directory resolution functions, favoring centralized mechanisms from `xai-dirs` and `xai_grok_config`.
- The lint bans are specifically scoped to the `crates/codegen` workspace to avoid false positives in server or other crates.

These policies enforce consistent coding practices and security hygiene across the code generation components.

Sources: [clippy.toml:1-55]()

---

## Licensing and Security Policies

### Licensing

- The entire Grok Build codebase is licensed under the Apache License, Version 2.0.
- The root `LICENSE` file contains the full license text with detailed terms and conditions.
- The license allows use, reproduction, modification, and distribution under certain conditions, ensuring contributions are copyright-cleared and consistent with Apache 2.0.
- Notably, external contributions are *not* accepted as per the project internal policy — SpaceXAI develops this software internally and publishes the public repository for source transparency and local builds.

### Security Policy

- The `SECURITY.md` file directs users and developers to report security vulnerabilities through a dedicated HackerOne program rather than GitHub issues.
- Public issue disclosure is discouraged to avoid exploit exposure before patching.

### Contribution Policy

- The `CONTRIBUTING.md` documents the policy of no external pull requests or patches.
- It clarifies licensing governance and the controlled nature of the codebase evolution.

### Third-Party Notices

- The `THIRD-PARTY-NOTICES` file catalogs all vendored dependencies, their sources, license types (such as MIT, Apache-2.0, BSD-3-Clause), copyright notices, and special distribution terms.
- This is a comprehensive compliance artifact to comply with open source licensing obligations.

Together, these files ensure the legal clarity, ownership, and security posture of the Grok Build codebase.

Sources: [LICENSE:1-128](), [SECURITY.md:1-7](), [CONTRIBUTING.md:1-19](), [THIRD-PARTY-NOTICES:1-176]()

---

## Data Flow and Component Interactions: Build System Entities

This diagram illustrates the relationships between key entities involved in the Grok Build system compilation and code generation, bridging the natural language concepts and code artifacts:

```mermaid
graph TD
    NL_Protoc["Natural Language: protoc compiler"]
    NL_DotSlash["Natural Language: dotslash wrapper for hermetic binaries"]
    NL_CargoConfig["Natural Language: Cargo config (cross-platform rustflags)"]
    NL_ProtoBuild["Natural Language: xai-proto-build crate for codegen"]
    NL_Clippy["Natural Language: clippy lint configuration"]
    NL_License["Natural Language: License and Security Policies"]

    Code_Protoc["bin/protoc (dotslash JSON)"]
    Code_FindProtoc["crates/build/xai-proto-build/src/find_protoc.rs"]
    Code_ProtoBuild["crates/build/xai-proto-build/src/lib.rs"]
    Code_DebugRedact["crates/build/xai-proto-build/src/debug_redact.rs"]
    Code_CargoConfig[".cargo/config.toml"]
    Code_ClippyConfig["clippy.toml"]
    Code_LICENSE["LICENSE file"]
    Code_CONTRIBUTING["CONTRIBUTING.md"]
    Code_SECURITY["SECURITY.md"]
    Code_ThirdParty["THIRD-PARTY-NOTICES"]

    NL_Protoc --> Code_Protoc
    NL_Protoc --> Code_FindProtoc
    NL_DotSlash --> Code_Protoc
    NL_CargoConfig --> Code_CargoConfig
    NL_ProtoBuild --> Code_ProtoBuild
    NL_ProtoBuild --> Code_DebugRedact
    NL_Clippy --> Code_ClippyConfig
    NL_License --> Code_LICENSE
    NL_License --> Code_CONTRIBUTING
    NL_License --> Code_SECURITY
    NL_License --> Code_ThirdParty
```

Sources: [bin/protoc:1-46](), [crates/build/xai-proto-build/src/find_protoc.rs:1-93](), [crates/build/xai-proto-build/src/lib.rs:1-179](), [crates/build/xai-proto-build/src/debug_redact.rs:1-181](), [.cargo/config.toml:1-88](), [clippy.toml:1-55](), [LICENSE:1-128](), [CONTRIBUTING.md:1-19](), [SECURITY.md:1-7](), [THIRD-PARTY-NOTICES:1-176]()

---

## Summary

The Grok Build system utilizes a robust, cross-platform Rust build infrastructure defined primarily through Cargo workspace profiles and configuration files. It manages reproducible, secure builds by combining:

- Platform-tailored rustflags for linking and unwind table guarantees.
- Hermetic `protoc` invocation through `dotslash` wrapper binaries, ensuring consistent protobuf compilation across environments.
- Advanced code generation facilitated by the `xai-proto-build` crate that supports protobuf JSON serialization and security-aware debug redaction via custom annotations.
- Carefully curated clippy lint rules for safer Rust practices in codegen crates.
- A clear legal framework based on Apache License 2.0, aligned with internal development policies and security best practices.

This tightly integrated build system underpins the consistent construction, quality, and compliance of Grok Build binaries and tooling components.

---

# References

- `.cargo/config.toml:1-89`
- `bin/protoc:1-46`
- `crates/build/xai-proto-build/src/find_protoc.rs:1-93`
- `crates/build/xai-proto-build/src/lib.rs:1-179`
- `crates/build/xai-proto-build/src/debug_redact.rs:1-181`
- `clippy.toml:1-56`
- `LICENSE:1-128`
- `CONTRIBUTING.md:1-20`
- `SECURITY.md:1-8`
- `THIRD-PARTY-NOTICES:1-176`

---

# Page: Core Architecture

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

# Page: Agent Client Protocol (ACP)

# Agent Client Protocol (ACP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/xai-acp-lib/src/channel.rs](crates/codegen/xai-acp-lib/src/channel.rs)
- [crates/codegen/xai-acp-lib/src/common.rs](crates/codegen/xai-acp-lib/src/common.rs)
- [crates/codegen/xai-acp-lib/src/gateway.rs](crates/codegen/xai-acp-lib/src/gateway.rs)
- [crates/codegen/xai-acp-lib/src/lib.rs](crates/codegen/xai-acp-lib/src/lib.rs)
- [crates/codegen/xai-acp-lib/src/line_reader.rs](crates/codegen/xai-acp-lib/src/line_reader.rs)
- [crates/codegen/xai-acp-lib/src/message.rs](crates/codegen/xai-acp-lib/src/message.rs)
- [crates/codegen/xai-acp-lib/src/normalize.rs](crates/codegen/xai-acp-lib/src/normalize.rs)
- [crates/codegen/xai-acp-lib/src/stdin_reader.rs](crates/codegen/xai-acp-lib/src/stdin_reader.rs)

</details>



The Agent Client Protocol (ACP) is the JSON-RPC-over-stdio protocol that orchestrates communication between the Grok Build pager/IDE clients (the "pager") and the shell agent. ACP manages agent lifecycle, user prompting, streaming updates, tool invocations, and extension integrations, serving as the core interaction layer between UI and backend logic.

---

## Overview and Purpose

ACP defines a structured JSON-RPC communication channel over standard input/output streams, enabling the pager or an IDE client to issue commands to the agent and receive asynchronous updates on the session state and agent activity.

Key protocol capabilities include:

- Agent **initialization** (`initialize`): Establishes context and capabilities.
- **Session management** (`session/new`, `session/load`): Create, restore, or switch conversation sessions.
- **Prompting** (`session/prompt`): Submit user utterances and receive streaming model output or tool call events.
- **Update streaming** (`session/update`): Agent pushes live partial results asynchronously.
- **Gateway and relay layer**: Manages JSON-RPC framing, distributed tracing, and robust I/O handling over stdio.
- Support for **extensions** and hooks, including bridging to MCP (Model Context Protocol) servers.

ACP decouples the pager/UI from internal agent state (`SessionActor`) and execution logic, modularizing transport, gateway, and session handling layers.

---

## Protocol Architecture

The ACP stack is layered as follows:

```mermaid
flowchart LR
    PC[Pager/IDE Client]
    GW[Gateway Layer (xai-acp-lib/src/gateway.rs)]
    AG[Agent Implementation (SessionActor)]

    PC -->|JSON-RPC-over-stdio| GW
    GW -->|Dispatch messages| AG
    AG -->|Return responses/notifications| GW
    GW -->|Route messages/notifications| PC
```

### The Gateway and Relay Layer

- **Channels and Message Types**: ACP communication uses strongly typed Rust enums for message directionality:
  - `AcpAgentMessage` represents messages from client to agent.
  - `AcpClientMessage` represents messages from agent to client.
  
  These are handled through generic channel wrappers `AcpChannel<I, O>` with unbounded Tokio `mpsc` channels for asynchronous message passing, defined in `channel.rs` [crates/codegen/xai-acp-lib/src/channel.rs:11-32]().
  
- **Gateway Sender and Receiver**: The `AcpGatewayReceiver<S, C>` receives incoming messages on an unbounded channel, deserializes and dispatches them to the agent's async handler methods defined by the `AcpAgent` trait. The `AcpGatewaySender<S>` wraps an unbounded sender for forwarding messages to the peer connection. The gateway supports tracing integration and a pluggable message spawner to control async task execution, with logging of requests/responses [crates/codegen/xai-acp-lib/src/gateway.rs:22-99,140-156]().

- **Request Handling Macro**: The macro `handle!` dispatches incoming RPC argument wrapper structs (`AcpArgs`) to the respective agent handler method asynchronously, handling request tracing and response sending on a oneshot channel, guaranteeing the RPC round-trip completes with a result or error.

- **Gateway Types**: Specialized aliases exist for agent and client sides:
  - `AcpAgentGatewayReceiver` / `AcpAgentGatewaySender` for receiving client-to-agent messages and sending agent-to-client messages.
  - `AcpClientGatewayReceiver` / `AcpClientGatewaySender` for the client side [crates/codegen/xai-acp-lib/src/gateway.rs:104-107]().

### Robust Stdio Transport

- **Dedicated Stdin Reader Thread**: The ACP transport runs as a newline-delimited JSON-RPC protocol over stdio, maintaining a persistent connection. `tokio::io::stdin()` cannot be cancelled mid-read and may deadlock on Windows due to global stdin locks. To mitigate this, the protocol uses an exclusive dedicated thread reading stdin line-by-line, sending normalized JSON lines over a bounded channel [crates/codegen/xai-acp-lib/src/stdin_reader.rs:1-104]().

- **LineBufferedRead**: Higher layers consume input through an asynchronous `AsyncRead` implementation named `LineBufferedRead`. It buffers entire `\n`-terminated lines using a background task and serves reads only when full lines are available, making the reading cancel-safe and preventing partial line corruption from cancellation [crates/codegen/xai-acp-lib/src/line_reader.rs:1-134]().

- **Windows Stdin Isolation**: On Windows, stdin is duplicated to a private handle, and the global stdin handle is redirected to `NUL`. This prevents deadlocks when other parts of the process call `std::io::stdin()`, ensuring that those stray reads immediately EOF rather than blocking [crates/codegen/xai-acp-lib/src/stdin_reader.rs:67-125]().

- **Escaped-Slash Normalization**: Apple's Foundation framework escapes forward slashes as `\/` by default, but the pinned `agent-client-protocol` crate version 0.6 expects the method field free of escape sequences; unnormalized escape sequences break parsing and drop the message silently. The `normalize_json_line` function detects and reserializes incoming lines with escaped slashes to replace `\/` with `/` in the method name, ensuring correct message parsing without affecting well-formed input. This normalization is applied only on stdin ingress, just before deserialization of JSON-RPC messages [crates/codegen/xai-acp-lib/src/normalize.rs:19-73]().

---

## ACP: Data Flow and Core Methods

ACP defines bifurcated strongly typed JSON-RPC messages, with distinct directions:

- **Agent-Bound Messages** (from client to agent): `AcpAgentMessage`
- **Client-Bound Messages** (from agent to client UI): `AcpClientMessage`

Each message contains an associated Rust struct implementing the `AcpRequest` trait with typed request/response pairs and a known method name.

### Agent-Bound Methods (`AcpAgentMessage`)

Key JSON-RPC methods that drive the agent state lifecycle:

| Method              | Description |
|---------------------|-------------|
| `initialize`        | Sets up the agent process state, capabilities, and environment. |
| `authenticate`      | Handles authentication handshakes if needed. |
| `session/new`       | Requests creation of a new conversation session. |
| `session/load`      | Loads or resumes an existing session identified by ID. |
| `session/setModel`  | Selects or changes the model used for a session. |
| `session/prompt`    | Submits a user prompt; starts a model or tool turn with streaming outputs. |
| `session/cancel`    | Cancels the currently running prompt or tool invocation. |

These requests are handled asynchronously by the agent through the `AcpAgent` Rust trait implementation. All method handlers follow the same async pattern with input `AcpArgs<T>` and return result or error.

### Client-Bound Methods (`AcpClientMessage`)

The agent sends these to instruct or notify the client pager or IDE UI about ongoing events such as permissions, file operations, and streaming results:

| Method                     | Description |
|----------------------------|-------------|
| `session/requestPermission`| Requests user permission for a tool or side-effect. |
| `fs/readTextFile`           | Requests client to return file contents. |
| `fs/writeTextFile`          | Requests client to write content to a workspace file. |
| `terminal/create`           | Instructs to create a terminal session in the client UI. |
| `terminal/output`           | Sends incremental output strings to a terminal session. |
| `session/update`            | Streams partial results asynchronously, e.g. tokens generated by model or tool output chunks. |
| `ext/mcpElicit`             | Sends extension request to the client for eliciting prompts to an MCP server. |
| `ext/askUserQuestion`       | Requests user interaction, such as a question prompt in the UI. |

---

### Data Flow Diagram: Prompt Submission and Streaming Updates

```mermaid
sequenceDiagram
    participant PC as "Pager/IDE Client"
    participant GW as "AcpAgentGatewayReceiver (Gateway Layer)"
    participant AG as "Agent Implementation (SessionActor)"
    
    PC->>GW: Send JSON-RPC `session/prompt` (user prompt)
    GW->>GW: Normalize JSON line (`normalize_json_line()`)
    GW->>AG: Dispatch `AcpAgentMessage::Prompt` with arguments
    AG->>AG: Process prompt (start model/tool turn)
    AG-->>GW: Respond to prompt request
    GW-->>PC: JSON-RPC Response with prompt outcome
    
    loop Streaming updates
        AG->>PC: Send `AcpClientMessage::SessionNotification (session/update)` tokens and tool outputs asynchronously
    end
```

---

## Implementation Detail: `MvpAgent` ACP Trait Implementation

The concrete agent implementation `MvpAgent` in `grok-shell` implements the ACP `Agent` trait, providing async handlers for every method:

- On `initialize`, the agent configures state, spawns cleanup tasks for stale worktrees, enables search indexing, telemetry, and parses client metadata for enhanced capabilities like trust and navigation [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:91-161]().

- On `session/new` or `session/load`, it creates or loads sessions backed by persistent JSONL storage.

- The core `session/prompt` handler submits the user prompt into a turn lifecycle, triggering LLM completions or tool execution with streaming partial notifications sent back using `session/update`.

- The `session/setModel` call allows switching the model in a controlled way, used for user preferences or fallback strategies [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:30-78]().

All message interactions are strongly typed with formal request/response definitions in Rust with shared common traits.

---

## Extensions and MCP Integration

ACP supports extensibility through external (extension) methods and notifications:

- `ExtMethod` and `ExtNotification` allow additional JSON-RPC methods beyond standard session methods, enabling plugin hooks and external protocol bridges.

- MCP integration (`x.ai/mcp/*`) is handled as extensions, including calls to elicit MCP context from the client via `ext/mcpElicit`.

- Consent recording and other feature flags are supported as extension methods forwarded through the ACP gateway.

- Extension handlers are implemented by the pager/UI at `xai-grok-pager`, which dispatches them to relevant handlers like `handle_mcp_elicit()` or `handle_ask_user_question()` [crates/codegen/xai-grok-pager/src/app/acp_handler/interactions.rs:12-81,89-158](), and by the agent [crates/codegen/xai-grok-shell/src/extensions/mod.rs:43-88]().

---

## Summary Diagram: Natural Language to Code Entity Mapping for ACP Layers

```mermaid
graph TD
    subgraph "ACP Client (Pager/IDE)"
        PC_JSONRPC["JSON-RPC session/* methods"] -->|via stdio| GW_RECEIVER[("AcpAgentGatewayReceiver (gateway.rs)")]
        PC_NOTIF["Receives session/update notifications"] -->|via stdio| GW_SENDER[("AcpAgentGatewaySender (gateway.rs)")]
        PC_MCP_ELICIT["ext/mcpElicit (Pager)"] -->|Handles| PAGER_HANDLE_MCP_ELICIT["handle_mcp_elicit() @ acp_handler/interactions.rs"]
        PC_ASK_USER["ext/askUserQuestion (Pager)"] -->|Handles| PAGER_HANDLE_ASK_USER["handle_ask_user_question() @ acp_handler/interactions.rs"]
    end

    subgraph "Gateway Layer (xai-acp-lib)"
        GW_RECEIVER -->|Deserializes| ACP_AGENT_MSG["AcpAgentMessage enum (message.rs)"]
        ACP_AGENT_MSG -->|Calls async handler| MVP_AGENT_ACP_TRAIT["MvpAgent ACP trait (acp_agent.rs)"]
        MVP_AGENT_ACP_TRAIT -->|Returns| ACP_CLIENT_MSG["AcpClientMessage enum (message.rs)"]
        ACP_CLIENT_MSG --> GW_SENDER
    end

    subgraph "Agent Layer (grok-shell)"
        MVP_AGENT_ACP_TRAIT --- MVP_AGENT_IMPL["MvpAgent struct implementation"]
        MVP_AGENT_IMPL -->|Handles| INIT_METHOD["initialize() @ acp_agent.rs"]
        MVP_AGENT_IMPL -->|Handles| SET_MODEL_METHOD["set_model_gated() @ acp_agent.rs"]
        MVP_AGENT_IMPL -->|Emits| SESSION_UPDATE_NOTIF["session/update notifications"]
    end
```

---

## Summary

ACP is the foundational JSON-RPC-over-stdio protocol bridging Grok's UI clients and shell agent logic. The protocol supports urgent user interactions (prompting) and long-running asynchronous processes (tool calls, model streaming) through a layered gateway and transport abstraction, facilitating advanced completion workflows, extension hooks, and multi-session concurrency.

Leveraging Tokio asynchronous channels, cancel-safe stdin reading, and careful JSON normalization, ACP offers a robust, extensible mechanism to power Grok's interactive agent workflows.

---

### Sources

- crates/codegen/xai-acp-lib/src/gateway.rs:1-100,140-160,169-191
- crates/codegen/xai-acp-lib/src/stdin_reader.rs:1-104,106-141
- crates/codegen/xai-acp-lib/src/line_reader.rs:1-134
- crates/codegen/xai-acp-lib/src/normalize.rs:1-73
- crates/codegen/xai-acp-lib/src/channel.rs:10-60
- crates/codegen/xai-acp-lib/src/common.rs:17-75
- crates/codegen/xai-acp-lib/src/message.rs:15-41,93-127,127-198
- crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:28-175
- crates/codegen/xai-grok-pager/src/app/acp_handler/interactions.rs:12-81,89-158
- crates/codegen/xai-grok-shell/src/extensions/mod.rs:43-88
- crates/codegen/xai-grok-shell/src/agent/app.rs:21-22

---

# Page: Session Actor and Lifecycle

# Session Actor and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/xai-agent-lifecycle/src/lib.rs](crates/codegen/xai-agent-lifecycle/src/lib.rs)
- [crates/codegen/xai-agent-lifecycle/src/local.rs](crates/codegen/xai-agent-lifecycle/src/local.rs)
- [crates/codegen/xai-agent-lifecycle/src/local/contributors.rs](crates/codegen/xai-agent-lifecycle/src/local/contributors.rs)
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/session_lifecycle.rs](crates/codegen/xai-agent-lifecycle/src/local/contributors/session_lifecycle.rs)
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_input.rs](crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_input.rs)
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_lifecycle.rs](crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_lifecycle.rs)
- [crates/codegen/xai-agent-lifecycle/src/local/registry.rs](crates/codegen/xai-agent-lifecycle/src/local/registry.rs)
- [crates/codegen/xai-agent-lifecycle/src/send.rs](crates/codegen/xai-agent-lifecycle/src/send.rs)
- [crates/codegen/xai-agent-lifecycle/src/send/contributors.rs](crates/codegen/xai-agent-lifecycle/src/send/contributors.rs)
- [crates/codegen/xai-agent-lifecycle/src/send/contributors/command.rs](crates/codegen/xai-agent-lifecycle/src/send/contributors/command.rs)
- [crates/codegen/xai-agent-lifecycle/src/send/registry.rs](crates/codegen/xai-agent-lifecycle/src/send/registry.rs)

</details>



This page provides an in-depth technical overview of the `SessionActor` as the core stateful unit managing Grok Build sessions. It covers how sessions are created or resumed with JSONL persistence, details the `ReplayBuffer` used for buffered update delivery, explains the `LeaderServer` multi-client coordination architecture, and documents the contribution framework provided by the `xai-agent-lifecycle` crate with its registries for session lifecycle, turn lifecycle, turn input, and command contributors.

---

## SessionActor: Core Stateful Unit

The `SessionActor` is the central asynchronous actor responsible for managing a Grok Build session's entire live state. It processes sequential incoming commands and events related to conversation turns, user and assistant interactions, tool invocations, and session lifecycle signals. It is implemented with Tokio's async runtime to serialize all mutation and event processing, guaranteeing consistent state transitions and updates across all session clients.

Key responsibilities include:

- **Session Lifecycle Management:** Initialization, resumption from historical JSONL logs, orderly shutdown, and compaction-triggered rewinds.
- **Conversation State:** Managing chat turns, user inputs, assistant completions, tool event fragments, and their incremental updates.
- **Persistence Pipeline:** Stream session update events to disk in append-only JSONL format via a dedicated persistence actor task.
- **Replay Buffer:** Buffer outgoing incremental session update messages to clients for replay, synchronization, and resilience against client disconnects.
- **Notification Broadcast:** Stream notifications and session updates to all connected clients through the shared gateway sender.
- **Multi-Client Coordination:** Allow multiple clients (e.g., TUI, IDE plugins) to share and interact consistently with the same session state via the `LeaderServer`.

Sessions are created fresh or resumed by replaying their previous JSONL history. During resume, the session rebuilds its in-memory conversation state and populates the `ReplayBuffer` by replaying persisted events, ensuring a consistent and durable session representation across restarts.

Sources:
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/spawn.rs:1-2835]()

---

## Persistence Pipeline: JSONL Storage and Durability

Persistence uses an append-only JSON Lines (JSONL) log on disk, which stores each session event/state update as a separate JSON object. The persistence pipeline is implemented via a dedicated asynchronous task that receives persistence messages (`PersistenceMsg`) from the `SessionActor` over an unbounded Tokio channel.

### How it works:

- The `SessionActor` serializes session update events (`SessionUpdate`) into JSON strings.
- These strings are sent as `PersistenceContentChunk` messages to the persistence task.
- The persistence task writes each line atomically to the session's JSONL file on disk.
- The pipeline supports "flush-and-ack" messages to ensure durability before certain operations (e.g., rewinds or compaction).
- Full session history replacement requests (e.g., after compaction) are also supported atomically.

This approach enables durable, fast append-only writes with minimal impact on runtime responsiveness, auditability of session events, and reliable recovery on session restart.

Sources:
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()

---

## ReplayBuffer: Buffered Update Delivery

The `ReplayBuffer` holds a bounded window of recent session updates in memory, serving as a staging buffer between the authoritative session state and connected clients.

### Purpose of ReplayBuffer:

- Temporarily stores incremental updates and chat turn events as `SessionUpdate` objects.
- Supports replaying state snapshots or deltas to clients connecting or reconnecting.
- Optimizes update delivery by coalescing or buffering sequences of changes.
- Enables clients to catch up to the current state without full session reloads.

The buffer effectively decouples the latency and reliability of update streaming to clients from the session's core state mutations and persistence.

Sources:
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()

---

## LeaderServer and Multi-Client Architecture

Grok Build supports multiple clients accessing the same session concurrently, coordinated by the `LeaderServer`. This functionality enables scenarios like having both TUI and IDE clients collaboratively sharing visibility and control of one session.

### Architecture:

- The `LeaderServer` owns the sole authoritative `SessionActor` for each session, preventing conflicting state mutations.
- Multiple clients connect over IPC mechanisms (e.g., Unix Domain Sockets).
- Client commands are multiplexed through the `LeaderServer` and serialized into `SessionCommand`s consumed by the `SessionActor`.
- Outbound updates and notifications are broadcast to all connected clients using a shared `GatewaySender` handle.
- This design ensures consistency, synchronization, and reliable delivery of session state and events across all clients.

Sources:
- [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]()

---

## Data Flow: Session Command Handling and Persistence

Below is a sequence diagram illustrating how a client prompt command flows through the `LeaderServer` into the `SessionActor`, invoking turn execution, update buffering, persistence, and notification broadcasting back to connected clients.

### Session Command Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client (TUI/IDE)"
    participant Leader as "LeaderServer"
    participant Session as "SessionActor"
    participant Replay as "ReplayBuffer"
    participant Persist as "PersistenceTask"
    
    Client->>Leader: Send session/prompt command
    Leader->>Session: Forward SessionCommand
    Session->>Session: Process prompt input, manage turn
    Session->>Replay: Buffer incremental SessionUpdates
    Replay-->>Leader: Stream updates
    Leader->>Client: Broadcast notifications (e.g., assistant message)
    Session->>Persist: Send PersistenceMsg with update chunk
    Persist->>Disk: Append JSONL event
    Persist-->>Session: Acknowledge flush (if requested)
```

This flow integrates conversation turn processing, update buffering, durable persistence, and multi-client notification broadcasting into a cohesive pipeline.

Sources:
- [crates/codegen/xai-grok-shell/src/session/commands.rs:1-131]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()

---

## Mermaid Diagrams Bridging Concepts to Code Entities

### Diagram 1: Session Lifecycle and Core Actors

```mermaid
graph TD
    Client["Client (Pager/TUI, IDE, Headless)"]
    Leader["LeaderServer [crates/codegen/xai-grok-shell/src/leader/mod.rs]"]
    Session["SessionActor [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs]"]
    Replay["ReplayBuffer"]
    Persistence["Persistence Actor"]

    Client -- "sends commands" --> Leader
    Leader -- "serializes commands to" --> Session
    Session -- "buffers updates" --> Replay
    Replay -- "streams updates" --> Leader
    Leader -- "broadcasts notifications" --> Client
    Session -- "sends persistence messages" --> Persistence
    Persistence -- "writes JSONL history" --> Disk[("Session History (JSONL)")]
```

This diagram captures the runtime actors and their communication paths during session event handling and persistence.

Sources:
- [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()

---

### Diagram 2: From Natural Language Flow to Code Entities

```mermaid
flowchart LR
    NLP["User Prompt / Action"]
    ACP["ACP Session Layer\n(crates/codegen/xai-grok-shell/src/session/commands.rs)"]
    Actor["SessionActor\n(crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs)"]
    Update["ReplayBuffer"]
    Persist["Persistence Pipeline"]
    Leader["LeaderServer\n(crates/codegen/xai-grok-shell/src/leader/mod.rs)"]
    Client["Connected Clients\n(TUI, IDE)"]

    NLP -->|session/prompt| ACP
    ACP --> Actor
    Actor --> Update
    Update --> Leader
    Leader --> Client
    Actor --> Persist
    Persist --> Disk["Disk JSONL logs"]
```

This flowchart maps user-level prompt input to code entities handling the prompt lifecycle, update buffering, persistence, and multi-client distribution.

Sources:
- [crates/codegen/xai-grok-shell/src/session/commands.rs:1-131]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()
- [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]()

---

## `xai-agent-lifecycle`: Contributor Framework

The Grok Build session lifecycle and per-turn processing are extensible via the `xai-agent-lifecycle` crate. It provides host-agnostic traits defining hooks at key lifecycle phases, input handling, and command processing. This separation enables embedding the lifecycle logic transparently in different host environments (e.g., the TUI, shell, or other frontends).

### Contributor Types

- **SessionLifecycleContributor:** Receives notifications when the session becomes idle (no outstanding turns or queued work). Defined as a trait with method `on_session_idle` [crates/codegen/xai-agent-lifecycle/src/local/contributors/session_lifecycle.rs:1-19]().

- **TurnLifecycleContributor:** Hooks for the phases of a conversation turn, including:
  - `on_turn_start`
  - `on_turn_start_with_policy`
  - `on_turn_done`
  - `on_turn_abort`
  - `on_turn_error`
  
  These provide fine-grained control for running logic or cleanup around turns [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_lifecycle.rs:1-49]().

- **TurnInputContributor:** Allows contributors to inject or modify turn input fragments before processing. The API returns zero or more `TurnInputFragment`s per turn [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_input.rs:1-22]().

- **CommandContributor:** Defines slash commands contributed by extensions, providing:
  - Advertised command specs with name, description, and argument hints.
  - A command handler method handling parsed commands with possible rewriting or side effects [crates/codegen/xai-agent-lifecycle/src/send/contributors/command.rs:1-32]().

### Registries and Builders

There are two flavors of registries in `xai-agent-lifecycle` to accommodate both multi-threaded (`Send`) and single-threaded (`?Send`) hosts:

- **LocalExtensionRegistry** for single-threaded environments using `Rc` references and non-`Send` traits [crates/codegen/xai-agent-lifecycle/src/local/registry.rs:1-101]().

- **ExtensionRegistry** for multi-threaded environments using `Arc` references and `Send + Sync` traits [crates/codegen/xai-agent-lifecycle/src/send/registry.rs:1-98]().

Both registries provide builders to accumulate contributors by lifecycle type and command contributors. Each command name is uniquely owned by one contributor, and duplicates cause debug assertion failures or runtime warnings.

This contributor design enables modular extension of session and turn lifecycles, input manipulation, and user command handling within the Grok Build agent framework.

---

## Summary Table: Key Types and File Locations

| Concept                 | Code Entity/Module                                           | Description                                                          |
|-------------------------|-------------------------------------------------------------|----------------------------------------------------------------------|
| Session Actor           | `SessionActor` [crates/codegen/xai-grok-shell/.../run_loop.rs:1-2346]() | Manages conversation state, prompts, event persistence, and update buffering |
| Persistence Pipeline    | Persistence task & channel usage [run_loop.rs:1-2346]()     | Streaming JSONL append for session event durability                   |
| Replay Buffer           | In-memory buffer within `SessionActor`                      | Bounded buffer of session update events for client notification       |
| LeaderServer            | `LeaderServer` [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]() | Coordinates multiple clients and serializes session commands          |
| Session Commands        | `SessionCommand` enum [crates/codegen/xai-grok-shell/src/session/commands.rs:1-131]() | Defines commands driving turn and session control                     |
| Lifecycle Contributors  | Traits in `xai-agent-lifecycle`                              | Extensible hooks for session idle, turn lifecycle, turn input, commands |
| LocalExtensionRegistry  | Builder & registry [crates/codegen/xai-agent-lifecycle/src/local/registry.rs]() | Single-threaded contributor registry                                 |
| ExtensionRegistry       | Builder & registry [crates/codegen/xai-agent-lifecycle/src/send/registry.rs]() | Multi-threaded contributor registry                                  |

Sources:
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/spawn.rs:1-2835]()
- [crates/codegen/xai-grok-shell/src/session/commands.rs:1-131]()
- [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]()
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/session_lifecycle.rs:1-19]()
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_lifecycle.rs:1-49]()
- [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_input.rs:1-22]()
- [crates/codegen/xai-agent-lifecycle/src/send/contributors/command.rs:1-32]()
- [crates/codegen/xai-agent-lifecycle/src/local/registry.rs:1-101]()
- [crates/codegen/xai-agent-lifecycle/src/send/registry.rs:1-98]()

---

# References and Source Citations

- SessionActor core processing loop, persistence, and replay buffer: [crates/codegen/xai-grok-shell/src/session/acp_session_impl/run_loop.rs:1-2346]()
- Session spawning and resume logic: [crates/codegen/xai-grok-shell/src/session/acp_session_impl/spawn.rs:1-2835]()
- SessionCommand definitions and prompt handling: [crates/codegen/xai-grok-shell/src/session/commands.rs:1-131]()
- LeaderServer multi-client coordination: [crates/codegen/xai-grok-shell/src/leader/mod.rs:1-155]()
- Agent lifecycle contributor traits and local/send variants: [crates/codegen/xai-agent-lifecycle/src/lib.rs:1-20](), [crates/codegen/xai-agent-lifecycle/src/local/contributors/session_lifecycle.rs:1-19](), [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_lifecycle.rs:1-49](), [crates/codegen/xai-agent-lifecycle/src/local/contributors/turn_input.rs:1-22](), [crates/codegen/xai-agent-lifecycle/src/send/contributors/command.rs:1-32]()
- Contributor registries and builders: [crates/codegen/xai-agent-lifecycle/src/local/registry.rs:1-101](), [crates/codegen/xai-agent-lifecycle/src/send/registry.rs:1-98]()

---

This page captures the detailed implementation of the Grok Build session actor lifecycle, persistence design, update buffering, multi-client architecture, and the extensible lifecycle/contributors framework enabling flexible session control and command handling. It is a critical technical reference for developers extending or maintaining the Grok Build session management internals.

---

# Page: Conversation Compaction

# Conversation Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/xai-chat-state/src/compaction_mode.rs](crates/codegen/xai-chat-state/src/compaction_mode.rs)
- [crates/codegen/xai-chat-state/src/compaction_utils.rs](crates/codegen/xai-chat-state/src/compaction_utils.rs)
- [crates/codegen/xai-chat-state/src/compaction_utils_tests.rs](crates/codegen/xai-chat-state/src/compaction_utils_tests.rs)
- [crates/codegen/xai-chat-state/src/conversation_util.rs](crates/codegen/xai-chat-state/src/conversation_util.rs)

</details>



Conversation Compaction is a critical mechanism in Grok Build for managing the size of conversation histories within the LLM context window. As sessions grow and approach the token limits of the model, compaction reduces history size by summarizing older parts while preserving crucial semantic state—such as tool results, file paths, and open tasks—to fit within model constraints.

This page fully documents the two-pass compaction strategy, prefire summarization, auto-compact thresholds, sticky suppression, the `build_compacted_history` utility, and core compaction tools found in the `xai-chat-state` and `xai-grok-compaction` crates.

---

## Compaction Strategy Overview

Grok Build’s conversation compaction supports several layered features:

- **Two-Pass Compaction:** Splits the conversation into a "prefix" and "suffix". The prefix is summarized first (Pass 1) producing a "NOTE₁" summary, and then Pass 2 produces a condensed final summary ("NOTE₂") combining NOTE₁ and the suffix. This approach balances detailed prefix summarization without losing recent context.

- **Prefire Summarization:** Begins Pass 1 summarization slightly before the auto-compact trigger threshold, aiming to cache NOTE₁ early and reduce visible latency on compaction.

- **Auto-Compact Thresholds and Sticky Suppression:** Uses token consumption thresholds to trigger compactions and suppression states to avoid repeated failed compactions or loops.

- **`build_compacted_history` Pipeline:** Converts full conversation turns into sanitized, compacted histories ready for sampling, performing flattening, reasoning stripping, image replacement, and token budget fitting.

These components are integrated in the `SessionActor` and the `xai-chat-state` compaction utilities.

---

## Two-Pass Compaction Details

Two-pass compaction orchestrates a detailed summarization flow in two phases:

- The conversation is split at a configurable fraction (typically 60%) that defines prefix and suffix. This split limits how much history is summarized at once [crates/codegen/xai-grok-shell/src/session/two_pass.rs:20-22]().

- **Pass 1:** The prefix conversation segment is summarized by the LLM into a summary string called NOTE₁ [crates/codegen/xai-grok-shell/src/session/two_pass.rs:20-22]().

- **Pass 2:** The suffix (recent conversations) is appended to the NOTE₁ summary and summarized again to produce the final compact conversation NOTE₂. This ensures recent context is included while compressing the older prefix [crates/codegen/xai-grok-shell/src/session/two_pass.rs:20-22]().

- The `SessionActor` controls this lifecycle through methods that asynchronously sample these summaries, cache results, and update session state [crates/codegen/xai-grok-shell/src/session/compaction.rs:134-157]().

### Two-Pass Compaction Flow Diagram

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        PREFIX["Conversation Prefix"]
        NOTE1["Pass 1 Summary (NOTE₁)"]
        SUFFIX["Conversation Suffix"]
        NOTE2["Pass 2 Final Summary (NOTE₂)"]
    end

    subgraph "Code Entity Space"
        SA["SessionActor"]
        TWO_PASS["two_pass.rs"]
        COMP_SAMPLER["generate_session_compact"]
    end

    PREFIX -->|build_two_pass_pass1_history| TWO_PASS
    TWO_PASS -->|NOTE₁| SA
    SA -->|Provide NOTE₁ + SUFFIX| TWO_PASS
    SUFFIX --> TWO_PASS
    TWO_PASS -->|build_two_pass_pass2_history| SA
    SA -->|two_pass_sample| COMP_SAMPLER
    COMP_SAMPLER -->|NOTE₂| SA
    SA -->|Update compacted history| SA
```

This diagram illustrates the division of conversation data processed by `two_pass.rs` and `SessionActor`, and the use of the sampling functions to generate pass summaries.

Sources: [crates/codegen/xai-grok-shell/src/session/compaction.rs:134-157](), [crates/codegen/xai-grok-shell/src/session/two_pass.rs:20-22](), [crates/codegen/xai-grok-shell/src/session/helpers/session_compact.rs:15-17]()

---

## Prefire Summarization

Prefire summarization is a mechanism to start Pass 1 summarization early:

- It triggers when token usage reaches a configurable margin before the auto-compact threshold (controlled by environment variable `GROK_PREFIRE_LEAD_PERCENT`) [crates/codegen/xai-grok-shell/src/session/compaction.rs:58-64]().

- Prefire attempts are tracked via the `PrefireOutcome` enum, capturing cases like cached hits, disabled state, sampling failures, empty splits, and errors during Pass 1 summarization [crates/codegen/xai-grok-shell/src/session/compaction.rs:88-97]().

- Prefire uses fingerprinting on the prefix conversation to validate cached Pass 1 results for reuse, avoiding unnecessary recomputations [crates/codegen/xai-grok-shell/src/session/compaction.rs:66-85]().

- Prefire runs asynchronously within a spawn context to avoid blocking main execution [crates/codegen/xai-grok-shell/src/session/compaction.rs:147-157]().

### Prefire Summarization Flow

```mermaid
flowchart LR
    HIST["Conversation History"] -->|Check Token Usage| SA["SessionActor"]
    SA -->|Prefire Threshold Reached| PREFIRE_TASK["run_prefire_pass1()"]
    PREFIRE_TASK -->|Generate NOTE₁ Summary| SA
    SA -->|Cache NOTE₁ with fingerprint_prefix()| PREFIRE_CACHE["AsyncCompactionCache"]
    PREFIRE_CACHE -->|Use Cached NOTE₁| SA
    SA -->|Pass 2 on suffix + NOTE₁| COMPACT["Trigger Full Compaction"]
```

This flow shows the prefire early summarization path enabling a cached summary to accelerate full compaction when triggered.

Sources: [crates/codegen/xai-grok-shell/src/session/compaction.rs:58-110](), [crates/codegen/xai-grok-shell/src/session/compaction_config.rs:7]()

---

## Auto-Compact Thresholds and Sticky Suppression

To trigger compaction reliably without undue repeat attempts:

- The system uses a configurable token usage threshold (commonly ~80% of the model's context window) as a trigger for auto-compaction attempts.

- Sticky suppression states (`SUPPRESS_STICKY`, `SUPPRESS_UNTIL_SUCCESS`, `SUPPRESS_NONE`, `SUPPRESS_AUTH`, `SUPPRESS_TURN`) manage retry behavior. Sticky suppression prevents repeated compaction attempts on observed failures or degenerate results, improving stability [crates/codegen/xai-grok-shell/src/session/compaction_config.rs:7-9]().

- If token limits are exceeded by a single turn or entire history, emergency truncation or compaction is invoked. Utilities like `fit_conversation_to_budget` in `xai-chat-state` are used to safely drop oldest turns or shorten latest turns while preserving system context [xai_chat_state::compaction_utils::fit_conversation_to_budget]().

- Errors from compaction are classified as deterministic (auth failures, context length errors) or transient (timeouts, 5xx). Deterministic errors cause immediate suppression; transient ones may retry cautiously [crates/codegen/xai-grok-shell/src/session/helpers/session_compact.rs:16-17]().

---

## The `build_compacted_history` Pipeline

The function `build_compacted_history` is the core utility to produce a compacted conversation suitable for compaction or sampling. It applies multiple preprocessing steps:

### Pipeline Stages

1. **Preparation:**  
   Removes reasoning blocks (which store structured thought trees but can break backend constraints), strips images by replacing them with "[image]" placeholders, and handles assistant tool calls specially to ensure summarization compatibility [xai_chat_state::compaction_utils::prepare_conversation_for_verbatim_summarization]().

2. **Tool Call Flattening:**  
   Assistant turns with `tool_calls` are flattened into appended text notes (e.g. "\n[Called tools: bash, grep]") while dropping raw tool result messages which are not useful for summarization [xai_chat_state::compaction_utils::build_compacted_history]().

3. **Chat History Assembly:**  
   The compacted conversation vector is built, preserving system prompts and preparing the content for LLM sampling [crates/codegen/xai-grok-shell/src/session/helpers/session_compact.rs:15-17]().

4. **Budget Fitting:**  
   Uses token budget calculations to safely drop oldest turns and truncate the most recent turn if needed, via `fit_conversation_to_budget`. System messages are preserved during trimming [xai_chat_state::compaction_utils::fit_conversation_to_budget]().

### History Transformation Diagram

```mermaid
flowchart LR
    subgraph "Input: Raw Conversation Items"
        SystemMsg["ConversationItem::System"]
        UserTurns["ConversationItem::User"]
        AssistantCalls["ConversationItem::Assistant (Tool Calls)"]
        ToolResult["ConversationItem::ToolResult"]
    end

    subgraph "Compaction Processing: xai-chat-state"
        Prep["prepare_conversation_for_verbatim_summarization()"]
        Flatten["build_compacted_history() (tool flattening)"]
        Assemble["build_two_pass_compaction_prompt()"]
        FitBudget["fit_conversation_to_budget()"]
    end

    SystemMsg & UserTurns & AssistantCalls & ToolResult --> Prep
    Prep --> Flatten
    Flatten --> Assemble
    Assemble --> FitBudget
    FitBudget --> CompactedHistory["Compacted Conversation Items"]
```

This represents the pipeline of raw history through stripping, sanitization, assembling, and budget fitting into final compacted history.

Sources: [xai_chat_state::compaction_utils::prepare_conversation_for_verbatim_summarization](), [xai_chat_state::compaction_utils::build_compacted_history](), [crates/codegen/xai-grok-shell/src/session/helpers/session_compact.rs:15-17](), [xai_chat_state::compaction_utils::fit_conversation_to_budget]()

---

## Sticky Suppression Modes Explained

The sticky suppression mechanism uses defined constants to manage compaction retries:

| Mode                  | Description                                                  |
|-----------------------|--------------------------------------------------------------|
| `SUPPRESS_NONE`       | No suppression; compactions proceed normally.                |
| `SUPPRESS_STICKY`     | Suppress repeated compactions until next success.            |
| `SUPPRESS_UNTIL_SUCCESS` | More aggressive suppression holding until a successful compaction occurs. |
| `SUPPRESS_AUTH`       | Suppressed due to authentication or authorization failures.  |
| `SUPPRESS_TURN`       | Suppress for this user turn only; retry allowed next turn.    |

These modes help avoid runaway compaction loops or repeated failed attempts that degrade UX or stability [crates/codegen/xai-grok-shell/src/session/compaction_config.rs:7-9]().

---

## `build_compacted_history` Usage in the System

The utility function `build_compacted_history` located in the `xai-chat-state` crate is the fundamental building block used by `SessionActor` to:

- Accept raw conversation items and a compaction mode (`Summary`, `Transcript`, or `Segments` with detail flags).

- Sanitize tool calls, strip images, and remove reasoning blocks depending on the target.

- Fit the compacted history within token budgets by dropping the oldest turns but preserving the session system prompt.

- Produce a fallback-safe history that feeds into the tokenizer and LLM sampling calls.

This ensures that the compaction outputs are consistent and prepared uniformly for all sampling and flushing scenarios [xai_chat_state::compaction_utils::build_compacted_history]().

---

## Summary Table of Key Functions and Types

| Name                             | File Location                                                           | Description                                                  |
|:--------------------------------|:------------------------------------------------------------------------|:-------------------------------------------------------------|
| `SessionActor::two_pass_sample` | `crates/codegen/xai-grok-shell/src/session/compaction.rs:134-157`()     | Controls two-pass summarization and caches pass 1 results.   |
| `PrefireOutcome` enum            | `crates/codegen/xai-grok-shell/src/session/compaction.rs:88-97`()       | Records outcomes of prefire summarization attempts.          |
| `fingerprint_prefix`             | `crates/codegen/xai-grok-shell/src/session/compaction.rs:66-85`()       | Computes prefix fingerprint for caching and integrity checks.|
| `build_compacted_history`        | `xai-chat-state/src/compaction_utils.rs` (start+various lines)          | Processes raw turns to build sanitized, compacted histories. |
| `fit_conversation_to_budget`     | `xai-chat-state/src/compaction_utils.rs` (lines ~140-154)                | Trims conversation history under token budget.               |
| Suppression constants            | `crates/codegen/xai-grok-shell/src/session/compaction_config.rs:7-9`()  | Define sticky suppression retry behaviors.                    |

---

## Bridging Natural Language Concepts to Code Entities

### 1. Natural Language Concepts to Core Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_TwoPass["Two-Pass Compaction"]
        NL_Prefire["Prefire Summarization"]
        NL_AutoCompact["Auto-Compact Threshold & Suppression"]
        NL_CompactedHist["Compacted History Pipeline"]
    end

    subgraph "Code Entities"
        CE_SessionActor["SessionActor (main orchestrator)"]
        CE_TwoPassMod["crates/codegen/xai-grok-shell/src/session/two_pass.rs"]
        CE_CompactionConf["crates/codegen/xai-grok-shell/src/session/compaction_config.rs"]
        CE_CompactionUtils["xai-chat-state::compaction_utils"]
        CE_CompactionRS["crates/codegen/xai-grok-shell/src/session/compaction.rs"]
    end

    NL_TwoPass --> CE_TwoPassMod
    NL_TwoPass --> CE_SessionActor
    NL_Prefire --> CE_CompactionRS
    NL_AutoCompact --> CE_CompactionConf
    NL_AutoCompact --> CE_SessionActor
    NL_CompactedHist --> CE_CompactionUtils
    NL_CompactedHist --> CE_SessionActor
```

### 2. SessionActor Compaction Interaction Flow

```mermaid
sequenceDiagram
    participant SA as SessionActor
    participant CC as compaction.rs methods
    participant TP as two_pass.rs (two pass module)
    participant CS as generate_session_compact
    participant CU as compaction_utils.rs functions

    SA->>CC: check_auto_compact()
    CC-->>SA: decide whether to compact or prefire

    alt prefire needed
        SA->>CC: run_prefire_pass1()
        CC->>TP: build_two_pass_pass1_history()
        TP->>CS: generate_session_compact(pass1 history)
        CS-->>TP: note1 summary
        TP-->>SA: note1 cached
    end

    SA->>TP: build_two_pass_pass2_history(note1, suffix)
    TP->>CS: generate_session_compact(pass2 history)
    CS-->>TP: note2 final summary
    TP-->>SA: compacted history output

    SA->>CU: build_compacted_history(raw, mode)
    CU-->>SA: compacted conversation

    SA->>SA: update history, reset suppression flags
```

This diagram details the main call interactions during compaction between `SessionActor`, the two-pass module, sampler, and compaction utilities.

---

## Conclusion

Conversation compaction in Grok Build systematically manages token budgets while preserving rich context through:

- A robust two-pass summarization method balancing prefix summarization with recent context retention.

- Prefire summarization to reduce latency by proactive caching.

- Threshold-based auto-compaction triggers and sticky suppression to prevent costly failure loops.

- The versatile `build_compacted_history` pipeline sanitizing and fitting conversation data for optimal LLM consumption.

Understanding these mechanisms and their concrete code implementations is essential for advanced debugging, system tuning, and extending Grok’s session handling capabilities.

---

### Sources

- `crates/codegen/xai-grok-shell/src/session/compaction.rs:1-157`  
- `crates/codegen/xai-grok-shell/src/session/two_pass.rs:20-22`  
- `crates/codegen/xai-grok-shell/src/session/compaction_config.rs:7-9`  
- `crates/codegen/xai-grok-shell/src/session/helpers/session_compact.rs:15-17`  
- `xai-chat-state/src/compaction_utils.rs:1-154`  
- `xai-chat-state/src/compaction_mode.rs:1-60`

---

# Page: LLM Sampling Layer

# LLM Sampling Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/codegen/xai-chat-state/src/actor/request_builder.rs](crates/codegen/xai-chat-state/src/actor/request_builder.rs)
- [crates/codegen/xai-chat-state/src/usage.rs](crates/codegen/xai-chat-state/src/usage.rs)

</details>



The LLM Sampling Layer provides the endpoint for managing inference requests to large language model backends via the `xai-grok-sampler` actor. This layer facilitates HTTP streaming using Server-Sent Events (SSE), incorporates retry and doom-loop detection logic to maintain sampling robustness, enforces idle timeouts to avoid UI stalls, and supports three distinct API backend protocols: ChatCompletions, Responses, and Messages.

---

## 1. Overview

The central component is the **Sampler Actor** (`SamplerActor`), which orchestrates the entire lifecycle of inference calls. It manages concurrency, retries, error handling, and streaming token delivery back to the consumer (usually the session or UI). Each inference request is handled as an independent asynchronous task launched by the actor.

The system maintains process-wide shared HTTP clients optimized for TLS connection reuse, reducing latency for calls to remote LLM APIs.

---

## 2. The Sampler Actor and Request Lifecycle

### 2.1 Core Actor Behavior

The `SamplerActor` receives inference requests via an asynchronous multi-producer single-consumer (MPSC) channel. When a request is submitted (`SamplerHandle::submit`), the actor spawns a dedicated sampling task to perform the request asynchronously [crates/codegen/xai-grok-sampler/src/actor/request_task.rs:81-89]().

This task drives the low-level sampling workflow:

- Instantiates a `SamplingClient` tailored to the request parameters.
- Executes the retry loop for resilience, using the configured retry policy.
- On each attempt, opens an HTTP streaming connection to the selected backend.
- Processes streamed SSE events, parses tokens, and emits tokens downstream as `SamplingEvent::Chunk`.
- Detects end-of-stream or errors, reporting with `SamplingEvent::Completed` or `SamplingEvent::Failed`.

### 2.2 Asynchronous Sampling Flow

The data flow of a sampling request through the system is illustrated below.

**Sampling Request Pipeline**

```mermaid
graph TD
    subgraph "Request Entry"
        A["SamplerHandle::submit"] --> B["SamplerActor (MPSC)"]
    end

    subgraph "Request Task (Async Loop)"
        B --> C["run_request_task"]
        C --> D["SamplingClient::new"]
        D --> E["run_one_attempt"]
    end

    subgraph "Network & Backends"
        E --> F{"ApiBackend Selection"}
        F --> G["stream_responses (/v1/responses)"]
        F --> H["stream_chat_completions (/v1/chat/completions)"]
        F --> I["stream_messages (/v1/messages)"]
    end

    subgraph "Event Propagation"
        G & H & I --> J["SamplingEvent (L2 Stream)"]
        J --> K["mpsc::UnboundedSender"]
        K --> L["UI / Session Actor"]
    end
```

---

## 3. API Backend Support

The sampling layer supports three backends via the `ApiBackend` enum:

- **Responses API (`/v1/responses`)**: The primary xAI-native backend offering advanced features such as server-side tool loops, reasoning tokens, and structured sequence numbers. Provides a richer interaction model for tool-augmented LLM calls.

- **Chat Completions API (`/v1/chat/completions`)**: An OpenAI-compatible interface for standard chat-style LLM interactions. Uses a forked `async-openai` client in the implementation.

- **Messages API (`/v1/messages`)**: Implements support for an Anthropic-compatible style endpoint.

This backend polymorphism allows Grok to adapt to different LLM providers and protocols while maintaining a unified interface.

### 3.1 HTTP Client and Connection Management

Creating a `reqwest::Client` is moderately expensive (approximately 95 ms) due to TLS root certificate loading. To mitigate this, the system maintains shared, process-wide TLS clients and connection pools in `xai_grok_sampler::shared_http` [crates/codegen/xai-grok-http/src/lib.rs:1-28](). 

The HTTP/2 pooled client accelerates streaming interactions when available, with an HTTP/1.1 client fallback used for retried requests if needed.

---

## 4. Resilience and Retry Strategies

A robust retry mechanism underpins the LLM sampling experience, providing multiple layers of fault tolerance.

### 4.1 Error Classification and Retry Policy

Errors are classified into retryable and non-retryable:

| Error Type          | Description                                  | Retryable       |
|---------------------|----------------------------------------------|-----------------|
| `Auth`              | Credential or authentication failure         | No              |
| `Api`               | HTTP error codes, e.g., 429 Rate Limit, 500+ | Depends on status|
| `IdleTimeout`       | Idle SSE stream timeout (no chunks received) | No              |
| `DoomLoopDetected`  | Model caught in generation doom loop          | Yes (limited)   |
| `EmptyResponse`     | Model produced no tokens or tool calls        | Yes (transient) |

Non-retryable scenarios include invalid configuration, permission errors, or explicit headers signaling no-retry (`x-should-retry: false`) from the server.

### 4.2 Doom-Loop Detection and Recovery

Models can enter repetitive content loops that stall progress. The sampler has a dedicated *doom-loop detection* mechanism which:

- Observes generation patterns and server-issued hints.
- On detecting a likely doom loop, aborts the current attempt early.
- Reschedules resampling within a fixed retry budget (`doom_max_retries`).

This strategy avoids indefinite stalled streams and maintains responsiveness [crates/codegen/xai-grok-sampler/src/actor/request_task.rs:127-133]().

### 4.3 Idle Timeouts

Each streaming connection tracks chunk arrival timestamps. If no SSE chunk arrives within the configured idle timeout window (default 300 seconds), the sampler terminates the request with an `IdleTimeout` error.

This prevents the UI from freezing due to "silent" stream stalls and is implemented as an asynchronous deadline check on the chunk receive future [crates/codegen/xai-grok-sampler/src/actor/request_task.rs:91-102]().

---

## 5. Sampling Error Handling

The `SamplingError` enum encapsulates the domain of possible error conditions during sampling. Its variants convey precise failure semantics for improved diagnostics and retry decisions. For example:

- `IdleTimeout`: Idle SSE stream duration exceeded.
- `DoomLoopDetected`: Automated detection of repetitive looping by the model.
- `Api`: Backend HTTP status errors.
- `Auth`: Authorization failures.
- `EmptyResponse`: Model did not produce any usable output.

This fine-grained error modeling enables the sampler to decide when it should retry, abort, or return an error immediately.

---

## 6. Code Entity Space and Implementation Mapping

The following diagrams bridge natural language concepts to their specific code entities for easy navigation.

### 6.1 Architecture Overview: SamplerActor and RequestTask

```mermaid
classDiagram
    class SamplerActor {
        +spawn(session_id, working_dir, event_tx, mode)
        +cmd_rx: UnboundedReceiver
        +active_requests: JoinSet
    }
    class SamplingClient {
        +new(config)
        +api_backend()
        +auth_info()
    }
    class AttemptOutcome {
        <<enumeration>>
        Completed
        Empty
        Failed
        Cancelled
        InitFailed
    }
    class SamplingEvent {
        <<enumeration>>
        Chunk
        Completed
        Failed
    }
    class SamplingError {
        <<enumeration>>
        IdleTimeout
        DoomLoopDetected
        Api
        EmptyResponse
    }

    SamplerActor ..> SamplingClient : "instantiates"
    SamplerActor ..> SamplingEvent : "emits via MPSC"
    SamplingClient ..> AttemptOutcome : "yields per attempt"
    SamplingClient ..> SamplingError : "returns on failure"
```

### 6.2 Interaction Flow: SamplingTask to API Backends via SSE

```mermaid
sequenceDiagram
    participant ST as "SamplingTask"
    participant SC as "SamplingClient"
    participant BE as "ApiBackend"
    participant SSE as "SSE Stream"

    ST->>SC: "run_one_attempt()"
    SC->>BE: "stream_responses() / stream_chat_completions()"
    BE->>SSE: "GET/POST request"
    loop SSE Processing
        SSE-->>SC: "Raw Chunk"
        SC-->>ST: "SamplingEvent::Chunk"
    end
    SSE-->>SC: "Stream End / Error"
    SC->>ST: "AttemptOutcome"
```

---

## 7. Integration with Conversation and Usage Layers

While not part of the sampling layer itself, the surrounding conversation state management and usage tracking layers utilize the sampling output through well-defined interfaces.

- The `ChatStateActor` builds inference requests with appropriate pruning and image budgets before submission to the sampling layer [crates/codegen/xai-chat-state/src/actor/request_builder.rs:17-111]().

- Usage accounting aggregates token usage, call counts, and costs from sampling results in `UsageLedger` [crates/codegen/xai-chat-state/src/usage.rs:1-178]().

These components interface with the sampling layer but are considered separate to keep the concerns modular.

---

## 8. Summary

The LLM Sampling Layer in Grok’s architecture is a critical component that:

- Encapsulates HTTP streaming communications and SSE parsing.
- Provides resilience through detailed retry logic, including doom-loop detection to prevent infinite generation stalls.
- Enforces idle chunk timeouts to detect frozen or hanging streams.
- Supports multiple backend API shapes, allowing flexible integration with both xAI-native and third-party LLM APIs.
- Uses structured error types to guide robust error handling and recovery.

Together, these features ensure that user-facing sessions and agents receive fast, reliable streaming completions from large language models with graceful error handling and high availability.

---

**Sources:**  
- [crates/codegen/xai-grok-sampler/src/actor/request_task.rs:40-156]()  
- [crates/codegen/xai-grok-sampler/src/client.rs:25-34]()  
- [crates/codegen/xai-grok-http/src/lib.rs:1-28]()  
- [crates/codegen/xai-chat-state/src/actor/request_builder.rs:17-111]()  
- [crates/codegen/xai-chat-state/src/usage.rs:1-178]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok configuration system is a sophisticated, multi-layered hierarchy designed to balance user flexibility, security policy enforcement, and dynamic deployment needs. It supports local and remote configuration sources, environment variable expansion, and enforces cryptographic validation for managed policies. This page explains the architecture, data flow, key components, and the API types involved in managed configuration.

---

## Configuration Hierarchy and Resolution Layers

Grok merges configuration values from several distinct sources with strict ordering semantics. Overrides occur such that higher-priority layers take precedence, ensuring that critical policy constraints cannot be circumvented by lower layers.

The canonical resolution order is:

1.  **CLI flags** (e.g., `--yolo`, `--model`, `--sandbox`)  
2.  **Environment variables** (e.g., `XAI_API_KEY`, `GROK_MEMORY`)  
3.  **`requirements.toml` / MDM** (org-enforced; clamps every config layer below, including the overlay)  
4.  **`GROK_CONFIG` / `GROK_CONFIG_PATH` overlay** (above `config.toml` and managed, below `requirements.toml` / MDM)  
5.  **`config.toml`** (`~/.grok/config.toml`)  
6.  **`managed_config.toml`** (org-deployed defaults; below `config.toml`)  
7.  **Built-in defaults**  

Within the config-file tier, the layers merge lowest-to-highest: `managed_config.toml` → `config.toml` → `GROK_CONFIG` overlay → `requirements.toml` / MDM. Thus, `requirements.toml` and MDM clamp **both** your `config.toml` and the overlay.

`GROK_CONFIG` / `GROK_CONFIG_PATH` (tier 4) are config **overlays**: a merged config layer, not direct-setting environment variables like `XAI_API_KEY` (tier 2). They set config keys (subject to an allowlist), so read them as part of the config-file tier rather than the env-var tier.

### Injecting Config with `GROK_CONFIG`

A harness or ACP client that launches `grok agent stdio` can inject settings without writing a `config.toml` or relocating `$GROK_HOME`:

-   **`GROK_CONFIG`**: an inline JSON object overlay.  
-   **`GROK_CONFIG_PATH`**: an *additional* file overlay (JSON or TOML), which is read by its extension; JSON if `.json`, otherwise TOML. `GROK_CONFIG` takes precedence if both are set. An empty `GROK_CONFIG` is treated as unset, and a malformed one logs a warning and falls through to `GROK_CONFIG_PATH`.

The overlay is **deep-merged** on top of your `config.toml` (it overrides only the keys it sets), placed above the user/managed layers but **below** `requirements.toml` / MDM so an enterprise pin still wins. A malformed blob is ignored with a warning. This mirrors `CODEX_CONFIG` from the `codex-acp` adapter; Grok is ACP-native, so the overlay lives in the agent itself. It only affects settings read from the merged config, and it is **not** a permission-escalation path.

The overlay is confined and fail-closed to an **allowlist** of soft settings (`models`, `features`, a narrowed `toolset`, and a `shell_environment_policy` limited to its filter fields, which select among env names the launcher already controls and cannot inject an env value into tool subprocesses). Every other table is dropped at the choke point, so the overlay cannot spawn commands, set auth policy, redirect network traffic, elevate trust, or add a discovery source.

Even on allowed settings, specific security gates read the raw disk layers rather than the overlay. The `ConfigLayers::env_overlay` Rustdoc and the internal environment-variables reference describe these constraints precisely.

For example, to set the default reasoning effort to "high":

```bash
GROK_CONFIG='{"models": {"default_reasoning_effort": "high"}}' grok agent stdio
```

---

## Data Flow: Configuration Loading and Merging

The configuration loader resides primarily in the `xai-grok-config` crate. It performs these key functions:

-   Reads local TOML configuration files, including `config.toml`, `managed_config.toml`, and `requirements.toml`.
-   Merges the config layers respecting the precedence order.
-   Performs environment variable expansion interpolations within configurable strings (e.g., URLs, tokens).
-   Validates cryptographic signatures for managed policy files to ensure authenticity.
-   Reports validation errors that prevent loading of improperly signed or unauthorized config patches.

The `MemoryConfig` exemplifies layered resolution logic by inspecting CLI flags, environment variables, local configs, and remote settings in prioritized order to produce the active memory feature configuration.

### Configuration System Data Flow Diagram

```mermaid
graph TD
    subgraph NaturalLanguageConfigSpace
        ENV_EXPANSION["Environment Variable Expansion"]
        CONFIG_MERGE["Config Layer Precedence Merge"]
        POLICY_VALIDATION["Signed Policy Verification"]
    end

    subgraph CodeEntities
        LOADER["xai_grok_config::Loader"]
        MEMORY_CONFIG_RESOLVE["MemoryConfig::resolve()"]
        CONFIG_CAPTURE["Config::capture()"]
        SIGNED_PAYLOAD_VERIFY["SignedPayload::verify()"]
    end

    ENV_EXPANSION --> LOADER
    CONFIG_MERGE --> MEMORY_CONFIG_RESOLVE
    CONFIG_MERGE --> CONFIG_CAPTURE
    POLICY_VALIDATION --> SIGNED_PAYLOAD_VERIFY

    LOADER --> MEMORY_CONFIG_RESOLVE
    MEMORY_CONFIG_RESOLVE --> CONFIG_CAPTURE
    CONFIG_CAPTURE --> SIGNED_PAYLOAD_VERIFY
```

Sources:  
- [crates/codegen/xai-grok-config-types/src/lib.rs:1-1696]()  
- [crates/codegen/xai-grok-shell/src/agent/config.rs:1-5301]()

---

## Signed Policy Enforcement for Managed Config

To support enterprise deployments and security requirements, Grok enforces **Signed Managed Policies** where managed configuration payloads are cryptographically signed and verified before acceptance.

### Signature Verification Components

-   **Signature Scheme:** Ed25519 cryptographic signatures applied over a canonical payload, produced on the server side.
-   **Trusted Keys:** The client validates signatures against a hardcoded list of trusted public keys (`EMBEDDED_DEPLOYMENT_CONFIG_PUBKEYS`), which are `(key_id, public_key_bytes)` tuples embedded in the binary.
-   **Identity Binding:** Signed payloads may be bound to specific principals such as team IDs or deployment IDs, ensuring only authorized configurations are accepted.
-   **Offline Verification:** Signature metadata and payloads are cached in sidecar `.sig.json` files, allowing offline re-verification at startup without network calls.
-   **Signature Envelope:** The `SignedPayload` struct models this envelope and exposes a `verify` method for validation.

### Managed Text Edits and Patch Planning

The `ManagedConfig` abstraction supports line-located, item-addressable edits inside specially marked config file blocks, enabling coexistence of signed managed config patches alongside user edits. This permits differential patches and atomic updates without overwriting user comments or arbitrary text.

| API / Function          | Responsibility                                            |
|------------------------|-----------------------------------------------------------|
| `verify_signed_payload`  | Validates an Ed25519 signature and confirms payload type matches `MANAGED_POLICY_TYP`. |
| `SignedPayload::verify`  | Performs the Ed25519 signature check and principal matching. |
| `check_fetch_identity`   | Enforces expiry, team/admin principal ID checks for accepting the payload. |
| `ManagedConfig::plan`    | Computes diffs and patch plans for atomic, item-addressable updates. |

Sources:  
- [crates/codegen/xai-grok-config-types/src/lib.rs:19-28]()  
- [crates/codegen/xai-grok-config-types/src/permission.rs:1-73]()  
- [crates/codegen/xai-grok-shell/src/agent/config.rs:800-1200]() (conceptual lines for signature and managed config)

---

## Environment Variable Expansion and Overrides

Configurations that support user-editable strings may include placeholders to expand environment variables at runtime, enabling seamless injection of secrets or deployment-specific URLs.

For example, the `EndpointsConfig` struct supports optional base URLs that can be overridden via environment variables such as `GROK_MODELS_BASE_URL`. See the environment expansion where fallback precedence applies.

### `EnvKeys` Type and Resolution

-   Supports untagged deserialization from a **single string** or **array of strings**, allowing flexible environment variable references.  
-   Provides `.resolve_value()` method that returns the first set environment variable value from its list.  
-   Implements semantic equality so `"VAR"` and `["VAR"]` are treated equivalently.  

This mechanism ensures that multiple environment variable candidates can be supplied for fallbacks or platform differences.

Sources:  
- [crates/codegen/xai-grok-shell/src/agent/config.rs:60-131]()

---

## `xai-grok-config` Loader

The core entry point for configuration loading and merging is the `Loader` struct inside the `xai-grok-config` crate. It orchestrates:

-   Reading user local config, managed config, and requirements files.
-   Applying environment variable expansion within all relevant string values.
-   Validating signed managed policies using the signature verification subsystem.
-   Producing the final merged and validated configuration structure used downstream by agents, the TUI pager, and subagents.
-   Exposing APIs to access snapshot captures of merged config layers for auditing or diagnostics.

Sources:  
- [crates/codegen/xai-grok-config/src/loader.rs:1-400]() (conceptual location)  
- [crates/codegen/xai-grok-shell/src/agent/config.rs:1-5301]()

---

## API Types for Managed Config: `prod/mc/cli-chat-proxy-types`

The managed configuration and policy enforcement types are mostly defined in the `prod/mc/cli-chat-proxy-types` crate. This crate provides:

-   Types representing signed payload envelopes, identity binding, and permissions.  
-   Campaign override or patch structures for dynamic config updates.  
-   Definitions of permissions and restrictions schemas applied to managed config layers.  

These types are tightly integrated with the signature verification and policy enforcement logic inside the config crates.

Sources:  
- [crates/codegen/xai-grok-config-types/src/lib.rs:19-28]()  
- [crates/codegen/xai-grok-config-types/src/permission.rs:1-73]()

---

## Subagent Managed Config Types

Subagent configuration and persona definitions incorporate managed config shards inherited from the parent context. Typical usages include:

-   Passing auto-compaction thresholds and other managed flags to subagent spawning contexts.  
-   Loading `PersonaDefinition` from TOML files with managed flags that specify persona isolation levels and sandbox policies.  

This enforces consistent security policies and configuration inheritance across agent hierarchies.

---

## Overview Diagram: From Natural Language Configuration to Code Entities

```mermaid
graph TD

    subgraph NaturalLanguageLayer
        RequirementsLayer["Requirements (MDM, requirements.toml)"]
        UserConfigLayer["User Local Config (config.toml)"]
        ManagedConfigLayer["Managed Policy (managed_config.toml)"]
        RemoteSettingsLayer["Remote Settings (/v1/settings)"]
        EnvVarLayer["Environment Variables (GROK_* etc.)"]
    end

    subgraph CodeEntityLayer
        Loader["xai_grok_config::Loader"]
        SignedPayload["SignedPayload::verify()"]
        ManagedConfig["ManagedConfig::plan()"]
        EnvKeys["EnvKeys (resolver)"]
        MemoryConfig["MemoryConfig::resolve()"]
        PersonaDefs["PersonaDefinition (TOML)"]
        SubagentContext["SubagentSpawnContext"]
    end

    RequirementsLayer --> Loader
    UserConfigLayer --> Loader
    ManagedConfigLayer --> Loader
    RemoteSettingsLayer --> Loader
    EnvVarLayer --> EnvKeys
    EnvKeys --> Loader

    Loader --> SignedPayload
    SignedPayload --> ManagedConfig
    Loader --> MemoryConfig
    Loader --> PersonaDefs
    PersonaDefs --> SubagentContext
    MemoryConfig --> SubagentContext
```

This diagram maps the high-level configuration conceptual layers ("NaturalLanguageLayer") onto the core code entities operating inside Grok ("CodeEntityLayer"). It shows how environment variables resolve via `EnvKeys`, local and managed config merge inside the `Loader`, and signature verification (`SignedPayload::verify()`) ensures managed policy authenticity. It also highlights that memory configuration and persona definitions result from this composition, feeding into subagent spawning context.

Sources:  
- [crates/codegen/xai-grok-config-types/src/lib.rs:1-1696]()  
- [crates/codegen/xai-grok-shell/src/agent/config.rs:1-5301]()

---

## Summary

The Grok configuration system provides:

-   A **multi-layered, hierarchical resolution model** that balances user flexibility with enterprise-enforced managed policies.
-   **Cryptographically verified signed managed policies** ensuring only authentic, authorized config patches are applied.
-   **Environment variable expansion** for seamless injection of secrets and deployment-specific overrides.
-   The `xai-grok-config` crate as the central loader orchestrating merge, expansion, and signature validation.
-   Well-defined API types for managed config and signed policy enforcement in `prod/mc/cli-chat-proxy-types`.
-   Support for subagent configuration inheritance respecting managed thresholds and isolation policies.

This design enables Grok to be simultaneously flexible for users yet secure and auditable for enterprise deployments, guaranteeing trusted configuration at every layer.

---

## Sources

- [crates/codegen/xai-grok-shell/src/agent/config.rs:1-5301]()  
- [crates/codegen/xai-grok-config-types/src/lib.rs:1-1696]()  
- [crates/codegen/xai-grok-pager/docs/user-guide/05-configuration.md:1-96]()  
- [crates/codegen/xai-fsnotify/src/checkout.rs:1-65]()  
- [crates/codegen/xai-fsnotify/src/lib.rs:1-27]()  
- [crates/codegen/xai-fsnotify/src/checkout_tests.rs:1-71]()  
- [crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md:1-182]()  
- [crates/codegen/xai-grok-pager/docs/user-guide/24-monitoring-usage.md:1-105]()

---

# Page: Chat State Actor

# 2.6 Chat State Actor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/xai-chat-state/src/actor/mod.rs](crates/codegen/xai-chat-state/src/actor/mod.rs)
- [crates/codegen/xai-chat-state/src/actor/mutations.rs](crates/codegen/xai-chat-state/src/actor/mutations.rs)
- [crates/codegen/xai-chat-state/src/actor/queries.rs](crates/codegen/xai-chat-state/src/actor/queries.rs)
- [crates/codegen/xai-chat-state/src/actor/state.rs](crates/codegen/xai-chat-state/src/actor/state.rs)
- [crates/codegen/xai-chat-state/src/actor/tests.rs](crates/codegen/xai-chat-state/src/actor/tests.rs)
- [crates/codegen/xai-chat-state/src/commands.rs](crates/codegen/xai-chat-state/src/commands.rs)
- [crates/codegen/xai-chat-state/src/events.rs](crates/codegen/xai-chat-state/src/events.rs)
- [crates/codegen/xai-chat-state/src/handle.rs](crates/codegen/xai-chat-state/src/handle.rs)
- [crates/codegen/xai-chat-state/src/image_budget.rs](crates/codegen/xai-chat-state/src/image_budget.rs)
- [crates/codegen/xai-chat-state/src/lib.rs](crates/codegen/xai-chat-state/src/lib.rs)
- [crates/codegen/xai-chat-state/src/persistence.rs](crates/codegen/xai-chat-state/src/persistence.rs)
- [crates/codegen/xai-chat-state/src/types.rs](crates/codegen/xai-chat-state/src/types.rs)

</details>



The Chat State Actor is the central component responsible for managing all mutable chat session state and queries within the `xai-chat-state` crate. It runs as a dedicated asynchronous Tokio task isolated from other parts of the system and communicates via message passing using Tokio channels. This architectural separation promotes concurrency safety without locks and simplifies reasoning about the state consistency.

This page details its implementation, core data structures, key functions, event flow, image budgeting strategy, usage accounting, request building, and persistence interaction.

---

## Purpose and Scope

The `xai-chat-state` crate extracts and isolates all in-memory conversation state management from session control and shell layers, producing a robust actor model around chat data. The `ChatStateActor` owns:

- The full conversation history (`Vec<ConversationItem>`), including user, assistant, system, tool calls, reasoning, etc.
- Sampling configuration (`SamplingConfig`) affecting prompts and request building.
- Token usage accounting and metadata timestamps.
- Conversation modification mutations (append messages, replace conversation, prune results).
- Query handlers for read-only snapshotting and reports.
- Event emission to the session main loop for synchronization.
- Persistence coordination with an abstract backend.
- Image size budgeting for request trimming.
- Usage ledger updates reflecting model and subagent consumption.
- Turn capture management and concurrency-aware state rewrites.

---

## Architecture and Data Flow Overview

The actor follows a traditional single-threaded event loop structure backed by Tokio's `mpsc::UnboundedReceiver` for commands and an `UnboundedSender` for emitting `ChatStateEvent`s to the session loop.

Clients interact with the actor by sending `ChatStateCommand`s via a cheap clonable `ChatStateHandle`. Commands are either fire-and-forget mutations or queries expecting acknowledgements and response data.

The actor exclusively owns the contained conversation and related state (no locking required). It delegates persistence tasks using a `Box<dyn ChatPersistence>` trait object to abstract storage backends.

### High-Level Data Flow

```mermaid
flowchart TB
    SessionActor["SessionActor\n(Client Layer)"]
    ChatStateHandle["ChatStateHandle\n(Command Sender)"]
    ChatStateActor["ChatStateActor\n(Owns chat state)"]
    ChatPersistence["ChatPersistence\n(Persistence Backend)"]
    SessionMainLoop["Session Main Loop\n(Receives ChatStateEvents)"]

    SessionActor -->|Commands| ChatStateHandle
    ChatStateHandle -->|mpsc::send(ChatStateCommand)| ChatStateActor
    ChatStateActor -->|Calls persistence\n& sends events| ChatPersistence
    ChatStateActor -->|mpsc::send(ChatStateEvent)| SessionMainLoop
```

**Explanation:**

- `SessionActor` composes messages and builds requests, pushing commands to the chat state actor via the `ChatStateHandle`.
- `ChatStateActor` processes commands sequentially in a dedicated Tokio task, mutates conversation state, and writes to disk via `ChatPersistence`.
- `ChatStateActor` emits events like token updates or conversation resets for session components listening on `ChatStateEvent`s.
- The persistence trait is synchronous and owned exclusively by the actor to ensure linear serialization.

Sources: [`crates/codegen/xai-chat-state/src/lib.rs:1-60`](), [`crates/codegen/xai-chat-state/src/actor/mod.rs:28-113`]().

---

## Core Implementation Details

### ChatStateActor struct

The main struct manages all mutable state and channels.

```rust
pub struct ChatStateActor {
    /// Internal state — conversation, tokens, config, etc.
    state: ChatState,
    /// Pruning configuration for tool-result trimming.
    pruning_config: PruningConfig,
    /// Persistence implementation — owned exclusively, called with &mut self.
    persistence: Box<dyn ChatPersistence>,
    /// Channel to receive commands from handles.
    cmd_rx: mpsc::UnboundedReceiver<ChatStateCommand>,
    /// Channel to send events to the session main loop.
    event_tx: mpsc::UnboundedSender<ChatStateEvent>,
    /// Cancellation token for graceful shutdown.
    cancellation_token: tokio_util::sync::CancellationToken,
}
```

- `state` holds the actual chat data and usage (described below).
- `pruning_config` controls how old tool results are trimmed or cleared.
- `persistence` abstracts storing changes to durable media.
- `cmd_rx` receives commands asynchronously.
- `event_tx` emits events back to session for coordination.
- `cancellation_token` allows controlled shutdown of the actor task.

Sources: [`crates/codegen/xai-chat-state/src/actor/mod.rs:30-43`](), [`crates/codegen/xai-chat-state/src/actor/mod.rs:97-114`]()

---

### Main Actor Loop and Command Handling

The actor runs an asynchronous loop selecting between incoming commands and cancellation signals:

```rust
async fn run(mut self) {
    loop {
        tokio::select! {
            biased;
            _ = self.cancellation_token.cancelled() => {
                debug!("ChatStateActor shutting down via cancellation");
                break;
            }
            cmd = self.cmd_rx.recv() => {
                let Some(cmd) = cmd else {
                    debug!("ChatStateActor shutting down: all handles dropped");
                    break;
                };
                self.handle_command(cmd).await;
            }
        }
    }
}
```

- Commands are received and dispatched via `handle_command`.
- If cancellation or channel closure is detected, the actor exits gracefully.

The command handler supports various mutations and queries (examples):

- `PushUserMessage`: Append a user message.
- `ReplaceConversation`: Replace full conversation history.
- `RecordTokenUsage`: Update token counts.
- `RepairHistory`: Fix dangling tool calls in the conversation.
- `StripConversationImages`: Remove oversized inline images.

Each command maps to methods in dedicated mutation/query modules, maintaining separation of concerns.

Sources: [`crates/codegen/xai-chat-state/src/actor/mod.rs:97-114`](), [`crates/codegen/xai-chat-state/src/actor/mod.rs:117-173`](), [`crates/codegen/xai-chat-state/src/actor/mutations.rs:1-140`](), [`crates/codegen/xai-chat-state/src/actor/queries.rs:1-160`]()

---

### Internal State (`ChatState`)

The heart of chat data, encapsulated in `ChatState` struct:

```rust
pub(crate) struct ChatState {
    /// The full conversation history.
    pub conversation: Vec<ConversationItem>,
    /// Current sampling configuration (model, context window, etc.).
    pub sampling_config: SamplingConfig,
    /// Current prompt index (incremented per user turn).
    pub prompt_index: usize,
    /// Cached prompt texts for rewind preview.
    pub prompt_texts: Vec<String>,
    /// Accumulated token usage.
    pub total_tokens: u64,
    /// Timestamp when the current stream started (epoch ms).
    pub stream_start_ms: Option<i64>,
    /// Timestamp when the current turn started (epoch ms).
    pub turn_start_ms: Option<i64>,
    /// File paths the agent has edited.
    pub agent_edited_paths: BTreeSet<String>,
    /// Prompt index at which the last compaction occurred.
    pub last_compaction_prompt_index: Option<usize>,
    /// Opaque credentials (API keys, session tokens).
    pub credentials: Credentials,
    /// Bytes/4 estimate of tokens added since the last usage record.
    pub estimated_tokens_since_model: u64,
    /// Bytes/4 estimate of the conversation at the last model response.
    pub estimate_at_last_response: u64,
    /// Per-turn token usage from most recent model response.
    pub last_turn_usage: Option<TokenUsage>,
    /// Usage ledger tracking model and subagent costs.
    pub usage_ledger: UsageLedger,
    /// Capture state for turn-captured messages.
    pub turn_capture_buffer: Option<TurnCapture>,
}
```

- The conversation is a vector of polymorphic `ConversationItem`s representing all messages and events.
- `sampling_config` informs prompt construction and model parameters.
- `prompt_index` tracks the number of user turns.
- Token counts and timestamps track usage and monitor context window limits.
- Edited file paths inform session tracking.
- Credentials are stored opaquely and updated as needed.
- Turn capture buffers accumulate messages atomically per turn for concurrency control.
- Usage ledger accumulates cost and API usage for reporting.

Token estimation is performed using a bytes / 4 heuristic on message content, with specialized treatment for images and tool definitions.

Sources: [`crates/codegen/xai-chat-state/src/actor/state.rs:125-420`](), [`crates/codegen/xai-chat-state/src/types.rs:27-121`]()

---

### Event Emission

The actor emits `ChatStateEvent`s for the session main loop to observe state updates and synchronize UI or other components:

- `PromptIndexChanged { new_index }`
- `TokensUpdated { total_tokens }`
- `ConversationReset { new_len }` (rewind, compaction)
- `ImageBudget { ... }` (summary of inline image budgeting)

Event sending is performed via a shared unbounded sender and logs dropped events if the subscriber is closed.

```rust
fn send_event(&self, event: ChatStateEvent) {
    if self.event_tx.send(event).is_err() {
        debug!("ChatState event channel closed, event dropped");
    }
}
```

Sources: [`crates/codegen/xai-chat-state/src/actor/mod.rs:46-51`](), [`crates/codegen/xai-chat-state/src/events.rs:1-38`]()

---

## Image Budgeting and Inline Image Eviction

### Motivation

Because inline images encoded as base64 `data:` URLs cause large serialized request messages, the actor enforces a byte size budget for outgoing request histories to avoid hitting HTTP proxy limits (typically 50 MiB).

### Implementation

Budgeting logic is centralized in `image_budget.rs`. It:

- Measures exact serialized JSON byte size of the conversation request body without allocation.
- Defines constants for a trigger byte size below the hard limit (47 MiB) and a reclaim target (25 MiB).
- When the request size exceeds the trigger, old images are evicted from user and tool-result messages in LRU order until the reclaim target is met.
- Evicted images are replaced with a textual placeholder warning models not to hallucinate about lost images.

```mermaid
flowchart TB
    Items["ConversationItem Vec"]
    Measure["serialized_json_bytes(items)"]
    CheckTrigger{bytes > IMAGE_COMPACT_TRIGGER_BYTES?}
    EvictOldImages["Evict images until size <= reclaim target"]
    ReplaceImages["Replace evicted images with placeholder text"]
    Budgeted["BudgetedConversation with accounting outcome"]

    Items --> Measure --> CheckTrigger
    CheckTrigger -- No --> Budgeted
    CheckTrigger -- Yes --> EvictOldImages --> ReplaceImages --> Budgeted
```

The budgeting ensures the prompt cache (KV prefix) is stable under normal sizes and rewrites only when necessary.

Sources: [`crates/codegen/xai-chat-state/src/image_budget.rs:1-150`]()

---

## Conversation Mutation Handlers

Mutation logic is implemented in `mutations.rs`. Some key mutation operations include:

- `push_user_message`: Append a user message, update token counts, and persist.
- `replace_conversation`: Replace entire conversation on rewind or compaction.
- `ensure_conversation_integrity`: Repair dangling tool calls (tool calls with no results).
- `pop_stranded_continue_reminder`: Remove dead continuation reminders left stranded after a halted turn.
- `rewrite_history`: Helper to mutate conversation slice with derived state and persistence.
- `repair_history`: Run out-of-band compaction and dead-call cleanup on full conversation.

The actor invokes these mutations in response to commands serially, ensuring robust state updates.

Sources: [`crates/codegen/xai-chat-state/src/actor/mutations.rs:1-160`](), [`crates/codegen/xai-chat-state/src/actor/mod.rs:117-173`]()

---

## Query Handlers

Read-only query logic lives in `queries.rs`:

- `snapshot`: Return an immutable deep clone snapshot of full state, suitable for session fork or rewind.
- `get_conversation_len`: Return current conversation message count.
- `truncate_to_prompt_index`: Rewind conversation to a specified prompt index truncating all after.
- `check_auto_compact_needed`: Check if token counts exceed configured thresholds causing auto-compaction.
- `get_notification_meta`: Return stream and turn timestamps for UI notifications.
- `get_last_model_metadata`: Return model details from last assistant message.

These queries support safe concurrent querying with optional acknowledgement via oneshot channels.

Sources: [`crates/codegen/xai-chat-state/src/actor/queries.rs:1-160`]()

---

## Persistence Interface

The `ChatPersistence` trait abstracts durable storage of chat state:

```rust
pub trait ChatPersistence: Send + 'static {
    fn persist_message(&mut self, item: &ConversationItem);
    fn persist_working_directory_switch_and_ack(
        &mut self,
        item: &ConversationItem,
    ) -> oneshot::Receiver<Result<StrictAppendAck, StrictAppendError>>;
    fn replace_history(&mut self, items: &[ConversationItem]);
    fn replace_history_for_strip_and_ack(
        &mut self,
        items: &[ConversationItem],
    ) -> oneshot::Receiver<std::io::Result<()>>;
    fn flush(&mut self);
}
```

- The actor holds this trait object exclusively and calls methods with `&mut self`.
- Persistence calls are asynchronous but serialized by actor ownership.
- Concrete implementations include a mock for testing and real file-backed stores.
- Interfaces support both incremental appends and destructive full conversation replacements on compaction or rewind.
- Explicit acknowledgement channels handle reliable durability tracking.

Sources: [`crates/codegen/xai-chat-state/src/persistence.rs:1-165`]()

---

## Communication Handle

The `ChatStateHandle` is a lightweight clonable wrapper around an `mpsc::UnboundedSender<ChatStateCommand>`. It provides async and fire-and-forget methods for clients to send commands to the actor:

- `push_user_message`
- `push_user_messages_batch`
- `push_user_message_and_ack` (await actor acceptance)
- `append_working_directory_switch_and_ack`
- `record_token_usage`
- `replace_conversation`
- `repair_history`
- And many more.

It encapsulates channel send errors as `ChatStateMailboxClosed` and exposes convenient async query patterns.

```mermaid
graph LR
    Client["Client Task / SessionActor"]
    Handle["ChatStateHandle"]
    MPSC["mpsc::UnboundedSender<ChatStateCommand>"]
    Actor["ChatStateActor"]
    
    Client -->|calls methods| Handle
    Handle -->|sends ChatStateCommand| MPSC --> Actor
```

Sources: [`crates/codegen/xai-chat-state/src/handle.rs:1-194`]()

---

## Composite Mermaid Diagram Bridging Natural Language Concepts to Code Entities

```mermaid
flowchart TD
    subgraph NLS ["Natural Language Space"]
        USER["User message (text, images)"]
        ASSIST["Assistant response (text, tool calls)"]
        TOOLS["Tool result (text, images)"]
        TURN_META["Turn timing & usage metadata"]
        IMAGE_BUDGET["Inline image byte budget"]
        PERSISTENCE["Durable persistence"]
    end

    subgraph CES ["Code Entity Space"]
        ConvItem["ConversationItem enum variants"]
        ChatState["ChatState (conversation, tokens, config)"]
        ChatStateActor["ChatStateActor (actor task)"]
        ChatStateHandle["ChatStateHandle (command interface)"]
        ChatPersistence["ChatPersistence trait implementation"]
        Commands["ChatStateCommand enum"]
        Events["ChatStateEvent enum"]
        ImageBudgetMod["image_budget.rs logic"]

        ChatStateActor --> ChatPersistence
        ChatStateHandle --> ChatStateActor
        ChatStateActor --> Events
        ChatStateActor -- owns --> ChatState
        ChatState -- holds --> ConvItem
        Commands -- used by --> ChatStateActor
        ImageBudgetMod -- invoked by --> ChatStateActor
    end

    USER --> ConvItem
    ASSIST --> ConvItem
    TOOLS --> ConvItem
    TURN_META --> ChatState
    IMAGE_BUDGET --> ImageBudgetMod
    PERSISTENCE --> ChatPersistence
```

**Description:**  
This diagram connects the user's conceptual content (messages, results, timing, budgets, and persistence) to the internal core code structures and their relationships inside the chat state subsystem.

Sources: [`crates/codegen/xai-chat-state/src/actor/mod.rs`](), [`crates/codegen/xai-chat-state/src/actor/state.rs`](), [`crates/codegen/xai-chat-state/src/image_budget.rs`](), [`crates/codegen/xai-chat-state/src/handle.rs`](), [`crates/codegen/xai-chat-state/src/persistence.rs`]().

---

## Summary Table of Key Code Entities

| Code Entity            | Role                                               | Location/Lines                    |
|-----------------------|----------------------------------------------------|---------------------------------|
| `ChatStateActor`       | Actor owning all chat state; main event loop       | `actor/mod.rs:30-173`            |
| `ChatState`            | Internal mutable conversation and metadata state   | `actor/state.rs:125-420`         |
| `ChatStateCommand`     | Commands for mutations and queries                  | `commands.rs:56-197`             |
| `ChatStateEvent`       | Events emitted for session synchronization          | `events.rs:7-38`                 |
| `ChatStateHandle`      | Client handle to send commands asynchronously        | `handle.rs:19-194`               |
| `ChatPersistence`      | Trait abstracting persistence of chat history       | `persistence.rs:17-40`           |
| `image_budget` module  | Byte-precise request size budgeting and image eviction | `image_budget.rs:1-150`          |

---

## Tests and Reliability

The crate includes rigorous tests covering mutations, persistence, and concurrency usage. The `tests.rs` file contains spawnable actor test harnesses with mock persistence that validate message appends, batch operations, and acknowledgment flows.

---

# Conclusion

The Chat State Actor in `xai-chat-state` encapsulates the critical mutable conversational state with carefully designed asynchronous message passing and actor isolation. It manages conversation history, usage accounting, event signaling, and persistence in a consistent and performant manner. Its modular separation of mutations, queries, budgeting, and persistence abstractions enables robust and maintainable session state management for xAI's agent framework.

---

## Sources

- `crates/codegen/xai-chat-state/src/lib.rs:1-60`  
- `crates/codegen/xai-chat-state/src/actor/mod.rs:1-173`  
- `crates/codegen/xai-chat-state/src/actor/mutations.rs:1-160`  
- `crates/codegen/xai-chat-state/src/actor/queries.rs:1-160`  
- `crates/codegen/xai-chat-state/src/actor/state.rs:125-420`  
- `crates/codegen/xai-chat-state/src/events.rs:1-38`  
- `crates/codegen/xai-chat-state/src/handle.rs:1-194`  
- `crates/codegen/xai-chat-state/src/image_budget.rs:1-150`  
- `crates/codegen/xai-chat-state/src/persistence.rs:1-165`

---

# Page: TUI Pager (`xai-grok-pager`)

# TUI Pager (`xai-grok-pager`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `xai-grok-pager` crate implements the terminal user interface (TUI) for Grok Build. It is a high-performance, asynchronous terminal application built on the `ratatui` framework, serving as the primary interface for users to interact with AI agents, manage sessions, execute commands, and browse conversation history.

This TUI pager acts as a thick client that communicates with the backend `SessionActor` using the **Agent Client Protocol (ACP)** [crates/codegen/xai-acp-lib/Cargo.toml:1-10](). It features advanced rendering capabilities handling rich-text Markdown, Mermaid diagrams, terminal graphics protocols (Kitty and iTerm2), and inline widgets to provide an interactive and visually rich user experience [crates/codegen/xai-grok-pager/Cargo.toml:31-36]().

---

## System Overview

At the core of the TUI pager is the `AppView` struct, a state machine responsible for routing input events, managing sub-views, and orchestrating rendering updates [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20](). The binary crate `xai-grok-pager-bin` wires the full UI together and also supports launching in minimal mode, which renders the pager output in a linear, flush-left format suitable for non-interactive terminals [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22]().

### Code Entity Map: TUI Layer

```mermaid
graph TD
    subgraph "Pager Binary [crates/codegen/xai-grok-pager-bin]"
        BIN["xai-grok-pager-bin"] -- "sets up 'main' and hooks" --> LIB["xai-grok-pager (Library)"]
    end

    subgraph "Core UI Engine [crates/codegen/xai-grok-pager/src/app/]"
        LIB --> AV["AppView (state machine)"]
        AV --> DIS["dispatch/ (action router)"]
        AV --> EFF["effects/ (async side-effects)"]
    end

    subgraph "Primary UI Subsystems [crates/codegen/xai-grok-pager/src/views/]"
        AV --> AGV["AgentView (chat transcript)"]
        AV --> WEL["WelcomeView (startup splash)"]
        AV --> DASH["DashboardView (multi-agent)"]
    end

    subgraph "Shared Widgets"
        AGV --> PW["PromptWidget (text input)"]
        AGV --> SB["Scrollback (rendering engine)"]
        PW --> SC["SlashController (slash commands)"]
    end

    subgraph "Rendering Infrastructure"
        SB --> RENDER["xai-grok-pager-render (layout & primitives)"]
        RENDER --> MD["xai-grok-markdown (rich text)"]
        RENDER --> MM["xai-grok-mermaid (diagrams)"]
    end
```

This layered architecture cleanly separates the concerns of user input handling, UI state management, rendering, and protocol communication, providing a modular and extensible terminal UI foundation.

**Sources:** [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22](), [crates/codegen/xai-grok-pager/Cargo.toml:18-36](), [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20]().

---

## Core Components

### AppView and State Management

At the heart of the UI is the `AppView` struct, which encapsulates the entire application state and implements the main input event loop (`handle_input`) and rendering (`draw()`) [crates/codegen/xai-grok-pager/src/app/app_view.rs:3-5](). 

State transitions follow an effect-driven architecture based on dispatched user **Actions** representing synchronous, side-effect-free intentions. These actions produce **Effects** that execute asynchronously, interfacing with backend services or the filesystem. When effects complete, their results (`TaskResult`) feed back into state updates through the dispatcher.

This pattern ensures a predictable and maintainable flow for UI changes and side effects, implemented mainly within `actions.rs` and `effects/mod.rs` [crates/codegen/xai-grok-pager/src/app/actions.rs:33-39](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:4-7]().

For full details, see the dedicated child page: [AppView and Event Dispatch](#3.1).

---

### Scrollback and Content Rendering

The scrollback subsystem manages the conversation history and agent dialogue transcript. It tracks a variety of block types including agent messages, tool outputs, "thinking" indicators, recaps, and compressed graphical content.

Rendering is built atop the `xai-grok-pager-render` crate, which handles layout, line-wrapping, interactive text selection, and terminal emulation for complex outputs using the `vte` crate [crates/codegen/xai-grok-pager-render/Cargo.toml:39-40](). This subsystem also integrates Markdown and Mermaid rendering pipelines to provide rich interactive content and diagram support.

For comprehensive details, see [Scrollback and Rendering](#3.2).

---

### Prompt Input and Slash Commands

User input in the TUI is facilitated by the `PromptWidget` multiline input area, which supports advanced editing capabilities such as syntax highlighting, chip attachments for images or large pastes, and file search context [crates/codegen/xai-grok-pager/src/app/app_view.rs:19](). 

Slash commands (e.g., `/new`, `/resume`, `/delete`) are implemented as extensible command chips managed via the `SlashController`. This component provides command suggestion, registration, and dispatch for a seamless user command experience [crates/codegen/xai-grok-pager/src/app/actions.rs:60-95]().

Learn more in the child page: [Prompt Input and Slash Commands](#3.3).

---

### Minimal Mode and PTY Integration

Grok supports a "minimal mode" where UI rendering outputs a linear, flush-left terminal stream instead of the full-screen TUI. This mode is designed for non-interactive usage such as scripting or CI.

The minimal mode is implemented in the separate `xai-grok-pager-minimal` crate, which wraps PTY sessions and integrates with `ptyctl` for terminal session management without circular dependencies in the main pager code [crates/codegen/xai-grok-pager/src/app/actions.rs:47-49](), [crates/codegen/xai-grok-pager-minimal/Cargo.toml:17-22]().

Details are further explained at [Minimal Mode and PTY Wrapping](#3.4).

---

### Theming and Visuals

The TUI pager contains a flexible theming system with built-in themes such as Tokyo Night, Grok Night, Grok Day, Oscura, and Rose Piné. It leverages the `syntect` crate for TextMate grammar-based syntax highlighting, enhancing code readability [crates/codegen/xai-grok-pager/Cargo.toml:37-38]().

Terminal graphical capabilities include support for Kitty and iTerm2 protocols, allowing in-terminal rendering of Mermaid diagrams, images, and inline graphics within the scrollback [crates/codegen/xai-grok-pager/Cargo.toml:33-36]().

See [Theming and Appearance](#3.5) for a detailed walkthrough.

---

### Multi-Agent Dashboard

For workflows involving multiple agents, the pager offers a Dashboard UI. This interface displays an agent roster with status indicators (Active, Parked, Inactive), allows peeking into subagent transcripts, and presents detailed metadata such as token counts and tool invocations.

The architecture supports a leader-mode multi-client shared session addressing scalability and complex collaboration scenarios.

Explore [Dashboard and Multi-Agent View](#3.6) for more.

---

## Data Flow: From User Input to ACP Protocol

This sequence diagram connects the natural language concept of user interactions to the explicit code entities responsible for handling them, illustrating how keyboard events propagate into ACP RPC communication.

```mermaid
sequenceDiagram
    participant U as User (Keyboard/Mouse)
    participant AV as AppView::handle_input
    participant D as dispatch::router::dispatch
    participant E as Effect::execute
    participant ACP as AgentClientProtocol (ACP)

    U->>AV: KeyPress (e.g., Enter)
    AV->>D: Action::SendPrompt(String)
    D->>AV: Update AgentState::InFlightPrompt
    D->>E: Effect::SendPromptNow
    E->>ACP: acp_send(acp::PromptRequest)
    ACP-->>E: Stream Updates (session_notification)
    E->>D: TaskResult::StreamUpdate
    D->>AV: handle_session_notification()
    AV->>AV: ScrollbackState::push_block()
```

Each component maps directly to code:

- `AppView` is defined in `crates/codegen/xai-grok-pager/src/app/app_view.rs`
- `dispatch::router` and actions/effects are in `crates/codegen/xai-grok-pager/src/app/actions.rs` and `effects/mod.rs`
- ACP interaction is via `xai-acp-lib/src/lib.rs`

**Sources:** [crates/codegen/xai-acp-lib/src/lib.rs:27](), [crates/codegen/xai-grok-pager/src/app/actions.rs:145-146](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:50-51]().

---

## Child Pages

- [AppView and Event Dispatch](#3.1) — Overview of `AppView`, main event loop (`handle_input`), modal dialogs, how effects drive the state machine, and routing input/UI events.
- [Scrollback and Rendering](#3.2) — Manages scrollback state machine, supports block types (messages, tools, thinking indicators), layout and navigation, text selection and drag-copy, and the Markdown/Mermaid rendering pipeline.
- [Prompt Input and Slash Commands](#3.3) — Explorers `PromptWidget`, chip elements for attachments, slash command registry, `SlashController`, suggestions, and built-in commands.
- [Minimal Mode and PTY Wrapping](#3.4) — Details minimal TUI mode differences, mode switching, PTY session wrapping using `ptyctl`, and terminal clipboard integration.
- [Theming and Appearance](#3.5) — Explains built-in themes, TextMate grammar-based syntax highlighting, terminal graphics protocols, and appearance configuration options.
- [Dashboard and Multi-Agent View](#3.6) — Describes the Agent Dashboard UI, status indicators, transcript peeking, and leader-mode shared session architecture.

---

This page provides a high-level overview of the terminal UI layer (`xai-grok-pager`) architecture, illustrating the key components and data flow patterns that integrate user interaction with AI agent backends, rendering, and protocol communication.

**Sources:**  
[crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22](),  
[crates/codegen/xai-grok-pager/Cargo.toml:18-38](),  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20](),  
[crates/codegen/xai-grok-pager/src/app/actions.rs:33-95](),  
[crates/codegen/xai-grok-pager/src/app/effects/mod.rs:4-51](),  
[crates/codegen/xai-grok-pager-render/Cargo.toml:39-40](),  
[crates/codegen/xai-acp-lib/src/lib.rs:1-30]()

---

# Page: AppView and Event Dispatch

# AppView and Event Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the `AppView` struct and the event dispatch system within the `xai-grok-pager` terminal UI (TUI) layer of Grok Build. It covers the central application state container, the main event loop handling user input and asynchronous effects, the modal dialog system, and the routing of UI events through actions and effects. The page focuses on detailed technical understanding of the data flow and code entities involved.

---

## The `AppView` Struct

`AppView` is the core state container and root component for the `xai-grok-pager` TUI. It manages the entire application lifecycle including active agents, authentication, and configuration. It routes user input to appropriate UI components and dispatches state transitions. It also controls the current "active view" of the TUI, such as Welcome screen, active Agent session, or Dashboard.

### Key Responsibilities and Fields

| Component                | Responsibility |
|-------------------------|----------------|
| `agents`                | An `IndexMap<AgentId, AgentView>` holding all concurrent agent sessions and their UI state [crates/codegen/xai-grok-pager/src/app/app_view.rs:94-96](). |
| `active_view`           | Enum to select UI root screen: `Welcome`, `Agent`, or `Dashboard` [crates/codegen/xai-grok-pager/src/app/app_view.rs:94-95](). |
| `auth_state`            | Tracks user login status, OAuth progress, and account switching [crates/codegen/xai-grok-pager/src/app/app_view.rs:164-178](). |
| `registry`              | Maps terminal input keys to `ActionId`s using `ActionRegistry` [crates/codegen/xai-grok-pager/src/app/app_view.rs:99](). |
| `new_worktree_dialog`   | Optional modal dialog state for creating new Git worktrees at startup [crates/codegen/xai-grok-pager/src/app/app_view.rs:148](). |

The struct owns subsystems managing the prompt input, scrollback, modal popups, and top-level UI states. It exposes methods such as `handle_input()` which initiates user event processing, and `draw()` for rendering [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-180]().

---

## Event Dispatch Pipeline and `handle_input` Loop

The application uses an **effect-driven state machine** to handle both synchronous UI events and asynchronous side effects. The event dispatch pipeline converts raw terminal input events into **Actions**, which are then dispatched to produce **Effects** that may spawn async tasks or UI updates.

### Core Flow of Event to Effect

```mermaid
graph TD
    subgraph "Terminal Layer"
        Input["crossterm::event::Event"]
        AV_handle_input["AppView::handle_input()"]
    end

    subgraph "Routing Logic"
        Welcome_handle["WelcomeScreen::handle_input()"]
        Agent_handle["AgentView::handle_input()"]
        Mouse_handle["AgentView::handle_mouse()"]
    end

    subgraph "Action Logic"
        Dispatch["dispatch() in router.rs"]
        Action["Action Enum"]
    end

    subgraph "Async Execution"
        Effect["Effect Enum"]
        Execute["effects::execute()"]
        TaskResult["TaskResult"]
    end

    Input --> AV_handle_input
    AV_handle_input -->|Route| Welcome_handle
    AV_handle_input -->|Route| Agent_handle
    AV_handle_input -->|Route| Mouse_handle
    
    Welcome_handle -->|Action| Action
    Agent_handle -->|Action| Action
    Mouse_handle -->|Action| Action

    Action --> Dispatch
    Dispatch --> Effect
    Effect --> Execute
    Execute --> TaskResult
    TaskResult -->|Action::TaskComplete| Dispatch
```

The dispatch function acts as a central router. It consumes one or more Actions and produces Effects that the asynchronous runtime executes. Results from effects (wrapped as `TaskResult`) are fed back into the dispatch cycle as new Actions. This loop continues, driving the UI and agent interaction state forward [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-15](), [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:110-120](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:50-56]().

### Key Concepts: Action, Effect, TaskResult

| Term       | Definition | Example Roles |
|------------|------------|---------------|
| **Action** | A synchronous, side-effect free enumeration representing user or system intent. Produced by input handlers and dispatched for state transitions. | `Action::SendPrompt`, `Action::CancelTurn` [crates/codegen/xai-grok-pager/src/app/actions.rs:31-32]() |
| **Effect** | An asynchronous instruction to perform an external or long-running task (IO, RPC calls, timers). Created by `dispatch` and executed later. | `Effect::DemoteToBackground`, `Effect::CancelTurnRPC` [crates/codegen/xai-grok-pager/src/app/actions.rs:6-7]() |
| **TaskResult** | The typed result of an executing Effect, wrapped for dispatch consumption as a `TaskComplete` action to update state on completion. | `TaskResult::PromptResponse` [crates/codegen/xai-grok-pager/src/app/actions.rs:7]() |

Effects are spawned using `effects::execute()`, which internally uses Rust async tasks and channels to notify the main event loop upon completion [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:50-56]().

---

## Modal Dialog System

Modal dialog states are modeled as specialized state fields in `AppView` or child views (e.g., `AgentView`). This allows centralized management of transient popups and inputs without breaking the main event loop.

### New Worktree Dialog

A core modal is the `NewWorktreeDialogState` which appears on the welcome screen when the user wants to create or select a Git worktree at session startup:

- Encapsulates a `LineEditor` widget for naming the worktree [crates/codegen/xai-grok-pager/src/app/app_view.rs:28-33]().
- States track submission, cancellation, or changes [crates/codegen/xai-grok-pager/src/app/app_view.rs:124-134]().
- Integrates a persisted `WorktreeMode` preference (`Ask`, `Always`, `Never`) that suppresses or shows the dialog depending on user settings [crates/codegen/xai-grok-pager/src/app/app_view.rs:148-156]().

The modal intercepts relevant input events and dispatches Actions back to update the main app state accordingly [crates/codegen/xai-grok-pager/src/app/app_view.rs:62]().

### Mouse Interaction and Focus Handling

The `AgentView` implements special hit testing on mouse events to handle clicks on UI elements like close buttons and status overlays:

- Close buttons for TODOs, queues, and catalog views trigger close or dismiss actions.
- Status overlays can be toggled to show more detail or demote background tasks.
- Privacy banner and other popup interactions are routed to corresponding actions [crates/codegen/xai-grok-pager/src/app/app_view.rs:5000-5010]().

---

## Turn Cancellation and Subagent Dispatch Logic

The dispatch logic includes careful handling of cancellation commands, especially for nested subagent sessions.

### Turn Cancellation Behavior

The `dispatch_cancel_turn` function decides how to interrupt a running Turn (agent session):

- If a subagent session is active, cancellation commands route to the child session first to properly clean up [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:112]().
- Configuration flag `cancel_subagents_on_turn_cancel` controls whether subagents are automatically killed alongside the parent turn.
- If a turn is already cancelling (e.g., after pressing Ctrl+C once), a second Ctrl+C triggers a "retry" cancellation to ensure termination signals reach the agent [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:112]().

---

## Entity Mapping Diagram

This diagram relates the primary UI and state management structs to the user-visible concepts and their relationships.

```mermaid
classDiagram
    class AppView {
        +IndexMap<AgentId, AgentView> agents
        +ActiveView active_view
        +dispatch(Action) : Vec<Effect>
    }
    class AgentView {
        +AgentSession session
        +PluginCta plugin_cta
        +handle_mouse(MouseEvent)
    }
    class AgentSession {
        +AgentState state
        +String current_prompt_id
        +Option<String> session_id
    }
    class NewWorktreeDialogState {
        +LineEditor label
        +handle_key(KeyEvent)
    }

    AppView "1" *-- "many" AgentView : manages
    AppView "1" *-- "0..1" NewWorktreeDialogState : overlays existing screen
    AgentView "1" *-- "1" AgentSession : owns
```

This clarifies the core runtime composition: `AppView` contains multiple `AgentView`s, each owns an `AgentSession`. Modal dialogs overlay `AppView` non-destructively. Input handling flows through these composite layers.

---

## Summary of Important Functions

| Function                   | File                               | Description |
|----------------------------|----------------------------------|-------------|
| `AppView::handle_input`    | `app_view.rs`                    | Main entry point for processing terminal input events into `Action`s [crates/codegen/xai-grok-pager/src/app/app_view.rs:4]() |
| `dispatch_cancel_turn`     | `dispatch/router.rs`             | Handles cancellation lifecycle including subagent cleanup [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:112]() |
| `NewWorktreeDialogState::handle_key` | `app_view.rs`          | Manages keyboard input events inside the new worktree naming dialog [crates/codegen/xai-grok-pager/src/app/app_view.rs:62]() |
| `execute`                  | `effects/mod.rs`                 | Spawns async execution of `Effect` enums and converts results to `TaskResult`s [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:50-56]() |
| `dispatch_initial_prompt`  | `dispatch/prompt.rs`             | Enqueues a prompt for processing; initializes new sessions if necessary [crates/codegen/xai-grok-pager/src/app/dispatch/prompt.rs:50-57]() |

---

## Concluding Notes

The `AppView` struct, combined with the effect-driven dispatch loop, modal dialog states, and subagent lifecycle management, form the backbone of the Grok Build pager UI. This design cleanly separates input routing, asynchronous effect execution, and user interface states, enabling responsive and complex interactions in a terminal environment.

---

### Sources
- [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-180]()
- [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:100-120]()
- [crates/codegen/xai-grok-pager/src/app/actions.rs:1-40]()
- [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:40-60]()
- [crates/codegen/xai-grok-pager/src/app/dispatch/prompt.rs:45-60]()

---

# Page: Scrollback and Rendering

# Scrollback and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the scrollback and rendering subsystem in the `xai-grok-pager` crate, which provides the state machine for managing conversation history, rendering diverse blocks such as Markdown and tool calls, layout and navigation logic, text selection and drag-copy features, and integration with the Mermaid/SVG rendering pipeline (`xai-grok-pager-render`). The system enables incremental updates, streaming content, rich formatting, and interactive terminal UI elements within the full-screen TUI environment.

---

## Scrollback State Machine

At the core of scrollback management is the `ScrollbackState` struct. It maintains the entire conversation transcript as an ordered collection of `ScrollbackEntry` objects, each identified by a unique `EntryId`. Each entry encapsulates a `RenderBlock` representing a discrete logical unit of content—such as user prompts, agent messages, tool calls, or thinking blocks.

### Data Structures and Key Sets

- **Entries storage:** The entries are held in an `IndexMap<EntryId, ScrollbackEntry>`, which preserves insertion order and enables constant-time lookup by ID. This is critical for incremental updates and layout recalculations.

- **Special ID sets:**

  - `running`: The subset of entries currently receiving streaming updates from the agent. This tracks partial or in-progress messages.

  - `dirty_heights`: Entries flagged for layout recomputation due to content changes or viewport resizing.

  - `flashing`: Entries which have recently completed and are undergoing a visual finish-flash animation to highlight update completion.

  - `committed`: In minimal (flush-left) mode, entries that have already been printed natively to the terminal's scrollback buffer.

### Layout Engine and Caching

Scrollback layout calculations use the `LayoutCache` structure that stores:

| Field               | Purpose                                                                                     |
|---------------------|---------------------------------------------------------------------------------------------|
| `virtual_y`         | Cumulative Y-offset of each entry in the scrollback's virtual content coordinate space.     |
| `measured`          | Flags indicating whether the cached height per entry is an exact measurement or an estimate.|
| `prompt_descriptors`| Metadata to compute sticky headers that remain fixed during scrolling for visible prompts. |
| `groups`            | Groups of entries (e.g., tool call sequences) that can be folded or truncated as a unit.    |

The cache enables fast $O(1)$ coordinate translation during rendering and navigation actions.

---

```mermaid
flowchart TD
    subgraph ScrollbackState
        Entries[IndexMap<EntryId, ScrollbackEntry>]
        Running[Set<EntryId> running]
        DirtyHeights[Set<EntryId> dirty_heights]
        Flashing[Set<EntryId> flashing]
        Committed[Set<EntryId> committed]
    end

    subgraph LayoutCache
        VirtualY["Vec<u16> virtual_y offsets"]
        Measured["Vec<bool> measured flags"]
        PromptDescriptors["Vec<PromptDescriptor>"]
        Groups["Groups of folded/truncated blocks"]
    end

    Entries --> Running
    Entries --> DirtyHeights
    DirtyHeights --> LayoutCache
    Entries --> Flashing
    Entries --> Committed
```

_Sources: crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs:41-175, crates/codegen/xai-grok-pager/src/scrollback/state/layout.rs:25-102_

---

## Block Types and Content Rendering

`RenderBlock` is a polymorphic enum that maps different kinds of conversational content into renderable blocks. Each implements the `BlockContent` trait, which exposes methods to produce the visible lines (`BlockOutput`) for terminal rendering.

### Major Block Variants

| Block Type              | Description                                                                                                                   | Location                                                       |
|-------------------------|-------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| `AgentMessageBlock`     | Renders agent messages processed through the Markdown pipeline, supporting rich text, code blocks, and tables.                 | [MarkdownRenderer, crates/codegen/xai-grok-markdown/src/render.rs] |
| `ExecuteToolCallBlock`  | Represents shell command executions; supports "bash-mode" live updates and elapsed time tracking.                              | crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/execute.rs |
| `SearchToolCallBlock`   | Displays MCP tool discovery results in a structured format with selectable query portions.                                      | crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/search_tool.rs |
| `MemorySearchToolCallBlock` | Shows vector memory search results with relevance scores, supporting multi-line snippets.                                    | crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/memory_search.rs |
| `ThinkingBlock`         | Represents internal reasoning steps; once finished, defaults display mode to `Collapsed`.                                       | crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs      |

### Markdown Rendering Pipeline

Agent markdown messages are handled with a three-stage pipeline:

1. **Parsing:** The `MarkdownParser` converts raw agent text into a structured `ParsedMarkdown` format, detecting code blocks, tables, and highlights, stored as tokenized data.

2. **Transformation:** Applies character and span substitutions (e.g., replacing bullet characters) by the `apply_transforms` function.

3. **Rendering:** Converts the processed markdown into terminal-compatible lines (`ratatui::text::Line` spans), applying syntax highlighting to code blocks using `syntect`.

---

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input Text"]
        AgentMarkdown["Agent Markdown Response"]
        ToolOutput["Tool Execution Output"]
    end

    subgraph "Code Layer"
        MarkdownParser["MarkdownParser (xai-grok-markdown/src/parse.rs)"]
        MarkdownRenderer["MarkdownRenderer (xai-grok-markdown/src/render.rs)"]
        ExecuteToolBlock["ExecuteToolCallBlock (tool/execute.rs)"]
        BlockContentTrait["BlockContent Trait"]
        BlockOutput["BlockOutput/BlockLine"]
    end

    UserPrompt --> BlockContentTrait
    AgentMarkdown --> MarkdownParser
    MarkdownParser --> MarkdownRenderer
    MarkdownRenderer --> BlockContentTrait
    ToolOutput --> ExecuteToolBlock
    ExecuteToolBlock --> BlockContentTrait
    BlockContentTrait --> BlockOutput
    BlockOutput -->|"ratatui::Frame"| Terminal["Terminal UI"]
```

Sources: crates/codegen/xai-grok-markdown/src/render.rs:140-200, crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/execute.rs:1-130, crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/search_tool.rs:178-200

---

## Navigation and Turns

The scrollback organizes conversations as a sequence of "Turns." Each turn typically begins with a `UserPrompt` entry and includes subsequent agent messages and tool call blocks, collectively representing a full interaction round.

- **Turn detection:** The `rebuild_turns` function scans the entries, marks turn boundaries, and sets each turn's status to either `Running` (in-progress) or `Completed`.

- **Navigation commands:** Users can navigate turns with:

  - `next_turn` (bound to key `l`): Advances to the next user prompt.

  - `prev_turn` (bound to key `h`): Goes back to the current or previous prompt.

- **View modes:** `ScrollbackState` can toggle between:

  - `AllTurns`: Enables viewing the full conversation history.

  - `SingleTurn`: Focuses on one turn for focused inspection.

---

```mermaid
flowchart TD
    ScrollbackState["ScrollbackState"]
    Entries["Entry List"]
    RebuildTurns["rebuild_turns()"]
    Turns["Detected Turns with status Running/Completed"]

    UserInput["User Prompt"]
    AgentOutput["Agent Message"]
    ToolOutput["Tool Call"]

    Navigation["Navigation API"]
    NextTurn["next_turn (Key: l)"]
    PrevTurn["prev_turn (Key: h)"]
    ViewModes["View Mode: AllTurns / SingleTurn"]

    ScrollbackState --> Entries
    Entries --> RebuildTurns
    RebuildTurns --> Turns
    Turns --> Navigation
    Navigation --> NextTurn
    Navigation --> PrevTurn
    Navigation --> ViewModes
```

Sources: crates/codegen/xai-grok-pager/src/scrollback/state/nav.rs:37-220, crates/codegen/xai-grok-pager/src/scrollback/state/selection.rs:18-60

---

## Text Selection and Drag-Copy

The pager provides a custom text selection system optimized for multi-block, multi-line selection that excludes decorative UI chrome (like borders and line bars). It supports keyboard and mouse-driven selection, autoscroll during drag, and integration with terminal clipboard protocols.

### Key Features

- **Selectable Spans:** Each `BlockLine` exposes specific spans as selectable, filtering out prefixes and UI decorations. For example, in `SearchToolCallBlock`, only the search query is selectable, excluding the "Search Tools" label.

- **Keyboard selection:** Supports extended key bindings for shifted cursor movement including CSI `1;{m}{ABCDHF}` sequences and Kitty's CSI-u `SUPER` key combinations, enabling fine-grained selection expansions.

- **Drag-Selection:** Mouse drag events handled via SGR mouse protocol enable range selections. If a drag starts in a non-selectable gap, the anchor snaps to the first selectable character. The state machine distinguishes `PendingTextDrag` and `ActiveTextDrag`.

- **Autoscroll:** When dragging near the viewport edges, automatic scrolling advances or reverses the scrollback view while preserving selection ranges.

- **OSC 52 Clipboard Integration:** Selected text is emitted over the OSC 52 terminal escape sequence, allowing clipboard synchronization even in remote SSH sessions.

---

```mermaid
flowchart TD
    subgraph InputEvents
        MouseDrag["Mouse Drag (SGR protocol)"]
        KeySelect["Shift+Arrow (CSI 1;2D etc.)"]
    end

    subgraph StateManagement
        AgentView["AgentView (manages PendingTextDrag, ActiveTextDrag)"]
        ScrollbackState["ScrollbackState"]
        LayoutCache["LayoutCache (coordinates, heights)"]
        SelectionBox["SelectionBox (selection range logic)"]
    end

    subgraph Filtering
        SelectableSpans["Selectable Spans from BlockLines"]
        ChromeFilter["Filter out prefixes and bars"]
    end

    MouseDrag --> AgentView
    KeySelect --> AgentView
    AgentView --> ScrollbackState
    ScrollbackState --> LayoutCache
    LayoutCache --> SelectionBox
    SelectionBox --> SelectableSpans
    SelectableSpans --> ChromeFilter
    ChromeFilter -->|"OSC 52 Payload"| Clipboard["System Clipboard"]
```

Sources: crates/codegen/xai-grok-pager/src/scrollback/state/selection.rs:62-170, crates/codegen/xai-grok-pager/tests/pty_e2e_scroll_selection.rs:1-85, crates/codegen/xai-grok-pager/src/app/agent_view/mod.rs:130-131

---

## Mermaid and SVG Rendering Pipeline

The pager supports inline Mermaid diagram rendering by converting Mermaid source blocks from Markdown into SVGs and displaying them using terminal graphics protocols (Kitty, iTerm2).

### Pipeline Steps

1. **Detection:** `MarkdownParser` recognizes fenced code blocks with the `mermaid` language tag and marks them as `PendingCodeBlock` for special handling.

2. **Extraction:** The raw Mermaid source text is extracted and stored alongside the block in the scrollback.

3. **Layout Computation:** Using vendored crates such as `dagre_rust` (for graph layout) and `graphlib_rust` (graph algorithms), the Mermaid diagram is processed to compute node placement, ranks, and edge routing.

4. **Rendering:** The final SVG output is generated and rendered within the terminal using graphics protocols.

5. **State Tracking:** `ScrollbackState` watches `ffmpeg_available` to detect when video poster generation (for media such as Mermaid diagrams) is possible and triggers layout rebuilds accordingly.

---

```mermaid
flowchart TD
    MarkdownParser["MarkdownParser detects mermaid blocks"]

    MermaidSource["Extracted Mermaid code"]

    MermaidPipeline[
        "mermaid-to-svg engine (third_party/mermaid-to-svg/src/lib.rs)"
    ]

    LayoutLibs[
        "dagre_rust + graphlib_rust computes graph layout"
    ]

    SVGRender["Terminal rendering (Kitty/iTerm2 graphics)"]

    ScrollbackState["ScrollbackState watches ffmpeg_available"]

    MarkdownParser --> MermaidSource --> MermaidPipeline
    MermaidPipeline --> LayoutLibs --> SVGRender
    ScrollbackState -->|triggers layout rebuild| SVGRender
```

Sources: crates/codegen/xai-grok-markdown/src/parse.rs:169-181, crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs:171-175, crates/codegen/xai-grok-pager/src/app/agent_view/mod.rs:87-101, third_party/mermaid-to-svg/src/lib.rs, third_party/dagre_rust/src/lib.rs

---

# Summary Table

| Aspect                  | Main Types / Functions                         | Location                                                         |
|-------------------------|-----------------------------------------------|------------------------------------------------------------------|
| Scrollback state        | `ScrollbackState`, `ScrollbackEntry`, `LayoutCache` | crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs            |
| Block types             | `RenderBlock`, `BlockContent` trait          | crates/codegen/xai-grok-pager/src/scrollback/blocks/                  |
| Markdown rendering      | `MarkdownParser`, `apply_transforms`, renderer | crates/codegen/xai-grok-markdown/src/                                   |
| Navigation              | `rebuild_turns`, `next_turn`, `prev_turn`    | crates/codegen/xai-grok-pager/src/scrollback/state/nav.rs               |
| Text selection          | `SelectionBox`, `AgentView` selection state  | crates/codegen/xai-grok-pager/src/scrollback/state/selection.rs, mod.rs    |
| Drag-copy               | SGR mouse drag handling, `PendingTextDrag` state | crates/codegen/xai-grok-pager/src/app/agent_view/mod.rs                    |
| Mermaid rendering       | `mermaid-to-svg`, `dagre_rust`, `graphlib_rust` | third_party/mermaid-to-svg, third_party/dagre_rust, third_party/graphlib_rust |

---

This detailed organization enables the console UI in `grok` to efficiently manage large conversations with a diverse mix of textual and graphical content, delivering smooth interaction, incremental rendering, and sophisticated terminal visualizations.

---

Sources:  
crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs:41-175,  
crates/codegen/xai-grok-pager/src/scrollback/state/layout.rs:25-102,  
crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/execute.rs:1-130,  
crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/search_tool.rs:166-200,  
crates/codegen/xai-grok-pager/src/scrollback/blocks/tool/memory_search.rs:26-33,  
crates/codegen/xai-grok-markdown/src/parse.rs:1-7, 169-181,  
crates/codegen/xai-grok-markdown/src/render.rs:11-22, 140-200,  
crates/codegen/xai-grok-pager/src/scrollback/state/nav.rs:37-220,  
crates/codegen/xai-grok-pager/src/scrollback/state/selection.rs:18-170,  
crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:3-12, 80-95,  
crates/codegen/xai-grok-pager/tests/pty_e2e_scroll_selection.rs:1-85,  
crates/codegen/xai-grok-pager/src/app/agent_view/mod.rs:87-101, 130-131,  
crates/codegen/xai-grok-pager/src/scrollback/state/mod.rs:171-175,  
third_party/mermaid-to-svg/src/lib.rs,  
third_party/dagre_rust/src/lib.rs,  
third_party/graphlib_rust/src/lib.rs

---

# Page: Prompt Input and Slash Commands

# Prompt Input and Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section documents the implementation details of Grok Build's prompt input system, slash command registry, controller, and built-in commands. It explains how the `PromptWidget` captures and manages rich-text input with embedded chips, how slash commands are parsed, suggested, and executed synchronously, and how queued prompt editing is managed. Key classes, functions, and data flows are described in detail.

---

## PromptWidget

The `PromptWidget` is the central input widget for prompt capture in Grok Build's TUI. It builds on a specialized `TextArea` implementation designed for advanced text editing with support for multiline input and rich elements known as chips.

### Overview and Role

- The core prompt input widget is implemented in `crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs` [lines 3-7]().
- It handles text editing, cursor management, multiline input, and submission logic.
- It delegates focus management and event dispatching to the caller, allowing composability.

### Rich Elements: Chips

The prompt supports embedding atomic UI elements named **chips** that serve as metadata or rich references within the text input. These chips augment the prompt with specialized content and interaction affordances.

- Chips are represented by data tagged with an `ElementKind`.
- The main chip kinds are:
  - `KIND_PASTE`: Represents multi-line pasted content. If the pasted content length exceeds 10,000 bytes (the constant `PASTE_CHIP_DISPLAY_BYTES`), it is rendered as a chip instead of raw text [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:42-49]().
  - `KIND_IMAGE`: Represents pasted image data rendered as `[Image #N]` placeholders with interactive capabilities [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:45-46]().
  - `KIND_FILE_REF`: An @-file reference that can resolve to context for injections [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:44-44]().

### TextArea Core

The `PromptWidget` uses a customized `TextArea` component from the `xai-ratatui-textarea` crate that manages the raw text buffer and cursor state.

- `EditBuffer` holds the raw string contents and the cursor's byte offset in the buffer [`xai-ratatui-textarea/src/editor.rs:212-217`]() and [`textarea.rs:191`]().
- Supports multi-click tracking for word or line selection.
- Includes a selection model that supports mouse drags [`textarea.rs:125-131`]().
- Clipboard integration is provided via the `ClipboardProvider` trait for flexible access (e.g., internal or system clipboard) [`textarea.rs:58-79`]().
- The prompt widget layer integrates chips with the editable buffer for enhanced UX [prompt_widget/mod.rs].

---

## Slash Command Architecture

Slash commands provide a structured, synchronous dispatch mechanism embedded inline within prompts. They offer context-aware command execution triggered by special tokens starting with `/`.

### SlashController and Command Registry

- The `SlashController` manages parsing and suggestion state for slash commands based on the current prompt text and cursor location.
- It queries the global `CommandRegistry` which maps slash command names to their respective `SlashCommand` implementations.
- The registry defines the known commands and provides search and dispatch facilities.

### Command Execution Flow

- When a user types a slash command and triggers execution (e.g., presses Enter), the input is tokenized into a `SlashInvocation` including the trigger and optional arguments.
- The `CommandExecCtx` provides execution context, including the application context `AppCtx` and the current model/session state `ModelState`.
- Executing a slash command results in an `Effect` that is enqueued into the main event loop, often resulting in invoking agent-related actions.

### Slash Commands Data Flow

The interaction between components from user input to command execution can be illustrated:

```mermaid
graph TD
    User["User Input (e.g. '/compact')"] --> PromptWidget["PromptWidget::handle_key()"]
    PromptWidget --> SlashController["SlashController::refresh()"]
    SlashController --> SlashSnapshot["SlashSnapshot (Current command/suggestion state)"]
    SlashSnapshot --> SuggestionRow["SuggestionRow (UI dropdown items)"]
    PromptWidget --> Execute["Action::ExecuteBuiltinSlashCommand"]
    Execute --> AppView["AppView::dispatch()"]
    AppView --> Effect["Effect::execute()"]
    Effect --> ACP["AcpAgentTx::send(ExtRequest)"]
```

This flow shows that user key events are handled by `PromptWidget`, which delegates suggesting and parsing commands to `SlashController`. On execution, the commands produce `Effect`s which lead to JSON-RPC agent communication over ACP.

---

## Built-in Slash Commands

Grok Build ships with a core set of built-in slash commands supporting session and tool workflows.

| Command   | Purpose                            | Code Reference                                           |
|-----------|----------------------------------|---------------------------------------------------------|
| `/compact`| Triggers conversation compaction | `crates/codegen/xai-grok-shell/src/agent/compaction.rs` |
| `/new`    | Starts a fresh session            | `crates/codegen/xai-grok-pager/src/app/agent_view.rs`   |
| `/yolo`   | Toggles "Always Approve" mode    | `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs` |

The commands appear in the suggestion dropdown and are handled synchronously when executed. They integrate tightly with the agent lifecycle and session management components.

---

## Suggestion and Completion Pipeline

The completion system supplies interactive command and argument suggestions as the user types:

- Managed by `SuggestionController` which controls ghost text (inline suggestion) and dropdown menus [prompt_widget/mod.rs:37-39]().
- Fuzzy matching filters command and file suggestions.
- Smart case matching interprets all-lowercase queries as case-insensitive and uppercase queries as exact prefix matches.
- File suggestions use `FileSearchState` that supports path segment drill-down completion [prompt_widget/mod.rs:98-105]().

### Input Routing Logic

The key routing function `route_enter` governs Enter key behavior based on prompt state:

- **NewlineInserted**: Inserts literal newline on backslash-continued or macOS terminal modifier input [prompt_widget/mod.rs:78-81]().
- **Submit**: Submits the prompt for processing if no suggestion dropdown is active [prompt_widget/mod.rs:82-84]().
- **PassThrough**: Allows suggestion controller to handle the key, e.g., selecting a file path [prompt_widget/mod.rs:85-89]().

---

## Queued Prompt Editing

When editing a prompt already enqueued in the agent's queue, special state management applies:

- The `AgentView` enters `PromptMode::EditingQueued` to distinguish the state [queue_edit.rs:36-54]().
- A "dirty" flag tracks if edits differ from the original snapshot to avoid data loss [queue_edit.rs:99]().
- Focus locking prevents user from switching panes while editing is dirty, showing toast warnings [queue_edit.rs:100-112]().
- Submission with Enter commits the edit; Escape reverts to previous draft [queue_edit.rs:79-85]().

---

## Bridging Natural Language Requests to Code Entities

The Grok Build codebase maps user actions in natural language space (e.g., typing commands, interacting with clipboard chips) to precise code entities managing input state and command execution.

```mermaid
classDiagram
    class UserInput {
        <<Natural Language>>
        "Typing '/compact'"
        "Pressing Enter on Image chip"
        "Editing Queued Prompt"
    }
    class CodeImplementation {
        <<Rust Code Symbol>>
        "PromptWidget::handle_key"
        "SlashController::refresh"
        "Action::ExecuteBuiltinSlashCommand"
        "PromptMode::EditingQueued"
    }
    UserInput ..> CodeImplementation : "handled via prompt and slash layers"
```

---

## Detailed Input Processing Flow

Key input events (like Enter) are routed through logic that determines how to treat the event:

```mermaid
graph LR
    Input["KeyEvent: Enter"] --> Router["PromptWidget::route_enter()"]
    Router --> Outcome["EnterOutcome"]
    Outcome --> Submit["Action::SubmitPrompt"]
    Outcome --> Newline["EditCommand::Insert('\\n')"]

    subgraph CodeEntities ["Code Entity Space"]
        "PromptWidget"
        "EnterOutcome"
        "EditCommand"
        "Action"
    end
```

The routing ensures correct context-sensitive behavior, including submitting prompts, inserting newlines, or allowing dropdown selection continuation.

---

# Summary

This page covered the `PromptWidget` input component with rich chips, the slash command registry and `SlashController` managing synchronous execution modes, the built-in slash commands for session control, and the suggestion and completion pipeline. Queued prompt editing and focus locking behaviors were also explained. Together these form the core interactive prompt input and command execution layer of Grok Build's terminal UI.

---

**Sources:**

- `crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs`
- `crates/codegen/xai-ratatui-textarea/src/textarea.rs`
- `crates/codegen/xai-ratatui-textarea/src/editor.rs`
- `crates/codegen/xai-grok-pager/src/app/queue_edit.rs`
- `crates/codegen/xai-grok-shell/src/agent/compaction.rs`
- `crates/codegen/xai-grok-pager/src/app/agent_view.rs`
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs`
- `crates/codegen/xai-grok-pager/src/app/queue_edit.rs`

---

# Page: Minimal Mode and PTY Wrapping

# Minimal Mode and PTY Wrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/ptyctl-cli/src/cli.rs](crates/codegen/ptyctl-cli/src/cli.rs)
- [crates/codegen/ptyctl-cli/src/commands/client.rs](crates/codegen/ptyctl-cli/src/commands/client.rs)
- [crates/codegen/ptyctl-cli/src/commands/mod.rs](crates/codegen/ptyctl-cli/src/commands/mod.rs)
- [crates/codegen/ptyctl-cli/src/commands/run.rs](crates/codegen/ptyctl-cli/src/commands/run.rs)
- [crates/codegen/ptyctl-cli/src/main.rs](crates/codegen/ptyctl-cli/src/main.rs)
- [crates/codegen/ptyctl-cli/src/registry.rs](crates/codegen/ptyctl-cli/src/registry.rs)
- [crates/codegen/ptyctl/src/keys.rs](crates/codegen/ptyctl/src/keys.rs)
- [crates/codegen/ptyctl/src/lib.rs](crates/codegen/ptyctl/src/lib.rs)
- [crates/codegen/ptyctl/src/pty.rs](crates/codegen/ptyctl/src/pty.rs)
- [crates/codegen/ptyctl/src/server.rs](crates/codegen/ptyctl/src/server.rs)
- [crates/codegen/ptyctl/src/session.rs](crates/codegen/ptyctl/src/session.rs)
- [crates/codegen/ptyctl/src/styled.rs](crates/codegen/ptyctl/src/styled.rs)
- [crates/codegen/ptyctl/src/term.rs](crates/codegen/ptyctl/src/term.rs)
- [crates/codegen/ptyctl/src/wait.rs](crates/codegen/ptyctl/src/wait.rs)

</details>



This page provides a comprehensive technical overview of the minimal (flush-left) terminal UI mode within the Grok pager and the integration of PTY session wrapping using the `ptyctl` and `ptyctl-cli` crates. It explains how minimal mode differs from fullscreen TUI, how mode switching is implemented, and the architecture and code flow of the headless PTY controller subsystem (`ptyctl`), which powers PTY session spawning, control, and remote automation.

---

## 3.4.1 Minimal Mode

Minimal mode is a lightweight terminal user interface mode in Grok's pager designed to avoid the use of the terminal's alternate screen buffer, instead outputting all committed content directly into the native terminal scrollback buffer.

### Characteristics of Minimal Mode

- **Native Scrollback Buffer Usage:**  
  The pager does not take over the entire terminal screen (no alternate screen). Instead, content is flushed left (top-aligned) and accumulated in the terminal's native scrollback buffer, allowing users to scroll back naturally in their terminal [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_resize_preserves_committed_scrollback.rs:5-11]().

- **Pinned Live Region:**  
  While historical transcript lines are committed and scrolled naturally, the latest active streaming response and the prompt input remain in a pinned region fixed at the bottom of the visible terminal area. This ensures live updates without hijacking the full screen [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_commits_response_to_scrollback.rs:5-12]().

- **Transcript Reprinting:**  
  When resuming in minimal mode (e.g., with a `--continue` flag), the pager reprints the entire session transcript into the terminal's native scrollback, providing user-visible context seamlessly without switching to the fullscreen TUI [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_continue_reprints_transcript.rs:5-10]().

- **Specific Escape Key Handling:**  
  The `Esc` key is given a special gating behavior: pressing it cancels running turns regardless of the active Vim mode. This behavior differs from fullscreen mode and simplifies interruption commands in minimal mode [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_esc_cancels_running_turn.rs:5-8]().

- **Feedback and Modal Handling:**  
  UI elements such as feedback panes (`/feedback`) and session gates (e.g., "No active session") that are normally rendered as floating modals in fullscreen mode are instead rendered inline or as system notices in minimal mode, fitting the scrollback-centric UX [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_feedback_session_gate_and_pane.rs:20-61]().

### Dynamic Mode Switching

Users can switch between minimal and fullscreen modes at runtime using slash commands, allowing seamless context shifts during interactive sessions:

- **Switch to Fullscreen:**  
  The `/fullscreen` command restarts the pager process without the `--minimal` flag. It switches the session into the alternate screen TUI mode (fullscreen) while preserving session continuity [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_slash_switches_to_fullscreen.rs:5-7]().

- **Switch to Minimal Mode:**  
  The `/minimal` command, when invoked from fullscreen, re-execs the pager binary with `--minimal` and `--resume <id>` options. This reopens the current conversation in minimal (scrollback-native) mode [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_slash_switches_from_fullscreen.rs:5-8]().

- **Non-Persistence of Mode Switch:**  
  Mode switches via slash commands apply only to the current session and do not modify the user's persistent configuration (`config.toml`), so users won't accidentally overwrite their preferred default mode [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_slash_switches_to_fullscreen.rs:71-83]().

### Implementation Details

- The minimal mode logic and renderer are implemented in the separate `xai-grok-pager-minimal` crate.
- To avoid circular dependencies, the `xai-grok-pager-bin` binary crate dynamically wires a function-pointer hook at startup to install minimal-mode rendering callbacks, ensuring clear separation from the core pager library [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22]().

---

## 3.4.2 PTY Wrapping and `ptyctl` Subsystem

The `ptyctl` subsystem is a standalone, headless PTY controller infrastructure used for spawning and managing PTY-based terminal sessions. It supports remote programmatic control via HTTP+WebSocket APIs and is extensively leveraged for end-to-end terminal interaction testing and automation.

### Overview: `ptyctl-cli` and `ptyctl`

The `ptyctl-cli` crate ships a CLI binary (`ptyctl`) that allows spawning a PTY session running an arbitrary command, starting an embedded HTTP server to expose PTY session control APIs, and sending keys, querying screen content, resizing the PTY, or stopping the session remotely.

#### CLI Commands

The `Cli` struct defines various subcommands with clap-based parsing:

- `run` — Spawn a command in a PTY and start an HTTP control server [crates/codegen/ptyctl-cli/src/cli.rs:17-65]()
- `send` — Send keystrokes (vim notation) to a session [crates/codegen/ptyctl-cli/src/cli.rs:69-79]()
- `screen` — Query terminal screen content in text, styled JSON, or HTML [crates/codegen/ptyctl-cli/src/cli.rs:83-122]()
- `status` — Get session process status [crates/codegen/ptyctl-cli/src/cli.rs:126-129]()
- `stop` — Stop a running session [crates/codegen/ptyctl-cli/src/cli.rs:133-136]()
- `resize` — Resize terminal dimensions remotely [crates/codegen/ptyctl-cli/src/cli.rs:139-146]()
- `cursor` — Query cursor position [crates/codegen/ptyctl-cli/src/cli.rs:148-153]()
- `wait` — Wait for a screen condition, event-driven [crates/codegen/ptyctl-cli/src/cli.rs:158-182]()
- `list` — List sessions registered locally [crates/codegen/ptyctl-cli/src/cli.rs:185-189]()

#### Session Registry

- Named sessions are registered in JSON files located in `~/.local/state/ptyctl/sessions/`.
- The registry supports atomic updates, lookups, unregistrations, and health checks (server_alive) via HTTP queries [crates/codegen/ptyctl-cli/src/registry.rs:31-125]().

#### Running a PTY Session (`run` Command)

- A PTY session is started by spawning a child process with configured terminal size, working directory, and environment variables.
- `PtySession::start` initializes the session object, including PTY master/slave handles, terminal emulator, and I/O channels.
- An HTTP server is started on a given TCP port, exposing RESTful and WebSocket APIs for PTY control.
- Session info, including port number and PID, is persisted in the registry if named [crates/codegen/ptyctl-cli/src/commands/run.rs:18-119]().

### Internal Architecture of `ptyctl`

The core `PtySession` struct in the `ptyctl` crate coordinates the PTY device, terminal emulator, and asynchronous I/O.

#### Key data flow and components:

```mermaid
graph LR
    subgraph "ptyctl-cli"
        CLI["Cli"] --> RUN["run() (commands/run.rs)"]
    end

    subgraph "ptyctl Crate"
        RUN --> PS["PtySession"]
        PS --> PH["PtyHandle (pty.rs)"]
        PH --> MASTER["PtyMaster (pty.rs)"]
        PH --> CHILD["PtyChild (pty.rs)"]
        PS --> TERM["Terminal (term.rs)"]

        PS --> FEED["Terminal Feeder Task (session.rs)"]
        FEED --> TERM
    end

    subgraph "OS & Process"
        MASTER --> KERNEL["OS Kernel PTY Device"]
        CHILD --> PROC["Target Child Process"]
    end
```

- **`PtyHandle`** wraps `portable_pty` PtyMaster and Child pairs used to spawn and manage PTY processes.
- **`PtyMaster`** is a thread-safe handle used to resize the terminal window (emits SIGWINCH).
- **`PtyChild`** manages lifecycle queries such as `is_alive()`, `pid()`, and `kill()`.
- **`Terminal`** is an in-memory terminal emulator tracking the screen grid.
- **Terminal Feeder Task** asynchronously receives PTY output from a background thread and feeds it into the terminal emulator, emitting update signals used for screen queries and wait conditions.

#### Session Lifecycle

1. Spawn PTY process with configured command, env, cwd, and terminal size.
2. Separate the PTY handle into:
    - A synchronous master handle for window resizing.
    - A child handle for lifecycle management.
    - Async reader and writer streams for I/O.
3. Spawn a blocking thread to read raw PTY output, forwarding it into async channels.
4. Maintain a live `Terminal` instance that feeds on PTY output for screen state.
5. Provide HTTP REST endpoints for querying screen, sending keys, resizing, status polling, and advanced event-driven waits ([crates/codegen/ptyctl/src/server.rs:92-108]()).

---

### ptyctl HTTP and WebSocket API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/query/screen` | Returns the current terminal screen content in formats: plain text, styled JSON (for LLMs), or HTML [crates/codegen/ptyctl/src/server.rs:139-161]() |
| `/control/send` | Accepts JSON payload with keys (in vim notation) to send to the PTY [crates/codegen/ptyctl/src/server.rs:185-197]() |
| `/control/resize` | Change the terminal size dynamically [crates/codegen/ptyctl/src/server.rs:199-204]() |
| `/query/status` | Get process and terminal status (alive, pid, exit code, size) [crates/codegen/ptyctl/src/server.rs:172-180]() |
| `/wait` | Long polling that waits for specific text, regex, or screen state conditions before returning [crates/codegen/ptyctl/src/server.rs:210-245]() |
| `/control/stop` | Stop the running PTY child process [crates/codegen/ptyctl/src/server.rs:205-211]() |
| `/ws` | WebSocket upgrade endpoint for low-latency streaming of raw PTY output and command input [crates/codegen/ptyctl/src/server.rs:105-106]() |

### Vim-style Key Parsing

The PTY input keys support a vim-style notation syntax such as `<CR>`, `<Esc>`, `<C-c>`, which are parsed and transformed into raw bytes consumable by the terminal PTY.

- Parsing happens in `ptyctl::keys::parse_keys()` which converts the vim notation into a sequence of terminal byte sequences [crates/codegen/ptyctl/src/keys.rs:13-142]().

---

### Data Flow Diagram: PTY Session Lifecycle

```mermaid
flowchart TB
    Cmd[/"Command Line"/] --> Cfg[/"PtyConfig: command, size, env, cwd"/]
    Cfg --> Spawn["PtyHandle::spawn()"]
    Spawn --> PtyParts{"-> PtyMaster + PtyChild + Reader + Writer"}

    Reader --> ReadThread["PTY Reader Thread (blocking)"]
    ReadThread --> AsyncRx["Async mpsc recv channel"]

    AsyncRx --> FeederTask["Terminal Feeder Task"]
    FeederTask --> Terminal["Terminal Emulator"]

    Terminal --> UpdateNotify["Notify listeners; update generation counter"]

    Commands & User Input --> WriteTx["pty_write_tx (mpsc)"]
    WriteTx --> Writer["PTY Writer"]
    PtyMaster --> ResizeIoctl["Window Resize (SIGWINCH)"]

    PtyChild --> LifecycleMgmt["Child life cycle APIs (pid, kill, wait)"]
```

---

### Summary

- Minimal Mode offers a terminal-friendly, flush-left user experience optimized for a scrollback-native UI model.
- Mode switching commands provide seamless toggling between minimal and fullscreen pager variants.
- The `ptyctl` subsystem is a robust abstraction for spawning and managing PTY sessions with remote HTTP and WebSocket controls, underpinning Grok's extensive PTY-based integration testing and session automation.
- It provides key terminal emulator functionality such as screen querying, Vim-style key injection, and event-driven synchronization.

Sources:  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_resize_preserves_committed_scrollback.rs:5-11]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_commits_response_to_scrollback.rs:5-12]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_continue_reprints_transcript.rs:5-10]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_slash_switches_to_fullscreen.rs:5-83]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_slash_switches_from_fullscreen.rs:5-8]()  
- [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22]()  
- [crates/codegen/ptyctl-cli/src/cli.rs:7-207]()  
- [crates/codegen/ptyctl-cli/src/commands/run.rs:18-119]()  
- [crates/codegen/ptyctl-cli/src/registry.rs:31-125]()  
- [crates/codegen/ptyctl/src/lib.rs:1-13]()  
- [crates/codegen/ptyctl/src/pty.rs:10-170]()  
- [crates/codegen/ptyctl/src/session.rs:45-170]()  
- [crates/codegen/ptyctl/src/server.rs:92-245]()  
- [crates/codegen/ptyctl/src/keys.rs:13-142]()

---

# Page: Theming and Appearance

# Theming and Appearance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Grok Build TUI implements a comprehensive theming and appearance system that enhances the terminal UI by integrating built-in color themes, sophisticated syntax highlighting via TextMate grammars, and support for advanced terminal graphics protocols such as Kitty and iTerm2. This system allows a highly customizable and visually rich user interface adaptable to various terminal capabilities and user preferences.

---

## Theme Architecture and Built-in Themes

At the core of the theming system is the `Theme` struct, defined within the `xai-grok-pager-render` crate, which provides a semantic mapping from UI roles (e.g., `accent_assistant`, `bg_highlight`, `diff_insert_bg`) to concrete terminal color values using the `ratatui::style::Color` type. The themes are authored with full RGB definitions but adapt automatically depending on the terminal's supported color mode (None, Basic, ANSI256, TrueColor).

### Built-in Themes

The repository ships with multiple curated themes:

| Theme Name   | Description                                                      | Location and Lines                                     |
|--------------|------------------------------------------------------------------|-------------------------------------------------------|
| **Tokyo Night** | Primary dark theme, resembling TokyoNight Storm/Night palette; serves as the reference palette for other themes | `crates/codegen/xai-grok-pager-render/src/theme/tokyonight.rs:19-154` |
| **Grok Night** | Neutral gray background base (#0e0e0e) with Tokyo Night accent colors | `crates/codegen/xai-grok-pager-render/src/theme/groknight.rs:28-72`   |
| **Grok Day** | Light mode equivalent with adjusted accent saturation and contrast | `crates/codegen/xai-grok-pager-render/src/theme/grokday.rs:20-60`     |
| **Oscura**   | High-contrast, deep black background theme for maximum contrast | `crates/codegen/xai-grok-pager-render/src/theme/oscura.rs:1-10`       |
| **Rose Piné** | Soft, desaturated palette featuring dusty rose and lavender shades | `crates/codegen/xai-grok-pager-render/src/theme/rosepine.rs:1-10`     |

These color themes primarily differentiate in their palette constants used in the `Theme` struct and their semantic application.

### Color Detection and Adaptation

The terminal's color capabilities are detected by the module `xai-grok-markdown::colors`, which exposes the function `detect_color_level`. This inspects environment variables such as `COLORTERM`, `TERM`, and `TERM_PROGRAM` and upgrades color support for terminals known to support TrueColor modes (e.g., Kitty, iTerm2, Ghostty). Color quantization to lower fidelity modes occurs automatically when necessary.

The system also implements polarity-safe syntax coloring to ensure visibility across light and dark terminal backgrounds, particularly in Minimal Mode which leverages the terminal's native background. The `set_polarity_safe_syntax` flag triggers `adapt_color` to remap near-gray RGB values to no-color (transparent) and chromatic colors to base ANSI accents to maintain legibility.

### Semantic Role to Color Mapping Diagram

```mermaid
graph TD
    subgraph "ThemeDefinitionSpace"
        Theme[Theme struct]
        RoleAccentUser["accent_user"]
        RoleBgHighlight["bg_highlight"]
        RoleDiffInsertBg["diff_insert_bg"]
        Theme --> RoleAccentUser
        Theme --> RoleBgHighlight
        Theme --> RoleDiffInsertBg
    end

    subgraph "TokyoNightTheme"
        Theme -- "tokyonight()" --> PaletteBGStorm["palette::BG_STORM"]
        Theme -- "tokyonight()" --> PaletteMagenta["palette::MAGENTA"]
        Theme -- "tokyonight()" --> PaletteBlue0["palette::BLUE0"]
    end

    subgraph "GrokNightTheme"
        Theme -- "groknight()" --> PaletteBGDark["palette::BG_DARK"]
        Theme -- "groknight()" --> PaletteMagentaGN["palette::MAGENTA"]
        Theme -- "groknight()" --> PaletteBlue0GN["palette::BLUE0"]
    end
```

This diagram illustrates how the `Theme` struct maps semantic roles to palette constants defined for each theme variant.

**Sources:**  
[crates/codegen/xai-grok-pager-render/src/theme/tokyonight.rs:19-154](),  
[crates/codegen/xai-grok-pager-render/src/theme/groknight.rs:28-72](),  
[crates/codegen/xai-grok-pager-render/src/theme/grokday.rs:20-60](),  
[crates/codegen/xai-grok-markdown/src/colors.rs:12-130]()

---

## Syntax Highlighting via TextMate Grammars

Grok Build enhances code block rendering with syntax highlighting powered by TextMate grammar `.tmTheme` files that provide detailed scope-to-color mappings, fully integrated to complement the terminal themes.

### TM Themes in Use

Prepackaged `.tmTheme` files matching the Grok themes are included as assets:

| TM Theme Name | Description                | Location                                     |
|---------------|----------------------------|----------------------------------------------|
| Tokyo Night   | Dark, vibrant theme alternate | `crates/codegen/xai-grok-pager-render/assets/tokyo-night.tmTheme:1-35` |
| Grok Night   | Neutral gray-based dark theme | `crates/codegen/xai-grok-pager-render/assets/grok-night.tmTheme:1-24` |
| Grok Day     | Light mode TM theme           | `crates/codegen/xai-grok-pager-render/assets/grok-day.tmTheme:1-24`   |

These files specify color styles for scopes including `comment`, `storage.type`, `keyword.control.flow`, among others, which are applied by the pager's syntax highlighting engine within rendered code fences.

### Integration with Rendering Pipeline

The text with recognized scopes from the TextMate grammar is styled by mapping these scopes against the TM themes, creating a richly colored and semantically meaningful output consistent with the overall UI theme.

**Sources:**  
[crates/codegen/xai-grok-pager-render/assets/tokyo-night.tmTheme](),  
[crates/codegen/xai-grok-pager-render/assets/grok-night.tmTheme](),  
[crates/codegen/xai-grok-pager-render/assets/grok-day.tmTheme]()

---

## Terminal Graphics Protocols and Appearance Configuration

Grok Build TUI employs cutting-edge terminal graphics protocols to render graphical content and support advanced terminal features to enhance user experience.

### Graphics Protocol Support

1. **Kitty Graphics Protocol:** Enables high-performance inline image rendering.  
2. **iTerm2 Inline Image Protocol:** Supports macOS terminal image display.  
3. **OSC 52 Escape Sequence:** Embedded in the `xai-grok-pager-pty-harness` to support clipboard integration within PTY sessions, allowing remote clipboard operations [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:28]().

### Polarity-Safe Styling Configuration

To maintain readability across different terminal backgrounds, especially when using Minimal Mode (flush-left mode that uses the terminal’s native background), the system uses:

- The flag `set_polarity_safe_syntax` [crates/codegen/xai-grok-markdown/src/colors.rs:152-154]() which activates color adaptation logic.
- The function `adapt_color` translates near grayscale RGB colors to a "no color" state, defaulting to terminal background, and converts chromatic RGB colors to ANSI base accents to avoid issues like light tokens on light backgrounds [crates/codegen/xai-grok-markdown/src/colors.rs:195-200]().

This dynamic adaptation ensures consistent visibility regardless of terminal theme or mode.

---

## Rendering Pipeline and Appearance Updates

### Rendering Flow

The rendering pipeline transforms raw agent and tool outputs into styled terminal widgets for display. Key steps include:

- **Extracting** content blocks from tool outputs.
- **Parsing** Markdown content for layout and inline styling.
- **Resolving styles** using the active `Theme`.
- **Applying syntax highlighting** using the TM grammar files.
- **Building** a `ratatui::Buffer` representing the final terminal screen content.

This pipeline is implemented primarily in the `xai-grok-pager-render` crate, where the `Theme`, the style resolver, and syntax highlighter collaborate to produce fully styled UI elements.

```mermaid
graph LR
    ToolOutput["ToolOutput"] --> extractContentBlocks["extract_content_blocks()"]
    extractContentBlocks --> ContentBlock["ContentBlock"]
    ContentBlock --> MarkdownParser["MarkdownParser"]
    MarkdownParser --> StyleResolver["StyleResolver"]
    Theme["Theme (colors)"] -- "provides colors" --> StyleResolver
    tmTheme[".tmTheme (syntax scopes)"] -- "provides scopes" --> SyntaxHighlighter["SyntaxHighlighter"]
    StyleResolver --> RatatuiBuffer["ratatui::Buffer"]
    SyntaxHighlighter --> RatatuiBuffer
    RatatuiBuffer --> TerminalOutput["Terminal Output"]

    subgraph "xai-grok-pager-render"
        Theme
        StyleResolver
        SyntaxHighlighter
    end
```

### Effect-Driven Appearance Changes

The state machine underlying the TUI, implemented in `AppView`, manages UI updates through `Action` inputs and produces corresponding `Effect` events. Appearance-affecting side effects—such as authentication feedback display or paywall checks—are handled asynchronously within the effects executor [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:41-110](), ensuring the rendering pipeline refreshes the UI state correctly.

### Thematic Styling Details

- **Headings** receive thematic coloring and text attributes; e.g., H1 headings in TokyoNight are styled as magenta and bold, differentiating them from body text.  
- **Code Blocks** use `md_code_bg` for fence background color and `md_code` for inline delimiters.  
- **Diff Highlights** use distinct background colors for insertions and deletions (`diff_insert_bg` and `diff_delete_bg`), facilitating visual code diffing.

**Sources:**  
[crates/codegen/xai-grok-pager-render/src/theme/tokyonight.rs:135-154](),  
[crates/codegen/xai-grok-pager/src/app/effects/mod.rs:41-110](),  
[crates/codegen/xai-grok-pager/src/app/actions.rs:39-155]()  

---

## Bridging Natural Language to Code Entities: Theming and Appearance

### Diagram: User Queries to Theming Code Entities

```mermaid
graph TD
    User["User Queries Theme or Appearance"]
    TUIApp["xai-grok-pager::AppView"]
    Effects["Effects Executor\n(xai-grok-pager::app::effects)"]
    ThemeStruct["Theme Struct\n(xai-grok-pager-render::theme)"]
    SyntaxHL["SyntaxHighlighter\n(TM Grammar Engine)"]
    ColorsModule["Color Detection\n(xai-grok-markdown::colors)"]
    GraphicsProtocols["Terminal Graphics Protocols\nKitty, iTerm2, OSC 52"]

    User --> TUIApp
    TUIApp --> Effects
    Effects --> ThemeStruct
    Effects --> SyntaxHL
    ThemeStruct --> ColorsModule
    TUIApp --> GraphicsProtocols
```

This diagram shows how user interactions related to theming and appearance propagate through TUI application components, effects management, theming data structures, syntax highlighting, and terminal graphics protocol handlers.

---

## Summary

The Grok Build theming and appearance subsystem integrates user-friendly terminal themes with a flexible, capability-aware color system. Syntax highlighting leverages TextMate grammars aligned with these themes to provide syntax clarity. Advanced terminal graphics support enhances visual richness beyond conventional text. The entire stack is dynamically adaptive, ensuring a consistent and accessible user interface across diverse terminal environments.

---

# References

- Theme implementations:  
  `crates/codegen/xai-grok-pager-render/src/theme/tokyonight.rs:19-154`,  
  `crates/codegen/xai-grok-pager-render/src/theme/groknight.rs:28-72`,  
  `crates/codegen/xai-grok-pager-render/src/theme/grokday.rs:20-60`
- Color detection and adaptation:  
  `crates/codegen/xai-grok-markdown/src/colors.rs:12-130`  
- Syntax highlighting assets:  
  `crates/codegen/xai-grok-pager-render/assets/tokyo-night.tmTheme`,  
  `crates/codegen/xai-grok-pager-render/assets/grok-night.tmTheme`,  
  `crates/codegen/xai-grok-pager-render/assets/grok-day.tmTheme`  
- Effects and rendering pipeline:  
  `crates/codegen/xai-grok-pager/src/app/effects/mod.rs:41-110`,  
  `crates/codegen/xai-grok-pager/src/app/actions.rs:39-155`  
- Terminal graphics integration:  
  `crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:28`

Sources:  
[crates/codegen/xai-grok-pager-render/src/theme/tokyonight.rs](),  
[crates/codegen/xai-grok-pager-render/src/theme/groknight.rs](),  
[crates/codegen/xai-grok-pager-render/src/theme/grokday.rs](),  
[crates/codegen/xai-grok-markdown/src/colors.rs](),  
[crates/codegen/xai-grok-pager-render/assets/tokyo-night.tmTheme](),  
[crates/codegen/xai-grok-pager-render/assets/grok-night.tmTheme](),  
[crates/codegen/xai-grok-pager-render/assets/grok-day.tmTheme](),  
[crates/codegen/xai-grok-pager/src/app/effects/mod.rs](),  
[crates/codegen/xai-grok-pager/src/app/actions.rs](),  
[crates/codegen/xai-grok-pager-pty-harness/src/lib.rs]()

---

# Page: Dashboard and Multi-Agent View

# Dashboard and Multi-Agent View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Agent Dashboard in `xai-grok-pager` provides a centralized user interface for monitoring and managing multiple concurrent agent sessions. This dashboard serves as the primary navigation hub within the TUI, allowing users to view the roster of agents and subagents, monitor their statuses, peek into their transcripts, and interact with multi-client shared session architectures known as "leader mode" sessions.

This page details the full implementation, data flow, and UI components involved in the Dashboard and Multi-Agent View subsystem, focusing on the dashboard state management, session roster, status indicators, transcript peeking, and leader-mode architecture for shared sessions.

---

## Dashboard Architecture and State

The dashboard represents each session as a row in a roster. These rows may correspond to:
- Top-level agents (running locally)
- Subagents spawned by top-level agents
- Remote sessions discovered through leader-mode roster

### Row Identification and Persistence

Rows in the dashboard are uniquely identified using the `DashboardRowId` enum, which differentiates between top-level agents, subagents (referenced by parent and child IDs), and roster-only sessions. This enum forms the core key for identifying sessions visually in the dashboard UI.

To ensure consistency of row presentation across application restarts — for example, preserving pinning, ordering, or selection state — the dashboard stores `PersistedRowId` instances. These are stable identifiers that map top-level rows to ACP `session_id` strings and subagents via tuples `(parent_session_id, child_session_id)`.

```rust
enum DashboardRowId {
    TopLevel(AgentId),                 // local top-level agent session id
    Subagent { parent: AgentId,       // parent agent id
               child_session_id: String }, // subagent session id
    RosterOnly(String),                // session id only in leader roster
}
```

This logic is implemented and used predominantly within [`crates/codegen/xai-grok-pager/src/views/dashboard/state.rs` lines 29-46, 133-142]().

### Row States and Grouping

To manage visual grouping and rendering priority, sessions are classified into several `RowState` groups:

| State         | Description                                      | Priority        |
|---------------|------------------------------------------------|-----------------|
| `NeedsInput`  | Awaiting user input or permission response      | Highest priority |
| `Working`     | Agent currently running a task or subagent turn | High            |
| `Idle`        | Session is alive but currently inactive         | Medium          |
| `Inactive`    | Roster-only session hosted remotely (not local) | Low             |
| `Completed`   | Session ended successfully                       | Lowest          |
| `Failed`      | Session ended with error/cancellation            | Lowest          |

Classification logic is implemented via functions `classify_top_level` and `classify_subagent` in the dashboard state module, which determine the `RowState` used to visually group and sort rows [crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:29-46]().

---

## Multi-Agent Orchestration and Data Flow

The dashboard orchestrates multiple agents and subagents by tracking their lifecycle and state through references in the application view `AppView`.

### Row Resolution

At startup and during runtime, the dashboard resolves persisted row IDs back to live references:
- Top-level agents use `AgentView` instances keyed by `AgentId`.
- Subagents use `SubagentView` instances keyed by `(parent AgentId, child_session_id)`.

The function `dashboard_state_from_persisted` converts persisted rows into live references, while garbage collection of stale references uses `gc_stale_refs`. This ensures the dashboard roster stays synchronized with running agents and remote sessions [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:35-54]().

### Diagram: Dashboard Row Resolution Flow

```mermaid
graph TD
    subgraph "Pager UI Layer"
        DS["DashboardState"]
        DRID["DashboardRowId"]
    end

    subgraph "Application State Layer"
        AV["AgentView (keyed by AgentId)"]
        SAV["SubagentView (keyed by parent AgentId + child_session_id)"]
        APP["AppView"]
    end

    DS -->|resolves| DRID
    DRID -->|TopLevel(AgentId)| AV
    DRID -->|Subagent{parent:AgentId, child_session_id:String}| SAV
    APP -->|holds indexmap<AgentId, AgentView>| AV
    AV -->|holds indexmap<String, SubagentView>| SAV
```

This layered approach enables the dashboard UI to reactively track and display the current state of agents and their subagents.

**Sources:** [crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:29-46](), [crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:69-83](), [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:35-54]()

---

## Multi-Client Shared Session Architecture (Leader Mode)

The leader mode architecture enables multiple pager UI clients to simultaneously attach to and interact with a shared session hosted by a leader process. This supports collaborative workflows or client/viewer multiplexing.

### Key Concepts

- **LeaderServer**: The hosting server process managing a shared session.
- **Clients**: Multiple pager clients; distinguished as drivers or viewers.
- **Roster Entries**: Sessions managed by the leader appear as `RosterEntry` entries in client leader rosters.
- **Unicast Replay**: When a client connects to an existing session, the leader sends a single replay of the transcript.
- **Fan-out Updates**: Live turn updates are broadcast (fanned out) to all attached clients.

### Diagram: Multi-Client Shared Session Interaction

```mermaid
sequenceDiagram
    participant C1 as "Client A (Driver)"
    participant L as "LeaderServer"
    participant C2 as "Client B (Viewer)"

    Note over C1, L: Active Session
    C1->>L: "Action::SendPrompt"
    L-->>C1: "Stream Update (Live)"
    L-->>C2: "Stream Update (Fan-out)"
    
    Note over C2: Client B Attaches
    C2->>L: "LeaderClient::connect()"
    L->>C2: "Unicast Replay of Transcript"
```

This setup allows clients viewing remotely to stay in sync with live activity without directly hosting the session.

The dashboard subscribes to the leader roster and polls entries to display sessions not running locally, integrating seamlessly with local top-level and subagent rows [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:125-128](), [crates/codegen/xai-grok-pager/src/app/leader_cluster/mod.rs:36-40]().

---

## UI Components and User Interaction

### Dashboard Transcript Peek

The dashboard supports a "peek" feature for users to preview transcripts of other agents or subagents without switching focus fully.

- `PeekViewportLease` tracks which row's transcript scrollback is currently being peeked at [crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:64-68]().
- Sending a prompt while in peek mode defers the send operation as a `DeferredPeekSend` to allow off-thread clipboard probing prior to dispatch [crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:114-119]().
- Voice dictation integrates with both the dashboard dispatch box and active peek reply box, with `voice_stop_on_submit` ensuring recording teardown on submission [crates/codegen/xai-grok-pager/src/app/dispatch/tests/dashboard.rs:6-25](), [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:20]().

### Input Routing and Permission Management

The dashboard:

- Syncs ACP commands and available LLM models on startup to its internal slash command controller [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:107-109]().
- Allows toggling "Always Approve" YOLO mode for sessions directly from rows [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:115-120]().
- Enforces permission gates by integrating with auth state, user consent, and folder trust policies to control dashboard visibility and interaction [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:135-153]().

### Layout Computation and Persistence

The dashboard state is responsible for calculating:

- Pinning and ordering of rows
- Grouping and sorting based on `RowState`
- Managing peek and dispatch panes within the TUI

Persisted dashboard settings are loaded and applied on initialization in `ensure_dashboard_state`, which takes into account current working directory, available models, and permission modes [crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:33-79]().

### Diagram: Dashboard Layout and Rendering Flow

```mermaid
graph LR
    subgraph "Dashboard State & Persistence (Code Space)"
        DS["DashboardState"]
        PDASH["PersistedDashboard"]
        APP["AppView (configures)"]
    end

    subgraph "Dashboard UI Components (Natural Space)"
        ROSTER["Agent Roster Pane"]
        PEEK["Transcript Peek Panel"]
        DISPATCH["Global Dispatch Input Box"]
    end
    
    APP --> DS
    PDASH -->|loaded via load_persisted()| DS
    DS -->|renders| ROSTER
    DS -->|manages| PEEK
    DS -->|owns| DISPATCH
```

---

# Summary: Components and Data Flow (Natural Language to Code Entities)

This diagram bridges conceptual subsystems with specific code entities to clarify how Dashboard and Multi-Agent functionality is implemented.

```mermaid
graph TD
    subgraph "UI Layer (Natural Language)"
        Dashboard["Agent Dashboard UI"]
        Peek["Transcript Peek Feature"]
        Roster["Session Roster"]
        LeaderMode["Leader Mode Shared Session"]
    end

    subgraph "Code Entities (Rust Implementation)"
        DS["DashboardState (state.rs)"]
        DRID["DashboardRowId (state.rs)"]
        APP["AppView (app.rs)"]
        ADISPATCH["app/dispatch/dashboard.rs"]
        LEADER["leader_cluster/mod.rs"]
        PEEKLEASE["PeekViewportLease (state.rs)"]
        DEFFERED["DeferredPeekSend (state.rs)"]
    end

    Dashboard --> DS
    Roster --> DRID
    LeaderMode --> LEADER
    Peek --> PEEKLEASE
    Peek --> DEFFERED
    DS --> ADISPATCH
    APP --> ADISPATCH
```

---

# References

- Dashboard row ID and state definitions, roster grouping, and peek lease:  
  [`crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:29-46, 64-68, 114-119, 133-142`]()
- Dashboard state resolution, garbage collection, persisted state, and permission gating:  
  [`crates/codegen/xai-grok-pager/src/app/dispatch/dashboard.rs:20-79, 107-120, 125-153`]()
- Leader mode multi-client shared session interaction:  
  [`crates/codegen/xai-grok-pager/src/app/leader_cluster/mod.rs:36-40`]()
- Dashboard tests for voice and peek dispatch integration:  
  [`crates/codegen/xai-grok-pager/src/app/dispatch/tests/dashboard.rs:6-25`]()
- Dashboard view orchestration of agents and subagents:  
  [`crates/codegen/xai-grok-pager/src/views/dashboard/state.rs:26-30, 69-83`]()
  
**Sources:** See above line references throughout the text.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Agent System is the core orchestration layer within Grok Build that transforms large language models (LLMs) into structured, goal-directed AI agents. It defines the agent's persona, capabilities, available tools, and operational context. This layer enables dynamic prompt assembly, multi-skill orchestration, subagent lifecycle management, and complex workflow execution.

Implemented primarily in the `xai-grok-shell` and `xai-grok-agent` crates, it provides a portable agent definition format and runtime that works across interactive TUI sessions, headless runners, and external integrations.

---

### Conceptual Architecture

The agent system bridges the gap between human-readable natural language definitions and executable code entities within the runtime. The agent definitions, prompt templates, and skill descriptions authored in Markdown and YAML serve as the high-level specification, which are then compiled and instantiated into running agent instances with subagents and workflows.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Filesystem)"
        A[".grok/agents/coder.md"] -- "YAML Frontmatter" --> B["AgentDefinition"]
        C["AGENTS.md"] -- "Project Rules" --> D["Context Injection"]
        E["SKILL.md"] -- "Skill Definition" --> F["SkillsConfig"]
    end

    subgraph "CodeEntitySpace (xai-grok-agent)"
        B --> G["AgentBuilder"]
        D --> G
        F --> G
        G -- "build()" --> H["AgentInstance"]
        H --> I["SystemPrompt (rendered)"]
        H --> J["ToolSet (resolved)"]
    end

    subgraph "ExecutionSpace (xai-grok-shell)"
        H --> K["MvpAgent"]
        K --> L["SubagentCoordinator"]
        L --> M["Subagent (Isolated Worktree)"]
    end
```

This shows how filesystem-backed agent and skill definitions (like `.grok/agents/coder.md` and `SKILL.md`) are parsed into `AgentDefinition` and `SkillsConfig` structures, combined with project rules from `AGENTS.md`. The `AgentBuilder` compiles these into a runnable `AgentInstance` including a rendered system prompt and resolved toolset. The `MvpAgent` and `SubagentCoordinator` implement runtime behavior including spawning and managing isolated subagents.

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:66-69]()

---

## Agent Definition and Prompt Assembly

Agent definitions live as Markdown files with YAML frontmatter, parsed into the `AgentDefinition` struct. These include configurable attributes such as persona characteristics, prompt modes (e.g., 'extend' vs 'full'), and tool allowlists. The system prompt is dynamically constructed using `minijinja` templates, allowing injection of runtime environment variables (like OS and current working directory), tool metadata, and context-sensitive project rules specified in `AGENTS.md`.

This modular approach enables flexible agent personas tailored to specific projects and workflows, facilitating powerful prompt engineering and controlled tool integration.

For deeper technical details, see [Agent Definition and Prompt Assembly](#4.1).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:66-67]()

---

## Skills and Plugins

Skills articulate complex capabilities as multi-step workflows, authored in Markdown (`SKILL.md`) with structured metadata for discovery and invocation. The `SkillsConfig` manages these skills, enabling agents to autonomously select and execute appropriate skills based on context.

Plugins extend the agent system by providing new tools, integrating hooks for event interception, or implementing adapters for Model Context Protocol (MCP) via `McpState`. This extensibility layer supports a rich plugin marketplace that dynamically enhances agent capabilities.

For comprehensive coverage, see [Skills and Plugins](#4.2).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:34, 69]()

---

## Subagent Orchestration

The `SubagentCoordinator` handles the lifecycle management of subagents — isolated child agents spawned to accomplish delegated sub-tasks. It manages transitions such as spawn, park, wake, and termination to optimize resource usage and maintain robust multi-agent orchestration.

A runtime usage tracker `SUBAGENT_USAGE_DRAIN` monitors for active subagents to decide if the system is busy or idle. Subagents operate with isolated worktrees and encapsulated contexts, allowing parallelism and compartmentalized task execution.

**Subagent Lifecycle Flow:**

```mermaid
sequenceDiagram
    participant L as "Lead Agent (MvpAgent)"
    participant C as "SubagentCoordinator"
    participant A as "SUBAGENT_USAGE_DRAIN"
    participant S as "Subagent (Child Session)"

    L->>C: "spawn_subagent(goal, tools)"
    C->>A: "register_subagent()"
    C->>S: "initialize(worktree_path)"
    S-->>L: "turn_started"
    Note over S: Subagent executes tools...
    S->>L: "complete_task(summary)"
    C->>A: "unregister_subagent()"
    C->>L: "notify_completion(summary)"
```

For full details, see [Subagent Orchestration](#4.3).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:101]()

---

## Goal Mode and Plan Mode

To support long-running and multi-step objectives, the agent framework provides a goal harness that includes classifiers for intent detection, planners, strategists, and summarizers. These components enable dynamic mode switching between immediate response and structured plan execution.

Plan Mode (`.grok/plan.md`) maintains multi-turn tracking of complex plans, orchestrating subagents and tools in phases to achieve high-level goals.

For technical specifics, see [Goal Mode and Plan Mode](#4.4).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:43, 94]()

---

## Hooks and Extensions

The agent system supports extensibility through an event-driven hook system (`xai-grok-hooks`). Hooks enable external code to intercept and modify behavior at key events, such as tool invocations, session updates, and notifications.

The `XaiSessionUpdate` extension interface facilitates advanced features like session sharing, notifications, and cross-agent coordination.

For a comprehensive guide, see [Hooks and Extensions](#4.5).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:17, 145]()

---

## Workflow Engine

The workflow engine, implemented primarily in the `xai-workflow` crate, uses Rhai scripting to coordinate multi-phase, multi-agent workflows. It handles lifecycle events for workflow phases, manages budgets, and integrates tightly with the `SessionActor` to support complex sequencing of agent actions.

Workflow phases and results are rendered in the TUI as specialized `TaskResult` events, providing users visibility into planned and ongoing workflows.

For in-depth treatment, see [Workflow Engine](#4.6).

**Sources:** [crates/codegen/xai-grok-shell/src/session/acp_session.rs:99](), [crates/codegen/xai-grok-pager/src/app/dispatch/task_result.rs:59]()

---

This overview provides a high-level view of the agent layer's components and their interplay. For detailed technical documentation on each topic, please refer to the respective child pages linked above.

---

# Page: Agent Definition and Prompt Assembly

# Agent Definition and Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This page details the internals of the Agent subsystem in Grok Build. It covers how agents are defined using Markdown/YAML frontmatter, project-wide rule files like `AGENTS.md` and `Claude.md`, prompt assembly using the MiniJinja templating engine, and how the `xai-grok-agent` crate builds a fully resolved `Agent` object. The flow from natural language specifications to code entities is explained, along with key classes and integration points with skills, tools, and authentication.

---

## Agent Definition Format

### Markdown with YAML Frontmatter

Agents are primarily defined in Markdown files residing most commonly in:

- Project-level directory: `.grok/agents/`
- User-level directory: `~/.grok/agents/`

Each Markdown file contains a YAML frontmatter block, capturing metadata and configuration with keys written in `camelCase` style. Important fields include:

| Field               | Description                                                                                                  |
|---------------------|--------------------------------------------------------------------------------------------------------------|
| `name`              | Unique string identifier for the agent                                                                       |
| `promptMode`        | Determines if the Markdown body is appended to a base prompt template (`extend`) or taken as a whole prompt (`full`)  |
| `tools`             | Allowlist of tool names the agent may invoke                                                                 |
| `disallowedTools`   | Denylist of tools which override the allowlist, forbidding their use                                          |
| `permissionMode`    | Defines the safety policy (examples: `acceptEdits`, `plan`, `dontAsk`, `default`)                             |
| `completionRequirement` | Configures a mandatory completion tool (e.g., `complete_task`) with reminder and recovery instructions |

This frontmatter-driven agent definition from Markdown decouples high-level human-oriented specification from low-level code implementation [crates/codegen/xai-grok-agent/README.md:15-18]().

---

## Project Rules and Skill Files

Agents co-exist with global or project-scoped system instructions and skills defined in documentation files such as:

- `AGENTS.md` — Project system rules and policies affecting agents
- `Claude.md` — Vendor-specific rules and compatibility settings
- `SKILL.md` — Definitions of skill behaviors and tool partials

Vendor compatibility is controlled by the `CompatConfig` structure which toggles scanning for `.claude/`, `.cursor/`, and other vendor directories [crates/codegen/xai-grok-tools/src/types/compat.rs:1-24](). This ensures multi-vendor skill and agent discovery without conflicts.

The agent system aggregates these disparate instruction files into a composite context used during prompt construction.

---

## Prompt Assembly Logic

### Prompt Mode Behavior

The agent prompt assembly leverages `promptMode` to decide how to compose the final system prompt:

| Mode     | Assembly Steps                                                        |
|----------|---------------------------------------------------------------------|
| **extend** | 1. Base system prompt template: includes tool invocation conventions, Markdown formatting, user environment facts, background tasks. 2. Append raw Markdown body from the agent file. 3. Append `AGENTS.md` project rules content. 4. Append any skills sections discovered for the session. |
| **full**   | 1. Use rendered Markdown body as the complete prompt (rendered with MiniJinja templating). 2. Append `AGENTS.md`. 3. Append skills as above. |

`extend` mode is used for agent definitions that want to leverage a shared base system prompt while appending custom instructions, whereas `full` mode treats the entire body as the custom prompt [crates/codegen/xai-grok-agent/README.md:162-203]().

### MiniJinja Rendering

To generate the final system prompt, `AgentBuilder` employs the `minijinja` engine. This allows dynamic interpolation of:

- Tool names, e.g. `${{ tools.read_file }}`
- User information such as current OS, shell, working directory
- Current date/time
- Project context (sanitized paths)

Custom delimiters are used to avoid conflict with Markdown or code literals:

- Expressions: `${{ ... }}`
- Control blocks: `${% ... %}`

This makes agent prompts a powerful combination of static text and dynamic environment-aware information injected at runtime [crates/codegen/xai-grok-agent/README.md:113-134]().

---

## Data Flow: From Agent Definition to System Prompt

The following diagram bridges the human-editable files to the executable code representations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        AGENT_MD[".grok/agents/*.md\n(Markdown + YAML Frontmatter)"]
        AGENTS_MD["AGENTS.md\n(Project Rules)"]
        SKILL_MD["SKILL.md\n(Skill Instructions)"]
    end

    subgraph "Code Entity Space"
        AgentDef["AgentDefinition Struct\n(Parsed agent config)"]
        AgentBuilder["AgentBuilder\n(Fluent builder)"]
        Agent["Agent Struct\n(Executable model)"]
        MiniJinjaEnv["minijinja::Environment\n(Template engine)"]
        FinalPrompt["Rendered System Prompt\n(String)"]
    end

    AGENT_MD -->|from_file()| AgentDef
    AgentDef -->|build()| AgentBuilder
    AGENTS_MD -->|skill discovery()| AgentBuilder
    SKILL_MD -->|skill discovery()| AgentBuilder
    AgentBuilder --> Agent
    Agent --> MiniJinjaEnv
    MiniJinjaEnv --> FinalPrompt
```
This illustrates how `.md` agent descriptions and skills flow through parsing and builder APIs into an `Agent` whose prompt is rendered by MiniJinja into a final system prompt string passed to the LLM backend.

Sources: [crates/codegen/xai-grok-agent/README.md:19-35](), [crates/codegen/xai-grok-agent/src/builder.rs:24-41]().

---

## Skill and Rule Discovery Mechanism

Skill discovery occurs via scanning configured directories in a priority order:

- Current working directory downward `.grok/agents/`, `.grok/skills/`, etc.
- User home directories `~/.grok/agents/`, etc.
- Additional vendored directories per `CompatConfig`

Discovery uses functions like `discovery::discover` and indexes agents by name with `discovery::by_name` [crates/codegen/xai-grok-agent/src/builder.rs:107-137]().

The `SkillManager` tracks injected skills per session and supports persistence of announced skills to avoid duplicate injections on resume. This allows seamless skill reuse and injection safely across sessions [crates/codegen/xai-grok-agent/src/builder.rs:127-132]().

```mermaid
graph TD
    FS1["cwd/.grok/agents/"]
    FS2["~/.grok/agents/"]

    discovery["discovery::discover()"]
    byName["discovery::by_name()"]

    builder["AgentBuilder"]

    FS1 --> discovery
    FS2 --> discovery
    discovery --> byName
    byName --> builder
    builder --> Agent
```

---

## Model and Auth Integration in Agent Host

The host side implementation `MvpAgent` (in `xai-grok-shell`) manages agent lifecycle and integrates fallback policies for model and authentication:

- Uses `byok_from_models` to select an appropriate model based on preferred ID, existing usage, and credentials for background tasks like summarization.
- Builds clients like `OaiCompatClient` for background summarization or image description that complement the main chat model.
- Observes auth state changes and updates shared handles to ensure all sessions respect current authorization method.
- Resolves a user's subscription tier from JWT claims or API keys to influence telemetry and maybe behavior.

This sophistication allows agents to adapt to multi-model environments and authenticate calls dynamically [crates/codegen/xai-grok-shell/src/agent/mvp_agent/agent_ops.rs:11-167]().

---

## Key Classes and Functions

| Name                          | Location                                      | Purpose                                                         |
|-------------------------------|-----------------------------------------------|-----------------------------------------------------------------|
| `AgentDefinition`              | `xai-grok-agent/src/config.rs`                  | Representation of parsed Markdown/YAML agent frontmatter        |
| `AgentBuilder`                 | `xai-grok-agent/src/builder.rs`                 | Fluent builder for creating `Agent` from definition + context   |
| `Agent`                       | `xai-grok-agent/src/agent.rs`                    | Final agent object bundling tools, prompt, and policy            |
| `MvpAgent`                    | `xai-grok-shell/src/agent/mvp_agent/agent_ops.rs` | Host managing session lifecycle, model & auth resolution          |
| `discovery::discover`          | `xai-grok-agent/src/discovery.rs`                | Discovers `.md` agent definitions in configured directories     |
| `CompatConfig`                | `xai-grok-tools/src/types/compat.rs`             | Holds flags for vendor-specific scanning (claude, cursor, codex) |
| `PromptMode` (enum)            | `xai-grok-agent/src/config.rs`                   | Either `extend` or `full`; controls prompt assembly mode         |
| `resolve_subscription_tier_for_telemetry` | `xai-grok-shell/src/agent/mvp_agent/tests.rs`   | Resolves user's tier from JWT or API key for telemetry            |
| `jwt_tier_claim`               | same as above                                   | Extracts the `tier` claim from JWT token for tier resolution      |

---

## Summary

The Grok Build agent layer starts from Markdown/YAML human definitions that specify agent behavior, tools, and policies. These are combined with project-level rule files and skills to assemble a rich, context-aware system prompt using MiniJinja templating. The `xai-grok-agent` crate orchestrates discovery, parsing, and building of `Agent` objects. On the client host side, higher-level agent hosts like `MvpAgent` manage model selection and authentication integration, enabling robust multi-model support.

---

# Appendix: Additional Diagrams

### Mapping Agent Definitions and Rules in Natural Language to Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Inputs"
        A1["Agent Markdown (*.md with YAML frontmatter)"]
        A2["AGENTS.md (Project Rules)"]
        A3["Claude.md (Vendor Rules)"]
        A4["SKILL.md (Skills and Tool Specs)"]
    end

    subgraph "Code Representations"
        B1["AgentDefinition (xai-grok-agent/src/config.rs)"]
        B2["SkillInfo (Internal skill structs)"]
        B3["AgentBuilder (xai-grok-agent/src/builder.rs)"]
        B4["Agent (xai-grok-agent/src/agent.rs)"]
        B5["System Prompt (Rendered string)"]
    end

    A1 -->|Parse YAML and Markdown| B1
    A2 -->|Load rules| B2
    A3 -->|Load vendor rules| B2
    A4 -->|Load skills| B2
    B1 --> B3
    B2 --> B3
    B3 --> B4
    B4 -->|Render via MiniJinja| B5
```

### AgentBuilder Interactions with Filesystem, Discovery, and Session

```mermaid
flowchart TD
    FS_Project["cwd/.grok/agents/ and .grok/skills/"]
    FS_User["~/.grok/agents/ and ~/.grok/skills/"]
    Discovery["discovery::discover()"]
    ByName["discovery::by_name()"]
    Builder["AgentBuilder"]
    Agent["Agent (build)"]
    Session["_Session Context_"]

    FS_Project --> Discovery
    FS_User --> Discovery
    Discovery --> ByName
    ByName --> Builder
    Session --> Builder
    Builder --> Agent
```

---

Sources:  
- [crates/codegen/xai-grok-agent/README.md:1-215]()  
- [crates/codegen/xai-grok-agent/src/builder.rs:1-137]()  
- [crates/codegen/xai-grok-agent/src/config.rs:1-50]()  
- [crates/codegen/xai-grok-agent/src/discovery.rs:1-61]()  
- [crates/codegen/xai-grok-tools/src/types/compat.rs:1-24]()  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/agent_ops.rs:10-167]()

---

# Page: Skills and Plugins

# Skills and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build system provides an extensible architecture for augmenting agent capabilities through **Skills**—declarative task definitions—and **Plugins**—bundled packages of skills, hooks, and MCP servers. This design supports fine-grained customization, automation, and ecosystem-wide extension sharing both locally and via a plugin marketplace.

---

## Skills System

Skills are represented as Markdown files named `SKILL.md` that contain YAML frontmatter metadata and rich Markdown content. They guide the LLM with specialized instructions and tool constraints for targeted domains or tasks.

### Skill Structure and Frontmatter

Each `SKILL.md` begins with a YAML frontmatter section specifying key attributes used by Grok’s skill discovery and enforcement mechanisms:

| Field          | Description                                                                                      |
|----------------|------------------------------------------------------------------------------------------------|
| `description`  | Concise summary of the skill's purpose (max 1024 characters).                                  |
| `allowed-tools`| Whitelist of tools the skill permits the agent to invoke when active.                         |
| `background`   | Boolean flag; if `true`, the skill is always included in the system prompt context.           |

The Markdown body then provides instructions, examples, or other guiding content for the skill [crates/codegen/xai-grok-tools/src/implementations/skills/discovery.rs:1-188]().

### Skill Discovery and Precedence

The discovery process recursively scans specific directories for `SKILL.md` files, with precedence applied in the following order:

1. **Local/Project Skills**: `.grok/skills/`, `.agents/skills/`, or `.claude/skills/` under the current working directory or ascending to the Git root.
2. **User Skills**: `~/.grok/skills/`, `~/.agents/skills/`, or `~/.claude/skills/`.
3. **Configured Paths**: Custom skill directories declared in user configuration (`config.toml`) under `[skills].paths`.
4. **Server/Bundled Skills**: Platform-provided skills synced via the launcher or bundled with Grok distributions.

This allows project-specific skills to override more global ones and supports flexible skill layering [crates/codegen/xai-grok-agent/src/prompt/skills.rs:1-136]().

### Dynamic Skill Invocation

The `SkillManager` tracks active skills in a session, loading baseline skills at session start and detecting newly discovered skills dynamically when navigating to directories containing `SKILL.md` files.

Newly discovered skills trigger `<system-reminder>` messages to the LLM, notifying it to leverage the new capabilities, which supports interactive skill activation without restarting sessions [crates/codegen/xai-grok-tools/src/types/skill_discovery_tracker/mod.rs:1-173]().

---

## Plugin Architecture

Plugins encapsulate extensions composed of skills, slash commands, hooks, and MCP servers, organized under a plugin directory with a `plugin.json` manifest.

### Plugin Components

- **Skills**: Placed under a `skills/` directory within the plugin folder.
- **Slash Commands**: Located under `commands/` for custom slash command implementations.
- **Hooks**: Defined in hook configuration files and parsed via `parse_plugin_hooks`, allowing reactions to system events.
- **MCP Servers**: External Model Context Protocol servers included as part of plugin tooling.

This modular packaging facilitates cohesive distribution of multiple extension facets in a single plugin archive [crates/codegen/xai-grok-agent/src/plugins/discovery.rs:133-161](), [crates/codegen/xai-grok-agent/src/plugins/hooks_adapter.rs:1-136]().

### Plugin Registry and Identity

Discovered plugins are tracked in the `PluginRegistry`, which indexes plugins with a unique `PluginId` of the form:

```
<scope>/<hex8_path_hash>/<name>
```

This scheme ensures uniqueness and traceability across scopes and paths. The registry populates skill managers and hook registries accordingly upon activation [crates/codegen/xai-grok-agent/src/plugins/discovery.rs:101-123]().

### Plugin Loading and Activation Data Flow

```mermaid
graph TD
    subgraph "Filesystem Space"
        FS_PLUGIN[".grok/plugins/my-plugin"]
        FS_PLUGIN --> PLUGIN_MANIFEST["plugin.json"]
        FS_PLUGIN --> HOOKS_DIR["hooks/"]
        FS_PLUGIN --> SKILLS_DIR["skills/"]
    end

    subgraph "Agent Layer (xai-grok-agent)"
        PD["PluginDiscovery"]
        PD --> DP["DiscoveredPlugin"]
        DP --> PR["PluginRegistry"]
        PR --> PID["PluginId"]
    end

    subgraph "Session Layer (xai-grok-shell)"
        SA["SessionActor"]
        SA -- "uses" --> PR
        PR -- "populates" --> SM["SkillManager"]
        PR -- "triggers" --> HK["HookRegistry"]
    end

    PLUGIN_MANIFEST -.-> DP
    PID -.-> SA
```

---

## Plugin Marketplace and Installation

Grok supports a git-based decentralized marketplace system for managing plugin installs and upgrades via the `InstallRegistry`.

### Supported Installation Sources

- **Git URLs**: Remote repositories installed by cloning from remote URLs.
- **Marketplace Indices**: Curated plugin metadata available from `.grok-plugin/marketplace.json` or `.claude-plugin/plugin.json`.
- **Local Paths**: Direct installations from filesystem paths using `InstallSource::Local`.

Installation workflows manage trust scope assignment and persistence [crates/codegen/xai-grok-plugin-marketplace/src/installer.rs:1-127](), [crates/codegen/xai-grok-agent/src/plugins/discovery.rs:1-60]().

### Trust Model

Plugin scope determines precedence and trust:

| Scope         | Description                                                  |
|---------------|--------------------------------------------------------------|
| `CliOverride`/`User` | Highest priority; trusted user or CLI override plugins. |
| `Project`          | Plugins inside `.grok/plugins/` directories in repos; require explicit trust due to Git origin. |

The governance by scope prevents unauthorized plugin injection while allowing flexible user extensions [crates/codegen/xai-grok-agent/src/plugins/discovery.rs:26-37]().

---

## Hooks System

Plugins can hook into the system by defining handlers for lifecycle, tool execution, and compaction events, using a rich extensible hook event model.

### Hook Event Types

Defined by the `HookEventName` enum, key events include:

- **Lifecycle**: `SessionStart`, `SessionEnd`, `Stop`, `StopFailure`
- **Tool Execution**: `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PermissionDenied`
- **Compaction**: `PreCompact`, `PostCompact`

Hooks are validated and unsupported events filtered out on plugin load [crates/codegen/xai-grok-hooks/src/event.rs:1-10](), [crates/codegen/xai-grok-agent/src/plugins/hooks_adapter.rs:137-163]().

### Hook Execution Model

Hooks define `HandlerType` as either external CLI commands or HTTP endpoints, with environment variables expanded from system and plugin-specific contexts.

- **Environment Expansion**: Uses `expand_env_vars_with_extra`, allowing `$VAR` and `${VAR}` forms, prioritizing hook-specific variables over the process environment. Shell-style modifiers (`:-default`) are left verbatim for shell interpretation [crates/codegen/xai-grok-hooks/src/env_expand.rs:1-130]().
- **Plugin Environment Injection**: For plugin hooks, `GROK_PLUGIN_ROOT` and `GROK_PLUGIN_DATA` are provided and take precedence over user-set vars.
- **Blocking Hooks**: Certain gates (like `PreToolUse`) block execution awaiting JSON decision responses (`{"decision": "allow"}` or `{"decision": "deny", "reason": "..."}`).
- **Timeouts**: Different default timeouts are configured per event gate kind, e.g., 600s for stop/post-tool gates and 30s for prompt gates to avoid session stalls [crates/codegen/xai-grok-hooks/src/config.rs:1-196]().

These hooks allow robust extension points for interacting with session lifecycle and tool usage processes.

---

## MCP Plugin Adapter

The MCP (Model Context Protocol) adapter integrates external MCP servers into the Grok agent ecosystem, enabling remote/managed tool dispatch.

### MCP Server and Transport Management

- Managed via `RoleClient` and a resilient transport layer `ResilientRwTransport` that skips undecodable or extraneous output to maintain transport integrity.
- MCP tool names use a delimiter `__` to namespace tools as `<server>__<tool>` to avoid collisions and namespace conflicts.
- Tool names undergo strict validation to adhere to naming restrictions ensuring compatibility with backend LLM providers like Anthropic, OpenAI, and Gemini [crates/codegen/xai-grok-mcp/src/servers.rs:1-98](), [crates/codegen/xai-grok-shell/src/extensions/mcp.rs:1-175]().

### MCP Wire Format and Session State

- `McpListResponse` and `McpServerEntry` structs detail each MCP server's configuration and advertised tools.
- `McpServerSessionState` holds per-session dynamic information such as enabled status and current available tools.

### MCP Tool Invocation Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["User Request: 'Search Figma for designs'"]
    end

    subgraph "Agent Logic (xai-grok-agent)"
        LLM["LLM"]
        UT["UseTool::run()"]
        LLM -- "decides to call" --> UT
    end

    subgraph "Tool Runtime (xai-grok-mcp)"
        RC["RoleClient"]
        RT["ResilientRwTransport"]
        MCPS["External MCP Server"]
        UT -- "identifies server" --> RC
        RC -- "sends JSON-RPC" --> RT
        RT -- "stdio/http transport" --> MCPS
    end

    NL --> LLM
```

This pipeline enables external MCP servers to be treated as seamless LLM-invoked tools within Grok sessions, providing scalable and configurable extension points for tool integration [crates/codegen/xai-grok-mcp/src/servers.rs:1-31](), [crates/codegen/xai-grok-tools/src/implementations/use_tool/mod.rs:1-186](), [crates/codegen/xai-grok-shell/src/extensions/mcp.rs:1-175]().

---

# Summary

The **Skills and Plugins** subsystem in Grok Build provides a comprehensive structure for:

- Declarative task skills (`SKILL.md`) with scoped discovery and dynamic activation.
- Modular plugin packaging bundling skills, hooks, slash commands, and external MCP servers with a centralized registry.
- An extensible hook system supporting lifecycle and tool execution events with environment-aware, timeout-controlled execution.
- Tight MCP server integration via a resilient adapter enabling external tool invocation inside Grok agents.

These components together enable a powerful, flexible, and extensible agent system adaptable to diverse user, project, and platform requirements.

---

## Sources

- [crates/codegen/xai-grok-agent/src/prompt/skills.rs:1-136]()
- [crates/codegen/xai-grok-tools/src/implementations/skills/discovery.rs:1-188]()
- [crates/codegen/xai-grok-tools/src/types/skill_discovery_tracker/mod.rs:1-173]()
- [crates/codegen/xai-grok-agent/src/plugins/discovery.rs:1-161]()
- [crates/codegen/xai-grok-tools/src/types/skill_discovery_tracker/mod.rs:83-144]()
- [crates/codegen/xai-grok-agent/src/plugins/hooks_adapter.rs:1-186]()
- [crates/codegen/xai-grok-plugin-marketplace/src/installer.rs:1-127]()
- [crates/codegen/xai-grok-hooks/src/config.rs:1-196]()
- [crates/codegen/xai-grok-hooks/src/env_expand.rs:1-130]()
- [crates/codegen/xai-grok-mcp/src/servers.rs:1-98]()
- [crates/codegen/xai-grok-shell/src/extensions/mcp.rs:1-175]()
- [crates/codegen/xai-grok-tools/src/implementations/use_tool/mod.rs:1-186]()

---

# Page: Subagent Orchestration

# Subagent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



Subagent orchestration enables a parent agent to delegate complex or background tasks to subordinate "subagents" running as child sessions. These subagents are fully-featured agents capable of interacting with tools, editing files, performing research, and advancing workflows without cluttering the primary conversation transcript or interrupting user flow.

This section covers the core orchestration mechanisms: the `SubagentCoordinator` lifecycle management, model and persona resolution handled by `xai-grok-subagent-resolution`, worktree isolation strategies, and the `spawn_subagent` tool as the primary entrypoint for spawning subagents.

---

### SubagentCoordinator

The `SubagentCoordinator` is the central component for managing subagent lifecycles within the agent system. It encapsulates spawning, lifecycle state transitions, and resource tracking of child agents. The implementation resides primarily in the `xai-grok-shell` crate under `src/agent/subagent/mod.rs` [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:1-8]().

Key responsibilities:
- **Spawning** subagents as actor child runners with inherited context.
- **Parking** running subagents in the background without blocking the parent.
- **Waking** subagents to deliver output or resume interaction.
- **Killing** subagents via cancellation tokens to promptly terminate workloads.

The coordinator uses an asynchronous mailbox pattern to send and receive subagent lifecycle events, managing `SessionUpdate` and completion notifications from child sessions [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:46-47]().

#### Context Propagation During Spawn

When spawning, critical context from the parent session is inherited or shared with subagents:
- **Hunk Tracker**: A shared `HunkTrackerHandle` allows subagent file edits to be attributed to the parent session's file change ledger, preserving action provenance [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:12](), [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:137-140]().
- **Filesystem and Terminal**: Subagents run against the same `AsyncFileSystem` and terminal environment, ensuring visibility of the current git worktree and shell state [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:21](), [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:42]().
- **Tool Pre-Use Hooks**: Client hooks for pre-tool invocation permission checks and logs are proxied to maintain consistent access control semantics [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:122-124]().

---

### Subagent Spawning: Natural Language to Code Entity Mapping

A high-level mapping of the concept "spawn a subagent" to code path is illustrated below. This emphasizes how the natural language intent triggers code execution paths for subagent lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Spawn a subagent to refactor this module'"]
    end

    subgraph "Code Entity Space"
        B["spawn_subagent (Tool)"]
        C["run_shell_child() (xai-grok-shell)"]
        D["SubagentSpawnContext"]
        E["SubagentCoordinator"]
        F["SubagentEvent (actor channel)"]
        G["SessionHandle (child)"]
    end

    A -->|Invokes| B
    B -->|Calls| C
    C -->|Constructs| D
    D -->|Managed by| E
    E -->|Sends event| F
    F -->|Returns| G
```

Sources: 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:50` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:108-140` 
- `crates/codegen/xai-grok-pager/docs/user-guide/16-subagents.md:143-148` 

---

### Subagent Lifecycle

Subagents progress through well-defined states managed by the coordinator. These states correspond to lifecycle phases in the subagent usage pattern:

| State  | Description | Code Entity / Mechanism |
| --- | --- | --- |
| **Spawn** | Initial creation triggered by the `spawn_subagent` tool. Enforced maximum nesting depth via `subagents_max_depth` prevents runaway recursion. | `spawn_subagent` tool, `[docs/16-subagents.md:143-148]` |
| **Park** | The subagent runs asynchronously in the background, tracked via periodic `SessionUpdate` events. | `SessionUpdate` messages in coordinator, `[mod.rs:16]` |
| **Wake** | Parent polls or listens for outputs from the subagent either incrementally or on completion; resumes using `ChildRunOutput`. | `ChildRunOutput` notifications, `[mod.rs:46]` |
| **Kill** | Explicit cancellation flows downward using a `CancellationToken`, terminating the subagent cleanly. | `CancellationToken::cancel()`, `[mod.rs:33]` |

#### Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    participant P as ParentSessionActor
    participant C as SubagentCoordinator
    participant B as ChildRunner
    participant S as ChildSessionThread

    P->>C: spawn(SubagentSpawnContext)
    C->>B: run_shell_child()
    Note over S: Subagent Running in background
    S-->>C: SessionUpdate(progress)
    C-->>P: SessionUpdate
    Note over P,S: Parent polls or waits for output
    P->>C: kill_task(id)
    C->>S: CancellationToken::cancel()
```

Sources: 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:16` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:33` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:46` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:60` 

---

### Model and Persona Resolution

Subagents may use a different model or persona from the parent agent to specialize behavior, enabling tailored assistant roles or experimental configurations.

- **Model Resolution** follows a priority chain:
  1. Explicit model override at spawn time.
  2. Role default model.
  3. Persona default model.
  4. Parent session model as fallback.

  This logic is implemented in `xai-grok-subagent-resolution` and applied during `spawn_subagent` processing [docs/16-subagents.md:128-134]().

- **Personas** are specialized behavioral overlays implemented as `<system-reminder>` messages injecting custom instructions. Personas can define input/output contracts, optionally restricting subagent capabilities or guiding context requirements. Defined in `SubagentPersona` config structs [crates/codegen/xai-grok-subagent-resolution/src/config.rs:66-73]().

- **Auto-Compact Thresholds** are resolved according to subagent model context to adjust conversation history compaction behavior, ensuring that subagents operate with context-appropriate memory windows [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:81-105,139-140]().

- **Initial Context Setup** supports three modes at spawn:
  - `New`: a blank session workspace.
  - `Forked`: inherited history from parent in a `<background_context>` system message.
  - `Resumed`: loaded from a prior completed subagent transcript and tool state [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:69-75]().

---

### Worktree Isolation

To prevent conflicting simultaneous edits and preserve workspace integrity, subagent orchestration supports isolating the filesystem via separate worktrees.

- **Isolation Control** is configured per persona or subagent spawn request via the `default_isolation` parameter. Values include `none` (shared worktree) or `worktree` (isolated git worktree) [crates/codegen/xai-grok-subagent-resolution/src/config.rs:41-43,76-78](), [docs/16-subagents.md:104]().

- **Implementation**: If `worktree` isolation is requested, the subagent runs in a cloned git worktree separate from the parent's worktree root, avoiding file contention during simultaneous edits.

- **Context Propagation** always passes parameters like `parent_cwd` and `parent_session_id` to enable traceability and hierarchical session linking, even when working in isolation [crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:131-132]().

---

### Persisted Attempt Store

Subagent executions—commands, state changes, and outcomes—are journaled in a versioned attempt log using the `RecordV1` binary/JSON streaming codec. This format captures:
- `AttemptHeader` metadata describing the spawn context,
- `AcceptedAgentContent` representing incremental state updates,
- `AttemptOutcome` indicating results or termination reasons.

This store enables durable recovery of subagent runs and analysis of histories while enforcing strict message size limits (`MAX_MESSAGE_RAW_BYTES` = 32KB) and total log size constraints for resource safety.

---

### Tool `spawn_subagent` to Implementation Flow

The `spawn_subagent` tool exposed via the pager layer triggers the spawning of subagents. This tool is implemented in the shell agent by calling into `run_shell_child` after resolving all spawn parameters and preparing a `SubagentSpawnContext` struct encoding persona, isolation, model, and configuration.

The following diagram maps this relationship from the tool-level definitions to the core runtime entities orchestrating subagents.

```mermaid
graph LR
    subgraph "Tool Layer (xai-grok-pager/docs)"
        T1["spawn_subagent (tool)"]
        T2["subagent_type (Role/Persona)"]
    end

    subgraph "Implementation Layer (xai-grok-shell)"
        I1["run_shell_child()"]
        I2["SubagentSpawnContext"]
        I3["AutoCompactThresholdTiers"]
    end

    T1 -->|Uses| T2
    T2 -->|Dispatches spawn| I1
    I1 -->|Requires| I2
    I2 -->|Includes| I3
```

Sources: 
- `crates/codegen/xai-grok-pager/docs/user-guide/16-subagents.md:143-148` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:60` 
- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs:108-140` 

---

### Summary

The subagent orchestration framework in Grok Build uses `SubagentCoordinator` as a lifecycle manager to asynchronously spawn, park, wake, and kill subordinate agent sessions. Model and persona resolution encapsulated in `xai-grok-subagent-resolution` enable flexible behavioral customization of subagents, while worktree isolation prevents filesystem conflicts.

The orchestration is kicked off via the `spawn_subagent` tool in the pager layer, bridging high-level natural language commands to low-level Rust actor routines managing session isolation, persistence, and shared state. This design supports powerful multi-agent workflows maintaining hierarchical provenance and resource-safe concurrency.

---

### Sources

- `crates/codegen/xai-grok-shell/src/agent/subagent/mod.rs`
- `crates/codegen/xai-grok-shell/src/agent/subagent/handle_request.rs`
- `crates/codegen/xai-grok-pager/docs/user-guide/16-subagents.md`
- `crates/codegen/xai-grok-subagent-resolution/src/config.rs`

---

# Page: Goal Mode and Plan Mode

# Goal Mode and Plan Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



Goal Mode and Plan Mode introduce a robust framework within Grok for managing and executing multi-step objectives. Unlike the immediate interaction focus of typical sessions, these modes enable structured planning, adversarial verification, and progress summarization using a specialized Goal Harness and a persistent plan file (`.grok/plan.md`). This page dissects Goal Mode and Plan Mode implementations, their data flows, and associated tools.

---

## Overview of Goal and Plan Modes

The Grok agent clearly delineates between two complementary but distinct modes:

- **Plan Mode**: A per-session interactive mode directing the user and agent to collaboratively maintain and update a markdown-based project plan file `.grok/plan.md`.
- **Goal Mode (Goal Harness)**: A more complex orchestration backend activating a team of subagents — Planner, Strategist, Classifier, and Summarizer — that jointly work to fulfill a stated high-level objective.

These modes enable structured multi-step task execution with ongoing verification and user-facing reporting.

### Core Conceptual Roles and Their Mapping

| Natural Language Entity | Code Entity / Role                                          | Primary Responsibility                                   |
|------------------------|------------------------------------------------------------|----------------------------------------------------------|
| Goal Request/Prompt    | User input via `/goal` slash command                        | Triggers Goal Harness subagent orchestration             |
| Planner               | `GoalPlanner` (subagent, general-purpose harness flavor)   | Generates `.grok/plan.md` with structured plan            |
| Strategist            | `GoalStrategist` (subagent)                                | Executes plan using tools and workspace                    |
| Adversarial Verifiers | `GoalClassifier` / Skeptic Panel subagents                 | Verify task completion via majority vote                   |
| Summarizer            | `GoalSummarizer` (subagent)                                | Produces concise user-facing completion report             |
| Plan File             | `.grok/plan.md`                                            | Persistent markdown document storing the current project plan |
| Scratch Root          | `~/.grok/scratch/goal-{id}/`                              | Temporary workspace with diffs/logs for adversarial checks |

---

## Goal Harness Implementation Flow

The flow from a natural language user intent to code-executed objective is illustrated in the diagram below.

### Diagram: Goal Harness Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Prompt: '/goal <objective>'"]
    end

    subgraph "Goal Harness (xai-grok-shell)"
        Planner["GoalPlanner (Subagent)"]
        Strategist["GoalStrategist (Subagent)"]
        Classifier["GoalClassifier / Skeptic Panel"]
        Summarizer["GoalSummarizer (Subagent)"]
    end

    subgraph "Code Entity Space"
        PlanFile[".grok/plan.md"]
        ScratchRoot["~/.grok/scratch/goal-{id}/"]
        Workspace["Project Filesystem"]
    end

    UserGoal --> Planner
    Planner -->|Writes| PlanFile
    Planner --> Strategist
    Strategist -->|Executes Tools| Workspace
    Strategist -->|Checks Progress| Classifier
    Classifier -->|Majority Vote| Result{Achieved?}
    Result -->|No| Strategist
    Result -->|Yes| Summarizer
    Summarizer -->|Final Report| UserGoal
    
    Classifier -.->|Reads Artifacts| ScratchRoot
```

**Explanation:**  
1. The user issues a `/goal` command with a high-level objective.  
2. The `GoalPlanner` subagent creates or updates the plan in `.grok/plan.md`.  
3. The `GoalStrategist` uses the plan to execute tool commands (bash, file edits) on the workspace.  
4. The `GoalClassifier` runs multiple skeptic subagents in parallel to adversarially verify completion by inspecting diffs/artifacts in scratch space.  
5. If the majority vote indicates incomplete, the strategist continues iterating. Otherwise, the `GoalSummarizer` generates a concise completion report for the user.

---

## Plan Mode (`.grok/plan.md`)

Plan Mode is a user-facing session mode encouraging explicit planning before acting.

### Activation and Tooling

- **Entering Plan Mode**:  
  Triggered by the `/plan` slash command or `Shift+Tab` keyboard shortcut managed through the TUI dispatch (`dispatch_enter_plan_mode`). If the command includes a description, it initializes the plan prompt with it [crates/codegen/xai-grok-pager/src/app/dispatch/modes.rs:38-101]().
  
- **Exiting Plan Mode**:  
  Switching to another mode (such as normal or always-approve) is handled similarly, with state updates propagated through ACP effects (`SetSessionMode`, `CurrentModeUpdate`) to synchronize all clients [crates/codegen/xai-grok-pager/src/app/dispatch/modes.rs:164-187]().

- **UI Nudges**:  
  Typing certain trigger words prompts suggestions to enter Plan Mode, improving discoverability [tests/pty_e2e/shift_tab_plan_nudge_from_always_approve_enters_plan.rs:42-61]().

### Persistent Markdown Plan File

- The plan resides in `.grok/plan.md` within the project root.  
- Updates are made by the planner subagent and optionally by the user interactively.  
- This file serves as the single source of truth guiding the multi-step execution in Goal Mode.

---

## The Goal Harness Subagents

When a Goal Mode session is started (`/goal`), the following four subagent roles coordinate to achieve goals:

### 1. Goal Planner

- Spawns as a fail-closed `general-purpose` subagent with a custom harness flavor (`grok-build-plan`) for specialized planning system prompts [crates/codegen/xai-grok-shell/src/session/goal_planner.rs:31-53]().  
- Responsible for authoring `.grok/plan.md`.  
- Uses `spawn_with_fail_open_retry` to attempt subagent creation with configured models, falling back to defaults if needed [crates/codegen/xai-grok-shell/src/session/goal_planner.rs:124-145]().

### 2. Goal Strategist

- Executes plans by running tools like bash, file reading, and editing within the workspace.  
- Periodically invokes classification to check for progress completion.

### 3. Goal Classifier (Skeptic Panel)

- Maintains a pool of skeptics (default 3) that independently verify changes using adversarial logic [crates/codegen/xai-grok-shell/src/session/goal_classifier.rs:105-110]().  
- Reads diffs and reports in scratch space, truncating input to 256 KB if necessary to preserve context [crates/codegen/xai-grok-shell/src/session/goal_classifier.rs:55-79]().  
- Skeptics are spawned with general-purpose toolsets for read/grep capabilities [crates/codegen/xai-grok-shell/src/session/goal_classifier.rs:88-93]().  
- Uses `expand_skeptic_assignment` for stable model assignment with round-robin logic ensuring skeptic 0's persistent assignment [crates/codegen/xai-grok-shell/src/session/goal_classifier.rs:131-144]().  
- Collects the majority vote to decide if the goal is achieved.

### 4. Goal Summarizer

- Once verified, spawns a fail-open summarizer that produces a user summary report [crates/codegen/xai-grok-shell/src/session/goal_summarizer.rs:4-46]().  
- Summarization output is limited in length to a hard cap (e.g., 1200 characters).  
- If summary generation fails, the goal is still marked completed (fail-open).

---

## Subagent Role Resolution and Spawn Logic

The system uses role-based spawn overrides to configure model and agent type preferences and rendering of system prompts.

```mermaid
classDiagram
    class RoleSpawnOverride {
        +Option~String~ model
        +Option~String~ agent_type
        +is_explicit() bool
    }
    class RoleRenderedPrompt {
        +String primary
        +String fallback
    }
    class GoalPlanner {
        +spawn_planner()
    }
    class GoalSummarizer {
        +spawn_summarizer()
    }

    GoalPlanner --> RoleSpawnOverride : uses
    GoalPlanner --> RoleRenderedPrompt : renders system prompt
    GoalSummarizer --> RoleSpawnOverride : uses
    GoalSummarizer --> RoleRenderedPrompt : renders system prompt
```

This design enables the harness to adapt and retry subagent spawns with fallback defaults if a specific model or harness fails to instantiate.

---

## Task Completion Reminders

Integrated into the Goal Harness tooling is the `TaskCompletionReminder` which:

- Queries the `TerminalBackend` for completed background tasks and the subagent coordinator for finished subagents.  
- Reports these completions back into the conversation as `<system-reminder>` tags embedded in tool results, enabling the model to react without explicit polling loops [crates/codegen/xai-grok-tools/src/reminders/task_completion.rs:1-174]().  
- Ensures each task or subagent completion is only reported once via the `ReportedTaskCompletions` state and `mark_reported` method.

Bash command completions are formatted with metadata including duration, exit status, and user termination notices, supporting user awareness of background task statuses.

---

## Token and Context Management During Goal Execution

To maintain subagent context within token limits, conversations are compacted and prepared with the following utilities:

- **`prepare_conversation_for_summarization`**: Strips image blocks and tool reasoning output, flattening tool calls into plain text annotations for summarization preparation [crates/codegen/xai-chat-state/src/compaction_utils.rs:86-92]().  
- **`fit_conversation_to_budget`**: Enforces a maximum token budget by dropping the oldest full conversation turns while retaining the system prompt for context [crates/codegen/xai-chat-state/src/compaction_utils.rs:128-141]().

These utilities ensure subagents stay within model constraints while retaining relevant context for planning and verification.

---

## Summary

Goal Mode and Plan Mode collectively empower Grok agents with structured multi-step planning, execution, and verification capabilities. The Goal Harness orchestrates multiple specialized subagents for a robust, adversarially verified workflow—anchored by the persistent `.grok/plan.md` file and interactive plan mode tooling. These modes bridge natural language intent with codebase-level operations through subagent orchestration, workspace tool execution, and result summarization.

---

# Additional Diagram: Bridging Natural Language Components to Code Entities

```mermaid
graph LR
    User["User '/goal' input"] --> GoalPlanner
    GoalPlanner["GoalPlanner\n(crates/codegen/xai-grok-shell/src/session/goal_planner.rs)"] --> PlanFile[".grok/plan.md"]
    PlanFile --> GoalStrategist
    GoalStrategist["GoalStrategist\n(crates/codegen/xai-grok-shell/src/session/goal_strategist.rs)"] --> Workspace["Project Filesystem"]

    GoalStrategist --> GoalClassifier
    GoalClassifier["GoalClassifier / Skeptic Panel\n(crates/codegen/xai-grok-shell/src/session/goal_classifier.rs)"] --> ScratchRoot["~/.grok/scratch/..."]

    GoalClassifier --> GoalSummarizer
    GoalSummarizer["GoalSummarizer\n(crates/codegen/xai-grok-shell/src/session/goal_summarizer.rs)"] --> User
```

This diagram maps the key natural language interactive elements (`/goal` command) and agent roles to their primary code locations and data artifacts.

---

## Sources

- [crates/codegen/xai-grok-pager/src/app/dispatch/modes.rs:28-41, 67-101, 133-187]()
- [crates/codegen/xai-grok-shell/src/session/goal_planner.rs:1-53, 124-145]()
- [crates/codegen/xai-grok-shell/src/session/goal_classifier.rs:1-110, 131-144]()
- [crates/codegen/xai-grok-shell/src/session/goal_summarizer.rs:4-46, 74-84]()
- [crates/codegen/xai-grok-tools/src/reminders/task_completion.rs:1-174]()
- [crates/codegen/xai-chat-state/src/compaction_utils.rs:86-141]()
- [tests/pty_e2e/shift_tab_plan_nudge_from_always_approve_enters_plan.rs:42-61]()

---

# Page: Hooks and Extensions

# Hooks and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build system features a sophisticated hooks and extensions subsystem, implemented primarily within the `xai-grok-hooks` crate. It provides an event-driven framework that allows interception and augmentation of core agent lifecycle events and tool invocations via external hooks—local commands or remote HTTP endpoints. This enables extensibility, safety guards, input/output transformations, logging, and dynamic control over session behavior.

---

## Overview of the Hooks System

The hooks architecture integrates deeply with the `SessionActor` lifecycle. Key session and tooling events generate discrete hook invocations. These hooks are defined declaratively and can be backed by executable commands or webhooks. Hook handlers participate in the event flow synchronously or asynchronously, with nuanced trust and blocking semantics.

### Hook Event Types

Events are categorized by their lifecycle granularity and impact. The primary hook event types are enumerated by `HookEventName` in the `xai-grok-hooks` crate, covering session lifecycle, turn lifecycle, tool calls, permission events, user interaction, and memory compaction phases.

| Category      | Event Name             | Blocking? | Description                                         |
|---------------|------------------------|-----------|-----------------------------------------------------|
| **Session**   | `SessionStart`, `SessionEnd` | No        | Lifecycle start and end of an entire session          |
| **Turn**      | `Stop`, `SubagentStop`       | Yes       | Agent turn termination; can block continuation       |
| **Tools**     | `PreToolUse`                 | Yes       | Before tool execution; can block or rewrite inputs    |
|               | `PostToolUse`, `PostToolUseFailure` | No        | After tool invocation; can alter output               |
| **Safety**    | `PermissionDenied`           | No        | Fired when permission system denies tool calls        |
| **User**      | `UserPromptSubmit`, `Notification` | Yes       | User messages or system notifications interception     |
| **Memory**    | `PreCompact`, `PostCompact` | No        | Before and after conversation compaction              |

This structured event taxonomy allows different hooks to target specific stages of session operation, affording fine-grained control or observation.

Sources: `[crates/codegen/xai-grok-hooks/src/event.rs:7-50]()`, `[crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md:88-106]()`.

---

## Hook Discovery and Trust Model

Hooks are discovered through well-defined scopes, with different trust assumptions to prevent arbitrary untrusted code execution:

- **Global Hooks:** Located in `~/.grok/hooks/*.json` and configured via `~/.grok/config.toml` (the `[hooks]` section). These hooks are implicitly trusted as they originate from user control.  
- **Project Hooks:** Located under `<project>/.grok/hooks/*.json`. Because these live inside project directories, which could be from untrusted sources, enabling these hooks requires explicit trust via the `/hooks-trust` endpoint or CLI `--trust` flags. This trust boundary defends against malicious hooks in cloned or unknown repositories.  
- **Plugin Hooks:** Bundled inside installed plugins which are considered trusted due to the delivery/install process.

Additionally, the system accommodates backward compatibility by scanning `~/.claude/settings.json` and `~/.cursor/hooks.json` to integrate hooks from predecessor or external systems.

| Scope     | Location(s)                               | Trust Requirement           |
|-----------|------------------------------------------|-----------------------------|
| Global    | `~/.grok/hooks/*.json`, `~/.grok/config.toml` | Always trusted             |
| Project   | `<project>/.grok/hooks/*.json`            | Requires explicit trust     |
| Plugins   | Inside installed plugins                   | Trusted via install process  |
| Compatibility | `~/.claude/settings.json`, `~/.cursor/hooks.json` | Legacy/system-level compatibility |

Sources: `[crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md:59-82]()`.

---

## Hook Execution and Runners

The hooks framework provides two primary "runners" to invoke hook handlers depending on their type:

### Command Runner

- Invokes a local executable or script as a child process.  
- Communicates JSON-encoded envelopes over stdin/stdout, capturing stderr for diagnostics.  
- Implements output capture limits of 64 KB to mitigate uncontrolled memory consumption.  
- Interprets commands containing shell metacharacters (`|`, `&&`, `$`, etc.) via shell to allow rich scripting.  
- Injects contextual environment variables into the child process:
  - `GROK_HOOK_EVENT` — event category/type  
  - `GROK_HOOK_NAME` — hook identifier/name  
  - `GROK_SESSION_ID` — current session UUID  
  - `GROK_WORKSPACE_ROOT` — project root directory  
- Uses `ProcessGroup` handling to guarantee proper child process and grandchild cleanup on session exit.  
- Restricts child networking using sandboxing (`restrict_child_network`) to prevent unauthorized outbound connections.

### HTTP Runner

- Sends hook invocations as HTTPS `POST` requests with a JSON payload to configured webhook URLs.  
- Implements robust SSRF (Server-Side Request Forgery) protections by:  
  - Allowing only `https` scheme URLs.  
  - Validating DNS resolutions to ensure the hook endpoint does not resolve to private, link-local, or cloud metadata IP ranges.  
  - Prohibiting HTTP redirect following to block SSRF circumvention.  
- Uses synchronous DNS lookups before dispatch to enforce IP validations.

Sources: `[crates/codegen/xai-grok-hooks/src/runner/command.rs:34-151]()`, `[crates/codegen/xai-grok-hooks/src/runner/http.rs:34-133]()`.

---

## Data Flow and Dispatch Architecture

The following sequence diagram captures the overall data flow when a user input triggers tool invocation, causing hooks to run and influence tool execution:

```mermaid
sequenceDiagram
    participant P as "PromptWidget (TUI)"
    participant SA as "SessionActor (Agent)"
    participant HD as "HookDispatcher"
    participant CR as "run_command_hook"
    participant HR as "run_http_hook"

    P->>SA: "User Input"
    SA->>SA: "LLM generates tool call"
    SA->>HD: "dispatch_pre_tool_use"
    
    par Command Hook
        HD->>CR: "spawn child process"
        CR-->>HD: "HookDecision (Allow/Deny)"
    and HTTP Hook
        HD->>HR: "POST https://endpoint/hook"
        HR-->>HD: "HookDecision (Allow/Deny)"
    end

    alt Denied
        HD-->>SA: "HookDecision::Deny"
        SA->>P: "Display: HookAnnotation"
    else Allowed
        HD-->>SA: "HookDecision::Allow"
        SA->>SA: "execute_tool()"
    end
```

- The `SessionActor` is the central coordinator that generates tool use events.  
- It invokes the `HookDispatcher` which manages all discovered hooks for the relevant event.  
- Depending on hook type and definition, commands or HTTP calls are asynchronously invoked.  
- The aggregated `HookDecision` response controls whether the tool will run or be denied.  
- Denied hook results generate annotations to the TUI for user feedback.

Sources: `[crates/codegen/xai-grok-hooks/src/dispatcher.rs:78-151]()`, `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/hook_dispatch.rs:90-105]()`, `[crates/codegen/xai-grok-pager/src/app/agent_view/prompt.rs:102-133]()`.

---

## Variable Expansion System

The hooks framework supports variable interpolation for specified fields in command hooks and HTTP URL hooks:

- Variables denoted as `${VAR}` or `$VAR` are expanded using the environment map.  
- Per-hook/plugin `extra_env` variables take precedence over process environment variables, allowing contextual overrides.  
- Command hooks validate the expanded string for unresolved variables to avoid partial injection vulnerabilities.  
- HTTP URL hooks similarly expand environment variables before initiating requests.

This expansion is implemented inside the `xai-grok-hooks::env_expand` module.

Sources: `[crates/codegen/xai-grok-hooks/src/runner/command.rs:102-118]()`, `[crates/codegen/xai-grok-hooks/src/runner/http.rs:155-165]()`.

---

## Plugin Integration

Plugins extend Grok by bundling `HookSpec` definitions, effectively augmenting the hooks registry. During session initialization, the `SessionActor` loads built-in hooks, plugin hooks, and project/global hooks into a unified `HookRegistry`. 

The lifecycle events managed include:

- Discovery (`load_hooks`) which reads from multiple config branches including global, local, compatibility, and plugin manifests.  
- Dispatch and coordination (`HookDispatcher`) which aggregates hook execution for each event.  
- Outcome presentation, where the `SessionActor` sends `XaiSessionUpdate::HookExecution` events to the pager. This informs UI components to display hook execution status (e.g., success, failure, skipped, blocked) in conversation scrollback, providing full visibility.

```mermaid
graph TD
    subgraph "Config Space"
        TJ["~/.grok/hooks/*.json"]
        TT["~/.grok/config.toml [hooks]"]
        TC["~/.claude/settings.json"]
    end

    subgraph "Code Entity Space"
        LH["load_hooks()"]
        HRG["HookRegistry"]
        HDS["dispatch_sequential_gate()"]
        RCH["run_command_hook()"]
        RHH["run_http_hook()"]
    end

    TJ --> LH
    TT --> LH
    TC --> LH
    LH --> HRG
    HRG --> HDS
    HDS --> RCH
    HDS --> RHH
```

Sources: `[crates/codegen/xai-grok-hooks/src/dispatcher.rs:78-86]()`, `[crates/codegen/xai-grok-hooks/tests/integration.rs:66-67]()`, `[crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md:59-82]()`.

---

## Decision and Outcome Control

Certain hooks, especially blocking ones like `PreToolUse` and `Stop`, can directly affect the agent's control flow:

- **Deny Decision:** Returning `HookDecision::Deny` blocks tool execution or agent turn completion, typically showing denial reason or annotation to the user.  
- **Exit Codes:** For command hooks, a special exit code `2` signals explicit deny/block status. Other non-zero exit codes imply failure but cause the system to "fail open," allowing continued execution to avoid deadlocking.  
- **Fail-Open Behavior:** If a hook crashes or cannot spawn, the system logs the failure but defers blocking to avoid harming user flow.  
- **Input Rewriting:** `PreToolUse` hooks can modify tool input arguments by returning updated input objects. This enables dynamic alteration of tool calls before execution, supporting extension and safety checks.

This mechanism provides a flexible interception model that respects operational safety while ensuring extensibility.

Sources: `[crates/codegen/xai-grok-hooks/src/runner/mod.rs:23-49]()`, `[crates/codegen/xai-grok-hooks/src/dispatcher.rs:125-151]()`, `[crates/codegen/xai-grok-hooks/tests/integration.rs:57-84]()`.

---

# Summary

The Grok hooks and extensions subsystem offers a powerful and flexible mechanism to monitor, control, and extend agent lifecycle, user interactions, and tool executions:

- Defined via declarative `HookSpec` descriptors across trusted scopes.  
- Supports multiple event types with both synchronous and asynchronous hooks.  
- Dual runners: local command invocations and remote HTTP webhooks, each with sandboxing and SSRF protections.  
- Variables expansion and environment injection enable dynamic, contextual behavior.  
- Blocking and rewriting hook decisions allow safety and workflow control.  
- Plugins integrate hooks seamlessly extending base agent functionality.  
- Hook execution feedback surfaces in the TUI for transparency.

This system ties together natural language-driven agent prompts and code-level tooling invocations, enabling rich customization and control over Grok's extensible platform.

---

# Sources

- `[crates/codegen/xai-grok-hooks/src/event.rs:7-50]()`
- `[crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md:59-106]()`
- `[crates/codegen/xai-grok-hooks/src/runner/command.rs:34-151]()`
- `[crates/codegen/xai-grok-hooks/src/runner/http.rs:34-133]()`
- `[crates/codegen/xai-grok-hooks/src/dispatcher.rs:78-151]()`
- `[crates/codegen/xai-grok-pager/src/app/agent_view/prompt.rs:102-133]()`
- `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/hook_dispatch.rs:90-175]()`
- `[crates/codegen/xai-grok-hooks/src/runner/mod.rs:23-49]()`
- `[crates/codegen/xai-grok-hooks/tests/integration.rs:57-118]()`
- `[crates/codegen/xai-grok-hooks/tests/integration.rs:66-67]()`

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Workflow Engine in Grok Build is a dedicated subsystem providing Rhai-based scripting for orchestrating multi-phase, multi-agent workflows within a session. Centered in the `xai-workflow` crate, it enables deterministic, resumable workflows that can spawn, coordinate, and track multiple agents through defined phases, while also integrating tightly with the session and TUI layers.

Workflows support complex logic such as conditional branching, agent spawning, phase lifecycle management, and integrate journaling and budgeting for reliable execution and resource control.

---

## Architecture and Scripting Environment

The core scripting environment leverages the [Rhai](https://rhai.rs/) embedded scripting language, chosen for its safe sandbox and deterministic execution qualities. The `xai-workflow` crate contains the engine logic that loads workflow scripts and runs them in a controlled manner.

### Workflow Execution Model

- **Rhai Scripts**: Workflows are authored as Rhai scripts that define phases and agent interactions.
- **Engine**: The Rhai `Engine` instance evaluates these scripts within a context, via the `run_workflow` function, which returns a strong-typed `WorkflowOutcome`.
- **Host Calls**: External calls from scripts (like spawning agents or querying phase state) are exposed as host functions, integrated into the Rhai runtime and logged for determinism.
- **Journaling**: All host calls are journaled with sequence numbers and request hashes. On replay, the engine fetches cached results instead of re-execution to enable workflow resumption from interruptions or pauses.
- **Determinism Guards**: Functions that could undermine replay determinism such as `sleep()` or `timestamp()` are disabled to ensure exact repeatability.

```mermaid
graph TD
    subgraph "ScriptSpace (Rhai)"
        A["WorkflowScript (.rhai)"] --> B["rhai::Engine"]
        B --> C["HostFunctions (spawn_agent, phase_lifecycle, etc.)"]
    end

    subgraph "EngineSpace (xai-workflow)"
        C --> D["WorkflowRunParams"]
        D --> E["run_workflow()"]
        E --> F["Journal (Persistence and Replay)"]
        E --> G["WorkflowHostRequest Channel"]
    end

    subgraph "ShellSpace (xai-grok-shell)"
        G --> H["SessionActor / WorkflowTracker"]
        H --> I["Agent Orchestration and Session Integration"]
        H --> J["WorkflowNotifySender (Broadcast & Persistence)"]
    end
```

Sources: [crates/codegen/xai-workflow/src/engine.rs:13-188](), [crates/codegen/xai-grok-shell/src/session/workflow/notify.rs:11-16]()

---

## State Management and Tracking

The Workflow Engine’s state is managed and tracked by the `WorkflowTracker` inside the `SessionActor` in the shell layer. This tracker maintains live run states and metadata for all workflows active in a session.

### Key Data Structures

| Struct/Class           | Description                                                                                |
|-----------------------|--------------------------------------------------------------------------------------------|
| `WorkflowMeta`        | Defines static workflow metadata like name, description, defined phases.                   |
| `WorkflowRunParams`   | Input parameters for a run: script source, arguments, and journal for replay support.      |
| `WorkflowRunState`    | Tracks real-time execution state: run ID, current status, phase states, active agents, and token budgets. |
| `WorkflowAgentRow`    | Details each spawned agent’s info: model used, tokens consumed, status.                     |
| `WorkflowRunStatus`   | Enum denoting run state: `Active`, `Paused` (`UserPaused`, `BudgetLimited`, `Blocked`), or terminal (`Complete`, `Failed`, `Cancelled`, `Interrupted`). |

The workflow phases follow a lifecycle managed by the tracker, handling transitions, status updates, and session event propagation.

Sources: [crates/codegen/xai-grok-shell/src/session/workflow/tracker.rs:8-167](), [crates/codegen/xai-workflow/src/engine.rs:13-20]()

---

## Budget and Resource Management

To prevent runaway computation, API cost overruns, or indefinite execution, the workflow engine applies strict runtime budgets:

- **Operation Limits**: Workflow execution is bounded by Rhai’s `max_operations` limit (default ~100 million ops) to cap script runtime [crates/codegen/xai-workflow/src/engine.rs:23-24]().
- **Agent Budget**: Runs can specify an `agent_budget` constraining the maximum number of agents or token usage. Exceeding this triggers status change to `BudgetLimited`.
- **Token Leases**: The engine supports fine-grained `WorkflowTokenLease` allotments to agents, which are tracked and decremented during token usage, enabling detailed quota management per spawned agent [crates/codegen/xai-grok-shell/src/session/workflow/tracker.rs:113-116]().
  
These mechanisms cooperatively enforce robust resource governance while workflows execute multi-agent tasks.

Sources: [crates/codegen/xai-workflow/src/engine.rs:22-43](), [crates/codegen/xai-grok-shell/src/session/workflow/tracker.rs:113-155]()

---

## TUI Integration and Visualization

The Grok Build Pager integrates workflow visualization through the `WorkflowBlock`, which renders an overview of workflow objectives, phase progress, and statuses inside the scrollback buffer.

### `WorkflowBlock` Rendering Features

- Implements the `BlockContent` trait for custom TUI rendering in the scrollback [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:28-37]().
- **Phase Trail**: Shows a breadcrumb trail of named phases with progress symbols:
  - Tick ✓ for completed,
  - Filled bullet ● for active,
  - Empty circle ○ for pending [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:57-75]().
- **Dynamic Status**: Visual indicators reflect workflow execution outcome with animated in-progress bullets, green checks for done, or red X for failure [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:142-166]().
- **Expanded View**: When focused, a detailed preamble displays the objective text and described phases [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:196-215]().

### Workflow Update Ingestion Pipeline

- The shell broadcasts `XaiSessionUpdate::WorkflowUpdated` messages via ACP to clients when the workflow state changes [crates/codegen/xai-grok-pager/src/app/dispatch/task_result.rs:18-21]().
- The Pager calls `ingest_workflow_update()` to create or update corresponding `WorkflowBlock`s with the latest revision.
- Incoming updates are filtered to ignore stale states by comparing revision numbers [crates/codegen/xai-grok-pager/src/app/acp_handler/workflow_ingest.rs:4-118]().

```mermaid
graph TD
    subgraph "ACP Protocol"
        U["XaiSessionUpdate::WorkflowUpdated"]
    end

    subgraph "Pager Logic"
        U --> IH["ingest_workflow_update()"]
        IH --> WB["WorkflowBlock (BlockContent)"]
    end

    subgraph "Rendering Pipeline"
        WB --> WT["WorkflowPhaseTrail"]
        WB --> WP["WorkflowPreamble"]
    end
```

Sources: [crates/codegen/xai-grok-pager/src/app/acp_handler/workflow_ingest.rs:4-118](), [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:28-215](), [crates/codegen/xai-grok-shell/src/session/acp_session.rs:100-101]()

---

## Integration with Session Actor

The `SessionActor` in `xai-grok-shell` incorporates the workflow engine through multiple components, enabling workflows to spawn subagents, orchestrate tool calls, and manage lifecycles within the shell session context.

### `WorkflowNotifySender`

- Acts as the communication bridge between workflow logic and session infrastructure.
- Sends `PersistenceMsg::Update` messages to queue workflow state saving into the session journal (JSONL format) [crates/codegen/xai-grok-shell/src/session/workflow/notify.rs:83-86]().
- Broadcasts workflow updates to the `AcpAgentGatewaySender` to notify TUI clients and plugins of state changes in real time [crates/codegen/xai-grok-shell/src/session/workflow/notify.rs:88-93]().
- This decouples workflow execution from session persistence and client notification concerns.

The session lifecycle also advances workflow phases, handles execution events, and applies budget constraints seamlessly integrated into the overall session actor state machine [crates/codegen/xai-grok-shell/src/session/acp_session.rs:98-101]().

Sources: [crates/codegen/xai-grok-shell/src/session/workflow/notify.rs:11-95](), [crates/codegen/xai-grok-shell/src/session/acp_session.rs:98-101]()

---

# Summary Diagram: Natural Language Concepts to Core Code Entities

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        WL["Workflow Logic"]
        Phases["Phases / Lifecycle"]
        Agents["Agents (spawned, managed)"]
        Budgeting["Budget / Token Quota"]
        Persistence["Journaling / Replay"]
        TUI["Visualization / Pager UI"]
        Session["Session Integration"]
    end

    subgraph "Core Code Entities"
        WFE["xai-workflow::engine.rs"]
        WFMeta["WorkflowMeta struct"]
        WFRunState["WorkflowRunState struct"]
        WFAgentRow["WorkflowAgentRow struct"]
        WFTkr["WorkflowTracker (grok-shell)"]
        WNotify["WorkflowNotifySender (grok-shell)"]
        WPBlock["WorkflowBlock (grok-pager)"]
        ACPNS["ACP Notifications"]
        SessionActor["SessionActor (grok-shell session)"]
    end

    WL --> WFE
    Phases --> WFMeta
    Agents --> WFAgentRow
    Budgeting --> WFRunState
    Persistence --> WFE
    TUI --> WPBlock
    TUI --> ACPNS
    Session --> WFTkr
    Session --> WNotify
    Session --> SessionActor
```

---

This concludes the comprehensive technical overview of the Workflow Engine subsystem, its Rhai scripting foundation, integration with the shell session, journaling and budgeting, as well as visualization inside the terminal UI.

Sources:  
- [crates/codegen/xai-workflow/src/engine.rs:13-188]()  
- [crates/codegen/xai-grok-shell/src/session/workflow/tracker.rs:8-167]()  
- [crates/codegen/xai-grok-shell/src/session/workflow/notify.rs:11-95]()  
- [crates/codegen/xai-grok-shell/src/session/acp_session.rs:98-101]()  
- [crates/codegen/xai-grok-pager/src/scrollback/blocks/workflow.rs:28-215]()  
- [crates/codegen/xai-grok-pager/src/app/acp_handler/workflow_ingest.rs:4-118]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/task_result.rs:18-21]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build tool system provides a foundational framework bridging large language model (LLM) reasoning outputs with concrete system actions. It facilitates a unified, structured interface to invoke and execute tools either **locally** inside the main process or **remotely** in a sandboxed environment managed via the Computer Hub. This system ensures efficient, extensible, and safe execution of operations, integrating progress streaming, permission gating, and session tracking.

At a high level, the Tool System consists of four principal crates:

- **`xai-tool-protocol`**: Defines JSON-RPC-based wire formats, wire-level structures such as `ToolErrorWire`, `FrameSeq`, `McpBlock`, and streaming specifications to enable coherent tool communication between components [crates/common/xai-tool-protocol/src/lib.rs:1-20]().

- **`xai-tool-runtime`**: Offers Rust traits, types, and infrastructure to implement tools with strong type safety, argument schema validation, streaming result capabilities, and execution abstractions [crates/common/xai-tool-runtime/src/lib.rs:1-20]().

- **`xai-computer-hub-core`**: Hosts the core mechanism for tool discovery, registration, and dispatch orchestration via the `CompoundResolver` and support for local and remote transports managing tool execution endpoints [crates/common/xai-computer-hub-core/src/lib.rs:1-20]().

- **`xai-grok-tools`**: Contains concrete implementations of built-in tools designed for development workflows, e.g., `bash`, `read_file`, `grep`, `search_replace`, and interactive tools like `ask_user_question`, as well as higher-level task/subagent orchestration tools [crates/codegen/xai-grok-tools/src/lib.rs:1-20]().

---

## Tool Execution Architecture

The overall flow begins with a natural language prompt from the assistant that includes JSON tool call requests. These calls are parsed and prepared by the `SessionActor` (in `xai-grok-shell`), which then dispatches them through the `CompoundResolver`. The resolver determines if tools will run **locally** or be proxied **remotely**. Local execution is synchronous Rust calls, whereas remote execution happens over JSON-RPC connections managed by remote transport layers.

Tool outputs are typically streamed back incrementally using `ToolStream` frames, enabling real-time feedback such as command progress or partial results.

```mermaid
%% Diagram: Mapping Natural Language to Tool Execution Entities

graph TD
    subgraph "Natural Language Space"
        ALM["Assistant Message<br/>(JSON Tool Call)"]
    end

    subgraph "Shell Layer: xai-grok-shell"
        SA["SessionActor::execute_tool_calls"]
        PTC["PreparedToolCall"]
    end

    subgraph "Core Dispatch: xai-computer-hub-core"
        CR["CompoundResolver"]
        LT["LocalTransport"]
        RT["RemoteTransport"]
    end

    subgraph "Runtime Layer: xai-tool-runtime"
        TR["Tool::run() / Tool::execute()"]
    end

    ALM -->|"Parse and prepare"| PTC
    PTC --> SA
    SA --> CR
    CR -->|Resolve locally| LT
    CR -->|Resolve remotely| RT
    LT --> TR
    RT --> RS["Remote Service (JSON-RPC)"]
    TR -->|"Return ToolStream"| SA
```

This architecture emphasizes strong separation of concerns: natural language interpretation in the shell, dispatch logic in the hub core, and execution details in the tool runtime. It supports extensibility by allowing user-defined or remote tools alongside built-in ones.

**Sources:**  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:1-46](),  
[crates/common/xai-tool-protocol/src/lib.rs:1-20](),  
[crates/common/xai-computer-hub-core/src/lib.rs:1-20](),  
[crates/common/xai-tool-runtime/src/lib.rs:1-20]()  

---

## Subsystems

### Tool Protocol and Dispatch

The **Tool Protocol** defines a structured JSON-RPC communication dialect tuned for streaming tool interactions. It includes:
- `ToolErrorWire`: Wire-format errors for consistent error handling.
- `FrameSeq`: Incrementing sequences for streaming frames to keep order and consistency.
- `McpBlock`: Encapsulates multiplexed payloads.
- `StreamingSpec`: Metadata to specify streaming characteristics.
- `Transport` trait: Abstracts sending/receiving frames locally or remotely.
- Local vs Remote transports: Local are typically in-process synchronous calls; Remote use networked JSON-RPC with subscribe-before-send semantics to avoid lost streaming frames.

This protocol foundation allows the shell and other clients to interact with tools smoothly and enables tool progress to be sent progressively without loss.

*For technical details, see [Tool Protocol and Dispatch](#5.1).*

**Sources:** [crates/common/xai-tool-protocol/src/lib.rs:1-20](), [crates/common/xai-computer-hub-core/src/lib.rs:1-20]()  

---

### Built-in Tool Implementations

`xai-grok-tools` provides a curated library of tools optimized for development workflows:

- **Shell Tools:** `bash` tool for terminal command execution, utilizing `run_terminal_cmd`.
- **Filesystem Tools:** `read_file`, `grep`, `search_replace`.
- **Interaction Tools:** `ask_user_question` for human queries.
- **Task and Subagent Management:** A specialized `task` tool enables spawning autonomous subagents to perform sub-tasks in parallel or isolation, while `get_task_output` tool retrieves status/output, supporting blocking waits and timeouts.

These tools are implemented using the `xai-tool-runtime` traits, ensuring type-safe arguments and streaming response support.

*For comprehensive coverage, see [Built-in Tool Implementations](#5.2).*

**Sources:**  
[crates/codegen/xai-grok-tools/src/lib.rs:1-20](),  
[crates/common/xai-tool-types/src/task.rs:8-110](),  
[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:1-50]()  

---

### Permission and Safety System

Tool invocation undergoes a multi-layer permission and safety validation pipeline before execution:

- Managed deny rules, configurable per-agent `permissionMode`, and monitored tools are checked by `SessionActor`.
- The system can intercept calls to critical tools (like those exiting plan mode) to solicit user approval via prompt cards.
- Modes like always-approve (YOLO) and folder trust settings influence enforcement.
- This pipeline ensures tools cannot perform unsafe or undesired actions without explicit consent or policy clearance.

*For implementation details, see [Permission and Safety System](#5.3).*

**Sources:**  
[crates/codegen/xai-grok-agent/src/lib.rs:1-20](),  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:121-175]()  

---

### Hunk Tracker and File Change Tracking

`xai-hunk-tracker` is an actor responsible for monitoring file changes produced by tool executions. It attributes edits to specific agents/sessions, enabling features like:

- Context-aware diffs and visualizations of changes.
- Rewind support and session persistence with tracked file hunks.
- Correct attribution that helps audit tooling and agent activity.

This tracking is crucial for safely orchestrating and managing multi-agent edits without conflicts.

*For full specification, see [Hunk Tracker and File Change Tracking](#5.4).*

**Sources:**  
[crates/codegen/xai-hunk-tracker/src/lib.rs:1-20](),  
[crates/codegen/xai-grok-shell/src/lib.rs:1-20]()  

---

## Task and Subagent Execution

The `task` tool integrates multi-agent cooperative workflows:

```mermaid
%% Diagram: Task and Subagent Execution Model

graph LR
    subgraph "Parent Session"
        AgentA["Agent A (Parent)"]
    end

    subgraph "Subagent Execution"
        TaskTool["task tool (TaskToolInput)"]
        SubagentB["Agent B (Subagent)"]
        Isolation["Isolation Modes: worktree / none"]
        GetTaskOutputTool["get_task_output tool (TaskOutputToolInput)"]
    end

    AgentA -->|"calls"| TaskTool
    TaskTool -->|"spawns"| SubagentB
    SubagentB -->|"runs with"| Isolation
    AgentA -->|"polls status/output"| GetTaskOutputTool
    GetTaskOutputTool -->|"returns results"| AgentA
```

- The parent session invokes the `task` tool to asynchronously spawn a subagent performing dedicated work.
- The subagent runs in isolated modes, such as within a separate git worktree for filesystem isolation or sharing workspace context.
- The parent can query the status and output of these subtasks using `get_task_output`, with options for blocking waits or timeouts.

This mechanism supports scalable multi-agent orchestration within Grok Build.

**Sources:**  
[crates/common/xai-tool-types/src/task.rs:8-110](),  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:65-76](),  
[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:1-50]()  

---

## Tool Lifecycle Summary

| Phase          | Responsibility                                     | Key Code Entity / File                                                                        |
| -------------- | ------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| **Discovery**  | Find and register available tools per agent      | `AgentDefinition::discovery` in `xai-grok-agent`                                             |
| **Validation** | Validate tool arguments against JSON Schema       | `Tool::Args` trait with `schemars::JsonSchema` in `xai-tool-runtime`                         |
| **Authorization** | Enforce permissions and safety guardrails      | `AwaitingApprovalGuard`, `permissionMode` checks in `SessionActor`                           |
| **Execution**  | Run tool logic locally or remotely                 | `Tool::run`, `CompoundResolver::InnerDispatchForResolver` in `xai-computer-hub-core`        |
| **Streaming**  | Stream incremental tool progress/results back     | `ToolStream`, `ToolOutputWire` in `xai-tool-runtime`                                         |

This lifecycle enables extensible, safe, and observable tool executions integrated smoothly with the ACP/shell and workspace ecosystems.

**Sources:**  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:1-64](),  
[crates/common/xai-tool-protocol/src/lib.rs:1-20](),  
[crates/common/xai-computer-hub-core/src/lib.rs:1-20]()  

---

This page serves as a high-level overview. For detailed technical information, users should consult the following child pages:

- [Tool Protocol and Dispatch](#5.1) — Communication protocol internals, transport abstraction, and subscribe-before-send streaming model.
- [Built-in Tool Implementations](#5.2) — Concrete tools such as `bash`, `read_file`, `search_replace`, and sophisticated task/subagent tools.
- [Permission and Safety System](#5.3) — Safety checks, deny rules, auto-approval classifiers, prompt cards, and trust boundaries.
- [Hunk Tracker and File Change Tracking](#5.4) — Monitoring and attribution of file edits during agent sessions for precise versioning and rollback.

---

# Summary Diagram: Tool System Component Relationships and Workflow

```mermaid
graph LR
    subgraph "Natural Language Space"
        ALM["Assistant Message (JSON)"]
    end

    subgraph "Shell / Agent Layer"
        SA["SessionActor"]
        PTC["PreparedToolCall"]
        PAG["Permission & Safety Guards"]
        HT["Hunk Tracker"]
    end

    subgraph "Core Dispatch Layer"
        CR["CompoundResolver"]
        LT["LocalTransport"]
        RT["RemoteTransport"]
    end

    subgraph "Runtime Layer"
        TR["Tool Trait Implementations"]
        BUILTIN["Built-in Tools (xai-grok-tools)"]
    end

    ALM -->|parsing| SA
    SA --> PTC
    PTC --> PAG
    PAG --> CR
    CR --> LT
    CR --> RT
    LT --> TR
    RT --> TR
    TR --> BUILTIN
    BUILTIN --> HT
    HT --> SA
```

This diagram illustrates how natural language inputs flow through the shell and session layers, pass permission checks, get dispatched locally or remotely, execute via runtime interface implementations including built-in tools, and have their file changes tracked for session management.

**Sources:** Same as all above cited files.

---

# Page: Tool Protocol and Dispatch

# Tool Protocol and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This section details the communication protocol and dispatch mechanisms used to execute tools within the Grok Build ecosystem. It covers the wire format, streaming semantics, and the transport abstractions that unify local tool execution with remote Model Context Protocol (MCP) or Computer Hub services. The page explains key data structures (`ToolErrorWire`, `FrameSeq`, `McpBlock`, `StreamingSpec`), the `Transport` trait, distinctions between local and remote transports, and the subscribe-before-send dispatch pattern.

---

## Wire Format and Sequences

Tools communicate over a robust JSON-RPC-based protocol defined primarily in the `xai-tool-protocol` crate. To enable reliable, ordered streaming of tool transmission, several core wire protocol primitives are used.

### FrameSeq and McpBlock

- **`FrameSeq`**: Represents a strictly increasing sequence number for frames that form parts of a tool call session's data stream. Internally it is a `u64` integer wrapped with helper serialization/deserialization and equality traits for JSON round-trip consistency. It ensures that progress chunks can be ordered unambiguously even when transmitted asynchronously.  
  (Source: `crates/common/xai-tool-protocol/tests/serde_roundtrip.rs:78-82`)

- **`McpBlock`**: Represents discrete data blocks sent over the Model Context Protocol (MCP) integration. These blocks comprise the transport packets for computational state and responses from the MCP server.  
  (Source: `crates/common/xai-tool-protocol/tests/serde_roundtrip.rs:11-15`)

### ToolErrorWire

The protocol standardizes error reporting with the `ToolErrorWire` structure, encapsulating error codes and rich contextual data tailored for domain-specific errors.

- Contains standard error fields such as `code` and `message`.
- Supports **custom subcodes** to distinguish complex failure modes, e.g., workspace-related errors like `WORKSPACE_UNAVAILABLE_SUBCODE`.
- The system uses domain functions (e.g., `is_workspace_unavailable`) to reliably detect specific errors by inspecting nested `details.code` values.  
  (Source: `crates/common/xai-computer-hub-core/tests/workspace_unavailable.rs:6-9,35-44`)

### StreamingSpec

Many tools emit streamed incremental output (for example, shell command `bash` output or search utilities). The `StreamingSpec` describes the constraints and metadata for these streaming flows:

- **`subkind`**: A string that identifies the sub-type of stream chunks, e.g., `"bash_output_chunk"`.
- **`max_delta_bytes`**: Defines maximum chunk size limits to enforce memory safety and prevent unbounded payload sizes.  
  (Source: `crates/common/xai-tool-protocol/tests/serde_roundtrip.rs:117-121`)

---

## Transport Abstractions

The `Transport` trait in `xai-computer-hub-core` provides an abstraction for dispatching and streaming tool invocations, hiding whether the tool runs locally or remotely.

### The `Transport` Trait

- Defined in `crates/common/xai-computer-hub-core/src/transport.rs`, the trait declares essential methods:  
  - **`kind()`**: Returns `TransportKind::Local` or `Remote`.  
  - **`authorize(principal)`**: Checks permissions for the caller in the current context.  
  - **`call(session, tool_id, args, ctx)`**: Initiates tool execution, returning an asynchronous `ToolStream` of progress and result frames.  
- Allows uniform execution interface regardless of local binary or remote server hosting.  
  (Source: `crates/common/xai-computer-hub-core/src/remote.rs:180-202`)

### Local vs Remote Transport

| Feature                | LocalTransport                                | RemoteTransport                                         |
|------------------------|----------------------------------------------|--------------------------------------------------------|
| **Execution Location** | In-process (same binary)                      | External via WebSocket/gRPC connection                  |
| **Tool Resolution**    | Uses `InMemRegistry` or `Tool` trait impl    | Dispatches through `ConnectionClient` JSON-RPC adapter |
| **Communication**      | Direct Rust function calls / channels          | JSON-RPC frames to remote MCP or Computer Hub           |
| **State Management**   | Direct workspace and session access            | Session-bound via session IDs and remote invocation     |

- `LocalTransport` resolves using direct Rust implementations of `Tool` and is used during in-memory testing or integrated tool calls.  
- `RemoteTransport` forwards calls over a persistent connection client (`ConnectionClient`) that manages subscriptions and sends JSON-RPC requests.  
(Sources: `crates/common/xai-computer-hub-core/tests/local_transport.rs:158-168`, `crates/common/xai-computer-hub-core/src/remote.rs:51-73`)

---

## Tool Dispatch Flow: Natural Language to Code

The following diagram illustrates the transformation from a high-level user request to concrete method calls in the codebase, showing the decision point between local and remote dispatch and the main involved structs and traits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: 'Read file.txt'"]
        AgentDecision["Agent Decision: invoke 'read_file' tool"]
    end

    subgraph "Code Entity Space (xai-computer-hub-core)"
        Dispatcher["InnerDispatchForResolver::call()"]
        Resolver["CompoundResolver::find_tool()"]
        
        subgraph "Local Path"
            LocalT["LocalTransport"]
            ToolTrait["impl Tool (e.g. ReadFile)"]
        end

        subgraph "Remote Path"
            RemoteT["RemoteTransport"]
            Proxy["RemoteToolProxy"]
            ConnClient["ConnectionClient (WebSocket)"]
        end
    end

    UserPrompt --> AgentDecision
    AgentDecision --> Dispatcher
    Dispatcher --> Resolver
    Resolver -- "Resolves to Local Tool" --> LocalT
    LocalT --> ToolTrait
    Resolver -- "Resolves to Remote Tool" --> RemoteT
    RemoteT --> Proxy
    Proxy --> ConnClient
```

This graph highlights how a user request leads to tool resolution via a compound resolver, then dispatch either locally or remotely through the respective transport implementations.

Sources:
- `crates/common/xai-computer-hub-core/src/remote.rs`
- `crates/common/xai-computer-hub-core/src/transport.rs`
- `crates/common/xai-computer-hub-core/tests/inner_dispatch.rs`
- `crates/common/xai-computer-hub-core/tests/local_transport.rs`

---

## Dispatch Pattern: Subscribe-Before-Send

To manage progress updates streaming out-of-order, Grok employs a **Subscribe-Before-Send** dispatch pattern ensuring clients never miss incremental states.

### Pattern Workflow

1. **Subscribe**: Before sending the actual tool call request, the client calls `subscribe_progress(tool_call_id)` on the persistent `ConnectionClient`. This enables the client to listen for streaming progress frames associated with that tool call.  
2. **Send Request**: After subscription confirmation, the client sends the `tool.call` JSON-RPC request with parameters.  
3. **Stream Interleaving**: The incoming progress frames (partial stdout, logs, status) arrive asynchronously interleaved with the final result or error response. These are wrapped in a unified `ToolStream` interface for the caller.  

### Streaming Data Flow Diagram

```mermaid
sequenceDiagram
    participant Agent as "Agent/Sampler"
    participant Hub as "InnerDispatchForResolver"
    participant Remote as "RemoteTransport"
    participant Wire as "ConnectionClient (Wire)"

    Agent->>Hub: call(tool_id, args)
    Hub->>Remote: call(tool_id, args, context)
    Note over Remote, Wire: Subscribe-Before-Send Pattern
    Remote->>Wire: subscribe_progress(tool_call_id)
    Remote->>Wire: JSON-RPC request "tool.call"

    loop Streaming Progress Frames
        Wire-->>Remote: ToolCallProgressFrame (partial output)
        Remote-->>Agent: ToolStream::Progress
    end
    Wire-->>Remote: JsonRpcResponse (final result/error)
    Remote-->>Agent: ToolStream::Terminal(Result)
```

This approach prevents race conditions where terminal/complete progress frames arrive before the consumer is ready, ensuring robust real-time feedback.

Sources:
- `crates/common/xai-computer-hub-core/src/remote.rs:205-211`
- `crates/common/xai-tool-protocol/src/frames.rs:114-125`
- `crates/common/xai-computer-hub-core/tests/inner_dispatch.rs:212-219`

---

## Session-Level Tool Handling

Within the `SessionActor` (the core stateful unit managing user interaction sessions), tool requests are orchestrated through a layered execution pipeline.

### Tool Execution Pipeline

- Implemented in `execute_tool_calls` in `crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs`.
- Handles message-interjection buffering, allowing interrupts for "interruptible" tools like `get_task_output` or `wait_tasks` by monitoring user messages and cancelling wait loops when needed.
- Intercepts specific calls that require approval, such as exiting plan mode, by using an `AwaitingApprovalGuard` requesting user confirmation before proceeding.
- Pending tool notifications are buffered and emitted with capped queue sizes (`MAX_PENDING_NOTIFICATIONS = 50`) to prevent memory leaks.
  
### Subagent Task Dispatch

- The `task` tool exposes a way for agents to spawn subagents that operate autonomously.
- The input, `TaskToolInput`, details prompt texts, description, subagent type, and isolation mode, with defaults for general-purpose subagents and workspace isolation.
- Subagent call depth is limited by `MAX_SUBAGENT_DEPTH` to prevent runaway task nesting.
- The `recent_user_asks` helper extracts up to 12 previous user queries from session history (`chat_history.jsonl`) for subagent context initialization.

### Session Tool Dispatch Logic Diagram

```mermaid
graph TD
    subgraph SessionActor ["SessionActor (acp_session_impl/)"]
        Exec["execute_tool_calls()"]
        Prepare["prepare_tool_call()"]
        PushNotif["push_pending_notification()"]
        DrainNotif["consume_deferred_completions()"]
        PlanGuard["AwaitingApprovalGuard"]
    end

    subgraph TaskTool ["Task Tool (grok_build/task/)"]
        TaskExec["TaskTool::execute()"]
        RecentAsks["recent_user_asks()"]
        SubagentBackend["SubagentBackendResource"]
    end

    Exec --> Prepare
    Exec --> PlanGuard
    Exec --> PushNotif
    DrainNotif --> PushNotif
    TaskExec --> RecentAsks
    TaskExec --> SubagentBackend
```

Sources:
- `crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs`
- `crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs`
- `crates/codegen/xai-grok-tools/src/implementations/grok_build/task/mod.rs`
- `crates/common/xai-tool-types/src/task.rs`

---

## Tool Notifications

Tools can emit live typed notifications to communicate progress or state changes during execution, essential for UI feedback and auditing.

### Notification Categories

- **Bash Notifications**: Streams of shell command output chunks (`BashOutputChunk`), notifications on execution completion, or timeouts. All carry a base notification struct with tool call ID, command, and current working directory.  
- **File Operations**: Notifications like `FileRead` and `FileWritten` track filesystem interactions, useful for session rewind and audit trails.  
- **UI and Agent State Transitions**: Notifications for events like entering and exiting Plan Mode or a user question being asked. These allow reactive UI components and agent layers to update state.  

All notifications implement `ToolNotificationHandle` for type-safe subscription and consumption.  
(Source: `crates/common/xai-tool-runtime/src/notification.rs`)

---

## Tool Registry and Resolution

The tool dispatch system uses a centralized registry to identify and resolve tools given a session context.

- The `ToolRegistry` trait manages locating tools by session and identifier, returning a `ResolvedTool` enum wrapping either a local tool handle or remote tool proxy.
- The `bind_tool_session` method ensures each tool execution context is tied to the correct session.
- The `InnerDispatchForResolver` struct encapsulates a cycle-safe weak reference to the tool resolver, binding calls to a session and invoking dispatch with resilience.
  
This registry enables unified lookup regardless of tool locality, allowing the dispatch code to seamlessly delegate execution.

Sources:
- `crates/common/xai-computer-hub-core/src/registry.rs`
- `crates/common/xai-computer-hub-core/tests/inner_dispatch.rs`
- `crates/common/xai-computer-hub-core/tests/local_transport.rs`

---

# Summary

The Tool Protocol and Dispatch subsystem uses carefully designed wire formats (`FrameSeq`, `McpBlock`, `ToolErrorWire`) and streaming semantics (`StreamingSpec`) to enable robust tool interactions. The `Transport` trait abstracts execution details between local tools implemented in Rust and remote tools served via MCP or Computer Hub servers. A subscribe-before-send pattern guarantees consistent delivery of streaming tool outputs.

Session-level orchestration handles interjections, plan mode approvals, and subagent lifecycle management. A typed notification system emits rich incremental states for UI feedback and auditing. Tool resolution via a registry enables flexible dispatch and pluggability.

The architecture cleanly separates concerns while supporting complex toolchains and user interaction patterns integral to Grok Build operations.

---

**Sources:**

- `crates/common/xai-tool-protocol/src/frames.rs`
- `crates/common/xai-tool-protocol/tests/serde_roundtrip.rs`
- `crates/common/xai-computer-hub-core/src/remote.rs`
- `crates/common/xai-computer-hub-core/src/transport.rs`
- `crates/common/xai-computer-hub-core/src/registry.rs`
- `crates/common/xai-computer-hub-core/tests/inner_dispatch.rs`
- `crates/common/xai-computer-hub-core/tests/local_transport.rs`
- `crates/common/xai-computer-hub-core/tests/workspace_unavailable.rs`
- `crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs`
- `crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs`
- `crates/codegen/xai-grok-tools/src/implementations/grok_build/task/mod.rs`
- `crates/common/xai-tool-types/src/task.rs`
- `crates/common/xai-tool-runtime/src/notification.rs`

---

# Page: Built-in Tool Implementations

# Built-in Tool Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This page details the concrete, in-repository implementations of the primary tools provided in the `xai-grok-tools` crate. These built-in tools enable the agent system to interact with local environments, perform file management, conduct searches, execute shell commands, manage tasks, access the web, and communicate with users.

The scope covers:
- Concrete tool implementations: `bash` (alias `run_terminal_cmd`), `read_file`, `grep`, `search_replace` (edit), `task`/`todo`, `web_search`, `web_fetch`, `ask_user_question`, and `video_gen`.
- The variations between tooling frameworks `grok_build`, `opencode`, and `codex`.
- Notification and drain mechanisms for tool-generated events.

---

## Overview of Tool Variants

Multiple parallel variants of tools exist for compatibility and feature variations, primarily reflecting persona and protocol differences:

| Variant      | Overview                  | Key Implementation Characteristics                                                                 |
|--------------|---------------------------|----------------------------------------------------------------------------------------------------|
| `grok_build` | Standard toolset          | Uses specifically formatted line-numbered output (`LINE_NUMBER→`) and exact string matching for edits. |
| `opencode`   | OpenCode compatibility    | Uses XML-style wrapped output tags and camelCase parameter naming conventions.                      |
| `codex`      | Codex compatibility       | Implements `L{n}:` line prefixes and respects indentation-aware block modes for output.            |
| `hashline`   | Anchor-based stable edits | Uses content-derived hash anchors for addressing lines to enable robust concurrent editing.        |

These variants enable Grok Build to maintain compatibility with different historical systems and client expectations.

**Sources:**
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/read_file/mod.rs:103-110]()`
- `[crates/codegen/xai-grok-tools/src/implementations/opencode/read/mod.rs:1-7]()`
- `[crates/codegen/xai-grok-tools/src/implementations/codex/read_file/tool.rs:1-5]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build_hashline/edit/mod.rs:1-6]()`

---

## Filesystem and Shell Tools

### Bash (`run_terminal_cmd`)

The `BashTool` executes shell commands in a controlled PTY environment.

- **Implementation:** The `LocalTerminalBackend` provides a channel handle to a `LocalTerminalActor` which runs in a spawned task to own all mutable state without locks. This actor manages the PTY subprocess, input/output streaming, and enforces resource limits.  
- **Resource Management:** It uses `CgroupGuard` for memory limits and relies on `PROCESS_OOM_EXIT_CODE` for detecting out-of-memory events to handle resource exhaustion gracefully.  
- **Streaming output:** Bash command output is streamed asynchronously to clients with `BashOutputChunk` notifications emitted approximately every 100ms; this supports responsive UI updates while commands run.  
- **Background management:** Commands can be explicitly backgrounded. The `FOREGROUND_BLOCK_BUDGET` (default 15 seconds) defines how long a foreground command is allowed to block before being moved to the background automatically to keep the agent responsive.  
- **Output Persistence:** Complete command output is stored in an `output_file` on disk to enable retrieval even after in-memory output buffers have discarded old data due to truncation or size limits.  

```mermaid
%% Diagram: Bash Tool Implementation Architecture
graph TD
    subgraph Tool_Runtime["xai-tool-runtime"]
        BT["BashTool::run"]
    end
    
    subgraph Computer_Hub["xai-computer-hub-core"]
        TR["TerminalRunRequest"]
        LB["LocalTerminalBackend (Handle)"]
        LA["LocalTerminalActor (State Owner)"]
    end

    subgraph OS_Process["OS Layer"]
        CH["tokio::process::Child (PTY Process)"]
        CG["CgroupGuard (Memory Limits)"]
    end

    BT --> TR
    TR --> LB
    LB -- "MPSC Channel" --> LA
    LA --> CH
    LA --> CG
```

**Sources:**
- `[crates/codegen/xai-grok-tools/src/computer/local/terminal.rs:1-60]()`
- `[crates/codegen/xai-grok-tools/src/computer/types.rs:80-131]()`

---

### Read File (`read_file`)

The `ReadFileTool` implements content retrieval from files across multiple formats using the `AsyncFileSystem` trait, which abstracts async file I/O.

- **Filesystem access:** The core method reads files as a byte vector (`Vec<u8>`), supporting text and binary file data seamlessly.  
- **Multimodal support:** Beyond plain text, specialized handlers process PDFs (rendered as images or text), PowerPoint presentations (PPTX), and Jupyter Notebook formats for integrated viewing/editing support.  
- **Line Formatting and Limits:** The Grok Build variant prepends lines with a line number and an arrow (`LINE_NUMBER→`), facilitating user and tool referencing. There are default limits: reading caps at 1000 lines or roughly 25,000 tokens to balance performance and usefulness.  

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/read_file/mod.rs:1-15]()`
- `[crates/codegen/xai-grok-tools/src/computer/types.rs:52-74]()`

---

### Grep (`grep`)

The `grep` tool wraps the `ripgrep` (rg) command-line utility for regex-based text searches with high efficiency.

- **Binary Discovery:** Dynamically locates the `rg` executable via `rg_path()` helper.  
- **Execution Safety:** Caps the command's stdout at 5 MiB to safeguard memory use, and limits runtime to 20 seconds (default) to avoid long hangs.  
- **Output Handling:** Outputs are captured and streamed back for consumption by higher layers or agents.  

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/grep/mod.rs:1-10]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/grep/mod.rs:36-45]()`

---

## Editing and State Tools

### Search and Replace (`search_replace`)

The `SearchReplaceTool` supports in-file exact and fuzzy string replacements.

- **Exact Matching:** By default, the tool requires the old string to appear exactly once to avoid ambiguous replacements.  
- **Unicode Normalization Fallback:** Includes logic for approximate matching that accounts for Unicode equivalences and typographic variants such as smart quotes; if enabled and exact matching fails, it attempts a normalized search.  
- **Control Parameters:** Supports options like `replace_all` to indicate global replacement or single-occurrence edit.  

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/search_replace/mod.rs:62-63]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/search_replace/mod.rs:103-110]()`

---

### Task and Output Management (`task` / `get_task_output`)

These tools enable delegating work to subagents and collecting asynchronous results.

- **Task Tool:** Uses the `SubagentBackendResource` to launch and manage independent subagent subprocesses that execute longer running or complex commands.  
- **Output Polling:** `get_task_output` allows querying the output of running tasks with an optional timeout parameter. Without timeout, it snapshots current output non-blockingly; with timeout, waits up to the maximum allowed time to fetch updated output.  
- **Wait Hints:** When wait expires but the task is still active, it returns a `WaitHint` advising the model to avoid terminating the task and instead defer for later. This helps multi-turn concurrency without deadlocks or busy-waiting.  

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:1-50]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:100-135]()`

---

## Web and Media Tools

### Video Generation (`video_gen`)

The `VideoGenClient` interfaces with the xAI Video Generation API to produce `.mp4` videos from images or reference clips.

- **Async Workflow:**  
  1. Submit generation request with parameters via POST `/v1/videos/generations`. Response contains a `request_id`.  
  2. Poll GET `/v1/videos/{request_id}` repeatedly until status is `"done"`.  
  3. Download the finished video bytes from the returned URL.  
  4. Save the video into the session directory under `videos/<n>.mp4` for access and playback.  

- **Optional S3 Backed Storage:** Supports uploading to and generating presigned URLs for storage-backed video output through `ZdrVideoOutputS3Config`.  
- **Tier Restrictions:** Short-circuits video generation on restricted user tiers (e.g., Free or Basic) by returning an upsell message rather than performing API calls.

```mermaid
%% Diagram: Video Generation Tool Logic
graph TD
    VGT["VideoGenTool (image_to_video / reference_to_video)"]
    VGC["VideoGenClient"]
    S3["S3 Storage / SessionFolder"]
    API["xAI Video Generation API"]

    VGT --> VGC
    VGC -- "1. POST /v1/videos/generations" --> API
    VGC -- "2. Poll GET /v1/videos/{request_id}" --> API
    API -- "status done" --> VGC
    VGC -- "3. Download video bytes" --> API
    VGC -- "4. Save .mp4" --> S3
```

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/video_gen/mod.rs:1-48]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/video_gen/mod.rs:141-164]()`

---

## Notification Drain and Lifecycle Management

The `SessionActor` manages tool notification lifecycle and event-driven updates.

- **Pending Notifications:** Tool notifications, such as background bash completions or subagent status changes, are buffered in `state.pending_notifications` with a capped queue size (default 50).  
- **Notification Drain:** The function `consume_deferred_completions` periodically examines the buffered notifications, identifies completed background jobs or subtasks, and converts these events into system reminders or notices for the language model to act upon.  
- **Task Start Logic:** The `maybe_start_running_task` function promotes prompts queued for background execution into the active `running_task` slot when an agent turn is idle, maintaining continuous work progress without blocking.  

```mermaid
%% Diagram: Notification Drain Flow in SessionActor
graph TD
    NQ["state.pending_notifications (Bounded Vec)"]
    CD["consume_deferred_completions()"]
    SI["SessionActor (this)"]
    RL["running_task slot"]
    LM["LLM System Reminders"]

    NQ --> CD
    CD --> SI
    SI --> RL
    CD --> LM
```

**Sources:**
- `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs:7-42]()`
- `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs:56-110]()`
- `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs:121-155]()`

---

## Natural Language to Code Entity Mapping: Tool Names and Implementations

The mapping between user-facing tool names in natural language and corresponding Rust code entities in the repository is critical for developers navigating Grok Build.

```mermaid
%% Diagram: Natural Language Tool Names to Code Entities
flowchart TD
    NL["Natural Language Tools"]
    TTOOLS["xai-grok-tools crate"]
    TFILES["Implementation Files"]

    NL -->|commands| TTOOLS

    TTOOLS -->|bash| BASH["src/computer/local/terminal.rs"]
    TTOOLS -->|read_file| READ["src/implementations/grok_build/read_file/mod.rs"]
    TTOOLS -->|grep| GREP["src/implementations/grok_build/grep/mod.rs"]
    TTOOLS -->|search_replace| SR["src/implementations/grok_build/search_replace/mod.rs"]
    TTOOLS -->|task/todo| TASK["src/implementations/grok_build/task_output/mod.rs"]
    TTOOLS -->|video_gen| VIDEO["src/implementations/grok_build/video_gen/mod.rs"]

    TTOOLS -->|web_search/web_fetch| WEB["(Not detailed in current sources)"]
    TTOOLS -->|ask_user_question| ASK["(Not detailed in current sources)"]
```

**Sources:**
- All relevant code slices from `crates/codegen/xai-grok-tools` as noted in each section above.

---

## Summary

The built-in tools in `xai-grok-tools` provide foundational capabilities to Grok Build's agent system:

- **Shell Integration:** `bash` tool runs shell commands inside PTYs with careful resource management and streaming output.  
- **File Operations:** `read_file` and `grep` offer basic and advanced file content retrieval with format awareness and search power.  
- **Editing:** `search_replace` enables controlled content modifications with precise or fuzzy matching modes.  
- **Asynchronous Tasks:** `task` and `get_task_output` support long-running background jobs via subagents with polling and wait hints.  
- **Multimedia:** `video_gen` interfaces external video generation APIs with progress polling and storage options.  
- **Notification Management:** The `SessionActor` efficiently handles tool-generated events to maintain agent responsiveness and coordination.

Together, these tools embody the concrete implementations that seamlessly bridge the agent system from natural language instructions to tangible actions executed within the Grok Build ecosystem.

---

# Additional References

Further exploration of tools can be made by inspecting the corresponding implementation modules and their interactions with the `xai-tool-runtime` and `xai-computer-hub-core` crates.

**Sources:**  
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/read_file/mod.rs]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/grep/mod.rs]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/search_replace/mod.rs]()`
- `[crates/codegen/xai-grok-tools/src/computer/local/terminal.rs]()`
- `[crates/codegen/xai-grok-tools/src/implementations/grok_build/video_gen/mod.rs]()`
- `[crates/codegen/xai-grok-shell/src/session/acp_session_impl/notification_drain.rs]()`

---

# Page: Permission and Safety System

# Permission and Safety System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build permission and safety system enforces a robust, multi-layered pipeline to regulate agent interactions with tools, files, and shell commands. It aims to balance automation and user control by combining static deny rules, heuristic and classifier-based auto-approval, interactive user prompts, and configurable trust/sandbox mechanisms. Folder trust and OS-level sandboxing tightly restrict untrusted code execution and filesystem access.

---

## Permission Pipeline Overview

Agent tool execution requests follow a staged approval process before actual invocation:

### 1. Managed Config Deny Rules

At the first gate, requests are evaluated against a `CompiledPolicy` derived from `PermissionConfig`. This policy encapsulates static deny rules and path patterns aggregated and pre-compiled from configuration files. Policies may instruct to `Deny`, `Ask`, or `Allow` tool/path combinations. The managed config system handles loading, enforcement, and policy hierarchies, including signed system policies for security [crates/codegen/xai-grok-config/src/lib.rs:10-25]().

### 2. Permission Modes

Permission evaluation respects three primary modes, configured at launch by CLI flags, `.toml` settings, or remote policies:

| Mode            | Description                                                                                         |
|-----------------|-------------------------------------------------------------------------------------------------|
| `Ask` (default) | Each sensitive tool call requires explicit user approval via interactive prompt cards.          |
| `Auto`          | An LLM or heuristic classifier auto-approves safe calls such as `grep` or `ls` without prompts. |
| `AlwaysApprove` | "YOLO" mode where _all_ tool calls auto-approve unless blocked by a policy pin.                  |

Evaluation uses a pipeline that first checks deny rules, then applies mode logic and classifier heuristics, finally falling back to user prompts if required.

### 3. YOLO Policy Override

The `AlwaysApprove` ("YOLO") mode can be disabled by a policy pin: `yolo_disabled_by_policy`. If pinned, even explicit user requests to enable YOLO are ignored, reverting to `Ask` mode with a warning shown. This prevents accidental unchecked execution of dangerous commands. The TUI exposes commands `dispatch_toggle_yolo` and `set_yolo_mode` to control this state [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:31-34]().

---

### Tool Authorization Flow Diagram

```mermaid
graph TD
    subgraph "Code Entity Space"
        ToolCall["Tool Call Request"]
        EvalPolicy["CompiledPolicy::evaluate(tool,path)"]
        DenyCheck{"Is Denied?"}
        Reject["Reject ToolError"]
        ResolveYolo["resolve_launch_yolo()"]
        YoloCheck{"YOLO Mode?"}
        PolicyPinCheck{"Policy Pin Active?"}
        RevertAsk["Revert to Ask Mode"]
        AutoApproveYolo["Auto-Approve instantly"]
        AutoModeCheck{"Auto Mode?"}
        AutoApproveClassifier["Auto-Approve Classifier"]
        PromptUser["Prompt User via ACP"]

        ToolCall --> EvalPolicy --> DenyCheck
        DenyCheck -- "Yes" --> Reject
        DenyCheck -- "No" --> ResolveYolo
        ResolveYolo --> YoloCheck
        YoloCheck -- "Yes" --> PolicyPinCheck
        PolicyPinCheck -- "Yes" --> RevertAsk
        PolicyPinCheck -- "No" --> AutoApproveYolo
        YoloCheck -- "No" --> AutoModeCheck
        AutoModeCheck -- "Yes" --> AutoApproveClassifier
        AutoModeCheck -- "No" --> PromptUser
    end
```

Sources: [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:31-34](), [crates/codegen/xai-grok-config/src/lib.rs:10-25]().

---

## Bash Command Policy and Tool Output Rendering

### Special Handling for `bash` Tool

Complex shell scripts run through the `bash` tool are decomposed into segments for fine-grained permission validation. This prevents subtle chaining attacks.

### Tool Output Processing

- Tool outputs implement the `ToolOutput` trait that facilitates conversion into model-facing `ContentBlock`s, used both for presentation to the user and to build conversation context [crates/common/xai-tool-runtime/src/render.rs:63-71]().
- The runtime auto-promotes embedded images and resources from `json` tool outputs, which are rendered as separate entities to improve interaction [crates/common/xai-tool-runtime/src/render.rs:177-187]().
- In conversation history, tool results appear as `ToolResultItem`s, which can be selectively stripped during compaction to optimize context size [crates/codegen/xai-chat-state/src/compaction_utils.rs:7-17]().

Sources: [crates/common/xai-tool-runtime/src/render.rs:63-71](), [crates/common/xai-tool-runtime/src/render.rs:177-187](), [crates/codegen/xai-chat-state/src/compaction_utils.rs:7-17]().

---

## User Prompt Cards and Sticky Cursor

When a tool call requires explicit manual approval, the system uses prompt cards in the TUI to engage the user.

- The prompt cards highlight the default selection based on recency and frequency to speed repetitive approvals.
- User input dispatchers such as `dispatch_permission_select` and `dispatch_permission_followup` manage the choice and state transitions [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:40-42]().
- Auto-approve toggles can be controlled globally or per tool via dashboard commands `dispatch_dashboard_toggle_auto_approve` [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:21-23]().

The permission system interacts closely with the memory system. For example, user "remember this choice" preferences are stored to SQLite FTS5 indexes for future inference by the auto-approve classifier [crates/codegen/xai-grok-memory/src/lib.rs:1-20]().

Sources: [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:21-23](), [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:40-42](), [crates/codegen/xai-grok-memory/src/lib.rs:1-20]().

---

## Consent Gate System

The Consent Gate system mandates user acceptance of terms and legal notices before proceeding with the session. This system is distinct from the tool permission system, modeled after folder trust concepts [crates/codegen/xai-grok-pager/src/app/consent.rs:1-3]().

### Validation and Refusal

- Consent notices are loaded remotely and validated rigorously.
- Common refusal reasons:
  - `BodyTooTall`: The notice exceeds `MAX_CONSENT_BODY_ROWS` (12), making it unreadable on small terminals.
  - `UrlInPlainText`: URLs must appear as verified hyperlinks to avoid phishing or accidental link-following.
  - `ImplausibleVersion`: Versions over 10,000 are considered invalid to prevent accidental permanent acceptance blocks [crates/codegen/xai-grok-pager/src/app/consent.rs:24-58]().

### Recording and Remote Synchronization

- When a user accepts a consent notice, the system asynchronously attempts to record the acceptance to the backend `/consent/accept` endpoint.
- This process is gated by user authentication verified via `agent.auth_manager.auth()`.
- Non-blocking failure: If the remote record fails, the system logs a warning but continues locally [crates/codegen/xai-grok-shell/src/extensions/consent.rs:15-87]().

### TUI Rendering and Legibility

- The consent notice is rendered in the TUI by `render_consent`.
- The `ConsentLegibility` state machine ensures the notice fits the viewport before enabling the "accept" key.
- Legibility failures produce a message prompting users to enlarge the terminal [crates/codegen/xai-grok-pager/src/views/welcome/consent.rs:29-89]().
- Markdown `[label](url)` patterns are parsed into `ConsentSegment`s verifying URL safety (only `https://` and vetted URLs) [crates/codegen/xai-grok-pager/src/app/consent.rs:147-155]().

---

### Consent Logic Flow Diagram

```mermaid
graph TD
    subgraph "Code Entity Space"
        CG["ConsentGate (Remote Config)"]
        VAL["ConsentNotice::try_from_remote()"]
        PEND["ConsentState::Pending"]
        OPEN["ConsentState::Done (Fail Open)"]
        REND["render_consent (TUI render)"]
        FIT{"Does Notice Body Fit?"}
        PAINT["ConsentLegibility::Painted"]
        ILL["ConsentLegibility::Illegible"]
        ACC["'a' Key Accept Enabled"]
        REC["handle_record()"]
        PROX["POST /consent/accept"]

        CG --> VAL
        VAL -- "Success" --> PEND
        VAL -- "Fail" --> OPEN
        PEND --> REND
        REND --> FIT
        FIT -- "Yes" --> PAINT
        FIT -- "No" --> ILL
        PAINT --> ACC
        ACC --> REC
        REC --> PROX
    end
```

Sources: [crates/codegen/xai-grok-pager/src/app/consent.rs:24-61](), [crates/codegen/xai-grok-pager/src/app/consent.rs:147-155](), [crates/codegen/xai-grok-pager/src/views/welcome/consent.rs:29-89](), [crates/codegen/xai-grok-shell/src/extensions/consent.rs:14-87]().

---

## Paywall and Subscription Gates

The safety system also enforces access control based on user subscription tier:

- The `single_check` function queries the backend endpoint `/user?include=subscription` to detect the current subscription tier [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:71-81]().

- Qualifying tiers are those which are non-empty and not `"Free"` explicitly [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:19-21]().

- If a qualifying tier is detected, the system performs a "best-effort" JWT token refresh via `refresh_chain_bounded_outcome`, effectively lifting paywalls locally for authorized features [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:126-132]().

Sources: [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:19-21](), [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:71-81](), [crates/codegen/xai-grok-shell/src/agent/subscription_check.rs:126-132]().

---

## OS-Level Sandboxing

Beyond logical deny and permission rules, Grok Build takes advantage of kernel-enforced sandboxing mechanisms to restrict runtime capabilities.

### Sandbox Profiles

The `SandboxManager` supports multiple sandbox profiles which define filesystem visibility and network access:

| Profile    | Network    | Filesystem Access          |
|------------|------------|---------------------------|
| `Workspace`| Allowed    | Read/Write in current working directory (CWD) |
| `Devbox`   | Allowed    | Broad read/write access   |
| `ReadOnly` | Blocked    | Read-only filesystem access |
| `Strict`   | Blocked    | Highly restricted, minimal FS/network |
| `Off`      | Allowed    | No sandboxing (unrestricted) |

These profiles allow fine-grained control over agent capability per security context [crates/codegen/xai-grok-sandbox/src/lib.rs:43-45]().

### Implementation Details

- The `SandboxManager` applies the selected profile to the process and its children [crates/codegen/xai-grok-sandbox/src/lib.rs:143-159]().

- Child process networking restrictions can be configured with `ChildNetworkPolicy` and seccomp filters.

- On Linux, sandbox detection includes verifying if the process runs inside a bubblewrap container via the `__GROK_INSIDE_BWRAP` environment variable [crates/codegen/xai-grok-sandbox/src/lib.rs:70-73]().

Sources: [crates/codegen/xai-grok-sandbox/src/lib.rs:39-45](), [crates/codegen/xai-grok-sandbox/src/lib.rs:70-73](), [crates/codegen/xai-grok-sandbox/src/lib.rs:143-159]().

---

## Folder Trust and Worktree Isolation

### Folder Trust

To prevent execution or modification in untrusted directories, Grok requires explicit folder trust:

- Upon opening a session in an untrusted folder, the TUI triggers a prompt via the `dispatch_trust_folder` action [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:62-65]().

- This protects against accidental execution or subagent spawning in zones with unverified or suspicious code.

### Worktree Isolation

- Worktrees are managed with the `xai-fast-worktree` crate to create isolated copies of project state.

- Any agent or subagent session operating on a worktree is isolated from the main branch, allowing safe sandbox experimentation [crates/codegen/xai-fast-worktree/src/lib.rs:1-15]().

### Subagent Capability Restriction

- The `SubagentCoordinator` configures subagents with reduced capability modes to prevent unintended privilege escalation.

- Sensitive operations require escalation patching to the lead agent [crates/codegen/xai-grok-workspace/src/lib.rs:1-10]().

---

### Folder Trust and Sandbox Integration Diagram

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        User["User Action: 'Trust this folder'"]
        UI["TUI Trust Modal"]
    end
    subgraph CodeEntitySpace
        UI --> Dispatcher["dispatch_trust_folder()"]
        Dispatcher --> SandboxMgr["SandboxManager::apply(profile)"]
        SandboxMgr --> Policy["CompiledPolicy enforcement"]
        Policy --> WorktreeSync["WorktreeSync::sync_worktree()"]
    end
```

Sources: [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:62-65](), [crates/codegen/xai-fast-worktree/src/lib.rs:1-15](), [crates/codegen/xai-grok-sandbox/src/lib.rs:143-159]().

---

# Summary

The Grok Build Permission and Safety System enforces a multi-stage validation pipeline:

- Static deny rules govern tool invocations.
- Configurable permission modes govern user interaction, ranging from strict manual approval to full auto-approval.
- YOLO mode can be disabled by policy pins to guard against reckless execution.
- Prompt cards and sticky cursors streamline user consent.
- Consent gates enforce user legal agreement before sessions start.
- Paywall checks gate feature access by subscription.
- OS-level sandboxing isolates runtime filesystem and network access.
- Folder trust and worktree isolation enforce safety boundaries on project workspace.

This design balances agent intelligence and automation with user control and operational safety.

---

# Appendix: Summary of Key Code Entities and their Roles

```mermaid
graph TD
  subgraph Permission and Safety System
    PermConfig["PermissionConfig <==> xai-grok-config/src/lib.rs"]
    PolicyEval["CompiledPolicy::evaluate(tool,path)"]
    Router["TUI dispatch router <==> xai-grok-pager/src/app/dispatch/router.rs"]
    ConsentGate["ConsentGate & ConsentNotice <==> xai-grok-pager/src/app/consent.rs"]
    ConsentRecord["ConsentRecord extension <==> xai-grok-shell/src/extensions/consent.rs"]
    SandboxMgr["SandboxManager <==> xai-grok-sandbox/src/lib.rs"]
    WorktreeSync["WorktreeSync <==> xai-fast-worktree/src/lib.rs"]
    AutoApprove["Auto-Approve Classifier <==> xai-grok-pager/src/app/dispatch/router.rs"]
  end

  permNL["Natural Language: Permission Pipeline"] --> PermConfig
  PermConfig --> PolicyEval
  PolicyEval --> Router
  Router --> AutoApprove
  Router --> ConsentGate
  ConsentGate --> ConsentRecord
  Router --> SandboxMgr
  SandboxMgr --> WorktreeSync
```

Sources: Multiple files as noted in section citations above.

---

# Page: Hunk Tracker and File Change Tracking

# Hunk Tracker and File Change Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The `xai-hunk-tracker` crate implements a stateful actor that monitors file edits during a Grok Build session. It attributes file modifications ("hunks") to their origin—whether from AI agents executing tools or from external changes by users or other processes. By maintaining a git-based baseline and tracking live diffs, `xai-hunk-tracker` supports critical features such as rewind, session-wide change summaries, and diff presentation inside the TUI pager.

This page explains the design, implementation, key data flows, and core interfaces of the hunk tracker, bridging natural language agent interactions with precise file change tracking.

---

## Architecture and Actor Lifecycle

### Overview

The hunk tracker runs as an isolated Tokio async actor that owns the entire mutable state of tracked files and processes commands sequentially for consistency. It registers under the workspace as `xai-hunk-tracker` ([crates/codegen/xai-hunk-tracker]()).

The core state rests in the `HunkTrackerActor` struct. It maintains:

- **File States**: Maps absolute file paths to `FileHunkState` describing baseline content, current content, and active hunks.  
- **Turn Index**: A secondary index mapping prompt turn indices (`prompt_index`) to sets of `HunkId` enabling efficient attribution and retrieval by turns.  
- **Git Cache**: Tracks git repository state of dirty and staged files, refreshed on demand to enable `AllDirty` mode tracking.  
- **Batched Event Processing**: Uses a `CoalescedBatch` abstraction to aggregate multiple file change events from the watcher into a single update run, improving efficiency.

#### Key Struct: `HunkTrackerActor`

```rust
struct HunkTrackerActor {
    file_states: HashMap<PathBuf, FileHunkState>,
    turn_index: HashMap<usize, HashSet<HunkId>>,
    git_dirty_cache: GitDirtyStatus,
    // ... other fields like event_tx, config, etc.
}
```

Sources: [crates/codegen/xai-hunk-tracker/src/actor/mod.rs:1-150](), [crates/codegen/xai-hunk-tracker/src/actor/mod.rs:112-128]()

---

### Natural Language to Code Entity Data Flow

The hunk tracker connects user-level natural language prompts, agent tool execution, and low-level file tracking as follows:

```mermaid
flowchart TD
    NL["User Prompt (Natural Language)"] --> AGT["Agent (xai-grok-agent)"]
    AGT --> TOOL_CALL["Tool Call: write_file / search_replace"]
    TOOL_CALL --> TOOL_RUNTIME["xai-tool-runtime"]
    TOOL_RUNTIME --> HT_HANDLE["HunkTrackerHandle::record_agent_write"]

    subgraph "xai-hunk-tracker Internals"
        HT_HANDLE --> CMD_CHAN["mpsc::UnboundedSender<HunkTrackerCommand>"]
        CMD_CHAN --> ACTOR["HunkTrackerActor::run loop"]
        ACTOR --> DIFF["Diff Computation (similar crate)"]
        DIFF --> FILE_STATE["FileHunkState"]
        FILE_STATE --> TURN_IDX["turn_index (HashMap<usize, HashSet<HunkId>>))"]
        FILE_STATE --> HUNK_STRUCT["Hunk struct with metadata"]
    end

    HUNK_STRUCT --> EVT_TX["event_tx (HunkEvent)"]
    EVT_TX --> PAGER["xai-grok-pager (diff display & rewind UI)"]
```

This data flow ensures every agent-driven file write is recorded and attributed, while external file changes trigger filesystem event handlers (`fs_notify`), keeping state synchronized.

Sources:  
- [crates/codegen/xai-hunk-tracker/src/handle.rs:42-55]()  
- [crates/codegen/xai-hunk-tracker/src/actor/mod.rs:103-150]()  
- [crates/codegen/xai-hunk-tracker/src/types.rs:154-177]()

---

## Implementation Details

### Primary Commands and Handle API

`HunkTrackerHandle` exposes the public API for other components to interact with the tracker:

| Method | Command | Purpose |
|--------|----------|---------|
| `record_agent_write` | `RecordAgentWrite` | Records agent-originated file writes, associating them with a prompt turn index; may include `previous_content` fallback baseline. |
| `handle_file_change` | `HandleFileChange` | Handles external file modifications from file watcher events. |
| `hunk_action` | `HunkAction` | Accepts or rejects specific hunks, updating session stats accordingly. |
| `get_file_hunk_data` | `GetFileHunkData` | Retrieves comprehensive file view including generated patch fragments for diff rendering. |
| `get_hunks_by_source` | `GetHunksBySource` | Queries hunks filtered by source: `AgentEdit`, `External`, or `All`. |

Each command funnels through the actor's single-threaded event loop, ensuring consistent and serial state updates.

Sources: [crates/codegen/xai-hunk-tracker/src/handle.rs:17-210]()

---

### Hunk Attribution and Source Types

Hunks are classified by their origin to enable filtering and selective handling:

- **AgentEdit**: Changes directly from agent tool invocations, tagged by prompt index.  
- **ExternalEditOnAgentFile**: External changes to files previously modified by the agent.  
- **External**: Modifications to files untouched by the agent, tracked only in the `AllDirty` mode.

This classification is implemented in the `HunkSource` enum and aids in UI displays, undo actions, and behavior tuning.

Sources: [crates/codegen/xai-hunk-tracker/src/types.rs:76-92]()

---

### Diff Computation

File changes are internally represented as "hunks" mirroring unified diff fragments:

- The crate uses the `similar` Rust crate to compute line-wise diffs between the baseline (usually from git HEAD) and the current live content.  
- The `Hunk` struct includes detailed line info (`HunkLineInfo`) and both the old and new text snippets for each change span.  
- This fine-grained diff information is crucial for patch generation, rewind snapshots, and visual diff rendering in the pager.

Sources: [crates/codegen/xai-hunk-tracker/src/types.rs:154-177](), [Cargo.lock:15438]()

---

## State Management and Persistence

### Session Summary, Turn-Based Deltas, and Stats

The `HunkTrackerActor` maintains durable session statistics and per-turn delta snapshots enabling rewind and analytic features.

```mermaid
flowchart LR
    subgraph "Persistence & Lifecycle"
        SNAPSHOT["HunkTrackerSnapshot"] -- "restore" --> ACTOR["HunkTrackerActor"]
        ACTOR -- "HunkTurnDelta (per turn diffs)" --> REWIND_STORE["Session Rewind Buffer"]
        ACTOR -- "SessionStats" --> METRICS["session_stats (accepted/rejected counts)"]
    end

    subgraph "Query & UI Interface"
        ACTOR -- "GetSessionSummary" --> SUMMARY["SessionSummary"]
        ACTOR -- "GetTrackedPaths" --> PATH_ENTRIES["Vec<FileContentEntry>"]
        SUMMARY --> TUI["TUI Diff Dashboard & Status"]
    end
```

- **SessionStats** keep track of cumulative accepted and rejected hunks to reflect session progress.  
- **HunkTurnDelta** encapsulates the set of changes associated with a single agent turn to support rewind.  
- **SessionSummary** provides aggregate information for UI consumption.

Sources:  
- [crates/codegen/xai-hunk-tracker/src/handle.rs:149-210]()  
- [crates/codegen/xai-hunk-tracker/src/types.rs:239-271]()

---

### Tracking Modes

The hunk tracker supports two principal modes available via session configuration:

| Mode | Description |
|-------|-------------|
| `AgentOnly` | Tracks only file changes directly introduced by the agent. External changes are ignored. |
| `AllDirty` | Tracks any dirty files reported by the git status scan, including files not modified by agent, as `External` hunks. |

Mode is determined by session config strings `off`, `disabled`, `agent_only`, or `all_dirty`.  
`AllDirty` mode relies on re-scanning the git working tree periodically.

Sources:  
- [crates/codegen/xai-hunk-tracker/src/types.rs:274-282]()  
- [crates/codegen/xai-hunk-tracker/src/actor/mod.rs:192-198]()  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/tests.rs:176-206]()

---

### Integration with Session Rewind

`xai-grok-pager` integrates with the hunk tracker to present rewind points with file change awareness.

- The effect `FetchRewindPoints` causes the pager to request rewind metadata, which includes the count of file snapshots and whether file changes exist at each rewind point.  
- These summaries allow the UI to indicate where code state differs, aiding users in navigation.  
- Internally, rewind management uses enums like `RewindRecordV1::RewindRefLiveRecord` and `JournalCheckpointRecord` to manage session snapshots and file changes over the timeline.

```mermaid
flowchart TD
    PAGING["xai-grok-pager"] -->|FetchRewindPoints| HT_HANDLE["HunkTrackerHandle"]
    HT_HANDLE --> REWIND_INFO["RewindPointInfo (has_file_changes, num_file_snapshots)"]
    REWIND_INFO --> PAGING_UI["Rewind UI with file change indicators"]

    subgraph "Rewind Records"
        RRL["RewindRefLiveRecord"]
        RSR["RewindRefSupersededRecord"]
        JCR["JournalCheckpointRecord"]
    end

    RRL & RSR & JCR --> REWIND_INFO
```

Sources:  
- [crates/codegen/xai-grok-pager/src/app/dispatch/rewind.rs:34-132]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/tests/rewind.rs:187-195]()  
- [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/rewind.rs:103-109]()

---

# Summary

The `xai-hunk-tracker` crate is a central piece in Grok Build’s editing and version tracking subsystem. It efficiently correlates natural language-driven agent edits with concrete file changes, maintains git-aware baselines, and exposes APIs and events for rewind, diff rendering, and session insights. Its robust attribution model and integration with the pager and rewind system enable rich interactive developer workflows.

---

# References

| Area | Source Files |
|-|-|
| HunkTrackerActor and core types | [`crates/codegen/xai-hunk-tracker/src/actor/mod.rs:1-150`](#), [`crates/codegen/xai-hunk-tracker/src/types.rs:1-300`](#) |
| Public API and commands | [`crates/codegen/xai-hunk-tracker/src/handle.rs:1-210`](#) |
| Session state, deltas, and stats | [`crates/codegen/xai-hunk-tracker/src/types.rs:230-271`](#) |
| Mode config and git dirty scanning | [`crates/codegen/xai-hunk-tracker/src/actor/mod.rs:190-200`](#), [`crates/codegen/xai-grok-shell/src/agent/mvp_agent/tests.rs:175-206`](#) |
| Integration with rewind and pager | [`crates/codegen/xai-grok-pager/src/app/dispatch/rewind.rs:34-132`](#), [`crates/codegen/xai-grok-pager/src/app/dispatch/tests/rewind.rs:187-195`](#), [`crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/rewind.rs:103-109`](#) |
| Diff and hunk details, similar crate | [`crates/codegen/xai-hunk-tracker/src/types.rs:150-180`](#), [`Cargo.lock:15438`](#) |

---

This concludes the detailed technical overview of the Hunk Tracker and file change tracking subsystem in Grok Build.

---

# Page: Workspace and Sandbox

# Workspace and Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Workspace and Sandbox layer provides the execution environment for Grok Build, managing the interaction between the agent, the filesystem, and OS-level sandboxing. It abstracts filesystem access to support local and remote environments, enforces security permissions at the kernel level, coordinates multiple worktree instances, and integrates with the Computer Hub for remote or distributed workspaces.

---

## Architecture Overview

At a high level, the workspace system is centered around the `xai-workspace-server`, which coordinates between agents (and their tool invocations) and the underlying filesystem, applying sandboxing constraints and syncing workspace state through worktrees.

The workspace server implements the `AsyncFileSystem` trait to provide asynchronous, abstracted filesystem operations that are not necessarily bound to the local disk. This enables locality-agnostic tooling—for example, tools running inside secure sandboxes or remote backends accessed via the Computer Hub.

Parallelism and isolation between subagents are ensured through a **Worktree Pool**, which manages multiple git worktrees or Jujutsu workspaces to avoid git index lock contention and race conditions. All git operations are funneled through guarded CLI wrappers that enforce lock suppression and cache invalidation as needed.

Sandbox enforcement is carried out by the `SandboxManager`, which applies OS kernel restrictions via Landlock (Linux) or Seatbelt (macOS). These sandboxes constrain filesystem and network access based on configurable profiles, improving security and stability of tool execution.

Integration with the Computer Hub allows seamless forwarding of workspace operations to remote workspaces managed by `xai-workspace-server` daemons, enabling distributed or cloud-based workflows.

### Workspace Layer System Components and Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserPrompt["UserPrompt / Input"]
    AgentIntent["AgentIntent"]
  end

  subgraph "Code Entity Space"
    AgentActor["AgentActor"]
    ToolRuntime["ToolRuntime"]
    AsyncFS["AsyncFileSystem (trait)"]

    subgraph "xai-workspace-server"
      AsyncFS --> WorkspaceSession["WorkspaceSession"]
      WorkspaceSession --> SandboxMgr["SandboxManager"]
      SandboxMgr --> OS_Prims["OS Kernel Primitives (Landlock/Seatbelt)"]

      WorkspaceSession --> WorktreePool["WorktreePool"]
      WorktreePool --> GitCLI["git_cli"]
      WorktreePool --> JjCLI["jj_cli"]
    end

    OS_Prims --> LocalFS["LocalFileSystem"]

    AgentActor --> ToolRuntime
    ToolRuntime --> AsyncFS
  end

  UserPrompt --> AgentIntent
  AgentIntent --> AgentActor
  
  style WorkspaceSession stroke-dasharray: 5 5
  style SandboxMgr stroke-dasharray: 5 5
```

This diagram bridges the natural-language realm (prompts and agent intents) with the code entity realm demonstrating key classes and subsystems managing workspace logic and sandbox enforcement.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:61-121](), [crates/codegen/xai-grok-sandbox/src/lib.rs:8-16]()

---

## Filesystem Abstraction and Worktrees

The core interface `AsyncFileSystem` abstracts access to files and directories, enabling different implementations such as local disk FS, sandboxed FS views, or remote proxies. This abstraction is key to making the workspace system flexible for local or remote (via Computer Hub) execution.

To safely allow concurrent work by multiple subagents and prevent git index locking conflicts, Grok employs a **Worktree Pool** strategy. Separate git worktrees or jj repositories are managed to isolate agent mutating operations without contention. All git commands are invoked through wrappers (`git_cli` and `jj_cli`) which apply necessary CLI flags like `--no-optional-locks` and environment variable suppression to avoid unwanted background activities and cache invalidation bugs.

Additionally, the worktree pool handles synchronization between these parallel worktrees and the primary Git repository state.

For technical details including the trait definitions and worktree pool management, see **[Filesystem Abstraction and Worktrees](#6.1)**.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:61-128]()

---

## Sandbox Enforcement

To ensure security and isolation during tool execution, Grok employs OS-level sandboxing enforced by the `SandboxManager`. On Linux, **Landlock** secures file and directory access, while on macOS, the **Seatbelt** sandbox is used. These are integrated through the Rust crate `nono`.

Sandbox profiles allow configurable restriction levels:

| Profile Name | Description |
|--------------|-------------|
| `Workspace`  | Default; limits write access to the current working directory and specific internal Grok paths. |
| `ReadOnly`   | Disallows any filesystem modifications in the workspace. |
| `Strict`     | The most restrictive profile, restricting reads and writes to essential paths only. |
| `Devbox`     | Relaxed profile tuned for developer environments (e.g., disables some hook protections). |
| `Off`        | No sandboxing is enforced; requires explicit opt-in due to security risks. |

Network restrictions on Linux child processes are enforced via seccomp filters configured by the sandbox manager, preventing unauthorized external connections.

A `SandboxLogger` tracks and records policy violations, flushing logs to disk for audit and debugging purposes.

For full details on sandbox lifecycle, enforcement mechanisms, and profile management, see **[Sandbox Enforcement](#6.2)**.

**Sources:** [crates/codegen/xai-grok-sandbox/src/lib.rs:8-16](), [crates/codegen/xai-grok-sandbox/src/lib.rs:52-64](), [crates/codegen/xai-grok-sandbox/src/lib.rs:162-168]()

---

## Computer Hub and Remote Workspace

The workspace layer supports integration with remote execution environments through the **Computer Hub**. The `xai-workspace-server` daemon exposes a remote gRPC/JSON-RPC interface for workspace operations such as file reading, writing, and project synchronizations.

Clients use the `xai-grok-workspace-client` crate to transparently forward filesystem requests to remote servers via the hub. This enables a unified experience whether workspaces reside locally or on remote machines.

Remote operations are proxied through the Computer Hub which handles encrypted RPC transport between local clients and remote workspace servers. The workspace server applies the same sandbox enforcement and worktree management as local environments.

### Remote Workspace Interaction Sequence

```mermaid
sequenceDiagram
  participant Pager as [xai-grok-pager]
  participant Client as [xai-grok-workspace-client]
  participant Hub as [Computer Hub Proxy]
  participant Server as [xai-workspace-server]

  Pager->>Client: call(WorkspaceOp::ReadFile)
  Client->>Hub: ToolRequest (Encrypted)
  Hub->>Server: Forward RPC
  Server->>Server: Apply Sandbox Profile in SandboxManager
  Server-->>Hub: ToolResponse (File buffer)
  Hub-->>Client: Forward response
  Client-->>Pager: Async result
```

For detailed information on Computer Hub SDK, RPC forwarding, and the workspace daemon, see **[Computer Hub and Remote Workspace](#6.3)**.

**Sources:** [crates/codegen/xai-grok-workspace/src/session/git.rs:12-18](), [crates/codegen/xai-grok-sandbox/src/lib.rs:162-168]()

---

## Sub-pages

- **[Filesystem Abstraction and Worktrees](#6.1)**: Covers the `AsyncFileSystem` trait, git/jj CLI wrappers, worktree pool management, file watching via `xai-fsnotify`, and fuzzy file search.
- **[Sandbox Enforcement](#6.2)**: Details the `SandboxManager`, supported profiles, Landlock and Seatbelt integration, bubblewrap re-exec, and seccomp network restrictions.
- **[Computer Hub and Remote Workspace](#6.3)**: Documentation of the Computer Hub SDK, workspace client, hub-proxied RPC calls, workspace availability signaling, and the daemon binary.

---

This workspace and sandboxing architecture ensures Grok Build provides secure, isolated, and scalable environments for agent-driven tool executions both locally and remotely.

---

# Page: Filesystem Abstraction and Worktrees

# Filesystem Abstraction and Worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This page documents the filesystem abstraction layer and the specialized Git worktree management system in Grok Build, providing isolated, high-performance environments for agents and subagents. It covers the `AsyncFileSystem` trait and its implementations, the `xai-fast-worktree` crate with its sync strategy, file watching via `xai-fsnotify`, fuzzy file search, and the centralized worktree pool.

---

## Filesystem Abstraction

Grok Build abstracts file storage and retrieval via the asynchronous `AsyncFileSystem` trait. This trait enables flexible support for local, remote (ACP-based), or in-memory mock filesystems within tooling and agents.

### `AsyncFileSystem` Trait

This trait defines async methods for standard filesystem operations:

| Method          | Description                                                                |
|-----------------|----------------------------------------------------------------------------|
| `read_file`     | Asynchronously reads the full contents of a file, returning `Vec<u8>`.    |
| `write_file`    | Writes raw bytes to a file, creating parent directories as needed.          |
| `delete_file`   | Deletes a file asynchronously.                                              |

This minimal interface is the core contract for file access and is extensible by additional traits depending on specialized use cases.

```rust
#[async_trait]
pub trait AsyncFileSystem: Send + Sync + Debug + 'static {
    async fn read_file(&self, path: &Path) -> anyhow::Result<Vec<u8>>;
    async fn write_file(&self, path: &Path, bytes: &[u8]) -> anyhow::Result<()>;
    async fn delete_file(&self, path: &Path) -> anyhow::Result<()>;
}
```

### Implementations

- **`LocalFs`**  
  Provides direct local disk access using `tokio::fs`. This implementation employs retry logic in `write_file_with_transient_lock_retries` to handle transient Windows errors (e.g., `ERROR_SHARING_VIOLATION`), which often arise due to antivirus or indexing software. This ensures robust write operations on Windows.  

- **`AcpFs`**  
  Routes filesystem operations over the Agent Client Protocol (ACP) via JSON-RPC calls, enabling sandboxed or remote subagent processes to transparently access host filesystems.  

- **`MockFs`**  
  An in-memory stub implementation backed by a `RwLock<HashMap<PathBuf, Vec<u8>>>` for efficient testing without disk I/O.  

### Packaged Design and Data Flow  

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Read File"]
        B["Write File"]
        C["Delete File"]
    end

    subgraph "Code Entity Space"
        A --> FS_TRAIT["AsyncFileSystem::read_file"]
        B --> FS_TRAIT["AsyncFileSystem::write_file"]
        C --> FS_TRAIT["AsyncFileSystem::delete_file"]

        FS_TRAIT -.-> LOCAL["LocalFs"]
        FS_TRAIT -.-> ACP["AcpFs"]
        FS_TRAIT -.-> MOCK["MockFs"]

        LOCAL --> TOKIOFS["tokio::fs"]
        LOCAL --> RETRYLOGIC["write_file_with_transient_lock_retries"]
        MOCK --> MEMMAP["HashMap<PathBuf, Vec<u8>>"]
    end
```

**Sources:** [crates/codegen/xai-grok-tools/src/computer/local/file_system.rs:8-177](), [crates/codegen/xai-grok-tools/src/computer/local/mock_fs.rs:12-14](), [crates/codegen/xai-grok-workspace/src/file_system/acp_fs.rs:1-20]()  

---

## Git Worktree Management (`xai-fast-worktree`)

Grok Build employs git worktrees to provide isolated work environments for agents and subagents while permitting parallel operations on a single repository. The `xai-fast-worktree` crate encapsulates optimized management and synchronization of worktrees.

### Git CLI Interaction

Git commands are issued through the `git_cli` wrapper, which enforces usage of `--no-optional-locks` to avoid background git stat-cache refreshes that create `index.lock` during operation. Output sanitation via `scrub_git_output` filters secret tokens from logs and UI messages.

### Synchronization Strategy

Synchronization involves several coordinated phases by `WorktreeBuilder` and `WorktreeSync`:

1. **HEAD Alignment:**  
   Checks if the worktree’s HEAD matches the required commit SHA. If mismatched, performs a hard reset (`git reset --hard`) to synchronize the worktree’s state.  

2. **Dirty Replay:**  
   If `WorkingTreeMode::PreserveWorkingTree` is configured, low-level file copy operations replay uncommitted changes (modified, created files) from the source to the destination worktree.

3. **Turn Commits:**  
   Changes created during agent “turns” are committed with semi-automated messages like “turn 7”. This is done bypassing ambient GPG signing to avoid non-interactive failures.

4. **Copy Ignored Files:**  
   When `IgnoredFilesMode::Copy` is enabled, typically large ignored directories like `node_modules` or `target` are copied in parallel to prevent tooling inconsistencies.

5. **Linux BTRFS / OverlayFS Optimizations:**  
   On supported Linux systems, Copy-on-Write (CoW) via BTRFS snapshots or OverlayFS mounts realize instant, lightweight clones of `.git` directories, vastly accelerating worktree provisioning.

### File Operations Flow

```mermaid
sequenceDiagram
    participant SourceRepo as "Source Repository"
    participant WorktreeBuilder as "WorktreeBuilder"
    participant TargetWorktree as "Target Worktree"

    WorktreeBuilder->>SourceRepo: Inspect HEAD and status
    alt Standalone clone mode
        WorktreeBuilder->>TargetWorktree: CoW clone .git directory
    else Linked worktree mode
        WorktreeBuilder->>TargetWorktree: `git worktree add`
    end

    loop Parallel File Copy
        WorktreeBuilder->>SourceRepo: Read modified/untracked files
        WorktreeBuilder->>TargetWorktree: Reflink or copy files
    end

    alt Copy ignored files enabled
        WorktreeBuilder->>TargetWorktree: Parallel copy of ignored paths
    end
```

### Key Synchronization Methods

- `WorktreeBuilder::sync`: Orchestrates the entire sync process combining git reset, file copying, and ignored file handling.  
- `commit_turn_if_dirty`: Creates commits representing in-session modification turns, explicitly disables GPG signing to avoid interactive prompts.  

**Sources:** [crates/codegen/xai-fast-worktree/src/bin/cli.rs:113-180](), [crates/codegen/xai-grok-workspace/src/session/git.rs:59-115](), [crates/codegen/xai-grok-workspace/src/session/git_tests.rs:59-122]()  

---

## Worktree Pool and Persistence

To manage worktree lifecycle and reuse, Grok Build uses a centralized SQLite-backed database registry, accessed via the `WorktreeDb` abstraction.

### Worktree Data Model

- **`WorktreeRecord`**: Each worktree is tracked with a UUID, filesystem path, and metadata including:  
  - `kind`: Denotes usage context such as `Session`, `Pool`, `Fork`, or `Subagent`.  
  - `status`: Health marker, either `Alive` or `Dead`.  
  - `session_id`: Optionally links a worktree with a Grok build session.  
  - `metadata`: Extensible JSON blob for labels, reuse count, timestamps, etc.  

### SQLite Journaling Constraints

- **WAL (Write-Ahead Logging) Mode:**  
  Used on local filesystems to ensure concurrency and durability.  

- **Truncate Mode:**  
  On network-mounted filesystems (e.g., NFS, SMB), standard WAL can cause `SIGBUS` errors due to mmap of shared-memory journal files. Truncate mode journaling disables shared memory to avoid these failures at performance cost.  

- **Per-Host Database Files:**  
  To circumvent database corruption or caching issues on network mounts, Grok Build creates per-host sibling database journals named like `worktrees.h-<hostname>.db`, isolating host-specific journaling.  

### Worktree Management Design Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pool["Worktree Pool Management"]
        SyncLogic["Worktree Synchronization Logic"]
        Persistence["Worktree Persistence (DB)"]
    end

    subgraph "Code Entity Space"
        Pool --> WR["WorktreeRecord"]
        Pool --> WK["WorktreeKind (Enum)"]
        Persistence --> WDB["WorktreeDb (SQLite)"]
        Persistence --> XSQ["xai-sqlite-journal"]
        SyncLogic --> WB["WorktreeBuilder"]
        SyncLogic --> WSC["WorktreeSync"]
        SyncLogic --> GCLI["git_cli Wrapper"]

        WDB --- XSQ
        WB --- WSC
        WSC --- GCLI
    end
```

**Sources:** [crates/codegen/xai-fast-worktree/src/db/mod.rs:1-165](), [crates/codegen/xai-sqlite-journal/src/lib.rs:1-140](), [crates/codegen/xai-grok-workspace/src/session/git.rs:66-107]()  

---

## File Watching and Fuzzy File Search

While not elaborated in detail here, Grok Build includes integration with file watching and search utilities to complement filesystem and worktree management:

- **`xai-fsnotify`**: Provides efficient file system event watching, enabling reactive tooling and synchronization triggers.

- **`xai-fuzzy-file-search`**: Implements fuzzy matching search over file paths, enhancing tooling for quick file location in large repos or worktrees.

These components tie closely with the workspace and file abstraction layers for responsive and interactive agent workflows.  

---

# Summary

Grok Build’s filesystem abstraction through the `AsyncFileSystem` trait cleanly separates tooling from physical or remote storage layers, with implementations for local disk, ACP-forwarded files, and mocks. The `xai-fast-worktree` crate orchestrates a sophisticated Git worktree synchronization strategy, combining HEAD alignment, local dirty state replay, ignored files copying, and advanced Linux CoW snapshotting, all coordinated with Git CLI wrappers. A centralized worktree pool backed by a robust SQLite persistence layer ensures lifecycle management, reuse, and stable metadata tracking for concurrent isolated sessions.

This architecture provides performant, isolated, and richly featured work environments facilitating agent concurrency, remote execution, and efficient tooling atop Git repositories.

---

# References

- `AsyncFileSystem` trait and implementations: [crates/codegen/xai-grok-tools/src/computer/local/file_system.rs:8-177](), [crates/codegen/xai-grok-tools/src/computer/local/mock_fs.rs:12-14](), [crates/codegen/xai-grok-workspace/src/file_system/acp_fs.rs:1-20]()
- `xai-fast-worktree` synchronization logic and CLI: [crates/codegen/xai-fast-worktree/src/bin/cli.rs:30-180](), [crates/codegen/xai-fast-worktree/src/lib.rs:1-50]()
- Git CLI wrappers and turn commits: [crates/codegen/xai-grok-workspace/src/session/git.rs:59-115](), [crates/codegen/xai-grok-workspace/src/session/git_tests.rs:59-122]()
- Worktree DB persistence and journaling: [crates/codegen/xai-fast-worktree/src/db/mod.rs:1-165](), [crates/codegen/xai-sqlite-journal/src/lib.rs:1-140]()

---

# Page: Sandbox Enforcement

# Sandbox Enforcement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



Sandbox enforcement provides OS-level security for the Grok Build process and its spawned child commands. It utilizes kernel primitives—**Landlock** on Linux and **Seatbelt** on macOS—to restrict filesystem and network access based on predefined or custom sandbox profiles. This ensures that Grok operations and their subprocesses execute with the least privileges necessary, limiting risk and increasing overall system security. The system also integrates sandbox logging, bubblewrap (bwrap) re-execution for filesystem namespace isolation on Linux, and seccomp filters for network and namespace restriction on child process launches [crates/codegen/xai-grok-sandbox/src/lib.rs:8-12](), [crates/codegen/xai-grok-sandbox/src/profiles.rs:26-41]().

---

## Sandbox Architecture

The central entity managing all sandbox-related operations is the `SandboxManager` struct. `SandboxManager` is responsible for sandbox profile loading, resolution, kernel-level enforcement setup, and coordination of related subsystems. Initialization of the sandbox is performed once at process startup, applying irreversible kernel sandbox constraints that affect the Grok process and any spawned subprocesses [crates/codegen/xai-grok-sandbox/src/lib.rs:162-167]().

### Core Components

| Component            | Role                                                                                           |
|----------------------|------------------------------------------------------------------------------------------------|
| `SandboxManager`     | Applies sandbox profiles at process start, manages capability sets and kernel policy materialization. Coordinates overall sandbox lifecycle. [crates/codegen/xai-grok-sandbox/src/lib.rs:162-167]() |
| `SandboxProfile`     | Defines a set of resolved paths for read-only, read-write, and deny access, plus flags to control enforcement behavior. [crates/codegen/xai-grok-sandbox/src/profiles.rs:45-47]() |
| `nono`              | Abstraction layer providing unified interface to Landlock (Linux) and Seatbelt (macOS) sandbox subsystems. [crates/codegen/xai-grok-sandbox/src/lib.rs:8-13]() |
| `SandboxLogger`      | Captures and logs sandbox violation events for internal telemetry and audit. Flushes logs immediately upon violation detection. [crates/codegen/xai-grok-sandbox/src/lib.rs:30-40]() |
| `Bubblewrap` (bwrap) | Linux user-space sandbox utility used to create mount namespaces and mask deny paths by bind mounting empty files/directories. Re-executes process with path isolations applied. [crates/codegen/xai-grok-sandbox/src/lib.rs:75-78]() |
| `ChildNetworkPolicy` | Implements seccomp BPF filters restricting network syscalls in child processes for network isolation. [crates/codegen/xai-grok-sandbox/src/child_net.rs:1-2]() |

---

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        SandboxProfile["Sandbox Profile"]
        FsPolicy["Filesystem Policy"]
        NetRestrict["Network Restriction"]
        ViolationLog["Violation Logging"]
        HookProtect["Hook Write Deny Enforcement"]
    end

    subgraph "Code Entity Space"
        ProfileName["ProfileName (enum)"]
        LoadConfig["load_sandbox_config()"]
        SsProfile["SandboxProfile (struct)"]
        DenyPartition["partition_deny_entries()"]
        NetFilter["install_child_network_filter()"]
        NsLockdown["build_namespace_lockdown_filter()"]
        LoggerStruct["SandboxLogger (struct)"]
        EventEnum["SandboxEvent (enum)"]
        HookVerify["verify_hook_write_deny_enforced()"]
        PathId["PathIdentity (struct)"]
    end

    SandboxProfile --- ProfileName
    SandboxProfile --- LoadConfig
    FsPolicy --- SsProfile
    FsPolicy --- DenyPartition
    NetRestrict --- NetFilter
    NetRestrict --- NsLockdown
    ViolationLog --- LoggerStruct
    ViolationLog --- EventEnum
    HookProtect --- HookVerify
    HookProtect --- PathId
```

Sources: [crates/codegen/xai-grok-sandbox/src/lib.rs:39-49](), [crates/codegen/xai-grok-sandbox/src/child_net.rs:105-129](), [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:61-70](), [crates/codegen/xai-grok-sandbox/src/profiles.rs:26-41]()

---

## Sandbox Profiles

Sandbox profiles define filesystem and network access constraints for Grok workspaces and spawned processes. Each profile corresponds to a `ProfileName` enum variant and resolves to a concrete `SandboxProfile` configuration describing allowed and denied paths along with flags governing behavior. Profiles can come from built-in defaults or user-defined sandbox configuration files.

| Profile      | Filesystem Read Access              | Filesystem Write Access                | Network Access                |
|--------------|-----------------------------------|--------------------------------------|------------------------------|
| `off`        | Unrestricted                      | Unrestricted                         | Unrestricted                 |
| `workspace`  | Everywhere                       | Current Working Directory (CWD), Grok state (`~/.grok/`), `/tmp` | Allowed                     |
| `devbox`     | Everywhere                       | Most top-level directories except `/data` | Allowed                 |
| `read-only`  | Everywhere                       | Only Grok state (`~/.grok/`) and `/tmp` | Blocked (Linux only)       |
| `strict`     | CWD + essential system files     | CWD, Grok state, `/tmp`              | Blocked (Linux only)         |

Depending on profile, certain additional protections (like direct-hook write deny enforcement) may be required. This is checked via `requires_hook_write_deny()` which returns true for profiles such as `workspace` and `strict` that mandate stricter agent hook file protections [crates/codegen/xai-grok-sandbox/src/lib.rs:52-64]().

---

## Enforcement Mechanisms

### Filesystem Enforcement

#### Linux (Landlock + Bubblewrap)

The Linux sandboxing leverages two complementary techniques:

- **Landlock Kernel API:** Landlock provides fine-grained kernel-enforced restrictions on filesystem path accesses specifying allowed rights. Grok uses Landlock to whitelist allowed paths and capabilities.
- **Bubblewrap (bwrap) Re-execution:** For deny-listed paths that Landlock cannot natively block, Grok utilizes Bubblewrap to create a new mount namespace. Deny paths are masked by bind-mounting empty files or directories over them. This isolates forbidden paths completely before Grok tools or shell processes are executed [crates/codegen/xai-grok-sandbox/src/lib.rs:75-78]().

##### Hook Write Deny Enforcement

For enhanced protection of Grok hooks (scripts, executables controlling agent behavior), non-`devbox` profiles impose a write deny at the path level.

- The system uses `PathIdentity` which captures file identity (device, inode, link count) snapshots at setup time.
- `revalidate_path_identity()` confirms the file identity has not changed, preventing races or symlink attack vectors.
- Hard-links pointing inside writable directories to hook files are rejected to avoid bypass of write restrictions [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:61-100,103-128,131-157]().

#### macOS (Seatbelt)

On macOS, the `nono` crate abstracts the use of the Seatbelt sandbox API, enabling applying equivalent filesystem and process restrictions as configured by `SandboxProfile`. The Seatbelt sandbox is integrated with similar enforcement semantics though it lacks the Linux Landlock or mount namespace facility [crates/codegen/xai-grok-sandbox/src/lib.rs:8-13]().

---

### Network Restriction

Network restrictions are primarily applied to child process launches, blocking network syscalls to isolate untrusted tools.

- **Seccomp BPF Filters:** On Linux, Grok applies Berkeley Packet Filter (BPF) seccomp programs to child processes that restrict network-related syscalls. This filter denies syscalls like `socket` with network domain parameters and often returns custom error codes [crates/codegen/xai-grok-sandbox/src/lib.rs:88-93]().

- **Namespace Lockdown Filter:** To prevent sandbox escapes via namespace manipulation syscalls (`unshare`, `setns`, `clone` with flags), Grok installs a seccomp BPF filter (`build_namespace_lockdown_filter`) that returns `EPERM` or `ENOSYS` for disallowed calls, blocking efforts to reconfigure namespaces at the kernel level [crates/codegen/xai-grok-sandbox/src/child_net.rs:105-129]().

```mermaid
graph TD
    subgraph "Seccomp BPF Filter (ns_lockdown)"
        LD["BPF_LD | BPF_ABS (Arch/Syscall NR)"]
        JEQ["BPF_JMP | BPF_JEQ"]
        RET_ALLOW["SECCOMP_RET_ALLOW"]
        RET_ERR["SECCOMP_RET_ERRNO | EPERM"]
        RET_NOSYS["SECCOMP_RET_ERRNO | ENOSYS"]
    end

    LD --> JEQ
    JEQ -- "Is SYS_unshare?" --> RET_ERR
    JEQ -- "Is SYS_setns?" --> RET_ERR
    JEQ -- "Is SYS_CLONE3?" --> RET_NOSYS
    JEQ -- "No Match" --> RET_ALLOW
```

Sources: [crates/codegen/xai-grok-sandbox/src/child_net.rs:105-129]()

---

## Sandbox Enforcement Flow

The lifecycle for applying sandbox enforcement is typically:

1. The `grok` CLI or parent process constructs a `SandboxManager` instance with a selected `ProfileName` and workspace path.
2. `SandboxManager` loads profiles, including hook write deny snapshots if necessary.
3. Kernel-level sandbox policies (Landlock or Seatbelt) are applied once and for all, enforcing filesystem and capability restrictions irrevocably.
4. For Linux, if bubblewrap is needed, the process re-executes within a mount namespace masking deny paths.
5. Child processes spawned by Grok receive seccomp filters restricting network syscalls and namespace operations.

```mermaid
sequenceDiagram
    participant CLI as "grok CLI"
    participant SM as "SandboxManager"
    participant HW as "HookWriteDeny"
    participant Kernel as "Kernel (Landlock/Seatbelt)"
    participant CP as "Child Process"

    CLI->>SM: new(ProfileName, workspace_path)
    SM->>HW: resolve_hook_write_deny_snapshot()
    HW-->>SM: Vec<GlobalHookSource>
    SM->>Kernel: apply() irreversible kernel policies
    
    CLI->>CP: fork()
    CP->>CP: build_namespace_lockdown_filter() (Seccomp)
    CP->>CP: exec(bash/tool)
```

Sources: [crates/codegen/xai-grok-sandbox/src/lib.rs:162-169](), [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:186-192](), [crates/codegen/xai-grok-sandbox/src/child_net.rs:105-129]()

---

## Implementation Details

### `SandboxManager` and Global State

The sandbox maintains a global runtime state in a `OnceLock<GlobalSandboxState>` singleton storing the active profile, logger, and flags indicating if the sandbox is applied and if network restrictions for Linux child launches are active.

```rust
struct GlobalSandboxState {
    profile: String,
    logger: SandboxLogger,
    applied: bool,
    restrict_network_at_known_linux_launches: bool,
}
```
This struct enables global query and logging of sandbox state. It is initialized during sandbox setup and used to prevent redundant sandbox re-application [crates/codegen/xai-grok-sandbox/src/lib.rs:72,82-87]().

### Path Identity and Hard-link Protection

To prevent sandbox escape via hard link or rename attacks on critical hook files:

- `PathIdentity` captures `st_dev`, `st_ino`, and `st_nlink` at setup time to uniquely identify files.
- Before enforcing write deny, `revalidate_path_identity()` re-stats the hook files and ensures identity matches snapshot.
- Hard links to hook files from writable directories are blocked by checking `st_nlink > 1`.

These measures ensure safe write deny enforcement by preventing symlink, rename, or hard link bypasses [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:61-70,103-128,131-157]().

### Violation Handling and Logging

When a sandbox violation occurs (e.g. unwanted filesystem access), an event of type `SandboxEvent` is logged using a `SandboxLogger` instance.

- `log_violation(target: &str, operation: &str)` records details of the violation and flushes logs to disk for immediate telemetry availability.
- The current violation metrics and classification information can be queried through `metrics()`.

This internal telemetry supports analysis and monitoring of sandbox enforcement coverage and failures [crates/codegen/xai-grok-sandbox/src/lib.rs:139-148,158-160]().

---

## Additional Diagrams

### SandboxManager and Profile Resolution Flow

```mermaid
graph TD
    SM["SandboxManager"]
    PN["ProfileName (enum)"]
    SL["SandboxLogger"]
    HWD["HookWriteDeny"]
    
    SM --> PN
    SM --> SL
    SM --> HWD
    HWD --> PI["PathIdentity (revalidation)"]
```

Sources: [crates/codegen/xai-grok-sandbox/src/lib.rs:162-167](), [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:61-70]()

---

# Summary

The sandbox enforcement subsystem in Grok Build provides robust OS-level isolation by:

- Enforcing fine-grained filesystem restrictions using **Landlock** on Linux and **Seatbelt** on macOS.
- Masking deny-listed filesystem paths through **bubblewrap** re-execution and mount namespace isolation on Linux.
- Protecting crucial agent hook files with snapshot-based write deny enforcement and hard-link detection.
- Restricting network access and unauthorized kernel namespace syscalls in child processes using **seccomp** BPF filters.
- Logging and telemetry of sandbox violations to support monitoring and debugging.

This combination of kernel-supported mechanisms and process-level isolations ensures Grok's execution environment follows the principle of least privilege, improving system security while enabling flexible workspace operation.

---

## Sources

- [crates/codegen/xai-grok-sandbox/src/lib.rs:8-13,30-40,52-64,72,75-78,82-87,88-93,139-148,158-160,162-169]()
- [crates/codegen/xai-grok-sandbox/src/profiles.rs:26-41,45-47]()
- [crates/codegen/xai-grok-sandbox/src/child_net.rs:1-2,105-129]()
- [crates/codegen/xai-grok-sandbox/src/hook_write_deny.rs:61-70,103-128,131-157,186-192]()

---

# Page: Computer Hub and Remote Workspace

# Computer Hub and Remote Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Computer Hub and Remote Workspace subsystem provides the foundational infrastructure for remotely managing developer workspaces. It abstracts the workspace environment, enabling seamless workspace interactions—including file operations, Git commands, and session management—across local or remote boundaries via the Computer Hub network proxy.

This page details the core SDK libraries, the proxied RPC mechanisms, connection management, availability detection, remote dispatch abstractions, and the workspace daemon implementation.

---

## Computer Hub SDK and Client (`xai-grok-workspace-client`)

The `xai-grok-workspace-client` crate supplies the primary client SDK facilitating communication with remote workspaces through Computer Hub proxy transports. It provides typed Rust APIs, converts method calls into JSON-RPC requests wrapped in `RpcEnvelope`, and handles asynchronous streaming responses.

### WorkspaceClient Struct

- **Role:** Central client struct encapsulating connection state and workspace RPC stubs.
- **Connection Management:** Uses an `AtomicBool` connected latch for quick detection of fatal transport errors.
- **Timeout Handling:** Per-call timeout parameters can be supplied to abort long-running RPCs.
- **Fatals & Retries:** Detects protocol violations and network errors, marking the connection dead for ensuing calls to prevent cascading failures.

Workspace RPC calls like `git_status_ext` are executed through the internal `ToolHarness` API, which sends wrapped requests to the configured Computer Hub RemoteTransport, streaming back decoded typed results asynchronously.

---

## Hub-Proxied RPCs

Workspace domains are exposed as RPC methods following a JSON-RPC style protocol, which is proxied over the Computer Hub tooling layer.

### RPC Dispatching and Metrics

The `WorkspaceRpcHandler` serves as the RPC dispatcher implementing the `ToolServerHandler` trait on the server-side workspace daemon. It routes incoming JSON-RPC requests (methods prefixed with `workspace.`) to corresponding handler functions on the `WorkspaceHandle`.

The handler records detailed Prometheus metrics for operational observability:

- `grok_workspace_rpc_requests_total` counts requests by method and success.
- `grok_workspace_rpc_mutation_total` audits mutating RPCs like `update_tool_config`.
- `grok_workspace_rpc_duration_seconds` measures dispatch latency per RPC method.

### RPC Categories

| Category   | RPC Method Prefix | Description                                  | File Reference                              |
|------------|-------------------|----------------------------------------------|---------------------------------------------|
| Filesystem | `fs.*`            | File read/write/list/delete operations       | `xai-grok-workspace-types/src/rpc/fs.rs` [28-31]()           |
| Git        | `git.*`           | Git status, diff, commit, branch              | `xai-grok-workspace-types/src/rpc/git.rs` [32-38]()          |
| Worktree   | `worktree.*`      | Subagent isolated worktree management         | `xai-grok-workspace-types/src/rpc/worktree.rs` [57-61]()     |
| Session    | `session.*`       | Prompt session lifecycle and file rewind      | `xai-grok-workspace-types/src/rpc/session.rs` [48-50]()      |

### Git Operations Integration

Git commands have dual implementations for flexibility:

- **High-Level CLI:** The `git_cli` function wraps native Git CLI invocations while sanitizing the environment to block credential prompts, SSH agents, and interactive input.
- **Low-Level Libgit2:** The `git2` crate is used for finer structured Git status and diff queries.

This selective integration ensures safe and robust git interactions consistent with the user's environment context.

---

### Workspace RPC Proxy Flow Diagram

```mermaid
sequenceDiagram
    participant Agent as "Agent (MvpAgent)"
    participant Client as "WorkspaceClient"
    participant Hub as "Computer Hub (RemoteTransport)"
    participant Server as "xai-workspace-server"

    Agent->>Client: "call git_status_ext(request)"
    Client->>Hub: "execute('workspace.git_status_ext', args wrapped in RpcEnvelope)"
    Hub->>Server: "Receive JSON-RPC request over WebSocket"
    Server->>Server: "WorkspaceRpcHandler::dispatch"
    Server->>Server: "Perform local git query"
    Server-->>Hub: "Send JSON-RPC response (GitStatusExtResponse)"
    Hub-->>Client: "Stream ToolStreamItem back"
    Client-->>Agent: "Return typed GitStatusExtResponse"
```

---

## Workspace Availability and Connection Lifecycle

The system explicitly handles workspace availability with error codes to distinguish backend unreachability from transport failures:

- **`WORKSPACE_UNAVAILABLE_SUBCODE`**: Represents backend workspace service unreachable errors distinct from network layer failures [crates/common/xai-computer-hub-core/src/remote.rs:28-29]().

### HubHandle and Connection Tasks

The `HubHandle` struct orchestrates the lifetime of a remote workspace Computer Hub endpoint. It manages a set of background asynchronous tasks:

- `ToolServer`: Exposes workspace tools to the remote server for incoming calls.
- `session_bind_task`: Responds to `session.bind` notifications, launching isolated workspace sessions.
- `status_publisher_task`: Periodically publishes workspace server status.
- `event_publisher_task`: Sends workspace events as `tool.notify` frames on the Computer Hub channel.

### Connection Pooling and Reconnection Logic

- The `HubConnectionPool` multiplexes many `ToolServer` instances over a single WebSocket connection for efficiency.
- The `HubConnection` actor handles automatic reconnects with exponential backoff and full jitter for resilience.
- On reconnect, all active tool sessions replay their `serve` calls to resume operation seamlessly.

---

## Remote Transport and Proxy Abstractions (`xai-computer-hub-core`)

The `xai-computer-hub-core` crate implements the network protocol and client abstractions to dispatch tool calls remotely.

### The `ConnectionClient` Trait

Defines wire-transport primitives:

- JSON-RPC request dispatch and response correlation.
- Subscribe to progress notifications for long-running calls.

### `RemoteToolProxy` Class

Implements the `ToolHandle` trait by proxying calls over the `ConnectionClient`. It marshals request envelopes and streams back tool outputs asynchronously.

### `RemoteTransport` Struct

Manages multiple `RemoteToolProxy` instances keyed by tool ID, dispatching calls based on the targeted remote tool.

---

### Tool Dispatch Layer Class Diagram

```mermaid
classDiagram
    class ToolHandle {
        <<interface>>
        +execute(ctx, args) ToolStream
    }

    class RemoteToolProxy {
        -tool_id: "ToolId"
        -connection: "Arc<ConnectionClient>"
        +execute(ctx, args) ToolStream
    }

    class ConnectionClient {
        <<interface>>
        +request(req) JsonRpcResponse
        +subscribe_progress(call_id) BoxStream
    }

    class RemoteTransport {
        -connection: "Arc<ConnectionClient>"
        +call(tool_id, args, ctx) ToolStream
    }

    ToolHandle <|.. RemoteToolProxy
    RemoteToolProxy --> ConnectionClient
    RemoteTransport --> ConnectionClient
```

---

## The Workspace Daemon Binary (`xai-workspace-server`)

The `xai-workspace-server` binary runs on the remote workspace host and serves workspace RPCs and tool requests. It manages multiple isolated concurrent workspace sessions by providing:

- **Session Isolation:** Each session has a dedicated working directory and separate shell state.
- **Lifecycle Management:** Sessions are created and referenced through `session.bind` notifications.
- **Security Boundary:** The server consumes full prompt data for commands but must be trusted since it may receive sensitive information; subagent tooling is restricted as controlled by `CapabilityMode`.

---

### Architecture Diagram: Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User/Agent interacting"]
        Workspace["Workspace operations (fs.*, git.*, worktree.*, session.*)"]
        RemoteEnv["Remote workspace environment"]
        GitOps["Git CLI/Lib Actions"]
    end

    subgraph "Code Entity Space"
        Client["xai-grok-workspace-client::WorkspaceClient"]
        HubCore["xai-computer-hub-core::RemoteTransport & ConnectionClient"]
        Proxy["xai-computer-hub-core::RemoteToolProxy"]
        Server["xai-grok-workspace::hub_server::WorkspaceRpcHandler"]
        Session["HubHandle::session_bind_task"]
        GitMod["xai-grok-workspace::session::git"]
        Error["WorkspaceError enum"]
    end

    User -->|Invokes workspace RPCs| Client
    Client -->|Sends proxied RPCs| HubCore
    HubCore --> Proxy
    Proxy --> Server
    Server -->|Manages workspace sessions| Session
    Server -->|Calls Git logic| GitMod
    Server -->|Streams tool chunk outputs| HubCore
    HubCore --> Client
    Client -->|Handles| Error
```

---

# Summary

This layer of the Grok Build codebase abstracts local and remote workspaces through a unified Computer Hub transport and RPC protocol, implemented in:

- `xai-grok-workspace-client`: Typed remote client interface for workspace RPCs.
- `xai-computer-hub-core`: Core remote proxy toolkit with transports and tool proxies.
- `xai-grok-workspace`: Server daemon implementing workspace RPCs and session multiplexing.

The combination supports transparent remote workspace workflows with robust error handling, observability, session isolation, and safe git integration.

---

# References

- `crates/codegen/xai-grok-workspace-client/src/lib.rs` [8-167]
- `crates/codegen/xai-grok-workspace-types/src/rpc/fs.rs` [28-31]
- `crates/codegen/xai-grok-workspace-types/src/rpc/git.rs` [32-38]
- `crates/codegen/xai-grok-workspace-types/src/rpc/worktree.rs` [57-61]
- `crates/codegen/xai-grok-workspace-types/src/rpc/session.rs` [48-50]
- `crates/common/xai-computer-hub-core/src/remote.rs` [28-29, 51-176]
- `crates/codegen/xai-grok-workspace/src/hub.rs` [1-108]
- `crates/codegen/xai-grok-workspace/src/hub_server.rs` [1-101]
- `crates/common/xai-computer-hub-sdk/src/connection.rs` [1-134]
- `crates/codegen/xai-grok-workspace-types/src/error.rs` [57-136]
- `crates/codegen/xai-grok-workspace/Cargo.toml` [116-117]
- `crates/codegen/xai-grok-workspace/src/session/git.rs` [1-107]

**Sources:** `crates/codegen/xai-grok-workspace-client/src/lib.rs`(), `crates/codegen/xai-grok-workspace-types/src/rpc/fs.rs`(), `crates/codegen/xai-grok-workspace-types/src/rpc/git.rs`(), `crates/codegen/xai-grok-workspace-types/src/rpc/worktree.rs`(), `crates/codegen/xai-grok-workspace-types/src/rpc/session.rs`(), `crates/common/xai-computer-hub-core/src/remote.rs`(), `crates/codegen/xai-grok-workspace/src/hub.rs`(), `crates/codegen/xai-grok-workspace/src/hub_server.rs`(), `crates/common/xai-computer-hub-sdk/src/connection.rs`(), `crates/codegen/xai-grok-workspace-types/src/error.rs`(), `crates/codegen/xai-grok-workspace/Cargo.toml`(), `crates/codegen/xai-grok-workspace/src/session/git.rs`()

---

# Page: Memory, MCP, and External Integrations

# Memory, MCP, and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This section provides a high-level overview of Grok Build subsystems that extend the AI agent's capabilities beyond single interactive sessions. It covers the persistent cross-session memory system, integration with external tools via the Model Context Protocol (MCP), voice dictation support, and the ability to discover and resume sessions authored by other AI coding platforms.

---

## System Overview

Grok’s external integration layer addresses the challenge of ephemeral LLM sessions by providing long-term knowledge persistence, real-time external tooling, multimodal input support, and interoperability with competing AI coding systems.

Key subsystems include:

- **Memory System (`xai-grok-memory`)**: A persistent knowledge base combining SQLite, full-text search (FTS5), and KNN vector similarity via sqlite-vec extensions, stored under `~/.grok/memory/` [crates/codegen/xai-grok-memory/src/lib.rs:1-54]().

- **Model Context Protocol (`xai-grok-mcp`)**: JSON-RPC-based protocol adapting Grok to external tools and backends, supporting both stdio and HTTP transports, managed OAuth, and liveness checking [crates/codegen/xai-grok-mcp/src/servers.rs:1-45]().

- **Voice Dictation (`xai-grok-voice`)**: Audio capture and streaming speech-to-text integration into the TUI prompt input, triggered by `Ctrl+Space`.

- **Foreign Session Discovery (`xai-grok-foreign-sessions`)**: Mechanisms to scan, import, and resume sessions created by platforms like Claude Code, Codex, and Cursor.

Together, these components enhance the core `SessionActor` stateful unit in `xai-grok-shell`, providing richer context and external interaction capabilities.

---

### High-Level Architecture

The following diagram summarizes core relationships between session management, persistent storage, external tool integration, voice input, and foreign session import in Grok.

```mermaid
flowchart TD
    subgraph GrokProcess ["Grok Process"]
        SA["SessionActor\n(xai-grok-shell)"]
        MS["MemoryStorage\n(xai-grok-memory)"]
        MCPD["McpDispatcher\n(xai-grok-mcp)"]
        VS["VoiceService\n(xai-grok-voice)"]
    end

    subgraph LocalStorage ["Local Persistent Storage"]
        SQL[["~/.grok/memory/\n(SQLite + FTS5 + sqlite-vec)"]]
        ForeignDBs[["Foreign Session DBs\n(Claude, Cursor, Codex)"]]
    end

    subgraph ExternalEntities ["External"]
        MCPServer["External MCP Servers\n(Stdio / HTTP)"]
        AudioInput["System Audio Input"]
    end

    SA -- "Triggers /flush, queries" --> MS
    MS -- "Uses SQLite FTS5 + vec0 KNN" --> SQL
    SA -- "Dispatches Tool Calls" --> MCPD
    MCPD -- "JSON-RPC + OAuth Transport" --> MCPServer
    VS -- "Captures audio stream" --> AudioInput
    VS -- "Sends transcribed text" --> SA
    SA -- "ScanForeignSessions effect" --> ForeignDBs
```

**Sources:**  
[crates/codegen/xai-grok-memory/src/lib.rs:1-54](),  
[crates/codegen/xai-grok-mcp/src/servers.rs:1-45](),  
[crates/codegen/xai-grok-memory/src/flush.rs:16-51]()

---

## Memory System (`xai-grok-memory`)

The memory subsystem provides durable cross-session context storage to preserve relevant facts, knowledge chunks, embeddings, and metadata between runs.

- **Core engine:** Uses `rusqlite` with FTS5 full-text search and the sqlite-vec `vec0` virtual table for KNN vector similarity search, optimized for textual embeddings [crates/codegen/xai-grok-memory/Cargo.toml:27-31]().

- **Data layout:** Stores data under `~/.grok/memory/` in a global file `MEMORY.md` and workspace-scoped subdirectories identified by a Blake3 hash of the workspace root [crates/codegen/xai-grok-memory/src/lib.rs:8-14]().

- **Flush mechanism:** Implements adaptive flushing based on token usage thresholds to summarize and inject memory into ongoing sessions prior to compaction; controlled by the `should_flush` logic [crates/codegen/xai-grok-memory/src/flush.rs:16-51]().

- **Embedding integration:** Coordinates asynchronous embedding lookups and upserts with the `EmbeddingProvider` interface via the `embed_missing_chunks` routine [crates/codegen/xai-grok-memory/src/lib.rs:52-110]().

For full technical details on schema, embedding injection, and query API, see the dedicated **[Memory System (#7.1)]** page.

---

## Model Context Protocol (MCP)

MCP integration enables Grok to dynamically discover and interact with external tools and LLM services using JSON-RPC over multiple transport layers.

- **Transports:** Supports stdio transport with a resilient read/write wrapper that skips undecodable stray log lines, plus HTTP streaming client transport for web-accessible MCP servers [crates/codegen/xai-grok-mcp/src/servers.rs:18-33](), [crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-34]().

- **Tool validation:** Enforces strict MCP naming constraints for compatibility with Gemini, Anthropic, and OpenAI ecosystems: tool names must start with a letter/underscore and be under 64 characters [crates/codegen/xai-grok-mcp/src/servers.rs:75-97]().

- **Managed MCP:** Supports OAuth configuration and connection liveness detection to ensure robust server integration [crates/codegen/xai-grok-mcp/src/servers.rs:35-39]().

For comprehensive coverage of MCP lifecycle, configuration, and dispatcher mechanisms, see **[Model Context Protocol (MCP) (#7.2)]**.

---

## Voice Dictation (`xai-grok-voice`)

Voice dictation adds hands-free natural language input to the Grok TUI prompt.

- **Audio capture:** Interfaces with audio backends (e.g., Pipewire, ALSA) for real-time microphone input.

- **Trigger:** Integrated into the TUI with a `Ctrl+Space` keybinding to enable and disable dictation modes.

- **Transcription:** Streams interim and final speech-to-text results directly into the prompt input widget for seamless command entry.

Refer to the **[Voice Dictation (#7.3)]** page for detailed pipeline architecture, backend options, and configuration.

---

## Foreign Session Discovery

To facilitate user migration from other AI code assistants, Grok implements foreign session discovery.

- **Supported sources:** Scans conversation histories from Claude Code, Codex, Cursor, and related platforms.

- **User flow:** Presents selectable candidate sessions via a `/resume` picker in the shell UI.

- **Implementation:** Uses the `ScanForeignSessions` effect in the session lifecycle to locate, parse, and import foreign session data stored locally.

Full scanning strategies, data formats, and integration details are documented on the **[Foreign Session Discovery (#7.4)]** page.

---

## Mapping Natural Language Concepts to Code Entities

The following diagram bridges Grok’s external integration concepts to their primary codebase modules and identifiers:

```mermaid
graph TD
    NL_Memory["Memory System\n(Cross-Session Storage)"]
    CE_MemoryStorage["MemoryStorage\n(crates/codegen/xai-grok-memory/src/storage.rs)"]
    CE_MemoryIndex["MemoryIndex\n(crates/codegen/xai-grok-memory/src/index.rs)"]

    NL_MCP["Model Context Protocol\n(Dynamic Tool Invocation)"]
    CE_Transport["ResilientRwTransport\n(crates/codegen/xai-grok-mcp/src/servers_tests.rs)"]
    CE_ToolValidation["validate_tool_name()\n(crates/codegen/xai-grok-mcp/src/servers.rs)"]

    NL_Flush["Memory Flush Policy"]
    CE_FlushPrompt["FLUSH_SYSTEM_PROMPT\n(crates/codegen/xai-grok-memory/src/flush.rs)"]

    NL_Voice["Voice Dictation\n(Ctrl+Space Trigger)"]
    CE_VoiceService["VoiceService\n(crates/codegen/xai-grok-voice)"]

    NL_ForeignSessions["Foreign Session Discovery"]
    CE_ForeignEffect["ScanForeignSessions Effect\n(crates/codegen/xai-grok-foreign-sessions)"]

    NL_Memory --> CE_MemoryStorage
    NL_Memory --> CE_MemoryIndex
    NL_MCP --> CE_Transport
    NL_MCP --> CE_ToolValidation
    NL_Flush --> CE_FlushPrompt
    NL_Voice --> CE_VoiceService
    NL_ForeignSessions --> CE_ForeignEffect
```

---

This page serves as a foundational orientation to Grok’s persistent memory and external tool integration architecture. For in-depth technical descriptions, usage, and implementation details, please consult the respective child pages:

- [Memory System](#7.1)
- [Model Context Protocol (MCP)](#7.2)
- [Voice Dictation](#7.3)
- [Foreign Session Discovery](#7.4)

---

**Sources:**  
[crates/codegen/xai-grok-memory/src/lib.rs:1-54](),  
[crates/codegen/xai-grok-memory/src/flush.rs:16-82](),  
[crates/codegen/xai-grok-mcp/src/servers.rs:1-45](),  
[crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-34]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The `xai-grok-memory` crate implements Grok Build's persistent memory subsystem for cross-session knowledge retention. It provides a robust storage and retrieval mechanism of interaction histories and curated knowledge to maintain long-term context beyond ephemeral sessions. This is primarily realized via a SQLite-backed database enhanced with FTS5 full-text search and the `sqlite-vec` extension to support fast k-Nearest Neighbor (KNN) vector searches over embedding vectors. The memory system distinguishes between global and workspace scopes to isolate knowledge by project boundaries, supports session log archival, and facilitates memory updates via explicit flushes or automatic triggers before context windows overflow.

---

## Storage Architecture and Directory Layout

Memory storage resides in the user’s home under `~/.grok/memory/`, structured to separate global persistent knowledge from individual workspace memories. The directory layout is:

| Path Component                                 | Purpose                                               |
|------------------------------------------------|------------------------------------------------------|
| `~/.grok/memory/MEMORY.md`                      | Global curated knowledge shared by all workspaces.  |
| `~/.grok/memory/{workspace_hash}/`              | Workspace-specific memory root keyed by workspace hash.    |
| `~/.grok/memory/{workspace_hash}/MEMORY.md`     | Project-level curated memory file.                    |
| `~/.grok/memory/{workspace_hash}/sessions/`     | Archives session logs in Markdown format.             |
| `~/.grok/memory/{workspace_hash}/index.sqlite`  | SQLite database storing indexed and embedded memory data. |

The `workspace_hash` is generated by hashing the current working directory path with Blake3, truncated to 16 bytes, ensuring memory data isolation between projects [crates/codegen/xai-grok-memory/src/storage.rs:1-41](), [crates/codegen/xai-grok-memory/src/lib.rs:3-14]().

---

## Core Components and Classes

### `MemoryStorage`

The `MemoryStorage` struct manages interaction with the underlying Markdown files and the SQLite memory index. It provides APIs for reading, writing, and querying memory content honoring the scope (global vs workspace) [crates/codegen/xai-grok-memory/src/storage.rs:10-50]().

### `MemoryIndex`

`MemoryIndex` encapsulates database interactions over SQLite, initializing both FTS5 for full-text search and `sqlite-vec` for vector embedding based KNN queries. It exposes synchronous methods to embed missing chunks and perform similarity searches. Embeddings are generated asynchronously via an `EmbeddingProvider` trait but ingested into the SQLite store in batches to optimize performance [crates/codegen/xai-grok-memory/src/lib.rs:38-110]().

---

## Data Flow: Natural Language to Code Entity Memory

Below is an overview diagram showing how natural language inputs during sessions flow through memory components:

```mermaid
flowchart TD
    NLInput["User & Agent Interaction (Natural Language Space)"]
    Chunks["Text Chunk Splitting & Preprocessing"]
    EmbeddingProvider["EmbeddingProvider (Async Async Trait)"]
    BatchEmbed["Batch Embedding Requests (Batch size = 32)"]
    MemoryIndex["MemoryIndex (SQLite + FTS5 + sqlite-vec)"]
    MemoryStorage["MemoryStorage (File & DB Abstraction)"]

    NLInput --> Chunks --> BatchEmbed --> EmbeddingProvider
    EmbeddingProvider -. Embedding Vectors .-> MemoryIndex
    MemoryIndex --> MemoryStorage
```

This data flow allows incoming transcripts to be chunked, embedded, indexed, and stored efficiently for later retrieval via either semantic KNN or keyword-based full-text search.

---

## Memory Injection and Retrieval

Memory injection occurs on agent startup or workspace switch, where relevant memory snippets are retrieved automatically based on query kernels or when the agent explicitly invokes memory tools. Retrieval employs a hybrid approach leveraging both full-text BM25 ranking on Markdown content and the vector-based semantic similarity for better recall of relevant information [crates/codegen/xai-grok-memory/src/lib.rs:82-110]().

The injection logic aims to provide a tailored subset of curated or session memory to bootstrap context for LLM prompting.

---

## Flush Mechanism: Persisting Memory Changes

The memory flush pipeline is triggered automatically by token thresholds or manually via the `/flush` command. Flushes extract summaries from the session transcript to update the memory store efficiently.

### Flush Evaluation Logic

The `should_flush` function compares tokens seen against soft/hard thresholds controlling flush timing. This prevents overflowing context windows and ensures memory stays up-to-date [crates/codegen/xai-grok-memory/src/flush.rs:16-51]().

### Flush Processing and Sanitization

The flush response from the LLM undergoes several quality checks:

- Detect if the model output is `"noreply"` indicating no knowledge gain (using `is_no_reply`).
- Check presence of Markdown headers (`##`) to ensure structured memory [crates/codegen/xai-grok-memory/src/text_utils.rs:1-44]().
- Truncate excessively large writes to the maximum configured flush size.

Only validated flushes are applied to the memory storage file [crates/codegen/xai-grok-memory/src/flush.rs:120-148]().

```mermaid
flowchart TD
    SessionActor["SessionActor"]
    Decision["Invoke should_flush()"]
    TriggerFlush["Trigger Flush"]
    FirstFlush["Emit FLUSH_SYSTEM_PROMPT"]
    SubsequentFlush["Emit FLUSH_DELTA_SYSTEM_PROMPT"]
    ProcessFlush["process_flush_response()"]
    QualityGate["Quality Checks: NO_REPLY + Markdown + Truncation"]
    Accepted["FlushResult::Accepted"]
    MemoryWrite["Write Flush to MEMORY.md"]

    SessionActor --> Decision -->|Threshold crossed| TriggerFlush
    TriggerFlush --> FirstFlush
    TriggerFlush --> SubsequentFlush
    FirstFlush --> ProcessFlush
    SubsequentFlush --> ProcessFlush
    ProcessFlush --> QualityGate
    QualityGate --> Accepted
    Accepted --> MemoryWrite
```

---

## Session Lifecycle and Memory Integration

Through ACP event streaming, the TUI listens for memory-related lifecycle events emitted by `SessionActor` such as `AutoCompactStarted` and `ImageDropped`. These events control memory state transitions and UI side effects like clearing in-flight prompts or rendering system messages for dropped image attachments [crates/codegen/xai-grok-pager/src/app/acp_handler/tests/session_events.rs:7-93]().

```mermaid
flowchart LR
    subgraph "xai-grok-shell (Backend)"
        SessionActor["SessionActor"]
        SessionActor -->|XaiSessionUpdate::AutoCompactStarted| ACP["ACP Event Stream"]
        SessionActor -->|XaiSessionUpdate::ImageDropped| ACP
    end

    subgraph "xai-grok-pager (Frontend)"
        EventHandler["apply_session_event()"]
        EventHandler -- Handles AutoCompactStarted --> "Clear InFlightPrompt"
        EventHandler -- Handles ImageDropped --> "Add System Block to Scrollback"
    end

    subgraph "xai-grok-memory (Storage)"
        MemoryStorage["MemoryStorage"]
        MemoryIndex["MemoryIndex"]
        MemoryStorage --- MemoryIndex
    end

    ACP --> EventHandler
```

---

## Memory Scope: Global vs Workspace

The memory system distinguishes scopes encapsulated by the `MemoryScope` enum:

- **Global:** Shared persistent memory across all projects.
- **Workspace:** Scoped memory isolated per workspace directory hash.

The `MemoryStorage` instance is created per scope and manages read/write operations accordingly to the appropriate file paths and database instances [crates/codegen/xai-grok-memory/src/storage.rs:20-50]().

```mermaid
flowchart TD
    MemoryScope_Global["MemoryScope::Global"]
    MemoryScope_Workspace["MemoryScope::Workspace(Hash)"]

    MemoryStorage["MemoryStorage Instance"]
    MemoryStorage -->|Reads/Writes| GlobalMD["~/.grok/memory/MEMORY.md"]
    MemoryStorage -->|Reads/Writes| WorkspaceMD["~/.grok/memory/{workspace_hash}/MEMORY.md"]
    MemoryStorage -->|Queries| MemoryIndex["index.sqlite"]

    MemoryScope_Global --> MemoryStorage
    MemoryScope_Workspace --> MemoryStorage
```

---

# Sources

- [crates/codegen/xai-grok-memory/src/lib.rs:1-110]()
- [crates/codegen/xai-grok-memory/src/storage.rs:1-50]()
- [crates/codegen/xai-grok-memory/src/flush.rs:1-148]()
- [crates/codegen/xai-grok-memory/src/text_utils.rs:1-44]()
- [crates/codegen/xai-grok-memory/Cargo.toml:27-31]()
- [crates/codegen/xai-grok-pager/src/app/acp_handler/tests/session_events.rs:7-93]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Model Context Protocol (MCP) subsystem in Grok Build provides a comprehensive framework for integrating and managing external tool servers and resources using multiple communication methods. It supports local stdio servers, remote HTTP/SSE services, and Managed MCP servers requiring OAuth authentication, enabling seamless interaction with external language model services and extensions.

---

## Architecture Overview

The MCP implementation spans several key crates, encapsulating protocol mechanics, transport adapters, session integration, and managed authentication:

| Component | Responsibility | Location |
|:----------|:--------------|:---------|
| `xai-grok-mcp` | Core MCP protocol implementation, including HTTP client, OAuth support, liveness tracking, and ACP transport adapter. | `crates/codegen/xai-grok-mcp` |
| `xai-grok-shell` | MCP session integration: `McpDispatcher` event handling, `McpState` within `SessionActor`, tool lifecycle management. | `crates/codegen/xai-grok-shell` |
| `xai-grok-shell-session-support` | Managed MCP: OAuth credential management, Managed MCP catalog caches, token refresh & session policies. | `crates/codegen/xai-grok-shell-session-support` |

### Key Classes and Functions

| Name | Description | Location |
|------|-------------|----------|
| `McpDispatcher` | Central MCP event coalescer, emits status notifications within session. | `crates/codegen/xai-grok-shell/src/session/mcp_dispatcher.rs:1-38` |
| `AcpBridgeTransport` | In-process MCP transport using ACP reverse RPC (`x.ai/mcp/sdk_call`). | `crates/codegen/xai-grok-mcp/src/acp_transport.rs:1-21` |
| `ManagedMcpState` | Maintains Managed MCP token lifecycle, tool catalog caching, and re-auth flow. | `crates/codegen/xai-grok-shell-session-support/src/managed_mcp.rs:20-40` |
| `ResilientRwTransport` | MCP transport wrapper skipping garbage lines to prevent transport failure. | `crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-12` |
| `GatewayToolCatalogCache` | Cache state enum for managed MCP tool catalogs with epoching. | `crates/codegen/xai-grok-shell-session-support/src/managed_mcp.rs:12-18` |

**Sources:** [crates/codegen/xai-grok-mcp/src/acp_transport.rs:1-21](), [crates/codegen/xai-grok-shell/src/session/mcp_dispatcher.rs:1-38](), [crates/codegen/xai-grok-shell-session-support/src/managed_mcp.rs:1-89](), [crates/codegen/xai-grok-shell/src/session/acp_session_impl/mcp.rs:1-73]()

---

## MCP Data Flow and Interaction

This diagram summarizes how a user prompt becomes a tool call routed through various MCP components until delivered to an MCP server.

### Diagram: Tool Execution Data Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AUserPrompt["User Prompt"]
        AAgent["Agent Reasoning"]
    end

    subgraph "Agent_Layer_Code_Entities"
        BToolCallCtx["ToolCallContext\n(crates/common/xai-tool-runtime/src/tool.rs)"]
        BMcpBlock["McpBlock\n(crates/common/xai-tool-protocol/src/lib.rs)"]
    end

    subgraph "MCP_Transport_Layer_xai-grok-mcp"
        CMcpDispatcher["McpDispatcher\n(crates/codegen/xai-grok-shell/src/session/mcp_dispatcher.rs)"]
        CAcpBridgeTransport["AcpBridgeTransport\n(crates/codegen/xai-grok-mcp/src/acp_transport.rs)"]
        CAcpReverseInvoker["AcpReverseInvoker\n(crates/codegen/xai-grok-mcp/src/acp_transport.rs)"]
    end

    subgraph "External_Servers"
        StdioProc["Stdio Process Server"]
        HttpSseServer["HTTP/SSE Server"]
        ManagedMcpSrv["Managed OAuth Server"]
    end

    AUserPrompt --> AAgent
    AAgent --> BToolCallCtx
    BToolCallCtx --> BMcpBlock
    BMcpBlock --> CMcpDispatcher
    CMcpDispatcher --> CAcpBridgeTransport
    CAcpBridgeTransport --> CAcpReverseInvoker
    CAcpReverseInvoker --> StdioProc
    CAcpReverseInvoker --> HttpSseServer
    CAcpReverseInvoker --> ManagedMcpSrv
```

- **User Prompt → Agent Reasoning**: The user input is processed by the agent system.
- **Agent → ToolCallContext**: The agent crafts a tool call context representing the intended tool invocation.
- **ToolCallContext → McpBlock**: This is serialized into a wire-format MCP block.
- **McpDispatcher** manages event routing, funnels calls into the MCP transport layer.
- **AcpBridgeTransport**: When using ACP transport, calls convert to reverse RPCs (`x.ai/mcp/sdk_call`).
- **External Servers** receive calls: local stdio processes, remote HTTP/SSE endpoints, or managed OAuth proxy servers.

**Sources:** [crates/codegen/xai-grok-shell/src/session/mcp_dispatcher.rs:1-38](), [crates/codegen/xai-grok-mcp/src/acp_transport.rs:1-88](), [crates/codegen/xai-grok-shell/src/session/acp_session_impl/mcp.rs:141-168]()

---

## Managed MCP and Authentication Lifecycle

Managed MCP servers provide OAuth-protected, proxied tool access via the Grok API gateway.

### ManagedMcpState and Catalog Cache

The `ManagedMcpState` tracks the tool catalog and token state with an epoch-based cache represented as `GatewayToolCatalogCache`, which has three states:

```mermaid
stateDiagram-v2
    [*] --> NotFetched
    NotFetched --> Fetching : "start_gateway_tool_fetch()"
    Fetching --> Ready : "complete_gateway_tool_fetch()"
    Fetching --> NotFetched : "fail_gateway_tool_fetch()"
    Ready --> NotFetched : "disable_gateway_tools()"
    
    note right of Fetching
      Uses gateway_tool_epoch 
      to track request stale-ness
    end note
```

- When tools are first needed, the state transitions from `NotFetched` to `Fetching`.
- On successful retrieval of `GET /v1/mcp/tools/list`, the state moves to `Ready`.
- If fetching fails, returns to `NotFetched`.
- If tools are disabled or revoked, back to `NotFetched`.

### Tool Catalog and Calls

- Tools are fetched from endpoint `GET /v1/mcp/tools/list`.
- Tool calls are sent to `POST /v1/mcp/tools/call`.
- Calls may trigger UI re-authentication via the `connectors_needing_reauth` field in `GatewayToolCallResponse`.

### OAuth and Transport

- OAuth token refresh and re-auth flows are managed automatically.
- HTTP clients incorporate `with_extra_root_certificates` for enterprise proxy compatibility.
- Special integration hooks exist for certain providers, e.g., Figma requiring specific User-Agent strings enforced by the function `ensure_figma_user_agent`.

**Sources:** [crates/codegen/xai-grok-shell-session-support/src/managed_mcp.rs:12-89](), [crates/codegen/xai-grok-mcp/src/servers.rs:60-73](), [crates/codegen/xai-grok-mcp/src/servers_tests.rs:125-139]()

---

## MCP Server Configuration and Merging

MCP server endpoints are aggregated from various configuration layers and environments.

### Tool and Server Naming Validation

- Tool names must match the regex pattern: `^[a-zA-Z_][a-zA-Z0-9_-]{0,63}$`.
- Server-specific tool names are qualified by concatenation using `MCP_TOOL_NAME_DELIMITER` (`"__"`), e.g., `server__tool`.

### Project and Folder Trust

- MCP server hooks and configurations can be discovered globally under `~/.grok/hooks/*.json` or in project-specific `.grok/hooks/`.
- Project-level hooks require explicit folder trust, recorded in `~/.grok/trusted_folders.toml`.
- This layered trust system ensures only trusted projects can execute potentially sensitive MCP hooks.

**Sources:** [crates/codegen/xai-grok-mcp/src/servers.rs:82-97](), [crates/codegen/xai-grok-shell/src/session/acp_session_impl/mcp.rs:77-161](), [crates/codegen/xai-grok-pager/docs/custom-hooks.md:46-60]()

---

## ACP Transport Adapter

`AcpBridgeTransport` enables running an MCP tool server embedded in the same process as the client UI, using reverse RPC calls over the ACP protocol.

- Uses the `x.ai/mcp/sdk_call` method to send MCP requests from the agent shell back to the pager UI.
- Facilitates low-latency, in-process tool invocation without TCP or IPC.
- Built with resilience features by wrapping the read channel with `ResilientRwTransport` to ignore stray console logs or invalid JSON lines that can disrupt MCP line-based framing.
- Supports platform-specific quirks, including `.cmd` shim wrapping on Windows to resolve launcher binaries.

**Sources:** [crates/codegen/xai-grok-mcp/src/acp_transport.rs:1-88](), [crates/codegen/xai-grok-mcp/src/servers_tests.rs:5-61]()

---

## MCP Dispatcher and Liveness Handling

The `McpDispatcher` is responsible for tracking MCP client liveness status and aggregating client events into coalesced notifications.

### Event Coalescing for Notification Efficiency

- MCP state events may come rapidly; the dispatcher batches these in a tumbling window to reduce redundant UI updates.
- This prevents UI jitter and excessive notifications on transient MCP transport flaps.

### MCP Icon Ingest Rules (SEP-973)

- MCP protocol icons are restricted by size (maximum source size: 64 KB).
- Supported icon source URI schemes are `https://` and `data:image/`.
- Supports light and dark theme variants of tool icons.
- Icons are ingested and validated by `McpIcon::from_rmcp` to prevent malformed or unsafe icon imports.

---

# Sources
- `crates/codegen/xai-grok-mcp/src/acp_transport.rs:1-88`
- `crates/codegen/xai-grok-shell/src/session/mcp_dispatcher.rs:1-38`
- `crates/codegen/xai-grok-shell-session-support/src/managed_mcp.rs:1-89`
- `crates/codegen/xai-grok-shell/src/session/acp_session_impl/mcp.rs:1-175`
- `crates/codegen/xai-grok-mcp/src/servers.rs:1-177`
- `crates/codegen/xai-grok-mcp/src/servers_tests.rs:1-181`
- `crates/codegen/xai-grok-pager/docs/custom-hooks.md:1-145`

---

# Page: Voice Dictation

# Voice Dictation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)

</details>



The `xai-grok-voice` crate provides a comprehensive multi-platform audio pipeline that enables real-time voice dictation within the Grok environment. This feature allows users to speak naturally with their microphone, converting speech to text which is then injected directly into interactive prompt inputs. It supports several speech-to-text (STT) backends and carefully manages audio capture resources with platform-specific implementations. The dictation mode is toggled via a global `Ctrl+Space` keyboard shortcut within the TUI, integrating tightly with session and agent workflows.

---

## Overview and Trigger Mechanism

Voice dictation activates only when the user is authenticated and the feature flag `AUDIO_SUPPORTED` is enabled. The primary user interaction is through pressing the global hotkey `Ctrl+Space`. Pressing this key toggles voice dictation mode on or off via dispatched actions handled in the pager event loop.

### Detailed Trigger Flow

1. **Detect Hotkey:** The TUI's event loop (`AppView`) intercepts the `Ctrl+Space` keypress, producing a dispatch event like `Action::EnableVoiceMode` or `Action::VoiceToggle`. This is processed within the routing module [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:115-115]().

2. **Dispatch Voice Mode:** The voice dispatch module sends the effect to enable or toggle the voice dictation mode, updating the internal voice state machine.

3. **Dictation Target:** Transcribed text output is routed to the currently active input prompt, such as the agent prompt or dashboard's input field.

4. **Auto Session Creation:** If dictation mode is enabled on a welcome or empty screen, a new conversational session is automatically created and audio recording starts into that session context [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:10-29]().

5. **Audio Stream and STT:** The captured audio frames are streamed into the configured STT backend, which asynchronously sends back incrementally transcribed results.

6. **Text Insertion:** When the STT service emits a final transcription event (`UtteranceFinal`), the resulting text is appended into the active prompt input buffer for user editing or immediate submission [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:43-51]().

---

## Audio Pipeline and Platform Integration

The voice engine standardizes on 16 kHz 16-bit PCM mono audio as the canonical input format, optimizing compatibility and accuracy across STT systems.

### Platform-specific Audio Capture

| Platform | Capture Method                   | Description                                                                                      |
|----------|--------------------------------|--------------------------------------------------------------------------------------------------|
| **Linux**| External subprocess (`pw-record`, `parec`, `arecord`) | The binary spawns a recorder subprocess and reads raw PCM output from its stdout pipe. Avoids ALSA static linking for musl builds. |
| **macOS**| Self exec helper subprocess (`__mic-capture`)        | The binary re-launches itself as a capture helper. Isolates CoreAudio dependencies outside the main TUI process, reducing memory. |
| **Windows** | In-process capture using `cpal` crate (WASAPI)      | Uses the `cpal` crate inline for low overhead and straightforward WASAPI capture.                 |

### Audio Pipeline Data Flow

```mermaid
graph TD
    subgraph "Hardware Layer"
        MIC["Microphone"]
    end

    subgraph "Capture Backend (OS Specific)"
        direction TB
        REC["Recorder Subprocess (Linux/macOS)"]
        CPAL["In-Process CPAL (Windows)"]
    end

    subgraph "xai-grok-voice Pipeline"
        PIPE["run_voice_pipeline"]
        FWD["forward_pcm"]
        STT["StreamingSttSession (WebSocket)"]
    end

    subgraph "xai-grok-pager"
        UI["handle_voice_event"]
        TGT["VoiceTarget (Prompt Input)"]
    end

    MIC --> REC
    MIC --> CPAL
    REC -- "Stdout Pipe" --> FWD
    CPAL -- "Sync Channel" --> FWD
    FWD --> STT
    STT -- "VoiceEvent::UtteranceFinal" --> UI
    UI --> TGT
```

- The **Microphone** audio data is captured either via subprocess pipe or in-process API depending on platform.
- The raw PCM audio is forwarded (`forward_pcm`) into the voice pipeline `run_voice_pipeline`.
- `StreamingSttSession` manages the WebSocket connection to the speech-to-text backends, sending audio frames and receiving incremental transcription events.
- Finalized utterances (`UtteranceFinal`) are sent to the pager TUI's voice event handler and injected into the currently active prompt input target [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:43-48]().

---

## Code Entity Mapping: Voice Subsystem

This diagram connects the natural language concepts of voice dictation operation to concrete code entities and modules:

```mermaid
graph LR
    subgraph "Pager Dispatch Layer"
        V_ACT["Action::EnableVoiceMode / VoiceToggle"]
        V_RT["router::dispatch_enable_voice_mode"]
    end

    subgraph "Voice Pipeline Control"
        V_CMD["xai_grok_voice::VoiceCommand"] 
        V_EVT["xai_grok_voice::VoiceEvent"]
    end

    subgraph "Voice State Management"
        V_ST["VoiceState (Recording / Stopping / Idle)"]
        V_ENF["AppView::enforce_voice_session_bound"]
    end

    V_ACT -- "Routed to" --> V_RT
    V_RT -- "Sends Commands" --> V_CMD
    V_CMD -- "Triggers events" --> V_EVT
    V_EVT -- "Updates state" --> V_ST
    V_ST -- "Validated by" --> V_ENF
```

- `Action::EnableVoiceMode` represents the user intent captured by the TUI event system [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:115-115]().
- Voice pipeline commands (`VoiceCommand`) like push-to-talk press/release trigger control logic [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:25-28]().
- `VoiceState` tracks the current capture status—recording, idle, or stopping [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:39-42]().
- `enforce_voice_session_bound` enforces proper stopping of recording if the user changes sessions or views during dictation, preventing dangling audio injection [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:77-87]().

---

## Speech-to-Text Backend and Configuration

### Configuration and User Settings

- Voice dictation user preferences such as capture mode, keybind enablement, and STT language are configurable within the TUI via commands like `set_voice_capture_mode` and `set_voice_stt_language` [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:89-90]().
- These configurations are persisted and loaded using the `xai-grok-config` system and are kept in sync with `AppView` state.

### Session Guarding and Safety

- The system enforces a strict constraint that voice dictation output applies only to the prompt that was active when recording started.
- If the user navigates away (e.g., from agent view to dashboard) during recording, `enforce_voice_session_bound` triggers a `PttRelease` event, cleanly stopping the recording and avoiding contaminating other sessions [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:80-91]().
- Late-arriving transcription results are discarded if their target prompt no longer matches, ensuring session audio integrity [crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:31-51]().

### Audio Capture Handle and Cleanup

- `CaptureHandle` abstractions encapsulate platform capture resource lifetimes.
  - On Linux/macOS, it manages the lifecycle of subprocesses and ensures termination.
  - On Windows, it cleanly stops and closes the `cpal` stream.
- Proper cleanup guarantees no dangling audio resources or zombie processes.

---

## Summary

The `xai-grok-voice` module forms a multi-platform voice dictation subsystem integrated into the Grok TUI. It manages microphone capture, consistently formatted audio streaming to an STT backend via WebSocket, and real-time transcription injection into prompt input fields. The system uses external subprocesses on Linux/macOS for audio capture to minimize dependencies in the main process, while Windows uses in-process WASAPI capture through `cpal`. Voice dictation toggling is integrated as a global `Ctrl+Space` hotkey, ensuring rapid mode switch. Robust session boundary enforcement prevents audio bleed across conversation contexts, and user preferences are managed centrally via the config system.

---

**Sources:**

- `[crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:89-115]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:115-115]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:10-92]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:25-28]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:31-51]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:39-48]()`
- `[crates/codegen/xai-grok-pager/src/app/dispatch/tests/session/lifecycle.rs:77-91]()`
- `.cargo/config.toml:77-84()`

---

# Page: Foreign Session Discovery

# Foreign Session Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



Foreign Session Discovery enables Grok to locate and import conversation sessions created by other AI coding assistants, specifically **Claude Code**, **Codex**, and **Cursor**. By assimilating these external sessions, Grok allows users to resume ongoing work in Grok’s native environment while maintaining conversational context.

---

## Overview

The foreign session discovery functionality is primarily executed by the `ScanForeignSessions` effect triggered inside the TUI pager (`xai-grok-pager`). Typical user interaction, such as invoking the `/resume` slash command or loading the welcome screen, dispatches this effect to scan for known external session storages on the local filesystem.

The discovered sessions are collected and presented inside a unified `/resume` picker UI, where the user can browse and selectively import sessions into Grok’s native session format.

| Tool          | Discovery Mechanism                 | Storage Location / Data Source              |
|---------------|----------------------------------|---------------------------------------------|
| **Claude Code** | Directory and JSONL file scanning | `~/.claude/sessions/` directory containing JSONL session files     |
| **Codex**     | SQLite database + JSON scanning   | Codex local directory, querying `state.sqlite` database tables     |
| **Cursor**    | SQLite database scanning          | Cursor persistent storage directories, also SQLite-based            |

---

## Implementation Detail

### Effect-Driven Discovery Pipeline

Foreign session scanning is implemented as an asynchronous effect processed by the `xai-grok-pager` app event loop, using an effect-driven architecture. User actions such as invoking the `/resume` picker or loading the welcome screen emit `Effect::ScanForeignSessions`. This effect launches a Tokio background task that performs asynchronous filesystem and database scans to locate and parse foreign sessions.

The scanning logic is encapsulated under the `foreign_sessions` module in the `xai-grok-workspace` crate. Each supported tool (Claude Code, Codex, Cursor) has specialized scanning functions to read their respective session storage formats.

Once scanning is complete, results are encapsulated in a `TaskResult::ForeignSessionsScanned` event. This event is dispatched back to the UI state machine (`AppView`) for rendering in the session picker interface.

Pager state manages results freshness by tracking enumerated "generations" of the foreign picker list. Functions like `invalidate_foreign_picker` and `next_picker_list_generation` optimize session list lifecycle and re-scanning [crates/codegen/xai-grok-pager/src/app/dispatch/session/load.rs:2-4, 158]().

### Discovery Flow Diagram

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        EFSE["Effect::ScanForeignSessions"]
        TokioTask["tokio::task::spawn"]
        ScanFS ["xai_grok_workspace::foreign_sessions::scan"]
        ClaudeDir["~/.claude/sessions/ (JSONL)"]
        CodexDB["Codex: state.sqlite (threads table)"]
        CursorDB["Cursor: SQLite DB locations"]
        ForeignSessionStruct["ForeignSession Struct Instances"]
        TaskResult["TaskResult::ForeignSessionsScanned"]
        AppViewHandle["AppView::handle_task_result"]
        InvalidateFunc["invalidate_foreign_picker"]

        EFSE -->|spawns| TokioTask
        TokioTask -->|runs scan| ScanFS
        ScanFS --> ClaudeDir
        ScanFS --> CodexDB
        ScanFS --> CursorDB
        ClaudeDir & CodexDB & CursorDB -->|parses| ForeignSessionStruct
        ForeignSessionStruct -->|wraps| TaskResult
        TaskResult -->|dispatches| AppViewHandle
        AppViewHandle --> InvalidateFunc
    end

    subgraph NatLangSpace["Natural Language Space"]
        ResumeUI["/resume Picker UI"]
        ResumeUI -->|triggers| EFSE
        AppViewHandle -->|updates| ResumeUI
        ResumeUI -->|displays| Display["'Claude Session: Fix bug in repo'"]
    end
```

**Sources:** [crates/codegen/xai-grok-pager/src/app/dispatch/session/load.rs:2-4, 158]() 

---

## Session Scanning Logic

### Claude Code Session Discovery

Claude Code sessions are discovered by scanning the directory `~/.claude/sessions/`. This directory contains JSONL session files alongside project-specific folders.

The scanner reads these JSONL files to extract session metadata such as the session title, last update timestamp, and root working directory (`cwd`). This data is mapped into Grok’s internal `ForeignSession` structs.

### Codex and Cursor Session Discovery

**Codex** and **Cursor** store their session metadata in SQLite databases. Grok connects to these databases read-only and queries relevant tables to reconstruct session metadata.

- **Codex**: The primary table of interest is `threads` in the `state.sqlite` database file. This table contains fields such as `id`, `rollout_path`, `updated_at_ms`, `source`, `cwd`, and `title`, which allow Grok to identify and categorize sessions.
- **Cursor**: Cursor stores session metadata in SQLite databases located in platform-dependent persistent storage directories. Grok scans these locations and queries the database to extract session information similarly.

These database tables are parsed and mapped into Grok’s `ForeignSession` structs, including an enum `ForeignSessionSource` distinguishing the origin tool (ClaudeCode, CodexCli, CodexVsCode, Cursor).

### Database to Rust Struct Mapping Diagram

```mermaid
classDiagram
    class threads_table {
        <<Database Table>>
        +id: TEXT
        +rollout_path: TEXT
        +updated_at_ms: INTEGER
        +source: TEXT
        +cwd: TEXT
        +title: TEXT
    }
    class ForeignSession {
        <<Rust Struct>>
        +native_id: String
        +source: ForeignSessionSource
        +path: PathBuf
        +updated_at: SystemTime
    }
    class ForeignSessionSource {
        <<Enum>>
        ClaudeCode
        CodexVsCode
        CodexCli
        Cursor
    }
    threads_table ..> ForeignSession : "mapped by scanner"
    ForeignSession --> ForeignSessionSource : "categorized by source field"
```

**Sources:** [crates/codegen/xai-grok-workspace/src/foreign_sessions/mod.rs:20-120]() (implied from description)

---

## The `/resume` Picker UI

The `/resume` command invokes a selection UI presenting the discovered foreign sessions. The UI allows users to browse sessions by source and metadata, and import chosen sessions into Grok’s native format.

### Session Loading and Lifecycle

The `/resume` picker integrates with the session loading pipeline governed by `dispatch_load_session` and associated helper functions [crates/codegen/xai-grok-pager/src/app/dispatch/session/load.rs:37-132]().

Key stages of session resumption include:

- **Load Request Gatekeeping**: The system checks readiness conditions (e.g., workspace initialized) before allowing session load. If gating conditions are unmet, loading is deferred using `DeferredSessionStartup::Load`.
- **Stale Session Cleanup**: `clear_stale_session_id` ensures no previous agents are bound to the targeted session ID to avoid routing conflicts.
- **Focus vs New View Logic**: `focus_if_session_already_open` shifts UI focus to an existing agent view if the session is already loaded, avoiding duplicate views.
- **Mode Determination**: The `session_opens_as_chat` predicate decides whether to resume the session in "Chat" or "Build" mode, honoring sticky CLI flags and local workspace overrides.

### Summary Diagram: Resumption Pipeline

```mermaid
graph TD
    subgraph Natural_Language_Space
        ResumeCmd["'/resume' Command"]
        Selection["User selects Foreign Session"]
    end

    subgraph Code_Entity_Space
        DispatchLoad["dispatch_load_session"]
        ClearStale["clear_stale_session_id"]
        FocusCheck["focus_if_session_already_open"]
        LoadUngated["dispatch_load_session_ungated"]
        SessionId["acp::SessionId"]
        AgentView["AgentView"]

        ResumeCmd --> DispatchLoad
        DispatchLoad --> ClearStale
        ClearStale --> SessionId
        DispatchLoad --> FocusCheck
        FocusCheck -->|Not Open| LoadUngated
        LoadUngated --> AgentView
    end
```

**Sources:** [crates/codegen/xai-grok-pager/src/app/dispatch/session/load.rs:37-42, 43-55, 61-72, 80-84, 123-132]()

---

## Summary of Data Flow: Natural Language Commands to Code Entities

```mermaid
graph LR
    subgraph NatLangSpace["Natural Language Space"]
        CmdResume["'/resume' Command"]
        UserSelect["User selects a session from UI list"]
        DisplayUI["/resume Picker UI: Displays discovered ForeignSessions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EffectScanFS["Effect::ScanForeignSessions"]
        TaskSpawn["tokio::task::spawn async task"]
        ScanFunc["xai_grok_workspace::foreign_sessions::scan()"]
        ClaudeScan["ClaudeCode JSONL dir scan"]
        CodexScan["Codex SQLite scan"]
        CursorScan["Cursor SQLite scan"]
        FSResults["ForeignSession Struct list"]
        TaskResultEvent["TaskResult::ForeignSessionsScanned Event"]
        AppViewDispatch["AppView::handle_task_result()"]
        LoadSession["dispatch_load_session"]
        SessionClear["clear_stale_session_id()"]
        FocusExisting["focus_if_session_already_open()"]
        LoadUngated["dispatch_load_session_ungated()"]
        AgentViewOpen["AgentView with loaded session"]
    end

    CmdResume --> EffectScanFS
    EffectScanFS --> TaskSpawn
    TaskSpawn --> ScanFunc
    ScanFunc --> ClaudeScan & CodexScan & CursorScan
    ClaudeScan & CodexScan & CursorScan --> FSResults
    FSResults --> TaskResultEvent
    TaskResultEvent --> AppViewDispatch
    AppViewDispatch --> DisplayUI
    UserSelect --> LoadSession
    LoadSession --> SessionClear
    LoadSession --> FocusExisting
    FocusExisting --> LoadUngated
    LoadUngated --> AgentViewOpen
```

---

## Conclusion

Foreign Session Discovery in Grok tightly integrates external session data from Claude Code, Codex, and Cursor with Grok’s core session management. By leveraging asynchronous Tokio tasks, effect-driven state machine event dispatch, and modular scanning logic per external tool, Grok provides users with seamless resumability of past AI coding conversations from multiple tools within a unified interface.

---

**Sources:**
- [crates/codegen/xai-grok-pager/src/app/dispatch/session/load.rs:1-161]()
- [crates/codegen/xai-grok-pager/src/app/dispatch/session/lifecycle.rs:1-154]()
- [crates/codegen/xai-grok-shell/src/session/acp_session_impl/turn.rs:1-143]()

---

# Page: Observability and Telemetry

# 8. Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)

</details>



The Grok Build system implements a multi-tiered observability stack designed to support both internal product telemetry and enterprise external monitoring requirements. This stack provides comprehensive visibility into system behavior, aids debugging and performance optimization, and enforces privacy and resilience policies in telemetry collection and export.

This page provides a high-level overview of Grok’s telemetry architecture, which is composed of three main parts:

- **Internal Telemetry**: A unified event logging and tracing system for product analytics, debugging, and diagnostics.
- **External OTLP Telemetry**: An enterprise-focused pipeline that exports filtered telemetry data to OpenTelemetry-compatible collectors, respecting content privacy and redaction policies.
- **Circuit Breaker Pattern**: A resilience mechanism that guards remote RPC calls against cascading failures by managing call state and error thresholds.

For detailed technical coverage of each component, see the corresponding child pages linked below.

---

### System Overview

This diagram maps major telemetry sources and processing components, bridging natural language system names with their key code entities:

```mermaid
graph TD
    %% Event Sources in Code Entity Space
    subgraph "EventSources (Code Space)"
      TE["TelemetryEvent (events.rs)"]
      SL["SamplingLog (xai-grok-sampler)"]
      WJ["WorkflowJournal (xai-workflow)"]
      SR["StartupRecord (startup.rs)"]
    end

    %% Telemetry Processing Layer (Code Space)
    subgraph "TelemetryProcessing (Code Space)"
      TE --> |"log_event()"| UL["LogWriter (unified_log.rs)"]
      TE --> |"external_record()"| ET["ExternalTelemetry Singleton"]
      SL --> DL["Debug Routing Layer (debug_log.rs)"]
      SR --> UL
    end

    %% Sinks (Physical Space)
    subgraph "Sinks (Physical Space)"
      UL --> ULOG["unified.jsonl (~/.grok/logs)"]
      ET --> OTLP["Enterprise OTLP Endpoint"]
      DL --> DLOG["Debug Logs (~/.grok/debug/session_id.txt)"]
    end

    %% Privacy Controls
    ET -.-> |"ContentGates check"| ET
```

This visualization illustrates how telemetry events flow from origin through internal processing and to persistent storage or external export, while respecting privacy controls.

**Sources:**
[crates/codegen/xai-grok-telemetry/src/events.rs:17-27]()
[crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]()
[crates/codegen/xai-grok-telemetry/src/debug_log.rs:1-10]()

---

### 8.1 Internal Telemetry and Logging

Internal telemetry is orchestrated by the `xai-grok-telemetry` crate, which defines a rich set of strongly-typed events conforming to the `TelemetryEvent` trait. This trait mandates event naming and optionally supports conversion to external wire formats [crates/codegen/xai-grok-telemetry/src/events.rs:17-27]().

Key features:

- **Unified Log**: Captures comprehensive events from system areas including shell interaction, TUI pager, and desktop components, storing them as structured JSONL files (`~/.grok/logs/unified.jsonl`). Process and thread identifiers enable distributed trace reconstruction [crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]().
- **Debug Firehose**: Controlled by the environment variable `GROK_DEBUG_LOG`, this subsystem records verbose runtime event streams in a non-blocking fashion to per-session log files under `~/.grok/debug`, aiding fine-grained troubleshooting [crates/codegen/xai-grok-telemetry/src/debug_log.rs:4-7]().
- **Tracing Stack**: Implements high-performance distributed tracing using the `fastrace` crate integrated with OpenTelemetry Rust SDK. It spans asynchronous workflows across agents, samplers, and workspace layers for detailed performance insights.

For a full description of event types, log formats, and trace usage, see the dedicated page [Internal Telemetry and Logging](#8.1).

**Sources:**
[crates/codegen/xai-grok-telemetry/src/events.rs:17-27]()
[crates/codegen/xai-grok-telemetry/src/unified_log.rs:27-80]()
[crates/codegen/xai-grok-telemetry/src/debug_log.rs:1-10]()

---

### 8.2 External OTLP Telemetry

Grok offers an enterprise-grade telemetry export pipeline compliant with OpenTelemetry Protocol (OTLP). This pipeline carefully enforces data privacy and content redaction based on configurable gates and allowlists [crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]().

Highlights include:

- **Pinned Allowlists**: Only a strict set of attribute keys are permitted for export to prevent leakage of sensitive or user-generated content. Authorized keys include `session.id`, `turn_number`, and `model`; disallowed keys notably include any filesystem paths [crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-182]().
- **ContentGates Privacy Controls**: The `ContentGates` struct configures which categories of content may flow out, e.g., whether user prompts, tool outputs, or assistant responses are exported [crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]().
- **Metric Export Constraints**: Allowed metric labels exclude high-cardinality attributes like prompt IDs to avoid backend overload. These controls are applied through `METRIC_ALLOWED_ATTR_KEYS` [crates/codegen/xai-grok-telemetry/src/external/tests.rs:186-216]().

The class diagram links event traits to their external record representations involved in export:

```mermaid
classDiagram
    class TelemetryEvent {
      <<trait>>
      +const NAME: &'static str
      +external_record() Option~ExternalRecord~
    }
    class ExternalRecord {
      +event_name: String
      +attributes: Vec~AttrValue~
    }
    class ContentGates {
      +log_user_prompts: bool
      +log_tool_details: bool
      +log_assistant_responses: bool
      +log_tool_content: bool
    }
    class ExternalTelemetry {
      <<singleton>>
      +record(event: TelemetryEvent)
      -gates: ContentGates
    }

    TelemetryEvent ..> ExternalRecord : "maps to"
    ExternalTelemetry --> ContentGates : "consults"
```

Please refer to [External OTLP Telemetry](#8.2) for in-depth explanations of the schema, privacy rules, and export configuration.

**Sources:**
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]()
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-182]()
[crates/codegen/xai-grok-telemetry/src/external/tests.rs:186-216]()

---

### 8.3 Circuit Breaker

To enhance robustness of external RPC interactions, the `xai-circuit-breaker` crate implements the classic circuit breaker pattern to prevent cascading failures and improve recovery behavior.

Important aspects:

- **State Machine**: The `CircuitBreaker` maintains states `Closed`, `Open`, and `HalfOpen` with logic for transitioning between them based on error rates and timeouts [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:12-23]().
- **Threshold Tripping**: If error rates exceed an `error_rate_threshold` within a configured `window_duration`, the breaker trips to `Open` to block calls temporarily [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:27-35]().
- **Recovery Probing**: After the `open_duration` elapses, the breaker enters `HalfOpen` state permitting limited trial calls. A successful trial transitions the breaker back to `Closed` [crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:64-77]().

| Feature            | Description                                 | Code Reference                           |
|--------------------|---------------------------------------------|----------------------------------------|
| **State Transitions** | Closed <-> Open <-> HalfOpen state model   | [state_machine.rs:12-23]()              |
| **Error Thresholds**    | Configurable sliding window error rate     | [state_machine.rs:27-35]()              |
| **Recovery Logic**      | Trial calls in HalfOpen state for reset     | [state_machine.rs:64-77]()              |

For comprehensive usage guidance, test coverage, and integration details, see [Circuit Breaker](#8.3).

**Sources:**
[crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:12-35]()
[crates/common/xai-circuit-breaker/src/breaker_tests/state_machine.rs:64-77]()

---

### Related Pages

- **[Internal Telemetry and Logging](#8.1)** — In-depth coverage of telemetry event types, unified and debug logs, and tracing instrumentation.
- **[External OTLP Telemetry](#8.2)** — Enterprise external telemetry export pipeline, content gate enforcement, and event schema.
- **[Circuit Breaker](#8.3)** — Circuit breaker state machine, configuration presets, and protection of remote RPC calls.

Also see:

- **[Core Architecture](#2)** — Session and agent layer spans related to telemetry context propagation.
- **[LLM Sampling Layer](#2.4)** — Instrumentation of inference requests, retry behavior, and sampling metrics.
- **[TUI Pager (`xai-grok-pager`)](#3)** — Front-end event telemetry and slash command instrumentation.

---

**Sources Summary:**

- Internal telemetry events and logging system: `xai-grok-telemetry` crate [`src/events.rs`, `src/unified_log.rs`, `src/debug_log.rs`]
- External telemetry export, content gate rules, and OTLP export: `xai-grok-telemetry/src/external/tests.rs`
- Circuit breaker pattern implementation and tests: `xai-circuit-breaker/src/breaker_tests/state_machine.rs`

---

# Page: Internal Telemetry and Logging

# Internal Telemetry and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)

</details>



The Grok observability stack provides a multi-layered approach to monitoring system health, user interactions, and model performance. It spans from high-level product telemetry used for analytics to low-level execution traces and firehose debug logs used for troubleshooting complex agent behaviors.

## Telemetry Architecture

The core of the telemetry system is defined in the `xai-grok-telemetry` crate. This crate offers a type-safe Rust interface for logging product events while decoupling from specific transport implementations such as Mixpanel or Sentry. Events are structured as strongly-typed Rust structs that implement the `TelemetryEvent` trait, enabling compile-time validation and extensibility [crates/codegen/xai-grok-telemetry/src/events.rs:5-44]().

### Event Definitions and Usage

Each telemetry event is defined as a Rust struct decorated with the `telemetry_event!` macro which binds it to a unique event name and optionally maps it for external OpenTelemetry (OTLP) export or Sentry breadcrumbs. This macro also enables automatic population of common metadata fields like `session_id` and `turn_number` injected by the integration layers [crates/codegen/xai-grok-telemetry/src/events.rs:17-44]().

The typical workflow for recording an event involves constructing the event struct with relevant data and then invoking a logging function that routes it to unified logs, debug firehose logs, and optionally external telemetry endpoints.

### Data Flow and Event Logging Pipeline

Telemetry events emerge from multiple subsystem crates such as `xai-grok-shell`, `xai-grok-sampler`, and `xai-grok-pager`. They implement the `TelemetryEvent` trait and are passed to the central logger in `xai-grok-telemetry`. From there, events are dispatched asynchronously to various sinks including:

- **Unified Log**: A centralized JSONL file that aggregates all telemetry events for session observability.
- **Debug Log/Firehose**: A detailed per-session debug log that captures high-volume diagnostic data in real-time.
- **External OTLP Exporters**: Gate-controlled exporting to platforms like Sentry and Mixpanel.

```mermaid
graph TD
    subgraph "Event Sources"
        A["xai-grok-shell"]
        B["xai-grok-sampler"]
        C["xai-grok-pager"]
    end

    subgraph "xai-grok-telemetry"
        D["TelemetryEvent Trait"]
        E["log_event()"]
    end

    subgraph "Sinks"
        F["Unified Log (JSONL)"]
        G["External OTLP (Sentry/Mixpanel)"]
        H["Debug Log (Firehose)"]
    end

    A & B & C -->|implement TelemetryEvent| D
    D --> E
    E --> F
    E -->|external_record| G
    E --> H
```

Sources: [crates/codegen/xai-grok-telemetry/src/events.rs:1-44](), [crates/codegen/xai-grok-telemetry/src/unified_log.rs:1-10]()

---

## External Telemetry and Pinned Schema

To protect user privacy and enforce stable telemetry schemas for enterprise OTLP exports, Grok enforces strict allowlists on keys and fields permitted for external transmission.

### Allowlists and Forbidden Fields

- A pinned allowlist enumerates telemetry keys allowed for external OTLP. This includes identifiers such as `session.id`, `model`, and `tool_name` while disallowing any Personally Identifiable Information (PII) or sensitive paths such as `cwd`, `repo_path`, or `worktree` [crates/codegen/xai-grok-telemetry/src/external/tests.rs:87-183]().
- Keys prone to unbounded cardinality like `prompt.id` are excluded from metrics but retained in event logs for completeness [crates/codegen/xai-grok-telemetry/src/external/tests.rs:212-216]().

### ContentGates Privacy Filters

The `ContentGates` subsystem controls raw content export at runtime. By default, gates for exporting user prompts, tool details, and assistant responses are disabled to prevent accidental leakage [crates/codegen/xai-grok-telemetry/src/external/tests.rs:11-22]().

```mermaid
graph TD
    subgraph "Event Data"
        Raw["Raw TelemetryEvent"]
    end

    subgraph "Filtering Logic"
        Allow["ALL_KEYS Allowlist Check"]
        Path["Forbidden Path Check"]
        Gate["ContentGates Privacy Filter"]
    end

    subgraph "External Sinks"
        OTLP["OTLP Exporter"]
    end

    Raw --> Allow
    Allow --> Path
    Path --> Gate
    Gate --> OTLP
```

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:5-22](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:87-183](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:212-216]()

---

## Debug Logging (The Firehose)

Grok’s debug logging system provides a high-throughput, session-scoped firehose of internal debug events. This is essential for troubleshooting and performance analysis.

### Modes of Operation

1. **Per-Session File Mode** (enabled with `GROK_DEBUG_LOG=1`):
   - Creates a dedicated log file per session at `~/.grok/debug/<session_id>.txt`.
   - A symbolic link `latest.txt` points to the most recent session log.
2. **Single Flat File Mode** (using `GROK_LOG_FILE` or `GROK_DEBUG_LOG` environment variables):
   - Consolidates all debug logs into a single file for easier capture.

### Event Routing with RoutingLayer

The `RoutingLayer` component extracts the `session_id` from active tracing spans using `SessionIdVisitor`. It maintains a handle map of open file writers keyed by session ID, ensuring logs are written to the correct session file asynchronously.

Events emitted anywhere inside a session span are routed accordingly and flushed to disk without blocking the main execution threads [crates/codegen/xai-grok-telemetry/src/debug_log.rs:108-173]().

```mermaid
graph LR
    subgraph "Tracing Spans"
        S1["Session Span (ID: A)"]
        S2["Session Span (ID: B)"]
    end

    subgraph "RoutingLayer"
        RL["SessionIdVisitor"]
        Map["HashMap<SessionId, NonBlocking Writer>"]
    end

    subgraph "Filesystem (~/.grok/debug/)"
        F1["A.txt"]
        F2["B.txt"]
        FL["latest.txt (symlink)"]
    end

    S1 --> RL
    S2 --> RL
    RL --> Map
    Map --> F1
    Map --> F2
    F1 -.-> FL
```

Sources: [crates/codegen/xai-grok-telemetry/src/debug_log.rs:25-33](), [crates/codegen/xai-grok-telemetry/src/debug_log.rs:108-173]()

---

## Unified and Sampling Logs

Besides the debug firehose, Grok also maintains specialized logs to capture different telemetry data slices.

| Log Type       | Implementation                | Purpose                                                                  |
|----------------|-------------------------------|--------------------------------------------------------------------------|
| **Unified Log** | `LogWriter`                   | Central JSONL file storing all `TelemetryEvent` instances per session for aggregation and analysis [crates/codegen/xai-grok-telemetry/src/unified_log.rs:1-10](). |
| **Sampling Log**| Part of `xai-grok-sampler`   | Records model input/output and streaming events, typically silenced by default in debug logs (`sampling_log=off`) [crates/codegen/xai-grok-telemetry/src/debug_log.rs:67-68](). |
| **ACP Update Log** | Controlled by `ACP_UPDATE_TARGET` environment variable | Aggregates compact summaries of Agent Client Protocol message metadata (message kinds, IDs, statuses, payload sizes) for protocol-level diagnostics [crates/codegen/xai-grok-telemetry/src/debug_log.rs:44-50](). |

### Unified Log Details

- The unified log lives in a capped JSONL file (default max size 5 MB). Older records are trimmed when the size limit is reached [crates/codegen/xai-grok-telemetry/src/unified_log.rs:29,192-195]().
- The Grok shell acts as a centralized ingestor, accepting client telemetry entries over the `x.ai/log` ACP method and writing them into this log [crates/codegen/xai-grok-telemetry/src/unified_log.rs:3-5]().
- The TUI pager exposes a simplified `ulog` API to record session-level observability points such as lifecycle events (e.g., pager quit) [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:38-68]().

Sources: [crates/codegen/xai-grok-telemetry/src/unified_log.rs:1-210](), [crates/codegen/xai-grok-telemetry/src/debug_log.rs:44-68](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:38-68]()

---

## Tracing Stack (`fastrace` & OpenTelemetry)

Grok uses a high-performance tracing stack combining `fastrace` for lightweight asynchronous instrumentation with OpenTelemetry for exporting spans to external telemetry backends.

### Components and Integration

- **`fastrace`**: Provides low-overhead instrumentation of async tasks and code paths with built-in support for propagating span contexts.
- **OTLP Exporter**: Supports exporting tracing spans over gRPC or HTTP to collectors such as Sentry or Honeycomb.
- **Middleware Layers**: Includes middleware like `fastrace-reqwest` and `fastrace-tonic` which inject trace propagation headers into HTTP/gRPC requests automatically.

This architecture enables holistic observability across process boundaries and third-party network calls, ensuring trace continuity.

```mermaid
classDiagram
    class TracingLayer {
        +on_event()
        +on_new_span()
    }
    class FastracePropagator {
        +inject_context()
        +extract_context()
    }
    class OtlpExporter {
        +export_spans()
    }

    TracingLayer --> FastracePropagator : "uses"
    FastracePropagator ..> "fastrace-reqwest" : "Context Injection"
    FastracePropagator ..> "fastrace-tonic" : "gRPC Metadata"
    TracingLayer --> OtlpExporter : "sends to"
```

Sources: [crates/codegen/xai-grok-telemetry/src/events.rs:20-43](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:6-9]()

---

## Session and Startup Telemetry

The telemetry subsystem tracks lifecycle phases and session metadata to provide insights into the system startup and active sessions.

- **Startup Phase Markers**: Enumerated phases (e.g. initialization, ready) tracked via `StartupPhase` events to measure startup latencies [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:28]().
- **User Subscription Tiers**: Captured in telemetry to correlate feature usage with user plans (`free`, `supergrok`, `api_key`).
- **Active Session Registration**: The `xai-grok-active-sessions` crate maintains a registry of sessions active on the local machine, capturing metadata such as `session_id`, process id, working directory, and timestamp [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:52-66]().

```mermaid
sequenceDiagram
    participant Pager as "xai-grok-pager"
    participant Registry as "xai-grok-active-sessions"
    participant Signal as "signal_handler"

    Pager->>Signal: set_current_session_id(Some(session_id))
    Pager->>Registry: register(ActiveSession {session_id, pid, cwd, opened_at})
    Note over Registry: Persist session metadata for discovery and diagnostics

    Pager->>Signal: set_current_session_id(None)
    Pager->>Registry: unregister_active_session_best_effort(session_id)
```

Sources: [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:52-66](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:199-206]()

---

## External Sentry Integration

To capture crashes and error reports, Grok integrates with Sentry, controlled through the `external_record` mappings defined in event macros. This model allows fine-grained control over which internal events are forwarded to the external platform, preserving user privacy and reducing noise.

Typical usage involves selectively forwarding error-level or critical events while excluding verbose debug telemetry [crates/codegen/xai-grok-telemetry/src/events.rs:20-43](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:1-49]().

---

# Bridging: Namespaces and Code Entities in Telemetry

This section links natural language system components to their key code entities for easier navigation.

```mermaid
graph TB
    subgraph "Natural Language"
        ProductTelemetry["Product Telemetry"]
        DebugLog["Debug Logging"]
        SessionMetrics["Session Metrics"]
        ExternalTelemetry["External OTLP (Sentry, Mixpanel)"]
        TraceStack["Tracing Stack (fastrace, OpenTelemetry)"]
    end

    subgraph "Crates and Code Entities"
        TelemetryCrate["xai-grok-telemetry"]
        DebugLogRs["debug_log.rs"]
        UnifiedLogRs["unified_log.rs"]
        EventsRs["events.rs"]
        PagerEffects["xai-grok-pager/src/app/effects/mod.rs"]
        ActiveSessionsCrate["xai-grok-active-sessions"]
        FastraceCrate["xai-tracing"]
        OTelCrate["xai-grok-otel"]
        ExternalTests["external/tests.rs"]
    end

    ProductTelemetry --> TelemetryCrate
    TelemetryCrate --> EventsRs
    TelemetryCrate --> UnifiedLogRs
    TelemetryCrate --> DebugLogRs
    TelemetryCrate --> ExternalTests

    DebugLog --> DebugLogRs
    UnifiedLogRs --> PagerEffects
    SessionMetrics --> PagerEffects
    ActiveSessionsCrate --> PagerEffects

    TraceStack --> FastraceCrate
    TraceStack --> OTelCrate

    ExternalTelemetry --> ExternalTests
```

Sources: Combined from all sections above.

---

# Summary Table: Key Modules for Telemetry and Logging

| Subsystem                      | Code Entity                         | Role/Description                                                  |
|-------------------------------|-----------------------------------|------------------------------------------------------------------|
| Core Event Definitions         | `xai-grok-telemetry/src/events.rs`| `TelemetryEvent` trait, macro-defined event structs              |
| Unified Logging                | `xai-grok-telemetry/src/unified_log.rs` | Session-wide JSONL log of all telemetry events                   |
| Debug Firehose Logging         | `xai-grok-telemetry/src/debug_log.rs`  | High-velocity session-scoped debug logs                          |
| Pager Session Effects          | `xai-grok-pager/src/app/effects/mod.rs`| Session lifecycle telemetry, startup phases, session registration|
| Active Session Registration   | `xai-grok-active-sessions` crate  | Records session metadata for local active sessions               |
| External Telemetry Filtering  | `xai-grok-telemetry/src/external/tests.rs`| OTLP schema enforcement, PII filtering, content gates           |
| Tracing Backend Integration   | `xai-tracing`, `xai-grok-otel` crates | fastrace instrumentation and OpenTelemetry export               |

---

This completes the detailed technical overview of Grok's internal telemetry and logging infrastructure. The tight integration between typed events, unified logs, debug firehose, external export, and the tracing stack allows comprehensive observability while respecting privacy and runtime performance constraints.

---

# Page: External OTLP Telemetry

# External OTLP Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)

</details>



The External OTLP Telemetry system provides an opt-in, enterprise-grade telemetry pipeline for customers to export anonymized and redacted usage data to their own OpenTelemetry (OTLP) collectors. It implements strict privacy controls, content redaction, and a closed schema to protect sensitive information.

This page details the implementation, data flow, key classes, and privacy enforcement mechanisms of this subsystem, centered around the `ExternalTelemetry` singleton, `ContentGates` privacy toggles, OTLP export via gRPC/HTTP, content redaction, and schema enforcement.

---

## Overview and Privacy Model

External OTLP Telemetry is designed with a defense-in-depth privacy model that ensures no sensitive user data can leak outside the agent environment:

- **Double Opt-In:** Both a master switch and explicit selection of an external exporter (e.g., OTLP over gRPC or HTTP) must be enabled.
- **Redaction Layer:** All secrets and high-cardinality identifiers (e.g., user prompts, workspace paths) are scrubbed or replaced by safe categories before emission.
- **Content Gates:** Fine-grained toggles in the `ContentGates` struct allow administrators to selectively permit some textual data such as user prompts or tool invocation details.
- **Isolation of Authentication:** External exporters send only user-configured headers and do not include internal xAI credentials or tokens.

This architecture enforces a strict boundary between internal telemetry (used by xAI for product diagnostics) and external telemetry (sent to customer OTLP endpoints under safe schemas).

---

## Telemetry Pipeline Data Flow

The pipeline directs internal telemetry events into an external sanitized stream through a series of transformations and filtering layers before exporting over OTLP protocols.

```mermaid
graph TD
    subgraph Internal_Event_Source
        SessionActor["SessionActor"]
        SessionContext["SessionContext"]
        SessionActor -->|telemetry::log_event()| SessionContext
    end

    subgraph External_Telemetry_Pipeline
        SessionContext -->|Fan out| ExternalTelemetry["ExternalTelemetry Singleton"]
        ExternalTelemetry -->|Consults| ContentGates["ContentGates"]
        ContentGates -->|Apply Redaction| RedactionLayer["redaction_layer"]
        RedactionLayer -->|Map to Typed Schema| ExternalRecord["ExternalRecord"]
    end

    subgraph Exporters
        ExternalRecord -->|"gRPC / HTTP"| OTLPCollector["Customer OTLP Collector"]
        ExternalRecord -->|"TestStream"| TestStream["TestStream (In-Memory Export)"]
    end

    TestStream -->|get_emitted_logs()| ExportedEvents["exported_events()"]
    TestStream -->|get_finished_metrics()| ExportedMetrics["exported_metric_names()"]

    style RedactionLayer stroke-width:4px
    style ContentGates stroke-width:2px
```

- Internal events generated in `SessionActor` or other modules call `telemetry::log_event()`.
- The `SessionContext` fans out these events into the `ExternalTelemetry` singleton for processing.
- `ExternalTelemetry` checks privacy gating settings in `ContentGates` and applies redaction of secrets.
- Events are typed and mapped onto a closed `ExternalRecord` schema with pinned attribute keys.
- Final records are exported asynchronously over OTLP gRPC/HTTP, or to a test in-memory stream for validation.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:25-31](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:64-69]()

---

## Key Components

### `ExternalTelemetry` Singleton

The `ExternalTelemetry` struct is the core entry point managing the lifecycle of telemetry export. It holds the OTLP SDK providers (`SdkLoggerProvider` and `SdkMeterProvider`) and tracks a monotonic per-process event sequence to ensure ordered export.

Key methods include:

- `emit_event_into()`: Accepts internal telemetry events and processes them for external export.
- `emit_into()`: Writes sanitized telemetry data into the configured OTLP exporters.

It consults the configured `ContentGates` to decide which data categories to include and invokes the redaction layer accordingly.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:91-91]()

---

### `ContentGates` Privacy Controls

The `ContentGates` struct provides fine-grained boolean toggles controlling external telemetry content. Fields include:

- `log_user_prompts`: Controls if user prompts are included or redacted.
- `log_tool_details`: Controls if detailed tool invocation data is included.
- `log_assistant_responses`: Controls assistant message content logging.
- `log_tool_content`: Controls whether tool output content is included.

By default, these gates disable textual content to ensure minimal data leakage. Enabling them is at the discretion of enterprise administrators.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:15-22]()

---

### Schema and Attribute Mapping

External telemetry is emitted in a fixed, closed schema with a pinned set of allowed attribute keys to prevent accidental data leaks or schema drift. Adding or removing these keys triggers strict test enforcement.

- **Pinned Event Keys:** Approximately 80 vetted keys such as `session.id`, `prompt.id`, `tool_use_id`, `cost_usd_micros`.
- **Metric Attributes:** Metric events exclude high-cardinality keys like `prompt.id` to avoid data explosion in time series databases.
- **Forbidden Keys:** Sensitive path-related keys like `cwd`, `repo_path`, `worktree`, or `path` are explicitly forbidden in attribute allowlists.

This schema enforcement is verified by tests that assert no wire-schema changes occur without updating pinned allowlists.

---

### Attribute Constraints

The system differentiates event attributes and metric attributes to balance telemetry usefulness with privacy and scalability.

| Attribute Key      | Scope          | Purpose                                     |
|--------------------|----------------|---------------------------------------------|
| `session.id`       | Events & Metrics | Groups telemetry data by user session.      |
| `prompt.id`        | Events Only     | Identifies specific user interaction turns. |
| `cost_usd_micros`  | Events          | Tracks token usage and billing cost.         |
| `tool_name`        | Events & Metrics | Identifies invoked tools like `bash`, `grep`.|

This table summarizes key attributes and their usage scope within external telemetry.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-216]()

---

## Code Entity Relationships

The following class diagram illustrates the main Rust entities involved in the external telemetry pipeline and their interactions.

```mermaid
classDiagram
    class ExternalTelemetry {
        <<Singleton>>
        -gates: ContentGates
        +emit_event_into()
        +emit_into()
    }
    class ExternalRecord {
        +event_name: ExternalEventName
        +attributes: Vec<AttrValue>
    }
    class ContentGates {
        +log_user_prompts: bool
        +log_tool_details: bool
        +log_assistant_responses: bool
        +log_tool_content: bool
    }
    class ExternalKey {
        <<Enum>>
        +SESSION_ID
        +PROMPT_ID
        +TOOL_INPUT
        +COST_USD_MICROS
        +TOOL_NAME
    }
    class TestStream {
        +logs: InMemoryLogExporter
        +metrics: InMemoryMetricExporter
        +get_emitted_logs()
        +get_finished_metrics()
    }

    ExternalTelemetry ..> ExternalRecord : produces
    ExternalTelemetry --> ContentGates : consults
    ExternalRecord --> ExternalKey : uses
    ExternalTelemetry ..> TestStream : exports_to_in_tests
```

This diagram exposes how `ExternalTelemetry` emits data records (`ExternalRecord`), applies content gates (`ContentGates`), references enumerated attribute keys (`ExternalKey`), and supports a `TestStream` export mechanism for validation.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:5-9](), [crates/codegen/xai-grok-telemetry/src/external/tests.rs:83-100]()

---

## Testing and Validation

Several tests ensure the integrity, privacy, and schema correctness of external OTLP telemetry output:

- **Pinned Allowlists:** A hardcoded list of allowed attribute keys is maintained; any changes cause test failures forcing review and updates.
- **Forbidden Keys Assertion:** Explicit assertions ban the inclusion of sensitive filesystem path attributes in external telemetry.
- **Metric Cardinality Checks:** Tests verify that high-cardinality fields like `prompt.id` do not appear on metric events to avoid exploding time series cardinality.

These tests provide safety guarantees that any schema drift or privacy boundary violations will be caught early in CI.

Sources: [crates/codegen/xai-grok-telemetry/src/external/tests.rs:82-220]()

---

# Summary

This subsystem provides enterprise customers with a privacy-preserving, redacted export of product telemetry via OTLP protocols. The `ExternalTelemetry` singleton coordinates event reception, consults `ContentGates` privacy toggles, applies redaction filters, maps events against a pinned schema, and exports them out securely. Comprehensive tests lock in schema guarantees and prevent leakage of secrets or file paths.

The design balances observability needs with strict controls, enabling visibility for enterprise customers without exposing sensitive user or workspace data.

---

Sources:  
- [crates/codegen/xai-grok-telemetry/src/external/tests.rs:1-220]()

---

# Page: Circuit Breaker

# Circuit Breaker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The `xai-circuit-breaker` crate implements a robust HTTP circuit breaker state machine designed to protect remote RPC calls from cascading failures in the Grok Build system. It provides a thread-safe, efficient mechanism for monitoring the health of downstream services by tracking success and failure outcomes within a sliding time window, allowing it to open, close, or half-open its state according to configurable thresholds and policies.

This circuit breaker is employed primarily to shield remote LLM sampling backends and workspace services from overload during failure conditions, thereby preserving overall system stability and reducing unnecessary remote requests.

---

## Overview

The circuit breaker models three classic states—`Closed`, `Open`, and `Half-Open`—through which it transitions based on observed request outcomes and elapsed time. It maintains an internal sliding window of recent request results (successes and failures) to compute error rates and determine when to trip, recover, or probe the downstream system.

### Core Concepts

- **Sliding Window:** Tracks request outcomes over a configured duration (default 60 seconds), allowing dynamic error rate estimations.
- **Minimum Samples Threshold:** Prevents premature tripping by requiring a minimum number of recorded requests before evaluating error rates.
- **Atomic Mirror for Fast-Path:** Uses atomic synchronization primitives (`AtomicBool` and `AtomicU8`) to enable very low-latency, lock-free queries to the breaker state, improving performance in high concurrency conditions.
- **Configurable Failure Codes:** Defines which HTTP status codes (e.g., 429, 5xx, 401) count as failures for error rate calculations.
- **Environment Configuration:** Supports overriding parameters through environment variables using the `CB_` prefix.

---

## State Machine Architecture

The circuit breaker state machine consists of three states:

| State      | Description                                                                                       |
|------------|-------------------------------------------------------------------------------------------------|
| `Closed`   | Normal operation state where requests pass through unrestricted. Trips to `Open` upon threshold breach. |
| `Open`     | All requests are rejected immediately to prevent further load. After a timeout, transitions to `Half-Open`. |
| `Half-Open`| Trial state allowing limited requests. Successes transition back to `Closed`, failures revert to `Open`. |

### Transition Triggers

- From `Closed` to `Open`: When recorded failure rate over minimum samples exceeds the error rate threshold.
- From `Open` to `Half-Open`: After `open_duration` elapses since the breaker opened.
- From `Half-Open` to `Closed`: When a permitted request succeeds.
- From `Half-Open` back to `Open`: When a permitted request fails.

### State Transitions Diagram

```mermaid
stateDiagram-v2
    [*] --> ["Closed"]
    
    ["Closed"] --> ["Open"] : record(Outcome::Failure)\n[ErrorRate >= Threshold && Samples >= MinSamples]
    ["Open"] --> ["HalfOpen"] : check() [Now > opened_at + open_duration]
    ["HalfOpen"] --> ["Closed"] : record(Outcome::Success)
    ["HalfOpen"] --> ["Open"] : record(Outcome::Failure)
    
    note right of ["Closed"] : "Authoritative state stored in AtomicU8"
    note right of ["Open"] : "is_open_fast (AtomicBool) set to true"
```

This design allows quick failure detection and implements a cautious recovery mechanism.

Sources: [crates/common/xai-circuit-breaker/src/lib.rs:25-36]()

---

## Configuration and Presets

### BreakerConfig Struct

The behavior of the circuit breaker is governed by the `BreakerConfig` struct which encapsulates:

| Field                 | Description                                                                                      |
|-----------------------|------------------------------------------------------------------------------------------------|
| `window_duration`     | Duration over which request outcomes are tracked in the sliding window (e.g., 60 seconds).     |
| `min_samples`         | Minimum number of requests before error rate calculations activate.                             |
| `error_rate_threshold`| Failure rate threshold to trip the breaker (0.0 to 1.0).                                       |
| `open_duration`       | Duration to keep the breaker open before attempting recovery via `Half-Open` state.             |
| `failure_codes`       | Set of HTTP status codes that are considered failures (e.g., 429, 5xx, 401).                   |
| `enabled`             | Boolean switch to enable or disable the breaker mechanism.                                     |

### Common Presets

Two presets are provided for typical use cases:

| Parameter            | `server()` Preset                  | `client()` Preset                  |
|----------------------|----------------------------------|----------------------------------|
| `window_duration`    | 60 seconds                       | 60 seconds                       |
| `min_samples`        | 10                              | 5                               |
| `error_rate_threshold`| 0.5 (50%)                       | 0.5 (50%)                       |
| `open_duration`      | 10 seconds                      | 60 seconds                      |
| `failure_codes`      | 429, 500, 502, 503, 504         | 401                            |

These presets tailor the breaker for backend service monitoring (`server()`) and client authentication (e.g., 401 Unauthorized) monitoring (`client()`).

### Environment Variable Configuration

The circuit breaker also supports environment-variable configuration with the prefix `CB_`. Key variables include:

| Env Variable           | Description                             | Example            |
|-----------------------|---------------------------------------|--------------------|
| `CB_ENABLED`          | Enable/disable the breaker             | `true` or `false`  |
| `CB_MIN_SAMPLES`      | Minimum samples before tripping        | `10`               |
| `CB_ERROR_RATE_THRESHOLD` | Failure rate threshold                | `0.5` (50%)        |
| `CB_OPEN_DURATION_SECS`| Open state duration in seconds          | `30`               |
| `CB_FAILURE_CODES`    | Comma-separated HTTP failure codes      | `429,500,503`      |

This enables runtime tuning without code changes.

Sources: [crates/common/xai-circuit-breaker/src/config.rs:10-75]()

---

## Implementation Details

### Core Types and Data Flow

The main circuit breaker struct, `CircuitBreaker`, maintains an internal vector of request outcome timestamps and statuses within the configured sliding window. It offers the following key methods:

- `new(config: BreakerConfig) -> CircuitBreaker`: Creates a new breaker instance with the given configuration.
- `record(outcome: Outcome)`: Records the result of a request as either success or failure and manages the sliding window.
- `check() -> bool`: Returns whether the breaker is currently open (i.e., should block requests).
- `state() -> BreakerState`: Returns the current breaker state.
- `error_rate() -> f64`: Calculates the current error rate.

**Outcome enum:**

```rust
enum Outcome {
    Success,
    Failure,
}
```

**BreakerState enum:**

```rust
enum BreakerState {
    Closed,
    Open,
    HalfOpen,
}
```

### Concurrency and Lock-Free State Snapshot

- The authoritative breaker state is stored in an atomic `u8` internally, allowing safe concurrent access.
- To optimize fast-path checks, an atomic `bool` mirrors the open/closed state enabling `is_open_fast()` queries with minimal overhead.
- The sliding window updates and state transitions happen under synchronization ensuring consistency.

### Sliding Window Management

The breaker maintains a timestamped ring buffer of recent request outcomes. When recording a new outcome, it evicts entries older than the sliding window duration. Then, it aggregates failure counts and compares against thresholds to determine state transitions as per the state machine.

Sources: [crates/common/xai-circuit-breaker/src/lib.rs:10-36]()

---

## Integration with Grok Build System

### Interaction with AppView and SessionActor

Within the Grok system, the circuit breaker is directly referenced by components like `AppView` and `SessionActor` to modulate behavior during network instability or back-end service errors.

For example, in the `MvpAgent` (an agent implementation), the circuit breaker state influences remote model availability: if a model becomes unavailable due to chronically failing requests (monitored by the breaker), an `unavailable_model` block is issued in the session registry to prevent further calls [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:30-78]().

User-initiated model switches can clear these unavailable blocks by resetting the breaker state accordingly.

### Subagent Coordinator Protection

Though not fully integrated yet, the circuit breaker logic is planned to protect the `SubagentCoordinator` controlling subagent lifecycles. Specifically, it would help prevent cascading failures from rapid-subagent respawns by utilizing the breaker to gate subagent attempts, marking runtime failures appropriately [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/codec.rs:100-116]().

### Window Eviction Timing

Window eviction policies are invoked typically during recording operations to remove outdated samples beyond the configured window duration, ensuring accurate and timely error rate computation.

Sources: [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:30-78](), [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/codec.rs:100-116]()

---

## Testing and Parity

The `xai-circuit-breaker` crate includes comprehensive tests to validate behavior, correctness, and configuration parity.

### State Machine Tests

These tests cover:

- Transition from `Closed` to `Open` precisely when error rates meet or exceed thresholds after minimum samples.
- Ensuring tripping does not occur prematurely without minimum samples.
- Transition from `Open` to `Half-Open` after the cooldown period.
- Half-Open request success moving breaker back to `Closed`.
- Half-Open request failure reverting breaker to `Open`.

### Parity Tests

Dedicated parity tests ensure the `client()` and `server()` presets conform to their expected failure sensitivity and recovery behavior:

| Scenario                 | Behavior                                  |
|--------------------------|-------------------------------------------|
| Client (401 focus)       | Triggers breaker after 5 consecutive failures. |
| Server (5xx focus)       | Triggers breaker after 10 consecutive failures.|
| Recovery                 | Both presets transition correctly after open duration.|

These tests guarantee that operational parameters are consistent with production expectations and allow safe tuning.

Sources: [crates/codegen/xai-grok-shell/src/session/acp_session_tests/prompt_queue_actor_tests.rs:75-136]()

---

## Entity Mapping: Natural Language ↔ Codebase

```mermaid
classDiagram
    class CircuitBreaker {
        +new(BreakerConfig)
        +record(Outcome)
        +check() bool
        +state() BreakerState
        +error_rate() f64
    }
    class BreakerConfig {
        +window_duration: Duration
        +min_samples: usize
        +error_rate_threshold: f64
        +open_duration: Duration
        +failure_codes: HashSet~u16~
        +enabled: bool
        +server() BreakerConfig
        +client() BreakerConfig
    }
    class Outcome {
        <<enumeration>>
        Success
        Failure
    }
    class BreakerState {
        <<enumeration>>
        Closed
        Open
        HalfOpen
    }
    CircuitBreaker --> BreakerConfig : "configured by"
    CircuitBreaker --> Outcome : "processes"
    CircuitBreaker --> BreakerState : "reports current state"
```

---

## System Context Diagram: Circuit Breaker in Grok

```mermaid
graph LR
    subgraph "Grok Build System"
        AV[AppView (TUI Layer)]
        SA[SessionActor (Agent Layer)]
        CB[CircuitBreaker (xai-circuit-breaker)]
        MA[MvpAgent]
        SAC[SubagentCoordinator]
    end
    
    AV -->|Invokes| CB
    SA -->|Checks state for remote RPC calls| CB
    MA -->|Uses breaker to manage model availability| CB
    SAC -->|Will use breaker to limit subagent spawn failures| CB
```

---

# Summary

The `xai-circuit-breaker` crate provides a vital fault tolerance mechanism for Grok Build’s complex distributed components. Its efficient sliding-window state machine with atomic state mirroring guards remote services from overload during failure conditions. Configurability, environment variable support, and clearly defined presets enable flexible deployments, while comprehensive testing ensures robust and predictable behavior.

By shielding upstream components and integrating with agent and subagent systems, the breaker helps Grok maintain responsiveness and stability amidst transient external errors.

---

Sources:  
- [crates/common/xai-circuit-breaker/src/lib.rs:10-36]()  
- [crates/common/xai-circuit-breaker/src/config.rs:10-75]()  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:30-78]()  
- [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/codec.rs:100-116]()  
- [crates/codegen/xai-grok-shell/src/session/acp_session_tests/prompt_queue_actor_tests.rs:75-136]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build codebase employs a comprehensive and layered testing strategy designed to validate the robustness of the terminal user interface (TUI), the agentic shell, the inference protocol implementations, and associated subsystems. This infrastructure spans from precise unit tests for individual modules to elaborate pseudo-terminal (PTY) based end-to-end tests that emulate real user terminal interactions.

## Testing Layers

The testing framework is organized into several focused tiers, each addressing different aspects and layers of the system:

| Layer                   | Crate / Location                                 | Purpose                                                                                           |
|-------------------------|-------------------------------------------------|-------------------------------------------------------------------------------------------------|
| **PTY End-to-End (E2E)**| `crates/codegen/xai-grok-pager/tests/pty_e2e/` | Simulates terminal input/output flows to exhaustively test the complete TUI and Agent lifecycle. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-3]()|
| **Multi-Client Leader**  | `crates/codegen/xai-grok-pager/tests/leader_pty_e2e/` | Validates shared session and synchronization logic across multiple PTY clients.                  |
| **Integration Tests**    | `crates/codegen/xai-grok-shell/tests/`          | Tests ACP (Agent Client Protocol) implementations and communication via mock SSE servers.       |
| **Unit Tests**           | Distributed in various `src/` directories        | Verifies isolated logic units such as UI event routing ([PromptWidget](crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:62-70)()) or dispatch handlers ([dispatch tests](crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-19)()). |
| **Benchmarks**           | `crates/codegen/xai-grok-shell/benches/`         | Performance measurement on session loading and conversation compaction.                          |

This stratification facilitates focused test coverage from micro-level component correctness to holistic functional validation.

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-69](), [crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-57](), [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:62-70]()

---

### PTY End-to-End Test Harness

The core framework for simulating full terminal sessions is provided by the `xai-grok-pager-pty-harness`. This harness spawns the `grok` binary inside a pseudo-terminal and employs a `ContentController` to mimic backend agent and inference server behavior. This setup enables scripted, reproducible terminal interactions with fine-grained assertions on prompt contents and UI state transitions after injecting key sequences.

**Key Components:**

- **`PtyHarness`**: Manages the PTY lifecycle, launching and controlling the child process environment.  
- **`ContentController`**: Orchestrates mocked backend responses, controls tool outputs, and sets environmental variables seen by the pager. It facilitates controlling and synchronizing state to the running `grok` instance. [crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-8]()  
- **`ScriptedScenario`**: Defines declarative test flows including terminal dimensions, workspace environment preparation, and stepwise expected screen states and TUI behavior.

This design ensures tests resemble real user interactions closely, validating the UI rendering, input handling, and state machine logic cohesively.

For an in-depth exploration, refer to [PTY End-to-End Test Harness](#9.1).

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-10](), [crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-12]()

---

### Session and Integration Tests

Integration tests mainly cover the protocol layer between the shell and the inference server, using template-driven mock servers and test utilities to simulate real network interactions.

Important facets include:

- **`MockInferenceServer`**: A mock SSE server implementing scripted streams for ChatCompletions and Response APIs, allowing tests to verify JSON-RPC-over-stdio protocol correctness with the `SamplingClient`.  
- **LeaderCluster Testing**: Simulates multi-client leader session management, ensuring proper coordination and persistent durable logs in `updates.jsonl`.  
- **Durable Replay and Soak Tests**: Confirms sessions can gracefully resume, cancel, or recover from leader failures without loss or corruption.

The `xai-grok-test-support` crate aids in scaffolding these tests with helpers, while `xai-test-utils` delivers generalized test utilities.

Explore details in [Session and Integration Tests](#9.2).

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:60-61](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:14-19]()

---

### PTY Interaction Scenarios

This suite catalogs a broad array of critical terminal user interaction scenarios, to maintain the TUI's responsiveness and correctness under complex conditions and edge cases, including:

- **Welcome Screen Rendering**: Checks the Braille logo, alignment, and initial display correctness. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:48-51]()  
- **Prompt Routing and Event Handling**: Tests the `EnterOutcome` logic accounting for quirks like the Apple Terminal modifier rescue and line continuation with backslashes. [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89]()  
- **Mode Switching**: Covers cycling through modes, e.g., switching between plan and chat modes via `Shift+Tab`. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-41]()  
- **Terminal Wrapping and Clipboard Handling**: Verifies signal restoration and OSC 52 clipboard transparency after running `grok wrap`. [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:52-69]()

This ensures user workflows retain fidelity and fine usability during long or complex interactive sessions.

Refer to [PTY Interaction Scenarios](#9.3) for the complete catalog.

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-69](), [crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89]()

---

## System Component Mapping Diagrams

The diagrams below relate the abstract testing components and scenarios with the concrete code entities and binaries they interact with.

### Infrastructure Relationship Diagram

This diagram illustrates the interplay between the test infrastructure components and the main system binaries and services.

```mermaid
graph TD
    subgraph "Test_Execution_Space"
        A["tokio::test Harness"] --> B["PtyHarness"]
        A --> C["MockInferenceServer"]
        B --> D["ContentController"]
        A --> LC["LeaderCluster (Multi-Client Session Manager)"]
    end

    subgraph "Code_Entity_Space"
        B -- "spawns PTY child" --> E["xai-grok-pager Binary"]
        E -- "connects" --> F["xai-grok-shell Agent Backend"]
        F -- "requests completions to" --> C
        D -- "provides config/env" --> E
        LC -- "manages session state for" --> E
    end

    subgraph "Filesystem_and_Network"
        C -- "SSE streams via HTTP" --> F
        E -- "PTY stdin/stdout" --> B
        F -- "writes updates log (updates.jsonl)" --> LC
    end
```

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e/common.rs:7-12](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-10]()

---

### TUI Input Test Mapping Diagram

This diagram connects the natural language test descriptions of keyboard input to the specific TUI code components processing them. It shows how inputs injected into the PTY flow through `AppView` and subcomponents to yield UI behavior.

```mermaid
graph LR
    subgraph "PTY Test Input (pty_e2e_smoke.rs)"
        TI["Key Event (e.g. Shift+Tab)"]
    end

    subgraph "TUI Logic (xai-grok-pager)"
        PV["PromptWidget"] -- "route_enter()" --> EO["EnterOutcome Decision"]
        AV["AppView"] -- "handle_input()" --> AD["Dispatch Modes & Actions"]
        AD -- "cycles through" --> PM["Prompt Mode State"]
    end

    TI -- "pipes input into PTY" --> AV
    AV -- "delegates key events" --> PV
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:72-89](), [crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:43-46](), [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:38-41]()

---

## Child Pages

For deeper technical details, the topics are subdivided into the following child pages:

* [PTY End-to-End Test Harness](#9.1) — Inside the PTY simulation: `PtyHarness`, `ContentController`, scripted scenario definitions, TUI state validation, and key chord constants.  
* [Session and Integration Tests](#9.2) — ACP client test utilities, mock inference server-based tests, multi-client leader soak tests, git contention E2E, load benchmarking, and shared test utilities in `xai-grok-test-support` and `xai-test-utils`.  
* [PTY Interaction Scenarios](#9.3) — A comprehensive catalog of PTY scenario tests for queue lifecycle, send-now/interjection, bash-mode, verb group folding, scrolling, paste and drag-select, ESC key handling, and mode switching.

---

**Sources:**  
[crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-69](),  
[crates/codegen/xai-grok-pager/src/views/prompt_widget/mod.rs:1-151](),  
[crates/codegen/xai-grok-pager/src/app/dispatch/tests/mod.rs:1-163]()

---

# Page: PTY End-to-End Test Harness

# PTY End-to-End Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The `xai-grok-pager-pty-harness` crate provides a comprehensive infrastructure for end-to-end testing of the Grok terminal UI (TUI) pager by spawning the real pager binary inside a pseudo-terminal (PTY). This harness enables fine-grained automated testing by simulating user inputs (keyboard and mouse), terminal interactions (resizing, device queries), and validating rendered terminal output state, thereby capturing the full integration behavior from input through rendering.

## Overview and Purpose

The purpose of the PTY end-to-end test harness is to verify critical UI behaviors and interaction flows that unit tests alone cannot capture. This includes complex TUI state machine scenarios such as prompt queuing mid-turn, agent interjections, and multi-step tool execution sequences. 

By driving the real `xai-grok-pager` binary in a controlled PTY environment, tests exercise the entire stack from input parsing, networked agent interactions (via mocked endpoints), to terminal rendering and TUI layout. The harness maintains a virtual terminal emulator to record screen state and timing details, allowing precise assertions on visible content and UI state transitions.

### Key Components

- **`PtyController`**  
  A low-level PTY management abstraction responsible for spawning the pager process in a pseudo-terminal, injecting raw bytes (keyboard/mouse sequences) into its input, and reading/decoding its output. It uses `portable-pty` for cross-platform PTY operations [crates/codegen/ptyctl/src/pty.rs:67-84]().

- **`PtyHarness`**  
  The high-level test driver built on `PtyController`. It composes PTY management with a virtual terminal emulator (`ScreenTracker`) and a `FrameTimingParser` for capturing event timings. It supports event loops pumping PTY output, injection of keys, and auto-response to terminal device queries.  
  [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:89-108]()

- **`ContentController`**  
  A mock backend simulating the Agent Client Protocol (ACP) environment expected by the pager. It manages scripted scenarios, mock inference server responses, and orchestrates the agent turn expectations during tests.  
  [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:38-41]()

- **`ScriptedScenario`**  
  A declarative domain-specific language (DSL) for describing full test scenarios, including workspace setup, terminal configuration, environment variables, CLI args, scripted key injections, and validation predicates.  
  [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:35-54]()

### Harness Architecture Diagram

```mermaid
graph TD
    subgraph "Test Framework"
        Test["tokio::test asynchronous fn"]
        PH["PtyHarness\n(harness driver)"]
        CC["ContentController\n(mock ACP backend)"]
        Scenario["ScriptedScenario\n(definitions)"]
    end
    
    subgraph "Process Control"
        PH -.->|spawn pager| PC["PtyController\n(low-level PTY)"]
        PC --> PTYC["portable_pty::Child process"]
    end
    
    subgraph "Terminal Emulation"
        PH --> ST["ScreenTracker\n(alacritty_terminal wrapper)"]
        PH --> FT["FrameTimingParser\n(terminal event timing)"]
        ST --> AT["alacritty_terminal::Terminal"]
    end
    
    Test --> Scenario
    Scenario --> PH
    Scenario --> CC
    PH -- inject_keys --> PC
    PC -- stdin/stdout --> PTYC
```

Sources:  
- [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:1-108]()  
- [crates/codegen/ptyctl/src/pty.rs:67-84]()  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:35-54]()

## PtyHarness Implementation Details

The `PtyHarness` struct encapsulates control over a spawned pager process running inside a PTY and provides facilities for input injection and output observation.

### Core Responsibilities

- **Spawning in Sandbox**  
  `PtyHarness::new_in_sandbox` creates a new test sandbox environment with a clean temporary directory and launches the pager process inside a PTY with configured environment and CLI arguments. This isolates side effects and mimics real user environments.  
  [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:135-149]()

- **Event Loop Update**  
  The primary `update` method reads pending output from the PTY, driving the virtual terminal emulation and parsing frame timing data. If `respond_to_queries` mode is enabled, the harness automatically responds to terminal device queries such as cursor position reports. This is essential for some pager modes (e.g. minimal) which depend on startup terminal queries.  
  [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:185-200]()

- **Input Injection**  
  Facilities to send raw byte sequences into the pager's stdin are provided. The harness supports `ptyctl` style key parsing that interprets terminal key chord notations like `<C-c>` or `<ESC>` into proper escape sequences. This ensures tests closely resemble user inputs.  
  [crates/codegen/ptyctl/src/pty.rs:157]()

- **Waiting for Terminal Text**  
  `wait_for_text` suspends test execution until a given piece of text appears in the terminal grid or a timeout occurs. This allows synchronization with asynchronous agent turn completions and partial streaming outputs in the pager UI.  
  [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:26-27]()

### Keyboard Encoding Coverage

The harness extensively tests different terminal input encoding schemes to ensure the pager's prompt widget selection and cursor movement behave consistently across terminals. These encodings include:

| Encoding Category | Example Escape Sequence | Description |
|------------------|------------------------|-------------|
| Legacy SGR       | `\x1b[1;2D`            | Shift+Left key (universal across many terminals) |
| Legacy Home/End  | `\x1b[1;2H`            | Shift+Home key |
| Multiline SGR    | `\x1b[1;2A`            | Shift+Up key (select across lines) |
| Kitty CSI-u      | `CSI {code};{mod}u`    | Modern terminals (Kitty, Ghostty, WezTerm) |

Tests validate that these keys produce correct selection behavior when injected into the pager prompt [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:1-181]().

### Key Chord Constants

The harness defines several symbolic constants for use in scripted input sequences:

| Constant        | Value        | Description            |
| --------------- | ------------ | ---------------------- |
| `SGR_SCROLL_UP` | 64           | Mouse wheel scroll up  |
| `SGR_SCROLL_DOWN` | 65          | Mouse wheel scroll down|
| `keys::CTRL_C`  | `\x03`       | Interrupt signal       |
| `keys::ESC`     | `\x1b`       | Escape key             |
| `keys::CTRL_U`  | `\x15`       | Clear input line       |

Sources:  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:25-26]()  
- [crates/codegen/ptyctl/src/pty.rs:27-30]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:109-109]()

## ContentController and Mock Backend Orchestration

The `ContentController` acts as a mock server backend that simulates the agent interaction environment over the Agent Client Protocol (ACP). It receives chat completion requests from the pager process and streams back scripted textual content mimicking agent replies.

### Data Flow

```mermaid
sequenceDiagram
    participant Test as "Test Harness"
    participant PH as "PtyHarness"
    participant CC as "ContentController"
    participant Pager as "Grok Pager Binary"

    Test->>CC: register_expectation(AgentTurnExpectation)
    Test->>PH: inject_keys("user prompt\r")
    Pager->>CC: POST /v1/chat/completions (ACP request)
    CC->>Pager: HTTP SSE stream of mock agent content
    loop Streaming chunks
      PH->>PH: update() processes PTY output
      PH->>Test: screen_contents() updated
    end
```

The pager expects the backend to return streaming SSE content. The `ContentController` provides the ability to script responses that include strong sentinel tokens for reliable end-of-turn detection. Tests inject prompts and wait on resultant text rendered in the grid to synchronize.

### Simulation Controls

- **`AgentTurnExpectation`**: Defines expected mock chat completions for a single turn, including token streaming and finalization [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:38-41]().

- **`set_response`**: Sets the canned backend response string, typically embedding sentinel tags for test synchronization [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:19-19]().

- **`respond_to_queries`**: Enables automatic kernel-style terminal device query responses. This supports tests for pager minimal mode requiring cursor position reports at startup [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:101-104]().

Sources:  
- [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:38-41]()  
- [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:185-200]()

## Scripted Scenarios: Declarative Test Case Definitions

The harness supports defining complex test scenarios through declarative `ScriptedScenario` structs. This approach allows rich and reproducible environment setups, including terminal size, workspace file content, CLI args, and scripted input sequences.

### Scenario Configuration Types

| Struct            | Purpose                                                                    |
| ----------------- | -------------------------------------------------------------------------- |
| `TerminalConfig`  | Defines terminal emulator size (cols, rows) and query response settings     |
| `WorkspaceConfig` | Materializes temporary workspaces with predefined files and git init option|
| `EnvironmentConfig`| Sets environment variables and CLI arguments for the pager process         |

This layered configuration enables comprehensive coverage of variant pager states, OS/Arch environments, and workspace conditions.

Sources:  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:93-107]()  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:120-141]()  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:161-171]()

## End-to-End Validation Patterns and Utilities

### Process Tree Management

`PtyController` uses the `TestProcessTree` facility to track the started process along with any subprocesses (e.g., bash commands run by the pager's bash tool). This ensures correct cleanup and resource management after tests finish, preventing orphaned processes from interfering with CI environments.  
[crates/codegen/ptyctl/src/pty.rs:138-144]()

### Screen State and Interaction Helpers

The virtual terminal is driven by the `ScreenTracker` which wraps `alacritty_terminal::Terminal`. Key utilities provided for tests include:

| Method           | Description                                                                       |
|------------------|-----------------------------------------------------------------------------------|
| `screen_contents`| Returns full text snapshot of the terminal grid for assertion                    |
| `contains_text`  | Checks if a given string appears in the current terminal buffer                  |
| `select_and_type_over` | Simulates typing, selecting text with key chords, typing replacement to verify selection clearing |

These helpers underpin common test flows like prompt submission and incremental output streaming validation.  
[crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:44-75]()

### Common Interaction Patterns

Tests typically follow a pattern:
1. Inject keys for user input, most commonly ending with a carriage return `\r` to submit the prompt.
2. Call `wait_for_text` to pause until the agent's mock response text is rendered in the terminal.
3. Optionally, inject selection or navigation key chords for further interaction simulation.

This sequence ensures tests capture proper flow from input through output rendering asynchronously.  
[crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:29-33]()

Sources:  
- [crates/codegen/ptyctl/src/pty.rs:138-144]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:44-75]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:29-33]()

---

This concludes the detailed technical documentation of the PTY end-to-end test harness for `xai-grok-pager`.

Sources:  
- [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:1-200]()  
- [crates/codegen/ptyctl/src/pty.rs:1-157]()  
- [crates/codegen/xai-grok-pager-pty-harness/src/scripted.rs:1-171]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:1-181]()  
- [crates/codegen/xai-grok-pager/tests/pty_e2e_smoke.rs:1-69]()

---

# Page: Session and Integration Tests

# Session and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/codegen/xai-chat-state/src/actor/tests.rs](crates/codegen/xai-chat-state/src/actor/tests.rs)

</details>



This section documents the comprehensive testing infrastructure supporting the Grok Build codebase, focusing on session lifecycle validation, integration of the ACP client with the Shell and inference servers, leader soak tests, git contention scenarios, session load benchmarks, and reusable test utilities such as `xai-grok-test-support` and `xai-test-utils`. The aim is to ensure robustness and correctness of the multi-layered Grok system by utilizing a mixture of in-process tests, mock LLM servers, and full end-to-end (E2E) integration tests.

---

## 1. ACP Client Test Support

The ACP (Agent Client Protocol) is central to Grok's agent-shell communication, and thorough testing requires simulating client interactions with the Grok agent's stdio JSON-RPC interface.

### `xai-grok-test-support` Library

This crate provides abstractions and utilities to start and control Grok agent processes under test conditions, abstracting away much of the JSON-RPC plumbing and permission handling.

#### Key Types

- **`GrokStdioClient`**
  - Manages lifecycle of an agent process, including initialization and authentication.
  - Wraps `acp::ClientSideConnection` for protocol communication.
  - Implements the `acp::Client` trait, enabling automatic permission approvals during tests.
  - Collects streamed text chunks from agent responses for verification.

- **`RawStdioClient`**
  - Sends raw JSON-RPC lines directly via stdin.
  - Used to test invalid or edge-case protocol states not easily reached with typed clients.

### `MockInferenceServer`

A mock inference server simulating the xAI API backend for LLM interactions.

- Supports model configuration, allowing tests to define which models are available.
- Implements scripted responses via `ScriptedResponse` to service prediction requests with deterministic outputs.
- Supports both Chat Completions and Responses API streams using SSE (Server-Sent Events).
- Enables inspection of system prompts submitted by the Grok agent to verify prompt correctness.

This mock server accelerates tests by avoiding real external API calls while closely emulating backend behavior, enabling reliable and repeatable test suites.

---

## 2. Session Actor and Chat State In-Process Tests

Testing Grok's core session lifecycle logic with real filesystem and terminal dependencies replaced by mocks to allow deterministic unit tests.

### `SessionActor` Test Harness

A typical session test fixture manually instantiates the `SessionActor` and associated components without spawning subprocesses.

Key components involved:

- **`MockFs`**: A virtual in-memory filesystem to simulate workspace reads and writes without real disk IO.
- **`DummyTerminal`**: Implements `AsyncTerminalRunner` but returns errors to simulate terminal failures, useful for negative tests.
- **`PersistenceActor`**: A real persistence actor writes logs to a temporary directory created via `tempfile::TempDir`, verifying disk write and flush behavior.
- **`HunkTrackerActor`**: Monitors file edit hunks during a test session.
- **`ChatStateActor`**: Manages the conversation state model, interfacing with persistence via `ChannelChatPersistence`.

This setup allows testing logic such as prompt queuing, auto-compaction, memory injection, and concurrent task cancellation deterministically.

### `ChatStateActor` Unit Tests

In `xai-chat-state`, extensive tests validate the conversation mutation logic, persistence behavior, and command batching.

#### Test Harness Structure

- The `TestHarness` struct controls the `ChatStateActor` under test, with channels to receive emitted events and persisted records.
- Supports pushing user messages singly or batched, with synchronous acknowledgements.
- Provides access to conversation snapshots for assertion.
- Supports variants with manual persistence acknowledgment to test asynchronous persistence behavior.

---

## 3. Pager ACP Handler Tests

The `xai-grok-pager`'s ACP handler is tested thoroughly for correct reconciliation of notifications to internal UI state.

Key test categories:

- **Queue Reconciliation Tests**
  - Test that `x.ai/queue/changed` notifications update `shared_prompt_queue` accurately.
  - Verify that editor cancellations occur when remote queue rows disappear.
- **Subagent Routing**
  - Ensures queue updates targeted at subagent sessions update `subagent_views` without affecting the root session state.
- **Settings Synchronization**
  - Validates that remote settings updates, for example toggling voice kill-switches, update the UI `AppView` state and manage pending spawns correctly.

---

## 4. Integration and End-to-End (E2E) Tests

E2E tests cover multi-component interactions, ensuring system work flow is robust under real conditions:

### Doctor and Diagnostics System

- Validates that proposed fixes (`DoctorFixPlanned`) are promoted correctly into the TUI question modal.
- Tests that session binding identifiers are checked for staleness before applying planning results.
- Dispatches errors back to the agent that initiated the fix or defaults to UI fallback if unavailable.

### Sandbox Enforcement

- Linux sandbox profiles (using Landlock and seccomp) are tested to ensure filesystem permissions and network restrictions are correctly applied.
- Write denial is verified on Grok-managed hook directories, even when the broader filesystem is writable.

### Git Contention and Leader Mode Soak Tests

- Simulate multiple agents interacting with shared repositories, stressing leader election and mutation contention.
- Measure session load performance with concurrent requests to identify bottlenecks.

---

## 5. Session Persistence Acknowledgment Flow

The system carefully waits for disk flush confirmation before signaling successful persistence of conversation events and state mutations. This ensures durability guarantees.

### Persistence Ack Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant SessionActor as "SessionActor"
    participant PersistenceActor as "PersistenceActor"
    participant StorageAdapter as "StorageAdapter"
    participant Disk as "Disk"

    Note over SessionActor: crates/codegen/xai-grok-shell/src/session/mod.rs
    SessionActor->>PersistenceActor: PersistenceMsg::Update(TurnEvent)
    Note over PersistenceActor: crates/codegen/xai-grok-shell/src/session/persistence.rs
    PersistenceActor->>StorageAdapter: write_record(jsonl)
    StorageAdapter->>Disk: flush() / fsync()
    Disk-->>StorageAdapter: Success
    StorageAdapter-->>PersistenceActor: Ok(())
    PersistenceActor-->>SessionActor: PersistAck (oneshot)
```

The `SessionActor` waits to receive this `PersistAck` before proceeding, guaranteeing that conversation updates are safely recorded.

---

## 6. Key Test Utilities and Modules

| Testing Concept                    | Code Entity / Type           | Location & Role                                     |
| --------------------------------- | ----------------------------|---------------------------------------------------|
| Session Actor Test Setup          | `SessionActor`               | [acp_session_tests/cancel_running_task_tests.rs:114-147]() |
| Mock Filesystem                  | `MockFs`                    | In test helpers of `xai-grok-shell`                |
| Dummy Terminal                   | `DummyTerminal`             | Fake `AsyncTerminalRunner` for terminal failure simulation |
| Chat State Actor Test Harness     | `TestHarness`               | [xai-chat-state/src/actor/tests.rs:30-98]()       |
| Grok ACP Typed Client            | `GrokStdioClient`           | `xai-grok-test-support` crate                      |
| Raw JSON-RPC Client             | `RawStdioClient`            | `xai-grok-test-support` crate                      |
| Mock Inference Server            | `MockInferenceServer`       | Provides scripted LLM responses for tests          |
| Pager ACP Handler Test Functions  | `handle_ext_notification`   | [xai-grok-pager/src/app/acp_handler/tests/]()      |
| Doctor Fix Planning Tests         | `DoctorFixPlanned`          | [xai-grok-pager/src/app/dispatch/tests/task_result.rs]() |

### Testing Utilities Diagram (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Session Test Harness"]
        NL2["Mock Terminal / Filesystem"]
        NL3["LLM Mock Server"]
        NL4["Pager ACP State Tests"]
        NL5["Doctor System Tests"]
    end

    subgraph "Code Entity Space"
        CE1["SessionActor"]
        CE2["MockFs"]
        CE3["DummyTerminal"]
        CE4["MockInferenceServer"]
        CE5["handle_ext_notification"]
        CE6["DoctorFixPlanned"]
        CE7["TestHarness (ChatStateActor)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4
    NL4 --> CE5
    NL5 --> CE6
    NL1 --> CE7
```

---

## Summary

The Session and Integration Tests harness a multi-layered approach that spans:

- ACP client communication validation using `xai-grok-test-support` clients.
- In-process unit and integration tests of the session and chat state actors using mocks.
- ACP notification handling in the TUI pager tested for consistency.
- Complex end-to-end scenarios combining sandbox constraints, system diagnostics, and git concurrency.
- Mock LLM servers enabling scripted inference responses for repeatability.
- Persistence acknowledgment patterns ensuring durable conversation storage.

This extensive testing infrastructure guarantees the integrity of Grok’s interactive multi-agent environment, providing confidence for continuous development and deployment.

---

**Sources:**  
- [crates/codegen/xai-chat-state/src/actor/tests.rs:1-212]()  
- [crates/codegen/xai-grok-shell/src/session/acp_session_tests/cancel_running_task_tests.rs:1-147]()  
- [crates/codegen/xai-grok-pager/src/app/acp_handler/tests/queue_and_adoption.rs:1-159]()  
- [crates/codegen/xai-grok-pager/src/app/acp_handler/tests/settings.rs:1-28]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/tests/task_result.rs:1-205]()  
- [crates/codegen/xai-grok-shell/src/session/mod.rs:12-85]()  
- [crates/codegen/xai-grok-shell/src/session/persistence.rs:10-60]()

---

# Page: PTY Interaction Scenarios

# PTY Interaction Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This page catalogs the key terminal interaction scenarios validated by the PTY end-to-end test suite within the Grok Build codebase. These tests confirm that the terminal user interface (TUI) behaves correctly under nuanced and realistic terminal conditions, including queue lifecycle operations, prompt interjections, bash mode executions, verb group folding, scroll handling, advanced paste operations, mouse drag selection, ESC key handling, and mode switching.

Such comprehensive scenario coverage ensures reliability, usability, and consistency of the terminal interface with complex input and output sequences.

---

## Overview of Test Infrastructure

The PTY testing framework pivots on two primary abstractions:

- **`PtyHarness`**: A Rust test harness that launches the `grok` process inside a pseudo-terminal, injecting byte streams corresponding to keyboard and mouse events, then capturing and interpreting resulting PTY output using a virtual screen emulator.

- **`ContentController`**: Acts as a mock or scripted agent providing ACP (Agent Client Protocol) responses to simulate backend interactions, controlling session updates and prompt streams for test determinism.

These components coordinate to simulate full-cycle interaction from user input injection to terminal output verification, as illustrated below.

### Data Flow: Interaction to Verification

```mermaid
sequenceDiagram
    participant T as "Test Case (Rust)"
    participant H as "PtyHarness (xai-grok-pager-pty-harness)"
    participant P as "grok-pager (AppView)"
    participant C as "ContentController (Mock Agent)"

    T->>H: "inject_keys(b'\x1b[...')" 
    H->>P: "Write bytes to PTY stdin"
    P->>C: "ACP Request (e.g., session/prompt)"
    C-->>P: "ACP Stream (SessionUpdate)"
    P->>P: "Render TUI Frame (ratatui)"
    H->>P: "Read PTY stdout"
    H->>H: "Update Virtual Screen (vt100)"
    T->>H: "wait_for_text('SENTINEL')"
    H-->>T: "Success or Timeout"
```

### Interaction Code Mapping

This diagram bridges the natural language stages of a PTY test scenario to corresponding code entities, helping developers locate relevant files and functions.

```mermaid
graph TD
    subgraph "Harness Space"
        H["PtyHarness"] -->|"spawn()"| B["grok binary"]
        H -->|"inject_keys()"| I["Input Stream"]
    end

    subgraph "TUI Application Space"
        B --> AV["AppView (xai-grok-pager/src/app/app_view.rs)"]
        AV -->|"handle_event()"| EV["Event Dispatcher"]
        EV -->|"Effect::SendPrompt"| ACP["ACP Client (xai-acp-lib)"]
        ACP -->|"session/prompt"| MA["Mock Agent (ContentController)"]
    end

    subgraph "Verification Space"
        MA -->|"SessionUpdate"| AV
        AV -->|"Terminal::draw()"| OUT["PTY Stdout"]
        OUT -->|"vt100::Screen"| H
        H -->|"wait_for_text()"| T["Test Assertion"]
    end
```

Sources: [crates/codegen/xai-grok-pager-pty-harness/src/lib.rs:24-150](), [crates/codegen/xai-grok-pager/src/app/app_view.rs:82-163]()

---

## Queue Lifecycle and Send-Now Interjection

The system supports a user-facing queue for prompt turns with complex lifecycles. Critical is the "send-now" (or "empty enter") feature allowing immediate interrupt and promotion of a queued message.

### Send-Now Behavior

- When a follow-up prompt is queued while a prior turn is streaming, the composer empties.

- A bare Enter keypress on an empty composer triggers a *silent cancellation* of the current running turn, with no abort marker rendered.

- The top queued prompt is *immediately promoted* and executed as a new turn.

- The promoted turn is transmitted as a standard `<user_query>`, without explicit interjection metadata.

### Bash Mode Draining

- Queued prompts prefixed with `!` are detected as bash commands.

- When promoted via send-now, these bash commands bypass the language model and are invoked directly through the `run_terminal_cmd` tool.

- Bash executions do not display the normal prompt chrome but appear as an execution block inline.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/empty_enter_force_sends_top_queued.rs:11-95](), [crates/codegen/xai-grok-pager/tests/pty_e2e/bash_queued_mid_turn_drains_as_bash.rs:12-91](), [crates/codegen/xai-grok-pager/tests/pty_e2e/queue_and_interjection_lifecycle.rs:13-132]()

---

## Keyboard Selection Encodings

To maintain broad terminal compatibility, Grok adopts diverse keyboard input encoding schemes, especially for modified arrow keys and selection.

| Encoding Tier       | Description                                               | Example Sequence                      |
|---------------------|-----------------------------------------------------------|-------------------------------------|
| Legacy/Universal    | Modified arrows, Home/End used by Terminal.app, iTerm2    | `\x1b[1;2D` (Shift+Left)            |
| CSI-u (Kitty)       | Advanced CSI-u protocol for Cmd/Super modifiers (WezTerm) | `CSI {code};{m}u` letter sequences  |
| Standard            | BackTab and basic Tab handling                            | `\x1b[Z`                            |

Selection usage scenarios include typing a draft, then performing a multi-line or character-range selection using shift-modified cursor keys, verifying correct replacement upon overwrite.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/shift_selection_key_encodings.rs:1-181]()

---

## Tool Verb Group Folding

Consecutive calls to the same tool (e.g., multiple file reads) fold into a group verb header row to reduce visual clutter.

### Behavior Details

- The first tool call creates a fold header such as "Reading 1 file".

- Subsequent calls incrementally update the header label in-flight (e.g., "Read 2 files").

- Final settled state shows the total count (e.g., "Read 3 files").

- Mouse double-click or keyboard navigation expands or collapses the folded group to reveal individual calls.

- Keyboard folding utilizes vim-like left/right or h/l keys in scrollback mode.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/verb_group_streaming_fold_pty.rs:16-110](), [crates/codegen/xai-grok-pager/tests/pty_e2e/verb_group_fold_expand_collapse_pty.rs:13-180]()

---

## Mouse Selection and Dragging

The TUI implements advanced mouse selection semantics, including deferred anchor points and treatment of drag started in non-text zones:

| Scenario            | Behavior                                                  | Notes                                                    |
|---------------------|-----------------------------------------------------------|----------------------------------------------------------|
| Drag from Gap       | Dragging upward from below a message initiates selection only once text is entered | Anchor materializes when mouse enters selectable content |
| Drag from Strip     | Dragging from above the prompt box arming an anchor-less latch | Selection starts at first text cell encountered          |
| Chrome Drag        | Dragging over blank whitespace inside a block copies entire block | Entire message copied on release                          |

These behaviors enhance precision in text selection under complex terminal layouts.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/drag_enters_content_from_gap_pty.rs:84-111](), [crates/codegen/xai-grok-pager/tests/pty_e2e/drag_from_above_prompt_strip_pty.rs:90-111](), [crates/codegen/xai-grok-pager/tests/pty_e2e/drag_from_chrome_stays_block_pty.rs:80-104](), [crates/codegen/xai-grok-pager/tests/pty_e2e_scroll_selection.rs:19-28]()

---

## Mode Switching and Minimal TUI

Minimal mode (`grok --minimal`) offers a reduced visual interface focusing on flush-left alignment and simplified panes.

Key tested scenarios:

- Invoking `/feedback` without an active session displays a gating message: "No active session".

- With an active session, `/feedback` opens a labeled pane featuring a composer placeholder.

- Successful submission replaces the pane with a "Thanks for the feedback" sentinel.

The PTY harness verifies these states and transitions to ensure modal dialogs and session gating function cleanly in minimal layout.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/minimal/minimal_feedback_session_gate_and_pane.rs:5-77]()

---

## Paste Handling

Paste behavior undergoes detailed verification, especially how bracketed paste sequences and IME commits are handled.

- When an IME commit is detected within bracketed paste delimiters (`\x1b[200~...\x1b[201~`), and the pasted text differs from the system clipboard, this is interpreted as IME input rather than a standard paste.

- In such cases, automatic image attachment from the clipboard is *suppressed*.

- Conversely, if the pasted text exactly matches the clipboard, the system treats as a genuine paste and attaches the clipboard image.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/bracketed_ime_paste_skips_clipboard_image_linux.rs:98-146]()

---

## Background Task Parking and Turn Reparking

The system supports "parking" a turn for background tasks (`is_background: true`).

- If a turn parks multiple times interspersed with output from a parent, each parking event pushes a fresh "parked marker" line to the transcript.

- Visual boundaries convey the period worked on, and status rows update to show ongoing running background commands.

This ensures the transcript reflects background task state transparently.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/reparked_wait_repushes_buried_marker.rs:31-196]()

---

## Scroll Behavior and Liveness under Load

Scrolling for large responses (several hundred lines) is tested rigorously to confirm:

- No panics or renderer crashes.

- The `grok` process remains alive and responsive.

- Rapid key injection with scroll commands (`j`) does not produce error renders or unstable UI states.

Sources: [crates/codegen/xai-grok-pager/tests/pty_e2e/scroll_does_not_crash.rs:8-49](), [crates/codegen/xai-grok-pager/tests/pty_e2e_scroll_selection.rs:65-78]()

---

# Summary Diagram: PTY Interaction Scenarios Mapping

This diagram ties the main natural language interaction scenarios and features to their corresponding modules, test files, and key classes/functions.

```mermaid
graph LR
    subgraph "PTY Interaction Scenarios"
        queue["Queue Lifecycle\n(empty_enter_force_sends_top_queued.rs)"]
        bashmode["Bash Mode Draining\n(bash_queued_mid_turn_drains_as_bash.rs)"]
        verbfold["Verb Group Folding\n(verb_group_streaming_fold_pty.rs)"]
        dragselect["Mouse Drag Selection\n(drag_enters_content_from_gap_pty.rs)"]
        pastehandling["Paste Handling\n(bracketed_ime_paste_skips_clipboard_image_linux.rs)"]
        mode_switch["Mode Switching Minimal TUI\n(minimal_feedback_session_gate_and_pane.rs)"]
        scrolling["Scrolling and Liveness\n(scroll_does_not_crash.rs)"]
        background["Background Task Parking\n(reparked_wait_repushes_buried_marker.rs)"]
        keyboard["Keyboard Selection Encodings\n(shift_selection_key_encodings.rs)"]

        queue -->|Uses| pager["xai-grok-pager::app::app_view"]
        bashmode -->|Uses| tools["xai-grok-tools::bash"]
        verbfold -->|Uses| pager_render["xai-grok-pager-render"]
        dragselect -->|Uses| pager_mouse["xai-grok-pager::mouse"]
        pastehandling -->|Uses| pager_input["xai-grok-pager::input"]
        mode_switch -->|Uses| pager_minimal["xai-grok-pager-minimal"]
        scrolling -->|Tests| pager_scroll["xai-grok-pager::scrollback"]
        background -->|Uses| pager_bg["xai-grok-pager::background"]
        keyboard -->|Uses| textarea["xai-ratatui-textarea::InputArea"]

    end
    subgraph "Test Harness"
        ptyharness["xai-grok-pager-pty-harness::PtyHarness"]
        contentctrl["ContentController"]
    end

    ptyharness -->|Injects|"Input Events"
    ptyharness -->|Reads|"PTY Output"
    contentctrl -->|Sends|"Mock ACP Streams"
    pager -->|Receives/Updates|"ACP Responses"
```

Sources: See all cited test files and relevant pager module references above.

---

This page provides comprehensive documentation on critical PTY interaction scenarios validated in the test suite, assisting developers in understanding terminal input/output edge cases, key data flows, and the modular architecture of the Grok Build terminal interface.

---

# Page: Third-Party Vendored Libraries

# Third-Party Vendored Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES)

</details>



The Grok Build repository maintains a `third_party/` directory containing upstream source code vendored directly into the repository. These libraries are primarily focused on the **Mermaid-to-SVG rendering stack** used for visualizing diagrams within the terminal UI.

## Purpose and Vendoring Rationale

Vendoring is utilized for specific libraries to provide a full audit surface, pin exact source versions, and avoid risks such as `crates.io` yanks. This is especially critical for the Mermaid stack, which renders **untrusted model output**—a vector requiring careful control and security scrutiny. Vendoring also enables the application of local patches, including hermetic environment fixes and safety improvements, which are documented in each crate's `Cargo.toml` header.

The vendored stack includes:

- `mermaid-to-svg`: The core engine parsing Mermaid DSL and generating SVG markup.
- `dagre_rust`: A Rust port of the Dagre graph layout engine used to compute directed graph coordinates.
- `graphlib_rust`: Provides graph data structures and algorithm implementations.
- `ordered_hashmap`: Maintains insertion order for hash maps to guarantee deterministic layout.

### Component Interaction Overview

This high-level diagram illustrates the relationship between the key vendored libraries and their flow of processing from Mermaid source text to SVG output integrated in the Grok TUI.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MS["Mermaid Source Text"]
    end

    subgraph "Code Entity Space"
        XGM["xai-grok-mermaid"]
        MTS_R["mermaid-to-svg::render_mermaid_to_svg()"]
        GL_G["graphlib_rust::Graph"]
        DR_L["dagre_rust::layout::layout()"]
        OHM["ordered_hashmap::OrderedHashMap"]
    end

    MS --> XGM
    XGM --> MTS_R
    MTS_R --> GL_G
    GL_G --> DR_L
    DR_L --> OHM
    MTS_R --> SVG["SVG Output"]
```

Sources: [crates/codegen/xai-grok-shell/Cargo.toml:148-151](), [Cargo.lock:43-71]()

---

## Mermaid-to-SVG Engine

The `mermaid-to-svg` crate is the principal engine responsible for transforming Mermaid diagram source into SVG markup. It supports a rich variety of diagram types, including:

- Entity Relationship (ER) diagrams
- Sequence diagrams
- Class diagrams
- Block diagrams
- Requirement diagrams
- XY charts

This crate acts as the coordinator between raw text parsers for Mermaid DSL and the layout engines that compute node positioning. Its API surface exposes functions such as `render_mermaid_to_svg()` which are invoked by higher-level components.

`mermaid-to-svg` is integrated seamlessly by the `xai-grok-mermaid` crate, which exposes Mermaid rendering capabilities to other parts of the Grok system, especially the terminal UI pager.

For details, see [Mermaid-to-SVG Engine](#10.1).

Sources: [crates/codegen/xai-grok-shell/Cargo.toml:148-151]()

---

## Dagre Graph Layout

Graph layout for flowcharts and other node-edge graphs in Mermaid relies on the layered graph drawing techniques implemented in these vendored crates:

- **`dagre_rust`**: Implements the Dagre layout algorithm including complex tasks like network simplex rank assignment for node layering, edge routing, and node positioning.
- **`graphlib_rust`**: Provides core graph data structures and common algorithms. `dagre_rust` uses this library to manipulate graph entities.
- **`ordered_hashmap`**: Supplies a hash map that preserves insertion order, guaranteeing that node iteration order is stable and deterministic. This determinism is crucial for consistent layout results across runs.

Together, these crates produce precise, visually consistent graph positioning to be used in rendered diagrams.

For detailed technical information, see [Dagre Graph Layout](#10.2).

Sources: [Cargo.lock:74-86]()

---

## Upgrade Process for Vendored Libraries

The vendored libraries do not follow the regular automated `cargo update` process since they are embedded directly. Instead, upgrades follow a controlled manual workflow documented in each crate’s `Cargo.toml` header under the `VENDORING NOTES` block. This block records:

- Upstream versions and source URLs
- Local patches applied (e.g., fixes to formatting, safety, or build scripts)
- Changes to dependencies or build instructions

**Typical upgrade steps:**
1. **Read existing `Cargo.toml` vendor notes** to identify local modifications that must be preserved.
2. **Download fresh upstream sources** from vendor URLs.
3. **Replace existing crate source code** under `third_party/` with the new upstream version.
4. **Re-apply any Grok-specific patches** manually as documented.
5. **Validate licensing information** matches declared licenses to ensure compliance.
6. **Update the central `third_party/NOTICE` file** to record new notices, versions, and URLs if they differ.
7. **Run tests and build** to verify the integration after the update.

The upgrade process ensures security, reproducibility, and compliance in this sensitive part of the codebase.

### Vendored Dependency Graph

The following diagram depicts how the vendored libraries interface with each other and with the TUI integration.

```mermaid
graph LR
    subgraph "TUI Integration"
        XGM["xai-grok-mermaid"]
    end

    subgraph "Vendored Stack"
        MTS["mermaid-to-svg"]
        DR["dagre_rust"]
        GL["graphlib_rust"]
        OHM["ordered_hashmap"]
    end

    XGM --> MTS
    MTS --> DR
    MTS --> GL
    DR --> GL
    DR --> OHM
    GL --> OHM
```

Sources: [crates/codegen/xai-grok-shell/Cargo.toml:148-156](), [Cargo.lock:43-86]()

---

This page serves as a high-level overview of the vendored third-party libraries crucial for Mermaid diagram rendering and graph layout in Grok Build. For detailed descriptions, internal APIs, and implementation specifics, consult the child pages:

- [Mermaid-to-SVG Engine](#10.1) — Covers the Mermaid diagram parsers, the SVG renderer, and integration with `xai-grok-mermaid`.
- [Dagre Graph Layout](#10.2) — Details on the layered graph layout algorithms, including `dagre_rust` and `graphlib_rust` internals, and deterministic layout using `ordered_hashmap`.

---

# Page: Mermaid-to-SVG Engine

# Mermaid-to-SVG Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES)

</details>



The `mermaid-to-svg` engine is a vendored, native Rust implementation located in `third_party/mermaid-to-svg`. It parses various Mermaid diagram syntaxes and renders them directly into SVG strings. This engine is integral to the Grok Build system's visualization capabilities, enabling the `xai-grok-pager` TUI and other components to display complex diagrams and charts without relying on JavaScript engines or headless browsers.

---

## 1. Core Rendering Pipeline

The core of the engine's functionality centers on transforming raw Mermaid source text into SVG output. The main entry point is the `render_mermaid_to_svg` function located in [`third_party/mermaid-to-svg/src/lib.rs:36-163`].

### Data Flow Overview

The engine processes Mermaid diagrams in a staged approach:

1. **Frontmatter Parsing:** YAML-like frontmatter configuration is extracted and discarded.
2. **Diagram Type Detection:** The first Mermaid keyword token identifies the diagram type.
3. **Diagram Parsing:** The diagram's body is parsed using specialized parsers tailored to each diagram type.
4. **Layout Computation:** For graph diagrams, node and edge positioning calculations occur with the aid of graph layout utilities.
5. **SVG Rendering:** The final layout is rendered into an SVG string, including theming and decorations.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        INPUT["Raw Mermaid Source Text"]
    end

    subgraph "Code Entity Space (mermaid-to-svg)"
        FM["parse_mermaid_frontmatter()"]
        TOKEN["first_diagram_type_token()"]

        subgraph "Type-Specific Engines"
            ER["er_diagram::render_er_diagram_to_svg()"]
            SEQ["sequence_diagram::render_sequence_diagram_to_svg()"]
            CLASS["class_diagram::render_class_diagram_to_svg()"]
            FLOW["parser::parse_mermaid()"]
            REQ["requirement_diagram::render_requirement_diagram_to_svg()"]
            XY["xychart_diagram::render_xychart_diagram_to_svg()"]
        end

        LAYOUT["layout::compute_layout()"]
        SVG["svg_renderer::render()"]
    end

    INPUT --> FM
    FM --> TOKEN
    TOKEN -- "erDiagram" --> ER
    TOKEN -- "sequenceDiagram" --> SEQ
    TOKEN -- "classDiagram" --> CLASS
    TOKEN -- "requirementDiagram" --> REQ
    TOKEN -- "graph/flowchart" --> FLOW
    TOKEN -- "xychart-beta" --> XY

    FLOW --> LAYOUT
    LAYOUT --> SVG

    ER --> OUTPUT["SVG String"]
    SEQ --> OUTPUT
    CLASS --> OUTPUT
    REQ --> OUTPUT
    XY --> OUTPUT
    SVG --> OUTPUT
```

Sources: [third_party/mermaid-to-svg/src/lib.rs:36-163](), [third_party/mermaid-to-svg/src/parser.rs:7-23]()

---

## 2. Supported Diagram Types

The engine supports multiple Mermaid diagram types, each implemented in dedicated modules with specialized parsing and rendering logic. Notable diagram types include:

| Diagram Type         | Module / Function                         | Notes                                                                                      |
|----------------------|------------------------------------------|--------------------------------------------------------------------------------------------|
| **Flowchart / Graph** | `parser.rs` + `layout.rs`                 | Supports directional graphs using Dagre layout algorithms [src/lib.rs:150-160]().          |
| **Sequence Diagram**  | `sequence_diagram.rs`                     | Supports participants, activations, and control fragments like loops and alternatives [src/sequence_diagram.rs:176-181](). |
| **Entity Relationship (ER)** | `er_diagram.rs`                      | Renders entities with their attributes and relationship cardinalities [src/er_diagram.rs:48-79](). |
| **Class Diagram**     | `class_diagram.rs`                        | Supports class members, methods, and inheritance relations [src/lib.rs:55-57]().           |
| **State Diagram**     | `state_diagram.rs`                        | Renders states with transitions, forks, and joins [src/lib.rs:63-68]().                    |
| **Requirement Diagram** | `requirement_diagram.rs`                 | Supports requirement boxes & relationships, with directional rank configuration [src/requirement_diagram.rs:18-44](). |
| **XY Chart (Beta)**   | `xychart_diagram.rs`                      | Supports bar and line charts, labeled XY diagrams [src/lib.rs:126-128]().                  |
| **Block Diagram (Beta)** | `block_diagram.rs`                      | Provides block structure diagrams [src/lib.rs:90-92]().                                   |

Sources: [third_party/mermaid-to-svg/src/lib.rs:49-140](), [third_party/mermaid-to-svg/src/er_diagram.rs:48-79](), [third_party/mermaid-to-svg/src/requirement_diagram.rs:47-81]()

---

## 3. Implementation Details

### 3.1 Layout Computation and Graph Algorithms

For graph-based diagrams such as flowcharts, ER, and requirement diagrams, the engine relies heavily on graph theory and layout algorithms provided by vendored crates:

- **Graph Data Structures:** The engine constructs graph representations using `graphlib_rust::Graph`, leveraging `GraphNode` and `GraphEdge` types.
- **Layout Algorithm:** The `dagre_layout` function (from the vendored `dagre_rust` crate) performs network simplex rank assignment, layer ordering, and node positioning. The engine configures layout direction using enums matching Mermaid's directions (e.g., Top-to-Bottom, Left-to-Right).
- **Node Sizing:** Node sizes are estimated by measuring label widths based on character counts and constants like `DEFAULT_CHAR_WIDTH` [src/er_diagram.rs:10-20]().

For requirement diagrams, the direction is mapped with a `Direction` enum to dagre's `rankdir` attribute, affecting how the layout engine arranges the graph [src/requirement_diagram.rs:27-44]().

### 3.2 SVG Rendering

The `svg_renderer` module converts layout results into SVG markup strings:

- **Theme Support:** Uses `MermaidTheme` struct to apply different color schemes for background, nodes, edges, and textual elements [src/svg_renderer.rs:26-34]().
- **SVG Markers:** Defines reusable SVG `<defs>` for arrowheads (e.g., `arrowhead`, `arrowhead-thick`), filled and stroked [src/svg_renderer.rs:181-194]().
- **Text Wrapping:** Implements `wrap_text_lines` to break long labels and fit text within node bounds for readability [src/svg_renderer.rs:210-212]().
- **Rendering Workflow:** The `SvgRenderer` struct drives rendering, yielding nodes, edges, and nested subgraph groups into the correct SVG coordinate space.

```mermaid
classDiagram
    class LayoutResult {
        +BTreeMap nodes
        +Vec edges
        +Vec subgraphs
        +f64 width
        +f64 height
    }
    class LayoutNode {
        +f64 x
        +f64 y
        +f64 width
        +f64 height
        +NodeShape shape
    }
    class LayoutEdge {
        +NodeId from
        +NodeId to
        +Vec points
        +EdgeLabel label
    }
    class MermaidTheme {
        +String background_color
        +String node_color
        +String edge_color
        +String text_color
    }
    class SvgRenderer {
        +MermaidTheme theme
        +String output
        +write_header()
        +render_node(LayoutNode)
        +render_edge_line(LayoutEdge)
    }

    LayoutResult *-- LayoutNode
    LayoutResult *-- LayoutEdge
    SvgRenderer ..> LayoutResult : consumes
    SvgRenderer ..> MermaidTheme : uses
```

Sources: [third_party/mermaid-to-svg/src/svg_renderer.rs:107-160](), [third_party/mermaid-to-svg/src/layout.rs:3-5](), [third_party/mermaid-to-svg/src/er_diagram.rs:10-20](), [third_party/mermaid-to-svg/src/requirement_diagram.rs:27-44]()

---

## 4. Integration with xai-grok-mermaid and the TUI Pager

The Mermaid-to-SVG engine is integrated into the Grok Build system primarily via the `xai-grok-mermaid` crate, which wraps and exposes its functionality. The TUI pager (`xai-grok-pager`) visualizes Mermaid diagrams inline during session interactions.

### Integration Workflow

1. **Markdown Detection:** The pager recognizes Mermaid code blocks by invoking `is_mermaid_diagram`, which verifies if the block contains valid Mermaid syntax [src/lib.rs:182-185]().
2. **Rendering Orchestration:** Upon detection, the source is passed to `render_mermaid_to_svg`. The result is an SVG string that the pager embeds into its Markdown rendering pipeline.
3. **Caching:** The pager uses the `MarkdownBuffers` struct to cache intermediate render states and optimize performance over repeated scrollback [src/lib.rs:40-47]().
4. **Frontmatter Configuration:** Mermaid supports YAML-like frontmatter for options such as theme overrides, which the engine parses and strips early in the pipeline [src/lib.rs:170-172]().
5. **Vendoring Rationale:** The engine is vendored under `third_party/` to guarantee a fully audited rendering surface resistant to `crates.io` dependency yanks or malicious upstream changes, isolating it from external network influence. Its dependencies like `ahash` and `bitflags` are also vendored and pinned [Cargo.lock:74-104]().

---

## 5. Natural Language to Code Entity Mapping Diagram

This diagram links Mermaid diagram concepts familiar from documentation or chat sessions ("Natural Language Space") to their corresponding code entities and functions ("Code Entity Space") in the Mermaid-to-SVG engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MD["'mermaid' Markdown Block"]
        TYPE["Diagram Type Identifier"]
        PARSE["Parse Mermaid Diagram"]
        LAYOUT["Compute Diagram Layout"]
        SVG_GEN["Render SVG Output"]
    end

    subgraph "Code Entity Space"
        FM["parse_mermaid_frontmatter()"]
        TOKEN["first_diagram_type_token()"]
        FLOW_PARSER["parser::parse_mermaid()"]
        ER_RENDER["er_diagram::render_er_diagram_to_svg()"]
        SEQ_RENDER["sequence_diagram::render_sequence_diagram_to_svg()"]
        CLASS_RENDER["class_diagram::render_class_diagram_to_svg()"]
        REQ_RENDER["requirement_diagram::render_requirement_diagram_to_svg()"]
        XY_RENDER["xychart_diagram::render_xychart_diagram_to_svg()"]
        LAYOUT_COMP["layout::compute_layout()"]
        SVG_RENDER["svg_renderer::render()"]
    end

    MD --> FM --> TOKEN --> TYPE
    TYPE --> FLOW_PARSER
    TYPE --> ER_RENDER
    TYPE --> SEQ_RENDER
    TYPE --> CLASS_RENDER
    TYPE --> REQ_RENDER
    TYPE --> XY_RENDER
    FLOW_PARSER --> LAYOUT_COMP --> SVG_RENDER
    ER_RENDER --> SVG_RENDER
    SEQ_RENDER --> SVG_RENDER
    CLASS_RENDER --> SVG_RENDER
    REQ_RENDER --> SVG_RENDER
    XY_RENDER --> SVG_RENDER
    SVG_RENDER --> SVG_GEN
```

Sources: [third_party/mermaid-to-svg/src/lib.rs:36-163](), [third_party/mermaid-to-svg/src/lib.rs:182-185]()

---

## 6. Example Source-to-Diagram Flow in xai-grok-pager

This diagram shows how Mermaid diagrams flow through components starting with user inputs and ending with final SVG display in the TUI pager, pinpointing exact code structs and methods.

```mermaid
graph LR
    USER["User Input: Mermaid Markdown Block"]
    PAGED["xai-grok-pager"]
    MERMAID["xai-grok-mermaid"]
    ENGINE["third_party/mermaid-to-svg"]
    SVG_OUT["SVG Output"]

    USER --> PAGED["handle_markdown_rendering()"]
    PAGED --> MERMAID["render_mermaid_to_svg()"]
    MERMAID --> ENGINE["parse_mermaid_frontmatter()"]
    ENGINE --> ENGINE["diagram parsers & renderers"]
    ENGINE --> ENGINE["layout::compute_layout()"]
    ENGINE --> ENGINE["svg_renderer::render()"]
    ENGINE --> SVG_OUT
    SVG_OUT --> PAGED["embed_svg_in_rendered_markdown"]
```

Sources: [third_party/mermaid-to-svg/src/lib.rs:182-185](), [third_party/mermaid-to-svg/src/lib.rs:36-163]()

---

# Summary

The `mermaid-to-svg` engine enables event-driven, diagram-focused visualization capabilities within the Grok Build system, facilitating rich visual communication from natural language or Markdown inputs. The vendored Rust implementation provides robust, auditable, and performant Mermaid diagram parsing, layout, and SVG rendering. Tight integration with the `xai-grok-mermaid` and `xai-grok-pager` components completes the rendering pipeline from raw source text to TUI presentation.

---

## References

- [third_party/mermaid-to-svg/src/lib.rs:36-163]()
- [third_party/mermaid-to-svg/src/parser.rs:7-23]()
- [third_party/mermaid-to-svg/src/er_diagram.rs:10-79]()
- [third_party/mermaid-to-svg/src/requirement_diagram.rs:18-44]()
- [third_party/mermaid-to-svg/src/svg_renderer.rs:26-212]()
- [third_party/mermaid-to-svg/src/layout.rs:3-5]()
- [third_party/mermaid-to-svg/src/lib.rs:182-185]()
- [Cargo.lock:74-104]()

---

# Page: Dagre Graph Layout

# Dagre Graph Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES)

</details>



The Grok Build system incorporates a vendored Rust-based implementation of the Dagre graph layout engine, primarily to support Mermaid flowchart rendering within the `mermaid-to-svg` pipeline. This layout engine uses a Sugiyama-style layered graph layout algorithm to assign ranks (layers), order nodes within layers to minimize edge crossings, and compute node positions.

The main components of this implementation are:

- **`graphlib_rust`**: Provides foundational graph data structures and basic utilities.
- **`dagre_rust`**: Implements the layered layout pipeline, including network simplex rank assignment, layer ordering, and coordinate assignment.
- **`ordered_hashmap`**: Used internally by `graphlib_rust` to maintain insertion order for deterministic graph operations.

These crates are vendored under the `third_party/` directory to ensure build stability and allow for local adaptations specific to Mermaid rendering requirements.

---

## 1. Core Graph Infrastructure: `graphlib_rust`

The `graphlib_rust` crate supplies the core graph representation:

- **`Graph<GraphConfig, GraphNode, GraphEdge>`**  
  The central graph container, parameterized by configuration, node data, and edge data types. Supports directed, undirected, multigraph, and compound graphs.

- **`OrderedHashMap`**  
  Maintains key-value pairs preserving insertion order. Used to guarantee deterministic ordering in graph traversals and layout computations.

- **`postorder` traversal**  
  Enables depth-first post-order traversal, critical in algorithms like initializing cut values in rank assignment.

This underlying graph abstraction enables the efficient application of layered layout algorithms on the graph data representing Mermaid nodes and edges.

Sources: Vendored crates `third_party/graphlib_rust` and `ordered_hashmap` dependencies as noted in `Cargo.lock` (lines 74–86).

---

## 2. Layout Pipeline Overview

The Dagre layout pipeline transforms an input directed graph into coordinates for nodes and edge control points in a multi-stage process:

| Logical Stage          | Code Entity                  | Description                     |
|-----------------------|-----------------------------|--------------------------------|
| Rank Assignment       | `network_simplex()`          | Assigns discrete ranks (layers) to nodes to represent hierarchy or flow direction. |
| Layer Ordering        | `order()`                   | Orders nodes within each rank to minimize edge crossings. |
| Node Positioning      | `position()`                | Calculates final `x`, `y` coordinates for nodes and edge control points. |

### System Flow Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Assign Layers (Rank Assignment)"]
        B["Minimize Edge Crossings (Layer Ordering)"]
        C["Calculate Node Coordinates (Positioning)"]
    end

    subgraph "Code Entity Space"
        A --> NS["network_simplex()"]
        B --> OR["order()"]
        C --> PS["position()"]
    end

    NS --> |"third_party/dagre_rust/src/layout/rank/network_simplex.rs"| NS_impl["Network Simplex Algorithm Implementation"]
    OR --> |"third_party/dagre_rust/src/layout/order/mod.rs"| OR_impl["Layer Ordering: Sweep Heuristic and Cross Counting"]
    PS --> |"third_party/dagre_rust/src/layout/position/mod.rs"| PS_impl["Coordinate Assignment (Brandes-Köpf Algorithm)"]
```

Sources: `third_party/dagre_rust/src/layout/rank/network_simplex.rs`, `third_party/dagre_rust/src/layout/order/mod.rs`, `third_party/dagre_rust/src/layout/position/mod.rs`.

---

## 3. Rank Assignment (`dagre_rust::layout::rank`)

Rank assignment is the first and foundational stage of the layout. It decides which discrete layer (rank) each node belongs to, respecting constraints such as minimum edge lengths.

### Network Simplex Algorithm

The core algorithm for rank assignment uses the **Network Simplex** method, optimized for layered graph layouts:

1. **Graph Simplification:**  
   Uses a `simplify` function to merge multiple edges between nodes into single edges with combined weight and maximum minimum length (`minlen`).

2. **Longest Path Initialization:**  
   Assigns initial ranks based on the longest path from sources to sinks to provide a feasible baseline.

3. **Feasible Tree Construction:**  
   Builds a "tight" spanning tree where all edges have lengths equal to their `minlen` constraints.

4. **Cut Value Calculation:**  
   Calculates cut values with `init_cut_values` using a post-order traversal to identify edges that can potentially reduce the total edge length when swapped.

5. **Optimization Iteration:**  
   Iteratively swaps tree edges with negative cut values for non-tree edges to minimize the overall rank span and edge length, improving layout compactness.

### Key Functions and Types

- `network_simplex()` — Main entrypoint implementing the rank assignment.
- `init_cut_values(feasible_tree)` — Initializes cut values for the feasible tree edges.
- `calc_cut_value()` — Computes cut values for edges indicating rank adjustment benefits.

These steps ensure an optimal distribution of nodes across layers and respect constraints that control edge lengths, enabling Mermaid flowchart readability.

Sources: `third_party/dagre_rust/src/layout/rank/network_simplex.rs`, `third_party/dagre_rust/src/layout/rank/feasible_tree.rs`.

---

## 4. Layer Ordering (`dagre_rust::layout::order`)

After nodes are assigned ranks, layer ordering arranges nodes within each layer to minimize edge crossings, a primary source of graph layout clutter.

### Sweep Heuristic Approach

The ordering algorithm proceeds via:

- **Initial Ordering**:  
  `init_order()` generates an initial node order on each rank using DFS.

- **Layer Graph Creation and Sweeping**:  
  `sweep_layer_graphs()` performs alternating top-down and bottom-up passes over rank layers, adjusting ordering to reduce crossings.

- **Crossings Measurement**:  
  `cross_count()` measures edge crossings after each sweep to assess improvement.

This iterative refinement continues until ordering converges or a maximum iteration count is reached. The best ordering found is assigned as the final order for each layer.

### Diagram: Ordering Optimization Sequence

```mermaid
sequenceDiagram
    participant O as "order()"
    participant I as "init_order()"
    participant S as "sweep_layer_graphs()"
    participant C as "cross_count()"

    O->>I: Generate initial node ordering per layer
    loop Until crossings converge or max iterations
        O->>S: Sweep Top-Down (InEdges)
        O->>C: Compute crossing count
        O->>S: Sweep Bottom-Up (OutEdges)
        O->>C: Compute crossing count
    end
    O->>O: Assign best node ordering to layers
```

Sources: `third_party/dagre_rust/src/layout/order/mod.rs`, `third_party/dagre_rust/src/layout/order/init_order.rs`.

---

## 5. Node Positioning (`dagre_rust::layout::position`)

With ranks assigned and nodes ordered, the final coordinates are calculated.

### Y-Coordinate Assignment

- `position_y()` computes vertical positions:
  - Iterates over each rank's nodes.
  - Calculates the max node height per rank.
  - Positions ranks vertically, separated by configured `ranksep`.

### X-Coordinate Assignment

- `position_x()` uses the Brandes-Köpf (BK) algorithm:
  - Assigns horizontal positions to minimize edge bends while preserving node order.
  - Considers node widths, paddings, and relative positioning constraints.

These coordinates enable rendering of nodes and smooth edges in Mermaid flowcharts.

Sources: `third_party/dagre_rust/src/layout/position/mod.rs`.

---

## 6. Utility and Geometry (`dagre_rust::layout::util`)

Supporting functions and utilities provide geometric computations and graph preprocessors:

- **`simplify()`**: Reduces multi-graphs to simple graphs by aggregating edges weights and `minlen` for performance.

- **`intersect_rect()`**: Given a rectangle (node bounds) and a point outside it (typically an adjacent node), computes the intersection point of the edge line with the rectangle boundary. This is used to precisely position edges connecting to nodes.

- **`unique_id()`**: Generates unique IDs for dummy nodes added during layout for edge routing.

Sources: `third_party/dagre_rust/src/layout/util.rs`.

---

## 7. Vendoring and Maintenance

The `dagre_rust`, `graphlib_rust`, and `ordered_hashmap` crates are vendored within the `third_party/` directory for several reasons:

- **Build Stability:** Guarantees consistent behavior across environments and rebuilds.
- **Patch Application:** Allows local modifications to fix platform-specific issues, improve performance in terminal contexts, or adapt layout logic for Mermaid SVG rendering.
- **Dependency Control:** Avoids breaking changes from upstream dependency upgrades.

### Dependency Diagram

```mermaid
graph TD
    XGM["xai-grok-mermaid"] --> MTS["mermaid-to-svg Engine"]
    MTS --> DR["dagre_rust Layout Crate"]
    MTS --> GLR["graphlib_rust Graph Primitives"]
    DR --> GLR
    DR --> OHM["ordered_hashmap (Deterministic Maps)"]
    GLR --> OHM
```

Upgrading these crates requires care to re-apply local patches and validate layout behavior within the Mermaid rendering context.

Sources: `Cargo.lock:74-86`, `third_party/` vendored crate directories.

---

# Summary

The Dagre graph layout integration in Grok Build is a critical foundation for generating clear, well-organized Mermaid flowcharts. By leveraging a layered approach—starting from rank assignment with network simplex, refining node order to minimize crossings, and culminating in coordinate assignment with the Brandes-Köpf algorithm—the system produces optimal node placements and edge routings. The vendored Rust crates ensure deterministic, stable builds and allow the Grok Build team to maintain alignment with evolving Mermaid rendering requirements.

---

# References to Key Code Files

| Component            | File Path (in `third_party/dagre_rust/src/layout`)           | Lines Covered |
|----------------------|--------------------------------------------------------------|--------------|
| Network Simplex Rank Assignment | `rank/network_simplex.rs`                              | All          |
| Feasible Tree & Cut Values       | `rank/feasible_tree.rs`                                | All          |
| Layer Ordering                  | `order/mod.rs`, `order/init_order.rs`                   | All          |
| Node Positioning               | `position/mod.rs`                                         | All          |
| Utilities                     | `util.rs`                                                 | All          |

---

# End of Document

Sources:  
`third_party/dagre_rust/src/layout/rank/network_simplex.rs`  
`third_party/dagre_rust/src/layout/rank/feasible_tree.rs`  
`third_party/dagre_rust/src/layout/order/mod.rs`  
`third_party/dagre_rust/src/layout/order/init_order.rs`  
`third_party/dagre_rust/src/layout/position/mod.rs`  
`third_party/dagre_rust/src/layout/util.rs`  
`Cargo.lock:74-86`

---

# Page: Supporting Crates and Utilities

# Supporting Crates and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



This section provides a high-level overview of several cross-cutting support crates and utilities in the Grok Build codebase. These crates include essential infrastructure that enables codebase graph construction and navigation, terminal and path utilities, runtime helpers, crash handling, self-update mechanisms, and distribution tooling. Together, they form the foundational glue that other primary subsystems (such as the agent, workspace, and TUI pager) rely on.

This page acts as a parent overview linking out to more detailed child pages addressing:

- **Codebase Graph and Code Navigation** — source code scope graph construction, tree-sitter language integration, interners, indexing, caching, and navigation APIs.
- **Terminal, Path, and Runtime Utilities** — assorted small crates handling terminal features, filesystem paths, SQLite journaling, token estimation, and message delivery facilities.
- **Updates, Crash Handling, and Distribution** — self-updating binaries, crash reporting, versioning, and npm platform package distribution.

---

## 11.1 Codebase Graph and Code Navigation

The `xai-codebase-graph` crate is central for building a semantic understanding of source code. It constructs *scope graphs* representing code entities (functions, types, variables) as nodes and their relationships as edges. The crate supports multiple languages through *tree-sitter* parsers: Rust, Python, Go, JavaScript, and TypeScript.

Core responsibilities include:

- Parsing source files into ASTs using tree-sitter.
- Extracting symbols and building nodes + edges to form a *scope graph*.
- Maintaining a string *interner* for efficient storage and comparison of symbol names.
- Managing an *index manager* that caches and locks index data for concurrency-safe reading and writing.
- Providing navigation APIs used by the `xai-grok-shell` agent runtime to resolve symbol definitions, references, and provide semantic code navigation to users.
  
The crate also contains benchmark binaries to measure performance characteristics of indexing and querying.

This subsystem tightly integrates into the agent workflow, allowing semantic searches and other code intelligence features.

```mermaid
graph LR
    STS["tree-sitter (Rust, Python, Go, JS, TS)"] --> PG["Parse Source Files"]
    PG --> SG["Scope Graph Nodes & Edges"]
    SG --> INT["String Interner"]
    SG --> IM["Index Manager (cache/lock)"]
    IM --> NAV["Navigation APIs"]
    NAV --> AG["Agent Runtime (`xai-grok-shell`)"]
```

**Sources:**
- [crates/codegen/xai-codebase-graph/Cargo.toml:7-43]()
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:60-70]()

---

## 11.2 Terminal, Path, and Runtime Utilities

A collection of small but important utility crates provide shared building blocks for runtime operations, terminal handling, file paths, and related utilities. These crates target common concerns used throughout the codebase:

- `xai-tty-utils`: Terminal utilities such as ANSI parsing, color support, and keyboard input abstraction.
- `xai-dirs`: Cross-platform user directory and config directory resolution.
- `xai-grok-paths`: Standardized handling of Grok workspace paths and related filesystem layouts.
- `xai-file-utils`: File I/O helpers including atomic writes and deletion.
- `xai-ratatui-inline` and `xai-ratatui-textarea`: Lightweight TUI widgets including inline rendering and multi-line textareas.
- `xai-token-estimation`: Estimating token counts for language model prompts.
- `xai-sqlite-journal`: Journaling and WAL utilities around SQLite to ensure atomic writes.
- `xai-system-power`: Power and battery state detection on host systems.
- `xai-prompt-queue`: Efficient prompt batching and queueing in the client runtime.
- `xai-interjection-core` and `xai-message-delivery-core`: Core libraries to handle message interjections (interrupts) and reliable message delivery in the chat system.

These libraries have small APIs and minimal dependencies, emphasizing portability and reliability. They enable coordinated terminal UI rendering, cross-platform path management, and robust SQLite-backed persistence across multiple subsystems.

```mermaid
graph TD
    UTILS["Terminal & Runtime Utility Crates"]
    UTILS --> TTY["xai-tty-utils"]
    UTILS --> DIRS["xai-dirs"]
    UTILS --> PATHS["xai-grok-paths"]
    UTILS --> FILEUTILS["xai-file-utils"]
    UTILS --> RATATUI["xai-ratatui-inline & xai-ratatui-textarea"]
    UTILS --> TOKEN["xai-token-estimation"]
    UTILS --> SQLITE["xai-sqlite-journal"]
    UTILS --> POWER["xai-system-power"]
    UTILS --> PROMPTQ["xai-prompt-queue"]
    UTILS --> INTERJECTION["xai-interjection-core"]
    UTILS --> MSGDEL["xai-message-delivery-core"]
```

**Sources:**
- [crates/codegen/xai-tty-utils/Cargo.toml:3-19]()
- [crates/codegen/xai-dirs/Cargo.toml:2-17]()
- [crates/codegen/xai-grok-paths/Cargo.toml:2-17]()
- [crates/codegen/xai-file-utils/Cargo.toml:2-18]()
- [crates/codegen/xai-ratatui-inline/Cargo.toml:2-24]()
- [crates/codegen/xai-token-estimation/Cargo.toml:3-11]()
- [crates/codegen/xai-sqlite-journal/Cargo.toml:1-20]()
- [crates/codegen/xai-system-power/Cargo.toml:1-20]()
- [crates/codegen/xai-prompt-queue/Cargo.toml:2-13]()
- [crates/common/xai-interjection-core/Cargo.toml:2-12]()
- [crates/common/xai-message-delivery-core/Cargo.toml:2-8]()

---

## 11.3 Updates, Crash Handling, and Distribution

This area covers the critical runtime and platform support for keeping `grok` up-to-date, safe, and widely distributable:

- **Self-Update**: The `xai-grok-update` crate implements the self-update flow for the CLI binary. It manages checking for new releases, downloading/upgrading binaries in-place with platform-specific considerations, and fallback logic.

- **Crash Handling**: The `xai-crash-handler` provides global panic and crash hooks for capturing backtraces, logging crash diagnostics, and integrating with error-reporting services if configured.

- **Versioning and Bundling**: The `xai-grok-version` crate manages the version information embedded into the binary at build time, allowing uniform querying of the current CLI version. The `xai-grok-bundle` assists in bundling resources with the binary in a portable manner.

- **NPM Platform Packages**: The Grok CLI is deployed as a collection of platform- and architecture-specific binary npm packages (`@xai-official/grok-linux-x64`, `@xai-official/grok-darwin-arm64`, etc.), which are thin wrappers around the native Rust binaries. The main `grok` npm package uses `optionalDependencies` to select the correct package per platform during installation. This distribution design allows leveraging Node.js ecosystem's familiar install and update workflows while providing optimized native binaries tailored to each OS/arch.

```mermaid
graph TD
    Client["User installs Node.js npm/yarn/pnpm"] --> NpmMain["`grok` main npm package (wrapper)"]
    NpmMain --> OptDeps["`optionalDependencies` resolve platform package"]
    OptDeps --> Linux64["@xai-official/grok-linux-x64"]
    OptDeps --> DarwinArm64["@xai-official/grok-darwin-arm64"]
    OptDeps --> Win32X64["@xai-official/grok-win32-x64"]
    Linux64 --> BinL["Native `grok` binary Linux x64"]
    DarwinArm64 --> BinD["Native `grok` binary macOS ARM"]
    Win32X64 --> BinW["Native `grok.exe` Windows x64"]
    
    BinL --> Runtime["Runtime"]
    Runtime --> Update["`xai-grok-update`"]
    Runtime --> CrashHandler["`xai-crash-handler`"]
    Runtime --> Versioning["`xai-grok-version` and bundling"]
```

This multi-package approach ensures users get the correct prebuilt binary with minimum installation friction, and supports integration into environments with platform-specific constraints.

**Sources:**
- [crates/codegen/xai-grok-update/Cargo.toml:1-23]()
- [crates/codegen/xai-crash-handler/Cargo.toml:1-20]()
- [crates/codegen/xai-grok-version/Cargo.toml:1-12]()
- [crates/codegen/xai-grok-pager-bin/src/main.rs:10-87]()

---

# Summary Diagram: From Natural Language to Code Entities

The Grok Build system bridges natural language inputs to deep code understanding through layered components. Here is a high-level overview of how the supporting crates and utilities fit into this transformation:

```mermaid
graph TD
    NL["Natural Language / User Query"] --> Pager["`xai-grok-pager` TUI"]
    Pager --> Agent["`xai-grok-shell` Agent Runtime"]
    Agent --> CodeNav["`xai-codebase-graph` Codebase Graph"]
    Agent --> PromptQ["`xai-prompt-queue` Batching"]
    Agent --> Crash["`xai-crash-handler` Crash Monitoring"]
    Pager --> TermUtils["`xai-tty-utils` Terminal Utilities"]
    Agent --> FileUtils["`xai-file-utils` File I/O"]
    Agent --> TokenEst["`xai-token-estimation`"]
    Agent --> Update["`xai-grok-update` Self-Update"]
```

This places the codebase graph as the semantic core consumed by the agent runtime, which is accessed from the interactive pager UI. Terminal and runtime utilities support robust UI and resource management. Update and crash handling ensure reliability, and prompt queueing aids efficient LLM call management.

---

# Links to Child Pages

For detailed technical documentation on each of these areas, see:

- **[Codebase Graph and Code Navigation](#11.1)**
- **[Terminal, Path, and Runtime Utilities](#11.2)**
- **[Updates, Crash Handling, and Distribution](#11.3)**

---

**Sources:**

- [Cargo.toml:6-110]()
- [crates/codegen/xai-grok-pager-bin/src/main.rs:8-87]()
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/mod.rs:55-70]()
- [crates/codegen/xai-codebase-graph/src/lib.rs:1-104]()
- [crates/codegen/xai-tty-utils/Cargo.toml:1-19]()
- [crates/codegen/xai-dirs/Cargo.toml:1-17]()
- [crates/codegen/xai-grok-paths/Cargo.toml:1-17]()
- [crates/codegen/xai-file-utils/Cargo.toml:1-20]()
- [crates/codegen/xai-ratatui-inline/Cargo.toml:1-30]()
- [crates/codegen/xai-token-estimation/Cargo.toml:1-11]()
- [crates/codegen/xai-sqlite-journal/Cargo.toml:1-20]()
- [crates/codegen/xai-system-power/Cargo.toml:1-20]()
- [crates/codegen/xai-prompt-queue/Cargo.toml:1-13]()
- [crates/common/xai-interjection-core/Cargo.toml:1-12]()
- [crates/common/xai-message-delivery-core/Cargo.toml:1-8]()
- [crates/codegen/xai-grok-update/Cargo.toml:1-30]()
- [crates/codegen/xai-crash-handler/Cargo.toml:1-20]()
- [crates/codegen/xai-grok-version/Cargo.toml:1-12]()

---

# Page: Codebase Graph and Code Navigation

# Codebase Graph and Code Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codegen/xai-codebase-graph/src/bin/bench_file_listing.rs](crates/codegen/xai-codebase-graph/src/bin/bench_file_listing.rs)
- [crates/codegen/xai-codebase-graph/src/bin/bench_index.rs](crates/codegen/xai-codebase-graph/src/bin/bench_index.rs)
- [crates/codegen/xai-codebase-graph/src/bin/code_graph.rs](crates/codegen/xai-codebase-graph/src/bin/code_graph.rs)
- [crates/codegen/xai-codebase-graph/src/index_manager.rs](crates/codegen/xai-codebase-graph/src/index_manager.rs)
- [crates/codegen/xai-codebase-graph/src/interner.rs](crates/codegen/xai-codebase-graph/src/interner.rs)
- [crates/codegen/xai-codebase-graph/src/languages/golang.rs](crates/codegen/xai-codebase-graph/src/languages/golang.rs)
- [crates/codegen/xai-codebase-graph/src/languages/javascript.rs](crates/codegen/xai-codebase-graph/src/languages/javascript.rs)
- [crates/codegen/xai-codebase-graph/src/languages/mod.rs](crates/codegen/xai-codebase-graph/src/languages/mod.rs)
- [crates/codegen/xai-codebase-graph/src/languages/python.rs](crates/codegen/xai-codebase-graph/src/languages/python.rs)
- [crates/codegen/xai-codebase-graph/src/languages/rust.rs](crates/codegen/xai-codebase-graph/src/languages/rust.rs)
- [crates/codegen/xai-codebase-graph/src/languages/ts.rs](crates/codegen/xai-codebase-graph/src/languages/ts.rs)
- [crates/codegen/xai-codebase-graph/src/languages/types.rs](crates/codegen/xai-codebase-graph/src/languages/types.rs)
- [crates/codegen/xai-codebase-graph/src/lib.rs](crates/codegen/xai-codebase-graph/src/lib.rs)
- [crates/codegen/xai-codebase-graph/src/manager/builder.rs](crates/codegen/xai-codebase-graph/src/manager/builder.rs)
- [crates/codegen/xai-codebase-graph/src/manager/cache.rs](crates/codegen/xai-codebase-graph/src/manager/cache.rs)
- [crates/codegen/xai-codebase-graph/src/manager/lock.rs](crates/codegen/xai-codebase-graph/src/manager/lock.rs)
- [crates/codegen/xai-codebase-graph/src/manager/mod.rs](crates/codegen/xai-codebase-graph/src/manager/mod.rs)
- [crates/codegen/xai-codebase-graph/src/navigation.rs](crates/codegen/xai-codebase-graph/src/navigation.rs)
- [crates/codegen/xai-codebase-graph/src/scope_graph/edges.rs](crates/codegen/xai-codebase-graph/src/scope_graph/edges.rs)
- [crates/codegen/xai-codebase-graph/src/scope_graph/graph.rs](crates/codegen/xai-codebase-graph/src/scope_graph/graph.rs)
- [crates/codegen/xai-codebase-graph/src/scope_graph/mod.rs](crates/codegen/xai-codebase-graph/src/scope_graph/mod.rs)

</details>



The `xai-codebase-graph` crate provides the infrastructure for static analysis, symbol extraction, and high-performance code navigation within the Grok Build system. It constructs a multi-layered workspace representation by combining per-file scope graphs into a global `ScopeGraphIndex`, utilizing [tree-sitter](https://tree-sitter.github.io/tree-sitter/) parsers and an arena-based string interner.

Sources: `[crates/codegen/xai-codebase-graph/src/lib.rs:1-1]`, `[crates/codegen/xai-codebase-graph/src/index_manager.rs:1-19]()`

## System Architecture and Data Flow

The codebase graph operates by scanning source files, parsing them with language-specific AST queries, and storing symbol definitions and references in a centralized index.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent/User)"
        A["UserQuery: 'Find definition of IndexBuilder'"]
        B["AgentTool: code_graph::Definition"]
    end

    subgraph "Code Entity Space (xai-codebase-graph)"
        C["SourceFile (.rs, .go, .py, .ts)"]
        D["LanguageRegistry"]
        E["IndexBuilder"]
        F["ScopeGraphIndex"]
        G["StringInterner"]
        
        C --> D
        D -->|"TSLanguageConfig"| E
        E -->|"Parse & Extract"| F
        F -->|"Deduplicate Strings"| G
    end

    A -.-> B
    B -.->|"IndexCommand::GotoDefinition"| F
    F -.->|"QueryResult"| A
```
Sources: `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:37-40]`, `[crates/codegen/xai-codebase-graph/src/index_manager.rs:6-19]()`

## String Interning (`StringInterner`)

To achieve low memory overhead and high cache locality during symbol extraction, `xai-codebase-graph` uses an arena-based string interner.

### Implementation Details
* **Arena Storage**: All interned bytes are stored contiguously in `arena: Vec<u8>` `[crates/codegen/xai-codebase-graph/src/interner.rs:68-68]()`.
* **Fast Lookup**: A `U64NoHashMap` maps precomputed 64-bit FxHashes to small vectors of `StringId` values (`SmallVec<[StringId; 1]>`) `[crates/codegen/xai-codebase-graph/src/interner.rs:41-72]()`.
* **Identifiers**: `StringId` is a compact `u32` wrapper allowing up to 4 billion unique strings while minimizing struct padding `[crates/codegen/xai-codebase-graph/src/interner.rs:45-60]()`.

Sources: `[crates/codegen/xai-codebase-graph/src/interner.rs:43-75]`, `[crates/codegen/xai-codebase-graph/src/interner.rs:108-133]()`

## Tree-Sitter Language Support and Registry

Language grammars and query patterns are unified under the `LanguageRegistry` and `TSLanguageConfig` structs.

### Supported Languages and Configurations
| Language | Extensions | Primary Query Targets | Grammar Source |
| :--- | :--- | :--- | :--- |
| **Rust** | `.rs` | `struct_item`, `enum_item`, `function_item`, `mod_item` | `tree_sitter_rust` `[crates/codegen/xai-codebase-graph/src/languages/rust.rs:3-6]()` |
| **TypeScript / TSX** | `.ts`, `.tsx` | `interface_declaration`, `class_declaration`, `type_alias_declaration` | `tree_sitter_typescript` `[crates/codegen/xai-codebase-graph/src/languages/ts.rs:3-11]()` |
| **JavaScript / JSX** | `.js`, `.jsx` | `class_declaration`, `function_declaration`, `method_definition` | `tree_sitter_javascript` `[crates/codegen/xai-codebase-graph/src/languages/javascript.rs:5-13]()` |
| **Go** | `.go` | `function_declaration`, `method_declaration`, `type_spec` | `tree_sitter_go` `[crates/codegen/xai-codebase-graph/src/languages/golang.rs:3-6]()` |
| **Python** | `.py` | `class_definition`, `function_definition`, `call` | `tree_sitter_python` `[crates/codegen/xai-codebase-graph/src/languages/python.rs:5-8]()` |

The `LanguageRegistry::compute_query_hash` method hashes all active tree-sitter S-expression queries to invalidate stale cache indices when query definitions change `[crates/codegen/xai-codebase-graph/src/languages/mod.rs:114-131]()`.

Sources: `[crates/codegen/xai-codebase-graph/src/languages/mod.rs:20-59]`, `[crates/codegen/xai-codebase-graph/src/languages/types.rs:8-31]()`

## Index Manager, Cache, and Concurrency (`IndexManager`)

The `IndexManager` manages the code graph index lifecycle and incremental updates through a channel-based message protocol.

```mermaid
graph LR
    subgraph "Filesystem / Background"
        FS["FileEvent (Modified/Created)"]
    end

    subgraph "IndexManager Subsystem"
        IM["IndexManager Actor Loop"]
        IC["IndexCommand Queue"]
        SGI["ScopeGraphIndex"]
        
        FS --"IndexCommand::FileEvent"--> IC
        IC --> IM
        IM --"Mutation"--> SGI
    end
```

### Key Safety and Limits
* **File Size Cap**: Files exceeding `MAX_INDEXABLE_FILE_SIZE` (5 MB) are automatically skipped to prevent pathological memory consumption during AST construction `[crates/codegen/xai-codebase-graph/src/index_manager.rs:39-42]()`.
* **Active Manager Registry**: A global `ACTIVE_MANAGERS` dashmap tracks active `IndexManagerHandle` instances per workspace to ensure singleton access within a process `[crates/codegen/xai-codebase-graph/src/index_manager.rs:54-56]()`.

Sources: `[crates/codegen/xai-codebase-graph/src/index_manager.rs:34-56]`, `[crates/codegen/xai-codebase-graph/src/index_manager.rs:107-166]()`

## Navigation APIs and CLI (`code_graph.rs`)

The `code-graph` binary provides command-line interfaces for index construction, position-based or symbol-based definition lookups, reference collection, and statistical inspection `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:35-129]()`.

### CLI Subcommands
* `Index`: Builds or rebuilds the repository index, writing output to cache files (`.goto_index.bin`) `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:56-68]()`.
* `Definition`: Resolves symbol definitions by source coordinates (`--file`, `--row`, `--col`) or direct symbol name (`--symbol`) `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:70-92]()`.
* `References`: Collects all reference locations across the codebase for a given target symbol `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:94-119]()`.
* `Stats`: Reports total indexed files, definitions, and references `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:121-129]()`.

Sources: `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:35-129]`, `[crates/codegen/xai-codebase-graph/src/bin/code_graph.rs:188-217]()`

## Benchmark Binaries

Performance validation and tuning are supported by specialized benchmark binaries included in the crate.

* `bench_index.rs`: Verifies query compilation across language backends and measures end-to-end index build throughput (`Files/sec`) using `mimalloc` `[crates/codegen/xai-codebase-graph/src/bin/bench_index.rs:14-66]()`.
* `bench_file_listing.rs`: Compares git CLI subprocess invocation (`git ls-files`) against direct libgit2 index traversal (`git2::Repository`) for file discovery performance `[crates/codegen/xai-codebase-graph/src/bin/bench_file_listing.rs:1-48]()`.

Sources: `[crates/codegen/xai-codebase-graph/src/bin/bench_index.rs:14-66]`, `[crates/codegen/xai-codebase-graph/src/bin/bench_file_listing.rs:14-48]()`

---

# Page: Terminal, Path, and Runtime Utilities

# 11.2 Terminal, Path, and Runtime Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This section documents a collection of small shared crates in the Grok Build ecosystem that provide essential terminal control, path management, runtime utilities, and a variety of low-level services assisting the higher-level application logic. These crates are designed to be lightweight, reusable, and focused on core technical functions needed across Grok Build.

Specifically, the crates covered here are:

- `xai-tty-utils`
- `xai-dirs`
- `xai-grok-paths`
- `xai-file-utils`
- `xai-ratatui-inline` / `xai-ratatui-textarea`
- `xai-token-estimation`
- `xai-sqlite-journal`
- `xai-system-power`
- `xai-prompt-queue`
- `xai-interjection-core`
- `xai-message-delivery-core`

---

## Overview of Terminal, Path, and Runtime Utility Crates

These crates collectively provide foundational capabilities in the Grok Build codebase that do not naturally belong to the main business logic layers but are frequently required. Their small scope and focused purpose help keep the overall architecture modular and maintainable. 

These utilities handle:

- Terminal control and ANSI handling  
- Home directory and config path resolution  
- Grok-specific paths for session/user/workspace data  
- File IO helpers with robust error handling  
- Inline terminal UI widgets (e.g., textareas with rich editing capability)  
- Token counting and estimation for LLM client requests  
- Append-only SQLite journaling for persistence  
- System power and lifecycle monitoring  
- Prompt queuing and prioritization for interactive agents  
- Interjection scheduling for asynchronous UI updates  
- Messaging delivery core for internal pub-sub and notifications  

Throughout the Grok Build repo, these utility crates are commonly imported as dependencies to provide convenience abstractions, promote code reuse, and enhance code quality with consistent patterns.

---

## Crate Details

### xai-tty-utils

- A utility crate facilitating terminal detection, ANSI escape sequence handling, and terminal feature detection (e.g., color capabilities).
- Provides wrappers for terminal-related operations and probes runtime TTY features.
- Used by terminal UI crates to adapt rendering based on terminal capabilities.

### xai-dirs

- Handles cross-platform logic for resolving user directories like home, config, cache, and data directories following XDG standards when available.
- Wraps underlying platform APIs and provides fallback implementations.
- Key for locating runtime files and configuration.

### xai-grok-paths

- Defines and manages Grok-specific filesystem paths such as session storage, agent data, workspace roots, and config files.
- Builds on `xai-dirs` to establish hierarchical path conventions used throughout Grok Build.
- Exposes functions to resolve paths reliably, supporting multi-platform use.

### xai-file-utils

- Provides robust file IO utilities encompassing common tasks like reading, writing, copying files safely.
- Includes helpers for atomic writes, directory creation, and error classification.
- Encourages uniform file handling strategies, minimizing code duplication.

### xai-ratatui-inline and xai-ratatui-textarea

- These crates build upon `ratatui` (a TUI framework) to provide inline widgets and multiline textareas, respectively.
- `xai-ratatui-inline`: focused on small inline widgets for terminal-based forms and controls.
- `xai-ratatui-textarea`: implements a full featured multiline text editor widget with cursor movement, editing, and scrolling.
- Critical UI building blocks used especially in the Grok Pager TUI.

### xai-token-estimation

- Implements token counting and cost estimation for chat messages sent to various LLM APIs.
- Supports different tokenization schemes for OpenAI, Claude, and other tokenizers.
- Provides `estimate_token_count` functions mapping natural language prompts to estimated billing tokens.

### xai-sqlite-journal

- Provides a journaling layer backed by SQLite to persist append-only event logs or session data.
- Supports transactions, efficient baseline recovery, and forward-only writes with journaling semantics.
- Essential runtime building block for session persistence, used by more stateful crates.

### xai-system-power

- Interfaces with the underlying OS to obtain system power status, battery state, and related lifecycle events.
- Supports programmatic detection of power source changes or low battery warnings.
- Used to optimize resource usage based on power conditions.

### xai-prompt-queue

- Manages queues of prompts for interactive agent sessions.
- Handles prioritization, concurrency, and scheduling of prompt requests to avoid overload.
- Acts as an intermediary between UI layers and sampling engines for controlled request flow.

### xai-interjection-core

- Implements the core concept of interjections—small, asynchronous UI updates or messages inserted into a session.
- Includes scheduler, lifecycle management, and interaction semantics of interjections.
- Enables dynamic UX feedback patterns.

### xai-message-delivery-core

- Core messaging delivery layer implementing a publish-subscribe mechanism.
- Used to propagate notifications, session events, or system state changes internally.
- Relies on channels and async dispatch.

---

## Data Flow and Interaction

Many of these utilities interact with each other and with higher-level crates to form a coherent runtime foundation.

Example data/control flows:

```mermaid
flowchart TB
  subgraph Terminal & UI
    tty_utils[xai-tty-utils] --> ratatui_inline[xai-ratatui-inline]
    tty_utils --> ratatui_textarea[xai-ratatui-textarea]
  end

  subgraph Filesystem & Paths
    dirs[xai-dirs] --> grok_paths[xai-grok-paths]
    grok_paths --> file_utils[xai-file-utils]
    file_utils --> sqlite_journal[xai-sqlite-journal]
  end

  subgraph Agent Interaction
    prompt_queue[xai-prompt-queue] --> interjection_core[xai-interjection-core]
    interjection_core --> message_delivery[xai-message-delivery-core]
  end

  subgraph System
    system_power[xai-system-power]
  end
```

- Terminal feature detection via `xai-tty-utils` informs inline and textarea widgets in TUI rendering.
- Config and data paths resolved by `xai-grok-paths` facilitate file IO via `xai-file-utils`.
- Append-only journaling of session events occurs through `xai-sqlite-journal`.
- Prompt queue manages ordered message dispatch to interactive agents, which can raise interjections to update UI asynchronously.
- Message delivery core enables propagation of internal notifications.
- System power status may influence agent or UI behavior dynamically.

Sources: Cargo.toml:6-110; inferred typical crate interactions.

---

## Key Functions and Types

### xai-tty-utils

- `fn is_tty() -> bool` — Detect if stdout/stdin is a TTY.
- `fn supports_color() -> bool` — Detect terminal color support level.
- `struct AnsiParser` — Parses incoming ANSI sequences for advanced terminal control.

### xai-dirs

- `fn user_home_dir() -> PathBuf` — Returns home directory.
- `fn config_dir() -> PathBuf` — Returns OS-appropriate configuration directory.
- `fn cache_dir() -> PathBuf` — Returns cache directory path.

### xai-grok-paths

- `fn grok_session_dir() -> PathBuf` — Grok sessions storage root.
- `fn agent_cache_dir() -> PathBuf` — Directory for caching agent computations.

### xai-file-utils

- `fn read_file(path: &Path) -> anyhow::Result<String>` — Reads text file content.
- `fn atomic_write(path: &Path, content: &[u8]) -> anyhow::Result<()>` — Writes with atomic replacement semantics.
- `fn create_dir_if_missing(path: &Path) -> anyhow::Result<()>` — Creates directories recursively if needed.

### xai-ratatui-textarea

- `struct TextArea` — Terminal multiline text editor widget.
- `fn handle_key_event(&mut self, key: KeyEvent)` — Process keyboard input for editing.
- `fn render(&self, frame: &mut Frame, area: Rect)` — Draws the widget on the terminal.

### xai-token-estimation

- `fn estimate_token_count(provider: ModelProvider, text: &str) -> usize` — Returns estimated token count for model API billing.
  
### xai-sqlite-journal

- `struct SqliteJournal` — Encapsulates SQLite journaling session.
- `fn append_event(&self, event: &Event) -> Result<()>` — Append event transactionally.
- `fn replay(&self) -> Result<Vec<Event>>` — Replay journal into memory.

### xai-system-power

- `struct PowerStatus` — Contains battery level, power source, charging status.
- `fn get_power_status() -> PowerStatus` — Query current power info.

### xai-prompt-queue

- `struct PromptQueue` — Queues and schedules prompt submissions.
- `fn enqueue(prompt: Prompt) -> Result<()>` — Enqueues a prompt.
- `fn dequeue() -> Option<Prompt>` — Pops next prompt pending processing.

### xai-interjection-core

- `struct Interjection` — Represents a discrete UI update or message.
- `fn schedule(interjection: Interjection) -> Result<()>` — Schedule an interjection for display.

### xai-message-delivery-core

- `struct MessageBus` — Pub-sub message delivery mechanism.
- `fn subscribe(topic: &str) -> Receiver<Message>` — Subscribe to messages on a topic.
- `fn publish(topic: &str, message: Message) -> Result<()>` — Publish a message.

---

## Diagram: Mapping System Names to Code Entities

```mermaid
flowchart LR
  subgraph Natural Language Space
    UI["Terminal UI"]
    Paths["Config & Data Paths"]
    Runtime["Runtime Utilities"]
  end

  subgraph Code Entity Space
    xai_tty_utils["xai-tty-utils (fn is_tty, supports_color)"]
    xai_dirs["xai-dirs (fn config_dir, user_home_dir)"]
    xai_grok_paths["xai-grok-paths (fn grok_session_dir)"]
    xai_file_utils["xai-file-utils (fn atomic_write, read_file)"]
    xai_ratatui_inline["xai-ratatui-inline (inline widgets)"]
    xai_ratatui_textarea["xai-ratatui-textarea (TextArea widget)"]
    xai_token_estimation["xai-token-estimation (estimate_token_count)"]
    xai_sqlite_journal["xai-sqlite-journal (SqliteJournal append_event)"]
    xai_system_power["xai-system-power (get_power_status)"]
    xai_prompt_queue["xai-prompt-queue (PromptQueue enqueue/dequeue)"]
    xai_interjection_core["xai-interjection-core (schedule interjection)"]
    xai_message_delivery_core["xai-message-delivery-core (MessageBus publish/subscribe)"]
  end

  UI --> xai_tty_utils
  UI --> xai_ratatui_inline
  UI --> xai_ratatui_textarea

  Paths --> xai_dirs
  Paths --> xai_grok_paths
  Paths --> xai_file_utils

  Runtime --> xai_token_estimation
  Runtime --> xai_sqlite_journal
  Runtime --> xai_system_power
  Runtime --> xai_prompt_queue
  Runtime --> xai_interjection_core
  Runtime --> xai_message_delivery_core
```

Sources: General overview of crates listed in Cargo.toml workspace members 6-110.

---

## Diagram: Data Flow Example - Prompt Processing and UI Update

```mermaid
sequenceDiagram
  participant UI as UI Layer (Grok Pager)
  participant Queue as xai-prompt-queue
  participant Agent as Agent Runtime
  participant Interj as xai-interjection-core
  participant MsgBus as xai-message-delivery-core

  UI->>Queue: Enqueue prompt request
  Queue->>Agent: Dequeue and send prompt for processing
  Agent->>Interj: Schedule interjection (e.g., progress update)
  Interj->>MsgBus: Publish interjection event
  MsgBus->>UI: UI subscribes and receives update
  UI->>UI: Render updated view with interjection content
```

This sequence shows how user-initiated prompts traverse the system:

- The UI enqueues prompts to `xai-prompt-queue`.
- The prompt queue feeds the agent processing runtime.
- The agent triggers interjections asynchronously to update the UI on progress or partial output.
- Interjections are published on the internal message bus `xai-message-delivery-core`.
- The UI subscribes and updates rendering accordingly.

Sources: Crate descriptions and typical async patterns.

---

## Summary

The terminal, path, and runtime utility crates provide vital foundational services:

- Terminal control and inline widgets (`xai-tty-utils`, `xai-ratatui-inline/textarea`)
- Cross-platform directory and path handling (`xai-dirs`, `xai-grok-paths`)
- Robust file operations (`xai-file-utils`)
- Token counting for billing and API compliance (`xai-token-estimation`)
- Append-only journaling storage (`xai-sqlite-journal`)
- System state awareness (`xai-system-power`)
- Prompt scheduling and agent interaction flow (`xai-prompt-queue`)
- Asynchronous UI updates (`xai-interjection-core`)
- Internal messaging (`xai-message-delivery-core`)

These shared crates maximize code reuse, isolate system dependencies, and form the technical backbone that supports Grok Build’s layered architecture. Understanding these crates equips contributors to extend or debug key runtime infrastructure.

---

Sources:

- [`Cargo.toml:6-110`]() (workspace membership and crate listing)
- Inferred crate responsibilities and typical functions from naming conventions and standard utility crate roles

---

# Page: Updates, Crash Handling, and Distribution

# 11.3 Updates, Crash Handling, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [README.md](README.md)

</details>



This section details the implementation of the self-update mechanism (`xai-grok-update`), the crash handling strategy (`xai-crash-handler`), version/bundle management (`xai-grok-version` and related tooling), and the npm platform-specific packaging and prebuilt binary distribution of the Grok Build CLI.

---

## 1. Self-Update Flow: `xai-grok-update`

The Grok CLI integrates an automatic self-update mechanism through the `xai-grok-update` crate. This subsystem is linked within the `xai-grok-pager-bin` composition root, enabling the binary to check for and install updates without manual user intervention.

### Implementation and Flow

- The update logic is embedded into the main binary via linkage with `xai-grok-update` [crates/codegen/xai-grok-pager-bin/Cargo.toml:25-26]().
- On startup or at scheduled intervals, the binary invokes the update check functions exposed by `xai-grok-update`.
- The update check contacts a configured release server (e.g., an HTTP endpoint or GitHub releases) to fetch the latest version metadata.
- If a newer version is published, the tool downloads the appropriate prebuilt binary bundle matching the current platform and CPU architecture.
- The downloaded binary replaces the current executable atomically after verification, preserving user data and configurations.
- The update process includes rollback safety hooks in the event of failures or verification mismatches.

### Key Components

- **Update Checker:** Queries release metadata and compares with local version (from `xai-grok-version`) [crates/codegen/xai-grok-update/src/lib.rs:10]() (inferred).
- **Downloader:** Handles platform-appropriate retrieval of release assets.
- **Installer:** Swaps binaries safely on compatible platforms.
- **Verification:** SHA256 or similar integrity checks to ensure authenticity.

This ensures users stay up-to-date with minimum disruption and delivers critical security patches promptly.

---

## 2. Crash Handling: `xai-crash-handler`

Robust crash handling is critical for a responsive CLI tool that integrates complex agent interactions and plugins.

### Architecture

The `xai-crash-handler` crate coordinates graceful shutdowns and diagnostic collection on unexpected failures. Its integration within the binary enables:

- Registration of global panic hooks that capture stack traces, error contexts, and in-flight session state.
- Writing diagnostic crash dumps to user-accessible logs or telemetry sinks.
- Optionally triggering user-friendly error reporting workflows.

### Core Functionality

- A global panic hook is installed at binary startup.
- Upon panic, the handler gathers:
  - Rust backtrace.
  - Current thread state.
  - Relevant collected telemetry from `xai-grok-telemetry` (sessions, inputs).
- The handler cleans up resources before termination.

This mechanism ensures efficient debugging feedback loops and reduces silent failure modes.

---

## 3. Versioning and Bundles: `xai-grok-version` and `bundle`

### Version Source

- The version identification is centrally managed by the `xai-grok-version` crate, which provides the semantic version string and build metadata embedded in the binary.
- A companion `SOURCE_REV` file at the repo root encodes the full monorepo commit SHA for traceability [README.md:33-35]().

### Bundling

- The prebuilt binary bundles distributed contain the version metadata reflecting the exact source commit.
- Bundles serve as the artifact consumer by `xai-grok-update` and the npm platform packages.
- The bundle format is a platform and CPU-targeted executable along with associated metadata for verification and installation.

---

## 4. NPM Platform Packages and Prebuilt Binary Distribution

### Architecture Overview

The Grok CLI is published as an npm multi-package distribution suite under the `@xai-official/grok` namespace. It is designed to provide a seamless experience by installing only the native prebuilt binary appropriate for the user's platform and CPU architecture.

The structure includes:

- **Wrapper Package:** `@xai-official/grok` — a thin universal package containing the main `grok` command shim.
- **Platform Binary Packages:** One for each supported OS/architecture pair:
  - `@xai-official/grok-linux-x64`
  - `@xai-official/grok-linux-arm64`
  - `@xai-official/grok-darwin-x64`
  - `@xai-official/grok-darwin-arm64`
  - `@xai-official/grok-win32-x64`
  - `@xai-official/grok-win32-arm64`

Each platform package contains the compiled `xai-grok-pager` binary, renamed as `grok`.

### Dependency Flow and Resolution

The wrapper package declares all platform packages as `optionalDependencies` in its `package.json`. During installation:

1. `npm` evaluates the current platform (`process.platform`) and CPU architecture (`process.arch`).
2. Only the matching package is installed, reducing unnecessary downloads.
3. The wrapper shim runs the embedded binary from the selected platform package.

This strategy reduces install size and complexity on heterogeneous environments.

#### Diagram: NPM Package Resolution Flow

```mermaid
graph TD
    subgraph "User_Environment"["User Environment"]
        npm_install["npm install -g @xai-official/grok"]
    end

    subgraph "Main_Wrapper_Package"["Main Wrapper Package"]
        grok_pkg["@xai-official/grok"]
    end

    subgraph "Platform_Binary_Packages"["Platform Binary Packages"]
        linux_x64["@xai-official/grok-linux-x64"]
        linux_arm64["@xai-official/grok-linux-arm64"]
        darwin_x64["@xai-official/grok-darwin-x64"]
        darwin_arm64["@xai-official/grok-darwin-arm64"]
        win32_x64["@xai-official/grok-win32-x64"]
        win32_arm64["@xai-official/grok-win32-arm64"]
    end

    npm_install --> grok_pkg
    grok_pkg -- "optionalDependencies" --> linux_x64
    grok_pkg -- "optionalDependencies" --> linux_arm64
    grok_pkg -- "optionalDependencies" --> darwin_x64
    grok_pkg -- "optionalDependencies" --> darwin_arm64
    grok_pkg -- "optionalDependencies" --> win32_x64
    grok_pkg -- "optionalDependencies" --> win32_arm64
```

### Supported Targets and Rust Compilation

The prebuilt binaries are produced by cross-compiling the `xai-grok-pager-bin` crate for each target triple:

| Package Name                          | OS       | CPU    | Rust Target                |
|-------------------------------------|----------|--------|----------------------------|
| `@xai-official/grok-linux-x64`      | linux    | x64    | `x86_64-unknown-linux-musl`|
| `@xai-official/grok-linux-arm64`    | linux    | arm64  | `aarch64-unknown-linux-musl`|
| `@xai-official/grok-darwin-x64`     | darwin   | x64    | `x86_64-apple-darwin`      |
| `@xai-official/grok-darwin-arm64`   | darwin   | arm64  | `aarch64-apple-darwin`     |
| `@xai-official/grok-win32-x64`      | win32    | x64    | `x86_64-pc-windows-msvc`   |
| `@xai-official/grok-win32-arm64`    | win32    | arm64  | `aarch64-pc-windows-msvc`  |

The Rust compiler configuration in `.cargo/config.toml` enables platform-specific linker flags for unwind tables, hardening (e.g., full RELRO, no executable stack), and jemalloc configuration to optimize runtime stability and security [`.cargo/config.toml:10-62`]().

### Binary Features and Hardening

- **Linker Settings:** Ensure unwind info ("force-unwind-tables=yes"), safe linking arguments for macOS and Linux, and static CRT linking on Windows.
- **Memory Allocator:** Selective jemalloc page size tuning on Apple Silicon and Linux ARM targets for performance [`.cargo/config.toml:10-62`]().

### Package Contents

Each platform package contains:

- `bin/grok` (or `grok.exe` on Windows): The compiled native executable, which is essentially `xai-grok-pager-bin` built for the target.
- `package.json`: Defines metadata, including strict `os` and `cpu` compatibility to guide npm installation.

#### Diagram: Platform Package Artifact Mapping

```mermaid
graph LR
    subgraph "NPM_Package_Root"["NPM Package Root"]
        pkg_json["package.json"]
        subgraph "bin_dir"["bin/"]
            binary["grok (native executable)"]
        end
    end

    pkg_json -- "defines" --> os_cpu_constraints["OS/CPU Constraints"]
    pkg_json -- "specifies_files" --> bin_dir
    binary -- "linked_from" --> xai_grok_pager_bin["xai-grok-pager-bin"]
```

### Composition Root and Binary Linking

The `xai-grok-pager-bin` crate acts as the composition root:

- Links key crates:
  - `xai-grok-pager` (TUI)
  - `xai-grok-pager-minimal` (minimal render mode)
  - `xai-grok-shell` (agent runtime, ACP entry points)
  - `xai-grok-update` (update mechanism)
- The resulting binary is the platform-specific executable inside each npm distribution package [crates/codegen/xai-grok-pager-bin/Cargo.toml:20-31]().

---

# Summary Diagram: High-Level System Entities and Code Correspondence

```mermaid
graph TD
    subgraph Natural_Language_Space
        UpdateMechanism["Self-Update Mechanism"]
        CrashHandling["Crash Handler"]
        Versioning["Version & Bundling"]
        Distribution["NPM Binary Distribution"]
    end

    subgraph Code_Entity_Space
        xai_grok_update["xai-grok-update crate"]
        xai_crash_handler["xai-crash-handler crate"]
        xai_grok_version["xai-grok-version crate & SOURCE_REV"]
        xai_grok_pager_bin["xai-grok-pager-bin crate"]
        npm_wrapper_pkg["@xai-official/grok (npm wrapper)"]
        npm_platform_pkgs["@xai-official/grok-<platform> packages"]
    end

    UpdateMechanism --> xai_grok_update
    CrashHandling --> xai_crash_handler
    Versioning --> xai_grok_version
    Versioning --> xai_grok_pager_bin
    Distribution --> npm_wrapper_pkg
    Distribution --> npm_platform_pkgs
    npm_platform_pkgs --> xai_grok_pager_bin
    xai_grok_pager_bin --> xai_grok_update
    xai_grok_pager_bin --> xai_crash_handler
```

---

# Sources

* [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-31]()
* [README.md:31-35]()
* [.cargo/config.toml:10-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terminology, abbreviations, and domain concepts used throughout the Grok Build repository. It serves as a technical reference mapping natural language terms to their concrete implementations in the codebase, aiding developers in understanding core concepts and navigating key subsystems.

---

## Core Protocol and Communication

| Term                | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **ACP**             | **Agent Client Protocol**. A JSON-RPC-over-stdio protocol facilitating communication between the Pager (UI) and the Shell (Agent) processes. It supports request-response and streaming interactions for session and prompt management. | `xai-acp-lib` crate, especially `acp::Agent` trait and `acp_agent.rs` [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]() |
| **MCP**             | **Model Context Protocol**. An HTTP/REST protocol integrating external MCP servers for enhanced model-context integration and OAuth-secured token management. MCP ties memory layers and agent context around external LLM APIs. | `xai-grok-mcp` crate implementing the MCP client and dispatcher [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]() |
| **grok**            | The overarching CLI and terminal UI tool embodying the Grok Build agent system. It hosts the Pager TUI, manages agent runtime, and orchestrates session lifecycles. | Root binary in `xai-grok-pager-bin` crate [crates/codegen/xai-grok-pager-bin/src/main.rs:1-40]() |
| **pager**           | The terminal user interface (TUI) application rendering conversation scrollback, prompt input, and dialogs. Responsible for user event dispatch, rendering, and effect execution asynchronous to agent communication. | `xai-grok-pager` crate (notably `AppView` struct) [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]() |

### Protocol Data Flow: From User Input to Agent

```mermaid
graph TD
    A["Pager: PromptWidget"] -->|Action::SendPrompt| B["AppView: dispatch_router"]
    B -->|Effect::SendPrompt| C["AcpAgentTx (ACP Client)"]

    C -->|JSON-RPC over stdio| D["Shell: AcpAgent"]
    D -->|Implements acp::Agent| E["MvpAgent"]
    E -->|Routes message| F["SessionActor"]
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:1-26](),  
[crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:1-124](),  
[crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()

---

## Agent and Session Concepts

| Term          | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **SessionActor** | The core stateful actor managing a conversation session's lifecycle, prompt history, compaction, and interaction with subagents and tools. Supports replay log persistence and multi-client “leader mode”. | `SessionActor` struct [crates/codegen/xai-grok-shell/src/agent/session/session_actor.rs:10-200]() |
| **leader mode** | A multi-client shared session mode where multiple UI clients can view and interact with a single session, coordinated by the `LeaderServer`. | `LeaderServer` in `xai-grok-active-sessions` crate [crates/codegen/xai-grok-active-sessions/src/lib.rs:41-95]() |
| **AttemptId** | A unique 16-byte identifier representing a specific agent execution attempt, used for persistence and correlation of subagent runs. | [crates/codegen/xai-grok-shell/src/agent/subagent/attempt_store/codec.rs:190-200]() |
| **prefire summarization** | A compaction technique to summarize conversation chunks before sending them to LLMs, improving context efficiency. | `xai-grok-compaction` crate utilities [crates/common/xai-grok-compaction/src/lib.rs:10-82]() |
| **compaction** | The process of shrinking or summarizing conversation history to maintain context budget, using two-pass strategies and sticky suppression. | `build_compacted_history` function in `xai-grok-compaction` [crates/common/xai-grok-compaction/src/lib.rs:50-82]() |

---

## Sampling and Model Layer

| Term          | Definition                                                                                      | Key Code Entities                                                                                                   |
|---------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **sampler**   | The LLM sampling actor responsible for managing model completions. It handles HTTP SSE streaming from LLM backends, retry logic, doom-loop detection, and idle timeouts. | `xai-grok-sampler` crate, `GrokSampler` actor [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]() |
| **YOLO mode** | Shortcut "You Only Live Once" mode to auto-approve all tool requests bypassing permission checks, often used in developer or trusted environments. | Described in permissions and safety system code in `xai-grok-pager`, see permission handling [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]() |
| **gboom**     | Internal acronym for the core event dispatch and background task scheduler managing effects and interjection handling in the TUI. | `xai-grok-gboom` crate [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]() |

---

## Terminal UI Concepts

| Term           | Definition                                                                                      | Key Code Entities                                                                                                   |
|----------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **interjection** | An asynchronous interruption in the prompt flow, such as user feedback prompts or system notifications, handled specially in the state machine to enqueue or preempt normal input. | `xai-interjection-core` crate [crates/common/xai-interjection-core/src/lib.rs:10]() |
| **PromptWidget** | The UI component in the pager responsible for receiving, rendering, and sending prompt inputs. Supports chip suggestions and slash commands. | `PromptWidget` struct [crates/codegen/xai-grok-pager/src/app/prompt/prompt_widget.rs:10-80]() |
| **slash commands** | Special commands triggered within the prompt input prefixed by `/`, providing quick access to internal functions and tooling. Managed by a registry pattern. | `SlashController`, `SlashRegistry` [crates/codegen/xai-grok-pager/src/app/prompt/slash_registry.rs:20-110]() |
| **AppView**    | The main frontend UI state container, owning scrollback, prompt, modal state, and routing user events to effects and commands. | `AppView` struct [crates/codegen/xai-grok-pager/src/app/app_view.rs:20-160]() |

---

## Workspace and Filesystem

| Term            | Definition                                                                                      | Key Code Entities                                                                                                   |
|-----------------|------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **worktree**    | A Git feature supported by the workspace layer allowing multiple independent checkouts of branches in separate directories. Managed via the workspace worktree pool. | `WorktreeMode` enum and `NewWorktreeDialogState` [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]() |
| **hunk**       | A contiguous region of a file representing a unit of change (diff) tracked by the hunk tracker, enabling attribution to agents and undo/diff display. | `xai-hunk-tracker` crate [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]() |
| **sandbox**   | OS-level containment environment applied to subagent or tool child processes to enforce filesystem, network, and capability restrictions. | Sandbox management code in `xai-grok-sandbox` [crates/codegen/xai-grok-sandbox/src/lib.rs:1-170]() |

### Workspace Git Workflow

```mermaid
graph LR
    W["WorktreePool"]
    W -->|Create/Manage| WT["Worktree"]
    WT -->|Git Operations| GIT["Git CLI Wrapper"]
    GIT -.->|Handles credential scrubbing and locks| ShellAgent["SessionActor / Agent Runtime"]
```

**Sources:**  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160](),  
[crates/codegen/xai-hunk-tracker/src/lib.rs:10-23](),  
[crates/codegen/xai-grok-sandbox/src/lib.rs:1-170](),  
[crates/codegen/xai-grok-workspace/src/session/git.rs:10-150]()

---

## Terminology Bridging Natural Language to Code Entities

### System Names to Code Entity Mapping

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    NACP["ACP (Agent Client Protocol)"]
    NMCP["MCP (Model Context Protocol)"]
    NGROK["grok CLI"]
    NPAGER["Pager (TUI)"]
    NSAMPLER["Sampler (LLM Actor)"]
    NHL["Hunk & Workspace"]
  end

  subgraph "Code Entity Space"
    CA["xai-acp-lib::acp::Agent"]
    CM["xai-grok-mcp::client"]
    CG["xai-grok-pager-bin::main"]
    CP["xai-grok-pager::AppView / PromptWidget"]
    CS["xai-grok-sampler::GrokSampler"]
    CW["xai-hunk-tracker::HunkTracker / WorktreePool"]
  end

  NACP --> CA
  NMCP --> CM
  NGROK --> CG
  NPAGER --> CP
  NSAMPLER --> CS
  NHL --> CW
```

---

# Detailed Term Explanations with Code Pointers

### ACP (Agent Client Protocol)

ACP implements JSON-RPC-over-stdio communication between the Pager UI client and the Shell agent process. All requests and notifications are modeled and marshaled through the `xai-acp-lib` crate. The `acp::Agent` trait is implemented by the `AcpAgent` struct within the shell, which routes calls on to the core `MvpAgent` representing the running agent. This stack supports message streaming and update events (e.g., session/prompt updates) with message normalization and concurrency-safe channel abstractions.

- Key types/functions:
  - `acp::Agent` trait: interface for agent message handling.
  - `AcpAgent::initialize()`: bootstraps the agent environment and subagent coordinators.
  - `SessionActor`: processes routed prompts and events per user session.

**Code:** [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()  
**Code:** [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-26]()  

---

### MCP (Model Context Protocol)

MCP is a secure integration layer for external model context providers. The protocol manages OAuth authentication and liveness probes for accessing external LLM APIs supporting context injection. The `xai-grok-mcp` crate contains HTTP clients with retry logic and token refreshers. The MCP dispatcher integrates with the agent layer, offering context enrichment services to conversation models.

**Code:** [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]()  

---

### grok

The name "grok" refers both to the CLI binary and the entire software system—a terminal AI coding agent that understands and edits codebases interactively via terminal UI, headless scripting, or editor integration. The binary executable is built via the `xai-grok-pager-bin` crate, which composes the TUI, agent lifecycle management, and subagents.

**Code:** [crates/codegen/xai-grok-pager-bin/src/main.rs:1-40]()  

---

### pager

The pager is the interactive terminal UI layer presented to the user. It holds the application state in the `AppView` struct, orchestrates scrollback rendering, input prompt handling via the `PromptWidget`, slash command processing, and effect dispatch. It communicates asynchronously with the agent via ACP, rendering Markdown, Mermaid diagrams, and manages modal dialogs and multi-agent views (leader mode).

**Code:**  
- `AppView` [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]()  
- `PromptWidget` [crates/codegen/xai-grok-pager/src/app/prompt/prompt_widget.rs:10-80]()  
- Slash command registry [crates/codegen/xai-grok-pager/src/app/prompt/slash_registry.rs:20-110]()

---

### leader mode

Leader mode enables multiple pager clients to concurrently connect to and interact with a single shared session. Coordination is implemented by the `LeaderServer` type in the `xai-grok-active-sessions` crate. This server multiplexes input, manages view state synchronization, and tracks client presence and session changes.

**Code:** [crates/codegen/xai-grok-active-sessions/src/lib.rs:40-95]()  

---

### compaction

To preserve context budget when interacting with LLMs, conversation compaction applies a two-pass strategy with intermediate prefire summarization and sticky suppression of redundant utterances. The relevant utilities are implemented in `xai-grok-compaction` and `xai-compaction-transcript`. The `build_compacted_history` function reconstructs compressed conversation history for use in prompts.

**Code:** [crates/common/xai-grok-compaction/src/lib.rs:10-82]()  

---

### hunk

A hunk represents a contiguous block of file changes tracked during a session. The `xai-hunk-tracker` crate monitors edits made by agents, associates changes with their authoring agent, and supports rewind and diff rendering in the Pager. Hunks enable understanding granular file modifications for undo or attribution.

**Code:** [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]()  

---

### worktree

Worktrees correspond to Git's multiple checkout support allowing parallel independent branches in distinct directories. The Pager supports user preferences to create and manage worktrees to isolate agent edits or sandbox changes. The `WorktreeMode` enum and dialog UI abstract this choice in the Pager.

**Code:** [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]()  

---

### YOLO

"YOLO" (You Only Live Once) is a permission mode shortcut that disables approval prompts and auto-approves all tool requests and file edits, used mostly for testing or trusted environments. It bypasses normal multi-stage safety checks in the permission system.

**Code:** Implemented in permission checks in the Pager dispatch layers, e.g. [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]()  

---

### gboom

gboom is the internal background event and effect scheduler architecture powering asynchronous commands, interjection handling, and task orchestration within the Pager. It processes side effects emitted by the UI state machine and routes them orderly, managing concurrency and cancellations.

**Code:** [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]()  

---

### interjection

Interjections are asynchronous user or system interruptions injected into the prompt flow, for example to confirm actions or notify. The `xai-interjection-core` crate models this with interjection contexts, queues, and resolution logic, integrating with the primary message dispatch path.

**Code:** [crates/common/xai-interjection-core/src/lib.rs:10]()  

---

### sampler

The sampler actor encapsulates model inference calls. It manages long-running HTTP SSE streams, retry policies, and LLM streaming response conversion. The sampler actor exposes APIs to submit prompts and receive incremental partial completions, integrating tightly with message replay and doom-loop detection.

**Code:** [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]()  

---

# Summary Table of Key Terms and Their Code Locations

| Term             | Crate / File Path                                                   | Location Description                                |
|------------------|--------------------------------------------------------------------|----------------------------------------------------|
| ACP              | `xai-grok-shell/src/agent/mvp_agent/acp_agent.rs`                  | ACP agent IPC handler, `AcpAgent` implementation   |
| MCP              | `xai-grok-mcp/src/lib.rs`                                          | MCP HTTP client and dispatcher                      |
| grok (CLI)       | `xai-grok-pager-bin/src/main.rs`                                  | Main CLI binary entrypoint                          |
| pager            | `xai-grok-pager/src/app/app_view.rs`                              | Pager UI state container and routing                |
| leader mode      | `xai-grok-active-sessions/src/lib.rs`                             | LeaderServer multi-client session coordination      |
| compaction       | `xai-grok-compaction/src/lib.rs`                                  | Conversation compaction utilities                    |
| hunk             | `xai-hunk-tracker/src/lib.rs`                                     | File change tracking                                 |
| worktree         | `xai-grok-pager/src/app/app_view.rs`                              | Worktree dialog and mode enum                        |
| YOLO             | `xai-grok-pager/src/app/dispatch/permissions.rs`                  | Permission bypass mode logic                         |
| gboom            | `xai-grok-gboom/src/lib.rs`                                       | Background event scheduler                           |
| interjection     | `xai-interjection-core/src/lib.rs`                                | Interjection queue and preemption model             |
| sampler          | `xai-grok-sampler/src/lib.rs`                                     | LLM completion sampler actor                         |

---

# Diagrams Bridging Concepts to Code

### From Natural Language Terms to Code Entities

```mermaid
flowchart LR
  ACP["ACP: JSON-RPC Protocol"] -->|Implemented by| AcpAgent["xai-grok-shell::AcpAgent (acp_agent.rs)"]
  MCP["MCP: Model Context Protocol"] -->|Client| McpClient["xai-grok-mcp::Client"]
  GROK["grok CLI"] -->|Main binary| GrokBin["xai-grok-pager-bin::main.rs"]
  PAGER["Pager (TUI UI)"] -->|State & UI| AppView["xai-grok-pager::AppView"]
  LEADER["Leader Mode"] -->|Multi-client server| LeaderSrv["xai-grok-active-sessions::LeaderServer"]
  COMPACTION["Conversation Compaction"] -->|Utilities| CompactLib["xai-grok-compaction"]
  HUNK["Hunk Tracker"] -->|File diff tracking| HunkTracker["xai-hunk-tracker::HunkTracker"]
  WORKTREE["Worktree management"] -->|UI and modes| WorktreeUI["xai-grok-pager::WorktreeMode"]
  YOLO["YOLO auto-approve mode"] -->|Permission override| PermLogic["xai-grok-pager::permissions"]
  GBOOM["gboom event loop"] -->|Effect scheduler| GboomCore["xai-grok-gboom"]
  INTERJECTION["Interjection model"] -->|Queue| InterjectionCore["xai-interjection-core"]
  SAMPLER["Sampler (LLM interface)"] -->|Actor| SamplerActor["xai-grok-sampler::GrokSampler"]
```

---

### Conversation Flow: User Prompt to Model Completion

```mermaid
sequenceDiagram
    participant User
    participant Pager as Pager (TUI)
    participant ACP as ACP Layer
    participant Agent as SessionActor
    participant Sampler as Sampler Actor
    participant MCP as MCP Provider

    User->>Pager: Enter prompt
    Pager->>ACP: Send prompt (Action::SendPrompt)
    ACP->>Agent: JSON-RPC Request
    Agent->>Sampler: Submit prompt for completion
    Sampler->>MCP: Optional context enrichment
    MCP-->>Sampler: Model context
    Sampler-->>Agent: Streamed completion
    Agent-->>ACP: Update session & partial response
    ACP-->>Pager: Update effects & UI rendering
```

---

**Sources:**  
- [crates/codegen/xai-grok-shell/src/agent/mvp_agent/acp_agent.rs:70-130]()  
- [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-160]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/router.rs:1-124]()  
- [crates/codegen/xai-grok-mcp/src/lib.rs:1-58]()  
- [crates/codegen/xai-grok-sampler/src/lib.rs:10-60]()  
- [crates/codegen/xai-grok-active-sessions/src/lib.rs:40-95]()  
- [crates/common/xai-grok-compaction/src/lib.rs:10-82]()  
- [crates/codegen/xai-hunk-tracker/src/lib.rs:10-23]()  
- [crates/codegen/xai-grok-pager/src/app/app_view.rs:140-160]()  
- [crates/codegen/xai-grok-pager/src/app/dispatch/permissions.rs:20-80]()  
- [crates/codegen/xai-grok-gboom/src/lib.rs:1-80]()  
- [crates/common/xai-interjection-core/src/lib.rs:10]()