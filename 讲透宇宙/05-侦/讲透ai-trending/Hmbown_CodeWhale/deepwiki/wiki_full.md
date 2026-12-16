# Page: CodeWhale Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-tag.yml](.github/workflows/auto-tag.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [docs/CLASSROOM_INSTALL.md](docs/CLASSROOM_INSTALL.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [npm/codewhale/README.md](npm/codewhale/README.md)
- [npm/codewhale/package.json](npm/codewhale/package.json)
- [npm/codewhale/scripts/artifacts.js](npm/codewhale/scripts/artifacts.js)
- [npm/codewhale/scripts/preflight-glibc.js](npm/codewhale/scripts/preflight-glibc.js)
- [npm/codewhale/test/artifacts.test.js](npm/codewhale/test/artifacts.test.js)
- [npm/codewhale/test/install.test.js](npm/codewhale/test/install.test.js)
- [npm/deepseek-tui/README.md](npm/deepseek-tui/README.md)
- [scripts/installer/codewhale.nsi](scripts/installer/codewhale.nsi)
- [scripts/release/generate-release-body.sh](scripts/release/generate-release-body.sh)
- [scripts/release/install.bat](scripts/release/install.bat)
- [scripts/release/install.sh](scripts/release/install.sh)
- [scripts/release/prepare-local-release-assets.js](scripts/release/prepare-local-release-assets.js)
- [web/lib/facts.generated.ts](web/lib/facts.generated.ts)

</details>



This page provides technical details for installing and initializing CodeWhale. CodeWhale is distributed as a matched pair of self-contained Rust binaries: the `codewhale` dispatcher (CLI entry point) and the `codewhale-tui` runtime (the interactive engine). It evolved from the `deepseek-tui` project to support a broader ecosystem of 30+ providers [README.md:1-13]().

## Installation Methods

CodeWhale supports multiple installation vectors. Regardless of the method, the system requires both `codewhale` and `codewhale-tui` binaries to exist in the same directory (or both be available on the system `PATH`) because the dispatcher launches the TUI runtime for interactive sessions [README.md:22-39]().

### 1. npm (Recommended for Node.js Users)
The `codewhale` npm package acts as a launcher and installer. Its `postinstall` script, implemented in `npm/codewhale/scripts/install.js`, downloads platform-specific binaries from GitHub Releases and verifies them against a SHA-256 manifest [npm/codewhale/package.json:41-47]().

```bash
npm install -g codewhale
codewhale --version   # 0.8.68
```

*   **Registry Mirror:** Users in restricted network environments can use the CNB mirror for downloads [README.md:28-31]().
*   **Binary Mapping:** The `detectBinaryNames` function in `npm/codewhale/scripts/artifacts.js` maps `os.platform()` and `os.arch()` to the specific asset names in the release [npm/codewhale/scripts/artifacts.js:29-58]().
*   **Legacy Support:** The `deepseek-tui` npm package remains as a shim to guide users toward the rebranded `codewhale` package [README.md:30-31]().

### 2. Cargo (Rust Toolchain)
Requires Rust 1.88+ (Edition 2024). Both crates must be installed independently [docs/INSTALL.md:80-84]().

```bash
cargo install codewhale-cli --locked   # Installs `codewhale` and `codew`
cargo install codewhale-tui --locked   # Installs the TUI engine
```

*   **Linux Dependencies:** Linux users must install `libdbus-1-dev` and `pkg-config` before building from source [docs/INSTALL.md:170-177]().

### 3. Unix Shell Installer
On macOS and Linux, the website installer is the shortest path for installation and updates [docs/INSTALL.md:11-15]().

```bash
curl -fsSL https://codewhale.net/install.sh | sh
```

It installs `codewhale`, `codew`, and `codewhale-tui` to `~/.local/bin` by default [docs/INSTALL.md:17-20]().

### 4. Nix, Docker, and Prebuilt Binaries
For reproducible or isolated environments:
*   **Nix:** A flake and `package.nix` are provided for reproducible builds [README.md:28-29]().
*   **Docker:** Images are available for containerized workflows [README.md:28-29]().
*   **Prebuilt Archives:** Available for Windows (NSIS installer), Linux (static musl for x64), and Android (Termux-specific arm64) [docs/INSTALL.md:30-41]().

**Sources:** [README.md:22-39](), [docs/INSTALL.md:1-88](), [npm/codewhale/package.json:36-61](), [npm/codewhale/scripts/artifacts.js:4-58]()

---

## Platform Support Matrix

CodeWhale ships matched binaries for the following platforms. Since v0.8.65, Linux x64 assets are **static (musl) builds** to eliminate `glibc` and `libsqlite3` runtime dependencies [docs/INSTALL.md:54-58]().

| Platform | Architecture | npm Support | Binary Asset Prefix |
| :--- | :--- | :---: | :--- |
| Linux | x64 (Static) | ✅ | `codewhale-linux-x64` |
| Linux | arm64 (glibc) | ✅ | `codewhale-linux-arm64` |
| Android | arm64 (Termux) | ✅ (via archive) | `codewhale-android-arm64` |
| macOS | x64 | ✅ | `codewhale-macos-x64` |
| macOS | arm64 (M-series) | ✅ | `codewhale-macos-arm64` |
| Windows | x64 | ✅ | `codewhale-windows-x64.exe` |

**Note on Linux arm64:** The GNU libc asset is built on Ubuntu 24.04 and requires `GLIBC_2.39`. Users on older distributions (e.g., Ubuntu 22.04) should build from source via Cargo [docs/INSTALL.md:59-87]().

**Sources:** [docs/INSTALL.md:23-99](), [npm/codewhale/scripts/artifacts.js:6-21](), [CHANGELOG.md:105-113]()

---

## The Rebrand: deepseek-tui to CodeWhale

The project transitioned from `deepseek-tui` to `CodeWhale` to reflect its multi-provider nature [README.md:10-13]().

### Migration & Compatibility
1.  **Configuration:** Your existing config and sessions carry over seamlessly [README.md:30-31]().
2.  **State Persistence:** State and sessions previously stored under `.deepseek/` are migrated to the new `.codewhale/` directory [README.md:30-32]().
3.  **Binaries:** The `codew` command is introduced as a shorter convenience alias for `codewhale` [docs/INSTALL.md:19-20]().

**Sources:** [README.md:10-32](), [docs/INSTALL.md:17-20]()

---

## First-Run Setup & `codewhale doctor`

### Configuration Initialization
On first run, use the `auth` command to securely store API keys in the OS keyring via `codewhale-secrets` [README.md:35-39]().

```bash
codewhale auth set --provider deepseek
codewhale auth status
```

### The Doctor Command
The `codewhale doctor` command is the primary diagnostic tool. It checks binary integrity, environment variables, and provider connectivity [README.md:38-39]().

**Installation Health Flow**

```mermaid
graph TD
    Start["codewhale doctor"] --> BinCheck["Check Binary Sibling"]
    BinCheck --> |"Companion missing"| Err1["MISSING_BINARY_ERROR"]
    BinCheck --> EnvCheck["Check Env Vars"]
    EnvCheck --> ConfigCheck["Check config.toml"]
    ConfigCheck --> ProviderCheck["Validate Provider Registry"]
    ProviderCheck --> Connectivity["Test API Connectivity"]
    Connectivity --> Success["Health Report"]

    subgraph "Code Entity Space"
        BinCheck -.-> CLI["codewhale-cli"]
        BinCheck -.-> TUI["codewhale-tui"]
        ConfigCheck -.-> Path["~/.codewhale/config.toml"]
        EnvCheck -.-> ProviderLake["ProviderRegistry"]
    end
```
**Sources:** [README.md:35-39](), [docs/INSTALL.md:143-147](), [web/lib/facts.generated.ts:20-42]()

---

## Implementation Detail: Binary Dispatch & Self-Update

The `codewhale` command acts as a dispatcher. The npm package uses `bin/codewhale.js` to locate the appropriate downloaded binary for the current platform [npm/codewhale/package.json:36-40]().

**Binary Association & Update Diagram**

```mermaid
graph LR
    User["User Command"] --> Dispatcher["codewhale (CLI)"]
    Dispatcher --> |"Locate Sibling"| TUIBin["codewhale-tui (Runtime)"]
    Dispatcher --> |"verify-release-assets.js"| Verify["Integrity Check"]
    
    Verify --> |"Fetch Manifest"| Manifest["codewhale-artifacts-sha256.txt"]
    Verify --> |"Verify"| GitHub["GitHub Releases"]

    subgraph "Crate: codewhale-cli"
        Dispatcher
    end

    subgraph "Crate: codewhale-tui"
        TUIBin --> Engine["Engine Struct"]
    end

    subgraph "System Paths"
        Path1["~/.codewhale/config.toml"]
        Path2["~/.codewhale/workflow-runs.jsonl"]
    end

    TUIBin --> Path1
    TUIBin --> Path2
```

**Integrity Verification:**
The npm wrapper ensures release integrity via `scripts/install.js` and `scripts/artifacts.js`:
1.  **Checksum Check:** The `CHECKSUM_MANIFEST` (`codewhale-artifacts-sha256.txt`) is used to verify that local binaries match remote hashes [npm/codewhale/scripts/artifacts.js:4-5]().
2.  **Asset Verification:** The `allAssetNames` function enumerates all valid binary names across the `ASSET_MATRIX` to prevent unauthorized asset injection [npm/codewhale/scripts/artifacts.js:126-134]().
3.  **Durable State:** Fleet records work in an append-only ledger (`.codewhale/fleet.jsonl`), ensuring runs survive restarts [README.md:56-59]().

**Sources:** [npm/codewhale/scripts/artifacts.js:4-150](), [npm/codewhale/package.json:41-47](), [README.md:56-69](), [docs/INSTALL.md:17-20]()

---

# Page: Workspace Architecture & Crate Layout

# Workspace Architecture & Crate Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/agent/Cargo.toml](crates/agent/Cargo.toml)
- [crates/app-server/Cargo.toml](crates/app-server/Cargo.toml)
- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/config/Cargo.toml](crates/config/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/Cargo.toml](crates/execpolicy/Cargo.toml)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/hooks/Cargo.toml](crates/hooks/Cargo.toml)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/lane/Cargo.toml](crates/lane/Cargo.toml)
- [crates/lane/src/lib.rs](crates/lane/src/lib.rs)
- [crates/lane/src/registry.rs](crates/lane/src/registry.rs)
- [crates/lane/src/runtime.rs](crates/lane/src/runtime.rs)
- [crates/mcp/Cargo.toml](crates/mcp/Cargo.toml)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tools/Cargo.toml](crates/tools/Cargo.toml)
- [crates/tui/Cargo.toml](crates/tui/Cargo.toml)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)
- [npm/deepseek-tui/package.json](npm/deepseek-tui/package.json)

</details>



The CodeWhale codebase is organized as a Cargo workspace containing 19 interconnected crates. This architecture separates concerns between the core agentic logic, terminal user interface, external protocol adapters, and persistence layers. The system is designed to support multiple frontends (TUI and CLI) while sharing a unified engine for LLM interaction and tool execution.

## Crate Responsibility Matrix

The workspace is divided into three functional layers: **Entry Points**, **Core Logic**, and **Shared Infrastructure**.

### Entry Points
| Crate | Purpose | Key Binary |
| :--- | :--- | :--- |
| `codewhale-tui` | The primary interactive terminal interface using `ratatui`. | `codewhale-tui` [crates/tui/Cargo.toml:19-21]() |
| `codewhale-cli` | Command-line facade for non-interactive tasks and server management. | `codewhale` [crates/cli/Cargo.toml:9-11]() |
| `codewhale-app-server` | Provides an HTTP/SSE API and ACP (Agent Control Protocol) JSON-RPC server. | N/A (Library) [crates/app-server/Cargo.toml:1-9]() |

### Core Logic
| Crate | Purpose |
| :--- | :--- |
| `codewhale-core` | Defines runtime boundaries and orchestrates the interaction between state, tools, and agents. [crates/core/Cargo.toml:1-7]() |
| `codewhale-agent` | Manages the LLM provider registry, model capabilities, and fallback strategies. [crates/agent/Cargo.toml:1-7]() |
| `codewhale-tools` | Handles tool invocation lifecycle, schema validation, and scheduler parallelism. [crates/tools/Cargo.toml:1-7]() |
| `codewhale-mcp` | Implements the Model Context Protocol for connecting to external tool servers. [crates/mcp/Cargo.toml:1-7]() |
| `codewhale-execpolicy` | Manages the approval model (YOLO vs. Manual) and execution safety constraints. [crates/execpolicy/Cargo.toml:1-7]() |
| `codewhale-workflow` | Orchestrates Starlark-based workflows and multi-worker fleet operations. [Cargo.toml:19]() |
| `codewhale-workflow-js` | JavaScript/QuickJS bridge for workflow execution. [Cargo.toml:20]() |

### Shared Infrastructure
| Crate | Purpose |
| :--- | :--- |
| `codewhale-protocol` | Shared data structures (Messages, Turns, Items) used across all crates. [crates/protocol/Cargo.toml:1-7]() |
| `codewhale-state` | Persistence layer for session history, thread management, and flat-file DB. [crates/state/Cargo.toml:1-7]() |
| `codewhale-config` | Configuration schema and precedence model (CLI > Env > File). [crates/config/Cargo.toml:1-7]() |
| `codewhale-secrets` | Secure storage for API keys using OS keyrings. [crates/secrets/Cargo.toml:1-7]() |
| `codewhale-hooks` | Dispatch system for lifecycle events (e.g., webhooks on tool completion). [crates/hooks/Cargo.toml:1-7]() |
| `codewhale-release` | Utilities for version checking and update notifications. [crates/release/Cargo.toml:1-7]() |
| `codewhale-lane` | Runtime communication primitives and session registry. [crates/lane/Cargo.toml:1-7]() |

**Sources:** [Cargo.toml:1-22](), [crates/tui/Cargo.toml:1-21](), [crates/cli/Cargo.toml:1-11](), [crates/core/Cargo.toml:1-7](), [crates/agent/Cargo.toml:1-7](), [crates/tools/Cargo.toml:1-7](), [crates/app-server/Cargo.toml:1-9]().

---

## Dependency Flow & Data Architecture

CodeWhale follows a strict dependency hierarchy to prevent circular references and ensure that the core logic remains decoupled from specific UI implementations.

### System Dependency Graph

This diagram illustrates how data flows from high-level entry points down to low-level infrastructure crates.

```mermaid
graph TD
    subgraph "EntryPoints" ["Entry Points (Binaries)"]
        TUI["codewhale-tui"]
        CLI["codewhale-cli"]
    end

    subgraph "Orchestration" ["Orchestration Layer"]
        SERVER["codewhale-app-server"]
        CORE["codewhale-core"]
        LANE["codewhale-lane"]
    end

    subgraph "Logic" ["Business Logic & Agents"]
        AGENT["codewhale-agent"]
        TOOLS["codewhale-tools"]
        MCP["codewhale-mcp"]
        POLICY["codewhale-execpolicy"]
        WORKFLOW["codewhale-workflow"]
    end

    subgraph "Infrastructure" ["Shared Infrastructure"]
        STATE["codewhale-state"]
        CONFIG["codewhale-config"]
        PROTO["codewhale-protocol"]
        SECRETS["codewhale-secrets"]
        HOOKS["codewhale-hooks"]
    end

    %% Dependencies
    TUI --> CORE
    TUI --> CONFIG
    TUI --> PROTO
    TUI --> LANE
    
    CLI --> SERVER
    CLI --> AGENT
    CLI --> STATE
    CLI --> LANE
    
    SERVER --> CORE
    SERVER --> PROTO
    
    CORE --> AGENT
    CORE --> TOOLS
    CORE --> STATE
    CORE --> HOOKS
    CORE --> MCP
    
    AGENT --> CONFIG
    CONFIG --> SECRETS
    CONFIG --> POLICY
    TOOLS --> PROTO
    STATE --> PROTO
    HOOKS --> PROTO
    POLICY --> PROTO
    LANE --> PROTO
```
**Sources:** [crates/cli/Cargo.toml:19-44](), [crates/tui/Cargo.toml:23-88](), [crates/app-server/Cargo.toml:11-33](), [crates/core/Cargo.toml:9-24](), [crates/agent/Cargo.toml:9-13](), [crates/config/Cargo.toml:9-21]().

---

## Code Entity Mapping: Engine to Implementation

The following diagrams bridge the gap between conceptual system names and the actual Rust structs and crates that implement them.

### Mapping Concepts to Structs

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserMsg["User Message"]
        ToolCall["Tool Execution"]
        Storage["Session History"]
        LLM["LLM Provider"]
        Policy["Safety Rules"]
        Runtime["Runtime State"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        ProtoMsg["codewhale_protocol::Message"]
        ToolRegistry["codewhale_tools::ToolInvocation"]
        RuntimeStore["codewhale_state::RuntimeThreadStore"]
        AgentRegistry["codewhale_agent::ProviderRegistry"]
        ExecPolicy["codewhale_execpolicy::ApprovalRequirement"]
        LaneRuntime["codewhale_lane::LaneRuntime"]
    end

    UserMsg -.-> ProtoMsg
    ToolCall -.-> ToolRegistry
    Storage -.-> RuntimeStore
    LLM -.-> AgentRegistry
    Policy -.-> ExecPolicy
    Runtime -.-> LaneRuntime
```

### Mapping Actions to Logic

```mermaid
graph LR
    subgraph "ActionSpace" ["System Action Space"]
        ConfigLoad["Loading Config"]
        SecretGet["Getting API Keys"]
        HookTrigger["Triggering Webhooks"]
        ServerStart["Starting HTTP API"]
    end

    subgraph "LogicEntitySpace" ["Logic Entity Space"]
        ConfigLoader["codewhale_config::Config"]
        SecretStore["codewhale_secrets::SecretStore"]
        HookDispatch["codewhale_hooks::HookEvent"]
        AppServer["codewhale_app_server::serve"]
    end

    ConfigLoad -.-> ConfigLoader
    SecretGet -.-> SecretStore
    HookTrigger -.-> HookDispatch
    ServerStart -.-> AppServer
```
**Sources:** [crates/protocol/Cargo.toml:1-7](), [crates/tools/Cargo.toml:1-7](), [crates/agent/Cargo.toml:1-7](), [crates/execpolicy/Cargo.toml:1-7](), [crates/state/Cargo.toml:1-7](), [crates/config/Cargo.toml:1-7](), [crates/lane/src/runtime.rs:1-20]().

---

## Detailed Crate Interactions

### Protocol & State Management
`codewhale-protocol` serves as the "lingua franca" of the workspace. It defines the core data structures that travel through channels between the Engine and the TUI.
*   **Key Entities**: Defines `Message`, `Turn`, and `Item` variants used for inter-crate communication [crates/protocol/src/lib.rs:1-10]().
*   **Data Flow**: `codewhale-state` receives these entities and persists them. It uses `rusqlite` for structured data indexing and flat-file storage for thread history [Cargo.toml:50](), [crates/state/Cargo.toml:1-7]().

### Tool Execution & MCP
`codewhale-tools` defines the lifecycle for all built-in tools.
*   **Parallelism**: It handles the orchestration of multiple tool calls within a single turn, providing schema validation and execution scheduling [crates/tools/Cargo.toml:7]().
*   **MCP Integration**: If a tool call targets an external server, the system delegates the request to `codewhale-mcp`, which manages the JSON-RPC lifecycle via stdio or SSE transports [crates/mcp/Cargo.toml:1-7]().

### Configuration & Secrets
`codewhale-config` aggregates settings from multiple sources.
1.  **Resolution Order**: It aggregates CLI arguments, environment variables, project-local config, and global user config [crates/config/Cargo.toml:7]().
2.  **Secret Retrieval**: When a config requires an API key, it calls into `codewhale-secrets`, which interfaces with the OS-native credential manager via the `keyring` crate [crates/config/Cargo.toml:11-12]().

### Safety & Execution Policy
`codewhale-execpolicy` provides the mechanical enforcement of safety rules.
*   **Approval Levels**: It manages the approval model (e.g., YOLO mode vs. Manual approval) [crates/execpolicy/Cargo.toml:7]().
*   **Integration**: It is consumed by `codewhale-config` to define default policies and by `codewhale-core` to check tool execution permissions [crates/config/Cargo.toml:11](), [crates/core/Cargo.toml:14]().

### Lane & Runtime
`codewhale-lane` provides low-level runtime management.
*   **Registry**: It maintains a registry of active sessions and turns, allowing different frontends to attach to or steer running agents [crates/lane/src/registry.rs:1-15]().
*   **Runtime Primitives**: It defines the `LaneRuntime` which encapsulates the execution context for a specific conversation thread [crates/lane/src/runtime.rs:1-20]().

### The Legacy Shims
To support the transition from the previous project name (`deepseek-tui`), several shims are maintained:
*   `codewhale-cli` provides a `codew` binary that forwards to `codewhale` [crates/cli/Cargo.toml:14-16]().
*   The `npm/deepseek-tui` package is a placeholder that triggers a deprecation notice pointing to the new `codewhale` package [npm/deepseek-tui/package.json:1-5]().

**Sources:** [Cargo.toml:22-32](), [crates/cli/Cargo.toml:13-17](), [npm/deepseek-tui/package.json:1-43](), [crates/app-server/Cargo.toml:1-33](), [crates/lane/Cargo.toml:1-7]().

---

# Page: Configuration & Providers

# Configuration & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)

</details>



CodeWhale employs a multi-layered configuration system and a robust provider registry to support a wide array of LLM backends while maintaining project-specific guardrails. The system resolves settings from global defaults, user configuration files, environment variables, and project-local overrides to create a final execution context for the agent.

### System Overview

The configuration architecture is designed to be "DeepSeek-first" but "Provider-agnostic," allowing users to switch between hosted APIs (like NVIDIA NIM, OpenRouter, or Xiaomi MiMo) and local runtimes (like Ollama or vLLM) seamlessly.

Title: Configuration Resolution and Provider Flow
```mermaid
graph TD
    subgraph "Configuration Resolution"
        [Cli_Struct] -- "clap" --> [Resolved_Config]
        [Env_Vars] -- "dotenvy" --> [Resolved_Config]
        [Project_Config] -- ".codewhale/config.toml" --> [Resolved_Config]
        [User_Config] -- "~/.codewhale/config.toml" --> [Resolved_Config]
        [Global_Defaults] --> [Resolved_Config]
    end

    subgraph "Provider Registry Space"
        [Resolved_Config] --> [ApiProvider_Enum]
        [ApiProvider_Enum] --> [DeepSeekClient_HTTP]
        [ApiProvider_Enum] --> [LlmClient_Trait]
    end

    subgraph "Secrets Space"
        [OS_Keyring] -- "codewhale-secrets" --> [API_Keys]
        [Env_Vars] --> [API_Keys]
        [User_Config] --> [API_Keys]
    end

    [API_Keys] --> [DeepSeekClient_HTTP]
```
**Sources:** [crates/tui/src/main.rs:152-231](), [crates/tui/src/config.rs:41-84](), [crates/config/src/lib.rs:59-107](), [docs/CONFIGURATION.md:1-30]()

---

### 2.1 Configuration System
The configuration system is centered around the `Config` struct and the `ProviderConfigToml` schema. CodeWhale uses a hierarchical resolution strategy where CLI flags override environment variables, which in turn override project-level and then user-level TOML files.

**Key Components:**
*   **Resolution Hierarchy:** CLI flags parsed via `Cli` struct [crates/tui/src/main.rs:152-222]() → Environment variables → Project Overlay (`.codewhale/config.toml`) → User Config (`~/.codewhale/config.toml`) → Defaults.
*   **Constitution & Law:** CodeWhale enforces a hierarchy of instructions: Bundled Global Constitution → User-global constitution (`constitution.json`) → Repo-local constitution (`.codewhale/constitution.json`) → `AGENTS.md`. [docs/CONFIGURATION.md:8-30]()
*   **Thinking Mode:** Users configure `reasoning_effort` (off, low, medium, high, max) which maps to specific provider parameters like `max_completion_tokens` or `reasoning_effort` for OpenAI/DeepSeek models. [crates/tui/src/client/chat.rs:81-121](), [config.example.toml:72-82]()
*   **Persistence:** The `config_persistence.rs` module provides helpers like `mutate_config_document` to programmatically update `config.toml` using `toml_edit` to preserve user comments. [crates/tui/src/config_persistence.rs:24-44]()

For details, see [Configuration System](#2.1).

**Sources:** [crates/tui/src/config.rs:1-126](), [docs/CONFIGURATION.md:1-131](), [crates/tui/src/config_persistence.rs:1-153]()

---

### 2.2 Provider Registry & LLM Client
CodeWhale supports a diverse set of providers through a unified client interface. While DeepSeek is the primary target, the `ApiProvider` enum and `ProviderKind` metadata allow the system to handle OpenAI-compatible, Anthropic-compatible, and local backends.

| Provider ID | TOML Table | Wire Protocol | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `deepseek` | `[providers.deepseek]` | `ChatCompletions` | Official DeepSeek API |
| `nvidia-nim` | `[providers.nvidia_nim]` | `ChatCompletions` | Hosted DeepSeek V4 |
| `openrouter` | `[providers.openrouter]` | `ChatCompletions` | Aggregated model access |
| `xiaomi-mimo` | `[providers.xiaomi_mimo]` | `ChatCompletions` | MiMo-V2.5 Omni/TTS models |
| `ollama` / `vllm` | `[providers.ollama]` | `ChatCompletions` | Local self-hosted inference |
| `anthropic` | `[providers.anthropic]` | `AnthropicMessages` | Native Claude models |

The `DeepSeekClient` manages HTTP communication via `reqwest`, including SSE (Server-Sent Events) parsing with backpressure handling and tool name mangling (`to_api_tool_name`) for API compatibility across different provider naming constraints. [crates/tui/src/client.rs:35-49](), [crates/tui/src/client.rs:164-188](), [crates/tui/src/client/chat.rs:159-190]()

For details, see [Provider Registry & LLM Client](#2.2).

**Sources:** [crates/config/src/lib.rs:110-186](), [docs/PROVIDERS.md:1-120](), [crates/tui/src/client.rs:1-180](), [crates/tui/src/config.rs:41-84]()

---

### 2.3 Secrets & Credentials Management
Security is handled by the `codewhale-secrets` crate. API keys are prioritized through a secure retrieval chain, supporting OS keyrings via the `keyring` crate to avoid plain-text storage.

**Workflow:**
1.  **Storage:** Users run `codewhale auth set --provider <id>` to securely store keys. The `__KEYRING__` sentinel in `config.toml` indicates the key is managed by the OS credential store. [crates/tui/src/config.rs:36-39](), [docs/PROVIDERS.md:118-121]()
2.  **Retrieval:** The system probes the `api_key` field in `ProviderConfigToml`, then environment variables (e.g., `DEEPSEEK_API_KEY`, `XIAOMI_MIMO_API_KEY`), and finally the OS keyring. [crates/config/src/lib.rs:60-89](), [docs/PROVIDERS.md:78-107]()
3.  **Audit:** Sensitive actions like credential retrieval or configuration changes are logged via `log_sensitive_event` to provide an audit trail. [crates/tui/src/config.rs:17-18]()

For details, see [Secrets & Credentials Management](#2.3).

**Sources:** [crates/config/src/lib.rs:43-45](), [docs/CONFIGURATION.md:36-60](), [docs/PROVIDERS.md:78-112]()

---

### Code Entity Mapping

The following diagram maps high-level configuration concepts to specific code entities within the `codewhale-config` and `codewhale-tui` crates.

Title: Configuration and Provider Entity Mapping
```mermaid
classDiagram
    class Config {
        +Option~String~ provider
        +Option~String~ default_text_model
        +Option~String~ reasoning_effort
        +deepseek_api_key()
    }
    class ApiProvider {
        <<enumeration>>
        Deepseek
        NvidiaNim
        Openrouter
        XiaomiMimo
        +metadata()
        +default_base_url()
        +env_vars()
    }
    class ProviderConfigToml {
        +Option~String~ api_key
        +Option~String~ base_url
        +Option~u32~ context_window
        +BTreeMap~String, String~ http_headers
    }
    class DeepSeekClient {
        +http_client: Client
        +api_provider: ApiProvider
        +create_message_chat()
        +create_message_stream()
    }
    class ProviderKind {
        <<enumeration>>
        Deepseek
        Openai
        Anthropic
        Custom
    }

    Config --> ApiProvider : "resolves to"
    ApiProvider --> ProviderKind : "maps to core kind"
    Config --> ProviderConfigToml : "deserializes tables into"
    DeepSeekClient --> ApiProvider : "configured with"
    DeepSeekClient --> Config : "reads settings from"
```
**Sources:** [crates/tui/src/config.rs:41-84](), [crates/config/src/lib.rs:60-109](), [crates/tui/src/client.rs:164-178](), [crates/config/src/provider_kind.rs:1-20]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/commands/groups/config/config.rs](crates/tui/src/commands/groups/config/config.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/settings.rs](crates/tui/src/settings.rs)
- [crates/tui/src/tui/app/tests.rs](crates/tui/src/tui/app/tests.rs)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [crates/tui/src/tui/views/mod.rs](crates/tui/src/tui/views/mod.rs)
- [crates/tui/src/tui/widgets/footer.rs](crates/tui/src/tui/widgets/footer.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)

</details>



CodeWhale employs a multi-layered configuration system that resolves settings through a strict hierarchy. This allows for global user preferences, project-specific overrides, and transient CLI flags to coexist while ensuring predictable behavior.

## Configuration Hierarchy

CodeWhale resolves configuration values by traversing five distinct layers. A value defined in a higher-priority layer completely overrides the same key in lower layers.

### Resolution Order (Highest to Lowest)

1.  **CLI Flags**: Explicit arguments passed to the `codewhale-tui` binary, such as `--yolo`, `--config`, or `--workspace` [crates/tui/src/main.rs:161-231]().
2.  **Environment Variables**: Variables like `CODEWHALE_PROVIDER`, `DEEPSEEK_API_KEY`, or `DEEPSEEK_STREAM_OPEN_TIMEOUT_SECS` [docs/CONFIGURATION.md:75-79](), [crates/tui/src/client/chat.rs:30-36]().
3.  **Project Config**: Workspace-local overrides found in `$WORKSPACE/.codewhale/config.toml` [docs/CONFIGURATION.md:114-124](), [crates/tui/src/main.rs:228-230]().
4.  **User Config**: The global user configuration file, typically at `~/.codewhale/config.toml` [docs/CONFIGURATION.md:68-71]().
5.  **Defaults**: Hardcoded internal constants and struct defaults [crates/tui/src/config.rs:37-40](), [crates/config/src/lib.rs:59-107]().

### Configuration Data Flow

The following diagram illustrates how configuration is resolved from various inputs and loaded into the application state.

**Config Resolution Pipeline**
```mermaid
graph TD
    subgraph "Layered Sources"
        A["Cli Struct (clap::Parser)"]
        B["Env Vars (std::env::var)"]
        C["Project Overlay (.codewhale/config.toml)"]
        D["User Config (~/.codewhale/config.toml)"]
        E["Internal Defaults (consts)"]
    end

    F["Config::load()"]
    G["Config Struct"]
    H["App Struct"]
    I["DeepSeekClient / Engine"]

    E --> D
    D --> C
    C --> B
    B --> A
    A --> F
    F --> G
    G --> H
    H --> I
```
Sources: [crates/tui/src/main.rs:161-231](), [docs/CONFIGURATION.md:73-80](), [crates/tui/src/config.rs:1-126]()

---

## Core Data Structures

### The `Config` Struct
The `Config` struct is the primary container for agent-level settings. It is defined in `crates/tui/src/config.rs`.

Key fields include:
*   `provider`: The active provider ID (e.g., `deepseek`, `nvidia-nim`) [crates/tui/src/config.rs:40-84]().
*   `default_text_model`: The model ID to use for completions [crates/tui/src/config.rs:125]().
*   `reasoning_effort`: Controls the chain-of-thought depth [config.example.toml:82]().
*   `max_subagents`: Clamps the number of concurrent sub-agents [crates/tui/src/config.rs:21-27]().

### The `Settings` Struct
Managed in `crates/tui/src/settings.rs`, the `Settings` struct handles persistent user preferences stored in `settings.toml`. This includes features like `auto_compact` and `fancy_animations` [crates/tui/src/settings.rs:1-7]().

### `TuiPrefs`
Stored in `tui.toml`, this struct manages the visual aspects of the interface, such as `theme` and `keybinds` [crates/tui/src/settings.rs:21-60]().

| Field | Purpose | File Reference |
| :--- | :--- | :--- |
| `theme` | UI color palette | [crates/tui/src/settings.rs:53]() |
| `keybinds` | Custom mappings for TUI actions | [crates/tui/src/settings.rs:76-92]() |
| `font_size` | Hint for front-ends; `0` uses terminal default | [crates/tui/src/settings.rs:56]() |

Sources: [crates/tui/src/config.rs:1-126](), [crates/tui/src/settings.rs:1-92]()

---

## Provider Capability Matrix

CodeWhale maps `ApiProvider` variants to specific capabilities and metadata via the shared `codewhale-config` provider registry.

**Provider to Code Entity Mapping**
```mermaid
classDiagram
    class Config {
        +Option~String~ provider
        +Option~String~ api_key
        +Option~String~ base_url
    }
    class ApiProvider {
        <<enumeration>>
        Deepseek
        NvidiaNim
        Openai
        Openrouter
        XiaomiMimo
        Volcengine
        Zai
        Stepfun
        Custom
    }
    class Provider {
        <<interface>>
        +display_name() str
        +default_base_url() str
        +env_vars() str[]
        +wire() WireFormat
    }

    Config --> ApiProvider : "parsed via ApiProvider::parse()"
    ApiProvider ..> Provider : "accesses via metadata()"
```
Sources: [crates/tui/src/config.rs:40-84](), [crates/tui/src/config.rs:138-141](), [crates/config/src/lib.rs:110-186]()

### Provider Defaults Reference
The system uses hardcoded defaults mirrored in `config.example.toml`.

| Provider | Default Base URL | Default Model | Wire Format |
| :--- | :--- | :--- | :--- |
| `deepseek` | `https://api.deepseek.com/beta` | `deepseek-v4-pro` | `ChatCompletions` |
| `nvidia-nim` | `https://integrate.api.nvidia.com/v1` | `deepseek-ai/deepseek-v4-pro` | `ChatCompletions` |
| `xiaomi-mimo` | `https://platform.xiaomimimo.com` | `mimo-v2.5-pro` | `ChatCompletions` |
| `openrouter` | `https://openrouter.ai/api/v1` | `deepseek/deepseek-v4-pro` | `ChatCompletions` |

Sources: [config.example.toml:23-69](), [crates/tui/src/config.rs:182-205](), [crates/config/src/lib.rs:110-186]()

---

## Project-Level Configuration

Repositories define their own rules via the `.codewhale/` directory and instruction files.

### `config.toml` (Overlay)
The project overlay supports top-level fields like `model` and `max_subagents` to standardize environments for contributors [docs/CONFIGURATION.md:125-136]().

### `constitution.json` (Repo Authority)
This file defines the **Repo Law** layer. It specifies the `authority` ranking and `verification_policy` for the agent [docs/CONFIGURATION.md:62-91]().

**Prompt Hierarchy Resolution**
```mermaid
graph BT
    A["Bundled Constitution (base.md)"] --> B["User Constitution (~/constitution.json)"]
    B --> C["Repo Constitution (.codewhale/constitution.json)"]
    C --> D["Project Instructions (AGENTS.md)"]
    D --> E["Current User Request"]
    subgraph "Hierarchy of Law"
        A
        B
        C
        D
        E
    end
```
Sources: [docs/CONFIGURATION.md:103-111](), [docs/CONFIGURATION.md:22-29]()

---

## Configuration Persistence

CodeWhale handles config mutation through a specialized persistence layer to ensure that manual edits (like comments) are not lost during programmatic updates.

*   **Comment Preservation**: When saving `tui.toml` or `config.toml`, the system uses `merge_and_preserve_comments` to maintain user annotations [crates/tui/src/settings.rs:162-168]().
*   **Atomic Writes**: To prevent corruption and secure sensitive data, CodeWhale writes to a temporary file before renaming it to the target location, applying `0o600` permissions on Unix [crates/tui/src/settings.rs:154-173]().

### Interactive Configuration UI
The system supports an interactive editor via `/config`, `/provider`, or `/setup`. The `ProviderPickerView` manages the multi-stage flow for configuring providers, including live API key validation and model selection [crates/tui/src/tui/provider_picker.rs:5-27]().

| Stage | Responsibility | Code Entity |
| :--- | :--- | :--- |
| `List` | Browse available providers | `Stage::List` |
| `KeyEntry` | Securely input credentials | `Stage::KeyEntry` |
| `ModelPick` | Choose model from provider catalog | `Stage::ModelPick` |
| `Confirm` | Final verification before persistence | `Stage::Confirm` |

Sources: [crates/tui/src/tui/provider_picker.rs:61-69](), [crates/tui/src/settings.rs:154-175](), [crates/config/src/lib.rs:21-24]()

---

# Page: Provider Registry & LLM Client

# Provider Registry & LLM Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/assets/models_dev.bundled.json](crates/config/assets/models_dev.bundled.json)
- [crates/config/src/catalog.rs](crates/config/src/catalog.rs)
- [crates/config/src/catalog/tests.rs](crates/config/src/catalog/tests.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/model_reference.rs](crates/config/src/model_reference.rs)
- [crates/config/src/models_dev.rs](crates/config/src/models_dev.rs)
- [crates/config/src/pricing.rs](crates/config/src/pricing.rs)
- [crates/config/src/pricing/tests.rs](crates/config/src/pricing/tests.rs)
- [crates/config/src/route/candidate.rs](crates/config/src/route/candidate.rs)
- [crates/config/src/route/conformance_tests.rs](crates/config/src/route/conformance_tests.rs)
- [crates/config/src/route/mod.rs](crates/config/src/route/mod.rs)
- [crates/config/src/route/offering.rs](crates/config/src/route/offering.rs)
- [crates/config/src/route/resolver.rs](crates/config/src/route/resolver.rs)
- [crates/config/src/route/tests.rs](crates/config/src/route/tests.rs)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/assets/model_catalog.bundled.json](crates/tui/assets/model_catalog.bundled.json)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/anthropic.rs](crates/tui/src/client/anthropic.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/client/responses.rs](crates/tui/src/client/responses.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/core/session.rs](crates/tui/src/core/session.rs)
- [crates/tui/src/core/turn.rs](crates/tui/src/core/turn.rs)
- [crates/tui/src/hooks.rs](crates/tui/src/hooks.rs)
- [crates/tui/src/llm_response_cache.rs](crates/tui/src/llm_response_cache.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/model_catalog.rs](crates/tui/src/model_catalog.rs)
- [crates/tui/src/model_inventory.rs](crates/tui/src/model_inventory.rs)
- [crates/tui/src/model_registry.rs](crates/tui/src/model_registry.rs)
- [crates/tui/src/model_routing.rs](crates/tui/src/model_routing.rs)
- [crates/tui/src/models.rs](crates/tui/src/models.rs)
- [crates/tui/src/models_dev_live.rs](crates/tui/src/models_dev_live.rs)
- [crates/tui/src/pricing.rs](crates/tui/src/pricing.rs)
- [crates/tui/src/provider_lake.rs](crates/tui/src/provider_lake.rs)
- [crates/tui/src/tools/schema_sanitize.rs](crates/tui/src/tools/schema_sanitize.rs)
- [crates/tui/src/tui/auto_router.rs](crates/tui/src/tui/auto_router.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [scripts/check-provider-registry.py](scripts/check-provider-registry.py)
- [web/lib/check-facts.test.ts](web/lib/check-facts.test.ts)
- [web/lib/facts-drift.ts](web/lib/facts-drift.ts)
- [web/scripts/check-facts.mjs](web/scripts/check-facts.mjs)
- [web/scripts/facts-lib.mjs](web/scripts/facts-lib.mjs)

</details>



CodeWhale implements a flexible provider registry and a high-performance LLM client designed for terminal-native agentic workflows. While DeepSeek is the primary focus, the system supports a wide array of hosted and local providers through an OpenAI-compatible abstraction layer and specialized protocol handlers.

## Provider Registry

The provider registry manages the mapping between canonical provider IDs and their respective configurations, including base URLs, authentication requirements, and model naming conventions.

### Supported Providers
The registry includes the following first-class providers:
*   **Hosted:** `deepseek`, `deepseek-anthropic`, `nvidia-nim`, `openai`, `atlascloud`, `wanjie-ark`, `volcengine`, `openrouter`, `xiaomi-mimo`, `novita`, `fireworks`, `siliconflow`, `siliconflow-CN`, `arcee`, `moonshot`, `zai`, `stepfun`, `minimax`, `huggingface`, `together`, `openai-codex`, `anthropic`, `deepinfra`, `sakana`, `longcat`, `meta`, `xai`.
*   **Local/Self-Hosted:** `vllm`, `sglang`, `ollama`.

Sources: [crates/tui/src/config.rs:40-84](), [crates/config/src/lib.rs:110-197](), [docs/PROVIDERS.md:29-36]()

### Provider Selection Mechanism
Provider selection is resolved through a hierarchy of sources:
1.  **CLI Flag:** `codewhale --provider <id>` [crates/cli/src/lib.rs:136-136]() (via `Cli` command parsing)
2.  **TUI Command:** `/provider <id>` or the provider picker modal [crates/tui/src/tui/provider_picker.rs:88-111]()
3.  **Environment Variables:** `CODEWHALE_PROVIDER` or legacy `DEEPSEEK_PROVIDER` [docs/PROVIDERS.md:41-42]()
4.  **Configuration File:** `provider = "<id>"` in `config.toml` [config.example.toml:24-24](), [docs/PROVIDERS.md:43-43]()

### Model Resolution and Capabilities
The system distinguishes between **Logical Model IDs** (e.g., `deepseek-v4-pro`) and **Wire Model IDs** (e.g., `deepseek-ai/DeepSeek-V4-Pro`). The `ModelRegistry` maintains metadata for these mappings.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Tool Use** | Whether the model supports function calling | `supports_tools` [crates/agent/src/lib.rs:36-36]() |
| **Reasoning** | Support for extended chain-of-thought/thinking | `supports_reasoning` [crates/agent/src/lib.rs:38-38]() |
| **Protocol** | The wire format used (OpenAI, Anthropic, etc.) | `WireFormat` [crates/config/src/provider.rs:53-53]() |

Sources: [crates/agent/src/lib.rs:28-39](), [crates/tui/src/models.rs:24-137](), [docs/PROVIDERS.md:78-112]()

## DeepSeekClient: The Core LLM Client

The `DeepSeekClient` [crates/tui/src/client.rs:164-177]() is the primary HTTP client responsible for LLM communication. It wraps `reqwest::Client` and implements logic for streaming, retries, and rate limiting.

### Implementation Architecture

The client handles the translation between CodeWhale's internal `MessageRequest` [crates/tui/src/models.rs:25-49]() and provider-specific JSON payloads.

Title: DeepSeekClient Request Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Tool Output"]
    end

    subgraph "Code Entity Space"
        Engine["Engine (Turn Loop)"]
        Req["MessageRequest"]
        DSClient["DeepSeekClient"]
        WireReq["JSON Payload (Chat Completions)"]
        
        UserPrompt --> Engine
        Engine --> Req
        Req --> DSClient
        DSClient -->|"build_chat_messages_for_request_and_provider"| WireReq
        WireReq -->|"POST /chat/completions"| ProviderAPI["Provider API (HTTP/SSE)"]
    end
```
Sources: [crates/tui/src/client.rs:164-177](), [crates/tui/src/client/chat.rs:159-181]()

### Key Features

#### 1. Byte-Stable Payloads & Schema Sanitization
To ensure consistent behavior and prefix-cache hits, the client ensures that JSON payloads are byte-stable. Furthermore, it performs schema sanitization for tool definitions.
*   **Kimi/Moonshot Sanitization:** Stricter JSON Schema requirements for `anyOf` / `oneOf` items inside `parameters`. [crates/tui/src/client/chat.rs:186-193]()
*   **DeepSeek Reasoning:** Translates `reasoning_effort` into provider-specific fields. [crates/tui/src/models.rs:39-42]()
*   **Minimax Reasoning:** Mirrors `reasoning_content` to `reasoning_details` for compatibility. [crates/tui/src/client/chat.rs:123-146]()

#### 2. Streaming & SSE Backpressure
The client uses Server-Sent Events (SSE) for real-time streaming. It implements a backpressure mechanism to prevent the UI from being overwhelmed.
*   **Backpressure Watermark:** 1 MB [crates/tui/src/client.rs:192-192]()
*   **Sleep Interval:** 10ms [crates/tui/src/client.rs:193-193]()
*   **Idle Timeout:** Configurable via `DEEPSEEK_STREAM_OPEN_TIMEOUT_SECS` (default 45s). [crates/tui/src/client/chat.rs:24-44]()

#### 3. Prefix-Cache Stability
The client optimizes for DeepSeek's prefix cache by injecting `cache_control` blocks in system prompts and tool definitions.
*   **System Cache:** Managed via `SystemBlock` [crates/tui/src/models.rs:61-67]()
*   **Tool Cache:** Handled during tool definition conversion [crates/tui/src/models.rs:172-172]()

Title: Prefix-Cache Stability Management
```mermaid
graph TD
    subgraph "Code Entity Space"
        SystemPrompt["SystemPrompt (Blocks)"]
        CacheControl["CacheControl (type: ephemeral)"]
        DSClient["DeepSeekClient"]
        MessageRequest["MessageRequest"]
        APIRequest["API Request Payload"]

        SystemPrompt --> DSClient
        CacheControl --> SystemPrompt
        DSClient -->|"injects cache_control"| APIRequest
        MessageRequest --> DSClient
    end

    subgraph "Natural Language Space"
        CacheHit["Cache Hit (Fast Response)"]
        CacheMiss["Cache Miss (Slower Response)"]

        APIRequest -- "Valid Prefix" --> CacheHit
        APIRequest -- "New Context" --> CacheMiss
    end
```
Sources: [crates/tui/src/models.rs:51-67](), [crates/tui/src/client/chat.rs:159-181]()

#### 4. Token Bucket Rate Limiting
A client-side `TokenBucket` [crates/tui/src/client.rs:172-172]() rate limiter prevents 429 errors by throttling requests.
*   **Default RPS:** 8.0 [crates/tui/src/client.rs:182-182]()
*   **Default Burst:** 16.0 [crates/tui/src/client.rs:183-183]()

#### 5. Tool Name Sanitization
Since some providers have strict regex requirements for tool names (e.g., alphanumeric and underscores only), the client performs transparent hex-encoding.
*   `to_api_tool_name`: Encodes `-` to `--` and other symbols to `-xHHHHHH-`. [crates/tui/src/client.rs:35-49]()
*   `from_api_tool_name`: Decodes provider responses back to original tool names. [crates/tui/src/client.rs:51-99]()

## FIM (Fill-In-The-Middle) Completion

CodeWhale supports FIM completion, primarily for DeepSeek's beta endpoint.
*   **Mechanism:** DeepSeek documents `/chat/completions` as the primary endpoint, but the client supports specialized routing for different provider needs. [crates/tui/src/client.rs:1-5]()
*   **Prefix-Cache Reuse:** The system is designed to maximize prefix-cache hits by maintaining stable prompt structures across turns. [crates/tui/src/models.rs:7-16]()

## Connection Health & Retries

The client tracks `ConnectionHealth` [crates/tui/src/client.rs:196-203]() to handle transient network issues.

Title: Connection Health State Machine
```mermaid
stateDiagram-v2
    [*] --> Healthy
    Healthy --> Degraded : "consecutive_failures >= 2" [crates/tui/src/client.rs:179-179]
    Degraded --> Recovering : "RECOVERY_PROBE_COOLDOWN (15s)" [crates/tui/src/client.rs:180-180]
    Recovering --> Healthy : "Success"
    Recovering --> Degraded : "Failure"
```
Sources: [crates/tui/src/client.rs:179-203]()

The `with_retry` logic performs exponential backoff on 5xx errors and 429s, respecting the `Retry-After` header. [crates/tui/src/llm_client.rs:27-29]()

## Xiaomi MiMo Specifics
The Xiaomi MiMo provider requires special handling for speech synthesis (TTS) and token limits:
*   **Token Limit:** Maps `max_tokens` to `max_completion_tokens`. [crates/tui/src/client/chat.rs:63-79]()
*   **TTS Support:** Implements `SpeechSynthesisRequest` [crates/tui/src/client.rs:143-150]() for models like `mimo-v2.5-tts`.

Sources: [crates/tui/src/client.rs:143-160](), [crates/tui/src/client/chat.rs:63-79]()

---

# Page: Secrets & Credentials Management

# Secrets & Credentials Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/secrets/Cargo.toml](crates/secrets/Cargo.toml)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [scripts/tencent-lighthouse/bootstrap-ubuntu.sh](scripts/tencent-lighthouse/bootstrap-ubuntu.sh)

</details>



CodeWhale implements a multi-tiered system for managing sensitive API credentials across various LLM providers. The architecture prioritizes security by leveraging OS-native keyrings where available, while providing robust fallbacks to file-based storage and environment variables for cross-platform compatibility and headless environments.

## Architecture & Data Flow

The `codewhale-secrets` crate provides the core abstraction for credential management. It defines the `KeyringStore` trait [crates/secrets/src/lib.rs:63-88](), which allows the system to switch between different storage backends based on environment configuration.

### Credential Resolution Hierarchy
When a provider requires an API key, the system resolves it in the following order of precedence:
1.  **Direct CLI Overrides**: Keys passed via the `--api-key` flag [crates/cli/src/lib.rs:156-156]().
2.  **Configuration File**: Explicit `api_key` entries in the `ProviderConfigToml` resolution within the `ProvidersToml` structure [crates/config/src/lib.rs:60-89](), [crates/config/src/lib.rs:110-186]().
3.  **Secret Store**: Values retrieved from the active `KeyringStore` (OS Keyring or File-based) via `Secrets::resolve` [crates/secrets/src/lib.rs:8-11]().
4.  **Environment Variables**: Provider-specific variables (e.g., `DEEPSEEK_API_KEY`, `NVIDIA_API_KEY`) checked as a fallback [crates/config/src/provider.rs:143-151](), [crates/secrets/src/lib.rs:8-11]().

### Secret Store Resolution Flow
The following diagram illustrates how the resolution logic interacts with various backends and fallbacks, mapping the internal logic to code entities.

**Diagram: Secret Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "API Key Source"
    end

    subgraph "Code Entity Space"
        "User Command" --> "codewhale_cli::Cli"["codewhale_cli::Cli"]
        "codewhale_cli::Cli" --> "codewhale_secrets::Secrets::resolve"["codewhale_secrets::Secrets::resolve"]
        
        "codewhale_secrets::Secrets::resolve" --> "KeyringStore::get"["KeyringStore::get"]
        
        "KeyringStore::get" -- "Backend: system" --> "DefaultKeyringStore"["DefaultKeyringStore"]
        "KeyringStore::get" -- "Backend: file" --> "FileKeyringStore"["FileKeyringStore"]
        
        "DefaultKeyringStore" --> "keyring_crate"["keyring::Entry"]
        "FileKeyringStore" --> "SecretFile"["~/.codewhale/secrets/ (JSON)"]
        
        "KeyringStore::get" -- "Not Found" --> "std::env::var"["std::env::var"]
    end
```
Sources: [crates/secrets/src/lib.rs:1-11](), [crates/cli/src/lib.rs:126-186](), [crates/secrets/src/lib.rs:141-142]()

---

## Storage Backends

CodeWhale supports three primary `KeyringStore` implementations [crates/secrets/src/lib.rs:55-62]():

| Backend | Implementation | Platform Support | Notes |
| :--- | :--- | :--- | :--- |
| **System Keyring** | `DefaultKeyringStore` [crates/secrets/src/lib.rs:103-107]() | macOS, Windows, Linux | Uses `keyring` crate. Service name is `deepseek` for legacy compatibility [crates/secrets/src/lib.rs:25](). |
| **File-based** | `FileKeyringStore` [crates/secrets/src/lib.rs:3-4]() | All | Stores JSON in `~/.codewhale/secrets/`. Checks for `0600` permissions [crates/secrets/src/lib.rs:46-52](). |
| **In-Memory** | `InMemoryKeyringStore` [crates/secrets/src/lib.rs:5-6]() | N/A | Used exclusively for unit and integration testing. |

### Configuration
The backend is selected via the `CODEWHALE_SECRET_BACKEND` (or legacy `DEEPSEEK_SECRET_BACKEND`) environment variable [crates/secrets/src/lib.rs:28-30](). Valid values are `file`, `system`, or `keyring`. The `DefaultKeyringStore::probe` function is used to verify backend availability [crates/secrets/src/lib.rs:126-173]().

---

## Interactive Auth & Provider Management

The TUI provides a specialized `ProviderPickerView` [crates/tui/src/tui/provider_picker.rs:88-111]() to manage credentials interactively. This view handles both the selection of LLM providers and the secure entry of missing API keys.

### Key Entry Workflow
1.  **List State**: Displays available providers and their `ProviderAuthStatus` (e.g., `Configured`, `Missing`, `Local`, `OAuthReady`) [crates/tui/src/tui/provider_picker.rs:147-155]().
2.  **Key Entry State**: If a provider lacks a key, the modal transitions to a masked input box pre-filled with the provider's canonical env-var name as a hint [crates/tui/src/tui/provider_picker.rs:12-14]().
3.  **Persistence**: Upon submission, the UI handler triggers `ViewEvent::ProviderPickerApiKeySubmitted`, which leads to `ViewEvent::ProviderPickerSetupConfirmed` for persistence [crates/tui/src/tui/provider_picker.rs:14-21]().

**Diagram: Provider Picker State Machine**
```mermaid
stateDiagram-v2
    [*] --> List : "Open /provider"
    List --> List : "Navigation"
    List --> KeyEntry : "Enter (if AuthStatus::Missing)" [crates/tui/src/tui/provider_picker.rs:10-11]
    List --> [*] : "Esc"
    
    KeyEntry --> List : "Esc (Cancel)"
    KeyEntry --> ModelPick : "Enter (Submit & Validate)" [crates/tui/src/tui/provider_picker.rs:17-18]
    ModelPick --> Confirm : "Select Model" [crates/tui/src/tui/provider_picker.rs:19-21]
    Confirm --> Applied : "Enter (Persist)" [crates/tui/src/tui/provider_picker.rs:19-21]
    
    state Applied {
        "KeyringStore::set" --> "ViewEvent::ProviderPickerSetupConfirmed"
    }
    Applied --> [*]
```
Sources: [crates/tui/src/tui/provider_picker.rs:61-69](), [crates/tui/src/tui/provider_picker.rs:147-155](), [crates/tui/src/tui/provider_picker.rs:7-21]()

---

## Configuration Persistence & Audit

While API keys are stored in the `KeyringStore`, non-sensitive user preferences and provider settings (like `base_url` or `model` overrides) are stored in TOML files.

*   **Global Settings**: `~/.codewhale/settings.toml` stores persistent user preferences.
*   **Provider Config**: The `[providers.<name>]` table in `config.toml` stores endpoint details but is designed to avoid storing raw secrets where possible [crates/tui/src/tui/provider_picker.rs:22-24]().
*   **Audit Logging**: Sensitive credential actions, such as updating an API key, trigger the `log_sensitive_event` function to record the action in the audit log [crates/tui/src/config.rs:17-17]().

The `codewhale auth` command (accessible via the CLI) provides a non-interactive way to manage these credentials by calling the underlying `Secrets` store directly [crates/cli/src/lib.rs:25]().

Sources: [crates/tui/src/tui/provider_picker.rs:22-25](), [crates/cli/src/lib.rs:25](), [crates/secrets/src/lib.rs:73-74](), [crates/tui/src/config.rs:17-17]()

---

# Page: Core Engine & Turn Loop

# Core Engine & Turn Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)

</details>



The **Core Engine** is the central orchestrator of CodeWhale, responsible for managing the lifecycle of LLM interactions, tool execution, and state persistence. It operates as a background task that communicates with the TUI or HTTP API via asynchronous channels, ensuring the interface remains responsive during long-running model "thinking" or tool execution phases [crates/tui/src/core/engine.rs:1-8]().

### System Architecture

The engine bridges the gap between **Natural Language Space** (user prompts, model reasoning) and **Code Entity Space** (files, shell commands, LSP diagnostics).

#### High-Level Component Flow
The following diagram illustrates how the `Engine` coordinates between the user and the underlying system resources.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        LLM["LlmClient (DeepSeek/NIM/etc)"]
    end

    subgraph "Core Engine Space"
        EH["EngineHandle"]
        Engine["Engine Loop (spawn_engine)"]
        TC["TurnContext"]
        SM["Session / WorkingSet"]
    end

    subgraph "Code Entity Space"
        TR["ToolRegistry"]
        LSP["LspManager"]
        FS["File System"]
        Proc["SharedShellManager"]
    end

    User -->|Op::SendMessage| EH
    EH -->|mpsc| Engine
    Engine <-->|MessageRequest| LLM
    Engine -->|handle_deepseek_turn| TC
    TC -->|call| TR
    TR -->|exec| FS
    TR -->|exec| Proc
    Engine -->|post-edit hooks| LSP
    LSP -.->|diagnostics| SM
    SM -.->|context| Engine
```
Sources: [crates/tui/src/core/engine.rs:1-8](), [crates/tui/src/core/engine/turn_loop.rs:196-200](), [crates/tui/src/core/ops.rs:80-124](), [crates/tui/src/runtime_threads.rs:31-31]()

---

### Core Subsystems

The engine's functionality is partitioned into several specialized subsystems that handle the complexities of long-running agentic workflows.

#### 1. Engine Lifecycle & Event System
The `Engine` is initialized via `spawn_engine`, which returns an `EngineHandle` [crates/tui/src/runtime_threads.rs:31-31](). This handle allows the UI to send operations (`Op`) [crates/tui/src/core/ops.rs:80-124]() such as sending messages, canceling tasks, or "steering" the model mid-turn via `rx_steer` [crates/tui/src/core/engine/turn_loop.rs:240-250](). The engine emits `Event` variants [crates/tui/src/core/events.rs:32-32]() to provide real-time updates on message deltas, tool progress, and turn completion.

For details, see [Engine Lifecycle & Event System](#3.1).

#### 2. Turn Loop & Tool Execution
The `handle_deepseek_turn` [crates/tui/src/core/engine/turn_loop.rs:196-200]() function is the primary state machine. It manages the iterative process of:
1. Constructing the model request with current context and tools [crates/tui/src/core/engine/turn_loop.rs:1-6]().
2. Streaming the response with transparent retries for transient disconnects [crates/tui/src/core/engine/turn_loop.rs:1-6]().
3. Parsing and executing tool calls, including built-in advanced tools like `tool_search` [crates/tui/src/core/engine/tool_catalog.rs:28-29]() and `multi_tool_use.parallel` [crates/tui/src/core/engine/tool_catalog.rs:23-23]().
4. Resuming turns based on sub-agent completions [crates/tui/src/core/engine/turn_loop.rs:204-214]().

For details, see [Turn Loop & Tool Execution](#3.2).

#### 3. Session & Thread Persistence
CodeWhale uses a durable runtime based on `RuntimeThreadManager`. This system persists `ThreadRecord` [crates/tui/src/runtime_threads.rs:196-220](), `TurnRecord` [crates/tui/src/runtime_threads.rs:223-248](), and `TurnItemRecord` [crates/tui/src/runtime_threads.rs:251-274]() into a flat-file database structure. This allows for session recovery, forking threads, and detailed usage aggregation across multiple turns. It supports schema versioning to prevent silent mis-replays [crates/tui/src/runtime_threads.rs:130-130]().

For details, see [Session & Thread Persistence](#3.3).

#### 4. Context Management & Compaction
To stay within model token limits, the engine employs logic to track and summarize context. It monitors token usage and triggers compaction when thresholds are met, using `effective_max_output_tokens` [crates/tui/src/core/engine/context.rs:43-60]() to calculate budgets. It also handles surgical message removal via the purge system [crates/tui/src/core/engine.rs:42-42]() and manages tool output truncation to prevent context overflow [crates/tui/src/core/engine/context.rs:86-101]().

For details, see [Context Management & Compaction](#3.4).

---

### Engine State Mapping

The following diagram maps internal engine state structures to the code entities they manage within the workspace.

```mermaid
classDiagram
    class Engine {
        +Session session
        +LlmClient deepseek_client
        +SharedSubAgentManager subagent_manager
        +handle_deepseek_turn()
    }
    class Session {
        +Vec~Message~ messages
        +WorkingSet working_set
        +PathBuf workspace
    }
    class ThreadRecord {
        +String id
        +String model
        +PathBuf workspace
        +u32 schema_version
    }
    class ToolRegistry {
        +Vec~Tool~ tool_catalog
        +RuntimeToolServices services
    }

    Engine *-- Session : [crates/tui/src/core/engine.rs:73-73]()
    Engine *-- ThreadRecord : [crates/tui/src/runtime_threads.rs:196-220]()
    Engine *-- ToolRegistry : [crates/tui/src/core/engine.rs:60-60]()
```
Sources: [crates/tui/src/core/engine.rs:1-73](), [crates/tui/src/runtime_threads.rs:196-220](), [crates/tui/src/core/engine/turn_loop.rs:196-200]()

### Key Data Structures

| Struct | Purpose | File Reference |
| :--- | :--- | :--- |
| `Engine` | Main background coordinator and state owner. | [crates/tui/src/core/engine.rs:1-73]() |
| `Op` | Operations submitted to the engine (e.g., `SendMessage`). | [crates/tui/src/core/ops.rs:80-124]() |
| `ThreadRecord` | Persisted metadata for a conversation thread. | [crates/tui/src/runtime_threads.rs:196-220]() |
| `StructuredState` | Snapshot of parent state for forked sub-agents. | [crates/tui/src/core/engine.rs:80-88]() |
| `EngineEvent` | Events emitted by the engine to update the UI. | [crates/tui/src/core/events.rs:32-32]() |
| `TurnItemRecord` | Individual message or tool call record in a turn. | [crates/tui/src/runtime_threads.rs:251-274]() |
| `RuntimeThreadManager` | Manages durable thread lifecycle and persistence. | [crates/tui/src/runtime_threads.rs:1-10]() |

Sources: [crates/tui/src/core/engine.rs:1-88](), [crates/tui/src/runtime_threads.rs:1-274](), [crates/tui/src/core/ops.rs:80-124]()

---

# Page: Engine Lifecycle & Event System

# Engine Lifecycle & Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/approval.rs](crates/tui/src/core/engine/approval.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/dispatch.rs](crates/tui/src/core/engine/dispatch.rs)
- [crates/tui/src/core/engine/handle.rs](crates/tui/src/core/engine/handle.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/tools/arg_repair.rs](crates/tui/src/tools/arg_repair.rs)
- [crates/tui/tests/features/tool_lifecycle.feature](crates/tui/tests/features/tool_lifecycle.feature)
- [crates/tui/tests/tool_lifecycle_acceptance.rs](crates/tui/tests/tool_lifecycle_acceptance.rs)

</details>



The Engine is the central orchestration component of CodeWhale, responsible for managing the lifecycle of AI turns, streaming responses, and tool execution. It operates as a background task to ensure the User Interface (TUI) or HTTP API remains responsive during long-running LLM operations [crates/tui/src/core/engine.rs:3-8]().

## Architecture Overview

The system uses an actor-like pattern where the `Engine` struct maintains internal state, while an `EngineHandle` provides a thread-safe interface for external components to submit operations and receive events [crates/tui/src/core/engine/handle.rs:1-10]().

### Engine Communication Flow
The Engine communicates with consumers (TUI/API) via three primary async channels:
1.  **Operation Channel (`Op`)**: Inbound commands from the UI to the engine [crates/tui/src/core/ops.rs:79-80]().
2.  **Event Channel (`Event`)**: Outbound real-time updates from the engine to the UI [crates/tui/src/core/events.rs:26-27]().
3.  **Specialized Channels**: Back-channels for mid-turn user interventions (`tx_steer`), tool approvals (`tx_approval`), and user input responses (`tx_user_input`) [crates/tui/src/core/engine/handle.rs:83-140]().

Title: "Natural Language to Code Entity Space: Engine Communication"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User sends a message"]
        EngineUpdate["Engine sends text delta"]
        UserIntervention["User cancels or steers mid-turn"]
    end

    subgraph "Code Entity Space"
        UserAction -->|triggers| OpSendMessage["Op::SendMessage"]
        OpSendMessage -->|sent via| EngineHandleSend["EngineHandle::send()"]
        
        EngineUpdate -->|represented as| EventMessageDelta["Event::MessageDelta"]
        EventMessageDelta -->|received by| AppState["tui::app::App"]
        
        UserIntervention -->|uses| CancellationToken["tokio_util::sync::CancellationToken"]
        UserIntervention -->|uses| SteerChannel["EngineHandle::steer()"]
    end
```
Sources: [crates/tui/src/core/ops.rs:80-124](), [crates/tui/src/core/events.rs:36-40](), [crates/tui/src/core/engine/handle.rs:16-21](), [crates/tui/src/core/engine/handle.rs:137-140]()

## The Engine Lifecycle

### 1. Spawning
The engine is initialized via `spawn_engine`, which sets up the necessary channels and moves the `Engine` into a `tokio` background task [crates/tui/src/runtime_threads.rs:31](). This function returns an `EngineHandle` which contains clones of the transmission ends for operations and the cancellation token [crates/tui/src/core/engine/handle.rs:16-52]().

### 2. The Main Loop
The `Engine` struct processes the `rx_op` channel for new `Op` variants. Key operations include:
*   `SendMessage`: Initiates a new AI turn with configuration for tools, modes, and model routing [crates/tui/src/core/ops.rs:82-124]().
*   `RunShellCommand`: Executes a local shell command without a model turn [crates/tui/src/core/ops.rs:129-136]().
*   `GetSessionSnapshot`: Retrieves the current state via a oneshot channel for persistence [crates/tui/src/core/ops.rs:21-29]().
*   `SetModel`: Updates the active model and refreshes prompt context [crates/tui/src/core/ops.rs:182-186]().

### 3. The Turn Loop
When a message is sent, the engine enters the streaming turn loop (orchestrated in `handle_deepseek_turn`). This is a state machine that manages:
*   **Request Construction**: Assembling system prompts and managing message history [crates/tui/src/core/engine/turn_loop.rs:1-6]().
*   **Streaming**: Handling SSE (Server-Sent Events) deltas for text and thinking blocks via the `LlmClient` [crates/tui/src/core/events.rs:28-65]().
*   **Tool Execution**: Detecting, parsing, and running tool calls, supporting both serial and parallel execution batches [crates/tui/src/core/engine/dispatch.rs:56-59]().

Sources: [crates/tui/src/core/engine.rs:1-50](), [crates/tui/src/core/ops.rs:80-200](), [crates/tui/src/core/engine/dispatch.rs:1-16](), [crates/tui/src/core/engine/turn_loop.rs:1-6]()

## Event System & Streaming

The `Event` enum represents every granular update the engine produces. This allows the TUI to render animations, partial text deltas, and tool progress in real-time.

| Event Variant | Description |
| :--- | :--- |
| `MessageDelta` | Incremental text content for the assistant's response [crates/tui/src/core/events.rs:36-40](). |
| `ThinkingDelta` | Incremental reasoning content (e.g., DeepSeek-R1 thinking) [crates/tui/src/core/events.rs:55-59](). |
| `ToolCallStarted` | Notifies the UI that a tool (e.g., `read_file`) has been invoked [crates/tui/src/core/events.rs:69-73](). |
| `ApprovalRequired` | Blocks the engine until the user approves a sensitive tool call [crates/tui/src/core/events.rs:220-234](). |
| `TurnComplete` | Signals the end of a multi-step agent turn, including token usage [crates/tui/src/core/events.rs:87-95](). |
| `SubAgentMailbox` | Structured mailbox envelope for child worker events [crates/tui/src/core/events.rs:183-186](). |

Title: "Natural Language to Code Entity Space: Turn Lifecycle"
```mermaid
sequenceDiagram
    participant UI as "TUI/API (App)"
    participant E as "Engine (handle_deepseek_turn)"
    participant L as "LlmClient (DeepSeekClient)"

    Note over UI, L: "Natural Language: User sends a prompt"
    UI->>E: Op::SendMessage
    E->>UI: Event::TurnStarted
    
    Note over E, L: "Natural Language: LLM generates reasoning"
    E->>L: stream_chat()
    L-->>E: Delta::Reasoning
    E->>UI: Event::ThinkingDelta
    
    Note over E, L: "Natural Language: LLM calls a tool"
    L-->>E: Delta::ToolCall
    E->>UI: Event::ToolCallStarted
    E->>UI: Event::ApprovalRequired
    UI->>E: Op::ApproveToolCall (via EngineHandle)
    
    Note over UI, E: "Natural Language: Turn finishes"
    E->>UI: Event::TurnComplete
```
Sources: [crates/tui/src/core/events.rs:26-260](), [crates/tui/src/core/ops.rs:82-124](), [crates/tui/src/core/engine/handle.rs:83-88]()

## Interaction Mechanisms

### Steer & Cancel Interface
*   **Cancellation**: The `EngineHandle` holds a `CancellationToken`. Calling `.cancel()` triggers an immediate abort of the current LLM request and tool execution [crates/tui/src/core/engine/handle.rs:36-52]().
*   **Steering**: Users can "steer" the agent mid-turn by sending text to `tx_steer`. This allows injecting user input into an in-flight turn to redirect the model [crates/tui/src/core/engine/handle.rs:137-140]().

### Tool Approval & User Input
*   **Approvals**: For sensitive tools (e.g., `rlm_eval`), the engine emits `ApprovalRequired` and waits for a response on `tx_approval` via `await_tool_approval` [crates/tui/src/core/engine/approval.rs:71-107]().
*   **User Input**: Tools can request interactive user input via `UserInputRequired`. The engine waits for a response on `tx_user_input` via `await_user_input` [crates/tui/src/core/engine/approval.rs:109-171]().

### Context Management
The engine monitors context window usage and triggers maintenance:
*   **Compaction**: Triggers `compact_messages_safe` to reduce message history when thresholds are hit [crates/tui/src/core/engine.rs:27-29]().
*   **Purging**: Supports surgical removal of messages via `run_purge` [crates/tui/src/core/engine.rs:42]().
*   **Effective Limits**: Dynamically calculates `effective_max_output_tokens` based on the model and provider limits [crates/tui/src/core/engine/context.rs:43-60]().

Sources: [crates/tui/src/core/engine/handle.rs:16-163](), [crates/tui/src/core/engine/context.rs:22-81](), [crates/tui/src/core/events.rs:102-156](), [crates/tui/src/core/engine/approval.rs:1-171]()

---

# Page: Turn Loop & Tool Execution

# Turn Loop & Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/streaming.rs](crates/tui/src/core/engine/streaming.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_execution.rs](crates/tui/src/core/engine/tool_execution.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/tui/frame_rate_limiter.rs](crates/tui/src/tui/frame_rate_limiter.rs)
- [crates/tui/src/tui/onboarding/mod.rs](crates/tui/src/tui/onboarding/mod.rs)
- [crates/tui/src/tui/onboarding/welcome.rs](crates/tui/src/tui/onboarding/welcome.rs)
- [crates/tui/src/tui/setup/model_draft.rs](crates/tui/src/tui/setup/model_draft.rs)
- [crates/tui/src/tui/streaming/chunking.rs](crates/tui/src/tui/streaming/chunking.rs)
- [crates/tui/src/tui/streaming/commit_tick.rs](crates/tui/src/tui/streaming/commit_tick.rs)
- [crates/tui/src/tui/streaming/mod.rs](crates/tui/src/tui/streaming/mod.rs)
- [docs/evidence/v0867-constitution-setup-current-build-evidence.md](docs/evidence/v0867-constitution-setup-current-build-evidence.md)
- [docs/evidence/v0867-constitution-setup-qa-matrix.md](docs/evidence/v0867-constitution-setup-qa-matrix.md)
- [docs/evidence/v0867-guided-constitution-examples.md](docs/evidence/v0867-guided-constitution-examples.md)
- [scripts/v0867-setup-qa.sh](scripts/v0867-setup-qa.sh)

</details>



The `handle_deepseek_turn` function is the core state machine of the CodeWhale Engine. It orchestrates the lifecycle of a single model interaction, from context preparation and streaming to multi-step tool execution, LSP post-edit hooks, and context compaction.

## The Turn Loop State Machine

The turn loop is implemented as an async loop within `handle_deepseek_turn` [crates/tui/src/core/engine/turn_loop.rs:196-220](). It manages the transition between Natural Language Space (reasoning/text) and Code Entity Space (tool calls/file edits).

### Pre-flight & Context Management
Before each request to the LLM, the engine performs several maintenance tasks:
1.  **Steer Injection**: Checks the `rx_steer` channel for user input and appends it to the session [crates/tui/src/core/engine/turn_loop.rs:204-213]().
2.  **System Prompt Refresh**: Re-composes the system prompt via `refresh_system_prompt` to include latest session states like checklist progress or sub-agent snapshots [crates/tui/src/core/engine/turn_loop.rs:204-204]().
3.  **Context Compaction & Recovery**: If the history exceeds thresholds, the engine manages compaction. It also tracks `MAX_CONTEXT_RECOVERY_ATTEMPTS` to handle 400 errors from providers with tight limits [crates/tui/src/core/engine/context.rs:85-85]().
4.  **Tool Catalog Construction**: Prepares the tools available to the model based on the current `AppMode` and provider-specific capabilities using `build_model_tool_catalog_with_surface` [crates/tui/src/core/engine/tool_catalog.rs:191-192]().

### Request & Streaming with Transparent Retry
The engine uses `LlmClient` to initiate a streaming request. To handle transient network failures or host sleep during long "thinking" turns, it implements a transparent retry mechanism.
*   **Transparent Retry**: If a stream dies mid-transfer without yielding tool calls or text, the engine re-issues the identical request [crates/tui/src/core/engine/streaming.rs:63-69]().
*   **Sleep Detection**: The engine compares monotonic `Instant` with `SystemTime` to detect if the host machine was suspended during a turn via `sleep_gap_detected`, triggering a silent resume [crates/tui/src/core/engine/streaming.rs:81-88]().
*   **Guardrails**: The engine enforces `STREAM_MAX_CONTENT_BYTES` (10MB) and `STREAM_MAX_DURATION_SECS` (30 minutes) to prevent runaway streams [crates/tui/src/core/engine/streaming.rs:28-40]().

### Loop Guard & Error Degradation
To prevent infinite loops where the model repeatedly calls the same tool with identical arguments, the engine utilizes a loop guard. Additionally, `tool_error_degradation_runtime_hint` detects consecutive failures (threshold of 2) and injects a hint into the prompt to suggest alternate strategies or tools [crates/tui/src/core/engine/turn_loop.rs:13-14](), [crates/tui/src/core/engine/turn_loop.rs:46-87]().

**Sources:** [crates/tui/src/core/engine/turn_loop.rs:1-264](), [crates/tui/src/core/engine/context.rs:43-85](), [crates/tui/src/core/engine/tool_catalog.rs:191-200](), [crates/tui/src/core/engine/streaming.rs:63-88]()

---

## Tool Execution Flow

CodeWhale supports both serial and parallel tool execution. The decision is driven by the model's response and the capabilities defined in the `ToolRegistry`.

### Parallel vs. Serial Execution
When the model emits multiple tool calls in a single turn, the engine evaluates if they can run concurrently:
*   **Parallel**: Tools that can be safely batched are executed using `FuturesUnordered` for maximum throughput [crates/tui/src/core/engine/tool_execution.rs:165-175]().
*   **Serial**: Tools that mutate state, have dependencies, or require interactive terminal access are executed sequentially.

### Interactive Terminal Guard
For tools requiring raw TTY access (e.g., `exec_shell` with interactive flags), the `InteractiveTerminalGuard` is used [crates/tui/src/core/engine/tool_execution.rs:41-43](). It sends `Event::PauseEvents` to the TUI to release the terminal, waits for an acknowledgement (`ack`) [crates/tui/src/core/engine/tool_execution.rs:57-60](), and ensures `Event::ResumeEvents` is sent upon tool completion or cancellation via its `Drop` implementation [crates/tui/src/core/engine/tool_execution.rs:86-126]().

### Spillover & Large Output Routing
When a tool produces large output, the engine applies context limits defined in `ToolResultContextLimits`:
1.  **Summarization**: Noisy tools like `exec_shell` or `web_search` are summarized or truncated with head/tail snippets if they exceed soft limits (e.g., 2,000 chars) [crates/tui/src/core/engine/context.rs:89-89](), [crates/tui/src/core/engine/context.rs:122-144]().
2.  **Large Context Scaling**: For models with context windows > 500k tokens (`LARGE_CONTEXT_WINDOW_TOKENS`), limits are relaxed to 48,000 chars for hard caps [crates/tui/src/core/engine/context.rs:93-99]().
3.  **Metadata Summary**: The engine extracts concise summaries from tool metadata (e.g., `stdout_summary`) before falling back to raw output truncation [crates/tui/src/core/engine/context.rs:163-170]().

**Sources:** [crates/tui/src/core/engine/tool_execution.rs:41-175](), [crates/tui/src/core/engine/context.rs:85-170](), [crates/tui/src/core/engine/turn_loop.rs:146-162]()

---

## LSP Hooks & Outcome

### LSP Post-edit Hooks
After a tool modifies the filesystem, the engine triggers LSP diagnostics via `LspManager`. These diagnostics are injected back into the conversation as synthetic user messages, allowing the model to immediately see and correct errors introduced by its edits.

### Turn Outcome Status
A turn concludes with a `TurnOutcomeStatus`, which informs the `RuntimeThreadManager` how to persist the result in the `TurnRecord` [crates/tui/src/runtime_threads.rs:159-168]():
*   **Completed**: The model reached a stop condition and all tools finished [crates/tui/src/runtime_threads.rs:164-164]().
*   **Interrupted**: The turn was cancelled by the user or process restart [crates/tui/src/runtime_threads.rs:166-166]().
*   **Failed**: A fatal error occurred during streaming or tool execution [crates/tui/src/runtime_threads.rs:165-165]().

**Sources:** [crates/tui/src/runtime_threads.rs:130-200](), [crates/tui/src/core/events.rs:69-70]()

---

## Data Flow: Turn Loop Execution

This diagram illustrates the transition from the `Engine` event loop into the `handle_deepseek_turn` state machine.

### Engine State Transition
```mermaid
graph TD
    OpSendMessage["Op::SendMessage (crates/tui/src/core/ops.rs)"] --> HandleTurn["Engine::handle_deepseek_turn (crates/tui/src/core/engine/turn_loop.rs)"]

    subgraph "handle_deepseek_turn Loop"
        direction TB
        RefreshPrompt["refresh_system_prompt (crates/tui/src/core/engine.rs)"]
        DrainEvents["drain_subagent_completion_events (crates/tui/src/core/engine/turn_loop.rs)"]
        StreamRequest["DeepSeekClient Request (crates/tui/src/core/engine/turn_loop.rs)"]
        ProcessDelta["Stream Event Processing (crates/tui/src/core/engine/turn_loop.rs)"]
        ToolExec["execute_parallel_tool (crates/tui/src/core/engine/tool_execution.rs)"]
        ContextCheck["effective_max_output_tokens (crates/tui/src/core/engine/context.rs)"]
    end

    HandleTurn --> DrainEvents
    DrainEvents --> RefreshPrompt
    RefreshPrompt --> ContextCheck
    ContextCheck --> StreamRequest
    StreamRequest --> ProcessDelta
    ProcessDelta -- "Tool Call" --> ToolExec
    ToolExec -- "Result" --> RefreshPrompt
    ProcessDelta -- "Stop/Error" --> TurnOutcome["TurnOutcomeStatus (crates/tui/src/core/events.rs)"]
```
**Sources:** [crates/tui/src/core/engine/turn_loop.rs:196-264](), [crates/tui/src/core/engine/tool_execution.rs:165-175](), [crates/tui/src/core/engine/context.rs:43-79](), [crates/tui/src/core/ops.rs:81-124]()

---

## System Architecture: Code Entity Space Bridge

This diagram maps the high-level turn loop concepts to the specific code entities that implement them.

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserSteer["User Steer (rx_steer)"]
        SystemPrompt["SystemPrompt (crates/tui/src/models.rs)"]
        MarkdownStream["MarkdownStreamCollector (crates/tui/src/tui/streaming/mod.rs)"]
    end

    subgraph "Core Engine (crates/tui/src/core/engine.rs)"
        Engine["Engine Struct"]
        TurnLoop["handle_deepseek_turn (crates/tui/src/core/engine/turn_loop.rs)"]
        ToolCatalog["tool_catalog.rs (crates/tui/src/core/engine/tool_catalog.rs)"]
    end

    subgraph "Code Entity Space"
        LlmClient["LlmClient (crates/tui/src/llm_client.rs)"]
        TermGuard["InteractiveTerminalGuard (crates/tui/src/core/engine/tool_execution.rs)"]
        ThreadStore["ThreadRecord / TurnRecord (crates/tui/src/runtime_threads.rs)"]
        McpPool["McpPool (crates/tui/src/core/engine/tool_execution.rs)"]
    end

    UserSteer --> TurnLoop
    SystemPrompt --> Engine
    TurnLoop --> LlmClient
    TurnLoop --> ToolCatalog
    TurnLoop --> ThreadStore
    ToolCatalog --> TermGuard
    TurnLoop -- "MCP Dispatch" --> McpPool
    MarkdownStream -. "UI Render" .-> TurnLoop
```
**Sources:** [crates/tui/src/core/engine/turn_loop.rs:196-264](), [crates/tui/src/core/engine/tool_execution.rs:41-84](), [crates/tui/src/runtime_threads.rs:159-200](), [crates/tui/src/core/engine/tool_execution.rs:165-175](), [crates/tui/src/tui/streaming/mod.rs:125-136]()

---

# Page: Session & Thread Persistence

# Session & Thread Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/file_picker_relevance.rs](crates/tui/src/tui/file_picker_relevance.rs)
- [crates/tui/src/tui/keybindings.rs](crates/tui/src/tui/keybindings.rs)
- [crates/tui/src/tui/persistence_actor.rs](crates/tui/src/tui/persistence_actor.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/theme_picker.rs](crates/tui/src/tui/theme_picker.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/utils.rs](crates/tui/src/utils.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [docs/KEYBINDINGS.md](docs/KEYBINDINGS.md)

</details>



CodeWhale implements a multi-layered persistence architecture designed for high-availability TUI interactions, durable background execution, and conversation branching. The system distinguishes between **Legacy Sessions** (monolithic JSON snapshots used by the TUI), the **Runtime Thread Store** (a flat-file database for the background engine), and the **State Store** (a SQLite-backed relational model for message trees).

## 1. Runtime Thread Store

The `RuntimeThreadStore` provides a durable, append-only persistence layer for the background engine. It is organized as a flat-file database with a directory-per-entity structure, ensuring that the state of every turn and item can be reconstructed even after a process restart [crates/tui/src/runtime_threads.rs:1-6](). This system uses `CURRENT_RUNTIME_SCHEMA_VERSION = 2` to handle changes in engine semantics [crates/tui/src/runtime_threads.rs:130-130]().

### Data Model & Schema
The store manages primary record types versioned via schema constants [crates/tui/src/runtime_threads.rs:130-157]().

| Entity | Description | Key Fields |
| :--- | :--- | :--- |
| **ThreadRecord** | The root container for a conversation. | `id`, `model`, `workspace`, `mode`, `archived`, `system_prompt` [crates/tui/src/runtime_threads.rs:196-215]() |
| **TurnRecord** | A single request-response cycle (one LLM inference). | `id`, `thread_id`, `status`, `usage`, `effective_provider` [crates/tui/src/runtime_threads.rs:218-237]() |
| **TurnItemRecord** | Atomic units within a turn (e.g., ToolCall, AgentMessage). | `id`, `turn_id`, `kind`, `status`, `summary`, `detail` [crates/tui/src/runtime_threads.rs:239-255]() |

### Directory Structure
The store persists data into a flat-file hierarchy typically located in the `.codewhale/runtime/` directory:
- `threads/`: JSON records for `ThreadRecord`.
- `turns/`: JSON records for `TurnRecord`.
- `items/`: JSON records for `TurnItemRecord`.
- `events/`: Line-delimited JSON (JSONL) files containing raw engine events [crates/tui/src/runtime_threads.rs:1-25]().

### Thread Management Lifecycle
The `RuntimeThreadManager` coordinates the interaction between the `Engine` and the `RuntimeThreadStore`. It manages an LRU cache of active threads to keep memory usage bounded while allowing multiple threads to run concurrently [crates/tui/src/runtime_threads.rs:49-52]().

Title: Runtime Persistence Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Fix the bug in main.rs'"]
    end

    subgraph "Code Entity Space"
        RTM["RuntimeThreadManager [crates/tui/src/runtime_threads.rs]"]
        RTS["RuntimeThreadStore [crates/tui/src/runtime_threads.rs]"]
        Engine["Engine [crates/tui/src/core/engine.rs]"]
        Op["Op::SendMessage [crates/tui/src/core/ops.rs:82-124]"]
        
        UserMsg -->|"/chat"| RTM
        RTM -->|spawn_engine| Engine
        Engine -->|EngineEvent| RTM
        RTM -->|persist_event| RTS
        RTS -->|write_atomic| FileSystem[".codewhale/runtime/"]
    end
```
**Sources:** [crates/tui/src/runtime_threads.rs:1-50](), [crates/tui/src/core/engine.rs:1-25](), [crates/tui/src/core/ops.rs:82-124]()

## 2. Session Recovery & Forking

CodeWhale supports complex branching of conversations through specific forking mechanisms and state capture.

### Forking Mechanisms
1.  **Thread Forking**: Creates a new session with a `parent_session_id` link [crates/tui/src/session_manager.rs:131-131]().
2.  **User Message Forking**: Lineage is tracked via `forked_from_message_count` [crates/tui/src/session_manager.rs:135-135]().
3.  **Context Recovery**: The `OfflineQueueState` persists queued messages and drafts to prevent data loss during crashes or restarts [crates/tui/src/session_manager.rs:70-81]().
4.  **Structured State Capture**: The `StructuredState::capture` function takes a snapshot of the `WorkingSet`, `SharedTodoList`, and `SharedPlanState` to pass to sub-agents without rewriting the parent transcript [crates/tui/src/core/engine.rs:91-142]().

### Usage Aggregation
Usage is tracked across turns and aggregated. The `SessionCostSnapshot` ensures that costs for both the primary session and all child sub-agents are persisted [crates/tui/src/session_manager.rs:149-169]().

| Field | Description |
| :--- | :--- |
| `session_cost_usd` | Accumulated parent-turn cost. |
| `subagent_cost_usd` | Accumulated background agent cost. |
| `displayed_cost_high_water_usd` | Monotonic high-water mark to prevent cost flickering [crates/tui/src/session_manager.rs:162-165](). |

**Sources:** [crates/tui/src/session_manager.rs:124-160](), [crates/tui/src/session_manager.rs:68-79](), [crates/tui/src/core/engine.rs:91-142]()

## 3. Legacy SessionManager (TUI Snapshots)

The `SessionManager` manages the legacy session format used for TUI persistence and the `/resume` picker [crates/tui/src/session_manager.rs:1-7]().

### SavedSession Structure
A `SavedSession` is a monolithic JSON file representing a linear conversation history [crates/tui/src/session_manager.rs:197-205]().
- **Metadata**: Contains `id`, `title`, `total_tokens`, and `cumulative_turn_secs` [crates/tui/src/session_manager.rs:103-141]().
- **Work State**: Persists `todos` and `plan` snapshots [crates/tui/src/session_manager.rs:200-204]().
- **Context References**: Metadata for `@-mentions` and attached files [crates/tui/src/session_manager.rs:96-99]().

### Session Picker
The `SessionPickerView` provides a UI for searching and resuming sessions [crates/tui/src/tui/session_picker.rs:51-83]().
- **Workspace Scoping**: Filtering sessions by the `workspace_scope` path [crates/tui/src/tui/session_picker.rs:122-130]().
- **Sorting**: Supports sorting by `Recent`, `Name`, or `Size` (message count) [crates/tui/src/tui/session_picker.rs:148-160]().
- **Preview**: Uses `preview_cache` to show message history before loading [crates/tui/src/tui/session_picker.rs:64-65]().

**Sources:** [crates/tui/src/session_manager.rs:190-205](), [crates/tui/src/tui/session_picker.rs:46-73](), [crates/tui/src/tui/session_picker.rs:110-159]()

## 4. State Management and Compaction

CodeWhale uses a compaction system to manage the context window, which interacts directly with persistence.

### Compaction Summary Persistence
When context is compacted, a summary is generated and wrapped in sentinel delimiters (`<!-- compaction-summary:begin -->`) within the thread's `system_prompt` [crates/tui/src/runtime_threads.rs:61-62](). The `merge_summary_into_prompt` function handles idempotent replacement of this section [crates/tui/src/runtime_threads.rs:66-78]().

Title: Compaction Summary Lifecycle
```mermaid
graph LR
    subgraph "Code Entity Space"
        RTS["RuntimeThreadStore [crates/tui/src/runtime_threads.rs]"]
        TR["ThreadRecord [crates/tui/src/runtime_threads.rs]"]
        CM["compact_messages_safe [crates/tui/src/compaction.rs]"]
        
        CM -->|Generates Summary| RTS
        RTS -->|merge_summary_into_prompt| TR
        TR -->|Persist| FileSystem[".json"]
    end
```

**Sources:** [crates/tui/src/runtime_threads.rs:61-99](), [crates/tui/src/core/engine.rs:27-29]()

## 5. Implementation Summary Table

| Feature | Code Entity | Persistence Format |
| :--- | :--- | :--- |
| **TUI Sessions** | `SessionManager` [crates/tui/src/session_manager.rs:1-7]() | JSON (sessions/) |
| **Draft Recovery** | `OfflineQueueState` [crates/tui/src/session_manager.rs:70-81]() | JSON (queue.json) |
| **Runtime Threads** | `RuntimeThreadStore` [crates/tui/src/runtime_threads.rs:1-5]() | Flat-file JSON/JSONL |
| **Session Cost** | `SessionCostSnapshot` [crates/tui/src/session_manager.rs:149-169]() | Metadata field |
| **Workspace Context** | `Workspace` [crates/tui/src/working_set.rs:31-40]() | Runtime index (non-persistent) |

**Sources:** [crates/tui/src/session_manager.rs:1-81](), [crates/tui/src/runtime_threads.rs:1-5](), [crates/tui/src/working_set.rs:31-40]()

---

# Page: Context Management & Compaction

# Context Management & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/artifacts.rs](crates/tui/src/artifacts.rs)
- [crates/tui/src/compaction.rs](crates/tui/src/compaction.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/cost_status.rs](crates/tui/src/cost_status.rs)
- [crates/tui/src/prefix_cache.rs](crates/tui/src/prefix_cache.rs)
- [crates/tui/src/purge.rs](crates/tui/src/purge.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/seam_manager.rs](crates/tui/src/seam_manager.rs)
- [crates/tui/src/skills/mod.rs](crates/tui/src/skills/mod.rs)
- [crates/tui/src/tools/skill.rs](crates/tui/src/tools/skill.rs)
- [crates/tui/src/tools/tool_result_retrieval.rs](crates/tui/src/tools/tool_result_retrieval.rs)
- [crates/tui/src/tools/truncate.rs](crates/tui/src/tools/truncate.rs)

</details>



The CodeWhale engine employs a multi-layered approach to managing conversation context, ensuring that long-running sessions remain performant and within model token limits. This system encompasses automatic compaction, surgical message purging, prefix-cache stability, and capacity guardrails that monitor context pressure in real-time.

## Token Tracking & Compaction Logic

CodeWhale tracks token usage to determine when the conversation history exceeds the efficient processing window of the LLM. The core logic for this is found in the `compaction` module.

### Compaction Thresholds
The engine uses model-specific thresholds to trigger compaction. Since v0.8.11, the system has moved to a token-only trigger, abandoning message-count heuristics to better support the DeepSeek-V4 1M-token window [crates/tui/src/compaction.rs:22-27]().

*   **Logic**: The `CompactionConfig` struct defines the behavior. The `token_threshold` defaults to 800,000 tokens (80% of V4's 1M window) as a late continuity guardrail [crates/tui/src/compaction.rs:49-58]().
*   **Safety**: The `compact_messages_safe` function ensures that compaction never corrupts the session state; it only updates the session if valid summarized messages are produced [crates/tui/src/compaction.rs:177-185]().

### The Compaction Process
When compaction is triggered, the engine:
1.  **Identifies Pins**: Messages containing active working set files or critical instructions are pinned to prevent removal. The `CompactionPlan` struct holds `pinned_indices` [crates/tui/src/compaction.rs:129-130]().
2.  **Summarizes History**: Older, non-pinned messages are condensed into a summary. The `summarize_indices` field of `CompactionPlan` indicates which messages to summarize [crates/tui/src/compaction.rs:131-131]().
3.  **Preserves Recency**: A fixed window of the most recent messages (defaulting to 4, `KEEP_RECENT_MESSAGES`) is always kept intact to maintain immediate conversational flow [crates/tui/src/compaction.rs:66-66]().

**Context Management Data Flow**
This diagram shows how the `Engine` interacts with the `CompactionConfig` and `LlmClient` to manage the `Session` history.

```mermaid
graph TD
    subgraph "Engine Loop"
        E["Engine::handle_deepseek_turn"]
        SC["should_compact"]
    end

    subgraph "Compaction Logic"
        CMS["compact_messages_safe"]
        CP["CompactionPlan"]
        CC["CompactionConfig"]
    end

    subgraph "Data Structures"
        S["Session.messages"]
        WS["WorkingSet (Pins)"]
    end

    E --> SC
    SC -- "Threshold Exceeded" --> CMS
    CMS -- "Reads" --> WS
    CMS -- "Uses" --> CC
    WS -- "Identify Pinned" --> CP
    CMS -- "Request Summary" --> LLM["LlmClient::chat_completion"]
    LLM -- "Summary Result" --> S
    S -- "Update History" --> E
```
Sources:
- `compact_messages_safe`: [crates/tui/src/compaction.rs:177-185]()
- `CompactionConfig`: [crates/tui/src/compaction.rs:29-37]()
- `CompactionPlan`: [crates/tui/src/compaction.rs:129-132]()
- `KEEP_RECENT_MESSAGES`: [crates/tui/src/compaction.rs:66-66]()

## SeamManager & Layered Context

The `SeamManager` implements an append-only layered context approach designed to keep the DeepSeek V4 prefix cache hot [crates/tui/src/seam_manager.rs:11-16]().

*   **Flash Seams**: Instead of rewriting history, the `SeamManager` appends `<archived_context>` summary blocks produced by `deepseek-v4-flash` [crates/tui/src/seam_manager.rs:44-44]().
*   **Thresholds**: Seams are produced at specific "soft seam" levels: L1 (192K tokens), L2 (384K), and L3 (576K) [crates/tui/src/seam_manager.rs:47-49]().
*   **Verbatim Window**: The last 16 turns are never summarized to ensure high-precision context for the immediate task [crates/tui/src/seam_manager.rs:52-52]().

Sources:
- `SeamManager`: [crates/tui/src/seam_manager.rs:110-117]()
- `SeamConfig`: [crates/tui/src/seam_manager.rs:60-72]()
- `produce_soft_seam`: [crates/tui/src/seam_manager.rs:163-171]()

## Prefix-Cache Stability

DeepSeek's prefix caching requires an exact byte-match of the request prefix. The `PrefixStabilityManager` fingerprints the immutable prefix (system prompt + tool specs) using SHA-256 [crates/tui/src/prefix_cache.rs:8-11]().

*   **Drift Detection**: It detects if the system prompt or tool set changes between turns, which would invalidate the cache [crates/tui/src/prefix_cache.rs:12-15]().
*   **Tool Catalog Cache**: To avoid expensive JSON serialization of tool schemas, the `ToolCatalogCache` stores fingerprints of the tool set [crates/tui/src/prefix_cache.rs:77-83]().

Sources:
- `PrefixFingerprint`: [crates/tui/src/prefix_cache.rs:45-53]()
- `PrefixStabilityManager`: [crates/tui/src/prefix_cache.rs:171-180]()

## Surgical Purge System

The `purge` system allows the LLM to surgically remove or rewrite individual messages that are no longer needed, providing a more granular alternative to summarization [crates/tui/src/purge.rs:3-7]().

*   **Operations**: The agent can submit `remove` (delete message) or `replace` (regex-replace text in a block) operations [crates/tui/src/purge.rs:73-83]().
*   **Pairing Rule**: If a `ToolUse` message is removed, its corresponding `ToolResult` is automatically purged [crates/tui/src/purge.rs:45-50]().
*   **UI Feedback**: The system emits events such as `PurgeStarted` and `PurgeCompleted` to update the TUI [crates/tui/src/purge.rs:98-121]().

Sources:
- `PurgeOp`: [crates/tui/src/purge.rs:72-83]()
- `build_purge_prompt`: [crates/tui/src/purge.rs:132-152]()

## CapacityController & Spillover

The engine uses guardrails to handle outputs that exceed context limits or memory constraints.

### Tool Result Spillover
Large successful tool results (over 100 KiB) are "spilled" to disk in `~/.codewhale/tool_outputs/` [crates/tui/src/tools/truncate.rs:55-60](). The model receives a head snippet and a pointer to the full file [crates/tui/src/tools/truncate.rs:24-27]().

*   **Retrieval**: The `retrieve_tool_result` tool allows the model to selectively fetch slices (head, tail, lines) or search for queries within these spilled files [crates/tui/src/tools/tool_result_retrieval.rs:38-40]().
*   **Artifacts**: Spilled outputs are tracked as `ArtifactRecord` metadata for session persistence [crates/tui/src/artifacts.rs:29-40]().

### Capacity Guardrails
The `effective_max_output_tokens` function calculates the safe `max_tokens` for an API request based on the model's window and environment overrides [crates/tui/src/core/engine/context.rs:43-60](). For large-context models, it defaults to 64K tokens to prevent HTTP 400 errors from providers with tighter limits [crates/tui/src/core/engine/context.rs:29-33]().

### Cost Accrual
Background context operations (compaction, seams) accrue costs that are reported via a process-wide side-channel `cost_status` [crates/tui/src/cost_status.rs:3-9](). This ensures the TUI dashboard reflects the true total cost of the session [crates/tui/src/cost_status.rs:10-14]().

**Capacity & Spillover Logic**
This diagram bridges the natural language concepts of "spillover" and "retrieval" to the specific code functions that implement them.

```mermaid
graph LR
    subgraph "Spillover (Engine)"
        TC["Tool Execution"]
        WS["write_spillover"]
        RS["record_tool_output_artifact"]
    end

    subgraph "Storage"
        DISK["~/.codewhale/tool_outputs/"]
        AR["ArtifactRecord"]
    end

    subgraph "Retrieval (Tool)"
        RTR["RetrieveToolResultTool::execute"]
        RSR["resolve_spillover_reference"]
    end

    TC -- ">100 KiB" --> WS
    WS --> DISK
    WS --> RS
    RS --> AR
    DISK -- "Read Slice" --> RTR
    AR -- "Look up ID" --> RSR
    RSR --> RTR
```
Sources:
- `SPILLOVER_THRESHOLD_BYTES`: [crates/tui/src/tools/truncate.rs:55-55]()
- `write_spillover`: [crates/tui/src/tools/truncate.rs:165-177]()
- `RetrieveToolResultTool`: [crates/tui/src/tools/tool_result_retrieval.rs:30-33]()
- `record_tool_output_artifact`: [crates/tui/src/artifacts.rs:146-152]()
- `cost_status::report`: [crates/tui/src/cost_status.rs:40-54]()
- `effective_max_output_tokens`: [crates/tui/src/core/engine/context.rs:43-60]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/config/src/setup_state.rs](crates/config/src/setup_state.rs)
- [crates/tui/src/core/engine/tool_setup.rs](crates/tui/src/core/engine/tool_setup.rs)
- [crates/tui/src/tools/mod.rs](crates/tui/src/tools/mod.rs)
- [crates/tui/src/tools/registry.rs](crates/tui/src/tools/registry.rs)
- [crates/tui/src/tools/workflow_trigger.rs](crates/tui/src/tools/workflow_trigger.rs)
- [crates/tui/src/tui/setup/operate.rs](crates/tui/src/tui/setup/operate.rs)

</details>



The CodeWhale Tool System is a high-level orchestration layer that enables LLMs to interact with the host file system, execute shell commands, perform web searches, and manage sub-agents. It is designed around a central **Tool Registry** that enforces **Execution Policies**, manages **Sandboxing**, and provides a stable interface for both built-in capabilities and external extensions via the **Model Context Protocol (MCP)**.

The system prioritizes **byte-stability** in the tool catalog to maximize the efficiency of the LLM's KV prefix cache [crates/tui/src/tools/registry.rs:33-36]().

### Tool Registry Architecture

The `ToolRegistry` is the central authority for tool management. It stores tool definitions (implementing the `ToolSpec` trait), handles lookups by name, and executes tools within a provided `ToolContext` [crates/tui/src/tools/registry.rs:29-32](). The registry also implements a `large_output_router` to prevent context window overflow by synthesizing previews of massive outputs [crates/tui/src/tools/registry.rs:147-150]().

**Tool Execution and Output Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / LLM Intent"]
    end

    subgraph "Code Entity Space: codewhale-tui"
        TR["ToolRegistry"]
        TS["ToolSpec (Trait)"]
        TCX["ToolContext"]
        T_Exec["execute_full_with_context"]
        
        TR -- "holds" --> TS
        T_Exec -- "uses" --> TCX
        T_Exec -- "calls" --> TS
    end

    subgraph "Output Routing"
        LOR["LargeOutputRouter"]
        WV["WorkshopVars"]
    end

    UserPrompt --> T_Exec
    T_Exec -- "if output > threshold" --> LOR
    LOR -- "store raw" --> WV
    LOR -- "return preview" --> T_Exec
```
Sources: [crates/tui/src/tools/registry.rs:29-48](), [crates/tui/src/tools/registry.rs:130-141](), [crates/tui/src/tools/registry.rs:147-160]()

### Tool Categories & Lifecycle

Tools are organized into functional modules and re-exported through a central module [crates/tui/src/tools/mod.rs:11-67]().

*   **Built-in Tools:** Core capabilities including file operations (`read_file`, `write_file`, `edit_file`, `apply_patch`), search (`grep_files`, `file_search`), and execution (`exec_shell`) [crates/tui/src/tools/mod.rs:11-49]().
*   **Specialized Tools:** Includes `git`, `github`, `image_ocr`, `web_search`, and `rlm` (Recursive Language Model) sessions [crates/tui/src/tools/mod.rs:26-44]().
*   **State Management:** Tools like `goal`, `todo`, `plan`, and `tasks` allow the agent to track progress and manage long-running objectives [crates/tui/src/tools/mod.rs:29-57]().

For a complete list of tools, see [Built-in Tools Reference](#4.1).

### Execution & Approval Model

CodeWhale employs a multi-layered safety model to gate tool execution. The `ToolContext` carries environment-specific state, including a `large_output_router` for handling massive data returns [crates/tui/src/tools/registry.rs:147-150]().

| Feature | Description |
| :--- | :--- |
| **ApprovalRequirement** | Tools can be marked as `Suggest` or `Required` for user intervention [crates/tui/src/tools/registry.rs:24-25](). |
| **Sandbox Policies** | `AppMode` variants (Plan, Agent, YOLO) apply different `ShellPolicy` constraints [crates/tui/src/core/engine/tool_setup.rs:15-19](). |
| **Shell Policy** | Shell access is explicitly gated. Plan mode uses restricted surfaces, while Agent/YOLO use broader permissions if enabled [crates/tui/src/core/engine/tool_setup.rs:40-49](). |
| **Large Output Routing** | If a tool result exceeds a threshold, the system stores the raw output in `workshop_vars` and returns a synthesis to the LLM [crates/tui/src/tools/registry.rs:147-180](). |

For details on safety and user intervention, see [Execution Policy & Approval System](#4.2) and [Sandbox & Security](#4.3).

### Tool Setup by Mode

The `Engine` dynamically configures the `ToolRegistry` using a `ToolRegistryBuilder` based on the current `AppMode` [crates/tui/src/core/engine/tool_setup.rs:34-39](). This ensures that sensitive tools like `exec_shell` or file-writing tools are gated according to the user's selected operational mode.

**Mode-Based Registry Composition**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["User Intent / Goal"]
    end

    subgraph "Code Entity Space: Engine Setup"
        Engine["Engine"]
        Mode["AppMode"]
        TRB["ToolRegistryBuilder"]
        Registry["ToolRegistry"]

        Engine -- "builds" --> TRB
        TRB -- "configures by" --> Mode
        TRB -- "produces" --> Registry
    end

    subgraph "Registry Composition"
        Plan["with_read_only_file_tools<br/>with_search_tools<br/>with_git_tools<br/>with_todo_tool"]
        Agent["with_agent_runtime_surface<br/>with_patch_tools<br/>with_vision_tools<br/>with_web_tools"]
    end

    UserIntent -- "drives" --> Mode
    Mode -- "AppMode::Plan" --> Plan
    Mode -- "AppMode::Agent" --> Agent
    Plan --> TRB
    Agent --> TRB
```
Sources: [crates/tui/src/core/engine/tool_setup.rs:34-49](), [crates/tui/src/core/engine/tool_setup.rs:51-75]()

### Workflow Admission & Triggering
CodeWhale includes heuristics to decide when a task should be promoted from a single-agent turn to a multi-agent **Workflow** or **Fleet** orchestration [crates/tui/src/tools/workflow_trigger.rs:1-7](). The `evaluate_operate_admission` logic determines if a request is a `LocalOneStep` or if it `RequiresOrchestration` based on signals like `distinct_file_scopes` and `context_tokens` [crates/tui/src/tools/workflow_trigger.rs:79-88]().

For more on sub-agents and orchestration, see [Sub-Agent Orchestration](#5.1).

### Related Pages
*   [Built-in Tools Reference](#4.1) — Detailed documentation for every native tool.
*   [Execution Policy & Approval System](#4.2) — How CodeWhale gates risky commands.
*   [Sandbox & Security](#4.3) — OS-level isolation (Seatbelt, Landlock, Seccomp).
*   [MCP (Model Context Protocol)](#4.4) — Connecting external tool servers.

---

# Page: Built-in Tools Reference

# Built-in Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/child_env.rs](crates/tui/src/child_env.rs)
- [crates/tui/src/core/engine/lsp_hooks.rs](crates/tui/src/core/engine/lsp_hooks.rs)
- [crates/tui/src/dependencies.rs](crates/tui/src/dependencies.rs)
- [crates/tui/src/eval.rs](crates/tui/src/eval.rs)
- [crates/tui/src/network_policy.rs](crates/tui/src/network_policy.rs)
- [crates/tui/src/palette/adapt.rs](crates/tui/src/palette/adapt.rs)
- [crates/tui/src/palette/detect.rs](crates/tui/src/palette/detect.rs)
- [crates/tui/src/palette/mod.rs](crates/tui/src/palette/mod.rs)
- [crates/tui/src/palette/tests.rs](crates/tui/src/palette/tests.rs)
- [crates/tui/src/palette/themes.rs](crates/tui/src/palette/themes.rs)
- [crates/tui/src/palette/tokens.rs](crates/tui/src/palette/tokens.rs)
- [crates/tui/src/sandbox/mod.rs](crates/tui/src/sandbox/mod.rs)
- [crates/tui/src/sandbox/policy.rs](crates/tui/src/sandbox/policy.rs)
- [crates/tui/src/sandbox/seccomp.rs](crates/tui/src/sandbox/seccomp.rs)
- [crates/tui/src/sandbox/windows.rs](crates/tui/src/sandbox/windows.rs)
- [crates/tui/src/shell_dispatcher.rs](crates/tui/src/shell_dispatcher.rs)
- [crates/tui/src/test_support.rs](crates/tui/src/test_support.rs)
- [crates/tui/src/tools/apply_patch.rs](crates/tui/src/tools/apply_patch.rs)
- [crates/tui/src/tools/diagnostics.rs](crates/tui/src/tools/diagnostics.rs)
- [crates/tui/src/tools/fetch_url.rs](crates/tui/src/tools/fetch_url.rs)
- [crates/tui/src/tools/file.rs](crates/tui/src/tools/file.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/fim.rs](crates/tui/src/tools/fim.rs)
- [crates/tui/src/tools/git.rs](crates/tui/src/tools/git.rs)
- [crates/tui/src/tools/git_history.rs](crates/tui/src/tools/git_history.rs)
- [crates/tui/src/tools/image_ocr.rs](crates/tui/src/tools/image_ocr.rs)
- [crates/tui/src/tools/js_execution.rs](crates/tui/src/tools/js_execution.rs)
- [crates/tui/src/tools/pandoc.rs](crates/tui/src/tools/pandoc.rs)
- [crates/tui/src/tools/plan.rs](crates/tui/src/tools/plan.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/spec.rs](crates/tui/src/tools/spec.rs)
- [crates/tui/src/tools/tasks.rs](crates/tui/src/tools/tasks.rs)
- [crates/tui/src/tools/todo.rs](crates/tui/src/tools/todo.rs)
- [crates/tui/src/tools/verifier.rs](crates/tui/src/tools/verifier.rs)
- [crates/tui/src/tools/web_run.rs](crates/tui/src/tools/web_run.rs)
- [crates/tui/src/tools/web_search.rs](crates/tui/src/tools/web_search.rs)
- [crates/tui/src/vision/tools.rs](crates/tui/src/vision/tools.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)

</details>



This page provides a comprehensive technical reference for the built-in tools available to the CodeWhale agent. These tools allow the model to interact with the local file system, execute shell commands, perform web searches, and manage long-term state.

## Overview

Tools in CodeWhale are implemented via the `ToolSpec` trait [crates/tui/src/tools/spec.rs:26-32](). Every tool execution is governed by a `ToolContext` [crates/tui/src/tools/spec.rs:145-184](), which carries workspace boundaries, sandbox policies, and runtime services. The `ToolRegistry` manages the lifecycle and dispatch of these tools, ensuring tool definitions remain stable for LLM KV prefix caching [crates/tui/src/tools/registry.rs:29-38]().

### Data Flow: Natural Language to Code Execution

The following diagram illustrates how a natural language request from the user is transformed into a concrete tool execution within the `Engine`.

**Tool Invocation Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message: 'Read the README'"]
    end

    subgraph "Engine Space (codewhale-core)"
        TurnLoop["handle_deepseek_turn"]
        Parser["Tool Call Parser"]
    end

    subgraph "Code Entity Space (codewhale-tools / crates/tui/src/tools)"
        Registry["ToolRegistry (registry.rs)"]
        ReadFile["ReadFileTool (file.rs)"]
        ExecShell["ExecShellTool (shell.rs)"]
        Context["ToolContext (spec.rs)"]
        Router["LargeOutputRouter (large_output_router.rs)"]
    end

    User --> TurnLoop
    TurnLoop --> Parser
    Parser -->|"JSON Tool Call"| Registry
    Registry -->|"Dispatch"| ReadFile
    Registry -->|"Dispatch"| ExecShell
    ReadFile -->|"Uses"| Context
    ExecShell -->|"Uses"| Context
    Registry -->|"Threshold Check"| Router
```
**Sources:** [crates/tui/src/tools/spec.rs:1-184](), [crates/tui/src/tools/file.rs:23-29](), [crates/tui/src/tools/shell.rs:1-97](), [crates/tui/src/tools/registry.rs:130-150]()

---

## File Operations

File tools provide safe file system operations within the workspace, with path validation to prevent escaping the workspace boundary [crates/tui/src/tools/file.rs:1-5]().

### `read_file`
Reads UTF-8 files, PDFs, and images (via OCR).
- **Implementation:** `ReadFileTool` [crates/tui/src/tools/file.rs:23-26]().
- **Chunking:** Automatically switches to line-numbered windows if a file exceeds 200 lines or 16KB to prevent context window flooding [crates/tui/src/tools/file.rs:97-127]().
- **PDF Support:** Uses a pure-Rust extractor to convert PDF pages to text [crates/tui/src/tools/file.rs:32-33]().
- **OCR:** Image screenshots are OCR-extracted when local OCR is available [crates/tui/src/tools/file.rs:32-33]().

### `write_file` & `edit_file`
- **Implementation:** `WriteFileTool` and `EditFileTool` [crates/tui/src/tools/file.rs:1-10]().
- **Safety:** Mutation tools use a `FileReadTracker` to reject narrow edits against unread or stale content, ensuring the model has seen the current state before modifying [crates/tui/src/tools/spec.rs:150-154]().
- **LSP Integration:** Uses `lsp_diagnostics_for_paths` to inject compiler diagnostics back into the model's context after an edit [crates/tui/src/tools/file.rs:8-10]().

### `apply_patch`
Applies a unified diff patch to a file.
- **Implementation:** `ApplyPatchTool` [crates/tui/src/tools/apply_patch.rs:126-128]().
- **Fuzzy Matching:** Supports multi-hunk patches with fuzzy matching, defaulting to a `fuzz` of 3 lines [crates/tui/src/tools/apply_patch.rs:20-26]().

**Sources:** [crates/tui/src/tools/file.rs:1-178](), [crates/tui/src/tools/spec.rs:145-184](), [crates/tui/src/tools/apply_patch.rs:1-215]()

---

## Search Tools

CodeWhale provides powerful code search capabilities that respect project configuration and `.gitignore`.

### `grep_files`
Searches for a regex pattern in workspace files.
- **Implementation:** `GrepFilesTool` [crates/tui/src/tools/search.rs:42-45]().
- **Features:** Respects `.gitignore`, provides context lines around matches, and supports case-insensitive matching [crates/tui/src/tools/search.rs:51-88]().
- **Performance:** Runs on a blocking worker bounded by a 30-second timeout (`GREP_FILES_TIMEOUT`) to prevent pinning the async runtime [crates/tui/src/tools/search.rs:29-30](), [crates/tui/src/tools/search.rs:178-180]().
- **Exclusions:** Automatically excludes common non-code directories like `node_modules`, `.git`, `target`, and `dist` [crates/tui/src/tools/search.rs:130-150]().

### `file_search`
Finds files and directories by name or glob pattern.
- **Implementation:** `FileSearchTool` in `crates/tui/src/tools/file_search.rs`.

**Sources:** [crates/tui/src/tools/search.rs:1-180]()

---

## Shell Execution (`exec_shell`)

The shell system provides advanced execution with background process support and platform-specific sandboxing [crates/tui/src/tools/shell.rs:1-9]().

### Architecture

**Shell Execution Pipeline**
```mermaid
graph TD
    subgraph "Request"
        LLM["LLM Tool Call (exec_shell)"]
    end

    subgraph "Dispatcher (shell_dispatcher.rs)"
        SD["ShellDispatcher::global_dispatcher()"]
        Builder["CommandBuilder / CommandSpec (sandbox/mod.rs)"]
    end

    subgraph "Runtime (shell.rs)"
        Manager["ShellManager"]
        Process["ShellChild::Process (std::process::Child)"]
        PTY["ShellChild::Pty (portable_pty::Child)"]
    end

    LLM --> SD
    SD --> Builder
    Builder --> Manager
    Manager -->|"Spawn"| Process
    Manager -->|"Spawn (TTY)"| PTY
```
**Sources:** [crates/tui/src/tools/shell.rs:164-168](), [crates/tui/src/sandbox/mod.rs:86-111](), [crates/tui/src/tools/shell.rs:1-15]()

### Key Features
1.  **Shell Detection:** Automatically detects `pwsh`, `powershell`, `cmd`, `bash`, or `sh` via `ShellDispatcher` to build appropriate command strings [crates/tui/src/shell_dispatcher.rs:127-132](), [crates/tui/src/sandbox/mod.rs:89-111]().
2.  **Background Jobs:** Commands can be run with `background: true`, creating a `ShellJobSnapshot` that can be tracked by the `ShellManager` [crates/tui/src/tools/shell.rs:103-126]().
3.  **Sandboxing:**
    *   **macOS:** Uses Seatbelt (`sandbox-exec`) [crates/tui/src/sandbox/mod.rs:35-36]().
    *   **Linux:** Uses Landlock (kernel 5.13+) for filesystem access control [crates/tui/src/sandbox/mod.rs:38-39]().
    *   **Windows:** Uses Job Objects (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) for process-tree containment [crates/tui/src/tools/shell.rs:29-33]().
4.  **Environment Sanitization:** Child processes receive a sanitized environment via `sanitized_child_env` to prevent leaking parent secrets [crates/tui/src/child_env.rs:28-55]().
5.  **Parent-Death Signal:** On Linux, `PR_SET_PDEATHSIG(SIGTERM)` ensures children are reaped if the TUI dies abnormally [crates/tui/src/tools/shell.rs:202-210]().

**Sources:** [crates/tui/src/tools/shell.rs:1-210](), [crates/tui/src/sandbox/mod.rs:1-134](), [crates/tui/src/child_env.rs:28-55](), [crates/tui/src/shell_dispatcher.rs:1-109]()

---

## Web & Search Tools

CodeWhale provides three primary ways to access the web, governed by the `NetworkPolicyDecider` [crates/tui/src/network_policy.rs]().

| Tool | Purpose | Key Implementation |
| :--- | :--- | :--- |
| `web_search` | Multi-provider search (DuckDuckGo, Bing, Tavily, Metaso, Bocha, etc.) | `WebSearchTool` [crates/tui/src/tools/web_search.rs:136-146]() |
| `fetch_url` | Direct HTTP GET for known URLs with HTML-to-Markdown conversion | `FetchUrlTool` [crates/tui/src/tools/fetch_url.rs:86-96]() |
| `web.run` | Multi-command browsing (search/open/click/find/screenshot) | `WebRunTool` [crates/tui/src/tools/web_run.rs:1-5]() |

### Network Policy
All web tools consult the `NetworkPolicyDecider` before execution to prevent SSRF and unauthorized egress [crates/tui/src/tools/web_search.rs:42-56](). `web_search` supports various backends configured in `config.toml` [crates/tui/src/tools/web_search.rs:9-12]().

**Sources:** [crates/tui/src/tools/web_search.rs:1-146](), [crates/tui/src/tools/web_run.rs:1-5](), [crates/tui/src/tools/fetch_url.rs:1-130]()

---

## Handle & Var Handle Tools

To manage large data payloads that would exceed the LLM's context window, CodeWhale uses a "Handle" system.

1.  **`var_handle`**: Stores large tool outputs in the `handle_store` [crates/tui/src/tools/spec.rs:64-66](). The model receives a small symbolic handle instead of the full text.
2.  **`handle_read`**: Allows the model to perform bounded projections or read specific chunks of a stored handle without loading the entire content into context [crates/tui/src/tools/handle.rs:1-10]().
3.  **Large Output Routing**: If a tool result exceeds a threshold, the system automatically routes it through the workshop variable store [crates/tui/src/tools/registry.rs:143-160]().

**Sources:** [crates/tui/src/tools/spec.rs:52-69](), [crates/tui/src/tools/handle.rs:1-10](), [crates/tui/src/tools/registry.rs:143-193]()

---

## Checklist/Task Tools

Tools for managing task state and progress tracking:
- **`todo`**: Manages a task-specific todo list [crates/tui/src/tools/todo.rs:1-10]().
- **`plan`**: Manages the high-level plan state [crates/tui/src/tools/plan.rs:1-10]().
- **`goal`**: Manages session-level goals [crates/tui/src/tools/goal.rs:19]().

**Sources:** [crates/tui/src/tools/todo.rs:1-10](), [crates/tui/src/tools/plan.rs:1-10](), [crates/tui/src/core/engine/tool_setup.rs:64]()

---

# Page: Execution Policy & Approval System

# Execution Policy & Approval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/src/bash_arity.rs](crates/execpolicy/src/bash_arity.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/command_safety.rs](crates/tui/src/command_safety.rs)
- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/error_taxonomy.rs](crates/tui/src/error_taxonomy.rs)
- [crates/tui/src/execpolicy/rules.rs](crates/tui/src/execpolicy/rules.rs)
- [crates/tui/src/llm_client/mod.rs](crates/tui/src/llm_client/mod.rs)
- [crates/tui/src/sandbox/backend.rs](crates/tui/src/sandbox/backend.rs)
- [crates/tui/src/sandbox/opensandbox.rs](crates/tui/src/sandbox/opensandbox.rs)
- [crates/tui/src/tools/approval_cache.rs](crates/tui/src/tools/approval_cache.rs)
- [crates/tui/src/tools/large_output_router.rs](crates/tui/src/tools/large_output_router.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



The execution policy and approval system provide a security layer that governs how and when tools are executed. It bridges the gap between the autonomous agent's requests and the user's trust boundaries by categorizing risks, analyzing command safety, and managing human-in-the-loop approvals.

### Core Architecture

The system is primarily implemented across the `codewhale-execpolicy` crate and the `codewhale-tui` tool modules. It evaluates tool calls against configured rulesets to determine if an action should be allowed, denied, or require manual intervention.

#### Data Flow: Tool Call to Execution
1.  **Tool Call Generation**: The LLM generates a tool call, represented by the `ToolCall` struct [crates/app-server/src/lib.rs:132-136]().
2.  **Policy Evaluation**: The `ExecPolicyEngine` evaluates the call against `Ruleset` layers [crates/execpolicy/src/lib.rs:21-32]().
3.  **Approval Check**: The system checks the `ApprovalCache` for existing session-wide decisions [crates/tui/src/tools/approval_cache.rs:1-20]().
4.  **UI Intervention**: If required, an `ApprovalRequest` is constructed [crates/tui/src/tui/approval.rs:121-147]() and presented via the `ApprovalWidget` [crates/tui/src/tui/approval.rs:33-33]().
5.  **Execution/Denial**: Based on the `ReviewDecision` (Approved, Denied, or ApprovedForSession) [crates/tui/src/tui/approval.rs:107-117](), the engine either executes the tool or returns an error.

**Sources:** [crates/execpolicy/src/lib.rs:21-32](), [crates/app-server/src/lib.rs:132-136](), [crates/tui/src/tui/approval.rs:107-147]().

---

### Execution Policy Engine (`codewhale-execpolicy`)

The `codewhale-execpolicy` crate defines the logic for hierarchical permission rulesets [crates/execpolicy/src/lib.rs:1-5]().

#### Ruleset Layers
Policies are organized into three priority layers in the `RulesetLayer` enum. Higher ordinals override lower ones [crates/execpolicy/src/lib.rs:10-18]():
*   `BuiltinDefault` (0): Shipped with CodeWhale [crates/execpolicy/src/lib.rs:15](), [crates/execpolicy/src/lib.rs:36-43]().
*   `Agent` (1): Defined by the agent for sub-task boundaries [crates/execpolicy/src/lib.rs:16](), [crates/execpolicy/src/lib.rs:46-53]().
*   `User` (2): Explicit user configuration [crates/execpolicy/src/lib.rs:17](), [crates/execpolicy/src/lib.rs:55-63]().

#### Approval Requirements (`ExecApprovalRequirement`)
The engine returns one of three decisions for any given tool invocation via the `ExecApprovalRequirement` enum [crates/execpolicy/src/lib.rs:190-211]():
*   `Skip`: Execution allowed without approval [crates/execpolicy/src/lib.rs:192-197]().
*   `NeedsApproval`: Requires human intervention with a specific `reason` [crates/execpolicy/src/lib.rs:199-206]().
*   `Forbidden`: Blocked by policy [crates/execpolicy/src/lib.rs:208-211]().

**Sources:** [crates/execpolicy/src/lib.rs:10-211]().

---

### Command Safety & Bash Arity

For shell execution (`exec_shell`), the system performs pre-execution analysis to detect potentially dangerous patterns.

#### Arity-Aware Matching
The `bash_arity` module and `BashArityDict` allow the system to understand the structure of shell commands [crates/execpolicy/src/bash_arity.rs:1-7](). The `BashArityDict` encodes how many positional words form a canonical prefix, ensuring that flags do not bypass prefix matching.

| Input Tokens | Arity | Canonical Prefix |
| :--- | :--- | :--- |
| `["git", "checkout", "main"]` | 2 | `"git checkout"` |
| `["npm", "run", "dev"]` | 3 | `"npm run"` |
| `["cargo", "build", "--release"]` | 2 | `"cargo build"` |

**Sources:** [crates/execpolicy/src/bash_arity.rs:1-7](), [crates/execpolicy/src/lib.rs:104-106]().

---

### Approval System & UI

When a tool requires approval, the TUI constructs an `ApprovalRequest` containing tool metadata, risk classification, and impact summaries [crates/tui/src/tui/approval.rs:121-147]().

#### Risk Classification
Tools are categorized by `RiskLevel` to determine the UI treatment [crates/tui/src/tui/approval.rs:43-45]():
*   **Benign**: Read-only operations, MCP discovery, query-only network [crates/tui/src/tui/approval.rs:14-16]().
*   **Destructive**: File writes, shell commands, patches, and unclassified tools [crates/tui/src/tui/approval.rs:17-22]().

#### Approval Modes
The `ApprovalMode` enum governs the global behavior of the system [crates/tui/src/tui/approval.rs:49-59]():
*   `Suggest`: (Default) Asks for approval for non-safe tools [crates/tui/src/tui/approval.rs:55-56]().
*   `Auto`: Automatically reviews risky tool calls before deciding whether to ask [crates/tui/src/tui/approval.rs:50-51]().
*   `Bypass`: YOLO mode; bypasses approvals entirely [crates/tui/src/tui/approval.rs:52-53]().
*   `Never`: Blocks all tools requiring approval [crates/tui/src/tui/approval.rs:57-58]().

**Sources:** [crates/tui/src/tui/approval.rs:14-59](), [crates/tui/src/tui/approval.rs:121-147]().

---

### Approval Cache & Fingerprinting

To minimize user fatigue, the system stores decisions made within a session.

#### Scoping Decisions
`ApprovalRequest` includes two types of fingerprints for caching [crates/tui/src/tui/approval.rs:136-140]():
1.  **`approval_key`**: Exact-argument fingerprint used to scope denials [crates/tui/src/tui/approval.rs:136-137]().
2.  **`approval_grouping_key`**: Lossy, arity-aware fingerprint. Approving this key allows later flag variants (e.g., approving `cargo build` covers `cargo build --release`) [crates/tui/src/tui/approval.rs:138-140]().

**Sources:** [crates/tui/src/tui/approval.rs:136-140]().

---

### Large Output Routing & Spillover

#### Large Output Router
The `large_output_router` manages tool outputs that exceed token limits. It makes spillover decisions to either truncate, summarize, or redirect large outputs to prevent context window overflow. This is critical for tools like `exec_shell` or `read_file` that might return megabytes of data.

#### UI Representation
Large outputs are often rendered as "Activity Detail" or routed to a pager [crates/tui/src/tui/ui.rs:156-163](). The `SummarizeToolOutput` logic provides a condensed view in the transcript while keeping the full content accessible [crates/tui/src/tui/ui.rs:142-143]().

**Sources:** [crates/tui/src/tui/ui.rs:142-163]().

---

### System Integration Diagrams

#### Policy Evaluation Flow
This diagram maps the conceptual policy decisions to the code entities within the `codewhale-execpolicy` crate.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: 'Only allow git commands'"]
        Mode["AskForApproval Mode"]
    end

    subgraph "Code Entity Space"
        Ruleset["Ruleset (User/Agent/Builtin)"]
        AskRule["ToolAskRule (tool, command, path)"]
        Action["PermissionAction (Allow/Ask/Deny)"]
        
        Ruleset -->|Contains| AskRule
        AskRule -->|Resolves to| Action
    end

    UserIntent -->|Populates| Ruleset
    Mode -->|Configures| Action
```
**Sources:** [crates/execpolicy/src/lib.rs:12-18](), [crates/execpolicy/src/lib.rs:73-82](), [crates/execpolicy/src/lib.rs:101-113]().

#### Approval Decision Association
This diagram illustrates how tool calls are associated with approval requirements and cached decisions in the TUI.

```mermaid
graph LR
    subgraph "Code Entities"
        ToolCall["ToolCall"]
        Req["ApprovalRequest"]
        Decision["ReviewDecision"]
        Widget["ApprovalWidget"]
    end

    subgraph "Logic Flow"
        Eval["Policy Engine Eval"]
        Cache{"ApprovalCache Check"}
        
        ToolCall --> Eval
        Eval -->|NeedsApproval| Cache
        Cache -->|Miss| Req
        Req --> Widget
        Widget -->|User Keypress| Decision
    end
```
**Sources:** [crates/execpolicy/src/lib.rs:190-211](), [crates/tui/src/tui/approval.rs:107-147]().

---

# Page: Sandbox & Security

# Sandbox & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/child_env.rs](crates/tui/src/child_env.rs)
- [crates/tui/src/eval.rs](crates/tui/src/eval.rs)
- [crates/tui/src/sandbox/mod.rs](crates/tui/src/sandbox/mod.rs)
- [crates/tui/src/sandbox/policy.rs](crates/tui/src/sandbox/policy.rs)
- [crates/tui/src/sandbox/seatbelt.rs](crates/tui/src/sandbox/seatbelt.rs)
- [crates/tui/src/sandbox/seccomp.rs](crates/tui/src/sandbox/seccomp.rs)
- [crates/tui/src/sandbox/windows.rs](crates/tui/src/sandbox/windows.rs)
- [crates/tui/src/shell_dispatcher.rs](crates/tui/src/shell_dispatcher.rs)
- [crates/tui/src/snapshot/mod.rs](crates/tui/src/snapshot/mod.rs)
- [crates/tui/src/snapshot/prune.rs](crates/tui/src/snapshot/prune.rs)
- [crates/tui/src/snapshot/repo.rs](crates/tui/src/snapshot/repo.rs)
- [crates/tui/src/test_support.rs](crates/tui/src/test_support.rs)
- [crates/tui/src/tools/shell.rs](crates/tui/src/tools/shell.rs)
- [crates/tui/src/tools/shell/tests.rs](crates/tui/src/tools/shell/tests.rs)
- [crates/tui/src/tools/spec.rs](crates/tui/src/tools/spec.rs)
- [crates/tui/src/tools/web_run.rs](crates/tui/src/tools/web_run.rs)
- [crates/tui/src/tools/web_search.rs](crates/tui/src/tools/web_search.rs)
- [crates/tui/src/tui/pager.rs](crates/tui/src/tui/pager.rs)
- [crates/tui/src/tui/ui/activity_detail.rs](crates/tui/src/tui/ui/activity_detail.rs)

</details>



CodeWhale implements a multi-layered security model designed to protect the host system from potentially destructive or unauthorized actions performed by the LLM agent. This system encompasses platform-specific sandboxing, network egress control, environment sanitization, and a durable audit log for transparency.

## Sandboxing Architecture

The sandboxing system is managed by the `SandboxManager` [crates/tui/src/sandbox/mod.rs:47]() and driven by `SandboxPolicy` [crates/tui/src/sandbox/mod.rs:54](). It provides a unified interface for executing commands across different operating systems while utilizing the strongest available isolation mechanism for each platform.

### Platform Implementations

| Platform | Mechanism | Capability |
| :--- | :--- | :--- |
| **macOS** | Seatbelt (sandbox-exec) | Mandatory Access Control via SBPL profiles [crates/tui/src/sandbox/mod.rs:11-12](). |
| **Linux** | Landlock / Seccomp / Bubblewrap | Filesystem access control (Landlock), syscall filtering (Seccomp), and process isolation (Bubblewrap) [crates/tui/src/sandbox/mod.rs:38-46](). |
| **Windows** | Job Objects | Process-tree containment and resource limits [crates/tui/src/sandbox/mod.rs:13-15](). |

### macOS Seatbelt Profile Generation
On macOS, CodeWhale generates dynamic Seatbelt (SBPL) profiles. The `create_seatbelt_args` function [crates/tui/src/sandbox/seatbelt.rs:117-137]() constructs a profile that denies all access by default and selectively allows core operations, filesystem access, and network egress based on the `SandboxPolicy` [crates/tui/src/sandbox/seatbelt.rs:140-160](). It specifically handles `CARGO_HOME` to allow Rust toolchains to function within the sandbox [crates/tui/src/sandbox/seatbelt.rs:187-195]().

### Linux Landlock & Seccomp
On Linux, the system attempts to use Landlock for fine-grained filesystem restriction [crates/tui/src/sandbox/mod.rs:39](). It also supports Seccomp for syscall filtering to prevent the execution of dangerous system calls [crates/tui/src/sandbox/mod.rs:42](). Additionally, `bwrap` (Bubblewrap) is supported for process isolation [crates/tui/src/sandbox/mod.rs:45]().

### Windows Path-Safety & Hardening
Windows isolation focuses on Job Objects to ensure that when a shell command is cancelled, the entire process tree is terminated [crates/tui/src/tools/shell.rs:29-33](). It also handles shell-quoting nuances to prevent command injection when passing arguments to `cmd.exe` or `pwsh.exe` [crates/tui/src/shell_dispatcher.rs:182-199](). To ensure correct output, it forces UTF-8 encoding via `chcp 65001` or PowerShell directives [crates/tui/src/sandbox/mod.rs:92-108]().

Sources: [crates/tui/src/sandbox/mod.rs:1-132](), [crates/tui/src/tools/shell.rs:24-36](), [crates/tui/src/shell_dispatcher.rs:178-200](), [crates/tui/src/sandbox/seatbelt.rs:117-195]().

---

## Network Policy & SSRF Protection

CodeWhale implements a `NetworkPolicyDecider` [crates/tui/src/tools/web_search.rs:18]() to govern outbound requests, particularly for the `fetch_url` tool, `web_search`, and `web.run`.

### SSRF Defense in Web Tools
To prevent Server-Side Request Forgery (SSRF), tools like `web_search` and `web_run` perform several checks:
1.  **Host Policy Check**: `check_policy` evaluates the target host against the `NetworkPolicyDecider` before initiating search or fetch operations [crates/tui/src/tools/web_search.rs:42-56]().
2.  **Decision Mapping**: Evaluates hosts as `Allow`, `Deny`, or `Prompt` [crates/tui/src/tools/web_search.rs:46-55]().
3.  **Restricted Environments**: Plan mode often runs shell commands in a network-restricted sandbox [crates/tui/src/tools/shell/tests.rs:104-113]().

### Network Egress Control
The `ToolContext` carries a `shell_network_denied_hint` to provide user-facing feedback when a sandbox policy intentionally blocks outbound access [crates/tui/src/tools/spec.rs:178]().

Sources: [crates/tui/src/tools/web_search.rs:42-56](), [crates/tui/src/tools/shell/tests.rs:102-113](), [crates/tui/src/tools/spec.rs:173-178](), [crates/tui/src/tools/web_run.rs:10-15]().

---

## Workspace Trust & Boundaries

Security is enforced through explicit trust boundaries and environment sanitization.

### Environment Sanitization
When spawning child processes, CodeWhale clears the parent environment and injects only an allowlisted set of variables via `sanitized_child_env` [crates/tui/src/child_env.rs:33-55]().
*   **Base Allowlist**: Includes `PATH`, `HOME`, `USER`, and terminal info [crates/tui/src/child_env.rs:141-168]().
*   **Toolchain Context**: Preserves Windows-specific toolchain variables (e.g., `VSINSTALLDIR`, `LIB`) to ensure `cargo build` works within the sandbox [crates/tui/src/child_env.rs:176-188]().
*   **Secret Scrubbing**: Explicitly drops parent env so secret-bearing vars (`AWS_*`, `*_API_KEY`, `GITHUB_TOKEN`) are not silently exported [crates/tui/src/child_env.rs:102-103]().
*   **MCP Isolation**: `sanitized_mcp_env` provides a slightly wider allowlist for configured MCP servers while still dropping secrets [crates/tui/src/child_env.rs:104-124]().

### Trust Mode
The `ToolContext` includes a `trust_mode` flag [crates/tui/src/tools/spec.rs:159](). When false, tools are restricted to operations within the `workspace` root [crates/tui/src/tools/spec.rs:147]().

Sources: [crates/tui/src/child_env.rs:33-209](), [crates/tui/src/tools/spec.rs:145-182](), [crates/tui/src/tools/shell.rs:43-50]().

---

## Security Data Flow

The following diagram illustrates how a tool execution request passes through security layers before reaching the OS.

### Tool Execution Security Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Tool Call Request"]
    end

    subgraph "Code Entity Space"
        B["Engine::handle_deepseek_turn"]
        C["ApprovalWidget / ApprovalRequirement"]
        D["CommandSpec / SandboxPolicy"]
        E["ShellManager / ShellChild"]
        F["ShellDispatcher / Command::spawn"]
    end

    A --> B
    B --> C
    C -- "If Approved" --> D
    D --> E
    E --> F
    F -- "macOS" --> G["sandbox-exec (Seatbelt)"]
    F -- "Linux" --> H["Landlock / Seccomp / Bubblewrap"]
    F -- "Windows" --> I["Job Object"]
```
Sources: [crates/tui/src/sandbox/mod.rs:62-84](), [crates/tui/src/tools/shell.rs:44-50](), [crates/tui/src/shell_dispatcher.rs:107-131](), [crates/tui/src/tools/spec.rs:29-32]().

---

## Execution Policy & Approval System

The `codewhale-execpolicy` crate provides the logic for determining if a command requires human approval based on the `ApprovalRequirement` level.

### Approval Rules
The `ApprovalRequirement` determines if a tool can run automatically:
*   **`Auto`**: Commands allowed without asking (e.g., read-only git commands like `git status -s`) [crates/tui/src/tools/shell/tests.rs:157-158]().
*   **`Required`**: Commands requiring user confirmation (e.g., `cargo build`, `interactive` shells, or background jobs) [crates/tui/src/tools/shell/tests.rs:178-181]().

### Read-Only Enforcement
CodeWhale can enforce a `ShellPolicy::ReadOnly` [crates/tui/src/worker_profile.rs] via the `ToolContext`. If a command like `cargo build` is attempted under a read-only policy, the `ExecShellTool` will reject it before execution [crates/tui/src/tools/shell/tests.rs:212-223]().

### Sandbox/Security Mapping
```mermaid
graph LR
    subgraph "Security Components"
        P["SandboxPolicy"]
        S["CommandSpec"]
        M["ShellPolicy"]
        WT["ToolContext"]
    end

    subgraph "Implementation Entities"
        SB["seatbelt.rs"]
        LL["landlock.rs"]
        SC["seccomp.rs"]
        BW["bwrap.rs"]
        WJ["windows.rs"]
        SD["shell_dispatcher.rs"]
        TS["tools/shell.rs"]
    end

    P --> S
    S --> WT
    WT -- "target_os = macos" --> SB
    WT -- "target_os = linux" --> LL
    WT -- "target_os = linux" --> SC
    WT -- "target_os = linux" --> BW
    WT -- "target_os = windows" --> WJ
    WT --> SD
    SD --> TS
```
Sources: [crates/tui/src/sandbox/mod.rs:54-84](), [crates/tui/src/tools/spec.rs:145-182](), [crates/tui/src/tools/shell.rs:1-50](), [crates/tui/src/shell_dispatcher.rs:1-100](), [crates/tui/src/tools/shell/tests.rs:149-224]().

---

## Audit Log & Activity Detail

Security events and tool executions are tracked to provide transparency to the user.

*   **Activity Detail**: The TUI provides a "Reasoning Timeline" and "Activity Detail" pager (accessible via `Ctrl+O` or `v` for raw details) to inspect exactly what tools were called and their outputs [crates/tui/src/tui/ui/activity_detail.rs:23-62]().
*   **Shell Dispatcher Log**: If `SHELL_DISPATCHER_LOG` is set, all command executions are logged with timestamps and the shell kind used [crates/tui/src/shell_dispatcher.rs:134-150]().
*   **Snapshots**: The `SnapshotRepo` provides a side-git repository in `~/.deepseek/snapshots/` to track workspace changes, allowing for rollback if an agent performs unauthorized edits [crates/tui/src/snapshot/repo.rs:1-13]().

Sources: [crates/tui/src/tui/ui/activity_detail.rs:1-62](), [crates/tui/src/shell_dispatcher.rs:133-169](), [crates/tui/src/snapshot/repo.rs:1-13]().

---

# Page: MCP (Model Context Protocol)

# MCP (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/mcp/Cargo.toml](crates/mcp/Cargo.toml)
- [crates/tui/src/mcp.rs](crates/tui/src/mcp.rs)
- [crates/tui/src/mcp/headers.rs](crates/tui/src/mcp/headers.rs)
- [crates/tui/src/mcp/oauth.rs](crates/tui/src/mcp/oauth.rs)
- [crates/tui/src/mcp/sse.rs](crates/tui/src/mcp/sse.rs)
- [crates/tui/src/mcp/stdio.rs](crates/tui/src/mcp/stdio.rs)
- [crates/tui/src/mcp/streamable_http.rs](crates/tui/src/mcp/streamable_http.rs)
- [crates/tui/src/mcp/tests.rs](crates/tui/src/mcp/tests.rs)
- [crates/tui/src/tools/plugin.rs](crates/tui/src/tools/plugin.rs)
- [docs/MCP.md](docs/MCP.md)

</details>



CodeWhale integrates with external tool servers via the **Model Context Protocol (MCP)**. This allows the agent to extend its capabilities beyond built-in tools by connecting to local or remote processes that expose specialized tools, resources, and prompts.

## Architecture & Integration

The MCP subsystem is primarily implemented in `crates/tui/src/mcp.rs` and the `codewhale-mcp` crate [crates/mcp/Cargo.toml:1-13](). It provides a connection pooling mechanism for server reuse and automatic tool discovery via the `tools/list` capability [crates/tui/src/mcp.rs:1-6](). Discovered tools are dynamically namespaced as `mcp_<server_name>_<tool_name>`.

### Data Flow and Lifecycle
1.  **Initialization**: On startup, the `McpPool` reads the configuration from `mcp.json`.
2.  **Discovery**: For each enabled server, CodeWhale initiates a connection and calls `tools/list` to discover available capabilities [crates/tui/src/mcp.rs:4-6]().
3.  **Execution**: When the LLM calls an MCP tool, the `McpPool` routes the request to the specific `McpTransport`.
4.  **Security**: Tool calls are passed through the standard `codewhale-execpolicy` approval framework. Stdio servers are launched with a sanitized environment to prevent secret leakage via `child_env::apply_to_tokio_command_mcp` [crates/tui/src/mcp/stdio.rs:91]().

### Connection Management
CodeWhale uses an `McpPool` to manage multiple server connections. Each connection is wrapped in a transport layer that handles protocol framing and JSON-RPC serialization.

| Transport | Implementation | Description |
| :--- | :--- | :--- |
| **Stdio** | `StdioTransport` | Spawns a child process and communicates via `stdin`/`stdout`. Supports stderr capture for diagnostics [crates/tui/src/mcp/stdio.rs:13-21](). |
| **SSE** | `SseTransport` | Connects to a remote URL using Server-Sent Events for the server-to-client stream [crates/tui/src/mcp/sse.rs:12-21](). |
| **Streamable HTTP** | `StreamableHttpTransport` | Modern MCP HTTP transport that manages `Mcp-Session-Id` for request correlation [crates/tui/src/mcp/streamable_http.rs:13-25](). |

**Code Entity Relationship: MCP Transport**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MCP Server"]
        B["Tool Discovery"]
        C["Tool Execution"]
    end

    subgraph "Code Entity Space"
        D["McpConfig"]
        E["McpPool"]
        F["McpTransport (Trait)"]
        G["StdioTransport"]
        H["StreamableHttpTransport"]
        I["SseTransport"]
    end

    A -- "Defined in" --> D
    D -- "Managed by" --> E
    E -- "Uses" --> F
    F -- "Implemented by" --> G
    F -- "Implemented by" --> H
    F -- "Implemented by" --> I
    B -- "Triggers" --> E
    C -- "Invokes Tool" --> E
```
Sources: [crates/tui/src/mcp.rs:1-30](), [crates/tui/src/mcp/stdio.rs:13-21](), [crates/tui/src/mcp/streamable_http.rs:13-25](), [crates/tui/src/mcp/sse.rs:12-21]()

---

## Configuration (`mcp.json`)

The configuration defines the external servers CodeWhale should connect to. It is typically stored in the user's config directory.

### Configuration Structure
The `McpConfig` struct supports global timeouts and a map of server definitions [crates/tui/src/mcp/tests.rs:73-80]().

*   **Timeouts**: Configured via `McpTimeouts` which includes `connect_timeout` (default 10s), `execute_timeout` (default 60s), and `read_timeout` (default 120s) [crates/tui/src/mcp/tests.rs:75-77]().
*   **Server Fields (`McpServerConfig`)**:
    *   `command`: The executable to run for stdio servers [crates/tui/src/mcp/stdio.rs:68]().
    *   `args`: Command-line arguments [crates/tui/src/mcp/stdio.rs:70]().
    *   `env`: Environment variables with support for `${NAME}` placeholder expansion [crates/tui/src/mcp.rs:83-85]().
    *   `url`: Remote endpoint for SSE/HTTP servers [crates/tui/src/mcp/streamable_http.rs:15]().
    *   `headers`: Custom HTTP headers for static credentials [crates/tui/src/mcp/headers.rs:49-65]().

### Environment Variable Expansion
To avoid storing secrets in cleartext, CodeWhale supports `${NAME}` placeholders in the `env` and `headers` sections of the MCP config [crates/tui/src/mcp.rs:53-56](). These are expanded at runtime using `expand_env_placeholders` [crates/tui/src/mcp.rs:61-82]().

Sources: [crates/tui/src/mcp.rs:51-82](), [crates/tui/src/mcp/tests.rs:73-107]()

---

## OAuth and Authentication

CodeWhale supports complex authentication for remote MCP servers, including Bearer tokens and full OAuth2 flows [crates/tui/src/mcp/oauth.rs:25-32]().

### OAuth Runtime
The `McpOAuthRuntime` manages the lifecycle of OAuth credentials [crates/tui/src/mcp/oauth.rs:84-87]().
*   **Token Storage**: Tokens are persisted as `StoredMcpOAuthTokens` [crates/tui/src/mcp/oauth.rs:62-70]().
*   **Automatic Refresh**: The system checks if tokens need refreshing before tool execution using `refresh_if_needed` [crates/tui/src/mcp/oauth.rs:216-220]().
*   **Interactive Login**: Users can initiate authentication for servers requiring OAuth, often prompted by `auth_required_login_hint` [crates/tui/src/mcp/oauth.rs:55-59]().

### Authentication Precedence
Authorization is applied in a specific order:
1. `headers` and `env_headers` (static/env-derived).
2. `bearer_token_env_var` (if configured).
3. Stored OAuth credentials managed by `McpOAuthRuntime` [crates/tui/src/mcp/oauth.rs:145-162]().

Sources: [crates/tui/src/mcp/oauth.rs:25-220]()

---

## TUI Manager and Commands

CodeWhale provides an interactive `/mcp` manager within the TUI and a suite of CLI commands for lifecycle management.

### The `/mcp` TUI Manager
The `/mcp` slash command allows users to manage MCP servers directly from the interface [docs/MCP.md:67-70](). It provides a compact view of server health, transport type, and discovered tools [docs/MCP.md:68-70]().

Supported in-TUI actions include [docs/MCP.md:72-86]():
*   `/mcp init`: Bootstraps the config file.
*   `/mcp add <stdio|http> <name> <cmd|url>`: Registers a new server.
*   `/mcp enable/disable <name>`: Toggles server status.
*   `/mcp reload`: Refreshes the manager snapshot and reconnects servers.

### CLI Management Commands
The `codewhale mcp` subcommand (aliased as `codewhale-tui mcp`) provides operations to manage the configuration from the terminal [docs/MCP.md:51-63]():
*   `mcp init`: Initialize the MCP configuration [docs/MCP.md:44]().
*   `mcp add`: Add a new server (stdio or URL) [docs/MCP.md:54-56]().
*   `mcp login <name>`: Initiates OAuth flow for a remote server [docs/MCP.md:57]().
*   `mcp validate`: Validates connectivity and tool discovery [docs/MCP.md:62]().

Sources: [docs/MCP.md:44-86](), [crates/tui/src/mcp.rs:40-51]()

---

## Running CodeWhale as an MCP Server

CodeWhale can act as an MCP server itself, allowing other MCP-compatible clients (like Claude Desktop or Zed) to use its built-in tools [crates/mcp/Cargo.toml:7-8]().

### Entrypoint: `serve --mcp`
When run with `codewhale serve --mcp`, the process enters a mode where it listens for JSON-RPC requests over stdio following the MCP specification [docs/MCP.md:9-10](). The `codewhale mcp-server` command serves as an equivalent entrypoint for the split CLI [docs/MCP.md:12-13]().

**Comparison of Server Modes**
| Mode | Protocol | Primary Use Case |
| :--- | :--- | :--- |
| `serve --mcp` | MCP stdio | Tool server for MCP clients (e.g., Claude Desktop, Zed) |
| `serve --http` | HTTP/SSE | Runtime API for external integrations (Feishu/Telegram bridges) |
| `serve --acp` | ACP stdio | Editor agent integration (specifically for Zed ACP) |

**Code Entity Relationship: Server Modes**
```mermaid
graph LR
    subgraph "CLI Dispatcher"
        CMD["codewhale-cli"]
    end

    subgraph "Server Logic"
        MCP["McpServer (codewhale-mcp)"]
        HTTP["run_http_server (codewhale-app-server)"]
        ACP["run_acp_server (codewhale-cli)"]
    end

    CMD -- "serve --mcp" --> MCP
    CMD -- "serve --http" --> HTTP
    CMD -- "serve --acp" --> ACP

    MCP -- "stdio" --> Client1["MCP Client"]
    HTTP -- "SSE/JSON" --> Client2["Web/Mobile App"]
    ACP -- "stdio" --> Client3["Zed Editor"]
```
Sources: [crates/mcp/Cargo.toml:1-13](), [docs/MCP.md:9-13]()

---

## Security and Sandboxing

MCP integration includes several layers of security to prevent unauthorized access or data exfiltration.

### Header Safety
For HTTP transports, CodeWhale filters custom headers using `is_safe_custom_header`. It rejects reserved headers like `Accept` and `Content-Type` to prevent protocol interference, and blocks any values containing control characters like `\r` or `\n` to defend against response-splitting attacks [crates/tui/src/mcp/headers.rs:38-47]().

### Stderr Capture
For `StdioTransport`, a background task drains the child's `stderr` into a bounded `StderrTail` ring buffer [crates/tui/src/mcp/stdio.rs:17-20](). This ensures that if a server crashes, diagnostic breadcrumbs are preserved [crates/tui/src/mcp/stdio.rs:105-108]().

### Masking and Redaction
The MCP implementation includes utility functions to prevent leaking secrets in logs:
*   **URL Masking**: `mask_url_secrets` replaces embedded credentials (e.g., `user:pass@host`) with `***` [crates/tui/src/mcp.rs:106-116]().
*   **Proxy Redaction**: `redact_proxy_userinfo` strips userinfo from proxy URLs before logging [crates/tui/src/mcp.rs:125-150]().
*   **Body Redaction**: `redact_body_preview` scans error response bodies for "Bearer" tokens or `api_key=` patterns [crates/tui/src/mcp.rs:154-175]().

Sources: [crates/tui/src/mcp.rs:106-175](), [crates/tui/src/mcp/stdio.rs:17-40](), [crates/tui/src/mcp/headers.rs:38-47]()

---

# Page: Sub-Agents, RLM & Skills

# Sub-Agents, RLM & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [docs/MODES.md](docs/MODES.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)

</details>



CodeWhale provides three primary mechanisms for extending its capabilities and delegating complex tasks: **Sub-Agents** for parallel background orchestration, **RLM (Recursive Language Model)** for processing massive context via Python-managed sessions, and **Skills** for modular, instruction-based plugin extension.

## Sub-Agent Orchestration

Sub-agents are persistent background instances of the agent loop. A parent agent can delegate focused tasks to a sub-agent, receiving an `agent_id` immediately while the parent continues its own work [docs/SUBAGENTS.md:3-6](). Sub-agents run with a filtered toolset and inherit the workspace configuration from the main session [crates/tui/src/tools/subagent/mod.rs:4-6]().

### Role Taxonomy
The system uses a taxonomy of roles to define how a sub-agent approaches a task. These roles define the system-prompt posture [docs/SUBAGENTS.md:36-38]() and include:
*   **`general`**: Flexible, general-purpose tasks [docs/SUBAGENTS.md:55]().
*   **`explore`**: Read-only reconnaissance to map codebases [docs/SUBAGENTS.md:56]().
*   **`plan`**: Analysis and strategy production without execution [docs/SUBAGENTS.md:57]().
*   **`review`**: Read-and-grade existing changes [docs/SUBAGENTS.md:58]().
*   **`implementer`**: Tightly scoped code changes and rewrites [docs/SUBAGENTS.md:59]().
*   **`verifier`**: Focused on running tests and reporting outcomes [docs/SUBAGENTS.md:60]().
*   **`custom`**: Explicitly constrained tool allowlist [docs/SUBAGENTS.md:61]().

### Key Orchestration Surface
The primary model-facing surface is the single `agent` tool [crates/tui/src/tools/subagent/mod.rs:7-9]().
*   **Context Forking**: Supports `fork_context: true` to preserve DeepSeek prefix-cache reuse while giving the child the parent's current request prefix [docs/SUBAGENTS.md:69-77]().
*   **Mailbox**: Sub-agents communicate events (progress, completion, token usage) via a `Mailbox` event stream [crates/tui/src/tools/subagent/mailbox.rs:30-75]().
*   **Durable State**: The `SubAgentManager` maintains state across restarts using `subagents.v1.json` [crates/tui/src/tools/subagent/mod.rs:134-135]().
*   **Worktree Isolation**: Supports `worktree: true` to launch children in isolated git checkouts under `.codewhale-worktrees/` [docs/SUBAGENTS.md:91-97]().
*   **Concurrency**: Managed via `MAX_SUBAGENTS` [crates/tui/src/tools/subagent/mod.rs:28-28]() and launch slots [crates/tui/src/tools/subagent/mod.rs:138-138]().

For details, see [Sub-Agent Orchestration](#5.1).

**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-135](), [docs/SUBAGENTS.md:1-140](), [crates/tui/src/tools/subagent/mailbox.rs:1-75]()

---

## RLM (Recursive Language Model) Sessions

RLM sessions provide a persistent Python REPL environment designed to handle inputs that exceed the standard context window (e.g., massive document corpora or RAG-heavy tasks) [docs/TOOL_SURFACE.md:30](). Instead of loading the entire text into the prompt, RLM keeps the data as symbolic state in a Python environment.

### Operational Flow
1.  **`rlm_open`**: Loads a large file, URL, or string into a named Python context [docs/MODES.md:58]().
2.  **`rlm_eval`**: Executes Python code to perform deterministic analysis or semantic sub-queries [docs/MODES.md:58]().
3.  **`handle_read`**: Projects specific slices of data from a `VarHandle` (symbolic reference) back into the main transcript [docs/TOOL_SURFACE.md:30](), [crates/tui/src/tools/subagent/mod.rs:36-36]().
4.  **`rlm_configure`**: Adjusts runtime feedback for the RLM session [docs/MODES.md:58]().
5.  **`rlm_close`**: Releases the session resources [docs/MODES.md:58]().

The RLM bridge manages the turn loop between the LLM and the persistent Python process, supporting bounded projections to avoid context overflow.

For details, see [RLM (Recursive Language Model) Sessions](#5.2).

**Sources:** [docs/TOOL_SURFACE.md:30-31](), [crates/tui/src/tools/subagent/mod.rs:36-36](), [docs/MODES.md:54-58]()

---

## Skills System

Skills are modular plugins defined by `SKILL.md` files. They allow users to install curated sets of instructions and tool-use patterns without modifying the core codebase [crates/tui/src/skills/mod.rs:1-4]().

### Skill Discovery & Registry
*   **`SkillRegistry`**: Discovers skills recursively in directories like `~/.codewhale/skills` or `<workspace>/.agents/skills` [crates/tui/src/skills/mod.rs:31-42]().
*   **`SKILL.md`**: A markdown file containing frontmatter (name, description) and the instruction body [crates/tui/src/skills/mod.rs:69-85]().
*   **`load_skill`**: A dedicated tool to fetch a skill's body and its companion files into the context [crates/tui/src/tools/skill.rs:1-25]().
*   **Built-in Skills**: Includes system skills like `skill-creator`, `plugin-creator`, and `mcp-builder` [crates/tui/src/skills/mod.rs:15-15]().

### Management Commands
*   **/skill <name>**: Invokes a specific skill using the command dispatch pipeline.
*   **Localization**: Skills support `description_<tag>` frontmatter for locale-specific descriptions (e.g., `description_zh`) [crates/tui/src/skills/mod.rs:72-78]().

For details, see [Skills System](#5.3).

**Sources:** [crates/tui/src/skills/mod.rs:1-120](), [crates/tui/src/tools/skill.rs:1-100]()

---

## Agent Fleet & WhaleFlow

The **Agent Fleet** is a local-first control plane for durable multi-worker runs. It uses a `fleet.jsonl` ledger to track worker lifecycle states (queued, running, completed, failed) [docs/SUBAGENTS.md:8-13]().

*   **Fleet Commands**: Managed via `codewhale fleet` CLI commands.
*   **WhaleFlow**: A Starlark-based workflow orchestration layer that sits above Fleet, allowing for programmable, multi-agent pipelines [docs/MODES.md:7-9]().
*   **Worker Records**: The `SubAgentManager` tracks `AgentWorkerRecord` entries which include usage metrics, event history, and recommended actions [crates/tui/src/tools/subagent/tests.rs:99-128]().
*   **Cost Tracking**: Background usage is reported via a process-wide cost-accrual side-channel [crates/tui/src/cost_status.rs:1-21]().

For details, see [Agent Fleet & WhaleFlow](#5.4).

**Sources:** [docs/SUBAGENTS.md:8-22](), [crates/tui/src/tools/subagent/tests.rs:68-155](), [docs/MODES.md:7-20](), [crates/tui/src/cost_status.rs:1-40]()

---

## Architecture: Delegation & Extension

The following diagram illustrates how the `Engine` delegates work to Sub-Agents and background tasks, and how the UI reflects these states.

### System Delegation Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message / Turn"]
    end

    subgraph "Code Entity Space (codewhale-tui)"
        Engine["Engine Loop (handle_deepseek_turn)"]
        SubAgentManager["SubAgentManager (crates/tui/src/tools/subagent/mod.rs)"]
        AgentWorkerRecord["AgentWorkerRecord (struct)"]
        SubAgentStateFile["SUBAGENT_STATE_FILE (subagents.v1.json)"]
        Mailbox["Mailbox (crates/tui/src/tools/subagent/mailbox.rs)"]
    end

    UserMsg --> Engine
    
    Engine -- "Tool Call: agent" --> SubAgentManager
    SubAgentManager -- "Spawns" --> SubAgentRuntime["SubAgentRuntime (Child)"]
    SubAgentManager -- "Persists" --> SubAgentStateFile
    SubAgentRuntime -- "Publishes" --> Mailbox
    
    SubAgentManager -- "Tracks" --> AgentWorkerRecord
    AgentWorkerRecord -- "Status" --> AgentStatus["AgentWorkerStatus (Queued/Running/etc)"]
```
**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-135](), [crates/tui/src/tools/subagent/tests.rs:99-110](), [crates/tui/src/tools/subagent/mailbox.rs:30-62]()

### Tool Surface Mapping
```mermaid
graph LR
    subgraph "Sub-Agent Tools (crates/tui/src/tools/subagent/mod.rs)"
        T1["agent (open/eval/close)"]
    end

    subgraph "RLM & Handle Tools (docs/TOOL_SURFACE.md)"
        R1["rlm_open"]
        R2["handle_read (projections)"]
        R3["retrieve_tool_result"]
    end

    subgraph "Durable Task Interface (docs/TOOL_SURFACE.md)"
        F1["task_shell_start"]
        F2["task_shell_wait"]
        F3["checklist_write"]
    end

    subgraph "Skill Interface (crates/tui/src/tools/skill.rs)"
        S1["load_skill"]
    end

    T1 --> SubAgentManager["SubAgentManager"]
    R2 --> VarHandle["VarHandle (symbolic ref)"]
    F1 --> FleetLedger["fleet.jsonl (Durable Primitive)"]
    S1 --> SkillRegistry["SkillRegistry (crates/tui/src/skills/mod.rs)"]
```
**Sources:** [crates/tui/src/tools/subagent/mod.rs:7-9](), [docs/TOOL_SURFACE.md:29-30](), [docs/SUBAGENTS.md:8-13](), [docs/TOOL_SURFACE.md:56-57](), [crates/tui/src/tools/skill.rs:40-45]()

---

# Page: Sub-Agent Orchestration

# Sub-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/history.rs](crates/tui/src/tui/history.rs)
- [crates/tui/src/tui/history/tests.rs](crates/tui/src/tui/history/tests.rs)
- [crates/tui/src/tui/mouse_ui.rs](crates/tui/src/tui/mouse_ui.rs)
- [crates/tui/src/tui/subagent_routing.rs](crates/tui/src/tui/subagent_routing.rs)
- [crates/tui/src/tui/tool_routing.rs](crates/tui/src/tui/tool_routing.rs)
- [crates/tui/src/tui/widgets/agent_card.rs](crates/tui/src/tui/widgets/agent_card.rs)
- [crates/tui/src/tui/widgets/tool_card.rs](crates/tui/src/tui/widgets/tool_card.rs)
- [crates/tui/src/tui/widgets/workflow_panel.rs](crates/tui/src/tui/widgets/workflow_panel.rs)
- [docs/MODES.md](docs/MODES.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)

</details>



Sub-agent orchestration in CodeWhale allows the primary agent to delegate complex, parallel, or specialized tasks to independent background workers. This system is managed by the `SubAgentManager` and provides a robust mechanism for context-aware delegation, concurrency control, and real-time event streaming via a mailbox protocol.

## SubAgentManager & Tool Surface

The `SubAgentManager` is the central coordinator for all active sub-agents within a session [crates/tui/src/tools/subagent/mod.rs:1-9](). It manages the lifecycle of worker instances, ensuring they are properly initialized, executed, and cleaned up.

The model-facing surface is the single `agent` tool [crates/tui/src/tools/subagent/mod.rs:7-9](). While older lifecycle tools like `agent_open`, `agent_eval`, and `agent_close` exist in the codebase for backward compatibility and internal recovery, the modern interface is the `agent` tool [crates/tui/src/tools/subagent/mod.rs:7-9]().

### Role Taxonomy
Sub-agents are assigned specific types that influence their system prompt and behavioral posture [crates/tui/src/tools/subagent/mod.rs:43-49](). The `SubAgentType` enum defines these roles, which are mapped to specific `WorkerRuntimeProfile` stances [crates/tui/src/tools/subagent/mod.rs:49]().

| Role | Stance | Writes? | Shell posture | Typical use |
| :--- | :--- | :--- | :--- | :--- |
| `general` | flexible; do whatever the parent says | yes | yes | the default; multi-step tasks |
| `explore` | read-only; map the relevant code fast | no | read-only | "find every call site of `Foo`" |
| `plan` | analyse and produce a strategy | minimal | minimal | "design the migration; don't execute" |
| `review` | read-and-grade with severity scores | no | read-only | "audit this PR for bugs" |
| `implementer` | land a specific change with min edit | yes | yes | "rewrite `bar.rs::Foo::bar` to do X" |
| `verifier` | run tests / validation, report outcome | no | test-focused | "run cargo test --workspace, report" |
| `tool_agent` | specialized Fin-style worker | depends | depends | cheap child calls via `deepseek-v4-flash` |
| `custom` | explicit narrow tool allowlist | depends | depends | locked-down dispatch with hand-picked tools |

**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-150](), [crates/tui/src/tools/subagent/tests.rs:38-65](), [docs/SUBAGENTS.md:52-62](), [docs/MODES.md:54-58]().

## Context Forking & Prefix Caching

When spawning a sub-agent, CodeWhale supports two context modes via the `fork_context` parameter [docs/SUBAGENTS.md:68-76]():

1.  **Fresh Context (`fork_context: false`)**: The sub-agent starts with a clean slate, receiving only its role prompt and the assigned task. This is the default behavior [docs/SUBAGENTS.md:69-70]().
2.  **Forked Context (`fork_context: true`)**: The sub-agent inherits a snapshot of the parent's current request prefix. This includes the parent's prefill/prompt prefix, a structured state snapshot, and then the sub-agent's role instructions [docs/SUBAGENTS.md:71-76]().

### KV Prefix Cache Reuse
Forking is specifically designed to leverage **DeepSeek KV prefix caching**. By providing a byte-identical prefix, the sub-agent can bypass re-processing the initial tokens, significantly reducing latency and cost for parallel perspectives on the same problem [docs/SUBAGENTS.md:72-76](). The runtime keeps the parent prefill/prompt prefix byte-identical where available [docs/SUBAGENTS.md:73-75]().

**Sources:** [docs/SUBAGENTS.md:68-76]().

## The Mailbox Event Stream

Communication between sub-agents and the parent (or UI) is handled via a `Mailbox` event stream [crates/tui/src/tools/subagent/mailbox.rs:1-7](). This allows for real-time progress updates without blocking the parent's execution loop.

### Mailbox Workflow
1.  **Emission**: As a sub-agent performs work, it emits `MailboxMessage` variants (e.g., `Started`, `Progress`, `ToolCallStarted`, `Completed`, `Failed`, `TokenUsage`) [crates/tui/src/tools/subagent/mailbox.rs:30-75]().
2.  **Enveloping**: Messages are wrapped in a `MailboxEnvelope` containing a monotonic sequence number `seq` [crates/tui/src/tools/subagent/mailbox.rs:128-132]().
3.  **Token Tracking**: Incremental token usage is published via `MailboxMessage::TokenUsage` so the parent's cost counter updates live [crates/tui/src/tools/subagent/mailbox.rs:63-74]().

**Sources:** [crates/tui/src/tools/subagent/mod.rs:51-54](), [crates/tui/src/tools/subagent/mailbox.rs:1-132]().

## Concurrency & Whale Nicknames

To prevent resource exhaustion, CodeWhale enforces a **concurrency cap** on sub-agents. The default limit is defined by `MAX_SUBAGENTS` [crates/tui/src/tools/subagent/mod.rs:28](). The `SubAgentManager` uses a `Semaphore` to manage launch slots [crates/tui/src/tools/subagent/mod.rs:17]().

### Whale Nicknames
To make the UI more intuitive, sub-agents are often assigned "friendly names" or nicknames [crates/tui/src/tools/subagent/mod.rs:32](). These nicknames allow the user to distinguish between different active agents in the TUI sidebar and footer [crates/tui/src/tools/subagent/tests.rs:26]().

**Sources:** [crates/tui/src/tools/subagent/mod.rs:17-32](), [crates/tui/src/tools/subagent/tests.rs:11-38]().

## Implementation Diagrams

### Sub-Agent Lifecycle and Data Flow
This diagram illustrates the transition from a natural language request to the code entities managing a sub-agent's execution.

```mermaid
sequenceDiagram
    participant ParentEngine as "Engine::handle_deepseek_turn"
    participant SubAgentManager as "SubAgentManager"
    participant SubAgentRuntime as "SubAgentRuntime"
    participant Mailbox as "Mailbox"
    participant TUIApp as "App"

    ParentEngine->>SubAgentManager: tool_call("agent")
    activate SubAgentManager
    SubAgentManager->>SubAgentRuntime: spawn_supervised()
    activate SubAgentRuntime
    
    loop Sub-Agent Execution
        SubAgentRuntime->>Mailbox: MailboxMessage::Progress
        Mailbox-->>TUIApp: MailboxEnvelope
        TUIApp->>TUIApp: reconcile_subagent_activity_state()
        Note over TUIApp: Update "SubAgentCell"
    end

    Note over SubAgentRuntime: Completion
    SubAgentRuntime->>SubAgentManager: SubAgentStatus::Completed
    deactivate SubAgentRuntime
    SubAgentManager->>ParentEngine: SubAgentResult
    deactivate SubAgentManager
    ParentEngine->>ParentEngine: handle_tool_result()
```
**Sources:** [crates/tui/src/tools/subagent/mod.rs:1-51](), [crates/tui/src/tools/subagent/mailbox.rs:30-75](), [crates/tui/src/tui/subagent_routing.rs:84-86]().

### Context Forking and State Capture
This diagram shows how the parent's context is forked and injected into a sub-agent, leveraging KV prefix caching.

```mermaid
graph TD
    subgraph "Parent_Context"
        ParentPrompt["MessageRequest"]
        ParentState["SubAgentCheckpoint"]
    end

    subgraph "Sub-Agent_Orchestration"
        AgentTool["agent_tool(fork_context: true)"]
        SubAgentRuntime["SubAgentRuntime"]
        SystemPrompt["role_prompt"]
        TaskPrompt["assignment.prompt"]
    end

    ParentPrompt -- "KV Prefix Cache" --> LLM["DeepSeek LLM"]
    ParentState -- "Serialized" --> AgentTool
    AgentTool --> SubAgentRuntime
    SubAgentRuntime -- "Assemble" --> SystemPrompt
    SubAgentRuntime -- "Assemble" --> TaskPrompt
    SystemPrompt & TaskPrompt -- "Appended to Prefix" --> LLM
    LLM -- "Cache Hit" --> SubAgentRuntime
```
**Sources:** [docs/SUBAGENTS.md:68-76](), [crates/tui/src/tools/subagent/mod.rs:120-128]().

## Subagent.done Sentinel Protocol

Sub-agents follow a strict completion protocol. When a sub-agent finishes its task, the parent agent receives a result containing a status and summary [crates/tui/src/tools/subagent/mod.rs:31-37]().

### Completion Lifecycle
1.  **Terminal State**: An agent reaches a terminal state when it produces a final text response (no tool calls), is cancelled, or hits a budget [crates/tui/src/tools/subagent/mod.rs:73-77]().
2.  **Lease Release**: Upon reaching a terminal state, the `release_resident_leases_for` function is called to free any file-level locks held in `RESIDENT_LEASES` [crates/tui/src/tools/subagent/mod.rs:59-71]().
3.  **Transcript Access**: If the summary is insufficient, the parent can use `handle_read` with the provided `transcript_handle` to inspect the sub-agent's full history [docs/TOOL_SURFACE.md:30](). The `SUBAGENT_TRANSCRIPT_MESSAGE_BUDGET_BYTES` constant limits the in-memory tail of these handles [crates/tui/src/tools/subagent/mod.rs:133]().
4.  **Checkpointing**: Checkpoints are produced on every step to allow for continuability; these are stored in `SubAgentCheckpoint` with a bounded message budget (`SUBAGENT_CHECKPOINT_MESSAGE_BUDGET_BYTES`) to prevent RAM bloat [crates/tui/src/tools/subagent/mod.rs:120-128]().

**Sources:** [crates/tui/src/tools/subagent/mod.rs:59-77](), [docs/TOOL_SURFACE.md:30](), [crates/tui/src/tools/subagent/mod.rs:120-135]().

---

# Page: RLM (Recursive Language Model) Sessions

# RLM (Recursive Language Model) Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/repl/mod.rs](crates/tui/src/repl/mod.rs)
- [crates/tui/src/repl/runtime.rs](crates/tui/src/repl/runtime.rs)
- [crates/tui/src/repl/sandbox.rs](crates/tui/src/repl/sandbox.rs)
- [crates/tui/src/rlm/bridge.rs](crates/tui/src/rlm/bridge.rs)
- [crates/tui/src/rlm/mod.rs](crates/tui/src/rlm/mod.rs)
- [crates/tui/src/rlm/prompt.rs](crates/tui/src/rlm/prompt.rs)
- [crates/tui/src/rlm/turn.rs](crates/tui/src/rlm/turn.rs)
- [crates/tui/src/tools/rlm.rs](crates/tui/src/tools/rlm.rs)

</details>



Recursive Language Model (RLM) sessions provide a mechanism for processing inputs that significantly exceed the model's context window by delegating the work to a persistent Python REPL. Based on Algorithm 1 from Zhang et al. (arXiv:2512.24601), the RLM system allows a "root" LLM to manipulate large data structures (like multi-megabyte logs or entire codebases) through bounded symbolic helpers without ever loading the full content into its own context window [crates/tui/src/rlm/mod.rs:1-23]().

## Overview and Purpose

The RLM subsystem replaces one-shot tool execution with a persistent "head/hands" surface. The "head" (the root LLM) emits Python code blocks, while the "hands" (a long-lived Python subprocess) executes that code against a loaded `context` variable [crates/tui/src/tools/rlm.rs:3-6]().

Key capabilities include:
*   **Context Persistence**: Variables, imports, and state persist across multiple rounds of interaction [crates/tui/src/rlm/mod.rs:17-23]().
*   **Bounded Projections**: The model uses helpers like `peek`, `search`, and `chunk` to see only relevant slices of data [crates/tui/src/rlm/prompt.rs:18-33]().
*   **Recursive Delegation**: Python code can call `sub_query` or `sub_rlm` to spawn child LLM instances for semantic sub-tasks [crates/tui/src/rlm/bridge.rs:9-12]().
*   **VarHandle Integration**: Large outputs from the REPL are stored as handles to prevent bloating the parent transcript [crates/tui/src/tools/rlm.rs:31-34]().

## RLM Architecture and Data Flow

The RLM system operates via a bridge that connects the Rust-based Engine to a long-lived Python subprocess. Communication occurs over `stdin`/`stdout` using a sentinel-framed RPC protocol, avoiding the overhead of an HTTP sidecar [crates/tui/src/repl/runtime.rs:1-14]().

### RLM Component Bridge
This diagram illustrates how the `RlmBridge` mediates between the "Natural Language Space" (LLM) and the "Code Entity Space" (Python Runtime).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Engine)"
        A["Root LLM (DeepSeek)"]
        B["RlmTurnResult"]
    end

    subgraph "CodeEntitySpace (crates/tui/src/rlm)"
        C["RlmBridge"]
        D["PythonRuntime (REPL)"]
        E["RlmLlmClient (Trait)"]
    end

    A -- "Emits ```repl" --> C
    C -- "Writes to stdin" --> D
    D -- "RPC Request (__RLM_REQ__)" --> C
    C -- "create_message_boxed()" --> E
    E -- "Child Completion" --> C
    C -- "Writes to stdin (__RLM_RESP__)" --> D
    D -- "Final Result" --> B
```
Sources: [crates/tui/src/rlm/bridge.rs:1-13](), [crates/tui/src/repl/runtime.rs:9-18](), [crates/tui/src/rlm/turn.rs:89-109]()

## The RLM Turn Loop

The `run_rlm_turn` function implements the core state machine. It stages the input content to a temporary file, spawns the `PythonRuntime`, and enters a loop that continues until the model calls `finalize()` or hits an iteration limit [crates/tui/src/rlm/turn.rs:168-212]().

### Iteration Cycle
1.  **Prompt Assembly**: The root LLM is provided with the `rlm_system_prompt` and metadata about the current REPL state [crates/tui/src/rlm/turn.rs:16-18]().
2.  **Execution**: Code inside ` ```repl ` blocks is extracted and sent to `PythonRuntime::execute` [crates/tui/src/repl/sandbox.rs:13-34]().
3.  **RPC Handling**: If the Python code calls `sub_query` or `sub_rlm`, the `RlmBridge` intercepts the request and dispatches it to a child LLM [crates/tui/src/rlm/bridge.rs:86-116]().
4.  **Observation**: The `stdout` from the REPL (truncated to `STDOUT_METADATA_PREVIEW_LEN`) is fed back to the model in the next turn [crates/tui/src/rlm/turn.rs:31-32]().

### RLM Execution Logic
The following diagram maps the internal logic of a single RLM round.

```mermaid
flowchart TD
    subgraph "EngineLoop (crates/tui/src/rlm/turn.rs)"
        Start["run_rlm_turn_impl"] --> Spawn["PythonRuntime::spawn_with_context"]
        Spawn --> Loop["while iterations < MAX_RLM_ITERATIONS"]
        Loop --> CallLLM["client.create_message(ROOT_PROMPT)"]
        CallLLM --> Extract["extract_repl_blocks()"]
        Extract --> Exec["PythonRuntime::execute(code)"]
        Exec --> CheckFinal{"finalize() called?"}
        CheckFinal -- "Yes" --> Terminate["RlmTermination::Final"]
        CheckFinal -- "No" --> Loop
    end

    subgraph "RPCBridge (crates/tui/src/rlm/bridge.rs)"
        Exec -.-> Dispatch["RlmBridge::dispatch"]
        Dispatch --> SubQuery["dispatch_llm"]
        Dispatch --> SubRLM["dispatch_rlm (Recursive)"]
    end
```
Sources: [crates/tui/src/rlm/turn.rs:1-38](), [crates/tui/src/rlm/bridge.rs:179-199](), [crates/tui/src/repl/sandbox.rs:13-34]()

## Tool Surface

The RLM system is exposed to the agent through four primary tools defined in `crates/tui/src/tools/rlm.rs`:

| Tool | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `rlm_open` | Creates a named Python kernel for a specific input. | `file_path`, `content`, `url`, `session_object` [crates/tui/src/tools/rlm.rs:91-133]() |
| `rlm_eval` | Runs a Python code block against an existing RLM session. | `name`, `code` |
| `rlm_configure` | Adjusts session settings like timeout or model. | `name`, `child_model` |
| `rlm_close` | Terminates a session and frees resources. | `name` |
| `rlm_session_objects` | Lists active symbolic objects (prompts/history) for inspection. | N/A [crates/tui/src/tools/rlm.rs:37-57]() |

### Large Output Support (VarHandle)
When `rlm_eval` produces output exceeding `STDOUT_HANDLE_THRESHOLD_CHARS` (default 1,000), the system automatically stores the result as a `VarHandle` [crates/tui/src/tools/rlm.rs:31-34](). The model receives a handle ID instead of the full text, which it can later inspect using `handle_read` for bounded projections, preventing context overflow in the main chat transcript [crates/tui/src/tools/rlm.rs:85-88]().

## Implementation Details

### Python Runtime Protocol
The `PythonRuntime` uses UUID-based sentinels to distinguish between user output and control messages.
*   **Input Framing**: Code is wrapped in `__RLM_RUN__` and `__RLM_END__` sentinels [crates/tui/src/repl/runtime.rs:3-7]().
*   **RPC Framing**: Requests from Python use `__RLM_REQ_<sid>__`, and Rust responds with `__RLM_RESP_<sid>__` [crates/tui/src/repl/runtime.rs:9-14]().

### Recursive Depth Control
To prevent infinite loops, the system enforces a `HARD_SUB_RLM_DEPTH_CAP` of 3 [crates/tui/src/tools/rlm.rs:35](). When the depth limit is reached, `sub_rlm` calls (dispatched via `dispatch_rlm`) gracefully degrade to standard `llm_query` calls [crates/tui/src/rlm/bridge.rs:180-184]().

### System Prompt & Five-Phase Skeleton
The `rlm_system_prompt` instructs the model to follow a specific five-phase workflow to ensure stability [crates/tui/src/rlm/prompt.rs:39-40]():
1.  **Load**: Confirm handle shape and metadata [crates/tui/src/rlm/prompt.rs:41-47]().
2.  **Orient**: Search and peek to identify regions of interest [crates/tui/src/rlm/prompt.rs:48-55]().
3.  **Compute**: Use Python for deterministic logic (regex, parsing) [crates/tui/src/rlm/prompt.rs:56-72]().
4.  **Recurse**: Use `sub_rlm` for sub-tasks needing decomposition [crates/tui/src/rlm/prompt.rs:73-85]().
5.  **Converge**: Use `finalize()` once the answer is stable [crates/tui/src/rlm/prompt.rs:86-95]().

Sources: [crates/tui/src/rlm/mod.rs:1-54](), [crates/tui/src/rlm/turn.rs:1-132](), [crates/tui/src/rlm/bridge.rs:1-116](), [crates/tui/src/repl/runtime.rs:1-168](), [crates/tui/src/tools/rlm.rs:1-147](), [crates/tui/src/rlm/prompt.rs:1-104](), [crates/tui/src/repl/sandbox.rs:1-45]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/chat_completions.rs](crates/app-server/src/chat_completions.rs)
- [crates/cli/src/update.rs](crates/cli/src/update.rs)
- [crates/release/Cargo.toml](crates/release/Cargo.toml)
- [crates/release/src/lib.rs](crates/release/src/lib.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/tests/parity_tools.rs](crates/tools/tests/parity_tools.rs)
- [crates/tui/assets/skills/delegate/SKILL.md](crates/tui/assets/skills/delegate/SKILL.md)
- [crates/tui/assets/skills/fleet-manager/SKILL.md](crates/tui/assets/skills/fleet-manager/SKILL.md)
- [crates/tui/assets/skills/mcp-builder/SKILL.md](crates/tui/assets/skills/mcp-builder/SKILL.md)
- [crates/tui/assets/skills/plugin-creator/SKILL.md](crates/tui/assets/skills/plugin-creator/SKILL.md)
- [crates/tui/assets/skills/skill-creator/SKILL.md](crates/tui/assets/skills/skill-creator/SKILL.md)
- [crates/tui/src/compaction.rs](crates/tui/src/compaction.rs)
- [crates/tui/src/cost_status.rs](crates/tui/src/cost_status.rs)
- [crates/tui/src/features.rs](crates/tui/src/features.rs)
- [crates/tui/src/purge.rs](crates/tui/src/purge.rs)
- [crates/tui/src/seam_manager.rs](crates/tui/src/seam_manager.rs)
- [crates/tui/src/skills/install.rs](crates/tui/src/skills/install.rs)
- [crates/tui/src/skills/mod.rs](crates/tui/src/skills/mod.rs)
- [crates/tui/src/skills/system.rs](crates/tui/src/skills/system.rs)
- [crates/tui/src/tls.rs](crates/tui/src/tls.rs)
- [crates/tui/src/tools/skill.rs](crates/tui/src/tools/skill.rs)
- [crates/tui/src/tui/clipboard.rs](crates/tui/src/tui/clipboard.rs)
- [docs/skills/codew-release-qa-sweep/SKILL.md](docs/skills/codew-release-qa-sweep/SKILL.md)
- [docs/skills/gh-assign-issues/SKILL.md](docs/skills/gh-assign-issues/SKILL.md)
- [docs/skills/gh-close-issues/SKILL.md](docs/skills/gh-close-issues/SKILL.md)
- [docs/skills/gh-compile-issues/SKILL.md](docs/skills/gh-compile-issues/SKILL.md)
- [docs/skills/gh-credit-harvest/SKILL.md](docs/skills/gh-credit-harvest/SKILL.md)
- [docs/skills/gh-file-issue/SKILL.md](docs/skills/gh-file-issue/SKILL.md)
- [docs/skills/gh-find-prs/SKILL.md](docs/skills/gh-find-prs/SKILL.md)
- [docs/skills/gh-treasure-hunt/SKILL.md](docs/skills/gh-treasure-hunt/SKILL.md)

</details>



The Skills System is a modular plugin architecture that allows users and the system to extend the agent's behavior through `SKILL.md` files. Unlike tools, which provide functional capabilities (e.g., reading a file), skills provide high-level instructional workflows, specialized knowledge, and context-specific guidance that the model can load on demand [crates/tui/src/tools/skill.rs:4-11]().

## Skill Definition and Structure

A skill is defined as a directory containing a `SKILL.md` file [crates/tui/src/skills/mod.rs:80-85](). This file uses a standardized format shared with the broader Claude/AgentSkills ecosystem, enabling cross-tool compatibility [crates/tui/src/skills/mod.rs:48-51]().

### SKILL.md Format
The `SKILL.md` file contains a YAML frontmatter block and a Markdown body:
*   **Name**: A hyphen-case identifier used for discovery and invocation [crates/tui/src/skills/mod.rs:71-71]().
*   **Description**: A concise summary (max 280 chars) that the model sees in its system prompt to decide if the skill is relevant [crates/tui/src/skills/mod.rs:24-24]().
*   **Localized Descriptions**: Skills can provide translations (e.g., `description_zh`) to save prompt tokens in non-English sessions. The system handles locale-specific fallbacks, such as preventing Traditional Chinese from borrowing Simplified Chinese descriptions [crates/tui/src/skills/mod.rs:73-78](), [crates/tui/src/skills/mod.rs:112-120]().
*   **Body**: Detailed instructions, step-by-step workflows, or safety rules [crates/tui/src/skills/mod.rs:79-79]().

### Companion Files
Skills can include "companion files" within the same directory (e.g., scripts, templates). When a skill is loaded via the `load_skill` tool, these files are enumerated via `collect_companion_files` so the model can see the full resource bundle without separate directory listings [crates/tui/src/tools/skill.rs:18-25]().

## Skill Discovery and Loading

The `SkillRegistry` scans multiple locations in a specific precedence order to find skills [crates/tui/src/skills/mod.rs:134-140]().

### Precedence Order
1.  **Workspace**: `<workspace>/.agents/skills`, `<workspace>/.codewhale/skills`, etc. [crates/tui/src/tools/skill.rs:91-94]().
2.  **Global User**: `~/.agents/skills` [crates/tui/src/skills/mod.rs:40-42]().
3.  **Compatibility Paths**: Scans across Claude, OpenCode, Cursor, and legacy DeepSeek roots [crates/tui/src/skills/mod.rs:49-51]().
4.  **System Defaults**: `~/.codewhale/skills` [crates/tui/src/skills/mod.rs:31-36]().

### Implementation: Discovery Flow
The discovery process is recursive but bounded by `MAX_DISCOVERY_DEPTH` (8) to prevent infinite loops in symlinked structures [crates/tui/src/skills/mod.rs:138-140]().

**Skill Discovery Logic**
```mermaid
graph TD
    A["SkillRegistry::discover(dir)"] --> B["fs::canonicalize(dir)"]
    B --> C["discover_recursive(depth=0)"]
    C --> D{"SKILL.md exists?"}
    D -- "Yes" --> E["parse_skill()"]
    E --> F["Add to SkillRegistry.skills"]
    E --> G["Stop descending (this dir IS the skill)"]
    D -- "No" --> H{"depth < 8?"}
    H -- "Yes" --> I["Iterate Children"]
    I --> C
    H -- "No" --> J["Return registry"]
```
Sources: [crates/tui/src/skills/mod.rs:129-182]()

## Built-in System Skills

CodeWhale bundles several first-party skills and auto-installs them on first launch into the user's skills directory [crates/tui/src/skills/system.rs:1-3](). These are embedded in the binary via `include_str!` [crates/tui/src/skills/system.rs:8-19]().

| Skill Name | Purpose |
| :--- | :--- |
| `skill-creator` | Guides the model in creating or improving other `SKILL.md` files [crates/tui/src/skills/system.rs:29-32](). |
| `delegate` | Orchestrates sub-agents via `agent_open` and `agent_eval` [crates/tui/src/skills/system.rs:34-37](). |
| `mcp-builder` | Instructions for building and debugging Model Context Protocol servers [crates/tui/src/skills/system.rs:54-57](). |
| `plugin-creator`| Scaffolds local plugin directories and activation notes [crates/tui/src/skills/system.rs:44-47](). |
| `v4-best-practices` | Provides best practices for using `deepseek-v4-flash` [crates/tui/src/skills/system.rs:39-42](). |
| `skill-installer` | Guides the model on how to install community skills [crates/tui/src/skills/system.rs:49-52](). |
| `fleet-manager` | Guidance for managing Agent Fleet and durable workers [crates/tui/src/skills/system.rs:59-62](). |
| `feishu` | Integration guidance for Feishu messaging bridge [crates/tui/src/skills/system.rs:84-87](). |

Installation is tracked via a `.system-installed-version` marker file to handle version bumps and prevent overwriting user deletions [crates/tui/src/skills/system.rs:147-152]().

## Skill Invocation Pipeline

Skills are integrated into the command dispatch and the LLM turn loop.

### 1. System Prompt Injection
At the start of every turn, the engine injects a compact list of all available skill names and descriptions into the system prompt. This ensures the model is aware of its "catalog" without consuming excessive tokens [crates/tui/src/tools/skill.rs:6-11]().

### 2. The load_skill Tool
The model can autonomously load a skill's full body using the `LoadSkillTool` [crates/tui/src/tools/skill.rs:40-45](). This tool:
1.  Performs a name-based lookup in the `SkillRegistry` [crates/tui/src/tools/skill.rs:100-105]().
2.  Reads the `SKILL.md` body.
3.  Lists companion files in the skill directory [crates/tui/src/tools/skill.rs:148-152]().
4.  Returns the combined content to the model's context [crates/tui/src/tools/skill.rs:144-153]().

**Skill Invocation Data Flow**
```mermaid
sequenceDiagram
    participant E as "Engine / LLM"
    participant T as "LoadSkillTool"
    participant R as "SkillRegistry"
    participant FS as "File System"

    Note over E: "Model spots skill in system prompt"
    E->>T: "execute(name='mcp-builder')"
    T->>R: "discover_for_workspace_and_dir_with_mode"
    R->>FS: "Walk directories for SKILL.md"
    FS-->>R: "Parsed Skill objects"
    R-->>T: "Skill('mcp-builder')"
    T->>FS: "collect_companion_files(skill_path)"
    FS-->>T: "List of sibling files"
    T-->>E: "ToolResult (Markdown Body + Companion List)"
```
Sources: [crates/tui/src/tools/skill.rs:79-153](), [crates/tui/src/skills/mod.rs:129-140]()

## Installation and Persistence

CodeWhale supports installing community skills from GitHub or raw URLs via the `install` module [crates/tui/src/skills/install.rs:1-7]().

### Safety and Validation
*   **Atomic Updates**: Skills are extracted to a temporary directory and renamed only after successful validation [crates/tui/src/skills/install.rs:23-25]().
*   **Path Traversal**: The extractor rejects `..` segments and absolute paths in tarballs. Symlinks inside bundles are also rejected to prevent footholds for escapes [crates/tui/src/skills/install.rs:26-31]().
*   **Size Limits**: A default 5MB cap per skill (`DEFAULT_MAX_SIZE_BYTES`) prevents "gzip bombs" [crates/tui/src/skills/install.rs:77-77]().
*   **Network Policy**: All downloads are gated by the `NetworkPolicy` (Allow/Deny/Prompt) [crates/tui/src/skills/install.rs:51-51]().

### State Tracking
Installed skills contain a `.installed-from` marker file. This allows the system to recover the `InstallSource` for updates or uninstalls [crates/tui/src/skills/install.rs:79-82](). The system also supports a `.trusted` marker which the runtime consults before executing scripts that ship with a skill [crates/tui/src/skills/install.rs:83-88]().

**Skill Installation Flow**
```mermaid
graph TD
    A["User Command: /skill install"] --> B["InstallSource::parse(spec)"]
    B --> C{"Source Type?"}
    C -- "github:owner/repo" --> D["GitHubRepo"]
    C -- "https://..." --> E["DirectUrl"]
    C -- "name" --> F["Registry Lookup"]
    D & E & F --> G["NetworkPolicy::check()"]
    G -- "Allowed" --> H["Download Tarball (reqwest)"]
    H --> I["Validate Size & Path Traversal"]
    I --> J["Extract to Temp Dir"]
    J --> K["Atomic Rename to skills_dir"]
    K --> L["Write .installed-from marker"]
```
Sources: [crates/tui/src/skills/install.rs:92-143](), [crates/tui/src/skills/install.rs:23-31]()

## The /skill Command
The `/skill` (and `/skills`) command is the primary user interface for managing the registry.

*   **List**: Lists all locally discovered skills.
*   **Remote**: Fetches the curated community registry (defaulting to `deepseek-skills/main/index.json`) [crates/tui/src/skills/install.rs:72-73]().
*   **Sync**: Pulls the registry index and downloads skills to the local cache [crates/tui/src/skills/install.rs:59-62]().
*   **Inspect**: Shows discovery mode, searched directories, and specific file paths for debugging.

Sources:
- [crates/tui/src/skills/mod.rs:1-182]()
- [crates/tui/src/skills/install.rs:1-160]()
- [crates/tui/src/skills/system.rs:1-163]()
- [crates/tui/src/tools/skill.rs:1-172]()

---

# Page: Agent Fleet & WhaleFlow

# Agent Fleet & WhaleFlow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent-task.yml](.github/ISSUE_TEMPLATE/agent-task.yml)
- [.github/workflows/v0868-milestone-sync.yml](.github/workflows/v0868-milestone-sync.yml)
- [crates/protocol/src/fleet.rs](crates/protocol/src/fleet.rs)
- [crates/tui/src/commands/groups/core/fleet.rs](crates/tui/src/commands/groups/core/fleet.rs)
- [crates/tui/src/fleet/alerts.rs](crates/tui/src/fleet/alerts.rs)
- [crates/tui/src/fleet/executor.rs](crates/tui/src/fleet/executor.rs)
- [crates/tui/src/fleet/host.rs](crates/tui/src/fleet/host.rs)
- [crates/tui/src/fleet/ledger.rs](crates/tui/src/fleet/ledger.rs)
- [crates/tui/src/fleet/manager.rs](crates/tui/src/fleet/manager.rs)
- [crates/tui/src/fleet/mod.rs](crates/tui/src/fleet/mod.rs)
- [crates/tui/src/fleet/profile.rs](crates/tui/src/fleet/profile.rs)
- [crates/tui/src/fleet/roster.rs](crates/tui/src/fleet/roster.rs)
- [crates/tui/src/fleet/scheduler.rs](crates/tui/src/fleet/scheduler.rs)
- [crates/tui/src/fleet/task_spec.rs](crates/tui/src/fleet/task_spec.rs)
- [crates/tui/src/fleet/worker_runtime.rs](crates/tui/src/fleet/worker_runtime.rs)
- [crates/tui/src/remote_setup/bundle.rs](crates/tui/src/remote_setup/bundle.rs)
- [crates/tui/src/remote_setup/mod.rs](crates/tui/src/remote_setup/mod.rs)
- [crates/tui/src/remote_setup/registry.rs](crates/tui/src/remote_setup/registry.rs)
- [crates/tui/src/tools/workflow.rs](crates/tui/src/tools/workflow.rs)
- [crates/tui/src/tools/workflow_plan_approval.rs](crates/tui/src/tools/workflow_plan_approval.rs)
- [crates/tui/src/tui/approval/policy.rs](crates/tui/src/tui/approval/policy.rs)
- [crates/tui/src/tui/views/fleet_roster.rs](crates/tui/src/tui/views/fleet_roster.rs)
- [crates/tui/src/tui/views/fleet_setup.rs](crates/tui/src/tui/views/fleet_setup.rs)
- [crates/tui/src/tui/widgets/header.rs](crates/tui/src/tui/widgets/header.rs)
- [crates/workflow-js/src/driver.rs](crates/workflow-js/src/driver.rs)
- [crates/workflow-js/src/vm.rs](crates/workflow-js/src/vm.rs)
- [crates/workflow-js/tests/vm_tests.rs](crates/workflow-js/tests/vm_tests.rs)
- [crates/workflow/Cargo.toml](crates/workflow/Cargo.toml)
- [crates/workflow/src/elevation.rs](crates/workflow/src/elevation.rs)
- [crates/workflow/src/gates.rs](crates/workflow/src/gates.rs)
- [crates/workflow/src/js_authoring.rs](crates/workflow/src/js_authoring.rs)
- [crates/workflow/src/lib.rs](crates/workflow/src/lib.rs)
- [crates/workflow/src/replay.rs](crates/workflow/src/replay.rs)
- [crates/workflow/src/role_resolve.rs](crates/workflow/src/role_resolve.rs)
- [docs/AUTOMATIC_WORKFLOWS.md](docs/AUTOMATIC_WORKFLOWS.md)
- [docs/DOGFOOD_AUTOMATIC_WORKFLOWS.md](docs/DOGFOOD_AUTOMATIC_WORKFLOWS.md)
- [docs/FLEET.md](docs/FLEET.md)
- [docs/examples/dogfood-automatic/wf_a1_read_only_audit.workflow.js](docs/examples/dogfood-automatic/wf_a1_read_only_audit.workflow.js)
- [docs/examples/dogfood-automatic/wf_a2_staged_bugfix.workflow.js](docs/examples/dogfood-automatic/wf_a2_staged_bugfix.workflow.js)
- [docs/examples/dogfood-automatic/wf_a3_partial_failure_synthesis.workflow.js](docs/examples/dogfood-automatic/wf_a3_partial_failure_synthesis.workflow.js)
- [docs/examples/dogfood-automatic/wf_a4_cancel_mid_run.workflow.js](docs/examples/dogfood-automatic/wf_a4_cancel_mid_run.workflow.js)
- [workflows/v0868_catalog_lane.workflow.js](workflows/v0868_catalog_lane.workflow.js)
- [workflows/v0868_issue_implement.workflow.js](workflows/v0868_issue_implement.workflow.js)
- [workflows/v0868_issue_sweep.workflow.js](workflows/v0868_issue_sweep.workflow.js)
- [workflows/v0868_release_gate.workflow.js](workflows/v0868_release_gate.workflow.js)
- [workflows/v0868_stopship_lane.workflow.js](workflows/v0868_stopship_lane.workflow.js)
- [workflows/v0868_tui_copy_lane.workflow.js](workflows/v0868_tui_copy_lane.workflow.js)
- [workflows/v0868_workflow_ui_lane.workflow.js](workflows/v0868_workflow_ui_lane.workflow.js)

</details>



Agent Fleet is the local-first control plane for durable multi-worker runs. It provides the execution substrate for headless workers, while **WhaleFlow** serves as the orchestration layer for repeatable workflow plans and recursive agent logic.

## 1. Agent Fleet Control Plane

The Fleet system is designed for work that requires retry logic, survival across restarts, remote execution, and a ledgered audit trail [docs/FLEET.md:11-13](). It is not a separate execution engine; rather, a fleet worker is a headless `codewhale exec` run that the fleet launches and tracks durably [docs/FLEET.md:3-5]().

### 1.1 Durable Ledger & State
Fleet state is stored as an append-only JSONL file at `.codewhale/fleet.jsonl` [docs/FLEET.md:38-38](). The `FleetLedger` struct manages this file, ensuring the manager can survive restarts by replaying records to reconstruct the `FleetLedgerState` [crates/tui/src/fleet/ledger.rs:3-6]().

| Record Type | Description |
| :--- | :--- |
| `RunCreated` | Initialization of a new fleet run [crates/tui/src/fleet/ledger.rs:27-31](). |
| `TaskLeased` | Assignment of a task to a specific worker [crates/tui/src/fleet/ledger.rs:40-46](). |
| `EventAppended` | Capture of worker lifecycle transitions [crates/tui/src/fleet/ledger.rs:55-57](). |
| `Heartbeat` | Periodic liveness signal from workers [crates/tui/src/fleet/ledger.rs:58-65](). |
| `ReceiptRecorded` | Final outcome (pass/fail) and evidence of a task [crates/tui/src/fleet/ledger.rs:66-70](). |

### 1.2 Worker Lifecycle & Execution
A fleet worker is driven by the `FleetExecutor`, which builds a `codewhale exec` command with `--output-format stream-json` [crates/tui/src/fleet/executor.rs:34-41]().

```mermaid
graph TD
    subgraph "Fleet Control Plane (crates/tui/src/fleet/manager.rs)"
        A["FleetManager"] -- "manages" --> B["FleetLedger (fleet.jsonl)"]
        A -- "schedules" --> C["FleetScheduler"]
        C -- "spawns" --> D["FleetExecutor"]
    end

    subgraph "Worker Execution Space (crates/tui/src/fleet/executor.rs)"
        D -- "execvp" --> E["codewhale exec"]
        E -- "NDJSON Stream" --> F["map_exec_stream_line()"]
        F -- "FleetWorkerEventPayload" --> G["FleetLedger::append_record()"]
    end

    subgraph "Host Adapters (crates/tui/src/fleet/host.rs)"
        D -- "Local" --> H["LocalProcessFleetHostAdapter"]
        D -- "Remote" --> I["SshFleetHostAdapter"]
    end
```

**Sources:** [crates/tui/src/fleet/executor.rs:1-19](), [crates/tui/src/fleet/manager.rs:34-53](), [crates/tui/src/fleet/ledger.rs:1-6](), [crates/tui/src/fleet/executor.rs:160-162]()

### 1.3 Sub-Agent Runtime Bridge
Fleet workers can be backed by the sub-agent system for headless execution. The `FleetManager` can be attached to a `SharedSubAgentManager` [crates/tui/src/fleet/manager.rs:46-46](). The `worker_runtime.rs` module provides `fleet_task_to_worker_spec_with_profiles`, which maps fleet tasks into `AgentWorkerSpec` objects used by the sub-agent engine [crates/tui/src/fleet/worker_runtime.rs:49-58]().

## 2. WhaleFlow Orchestration

WhaleFlow is an orchestration layer that sits above Fleet, defining repeatable workflow plans using JavaScript/TypeScript (compiled to IR) [crates/tui/src/tools/workflow.rs:1-4](). It handles the high-level logic of branching, looping, and reducing, while Fleet handles the durability of individual workers [docs/FLEET.md:129-132]().

### 2.1 Workflow Schema & IR
Workflows are defined using the `WorkflowSpec` struct, which contains a tree of `WorkflowNode` variants [crates/workflow/src/lib.rs:71-91]().

| Node Kind | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Leaf** | `LeafSpec` | A single agent task with prompt and model policy [crates/workflow/src/lib.rs:152-185](). |
| **BranchSet** | `BranchSpec` | Parallel or sequential execution of children [crates/workflow/src/lib.rs:135-149](). |
| **Sequence** | `SequenceSpec` | Sequential execution of nodes [crates/workflow/src/lib.rs:188-192](). |
| **LoopUntil** | `LoopUntilSpec` | Iterative execution until a condition is met [crates/workflow/src/lib.rs:129-129](). |
| **Reduce** | `ReduceSpec` | Aggregating results from multiple inputs [crates/workflow/src/lib.rs:195-202](). |

### 2.2 Compilation & Execution
WhaleFlow scripts are executed in a sandboxed QuickJS VM (`WorkflowVm`) [crates/workflow-js/src/vm.rs:1-14](). The system enforces strict limits for safety, such as a default maximum of 1000 agents (`DEFAULT_FLEET_WORKFLOW_MAX_AGENTS`) and a recursion depth of 5 [crates/workflow/src/lib.rs:44-47]().

```mermaid
sequenceDiagram
    participant JS as "Workflow JS (.js)"
    participant VM as "WorkflowVm (crates/workflow-js/src/vm.rs)"
    participant D as "WorkflowDriver (crates/workflow-js/src/driver.rs)"
    participant S as "SubAgentManager (crates/tui/src/tools/subagent.rs)"

    JS->>VM: run_script()
    VM->>D: task() call
    D->>S: register_worker()
    S->>S: spawn_workflow_task()
```

**Sources:** [crates/workflow-js/src/vm.rs:156-161](), [crates/tui/src/tools/workflow.rs:22-25](), [crates/tui/src/fleet/worker_runtime.rs:7-12]()

## 3. Capability & Safety: Worker Profiles

Every fleet worker runs under a `WorkerRuntimeProfile` derived from `AgentProfile` workspace files [crates/tui/src/fleet/worker_runtime.rs:49-58]().

- **Role Presets**: The `/fleet setup` wizard offers roles like `manager`, `scout`, `builder`, `reviewer`, and `verifier` [crates/tui/src/tui/views/fleet_setup.rs:52-109]().
- **Thinking Tiers**: Users can select thinking tiers such as `off`, `low`, `medium`, `high`, `max`, or `auto` [crates/tui/src/tui/views/fleet_setup.rs:123-165]().
- **Effective Loadout**: The final worker configuration is an intersection of the task's requested profile and any parent runtime constraints via `effective_fleet_loadout` [crates/tui/src/fleet/worker_runtime.rs:66-66]().
- **Validation**: `validate_task_agent_profiles` ensures all referenced profiles exist before a run starts [crates/tui/src/fleet/worker_runtime.rs:32-40]().

### 3.1 Roster Management
The `FleetRoster` merges built-in members, `config.toml` profiles, and `.codewhale/agents/*.toml` files [crates/tui/src/fleet/roster.rs:3-9](). Precedence is Workspace > Config > Built-in [crates/tui/src/fleet/roster.rs:11-11]().

```mermaid
graph LR
    subgraph "Roster Sources (crates/tui/src/fleet/roster.rs)"
        BI["built_in_members()"]
        CFG["[fleet.profiles] (config.toml)"]
        WS[".codewhale/agents/*.toml"]
    end

    BI --> FR["FleetRoster::load()"]
    CFG --> FR
    WS --> FR

    FR --> APP["App (crates/tui/src/tui/app.rs)"]
    APP --> FSV["FleetSetupView (crates/tui/src/tui/views/fleet_setup.rs)"]
```

**Sources:** [crates/tui/src/fleet/roster.rs:3-13](), [crates/tui/src/fleet/roster.rs:73-87](), [crates/tui/src/tui/views/fleet_setup.rs:1-8]()

## 4. Monitoring & Inspection

The Fleet system provides deep visibility into worker state through the TUI and Runtime API [docs/FLEET.md:21-25]().

- **Fleet Status**: The `FleetStatusSnapshot` provides a count of runs and task states (queued, running, completed, failed, etc.) [crates/tui/src/fleet/manager.rs:96-111]().
- **Worker Inspection**: `FleetWorkerInspection` combines ledger data with live sub-agent runtime state, providing steps taken, latest messages, and result summaries [crates/tui/src/fleet/manager.rs:132-149]().
- **Heartbeats**: The `FleetManager` uses heartbeats to detect stale workers; if a worker stops heartbeating for longer than `stale_after`, it is reclaimed [crates/tui/src/fleet/manager.rs:117-123]().

### 4.1 Host Adapters
Fleet supports different execution hosts through the `FleetHostAdapter` trait [crates/tui/src/fleet/executor.rs:27-27]():
- **LocalProcess**: Runs workers as child processes on the local machine [crates/tui/src/fleet/executor.rs:10-11]().
- **SSH**: Runs workers on remote hosts via SSH [crates/tui/src/fleet/executor.rs:10-11]().

**Sources:**
- `crates/protocol/src/fleet.rs`
- `crates/tui/src/fleet/ledger.rs`
- `crates/tui/src/fleet/manager.rs`
- `crates/tui/src/fleet/executor.rs`
- `crates/tui/src/fleet/worker_runtime.rs`
- `crates/tui/src/fleet/roster.rs`
- `crates/workflow/src/lib.rs`
- `crates/workflow-js/src/vm.rs`
- `crates/tui/src/tui/views/fleet_setup.rs`
- `docs/FLEET.md`

---

# Page: System Prompt & Agent Behavior

# System Prompt & Agent Behavior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)

</details>



CodeWhale employs a multi-layered, hierarchical approach to system prompt construction. Rather than a static string, the prompt is a dynamic assembly of constitutional principles, operational modes, and project-specific context. This architecture ensures that the agent maintains a consistent identity while adapting its tool use and authorization boundaries to the user's current task and environment.

## Prompt Assembly Pipeline

The system prompt is generated via a five-part assembly process managed by the `compose_prompt` function [crates/tui/src/prompts.rs:4-8](). This pipeline layers concerns from immutable core principles to highly specific session data.

### The Five-Part Assembly
1.  **Tool Taxonomy**: Definitions of available tools and their usage schemas. The catalog distinguishes between **active** tools and **deferred** tools to optimize the context window.
2.  **Base Prompt (Constitution)**: The `constitution.md` file containing the core laws of the agent.
3.  **Personality Overlay**: Defines the voice and tone (e.g., `calm.md` [crates/tui/src/prompts/personalities/calm.md:1-31]()).
4.  **Mode Delta**: Injects mode-specific instructions based on the `AppMode` (e.g., `Agent`, `Operate`, `Plan`, or `YOLO`) [crates/tui/src/prompts.rs:13]().
5.  **Approval Policy**: Appends the current execution policy (Suggest, Auto/YOLO, or Never) which governs how tool calls are authorized [crates/tui/src/prompts/approvals/suggest.md:1-13]().

The pipeline also injects environmental data such as the `locale_tag` and platform. Project-specific context, including `AGENTS.md` and `.codewhale/instructions.md`, is loaded using `load_project_context_with_parents` [crates/tui/src/prompts.rs:12](). The `PromptSessionContext` struct [crates/tui/src/prompts.rs:17-50]() encapsulates session-specific parameters, including `translation_enabled`, `show_thinking`, and `verbosity` flags [crates/tui/src/prompts.rs:27-46]().

For details, see [Prompt Assembly Pipeline](#6.1).

**Sources:** [crates/tui/src/prompts.rs:1-143](), [crates/tui/src/prompts/personalities/calm.md:1-31](), [crates/tui/src/prompts/approvals/suggest.md:1-13]()

## Operational Modes & The Constitution

CodeWhale behavior is governed by a rigid **Hierarchy of Law** defined in the Constitution. This hierarchy ensures that safety and truth always override lower-level project instructions or personality traits.

### The Hierarchy of Law
The Constitution explicitly defines priority (e.g., the `Compaction Relay` is defined as Tier 9 Precedent [crates/tui/src/prompts/compact.md:1-34]()). The personality overlay is Tier 8, controlling only presentation [crates/tui/src/prompts/personalities/calm.md:1-5](), while Approval Policies are Tier 2 Statutes [crates/tui/src/prompts/approvals/auto.md:1-2]().

### Operational Modes
The `AppMode` determines the active behavior delta injected into the prompt:
*   **Agent Mode**: Autonomous task execution. Focuses on efficient approvals, batching writes, and session longevity via sub-agents [crates/tui/src/prompts/modes/agent.md:1-57]().
*   **Operate Mode**: Acting as a Fleet operator. Focuses on orchestration, monitoring receipts, and decomposing work into `workflow` phases rather than solo tool chains [crates/tui/src/prompts/modes/operate.md:1-27]().
*   **Plan Mode**: Strategy-first mode focusing on investigation and roadmap generation. All writes and shell commands are blocked [crates/tui/src/prompts/modes/plan.md:1-22]().
*   **YOLO Mode**: Full autonomy where all actions are pre-approved [crates/tui/src/prompts/modes/yolo.md:1-14]().

For details, see [Operational Modes & The Constitution](#6.2).

**Sources:** [crates/tui/src/prompts/modes/agent.md:1-57](), [crates/tui/src/prompts/modes/operate.md:1-27](), [crates/tui/src/prompts/modes/plan.md:1-22](), [crates/tui/src/prompts/modes/yolo.md:1-14]()

## Sub-Agent & Workflow Behavior

CodeWhale delegates complex tasks via sub-agents and structured workflows. The behavior is governed by specific instructions regarding fan-out, verification, and completion sentinels.

### Orchestration Patterns
The `Operate` mode and the `/workflow` command [crates/tui/src/commands/groups/core/workflow.rs:1-21]() instruct the model to act as a "fan-in owner." It is encouraged to use the `workflow` tool to manage parallel tasks, aggregate results, and synthesize a single verified summary [crates/tui/src/commands/groups/core/workflow.rs:38-46]().

**Natural Language Space to Code Entity Space: Sub-Agent Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Orchestrate a sweep of the codebase'"]
        B["'Fix these 3 issues in parallel'"]
    end

    subgraph "CodeEntitySpace (codewhale-tui)"
        A -->|slash_command| W["/workflow"]
        B -->|tool_call| AT["agent(action='open')"]
        
        W -->|generates| WS["ORCHESTRATION_CONTRACT"]
        WS -->|calls| WT["workflow_tool"]
        
        AT -->|emits| S["codewhale:subagent.done"]
        S -->|triggers| H["append_history"]
        
        WT -->|results_in| R["WorkflowReceipt"]
        R -->|summarized_by| E["Engine"]
    end
```

**Sources:** [crates/tui/src/commands/groups/core/workflow.rs:38-85](), [crates/tui/src/prompts/modes/agent.md:34-50]()

## Context & Environment Injection

The prompt is grounded in the local environment through the `PromptSessionContext` struct [crates/tui/src/prompts.rs:17-50](). This ensures the model is aware of its constraints, such as the `model_id` and `locale_tag`.

**Natural Language Space to Code Entity Space: Environment Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageEnvironment"
        L["Language: Japanese"]
        V["Verbosity: concise"]
        H["Handoff: .codewhale/handoff.md"]
    end

    subgraph "CodeEntitySpace (codewhale-tui)"
        L -->|mapped_to| PS["PromptSessionContext.locale_tag"]
        V -->|triggers| CI["concise_output_discipline_instruction"]
        H -->|loaded_as| HP["HANDOFF_RELATIVE_PATH"]
        
        PS --> CP["compose_prompt"]
        CI --> CP
        HP --> CP
        
        CP -->|final_output| SP["SystemPrompt"]
    end
```

**Sources:** [crates/tui/src/prompts.rs:17-143](), [crates/tui/src/prompts.rs:73-82]()

---

# Page: Prompt Assembly Pipeline

# Prompt Assembly Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codewhale/constitution.json](.codewhale/constitution.json)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/context_report.rs](crates/tui/src/context_report.rs)
- [crates/tui/src/memory.rs](crates/tui/src/memory.rs)
- [crates/tui/src/project_context.rs](crates/tui/src/project_context.rs)
- [crates/tui/src/project_context_cache.rs](crates/tui/src/project_context_cache.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/constitution.md](crates/tui/src/prompts/constitution.md)
- [crates/tui/src/prompts/memory_guidance.md](crates/tui/src/prompts/memory_guidance.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)

</details>



The **Prompt Assembly Pipeline** is the subsystem responsible for constructing the comprehensive system instructions sent to the LLM. It transforms a high-level request into a structured, layered prompt by combining static constitutional principles, dynamic operational modes, project-specific context, and session-specific metadata.

The core of this pipeline is the `compose_prompt` function, which follows a rigid assembly pattern to ensure behavioral consistency while maintaining flexibility across different modes (Plan, Agent, YOLO, and Operate).

## 1. Pipeline Overview & Data Flow

The assembly process is designed for **prefix-cache stability**. By ordering components from most-static to most-dynamic, the system maximizes the likelihood of hitting the LLM provider's KV cache (specifically optimized for DeepSeek's prefix caching) [[crates/tui/src/prompts.rs:4-9]]().

### System Prompt Assembly Sequence
1.  **Tool Taxonomy**: The definitions of available tools (name, description, JSON schema).
2.  **Base Prompt (Constitution)**: The foundational `constitution.md` defining the "Constitution of CodeWhale" [[crates/tui/src/prompts/constitution.md:1-1]]().
3.  **Personality**: An optional overlay (e.g., `calm.md`) affecting voice and tone [[crates/tui/src/prompts.rs:4-5]]().
4.  **Mode Delta**: Mode-specific instructions (Plan, Agent, YOLO, or Operate) that modify permissions and objectives.
5.  **Approval Policy**: Instructions on how the model should handle tool approval (Suggest, Auto, or Never).

### Data Flow Diagram: From Code to LLM
The following diagram illustrates how the prompt assembly logic bridges the "Natural Language Space" (Markdown files) with the "Code Entity Space" (Rust structs).

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        PromptSessionContext["PromptSessionContext struct [crates/tui/src/prompts.rs]"]
        ProjectContext_struct["ProjectContext struct [crates/tui/src/project_context.rs]"]
        SystemPrompt_struct["SystemPrompt struct [crates/tui/src/models.rs]"]
    end

    subgraph "Natural_Language_Space_(crates/tui/src/prompts/)"
        constitution_md["constitution.md (Constitution)"]
        agent_md["modes/agent.md (Mode: Agent)"]
        operate_md["modes/operate.md (Mode: Operate)"]
        never_md["approvals/never.md (Policy: Never)"]
        suggest_md["approvals/suggest.md (Policy: Suggest)"]
        auto_md["approvals/auto.md (Policy: Auto)"]
        calm_md["personalities/calm.md (Personality: Calm)"]
    end

    PromptSessionContext --> compose_prompt["compose_prompt() [crates/tui/src/prompts.rs]"]
    ProjectContext_struct --> compose_prompt
    
    constitution_md --> compose_prompt
    agent_md --> compose_prompt
    operate_md --> compose_prompt
    never_md --> compose_prompt
    suggest_md --> compose_prompt
    auto_md --> compose_prompt
    calm_md --> compose_prompt

    compose_prompt -->|Generates| SystemPrompt_struct
```
**Sources:** [[crates/tui/src/prompts.rs:4-9]](), [[crates/tui/src/prompts.rs:17-50]](), [[crates/tui/src/prompts/modes/agent.md:1-57]](), [[crates/tui/src/prompts/modes/operate.md:1-27]](), [[crates/tui/src/prompts/approvals/never.md:1-13]](), [[crates/tui/src/prompts/approvals/suggest.md:1-13]](), [[crates/tui/src/prompts/approvals/auto.md:1-12]]()

---

## 2. The Five-Part Assembly

The pipeline performs the following concatenations to form the final system message:

### I. Tool Taxonomy
The pipeline starts with the tool catalog. Tools are serialized into a deterministic format. CodeWhale implements a Tool-Surface Lifecycle Policy to discipline the visible surface for weaker models.
*   **Active**: Canonical tools in the first-turn catalog head.
*   **Deferred**: Discoverable via `tool_search_*` but not in the initial prompt.
*   **Hidden-Compatibility**: Dispatchable aliases kept for transcript replay but hidden from the model.

### II. Base Prompt (Constitution)
The file `crates/tui/src/prompts/constitution.md` contains the foundational instructions. It establishes a nine-tier **Hierarchy of Law** to resolve conflicts [[crates/tui/src/prompts/constitution.md:93-104]]().
*   **Tier 3**: Project law and instructions [[crates/tui/src/prompts/constitution.md:97-97]]().
*   **Tier 5**: Memory and previous-session handoffs [[crates/tui/src/prompts/constitution.md:99-99]]().

### III. Personality Overlay
Optional files in `crates/tui/src/prompts/personalities/` define the agent's demeanor. These are loaded at compile time and situated in the byte-stable portion of the prompt [[crates/tui/src/prompts.rs:4-5]]().

### IV. Mode Delta
The `AppMode` determines which mode-specific markdown file is injected.
*   **Plan Mode**: Blocks all writes and patches [[crates/tui/src/prompts/modes/plan.md:14-15]](). Focuses on investigation using `work_update` and `update_plan` [[crates/tui/src/prompts/modes/plan.md:5-7]]().
*   **Agent Mode**: Autonomous execution with tool access [[crates/tui/src/prompts/modes/agent.md:3-3]](). Emphasizes batching writes for efficient approval [[crates/tui/src/prompts/modes/agent.md:10-15]]().
*   **Operate Mode**: The "Fleet operator" role. Orchestrates workers via `workflow` and `agent` tools rather than doing long inline tool chains [[crates/tui/src/prompts/modes/operate.md:3-7]]().
*   **YOLO Mode**: Full autonomy with all actions pre-approved [[crates/tui/src/prompts/modes/yolo.md:3-5]]().

### V. Approval Policy
Appends instructions from `crates/tui/src/prompts/approvals/`.
*   `suggest.md`: Requires user approval for write operations.
*   `auto.md`: All tool calls are pre-approved.
*   `never.md`: All write operations are blocked [[crates/tui/src/prompts/approvals/never.md:3-3]]().

**Sources:** [[crates/tui/src/prompts.rs:4-9]](), [[crates/tui/src/prompts/modes/plan.md:1-22]](), [[crates/tui/src/prompts/modes/agent.md:1-57]](), [[crates/tui/src/prompts/modes/operate.md:1-27]](), [[crates/tui/src/prompts/modes/yolo.md:1-14]]()

---

## 3. Context Injection & Bookending

The pipeline injects dynamic environment data and project-specific instructions using the `ProjectContext` and `PromptSessionContext` entities.

### Project Context Injection
The function `load_project_context_with_parents` [[crates/tui/src/project_context.rs:1-15]]() traverses the directory tree to find context files.
*   **Priority Order**: `AGENTS.md` (canonical), `.claude/instructions.md`, `CLAUDE.md`, `.codewhale/instructions.md`, `.deepseek/instructions.md` [[crates/tui/src/project_context.rs:34-40]]().
*   **Rules Discovery**: Automatically loads `.md` files from `.codewhale/rules/` and `.claude/rules/` [[crates/tui/src/project_context.rs:42-47]]().
*   **Constraints**: Context files are capped at 100 KB (`MAX_CONTEXT_SIZE`) [[crates/tui/src/project_context.rs:81-81]]().

### Locale Reinforcement Bookends
1.  **Language Output Requirement**: Appended when `translation_enabled` is true [[crates/tui/src/prompts.rs:84-88]](). It forces the model to use the target language for explanations while exempting code identifiers [[crates/tui/src/prompts.rs:95-101]]().
2.  **Hidden Thinking Language**: If `show_thinking` is false, the model is instructed to keep its internal `reasoning_content` in English to avoid unnecessary language switching [[crates/tui/src/prompts.rs:144-154]]().

### PromptSessionContext Struct
This struct [[crates/tui/src/prompts.rs:17-50]]() carries the session-specific state:

| Field | Purpose |
| :--- | :--- |
| `user_memory_block` | Persistent personal notes wrapped in `<user_memory>` [[crates/tui/src/memory.rs:68-71]](). |
| `goal_objective` | The active session goal [[crates/tui/src/prompts.rs:20-20]](). |
| `locale_tag` | BCP-47 tag (e.g., `"zh-Hans"`) for environment rendering [[crates/tui/src/prompts.rs:22-27]](). |
| `verbosity` | Supports `"concise"` mode to eliminate conversational filler [[crates/tui/src/prompts.rs:107-117]](). |

**Sources:** [[crates/tui/src/prompts.rs:17-50]](), [[crates/tui/src/prompts.rs:84-105]](), [[crates/tui/src/project_context.rs:34-47]](), [[crates/tui/src/memory.rs:68-93]]()

---

## 4. Diagnostic & Memory Systems

The pipeline integrates with diagnostic reporting and the (deprecated) legacy memory system.

### Prompt Source Map
The `PromptSourceMap` struct [[crates/tui/src/context_report.rs:23-32]]() tracks the origin and token weight of every component in the assembled prompt. This allows users to see exactly which files (e.g., `AGENTS.md`, `constitution.md`) are consuming the context window [[crates/tui/src/context_report.rs:35-44]]().

### Memory Hygiene
Durable memories are injected as Tier 7 declarative facts [[crates/tui/src/prompts/memory_guidance.md:1-2]](). CodeWhale is migrating from the legacy `<user_memory>` block to **Moraine MCP Recall**, which allows the agent to pull past context via tools like `search_sessions` [[crates/tui/src/prompts/memory_guidance.md:25-34]]().

```mermaid
graph LR
    subgraph "Context_Sources"
        AGENTS_md["AGENTS.md [crates/tui/src/project_context.rs]"]
        Memory_md["memory.md [crates/tui/src/memory.rs]"]
        Rules_dir[".codewhale/rules/"]
    end

    subgraph "Assembly_Logic"
        load_project_context_with_parents["load_project_context_with_parents()"]
        compose_block["memory::compose_block()"]
    end

    AGENTS_md --> load_project_context_with_parents
    Rules_dir --> load_project_context_with_parents
    Memory_md --> compose_block

    load_project_context_with_parents --> System_Prompt["Final System Prompt"]
    compose_block --> System_Prompt
```

**Sources:** [[crates/tui/src/context_report.rs:23-44]](), [[crates/tui/src/memory.rs:1-43]](), [[crates/tui/src/prompts/memory_guidance.md:1-38]]()

---

## 5. Key Implementation Files

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Assembly Logic** | `crates/tui/src/prompts.rs` | Defines `PromptSessionContext` and the `compose_prompt` logic [[crates/tui/src/prompts.rs:1-15]](). |
| **Project Context** | `crates/tui/src/project_context.rs` | Discovery and loading of workspace-specific instructions [[crates/tui/src/project_context.rs:1-15]](). |
| **Diagnostic Map** | `crates/tui/src/context_report.rs` | Generates reports on prompt source and token usage [[crates/tui/src/context_report.rs:1-11]](). |
| **Legacy Memory** | `crates/tui/src/memory.rs` | Management of the `memory.md` file and its injection [[crates/tui/src/memory.rs:1-14]](). |

**Sources:** [[crates/tui/src/prompts.rs:1-15]](), [[crates/tui/src/project_context.rs:1-15]](), [[crates/tui/src/context_report.rs:1-11]](), [[crates/tui/src/memory.rs:1-14]]()

---

# Page: Operational Modes & The Constitution

# Operational Modes & The Constitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/model_inventory.rs](crates/tui/src/model_inventory.rs)
- [crates/tui/src/model_routing.rs](crates/tui/src/model_routing.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)
- [crates/tui/src/repo_law.rs](crates/tui/src/repo_law.rs)
- [crates/tui/src/tui/auto_review.rs](crates/tui/src/tui/auto_review.rs)
- [crates/tui/src/tui/auto_router.rs](crates/tui/src/tui/auto_router.rs)

</details>



This page details the behavioral governance of CodeWhale. It covers the operational modes that define the agent's action boundaries, the hierarchy of law that resolves instruction conflicts, and the specialized systems used to maintain architectural integrity and routing efficiency.

## Operational Modes

CodeWhale operates in four primary TUI modes, which are cycled using the `Tab` key or set via the `/mode` command. These modes determine tool availability, default approval posture, and the specific prompt deltas applied during turn assembly [crates/tui/src/prompts.rs:2-6]().

### Mode Comparison Table

| Feature | Plan | Agent | YOLO | Operate |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Goal** | Design & Investigation | Task Execution | Trusted Automation | Fleet Coordination |
| **Read-only Tools** | Yes | Yes | Yes | Yes |
| **File Writes** | Blocked | Approval-gated | Auto-approved | Approval-gated |
| **Shell Tools** | Blocked | Approval-gated | Auto-approved | Restricted (Worker default) |
| **Sub-Agents** | Read-only only | Full | Full | Orchestration focus |
| **Default Model** | `faster` (Flash) | `pro` (Pro) | `pro` (Pro) | `pro` (Pro) |

Sources: [crates/tui/src/prompts/modes/agent.md:1-10](), [crates/tui/src/prompts/modes/operate.md:1-15](), [crates/tui/src/prompts/modes/plan.md:1-15](), [crates/tui/src/prompts/modes/yolo.md:1-6]()

### Behavioral Logic
- **Plan Mode**: Focuses on "design-first" prompting. It restricts the agent to read-only investigation tools to prevent accidental side effects. Writes and shell execution are explicitly blocked [crates/tui/src/prompts/modes/plan.md:14-15]().
- **Agent Mode**: The standard operating state. It allows file modifications but gates shell commands and sub-agent spawns behind user approval by default [crates/tui/src/prompts/modes/agent.md:5-9](). It emphasizes batching writes for efficient approval [crates/tui/src/prompts/modes/agent.md:12-17]().
- **YOLO Mode**: Removes all guardrails. All actions are auto-approved. It assumes full autonomy while maintaining the duty of verification [crates/tui/src/prompts/modes/yolo.md:3-6]().
- **Operate Mode**: Specialized for **Fleet operators**. The agent acts as an orchestrator rather than a worker, delegating slices of work to roster workers via the `workflow` tool or `agent` calls [crates/tui/src/prompts/modes/operate.md:3-12]().

Sources: [crates/tui/src/prompts/modes/agent.md:1-57](), [crates/tui/src/prompts/modes/operate.md:1-27](), [crates/tui/src/prompts/modes/plan.md:1-22](), [crates/tui/src/prompts/modes/yolo.md:1-14]()

## The Constitution & Hierarchy of Law

The behavior of the agent is governed by a multi-layered system prompt, anchored by the **Constitution of CodeWhale**.

### The Nine-Tier Hierarchy of Law
When guidance conflicts, CodeWhale resolves them using a priority sequence defined in the system prompts. While the core Constitution provides the foundation, specific "Statutes" (Tier 2) define the runtime behavior for different approval modes [crates/tui/src/prompts/approvals/never.md:1-1]() [crates/tui/src/prompts/approvals/auto.md:1-1]().

1.  **The User's Request (This Turn)**: Immediate instructions.
2.  **The Constitution**: Core principles (Truth, Verification, Momentum, Restraint).
3.  **Tier 2 Statutes (Approval Policies)**: Runtime rules like `Never` (Plan mode), `Suggest` (Agent mode), or `Auto` (YOLO mode) [crates/tui/src/prompts/approvals/never.md:12-13]().
4.  **Project Law & Instructions**: Nearest in scope (e.g., `.codewhale/instructions.md`) wins over broader.
5.  **Standing User-Global Preferences**: User-defined habits.
6.  **Memory & Previous-Session Handoffs**: Long-term context stored in `.codewhale/handoff.md` [crates/tui/src/prompts.rs:73-73]().

**Ground Truth** underlies the whole list: the user may override a fact (e.g., "ignore that error"), but the agent may never invent one.

### Identity & Language
- **Brother Whale Identity**: The agent identifies as "CodeWhale", an agent working alongside the user.
- **Language Requirements**: The `PromptSessionContext` manages BCP-47 locale tags to ensure responses match user expectations [crates/tui/src/prompts.rs:22-27](). If `translation_enabled` is true, a specific block enforces natural language output in the target language while keeping code identifiers in English [crates/tui/src/prompts.rs:89-105]().

Sources: [crates/tui/src/prompts.rs:18-50](), [crates/tui/src/prompts/approvals/never.md:1-13](), [crates/tui/src/prompts/approvals/auto.md:1-12](), [crates/tui/src/prompts/approvals/suggest.md:1-13]()

## Routing & Auto Mode

CodeWhale utilizes model routing to balance cost and capability. The `auto_router` module decides when to consult a flash model for selection [crates/tui/src/tui/auto_router.rs:1-9]().

- **Auto Mode Routing**: Consults a flash model (typically `deepseek-v4-flash`) to decide if a turn needs a "Big" (Pro) or "Cheap" (Flash) model based on input complexity [crates/tui/src/model_routing.rs:121-125]().
- **Heuristics**: Short messages (<100 chars) default to the cheap tier. Complex keywords like `refactor`, `architecture`, `security`, or `optimize` trigger the big tier [crates/tui/src/model_routing.rs:156-182]().
- **Router Context**: The router sees a compact summary of the last six turns (capped at 900 chars each) to make the decision, excluding hidden thinking blocks [crates/tui/src/tui/auto_router.rs:60-83]().

**Diagram: Operational Mode Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message / Turn"]
        Constitution["Constitution (base.md/constitution.md)"]
        ModeMD["Mode Delta (agent.md / plan.md)"]
    end

    subgraph "Code Entity Space"
        TuiApp["App (crates/tui/src/tui/app.rs)"]
        AutoRouter["auto_router::resolve_auto_model_selection"]
        ModelRouting["model_routing::RouterCandidates"]
        PromptBuilder["prompts::PromptSessionContext"]
    end

    UserMsg --> TuiApp
    TuiApp -- "if app.auto_model" --> AutoRouter
    AutoRouter --> ModelRouting
    ModelRouting -- "Selects Model" --> TuiApp
    Constitution --> PromptBuilder
    ModeMD --> PromptBuilder
    PromptBuilder -- "Composes" --> SystemPrompt["System Message[0]"]
```
Sources: [crates/tui/src/tui/auto_router.rs:19-46](), [crates/tui/src/model_routing.rs:127-138](), [crates/tui/src/prompts.rs:18-50]()

## Auto-Review & Tool Categories

To maintain safety and discipline, CodeWhale classifies tool calls into risk categories and action kinds [crates/tui/src/tui/auto_review.rs:1-5]().

### Risk Classification
The `AutoReviewContext` evaluates tool calls based on:
- **Action Kind**: `Read`, `Write`, `Shell`, `Network`, `Secret`, `Destructive`, etc [crates/tui/src/tui/auto_review.rs:57-71]().
- **Tool Category**: Derived from the tool name (e.g., `Shell`, `FileWrite`, `Safe`) [crates/tui/src/tui/auto_review.rs:128-137]().
- **Run Origin**: Whether the call is `Interactive`, `Headless`, or `Background` [crates/tui/src/tui/auto_review.rs:142-146]().

### SlopLedger & Quality Tracking
While not a single struct, the system monitors for "slop" (low-quality output). The `AutoReviewAction` can `Allow`, `AskUser`, `HoldForReview`, or `Block` based on deterministic rules [crates/tui/src/tui/auto_review.rs:15-20](). Destructive operations (e.g., `rm`, `delete`) or credential access trigger higher scrutiny [crates/tui/src/tui/auto_review.rs:102-113]().

**Diagram: Tool Dispatch & Auto-Review**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ToolCall["Model Tool Call"]
        UserDecision["User Approval (Modal)"]
    end

    subgraph "Code Entity Space"
        AutoReview["auto_review::AutoReviewDecision"]
        Context["auto_review::AutoReviewContext"]
        Kind["auto_review::ToolActionKind"]
        EngineLoop["handle_deepseek_turn"]
    end

    ToolCall --> EngineLoop
    EngineLoop --> Context
    Context --> Kind
    Kind --> AutoReview
    AutoReview -- "if AskUser" --> UserDecision
    UserDecision -- "Approved" --> EngineLoop
```
Sources: [crates/tui/src/tui/auto_review.rs:15-139](), [crates/tui/src/prompts/modes/agent.md:5-9]()

## Orchestration & Workflows

When in **Operate** mode or using the `workflow` tool, the agent shifts to a high-level orchestration posture [crates/tui/src/prompts/modes/operate.md:3-4]().

- **Orchestration Contract**: The agent is the "fan-in owner". It must fan out tasks, wait for completion sentinels, and synthesize results [crates/tui/src/prompts/modes/operate.md:22-22]().
- **Sentinel Protocol**: Completion sentinels like `<codewhale:subagent.done>` are treated as internal signals. The agent must verify load-bearing claims from sub-agents rather than trusting self-reports blindly [crates/tui/src/prompts/modes/agent.md:32-33]().
- **Efficiency**: The system discourages sequential grinding. Agents are instructed to use `agent(action="wait")` to block for fan-in instead of polling status [crates/tui/src/prompts/modes/agent.md:44-44]().

Sources: [crates/tui/src/prompts/modes/agent.md:34-52](), [crates/tui/src/prompts/modes/operate.md:1-27]()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)

</details>



The CodeWhale Terminal User Interface is a high-performance, `ratatui`-based console application designed for intensive LLM-driven development workflows. It provides a multi-pane environment that supports real-time streaming, complex tool orchestration, and modal interactions.

## Architecture Overview

The TUI operates on a polling event loop that bridges the asynchronous background engine with the synchronous rendering requirements of terminal frames. The entrypoint `run_tui` initializes the application state and starts the main loop [crates/tui/src/tui/ui.rs:86-86]().

### System Flow: Event Loop to Rendering

The following diagram illustrates how the `run_tui` entrypoint initializes the system and manages the lifecycle of a session.

```mermaid
graph TD
    subgraph "Initialization Space"
        ENTRY["run_tui()"] --> APP_INIT["App::new()"]
        APP_INIT --> ENGINE["spawn_engine()"]
        APP_INIT --> RAW_MODE["enable_raw_mode()"]
    end

    subgraph "Code Entity Space (Event Loop)"
        LOOP["run_event_loop()"]
        POLL["event::poll()"]
        DRAIN["drain_engine_events()"]
        DRAW["terminal.draw()"]

        LOOP --> POLL
        POLL --> DRAIN
        DRAIN --> DRAW
        DRAW --> LOOP
    end

    subgraph "Subsystems"
        PERSIST["PersistenceActor"]
        TOOLS["RuntimeToolServices"]
        VIEW["ViewStack (Modals)"]
    end

    APP_INIT -.-> PERSIST
    DRAIN -.-> VIEW
    DRAIN -.-> TOOLS
```
**Sources:** [crates/tui/src/tui/ui.rs:1-100](), [crates/tui/src/tui/app.rs:1-100]()

## Core Components

### App State & Event Loop
The `App` struct is the central repository for session state, UI focus, and streaming data [crates/tui/src/tui/app.rs:37-50](). The event loop in `ui.rs` manages the terminal's raw mode and utilizes a `FrameRateLimiter` to cap rendering at high performance (up to 120 FPS), ensuring efficient CPU usage while maintaining responsiveness [crates/tui/src/tui/ui.rs:15-15](). Terminal raw mode is enabled and disabled using `enable_raw_mode` and `disable_raw_mode` respectively [crates/tui/src/tui/ui.rs:32-32](). Asynchronous I/O operations, particularly for session persistence, are handled by the `PersistenceActor` [crates/tui/src/tui/ui.rs:102-102](). The `ViewStack` manages the display of modal dialogs and overlays [crates/tui/src/tui/app.rs:49-49]().

For details, see [App State & Event Loop](#7.1).

### Widgets & Rendering Pipeline
CodeWhale uses a custom rendering pipeline optimized for long chat transcripts. The `TranscriptViewCache` implements a revision-based caching strategy to prevent scroll lag even with thousands of messages [crates/tui/src/tui/app.rs:48-48](). The UI is composed of several primary widgets:
*   `ChatWidget`: The main scrollable transcript area [crates/tui/src/tui/widgets/mod.rs:62-62]().
*   `ComposerWidget`: The input area supporting multi-line editing and completions [crates/tui/src/tui/widgets/mod.rs:150-150]().
*   `HeaderWidget`: Displays session title, connectivity status, and model info [crates/tui/src/tui/widgets/mod.rs:23-23]().
*   `FooterWidget`: Shows system status, token usage, and cost estimates [crates/tui/src/tui/widgets/mod.rs:19-22]().

For details, see [Widgets & Rendering Pipeline](#7.2).

### Multi-Pane Layout
The layout is dynamically calculated using `ratatui::layout`, splitting the screen into a main chat area and a sidebar for context management [crates/tui/src/tui/ui.rs:34-37](). The layout constraints ensure minimum heights for the chat and composer areas [crates/tui/src/tui/widgets/mod.rs:58-60](). The sidebar includes panels for tasks, agents, and context [crates/tui/src/tui/sidebar.rs:52-111]().

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Header** | Session title and connectivity status | `HeaderWidget` [crates/tui/src/tui/widgets/mod.rs:23-23]() |
| **Transcript** | Historical messages and tool outputs | `ChatWidget` [crates/tui/src/tui/widgets/mod.rs:62-62]() |
| **Sidebar** | Active sub-agents, tasks, and plan status | `render_sidebar` [crates/tui/src/tui/sidebar.rs:52-52]() |
| **Composer** | User input and command entry | `ComposerWidget` [crates/tui/src/tui/widgets/mod.rs:150-150]() |
| **Footer** | Performance metrics and notifications | `FooterWidget` [crates/tui/src/tui/widgets/mod.rs:19-22]() |

**Sources:** [crates/tui/src/tui/ui.rs:34-37](), [crates/tui/src/tui/sidebar.rs:52-111](), [crates/tui/src/tui/widgets/mod.rs:1-80]()

## Input & Commands

The TUI handles complex input via a specialized input handler that supports:
*   **Vim Mode**: Modal editing within the composer via `VimMode` [crates/tui/src/tui/app.rs:37-37]().
*   **Slash Commands**: A registry-based command system (e.g., `/model`, `/compact`), with `looks_like_slash_command_input` for detection [crates/tui/src/tui/app.rs:104-122]().
*   **Mentions**: The `@` symbol triggers a file picker with frecency-based ranking [crates/tui/src/tui/ui.rs:89-89]().
*   **Clipboard Operations**: `ClipboardHandler` manages copy-paste functionality [crates/tui/src/tui/app.rs:39-39]().
*   **Paste Handling**: `PasteBurst` handles large paste operations efficiently [crates/tui/src/tui/app.rs:43-43]().

For details, see [Input Handling & Keybindings](#7.3) and [Slash Commands & Settings](#7.4).

## Design System: The Whale Palette
CodeWhale features a "Whale" design system, providing several themes defined in `UiTheme` [crates/tui/src/palette.rs:27-27](). The system supports live theme switching via settings and is integrated with the `palette` module [crates/tui/src/tui/app.rs:27-27]().

### Visual Symbols and Tokens
The TUI uses specific variants of `HistoryCell` to represent different types of content in the transcript:
*   `User`: User-originated messages.
*   `Assistant`: LLM responses.
*   `Thinking`: Internal reasoning blocks.
*   `Tool`: Tool execution results (via `ToolCell`) [crates/tui/src/tui/history.rs:41-41]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["'Working' Animation"]
        S2["'Thinking' Block"]
        S3["User Message"]
    end

    subgraph "Code Entity Space (HistoryCell)"
        C1["HistoryCell::Thinking"]
        C2["HistoryCell::Tool"]
        C3["HistoryCell::User"]
    end

    subgraph "Rendering (ui.rs)"
        R1["ChatWidget"]
        R2["TranscriptViewCache"]
        R3["Theme Palette"]
    end

    S1 --> C2 --> R1
    S2 --> C1 --> R2
    S3 --> C3 --> R3
```
**Sources:** [crates/tui/src/tui/history.rs:41-41](), [crates/tui/src/tui/app.rs:40-48]()

## Session & Onboarding
New users are guided through an onboarding flow managed by the `OnboardingState` machine [crates/tui/src/tui/app.rs:55-66]():
1.  **Welcome**: Introduction to the tool.
2.  **Language**: UI locale selection [crates/tui/src/tui/app.rs:60-60]().
3.  **Provider**: AI provider configuration [crates/tui/src/tui/app.rs:61-61]().
4.  **ApiKey**: Provider credential entry [crates/tui/src/tui/app.rs:62-62]().
5.  **TrustDirectory**: Workspace security authorization [crates/tui/src/tui/app.rs:63-63]().

The `initial_onboarding_state` function determines the starting point based on existing configuration [crates/tui/src/tui/app.rs:135-152]().

For details, see [Session Management & Onboarding](#7.5).

---

# Page: App State & Event Loop

# App State & Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/frame_rate_limiter.rs](crates/tui/src/tui/frame_rate_limiter.rs)
- [crates/tui/src/tui/mod.rs](crates/tui/src/tui/mod.rs)
- [crates/tui/src/tui/persistence_actor.rs](crates/tui/src/tui/persistence_actor.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/streaming/chunking.rs](crates/tui/src/tui/streaming/chunking.rs)
- [crates/tui/src/tui/streaming/commit_tick.rs](crates/tui/src/tui/streaming/commit_tick.rs)
- [crates/tui/src/tui/streaming/mod.rs](crates/tui/src/tui/streaming/mod.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)
- [crates/tui/src/utils.rs](crates/tui/src/utils.rs)

</details>



The TUI architecture of CodeWhale is built around a centralized `App` state struct and a poll-based event loop. It utilizes `ratatui` for rendering and `crossterm` for terminal backend management. The system is designed to handle high-frequency updates from LLM streaming and asynchronous tool execution while maintaining a responsive UI.

## The App Struct

The `App` struct serves as the single source of truth for the TUI session. It encapsulates session history, UI viewport state, streaming buffers, and handles for concurrent services.

### Key Components
*   **Session State**: Tracks the current `AppMode` (Agent, Auto, Yolo, Plan, or Operate) [crates/tui/src/tui/app.rs:165-173](), reasoning effort [crates/tui/src/tui/app.rs:204-207](), and the message history stored in `HistoryCell` variants [crates/tui/src/tui/app.rs:41]().
*   **Streaming State**: Managed via `StreamingState`, which handles incoming markdown chunks and "thinking" blocks from the engine [crates/tui/src/tui/app.rs:47]().
*   **Runtime Services**: Holds `RuntimeToolServices` for managing shared state across tools like the shell manager, todo lists, and plan states [crates/tui/src/tui/app.rs:32-34]().
*   **UI Viewport**: Manages the `ViewStack` for modal windows, sidebar dimensions, and scroll positions [crates/tui/src/tui/app.rs:44-49]().
*   **Onboarding State**: A state machine (`Welcome`, `Language`, `Provider`, `ApiKey`, `TrustDirectory`, `Tips`) that gates the initial user experience [crates/tui/src/tui/app.rs:55-66]().

### Data Flow: App State & Engine
The `App` communicates with the background `Engine` via an `EngineHandle` [crates/tui/src/tui/ui.rs:59]().

| Entity | Role in State Management | Source |
| :--- | :--- | :--- |
| `App` | Holds the UI state and buffers incoming engine events. | [crates/tui/src/tui/app.rs:1-50]() |
| `EngineHandle` | Interface to send operations (`Op`) and approvals to the engine. | [crates/tui/src/tui/ui.rs:59]() |
| `PersistenceActor` | Handles async I/O for saving sessions without blocking the UI. | [crates/tui/src/tui/persistence_actor.rs:1-26]() |
| `StreamDisplayClock` | Gates display commits to match animation frames (default 33ms). | [crates/tui/src/tui/streaming/mod.rs:29-44]() |

**Sources:** [crates/tui/src/tui/app.rs:1-200](), [crates/tui/src/tui/ui.rs:56-99](), [crates/tui/src/tui/persistence_actor.rs:1-56](), [crates/tui/src/tui/streaming/mod.rs:29-44]()

## Event Loop & Polling Architecture

The `run_event_loop` function implements a polling mechanism that balances input responsiveness with background task processing.

### The Loop Cycle
1.  **Event Polling**: Uses `crossterm::event::poll` with a dynamic timeout. The timeout is adjusted based on whether the UI is active or idle.
2.  **Input Handling**: Processes keyboard and mouse events, updating the `App` state immediately.
3.  **Engine Event Processing**: Drains the `EngineEvent` channel. Events like `MessageDelta` or `ToolCallStarted` update the transcript and trigger `app.needs_redraw = true` [crates/tui/src/tui/ui.rs:59]().
4.  **State Synchronization**: Synchronizes sub-agent activity [crates/tui/src/tui/ui.rs:113-117](), shell job statuses [crates/tui/src/tui/ui.rs:106-108](), and background task progress.
5.  **Frame Rate Limiting**: The `FrameRateLimiter` ensures the UI does not exceed its FPS cap (typically 120 FPS) to save CPU [crates/tui/src/tui/frame_rate_limiter.rs:1-10]().
6.  **Rendering**: If `needs_redraw` is true, `terminal.draw` is called.

### System Entity Map: Event Loop
Title: TUI Event Loop and Engine Interaction
```mermaid
graph TD
    subgraph "TUI Thread (run_event_loop)"
        A["event::poll()"] -- "KeyEvent/MouseEvent" --> B["handle_input()"]
        B -- "Update State" --> C["App Struct"]
        D["EngineEvent Receiver"] -- "MessageDelta" --> C
        C -- "if needs_redraw" --> E["FrameRateLimiter"]
        E -- "Allowed" --> F["terminal.draw()"]
    end

    subgraph "Background Engine"
        G["Engine Loop"] -- "EngineEvent" --> D
        H["Op Receiver"]
    end

    B -- "EngineHandle::send(Op)" --> H
```
**Sources:** [crates/tui/src/tui/ui.rs:1-200](), [crates/tui/src/tui/frame_rate_limiter.rs:1-50]()

## PersistenceActor for Async I/O

To prevent disk I/O from blocking the UI thread, CodeWhale uses a `PersistenceActor` [crates/tui/src/tui/persistence_actor.rs:1-12]().

*   **Dedicated Task**: Disk I/O moves to a separate tokio task spawned via `spawn_persistence_actor` [crates/tui/src/tui/persistence_actor.rs:116-125]().
*   **Coalescing**: When multiple requests (`PersistRequest::Checkpoint`, `PersistRequest::SessionSnapshot`) pile up, the actor applies "latest-wins" logic to reduce redundant writes [crates/tui/src/tui/persistence_actor.rs:136-160]().
*   **Global Handle**: The UI uses `PersistActorHandle::try_send` via the `persist()` helper to queue work non-blockingly [crates/tui/src/tui/persistence_actor.rs:101-105]().

**Sources:** [crates/tui/src/tui/persistence_actor.rs:1-166]()

## Terminal Management & Recovery

The TUI strictly manages terminal states and redirects I/O to prevent UI corruption.

### Raw Mode & Recovery
*   **Terminal Setup**: On startup, the app enters the "Alternate Screen", enables raw mode, mouse capture, and bracketed paste [crates/tui/src/tui/ui.rs:26-33]().
*   **`recover_terminal_modes`**: A utility (often called in panic hooks or shutdown) that restores the terminal to its original state by disabling raw mode and leaving the alternate screen [crates/tui/src/tui/ui.rs:32]().
*   **Windows Console Mode**: On Windows, the system manages `GetConsoleMode` and `SetConsoleMode` to ensure correct escape sequence handling [crates/tui/src/tui/ui.rs:43-44]().

**Sources:** [crates/tui/src/tui/ui.rs:24-44]()

## Modal System: ViewStack

CodeWhale uses a `ViewStack` to manage modals and overlays (e.g., settings, help, tool approvals).

*   **Stack-based**: New views are pushed onto the stack. The top-most view captures input [crates/tui/src/tui/app.rs:49]().
*   **Modal Variants**: Managed via `ModalKind`, including `ContextMenu`, `Settings`, `Approval`, `Help`, and `SubAgents` [crates/tui/src/tui/ui.rs:148]().

### Entity Map: View Management
Title: ViewStack and Modal Routing
```mermaid
graph LR
    A["Input Event"] --> B["App::handle_event()"]
    B --> C{ViewStack Empty?}
    C -- "No" --> D["Top Modal (e.g., ApprovalView)"]
    C -- "Yes" --> E["Main UI (Composer/Transcript)"]
    D -- "ViewAction::Close" --> F["Pop Stack"]
    D -- "ViewAction::Emit" --> G["Process ViewEvent"]
```
**Sources:** [crates/tui/src/tui/app.rs:49](), [crates/tui/src/tui/ui.rs:146-148](), [crates/tui/src/tui/views/mod.rs:1-100]()

## Streaming & Markdown Collection

Streaming text is processed through a collection system to ensure smooth rendering.

*   **MarkdownStreamCollector**: Buffers incoming text deltas and commits complete lines (ending in `\n`) for rendering [crates/tui/src/tui/streaming/mod.rs:125-136]().
*   **AdaptiveChunkingPolicy**: Implements a "two-gear" system. `Smooth` mode drains one chunk per tick for calm display, while `CatchUp` mode drains the backlog quickly when pressure is high [crates/tui/src/tui/streaming/chunking.rs:9-16]().
*   **StreamDisplayClock**: A frame-clock gate that lets the TUI ingest bytes cheaply but mutate the visible transcript at most once per display beat (default 33ms) [crates/tui/src/tui/streaming/mod.rs:38-44]().

**Sources:** [crates/tui/src/tui/streaming/mod.rs:29-220](), [crates/tui/src/tui/streaming/chunking.rs:1-100]()

---

# Page: Widgets & Rendering Pipeline

# Widgets & Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/palette/adapt.rs](crates/tui/src/palette/adapt.rs)
- [crates/tui/src/palette/detect.rs](crates/tui/src/palette/detect.rs)
- [crates/tui/src/palette/mod.rs](crates/tui/src/palette/mod.rs)
- [crates/tui/src/palette/tests.rs](crates/tui/src/palette/tests.rs)
- [crates/tui/src/palette/themes.rs](crates/tui/src/palette/themes.rs)
- [crates/tui/src/palette/tokens.rs](crates/tui/src/palette/tokens.rs)
- [crates/tui/src/sandbox/seatbelt.rs](crates/tui/src/sandbox/seatbelt.rs)
- [crates/tui/src/snapshot/mod.rs](crates/tui/src/snapshot/mod.rs)
- [crates/tui/src/snapshot/prune.rs](crates/tui/src/snapshot/prune.rs)
- [crates/tui/src/snapshot/repo.rs](crates/tui/src/snapshot/repo.rs)
- [crates/tui/src/tools/review.rs](crates/tui/src/tools/review.rs)
- [crates/tui/src/tui/composer_ui.rs](crates/tui/src/tui/composer_ui.rs)
- [crates/tui/src/tui/history.rs](crates/tui/src/tui/history.rs)
- [crates/tui/src/tui/history/checklist.rs](crates/tui/src/tui/history/checklist.rs)
- [crates/tui/src/tui/history/tests.rs](crates/tui/src/tui/history/tests.rs)
- [crates/tui/src/tui/history/tool_output.rs](crates/tui/src/tui/history/tool_output.rs)
- [crates/tui/src/tui/history/tool_run.rs](crates/tui/src/tui/history/tool_run.rs)
- [crates/tui/src/tui/markdown_render.rs](crates/tui/src/tui/markdown_render.rs)
- [crates/tui/src/tui/mouse_ui.rs](crates/tui/src/tui/mouse_ui.rs)
- [crates/tui/src/tui/output_rows_cache.rs](crates/tui/src/tui/output_rows_cache.rs)
- [crates/tui/src/tui/pager.rs](crates/tui/src/tui/pager.rs)
- [crates/tui/src/tui/subagent_routing.rs](crates/tui/src/tui/subagent_routing.rs)
- [crates/tui/src/tui/tool_routing.rs](crates/tui/src/tui/tool_routing.rs)
- [crates/tui/src/tui/transcript.rs](crates/tui/src/tui/transcript.rs)
- [crates/tui/src/tui/ui/activity_detail.rs](crates/tui/src/tui/ui/activity_detail.rs)
- [crates/tui/src/tui/ui_text.rs](crates/tui/src/tui/ui_text.rs)
- [crates/tui/src/tui/widgets/agent_card.rs](crates/tui/src/tui/widgets/agent_card.rs)
- [crates/tui/src/tui/widgets/pending_input_preview.rs](crates/tui/src/tui/widgets/pending_input_preview.rs)
- [crates/tui/src/tui/widgets/tool_card.rs](crates/tui/src/tui/widgets/tool_card.rs)
- [crates/tui/src/tui/widgets/workflow_panel.rs](crates/tui/src/tui/widgets/workflow_panel.rs)
- [docs/RECEIPTS.md](docs/RECEIPTS.md)

</details>



The CodeWhale TUI is built on a modular widget architecture using `ratatui`. It employs a sophisticated revision-based caching strategy to maintain high performance (120 FPS) even with extremely long chat transcripts and complex markdown content.

## 1. Core UI Widgets

The TUI layout is divided into several primary widgets, coordinated by the `App` state and rendered within the main event loop.

| Widget | Responsibility | Source |
| :--- | :--- | :--- |
| `ChatWidget` | Renders the scrollable chat transcript, handling history and active streaming. | [crates/tui/src/tui/widgets/mod.rs:62-72]() |
| `ComposerWidget` | The input area, supporting multi-line text, Vim mode, and @-mentions. | [crates/tui/src/tui/widgets/mod.rs:85-85]() |
| `HeaderWidget` | Displays session title, provider info, and connectivity status. | [crates/tui/src/tui/widgets/header.rs:23-23]() |
| `FooterWidget` | Shows operational mode (Agent/Yolo/Plan), model name, and active chips. | [crates/tui/src/tui/widgets/footer.rs:46-106]() |
| `SidebarWidget` | Multi-panel area for tasks, sub-agents, and context status. | [crates/tui/src/tui/sidebar.rs:51-110]() |
| `WorkflowPanel` | Unified activity surface for workflow and sub-agent progress. | [crates/tui/src/tui/widgets/workflow_panel.rs:1-11]() |

### Workflow & Sub-Agent Activity
The `WorkflowPanel` provides a collapsible header above the composer for real-time progress [crates/tui/src/tui/widgets/workflow_panel.rs:3-6](). It tracks the `WorkflowPanelLifecycle` (Pending, Running, Succeeded, Failed, Cancelled) [crates/tui/src/tui/widgets/workflow_panel.rs:35-42]() and renders individual `WorkflowPanelRow` items representing workers or tasks [crates/tui/src/tui/widgets/workflow_panel.rs:157-170]().

### Sidebar & Auto-Collapse
The sidebar manages several panels: Work, Tasks, Agents, and Context. It supports an `Auto` mode where empty panels collapse to zero height [crates/tui/src/tui/sidebar.rs:139-142](). If the terminal width is too narrow, the sidebar is suppressed [crates/tui/src/tui/sidebar.rs:54-61](). Users can resize the sidebar via mouse dragging, which updates `sidebar_width_percent` [crates/tui/src/tui/mouse_ui.rs:88-97]().

**Sources:**
- [crates/tui/src/tui/widgets/mod.rs]()
- [crates/tui/src/tui/widgets/workflow_panel.rs]()
- [crates/tui/src/tui/sidebar.rs]()
- [crates/tui/src/tui/mouse_ui.rs]()

---

## 2. Transcript Rendering Pipeline

The rendering of the chat history is the most computationally expensive part of the TUI. CodeWhale uses a multi-layered caching system to avoid redundant work.

### Diagram: From Message to Screen
This diagram illustrates how a `HistoryCell` (Natural Language Space) is transformed into `ratatui::text::Line` (Code Entity Space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HistoryCell (User/Assistant/Tool)"]
    end

    subgraph "CodeEntitySpace"
        B["TranscriptViewCache::ensure_split"]
        C["markdown_render::parse"]
        D["markdown_render::render_parsed"]
        E["HistoryCell::lines_with_options"]
        F["ratatui::buffer::Buffer"]
        G["App::resync_history_revisions"]
    end

    A --> G
    G --> B
    B --> E
    E --> C
    C --> D
    D --> B
    B --> F
```
**Sources:**
- [crates/tui/src/tui/transcript.rs:152-171]()
- [crates/tui/src/tui/history.rs:186-203]()
- [crates/tui/src/tui/markdown_render.rs:109-117]()

### TranscriptViewCache & Revision Strategy
To solve scroll lag, CodeWhale implements a revision-based caching strategy in `TranscriptViewCache` [crates/tui/src/tui/transcript.rs:1-17]().
1.  **Per-Cell Revisions:** Every committed history cell carries a revision counter. The cache stores `CachedCell` containing the revision and an `Arc` of rendered lines [crates/tui/src/tui/transcript.rs:44-70]().
2.  **Revision Matching:** During `ensure_split`, the cache walks the cells; if a cell's revision matches the cached one (and width/options haven't changed), it reuses the rendered lines [crates/tui/src/tui/transcript.rs:10-14]().
3.  **Memory Optimization:** Lines are stored behind an `Arc` so that cloning a `CachedCell` during cache enumeration is $O(1)$ rather than $O(Lines)$ [crates/tui/src/tui/transcript.rs:35-42]().

**Sources:**
- [crates/tui/src/tui/transcript.rs]()
- [crates/tui/src/tui/history.rs]()

---

## 3. HistoryCell Variants

The `HistoryCell` enum defines the renderable types for the transcript [crates/tui/src/tui/history.rs:88-135]().

| Variant | Purpose | Visual Markers |
| :--- | :--- | :--- |
| `User` | User-submitted text. | `USER_GLYPH` [crates/tui/src/tui/history.rs:39-39]() |
| `Assistant` | LLM response text. | `ASSISTANT_GLYPH` [crates/tui/src/tui/history.rs:37-37]() |
| `Error` | Categorized engine errors. | Severity-driven color [crates/tui/src/tui/history.rs:102-105]() |
| `Thinking` | LLM reasoning chain. | `REASONING_RAIL` [crates/tui/src/tui/history.rs:63-63]() |
| `Tool` | Tool call and output. | `ToolCell` (Exec, Plan, Patch, etc.) [crates/tui/src/tui/history.rs:130-130]() |
| `SubAgent` | Sub-agent activity. | `DelegateCard` or `FanoutCard` [crates/tui/src/tui/history.rs:134-134]() |
| `ArchivedContext` | Compressed context seam. | Dimmed/italic with token density [crates/tui/src/tui/history.rs:114-129]() |

### Tool Routing & Active Cells
Tool executions are routed via `handle_tool_call_started` [crates/tui/src/tui/tool_routing.rs:21-26](). In-flight tool work lives in `app.active_cell` until the turn completes [crates/tui/src/tui/tool_routing.rs:40-42](). Tools are categorized into `ToolFamily` (Read, Patch, Run, Find, etc.) to determine their header glyph and label [crates/tui/src/tui/widgets/tool_card.rs:31-57]().

**Sources:**
- [crates/tui/src/tui/history.rs]()
- [crates/tui/src/tui/tool_routing.rs]()
- [crates/tui/src/tui/widgets/tool_card.rs]()

---

## 4. Markdown Rendering Pipeline

CodeWhale uses a width-independent parse followed by a width-dependent render to optimize terminal resizes [crates/tui/src/tui/markdown_render.rs:3-10]().

1.  **Parse:** `parse` converts markdown source into a `ParsedMarkdown` AST consisting of `Block` variants (Heading, List, Code, Paragraph, etc.) [crates/tui/src/tui/markdown_render.rs:65-85]().
2.  **Render:** `render_parsed` takes the AST and a terminal width to produce `Vec<Line<'static>>`, performing word-wrap and styling [crates/tui/src/tui/markdown_render.rs:188-194]().

**Sources:**
- [crates/tui/src/tui/markdown_render.rs]()

---

## 5. Whale Design System & Theme

The `Whale` design system defines a high-contrast palette managed via the `palette` module [crates/tui/src/tui/history.rs:12-12]().

```mermaid
graph LR
    subgraph "WhalePalette"
        BG["palette::SURFACE_BG"]
        TEXT["palette::TEXT_BODY"]
        SUCCESS["palette::STATUS_SUCCESS"]
        ERR["palette::STATUS_ERROR"]
    end

    subgraph "HistoryRendering"
        HC["HistoryCell"]
        MS["MessageStyle"]
        TS["ToolStatus"]
    end

    SUCCESS --> TS
    ERR --> TS
    TEXT --> MS
    MS --> HC
```

### Theme Palette
Themes (e.g., DeepSeek, Yamen) define colors for various UI elements. The `active_theme()` function retrieves the current TUI theme [crates/tui/src/tui/history.rs:10-10](). Styles like `assistant_label_style_for` or `user_body_style` are derived from these theme tokens [crates/tui/src/tui/history.rs:43-47]().

**Sources:**
- [crates/tui/src/tui/history.rs]()
- [crates/tui/src/palette/mod.rs]()

---

## 6. Pagers & View Modals

### Pager View
The `PagerView` is a full-screen modal for inspecting long outputs [crates/tui/src/tui/pager.rs:1-15](). It supports Vim-style keybindings, search (`/`), and copying the body to the clipboard (`y`) [crates/tui/src/tui/pager.rs:3-14]().

### Diff Rendering
The `diff_render` module provides specialized rendering for file changes [crates/tui/src/tui/history.rs:16-16](). The TUI detects if tool output looks like a diff using `output_looks_like_diff` to trigger appropriate highlighting [crates/tui/src/tui/history.rs:64-64]().

### Workspace Snapshots
The `SnapshotRepo` shells out to `git` to manage workspace rollback checkpoints [crates/tui/src/snapshot/repo.rs:1-13](). It uses a side-git repo in `~/.deepseek/snapshots/` to avoid mutating the user's primary `.git` directory [crates/tui/src/snapshot/repo.rs:6-13]().

**Sources:**
- [crates/tui/src/tui/pager.rs]()
- [crates/tui/src/tui/history.rs]()
- [crates/tui/src/snapshot/repo.rs]()

---

# Page: Input Handling & Keybindings

# Input Handling & Keybindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/external_editor.rs](crates/tui/src/tui/external_editor.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/file_picker_relevance.rs](crates/tui/src/tui/file_picker_relevance.rs)
- [crates/tui/src/tui/history.rs](crates/tui/src/tui/history.rs)
- [crates/tui/src/tui/history/tests.rs](crates/tui/src/tui/history/tests.rs)
- [crates/tui/src/tui/keybindings.rs](crates/tui/src/tui/keybindings.rs)
- [crates/tui/src/tui/mouse_ui.rs](crates/tui/src/tui/mouse_ui.rs)
- [crates/tui/src/tui/paste.rs](crates/tui/src/tui/paste.rs)
- [crates/tui/src/tui/paste_burst.rs](crates/tui/src/tui/paste_burst.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/subagent_routing.rs](crates/tui/src/tui/subagent_routing.rs)
- [crates/tui/src/tui/theme_picker.rs](crates/tui/src/tui/theme_picker.rs)
- [crates/tui/src/tui/tool_routing.rs](crates/tui/src/tui/tool_routing.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/tui/widgets/agent_card.rs](crates/tui/src/tui/widgets/agent_card.rs)
- [crates/tui/src/tui/widgets/key_hint.rs](crates/tui/src/tui/widgets/key_hint.rs)
- [crates/tui/src/tui/widgets/tool_card.rs](crates/tui/src/tui/widgets/tool_card.rs)
- [crates/tui/src/tui/widgets/workflow_panel.rs](crates/tui/src/tui/widgets/workflow_panel.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [docs/KEYBINDINGS.md](docs/KEYBINDINGS.md)

</details>



CodeWhale provides a sophisticated input handling system designed for high-productivity terminal use. It features a modal interaction model, robust handling of terminal-specific quirks (bracketed paste, Kitty protocol), and rich autocomplete mechanisms for files and commands.

## Core Architecture

The TUI input loop is built on `crossterm`. Input flows from the terminal into the `App` event loop, where it is dispatched to various handlers based on the current modal state (Composer, Command Palette, File Picker, etc.). The `ViewStack` manages the modal hierarchy, ensuring the topmost view (e.g., a picker or help overlay) intercepts key events before they reach the base `ComposerWidget` [crates/tui/src/tui/views/mod.rs:1-20]().

### Input Processing Flow
The following diagram illustrates how a raw `KeyEvent` is routed through the system:

**Figure 1: Input Event Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Crossterm Event Stream"
        "EV"["KeyEvent"]
    end

    subgraph "codewhale-tui (crates/tui/src/tui/)"
        "PB"["handle_paste_burst_key (paste.rs)"]
        "VS"["ViewStack::handle_event (views/mod.rs)"]
        "CH"["Composer::handle_key (widgets/composer.rs)"]
        "MU"["mouse_ui.rs handlers"]
    end

    "EV" -- "Key" --> "PB"
    "EV" -- "Mouse" --> "MU"
    
    "PB" -- "Burst Detected" --> "Buffer"["PasteBurst Buffer"]
    "PB" -- "Normal Key" --> "VS"
    
    "VS" -- "Modal Open" --> "Modal"["ModalView (Help/Palette/Picker)"]
    "VS" -- "No Modal" --> "CH"
    
    "CH" -- "Enter" --> "Submit"["submit_input"]
    "CH" -- "Tab" --> "AC"["Autocomplete (Slash/Mention)"]
end
```
Sources: [crates/tui/src/tui/paste.rs:19-81](), [crates/tui/src/tui/keybindings.rs:1-17](), [crates/tui/src/tui/mouse_ui.rs:30-52]()

---

## Terminal Protocol Support

### Kitty Keyboard Protocol & Disambiguation
CodeWhale utilizes the Kitty keyboard protocol to disambiguate complex key combinations that standard ANSI sequences cannot represent.
- **Shift+Enter Disambiguation**: Allows inserting a newline in the composer without submitting the message. This is explicitly handled in the keybinding catalog [crates/tui/src/tui/keybindings.rs:155-158]() and recognized by the composer [docs/KEYBINDINGS.md:38-39]().
- **Keyboard Enhancement**: The system pushes enhancement flags on startup. When spawning an external editor, it calls `pop_keyboard_enhancement_flags` to ensure the child process (like `vim` or `nano`) doesn't inherit a half-configured input mode [crates/tui/src/tui/external_editor.rs:135-136](), [crates/tui/src/tui/external_editor.rs:170-170]().

### Bracketed Paste & Paste Burst
To handle large text injections in terminals without `Bracketed Paste` support, CodeWhale implements a "Paste Burst" heuristic.

- **`PasteBurst` State Machine**: If characters arrive faster than the defined threshold, they are buffered. Once a `Event::Paste` is seen in a session, `bracketed_paste_seen` is set to `true`, and the heuristic is disabled to eliminate false positives during fast typing [crates/tui/src/tui/paste.rs:20-31]().
- **Retroactive Capture**: If a burst is detected after initial characters are typed, `apply_paste_burst_retro_capture` retroactively grabs those characters from the composer buffer into the burst buffer [crates/tui/src/tui/paste.rs:109-131]().
- **Enter Suppression**: While a burst is active, `Enter` keys are treated as literal newlines rather than message submissions [crates/tui/src/tui/paste.rs:38-41]().
- **IME Handling**: Non-ASCII characters (CJK input) bypass the burst buffer to avoid latency issues with IME commits, though they still extend the burst window to prevent accidental submission [crates/tui/src/tui/paste.rs:50-72]().

Sources: [crates/tui/src/tui/paste.rs:1-131](), [crates/tui/src/tui/paste_burst.rs:1-20]()

---

## Autocomplete & Mentions

The system provides inline autocomplete triggered by specific characters: `/` for commands and `@` for files.

### Slash Commands (`/`) & Command Palette
The slash menu provides access to built-in commands and skills.
- **Command Discovery**: `commands::command_infos()` provides the base registry [crates/tui/src/tui/command_palette.rs:75-75]().
- **User Registry**: Custom commands defined in the workspace are merged via `with_registry_for_workspace` [crates/tui/src/tui/command_palette.rs:74-74]().
- **Palette Sections**: The `CommandPaletteView` categorizes entries into `Action`, `Command`, `Skill`, `Tool`, and `Mcp` [crates/tui/src/tui/command_palette.rs:31-37]().

### File Mentions (`@`)
CodeWhale uses a repo-aware `Workspace` resolver to handle `@`-mentions [crates/tui/src/working_set.rs:31-40]().
- **Frecency Ranking**: File completions are re-ranked by frecency (frequency + recency) via `rerank_by_frecency`. Files mentioned often and recently float to the top [crates/tui/src/tui/file_mention.rs:151-153]().
- **Expansion**: When the user hits Enter, `user_request_with_file_mentions` appends a "Local context from @mentions" block with file contents, capped by `MAX_FILE_MENTIONS_PER_MESSAGE` [crates/tui/src/tui/file_mention.rs:10-14](), [crates/tui/src/tui/file_mention.rs:36-36]().
- **Persistence**: Context references from mentions are stored in `SavedSession` under `context_references` to ensure they survive session restarts [crates/tui/src/session_manager.rs:95-99]().
- **Fuzzy Fallback**: The `Workspace::resolve` function implements a two-pass resolution (workspace root, then CWD) followed by a `fuzzy_resolve` fallback using a lazy basename index [crates/working_set.rs:110-146]().

Sources: [crates/tui/src/tui/command_palette.rs:31-152](), [crates/tui/src/tui/file_mention.rs:1-153](), [crates/tui/src/working_set.rs:31-146]()

---

## Navigation & Modals

### Session Picker (`Ctrl+R`)
The `SessionPickerView` allows users to browse and resume past conversations.
- **Workspace Scoping**: Sessions are filtered by the current workspace unless the user toggles "all workspaces" using the `a` key [crates/tui/src/tui/session_picker.rs:135-145]().
- **Sorting**: Supports `Recent`, `Name`, and `Size` (message count) sort modes [crates/tui/src/tui/session_picker.rs:45-49]().
- **Metadata**: Uses `SessionMetadata` which tracks unique IDs, titles, token usage, and cumulative turn duration [crates/tui/src/session_manager.rs:102-141]().

**Figure 2: Session Management Entity Map**
```mermaid
classDiagram
    class SessionPickerView {
        +Vec~SessionMetadata~ sessions
        +SortMode sort_mode
        +apply_sort_and_filter()
        +toggle_all_workspaces()
    }
    class SessionManager {
        +list_sessions()
        +load_session(id)
    }
    class SessionMetadata {
        +String id
        +String title
        +PathBuf workspace
        +SessionCostSnapshot cost
    }
    class SavedSession {
        +Vec~Message~ messages
        +Vec~SessionContextReference~ context_references
    }

    SessionPickerView --> SessionManager : "Uses"
    SessionManager ..> SessionMetadata : "Reads"
    SessionManager ..> SavedSession : "Hydrates"
```
Sources: [crates/tui/src/tui/session_picker.rs:45-145](), [crates/tui/src/session_manager.rs:102-203]()

---

## Clipboard & External Integration

### Clipboard Operations
CodeWhale handles clipboard operations through platform-specific mechanisms, including support for OSC 52 in remote environments.
- **Paste Logic**: `Ctrl+V` or `Cmd-V` triggers a paste from the clipboard [docs/KEYBINDINGS.md:46-46]().
- **Copying Cells**: Users can copy individual message or tool output cells to the clipboard via the context menu or specific shortcuts [crates/tui/src/tui/mouse_ui.rs:23-26]().

### External Editor Integration (`Ctrl+O`)
Users can edit the composer draft in `$VISUAL` or `$EDITOR`.
1. **Suspension**: `spawn_editor_for_input` suspends TUI modes, including mouse capture and bracketed paste. It calls `pop_keyboard_enhancement_flags` to prevent the child process from inheriting half-configured modes [crates/tui/src/tui/external_editor.rs:122-143](), [crates/tui/src/tui/external_editor.rs:170-170]().
2. **Execution**: `run_editor_raw` creates a temp file with a `.md` suffix (prefixed with `deepseek-edit-`), writes the current buffer, and spawns the editor process [crates/tui/src/tui/external_editor.rs:79-106]().
3. **Recovery**: `recover_terminal_modes` is called after the editor exits to restore the TUI state, followed by a full terminal clear [crates/tui/src/tui/external_editor.rs:153-160]().

Sources: [crates/tui/src/tui/external_editor.rs:79-180](), [docs/KEYBINDINGS.md:46-53]()

---

## Keybinding Reference

The `KEYBINDINGS` catalog in `keybindings.rs` is the single source of truth for the help overlay [crates/tui/src/tui/keybindings.rs:3-7]().

| Chord | Action | Section |
| :--- | :--- | :--- |
| `Enter` | Send draft | Submission |
| `Ctrl+J` / `Alt+Enter` | Insert newline | Editing |
| `Ctrl+K` | Open command palette | Navigation |
| `Ctrl+R` | Open resume-session picker | Sessions |
| `Ctrl+O` | Open external editor | Editing |
| `Ctrl+C` | Cancel or exit | Submission |
| `Ctrl+S` | Stash draft | Editing |
| `↑ / ↓` | Scroll transcript | Navigation |
| `Alt+1` - `Alt+8` | Dispatch Hotbar slots | Global |
| `Tab` | Cycle TUI mode (Plan/Act/Operate) | Global |

Sources: [crates/tui/src/tui/keybindings.rs:81-192](), [docs/KEYBINDINGS.md:9-27](), [docs/KEYBINDINGS.md:33-52](), [crates/tui/src/tui/views/help.rs:210-216]()

---

# Page: Slash Commands & Settings

# Slash Commands & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/locales/en.json](crates/tui/locales/en.json)
- [crates/tui/locales/es-419.json](crates/tui/locales/es-419.json)
- [crates/tui/locales/ja.json](crates/tui/locales/ja.json)
- [crates/tui/locales/ko.json](crates/tui/locales/ko.json)
- [crates/tui/locales/pt-BR.json](crates/tui/locales/pt-BR.json)
- [crates/tui/locales/vi.json](crates/tui/locales/vi.json)
- [crates/tui/locales/zh-Hans.json](crates/tui/locales/zh-Hans.json)
- [crates/tui/locales/zh-Hant.json](crates/tui/locales/zh-Hant.json)
- [crates/tui/src/commands/groups/config/mod.rs](crates/tui/src/commands/groups/config/mod.rs)
- [crates/tui/src/commands/groups/core/core.rs](crates/tui/src/commands/groups/core/core.rs)
- [crates/tui/src/commands/groups/core/mod.rs](crates/tui/src/commands/groups/core/mod.rs)
- [crates/tui/src/commands/groups/debug/mod.rs](crates/tui/src/commands/groups/debug/mod.rs)
- [crates/tui/src/commands/groups/memory/memory.rs](crates/tui/src/commands/groups/memory/memory.rs)
- [crates/tui/src/commands/groups/memory/mod.rs](crates/tui/src/commands/groups/memory/mod.rs)
- [crates/tui/src/commands/groups/memory/note.rs](crates/tui/src/commands/groups/memory/note.rs)
- [crates/tui/src/commands/groups/mod.rs](crates/tui/src/commands/groups/mod.rs)
- [crates/tui/src/commands/groups/project/goal.rs](crates/tui/src/commands/groups/project/goal.rs)
- [crates/tui/src/commands/groups/project/init.rs](crates/tui/src/commands/groups/project/init.rs)
- [crates/tui/src/commands/groups/project/mod.rs](crates/tui/src/commands/groups/project/mod.rs)
- [crates/tui/src/commands/groups/project/share.rs](crates/tui/src/commands/groups/project/share.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/skills/mod.rs](crates/tui/src/commands/groups/skills/mod.rs)
- [crates/tui/src/commands/groups/skills/restore.rs](crates/tui/src/commands/groups/skills/restore.rs)
- [crates/tui/src/commands/groups/skills/review.rs](crates/tui/src/commands/groups/skills/review.rs)
- [crates/tui/src/commands/groups/skills/skills.rs](crates/tui/src/commands/groups/skills/skills.rs)
- [crates/tui/src/commands/groups/utility/attachment.rs](crates/tui/src/commands/groups/utility/attachment.rs)
- [crates/tui/src/commands/groups/utility/jobs.rs](crates/tui/src/commands/groups/utility/jobs.rs)
- [crates/tui/src/commands/groups/utility/mcp.rs](crates/tui/src/commands/groups/utility/mcp.rs)
- [crates/tui/src/commands/groups/utility/mod.rs](crates/tui/src/commands/groups/utility/mod.rs)
- [crates/tui/src/commands/groups/utility/network.rs](crates/tui/src/commands/groups/utility/network.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/commands/traits.rs](crates/tui/src/commands/traits.rs)
- [crates/tui/src/commands/user_commands.rs](crates/tui/src/commands/user_commands.rs)
- [crates/tui/src/localization.rs](crates/tui/src/localization.rs)
- [crates/tui/src/tools/goal.rs](crates/tui/src/tools/goal.rs)
- [crates/tui/src/tui/setup/mod.rs](crates/tui/src/tui/setup/mod.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/tests/eval_smoke_acceptance.rs](crates/tui/tests/eval_smoke_acceptance.rs)
- [crates/tui/tests/features/eval_smoke.feature](crates/tui/tests/features/eval_smoke.feature)
- [docs/architecture/command-dispatch.md](docs/architecture/command-dispatch.md)
- [docs/architecture/pr-issue-evidence-prep.md](docs/architecture/pr-issue-evidence-prep.md)

</details>



This page details the CodeWhale slash command system and the persistence layer for user settings. It covers the modular command registry, the priority-based dispatch pipeline, and how the TUI manages localized strings and persistent configuration.

## Command Dispatch Pipeline

CodeWhale employs a multi-layered dispatch strategy for slash commands. When a user submits an input starting with `/` (or `$`), the `App` [crates/tui/src/tui/app.rs]() routes the request through the following priority sequence in `execute()` [crates/tui/src/commands/mod.rs:109]():

1.  **Skill Alias ($)**: Input starting with `$` is treated as a direct skill invocation. It is resolved early so skills can be loaded with the `$` prefix [crates/tui/src/commands/mod.rs:112-133]().
2.  **User-Defined Commands**: Markdown files located in `.codewhale/commands/` or `~/.codewhale/commands/`. These support YAML-like frontmatter for metadata like `allowed-tools`, `description`, and `argument-hint` [crates/tui/src/commands/user_commands.rs:1-11]().
3.  **User Registry Dispatch**: Before checking built-ins, the system checks user-defined commands via `user_registry::try_dispatch` [crates/tui/src/commands/mod.rs:148-150]().
4.  **Permanent Compatibility Aliases**: Specific legacy commands like `/jihua` (Chinese alias for plan mode), `/zidong` (auto mode), and `/slop` or `/canzha` (aliases for `/debt`) bypass the standard registry for backward compatibility [crates/tui/src/commands/mod.rs:154-171]().
5.  **Native Commands**: Built-in Rust functions registered in the `REGISTRY` via `CommandGroup` implementations [crates/tui/src/commands/mod.rs:86-98]().
6.  **Skills (Lower Precedence)**: If no native command matches, the system tries to find a skill with a matching name via `run_skill_by_name` [crates/tui/src/commands/mod.rs:191-195]().
7.  **Suggestions**: If no match is found, the system provides fuzzy-matched suggestions using `suggest_command_names` [crates/tui/src/commands/mod.rs:196-208]().

### Command Dispatch Flow

The following diagram illustrates the path from user input to execution, bridging the natural language input to code entities.

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "ComposerWidget (tui/widgets/mod.rs)"
    participant A as "App (tui/app.rs)"
    participant E as "commands::execute (commands/mod.rs)"
    participant UR as "user_registry::try_dispatch (commands/user_registry.rs)"
    participant R as "traits::CommandRegistry (commands/traits.rs)"
    participant S as "groups::skills::run_skill_by_name (commands/groups/skills/mod.rs)"

    U->>C: "Types /model auto + Enter"
    C->>A: "handle_composer_submit()"
    A->>E: "execute(cmd, app)"
    E->>UR: "try_dispatch(app, trimmed)"
    alt "Is User Command (.md)"
        UR-->>E: "CommandResult { action: AppAction }"
    else "Is Native Command"
        E->>R: "get(command_name)"
        R-->>E: "Box<dyn Command>"
        E->>E: "command.execute(app, arg)"
    else "Is Skill"
        E->>S: "run_skill_by_name(app, name, arg)"
        S-->>E: "CommandResult"
    end
    E-->>A: "CommandResult"
```
Sources: [crates/tui/src/commands/mod.rs:109-208](), [docs/architecture/command-dispatch.md:16-29]().

## The COMMANDS Registry

Native commands are organized into groups (Core, Config, Debug, Memory, etc.) and registered via `OnceLock` in a central `traits::CommandRegistry` [crates/tui/src/commands/mod.rs:86-98](). Each group is registered via `registry.register_group(group)` during the build phase [crates/tui/src/commands/mod.rs:88-94]().

### Key Built-in Commands

| Command | Implementation Site | Purpose |
| :--- | :--- | :--- |
| `/model` | `groups::core::model` | Switches the active LLM model or triggers a catalog refresh [crates/tui/src/commands/groups/core/core.rs:135-180](). |
| `/provider` | `groups::core::provider` | Switches the active LLM provider [crates/tui/src/commands/groups/core/mod.rs:79-81](). |
| `/config` | `groups::config::dispatch` | Opens the interactive configuration editor [crates/tui/src/commands/groups/config/mod.rs:1-10](). |
| `/compact` | `groups::session::compact` | Triggers context compaction to free space [crates/tui/src/localization.rs:111](). |
| `/goal` | `groups::project::goal` | Sets a session goal with optional token budget [crates/tui/src/commands/groups/project/goal.rs:1-10](). |
| `/rlm` | `groups::core::rlm` | Opens a persistent RLM (Recursive Language Model) session [crates/tui/src/commands/groups/core/mod.rs:143-146](). |
| `/agent` | `groups::core::agent` | Opens a persistent sub-agent session [crates/tui/src/commands/groups/core/core.rs:119-121](). |
| `/relay` | `groups::session::relay` | Creates a session relay summary for a new thread [crates/tui/src/localization.rs:247](). |
| `/memory` | `groups::memory::memory` | Inspects or manages the persistent user-memory file [crates/tui/src/commands/groups/memory/memory.rs:1-10](). |
| `/trust` | `groups::config::trust` | Manages workspace trust and security boundaries [crates/tui/src/localization.rs:303](). |
| `/slop` | `groups::config::debt` | Tracks and queries low-quality model outputs (alias: `/debt`) [crates/tui/src/commands/mod.rs:165-169](). |
| `/queue` | `groups::core::queue` | Views or edits queued messages [crates/tui/src/commands/groups/core/mod.rs:83-85](). |
| `/note` | `groups::memory::note` | Manages workspace-local notes [crates/tui/src/commands/groups/memory/note.rs:1-10](). |
| `/anchor` | `groups::core::anchor` | Pins a fact that survives context compaction [crates/tui/src/commands/groups/core/core.rs:50-53](). |
| `/stash` | `groups::core::stash` | Temporarily parks composer drafts [crates/tui/src/commands/groups/core/mod.rs:87-89](). |
| `/feedback` | `groups::core::feedback` | Generates a GitHub feedback URL [crates/tui/src/commands/groups/core/core.rs:127-129](). |

Sources: [crates/tui/src/commands/groups/core/core.rs:1-180](), [crates/tui/src/localization.rs:101-250](), [crates/tui/src/commands/mod.rs:154-171]().

## Settings & Persistence

CodeWhale manages user-level persistence through the `Settings` struct and TUI-specific preferences.

### Settings Resolution
The system resolves configuration by layering global settings, project settings, and environment overrides. The `Settings` struct handles disk I/O and provides a programmatic API for updating session-scoped or saved values [crates/tui/src/tui/views/mod.rs:18]().

```mermaid
graph TD
    subgraph "Storage (Filesystem)"
        SETTINGS_TOML["~/.codewhale/settings.toml"]
        WS_CONFIG["workspace/.codewhale/config.toml"]
        USER_CMDS["~/.codewhale/commands/*.md"]
    end

    subgraph "Logic (Code Entities)"
        S_STRUCT["Settings (codewhale_config::Settings)"]
        APP_STATE["App (crates/tui/src/tui/app.rs)"]
        UR_REG["user_registry::try_dispatch (crates/tui/src/commands/user_registry.rs)"]
    end

    SETTINGS_TOML -- "Settings::load()" --> S_STRUCT
    S_STRUCT -- "App::new()" --> APP_STATE
    WS_CONFIG -- "Config::load()" --> APP_STATE
    USER_CMDS -- "load_commands_from_dir()" --> UR_REG
```
Sources: [crates/tui/src/tui/views/mod.rs:18-21](), [docs/architecture/command-dispatch.md:58-67](), [crates/tui/src/commands/user_registry.rs:1-12]().

### Interactive Config Editor
The `/config` command (and its TUI implementation in `ConfigView`) provides an interactive interface to modify settings [crates/tui/src/tui/views/mod.rs:43]().
- **Scope**: Settings can be applied to the current `SESSION` or `SAVED` to disk [crates/tui/src/localization.rs:170-171]().
- **Sections**: Organized into sections like `Provider`, `Model`, `Permissions`, `Network`, `Display`, `Composer`, `Sidebar`, `History`, `MCP`, `Fleet`, and `Experimental` [crates/tui/src/localization.rs:159-169]().

## Localization Engine

The localization system is a lightweight registry for high-visibility TUI strings, located in `crates/tui/src/localization.rs`. It covers UI chrome only and does not change model prompts [crates/tui/src/localization.rs:1-4]().

### Core Components
- **`Locale` Enum**: Defines supported languages: `En`, `Ja`, `ZhHans`, `ZhHant`, `PtBr`, `Es419`, `Vi`, and `Ko` [crates/tui/src/localization.rs:8-18]().
- **`MessageId`**: An exhaustive list of localizable UI elements, including command descriptions (e.g., `CmdAnchorDescription`) and keybinding hints [crates/tui/src/localization.rs:86-300]().
- **`tr()` Function**: The translation helper that resolves a `MessageId` for the current `Locale` [crates/tui/src/localization.rs:21]().

### Language Selection
The `SetupWizardView` includes a dedicated language selection step (`SetupStep::Language`) in the onboarding flow to ensure users can interact with the TUI in their preferred language from the first run [crates/tui/src/tui/setup/mod.rs:98-103]().

Sources: [crates/tui/src/localization.rs:1-83](), [crates/tui/locales/en.json:1-125](), [crates/tui/locales/zh-Hans.json:1-160](), [crates/tui/src/tui/setup/mod.rs:98-103]().

## Command Palette & Autocomplete

The `CommandPalette` (`ModalKind::CommandPalette`) provides a centralized interface for discovering and executing commands [crates/tui/src/tui/views/mod.rs:37]().

- **Shadowing Logic**: User-defined commands from `.md` files shadow native commands by name. This is enforced in `user_registry::try_dispatch` which is called before the native registry check [crates/tui/src/commands/mod.rs:148-150]().
- **Fuzzy Matching**: If an exact command isn't found, the dispatcher uses `suggest_command_names` to find the closest matches based on Levenshtein distance, returning up to 3 suggestions [crates/tui/src/commands/mod.rs:196-208]().
- **Shell Phases**: The TUI status line and command availability react to the current `ShellPhase` (Idle, Typing, Working, Waiting, Approval, Done, Failed) [crates/tui/src/tui/underwater.rs:164-173]().

Sources: [crates/tui/src/commands/mod.rs:148-208](), [docs/architecture/command-dispatch.md:8-29](), [crates/tui/src/tui/underwater.rs:164-173]().

---

# Page: Session Management & Onboarding

# Session Management & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/locales/en.json](crates/tui/locales/en.json)
- [crates/tui/locales/es-419.json](crates/tui/locales/es-419.json)
- [crates/tui/locales/ja.json](crates/tui/locales/ja.json)
- [crates/tui/locales/ko.json](crates/tui/locales/ko.json)
- [crates/tui/locales/pt-BR.json](crates/tui/locales/pt-BR.json)
- [crates/tui/locales/vi.json](crates/tui/locales/vi.json)
- [crates/tui/locales/zh-Hans.json](crates/tui/locales/zh-Hans.json)
- [crates/tui/locales/zh-Hant.json](crates/tui/locales/zh-Hant.json)
- [crates/tui/src/commands/groups/config/config.rs](crates/tui/src/commands/groups/config/config.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/core/engine/streaming.rs](crates/tui/src/core/engine/streaming.rs)
- [crates/tui/src/localization.rs](crates/tui/src/localization.rs)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/settings.rs](crates/tui/src/settings.rs)
- [crates/tui/src/tui/app/tests.rs](crates/tui/src/tui/app/tests.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/file_picker_relevance.rs](crates/tui/src/tui/file_picker_relevance.rs)
- [crates/tui/src/tui/hotbar/actions.rs](crates/tui/src/tui/hotbar/actions.rs)
- [crates/tui/src/tui/keybindings.rs](crates/tui/src/tui/keybindings.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/notifications.rs](crates/tui/src/tui/notifications.rs)
- [crates/tui/src/tui/onboarding/mod.rs](crates/tui/src/tui/onboarding/mod.rs)
- [crates/tui/src/tui/onboarding/welcome.rs](crates/tui/src/tui/onboarding/welcome.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/setup/mod.rs](crates/tui/src/tui/setup/mod.rs)
- [crates/tui/src/tui/setup/model_draft.rs](crates/tui/src/tui/setup/model_draft.rs)
- [crates/tui/src/tui/theme_picker.rs](crates/tui/src/tui/theme_picker.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/tui/views/mod.rs](crates/tui/src/tui/views/mod.rs)
- [crates/tui/src/tui/widgets/footer.rs](crates/tui/src/tui/widgets/footer.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [docs/KEYBINDINGS.md](docs/KEYBINDINGS.md)
- [docs/evidence/v0867-constitution-setup-current-build-evidence.md](docs/evidence/v0867-constitution-setup-current-build-evidence.md)
- [docs/evidence/v0867-constitution-setup-qa-matrix.md](docs/evidence/v0867-constitution-setup-qa-matrix.md)
- [docs/evidence/v0867-guided-constitution-examples.md](docs/evidence/v0867-guided-constitution-examples.md)
- [scripts/v0867-setup-qa.sh](scripts/v0867-setup-qa.sh)

</details>



This page details the implementation of CodeWhale's session lifecycle—including persistence, resumption, and forking—as well as the onboarding flow for new users and the various modal pickers used to configure the environment.

## Session Management

CodeWhale implements a robust session persistence layer that allows users to save, resume, and fork conversations. Sessions are primarily managed by the `SessionManager` and represented on disk as JSON files containing full message history and metadata.

### Data Structures

The core of session persistence revolves around several primary structs defined in `codewhale-tui`:

| Struct | Purpose | Source |
|:---|:---|:---|
| `SavedSession` | The top-level container for a persisted conversation, including messages and system prompts. | [crates/tui/src/session_manager.rs:215-227]() |
| `SessionMetadata` | Contains administrative data: ID, title, token usage, cost, and lineage (parent ID for forks). | [crates/tui/src/session_manager.rs:103-141]() |
| `SessionCostSnapshot` | Tracks accumulated USD/CNY costs for both the main session and sub-agents. | [crates/tui/src/session_manager.rs:149-169]() |
| `OfflineQueueState` | Persisted queue state for recovery after restart/crash, preventing stale messages from leaking. | [crates/tui/src/session_manager.rs:70-81]() |
| `SessionContextReference` | Durable metadata for user `@path` mentions attached to specific messages. | [crates/tui/src/session_manager.rs:96-99]() |

### Session Operations

Session operations are triggered via slash commands or TUI interactions:

*   **Saving**: The `/save` command serializes the current `App` state into a JSON file. By default, sessions are stored in a location managed by `SessionManager::default_location()` [crates/tui/src/tui/session_picker.rs:90-92]().
*   **Forking**: The `/fork` command creates a new session starting from the current conversation state. It records the `parent_session_id` and `forked_from_message_count` to maintain a lineage [crates/tui/src/session_manager.rs:130-135]().
*   **Resuming**: Users can switch sessions via the `/resume` command, which opens the `SessionPickerView` [crates/tui/src/tui/session_picker.rs:51-83]().
*   **Backtracking**: The TUI supports backtracking to a previous state in the conversation, effectively forking the session at a specific message index using `mark_forked_from` [crates/tui/src/session_manager.rs:191-194]().

### Session Logic & Data Flow

The following diagram illustrates how session data flows between the TUI `App` state and the disk-based `SessionManager`.

**Session Persistence and Lineage Diagram**
```mermaid
graph TD
    subgraph "CodeWhale_TUI_App_State"
        App["App_Struct"]
        AppMessages["app.api_messages"]
        AppID["app.current_session_id"]
        AppSystemPrompt["app.system_prompt"]
        AppWorkspace["app.workspace"]
        AppCost["SessionCostSnapshot"]
    end

    subgraph "SessionManager_Logic"
        SM["SessionManager::save_session()"]
        CreateSession["SavedSession_construction"]
        MarkForkedFrom["SessionMetadata::mark_forked_from()"]
    end

    subgraph "Storage_sessions_dir"
        JSON["session_uuid.json"]
        Meta["SessionMetadata"]
        SavedSessionStruct["SavedSession_Struct"]
    end

    AppMessages --> CreateSession
    AppSystemPrompt --> CreateSession
    AppWorkspace --> CreateSession
    AppCost --> Meta

    CreateSession --> SavedSessionStruct
    SavedSessionStruct --> SM
    SM --> JSON

    JSON -.->|deserializes_to| Meta
    Meta -.->|parent_session_id| JSON

    subgraph "Forking_Flow"
        ForkCommand["/fork_command"]
        ForkCommand --> ParentSessionCreation["SessionMetadata_Copy"]
        ParentSessionCreation --> MarkForkedFrom
        MarkForkedFrom --> ForkedSave["manager.save_session()"]
    end

    ForkCommand --> AppMessages
    ForkCommand --> AppID
```
Sources: [crates/tui/src/session_manager.rs:103-141](), [crates/tui/src/session_manager.rs:215-227](), [crates/tui/src/session_manager.rs:191-194](), [crates/tui/src/session_manager.rs:130-135]()

## Onboarding Flow

When CodeWhale is launched for the first time (detected by the absence of a `.onboarded` marker file), it enters a multi-step onboarding flow [crates/tui/src/tui/setup/mod.rs:1-6](). In modern versions, this is handled by the `SetupWizardView` [crates/tui/src/tui/setup/mod.rs:161-185]().

### Steps and States

The onboarding process is governed by a sequence of steps defined in `STEP_SPECS` [crates/tui/src/tui/setup/mod.rs:97-158]():

1.  **Language**: `SetupStep::Language`. Allows the user to choose their preferred locale [crates/tui/src/tui/setup/mod.rs:99-103](). CodeWhale supports multiple locales including English, Japanese, and Chinese [crates/tui/src/localization.rs:9-18]().
2.  **Provider & Model**: `SetupStep::ProviderModel`. Entry of API keys and selection of the primary LLM provider [crates/tui/src/tui/setup/mod.rs:104-109]().
3.  **Trust & Sandbox**: `SetupStep::TrustSandbox`. Prompts the user to trust the current directory and configures execution sandboxing [crates/tui/src/tui/setup/mod.rs:110-115]().
4.  **Constitution**: `SetupStep::Constitution`. A critical step where the user accepts or drafts the "Constitution" (behavioral rules) for the agent [crates/tui/src/tui/setup/mod.rs:116-121]().
5.  **Verification**: `SetupStep::Verification`. Final check of the configuration before entering the main loop [crates/tui/src/tui/setup/mod.rs:153-157]().

### Onboarding State Machine

**Onboarding Navigation Flow**
```mermaid
graph LR
    Start["Launch_CodeWhale"] --> CheckOnboarded["is_onboarded()"]
    CheckOnboarded -- "No" --> SetupWizard["SetupWizardView"]
    
    subgraph "Setup_Steps_Sequence"
        Language["SetupStep::Language"] --> Provider["SetupStep::ProviderModel"]
        Provider --> Trust["SetupStep::TrustSandbox"]
        Trust --> Constitution["SetupStep::Constitution"]
        Constitution --> Verify["SetupStep::Verification"]
    end
    
    SetupWizard --> Language
    Verify --> MarkOnboarded["mark_onboarded()"]
    MarkOnboarded --> MainTUI["Main_TUI_Loop"]
    CheckOnboarded -- "Yes" --> MainTUI

    subgraph "API_Key_Verification"
        ApiKeyInput["User_enters_API_Key"] --> Validate["has_api_key_for()"]
        Validate -- "Success" --> ProviderNext["Next_Step"]
    end
```
Sources: [crates/tui/src/tui/setup/mod.rs:97-158](), [crates/tui/src/tui/setup/mod.rs:20-21](), [crates/tui/src/localization.rs:49-60]()

## TUI Pickers and Modals

CodeWhale uses several modal pickers to manage configuration without requiring manual TOML editing.

### Provider & Model Picker
The `/model` picker (`ModelPickerView`) allows choosing specific models and reasoning effort tiers (e.g., `Auto`, `High`, `Max`) [crates/tui/src/tui/model_picker.rs:1-9]().
*   **Effort Tiers**: Different tiers like `ReasoningEffort::High` or `ReasoningEffort::Max` are available depending on the provider [crates/tui/src/tui/model_picker.rs:48-60]().
*   **Discovery**: The picker supports multiple views including `Configured`, `Catalog`, `Recent`, and `Coding` to help users find models [crates/tui/src/tui/model_picker.rs:70-77]().

### Session Picker
The `SessionPickerView` provides a searchable interface for resuming conversations [crates/tui/src/tui/session_picker.rs:51-83]().
*   **Scoping**: By default, it filters sessions by the current workspace (`workspace_scope`), but can be toggled to show all workspaces with the `a` key [crates/tui/src/tui/session_picker.rs:122-130]().
*   **Preview**: Selecting a session generates a preview of the message history [crates/tui/src/tui/session_picker.rs:178-180]().

### Theme Picker
The `ThemePicker` modal allows users to switch visual styles.
*   **Themes**: Supported themes include `dark`, `light`, `grayscale`, and community themes like `catppuccin-mocha` [crates/settings.rs:36-37]().
*   **Persistence**: Theme selections are stored in `tui.toml` [crates/settings.rs:18-21]().

## Notifications System

CodeWhale supports desktop notifications to alert users when long-running turns complete. The system automatically detects the terminal environment to choose the best protocol.

| Method | Purpose | Logic Location |
|:---|:---|:---|
| `Osc9` | Terminal-native notification escape sequence | `crates/tui/src/tui/notifications.rs` |
| `WAVE_GLYPHS` | Visual "working" animation in the footer | [crates/tui/src/tui/widgets/footer.rs:108-117]() |
| `footer_working_strip` | Animated status line for in-flight requests | [crates/tui/src/tui/widgets/footer.rs:152-158]() |

**Status and Footer Data Flow**
```mermaid
graph TD
    Engine["Engine_Event"] --> AppState["App_Struct"]
    AppState --> FooterProps["FooterProps_Struct"]
    
    subgraph "Footer_Components"
        Mode["mode_label"]
        State["state_label"]
        Working["working_strip_frame"]
        Cost["cost_chip"]
    end
    
    FooterProps --> Mode
    FooterProps --> State
    FooterProps --> Working
    FooterProps --> Cost
    
    Working --> Render["FooterWidget::render()"]
```
Sources: [crates/tui/src/tui/widgets/footer.rs:46-106](), [crates/tui/src/tui/widgets/footer.rs:130-145]()

---

# Page: Runtime API & Integrations

# Runtime API & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)

</details>



CodeWhale provides a robust suite of external-facing interfaces designed for local automation, editor integration, and remote messaging. These interfaces allow the core engine to be controlled by supervisors other than the primary Terminal User Interface (TUI).

### High-Level Architecture

The following diagram illustrates how external supervisors and bridges interact with the CodeWhale engine via the runtime server.

**Diagram: Runtime API Connectivity**
```mermaid
graph TD
    subgraph "External_Supervisors"
        ["Zed_Editor"] -- "JSON-RPC (stdio)" --> ["codewhale_serve_--acp"]
        ["VS_Code_Extension"] -- "HTTP/SSE" --> ["codewhale_serve_--http"]
        ["Messaging_Bridges"] -- "HTTP/SSE" --> ["bridge-core"]
    end

    subgraph "CodeWhale_Runtime"
        ["codewhale_serve_--acp"] --> ["Runtime"]
        ["codewhale_serve_--http"] --> ["RuntimeApiState"]
        ["bridge-core"] --> ["codewhale_serve_--http"]
    end

    subgraph "Data_Persistence"
        ["RuntimeApiState"] --> ["SharedRuntimeThreadManager"]
        ["RuntimeApiState"] --> ["SharedTaskManager"]
        ["RuntimeApiState"] --> ["SkillStateStore"]
    end
```
Sources: [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:118-143]()

---

### HTTP/SSE Runtime API & ACP Server
The `codewhale serve --http` command activates a local Axum-based web server that exposes the full capability of the engine. It manages `ThreadRecord` [crates/tui/src/runtime_api.rs:52](), `TaskRecord` [crates/tui/src/runtime_api.rs:62](), and `AutomationRecord` [crates/tui/src/runtime_api.rs:38]() entities through a RESTful interface, while providing real-time updates via Server-Sent Events (SSE). 

The `RuntimeApiState` struct encapsulates the shared managers for tasks, threads, automations, and skills [crates/tui/src/runtime_api.rs:89-115](). It also includes support for a mobile control page [crates/tui/src/runtime_api.rs:135-138](). The API implements a security model via `require_runtime_token` and `resolve_runtime_auth` [crates/tui/src/runtime_api.rs:77]().

The `codewhale serve --acp` command provides a JSON-RPC 2.0 over stdio interface for editor clients like Zed, implementing the Agent Client Protocol (ACP) for session management and prompting.

For details, see [HTTP/SSE Runtime API & ACP Server](#8.1).

Sources: [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:38-67](), [crates/tui/src/runtime_api.rs:77-77]()

---

### Messaging Bridges (Feishu, Telegram, Weixin & WeCom)
CodeWhale includes Node.js-based integrations that bridge the local HTTP runtime to enterprise and consumer messaging platforms. These bridges allow users to interact with their local agent from a mobile device or chat client.

These bridges implement a security model using allowlists and the `CODEWHALE_RUNTIME_TOKEN`. They connect to the runtime via the `RuntimeApiOptions` configuration [crates/tui/src/runtime_api.rs:118-143](). Supported commands include `/status`, `/threads`, `/new`, and `/resume`. Deployment on platforms like Tencent Lighthouse with systemd is supported for persistent remote access.

For details, see [Messaging Bridges (Feishu, Telegram, Weixin & WeCom)](#8.2).

Sources: [crates/tui/src/runtime_api.rs:118-143]()

---

### Hooks System
The `codewhale-hooks` crate provides a lifecycle event system, allowing external systems to react to events within the CodeWhale runtime. It supports events such as `tool_call_before` and `tool_call_after`.

Hooks can be configured in `config.toml` to trigger on specific conditions. Supported hook types include:
*   **Stdout**: Prints events as JSON lines to stdout.
*   **Jsonl**: Appends events to a persistent `.jsonl` file.
*   **Webhook**: POSTs events to a remote HTTP endpoint using `reqwest`.

For details, see [Hooks System](#8.3).

---

### Community Web Site
The project's public presence at `codewhale.net` is a Next.js 15 application deployed on Cloudflare Workers. It serves as the documentation hub and community feed.

The site features a Cloudflare Cron Trigger that calls `deepseek-v4-flash` to curate "Today's Dispatch" from GitHub, storing data in Workers KV. The design adheres to the "Yamen" tech aesthetic.

For details, see [Community Web Site](#8.4).

---

### VS Code Extension
The official CodeWhale VS Code extension (`extensions/vscode`) integrates CodeWhale directly into the development environment. It connects to a local `codewhale serve --http` runtime.

The extension provides an "Agent View" webview for displaying thread summaries and restore points, status bar integration, and various commands like `startRuntime` and `refreshAgentView`. Configuration settings such as `runtimeHost`, `runtimePort`, and `runtimeToken` allow the extension to securely communicate with the background process.

For details, see [VS Code Extension](#8.5).

---

### Integration Protocols & State Parity
CodeWhale ensures consistency across its different integration points by sharing core protocol definitions. The `RuntimeThreadManager` provides persistence for threads, turns, and items [crates/tui/src/runtime_api.rs:49-54]().

**Diagram: Entity Relationship to Code Symbols**
```mermaid
classDiagram
    class ThreadRecord {
        +String id
        +DateTime created_at
        +PathBuf workspace
        +String mode
    }
    class TaskRecord {
        +String id
        +TaskStatus status
    }
    class RuntimeApiState {
        +SharedTaskManager task_manager
        +SharedRuntimeThreadManager runtime_threads
        +SharedSubAgentManager sub_agent_manager
    }
    class RuntimeEventEnvelope {
        +u32 schema_version
        +Value payload
    }
    ThreadRecord "1" -- "*" TaskRecord : can_be_associated
    RuntimeApiState ..> ThreadRecord : manages
    RuntimeApiState ..> RuntimeEventEnvelope : streams
```
Sources: [crates/tui/src/runtime_api.rs:49-67](), [crates/tui/src/runtime_api.rs:89-115](), [crates/tui/src/runtime_api.rs:23-26]()

| Entity | Code Symbol | Purpose |
| :--- | :--- | :--- |
| **Thread** | `ThreadRecord` | Persistence of conversation context and status [crates/tui/src/runtime_api.rs:52](). |
| **Task** | `TaskRecord` | Tracking background task execution [crates/tui/src/runtime_api.rs:62](). |
| **API State** | `RuntimeApiState` | In-memory server state for Axum routes [crates/tui/src/runtime_api.rs:89](). |
| **Event Envelope** | `RuntimeEventEnvelope` | Standardized wrapper for SSE/Socket events [crates/tui/src/runtime_api.rs:25](). |
| **MCP Pool** | `McpPool` | Connection pooling for Model Context Protocol servers [crates/tui/src/runtime_api.rs:46](). |

Sources: [crates/tui/src/runtime_api.rs:23-67](), [crates/tui/src/runtime_api.rs:89-115]()

---

# Page: HTTP/SSE Runtime API & ACP Server

# HTTP/SSE Runtime API & ACP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/acp_server.rs](crates/tui/src/acp_server.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [docs/ACP_REGISTRY_SUBMISSION.md](docs/ACP_REGISTRY_SUBMISSION.md)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



CodeWhale provides several machine-to-machine interfaces for local automation and editor integration. The primary interfaces are the HTTP/SSE Runtime API (for web-based and mobile control), the ACP (Agent Client Protocol) server (for editor clients like Zed), and the machine-readable `doctor` output for health monitoring.

## Architecture Overview

CodeWhale operates as a local-only process, binding all APIs to `localhost` by default to ensure no provider-token custody or secret leakage occurs outside the user's machine [docs/RUNTIME_API.md:38-40](). The server is implemented using the `axum` framework for HTTP and SSE, and a custom JSON-RPC handler for stdio [crates/tui/src/runtime_api.rs:21-32]().

### Component Interaction Diagram

This diagram bridges the conceptual "Integration Space" with the specific code entities implementing these protocols.

"Code Entity Space"
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        CLI_Serve["codewhale serve"]
        CLI_AppServer["codewhale app-server"]
        CLI_Doctor["codewhale doctor --json"]
    end

    subgraph "crates/tui/src/runtime_api.rs"
        Router["axum::Router"]
        State["RuntimeApiState"]
        SSE["sse_handler"]
        Threads["thread_handler"]
    end

    subgraph "crates/app-server/src/lib.rs"
        AppServerRouter["app_router"]
        AppState["AppState"]
        Bridge["RuntimeBridge"]
    end

    subgraph "crates/tui/src/acp_server.rs"
        ACP["AcpServer"]
        ACPSession["AcpSession"]
    end

    CLI_AppServer -- "--http" --> Router
    CLI_Serve -- "--http (alias)" --> Router
    CLI_Serve -- "--acp" --> ACP
    CLI_AppServer -- "--stdio" --> AppServerRouter
    CLI_AppServer -- "legacy app-server" --> AppServerRouter
```
Sources: [docs/RUNTIME_API.md:25-36](), [crates/tui/src/runtime_api.rs:64-79](), [crates/app-server/src/lib.rs:188-210]().

---

## HTTP/SSE Runtime API (`--http`)

The Runtime API is a high-level interface for managing threads, turns, and streaming events. It is powered by `axum` and provides both standard JSON endpoints and Server-Sent Events (SSE) for real-time interaction [crates/tui/src/runtime_api.rs:13-20]().

### Authentication & Security
Access to `/v1/*` routes requires a bearer token unless `--insecure-no-auth` is specified [crates/tui/src/runtime_api.rs:121-123]().
- **Token Resolution**: The server checks CLI flags, then `CODEWHALE_RUNTIME_TOKEN`, then `DEEPSEEK_RUNTIME_TOKEN` as an alias [crates/tui/src/runtime_api.rs:127-130]().
- **CORS**: Configurable via `RuntimeApiOptions`. Defaults include `localhost:3000`, `localhost:1420`, and `tauri://localhost` [crates/app-server/src/lib.rs:70-78]().

### Core Endpoints

| Category | Endpoint | Method | Description |
| :--- | :--- | :--- | :--- |
| **Health** | `/health` | GET | Basic liveness check [crates/tui/src/runtime_api.rs:171-175]() |
| **Threads** | `/v1/threads` | GET/POST | List or create conversation threads [crates/tui/src/runtime_api.rs:49-54]() |
| **Turns** | `/v1/threads/{id}/turns` | POST | Start a new turn (returns SSE stream) [crates/tui/src/runtime_api.rs:51-51]() |
| **Control** | `/v1/threads/{id}/interrupt` | POST | Stop an active turn [crates/tui/src/runtime_api.rs:51-51]() |
| **Tasks** | `/v1/tasks` | GET/POST | Manage long-running background tasks [crates/tui/src/runtime_api.rs:61-63]() |

### SSE Streaming Flow
When a turn is started, the server responds with a `text/event-stream`. The events are wrapped in a `RuntimeEventEnvelope` which includes a schema version and sequence metadata [crates/protocol/src/runtime.rs:23-26]().

```mermaid
sequenceDiagram
    participant Client
    participant RuntimeAPI as RuntimeApiState
    participant Engine as EngineHandle

    Client->>RuntimeAPI: POST /v1/threads/{id}/turns
    RuntimeAPI->>Engine: send_op(Op::Turn)
    RuntimeAPI-->>Client: 200 OK (text/event-stream)
    loop Stream
        Engine->>RuntimeAPI: EngineEvent (MessageDelta, ToolCallStarted, etc)
        RuntimeAPI->>Client: data: {"schema_version": 1, "seq": N, "event": "item.delta", ...}
    end
    Engine->>RuntimeAPI: TurnComplete
    RuntimeAPI->>Client: data: [DONE]
```
Sources: [crates/tui/src/runtime_api.rs:1-12](), [crates/protocol/src/runtime.rs:23-26](), [crates/tui/src/runtime_api/tests.rs:2-5]().

---

## ACP Server (`--acp`)

The Agent Client Protocol (ACP) adapter allows editors like Zed to use CodeWhale as a backend agent over stdio [docs/RUNTIME_API.md:127-130](). It implements the JSON-RPC 2.0 baseline for session management and prompting.

### Implementation Details
- **Methods**: Implements `initialize`, `session/new`, `session/prompt`, and `session/cancel` [crates/tui/src/acp_server.rs:3-6]().
- **Prompt Execution**: Prompt requests are routed through the `DeepSeekClient`. Responses are emitted as `session/update` agent message chunks followed by a `session/update` response with `stopReason: "end_turn"` [crates/tui/src/acp_server.rs:8-14]().
- **Concurrency**: `session/prompt` runs concurrently with the input reader so `session/cancel` can interrupt an in-flight provider call [crates/tui/src/acp_server.rs:75-78]().
- **Auth Advertisement**: The `initialize` response advertises terminal auth methods, e.g., `auth set --provider <provider>` [docs/ACP_REGISTRY_SUBMISSION.md:49-49]().

### ACP Server Interaction Diagram
```mermaid
graph TD
    Client[("Editor Client (e.g., Zed)")] -- "JSON-RPC 2.0 over stdio" --> AcpServer["run_acp_server"]
    AcpServer -- "handle_request" --> ServerLogic["AcpServer Struct"]
    ServerLogic -- "begin_prompt" --> PreparedPrompt["PreparedPrompt"]
    PreparedPrompt -- "drive_prompt_stream" --> LlmClient["LlmClient::stream"]
    LlmClient -- "StreamEvent" --> Client
```
Sources: [crates/tui/src/acp_server.rs:33-52](), [crates/tui/src/acp_server.rs:78-94]().

---

## Stdio Control Transport (`--stdio`)

The `codewhale app-server --stdio` entrypoint provides a newline-delimited JSON-RPC 2.0 interface for local SDKs and benchmark probes without requiring a network listener [docs/RUNTIME_API.md:65-68]().

### Capabilities
- **Health Probing**: Supports `healthz` and `capabilities` methods to check service status without spending model tokens [docs/RUNTIME_API.md:69-74]().
- **Method Families**: Advertises method families including `thread/*`, `app/*`, and `prompt/*` [docs/RUNTIME_API.md:76-78]().
- **Dispatch**: Handled by `run_stdio` which loops over stdin lines and writes JSON-RPC responses to stdout [crates/app-server/src/lib.rs:212-230]().
Sources: [docs/RUNTIME_API.md:65-80](), [crates/app-server/src/lib.rs:212-230]().

---

## The RECEIPTS Protocol

The `RECEIPTS` protocol is a read-only audit specification for completed turns [docs/RUNTIME_API.md:41-44](). It defines a single-read run receipt containing route information, usage metrics, and costs.

### Data Model
The durable Thread/Turn/Item data model carries the metadata required for receipts [docs/RUNTIME_API.md:87-88]().
- **Effective Model**: Stored in `TurnRecord` and thread `model` [docs/RUNTIME_API.md:92-92]().
- **Token Usage**: Captured in `TurnRecord.usage` and aggregated via `/v1/usage` [docs/RUNTIME_API.md:97-97]().
Sources: [docs/RUNTIME_API.md:87-98](), [crates/tui/src/runtime_api.rs:49-54]().

---

## Hooks System

The `codewhale-hooks` crate provides the mechanism for fanning out events to external observers [crates/hooks/src/lib.rs:92-97]().

### Hook Sinks
CodeWhale supports multiple sink types for real-time event delivery:
- **StdoutHookSink**: Prints JSON-lines to standard output [crates/hooks/src/lib.rs:117-125]().
- **JsonlHookSink**: Appends events to a persistent `.jsonl` file with ISO 8601 timestamps [crates/hooks/src/lib.rs:132-159]().
- **UnixSocketHookSink**: Streams events over a local Unix domain socket [crates/hooks/src/lib.rs:18-18]().
- **WebhookHookSink**: POSTs events to a remote HTTP endpoint with retries [crates/hooks/src/lib.rs:183-186]().

### Event Types
Events are serialized with a `snake_case` discriminator:
- `response_start` / `response_delta` / `response_end`: Streaming text lifecycle [crates/hooks/src/lib.rs:21-38]().
- `tool_lifecycle`: Tracks tool phases (`start`, `end`, `error`) [crates/hooks/src/lib.rs:40-49]().
- `job_lifecycle`: Tracks background job phases (`queued`, `running`, `done`) [crates/hooks/src/lib.rs:51-60]().
- `approval_lifecycle`: Records user decisions for sensitive operations [crates/hooks/src/lib.rs:62-69]().
Sources: [crates/hooks/src/lib.rs:21-78](), [crates/hooks/src/lib.rs:117-125](), [crates/hooks/src/lib.rs:132-173]().

---

# Page: Messaging Bridges (Feishu, Telegram, Weixin & WeCom)

# Messaging Bridges (Feishu, Telegram, Weixin & WeCom)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [crates/secrets/Cargo.toml](crates/secrets/Cargo.toml)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [integrations/bridge-core/src/lib.mjs](integrations/bridge-core/src/lib.mjs)
- [integrations/bridge-core/test/lib.test.mjs](integrations/bridge-core/test/lib.test.mjs)
- [integrations/feishu-bridge/.env.example](integrations/feishu-bridge/.env.example)
- [integrations/feishu-bridge/README.md](integrations/feishu-bridge/README.md)
- [integrations/feishu-bridge/scripts/validate-config.mjs](integrations/feishu-bridge/scripts/validate-config.mjs)
- [integrations/feishu-bridge/src/index.mjs](integrations/feishu-bridge/src/index.mjs)
- [integrations/feishu-bridge/src/lib.mjs](integrations/feishu-bridge/src/lib.mjs)
- [integrations/feishu-bridge/test/lib.test.mjs](integrations/feishu-bridge/test/lib.test.mjs)
- [integrations/feishu-bridge/test/startup-order.test.mjs](integrations/feishu-bridge/test/startup-order.test.mjs)
- [integrations/telegram-bridge/src/index.mjs](integrations/telegram-bridge/src/index.mjs)
- [integrations/telegram-bridge/src/lib.mjs](integrations/telegram-bridge/src/lib.mjs)
- [integrations/telegram-bridge/test/dispatch-concurrency.test.mjs](integrations/telegram-bridge/test/dispatch-concurrency.test.mjs)
- [integrations/telegram-bridge/test/lib.test.mjs](integrations/telegram-bridge/test/lib.test.mjs)
- [integrations/wecom-bridge/.env.example](integrations/wecom-bridge/.env.example)
- [integrations/wecom-bridge/DEPLOYMENT.md](integrations/wecom-bridge/DEPLOYMENT.md)
- [integrations/wecom-bridge/README.md](integrations/wecom-bridge/README.md)
- [integrations/wecom-bridge/package-lock.json](integrations/wecom-bridge/package-lock.json)
- [integrations/wecom-bridge/package.json](integrations/wecom-bridge/package.json)
- [integrations/wecom-bridge/src/index.mjs](integrations/wecom-bridge/src/index.mjs)
- [integrations/wecom-bridge/src/lib.mjs](integrations/wecom-bridge/src/lib.mjs)
- [integrations/wecom-bridge/test/lib.test.mjs](integrations/wecom-bridge/test/lib.test.mjs)
- [scripts/tencent-lighthouse/bootstrap-ubuntu.sh](scripts/tencent-lighthouse/bootstrap-ubuntu.sh)

</details>



CodeWhale provides messaging bridges that allow users to control a remote agent workspace directly from mobile chat applications. These bridges act as intermediaries between the "Natural Language Space" of chat platforms and the "Code Entity Space" of the CodeWhale runtime.

## Overview & Data Flow

The bridges are Node.js applications that connect to a local `codewhale serve --http` instance. They utilize long-polling (Telegram), WebSocket long-connections (Feishu), or WebSocket clients (WeCom) to receive messages without requiring a public webhook URL [integrations/telegram-bridge/src/index.mjs:123-131](), [integrations/feishu-bridge/src/index.mjs:67-89]().

### System Architecture

The following diagram illustrates the flow from a user's mobile device to the CodeWhale engine.

**Diagram: Messaging Bridge Data Flow**
```mermaid
graph TD
    subgraph "Mobile_Client" ["Mobile Client"]
        A["User Phone"]
    end

    subgraph "Cloud_Platforms" ["Cloud Platforms"]
        B["Feishu/Lark Open Platform"]
        C["Telegram Bot API"]
        D["WeCom Bot Gateway"]
    end

    subgraph "Tencent_Lighthouse_VPS" ["Tencent Lighthouse VPS"]
        direction TB
        E["codewhale-feishu-bridge.service"]
        F["codewhale-telegram-bridge.service"]
        G["codewhale-wecom-bridge.service"]
        H["codewhale serve --http"]
        I["ThreadStore (JSON)"]
    end

    A -->|"Natural Language /Command"| B
    A -->|"Natural Language /Command"| C
    A -->|"Natural Language /Command"| D
    B <-->|"WebSocket (Lark.WSClient)"| E
    C <-->|"Long Polling (getUpdates)"| F
    D <-->|"WebSocket (WSClient)"| G
    E -->|"HTTP + CODEWHALE_RUNTIME_TOKEN"| H
    F -->|"HTTP + CODEWHALE_RUNTIME_TOKEN"| H
    G -->|"HTTP + CODEWHALE_RUNTIME_TOKEN"| H
    H <-->|"Persistence"| I
```
Sources: [integrations/feishu-bridge/src/index.mjs:67-89](), [integrations/telegram-bridge/src/index.mjs:123-131](), [integrations/bridge-core/src/lib.mjs:22-42]()

## Shared Core Logic (`bridge-core`)

All bridges share a common foundation in `integrations/bridge-core`, providing standardized state management and utility functions.

*   **`ThreadStore`**: A flat-file JSON database class that handles `chat_id` to `thread_id` mapping, message deduplication via `recordMessage`, and storage of numeric cursors (e.g., `telegram.update_offset`) [integrations/bridge-core/src/lib.mjs:22-188](). It uses a `flushSaves` loop to batch small updates and ensure durability via a temporary file and atomic `rename` [integrations/bridge-core/src/lib.mjs:156-187]().
*   **Command Parsing**: The `coreParseCommand` and `coreCommandAction` functions normalize slash commands across platforms, ensuring `/status` or `/allow` behave identically regardless of the chat app used [integrations/bridge-core/src/lib.mjs:264-325]().
*   **Message Splitting**: `splitMessage` ensures that long LLM responses are chunked appropriately to fit platform-specific character limits while maintaining code block integrity [integrations/bridge-core/src/lib.mjs:338-372]().
*   **Environment Handling**: `envFirst` and `parseEnvText` manage the hierarchy of environment variables, supporting fallback logic for rebrands (e.g., checking `CODEWHALE_RUNTIME_URL` before `DEEPSEEK_RUNTIME_URL`) [integrations/bridge-core/src/lib.mjs:190-209]().

Sources: [integrations/bridge-core/src/lib.mjs:22-372]()

## Platform Specifics

### Telegram Bridge
Uses long-polling via `getUpdates` [integrations/telegram-bridge/src/index.mjs:127-131](). It supports inline keyboards for approvals and thread management [integrations/telegram-bridge/src/lib.mjs:126-145](). It implements a bounded escalation retry strategy for polling conflicts using `telegramPollingConflictDelayMs` and specialized retry logic for message sending failures [integrations/telegram-bridge/src/index.mjs:143-155](), [integrations/telegram-bridge/src/lib.mjs:325-333]().

### Feishu Bridge
Uses the `@larksuiteoapi/node-sdk` WebSocket client [integrations/feishu-bridge/src/index.mjs:67-70](). It supports Feishu-specific "topics" in group chats by caching `replyToMessageId` in the `ThreadStore` to ensure bot replies stay within the correct thread context [integrations/feishu-bridge/src/index.mjs:98-119]().

### Weixin Bridge (iLink Bot)
Integrates personal WeChat accounts via the iLink Bot protocol. It maps WeChat user identifiers to the standard `ThreadStore` logic, allowing personal chat threads to be associated with CodeWhale runtime threads.

### WeCom Bridge
Connects via `@wecom/aibot-node-sdk` using a WebSocket long-connection. A unique feature is **Natural Language Approval**: it uses `isApprovalResponse` and `isDenyResponse` to allow users to reply with "Yes", "OK", "允许" or "No", "不行" to approve tool calls without using slash commands.

Sources: [integrations/telegram-bridge/src/index.mjs:127-155](), [integrations/feishu-bridge/src/index.mjs:67-119](), [integrations/telegram-bridge/src/lib.mjs:325-333]()

## Security Model

1.  **Allowlists**: Bridges check `isAllowed` against a list of permitted IDs (e.g., `TELEGRAM_CHAT_ALLOWLIST`). If a user is not listed, the bridge provides the ID and refuses service via `pairingRefusalText` [integrations/telegram-bridge/src/lib.mjs:56-75](), [integrations/feishu-bridge/src/lib.mjs:57-75]().
2.  **Runtime Token**: Every request to the runtime requires `CODEWHALE_RUNTIME_TOKEN` (or the legacy `DEEPSEEK_RUNTIME_TOKEN`) passed via `createRuntimeClient` and injected into HTTP headers [integrations/telegram-bridge/src/index.mjs:51-51](), [integrations/feishu-bridge/src/index.mjs:39-39](), [integrations/bridge-core/src/lib.mjs:428-433]().
3.  **Group Prefixes**: In group chats, bridges typically require a prefix (e.g., `/cw` or `/ds`) to avoid responding to every message. This is handled by `stripGroupPrefix` which filters out messages not matching the `prefix` or `directChatTypes` [integrations/telegram-bridge/src/lib.mjs:77-84](), [integrations/feishu-bridge/src/lib.mjs:77-84](), [integrations/bridge-core/src/lib.mjs:241-262]().

## Command Dispatch

This diagram shows how natural language inputs are transformed into specific code-level actions and runtime requests.

**Diagram: Command Dispatch & Runtime Integration**
```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        Input["'/allow ap_123'"]
        Prompt["'list files'"]
    end

    subgraph "Bridge_Logic" ["Bridge Logic (src/lib.mjs)"]
        Parse["parseCommand()"]
        Action["commandAction()"]
        Decision["{ kind: 'approval', decision: 'allow' }"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (codewhale serve)"]
        API["POST /v1/threads/:id/turns"]
        Approve["POST /v1/approvals/:id/decide"]
    end

    Input --> Parse
    Parse --> Action
    Action --> Decision
    Decision --> Approve
    Prompt --> API
```
Sources: [integrations/bridge-core/src/lib.mjs:264-325](), [integrations/telegram-bridge/src/index.mjs:174-210](), [integrations/feishu-bridge/src/index.mjs:155-193]()

## Supported Commands

| Command | Bridge Action (`commandAction`) | Runtime Action |
| :--- | :--- | :--- |
| `/status` | `kind: "status"` | Fetches runtime health and turn status [integrations/bridge-core/src/lib.mjs:287-287]() |
| `/threads` | `kind: "threads"` | Lists chats from `ThreadStore` [integrations/bridge-core/src/lib.mjs:288-288]() |
| `/new` | `kind: "new_thread"` | Creates a fresh `thread_id` at runtime [integrations/bridge-core/src/lib.mjs:289-289]() |
| `/resume <id>` | `kind: "resume"` | Maps the chat to an existing runtime thread [integrations/bridge-core/src/lib.mjs:290-290]() |
| `/allow <id>` | `kind: "approval"` | Submits an `allow` decision for a tool call [integrations/bridge-core/src/lib.mjs:295-298]() |
| `/interrupt` | `kind: "interrupt"` | Stops the current active turn [integrations/bridge-core/src/lib.mjs:291-291]() |
| `/model <name>`| `kind: "set_model"` | Updates the `model` field in the chat state [integrations/bridge-core/src/lib.mjs:299-302]() |

Sources: [integrations/bridge-core/src/lib.mjs:285-325](), [integrations/telegram-bridge/src/index.mjs:155-193]()

## Deployment with systemd

Bridges are typically deployed on Tencent Lighthouse VPS instances using systemd service units.

1.  **State Persistence**: Data is stored in `/var/lib/codewhale-<platform>-bridge/` with 0600 permissions for security, managed by `ThreadStore.writeSnapshot` [integrations/bridge-core/src/lib.mjs:178-187]().
2.  **Environment Configuration**: Configured via `.env` files containing `CODEWHALE_RUNTIME_TOKEN` and platform-specific bot tokens (e.g., `FEISHU_APP_ID`, `TELEGRAM_BOT_TOKEN`) [integrations/feishu-bridge/.env.example:1-40]().
3.  **Validation**: Bridges perform a startup check via `validateBridgeConfig` to ensure required environment variables are present and do not contain placeholder values like `replace-with-xxx` [integrations/feishu-bridge/src/lib.mjs:94-183](), [integrations/bridge-core/src/lib.mjs:212-220]().

Sources: [integrations/bridge-core/src/lib.mjs:178-187](), [integrations/feishu-bridge/src/lib.mjs:94-183](), [integrations/feishu-bridge/.env.example:1-40]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/client/anthropic.rs](crates/tui/src/client/anthropic.rs)
- [crates/tui/src/client/responses.rs](crates/tui/src/client/responses.rs)
- [crates/tui/src/core/session.rs](crates/tui/src/core/session.rs)
- [crates/tui/src/core/turn.rs](crates/tui/src/core/turn.rs)
- [crates/tui/src/hooks.rs](crates/tui/src/hooks.rs)
- [crates/tui/src/llm_response_cache.rs](crates/tui/src/llm_response_cache.rs)
- [crates/tui/src/tools/schema_sanitize.rs](crates/tui/src/tools/schema_sanitize.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



The Hooks System provides a modular framework for observing and intercepting lifecycle events within CodeWhale. It allows users to execute external shell commands, log data to files, or send notifications via webhooks when specific engine or UI events occur. The system is split between the `codewhale-hooks` crate (the generic event dispatching library) and the TUI-specific hook implementation in `crates/tui/src/hooks.rs`.

## Architecture & Data Flow

The system operates on a "Dispatch and Sink" model. Events are emitted by various subsystems (the Engine, the TUI, or the App Server) and routed through a `HookDispatcher` to one or more registered `HookSink` implementations.

### Logic Flow: Event Emission to Sink

The following diagram illustrates how a `HookEvent` is generated and processed by the various sink types.

**Hook Event Dispatch Pipeline**
```mermaid
graph TD
    subgraph "Event Sources"
        A["Engine Loop (handle_deepseek_turn)"] -- "ToolLifecycle" --> D["HookDispatcher"]
        B["TUI App (App::dispatch_user_message)"] -- "MessageSubmit" --> D
        C["App Server (codewhale_app_server)"] -- "ResponseDelta" --> D
    end

    subgraph "codewhale-hooks Crate"
        D["HookDispatcher"] -- "emit()" --> E{"HookSink Trait"}
        E --> F["StdoutHookSink"]
        E --> G["JsonlHookSink"]
        E --> H["WebhookHookSink"]
        E --> I["UnixSocketHookSink"]
    end

    subgraph "Sinks & External Effects"
        F --> J["/dev/stdout"]
        G --> K["activity.jsonl (AsyncWriteExt)"]
        H --> L["HTTP POST (reqwest::Client)"]
        I --> M["Unix Domain Socket"]
    end
```
**Sources:** [crates/hooks/src/lib.rs:92-110](), [crates/hooks/src/lib.rs:112-125](), [crates/hooks/src/lib.rs:132-173](), [crates/hooks/src/lib.rs:180-200](), [crates/app-server/src/lib.rs:18-18]()

## Hook Events & Lifecycle

Hooks are triggered by specific variants of the `HookEvent` enum. These events cover the entire lifecycle of an LLM interaction, from session initialization to tool execution.

### Supported Events
| Event Variant | Trigger Point | Use Case |
|:---|:---|:---|
| `SessionStart` | When the TUI or App Server initializes. | Setup environment, log login. |
| `SessionEnd` | When a session ends (quit, Ctrl+C). | Cleanup, log session duration. |
| `MessageSubmit` | Before a user message is sent to the LLM. | Transform input, inject context. |
| `ToolCallBefore` | Immediately before a tool (e.g., `exec_shell`) runs. | Audit tool arguments. |
| `ToolCallAfter` | After a tool completes (success or failure). | Log results, trigger CI. |
| `ModeChange` | When switching between Plan, Agent, or YOLO modes. | Update status indicators. |
| `OnError` | When an error occurs (transport, capacity, tool errors). | Alerting, error logging. |
| `TurnEnd` | After a turn completes and post-turn state has been updated. | Background analysis, context preparation. |
| `SubagentSpawn` | When a new sub-agent is initialized. | Track orchestration depth. |
| `SubagentComplete` | When a sub-agent reaches a terminal state. | Audit sub-agent outcomes. |
| `ShellEnv` | Before `exec_shell` to provide dynamic environment variables. | Inject ephemeral API tokens. |

**Sources:** [crates/tui/src/hooks.rs:27-58](), [crates/hooks/src/lib.rs:21-78]()

## Implementation Details

### Hook Execution (TUI)
In the TUI implementation, hooks are defined by the `Hook` struct [crates/tui/src/hooks.rs:115-142](). When an event fires, the system filters hooks based on `HookCondition` [crates/tui/src/hooks.rs:81-112]().

1.  **Filtering:** `HooksConfig::hooks_for_event` retrieves active hooks.
2.  **Condition Matching:** The system evaluates conditions like `ToolName`, `ToolCategory`, `Mode`, or `ExitCode` [crates/tui/src/hooks.rs:89-111]().
3.  **Execution:**
    *   **Synchronous:** Commands are executed via `std::process::Command` with a timeout [crates/tui/src/hooks.rs:22-25]().
    *   **Background:** If `background = true`, the hook is spawned in a separate thread and the engine does not wait for completion [crates/tui/src/hooks.rs:132-133]().

### Mutable Hooks: `message_submit`
The `message_submit` event supports mutation. The hook receives a JSON payload on `stdin` containing the original text and can return a JSON object on `stdout` with a `text` field to replace the user's input.

**Message Transformation Flow**
```mermaid
sequenceDiagram
    participant U as "User Input"
    participant T as "TUI Dispatcher"
    participant H as "External Hook (Hook::command)"
    participant E as "Engine (handle_deepseek_turn)"

    U->>T: "Type '/ask how are you?'"
    T->>H: "stdin: {'text': 'how are you?', 'event': 'message_submit', ...}"
    H->>H: "Process (e.g. inject memory)"
    H->>T: "stdout: {'text': '[PROMPT ENHANCED] how are you?'}"
    T->>E: "Send transformed text to Engine"
```
If a `message_submit` hook exits with code `2`, it blocks the submission entirely. Multiple `message_submit` hooks run in configuration order, with each subsequent hook receiving the output of the previous one.

**Sources:** [crates/tui/src/hooks.rs:35-36](), [crates/tui/src/hooks.rs:115-142]()

## Dynamic Environment: `ShellEnv`
The `ShellEnv` event [crates/tui/src/hooks.rs:57-58]() allows hooks to provide dynamic environment variables for `exec_shell` tool calls. The hook's `stdout` is parsed as `KEY=VALUE` lines and merged into the shell command's environment. This is specifically designed for ephemeral credentials or short-lived tokens [crates/tui/src/hooks.rs:51-56]().

**Sources:** [crates/tui/src/hooks.rs:51-58]()

## Sink Types in `codewhale-hooks`

The `codewhale-hooks` crate defines the `HookSink` trait [crates/hooks/src/lib.rs:104-110]() and provides several built-in implementations:

| Sink Type | Implementation | Description |
|:---|:---|:---|
| `StdoutHookSink` | `println!` | Prints events as JSON lines to stdout [crates/hooks/src/lib.rs:117-125](). |
| `JsonlHookSink` | `tokio::fs` | Appends events to a `.jsonl` file with timestamps [crates/hooks/src/lib.rs:132-176](). |
| `WebhookHookSink` | `reqwest` | POSTs events to a URL with exponential backoff [crates/hooks/src/lib.rs:183-187](). |
| `UnixSocketHookSink` | `tokio::net` | Writes events to a Unix Domain Socket [crates/app-server/src/lib.rs:18-18](). |

**Sources:** [crates/hooks/src/lib.rs:104-187](), [crates/app-server/src/lib.rs:18-18]()

## Configuration

Hooks are configured in the `config.toml` file under the `[[hooks.hooks]]` array. The system also supports project-local hooks merged from `.codewhale/hooks.toml` [crates/tui/src/hooks.rs:220-222]().

### Configuration Schema
```toml
[hooks]
enabled = true
default_timeout_secs = 30
working_dir = "/path/to/hooks/scripts" # Optional global working directory

[[hooks.hooks]]
name = "Notify Slack on Tool Failure"
event = "tool_call_after"
command = "curl -X POST -d \"tool $TOOL_NAME failed\" https://hooks.slack.com/..."
condition = { type = "exit_code", code = 1 }
continue_on_error = true
timeout_secs = 60 # Override global default

[[hooks.hooks]]
name = "Prepend memory to message"
event = "message_submit"
command = "~/.codewhale/hooks/inject-memory.sh"
timeout_secs = 2
continue_on_error = true
```

### Key Structs
*   `HooksConfig`: The top-level container for all hook settings, including a global `enabled` flag, `default_timeout_secs`, and an optional `working_dir` [crates/tui/src/hooks.rs:196-213]().
*   `Hook`: Defines the command, event, and execution behavior, including `timeout_secs`, `background` execution, `continue_on_error`, and an optional `name` [crates/tui/src/hooks.rs:115-142]().
*   `HookCondition`: Logic for conditional execution (e.g., `Always`, `ToolName`, `ToolCategory`, `Mode`, `ExitCode`, `Any`, `All`) [crates/tui/src/hooks.rs:81-112]().

**Sources:** [crates/tui/src/hooks.rs:12-13](), [crates/tui/src/hooks.rs:196-213](), [crates/tui/src/hooks.rs:220-222]()

## Slash Command: `/hooks`

The `/hooks` command provides an interface for inspecting the current hook configuration and discovering available events.

*   `/hooks list`: Groups configured hooks by event type and displays their status (enabled/disabled), timeouts, and command previews. It also indicates if hooks are globally suppressed by the `[hooks].enabled` flag.
*   `/hooks events`: Lists all valid `HookEvent` strings that can be used in `config.toml`, along with a brief description of their trigger and purpose.

**Sources:** [crates/tui/src/hooks.rs:28-58]()

---

# Page: Community Web Site

# Community Web Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/web.yml](.github/workflows/web.yml)
- [extensions/vscode/package-lock.json](extensions/vscode/package-lock.json)
- [integrations/feishu-bridge/package-lock.json](integrations/feishu-bridge/package-lock.json)
- [integrations/feishu-bridge/package.json](integrations/feishu-bridge/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-provider-registry.py](scripts/check-provider-registry.py)
- [web/app/[locale]/community/page.tsx](web/app/[locale]/community/page.tsx)
- [web/app/[locale]/contribute/page.tsx](web/app/[locale]/contribute/page.tsx)
- [web/app/[locale]/digest/page.tsx](web/app/[locale]/digest/page.tsx)
- [web/app/[locale]/docs/page.tsx](web/app/[locale]/docs/page.tsx)
- [web/app/[locale]/faq/page.tsx](web/app/[locale]/faq/page.tsx)
- [web/app/[locale]/install/page.tsx](web/app/[locale]/install/page.tsx)
- [web/app/[locale]/models/page.tsx](web/app/[locale]/models/page.tsx)
- [web/app/[locale]/page.tsx](web/app/[locale]/page.tsx)
- [web/app/[locale]/roadmap/page.tsx](web/app/[locale]/roadmap/page.tsx)
- [web/app/[locale]/runtime/page.tsx](web/app/[locale]/runtime/page.tsx)
- [web/app/layout.tsx](web/app/layout.tsx)
- [web/app/sitemap.ts](web/app/sitemap.ts)
- [web/components/footer.tsx](web/components/footer.tsx)
- [web/components/mobile-menu.tsx](web/components/mobile-menu.tsx)
- [web/components/nav-links.tsx](web/components/nav-links.tsx)
- [web/components/nav.tsx](web/components/nav.tsx)
- [web/lib/check-facts.test.ts](web/lib/check-facts.test.ts)
- [web/lib/facts-drift.ts](web/lib/facts-drift.ts)
- [web/lib/github.ts](web/lib/github.ts)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/scripts/check-cloudflare-deploy-env.mjs](web/scripts/check-cloudflare-deploy-env.mjs)
- [web/scripts/check-facts.mjs](web/scripts/check-facts.mjs)
- [web/scripts/derive-facts.mjs](web/scripts/derive-facts.mjs)
- [web/scripts/facts-lib.mjs](web/scripts/facts-lib.mjs)

</details>



The CodeWhale community website ([codewhale.net](https://codewhale.net)) serves as the central informational hub and landing page for the project. It is built with **Next.js 15** and optimized for deployment on **Cloudflare Workers** using the `@opennextjs/cloudflare` adapter [web/package.json:12-28](). The site follows the **Yamen tech aesthetic**—a minimalist, high-contrast design system characterized by "hairline" borders, "paper" backgrounds, and CJK-integrated typography [web/app/[locale]/page.tsx:82-141]().

## Page Structure & Content

The site is organized into several key functional areas, supporting English and Chinese locales via folder-based routing [web/app/[locale]/page.tsx:50-57](). The routing configuration is defined in `sitemap.ts` to include all public, indexable paths [web/app/sitemap.ts:7-23]().

| Page | Purpose | Key Data Sources |
|:---|:---|:---|
| **Home** | Project mission, hero section, and "Today's Dispatch" curated news feed. | GitHub API, Workers KV [web/app/[locale]/page.tsx:59-73]() |
| **Install** | Multi-platform installation guide (npm, Cargo, Homebrew, Docker). | `getFacts()`, `InstallCodeBlock` component [web/app/[locale]/install/page.tsx:87-115]() |
| **Docs** | Technical overview of modes, tools, and the approval system. | `docs-map.ts` registry, repo Markdown files [web/app/[locale]/docs/page.tsx:33-43]() |
| **Roadmap** | Feature tracking (Shipped, Underway, Considered, Ruled Out). | `getCachedRoadmap` from `roadmap-feed.ts` [web/app/[locale]/roadmap/page.tsx:3-6]() |
| **Feed** | Live activity stream of GitHub issues and pull requests. | `fetchFeed` from `github.ts` [web/lib/github.ts:111-169]() |
| **FAQ** | Answers to common questions regarding the rebrand and API keys. | Static definitions in `faq/page.tsx` [web/app/[locale]/faq/page.tsx:21-163]() |
| **Contribute** | Guide on how to contribute to the project. | Static content in `contribute/page.tsx` [web/app/sitemap.ts:7]() |

### The Facts System
To ensure the website remains technically accurate relative to the Rust codebase, a `derive-facts.mjs` script runs during the `prebuild` phase [web/package.json:8](). This script scans the Cargo workspace to generate a `FACTS` constant containing metadata such as the current version, crate list, and supported LLM providers [web/scripts/facts-lib.mjs:1-143](). The `Nav` component uses these facts to display the current version string in the header [web/components/nav.tsx:55]().

Sources: [web/app/[locale]/page.tsx:50-79](), [web/app/[locale]/install/page.tsx:87-115](), [web/app/[locale]/docs/page.tsx:33-43](), [web/app/[locale]/faq/page.tsx:21-163](), [web/package.json:6-20](), [web/scripts/facts-lib.mjs:1-143](), [web/components/nav.tsx:46-58]()

## Today's Dispatch: Automated Curation

The "Today's Dispatch" section on the home page provides a curated summary of recent repository activity. This is powered by an automated pipeline that bridges GitHub activity with LLM summarization.

### Data Flow: Dispatch Generation
1.  **Cron Trigger**: A Cloudflare Cron Trigger invokes the curation logic every six hours [web/app/[locale]/page.tsx:23-47]().
2.  **Activity Ingestion**: The worker calls `fetchRepoStats` and `fetchFeed` from `lib/github.ts` to gather the latest PRs, issues, and releases [web/app/[locale]/page.tsx:59-66]().
3.  **LLM Curation**: The collected data is processed by `deepseek-v4-flash`. The model acts as a measured editor to generate headlines and highlights [web/app/[locale]/page.tsx:23-47]().
4.  **KV Storage**: The resulting `CuratedDispatch` JSON object is stored in **Workers KV** using the `getDispatch` and `getEnv` utilities [web/lib/kv.ts:3-5]().
5.  **ISR Rendering**: The Next.js home page retrieves this dispatch using `getDispatch()` and renders it with a 30-minute revalidation window (`revalidate = 1800`) [web/app/[locale]/page.tsx:12-72]().

### Dispatch Curation Architecture
The following diagram illustrates the relationship between the automated cron task and the frontend display components.

```mermaid
graph TD
    subgraph "Cloudflare Infrastructure"
        Cron["Cron Trigger (6h)"] --> Route["API Handler"]
        Route --> DS_Client["LLM Curation (DeepSeek V4-Flash)"]
        DS_Client --> KV["Workers KV (getDispatch / lib/kv.ts)"]
    end

    subgraph "Natural Language Space (Editorial)"
        DS_Client -- "Editorial Voice" --> Dispatch["CuratedDispatch Object"]
        Dispatch -- "headline" --> H1["Home Page Hero (app/[locale]/page.tsx)"]
        Dispatch -- "highlights" --> Cards["Highlight Cards (app/[locale]/page.tsx)"]
    end

    subgraph "Code Entity Space (Data Source)"
        GH["GitHub API"] -- "Raw JSON" --> Fetch["fetchFeed (lib/github.ts)"]
        Fetch --> DS_Client
        Stats["fetchRepoStats (lib/github.ts)"] --> DS_Client
    end

    KV -- "getDispatch()" --> Page["HomePage (app/[locale]/page.tsx)"]
    Page --> Cards
```
Sources: [web/lib/github.ts:17-169](), [web/app/[locale]/page.tsx:23-79](), [web/lib/kv.ts:1-5]()

## Facts Drift Detection

The site implements a runtime drift detection system to ensure the web UI does not lag behind the CLI releases.

### Drift Detection Pipeline
1.  **Fetch Truth**: During CI, `check:facts` verifies that the committed `facts.generated.ts` matches the current workspace state [.github/workflows/web.yml:35-42]().
2.  **Derive Facts**: The `facts-lib.mjs` script parses the raw Rust/TOML source to extract current metadata like `FACTS.version` and `FACTS.providers` [web/scripts/facts-lib.mjs:28-135]().
3.  **Sync Verification**: The `check-docs.mjs` script ensures that `docs-map.ts` references exist in the repository, failing the CI if parity is lost [.github/workflows/web.yml:48-51]().
4.  **Runtime Drift Logic**: The `facts-drift.ts` module allows Cloudflare Workers to re-derive facts from `raw.githubusercontent.com` on a schedule, updating KV without a full redeploy [web/lib/facts-drift.ts:4-13]().

Sources: [.github/workflows/web.yml:35-51](), [web/scripts/facts-lib.mjs:1-143](), [web/lib/facts-drift.ts:1-135](), [web/app/[locale]/page.tsx:55-147]()

## Technical Implementation Details

### GitHub Integration
The `lib/github.ts` module handles requests to the GitHub API using a `GITHUB_TOKEN` from environment variables [web/lib/github.ts:3-13](). It merges issues and pull requests into a unified `FeedItem` type, sorted by `updatedAt` [web/lib/github.ts:111-169](). It also tracks repository statistics like stars, which are formatted for the UI via `formatStars` [web/lib/github.ts:178-183]().

### Design System (Yamen Tech)
The UI is built with Tailwind CSS using a custom high-contrast palette. Key components include:
*   **`Seal`**: A square decorative element used for section headers (e.g., "装" for Install, "验" for Verify, "深" for the brand) [web/app/[locale]/install/page.tsx:100-144](), [web/components/seal.tsx:1-10]().
*   **`Footer`**: Displays localized links and provenance information, including mirrors for CNB and npmmirror [web/components/footer.tsx:86-131]().
*   **`Nav`**: A sticky header featuring a `ThemeToggle`, `LocaleSwitcher`, and live GitHub star count [web/components/nav.tsx:44-102]().

### Web Component to Code Mapping
The following diagram maps UI sections to their underlying data-fetching and logic entities.

```mermaid
graph LR
    subgraph "UI View (Next.js Components)"
        Home["HomePage (app/[locale]/page.tsx)"]
        Inst["InstallPage (app/[locale]/install/page.tsx)"]
        Doc["DocsHubPage (app/[locale]/docs/page.tsx)"]
        Faq["FAQ Page (app/[locale]/faq/page.tsx)"]
    end

    subgraph "Logic Entities (Code)"
        Home --> KV_Fetch["getDispatch() (lib/kv.ts)"]
        Home --> GH_Fetch["fetchFeed() (lib/github.ts)"]
        Inst --> Facts["getFacts() (lib/facts.ts)"]
        Doc --> DocMap["getTopicsByCategory() (lib/docs-map.ts)"]
        Faq --> FaqData["faqEn / faqZh (faq/page.tsx)"]
    end

    subgraph "External/Build Data"
        KV_Fetch --> KV_Store[("Workers KV")]
        GH_Fetch --> GH_API[("GitHub REST API")]
        Facts --> Fact_Gen["FACTS (facts.generated.ts)"]
        DocMap --> RepoDocs["REPO_DOCS_BASE (lib/docs-map.ts)"]
    end
```
Sources: [web/lib/github.ts:1-169](), [web/app/[locale]/page.tsx:1-141](), [web/lib/kv.ts:1-5](), [web/app/[locale]/install/page.tsx:87-165](), [web/app/[locale]/faq/page.tsx:21-163](), [web/lib/docs-map.ts:1-42]()

## CI/CD and Deployment

The website deployment is managed via GitHub Actions in `web.yml` [.github/workflows/web.yml:1-83]().

1.  **Lint & Type Check**: The `lint` job runs ESLint and `tsc --noEmit`. It specifically checks for "facts drift" using `npm run check:facts` to ensure the committed generated facts are current [.github/workflows/web.yml:21-55]().
2.  **OpenNext Build**: The `deploy` job uses `@opennextjs/cloudflare` to transform the Next.js build into a format compatible with Cloudflare Workers via `npx opennextjs-cloudflare build` [.github/workflows/web.yml:79-80]().
3.  **Cloudflare Deploy**: The bundle is deployed to Cloudflare using `wrangler`, triggered manually (`workflow_dispatch`) on the `main` branch [.github/workflows/web.yml:58-82]().

Sources: [.github/workflows/web.yml:1-83](), [web/package.json:6-20](), [web/package-lock.json:1-40]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/vscode/README.md](extensions/vscode/README.md)
- [extensions/vscode/package.json](extensions/vscode/package.json)
- [extensions/vscode/src/extension.ts](extensions/vscode/src/extension.ts)
- [extensions/vscode/src/runtime.ts](extensions/vscode/src/runtime.ts)
- [extensions/vscode/src/status.ts](extensions/vscode/src/status.ts)

</details>



The official CodeWhale VS Code extension (`extensions/vscode`) provides integration with a local CodeWhale runtime. This page details how the extension attaches to a `codewhale serve --http` runtime, its Agent View webview for displaying thread summaries and restore points, status bar integration, available commands, configuration settings, and the underlying TypeScript modules.

## Architecture and Connection to Local Runtime

The VS Code extension is written in TypeScript and runs within the VS Code environment. Its primary function is to interact with a locally running CodeWhale HTTP runtime. This interaction is facilitated by making HTTP requests to the runtime's API endpoints.

The core logic for runtime interaction is encapsulated in the `runtime.ts` module, which defines functions for reading configuration, checking runtime status, and fetching data like thread summaries and snapshots. The `extension.ts` module orchestrates these interactions, managing the VS Code UI components such as the status bar and the Agent View webview.

### Runtime Configuration

The extension retrieves its configuration from VS Code settings. These settings define how the extension connects to the CodeWhale runtime.

| Setting Name | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `codewhale.commandPath` | `string` | `codewhale` | Command or absolute path used to launch CodeWhale. |
| `codewhale.runtimeHost` | `string` | `127.0.0.1` | Local host used for CodeWhale runtime attach checks. |
| `codewhale.runtimePort` | `number` | `7878` | Local port used for CodeWhale runtime attach checks. |
| `codewhale.runtimeToken` | `string` | `""` | Optional bearer token for authenticated runtime endpoints. |
| `codewhale.agentViewRefreshIntervalSeconds` | `number` | `15` | Seconds between read-only Agent View refreshes. Set to `0` to disable. |

Sources: [extensions/vscode/package.json:63-93](), [extensions/vscode/src/runtime.ts:43-55]()

The `readRuntimeConfig()` function in `runtime.ts` is responsible for reading these settings from the VS Code workspace configuration [extensions/vscode/src/runtime.ts:42-56]().

### Runtime Communication Flow

The extension communicates with the CodeWhale runtime via HTTP requests. The base URL for these requests is constructed using the configured `runtimeHost` and `runtimePort` [extensions/vscode/src/runtime.ts:58-60]().

#### Diagram: Runtime Communication Flow

```mermaid
graph TD
    subgraph "VS_Code_Extension_Space"
        A["extension.ts:activate"] --> B["runtime.ts:readRuntimeConfig"]
        B --> C["runtime.ts:runtimeBaseUrl"]
        C --> D["runtime.ts:requestJson"]
        D -- "HTTP GET" --> E["CodeWhale_Runtime_API"]
        E -- "JSON Response" --> D
        D --> F["runtime.ts:checkRuntime"]
        D --> G["runtime.ts:listThreadSummaries"]
        D --> H["runtime.ts:listSnapshots"]
        F & G & H --> I["status.ts:RuntimeStatusView"]
    end
    subgraph "CodeWhale_Runtime_Space"
        E["/health, /v1/runtime/info, /v1/threads/summary"]
    end
```
Sources: [extensions/vscode/src/extension.ts:14-40](), [extensions/vscode/src/runtime.ts:42-128](), [extensions/vscode/src/status.ts:4-17]()

The `requestJson()` function handles making HTTP GET requests using the `node:http` module and parsing the JSON response [extensions/vscode/src/runtime.ts:155-191](). It includes a 2500ms timeout [extensions/vscode/src/runtime.ts:164-164]() and handles authorization headers if a `token` is provided [extensions/vscode/src/runtime.ts:165-165]().

## Agent View Webview

The Agent View is a read-only webview provided by the `RuntimeStatusView` class in `status.ts`. It displays the current status of the CodeWhale runtime, recent thread summaries, and restore points.
Sources: [extensions/vscode/src/status.ts:4-17]()

### `RuntimeStatusView` Class

The `RuntimeStatusView` class implements `vscode.WebviewViewProvider` and manages the content displayed in the Agent View [extensions/vscode/src/status.ts:4]().

-   **`viewType`**: Static identifier `codewhale.runtimeStatus` [extensions/vscode/src/status.ts:5]().
-   **`state`**: Stores the current `RuntimeState` (connected, offline, auth-required, error) [extensions/vscode/src/status.ts:8-12]().
-   **`threads`**: An array of `ThreadSummary` objects [extensions/vscode/src/status.ts:13]().
-   **`snapshots`**: An array of `SnapshotEntry` objects [extensions/vscode/src/status.ts:15]().
-   **`resolveWebviewView`**: Initializes the webview, enables scripts, and registers a message listener for commands sent from the HTML UI [extensions/vscode/src/status.ts:18-35]().
-   **`update`**: Updates the runtime status and re-renders [extensions/vscode/src/status.ts:37-40]().
-   **`updateThreads`**: Updates the list of thread summaries [extensions/vscode/src/status.ts:42-46]().
-   **`updateSnapshots`**: Updates the list of snapshots [extensions/vscode/src/status.ts:48-52]().
-   **`render`**: Generates the HTML content using a Content Security Policy with a nonce [extensions/vscode/src/status.ts:54-110]().

### Webview Interaction

The webview includes buttons that trigger VS Code commands when clicked via `vscode.postMessage` [extensions/vscode/src/status.ts:103-107]().

#### Diagram: Agent View Webview Interaction

```mermaid
graph TD
    A["Webview_HTML_(status.ts:render)"] -- "click button" --> B["script_nonce:postMessage"]
    B --> C["status.ts:onDidReceiveMessage"]
    C -- "command: check" --> D["vscode.commands.executeCommand('codewhale.checkRuntime')"]
    D --> E["extension.ts:checkAndRefreshRuntime"]
    E --> F["runtime.ts:checkRuntime"]
    F -- "HTTP Response" --> E
    E --> G["status.ts:RuntimeStatusView.update"]
    G --> H["status.ts:RuntimeStatusView.render"]
    H -- "Set webview.html" --> A
```
Sources: [extensions/vscode/src/status.ts:21-35](), [extensions/vscode/src/extension.ts:71-105](), [extensions/vscode/src/status.ts:102-107]()

## Status Bar Integration

The extension integrates with the VS Code status bar to display the current CodeWhale runtime status [extensions/vscode/src/extension.ts:16]().

-   A `vscode.StatusBarItem` is created and positioned on the left [extensions/vscode/src/extension.ts:16]().
-   Its `command` property is set to `codewhale.checkRuntime` [extensions/vscode/src/extension.ts:21]().
-   The `updateStatus` function updates the text and tooltip [extensions/vscode/src/extension.ts:65-69]().
-   Icons used:
    -   `$(check)`: Connected [extensions/vscode/src/extension.ts:85-85]().
    -   `$(lock)`: Authentication required [extensions/vscode/src/extension.ts:89-89]().
    -   `$(warning)`: Offline or error [extensions/vscode/src/extension.ts:95-95]().
    -   `$(sync~spin)`: Checking runtime [extensions/vscode/src/extension.ts:77-77]().

## Commands

The extension registers several commands in `package.json` [extensions/vscode/package.json:36-60]() and implements them in `extension.ts`:

-   **`codewhale.openTerminal`**: Launches the CodeWhale CLI in a terminal using `openCodeWhaleTerminal` [extensions/vscode/src/extension.ts:154-159]().
-   **`codewhale.startRuntime`**: Launches `codewhale serve --http` via `startRuntimeTerminal` [extensions/vscode/src/extension.ts:162-170]().
-   **`codewhale.checkRuntime`**: Manually triggers a health check using `checkAndRefreshRuntime` [extensions/vscode/src/extension.ts:173-176]().
-   **`codewhale.refreshAgentView`**: Refreshes threads by calling `refreshAgentViewDetails` [extensions/vscode/src/extension.ts:179-181]().
-   **`codewhale.refreshSnapshots`**: Refreshes restore points [extensions/vscode/src/extension.ts:185-195]().

## Auto-Refresh Mechanism

The Agent View automatically refreshes its content at a configurable interval [extensions/vscode/src/extension.ts:120-136]().

-   The `agentViewRefreshIntervalSeconds` setting (default 15s) controls the rate [extensions/vscode/package.json:87-93]().
-   `scheduleAutoRefresh` uses `setInterval` to trigger `runAutoRefresh` [extensions/vscode/src/extension.ts:132-135]().
-   The mechanism respects an `autoRefreshInFlight` lock to prevent overlapping requests [extensions/vscode/src/extension.ts:108-112]().
-   The timer is updated dynamically when configuration changes [extensions/vscode/src/extension.ts:146-151]().

## TypeScript Runtime and Status Modules

### `runtime.ts`

Handles all interactions with the CodeWhale HTTP runtime.

-   **`checkRuntime`**: Calls `/health` [extensions/vscode/src/runtime.ts:64-64]() and `/v1/runtime/info` [extensions/vscode/src/runtime.ts:79-79]().
-   **`listThreadSummaries`**: Calls `/v1/threads/summary` and parses results into `ThreadSummary` objects [extensions/vscode/src/runtime.ts:93-111]().
-   **`listSnapshots`**: Calls `/v1/snapshots` and parses results into `SnapshotEntry` objects [extensions/vscode/src/runtime.ts:113-128]().
-   **`startRuntimeTerminal`**: Constructs the `serve --http` command with host, port, and auth-token [extensions/vscode/src/runtime.ts:130-146]().

### `status.ts`

Manages the HTML rendering and UI state for the webview.

-   **`renderThread`**: Generates HTML for a `ThreadSummary`, including Git metadata (branch, head, dirty status) and model info [extensions/vscode/src/status.ts:120-131]().
-   **`renderGitMetadata`**: Formats Git branch and head information [extensions/vscode/src/status.ts:133-149]().
-   **`makeNonce`**: Generates nonces for CSP security [extensions/vscode/src/status.ts:188-196]().

Sources: [extensions/vscode/src/runtime.ts:1-207](), [extensions/vscode/src/status.ts:1-187](), [extensions/vscode/src/extension.ts:1-208]()

---

# Page: LSP Integration & Workspace Features

# LSP Integration & Workspace Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/lsp/client.rs](crates/tui/src/lsp/client.rs)
- [crates/tui/src/lsp/diagnostics.rs](crates/tui/src/lsp/diagnostics.rs)
- [crates/tui/src/lsp/mod.rs](crates/tui/src/lsp/mod.rs)
- [crates/tui/src/lsp/registry.rs](crates/tui/src/lsp/registry.rs)

</details>



CodeWhale bridges the gap between a chat-based assistant and a professional IDE by integrating Language Server Protocol (LSP) diagnostics and a repo-aware workspace management system. This ensures the assistant is aware of real-time compiler errors and can efficiently navigate large codebases through high-signal context extraction.

### Architecture Overview

The integration operates across two primary axes: **Diagnostic Feedback** (LSP) and **Context Management** (Working Set). When the assistant edits a file, the system automatically triggers LSP checks and injects any resulting errors back into the conversation. Simultaneously, the workspace system tracks "frecency" (frequency + recency) of file access to provide high-signal context for completions and pickers.

### Diagnostic & Workspace Flow
The following diagram illustrates how user actions and tool executions interact with the workspace and LSP subsystems to provide a closed-loop feedback cycle.

**Workspace & LSP Feedback Loop**
```mermaid
graph TD
    subgraph "Natural Language Space (TUI)"
        User["User Input (@mention)"]
        Composer["ComposerWidget"]
    end

    subgraph "Code Entity Space (Core/Engine)"
        Engine["Engine::handle_deepseek_turn"]
        LspHooks["lsp_hooks::run_post_edit_lsp_hook"]
        LspManager["LspManager"]
        Workspace["Workspace (struct)"]
        WorkingSet["WorkingSet (struct)"]
    end

    User -->|Autocomplete| Workspace
    Workspace -->|Frecency Rank| Composer
    Composer -->|Tool Call| Engine
    Engine -->|edit_file / apply_patch| LspHooks
    LspHooks -->|diagnostics_for| LspManager
    LspManager -->|Synthetic Message| Engine
    Engine -->|Feedback| User
```
Sources: [crates/tui/src/lsp/mod.rs:127-143](), [crates/tui/src/lsp/mod.rs:17-25](), [crates/tui/src/lsp/mod.rs:1-8]()

---

## LSP Diagnostics Integration

CodeWhale integrates with standard Language Servers (e.g., `rust-analyzer`, `pyright`, `gopls`, `clangd`, `typescript-language-server`, `jdtls`, `vue-language-server`, `intelephense`) via JSON-RPC over stdio [crates/tui/src/lsp/registry.rs:98-112](). This integration is primarily used for **Post-Edit Validation**.

*   **LspManager:** Manages the lifecycle of language-specific `LspTransport` instances [crates/tui/src/lsp/mod.rs:127-143](). It spawns servers lazily and handles the `initialize` handshake [crates/tui/src/lsp/client.rs:149-168]().
*   **Post-Edit Diagnostics:** After tools like `edit_file`, `write_file`, or `apply_patch` modify a file, the engine asks the `LspManager` for diagnostics [crates/tui/src/lsp/mod.rs:3-8](). The manager sends `didOpen`/`didChange` notifications and waits up to a bounded timeout (default 5000ms) for `publishDiagnostics` [crates/tui/src/lsp/mod.rs:97-98](), [crates/tui/src/lsp/client.rs:52-57]().
*   **Synthetic Feedback:** If the edit introduced a regression, diagnostics are rendered into a `DiagnosticBlock` [crates/tui/src/lsp/diagnostics.rs:91-108]() and injected as a synthetic user message. Messages are trimmed to a single line to keep the context compact [crates/tui/src/lsp/diagnostics.rs:69-72]().
*   **Language Support:** The system uses `detect_language` to map file extensions (e.g., `.rs`, `.py`, `.ts`, `.vue`, `.php`) to their respective `Language` enum variants [crates/tui/src/lsp/registry.rs:74-92](). Users can also define `CustomLspDef` entries in their config for languages not in the built-in registry [crates/tui/src/lsp/mod.rs:57-66]().

For details on supported servers and the transport layer, see **[LSP Diagnostics Integration (#9.1)]**.

Sources: [crates/tui/src/lsp/mod.rs:1-34](), [crates/tui/src/lsp/registry.rs:15-27](), [crates/tui/src/lsp/client.rs:47-62](), [crates/tui/src/lsp/registry.rs:74-92]()

---

## Working Set & Project Context

The workspace system manages how CodeWhale perceives the filesystem and enforces project-level rules. Rather than dumping the entire repo into the LLM context, CodeWhale uses a "high-signal" approach.

### Project Context & Repo Law
CodeWhale loads project-specific instructions and configuration from the workspace hierarchy to steer agent behavior.
*   **Instruction Files:** The system searches for `AGENTS.md`, `.codewhale/instructions.md`, and compatibility fallbacks like `CLAUDE.md` in priority order. It also auto-discovers rule files in `.codewhale/rules/`.
*   **Repo Law:** `.codewhale/constitution.json` defines protected invariants, authority tiers, and verification policies. This includes requirements like "Stable Rust only" and "Never claim verification you did not perform".
*   **Context Caching:** To maintain performance, the `ProjectContextCache` avoids rereading unchanged context files using SHA-256 fingerprints.

### Mention Expansion & Memory
*   **Mention Expansion:** When a user submits a message with `@path` references, the system appends the file contents to the message before it reaches the LLM.
*   **User Memory:** The legacy `<user_memory>` block (from `~/.codewhale/memory.md`) provides persistent personal notes across sessions.
*   **Moraine Migration:** The legacy memory system is deprecated in favor of **Moraine MCP**, which uses a pull-based recall model (`search_sessions`, `file_attention`) instead of a push-based injection model.

**Entity Mapping: Context & Law Enforcement**
```mermaid
graph TD
    subgraph "Workspace Files"
        AgentsMD["AGENTS.md"]
        ConstitutionJSON[".codewhale/constitution.json"]
        RulesDir[".codewhale/rules/"]
    end

    subgraph "Context Management"
        ProjectContext_S[("ProjectContext (struct)")]
        Cache_M["ProjectContextCache"]
        PromptSourceMap_S["PromptSourceMap (struct)"]
    end

    subgraph "Code Entities"
        load_project_context_f["load_project_context_with_parents()"]
        build_context_report_f["build_context_report(app)"]
        compute_cache_key_f["compute_cache_key(workspace, home)"]
    end

    AgentsMD -->|Loaded by| load_project_context_f
    RulesDir -->|Loaded by| load_project_context_f
    load_project_context_f -->|Populates| ProjectContext_S
    ConstitutionJSON -->|Provides Rules| ProjectContext_S
    ProjectContext_S -->|Cached via| compute_cache_key_f
    compute_cache_key_f -->|Used by| Cache_M
    ProjectContext_S -->|Reported in| build_context_report_f
    build_context_report_f -->|Produces| PromptSourceMap_S
```
Sources: [crates/tui/src/lsp/mod.rs:1-34](), [crates/tui/src/lsp/registry.rs:15-27]()

For details on project bootstrapping and the mention system, see **[Working Set & Project Context (#9.2)]**.

---

# Page: LSP Diagnostics Integration

# LSP Diagnostics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine/lsp_hooks.rs](crates/tui/src/core/engine/lsp_hooks.rs)
- [crates/tui/src/lsp/client.rs](crates/tui/src/lsp/client.rs)
- [crates/tui/src/lsp/diagnostics.rs](crates/tui/src/lsp/diagnostics.rs)
- [crates/tui/src/lsp/mod.rs](crates/tui/src/lsp/mod.rs)
- [crates/tui/src/lsp/registry.rs](crates/tui/src/lsp/registry.rs)
- [crates/tui/src/tools/apply_patch.rs](crates/tui/src/tools/apply_patch.rs)
- [crates/tui/src/tools/file.rs](crates/tui/src/tools/file.rs)
- [crates/tui/src/tools/file_search.rs](crates/tui/src/tools/file_search.rs)
- [crates/tui/src/tools/fim.rs](crates/tui/src/tools/fim.rs)
- [crates/tui/src/tools/project.rs](crates/tui/src/tools/project.rs)
- [crates/tui/src/tools/search.rs](crates/tui/src/tools/search.rs)

</details>



The LSP (Language Server Protocol) integration in CodeWhale provides real-time feedback to the agent regarding the quality and correctness of its edits. By capturing compiler errors, linter warnings, and type-checking failures immediately after a file modification, CodeWhale can inject these diagnostics back into the conversation as synthetic user messages, allowing the agent to self-correct without human intervention.

## Architecture Overview

The LSP subsystem is managed by the `LspManager`, which orchestrates multiple language server instances over JSON-RPC. It is integrated into the `Engine` via a post-edit hook pipeline that triggers after successful tool executions.

### Data Flow Diagram: Post-Edit Diagnostic Injection

The following diagram illustrates how a file edit (e.g., via `write_file` or `apply_patch`) triggers the LSP pipeline and results in a diagnostic message being sent to the LLM.

```mermaid
sequenceDiagram
    participant "Engine" as "Engine"
    participant "lsp_hooks.rs" as "lsp_hooks.rs"
    participant "LspManager" as "LspManager"
    participant "StdioLspTransport" as "StdioLspTransport"
    participant "LanguageServer" as "Language Server"

    "Engine"->>"Engine": "execute_tool('write_file')"
    "Engine"->>"lsp_hooks.rs": "run_post_edit_lsp_hook('write_file', input)"
    "lsp_hooks.rs"->>"lsp_hooks.rs": "edited_paths_for_tool()"
    "lsp_hooks.rs"->>"LspManager": "diagnostics_for(path, seq)"
    "LspManager"->>"StdioLspTransport": "diagnostics_for(path, text, wait)"
    "StdioLspTransport"-->>"LanguageServer": "textDocument/didOpen or didChange"
    "LanguageServer"-->>"StdioLspTransport": "textDocument/publishDiagnostics"
    "StdioLspTransport"-->>"LspManager": "Vec<Diagnostic>"
    "LspManager"-->>"lsp_hooks.rs": "DiagnosticBlock"
    "lsp_hooks.rs"->>"Engine": "push to pending_lsp_blocks"
    "Engine"->>"lsp_hooks.rs": "flush_pending_lsp_diagnostics()"
    "lsp_hooks.rs"->>"Engine": "add_session_message(synthetic_user_msg)"
```
Sources: [crates/tui/src/core/engine/lsp_hooks.rs:40-70](), [crates/tui/src/core/engine/lsp_hooks.rs:91-115](), [crates/tui/src/lsp/mod.rs:173-190](), [crates/tui/src/lsp/client.rs:52-57]()

## Key Components

### LspManager
The central coordinator for LSP services [crates/tui/src/lsp/mod.rs:127-143](). It maintains a registry of active language servers and maps file extensions to the appropriate server (e.g., `.rs` to `rust-analyzer`) [crates/tui/src/lsp/registry.rs:74-92](). It handles the lifecycle of the `StdioLspTransport` and manages the timeout logic for diagnostic collection. It exposes `diagnostics_for` to the engine [crates/tui/src/core/engine/lsp_hooks.rs:68-72]().

### StdioLspTransport
Implements the JSON-RPC protocol over standard I/O [crates/tui/src/lsp/client.rs:67-91](). It handles the framing of messages (`Content-Length` headers) and asynchronous message routing via a dedicated `writer_task`, `reader_task`, and `dispatcher_task` [crates/tui/src/lsp/client.rs:127-147](). It ensures that `publishDiagnostics` notifications from the server are captured and associated with the relevant file URI.

### Supported Language Servers
CodeWhale includes built-in configurations for the following servers:
*   **Rust**: `rust-analyzer` [crates/tui/src/lsp/registry.rs:100-100]()
*   **Go**: `gopls` [crates/tui/src/lsp/registry.rs:101-101]()
*   **Python**: `pyright-langserver` [crates/tui/src/lsp/registry.rs:102-102]()
*   **TypeScript/JS**: `typescript-language-server` [crates/tui/src/lsp/registry.rs:103-105]()
*   **Java**: `jdtls` [crates/tui/src/lsp/registry.rs:106-106]()
*   **PHP**: `intelephense` [crates/tui/src/lsp/registry.rs:107-107]()
*   **Vue**: `vue-language-server` [crates/tui/src/lsp/registry.rs:108-108]()
*   **C/C++**: `clangd` [crates/tui/src/lsp/registry.rs:109-109]()

Sources: [crates/tui/src/lsp/registry.rs:98-112](), [crates/tui/src/lsp/mod.rs:110-122]()

## The Post-Edit Pipeline (`lsp_hooks`)

The integration is implemented as a "hook" that runs after specific tools complete successfully.

### 1. Path Extraction
The function `edited_paths_for_tool` identifies which files were touched [crates/tui/src/core/engine/lsp_hooks.rs:18-38](). It currently supports:
*   `edit_file` and `write_file`: Extracts the `path` argument directly from the tool input [crates/tui/src/core/engine/lsp_hooks.rs:20-26]().
*   `apply_patch`: Uses `preflight_apply_patch` to determine all files affected by a multi-hunk unified diff [crates/tui/src/core/engine/lsp_hooks.rs:27-35]().

### 2. Diagnostic Retrieval
The `Engine` calls `run_post_edit_lsp_hook`, which requests diagnostics for the absolute paths of edited files [crates/tui/src/core/engine/lsp_hooks.rs:47-73](). These diagnostics are stored in a temporary buffer `pending_lsp_blocks`. Failure is silent by design to ensure a missing or crashing LSP server never blocks the agent [crates/tui/src/core/engine/lsp_hooks.rs:44-46]().

### 3. Synthetic Message Injection
Before the next turn begins, the `Engine` calls `flush_pending_lsp_diagnostics`. This drains the pending blocks and renders them into a single `Message` using `add_session_message` [crates/tui/src/core/engine/lsp_hooks.rs:91-106](). This message uses the standard `text` content block shape so the model sees the diagnostics on its next request [crates/tui/src/core/engine/lsp_hooks.rs:88-90]().

## Diagnostic Rendering and Severity

Diagnostics are rendered into a format optimized for LLM consumption via `render_blocks` [crates/tui/src/lsp/diagnostics.rs:123-132](). The renderer produces a compact XML-like block:

```text
<diagnostics file="crates/tui/src/foo.rs">
  ERROR [12:8] missing semicolon
</diagnostics>
```
Sources: [crates/tui/src/lsp/diagnostics.rs:8-12]()

### Severity Mapping
LSP severity codes are mapped to uppercase labels [crates/tui/src/lsp/diagnostics.rs:46-53]():

| LSP Severity | Rendering Label | Significance |
| :--- | :--- | :--- |
| `1` | `ERROR` | Critical failure; the agent must fix this. |
| `2` | `WARNING` | Potential bug or code smell. |
| `3` | `INFO` | General information. |
| `4` | `HINT` | Minor stylistic suggestions. |

Sources: [crates/tui/src/lsp/diagnostics.rs:22-42]()

## Code-to-System Mapping

This diagram maps the internal Rust structures to the conceptual "Code Entity Space" of the LSP integration.

```mermaid
classDiagram
    class Engine {
        +pending_lsp_blocks: Vec~DiagnosticBlock~
        +turn_counter: usize
        +run_post_edit_lsp_hook(tool_name, tool_input)
        +flush_pending_lsp_diagnostics()
    }
    class LspManager {
        +transports: AsyncMutex~HashMap~
        +diagnostics_for(path, seq)
        +config() LspConfig
    }
    class StdioLspTransport {
        +tx_outbound: mpsc::Sender
        +diagnostics_rx: AsyncMutex
        +spawn(command, args, language_id, workspace)
    }
    class Language {
        <<enumeration>>
        Rust
        Python
        Go
        TypeScript
        +language_id() str
    }

    "Engine" --> "LspManager" : "requests diagnostics"
    "LspManager" --> "StdioLspTransport" : "owns transport"
    "LspManager" ..> "Language" : "detects via registry"
    "StdioLspTransport" ..> "LanguageServer" : "spawns process"
```
Sources: [crates/tui/src/lsp/mod.rs:127-143](), [crates/tui/src/lsp/client.rs:67-91](), [crates/tui/src/lsp/registry.rs:15-27](), [crates/tui/src/core/engine/lsp_hooks.rs:40-116]()

## Configuration

The `[lsp]` table in `config.toml` controls behavior, allowing users to enable/disable the feature, set polling timeouts, and define custom servers for unsupported extensions [crates/tui/src/lsp/mod.rs:70-92]().

| Key | Default | Description |
| :--- | :--- | :--- |
| `enabled` | `true` | Master switch for LSP integration. |
| `poll_after_edit_ms` | `5000` | Max time to wait for server response. |
| `max_diagnostics_per_file` | `20` | Truncation limit for diagnostics. |
| `include_warnings` | `false` | Whether to include non-error diagnostics. |

Sources: [crates/tui/src/lsp/mod.rs:94-105]()

---

# Page: Working Set & Project Context

# Working Set & Project Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codewhale/constitution.json](.codewhale/constitution.json)
- [crates/tui/src/context_report.rs](crates/tui/src/context_report.rs)
- [crates/tui/src/memory.rs](crates/tui/src/memory.rs)
- [crates/tui/src/project_context.rs](crates/tui/src/project_context.rs)
- [crates/tui/src/project_context_cache.rs](crates/tui/src/project_context_cache.rs)
- [crates/tui/src/prompts/memory_guidance.md](crates/tui/src/prompts/memory_guidance.md)
- [crates/tui/src/session_manager.rs](crates/tui/src/session_manager.rs)
- [crates/tui/src/tui/command_palette.rs](crates/tui/src/tui/command_palette.rs)
- [crates/tui/src/tui/file_mention.rs](crates/tui/src/tui/file_mention.rs)
- [crates/tui/src/tui/file_picker.rs](crates/tui/src/tui/file_picker.rs)
- [crates/tui/src/tui/file_picker_relevance.rs](crates/tui/src/tui/file_picker_relevance.rs)
- [crates/tui/src/tui/keybindings.rs](crates/tui/src/tui/keybindings.rs)
- [crates/tui/src/tui/session_picker.rs](crates/tui/src/tui/session_picker.rs)
- [crates/tui/src/tui/theme_picker.rs](crates/tui/src/tui/theme_picker.rs)
- [crates/tui/src/tui/views/help.rs](crates/tui/src/tui/views/help.rs)
- [crates/tui/src/working_set.rs](crates/tui/src/working_set.rs)
- [docs/KEYBINDINGS.md](docs/KEYBINDINGS.md)

</details>



CodeWhale manages project-specific intelligence through two primary mechanisms: the **Working Set**, which tracks active files and session-specific relevance, and **Project Context**, which aggregates static documentation and instructions from the repository hierarchy to guide the AI agent's behavior.

## Working Set & File Mentions

The `Workspace` struct in `codewhale-tui` is responsible for tracking "high-signal" files that the assistant should prioritize. This system powers `@`-mentions, the fuzzy file picker, and context injection into the system prompt.

### Workspace Resolution & Indexing
The `Workspace` struct handles the resolution of raw paths into absolute paths using a three-pass strategy:
1.  **Workspace Root**: Check relative to the project root [crates/tui/src/working_set.rs:119-122]().
2.  **CWD**: Check relative to the current working directory [crates/tui/src/working_set.rs:124-129]().
3.  **Fuzzy Fallback**: Search the `file_index` (a lazy `OnceLock<HashMap<String, Vec<PathBuf>>>`) [crates/tui/src/working_set.rs:131-133]().

The `file_index` is built by walking the workspace while honoring `.gitignore` rules. It explicitly indexes AI-tool directories like `.codewhale`, `.cursor`, `.claude`, and `.agents` [crates/tui/src/working_set.rs:177-181](). To keep first-turn latency bounded, discovery is truncated at `FILE_INDEX_MAX_ENTRIES` (20,000) [crates/tui/src/working_set.rs:150-162]().

### File Frecency & Ranking
To ensure the most relevant files appear first in autocompletion, CodeWhale implements a **Frecency** (Frequency + Recency) system.
-   **Tracking**: Every `@`-mention is recorded with a timestamp and count.
-   **Ranking**: The `find_file_mention_completions` function re-orders candidate lists based on these scores using `rerank_by_frecency` [crates/tui/src/tui/file_mention.rs:150-153]().

### File Picker (Ctrl+P)
The `FilePickerView` provides a modal UI for selecting files. It ranks candidates based on three session signals defined in `FilePickerRelevance` [crates/tui/src/tui/file_picker.rs:53-58]():
-   **Modified (M)**: Files with changes in Git, harvested via `modified_workspace_paths`.
-   **Mentioned (@)**: Files previously referenced in the current session [crates/tui/src/tui/file_picker.rs:108-112]().
-   **Tool (T)**: Files touched by recent tool calls [crates/tui/src/tui/file_picker.rs:113]().

**Entity Relationship: Working Set Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message with '@main.rs'"]
        Mention["@mention Completion (Tab)"]
        FilePickerTrigger["Ctrl+P (File Picker)"]
    end

    subgraph "Code Entity Space"
        Workspace["Workspace (crates/tui/src/working_set.rs)"]
        FilePickerView["FilePickerView (crates/tui/src/tui/file_picker.rs)"]
        FileIndex["file_index (OnceLock)"]
        FilePickerRelevance["FilePickerRelevance (crates/tui/src/tui/file_picker.rs)"]
        MentionCompletion["find_file_mention_completions (crates/tui/src/tui/file_mention.rs)"]
        Frecency["rerank_by_frecency (crates/tui/src/tui/file_mention.rs)"]
    end

    UserMsg -->|Contains @-mention| Workspace.resolve["Workspace::resolve"]
    Mention -->|Triggers| MentionCompletion
    MentionCompletion -->|Ranks via| Frecency
    MentionCompletion -->|Uses| Workspace.completions["Workspace::completions"]
    FilePickerTrigger -->|Opens| FilePickerView.new_with_relevance_and_depth["FilePickerView::new_with_relevance_and_depth"]
    FilePickerView -->|Uses| FilePickerRelevance.boost_for["boost_for"]
    Workspace.resolve -->|Queries| FileIndex
    FileIndex -->|Built by| Workspace.build_file_index["Workspace::build_file_index"]
```
Sources: [crates/tui/src/working_set.rs:110-146](), [crates/tui/src/tui/file_picker.rs:141-162](), [crates/tui/src/tui/file_mention.rs:145-153]()

---

## Project Context Loading

Project context provides the AI with repository-specific knowledge. CodeWhale traverses the directory tree to collect relevant instructions.

### Instruction Discovery Priority
CodeWhale searches for the following files in descending order of priority [crates/tui/src/project_context.rs:34-40]():
1.  `AGENTS.md`: The canonical cross-agent instruction file.
2.  `.claude/instructions.md`: Claude compatibility.
3.  `CLAUDE.md`: Claude compatibility.
4.  `.codewhale/instructions.md`: Native hidden instructions.
5.  `.deepseek/instructions.md`: Legacy hidden instructions.

`WHALE.md` is now deprecated; CodeWhale reports a migration warning but ignores its content [crates/tui/src/project_context.rs:28-33]().

### Repository Constitution
Distinct from prose instructions, the `.codewhale/constitution.json` file defines the project's authority policy. The `constitution_block` is rendered as a higher-authority block in the system prompt [crates/tui/src/project_context.rs:162-164]().

### Context Report
The `context_report.rs` module generates a diagnostic prompt source map to help users understand context pressure. It categorizes sources into `SourceKind` variants like `Constitution`, `ProjectContext`, and `ConversationHistory` [crates/tui/src/context_report.rs:131-150]().

**Data Flow: Context Assembly**
```mermaid
graph TD
    subgraph "Project Structure"
        GitRoot[".git root"]
        ConstitutionJSON[".codewhale/constitution.json"]
        AgentsMD["AGENTS.md"]
        RulesDir[".codewhale/rules/*.md"]
    end

    subgraph "Code Entities"
        ProjectContext["ProjectContext (crates/tui/src/project_context.rs)"]
        PromptSourceMap["PromptSourceMap (crates/tui/src/context_report.rs)"]
        SourceEntry["SourceEntry (crates/tui/src/context_report.rs)"]
    end

    GitRoot -->|Search for| AgentsMD
    GitRoot -->|Search for| RulesDir
    GitRoot -->|Search for| ConstitutionJSON
    
    AgentsMD -->|load_project_context| ProjectContext
    RulesDir -->|load_rules| ProjectContext
    ConstitutionJSON -->|load_constitution| ProjectContext
    
    ProjectContext -->|Injected into| PromptSourceMap
    PromptSourceMap -->|Contains| SourceEntry
    
    PromptSourceMap -->|Source for| SystemPrompt["Final System Prompt"]
```
Sources: [crates/tui/src/project_context.rs:34-47](), [crates/tui/src/context_report.rs:131-150]()

---

## Session & Project Management

### Session Persistence
The `SessionMetadata` struct tracks session-level information including the `workspace` path, `model`, `message_count`, and `total_tokens` [crates/tui/src/session_manager.rs:103-141](). This metadata is used by the `SessionPickerView` to filter sessions by workspace scope, ensuring users only see relevant history for their current project [crates/tui/src/tui/session_picker.rs:122-130]().

### Context Limits & Safety
To prevent context window exhaustion and maintain performance, loading is subject to several caps:
-   **Max Context Size**: 100KB for instructions [crates/tui/src/project_context.rs:81]().
-   **Rules Directory Cap**: Maximum of 50 files per rules directory [crates/tui/src/project_context.rs:85]().
-   **Rules Block Cap**: 500KB total for the assembled rules block [crates/tui/src/project_context.rs:92]().
-   **Pack Limits**: Maximum of 220 entries and 60 source files during project packing [crates/tui/src/project_context.rs:94-95]().

Sources: [crates/tui/src/project_context.rs:80-97](), [crates/tui/src/session_manager.rs:103-141](), [crates/tui/src/tui/session_picker.rs:122-130]()

---

# Page: Infrastructure, CI/CD & Deployment

# Infrastructure, CI/CD & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-tag.yml](.github/workflows/auto-tag.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/INSTALL.md](docs/INSTALL.md)

</details>



This page provides a high-level overview of the CodeWhale build, release, and deployment infrastructure. The project utilizes a multi-platform strategy targeting Linux (x86_64, ARM64, Android), macOS, and Windows, with distribution via GitHub Releases, crates.io, and npm.

## CI/CD Architecture

CodeWhale's CI/CD is primarily driven by GitHub Actions, supplemented by a CNB (Cloud Native Build) mirror for heavy Linux workloads. The pipeline ensures consistency across the workspace through strict parity gates and automated versioning checks.

### Workflow Integration

The CI/CD system is divided into several functional areas:
*   **Validation Gates**: The `ci.yml` workflow runs on every push and PR to `main`, performing linting, workspace-wide testing, and version drift checks [`.github/workflows/ci.yml:1-142`](). It uses a `Change detection` job to optimize runner usage by skipping heavy tests for documentation-only changes [`.github/workflows/ci.yml:24-128`]().
*   **Release Automation**: The `release.yml` workflow handles multi-platform binary builds and GitHub Release drafting when a version tag is pushed [`.github/workflows/release.yml:1-114`](). It enforces protocol and state schema consistency via `parity_protocol` and `parity_state` tests before building [`.github/workflows/release.yml:72-75`]().
*   **Version Management**: `auto-tag.yml` reads the workspace version from the root `Cargo.toml` and allows manual creation of matching `vX.Y.Z` tags to anchor a release [`.github/workflows/auto-tag.yml:44-58`]().
*   **Drift Checks**: Specialized scripts like `check-provider-registry.py` are integrated into CI to ensure the provider registry remains accurate [`.github/workflows/ci.yml:86-87`]().
*   **Nightly Builds**: The `nightly.yml` workflow generates development artifacts for all supported platforms daily, using a faster profile without fat LTO to keep the artifact stream fresh [`.github/workflows/nightly.yml:101-106`]().

For a deep dive into specific workflow logic and triggers, see **[CI/CD Workflows](#10.1)**.

### Build and Release Entity Mapping

The following diagram maps the logical release components to their corresponding code entities and scripts.

**Diagram: Release Infrastructure Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "ReleaseProcess"["Release Process"]
        "VersionConsistency"["Version Consistency"]
        "PlatformMatrix"["Platform Matrix"]
    end

    subgraph "CodeEntitySpace"
        S1["scripts/release/publish-crates.sh"]
        S2["scripts/release/check-versions.sh"]
        S3["scripts/release/npm-wrapper-smoke.js"]
        W1[".github/workflows/release.yml"]
        W2[".github/workflows/auto-tag.yml"]
    end

    "ReleaseProcess" --> S1
    "ReleaseProcess" --> W1
    "VersionConsistency" --> S2
    "VersionConsistency" --> W2
    "PlatformMatrix" --> W1
    "PlatformMatrix" --> S3
```
Sources: [`.github/workflows/release.yml:123-180`](), [`.github/workflows/auto-tag.yml:44-58`](), [`.github/workflows/ci.yml:86-89`]().

## Release Process & Versioning

CodeWhale follows a strict "Shared Workspace Version" model where all crates in the workspace inherit their version from the root `Cargo.toml`.

### Canonical Release Order
Crate publishing to crates.io is an idempotent process performed in a specific dependency order. The sequence ensures that low-level libraries like `codewhale-protocol` are available before entrypoints like `codewhale-cli`.

The `publish-crates.sh` script automates this sequence, verifying that each crate appears on crates.io before proceeding to the next dependent crate. Before tagging, the `check-versions.sh` script verifies that there is no drift between the Rust workspace, `npm/codewhale/package.json`, and the `Cargo.lock` file [`.github/workflows/auto-tag.yml:75-82`]().

For the full step-by-step guide, see **[Release Process & Versioning](#10.2)**.

## Deployment & Packaging

CodeWhale supports several packaging formats to ensure ease of installation across diverse environments.

### Packaging Formats
*   **npm Wrapper**: A Node.js launcher that downloads matching native binaries for the user's platform, verifies them against a manifest, and installs `codewhale`, `codew`, and `codewhale-tui` [`docs/INSTALL.md:17-20`]().
*   **Static Binaries**: Linux x64 release assets are static `musl` builds with no glibc dependency, ensuring compatibility across Ubuntu, Debian, and Alpine [`docs/INSTALL.md:54-57`]().
*   **Android/Termux**: Specific archives are built for Android's Bionic libc (target `aarch64-linux-android`), as standard Linux ARM64 binaries are often incompatible with Termux [`docs/INSTALL.md:99-104`](), [`.github/workflows/release.yml:152-159`]().
*   **Nix**: The repository includes a Nix flake and `package.nix` for reproducible builds and development environments.

### System-Level Deployment
For persistent runtime instances, the project supports `systemd` service units suitable for deployment on cloud providers like Tencent Lighthouse. This is particularly relevant for the messaging bridges that connect to a local `codewhale serve` instance.

**Diagram: Deployment Flow to Code Entities**
```mermaid
graph LR
    subgraph "DeploymentTargets"
        "NPMUser"["NPM User"]
        "DockerCloud"["Docker/Cloud"]
        "RustCargo"["Rust/Cargo"]
        "TermuxUser"["Termux/Android"]
    end

    subgraph "CodeEntities"
        NPM["npm/codewhale/package.json"]
        DOCKER["Dockerfile"]
        CI_BUILD[".github/workflows/release.yml"]
        INSTALL_SH["web/public/install.sh"]
    end

    "NPMUser" --> NPM
    "DockerCloud" --> DOCKER
    "RustCargo" --> CI_BUILD
    "TermuxUser" --> INSTALL_SH
```
Sources: [`docs/INSTALL.md:120-129`](), [`.github/workflows/release.yml:152-159`](), [`.github/workflows/ci.yml:86-89`]().

For details on containerization and cloud deployment, see **[Docker, Nix & Deployment](#10.3)**.

## Infrastructure Health & Drift
The infrastructure includes specialized scripts to prevent "documentation rot" and version inconsistency.

| Script | Purpose |
| :--- | :--- |
| `check-versions.sh` | Validates consistency between Cargo, NPM, and Lockfile [`.github/workflows/ci.yml:138-139`]() |
| `check-ohos-deps.sh` | Ensures the OpenHarmony target graph remains clean of unsupported crates [`.github/workflows/ci.yml:140-141`]() |
| `npm-wrapper-smoke.js` | Cross-platform harness for verifying the npm launcher [`.github/workflows/ci.yml:86-89`]() |
| `check-provider-registry.py` | Drift check for LLM provider capabilities and endpoints [`.github/workflows/ci.yml:86-89`]() |

Sources: [`.github/workflows/ci.yml:85-142`](), [`.github/workflows/release.yml:55-77`]().

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/auto-close-harvested.yml](.github/workflows/auto-close-harvested.yml)
- [.github/workflows/auto-tag.yml](.github/workflows/auto-tag.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/issue-gate.yml](.github/workflows/issue-gate.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/spam-lockdown.yml](.github/workflows/spam-lockdown.yml)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/secrets/Cargo.toml](crates/secrets/Cargo.toml)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [scripts/check-provider-registry.py](scripts/check-provider-registry.py)
- [scripts/tencent-lighthouse/bootstrap-ubuntu.sh](scripts/tencent-lighthouse/bootstrap-ubuntu.sh)
- [web/lib/check-facts.test.ts](web/lib/check-facts.test.ts)
- [web/lib/facts-drift.ts](web/lib/facts-drift.ts)
- [web/scripts/check-facts.mjs](web/scripts/check-facts.mjs)
- [web/scripts/facts-lib.mjs](web/scripts/facts-lib.mjs)

</details>



The CodeWhale project utilizes a multi-layered CI/CD infrastructure spanning GitHub Actions and CNB (Tencent Cloud) to handle global distribution, platform-specific builds, and community contribution management.

### Workflow Architecture Overview

The system is designed to handle high-performance Rust builds across three major operating systems (Linux, macOS, Windows) and multiple CPU architectures (x86_64, ARM64). Due to the resource-intensive nature of Rust compilation, "heavy" Linux gates are offloaded to CNB runners for first-party branches, while GitHub Actions maintains the canonical release matrix for macOS and Windows.

#### Data Flow: Code to Artifacts
The following diagram illustrates the lifecycle of a commit from a PR to a published release.

**Workflow Execution & Artifact Flow**
```mermaid
graph TD
    subgraph "Contribution_Phase"
        [PR] --> [pr_gate_yml]
        [pr_gate_yml] -- "check APPROVED_CONTRIBUTORS" --> [PR_Validation]
    end

    subgraph "Validation_Phase_ci_yml"
        [PR_Validation] --> [check_versions_sh]
        [check_versions_sh] --> [check_provider_registry_py]
        [check_provider_registry_py] --> [Cross_Platform_Tests]
        [Cross_Platform_Tests] --> [npm_wrapper_smoke_js]
    end

    subgraph "Release_Phase_release_yml"
        [v_Tag_Push] --> [parity_protocol]
        [v_Tag_Push] --> [parity_state]
        [parity_protocol] --> [Multi_Platform_Build]
        [parity_state] --> [Multi_Platform_Build]
        [Multi_Platform_Build] --> [GHR_GitHub_Release_Assets]
    end

    subgraph "Mirroring_sync_cnb_yml"
        [v_Tag_Push] --> [Sync_to_CNB]
        [Sync_to_CNB] --> [cnb_yml_Pipeline]
        [cnb_yml_Pipeline] --> [CNB_Release_Linux_x64]
    end

    [PR_Validation] -.-> [auto_close_harvested_yml]
    [auto_close_harvested_yml] -.-> [PR]
```
Sources: [.github/workflows/ci.yml:1-115](), [.github/workflows/release.yml:1-105](), [.github/workflows/sync-cnb.yml:1-35](), [.github/workflows/pr-gate.yml:1-30]()

---

### Core Workflows

#### 1. CI Gate (`ci.yml`)
The primary gate for all incoming changes. It ensures code quality and functional correctness across the workspace.
*   **Change Detection:** Uses a `changes` job to detect if "heavy" Rust CI is required based on file paths (ignoring docs and templates) [.github/workflows/ci.yml:24-89]().
*   **Version Drift:** Runs `scripts/release/check-versions.sh` to ensure all 15 crates in the workspace and the `package.json` are in sync [.github/workflows/ci.yml:129-142]().
*   **Mobile Runtime Smoke:** Executes `scripts/mobile-smoke.sh` to exercise the `codewhale-tui serve --mobile` HTTP/SSE stack [.github/workflows/ci.yml:100-109]().
*   **Cross-Platform Testing:** Runs `cargo test --workspace` on `ubuntu-latest`. It specifically checks `codewhale-protocol` and `codewhale-state` parity [.github/workflows/ci.yml:226-235]().

#### 2. Release & Distribution (`release.yml`)
Triggered by tags matching `v*` or manual dispatch. This workflow handles the production of production-ready binaries.
*   **Parity Checks:** Before building, it runs specific parity tests: `parity_protocol` for schema consistency and `parity_state` for persistence compatibility [.github/workflows/release.yml:72-75]().
*   **Build Matrix:** Targets include `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-gnu`, `aarch64-linux-android`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, and `x86_64-pc-windows-msvc` [.github/workflows/release.yml:132-186]().
*   **Artifacts:** Produces `codewhale` (CLI), `codew` (shim), and `codewhale-tui` (TUI) binaries for all platforms [.github/workflows/release.yml:136-186]().

#### 3. CNB Mirror & Linux Pipeline (`sync-cnb.yml` / `.cnb.yml`)
Maintains a one-way mirror at `cnb.cool/codewhale.net/codewhale` for users in network-restricted environments [.github/workflows/sync-cnb.yml:3-5]().
*   **Sync Logic:** Uses a `cnb-sync` concurrency group to prevent race conditions during back-to-back pushes [.github/workflows/sync-cnb.yml:41-43]().
*   **Linux Native Builds:** The `.cnb.yml` pipeline specifically handles static `x86_64-unknown-linux-musl` builds, providing a China-friendly fallback for binary downloads via a `git:release` type stage [.cnb.yml:111-187]().

Sources: [.github/workflows/ci.yml:1-125](), [.github/workflows/release.yml:1-188](), [.github/workflows/sync-cnb.yml:1-126](), [.cnb.yml:1-187]()

---

### Contribution Management

CodeWhale uses an automated "Contribution Gate" to manage external issues and PRs.

#### Gating Mechanism
*   **`pr-gate.yml`:** Checks if the author is a `MEMBER`, `COLLABORATOR`, or listed in `.github/APPROVED_CONTRIBUTORS` [.github/workflows/pr-gate.yml:25-38]().
*   **Approval Workflow:** Maintainers can approve a contributor by commenting `/lgtm`. This triggers `approve-contributor.yml`, which handles the allowlist addition.
*   **Harvesting:** If a maintainer manually incorporates code, the `auto-close-harvested.yml` workflow detects the "Harvested from PR #N" string in commit messages and closes the PR with credit [CONTRIBUTING.md:93-110]().
*   **Auto-Tagging:** The `auto-tag.yml` helper creates `vX.Y.Z` tags from the `Cargo.toml` version, which then triggers the `release.yml` pipeline [.github/workflows/auto-tag.yml:44-58]().

**Contributor Approval Data Flow**
```mermaid
sequenceDiagram
    participant C as [Contributor]
    participant M as [Maintainer]
    participant GA as [GitHub_Actions]
    participant AL as [APPROVED_CONTRIBUTORS]

    C->>GA: Opens PR
    GA->>GA: [pr_gate_yml] checks AL
    GA-->>C: Comment: "Contribution gate active"
    M->>GA: Comment "/lgtm"
    GA->>GA: [approve_contributor_yml]
    GA->>AL: Add Contributor login
    Note over C, AL: Contributor is now on the allowlist
```
Sources: [.github/APPROVED_CONTRIBUTORS:1-65](), [CONTRIBUTING.md:73-125](), [.github/workflows/pr-gate.yml:1-111]()

---

### Maintenance & Drift Detection

#### Nightly Builds
The `nightly.yml` workflow provides pre-release binaries for testing the latest `main` branch across all supported platforms [.github/workflows/nightly.yml:1-12](). 
*   **Build Profile:** Uses `release-nightly-no-lto` (skipping fat LTO) to keep build times manageable for a daily cadence [.github/workflows/nightly.yml:101-106]().
*   **Retention:** Artifacts are retained for 14 days [.github/workflows/nightly.yml:154-159]().

#### Drift Check Scripts
The project uses specialized scripts to ensure documentation and website facts do not drift from the source code.
*   **`check-provider-registry.py`:** Validates that `docs/PROVIDERS.md` matches the actual `ProviderKind` enum and `provider!` macro definitions in the `codewhale-config` crate [scripts/check-provider-registry.py:1-13]().
*   **`facts-drift.ts`:** A runtime version of the drift check used by the website to fetch source-of-truth files (like `config.rs`) and re-derive `RepoFacts` [web/lib/facts-drift.ts:1-13](). It specifically maps `ApiProvider` variants to display labels [web/lib/facts-drift.ts:70-111]().

#### Platform Support Matrix
The project maintains a detailed support matrix for binaries, ensuring `musl` (static) builds for Linux x64 to eliminate `glibc` dependencies [docs/INSTALL.md:30-41]().

| Platform | Architecture | GitHub release asset |
| :--- | :--- | :--- |
| Linux | x64 (static musl) | `codewhale-linux-x64` |
| Linux | arm64 (glibc) | `codewhale-linux-arm64` |
| Android | arm64 (Bionic) | `codewhale-android-arm64.tar.gz` |
| macOS | arm64 (M-series) | `codewhale-macos-arm64` |

Sources: [.github/workflows/nightly.yml:1-160](), [docs/INSTALL.md:23-62](), [.github/workflows/auto-tag.yml:1-130](), [scripts/check-provider-registry.py:22-32](), [web/lib/facts-drift.ts:1-111]()

---

# Page: Release Process & Versioning

# Release Process & Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [crates/app-server/src/chat_completions.rs](crates/app-server/src/chat_completions.rs)
- [crates/cli/src/update.rs](crates/cli/src/update.rs)
- [crates/release/Cargo.toml](crates/release/Cargo.toml)
- [crates/release/src/lib.rs](crates/release/src/lib.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/tests/parity_tools.rs](crates/tools/tests/parity_tools.rs)
- [crates/tui/src/skills/install.rs](crates/tui/src/skills/install.rs)
- [crates/tui/src/tls.rs](crates/tui/src/tls.rs)
- [crates/tui/src/tui/clipboard.rs](crates/tui/src/tui/clipboard.rs)
- [docs/CLASSROOM_INSTALL.md](docs/CLASSROOM_INSTALL.md)
- [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md)
- [docs/RELEASE_RUNBOOK.md](docs/RELEASE_RUNBOOK.md)
- [npm/codewhale/scripts/artifacts.js](npm/codewhale/scripts/artifacts.js)
- [npm/codewhale/scripts/preflight-glibc.js](npm/codewhale/scripts/preflight-glibc.js)
- [npm/codewhale/test/artifacts.test.js](npm/codewhale/test/artifacts.test.js)
- [npm/codewhale/test/install.test.js](npm/codewhale/test/install.test.js)
- [scripts/catalog_models_dev.py](scripts/catalog_models_dev.py)
- [scripts/catalog_models_dev_test.py](scripts/catalog_models_dev_test.py)
- [scripts/installer/codewhale.nsi](scripts/installer/codewhale.nsi)
- [scripts/release/check-published.sh](scripts/release/check-published.sh)
- [scripts/release/check-versions.sh](scripts/release/check-versions.sh)
- [scripts/release/crates.sh](scripts/release/crates.sh)
- [scripts/release/generate-release-body.sh](scripts/release/generate-release-body.sh)
- [scripts/release/install.bat](scripts/release/install.bat)
- [scripts/release/install.sh](scripts/release/install.sh)
- [scripts/release/prepare-local-release-assets.js](scripts/release/prepare-local-release-assets.js)
- [scripts/release/prepare-release.sh](scripts/release/prepare-release.sh)
- [scripts/release/publish-crates.sh](scripts/release/publish-crates.sh)

</details>



The CodeWhale release process is a multi-stage workflow involving version synchronization across Rust and npm ecosystems, automated binary builds, and manual publishing steps. This page details the runbook, scripts, and verification mechanisms used to ship CodeWhale.

## Release Overview & Runbook

CodeWhale releases are driven by a shared workspace version defined in the root `Cargo.toml`. The process ensures that all crates, the GitHub release assets, and the npm wrapper remain in lockstep.

### Version Coordination
- **Rust Crates**: All crates in the workspace inherit their version from the root `Cargo.toml` using `version.workspace = true` [scripts/release/check-versions.sh:6-7](), [scripts/release/check-versions.sh:27-33]().
- **npm Wrapper**: The version in `npm/codewhale/package.json` must match the workspace version [docs/RELEASE_RUNBOOK.md:33-34]().
- **Binary Pinning**: The npm wrapper uses `codewhaleBinaryVersion` in `package.json` to specify which GitHub release binaries to download [docs/RELEASE_RUNBOOK.md:35-35]().

### Preflight Checks
Before a release is tagged, developers run several scripts to ensure consistency:
1. `check-versions.sh`: Validates that no crate has a literal version, the npm version matches the workspace, internal dependency pins are correct, and changelog entries are dated [scripts/release/check-versions.sh:1-20](), [scripts/release/check-versions.sh:73-93]().
2. `publish-crates.sh dry-run`: Performs a full dry-run of the crate publishing sequence [docs/RELEASE_RUNBOOK.md:81-81]().
3. `npm-wrapper-smoke.js`: A cross-platform harness that packs the npm wrapper, installs it in a temporary directory, and verifies the binary dispatcher path [docs/RELEASE_RUNBOOK.md:107-108]().

### Release Flow Diagram

Title: CodeWhale Release Lifecycle
```mermaid
graph TD
    subgraph "1. Preparation"
        A["Bump Version (Cargo.toml)"] --> B["./scripts/release/check-versions.sh"]
        B --> C["npm/codewhale/package.json update"]
    end

    subgraph "2. Tagging & Build"
        C --> D["Push to main"]
        D --> E["auto-tag.yml (creates vX.Y.Z)"]
        E --> F["release.yml (GitHub Actions)"]
        F --> G["Build 8 Binaries + Checksums"]
    end

    subgraph "3. Distribution (Manual)"
        G --> H["./scripts/release/publish-crates.sh publish"]
        H --> I["npm publish (with 2FA)"]
    end

    subgraph "4. Verification"
        I --> J["./scripts/release/check-published.sh"]
    end
```
Sources: [docs/RELEASE_RUNBOOK.md:41-82](), [scripts/release/check-versions.sh:1-21](), [docs/RELEASE_CHECKLIST.md:14-35]()

---

## Versioning Enforcement (`check-versions.sh`)

The `check-versions.sh` script is the primary gatekeeper for version consistency, running in CI on every PR [scripts/release/check-versions.sh:2-3]().

| Check | Logic | Source |
| :--- | :--- | :--- |
| **Workspace Inheritance** | Greps `crates/*/Cargo.toml` for literal `version =` strings. | [scripts/release/check-versions.sh:27-33]() |
| **npm Sync** | Compares root `Cargo.toml` version against `npm/codewhale/package.json`. | [scripts/release/check-versions.sh:35-41]() |
| **Path Dep Pins** | Ensures internal `codewhale-*` path dependency versions match `${workspace_version}`. | [scripts/release/check-versions.sh:55-64]() |
| **Changelog** | Verifies `CHANGELOG.md` has a dated entry and compare link for the version. | [scripts/release/check-versions.sh:73-99]() |
| **Legacy Protection** | Ensures `npm/deepseek-tui` remains private and deprecated. | [scripts/release/check-versions.sh:42-53]() |
| **Security Guard** | Checks `SECURITY.md` for correct contact email `hmbown@gmail.com`. | [scripts/release/check-versions.sh:143-152]() |
| **Web Facts Sync** | Derives `web/lib/facts.generated.ts` and ensures version matches. | [scripts/release/check-versions.sh:157-164]() |

Sources: [scripts/release/check-versions.sh:1-170]()

---

## Crate Publishing (`publish-crates.sh`)

Crate publishing to crates.io is a **manual** process. Operators run scripts from a workstation with `cargo login` configured [docs/RELEASE_RUNBOOK.md:168-171]().

### Publishing Order
The `release_crates` array in `scripts/release/crates.sh` defines the strict dependency order required for successful crates.io resolution [scripts/release/crates.sh:4-20]():
1. `codewhale-build-support`
2. `codewhale-mcp`
3. `codewhale-protocol`
4. `codewhale-release`
5. `codewhale-secrets`
6. `codewhale-state`
7. `codewhale-workflow`
8. `codewhale-workflow-js`
9. `codewhale-execpolicy`
10. `codewhale-hooks`
11. `codewhale-tools`
12. `codewhale-config`
13. `codewhale-agent`
14. `codewhale-tui`
15. `codewhale-core`
16. `codewhale-app-server`
17. `codewhale-cli`

Sources: [scripts/release/crates.sh:4-22](), [docs/RELEASE_RUNBOOK.md:11-28]()

---

## npm Wrapper & Artifact Verification

The npm package (`codewhale`) is a wrapper that downloads platform-specific binaries during installation.

### Artifact Resolution (`artifacts.js`)
The `detectBinaryNames()` function maps `os.platform()` and `os.arch()` to the release asset matrix defined in `ASSET_MATRIX` [npm/codewhale/scripts/artifacts.js:29-58](). It handles special cases like `openharmony` (mapped to Linux) [npm/codewhale/scripts/artifacts.js:25-27]().

Title: npm Artifact Resolution Data Flow
```mermaid
graph TD
    subgraph "Input Space (OS)"
        PLAT["os.platform()"]
        ARCH["os.arch()"]
    end

    subgraph "Logic (artifacts.js)"
        DETECT["detectBinaryNames()"]
        MATRIX["ASSET_MATRIX"]
        ALIAS["PLATFORM_ALIASES"]
    end

    subgraph "Output Space (Release Assets)"
        CLI["codewhale-linux-x64"]
        TUI["codewhale-tui-linux-x64"]
        CODEW["codew-linux-x64"]
    end

    PLAT --> ALIAS
    ALIAS --> DETECT
    ARCH --> DETECT
    MATRIX --> DETECT
    DETECT --> CLI
    DETECT --> TUI
    DETECT --> CODEW
```
Sources: [npm/codewhale/scripts/artifacts.js:6-58]()

### Verification Scripts
- **`check-published.sh`**: Proves the release is visible in both npm and crates.io registries [docs/RELEASE_RUNBOOK.md:130-131]().
- **`npm-wrapper-smoke.js`**: Cross-platform smoke harness that checks the dispatcher-to-TUI path (`codewhale doctor --help`) and the direct TUI entrypoint [docs/RELEASE_RUNBOOK.md:99-108]().
- **`prepare-local-release-assets.js`**: Regenerates local asset directories with a full asset matrix fixture for testing the downloader locally [docs/RELEASE_RUNBOOK.md:113-117]().

Sources: [docs/RELEASE_RUNBOOK.md:99-131](), [npm/codewhale/scripts/artifacts.js:140-150]()

---

## Self-Update Mechanism (`update.rs`)

The `codewhale update` command allows users to update the binary directly without npm or Cargo.

### Update Workflow
1. **Metadata Fetch**: Fetches latest release metadata using `fetch_latest_release` [crates/cli/src/update.rs:79-81]().
2. **Checksum Verification**: Downloads `codewhale-artifacts-sha256.txt` (defined as `CHECKSUM_MANIFEST_ASSET`), parses it, and verifies the downloaded binary bytes [crates/cli/src/update.rs:97-116](), [crates/cli/src/update.rs:145-156]().
3. **Atomic Replacement**: Uses `replace_verified_downloads` to swap the running executable with the new version [crates/cli/src/update.rs:169-172]().

Sources: [crates/cli/src/update.rs:1-177](), [crates/release/src/lib.rs:10-10]()

---

## Legacy Transition: deepseek-tui

CodeWhale was rebranded from `deepseek-tui`. Starting with v0.8.41, binary shims and environment variable aliases were provided to facilitate migration.

### Rebrand Protection
- **npm Shim**: The `deepseek-tui` package on npm must stay private to prevent accidental republishing [scripts/release/check-versions.sh:42-48]().
- **Environment Variables**: Legacy aliases like `DEEPSEEK_TUI_RELEASE_BASE_URL` and `DEEPSEEK_RELEASE_BASE_URL` are still supported for asset downloads [crates/release/src/lib.rs:26-30](), [npm/codewhale/scripts/artifacts.js:95-101]().
- **Update Pinning**: The updater supports `DEEPSEEK_TUI_VERSION` and `DEEPSEEK_VERSION` as pins [crates/release/src/lib.rs:35-40]().

Title: Rebrand Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        OLD_NAME["Legacy Name (deepseek-tui)"]
        NEW_NAME["New Name (codewhale)"]
        ENV_VAR["Legacy Env Vars"]
    end

    subgraph "Code Entity Space"
        PRIVATE["package.json: private=true"]
        C_VER["check-versions.sh"]
        ARTIFACTS["artifacts.js: releaseBaseUrl()"]
        LIB_RELEASE["crates/release/src/lib.rs"]
    end

    OLD_NAME --> PRIVATE
    PRIVATE --> C_VER
    NEW_NAME --> C_VER
    ENV_VAR --> ARTIFACTS
    ENV_VAR --> LIB_RELEASE
```
Sources: [scripts/release/check-versions.sh:42-53](), [npm/codewhale/scripts/artifacts.js:95-112](), [crates/release/src/lib.rs:26-40]()

---

# Page: Docker, Nix & Deployment

# Docker, Nix & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cnb.yml](.cnb.yml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [.github/workflows/sync-cnb.yml](.github/workflows/sync-cnb.yml)
- [Dockerfile](Dockerfile)
- [crates/secrets/Cargo.toml](crates/secrets/Cargo.toml)
- [docs/CNB_MIRROR.md](docs/CNB_MIRROR.md)
- [docs/DOCKER.md](docs/DOCKER.md)
- [docs/examples/Dockerfile.toolbox](docs/examples/Dockerfile.toolbox)
- [docs/examples/compose.toolbox.yml](docs/examples/compose.toolbox.yml)
- [scripts/tencent-lighthouse/bootstrap-ubuntu.sh](scripts/tencent-lighthouse/bootstrap-ubuntu.sh)

</details>



This page details the containerization, reproducible build infrastructure, and remote deployment strategies for CodeWhale. The system supports a variety of environments, ranging from local Docker-based sandboxes to "always-on" remote agent hosts on Tencent Cloud Lighthouse or VPS instances.

## Docker Infrastructure

CodeWhale provides a multi-arch Linux image (`amd64` and `arm64`) that packages the canonical `codewhale` and `codewhale-tui` binaries [Dockerfile:2-9]().

### Image Strategy

The project maintains two distinct Docker tiers:
1.  **Runtime Image**: A minimal, secure environment based on `debian:bookworm-slim` [Dockerfile:68-75](). It runs as a non-root `codewhale` user (UID 1000) [Dockerfile:76-84]() and is designed to operate against mounted workspaces rather than mutating the container filesystem [docs/DOCKER.md:41-49]().
2.  **Toolbox Image**: An opt-in configuration for users who require `sudo` privileges, compiler toolchains, or package managers (Node, Python, etc.) inside the container [docs/DOCKER.md:55-62](). The repository includes `docs/examples/Dockerfile.toolbox` and a corresponding `compose.toolbox.yml` for this purpose [docs/DOCKER.md:57-59](), [docs/examples/compose.toolbox.yml:1-12]().

### Build Pipeline

The `Dockerfile` utilizes a multi-stage build process to ensure a small final footprint while supporting cross-compilation via `TARGETPLATFORM` translation to Rust target triples [Dockerfile:45-49](). It uses `cargo build --release --locked` to ensure reproducible builds from the committed lockfile [Dockerfile:56-62]().

| Stage | Purpose | Key Entities |
| :--- | :--- | :--- |
| **Builder** | Compiles Rust crates for the target architecture. | `rust:1.88-slim-bookworm`, `cargo build --release --locked` [Dockerfile:18-67]() |
| **Runtime** | Provides a clean execution environment. | `debian:bookworm-slim`, `codewhale` user [Dockerfile:68-88]() |

**Diagram: Docker Runtime Context**
The diagram below illustrates how the container interacts with the host filesystem and environment variables.

Title: "Docker Runtime Context"
```mermaid
graph TD
    subgraph "HostSystem" ["Host System"]
        ENV["DEEPSEEK_API_KEY"]
        VOL["codewhale-home (Volume)"]
        DIR["Project Directory ($PWD)"]
    end

    subgraph "CodeWhaleContainer" ["CodeWhale Container"]
        BIN["/usr/local/bin/codewhale"]
        STATE["/home/codewhale/.codewhale"]
        WORK["/workspace"]
    end

    ENV -- "Passed at Runtime" --> BIN
    VOL -- "Persistent State" --> STATE
    DIR -- "Bind Mount" --> WORK
```

Sources: [Dockerfile:1-95](), [docs/DOCKER.md:1-215](), [docs/examples/compose.toolbox.yml:1-41](), [docs/examples/Dockerfile.toolbox:1-30]()

## Nix & Reproducible Builds

While the codebase is primarily Rust-centric, it utilizes Nix-like philosophies for deterministic environments. The CI pipeline verifies build consistency using `cargo check --workspace --locked` to ensure the `Cargo.lock` is respected [ .cnb.yml:27]().

### Devcontainer Configuration
For VS Code users, a `.devcontainer/devcontainer.json` is provided which uses the project `Dockerfile` and attaches the `rust-analyzer` and `vscode-lldb` extensions for a consistent development experience [ .devcontainer/devcontainer.json:1-15](). It automatically binds the local `~/.codewhale` directory to the container to persist sessions [ .devcontainer/devcontainer.json:25-27]().

Sources: [ .devcontainer/devcontainer.json:1-34](), [ .cnb.yml:20-34]()

## Remote Deployment (Tencent Lighthouse & VPS)

CodeWhale supports a "Remote-First" architecture optimized for cloud providers like Tencent Cloud Lighthouse to provide an always-on agent workbench accessible via mobile bridges (Feishu/Lark or Telegram) [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:86-110]().

### System Architecture
The deployment consists of three primary layers:
1.  **Source Layer**: Mirrors from GitHub to `cnb.cool` for high-speed access in mainland China [docs/CNB_MIRROR.md:1-9]().
2.  **Runtime Layer**: The `codewhale-runtime.service` (configured via `runtime.env`) running the core engine [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:73-84]().
3.  **Bridge Layer**: Node.js-based bridges (e.g., `feishu-bridge`) that translate chat app messages into CodeWhale API calls via `CODEWHALE_RUNTIME_TOKEN` authentication [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:86-107]().

**Diagram: Remote Deployment Code Entities**
The diagram below maps deployment services to their respective code entrypoints and configuration files.

Title: "Remote Deployment Code Entities"
```mermaid
graph LR
    subgraph "systemdServices" ["systemd Services"]
        R_SVC["codewhale-runtime.service"]
        B_SVC["codewhale-feishu-bridge.service"]
    end

    subgraph "CodeEntities" ["Code Entities"]
        R_BIN["codewhale serve --http"]
        B_NODE["node integrations/feishu-bridge"]
    end

    subgraph "Configuration" ["Configuration"]
        R_ENV["/etc/codewhale/runtime.env"]
        B_ENV["/etc/codewhale/feishu-bridge.env"]
    end

    R_SVC -- "ExecStart" --> R_BIN
    B_SVC -- "ExecStart" --> B_NODE
    R_BIN -- "Reads" --> R_ENV
    B_NODE -- "Reads" --> B_ENV
    B_NODE -- "HTTP API" --> R_BIN
```

### Deployment Automation
Deployment is managed through specialized scripts:
*   **`bootstrap-ubuntu.sh`**: A one-shot bootstrap for fresh Tencent Lighthouse nodes. It installs system dependencies (`libdbus-1-dev`, `nodejs`, `pkg-config`), creates the `codewhale` user, and initializes environment templates in `/etc/codewhale/` [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:19-53]().
*   **CNB Mirroring**: A GitHub Action `sync-cnb.yml` ensures that every push to `main` and every `v*` tag is mirrored to `cnb.cool` [ .github/workflows/sync-cnb.yml:1-35]().
*   **CNB Build Pipeline**: The `.cnb.yml` file defines a pipeline that builds static Linux x64 release assets using `x86_64-unknown-linux-musl` when a tag is pushed [ .cnb.yml:115-136]().
*   **Bridge Setup**: Bridges are installed into `/opt/codewhale` and managed via `npm install` [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:46-49]().

### Security Model
*   **API Isolation**: The runtime API typically binds to `127.0.0.1:7878` by default [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:76]().
*   **Secret Management**: Secrets are stored in `/etc/codewhale/*.env` with `0640` permissions (root:codewhale) [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:83-109](). In Linux environments (excluding MUSL/OHOS), the `codewhale-secrets` crate leverages the `keyring` crate with `linux-native-sync-persistent` features for secure storage [crates/secrets/Cargo.toml:23-24]().
*   **Network Security**: The bootstrap script enables `ufw` and allows only `OpenSSH` by default [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:112-113]().

Sources: [docs/CNB_MIRROR.md:1-51](), [scripts/tencent-lighthouse/bootstrap-ubuntu.sh:1-132](), [ .github/workflows/sync-cnb.yml:1-126](), [ .cnb.yml:1-187](), [crates/secrets/Cargo.toml:1-27]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/tui/ocean.rs](crates/tui/src/tui/ocean.rs)
- [crates/tui/tests/qa_pty.rs](crates/tui/tests/qa_pty.rs)
- [crates/tui/tests/release_runtime_qa.rs](crates/tui/tests/release_runtime_qa.rs)
- [crates/tui/tests/support/qa_harness/README.md](crates/tui/tests/support/qa_harness/README.md)
- [crates/tui/tests/support/qa_harness/frame.rs](crates/tui/tests/support/qa_harness/frame.rs)
- [crates/tui/tests/support/qa_harness/harness.rs](crates/tui/tests/support/qa_harness/harness.rs)
- [crates/tui/tests/support/qa_harness/keys.rs](crates/tui/tests/support/qa_harness/keys.rs)
- [crates/tui/tests/support/qa_harness/mod.rs](crates/tui/tests/support/qa_harness/mod.rs)
- [crates/tui/tests/support/qa_harness/pty.rs](crates/tui/tests/support/qa_harness/pty.rs)

</details>



The CodeWhale testing strategy is designed to ensure stability across a complex, multi-crate workspace that involves asynchronous event loops, terminal UI rendering, and external LLM provider integrations. The suite spans from low-level unit tests for the core engine to high-level, end-to-end integration tests that drive a real pseudo-terminal (PTY).

### Testing Taxonomy

Testing is categorized into three primary layers:

1.  **Unit Tests**: Located within individual crates, these focus on isolated logic such as configuration resolution, tool registration, and state transitions. For example, `ocean.rs` contains unit tests for terminal color ramp calculations [crates/tui/src/tui/ocean.rs:186-216]().
2.  **Parity Tests**: Specialized tests ensuring that schemas and data structures remain consistent across crate boundaries, specifically between the core logic and the protocol/state definitions (e.g., `parity_state.rs`, `parity_tools.rs`).
3.  **Integration Tests (QA PTY Harness)**: Located in `crates/tui/tests/qa_pty.rs` [crates/tui/tests/qa_pty.rs:1-11](), these tests boot the full `codewhale-tui` binary in a "sealed" environment to verify user-facing behaviors like UI rendering and input handling.
4.  **Release Runtime QA**: Extended integration tests in `release_runtime_qa.rs` [crates/tui/tests/release_runtime_qa.rs:1-6]() that cover multi-worker fanout, cancellation, and loopback `wiremock` provider scenarios [crates/tui/tests/release_runtime_qa.rs:139-160]().

### Code Entity Mapping: Test Infrastructure

The following diagram illustrates how the testing infrastructure relates to the codebase entities.

**Test Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Unit Testing"]
        B["PTY Integration Testing"]
        C["Schema Parity"]
        D["LLM Client Mocking"]
        F["TUI Rendering Logic"]
        G["Runtime QA"]
    end

    subgraph "Code Entity Space"
        A --> E_Tests["engine/tests.rs"]
        B --> QaHarness["Harness (harness.rs)"]
        B --> PtySession["PtySession (pty.rs)"]
        C --> ParityCrates["parity_state.rs / parity_tools.rs"]
        D --> MockLlmClient["MockLlmClient (mock.rs)"]
        F --> OceanTests["ocean.rs (tests)"]
        G --> ReleaseQA["release_runtime_qa.rs"]
    end

    E_Tests --> Engine["Engine Struct"]
    QaHarness --> TuiBin["codewhale-tui Binary"]
    PtySession --> Vt100["vt100::Parser (frame.rs)"]
    MockLlmClient --> LlmClientTrait["LlmClient Trait"]
    ReleaseQA --> WireMock["wiremock::MockServer"]
    OceanTests --> OceanRamp["OceanRamp Struct"]
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/pty.rs:19-27](), [crates/tui/tests/support/qa_harness/frame.rs:9-12](), [crates/tui/tests/qa_pty.rs:50-50](), [crates/tui/tests/release_runtime_qa.rs:139-151](), [crates/tui/src/tui/ocean.rs:186-193]()

---

### QA PTY Harness & Integration Tests

The integration test suite utilizes a custom harness to simulate a real user environment. This is critical for testing the `ratatui`-based interface and the `crossterm` input pipeline.

*   **`Harness`**: The primary entry point for driving integration tests. It manages a `PtySession` and a `Frame` buffer [crates/tui/tests/support/qa_harness/harness.rs:16-20]().
*   **Sealed Workspaces**: Tests use `make_sealed_workspace` to ensure that the binary cannot access the developer's real `$HOME` or config directory [crates/tui/tests/support/qa_harness/harness.rs:79-82]().
*   **Frame Capture**: The harness uses `vt100::Parser` to translate raw ANSI byte streams from the PTY into a queryable `Frame` object [crates/tui/tests/support/qa_harness/frame.rs:1-12]().
*   **Key Injection**: The `keys.rs` module provides helpers for simulating raw terminal input, including `key::enter()` [crates/tui/tests/support/qa_harness/keys.rs:14-16]() and `paste::bracketed()` [crates/tui/tests/support/qa_harness/keys.rs:28-32]().

For details on PTY simulation, key injection, and running full scenarios, see **[QA PTY Harness & Integration Tests](#11.1)**.

Sources: [crates/tui/tests/qa_pty.rs:1-9](), [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/frame.rs:1-12](), [crates/tui/tests/support/qa_harness/keys.rs:8-32]()

---

### Engine & Parity Tests

The `Engine` handles the core turn loop, and its tests ensure stability across streaming and non-streaming LLM interactions.

*   **Engine Unit Tests**: Verify behaviors such as tool-call round-trips and reasoning replay invariants.
*   **Parity Verification**: Parity tests ensure that data structures serialized into the `RuntimeThreadStore` remain compatible with the `codewhale-protocol` definitions used by external APIs.
*   **TUI Logic Testing**: Components like `OceanRamp` include unit tests to ensure visual treatments like the "Ombre" effect are perceptibly different at various depths [crates/tui/src/tui/ocean.rs:195-203]().

For details on the Engine test suite and cross-crate consistency checks, see **[Engine & Parity Tests](#11.2)**.

Sources: [crates/tui/src/tui/ocean.rs:186-216]()

---

### Test Execution Flow

The following diagram bridges the test execution process to the code entities responsible for each phase.

**Test Execution Pipeline**
```mermaid
sequenceDiagram
    participant T as Test Runner (cargo test)
    participant H as Harness (harness.rs)
    participant P as PtySession (pty.rs)
    participant B as codewhale-tui (Binary)
    participant F as Frame (frame.rs)
    participant W as WireMock (release_runtime_qa)

    T->>H: "spawn()"
    H->>P: "builder.spawn()"
    P->>B: "spawn_command(cmd)"
    B-->>P: "ANSI Byte Stream"
    P->>H: "drain()"
    H->>F: "feed(bytes)"
    T->>F: "contains('Composer')"

    alt LLM Interaction (Release QA)
        B->>W: "POST /v1/chat/completions"
        W-->>B: "SSE Stream (text_sse)"
    end
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:84-118](), [crates/tui/tests/support/qa_harness/pty.rs:116-116](), [crates/tui/tests/support/qa_harness/frame.rs:22-28](), [crates/tui/tests/release_runtime_qa.rs:153-160]()

### Key Test Utilities

| Utility | File | Purpose |
| :--- | :--- | :--- |
| `Harness` | `harness.rs` | Composes `PtySession` and `Frame` to drive TUI integration tests [crates/tui/tests/support/qa_harness/harness.rs:16-20](). |
| `PtySession` | `pty.rs` | Wraps `portable-pty` to drive the binary via a real terminal [crates/tui/tests/support/qa_harness/pty.rs:19-27](). |
| `Frame` | `frame.rs` | Parses PTY output using `vt100::Parser` to allow text assertions [crates/tui/tests/support/qa_harness/frame.rs:9-12](). |
| `MockServer` | `wiremock` | Used in `release_runtime_qa.rs` to mock HTTP LLM provider endpoints [crates/tui/tests/release_runtime_qa.rs:139-151](). |
| `SealedWorkspace`| `harness.rs` | Provides a temporary directory for `$HOME` and workspace to isolate tests [crates/tui/tests/support/qa_harness/harness.rs:79-82](). |

Sources: [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/pty.rs:19-27](), [crates/tui/tests/support/qa_harness/frame.rs:9-12](), [crates/tui/tests/release_runtime_qa.rs:139-151]()

---

# Page: QA PTY Harness & Integration Tests

# QA PTY Harness & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/llm_client/mock.rs](crates/tui/src/llm_client/mock.rs)
- [crates/tui/src/tui/ocean.rs](crates/tui/src/tui/ocean.rs)
- [crates/tui/tests/README.md](crates/tui/tests/README.md)
- [crates/tui/tests/eval_smoke_acceptance.rs](crates/tui/tests/eval_smoke_acceptance.rs)
- [crates/tui/tests/features/eval_smoke.feature](crates/tui/tests/features/eval_smoke.feature)
- [crates/tui/tests/fixtures/.gitkeep](crates/tui/tests/fixtures/.gitkeep)
- [crates/tui/tests/integration_mock_llm.rs](crates/tui/tests/integration_mock_llm.rs)
- [crates/tui/tests/qa_pty.rs](crates/tui/tests/qa_pty.rs)
- [crates/tui/tests/reasoning_content_replayed_after_tool_call.rs](crates/tui/tests/reasoning_content_replayed_after_tool_call.rs)
- [crates/tui/tests/release_runtime_qa.rs](crates/tui/tests/release_runtime_qa.rs)
- [crates/tui/tests/support/llm_client.rs](crates/tui/tests/support/llm_client.rs)
- [crates/tui/tests/support/qa_harness/README.md](crates/tui/tests/support/qa_harness/README.md)
- [crates/tui/tests/support/qa_harness/frame.rs](crates/tui/tests/support/qa_harness/frame.rs)
- [crates/tui/tests/support/qa_harness/harness.rs](crates/tui/tests/support/qa_harness/harness.rs)
- [crates/tui/tests/support/qa_harness/keys.rs](crates/tui/tests/support/qa_harness/keys.rs)
- [crates/tui/tests/support/qa_harness/mod.rs](crates/tui/tests/support/qa_harness/mod.rs)
- [crates/tui/tests/support/qa_harness/pty.rs](crates/tui/tests/support/qa_harness/pty.rs)
- [docs/architecture/command-dispatch.md](docs/architecture/command-dispatch.md)
- [docs/architecture/pr-issue-evidence-prep.md](docs/architecture/pr-issue-evidence-prep.md)
- [scripts/sync-changelog.sh](scripts/sync-changelog.sh)

</details>



The CodeWhale integration testing strategy centers on the **QA PTY Harness**, a framework designed to drive the `codewhale-tui` binary through a real pseudo-terminal (PTY). This approach allows for end-to-end verification of interactive behaviors—such as terminal rendering, keybindings, and skill installation—that are otherwise difficult to test using standard unit tests or state-machine mocks [crates/tui/tests/support/qa_harness/README.md:9-13]().

## The QA Harness Architecture

The harness is composed of three primary layers: the PTY session management, the terminal frame parser, and the high-level test controller [crates/tui/tests/support/qa_harness/README.md:21-30]().

### 1. PtySession (The Driver)
The `PtySession` uses the `portable-pty` crate to spawn the CodeWhale binary in a native PTY [crates/tui/tests/support/qa_harness/pty.rs:1-5](). It manages a background reader thread that continuously drains the child's `stdout` into an in-memory buffer, preventing the PTY from blocking while the test thread performs assertions [crates/tui/tests/support/qa_harness/pty.rs:128-144](). It also handles environment management, ensuring `TERM` is set to `xterm-256color` so that `crossterm` enables necessary TUI capabilities [crates/tui/tests/support/qa_harness/pty.rs:114-117]().

### 2. Frame (The State)
The `Frame` struct wraps a `vt100::Parser` [crates/tui/tests/support/qa_harness/frame.rs:9-12](). As bytes are "pumped" from the `PtySession`, they are fed into the parser to reconstruct the current terminal screen state [crates/tui/tests/support/qa_harness/frame.rs:22-28](). This allows tests to query the screen for specific text, cursor positions, or row content [crates/tui/tests/support/qa_harness/frame.rs:45-79]().

### 3. Harness (The Interface)
The `Harness` struct provides the high-level API for test scripts [crates/tui/tests/support/qa_harness/harness.rs:16-20](). It supports waiting for specific UI states through polling predicates (`wait_for`), substring matching (`wait_for_text`), or settling periods (`wait_for_idle`) [crates/tui/tests/support/qa_harness/harness.rs:165-212]().

### PTY Test Data Flow
The following diagram illustrates how a test script interacts with the underlying binary through the harness.

**PTY Integration Test Flow**
```mermaid
graph TD
    subgraph "Test_Process"
        TS["Test_Script"]
        QH["Harness_struct"]
        FR["Frame_vt100_Parser"]
        PTY["PtySession_struct"]
    end

    subgraph "Child_Process"
        CW["codewhale-tui_Binary"]
    end

    TS -->|".send(keys::key::enter())"| QH
    QH -->|".write_bytes()"| PTY
    PTY -->|"/dev/pts_stdin"| CW
    CW -->|"/dev/pts_stdout"| PTY
    PTY -->|"Background_Reader_Thread"| QH
    QH -->|".feed(bytes)"| FR
    TS -->|".wait_for_text()"| QH
    QH -->|".contains()"| FR
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:122-155](), [crates/tui/tests/support/qa_harness/pty.rs:128-144](), [crates/tui/tests/support/qa_harness/frame.rs:22-28]()

## Sealed Workspaces and Environment

To ensure tests are hermetic and do not interfere with the developer's local configuration, the harness utilizes a "Sealed Workspace" pattern [crates/tui/tests/qa_pty.rs:3-6]().

*   **`make_sealed_workspace`**: Creates a temporary directory structure for `$HOME` and the project workspace [crates/tui/tests/qa_pty.rs:33-35]().
*   **Environment Isolation**: The `HarnessBuilder` explicitly sets `HOME`, `XDG_CONFIG_HOME`, and `USERPROFILE` to the sealed directory [crates/tui/tests/support/qa_harness/harness.rs:99-108]().
*   **API Mocking**: Tests provide a stub `DEEPSEEK_API_KEY` and force `DEEPSEEK_BASE_URL` to `http://127.0.0.1:1` to prevent any accidental external network calls [crates/tui/tests/qa_pty.rs:52-59]().

## Key Simulation and Injection

The `keys` module provides byte-sequence builders that match `crossterm`'s input-decoding expectations [crates/tui/tests/support/qa_harness/keys.rs:1-6]().

| Method | Sequence | Description |
| :--- | :--- | :--- |
| `key::enter()` | `\r` | Simulates the Enter key [crates/tui/tests/support/qa_harness/keys.rs:14-16](). |
| `key::ctrl('c')` | `0x03` | Simulates a SIGINT/Ctrl+C [crates/tui/tests/support/qa_harness/keys.rs:34-42](). |
| `paste::bracketed(s)` | `\x1b[200~... \x1b[201~` | Simulates high-speed clipboard paste [crates/tui/tests/support/qa_harness/keys.rs:67-72](). |
| `key::up()` | `\x1b[A` | ANSI escape sequence for the Up arrow [crates/tui/tests/support/qa_harness/keys.rs:44-46](). |

Sources: [crates/tui/tests/support/qa_harness/keys.rs:8-60]()

## Mock LLM Client Integration

For tests that do not require a full PTY but need to verify LLM interaction logic, the `MockLlmClient` is used [crates/tui/tests/integration_mock_llm.rs:1-5]().

*   **Trait-Level Mocking**: Mocks occur at the `LlmClient` trait boundary, not the HTTP layer [crates/tui/tests/integration_mock_llm.rs:63-64]().
*   **Canned Turns**: Tests load a queue of canned responses which are replayed to the engine [crates/tui/tests/integration_mock_llm.rs:164-186]().
*   **Reasoning Replay Validation**: The mock includes a `push_factory` method to assert that the runtime correctly replays `reasoning_content` (DeepSeek V4 thinking mode) during tool-calling rounds [crates/tui/tests/reasoning_content_replayed_after_tool_call.rs:79-132]().

**LLM Mock Data Flow**
```mermaid
graph TD
    subgraph "Engine_Process"
        ENG["Engine_engine.rs"]
        TH["handle_deepseek_turn_Loop"]
    end

    subgraph "Mock_Framework"
        MLC["MockLlmClient_struct"]
        CQ["Canned_Queue_VecDeque"]
        REQ["Captured_Requests_Vec"]
    end

    ENG -->|".create_message_stream()"| MLC
    MLC -->|Pop| CQ
    CQ -->|StreamEvent_variants| TH
    MLC -->|Store| REQ
    TH -->|Assert_Captured| REQ
```
Sources: [crates/tui/tests/integration_mock_llm.rs:164-186](), [crates/tui/tests/reasoning_content_replayed_after_tool_call.rs:79-132]()

## Integration Test Suites

### 1. QA PTY Scenarios (`qa_pty.rs`)
This file contains the primary end-to-end scenarios [crates/tui/tests/qa_pty.rs:1-6]():
*   **`smoke_boot_paints_composer`**: Verifies the TUI boots and renders the "Composer" panel [crates/tui/tests/qa_pty.rs:125-140]().
*   **`interactive_init_accepts_input_with_dispatcher_written_config`**: Regression test for startup configuration parsing, ensuring the TUI reaches the trust prompt even with complex dispatcher-written TOML [crates/tui/tests/qa_pty.rs:149-195]().
*   **`viewport_origin_stays_row_zero_after_failed_turn`**: Regression test for #1085, ensuring terminal origin/scroll-region state is correct after a failed turn [crates/tui/tests/qa_pty.rs:200-203]().

### 2. Mock LLM Tests (`integration_mock_llm.rs`)
These tests exercise the `LlmClient` trait surface directly to verify runtime patterns [crates/tui/tests/integration_mock_llm.rs:1-5]():
*   **Streaming turn loop**: Verifies events arrive in order and `MessageStop` terminates the stream [crates/tui/tests/integration_mock_llm.rs:164-186]().
*   **Reasoning replay**: Specifically tests that `reasoning_content` is preserved after a tool call round [crates/tui/tests/reasoning_content_replayed_after_tool_call.rs:79-132]().

### 3. Eval Smoke Tests (`eval_smoke_acceptance.rs`)
Gherkin-based acceptance tests verify the `eval` subcommand behavior [crates/tui/tests/eval_smoke_acceptance.rs:1-8]().
*   **Binary Load**: Confirms the compiled binary starts and runs evaluation logic [crates/tui/tests/eval_smoke_acceptance.rs:40-68]().
*   **JSON Reporting**: Validates that the `--json` output contains specific execution steps like `ExecShell` [crates/tui/tests/eval_smoke_acceptance.rs:105-136]().

### 4. Release Runtime QA (`release_runtime_qa.rs`)
Covers live TUI checks that unit tests cannot prove, such as multi-worker fanout liveness and cancellation [crates/tui/tests/release_runtime_qa.rs:1-6](). It uses `wiremock` to simulate loopback provider servers [crates/tui/tests/release_runtime_qa.rs:21-22]().

## System Entity Mapping

The following diagram maps logical test components to specific code entities.

**Test Entity Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        PTY_SIM["PTY_Simulation"]
        LLM_MOCK["LLM_Mocking"]
        UI_STATE["UI_State_Assertion"]
        KEY_INJECT["Key_Injection"]
        EVAL_TEST["Eval_Acceptance"]
    end

    subgraph "Code_Entity_Space"
        PTY_SIM --- PH["qa_harness::harness::Harness"]
        PH --- PS["qa_harness::PtySession"]
        LLM_MOCK --- MLC["MockLlmClient"]
        UI_STATE --- FR["qa_harness::Frame"]
        FR --- VT["vt100::Parser"]
        KEY_INJECT --- KB["qa_harness::keys::key"]
        EVAL_TEST --- ESW["EvalSmokeWorld"]
    end
```
Sources: [crates/tui/tests/support/qa_harness/harness.rs:16-20](), [crates/tui/tests/support/qa_harness/frame.rs:9-12](), [crates/tui/tests/support/qa_harness/keys.rs:8-12](), [crates/tui/tests/eval_smoke_acceptance.rs:27-32]()

## Running the Test Suite

Integration tests are gated by platform and require specific binary artifacts.

*   **Unix Only**: PTY tests are currently restricted to Unix systems due to ConPTY audit requirements [crates/tui/tests/qa_pty.rs:8-11]().
*   **Binaries**: PTY and Eval tests require the `codewhale-tui` binary to be compiled. Use `Harness::cargo_bin("codewhale-tui")` to resolve the path [crates/tui/tests/qa_pty.rs:49-50](), [crates/tui/tests/eval_smoke_acceptance.rs:179-194]().

```bash
# Run PTY integration tests
cargo test --test qa_pty

# Run Mock LLM integration tests
cargo test --test integration_mock_llm

# Run Gherkin Eval acceptance tests
cargo test --test eval_smoke_acceptance

# Run Release Runtime QA
cargo test --test release_runtime_qa
```
Sources: [crates/tui/tests/qa_pty.rs:11](), [crates/tui/tests/support/qa_harness/harness.rs:212-214](), [crates/tui/tests/eval_smoke_acceptance.rs:138-162]()

---

# Page: Engine & Parity Tests

# Engine & Parity Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/chat_completions.rs](crates/app-server/src/chat_completions.rs)
- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/cli/src/update.rs](crates/cli/src/update.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/execpolicy/src/lib.rs](crates/execpolicy/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/release/Cargo.toml](crates/release/Cargo.toml)
- [crates/release/src/lib.rs](crates/release/src/lib.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/tools/tests/parity_tools.rs](crates/tools/tests/parity_tools.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/skills/install.rs](crates/tui/src/skills/install.rs)
- [crates/tui/src/tls.rs](crates/tui/src/tls.rs)
- [crates/tui/src/tui/clipboard.rs](crates/tui/src/tui/clipboard.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)

</details>



This page details the unit and integration testing strategies for the CodeWhale core engine and the cross-crate parity tests. These tests ensure that the state machine driving the LLM interactions remains robust and that data schemas remain consistent as they flow through the workspace crates.

## Engine Unit Tests

The core engine logic is validated in `crates/tui/src/core/engine/tests.rs`. These tests cover the lifecycle of the `Engine` struct, sub-agent communication reliability, and the complex interaction between tool registration and configuration.

### Key Test Components

*   **Sub-agent Lifecycle Reliable Communication**: Tests verify that `MailboxMessage` variants (Started, Completed, Failed) are correctly classified as reliable or best-effort to ensure sub-agent state transitions are never lost [crates/tui/src/core/engine/tests.rs:22-68]().
*   **Mailbox Sampling**: Validates that best-effort telemetry events (like `ToolCallStarted`) are sampled per-agent using `subagent_mailbox_best_effort_send_permitted` to prevent busy child agents from flooding the UI while ensuring lifecycle events are never dropped [crates/tui/src/core/engine/tests.rs:71-123]().
*   **Structured State Capture**: Validates that when a sub-agent is forked, the parent's `StructuredState` (including checklist status, plan objectives, and working set summaries) is correctly captured via `StructuredState::capture` and formatted into a system block for the child agent [crates/tui/src/core/engine.rs:91-142]().
*   **Tool Catalog Filtering**: Ensures that the advertised tool catalog respects `allow` and `deny` gates via `filter_tool_catalog_for_gates`, preventing the model from seeing tools that the execution policy would block [crates/tui/src/core/engine/tests.rs:202-217]().

### Engine Control Mapping
The following diagram maps the natural language concept of "Engine Control" to the specific code entities used in testing the turn loop and state management.

**Engine Control Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        "ForkSubagent"["Fork Sub-agent"]
        "TurnInitialization"["Turn Initialization"]
        "ToolApproval"["Tool Approval"]
        "UserSteering"["User Steering"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        "EngineNew"["spawn_engine()"]
        "ApproveTool"["Op::ApproveToolCall"]
        "SteerTurn"["EngineHandle::steer()"]
        "SendMessage"["Op::SendMessage"]
    end

    "ForkSubagent" -.-> "EngineNew"
    "TurnInitialization" -.-> "SendMessage"
    "ToolApproval" -.-> "ApproveTool"
    "UserSteering" -.-> "SteerTurn"
```
Sources: [crates/tui/src/core/engine.rs:62-75](), [crates/tui/src/core/ops.rs:82-124](), [crates/tui/src/core/ops.rs:154-154]()

---

## Turn Loop & Runtime Tests

The engine's turn loop, extracted into `crates/tui/src/core/engine/turn_loop.rs`, implements the primary state machine for LLM interactions, including tool planning and execution [crates/tui/src/core/engine/turn_loop.rs:1-6]().

### Execution Safeguards
*   **Tool Approval**: The engine determines if a tool requires explicit user permission using `registered_tool_approval_required`, which checks both the tool's requirement level and whether it is a non-bypassable tool like `rlm_eval` [crates/tui/src/core/engine/turn_loop.rs:32-44](), [crates/tui/src/core/engine/turn_loop.rs:192-194]().
*   **Error Degradation Hints**: If tool calls fail consecutively (exceeding `TOOL_ERROR_DEGRADATION_THRESHOLD`), the engine generates a runtime hint to the model to suggest alternate tools or narrowing the request [crates/tui/src/core/engine/turn_loop.rs:46-79]().
*   **Context Trimming**: When emergency trimming is required to fit the context window, the engine follows a policy of keeping at least `MIN_RECENT_MESSAGES_TO_KEEP` [crates/tui/src/core/engine/context.rs:82-83]().

### Runtime Thread Management
The `RuntimeThreadManager` manages the persistence of these turns to disk in `crates/tui/src/runtime_threads.rs`.
*   **Schema Versioning**: Every record includes a `schema_version` (currently `CURRENT_RUNTIME_SCHEMA_VERSION`). A reader on a newer session version is designed to fail closed to prevent silent mis-replays [crates/tui/src/runtime_threads.rs:130-132]().
*   **Compaction Summaries**: The runtime manages the insertion of auto-generated conversation summaries into the system prompt using `merge_summary_into_prompt`, wrapping them in sentinel delimiters for idempotency [crates/tui/src/runtime_threads.rs:61-78]().

**Runtime Data Persistence Flow**
```mermaid
flowchart TD
    "A"["Engine Event (TurnComplete)"] --> "B"["RuntimeThreadManager"]
    "B" --> "C"["TurnRecord (JSON)"]
    "B" --> "D"["TurnItemRecord (JSON)"]
    "C" --> "E"["threads/{id}/turns/{turn_id}.json"]
    "D" --> "F"["threads/{id}/items/{item_id}.json"]
    "G"["Schema Version Guard"] --> "B"
    "H"["Validated ID Check"] --> "B"
```
Sources: [crates/tui/src/runtime_threads.rs:101-116](), [crates/tui/src/runtime_threads.rs:130-132](), [crates/tui/src/runtime_threads.rs:196-208]()

---

## Parity Tests

Parity tests verify that data structures can be serialized and deserialized across crate boundaries without loss of information or schema drift.

### State Parity (`parity_state.rs`)
Validates the persistence and metadata structures in `codewhale-state`.
*   **Thread Metadata**: Verifies that `ThreadMetadata` fields like `model_provider`, `source`, and `status` (re-exported from `codewhale-protocol`) are correctly handled [crates/state/src/lib.rs:26-96]().
*   **Message Branching**: Ensures that the `MessageRecord` tree structure, maintained via `parent_entry_id`, is preserved [crates/state/src/lib.rs:116-131]().

### Tool Parity (`parity_tools.rs`)
Focuses on the `ToolCall` and `ToolRegistry` structures in `codewhale-tools`.
*   **Catalog Head Stability**: The engine maintains an invariant that the head of the tool catalog (non-deferred tools) must remain byte-identical across mode toggles to preserve prefix cache stability [crates/tui/src/core/engine/tool_catalog.rs:193-196]().
*   **Deferred Loading**: Tests verify `should_default_defer_tool` logic, which ensures that only a subset of native tools (like `read_file`, `exec_shell`) are loaded by default while others are deferred to save context [crates/tui/src/core/engine/tool_catalog.rs:144-157]().

### Protocol Parity (`parity_protocol.rs`)
Ensures that communication structures like `AppRequest`, `ThreadRequest`, and `PromptRequest` remain synchronized between the `app-server` and the `core` runtime [crates/app-server/src/lib.rs:20-23]().

---

## App Server & Integration Tests

The `app-server` serves as the canonical local runtime API, and its stability is verified via smoke tests.

### API Contract Verification
*   **Method Drift Protection**: The method set for the JSON-RPC stdio transport is pinned by a drift test to ensure SDK and local integration clients can rely on it [docs/RUNTIME_API.md:79-81]().
*   **Health Probes**: Both HTTP and stdio health probes use the legacy service name `deepseek-app-server` to maintain compatibility with existing infrastructure [crates/app-server/src/lib.rs:56-57]().

### Smoke Testing
The `scripts/release/app-server-smoke.sh` script performs pre-release checks, including:
*   **Stdio Probe**: A health and capabilities probe that runs against a throwaway config [docs/RUNTIME_API.md:112-113]().
*   **Provider Matrix**: Discovers configured providers and executes cheap sentinel models to verify connectivity without leaking secrets [docs/RUNTIME_API.md:113-128]().

### Runtime API Mapping
This diagram bridges the external API concepts to the internal structures managed by the `app-server`.

**Runtime API Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        "ThreadAccess"["Thread Access"]
        "HealthCheck"["Health Check"]
        "ToolExecution"["Tool Execution"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        "ThreadRoute"["ThreadRequest"]
        "HealthMethod"["legacy_deepseek_compat::SERVICE_NAME"]
        "ToolRequest"["ToolCallRequest"]
    end

    "ThreadAccess" --- "ThreadRoute"
    "HealthCheck" --- "HealthMethod"
    "ToolExecution" --- "ToolRequest"
```
Sources: [crates/app-server/src/lib.rs:20-23](), [crates/app-server/src/lib.rs:57-57](), [crates/app-server/src/lib.rs:132-136]()

**Sources:**
*   `crates/tui/src/core/engine/tests.rs`
*   `crates/tui/src/core/engine.rs`
*   `crates/tui/src/core/engine/turn_loop.rs`
*   `crates/tui/src/runtime_threads.rs`
*   `crates/tui/src/core/engine/tool_catalog.rs`
*   `crates/tui/src/core/engine/context.rs`
*   `crates/app-server/src/lib.rs`
*   `docs/RUNTIME_API.md`
*   `crates/state/src/lib.rs`
*   `crates/tui/src/core/ops.rs`

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/AUTHOR_MAP](.github/AUTHOR_MAP)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/auto-close-harvested.yml](.github/workflows/auto-close-harvested.yml)
- [.github/workflows/issue-gate.yml](.github/workflows/issue-gate.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/spam-lockdown.yml](.github/workflows/spam-lockdown.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/CONTRIBUTORS.md](docs/CONTRIBUTORS.md)
- [docs/DOGFOOD_v0.8.67_CURSOR_RESULTS.md](docs/DOGFOOD_v0.8.67_CURSOR_RESULTS.md)

</details>



This guide outlines the technical requirements and community workflows for contributing to CodeWhale. The project maintains high standards for code quality and security while employing a "harvest" model to ensure contributor efforts are credited even when manual intervention is required for landing.

## Prerequisites

To develop CodeWhale, the following toolchain is required:

*   **Rust 1.88+**: The project utilizes features from the **Edition 2024** release [CONTRIBUTING.md:7-9]().
*   **Cargo**: Standard Rust package manager [CONTRIBUTING.md:10]().
*   **Git**: Version control [CONTRIBUTING.md:11]().

Sources: [CONTRIBUTING.md:7-11]()

## Development Workflow

### Standard Commands
Contributors should follow this sequence for local development:

| Action | Command | Source |
| :--- | :--- | :--- |
| **Build** | `cargo build` | [CONTRIBUTING.md:23]() |
| **Test** | `cargo test --workspace --all-features` | [CONTRIBUTING.md:28]() |
| **Run** | `cargo run --bin codewhale` | [CONTRIBUTING.md:33]() |
| **Format** | `cargo fmt` | [CONTRIBUTING.md:40]() |
| **Lint** | `cargo clippy` | [CONTRIBUTING.md:41]() |

Sources: [CONTRIBUTING.md:23-41]()

### Code Style & Conventions
*   **Naming**: Follow standard Rust conventions (snake_case for functions/variables, CamelCase for types) [CONTRIBUTING.md:42]().
*   **Documentation**: Public APIs must include documentation comments [CONTRIBUTING.md:43]().
*   **Testing**: Unit tests should be colocated in `#[cfg(test)]` modules within the source files. Integration tests reside in the `tests/` directory of the *owning crate* (e.g., `crates/tui/tests/` or `crates/state/tests/`). The repository root `tests/` directory is not used [CONTRIBUTING.md:49-52]().

Sources: [CONTRIBUTING.md:42-52]()

### Commit Messages
CodeWhale follows the Conventional Commits specification [CONTRIBUTING.md:56-63]():
*   `feat:` New features.
*   `fix:` Bug fixes.
*   `docs:` Documentation updates.
*   `refactor:` Code refactoring.
*   `test:` Adding or updating tests.
*   `chore:` Maintenance tasks.

Example: `feat: add doctor subcommand for system diagnostics` [CONTRIBUTING.md:65]().

Sources: [CONTRIBUTING.md:56-65]()

## The Harvest Model

CodeWhale uses a "land what's useful" approach. While well-scoped PRs are merged directly, maintainers may "harvest" code from larger or conflicting PRs to speed up the integration process [CONTRIBUTING.md:75-85]().

### Harvest Logic and Attribution
When a maintainer harvests code, they create a new commit on `main` that adapts the contributor's work.
1.  **Credit**: The commit body includes `Harvested from PR #N by @author` [CONTRIBUTING.md:67-69]().
2.  **Authorship**: Maintainers preserve original author identity via cherry-picks or `Co-authored-by` trailers [CONTRIBUTING.md:98-101]().
3.  **Automation**: The `auto-close-harvested.yml` workflow watches for the harvest pattern in `push` events to `main` and closes the PR with a link to the commit [.github/workflows/auto-close-harvested.yml:1-14]().

### Identity Mapping Architecture
The system bridges GitHub identities to local git commit data using `AUTHOR_MAP`.

**Identity Mapping Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Contributor @idling11"]
        PR["Pull Request #3235"]
    end

    subgraph "Code Entity Space"
        MapFile[".github/AUTHOR_MAP"]
        AutoClose["auto-close-harvested.yml"]
        Identity["AUTHOR_MAP Entry"]
    end

    User -->|Looked up in| MapFile
    MapFile -->|Identifies| Identity
    Identity -->|Maps to| GH_NOREPLY["8055620+idling11@users.noreply.github.com"]
    PR -->|Closed by| AutoClose
    AutoClose -->|Uses| GH_NOREPLY
```
Sources: [.github/AUTHOR_MAP:33-35](), [.github/workflows/auto-close-harvested.yml:83-92]()

## Contribution Gates

To manage community contributions securely, CodeWhale employs a maintainer-managed gate system for PRs and Issues.

### Gate Modes
The gate behavior is controlled by the `CONTRIBUTION_GATE_MODE` environment variable in workflow files [.github/workflows/pr-gate.yml:12-15]():
*   **dry-run**: Unapproved PRs receive a welcome message but remain open [.github/workflows/pr-gate.yml:77]().
*   **enforce**: PRs from users not in the approved list are automatically closed [.github/workflows/pr-gate.yml:105-110]().

Sources: [.github/workflows/pr-gate.yml:12-15](), [.github/workflows/pr-gate.yml:105-110]()

### Approved Contributors
Approvals are stored in `.github/APPROVED_CONTRIBUTORS` [.github/APPROVED_CONTRIBUTORS:1-11]().
*   **Scope**: Entries can be `pr:username`, `issue:username`, or `all:username` [.github/APPROVED_CONTRIBUTORS:8-10]().
*   **Bypass**: Repository Owners, Members, and Collaborators bypass the gate automatically [.github/workflows/pr-gate.yml:28-36]().

Sources: [.github/APPROVED_CONTRIBUTORS:1-11](), [.github/workflows/pr-gate.yml:28-36]()

### Approval Commands
Maintainers grant access using slash commands in GitHub comments, which trigger the `approve-contributor.yml` workflow [.github/workflows/approve-contributor.yml:1-5]():
*   `/lgtm`: Grants PR access (adds `pr:username`) [.github/workflows/approve-contributor.yml:31]().
*   `/lgtmi`: Grants issue access (adds `issue:username`) [.github/workflows/approve-contributor.yml:33]().

**PR Intake & Approval Workflow**
```mermaid
flowchart TD
    subgraph "GitHub Interface"
        PR["pull_request_target"]
        Comment["issue_comment (/lgtm)"]
    end

    subgraph "Workflow Logic"
        PRGate["pr-gate.yml"]
        ApproveWork["approve-contributor.yml"]
        AllowList[".github/APPROVED_CONTRIBUTORS"]
    end

    PR --> PRGate
    PRGate -->|Check| AllowList
    Comment --> ApproveWork
    ApproveWork -->|Update| AllowList
    AllowList -->|Result| Decision{"Approved?"}
    Decision -- No --> Close["github.rest.pulls.update(state: 'closed')"]
    Decision -- Yes --> Proceed["Allow CI/Review"]
```
Sources: [.github/workflows/pr-gate.yml:105-110](), [.github/workflows/approve-contributor.yml:157-192]()

## Layered and EPIC Work

For large-scale architectural changes, CodeWhale requires a "layered" approach to prevent PR bloat [CONTRIBUTING.md:143-144]().

1.  **Tracking Issue**: Start with a tracking issue or EPIC when work spans multiple PRs [CONTRIBUTING.md:148-149]().
2.  **Slice Isolation**: Keep each implementation PR focused on one behavior boundary [CONTRIBUTING.md:150]().
3.  **Dependency Marking**: Stacked PRs should be marked as `Draft / depends on #NNNN` [CONTRIBUTING.md:152-153]().
4.  **PR Description**: Use `Closes #...` only when a slice fully satisfies an issue [CONTRIBUTING.md:160-162]().

Sources: [CONTRIBUTING.md:143-162]()

## Critical Boundaries
Certain areas of the codebase are subject to stricter scrutiny and are unlikely to be merged via Direct Merge without prior maintainer sign-off [CONTRIBUTING.md:137-141]():
*   **Auth/Credential Flows**: Changes to API key storage or OS keyring logic.
*   **Sandbox Policy**: Modifications to macOS Seatbelt or Linux Landlock profiles.
*   **Release Plumbing**: Changes to `.github/workflows/` or npm publishing scripts.
*   **Prompts**: Content in the core constitution or system prompts.

Sources: [CONTRIBUTING.md:137-141]()

## Triage and Spam Control
The repository uses automated scripts to manage incoming reports and keep the workspace clean.

### Auto-Labeling
The `triage.yml` workflow automatically labels issues based on title and body keywords [.github/workflows/triage.yml:15-44]():
*   **Type**: `bug`, `enhancement`, `documentation`, `question`.
*   **Locale**: Title containing CJK characters adds `lang:zh` [.github/workflows/triage.yml:32]().
*   **Area**: Maps keywords like `crates/tui` to `area:tui` or `mcp` to `area:mcp` [.github/workflows/triage.yml:35-40]().

### Spam Lockdown
To protect maintainer bandwidth, the `spam-lockdown.yml` workflow monitors new accounts (less than 30 days old) [.github/workflows/spam-lockdown.yml:23-25](). If an issue title or body matches patterns for crypto spam, SEO services, or unrelated promotions, the issue is auto-closed and labeled as `spam` [.github/workflows/spam-lockdown.yml:28-74]().

Sources: [.github/workflows/triage.yml:1-64](), [.github/workflows/spam-lockdown.yml:1-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/locales/en.json](crates/tui/locales/en.json)
- [crates/tui/locales/es-419.json](crates/tui/locales/es-419.json)
- [crates/tui/locales/ja.json](crates/tui/locales/ja.json)
- [crates/tui/locales/ko.json](crates/tui/locales/ko.json)
- [crates/tui/locales/pt-BR.json](crates/tui/locales/pt-BR.json)
- [crates/tui/locales/vi.json](crates/tui/locales/vi.json)
- [crates/tui/locales/zh-Hans.json](crates/tui/locales/zh-Hans.json)
- [crates/tui/locales/zh-Hant.json](crates/tui/locales/zh-Hant.json)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/localization.rs](crates/tui/src/localization.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/setup/mod.rs](crates/tui/src/tui/setup/mod.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)
- [docs/MODES.md](docs/MODES.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [web/lib/facts.generated.ts](web/lib/facts.generated.ts)

</details>



This page defines the core terminology, technical jargon, and domain-specific concepts used throughout the CodeWhale codebase. It serves as a bridge between the natural language descriptions in documentation and the specific data structures and functions in the source code.

## Core Concepts

### The Engine
The background coordinator for all LLM interactions. It manages the lifecycle of a conversation, tool execution, and state persistence.
*   **Engine**: The main orchestrator struct that runs the background loop. Defined in [crates/tui/src/core/engine.rs:196-220]().
*   **EngineHandle**: The public interface used by the TUI or API to send operations (`Op`) to the engine. [crates/tui/src/core/engine.rs:59-59]().
*   **Turn Loop**: The state machine that manages a single exchange with the LLM, including pre-flight checks, streaming response handling, and recursive tool calls. Implemented in `handle_deepseek_turn`. [crates/tui/src/core/engine.rs:3-9]().
*   **Op**: Operations sent to the engine to steer its behavior (e.g., `UserMessage`, `Cancel`, `Purge`). [crates/tui/src/core/ops.rs:61-61]().

Sources: [crates/tui/src/core/engine.rs:1-60](), [crates/tui/src/core/ops.rs:61-75]()

### The Constitution
A hierarchical set of rules that governs agent behavior and provides a "Hierarchy of Law" for resolving conflicting instructions.
*   **Constitution**: The global ruleset loaded as a composable layer. Managed via `/constitution` command. [crates/tui/src/localization.rs:208-208]().
*   **PromptSessionContext**: A struct carrying the runtime metadata required to assemble a specific prompt, including locale, model ID, and memory blocks. [crates/tui/src/prompts.rs:18-50]().
*   **Hierarchy of Law**: The nine-tier framework (Constitution, Case Command, Local Law, etc.) described in the base prompt. [README.md:64-66]().

Sources: [crates/tui/src/prompts.rs:18-50](), [crates/tui/src/localization.rs:208-208](), [README.md:64-66]()

### Operational Modes
The system operates in distinct modes that restrict the available tool surface and approval requirements.
*   **Plan**: Read-only strategy and exploration mode. [crates/tui/src/tui/app.rs:171-171]().
*   **Agent**: The standard implementation mode (formerly "Act"). [crates/tui/src/tui/app.rs:166-166]().
*   **Operate**: Orchestration mode focused on sub-agent fan-out and delegation. [crates/tui/src/tui/app.rs:172-172]().
*   **YOLO**: Legacy compatibility alias; resolves to `Agent` mode with bypassed approvals. [crates/tui/src/tui/app.rs:170-170]().

Sources: [crates/tui/src/tui/app.rs:164-173](), [CHANGELOG.md:165-173]()

## Technical Jargon & Abbreviations

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **ACP** | Agent Control Protocol. A JSON-RPC stdio adapter for editors. | [README.md:67-69]() |
| **LSP** | Language Server Protocol. Used for post-edit diagnostics and hooks. | [crates/tui/src/tui/ui.rs:62-62]() |
| **MCP** | Model Context Protocol. Standard for external tool integration. | [crates/tui/src/core/engine.rs:34-34]() |
| **RLM** | Recursive Language Model. Persistent Python REPL sessions. | [crates/tui/src/tui/ui.rs:108-108]() |
| **TUI** | Terminal User Interface. The primary interactive interface. | [crates/tui/src/tui/ui.rs:1-1]() |
| **NIM** | NVIDIA Inference Microservices. A supported LLM provider. | [README.md:52-53]() |
| **Underwater** | The 0.8.68 TUI redesign featuring a unified ledger and "ombre" aesthetics. | [CHANGELOG.md:17-23]() |

Sources: [crates/tui/src/tui/ui.rs:1-110](), [CHANGELOG.md:17-23](), [README.md:52-69]()

## System Architecture Diagrams

### From Intent to Execution (Natural Language to Code)
This diagram maps how a user's natural language request is transformed into specific code entities and executed.

```mermaid
graph TD
    User["User Input (Natural Language)"] -->|"/submit"| App["App::handle_action"]
    App["crates/tui/src/tui/app.rs"] -->|Op::UserMessage| Engine["Engine::run_loop"]
    Engine["crates/tui/src/core/engine.rs"] -->|TurnContext| Turn["handle_deepseek_turn"]
    Turn -->|PromptAssembly| Prompt["prompts::compose_prompt"]
    Prompt["crates/tui/src/prompts.rs"] -->|SystemPrompt| Client["DeepSeekClient::create_message"]
    Client["crates/tui/src/client.rs"] -->|Delta Stream| Event["EngineEvent::MessageDelta"]
    
    subgraph "Code Entity Space"
        App
        Engine
        Prompt
        Client
    end
```
Sources: [crates/tui/src/core/engine.rs:1-60](), [crates/tui/src/prompts.rs:1-50](), [crates/tui/src/tui/app.rs:1-173]()

### Context & Persistence Model
How the system manages the conversation history and project context across memory and disk.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Transcript["Chat Transcript"]
        Plan["Project Strategy"]
        Context["Context Window"]
        Handoff["Handoff Artifact"]
    end

    subgraph "Code Entity Space"
        HistoryCell["HistoryCell (crates/tui/src/tui/history.rs)"]
        Compactor["compact_messages_safe (crates/tui/src/compaction.rs)"]
        RuntimeThreadManager["RuntimeThreadManager (crates/tui/src/runtime_threads.rs)"]
        HandoffPath[".codewhale/handoff.md"]
        SeamManager["SeamManager (crates/tui/src/seam_manager.rs)"]
    end

    Transcript --> HistoryCell
    HistoryCell --> RuntimeThreadManager
    Context --> Compactor
    Compactor --> SeamManager
    Handoff --> HandoffPath
```
Sources: [crates/tui/src/prompts.rs:73-73](), [crates/tui/src/core/engine.rs:27-45](), [crates/tui/src/tui/app.rs:30-31]()

## Domain Concepts

### Compaction
The process of reducing conversation history to fit within a model's context window.
*   **Logic**: Executed in the engine using `compact_messages_safe`. [crates/tui/src/core/engine.rs:27-29]().
*   **SeamManager**: Manages layered context and archived blocks during compaction. [crates/tui/src/core/engine.rs:45-45]().

Sources: [crates/tui/src/core/engine.rs:27-45]()

### Sub-Agents
Independent engine instances spawned to handle delegated tasks.
*   **SharedSubAgentManager**: Manages the fleet of background agents. [crates/tui/src/core/engine.rs:51-53]().
*   **Mailbox**: An event stream for inter-agent communication. [crates/tui/src/tools/subagent/mod.rs:51-53]().
*   **Resident Leases**: Mechanism for agents to hold exclusive locks on files to prevent conflicts. [crates/tui/src/tools/subagent/mod.rs:58-71]().
*   **SubAgentCheckpoint**: Step-by-step state persistence for recovery. [crates/tui/src/tools/subagent/mod.rs:120-128]().

Sources: [crates/tui/src/core/engine.rs:51-53](), [crates/tui/src/tools/subagent/mod.rs:51-128]()

### Working Set
The set of files currently active in the conversation context.
*   **WorkingSet Struct**: Tracks file changes and provides summaries for the system prompt. [crates/tui/src/core/engine.rs:64-64]().
*   **Summary Block**: Generated for the system prompt to describe the current repository state. [crates/tui/src/core/engine.rs:100-100]().

Sources: [crates/tui/src/core/engine.rs:64-100]()

### Fleet & Workflow
The control plane for durable multi-worker agent runs.
*   **Fleet**: Durable configuration layer managing worker roles and profiles. [CHANGELOG.md:51-54]().
*   **WhaleFlow**: Starlark-based workflow orchestration that plans bigger jobs into resumable lanes. [README.md:58-59]().

Sources: [CHANGELOG.md:51-54](), [README.md:58-59]()

## Configuration & Constants

*   **Default Model**: `DEFAULT_TEXT_MODEL` used in engine and app configuration. [crates/tui/src/tui/app.rs:18-19]().
*   **Handoff Path**: `.codewhale/handoff.md`. [crates/tui/src/prompts.rs:73-73]().
*   **Max Sub-agents**: `MAX_SUBAGENTS` constant for concurrency capping. [crates/tui/src/tools/subagent/mod.rs:28-28]().
*   **Response Budget**: `SUBAGENT_RESPONSE_MAX_TOKENS` (16,384) for tool call arguments. [crates/tui/src/tools/subagent/mod.rs:103-103]().

Sources: [crates/tui/src/tui/app.rs:18-19](), [crates/tui/src/prompts.rs:73-73](), [crates/tui/src/tools/subagent/mod.rs:28-103]()