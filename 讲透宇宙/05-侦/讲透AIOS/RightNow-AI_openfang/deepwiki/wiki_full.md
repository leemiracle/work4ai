# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [docs/getting-started.md](docs/getting-started.md)
- [public/assets/rightnow-logo.webp](public/assets/rightnow-logo.webp)

</details>



OpenFang is an **open-source Agent Operating System** built in Rust, designed to manage the complete lifecycle of autonomous AI agents. Unlike traditional chatbot frameworks, OpenFang provides a full orchestration layer for agents to run independently, on schedules, and across multiple messaging platforms. The system compiles to a single ~32MB binary and manages everything from spawning and configuration to execution, memory persistence, and inter-agent communication. [README.md:36-42]().

This page provides a high-level architectural introduction. For detailed information about specific subsystems, see:
- [Architecture](#2) — Workspace structure, kernel, and API server
- [Agent System](#3) — Lifecycle, execution modes, and configuration
- [LLM Integration](#4) — Provider support and driver architecture
- [Integrations and Extensions](#5) — Channel adapters, skills, and MCP
- [User Interfaces](#6) — CLI, Web Dashboard, and Desktop App
- [Configuration and Deployment](#7) — System setup and daemon management

**Sources:** [README.md:5-42](), [Cargo.toml:1-18]()

---

## System Purpose

OpenFang solves the problem of building and deploying autonomous agents that "actually work for you" rather than waiting for prompts. It provides:

1.  **Autonomous Agent Runtime** — Background execution loops for LLM agents, WASM modules, and Python scripts. [Cargo.toml:6](), [Cargo.toml:84-85]().
2.  **Hands System** — Pre-built autonomous capability packages (e.g., Lead Gen, Researcher, Browser) that run on schedules. [README.md:64-105](), [Cargo.toml:15]().
3.  **Persistent Memory** — SQLite-backed session storage with canonical cross-channel history. [Cargo.toml:5](), [Cargo.toml:58]().
4.  **Multi-Provider LLM Support** — Abstraction over 130+ models across 39+ providers (Anthropic, OpenAI, Groq, Ollama, etc.). [docs/getting-started.md:112-127]().
5.  **One-Binary Deployment** — A single Rust binary containing the kernel, API, and web dashboard. [README.md:42]().

**Sources:** [README.md:36-42](), [Cargo.toml:1-18](), [docs/getting-started.md:131-144]()

---

## Workspace Structure

OpenFang is organized as a Cargo workspace with 14 primary crates, each responsible for a distinct subsystem:

| Crate | Purpose |
| :--- | :--- |
| `openfang-kernel` | Central orchestrator and subsystem manager. [Cargo.toml:9](). |
| `openfang-runtime` | Execution environment, LLM drivers, and agent loops. [Cargo.toml:6](). |
| `openfang-api` | Axum-based HTTP server and WebSocket gateway. [Cargo.toml:8](). |
| `openfang-types` | Shared data structures (Manifests, Messages). [Cargo.toml:4](). |
| `openfang-memory` | Session storage and SQLite database management. [Cargo.toml:5](). |
| `openfang-cli` | Command-line interface and TUI. [Cargo.toml:10](). |
| `openfang-hands` | Autonomous capability package definitions. [Cargo.toml:15](). |
| `openfang-channels` | Adapters for Telegram, Discord, Slack, etc. [Cargo.toml:11](). |
| `openfang-desktop` | Tauri-based desktop application. [Cargo.toml:14](). |
| `openfang-wire` | Low-level communication protocols and serialization. [Cargo.toml:7](). |
| `openfang-skills` | Skill system and ClawHub marketplace integration. [Cargo.toml:13](). |

**Sources:** [Cargo.toml:1-18]()

---

## Core Architecture

The `OpenFangKernel` serves as the central "Operating System" kernel, coordinating subsystems for agent registration, scheduling, and resource management.

#### System Entity Map: Natural Language to Code

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["'Spawn a researcher agent'"]
        ProviderConfig["'Use Anthropic for LLM'"]
        PersistentStorage["'Save chat history'"]
        ChannelInput["'Message from Telegram'"]
        DesktopApp["'Run as Desktop App'"]
    end

    subgraph "Code Entity Space"
        Kernel["OpenFangKernel<br/>(crates/openfang-kernel)"]
        Manifest["AgentManifest<br/>(crates/openfang-types)"]
        Driver["LlmDriver Trait<br/>(crates/openfang-runtime)"]
        Memory["MemorySubstrate<br/>(crates/openfang-memory)"]
        Channel["ChannelAdapter<br/>(crates/openfang-channels)"]
        Tauri["tauri.conf.json<br/>(crates/openfang-desktop)"]
    end

    UserRequest --> Kernel
    Kernel --> Manifest
    ProviderConfig --> Driver
    PersistentStorage --> Memory
    ChannelInput --> Channel
    Channel --> Kernel
    DesktopApp --> Tauri
```

**Sources:** [Cargo.toml:4-11](), [docs/getting-started.md:176-193](), [crates/openfang-desktop/tauri.conf.json:1-5]()

---

## Agent Execution Flow

When an agent is spawned or a message is sent, the system routes the request through the kernel to the runtime.

#### Request Processing Pipeline

```mermaid
sequenceDiagram
    participant CLI as "openfang-cli"
    participant API as "openfang-api (Axum)"
    participant Kernel as "OpenFangKernel"
    participant Runtime as "openfang-runtime"
    participant LLM as "LLM Provider (e.g. Anthropic)"

    CLI->>API: "POST /api/agents/{id}/message"
    API->>Kernel: "send_message(agent_id, content)"
    Kernel->>Runtime: "run_agent_loop(session, manifest)"
    Runtime->>LLM: "Chat Completion Request"
    LLM-->>Runtime: "Tool Call / Response"
    Runtime->>Kernel: "Update Session State"
    Kernel-->>API: "Stream Result"
    API-->>CLI: "Display Response"
```

**Sources:** [Cargo.toml:6-10](), [docs/getting-started.md:217-266]()

---

## Hands: Autonomous Capability Packages

The **Hands** system is OpenFang's core innovation for autonomy. Unlike standard agents that wait for user input, Hands are pre-configured packages designed to perform specific, long-running tasks on schedules. [README.md:64-68]().

- **Pre-configured**: Bundles `HAND.toml` (manifest), System Prompts, and `SKILL.md` (domain knowledge). [README.md:70-75]().
- **Scheduled**: Can be activated to run daily or on specific triggers (e.g., the `Lead` hand runs daily). [README.md:83]().
- **Safety**: Includes mandatory approval gates for sensitive actions like purchases (e.g., in the `Browser` hand). [README.md:88]().

For details, see [Hands: Autonomous Capability Packages](#1.1).

**Sources:** [README.md:64-89](), [Cargo.toml:15]()

---

## Getting Started Summary

OpenFang is designed for rapid deployment. A typical workflow involves:
1.  **Installation**: Via shell script, Cargo, or Desktop installer. [docs/getting-started.md:17-84]().
2.  **Initialization**: `openfang init` creates the `~/.openfang/` configuration directory. [docs/getting-started.md:97-110]().
3.  **Configuration**: Setting API keys for providers like Anthropic or OpenAI in `config.toml`. [docs/getting-started.md:112-144]().
4.  **Deployment**: `openfang start` launches the daemon and the Web Dashboard at `http://127.0.0.1:4200`. [docs/getting-started.md:272-290]().

**Sources:** [docs/getting-started.md:1-313](), [README.md:44-49]()

---

# Page: Hands: Autonomous Capability Packages

# Hands: Autonomous Capability Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/js/pages/hands.js](crates/openfang-api/static/js/pages/hands.js)
- [crates/openfang-hands/bundled/infisical-sync/HAND.toml](crates/openfang-hands/bundled/infisical-sync/HAND.toml)
- [crates/openfang-hands/bundled/infisical-sync/SKILL.md](crates/openfang-hands/bundled/infisical-sync/SKILL.md)
- [crates/openfang-hands/bundled/researcher/HAND.toml](crates/openfang-hands/bundled/researcher/HAND.toml)
- [crates/openfang-hands/src/bundled.rs](crates/openfang-hands/src/bundled.rs)
- [crates/openfang-hands/src/lib.rs](crates/openfang-hands/src/lib.rs)
- [crates/openfang-hands/src/registry.rs](crates/openfang-hands/src/registry.rs)

</details>



## Purpose and Scope

This document explains the **Hands** system in OpenFang — a framework for pre-configured autonomous agent packages designed for turnkey automation. Hands bundle agent manifests, dependency requirements, settings schemas, and expert knowledge into reusable definitions that can be installed and activated with minimal manual setup.

For information on the underlying agent execution environment, see [Agent Lifecycle and Execution](3.1). For details on the individual model drivers used by Hands, see [Driver Architecture](4.2).

---

## Overview

**Hands** are domain-complete agent configurations. Unlike standard agents that users interact with via chat, Hands are designed to "work for you" autonomously. Each Hand consists of:

*   **Agent Configuration**: System prompts, model parameters, and tool allowlists. [crates/openfang-hands/src/lib.rs:218-242]()
*   **Dependency Management**: Declarations of required binaries (e.g., `ffmpeg`, `yt-dlp`) or API keys. [crates/openfang-hands/src/lib.rs:70-80]()
*   **Settings Schema**: User-configurable options with built-in availability detection for specific providers or binaries. [crates/openfang-hands/src/lib.rs:179-193]()
*   **Skill Content**: Specialized domain knowledge (Markdown) injected into the prompt via `SKILL.md`. [crates/openfang-hands/src/lib.rs:1-5]()

OpenFang includes **9 bundled Hands** compiled into the binary: `clip`, `lead`, `collector`, `predictor`, `researcher`, `twitter`, `browser`, `trader`, and `infisical-sync`. [crates/openfang-hands/src/bundled.rs:6-53]()

---

## Architecture

The system is managed by the `HandRegistry`, which separates static **Definitions** from active **Instances**.

### Hand System Data Flow

This diagram maps the relationship between the registry's internal storage and the resulting execution entities.

```mermaid
graph TD
    subgraph "Code Entity: HandRegistry"
        Defs["definitions: DashMap<String, HandDefinition>"]
        Insts["instances: DashMap<Uuid, HandInstance>"]
    end

    subgraph "Natural Language: Hand Definition"
        TOML["HAND.toml (Metadata & Schema)"]
        SKILL["SKILL.md (Expert Knowledge)"]
    end

    subgraph "Code Entity: HandInstance"
        Cfg["config: HashMap<String, Value>"]
        Status["status: HandStatus"]
        AId["agent_id: Option<AgentId>"]
    end

    TOML -->|parsed by| Defs
    SKILL -->|parsed by| Defs
    Defs -->|spawned into| Insts
    Insts -->|links to| Agent["Agent (openfang-runtime)"]
    
    style Defs stroke-dasharray: 5 5
    style Insts stroke-width: 2px
```

**Sources:** [crates/openfang-hands/src/registry.rs:39-44](), [crates/openfang-hands/src/lib.rs:218-242]()

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `HandDefinition` | The static template containing the `AgentConfig`, requirements, and settings schema. | [crates/openfang-hands/src/lib.rs:218-242]() |
| `HandInstance` | A live deployment of a Hand with specific user-provided configuration. | [crates/openfang-hands/src/lib.rs:251-267]() |
| `HandRequirement` | A dependency check for a `Binary`, `EnvVar`, or `ApiKey`. | [crates/openfang-hands/src/lib.rs:113-135]() |
| `HandSetting` | A schema entry for user UI controls (`Select`, `Text`, `Toggle`). | [crates/openfang-hands/src/lib.rs:179-193]() |

---

## The Hand Lifecycle

The lifecycle moves from static discovery to active execution and persistence.

```mermaid
sequenceDiagram
    participant R as HandRegistry
    participant B as bundled.rs
    participant K as OpenFangKernel
    participant A as AgentScheduler

    Note over R,B: Initialization
    R->>B: bundled_hands()
    B-->>R: (id, toml, skill)
    R->>R: load_bundled()

    Note over R,K: Activation
    User->>K: Activate Hand(id, user_config)
    K->>R: activate(id, user_config)
    R->>R: resolve_settings()
    R-->>K: HandInstance (UUID)
    
    Note over K,A: Execution
    K->>A: register(AgentId, Quota)
    K->>R: set_agent(instance_id, AgentId)
    
    Note over R,A: Persistence
    R->>R: persist_state(path)
    Note right of R: Survives Restart
```

### 1. Discovery and Loading
At boot, the `HandRegistry` calls `load_bundled()`, which iterates through embedded strings for the core Hands. [crates/openfang-hands/src/registry.rs:108-125]() It can also load custom Hands from local directories via `load_workspace_hands()` which scans subdirectories for `HAND.toml` and optional `SKILL.md` files. [crates/openfang-hands/src/registry.rs:141-185]()

### 2. Dependency Verification
Before activation, the system runs `check_requirements()`. [crates/openfang-hands/src/registry.rs:404-429]()
*   **Binary**: Checks the system `PATH` for executables. [crates/openfang-hands/src/registry.rs:476-488]()
*   **EnvVar/ApiKey**: Verifies required tokens are present in the environment. [crates/openfang-hands/src/registry.rs:435-446]()

### 3. Setting Resolution
When a user provides configuration, `resolve_settings()` is called. [crates/openfang-hands/src/lib.rs:209-216]() This function:
1.  Maps user choices to the Hand's schema.
2.  Generates a `prompt_block` (Markdown) to be appended to the system prompt (e.g., `## User Configuration\n- Key: Value`). [crates/openfang-hands/src/lib.rs:197-201]()
3.  Identifies necessary environment variables to pass to the agent's subprocess, such as `ELEVENLABS_API_KEY`. [crates/openfang-hands/src/lib.rs:214-215]()

### 4. Persistence and Recovery
Active Hands are saved to disk via `persist_state()`. [crates/openfang-hands/src/registry.rs:56-74]() Upon restart, `load_state()` recovers the `hand_id`, `config`, and the `old_agent_id`. [crates/openfang-hands/src/registry.rs:80-106]() This allows the kernel to reassign cron jobs to the newly spawned agent instance. [crates/openfang-hands/src/registry.rs:77-79]()

**Sources:** [crates/openfang-hands/src/registry.rs:56-125](), [crates/openfang-hands/src/lib.rs:209-216]()

---

## Bundled Capability Examples

### Clip Hand (`clip`)
Designed for video processing. It requires `ffmpeg`, `ffprobe`, and `yt-dlp` binaries. [crates/openfang-hands/bundled/clip/HAND.toml:8-56]()
*   **Logic**: Detects platform (Windows/Linux), downloads video, extracts clips, and applies captions. [crates/openfang-hands/bundled/clip/HAND.toml:195-203]()

### Infisical Sync Hand (`infisical-sync`)
Autonomous secrets synchronization between a self-hosted Infisical instance and the local vault. [crates/openfang-hands/bundled/infisical-sync/HAND.toml:1-5]()
*   **Requirements**: Requires `INFISICAL_URL`, `INFISICAL_CLIENT_ID`, and `INFISICAL_CLIENT_SECRET`. [crates/openfang-hands/bundled/infisical-sync/HAND.toml:20-39]()
*   **Expert Knowledge**: The `SKILL.md` provides an API reference for Universal Auth, secret listing, and the sync state JSON format. [crates/openfang-hands/bundled/infisical-sync/SKILL.md:13-217]()

### Researcher Hand (`researcher`)
Autonomous deep researcher for exhaustive investigation and fact-checking. [crates/openfang-hands/bundled/researcher/HAND.toml:1-3]()
*   **Settings**: Configurable `research_depth` (Quick/Thorough/Exhaustive) and `output_style`. [crates/openfang-hands/bundled/researcher/HAND.toml:10-51]()
*   **Heartbeat**: Uses a long `heartbeat_interval_secs` (120s) to accommodate high-latency deep-research LLM calls. [crates/openfang-hands/bundled/researcher/HAND.toml:165-167]()

**Sources:** [crates/openfang-hands/bundled/clip/HAND.toml:1-10](), [crates/openfang-hands/bundled/infisical-sync/HAND.toml:1-40](), [crates/openfang-hands/bundled/researcher/HAND.toml:1-167]()

---

## Technical Implementation Details

### Hand Definition Schema (HAND.toml)
The `HandDefinition` struct mirrors the TOML structure:

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `String` | Unique identifier (e.g., "clip"). |
| `requires` | `Vec<HandRequirement>` | List of binary or API key dependencies. |
| `settings` | `Vec<HandSetting>` | UI schema for user configuration. |
| `agent` | `AgentConfig` | Template for the spawned agent (prompt, model, etc). |
| `dashboard` | `DashboardConfig` | Defines metrics to pull from agent memory. |

**Sources:** [crates/openfang-hands/src/lib.rs:218-242](), [crates/openfang-hands/src/lib.rs:138-147]()

### Frontend Integration (`hands.js`)
The web dashboard manages the Hand lifecycle through a Setup Wizard. [crates/openfang-api/static/js/pages/hands.js:31-40]()
*   **Platform Detection**: Detects `macos`, `windows`, or `linux` to show relevant install commands. [crates/openfang-api/static/js/pages/hands.js:135-144]()
*   **Dependency Installation**: The `installDeps()` function triggers server-side installation of missing binaries via `/api/hands/:id/install-deps`. [crates/openfang-api/static/js/pages/hands.js:149-168]()

**Sources:** [crates/openfang-api/static/js/pages/hands.js:31-168]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)

</details>



OpenFang is organized as a 14-crate Cargo workspace implementing a layered agent orchestration system. The architecture consists of three major subsystems: the **kernel layer** (`openfang-kernel`) coordinating 30+ subsystems including agent lifecycle, event bus, workflow engine, triggers, scheduling, RBAC, and cron; the **runtime layer** (`openfang-runtime`) providing the agent execution loop with LLM drivers for 39 providers, tool execution, and MCP protocol support; and the **API layer** (`openfang-api`) exposing 5 communication interfaces (HTTP REST, WebSocket, SSE, OpenAI-compatible endpoint, MCP server mode) with authentication middleware and rate limiting.

This page maps high-level system concepts to concrete code entities across the 14 crates. For detailed per-crate responsibilities, see [Workspace and Crate Structure](#2.1). For agent execution internals, see [Kernel and Runtime](#2.2). For security mechanisms, see [Security Architecture](#2.5).

---

## Workspace Layout

OpenFang is a single Cargo workspace declared in [Cargo.toml:1-18]() containing 14 crates (13 production crates + 1 build-automation crate):

| Crate | Path | Key Types/Functions | Role |
|---|---|---|---|
| `openfang-kernel` | `crates/openfang-kernel` | `OpenFangKernel`, `AgentRegistry`, `AgentScheduler`, `EventBus`, `Supervisor`, `WorkflowEngine`, `TriggerEngine`, `CronScheduler`, `ApprovalManager` | Central orchestrator assembling 30+ subsystems. Manages agent lifecycle, resource quotas, event dispatch, workflow execution, and background agent loops. |
| `openfang-api` | `crates/openfang-api` | `run_daemon()`, `build_router()`, `AppState`, middleware stack | Axum 0.8 HTTP/WebSocket/SSE server providing 100+ REST endpoints. OpenAI-compatible `/v1/chat/completions` endpoint. MCP server mode via stdio. |
| `openfang-runtime` | `crates/openfang-runtime` | `run_agent_loop()`, `run_agent_loop_streaming()`, `LlmDriver` trait, `create_driver()`, `ToolRunner`, `WasmSandbox` | Agent execution loop orchestrating LLM calls, tool execution, and streaming responses. Implements 39 LLM providers via the `LlmDriver` trait. |
| `openfang-channels` | `crates/openfang-channels` | `ChannelAdapter` trait, `start_channel_bridge()`, 40 adapter implementations | Unified abstraction over 40 messaging platforms (Telegram, Discord, Slack, WhatsApp, Email, Matrix, IRC). GCRA rate limiter for adapter-level throttling. |
| `openfang-types` | `crates/openfang-types` | `AgentManifest`, `AgentId`, `SessionId`, `Message`, `ToolDefinition`, `ModelCatalog` | Shared type definitions across all crates. Ed25519 manifest signing. |
| `openfang-memory` | `crates/openfang-memory` | `MemorySubstrate`, `MemoryStore`, `UsageStore` | SQLite-backed storage via `rusqlite`. Session management, vector embeddings, usage tracking, JSONL session mirrors. |
| `openfang-skills` | `crates/openfang-skills` | `SkillRegistry`, `load_bundled()`, `load_all()` | Skill marketplace integration with 60+ bundled skills. ClawHub client, WASM/Python/Node.js runtimes. |
| `openfang-hands` | `crates/openfang-hands` | `HandRegistry`, `HandDefinition`, `activate()`, `deactivate()` | Pre-configured autonomous capability packages with dependency checking. Defined via `HAND.toml` manifests. |
| `openfang-extensions` | `crates/openfang-extensions` | `IntegrationRegistry`, `Vault`, `HealthMonitor` | MCP server templates (25+ bundled), AES-256-GCM credential vault, OAuth2 PKCE flows, integration health monitoring. |
| `openfang-wire` | `crates/openfang-wire` | `PeerNode`, `PeerRegistry`, `PeerConfig` | OpenFang Protocol (OFP) for peer-to-peer mesh networking over TCP. HMAC-SHA256 mutual authentication. |
| `openfang-cli` | `crates/openfang-cli` | `main()`, `cmd_*` functions, TUI modes | Clap-based CLI with 50+ subcommands across 8 categories. Ratatui TUI for interactive chat. Daemon management via `daemon.json`. |
| `openfang-desktop` | `crates/openfang-desktop` | Tauri commands | Tauri 2.0 native desktop application. System tray integration, single-instance enforcement. |
| `openfang-migrate` | `crates/openfang-migrate` | Migration parsers | Import agents from OpenClaw, Langchain, AutoGPT frameworks. |
| `xtask` | `xtask` | Build tasks | Build automation only; excluded from release binaries. |

The `resolver = "2"` setting at [Cargo.toml:2]() and `[workspace.dependencies]` table at [Cargo.toml:27-150]() centralize all third-party version pinning. Release profile at [Cargo.toml:159-164]() enables LTO, `codegen-units = 1`, and symbol stripping for optimized binary size.

**Sources:** [Cargo.toml:1-171]()

---

## Crate Dependency Graph

The dependency graph flows strictly upward: no crate imports from a crate above it in the stack. `openfang-types` is imported by every other crate. `openfang-kernel` imports everything below it. `openfang-api` imports only `openfang-kernel`. The user-facing crates (`openfang-cli`, `openfang-desktop`) import `openfang-api`.

**Figure 1: Crate Dependency Graph (production crates)**

```mermaid
graph TD
    TYPES["openfang-types\ncrates/openfang-types"]
    MEMORY["openfang-memory\ncrates/openfang-memory"]
    WIRE["openfang-wire\ncrates/openfang-wire"]
    CHANNELS["openfang-channels\ncrates/openfang-channels"]
    EXT["openfang-extensions\ncrates/openfang-extensions"]
    SKILLS["openfang-skills\ncrates/openfang-skills"]
    HANDS["openfang-hands\ncrates/openfang-hands"]
    RUNTIME["openfang-runtime\ncrates/openfang-runtime\ndefines KernelHandle trait"]
    KERNEL["openfang-kernel\ncrates/openfang-kernel\nimplements OpenFangKernel"]
    API["openfang-api\ncrates/openfang-api\nAxum server, AppState"]
    CLI["openfang-cli\ncrates/openfang-cli"]
    DESK["openfang-desktop\ncrates/openfang-desktop"]
    MIGRATE["openfang-migrate\ncrates/openfang-migrate"]

    TYPES --> MEMORY
    TYPES --> RUNTIME
    TYPES --> WIRE
    TYPES --> CHANNELS
    TYPES --> EXT
    TYPES --> SKILLS
    TYPES --> HANDS

    MEMORY --> RUNTIME
    MEMORY --> KERNEL
    MEMORY --> MIGRATE

    RUNTIME --> KERNEL

    WIRE --> KERNEL
    CHANNELS --> KERNEL
    EXT --> KERNEL
    SKILLS --> KERNEL
    HANDS --> KERNEL

    KERNEL --> API
    KERNEL --> MIGRATE

    API --> CLI
    API --> DESK
```

**Sources:** [Cargo.toml:1-18]()

---

## Kernel Subsystems

The `OpenFangKernel` struct assembles over 30 subsystems. Each subsystem is initialized during kernel boot and accessed as public fields or via internal methods.

**Figure 2: OpenFangKernel Subsystem Map**

```mermaid
graph TB
    subgraph Kernel["OpenFangKernel Subsystems"]
        Registry["registry: AgentRegistry<br/>Agent lifecycle & state"]
        EventBus["event_bus: EventBus<br/>Pub/sub messaging"]
        Scheduler["scheduler: AgentScheduler<br/>Resource quotas & rate limits"]
        Capabilities["capabilities: CapabilityManager<br/>Tool permissions (RBAC)"]
        Memory["memory: Arc&lt;MemorySubstrate&gt;<br/>SQLite sessions & KV store"]
        
        Workflows["workflows: WorkflowEngine<br/>Multi-step orchestration"]
        Triggers["triggers: TriggerEngine<br/>Event pattern matching"]
        Background["background: BackgroundExecutor<br/>Continuous/periodic agents"]
        Supervisor["supervisor: Supervisor<br/>Health monitoring & shutdown"]
        
        Audit["audit_log: Arc&lt;AuditLog&gt;<br/>Merkle hash chain"]
        Metering["metering: Arc&lt;MeteringEngine&gt;<br/>Cost tracking & budgets"]
        Auth["auth: AuthManager<br/>RBAC user/role management"]
        Cron["cron_scheduler: CronScheduler<br/>Scheduled jobs"]
        Approval["approval_manager: ApprovalManager<br/>Execution approval flows"]
        
        ModelCatalog["model_catalog: RwLock&lt;ModelCatalog&gt;<br/>130+ models, 39 providers"]
        Driver["default_driver: Arc&lt;dyn LlmDriver&gt;<br/>Fallback chain"]
        
        Skills["skill_registry: RwLock&lt;SkillRegistry&gt;<br/>60+ skills"]
        Hands["hand_registry: HandRegistry<br/>Autonomous packages"]
        Extensions["extension_registry: RwLock&lt;IntegrationRegistry&gt;<br/>MCP templates"]
        
        Sandbox["wasm_sandbox: WasmSandbox<br/>Wasmtime fuel limits"]
        WebCtx["web_ctx: WebToolsContext<br/>Multi-provider search"]
        BrowserCtx["browser_ctx: BrowserManager<br/>Playwright bridge"]
        MediaEngine["media_engine: MediaEngine<br/>Image/audio understanding"]
        TtsEngine["tts_engine: TtsEngine<br/>Text-to-speech"]
        
        MCP["mcp_connections: Mutex&lt;Vec&lt;McpConnection&gt;&gt;<br/>MCP server clients"]
        MCPTools["mcp_tools: Mutex&lt;Vec&lt;ToolDefinition&gt;&gt;<br/>Discovered MCP tools"]
        
        Pairing["pairing: PairingManager<br/>Device pairing tokens"]
        Hooks["hooks: HookRegistry<br/>Plugin lifecycle hooks"]
    end
    
    Registry --> Memory
    Registry --> Scheduler
    Workflows --> Registry
    Triggers --> EventBus
    Background --> Supervisor
    Capabilities --> Skills
    Capabilities --> Hands
    Driver --> ModelCatalog
```

Key subsystem responsibilities:

- **`AgentRegistry`**: In-memory agent state, concurrent access via `DashMap`. [crates/openfang-kernel/src/kernel.rs:64-64]()
- **`AgentScheduler`**: Per-agent token quotas, rate limiting via GCRA. [crates/openfang-kernel/src/kernel.rs:70-70]()
- **`EventBus`**: Async pub/sub with `tokio::sync::broadcast`, event routing. [crates/openfang-kernel/src/kernel.rs:68-68]()
- **`WorkflowEngine`**: DAG execution with 5 step modes (Agent, Parallel, Conditional, Map, Human). [crates/openfang-kernel/src/kernel.rs:76-76]()
- **`TriggerEngine`**: Pattern matching on events, prompt injection. [crates/openfang-kernel/src/kernel.rs:78-78]()
- **`CronScheduler`**: Cron expressions via `cron` crate, persistence to local storage. [crates/openfang-kernel/src/kernel.rs:140-140]()
- **`BackgroundExecutor`**: Spawns tokio tasks for `Continuous`, `Periodic`, and `Proactive` agents. [crates/openfang-kernel/src/kernel.rs:80-80]()
- **`ApprovalManager`**: Human-in-the-loop approval for destructive operations. [crates/openfang-kernel/src/kernel.rs:142-142]()
- **`AuditLog`**: Append-only Merkle chain for agent actions, tamper detection. [crates/openfang-kernel/src/kernel.rs:82-82]()
- **`MeteringEngine`**: Token usage aggregation, cost estimation per model. [crates/openfang-kernel/src/kernel.rs:84-84]()
- **`AuthManager`**: RBAC with users, roles, and permissions from `config.toml`. [crates/openfang-kernel/src/kernel.rs:90-90]()

**Sources:** [crates/openfang-kernel/src/kernel.rs:60-150]()

---

## Layered Architecture

The crates form four distinct horizontal layers. Each layer communicates only with the layer directly below it, with one deliberate exception at the `KernelHandle` boundary.

**Figure 3: Layered Architecture with Code Entity Mapping**

```mermaid
graph TB
    subgraph L4["Layer 4: User Interfaces"]
        CLI2["openfang-cli<br/>cmd_* functions<br/>Clap, ratatui"]
        DESK2["openfang-desktop<br/>Tauri 2.0 commands"]
    end

    subgraph L3["Layer 3: API Surface"]
        API2["openfang-api<br/>run_daemon()<br/>build_router()<br/>AppState wraps Arc&lt;OpenFangKernel&gt;"]
    end

    subgraph L2["Layer 2: Kernel + Runtime"]
        KERNEL2["openfang-kernel<br/>OpenFangKernel::boot()<br/>spawn_agent()<br/>send_message()"]
        RUNTIME2["openfang-runtime<br/>run_agent_loop()<br/>create_driver()<br/>execute_tool()"]
    end

    subgraph L1["Layer 1: Foundation"]
        TYPES2["openfang-types<br/>AgentManifest<br/>AgentId, SessionId<br/>ModelCatalog"]
        MEMORY2["openfang-memory<br/>MemorySubstrate::open()<br/>save_agent()<br/>SQLite via rusqlite"]
    end

    subgraph L0["Layer 0: Capability Extensions"]
        WIRE2["openfang-wire<br/>PeerNode::start()<br/>HMAC-SHA256 auth"]
        CHANNELS2["openfang-channels<br/>ChannelAdapter trait<br/>start_channel_bridge()"]
        SKILLS2["openfang-skills<br/>SkillRegistry"]
        HANDS2["openfang-hands<br/>HandRegistry"]
        EXT2["openfang-extensions<br/>IntegrationRegistry<br/>Vault"]
    end

    CLI2 --> API2
    DESK2 --> API2
    API2 --> KERNEL2
    KERNEL2 --> RUNTIME2
    KERNEL2 --> MEMORY2
    KERNEL2 --> TYPES2
    RUNTIME2 --> MEMORY2
    RUNTIME2 --> TYPES2
    KERNEL2 --> WIRE2
    KERNEL2 --> CHANNELS2
    KERNEL2 --> SKILLS2
    KERNEL2 --> HANDS2
    KERNEL2 --> EXT2
```

**Sources:** [Cargo.toml:1-18]()

---

## The `KernelHandle` Trait Pattern

A circular dependency between `openfang-runtime` (which needs to spawn sub-agents) and `openfang-kernel` (which drives the runtime loop) is resolved using a trait boundary:

- **`KernelHandle`** is a trait defined in `openfang-runtime`. [crates/openfang-kernel/src/kernel.rs:22-22]()
- **`OpenFangKernel`** in `openfang-kernel` implements `KernelHandle`. [crates/openfang-kernel/src/kernel.rs:60-60]()
- The runtime only holds an `Option<Arc<dyn KernelHandle>>`, never a concrete `OpenFangKernel`.
- Built-in tools that need kernel access (e.g., `agent_send`, `agent_spawn`) accept the handle and handle the `None` case gracefully.

**Figure 4: KernelHandle Trait Boundary**

```mermaid
classDiagram
    direction LR
    class KernelHandle {
        <<trait, openfang-runtime>>
        +spawn_agent(manifest)
        +send_to_agent(id, msg)
        +list_agents()
        +get_memory()
    }

    class OpenFangKernel {
        <<struct, openfang-kernel>>
        +registry: AgentRegistry
        +scheduler: AgentScheduler
        +workflows: WorkflowEngine
    }

    class run_agent_loop {
        <<fn, openfang-runtime>>
        kernel_handle: Option~Arc~dyn KernelHandle~~
    }

    OpenFangKernel ..|> KernelHandle : implements
    run_agent_loop --> KernelHandle : uses via Arc dyn
```

**Sources:** [crates/openfang-kernel/src/kernel.rs:17-25]()

---

## Communication Interfaces

OpenFang exposes 5 distinct communication interfaces, all converging on the same `OpenFangKernel` instance.

**Figure 5: Multi-Interface Communication Architecture**

```mermaid
graph TB
    subgraph Clients["External Clients"]
        Browser["Web Browser<br/>Dashboard SPA"]
        Terminal["Terminal<br/>openfang-cli"]
        IDE["IDE/Editor<br/>OpenAI SDK"]
        ChatApp["Chat Apps<br/>Telegram/Discord/Slack"]
    end
    
    subgraph APIServer["API Server (Axum)"]
        HTTP["HTTP Routes<br/>100+ endpoints"]
        WS["WebSocket<br/>/api/chat/ws"]
        SSE["SSE Streams<br/>/api/logs/stream"]
        OpenAICompat["OpenAI Compatible<br/>/v1/chat/completions"]
    end
    
    subgraph Middleware["Middleware Pipeline"]
        CORS["tower_http::cors"]
        Auth["Authentication<br/>Bearer/API key/Session"]
        RateLimit["governor<br/>GCRA rate limiting"]
        SecHeaders["Security Headers"]
    end
    
    subgraph ChannelBridge["Channel Bridge"]
        AdapterRegistry["40 channel types<br/>ChannelAdapter trait"]
    end
    
    subgraph KernelCore["Kernel"]
        KernelHandle["Arc&lt;OpenFangKernel&gt;"]
    end
    
    Browser --> HTTP
    Browser --> WS
    Terminal --> HTTP
    IDE --> OpenAICompat
    
    ChatApp --> AdapterRegistry
    
    HTTP --> CORS
    WS --> CORS
    OpenAICompat --> CORS
    
    CORS --> Auth
    Auth --> RateLimit
    RateLimit --> SecHeaders
    
    SecHeaders --> KernelHandle
    AdapterRegistry --> KernelHandle
```

**Sources:** [Cargo.toml:89-92](), [Cargo.toml:118-118]()

---

## Workspace-Wide Conventions

| Convention | Detail |
|---|---|
| **Resolver** | `resolver = "2"` at [Cargo.toml:2]() — enables per-crate feature unification |
| **Edition** | Rust 2021 across all crates at [Cargo.toml:22]() |
| **Minimum Rust version** | 1.75, enforced via `rust-version` at [Cargo.toml:25]() |
| **Error handling** | `thiserror` for library errors, `anyhow` for application errors at [Cargo.toml:39-40]() |
| **Async runtime** | `tokio` with `features = ["full"]` at [Cargo.toml:29]() |
| **Database** | `rusqlite` with `bundled` feature at [Cargo.toml:58]() |
| **HTTP server** | `axum` 0.8 with WebSocket support at [Cargo.toml:89]() |
| **WASM sandbox** | `wasmtime` 43 for tool isolation at [Cargo.toml:86]() |
| **Release profile** | LTO, `codegen-units = 1`, symbol stripping at [Cargo.toml:159-164]() |

**Sources:** [Cargo.toml:1-171]()

---

# Page: Workspace and Crate Structure

# Workspace and Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [crates/openfang-api/static/js/pages/runtime.js](crates/openfang-api/static/js/pages/runtime.js)
- [crates/openfang-channels/Cargo.toml](crates/openfang-channels/Cargo.toml)
- [crates/openfang-channels/src/dingtalk_stream.rs](crates/openfang-channels/src/dingtalk_stream.rs)
- [crates/openfang-channels/src/nextcloud.rs](crates/openfang-channels/src/nextcloud.rs)
- [crates/openfang-channels/src/router.rs](crates/openfang-channels/src/router.rs)
- [crates/openfang-cli/src/tui/screens/channels.rs](crates/openfang-cli/src/tui/screens/channels.rs)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [crates/openfang-kernel/Cargo.toml](crates/openfang-kernel/Cargo.toml)
- [crates/openfang-runtime/Cargo.toml](crates/openfang-runtime/Cargo.toml)
- [crates/openfang-skills/Cargo.toml](crates/openfang-skills/Cargo.toml)

</details>



This document describes the organization of the OpenFang workspace, which consists of 14 functional crates plus a build automation tool. It covers the purpose of each crate, their dependency relationships, shared workspace configuration, and build settings.

For information about how the kernel orchestrates these crates at runtime, see [2.2 Kernel and Runtime](). For details on the API server implementation, see [2.3 API Server and Middleware]().

**Sources:** [Cargo.toml:1-157]()

## Workspace Organization

OpenFang uses a Cargo workspace with resolver version 2, organizing its functionality into 14 specialized crates under the `crates/` directory, plus an `xtask` build automation crate. This structure promotes clear separation of concerns and enables independent testing and development of each subsystem.

### Workspace Structure

```mermaid
graph TB
    Root["openfang/<br/>Cargo.toml"]
    CratesDir["crates/"]
    XtaskDir["xtask/"]
    
    Root --> CratesDir
    Root --> XtaskDir
    
    CratesDir --> Types["openfang-types/<br/>Shared data structures"]
    CratesDir --> Memory["openfang-memory/<br/>Session storage"]
    CratesDir --> Runtime["openfang-runtime/<br/>LLM drivers"]
    CratesDir --> Wire["openfang-wire/<br/>Wire protocol"]
    CratesDir --> API["openfang-api/<br/>HTTP server"]
    CratesDir --> Kernel["openfang-kernel/<br/>Orchestration"]
    CratesDir --> CLI["openfang-cli/<br/>Command-line interface"]
    CratesDir --> Channels["openfang-channels/<br/>Channel adapters"]
    CratesDir --> Migrate["openfang-migrate/<br/>Data migration"]
    CratesDir --> Skills["openfang-skills/<br/>Skill marketplace"]
    CratesDir --> Desktop["openfang-desktop/<br/>Desktop app"]
    CratesDir --> Hands["openfang-hands/<br/>Autonomous agents"]
    CratesDir --> Extensions["openfang-extensions/<br/>Plugin system"]
    
    XtaskDir --> XtaskCrate["xtask/<br/>Build automation"]
```

**Sources:** [Cargo.toml:1-18]()

## Crate Categories

The 14 crates are organized into 7 functional categories:

| Category | Crates | Purpose |
|----------|--------|---------|
| **Core Runtime** | `openfang-kernel`<br/>`openfang-runtime`<br/>`openfang-memory` | Agent orchestration, LLM execution, and persistent storage |
| **Type System** | `openfang-types` | Shared data structures and message formats used across all crates |
| **API Layer** | `openfang-api`<br/>`openfang-wire` | HTTP/WebSocket server and serialization protocols |
| **User Interfaces** | `openfang-cli`<br/>`openfang-desktop` | Command-line and native desktop interfaces |
| **Capabilities** | `openfang-skills`<br/>`openfang-hands`<br/>`openfang-extensions` | External tool integration and autonomous agent packages |
| **Communication** | `openfang-channels` | Messaging platform adapters (Telegram, Discord, etc.) |
| **Migration** | `openfang-migrate` | Data import from other AI frameworks |

**Sources:** [Cargo.toml:3-17]()

## Core Runtime Crates

### openfang-kernel

The central orchestrator responsible for agent lifecycle management, event bus coordination, and subsystem integration. It depends on nearly all other functional crates to provide a unified `OpenFangKernel`.

**Key Components:**
- `AgentRegistry` for agent state management.
- `EventBus` for pub/sub messaging.
- `CapabilityManager` for tool permissions.
- `WorkflowEngine` for multi-step orchestration.
- `TriggerEngine` for event-based activation.

**Sources:** [crates/openfang-kernel/Cargo.toml:1-45](), [Cargo.toml:9]()

### openfang-runtime

Provides LLM driver implementations and the agent execution loop. It abstracts provider-specific logic into a unified interface and manages the agent execution environment.

**Key Components:**
- `LlmDriver` trait definition.
- `ModelCatalog` with 130+ models across 39 providers.
- `create_driver()` factory for provider instantiation.
- `WasmRuntime` for sandboxed tool execution using `wasmtime`. [crates/openfang-runtime/Cargo.toml:25]()

**Sources:** [Cargo.toml:6](), [crates/openfang-runtime/Cargo.toml:1-41]()

### openfang-memory

SQLite-backed persistence layer for session history and key-value storage. It utilizes `rusqlite` with the `bundled` feature for zero-dependency deployment.

**Key Components:**
- `MemorySubstrate` for session management.
- Canonical message history storage.
- Shared KV store for agent state.

**Sources:** [Cargo.toml:5](), [Cargo.toml:58]()

## Communication Crate

### openfang-channels

Unified abstraction over messaging platforms via the `ChannelAdapter` trait. It handles the translation between platform-specific protocols and the internal OpenFang event format. It includes a sophisticated `AgentRouter` to direct incoming traffic based on `AgentBinding` rules. [crates/openfang-channels/src/router.rs:28-45]()

**Key Components:**
- `ChannelAdapter` trait: Standardized interface for 40+ messaging platforms. [crates/openfang-cli/src/tui/screens/channels.rs:40-231]()
- `AgentRouter`: Priority-based routing (Bindings > Direct Route > User Default > System Default). [crates/openfang-channels/src/router.rs:141-187]()
- `DingTalkStreamAdapter`: WebSocket-based integration for enterprise messaging. [crates/openfang-channels/src/dingtalk_stream.rs:33-55]()
- `NextcloudAdapter`: OCS REST API integration with polling. [crates/openfang-channels/src/nextcloud.rs:33-68]()

**Sources:** [Cargo.toml:11](), [crates/openfang-channels/Cargo.toml:1-45](), [crates/openfang-channels/src/router.rs:1-187]()

## Type System and API Crates

### openfang-types

Foundation crate defining all shared data structures. It is the only crate with zero internal dependencies, serving as the "leaf" of the dependency graph.

**Sources:** [Cargo.toml:4]()

### openfang-api

Axum-based HTTP server providing REST API, WebSocket, and SSE endpoints. It serves as the primary interface for the CLI and Desktop apps.

**Sources:** [Cargo.toml:8](), [Cargo.toml:88-90]()

### openfang-wire

Serialization protocol supporting multiple formats. It handles the "over-the-wire" representation of `openfang-types`.

**Sources:** [Cargo.toml:7]()

## User Interface and Desktop

### openfang-cli

Command-line interface with 50+ commands. It acts as a client to the `openfang-api` daemon or can run the kernel directly in standalone mode.

**Sources:** [Cargo.toml:10](), [Cargo.toml:61-62](), [Cargo.toml:120-121]()

### openfang-desktop

Native desktop application built using Tauri 2.0. It uses a custom Content Security Policy (CSP) to secure the frontend while allowing local API communication. [crates/openfang-desktop/tauri.conf.json:10]()

**Sources:** [Cargo.toml:14](), [crates/openfang-desktop/tauri.conf.json:1-59]()

## Mapping Natural Language to Code Entities

The following diagrams bridge system concepts to specific code structures.

### Routing Logic Flow
```mermaid
graph TD
    Incoming["Incoming Message"] --> Adapter["ChannelAdapter::start()"]
    Adapter --> Router["AgentRouter::resolve()"]
    Router --> Bindings["AgentRouter::resolve_binding()"]
    Bindings --> Direct["AgentRouter::direct_routes"]
    Direct --> UserDef["AgentRouter::user_defaults"]
    UserDef --> ChanDef["AgentRouter::channel_defaults"]
    ChanDef --> SysDef["AgentRouter::default_agent"]
    SysDef --> Kernel["OpenFangKernel::dispatch()"]
```
**Sources:** [crates/openfang-channels/src/router.rs:141-187](), [crates/openfang-channels/src/dingtalk_stream.rs:163-173]()

### Dependency Hierarchy
```mermaid
graph BT
    subgraph "Execution"
        K["openfang-kernel"]
        R["openfang-runtime"]
        M["openfang-memory"]
    end
    subgraph "Transport"
        C["openfang-channels"]
        A["openfang-api"]
        W["openfang-wire"]
    end
    subgraph "Base"
        T["openfang-types"]
    end
    
    K --> R
    K --> M
    K --> C
    R --> T
    M --> T
    C --> T
    A --> K
    A --> W
    W --> T
```
**Sources:** [crates/openfang-kernel/Cargo.toml:9-16](), [crates/openfang-runtime/Cargo.toml:9-11](), [crates/openfang-channels/Cargo.toml:9]()

## Shared Workspace Configuration

The root `Cargo.toml` defines workspace-wide settings and dependency versions.

### Package Metadata

All crates inherit common metadata:

```toml
[workspace.package]
version = "0.6.0"
edition = "2021"
license = "Apache-2.0 OR MIT"
repository = "https://github.com/RightNow-AI/openfang"
rust-version = "1.75"
```

**Sources:** [Cargo.toml:20-25]()

### Release Profile Configuration

The workspace defines a highly optimized release profile for the production binary.

```toml
[profile.release]
lto = true              # Link-time optimization
codegen-units = 1       # Single codegen unit for maximum optimization
strip = true            # Strip debug symbols
opt-level = 3           # Maximum optimization
```

**Sources:** [Cargo.toml:159-164](), [Dockerfile:12-16]()

## Build Automation (xtask)

OpenFang uses the `xtask` pattern for workspace automation, managing tasks like asset bundling and cross-platform compilation.

**Sources:** [Cargo.toml:17]()

---

# Page: Kernel and Runtime

# Kernel and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/heartbeat.rs](crates/openfang-kernel/src/heartbeat.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/registry.rs](crates/openfang-kernel/src/registry.rs)
- [crates/openfang-kernel/src/wizard.rs](crates/openfang-kernel/src/wizard.rs)
- [crates/openfang-runtime/src/agent_context.rs](crates/openfang-runtime/src/agent_context.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/kernel_handle.rs](crates/openfang-runtime/src/kernel_handle.rs)
- [crates/openfang-runtime/src/lib.rs](crates/openfang-runtime/src/lib.rs)
- [crates/openfang-runtime/src/prompt_builder.rs](crates/openfang-runtime/src/prompt_builder.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)
- [crates/openfang-types/src/agent.rs](crates/openfang-types/src/agent.rs)

</details>



This document explains the **OpenFangKernel** and its runtime execution system. The kernel acts as the central orchestrator for all agent operations, managing subsystems for scheduling, events, workflows, triggers, and the core agent execution loop. The runtime handles the agent loop pipeline, LLM driver integration, prompt construction, and tool execution.

For information about the HTTP/WebSocket API layer that wraps the kernel, see [API Server and Middleware](2.3). For details on security controls and capability management, see [Security Architecture](2.5).

---

## OpenFangKernel: Central Orchestrator

The `OpenFangKernel` struct in [crates/openfang-kernel/src/kernel.rs:60-156]() serves as the main coordination layer for the entire system. It assembles all subsystems into a cohesive runtime and provides the primary API for agent operations.

### Kernel Architecture Diagram

```mermaid
graph TB
    subgraph "OpenFangKernel Core Fields"
        Config["config: KernelConfig [line 62]"]
        Registry["registry: AgentRegistry [line 64]"]
        Capabilities["capabilities: CapabilityManager [line 66]"]
        EventBus["event_bus: EventBus [line 68]"]
        Scheduler["scheduler: AgentScheduler [line 70]"]
        Memory["memory: Arc&lt;MemorySubstrate&gt; [line 72]"]
        Supervisor["supervisor: Supervisor [line 74]"]
        Workflows["workflows: WorkflowEngine [line 76]"]
        Triggers["triggers: TriggerEngine [line 78]"]
        Background["background: BackgroundExecutor [line 80]"]
        AuditLog["audit_log: Arc&lt;AuditLog&gt; [line 82]"]
        Metering["metering: Arc&lt;MeteringEngine&gt; [line 84]"]
        Driver["default_driver: Arc&lt;dyn LlmDriver&gt; [line 86]"]
        WasmSandbox["wasm_sandbox: WasmSandbox [line 88]"]
        Auth["auth: AuthManager [line 90]"]
    end
    
    subgraph "Registries & Catalogs"
        ModelCatalog["model_catalog: RwLock&lt;ModelCatalog&gt; [line 92]"]
        SkillRegistry["skill_registry: RwLock&lt;SkillRegistry&gt; [line 94]"]
        HandRegistry["hand_registry: HandRegistry [line 128]"]
        ExtensionRegistry["extension_registry: RwLock&lt;IntegrationRegistry&gt; [line 132]"]
    end
    
    subgraph "Execution Context"
        RunningTasks["running_tasks: DashMap&lt;AgentId, AbortHandle&gt; [line 105]"]
        McpConnections["mcp_connections: Mutex&lt;Vec&lt;McpConnection&gt;&gt; [line 107]"]
        McpTools["mcp_tools: Mutex&lt;Vec&lt;ToolDefinition&gt;&gt; [line 109]"]
        ProcessManager["process_manager: Arc&lt;ProcessManager&gt; [line 152]"]
    end
    
    subgraph "Tool Systems"
        WebCtx["web_ctx: WebToolsContext [line 115]"]
        BrowserCtx["browser_ctx: BrowserManager [line 117]"]
        MediaEngine["media_engine: MediaEngine [line 118]"]
        TtsEngine["tts_engine: TtsEngine [line 121]"]
        EmbeddingDriver["embedding_driver: Option&lt;Arc&lt;dyn EmbeddingDriver&gt;&gt; [line 125]"]
    end
    
    subgraph "Automation & Scheduling"
        CronScheduler["cron_scheduler: CronScheduler [line 140]"]
        ApprovalManager["approval_manager: ApprovalManager [line 142]"]
        AutoReplyEngine["auto_reply_engine: AutoReplyEngine [line 148]"]
        DeliveryTracker["delivery_tracker: DeliveryTracker [line 138]"]
    end
    
    subgraph "External Systems"
        SQLite["openfang.db<br/>SQLite database"]
        LLMProviders["39 LLM Providers<br/>130+ models"]
        MCPServers["MCP Servers<br/>stdio/SSE transport"]
        ChannelAdapters["40+ Channel Types<br/>Telegram/Discord/Slack"]
    end
    
    Memory --> SQLite
    Driver --> LLMProviders
    McpConnections --> MCPServers
    Registry --> RunningTasks
    ModelCatalog --> LLMProviders
```

**Sources:** [crates/openfang-kernel/src/kernel.rs:60-160]()

### Kernel Boot Process

The `boot_with_config()` method [crates/openfang-kernel/src/kernel.rs:503-1195]() initializes all subsystems in a specific order to ensure dependencies are satisfied. This process includes resolving LLM drivers, loading registries (Skills, Hands, Extensions), and restoring persisted agents from the database.

**Sources:** [crates/openfang-kernel/src/kernel.rs:503-1195]()

---

## Kernel Subsystems

### Agent Registry

The `AgentRegistry` [crates/openfang-kernel/src/registry.rs:8-15]() maintains the live agent fleet. It uses a `DashMap<AgentId, AgentEntry>` [crates/openfang-kernel/src/registry.rs:10]() for concurrent access and provides indexed lookups by name and tags [crates/openfang-kernel/src/registry.rs:12-14]().

**Sources:** [crates/openfang-kernel/src/kernel.rs:64](), [crates/openfang-kernel/src/registry.rs]()

### Heartbeat and Health Monitoring

The `heartbeat` module [crates/openfang-kernel/src/heartbeat.rs]() monitors agent responsiveness. It checks the `last_active` timestamp [crates/openfang-kernel/src/heartbeat.rs:4]() against a timeout threshold. If an agent is unresponsive, it publishes a `HealthCheckFailed` event and can attempt auto-recovery using the `RecoveryTracker` [crates/openfang-kernel/src/heartbeat.rs:74-121]().

**Sources:** [crates/openfang-kernel/src/heartbeat.rs]()

### Event Bus and Trigger Engine

The `EventBus` [crates/openfang-kernel/src/event_bus.rs]() provides publish-subscribe messaging, while the `TriggerEngine` [crates/openfang-kernel/src/triggers.rs]() enables event-driven automation.

**Sources:** [crates/openfang-kernel/src/kernel.rs:68](), [crates/openfang-kernel/src/kernel.rs:78](), [crates/openfang-kernel/src/triggers.rs]()

---

## Agent Execution Pipeline

### The Agent Loop

The core agent execution loop is implemented in `run_agent_loop()` [crates/openfang-runtime/src/agent_loop.rs:173-200](). This function orchestrates the complete agent execution cycle, handling message processing, memory recall, and tool execution.

#### Agent Loop Flow

```mermaid
flowchart TD
    Start["run_agent_loop() [line 173]"] --> RecallCheck{"embedding_driver<br/>available?"}
    
    RecallCheck -->|"Yes"| VectorRecall["recall_with_embedding_async()<br/>Vector similarity search"]
    RecallCheck -->|"No"| TextRecall["recall()<br/>BM25 text search"]
    
    VectorRecall --> BuildPrompt["prompt_builder::build_system_prompt()<br/>Inject recalled memories"]
    TextRecall --> BuildPrompt
    
    BuildPrompt --> AddUserMsg["session.messages.push()<br/>User message with ContentBlocks"]
    AddUserMsg --> LoopStart["for iteration in 0..MAX_ITERATIONS [line 35]"]
    
    LoopStart --> Recovery["recover_from_overflow()<br/>4-stage recovery pipeline"]
    Recovery --> Guard["apply_context_guard()<br/>Truncate oversized results"]
    Guard --> BuildRequest["CompletionRequest::new()<br/>model, messages, tools, max_tokens"]
    BuildRequest --> CallLLM["call_with_retry()<br/>Exponential backoff, 3 retries"]
    
    CallLLM --> CheckStop{"response.stop_reason"}
    
    CheckStop -->|"EndTurn"| ExtractText["Extract final response text"]
    CheckStop -->|"ToolUse"| ExecuteTools["execute_tool() [line 106]<br/>With capability check + approval"]
    CheckStop -->|"MaxTokens"| Continue["continuation_count++<br/>Append assistant message"]
    
    ExtractText --> ParseDirectives["Parse [[silent]], [[reply_to:...]]<br/>Extract directives from response"]
    ParseDirectives --> SaveSession["memory.save_session()<br/>Persist updated conversation"]
    SaveSession --> Return["AgentLoopResult [line 153]<br/>{ response, total_usage, iterations, cost_usd }"]
    
    ExecuteTools --> AppendResults["Append ToolResult ContentBlocks<br/>to session.messages"]
    AppendResults --> LoopGuard{"Loop detector<br/>Check circuit breaker"}
    LoopGuard -->|"Safe"| LoopStart
    LoopGuard -->|"Tripped"| Error["OpenFangError::Internal<br/>Loop detected"]
    
    Continue --> ContinuationLimit{"continuation_count<br/>< MAX_CONTINUATIONS (5)?"}
    ContinuationLimit -->|"Yes"| LoopStart
    ContinuationLimit -->|"No"| Return
```

**Sources:** [crates/openfang-runtime/src/agent_loop.rs:173-200](), [crates/openfang-runtime/src/agent_loop.rs:35-66]()

### Prompt Construction

The `prompt_builder` [crates/openfang-runtime/src/prompt_builder.rs]() assembles a structured system prompt from the `PromptContext` [crates/openfang-runtime/src/prompt_builder.rs:11-69](). This includes agent identity, tool call behavior, memory protocol, and available skills.

**Sources:** [crates/openfang-runtime/src/prompt_builder.rs]()

### Context Management

To prevent context window overflow, the runtime employs several strategies:
1. **Per-turn context loader**: `load_context_md` [crates/openfang-runtime/src/agent_context.rs:52]() reads `context.md` from the workspace each turn.
2. **Context Budgeting**: `apply_context_guard` [crates/openfang-runtime/src/context_budget.rs]() and `truncate_tool_result_dynamic` limit message size.
3. **Recovery Pipeline**: `recover_from_overflow` [crates/openfang-runtime/src/context_overflow.rs]() provides a multi-stage process to prune history when limits are reached.

**Sources:** [crates/openfang-runtime/src/agent_context.rs](), [crates/openfang-runtime/src/context_budget.rs](), [crates/openfang-runtime/src/context_overflow.rs]()

---

## Runtime Components

### Tool Execution

The `tool_runner` [crates/openfang-runtime/src/tool_runner.rs:106-124]() handles tool calls. It performs capability enforcement [crates/openfang-runtime/src/tool_runner.rs:133-144]() and applies an approval gate [crates/openfang-runtime/src/tool_runner.rs:152-165]() for sensitive operations like shell execution.

**Sources:** [crates/openfang-runtime/src/tool_runner.rs]()

### LLM Driver System

The `LlmDriver` trait [crates/openfang-runtime/src/llm_driver.rs:23-25]() abstracts different provider APIs. Errors are classified into categories like `ContextOverflow` or `RateLimit` in the `llm_errors` module [crates/openfang-runtime/src/llm_errors.rs]().

**Sources:** [crates/openfang-runtime/src/llm_driver.rs](), [crates/openfang-runtime/src/llm_errors.rs]()

### Inter-Agent Communication

Agents interact via the `KernelHandle` trait [crates/openfang-runtime/src/kernel_handle.rs:27-195](). This allows agents to spawn sub-agents, send messages to peers, and share memory without the runtime needing a direct dependency on the full kernel implementation.

**Sources:** [crates/openfang-runtime/src/kernel_handle.rs]()

---

## Key Kernel Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `spawn_agent()` | `fn(manifest: AgentManifest) -> Result<AgentId>` | Spawns a new agent from a manifest [src/kernel.rs:1198] |
| `send_message()` | `async fn(agent_id, message) -> Result<AgentLoopResult>` | Execute non-streaming agent loop [src/kernel.rs:1382] |
| `send_message_streaming()` | `fn(agent_id, message, handle) -> Result<(Receiver, JoinHandle)>` | Execute streaming agent loop [src/kernel.rs:1520] |

**Sources:** [crates/openfang-kernel/src/kernel.rs:1198-1923]()

---

# Page: API Server and Middleware

# API Server and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/openfang-api/Cargo.toml](crates/openfang-api/Cargo.toml)
- [crates/openfang-api/src/middleware.rs](crates/openfang-api/src/middleware.rs)
- [crates/openfang-api/src/openai_compat.rs](crates/openfang-api/src/openai_compat.rs)
- [crates/openfang-api/src/routes.rs](crates/openfang-api/src/routes.rs)
- [crates/openfang-api/src/server.rs](crates/openfang-api/src/server.rs)
- [crates/openfang-api/src/session_auth.rs](crates/openfang-api/src/session_auth.rs)
- [crates/openfang-api/src/ws.rs](crates/openfang-api/src/ws.rs)
- [crates/openfang-api/tests/api_integration_test.rs](crates/openfang-api/tests/api_integration_test.rs)
- [crates/openfang-kernel/tests/wasm_agent_integration_test.rs](crates/openfang-kernel/tests/wasm_agent_integration_test.rs)
- [docs/configuration.md](docs/configuration.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)

</details>



The API server provides the primary HTTP interface to OpenFang, exposing REST endpoints, WebSocket connections, and Server-Sent Events (SSE) streams. Built on the Axum web framework, it orchestrates the middleware pipeline, manages daemon lifecycle, and bridges external HTTP requests to the kernel's internal operations.

For information about the kernel's internal architecture, see [Kernel and Runtime](2.2). For details on WebSocket real-time chat and channel adapters, see [Communication Layer](2.4). For authentication mechanisms and RBAC, see [Security Architecture](2.5).

---

## Daemon Lifecycle and Initialization

The daemon is initialized through the `build_router()` and subsequent serving logic in `crates/openfang-api/src/server.rs`, which boots the kernel, starts background services, and runs the HTTP server until shutdown.

### Daemon Startup Sequence

```mermaid
graph TB
    Start["run_daemon()"] --> ParseAddr["Parse listen address"]
    ParseAddr --> WrapKernel["Wrap kernel in Arc"]
    WrapKernel --> StartBridge["channel_bridge::start_channel_bridge()"]
    StartBridge --> BuildState["Create AppState (Arc)"]
    
    BuildState --> ConfigCORS["Configure CorsLayer"]
    ConfigCORS --> BuildRouter["Router::new() with routes"]
    
    BuildRouter --> ApplyMiddleware["Layer with Trace, Compression, logging, auth"]
    ApplyMiddleware --> WriteDaemon["Write daemon.json"]
    WriteDaemon --> Serve["axum::serve()"]
    
    Serve --> WaitShutdown["Wait for shutdown_notify Signal"]
    WaitShutdown --> Cleanup["Clean up daemon.json"]
    Cleanup --> StopBridge["Stop channel bridges"]
    StopBridge --> ShutdownKernel["kernel.shutdown()"]
    
    subgraph "API Server Entities"
        BuildRouter
        ApplyMiddleware
        BuildState
    end
```

**Sources:** [crates/openfang-api/src/server.rs:37-130](), [crates/openfang-api/src/server.rs:41-55]()

### DaemonInfo File Management

The daemon writes a `DaemonInfo` struct to `~/.openfang/daemon.json` so the CLI can find the active process.

| Field | Type | Purpose |
|-------|------|---------|
| `pid` | `u32` | Process ID for liveness checks [crates/openfang-api/src/server.rs:23]() |
| `listen_addr` | `String` | HTTP server address (e.g., `127.0.0.1:4200`) [crates/openfang-api/src/server.rs:24]() |
| `started_at` | `String` | ISO 8601 timestamp [crates/openfang-api/src/server.rs:25]() |
| `version` | `String` | OpenFang version [crates/openfang-api/src/server.rs:26]() |
| `platform` | `String` | OS name [crates/openfang-api/src/server.rs:27]() |

**Sources:** [crates/openfang-api/src/server.rs:20-28]()

---

## Middleware Pipeline Architecture

All HTTP requests pass through a layered middleware pipeline. OpenFang uses standard `tower-http` layers alongside custom logic for security and observability.

```mermaid
graph LR
    Request["HTTP Request"] --> CORS["CorsLayer"]
    CORS --> Trace["TraceLayer"]
    Trace --> Compression["CompressionLayer"]
    Compression --> ReqLog["request_logging"]
    ReqLog --> RateLimit["gcra_limiter"]
    RateLimit --> Auth["auth middleware"]
    Auth --> Handler["axum::Router Handler"]
```

**Sources:** [crates/openfang-api/src/server.rs:15-131]()

### Request Logging Middleware

The `request_logging` middleware in `crates/openfang-api/src/middleware.rs` injects a unique request ID (UUID v4) and logs structured metadata.

- **Request ID:** Injected via `x-request-id` header [crates/openfang-api/src/middleware.rs:15-19]().
- **Latency Tracking:** Measures elapsed time using `std::time::Instant` [crates/openfang-api/src/middleware.rs:22-26]().
- **Structured Log:** Emits `info!` logs containing `request_id`, `method`, `path`, `status`, and `latency_ms` [crates/openfang-api/src/middleware.rs:29-36]().

**Sources:** [crates/openfang-api/src/middleware.rs:18-44]()

### Authentication Middleware

The `auth` middleware provides multi-layered credential validation. It supports Bearer tokens, API keys, and session-based authentication for the dashboard.

- **Public Endpoints:** Specific paths like `/api/health`, `/api/status`, and GET requests to `/api/agents` bypass authentication [crates/openfang-api/src/middleware.rs:98-140]().
- **Loopback Bypass:** The `/api/shutdown` endpoint is restricted to loopback IP addresses (`127.0.0.1` or `::1`) but skips token auth [crates/openfang-api/src/middleware.rs:87-90]().
- **Fail-Closed Policy:** If no `api_key` is configured, non-loopback requests are rejected with 401 unless `OPENFANG_ALLOW_NO_AUTH=1` is set [crates/openfang-api/src/middleware.rs:154-169]().
- **Credential Sources:**
    1. `Authorization: Bearer <token>` header [crates/openfang-api/src/middleware.rs:173-180]().
    2. `x-api-key` header [crates/openfang-api/src/middleware.rs:182-186]().
    3. `?token=` query parameter for SSE/WebSocket clients [crates/openfang-api/src/middleware.rs:188-193]().

**Sources:** [crates/openfang-api/src/middleware.rs:71-197]()

---

## AppState and Shared Resources

The `AppState` struct is the central synchronization point for the API server. It is wrapped in an `Arc` and shared across all Axum routes.

```mermaid
classDiagram
    class AppState {
        +Arc~OpenFangKernel~ kernel
        +Instant started_at
        +Option~Arc~PeerRegistry~~ peer_registry
        +Mutex~Option~BridgeManager~~ bridge_manager
        +RwLock~ChannelsConfig~ channels_config
        +Arc~Notify~ shutdown_notify
        +DashMap clawhub_cache
        +ProbeCache provider_probe_cache
        +Arc~RwLock~BudgetConfig~~ budget_config
    }
    AppState --> OpenFangKernel : Orchestrates
    AppState --> BridgeManager : Manages Adapters
    AppState --> ProbeCache : Health Checks
```

| Field | Purpose |
|-------|---------|
| `kernel` | Reference to the core engine for spawning agents and workflows [crates/openfang-api/src/routes.rs:26]() |
| `bridge_manager` | Mutex-protected manager for Telegram, Discord, and Slack bridges [crates/openfang-api/src/routes.rs:31]() |
| `clawhub_cache` | 120s TTL cache for marketplace data to prevent rate limits [crates/openfang-api/src/routes.rs:38]() |
| `provider_probe_cache` | Prevents blocking the API on slow local providers (Ollama/vLLM) [crates/openfang-api/src/routes.rs:42]() |
| `shutdown_notify` | Used to trigger graceful exit via the `/api/shutdown` endpoint [crates/openfang-api/src/routes.rs:35]() |

**Sources:** [crates/openfang-api/src/routes.rs:25-46]()

---

## Agent Lifecycle Handlers

The API provides high-level handlers for managing agent lifecycles, translating HTTP requests into kernel commands.

### Spawning an Agent (`spawn_agent`)

The `spawn_agent` handler in `crates/openfang-api/src/routes.rs` manages the transition from a manifest definition to a running agent instance.

1. **Template Resolution:** If a `template` name is provided, the server loads the manifest from the `agents/` directory [crates/openfang-api/src/routes.rs:55-84]().
2. **Signature Verification:** If `signed_manifest` is provided, the kernel verifies the Ed25519 signature before execution [crates/openfang-api/src/routes.rs:107-135]().
3. **Kernel Spawn:** The handler calls `state.kernel.spawn_agent(manifest)` [crates/openfang-api/src/routes.rs:149]().
4. **Bridge Registration:** The new agent is registered in the `BridgeManager` router so it can be reached via external channels [crates/openfang-api/src/routes.rs:152-154]().

**Sources:** [crates/openfang-api/src/routes.rs:49-171]()

### WebSocket Real-time Chat (`agent_ws`)

The WebSocket handler provides a persistent, bidirectional channel for agent interaction.

- **Per-IP Limits:** Enforces a maximum of 5 concurrent WebSocket connections per IP address using a global `DashMap` tracker [crates/openfang-api/src/ws.rs:38](), [crates/openfang-api/src/ws.rs:120-130]().
- **Auth Handshake:** Since browser WebSocket APIs cannot set custom headers, it accepts the API key via the `?token=` query parameter [crates/openfang-api/src/ws.rs:187-192]().
- **Streaming Events:** Translates `StreamEvent` from the `llm_driver` into JSON messages like `text_delta`, `typing`, and `response` [crates/openfang-api/src/ws.rs:8-13]().

**Sources:** [crates/openfang-api/src/ws.rs:1-200]()

---

## OpenAI-Compatible API

OpenFang implements a compatibility layer at `/v1/chat/completions` that allows standard OpenAI SDKs to interact with OpenFang agents.

- **Agent Resolution:** The `model` field in the request is used to find an agent by name, UUID, or the `openfang:<name>` prefix [crates/openfang-api/src/openai_compat.rs:162-184]().
- **Message Conversion:** Translates OpenAI-format messages into OpenFang's internal `Message` and `ContentBlock` types, including support for base64 image data URIs [crates/openfang-api/src/openai_compat.rs:188-220]().
- **Streaming Support:** Supports Server-Sent Events (SSE) for real-time token delivery to compatible clients [crates/openfang-api/src/openai_compat.rs:102-126]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:1-226]()

---

# Page: Communication Layer

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/lib.rs](crates/openfang-channels/src/lib.rs)
- [crates/openfang-channels/src/line.rs](crates/openfang-channels/src/line.rs)
- [crates/openfang-channels/src/mastodon.rs](crates/openfang-channels/src/mastodon.rs)
- [crates/openfang-channels/src/matrix.rs](crates/openfang-channels/src/matrix.rs)
- [crates/openfang-channels/src/mqtt.rs](crates/openfang-channels/src/mqtt.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/slack.rs](crates/openfang-channels/src/slack.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-channels/src/types.rs](crates/openfang-channels/src/types.rs)
- [crates/openfang-runtime/src/context_overflow.rs](crates/openfang-runtime/src/context_overflow.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



The Communication Layer provides multiple interfaces for interacting with OpenFang agents. It consists of four primary subsystems: **WebSocket** for real-time bidirectional chat, **HTTP REST API** for standard request/response operations, **Server-Sent Events** for streaming responses, and **Channel Adapters** for bridging external messaging platforms (Telegram, Discord, Slack, etc.). All interfaces converge on the kernel through the `ChannelBridgeHandle` trait and `OpenFangKernel` orchestration, ensuring consistent agent behavior across all entry points.

---

## WebSocket Real-Time Chat

The WebSocket interface provides a persistent bidirectional channel for streaming agent responses with typing indicators, lifecycle reactions, and low-latency message exchange. Each connection is bound to a single agent and supports in-band commands for session management.

### Connection Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Browser/Client"
    participant Upgrade as "agent_ws [ws.rs]"
    participant Auth as "Authentication"
    participant Tracker as "ws_tracker()"
    participant Socket as "WebSocket"
    participant Handler as "handle_agent_ws"
    participant Kernel as "OpenFangKernel"
    
    Client->>Upgrade: "GET /api/agents/:id/ws?token=..."
    Upgrade->>Auth: "Validate Bearer or ?token="
    Auth-->>Upgrade: "Authorized"
    Upgrade->>Tracker: "try_acquire_ws_slot(ip)"
    Tracker-->>Upgrade: "WsConnectionGuard"
    Note over Tracker: "Max 5 connections per IP"
    
    Upgrade->>Socket: "Upgrade HTTP → WebSocket"
    Socket-->>Handler: "Split into sender/receiver"
    
    Handler->>Client: "{'type':'connected', 'agent_id':'...'}"
    
    par Background Updates
        Handler->>Handler: "Spawn agent list updater"
        loop "Every 5 seconds"
            Handler->>Kernel: "registry.list()"
            Kernel-->>Handler: "agents[]"
            Handler->>Handler: "Hash comparison"
            Handler->>Client: "{'type':'agents_updated'}"
        end
    and Message Loop
        loop "Until idle timeout (30 min)"
            Client->>Handler: "{'type':'message', 'content':'...'}"
            Handler->>Handler: "Rate limit check (10/min)"
            Handler->>Kernel: "send_message_streaming()"
            Handler->>Client: "{'type':'typing', 'state':'start'}"
            Handler->>Client: "{'type':'text_delta', 'content':'...'}"
            Handler->>Client: "{'type':'response', ...}"
        end
    end
    
    Handler->>Client: "Close (idle timeout or client disconnect)"
    Handler->>Tracker: "Drop WsConnectionGuard"
```

**Sources:** `crates/openfang-api/src/ws.rs` (logic handled within `handle_agent_ws` and connection lifecycle management).

### Text Delta Debouncing

To reduce WebSocket frame overhead, the streaming forwarder buffers text deltas and flushes them based on timer or size thresholds.

1. **Timer-based**: 100ms after the first buffered character.
2. **Size-based**: Immediately when the buffer exceeds 200 characters.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Buffering: "StreamEvent::TextDelta"
    Buffering --> Buffering: "More deltas<br/>(buffer < 200 chars)"
    Buffering --> Flushing: "100ms timer fires<br/>OR buffer ≥ 200 chars"
    Buffering --> Flushing: "Non-text event"
    Flushing --> Idle: "send_json({'type':'text_delta'})"
    
    note right of Buffering
        flush_deadline = now + 100ms
        text_buffer += delta
    end note
```

**Sources:** `crates/openfang-api/src/ws.rs` (implementation of streaming event debouncing).

---

## Channel Adapters and Unified Bridge

OpenFang features a pluggable channel architecture supporting over 40 platforms. The `openfang-channels` crate provides the `ChannelAdapter` trait and a `BridgeManager` to orchestrate them.

### The ChannelAdapter Trait

The `ChannelAdapter` trait abstracts platform-specific protocols (WebSocket, Long-Polling, Webhooks, SSE) into a unified stream of `ChannelMessage` events [crates/openfang-channels/src/types.rs:222-229]().

```mermaid
classDiagram
    class ChannelAdapter {
        <<trait>>
        +name() &str
        +channel_type() ChannelType
        +start() Stream~ChannelMessage~
        +send(user, content) Result
        +send_typing(user) Result
        +send_reaction(user, msg_id, reaction) Result
    }
    
    class DiscordAdapter {
        -token: Zeroizing~String~
        -client: Client
        +start() Stream
    }
    
    class TelegramAdapter {
        -token: Zeroizing~String~
        -api_base_url: String
        +start() Stream
    }

    class FeishuAdapter {
        -app_id: String
        -connection_mode: FeishuConnectionMode
        +start() Stream
    }
    
    ChannelAdapter <|-- DiscordAdapter
    ChannelAdapter <|-- TelegramAdapter
    ChannelAdapter <|-- FeishuAdapter
```

**Sources:** [crates/openfang-channels/src/types.rs:222-229](), [crates/openfang-channels/src/telegram.rs:41-54](), [crates/openfang-channels/src/feishu.rs:190-220](), [crates/openfang-channels/src/slack.rs:26-44]().

### Bridge Wiring: KernelBridgeAdapter

The connection between the kernel and external channels is handled by `KernelBridgeAdapter` in `openfang-api` [crates/openfang-api/src/channel_bridge.rs:67-70](). It implements `ChannelBridgeHandle`, allowing adapters to trigger kernel actions.

| Function | Implementation Detail |
|----------|-----------------------|
| `send_message` | Calls `kernel.send_message()` and filters out `silent` responses [crates/openfang-api/src/channel_bridge.rs:74-85](). |
| `send_message_with_blocks` | Extracts text from `ContentBlock` vectors for memory recall [crates/openfang-api/src/channel_bridge.rs:87-112](). |
| `spawn_agent_by_name` | Resolves `agent.toml` from `~/.openfang/agents/{name}/` [crates/openfang-api/src/channel_bridge.rs:128-154](). |
| `list_models_text` | Groups available models by provider for display [crates/openfang-api/src/channel_bridge.rs:178-195](). |

**Sources:** [crates/openfang-api/src/channel_bridge.rs:66-175](), [crates/openfang-channels/src/bridge.rs:100-130]().

---

## Implementation Details: Diverse Adapters

OpenFang supports a wide array of connection protocols through its adapters:

### 1. Telegram (Long-Polling)
The `TelegramAdapter` implements long-polling via `getUpdates` with exponential backoff [crates/openfang-channels/src/telegram.rs:3-4](). It automatically registers available commands with `@BotFather` using `setMyCommands` during startup [crates/openfang-channels/src/telegram.rs:109-138]().

### 2. Feishu/Lark (Webhook & WebSocket)
The `FeishuAdapter` supports both standard Webhooks and a WebSocket "Long Connection" mode which avoids the need for a public IP [crates/openfang-channels/src/feishu.rs:14-15](). It handles complex rich-text (post) message parsing and AES-256-CBC event decryption [crates/openfang-channels/src/feishu.rs:7-13]().

### 3. Mastodon (Server-Sent Events)
The `MastodonAdapter` uses the Streaming API via Server-Sent Events (SSE) to receive real-time notifications and mentions [crates/openfang-channels/src/mastodon.rs:3-6]().

### 4. Line (Webhook & HMAC)
The `LineAdapter` uses an `axum` HTTP server to receive webhooks, validating the `X-Line-Signature` header using HMAC-SHA256 to ensure authenticity [crates/openfang-channels/src/line.rs:34-40]().

**Sources:** [crates/openfang-channels/src/telegram.rs:1-10](), [crates/openfang-channels/src/feishu.rs:1-15](), [crates/openfang-channels/src/mastodon.rs:1-6](), [crates/openfang-channels/src/line.rs:1-10]().

---

## Configuration and Overrides

The behavior of the communication layer is governed by `ChannelOverrides` which allow per-channel customization of policies and formatting [crates/openfang-types/src/config.rs:95-126]().

- **Policies**: Defines `DmPolicy` (Respond, AllowedOnly, Ignore) [crates/openfang-types/src/config.rs:30-38]() and `GroupPolicy` (All, MentionOnly, CommandsOnly, Ignore) [crates/openfang-types/src/config.rs:43-53]().
- **Formatting**: Supports multiple `OutputFormat` hints including `Markdown`, `TelegramHtml`, and `SlackMrkdwn` [crates/openfang-types/src/config.rs:80-92]().
- **Prefixing**: Can prefix outbound messages with the agent's name using `PrefixStyle` (Bracket, BoldBracket) [crates/openfang-types/src/config.rs:67-77]().

**Sources:** [crates/openfang-types/src/config.rs:28-126]().

---

## Communication Logic Diagram

This diagram bridges the conceptual "Messaging" space to the actual code entities in `openfang-channels` and `openfang-api`.

```mermaid
graph TB
    subgraph "External Platforms"
        Discord["Discord Gateway"]
        Telegram["Telegram API"]
        Mastodon["Mastodon SSE"]
    end

    subgraph "Adapter Layer (openfang-channels)"
        DA["DiscordAdapter"]
        TA["TelegramAdapter"]
        MA["MastodonAdapter"]
        
        DA -- "ChannelMessage" --> Bridge["BridgeManager"]
        TA -- "ChannelMessage" --> Bridge
        MA -- "ChannelMessage" --> Bridge
    end

    subgraph "Kernel Bridge (openfang-api)"
        KBA["KernelBridgeAdapter"]
        CBH["ChannelBridgeHandle (trait)"]
        
        KBA -- "implements" --> CBH
    end

    subgraph "Kernel (openfang-kernel)"
        OFK["OpenFangKernel"]
        Registry["AgentRegistry"]
    end

    Bridge -- "calls send_message()" --> KBA
    KBA -- "calls" --> OFK
    KBA -- "find_agent_by_name()" --> Registry
```

**Sources:** [crates/openfang-channels/src/bridge.rs:100-130](), [crates/openfang-api/src/channel_bridge.rs:66-72](), [crates/openfang-api/src/channel_bridge.rs:114-116]().

---

# Page: Security Architecture

# Security Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/middleware.rs](crates/openfang-api/src/middleware.rs)
- [crates/openfang-api/src/server.rs](crates/openfang-api/src/server.rs)
- [crates/openfang-api/src/ws.rs](crates/openfang-api/src/ws.rs)
- [crates/openfang-api/static/js/pages/approvals.js](crates/openfang-api/static/js/pages/approvals.js)
- [crates/openfang-api/tests/api_integration_test.rs](crates/openfang-api/tests/api_integration_test.rs)
- [crates/openfang-kernel/src/approval.rs](crates/openfang-kernel/src/approval.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/loop_guard.rs](crates/openfang-runtime/src/loop_guard.rs)
- [crates/openfang-runtime/src/sandbox.rs](crates/openfang-runtime/src/sandbox.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)

</details>



This document details OpenFang's defense-in-depth security model, which implements multiple layers of protection to secure the multi-agent orchestration system. The architecture addresses threats including unauthorized access, code injection, privilege escalation, data exfiltration, and resource exhaustion.

## Defense-in-Depth Overview

OpenFang implements a multi-layered security model where each layer provides independent protection.

**Security Architecture Diagram**

```mermaid
graph TB
    subgraph Layer1["Layer 1: Network Perimeter"]
        L1A["axum::Router<br/>build_router()"]
        L1B["middleware::auth()<br/>AuthState"]
        L1C["rate_limiter::create_rate_limiter<br/>GCRA algorithm"]
        L1D["ws::try_acquire_ws_slot<br/>MAX_WS_PER_IP = 5"]
    end
    
    subgraph Layer2["Layer 2: Request Validation"]
        L2A["MAX_ITERATIONS = 50<br/>agent_loop.rs"]
        L2B["phantom_action_detected()<br/>Hallucination check"]
        L2C["is_silent_token()<br/>NO_REPLY filtering"]
        L2D["tool_runner::normalize_tool_name()<br/>Alias resolution"]
    end
    
    subgraph Layer3["Layer 3: Capability System"]
        L3A["Capability enforcement<br/>deny-by-default"]
        L3B["execute_tool()<br/>allowed_tools check"]
        L3C["AgentManifest.capabilities<br/>Manifest schema"]
        L3D["is_shell_tool()<br/>Sensitive tool marking"]
    end
    
    subgraph Layer4["Layer 4: Execution Isolation"]
        L4A["WasmSandbox::new()<br/>fuel_limit metering"]
        L4B["GuestState<br/>Capability checking"]
        L4C["ApprovalManager<br/>resolve() / request_approval()"]
        L4D["Taint Tracking<br/>check_taint_shell_exec"]
    end
    
    subgraph Layer5["Layer 5: Resource Controls"]
        L5A["LoopGuard::check()<br/>Circuit breaking"]
        L5B["ContextBudget<br/>apply_context_guard()"]
        L5C["MAX_PENDING_PER_AGENT = 5<br/>Approval throttling"]
        L5D["MAX_RECENT_APPROVALS = 100<br/>History capping"]
    end
    
    subgraph Layer6["Layer 6: Audit & Monitoring"]
        L6A["request_logging()<br/>REQUEST_ID_HEADER"]
        L6B["LoopGuardStats<br/>Ping-pong detection"]
        L6C["tool_timeout_for()<br/>Execution timeouts"]
        L6D["ProviderCooldown<br/>Rate limit backoff"]
    end
    
    Attack["Potential Attack"] --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
    Layer4 --> Layer5
    Layer5 --> Layer6
    Layer6 --> Protected["Protected Execution"]
```

**Sources:** [crates/openfang-api/src/middleware.rs:71-140](), [crates/openfang-runtime/src/agent_loop.rs:34-100](), [crates/openfang-runtime/src/tool_runner.rs:132-157](), [crates/openfang-runtime/src/loop_guard.rs:149-157]()

---

## Layer 1: Network Perimeter

The outermost layer controls API access and enforces transport security via the `openfang-api` middleware stack and WebSocket handlers.

### Authentication Mechanisms
The `auth()` middleware and `agent_ws()` handler implement secure authentication using constant-time comparisons [crates/openfang-api/src/middleware.rs:183-195]().
*   **Bearer Token**: `Authorization: Bearer <key>` header [crates/openfang-api/src/middleware.rs:173-181]().
*   **WebSocket Auth**: Supports both headers and `?token=` query parameters for browser compatibility [crates/openfang-api/src/ws.rs:179-192]().
*   **Fail-Closed Policy**: If no `api_key` is configured, non-loopback requests are rejected by default unless `OPENFANG_ALLOW_NO_AUTH=1` is explicitly set [crates/openfang-api/src/middleware.rs:155-169]().

### Connection and Rate Limiting
*   **WebSocket Throttling**: Limits to 5 concurrent connections per IP address via `ws_tracker()` [crates/openfang-api/src/ws.rs:38-41]().
*   **API Rate Limiting**: Uses a GCRA (Generic Cell Rate Algorithm) via `rate_limiter::create_rate_limiter()` [crates/openfang-api/src/server.rs:156-156]().

**Sources:** [crates/openfang-api/src/middleware.rs:71-200](), [crates/openfang-api/src/ws.rs:136-197](), [crates/openfang-api/src/server.rs:144-156]()

---

## Layer 2: Request Validation & Hallucination Defense

### Agent Loop Safety
The core `agent_loop.rs` contains logic to prevent common LLM security failures:
*   **Phantom Actions**: `phantom_action_detected()` checks if the LLM claims to have sent messages or files without actually calling the corresponding tools [crates/openfang-runtime/src/agent_loop.rs:70-87]().
*   **Silent Completion**: Detects `NO_REPLY` or `[SILENT]` tokens to prevent unintended tool execution on empty responses [crates/openfang-runtime/src/agent_loop.rs:91-94]().
*   **Iteration Limits**: Hard cap of 50 iterations per loop to prevent infinite recursion [crates/openfang-runtime/src/agent_loop.rs:35-35]().

**Sources:** [crates/openfang-runtime/src/agent_loop.rs:34-94]()

---

## Layer 3: Capability System

OpenFang uses a **deny-by-default** capability model. Agents are only granted tools explicitly listed in their `AgentManifest`.

### Tool Enforcement
The `execute_tool()` function in `tool_runner.rs` serves as the primary enforcement point:
*   **Allowlist Check**: Rejects any tool not present in the `allowed_tools` list [crates/openfang-runtime/src/tool_runner.rs:133-144]().
*   **Name Normalization**: Resolves hallucinated tool aliases to canonical names before checking permissions [crates/openfang-runtime/src/tool_runner.rs:130-130]().

### Risk Classification
The `ApprovalManager` classifies tools into risk levels:
*   **Critical**: `shell_exec` [crates/openfang-kernel/src/approval.rs:163-163]().
*   **High**: `file_write`, `file_delete` [crates/openfang-kernel/src/approval.rs:164-164]().
*   **Medium**: `web_fetch`, `browser_navigate` [crates/openfang-kernel/src/approval.rs:165-165]().

**Sources:** [crates/openfang-runtime/src/tool_runner.rs:109-144](), [crates/openfang-kernel/src/approval.rs:161-168]()

---

## Layer 4: Execution Isolation

### WASM Sandboxing
Untrusted skills are executed in a `WasmSandbox` using `wasmtime` with strict constraints:
*   **Resource Metering**: Uses "fuel" to limit CPU instruction budget [crates/openfang-runtime/src/sandbox.rs:171-175]().
*   **Memory Isolation**: Linear memory is reserved and isolated per instance [crates/openfang-runtime/src/sandbox.rs:51-51]().
*   **Capability-Based Imports**: Host functions are only available if the `GuestState` contains the required `Capability` [crates/openfang-runtime/src/sandbox.rs:59-68]().

### Taint Tracking
To prevent data exfiltration and command injection, `tool_runner.rs` implements taint analysis:
*   **Shell Taint**: Blocks shell metacharacters and suspicious patterns (e.g., `curl | sh`) in tool inputs [crates/openfang-runtime/src/tool_runner.rs:37-57]().
*   **Network Taint**: Detects secrets (API keys, tokens) in URLs before allowing `net_fetch` [crates/openfang-runtime/src/tool_runner.rs:64-85]().

**Sources:** [crates/openfang-runtime/src/sandbox.rs:33-68](), [crates/openfang-runtime/src/tool_runner.rs:37-85]()

---

## Layer 5: Resource Controls & Human-in-the-Loop

### Approval Management
The `ApprovalManager` gates dangerous operations behind human consent using `tokio::sync::oneshot` channels to block execution [crates/openfang-kernel/src/approval.rs:69-76]().
*   **Bypass Logic**: If `ExecPolicy` is set to `Full`, approval is automatically bypassed for shell tools to honor user configuration [crates/openfang-runtime/src/tool_runner.rs:152-164]().
*   **Pending Limits**: Max 5 pending requests per agent to prevent resource exhaustion [crates/openfang-kernel/src/approval.rs:13-13]().

### Loop Guard & Circuit Breaking
The `LoopGuard` detects infinite tool loops (e.g., an agent trying the same failing command repeatedly):
*   **Hash Counting**: Tracks identical (tool + params) calls [crates/openfang-runtime/src/loop_guard.rs:105-105]().
*   **Ping-Pong Detection**: Identifies alternating A-B-A-B patterns [crates/openfang-runtime/src/loop_guard.rs:11-12]().
*   **Circuit Breaker**: Terminates the loop if global tool call thresholds are exceeded [crates/openfang-runtime/src/loop_guard.rs:150-157]().

**Approval Sequence**
```mermaid
sequenceDiagram
    participant Agent as "agent_loop.rs"
    participant TR as "tool_runner.rs"
    participant AM as "ApprovalManager"
    participant UI as "approvals.js"

    Agent->>TR: execute_tool(tool_name, input)
    TR->>AM: requires_approval(tool_name)
    AM-->>TR: true
    TR->>AM: request_approval(req)
    Note over AM: Blocks on oneshot channel
    UI->>AM: resolve(id, Approved)
    AM-->>TR: ApprovalDecision::Approved
    TR->>TR: Actual tool execution
    TR-->>Agent: ToolResult
```

**Sources:** [crates/openfang-kernel/src/approval.rs:53-126](), [crates/openfang-runtime/src/loop_guard.rs:1-82](), [crates/openfang-runtime/src/tool_runner.rs:146-165]()

---

## Code Entity Mapping

This diagram bridges the high-level security concepts to the specific Rust entities implementing them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Auth["Authentication"]
        Isol["Isolation"]
        HITL["Human-in-the-loop"]
        Loop["Loop Prevention"]
    end

    subgraph "Code Entity Space"
        MA["middleware::auth()"]
        WS["ws::agent_ws()"]
        SB["WasmSandbox"]
        TR["tool_runner::execute_tool()"]
        AP["ApprovalManager"]
        LG["LoopGuard"]
    end

    Auth --- MA
    Auth --- WS
    Isol --- SB
    Isol --- TR
    HITL --- AP
    Loop --- LG
```

**Sources:** [crates/openfang-api/src/middleware.rs:71-75](), [crates/openfang-api/src/ws.rs:141-148](), [crates/openfang-runtime/src/sandbox.rs:98-100](), [crates/openfang-runtime/src/loop_guard.rs:102-102](), [crates/openfang-kernel/src/approval.rs:18-18]()

---

# Page: Frontend Dashboard

# Frontend Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/types.rs](crates/openfang-api/src/types.rs)
- [crates/openfang-api/src/webchat.rs](crates/openfang-api/src/webchat.rs)
- [crates/openfang-api/static/css/components.css](crates/openfang-api/static/css/components.css)
- [crates/openfang-api/static/css/layout.css](crates/openfang-api/static/css/layout.css)
- [crates/openfang-api/static/css/theme.css](crates/openfang-api/static/css/theme.css)
- [crates/openfang-api/static/index_body.html](crates/openfang-api/static/index_body.html)
- [crates/openfang-api/static/index_head.html](crates/openfang-api/static/index_head.html)
- [crates/openfang-api/static/js/app.js](crates/openfang-api/static/js/app.js)
- [crates/openfang-api/static/js/katex.js](crates/openfang-api/static/js/katex.js)
- [crates/openfang-api/static/js/pages/agents.js](crates/openfang-api/static/js/pages/agents.js)
- [crates/openfang-api/static/js/pages/chat.js](crates/openfang-api/static/js/pages/chat.js)
- [crates/openfang-api/static/manifest.json](crates/openfang-api/static/manifest.json)
- [crates/openfang-api/static/sw.js](crates/openfang-api/static/sw.js)

</details>



## Purpose and Scope

The Frontend Dashboard is OpenFang's web-based user interface, implemented as a single-page application (SPA) using Alpine.js. It provides interactive access to all kernel functionality through a browser, including agent chat, system monitoring, configuration management, and automation workflows. 

The dashboard is served by the `openfang-api` crate as embedded static assets, ensuring a single-binary deployment model. It communicates with the backend via REST endpoints and uses WebSockets for real-time streaming of agent execution phases and chat messages.

Sources: `[crates/openfang-api/src/webchat.rs:1-13]()`, `[crates/openfang-api/static/js/app.js:1-2]()`

---

## Architecture Overview

The dashboard is a static HTML/JavaScript application served by the Axum API server. It follows a component-based architecture where each page is an Alpine.js component with its own state and lifecycle, all managed under a root `app` data object.

### Component Stack

```mermaid
graph TB
    subgraph "Browser Runtime"
        IndexHTML["index_body.html<br/>Alpine.js SPA Root<br/>x-data='app'"]
        AppStore["Alpine.store('app')<br/>Global State Manager"]
        
        subgraph "Page Components"
            OverviewPage["overviewPage<br/>(overview.js)"]
            AgentsPage["agentsPage<br/>(agents.js)"]
            ChatPage["chatPage<br/>(chat.js)"]
            SettingsPage["settingsPage<br/>(settings.js)"]
            WorkflowsPage["workflowsPage<br/>(workflows.js)"]
        end
        
        APIClient["OpenFangAPI<br/>(api.js)"]
    end

    subgraph "Backend (Axum)"
        StaticRouter["webchat_page()"]
        APIRouter["/api/* Routes"]
        WSHandler["WebSocket Handler"]
    end

    IndexHTML --> AppStore
    IndexHTML --> PageComponents
    PageComponents --> APIClient
    APIClient --> APIRouter
    ChatPage --> WSHandler
    StaticRouter -.->|"include_str!"| IndexHTML
```

Sources: `[crates/openfang-api/src/webchat.rs:88-115]()`, `[crates/openfang-api/static/index_body.html:1-2]()`, `[crates/openfang-api/static/js/app.js:123-130]()`

### File Structure and Embedding

The dashboard is composed of static assets in `crates/openfang-api/static/` which are concatenated at compile-time into a single HTML string using `include_str!`.

| File Type | Path | Role |
|------|---------|-------------|
| **HTML** | `index_head.html`, `index_body.html` | Defines the DOM structure and Alpine.js entry points. |
| **Styles** | `css/theme.css`, `css/layout.css`, `css/components.css` | Premium design system with CSS variables for theming. |
| **Core JS** | `js/api.js`, `js/app.js` | Global API client (`OpenFangAPI`) and the main Alpine store. |
| **Page JS** | `js/pages/*.js` | Modular logic for specific dashboard panels (e.g., `wizard.js`, `logs.js`). |
| **Vendor** | `vendor/*.min.js` | Local copies of `alpine.js`, `marked.js`, `highlight.js`, and `chart.js`. |

Sources: `[crates/openfang-api/src/webchat.rs:117-192]()`, `[crates/openfang-api/static/css/components.css:1-20]()`

---

## State Management

The dashboard uses Alpine.js reactive state management with a global store (`$store.app`) and per-page component state.

### Global Application Store

The `app` store handles system-wide state such as connectivity, authentication, and global UI modes.

| Variable | Type | Description |
|----------|------|-------------|
| `connected` | boolean | Overall backend reachability status. |
| `wsConnected` | boolean | Active WebSocket handshake status. |
| `authMode` | string | Either `'apikey'` or `'session'` based on server config. |
| `focusMode` | boolean | Toggles sidebar visibility for distraction-free interaction. |
| `pendingApprovalCount` | number | Real-time count of agent actions awaiting user confirmation. |

Sources: `[crates/openfang-api/static/js/app.js:128-144]()`, `[crates/openfang-api/static/index_body.html:49-56]()`

### Authentication Flow

The dashboard supports two primary authentication modes, triggered when the API returns a `401 Unauthorized` status.

1.  **API Key Mode**: The user enters a key which is stored in `localStorage` and sent via `Authorization: Bearer` headers.
2.  **Session Mode**: A standard username/password login that relies on server-side credentials.

Sources: `[crates/openfang-api/static/index_body.html:4-27]()`, `[crates/openfang-api/static/js/app.js:124-126]()`, `[crates/openfang-api/static/js/api.js:163-174]()`

---

## Chat and Real-time Communication

The Chat interface is the primary interaction point. It uses a hybrid approach: REST for fetching history and WebSockets for live execution streaming.

### Chat Interface Logic

The `chatPage` component (defined in `chat.js`) manages the message history and tool execution states. It renders markdown using `marked.js` and LaTeX via `katex.js`.

```mermaid
graph TD
    subgraph "Message Rendering Pipeline"
        RawMsg["Raw WebSocket Event"]
        Markdown["renderMarkdown(text)<br/>(app.js)"]
        LaTeX["renderLatex(el)<br/>(katex.js)"]
        Highlight["highlight.js<br/>(vendor/highlight.min.js)"]
        FinalUI["Chat Bubble DOM"]
    end

    subgraph "Tool Visualization"
        ToolEvent["StreamEvent::ToolUseStart"]
        ToolIcon["toolIcon(toolName)<br/>(app.js)"]
        ToolCard["div.tool-card<br/>(index_body.html)"]
    end

    RawMsg --> Markdown
    Markdown --> LaTeX
    LaTeX --> Highlight
    Highlight --> FinalUI
    ToolEvent --> ToolIcon
    ToolIcon --> ToolCard
```

Sources: `[crates/openfang-api/static/js/app.js:24-67]()`, `[crates/openfang-api/static/js/katex.js:62-84]()`, `[crates/openfang-api/static/js/app.js:81-120]()`

### Tool Visualization

Tool execution is visualized using dynamic icons and status indicators. The `toolIcon` function returns category-specific SVGs based on the tool name prefix (e.g., `file_`, `shell`, `memory_`).

| Category | Prefix Match | SVG Icon |
|----------|--------------|----------|
| Files | `file_`, `directory_` | Folder/File Icon |
| Shell | `shell`, `exec_` | Terminal Icon |
| Memory | `memory_`, `knowledge_` | Book Icon |
| Agents | `agent_` | User/Group Icon |

Sources: `[crates/openfang-api/static/js/app.js:81-120]()`

---

## Agent Management and Spawn Wizard

The `agentsPage` component handles the lifecycle of agents, including a multi-step wizard for spawning new instances.

### Agent Spawn Logic

The dashboard provides a `wizard` mode for configuring agents without writing TOML manually. It includes personality presets (Professional, Friendly, Technical, etc.) and tool capability profiles (Minimal, Coding, Research, etc.).

| Preset | Soul Content Snippet |
|--------|----------------------|
| **Professional** | "Communicate in a clear, professional tone... Prioritize accuracy over personality." |
| **Friendly** | "Be warm, approachable, and conversational... Add personality to your responses." |
| **Concise** | "Be extremely brief and to the point. No filler, no pleasantries." |

Sources: `[crates/openfang-api/static/js/pages/agents.js:56-63]()`, `[crates/openfang-api/static/js/pages/agents.js:105-115]()`

---

## Navigation and Routing

The dashboard uses a hash-based router within the `navigate(page)` function. This function updates the `page` state variable, which Alpine.js uses to conditionally render templates via `x-if`.

### Sidebar Navigation Mapping

| Label | Target Page | Component Data |
|-------|-------------|----------------|
| **Overview** | `overview` | `overviewPage` |
| **Chat** | `agents` | `agentsPage` (contains `chatPage`) |
| **Sessions** | `sessions` | `sessionsPage` |
| **Approvals** | `approvals` | `approvalsPage` |
| **Comms** | `comms` | `commsPage` |

Sources: `[crates/openfang-api/static/index_body.html:58-90]()`, `[crates/openfang-api/static/js/app.js:151-165]()`

---

## Theming and UI Components

OpenFang uses a premium CSS component system defined in `components.css` and `theme.css`.

### Theme Switching
The `setTheme(mode)` function toggles between `light`, `dark`, and `system`. It updates the `:data-theme` attribute on the `<body>` tag, which shifts CSS variables like `--bg`, `--text`, and `--accent`.

Sources: `[crates/openfang-api/static/index_body.html:1-2]()`, `[crates/openfang-api/static/index_body.html:42-47]()`

### Key UI Classes
*   `.card`: Standard container with transitions and hover effects.
*   `.badge-*`: Standardized status indicators for agent states (`badge-running`, `badge-crashed`, `badge-terminated`).
*   `.btn-primary / .btn-ghost`: Standardized action buttons with interactive states.

Sources: `[crates/openfang-api/static/css/components.css:4-52]()`, `[crates/openfang-api/static/css/components.css:131-143]()`

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/heartbeat.rs](crates/openfang-kernel/src/heartbeat.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/registry.rs](crates/openfang-kernel/src/registry.rs)
- [crates/openfang-kernel/src/wizard.rs](crates/openfang-kernel/src/wizard.rs)
- [crates/openfang-runtime/src/agent_context.rs](crates/openfang-runtime/src/agent_context.rs)
- [crates/openfang-runtime/src/lib.rs](crates/openfang-runtime/src/lib.rs)
- [crates/openfang-runtime/src/prompt_builder.rs](crates/openfang-runtime/src/prompt_builder.rs)
- [crates/openfang-types/src/agent.rs](crates/openfang-types/src/agent.rs)

</details>



The OpenFang agent system provides a unified orchestration layer for spawning, managing, and executing autonomous and reactive AI agents. The system abstracts model providers, tool execution, and session persistence into a standardized lifecycle managed by the `OpenFangKernel` [crates/openfang-kernel/src/kernel.rs:60-149]().

For deep dives into specific subsystems, see the following child pages:
*   [Agent Lifecycle and Execution](#3.1) — Spawning process, execution loops, state management, and the heartbeat monitor.
*   [Agent Configuration Reference](#3.2) — `AgentManifest` schema, `AgentIntent` wizardry, and the 30+ bundled templates.
*   [Tool System and Capabilities](#3.3) — Permission gates, `ToolProfile` filtering, and capability grants.
*   [Memory and Sessions](#3.4) — SQLite persistence, `context.md` loading, and shared KV stores.
*   [Workflows and Automation](#3.5) — Multi-step plans, cron triggers, and approval flows.

---

## Agents vs. Hands

OpenFang distinguishes between **Agents** (flexible, conversation-driven units) and **Hands** (pre-configured, autonomous capability packages).

| Feature | Agent | Hand |
| :--- | :--- | :--- |
| **Definition** | `AgentManifest` (TOML) [crates/openfang-types/src/agent.rs:242-260]() | `HandRegistry` [crates/openfang-kernel/src/kernel.rs:128]() |
| **Trigger** | Reactive (User/API) or Scheduled [crates/openfang-types/src/agent.rs:228-240]() | Event-driven / Autonomous [crates/openfang-kernel/src/kernel.rs:77-78]() |
| **Persistence** | Session-based history [crates/openfang-types/src/agent.rs:149-171]() | Global capability state |
| **Location** | `agents/` directory templates | Compiled into `openfang-hands` crate |

Sources: [crates/openfang-kernel/src/kernel.rs:60-149](), [crates/openfang-types/src/agent.rs:1-240]()

---

## Agent Structure and Identity

An agent is an instance of an `AgentManifest`. When spawned, the `OpenFangKernel` assigns a unique `AgentId` [crates/openfang-types/src/agent.rs:111-127]() and registers it in the `AgentRegistry` [crates/openfang-kernel/src/registry.rs:8-15]().

### Core Components
*   **Identity**: Defined by `name`, `system_prompt`, and personality files like `SOUL.md` and `IDENTITY.md` which are assembled by the `PromptBuilder` [crates/openfang-runtime/src/prompt_builder.rs:71-180]().
*   **Module Type**: Determines execution environment (e.g., `builtin:chat`, `wasm`, or `python`) [crates/openfang-kernel/src/kernel.rs:26-28]().
*   **Context Refresh**: Agents can load a `context.md` file per-turn to ingest external updates from cron jobs or scripts [crates/openfang-runtime/src/agent_context.rs:52-89]().
*   **Capabilities**: A security manifest defining which tools, network patterns, and memory namespaces the agent can access [crates/openfang-types/src/agent.rs:169]().

### Model Routing
Agents can use a `ModelRoutingConfig` to dynamically switch models based on query complexity, using `simple_threshold` and `complex_threshold` to optimize performance and cost [crates/openfang-types/src/agent.rs:42-67]().

**Diagram: Agent Entity Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserMsg["'Write a script'"]
        AgentIdentity["'Senior Coder'"]
        NLIntent["Natural Language Intent"]
    end

    subgraph "Code Entity Space"
        AK["OpenFangKernel"]
        AM["AgentManifest"]
        AL["run_agent_loop"]
        AS["AgentState"]
        SW["SetupWizard"]
        
        AK -- "manages" --> AM
        AM -- "defines" --> AS
        UserMsg -- "triggers" --> AL
        AL -- "reads" --> AgentIdentity
        NLIntent -- "processed by" --> SW
        SW -- "generates" --> AM
    end

    [crates/openfang-kernel/src/kernel.rs:60-149]()
    [crates/openfang-types/src/agent.rs:172-186]()
    [crates/openfang-runtime/src/agent_loop.rs:17-19]()
    [crates/openfang-kernel/src/wizard.rs:50-150]()
```

Sources: [crates/openfang-kernel/src/kernel.rs:1-149](), [crates/openfang-types/src/agent.rs:41-147](), [crates/openfang-kernel/src/wizard.rs:1-150]()

---

## Lifecycle and Execution Modes

The kernel tracks agents through five primary states: `Created`, `Running`, `Suspended`, `Terminated`, and `Crashed` [crates/openfang-types/src/agent.rs:172-186]().

### Execution Modes (`AgentMode`)
The operational mode determines tool availability at runtime:
*   **Observe**: Read-only; no tools allowed [crates/openfang-types/src/agent.rs:192]().
*   **Assist**: Restricted to read-only tools like `file_read`, `web_search`, and `memory_recall` [crates/openfang-types/src/agent.rs:193-195]().
*   **Full**: Unrestricted access to all granted tools [crates/openfang-types/src/agent.rs:196-198]().

### Scheduling Patterns (`ScheduleMode`)
*   **Reactive**: Wakes on message [crates/openfang-types/src/agent.rs:231]().
*   **Periodic**: Runs on a `cron` schedule [crates/openfang-types/src/agent.rs:233]().
*   **Proactive**: Monitors conditions/thresholds to act autonomously [crates/openfang-types/src/agent.rs:235]().

### Heartbeat and Recovery
For 24/7 operation, the `HeartbeatMonitor` periodically checks the `last_active` timestamp of agents [crates/openfang-kernel/src/heartbeat.rs:1-10](). If an agent becomes unresponsive or enters a `Crashed` state, the `RecoveryTracker` manages automatic restarts up to a configured `max_recovery_attempts` [crates/openfang-kernel/src/heartbeat.rs:74-121]().

**Diagram: Execution Flow and State Transitions**

```mermaid
stateDiagram-v2
    [*] --> "Created" : "spawn_agent()"
    "Created" --> "Running" : "run_agent_loop()"
    "Running" --> "Suspended" : "pause()"
    "Suspended" --> "Running" : "resume()"
    "Running" --> "Crashed" : "LlmError / Runtime Panic"
    "Crashed" --> "Running" : "Heartbeat Recovery"
    "Running" --> "Terminated" : "kill_agent()"
    "Terminated" --> [*]

    note right of "Running"
        "AgentMode::filter_tools()"
        "ScheduleMode::Periodic"
        "check_agents() monitor"
    end
```

Sources: [crates/openfang-kernel/src/kernel.rs:17-36](), [crates/openfang-types/src/agent.rs:172-236](), [crates/openfang-kernel/src/heartbeat.rs:139-186]()

---

## Capability and Tool Enforcement

Security is enforced via the `CapabilityManager` [crates/openfang-kernel/src/kernel.rs:65-66](). Before any tool is executed in the `run_agent_loop`, the system checks the agent's manifest against the requested action.

*   **Tool Filtering**: The `AgentMode::filter_tools` function strips unauthorized tools from the LLM's view [crates/openfang-types/src/agent.rs:202-223]().
*   **Autonomous Guardrails**: For 24/7 agents, `AutonomousConfig` defines `max_iterations`, `quiet_hours`, and `max_restarts` to prevent runaway loops [crates/openfang-types/src/agent.rs:69-95]().
*   **Hook System**: The kernel supports `HookEvent` types (e.g., `BeforeToolCall`, `AfterToolCall`) allowing external logic to intercept or block agent actions [crates/openfang-types/src/agent.rs:98-109]().

For details on tool implementation, see [Tool System and Capabilities](#3.3).

Sources: [crates/openfang-kernel/src/kernel.rs:65-66](), [crates/openfang-types/src/agent.rs:188-223](), [crates/openfang-types/src/agent.rs:98-109]()

---

# Page: Agent Lifecycle and Execution

# Agent Lifecycle and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/heartbeat.rs](crates/openfang-kernel/src/heartbeat.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/registry.rs](crates/openfang-kernel/src/registry.rs)
- [crates/openfang-kernel/src/wizard.rs](crates/openfang-kernel/src/wizard.rs)
- [crates/openfang-runtime/src/agent_context.rs](crates/openfang-runtime/src/agent_context.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/lib.rs](crates/openfang-runtime/src/lib.rs)
- [crates/openfang-runtime/src/prompt_builder.rs](crates/openfang-runtime/src/prompt_builder.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)
- [crates/openfang-types/src/agent.rs](crates/openfang-types/src/agent.rs)

</details>



This page describes the end-to-end lifecycle of an AI agent in OpenFang, from initial spawning and registry management to the core execution loop and eventual termination. It covers how the kernel orchestrates these phases and how different execution modes (reactive, continuous, proactive) are implemented.

---

## Agent Spawning and Registry

Agents are spawned by the `OpenFangKernel` using an `AgentManifest`. When an agent is spawned, it is assigned a unique `AgentId` and registered in the `AgentRegistry`, which maintains the mapping between IDs, names, and current operational states. For natural language setup, the `SetupWizard` can generate these manifests from user intent.

**Diagram: Agent Spawning Data Flow**

```mermaid
sequenceDiagram
    participant U as "User/API"
    participant W as "SetupWizard [wizard.rs]"
    participant K as "OpenFangKernel [kernel.rs]"
    participant R as "AgentRegistry [registry.rs]"
    participant M as "MemorySubstrate [memory_substrate.rs]"
    participant S as "Supervisor [supervisor.rs]"

    U->>W: "NL Intent (e.g. 'Build a research agent')"
    W-->>U: "SetupPlan (Manifest + Skills)"
    U->>K: "spawn_agent(manifest)"
    K->>R: "register(AgentEntry)"
    R-->>K: "Ok(AgentId)"
    K->>M: "create_session(agent_id)"
    M-->>K: "SessionId"
    K->>S: "monitor(agent_id)"
    K-->>U: "AgentId"
```

Sources: `[crates/openfang-kernel/src/kernel.rs:60-120]()`, `[crates/openfang-kernel/src/registry.rs:8-40]()`, `[crates/openfang-kernel/src/wizard.rs:50-55]()`

### Agent States
The `AgentRegistry` tracks agents through several states defined in `AgentState`:
*   **`Created`**: Agent initialized but not yet active.
*   **`Running`**: The agent is active and processing events.
*   **`Suspended`**: Agent is paused.
*   **`Crashed`**: The agent encountered a fatal error; monitored by the `HeartbeatMonitor` for recovery.
*   **`Terminated`**: The agent has been explicitly stopped.

Sources: `[crates/openfang-types/src/agent.rs:175-186]()`, `[crates/openfang-kernel/src/registry.rs:54-62]()`

---

## The Execution Loop (`run_agent_loop`)

The core of an agent's intelligence is the `run_agent_loop`. This function handles the iterative "Think-Act-Observe" cycle, managing context assembly, LLM interaction, and tool execution.

**Diagram: Code Entity Mapping (Natural Language to Code)**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_THINK["'The Agent is thinking'"]
        NL_TOOL["'The Agent uses a tool'"]
        NL_MEM["'The Agent remembers'"]
        NL_GUARD["'The Agent is stuck in a loop'"]
        NL_CTX["'The Agent reads a context file'"]
    end

    subgraph "Code Entity Space (openfang-runtime)"
        CE_LOOP["run_agent_loop() [agent_loop.rs]"]
        CE_PHASE["LoopPhase::Thinking [agent_loop.rs]"]
        CE_RUNNER["tool_runner::execute_tool() [tool_runner.rs]"]
        CE_PROMPT["prompt_builder::build_system_prompt() [prompt_builder.rs]"]
        CE_DRIVER["LlmDriver::complete() [llm_driver.rs]"]
        CE_GUARD["LoopGuard::check() [loop_guard.rs]"]
        CE_ACTX["agent_context::load_context_md() [agent_context.rs]"]
    end

    NL_THINK --> CE_PHASE
    CE_PHASE --> CE_DRIVER
    NL_TOOL --> CE_RUNNER
    NL_MEM --> CE_PROMPT
    NL_GUARD --> CE_GUARD
    NL_CTX --> CE_ACTX
    CE_LOOP --> CE_PHASE
    CE_LOOP --> CE_RUNNER
    CE_LOOP --> CE_PROMPT
    CE_LOOP --> CE_GUARD
```

Sources: `[crates/openfang-runtime/src/agent_loop.rs:134-167]()`, `[crates/openfang-runtime/src/prompt_builder.rs:76-85]()`, `[crates/openfang-runtime/src/agent_context.rs:52-55]()`

### Execution Steps
1.  **Context Assembly**: The loop invokes `build_system_prompt` to assemble a multi-section prompt including identity, tools, and memories. It also calls `load_context_md` to inject per-turn `context.md` updates from the workspace. `[crates/openfang-runtime/src/prompt_builder.rs:76-85]()`, `[crates/openfang-runtime/src/agent_context.rs:52-60]()`
2.  **LLM Call**: The `LlmDriver` is invoked. The system uses exponential backoff (`BASE_RETRY_DELAY_MS` = 1000ms) for retries. `[crates/openfang-runtime/src/agent_loop.rs:40-41]()`
3.  **Loop Guard**: The `LoopGuard` prevents infinite "ping-pong" loops where an agent repeats the same tool call with the same input. `[crates/openfang-runtime/src/loop_guard.rs:13-15]()`
4.  **Tool Execution**: `execute_tool` dispatches calls. Standard tools have a 120s timeout, while inter-agent calls (`agent_send`, `agent_spawn`) get 600s. `[crates/openfang-runtime/src/agent_loop.rs:43-58]()`, `[crates/openfang-runtime/src/tool_runner.rs:109-127]()`
5.  **Iteration**: The loop continues until a final response is generated or `MAX_ITERATIONS` (50) is reached. `[crates/openfang-runtime/src/agent_loop.rs:34-35]()`

---

## Execution Modes

OpenFang supports three primary operational modes:

| Mode | Trigger | Implementation |
| :--- | :--- | :--- |
| **Reactive** | Incoming message/event. | Default `ScheduleMode::Reactive`. Wakes on channel events. `[crates/openfang-types/src/agent.rs:228-231]()` |
| **Continuous** | Autonomous config. | Managed via `AutonomousConfig` with heartbeats and quiet hours. `[crates/openfang-types/src/agent.rs:72-83]()` |
| **Proactive** | Cron or triggers. | `ScheduleMode::Periodic` uses `CronScheduler`. `[crates/openfang-types/src/agent.rs:232-233]()`, `[crates/openfang-kernel/src/kernel.rs:140-140]()` |

### Autonomous Health and Heartbeats
For 24/7 agents, the `HeartbeatMonitor` (via `check_agents`) detects unresponsiveness.
*   **Unresponsive Detection**: If `last_active` exceeds `heartbeat_interval_secs * 2`, the agent is flagged. `[crates/openfang-kernel/src/heartbeat.rs:152-158]()`
*   **Auto-Recovery**: The `RecoveryTracker` attempts to restart crashed agents up to `max_recovery_attempts` (default 3). `[crates/openfang-kernel/src/heartbeat.rs:25-26]()`, `[crates/openfang-kernel/src/heartbeat.rs:89-98]()`
*   **Idle Grace**: Agents that have never processed a message (within `IDLE_GRACE_SECS`) are ignored by the monitor to prevent startup crash loops. `[crates/openfang-kernel/src/heartbeat.rs:133-134]()`, `[crates/openfang-kernel/src/heartbeat.rs:172-182]()`

---

## Session Management and Termination

### Session Lifecycle
Every execution is bound to a `SessionId`.
*   **Memory**: `MemorySubstrate` provides persistence. `[crates/openfang-kernel/src/kernel.rs:71-72]()`
*   **Repair**: `session_repair` ensures history integrity (e.g., removing orphaned tool results). `[crates/openfang-runtime/src/lib.rs:46-46]()`

### Termination
1.  **Task Abort**: Running loops are tracked in `running_tasks` (a `DashMap` of `AbortHandle`). Termination triggers an abort of the async task. `[crates/openfang-kernel/src/kernel.rs:104-105]()`
2.  **Registry Cleanup**: The agent is moved to `AgentState::Terminated` or removed via `AgentRegistry::remove`. `[crates/openfang-kernel/src/registry.rs:76-88]()`
3.  **Process Cleanup**: Associated subprocesses are cleaned up by the `ProcessManager`. `[crates/openfang-runtime/src/lib.rs:38-38]()`

Sources: `[crates/openfang-kernel/src/kernel.rs:104-105]()`, `[crates/openfang-kernel/src/registry.rs:54-62]()`, `[crates/openfang-kernel/src/heartbeat.rs:8-10]()`

---

# Page: Agent Configuration Reference

# Agent Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/analyst/agent.toml](agents/analyst/agent.toml)
- [agents/architect/agent.toml](agents/architect/agent.toml)
- [agents/assistant/agent.toml](agents/assistant/agent.toml)
- [agents/code-reviewer/agent.toml](agents/code-reviewer/agent.toml)
- [agents/langchain-code-reviewer/.gitignore](agents/langchain-code-reviewer/.gitignore)
- [agents/langchain-code-reviewer/agent.py](agents/langchain-code-reviewer/agent.py)
- [agents/langchain-code-reviewer/config.example.toml](agents/langchain-code-reviewer/config.example.toml)
- [agents/langchain-code-reviewer/requirements.txt](agents/langchain-code-reviewer/requirements.txt)
- [agents/langchain-code-reviewer/server.py](agents/langchain-code-reviewer/server.py)
- [agents/langchain-code-reviewer/workflow.json](agents/langchain-code-reviewer/workflow.json)
- [crates/openfang-cli/src/dotenv.rs](crates/openfang-cli/src/dotenv.rs)
- [crates/openfang-cli/src/templates.rs](crates/openfang-cli/src/templates.rs)

</details>



This page documents the `AgentManifest` schema and configuration options for defining OpenFang agents. An agent manifest is a TOML file that specifies an agent's model, capabilities, resource limits, execution mode, and behavioral parameters. For information about the agent lifecycle and runtime behavior, see [Agent Lifecycle and Execution](#3.1). For details on tool filtering and capability grants, see [Tool System and Capabilities](#3.3).

---

## AgentManifest Overview

Agents are defined using TOML manifests (`agent.toml`) that combine model configuration, resource quotas, capability grants, and execution scheduling. The manifest is deserialized into the `AgentManifest` struct and processed during `spawn_agent()`.

**Key Concepts:**
- **Module Type**: Determines execution engine — `builtin:chat` (LLM), `wasm:path`, or `python:path`. [crates/openfang-types/src/agent.rs:250-265]()
- **Template System**: Pre-configured manifests in `agents/` or `~/.openfang/agents/` for quick spawning. [crates/openfang-cli/src/templates.rs:19-62]()
- **Default Model Resolution**: Empty/`default` provider/model fields inherit from kernel's `default_model` config. [crates/openfang-types/src/agent.rs:44-67]()
- **Workspace**: Per-agent directory with identity files (`SOUL.md`, `USER.md`, etc.) and session logs. [crates/openfang-types/src/agent.rs:340-360]()

---

## AgentManifest Schema

### Complete Field Reference

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `name` | `String` | Required | Unique agent identifier (used for workspace path). |
| `description` | `String` | `""` | Human-readable purpose. |
| `module` | `String` | `"builtin:chat"` | Execution module: `builtin:chat`, `wasm:path`, `python:path`. |
| `profile` | `ToolProfile` | `Full` | Tool allowlist preset: `Minimal`, `Coding`, `Research`, `Full`. |
| `tags` | `Vec<String>` | `[]` | Searchable metadata tags. |
| `model` | `ModelConfig` | — | LLM provider/model/system prompt configuration. |
| `capabilities` | `CapabilitiesConfig` | — | Tool allowlist, network/filesystem permissions. |
| `resources` | `ResourceQuota` | Kernel defaults | Token/cost/execution limits. |
| `schedule` | `ScheduleMode` | `Reactive` | Execution mode: `Reactive`, `Periodic`, `Proactive`. |
| `routing` | `Option<ModelRoutingConfig>` | `None` | Multi-model routing rules. |
| `autonomous` | `Option<AutonomousConfig>` | `None` | Heartbeat and quiet hours settings. |

Sources: [crates/openfang-types/src/agent.rs:41-95](), [crates/openfang-types/src/agent.rs:188-245](), [crates/openfang-types/src/agent.rs:250-320]()

---

## Core Configuration Sections

### Model Configuration

The `model` section configures the LLM provider, model name, and system prompt.

**ModelConfig Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `provider` | `String` | `"default"` | Provider name: `anthropic`, `openai`, `groq`, etc. |
| `model` | `String` | `"default"` | Model identifier: `claude-3-5-sonnet`, `gpt-4o`, etc. |
| `system_prompt` | `String` | `""` | Base system prompt. |
| `temperature` | `f32` | `0.7` | Sampling temperature (0.0–2.0). |
| `max_tokens` | `u32` | `4096` | Maximum output tokens per turn. |

**Default Model Inheritance:**
Values for `provider`/`model` set to `"default"` trigger resolution from the kernel's configuration.

```toml
[model]
provider = "default"
model = "default"
max_tokens = 8192
temperature = 0.5
system_prompt = """You are Assistant, a specialist agent in the OpenFang Agent OS."""
```
Sources: [agents/assistant/agent.toml:8-13](), [crates/openfang-types/src/agent.rs:41-67]()

---

### Autonomous and Schedule Modes

The `schedule` field determines when the agent executes. `AutonomousConfig` provides guardrails for 24/7 agents.

**ScheduleMode Enum:**
- `Reactive`: Wakes up on message/event. [crates/openfang-types/src/agent.rs:230-231]()
- `Periodic`: Wakes up on a cron schedule. [crates/openfang-types/src/agent.rs:232-233]()
- `Proactive`: Monitors conditions and acts on thresholds. [crates/openfang-types/src/agent.rs:234-235]()

**AutonomousConfig Fields:**
- `quiet_hours`: Cron expression for downtime (e.g., `"0 22 * * *"`). [crates/openfang-types/src/agent.rs:74]()
- `max_iterations`: Maximum iterations per invocation. [crates/openfang-types/src/agent.rs:76]()
- `heartbeat_interval_secs`: Seconds between status heartbeats. [crates/openfang-types/src/agent.rs:80]()

Sources: [crates/openfang-types/src/agent.rs:69-95](), [crates/openfang-types/src/agent.rs:225-245]()

---

## Module Types and Execution

### Module Dispatch Flow

```mermaid
graph TB
    "Spawn"["spawn_agent(manifest)"]
    "Check"{"module field"}
    "LLM"["execute_llm_agent<br/>(builtin:chat)"]
    "WASM"["execute_wasm_agent<br/>(wasm:path)"]
    "Python"["execute_python_agent<br/>(python:path)"]
    
    "Spawn" --> "Check"
    "Check" -->|"builtin:chat"| "LLM"
    "Check" -->|"wasm:*.wasm"| "WASM"
    "Check" -->|"python:*.py"| "Python"
    
    subgraph "Execution Engines"
        "LLM"
        "WASM"
        "Python"
    end
```
Sources: [crates/openfang-types/src/agent.rs:250-265](), [agents/assistant/agent.toml:5]()

---

## Template System

OpenFang includes 30+ bundled agent templates (e.g., `assistant`, `coder`, `researcher`, `analyst`, `architect`).

### Template Discovery
The CLI discovers templates in three locations:
1. The repo `agents/` directory (for development). [crates/openfang-cli/src/templates.rs:22-36]()
2. `~/.openfang/agents/` (user-installed). [crates/openfang-cli/src/templates.rs:38-51]()
3. `OPENFANG_AGENTS_DIR` environment variable. [crates/openfang-cli/src/templates.rs:54-59]()

### Bundled Templates Examples
Templates are loaded via `load_all_templates()` and presented in the CLI using `template_display_hint()`.

| Template | Description | Key Capabilities |
|----------|-------------|------------------|
| `assistant` | Default general-purpose agent. | `file_read`, `memory_store`, `web_fetch`, `shell_exec`, `agent_send`. |
| `analyst` | Data analysis and reporting. | `shell_exec` (Python), `web_search`, `file_write`. |
| `architect` | Software design and trade-offs. | `agent_send` (delegation), `memory_recall`. |
| `code-reviewer` | Senior engineer reviewing PRs. | `git diff`, `cargo clippy`, `file_read`. |

Sources: [agents/assistant/agent.toml:1-82](), [agents/analyst/agent.toml:1-50](), [agents/architect/agent.toml:1-46](), [agents/code-reviewer/agent.toml:1-49](), [crates/openfang-cli/src/templates.rs:65-111](), [crates/openfang-cli/src/templates.rs:128-137]()

---

## External Agent Integration (A2A)

OpenFang supports external agents via the Agent-to-Agent (A2A) protocol. This allows integrating specialized agents written in other frameworks like LangChain.

### Example: LangChain Code Reviewer
The `langchain-code-reviewer` is an external agent that implements a FastAPI server responding to JSON-RPC calls.

- **A2A Endpoint**: `POST /a2a` handles `tasks/send` and `tasks/get`. [agents/langchain-code-reviewer/server.py:98-118]()
- **Agent Card**: `GET /.well-known/agent.json` provides metadata and skills. [agents/langchain-code-reviewer/server.py:88-90]()
- **Configuration**: External agents are registered in `~/.openfang/config.toml` under the `[a2a.external_agents]` section. [agents/langchain-code-reviewer/config.example.toml:8-11]()

### A2A Interaction Diagram
```mermaid
sequenceDiagram
    participant OF as "OpenFang Workflow"
    participant Proxy as "a2a-proxy Agent"
    participant Ext as "LangChain Agent (server.py)"
    participant LLM as "LangChain LLM (agent.py)"

    OF->>Proxy: agent_send(langchain-code-reviewer, code)
    Proxy->>Ext: POST /a2a (method: tasks/send)
    Ext->>LLM: chain.invoke({"input": code})
    LLM-->>Ext: Review Markdown
    Ext-->>Proxy: JSON-RPC Result (Task Object)
    Proxy-->>OF: Review Report
```
Sources: [agents/langchain-code-reviewer/server.py:121-169](), [agents/langchain-code-reviewer/agent.py:163-187](), [agents/langchain-code-reviewer/workflow.json:6-22]()

---

## Credential and Environment Management

OpenFang manages API keys and secrets via `.env` files located in the home directory.

### Environment Loading
The system loads variables using `load_dotenv()`, which reads:
1. `~/.openfang/.env`: Managed via `openfang config set-key` and `save_env_key()`. [crates/openfang-cli/src/dotenv.rs:18-20](), [crates/openfang-cli/src/dotenv.rs:68-84]()
2. `~/.openfang/secrets.env`: Populated by the dashboard and retrieved via `secrets_env_path()`. [crates/openfang-cli/src/dotenv.rs:35-37]()

### Key Resolution Flow
```mermaid
graph TD
    "Start"["Request API Key"]
    "SysEnv"{"std::env::var()"}
    "DotEnv"{"read_env_file(~/.openfang/.env)"}
    "SecEnv"{"read_env_file(~/.openfang/secrets.env)"}
    "Val"["Use Value"]
    "Fail"["Error: Missing Key"]

    "Start" --> "SysEnv"
    "SysEnv" -->|"Exists"| "Val"
    "SysEnv" -->|"Err"| "DotEnv"
    "DotEnv" -->|"Key Found"| "Val"
    "DotEnv" -->|"Key Missing"| "SecEnv"
    "SecEnv" -->|"Key Found"| "Val"
    "SecEnv" -->|"Key Missing"| "Fail"
```
Sources: [crates/openfang-cli/src/dotenv.rs:22-32](), [crates/openfang-cli/src/dotenv.rs:50-61](), [crates/openfang-cli/src/dotenv.rs:144-163]()

---

## Capability Grants

The `capabilities` section defines granular permissions for tools, network, and system access.

| Capability | Example Configuration |
|------------|-----------------------|
| `tools` | `tools = ["file_read", "web_fetch"]` |
| `network` | `network = ["*.github.com", "api.openai.com"]` |
| `shell` | `shell = ["python *", "npm install *"]` |
| `memory_read` | `memory_read = ["*"]` |
| `memory_write` | `memory_write = ["self.*", "shared.*"]` |

**AgentMode Filtering:**
The `AgentMode` enum can further restrict these capabilities at runtime via `filter_tools()`:
- `Observe`: Zero tool access. [crates/openfang-types/src/agent.rs:205]()
- `Assist`: Only read-only tools (e.g., `file_read`, `web_search`, `memory_recall`). [crates/openfang-types/src/agent.rs:206-219]()
- `Full`: All granted tools allowed. [crates/openfang-types/src/agent.rs:220]()

Sources: [crates/openfang-types/src/agent.rs:189-223](), [agents/assistant/agent.toml:72-78](), [agents/analyst/agent.toml:44-49]()

---

# Page: Tool System and Capabilities

# Tool System and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/lib.rs](crates/openfang-api/src/lib.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/compactor.rs](crates/openfang-runtime/src/compactor.rs)
- [crates/openfang-runtime/src/drivers/copilot.rs](crates/openfang-runtime/src/drivers/copilot.rs)
- [crates/openfang-runtime/src/subprocess_sandbox.rs](crates/openfang-runtime/src/subprocess_sandbox.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)
- [crates/openfang-types/src/approval.rs](crates/openfang-types/src/approval.rs)
- [crates/openfang-types/src/tool.rs](crates/openfang-types/src/tool.rs)

</details>



The OpenFang tool system provides a secure, capability-based execution environment for AI agents. It implements a multi-layer filtering pipeline that combines static allowlists, dynamic taint tracking, and human-in-the-loop approval gates to ensure autonomous actions remain within safe boundaries.

## Tool Execution Pipeline

When an LLM requests a tool call, the request passes through a series of validation stages before reaching the underlying system or integration.

Title: Tool Call Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM Driver (CompletionRequest)"]
    end

    subgraph "Code Entity Space (openfang-runtime)"
        Normalize["normalize_tool_name()"]
        CapCheck["Capability Enforcement (allowed_tools)"]
        Approve["kh.requires_approval()"]
        Taint["check_taint_shell_exec() / check_taint_net_fetch()"]
        Runner["execute_tool()"]
    end

    subgraph "System / Integrations"
        FS["Filesystem (resolve_sandbox_path)"]
        Shell["Shell (subprocess_sandbox)"]
        MCP["MCP Connections (McpConnection)"]
        InterAgent["KernelHandle (agent_send / agent_spawn)"]
    end

    LLM -->|"ToolCall struct"| Normalize
    Normalize --> CapCheck
    CapCheck --> Approve
    Approve --> Taint
    Taint --> Runner
    Runner --> FS
    Runner --> Shell
    Runner --> MCP
    Runner --> InterAgent
```
Sources: [crates/openfang-runtime/src/tool_runner.rs:109-127](), [crates/openfang-runtime/src/agent_loop.rs:23-26](), [crates/openfang-types/src/tool.rs:18-25]()

### 1. Name Normalization
The system uses `normalize_tool_name` to map LLM-hallucinated aliases or legacy names to canonical OpenFang tool names. For example, `fs-read` or `readFile` are automatically resolved to the canonical name.
Sources: [crates/openfang-runtime/src/tool_runner.rs:128-130](), [openfang-types/src/tool_compat.rs]() (referenced via `normalize_tool_name` import)

### 2. Capability Enforcement
Every agent is spawned with an explicit list of `allowed_tools` derived from its manifest. If a tool is not in this list, execution is rejected immediately with a "Permission denied" error.
Sources: [crates/openfang-runtime/src/tool_runner.rs:133-144]()

### 3. Approval Gating
Tools flagged as requiring human oversight trigger a call to `KernelHandle::requires_approval`. This blocks the task until a human provides consent. However, if the `ExecPolicy` is set to `Full` or a `*` allowlist for shell commands, the approval gate is bypassed for `shell_exec` and `process_start` to allow for high-velocity autonomous operations.
Sources: [crates/openfang-runtime/src/tool_runner.rs:149-165](), [crates/openfang-types/src/approval.rs:165-184]()

### 4. Taint Tracking & Sanitization
Before final execution, input parameters are scanned for malicious patterns:
- **Shell Injection:** `check_taint_shell_exec` blocks metacharacters (backticks, `$()`, `${}`) and suspicious patterns like `curl | bash` or `base64 -d` when they originate from external data.
- **Data Exfiltration:** `check_taint_net_fetch` blocks URLs containing potential secrets (API keys, tokens, `Authorization:` headers) in query parameters to prevent exfiltration.
Sources: [crates/openfang-runtime/src/tool_runner.rs:37-85](), [crates/openfang-runtime/src/subprocess_sandbox.rs:96-149]()

---

## Built-in Capabilities

OpenFang categorizes tools into several core capability groups.

| Category | Tool Names | Description |
|---|---|---|
| **Filesystem** | `file_read`, `file_write`, `file_list` | Read, write, and glob files within the workspace sandbox. |
| **System** | `shell_exec`, `process_start` | Execute shell commands or manage persistent subprocesses. |
| **Web** | `web_search`, `web_fetch` | DuckDuckGo search and raw HTTP fetching. |
| **Orchestration** | `agent_send`, `agent_spawn` | Inter-agent communication and lifecycle management. |

Sources: [crates/openfang-runtime/src/tool_runner.rs:1-15](), [crates/openfang-runtime/src/agent_loop.rs:54-59]()

---

## Sandboxing and Isolation

To prevent agents from escaping their intended environment, OpenFang employs multiple isolation strategies.

### Environment Scrubbing
When spawning subprocesses via `subprocess_sandbox`, the runtime clears the child's environment and re-adds only a safe allow-list of variables (e.g., `PATH`, `HOME`, `TERM`). This prevents the leakage of the daemon's own API keys or secrets to untrusted code executed by the agent.
Sources: [crates/openfang-runtime/src/subprocess_sandbox.rs:13-64]()

### Path Validation
The `validate_executable_path` function ensures that any executable path provided to system tools does not contain directory traversal components (`..`), preventing agents from escaping the workspace via crafted paths.
Sources: [crates/openfang-runtime/src/subprocess_sandbox.rs:71-82]()

---

## Tool Compatibility & Schema Normalization

Different LLM providers (Anthropic, OpenAI, Gemini) have varying requirements for JSON Schema. The `normalize_schema_for_provider` function ensures tool definitions are compatible across all supported drivers.

- **Anthropic:** Passed through natively.
- **Gemini/Groq:** `anyOf` and `oneOf` are flattened into simple `enum` types or stripped. Gemini also requires an `items` field for every `array` type, which OpenFang injects automatically if missing.
- **Cleanup:** Strips unsupported metadata keys like `$schema`, `$defs`, `additionalProperties`, and `title` to reduce token overhead and prevent provider-side validation errors.
- **Reference Resolution:** `resolve_refs` inlines `$defs` into the schema since many providers do not support JSON Schema references.
Sources: [crates/openfang-types/src/tool.rs:45-54](), [crates/openfang-types/src/tool.rs:82-111](), [crates/openfang-types/src/tool.rs:172-180](), [crates/openfang-types/src/tool.rs:184-188]()

---

## Inter-Agent Tools (A2A)

The `KernelHandle` trait provides the bridge for agents to interact with the broader system.

- **Recursion Control:** To prevent infinite loops (Agent A calls B, which calls A), the system enforces `MAX_AGENT_CALL_DEPTH = 5`. This is tracked via a `tokio::task_local` variable `AGENT_CALL_DEPTH`.
- **Extended Timeouts:** Inter-agent calls like `agent_send` and `agent_spawn` receive a significantly longer timeout (600s vs 120s) because they may trigger full execution loops on the target agent.
Sources: [crates/openfang-runtime/src/tool_runner.rs:19-19](), [crates/openfang-runtime/src/tool_runner.rs:87-98](), [crates/openfang-runtime/src/agent_loop.rs:43-59]()

Title: Agent Tool Execution Context
```mermaid
classDiagram
    class ToolRunner {
        +execute_tool()
        +tool_timeout_for(name)
        +check_taint_shell_exec(command)
    }
    class AgentLoop {
        +run_agent_loop()
        +MAX_ITERATIONS: 50
    }
    class TaskLocalContext {
        +AGENT_CALL_DEPTH: u32
        +CANVAS_MAX_BYTES: usize
    }
    class SubprocessSandbox {
        +sandbox_command(cmd, allowed_vars)
        +contains_shell_metacharacters(command)
    }
    ToolRunner ..> TaskLocalContext : reads/updates
    AgentLoop --> ToolRunner : calls
    ToolRunner --> SubprocessSandbox : validates
```
Sources: [crates/openfang-runtime/src/tool_runner.rs:87-100](), [crates/openfang-runtime/src/agent_loop.rs:34-59](), [crates/openfang-runtime/src/subprocess_sandbox.rs:40-64]()

---

# Page: Memory and Sessions

# Memory and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-channels/src/whatsapp.rs](crates/openfang-channels/src/whatsapp.rs)
- [crates/openfang-memory/Cargo.toml](crates/openfang-memory/Cargo.toml)
- [crates/openfang-memory/src/http_client.rs](crates/openfang-memory/src/http_client.rs)
- [crates/openfang-memory/src/knowledge.rs](crates/openfang-memory/src/knowledge.rs)
- [crates/openfang-memory/src/lib.rs](crates/openfang-memory/src/lib.rs)
- [crates/openfang-memory/src/semantic.rs](crates/openfang-memory/src/semantic.rs)
- [crates/openfang-memory/src/session.rs](crates/openfang-memory/src/session.rs)
- [crates/openfang-memory/src/structured.rs](crates/openfang-memory/src/structured.rs)
- [crates/openfang-memory/src/substrate.rs](crates/openfang-memory/src/substrate.rs)

</details>



This document explains OpenFang's memory and session management system. It covers the session storage architecture, canonical message history, shared KV store, and the SQLite-backed knowledge and semantic stores.

---

## Overview

OpenFang's memory system provides conversation continuity across agent executions and enables agents to recall relevant context from past interactions. The architecture consists of:

- **Session Management**: Conversation history with support for regular and canonical (cross-channel) sessions.
- **Structured Store**: A persistent Key-Value (KV) store for agent-specific state and metadata.
- **Semantic Store**: Vector-based or text-based search for long-term memory retrieval.
- **Knowledge Store**: A SQLite-backed graph database for storing entities and relations.
- **Usage Store**: Tracking token usage and execution metrics.

The unified interface for these systems is the `MemorySubstrate`, which coordinates specialized stores backed by a shared SQLite connection [crates/openfang-memory/src/substrate.rs:30-38]().

**Sources**: [crates/openfang-memory/src/substrate.rs:1-38](), [crates/openfang-memory/src/session.rs:1-31]()

---

## Session Architecture

### Session Types and Storage

OpenFang manages conversation history through the `Session` struct and `SessionStore` [crates/openfang-memory/src/session.rs:14-31]().

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Regular Session** | History for a specific conversation instance. | `sessions` table in SQLite [crates/openfang-memory/src/session.rs:46-47]() |
| **Canonical Session** | Cross-channel continuity for an agent. | `canonical_sessions` table in SQLite [crates/openfang-memory/src/session.rs:138-141]() |
| **Message Model** | Structured representation of LLM turns. | `Message` struct with `Role` and `MessageContent` [crates/openfang-memory/src/session.rs:14-20]() |

The `SessionStore` handles persistence using `rusqlite`. Messages are serialized using `rmp_serde` (MessagePack) for efficient blob storage [crates/openfang-memory/src/session.rs:83-84]().

### Data Flow: Code Entity Space

The following diagram maps the high-level session concepts to the specific Rust structs and database tables used in the implementation.

```mermaid
graph TD
    subgraph "Code-Entity-Space-(openfang-memory)"
        Substrate["MemorySubstrate"]
        SStore["SessionStore"]
        Sess["Session-Struct"]
    end

    subgraph "Storage-Layer-(SQLite)"
        T_Sess["Table:-sessions"]
        T_Canon["Table:-canonical_sessions"]
    end

    Substrate -->|delegates-to| SStore
    SStore -->|load/save| Sess
    SStore -->|SQL-INSERT/SELECT| T_Sess
    SStore -->|SQL-DELETE| T_Canon
```

**Sources**: [crates/openfang-memory/src/session.rs:14-101](), [crates/openfang-memory/src/substrate.rs:30-67]()

---

## Semantic and Structured Storage

### Semantic Store (SemanticStore)

The `SemanticStore` provides long-term memory via vector embeddings or text search [crates/openfang-memory/src/semantic.rs:29-33](). It supports two backends:
- **Local SQLite**: Uses `LIKE` matching or local cosine similarity with BLOB-stored embeddings [crates/openfang-memory/src/semantic.rs:111-127]().
- **HTTP Gateway**: Routes `remember` and `recall` to an external `memory-api` (PostgreSQL + pgvector) [crates/openfang-memory/src/semantic.rs:133-169]().

### Structured KV Store (StructuredStore)

The `StructuredStore` provides a schema-less Key-Value interface for agents to persist state, preferences, or tool-specific data [crates/openfang-memory/src/structured.rs:11-13]().

- **Namespaced by Agent**: All KV pairs are associated with a specific `AgentId` [crates/openfang-memory/src/structured.rs:22-30]().
- **JSON Values**: Values are stored as blobs and deserialized into `serde_json::Value` [crates/openfang-memory/src/structured.rs:35-38]().
- **Agent Persistence**: This store also handles saving the `AgentEntry`, including its manifest and current runtime state [crates/openfang-memory/src/structured.rs:114-158]().

### Knowledge Store (KnowledgeStore)

The `KnowledgeStore` implements a graph-like structure within SQLite, managing `Entity` and `Relation` records [crates/openfang-memory/src/knowledge.rs:17-19]().

- **Entity Storage**: Stores nodes with unique IDs, types, and properties [crates/openfang-memory/src/knowledge.rs:28-51]().
- **Relation Storage**: Stores directed edges between entities with confidence scores [crates/openfang-memory/src/knowledge.rs:54-80]().
- **Graph Queries**: Supports pattern matching across source, relation type, and target [crates/openfang-memory/src/knowledge.rs:83-123]().

**Sources**: [crates/openfang-memory/src/semantic.rs:1-127](), [crates/openfang-memory/src/structured.rs:1-114](), [crates/openfang-memory/src/knowledge.rs:1-123](), [crates/openfang-memory/src/http_client.rs:26-30]()

---

## Persistence Mapping

### Message Persistence

Messages are stored as serialized blobs within the `sessions` table. The `SessionStore` handles the translation between the `Session` struct and the relational database.

```mermaid
graph TD
    subgraph "openfang-memory-Entity-Space"
        S["Session-Struct"]
        MS["MemorySubstrate"]
        SS["SessionStore"]
    end

    subgraph "SQLite-Database-Schema"
        T_S["Table:-sessions"]
        T_KV["Table:-kv_store"]
        T_E["Table:-entities"]
        T_R["Table:-relations"]
    end

    MS -->|manages| SS
    SS -->|save_session| T_S
    MS -->|structured_set| T_KV
    MS -->|knowledge_add_entity| T_E
    MS -->|knowledge_add_relation| T_R
```

**Sources**: [crates/openfang-memory/src/session.rs:78-99](), [crates/openfang-memory/src/substrate.rs:30-67](), [crates/openfang-memory/src/knowledge.rs:43-49]()

---

## Implementation Details

### Database Initialization
The `MemorySubstrate` opens the SQLite database and immediately runs migrations [crates/openfang-memory/src/substrate.rs:51-54](). It configures the database with Write-Ahead Logging (WAL) and a busy timeout to handle concurrent access [crates/openfang-memory/src/substrate.rs:52-53]().

### Thread Safety
The SQLite connection is wrapped in `Arc<Mutex<Connection>>` to allow safe shared access across the asynchronous runtime [crates/openfang-memory/src/substrate.rs:31](). Specialized stores like `SessionStore` and `StructuredStore` receive a clone of this shared connection [crates/openfang-memory/src/substrate.rs:61-65]().

### HTTP Memory Backend
When configured with `backend = "http"`, the `MemorySubstrate` instantiates a `MemoryApiClient` [crates/openfang-memory/src/substrate.rs:76-89](). This client performs a health check on startup and handles communication with the remote vector database service [crates/openfang-memory/src/http_client.rs:119-147]().

**Sources**: [crates/openfang-memory/src/substrate.rs:46-68](), [crates/openfang-memory/src/structured.rs:1-15](), [crates/openfang-memory/src/http_client.rs:88-116]()

---

# Page: Workflows and Automation

# Workflows and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/js/pages/approvals.js](crates/openfang-api/static/js/pages/approvals.js)
- [crates/openfang-api/static/js/pages/scheduler.js](crates/openfang-api/static/js/pages/scheduler.js)
- [crates/openfang-channels/src/bluesky.rs](crates/openfang-channels/src/bluesky.rs)
- [crates/openfang-cli/src/mcp.rs](crates/openfang-cli/src/mcp.rs)
- [crates/openfang-kernel/src/approval.rs](crates/openfang-kernel/src/approval.rs)
- [crates/openfang-kernel/src/cron.rs](crates/openfang-kernel/src/cron.rs)
- [crates/openfang-kernel/src/cron_delivery.rs](crates/openfang-kernel/src/cron_delivery.rs)
- [crates/openfang-kernel/src/lib.rs](crates/openfang-kernel/src/lib.rs)
- [crates/openfang-kernel/src/scheduler.rs](crates/openfang-kernel/src/scheduler.rs)
- [crates/openfang-runtime/src/embedding.rs](crates/openfang-runtime/src/embedding.rs)
- [crates/openfang-types/src/commands.rs](crates/openfang-types/src/commands.rs)
- [crates/openfang-types/src/scheduler.rs](crates/openfang-types/src/scheduler.rs)
- [docs/api-reference.md](docs/api-reference.md)

</details>



This page documents OpenFang's automation subsystems: the workflow engine for multi-step agent orchestration, the trigger system for event-driven execution, the cron scheduler for time-based tasks, and the approval manager for gating sensitive operations. These components enable agents to operate autonomously, execute complex multi-agent pipelines, and respond to system events without manual intervention.

---

## Workflow Engine

The workflow engine orchestrates multi-step agent interactions with conditional logic, parallel execution, and automatic error recovery. Workflows are defined as sequences of steps, where each step invokes an agent with a templated prompt and processes the result according to configurable execution modes.

### Workflow Structure

A workflow consists of metadata and an ordered list of steps defined in the API routes and visual builder:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | String | Step identifier for logging and debugging |
| `agent_name` | String | Target agent name to invoke |
| `prompt` | String | Jinja-style template with variable substitution |
| `mode` | `StepMode` | Execution mode (sequential, parallel, etc.) |
| `timeout_secs` | u64 | Maximum execution time before step fails |
| `error_mode` | `ErrorMode` | Failure handling strategy (fail, skip) |
| `output_var` | Option<String> | Variable name to store step result |

The `prompt` supports variable substitution using `{{var}}` syntax. Variables from previous steps' `output_var` fields are automatically available, along with the workflow's initial `{{input}}` [docs/api-reference.md:267-292]().

Sources: [docs/api-reference.md:237-295](), [crates/openfang-api/static/js/pages/workflow-builder.js:30-38]()

### Step Execution Modes

The `StepMode` (represented in the UI as node types) controls how each step processes its input and routes to agents:

*   **Sequential Mode**: Executes the step once with the current context. The agent receives the templated prompt, produces a response, and the workflow continues to the next step [crates/openfang-api/static/js/pages/workflow-builder.js:31]().
*   **Parallel (Fan-out) Mode**: Splits the input across multiple parallel agent invocations [crates/openfang-api/static/js/pages/workflow-builder.js:32]().
*   **Condition Mode**: Evaluates a condition expression against the current context to decide execution path [crates/openfang-api/static/js/pages/workflow-builder.js:33]().
*   **Loop Mode**: Repeatedly executes the step until a condition is met or max iterations are reached [crates/openfang-api/static/js/pages/workflow-builder.js:34]().
*   **Collect Mode**: Aggregates results from multiple previous parallel steps into a single context [crates/openfang-api/static/js/pages/workflow-builder.js:35]().

### Workflow Management

The system provides a visual builder for designing these flows and a set of REST endpoints for execution.

```mermaid
graph TB
    subgraph "Workflow Interface [workflow-builder.js]"
        Canvas["Visual Canvas<br/>renderCanvas()"]
        Nodes["Node Types<br/>nodeTypes[]"]
        Save["Save Workflow<br/>showSaveModal"]
    end
    
    subgraph "Workflow API [openfang-api]"
        Create["POST /api/workflows"]
        List["GET /api/workflows"]
        Run["POST /api/workflows/:id/run"]
    end
    
    Canvas --> Nodes
    Save --> Create
    Run --> Kernel["OpenFangKernel Engine"]
```

Sources: [crates/openfang-api/static/js/pages/workflow-builder.js:4-38](), [docs/api-reference.md:237-259]()

---

## Cron Scheduler and Delivery Engine

The `CronScheduler` manages time-based job execution for all agents. It supports recurring schedules with cron expressions and automatic error recovery with circuit breakers.

### CronScheduler Architecture

The scheduler uses a `DashMap` for high-concurrency access to job metadata and persists state to a JSON file.

```mermaid
graph TB
    subgraph "CronScheduler [openfang-kernel/src/cron.rs]"
        Jobs["jobs: DashMap&lt;CronJobId, JobMeta&gt;"]
        PersistPath["persist_path: PathBuf<br/>(cron_jobs.json)"]
        MaxJobs["max_total_jobs: AtomicUsize"]
    end
    
    subgraph "JobMeta [openfang-kernel/src/cron.rs]"
        CronJob["job: CronJob"]
        OneShot["one_shot: bool"]
        LastStatus["last_status: Option&lt;String&gt;"]
        ConsecErrors["consecutive_errors: u32"]
    end
    
    subgraph "Kernel Lifecycle [openfang-kernel/src/kernel.rs]"
        Load["scheduler.load()"]
        Add["scheduler.add_job()"]
        Persist["scheduler.persist()"]
    end
    
    Jobs --> JobMeta
    Load --> Jobs
    Add --> Jobs
    Persist --> Jobs
```

The scheduler is a standalone component in `openfang-kernel` that:
*   Stores jobs in a thread-safe `DashMap` [crates/openfang-kernel/src/cron.rs:77]().
*   Persists all jobs to `<home_dir>/cron_jobs.json` via atomic writes [crates/openfang-kernel/src/cron.rs:93, 126-139]().
*   Enforces global job limits via `AtomicUsize` [crates/openfang-kernel/src/cron.rs:81, 150-156]().

### Multi-Destination Delivery

Once a cron job fires, the `CronDeliveryEngine` handles the fan-out of results to multiple targets concurrently [crates/openfang-kernel/src/cron_delivery.rs:5-7]().

| Target Type | Implementation Detail |
|-------------|-----------------------|
| **Channel** | Routes through `ChannelBridgeHandle` to Telegram, Slack, etc. [crates/openfang-kernel/src/cron_delivery.rs:120-139]() |
| **Webhook** | Sends JSON payload via `reqwest::Client` with 30s timeout [crates/openfang-kernel/src/cron_delivery.rs:22, 140-154]() |
| **LocalFile** | Appends or overwrites local disk files [crates/openfang-kernel/src/cron_delivery.rs:155-167]() |
| **Email** | Formats message for the SMTP adapter [crates/openfang-kernel/src/cron_delivery.rs:168-185]() |

Sources: [crates/openfang-kernel/src/cron.rs:1-185](), [crates/openfang-kernel/src/cron_delivery.rs:1-185](), [crates/openfang-types/src/scheduler.rs:1-213]()

---

## Execution Approval Manager

The `ApprovalManager` gates dangerous or sensitive operations (e.g., shell execution, file deletion) behind human approval. It provides a blocking mechanism where agents wait for a decision via `oneshot` channels.

### Approval Flow Implementation

```mermaid
sequenceDiagram
    participant Agent as "Agent (tool_runner)"
    participant AM as "ApprovalManager [openfang-kernel/src/approval.rs]"
    participant API as "Approval API [openfang-api]"
    participant UI as "Dashboard [approvals.js]"

    Agent->>AM: request_approval(req)
    AM->>AM: Insert into pending DashMap
    AM-->>Agent: (Blocks on tokio::sync::oneshot)
    
    UI->>API: GET /api/approvals
    API->>AM: list_pending()
    AM-->>UI: Array of requests
    
    UI->>API: POST /api/approvals/:id/approve
    API->>AM: resolve(id, Approved)
    AM->>AM: Send decision via oneshot
    AM-->>Agent: ApprovalDecision::Approved
    Agent->>Agent: Execute sensitive tool
```

### Risk Classification

The manager classifies tool risk levels to determine if approval is required:
*   **Critical**: `shell_exec` [crates/openfang-kernel/src/approval.rs:163]().
*   **High**: `file_write`, `file_delete` [crates/openfang-kernel/src/approval.rs:164]().
*   **Medium**: `web_fetch`, `browser_navigate` [crates/openfang-kernel/src/approval.rs:165]().

### Approval Limits and History

*   **Pending Limit**: Maximum 5 pending requests per agent to prevent flooding [crates/openfang-kernel/src/approval.rs:13, 60]().
*   **Retention**: Retains the last 100 approval records in a `VecDeque` for audit history [crates/openfang-kernel/src/approval.rs:15, 184]().
*   **Timeout**: Requests automatically resolve to `TimedOut` if not decided within the request's `timeout_secs` [crates/openfang-kernel/src/approval.rs:85-94]().

Sources: [crates/openfang-kernel/src/approval.rs:1-188](), [crates/openfang-api/static/js/pages/approvals.js:4-82]()

---

## Summary of Automation Interactions

| System | Primary Role | Implementation Entity |
|--------|--------------|-----------------------|
| **Workflow Engine** | Multi-agent step orchestration | `WorkflowBuilder` / `WorkflowEngine` |
| **Cron Scheduler** | Time-based recurring tasks | `CronScheduler` / `JobMeta` |
| **Delivery Engine** | Fan-out of job results | `CronDeliveryEngine` |
| **Approval Manager** | Human-in-the-loop gating | `ApprovalManager` / `PendingRequest` |
| **Agent Scheduler** | Resource tracking & quotas | `AgentScheduler` / `UsageTracker` |

The `AgentScheduler` specifically monitors resource consumption, enforcing `max_llm_tokens_per_hour` limits during automated runs [crates/openfang-kernel/src/scheduler.rs:91-97]().

Sources: [crates/openfang-kernel/src/cron.rs:1](), [crates/openfang-kernel/src/cron_delivery.rs:59](), [crates/openfang-kernel/src/approval.rs:1](), [crates/openfang-kernel/src/scheduler.rs:44](), [crates/openfang-api/static/js/pages/workflow-builder.js:4]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/metering.rs](crates/openfang-kernel/src/metering.rs)
- [crates/openfang-runtime/src/drivers/mod.rs](crates/openfang-runtime/src/drivers/mod.rs)
- [crates/openfang-runtime/src/model_catalog.rs](crates/openfang-runtime/src/model_catalog.rs)
- [crates/openfang-types/src/model_catalog.rs](crates/openfang-types/src/model_catalog.rs)

</details>



OpenFang provides a unified abstraction layer for interacting with Large Language Models across 39 cloud and local providers, supporting 130+ models through a provider-agnostic driver architecture. The system automatically detects available credentials, resolves model aliases, and routes requests to the appropriate provider implementation.

This page provides an overview of the LLM integration architecture. For detailed information on specific components, see:
- [Model Catalog and Provider Detection](#4.1) — Detailed catalog structure, authentication detection, and pricing lookups.
- [Driver Architecture](#4.2) — The `LlmDriver` trait, `create_driver` factory, and instantiation logic.
- [OpenAI-Compatible Driver](#4.3) — Implementation details for the 30+ OpenAI-compatible providers.
- [Specialized Drivers](#4.4) — Provider-specific implementations (Anthropic, Gemini, CLI-based drivers).
- [Error Handling and Classification](#4.5) — Error categorization and retry logic across providers.

---

## Architecture Overview

The LLM integration subsystem consists of three primary components:

1.  **ModelCatalog** — A registry of 130+ models with metadata (pricing, context windows, capabilities) defined in `crates/openfang-runtime/src/model_catalog.rs` [crates/openfang-runtime/src/model_catalog.rs:19-24]().
2.  **Driver Factory** — The `create_driver` function in `crates/openfang-runtime/src/drivers/mod.rs` [crates/openfang-runtime/src/drivers/mod.rs:223-225]() routes requests to appropriate provider implementations.
3.  **Driver Implementations** — Provider-specific adapters implementing the `LlmDriver` trait [crates/openfang-runtime/src/drivers/mod.rs:17-17]().

**High-Level LLM Integration Flow**

```mermaid
graph TB
    AgentManifest["AgentManifest<br/>(default_model)"]
    ModelCatalog["ModelCatalog<br/>130+ models<br/>39 providers"]
    CreateDriver["create_driver()<br/>DriverConfig"]
    
    subgraph "Driver Implementations"
        AnthropicDriver["AnthropicDriver"]
        GeminiDriver["GeminiDriver"]
        OpenAIDriver["OpenAIDriver<br/>(30+ providers)"]
        ClaudeCodeDriver["ClaudeCodeDriver<br/>(CLI subprocess)"]
        CopilotDriver["CopilotDriver<br/>(token exchange)"]
    end
    
    LlmDriver["Arc<dyn LlmDriver>"]
    AgentLoop["agent_loop<br/>stream(messages, tools)"]
    
    AgentManifest --> ModelCatalog
    ModelCatalog -->|"find_model()<br/>resolve_alias()"| CreateDriver
    CreateDriver -->|"provider=anthropic"| AnthropicDriver
    CreateDriver -->|"provider=gemini"| GeminiDriver
    CreateDriver -->|"provider=openai<br/>groq, together, etc."| OpenAIDriver
    CreateDriver -->|"provider=claude-code"| ClaudeCodeDriver
    CreateDriver -->|"provider=github-copilot"| CopilotDriver
    
    AnthropicDriver --> LlmDriver
    GeminiDriver --> LlmDriver
    OpenAIDriver --> LlmDriver
    ClaudeCodeDriver --> LlmDriver
    CopilotDriver --> LlmDriver
    
    LlmDriver --> AgentLoop
```

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:223-428](), [crates/openfang-runtime/src/model_catalog.rs:19-51]()

---

## Model Catalog System

The `ModelCatalog` struct [crates/openfang-runtime/src/model_catalog.rs:20-24]() maintains a comprehensive registry of available models with associated metadata. It provides alias resolution, provider authentication detection, and dynamic model discovery for local providers.

**ModelCatalog Core Responsibilities**

```mermaid
graph TB
    subgraph "ModelCatalog Data Structures"
        Models["models: Vec<ModelCatalogEntry>"]
        Aliases["aliases: HashMap<String, String>"]
        Providers["providers: Vec<ProviderInfo>"]
    end
    
    subgraph "Key Operations"
        FindModel["find_model(id_or_alias)"]
        ResolveAlias["resolve_alias(alias)"]
        DetectAuth["detect_auth()<br/>check env vars"]
        PricingLookup["pricing(model_id)"]
        AvailableModels["available_models()<br/>filter by auth_status"]
    end
    
    Models --> FindModel
    Aliases --> ResolveAlias
    Providers --> DetectAuth
    
    FindModel -->|"ModelCatalogEntry"| PricingLookup
    DetectAuth -->|"update AuthStatus"| AvailableModels
```

### Model Entry Structure

Each `ModelCatalogEntry` [crates/openfang-types/src/model_catalog.rs:128-154]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Canonical identifier (e.g., `"claude-3-5-sonnet-20241022"`) |
| `display_name` | String | Human-readable name (e.g., `"Claude 3.5 Sonnet"`) |
| `provider` | String | Provider ID (e.g., `"anthropic"`) |
| `tier` | ModelTier | Capability tier (Frontier/Smart/Balanced/Fast/Local/Custom) |
| `context_window` | u64 | Maximum context tokens |
| `max_output_tokens` | u64 | Maximum output tokens |
| `input_cost_per_m` | f64 | USD per million input tokens |
| `output_cost_per_m` | f64 | USD per million output tokens |
| `supports_tools` | bool | Function calling support |
| `supports_vision` | bool | Image input support |
| `supports_streaming` | bool | Streaming response support |
| `aliases` | Vec\<String\> | Shorthand aliases (e.g., `["sonnet", "claude-sonnet"]`) |

**Sources:** [crates/openfang-types/src/model_catalog.rs:128-154]()

### Model Tiers

The `ModelTier` enum [crates/openfang-types/src/model_catalog.rs:74-88]() categorizes models by capability and cost:

```rust
pub enum ModelTier {
    Frontier,   // Claude Opus, GPT-4o
    Smart,      // Claude Sonnet, Gemini 2.0 Flash
    Balanced,   // GPT-4o-mini, Groq Llama
    Fast,       // Claude Haiku
    Local,      // Ollama, vLLM, LM Studio
    Custom,     // User-defined runtime additions
}
```

**Sources:** [crates/openfang-types/src/model_catalog.rs:74-88]()

---

## Provider Detection and Authentication

The catalog performs automatic provider detection by scanning environment variables for API keys. This happens during `ModelCatalog::detect_auth()` [crates/openfang-runtime/src/model_catalog.rs:57-117](), which checks for the presence of credential environment variables defined in `ProviderDefaults` [crates/openfang-runtime/src/drivers/mod.rs:31-36]().

### Special Authentication Cases

**CLI-Based Providers**
For `claude-code` and `qwen-code`, the system probes for CLI installation rather than API keys using `claude_code_available()` [crates/openfang-runtime/src/model_catalog.rs:62]() and `qwen_code_available()` [crates/openfang-runtime/src/model_catalog.rs:70]().

**GitHub Copilot**
The `CopilotDriver` check looks for persisted OAuth tokens in the `.openfang` directory [crates/openfang-runtime/src/model_catalog.rs:79-91]().

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:57-117](), [crates/openfang-runtime/src/drivers/mod.rs:31-190]()

---

## Driver Architecture

The `create_driver` function [crates/openfang-runtime/src/drivers/mod.rs:223-225]() implements a factory pattern that routes to provider-specific implementations based on the `DriverConfig.provider` field.

**Driver Instantiation Logic**

```mermaid
graph TB
    DriverConfig["DriverConfig<br/>{provider, api_key, base_url}"]
    CreateDriver["create_driver(config)"]
    
    subgraph "Provider Routing"
        CheckAnthropic{"provider == 'anthropic'?"}
        CheckGemini{"provider == 'gemini'?"}
        CheckClaudeCode{"provider == 'claude-code'?"}
        CheckCopilot{"provider == 'github-copilot'?"}
        ProviderDefaults["provider_defaults(provider)"]
        CustomProvider["Custom OpenAI-compatible<br/>(base_url required)"]
    end
    
    DriverConfig --> CreateDriver
    CreateDriver --> CheckAnthropic
    CheckAnthropic -->|"yes"| AnthropicDriver["AnthropicDriver::new(api_key, base_url)"]
    CheckAnthropic -->|"no"| CheckGemini
    CheckGemini -->|"yes"| GeminiDriver["GeminiDriver::new(api_key, base_url)"]
    CheckGemini -->|"no"| CheckClaudeCode
    CheckClaudeCode -->|"yes"| ClaudeCodeDriver["ClaudeCodeDriver::new(cli_path, skip_permissions)"]
    CheckClaudeCode -->|"no"| CheckCopilot
    CheckCopilot -->|"yes"| CopilotDriver["CopilotDriver::new(github_token, base_url)"]
    CheckCopilot -->|"no"| ProviderDefaults
    ProviderDefaults -->|"known provider"| OpenAIDriver["OpenAIDriver::new(api_key, base_url)"]
    ProviderDefaults -->|"unknown"| CustomProvider
    CustomProvider --> OpenAIDriver
```

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:223-428]()

---

## Supported Providers

OpenFang supports 39 providers across cloud APIs, local inference engines, and CLI-based tools. Base URLs are centralized in `crates/openfang-types/src/model_catalog.rs` [crates/openfang-types/src/model_catalog.rs:11-69]().

### Major Providers

| Provider ID | API Key Env | Base URL | Driver Type |
|-------------|-------------|----------|-------------|
| `anthropic` | `ANTHROPIC_API_KEY` | `ANTHROPIC_BASE_URL` | AnthropicDriver |
| `openai` | `OPENAI_API_KEY` | `OPENAI_BASE_URL` | OpenAIDriver |
| `gemini` | `GEMINI_API_KEY` | `GEMINI_BASE_URL` | GeminiDriver |
| `deepseek` | `DEEPSEEK_API_KEY` | `DEEPSEEK_BASE_URL` | OpenAIDriver |
| `groq` | `GROQ_API_KEY` | `GROQ_BASE_URL` | OpenAIDriver |
| `openrouter` | `OPENROUTER_API_KEY` | `OPENROUTER_BASE_URL` | OpenAIDriver |
| `github-copilot` | `COPILOT_CLIENT_ID` | `GITHUB_COPILOT_BASE_URL` | CopilotDriver |

**Sources:** [crates/openfang-types/src/model_catalog.rs:11-69](), [crates/openfang-runtime/src/drivers/mod.rs:39-190]()

### Local Inference Engines

| Provider | Default URL | Key Required |
|----------|-------------|--------------|
| `ollama` | `OLLAMA_BASE_URL` | No |
| `vllm` | `VLLM_BASE_URL` | No |
| `lmstudio` | `LMSTUDIO_BASE_URL` | No |

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:81-95](), [crates/openfang-types/src/model_catalog.rs:20-22]()

---

## Cost Tracking and Metering

The `MeteringEngine` [crates/openfang-kernel/src/metering.rs:9-12]() uses the metadata from the `ModelCatalog` to calculate real-time usage costs for every LLM call. It enforces hourly, daily, and monthly quotas [crates/openfang-kernel/src/metering.rs:27-62]() and tracks usage across all models [crates/openfang-kernel/src/metering.rs:141-143]().

**Sources:** [crates/openfang-kernel/src/metering.rs:9-62]()

---

# Page: Model Catalog and Provider Detection

# Model Catalog and Provider Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [crates/openfang-channels/src/formatter.rs](crates/openfang-channels/src/formatter.rs)
- [crates/openfang-desktop/gen/schemas/linux-schema.json](crates/openfang-desktop/gen/schemas/linux-schema.json)
- [crates/openfang-kernel/src/metering.rs](crates/openfang-kernel/src/metering.rs)
- [crates/openfang-runtime/src/drivers/mod.rs](crates/openfang-runtime/src/drivers/mod.rs)
- [crates/openfang-runtime/src/model_catalog.rs](crates/openfang-runtime/src/model_catalog.rs)
- [crates/openfang-types/src/model_catalog.rs](crates/openfang-types/src/model_catalog.rs)
- [docs/providers.md](docs/providers.md)

</details>



## Purpose and Scope

The Model Catalog system provides a comprehensive registry of LLM models and providers, enabling automatic detection of configured credentials, model metadata lookups, pricing calculations, and alias resolution. The catalog maintains information for 130+ builtin models across 39 providers, with support for dynamic discovery of locally-hosted models.

This page covers the catalog structure, provider authentication detection, and model lookup mechanisms. For information about how the catalog is used to instantiate driver instances, see [Driver Architecture](). For provider-specific driver implementations, see [OpenAI-Compatible Driver]() and [Specialized Drivers]().

---

## Core Architecture

The catalog is implemented by the `ModelCatalog` struct, which maintains three primary data structures: a model registry, an alias map, and a provider registry.

**ModelCatalog Structure**

```mermaid
graph TB
    subgraph "ModelCatalog_Entity [crates/openfang-runtime/src/model_catalog.rs]"
        Models["models: Vec<ModelCatalogEntry><br/>130+ builtin entries"]
        Aliases["aliases: HashMap<String, String><br/>50+ alias mappings"]
        Providers["providers: Vec<ProviderInfo><br/>39 provider entries"]
    end
    
    subgraph "ModelCatalogEntry_Fields [crates/openfang-types/src/model_catalog.rs]"
        EntryID["id: String<br/>Canonical model identifier"]
        EntryDisplay["display_name: String<br/>Human-readable name"]
        EntryProvider["provider: String<br/>Provider ID reference"]
        EntryTier["tier: ModelTier<br/>Frontier/Smart/Balanced/Fast/Local"]
        EntryContext["context_window: u64<br/>Maximum input tokens"]
        EntryMaxOut["max_output_tokens: u64<br/>Maximum response tokens"]
        EntryCostIn["input_cost_per_m: f64<br/>$ per million input tokens"]
        EntryCostOut["output_cost_per_m: f64<br/>$ per million output tokens"]
        EntryTools["supports_tools: bool"]
        EntryVision["supports_vision: bool"]
        EntryStream["supports_streaming: bool"]
        EntryAliases["aliases: Vec<String><br/>Model-specific aliases"]
    end
    
    subgraph "ProviderInfo_Fields [crates/openfang-types/src/model_catalog.rs]"
        ProvID["id: String<br/>Provider identifier"]
        ProvDisplay["display_name: String<br/>Human-readable name"]
        ProvKeyEnv["api_key_env: String<br/>Environment variable name"]
        ProvBaseURL["base_url: String<br/>API endpoint"]
        ProvKeyRequired["key_required: bool<br/>Whether auth is mandatory"]
        ProvAuthStatus["auth_status: AuthStatus<br/>Missing/Configured/NotRequired"]
        ProvModelCount["model_count: usize<br/>Number of registered models"]
    end
    
    Models --> EntryID
    Models --> EntryProvider
    Providers --> ProvID
    Providers --> ProvAuthStatus
    Aliases --> Models
```

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:20-24](), [crates/openfang-types/src/model_catalog.rs:128-154](), [crates/openfang-types/src/model_catalog.rs:175-195]()

The catalog is initialized with builtin data from three internal functions:

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `builtin_providers()` | Creates 39 `ProviderInfo` entries with base URLs and API key env vars | [crates/openfang-runtime/src/model_catalog.rs:414-778]() |
| `builtin_models()` | Creates 130+ `ModelCatalogEntry` instances with pricing and capability metadata | [crates/openfang-runtime/src/model_catalog.rs:862-3620]() |
| `builtin_aliases()` | Creates 50+ short-name mappings (e.g., "sonnet" → "claude-sonnet-4-20250514") | [crates/openfang-runtime/src/model_catalog.rs:780-860]() |

During initialization in `ModelCatalog::new()`, the catalog automatically registers model-specific aliases and calculates provider model counts:

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:26-51]()

---

## Provider Types and Base URLs

The catalog organizes providers into several categories based on their hosting model and authentication requirements.

**Provider Categories**

| Category | Providers | Key Required | Dynamic Discovery |
|----------|-----------|--------------|-------------------|
| **Cloud API** | `anthropic`, `openai`, `gemini`, `deepseek`, `groq`, `openrouter`, `mistral`, `together`, `fireworks` | ✓ | ✗ |
| **Local Inference** | `ollama`, `vllm`, `lmstudio`, `lemonade` | ✗ | ✓ |
| **Pass-through** | `openrouter`, `github-copilot` | ✓ | ✗ |
| **CLI Subprocess** | `claude-code`, `qwen-code` | ✗ | ✗ |
| **Regional (China)** | `qwen`, `minimax`, `zhipu`, `moonshot`, `qianfan`, `volcengine` | ✓ | ✗ |
| **Specialized** | `perplexity`, `cohere`, `ai21`, `cerebras`, `sambanova`, `xai`, `huggingface`, `replicate`, `chutes`, `venice` | ✓ | ✗ |
| **Enterprise** | `bedrock`, `azure` | ✓ | ✗ |

**Base URL Constants**

All base URLs are defined as constants and imported from `openfang_types::model_catalog`:

**Sources:** 
- [crates/openfang-types/src/model_catalog.rs:11-70]() (base URL constants)
- [crates/openfang-runtime/src/model_catalog.rs:6-16]() (imports)
- [crates/openfang-runtime/src/model_catalog.rs:414-778]() (provider definitions using constants)

---

## Provider Authentication Detection

The `detect_auth()` method scans the environment to determine which providers have valid API keys configured. This is called automatically during kernel initialization.

**Authentication Detection Flow**

```mermaid
graph TB
    Start["detect_auth() [crates/openfang-runtime/src/model_catalog.rs:57]"]
    Start --> Loop["Iterate providers"]
    
    Loop --> CheckSpecial{"Special case?"}
    
    CheckSpecial -->|"claude-code"| ProbeClaudeCLI["Call claude_code_available()<br/>[crates/openfang-runtime/src/drivers/claude_code.rs]"]
    CheckSpecial -->|"qwen-code"| ProbeQwenCLI["Call qwen_code_available()<br/>[crates/openfang-runtime/src/drivers/qwen_code.rs]"]
    CheckSpecial -->|"github-copilot"| ProbeCopilot["Call copilot_auth_available()<br/>[crates/openfang-runtime/src/drivers/copilot.rs]"]
    CheckSpecial -->|"No"| CheckKeyReq{"key_required?"}
    
    ProbeClaudeCLI --> SetCLIStatus["Set AuthStatus based on CLI presence"]
    ProbeQwenCLI --> SetCLIStatus
    ProbeCopilot --> SetCLIStatus
    SetCLIStatus --> Continue
    
    CheckKeyReq -->|"false"| SetNotRequired["auth_status = NotRequired"]
    CheckKeyReq -->|"true"| CheckEnv["Check std::env::var(api_key_env)"]
    
    CheckEnv --> CheckFallback{"Provider-specific<br/>fallback?"}
    
    CheckFallback -->|"gemini"| CheckGoogleKey["Check GOOGLE_API_KEY"]
    CheckFallback -->|"codex"| CheckCodexCred["Check OPENAI_API_KEY<br/>or read_codex_credential()"]
    CheckFallback -->|"other"| SetStatus
    
    CheckGoogleKey --> SetStatus["Set AuthStatus:<br/>Configured or Missing"]
    CheckCodexCred --> SetStatus
    
    SetNotRequired --> Continue["Next provider"]
    SetStatus --> Continue
    Continue --> Loop
    
    Loop --> Done["Detection complete"]
```

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:57-117]()

**AuthStatus Enumeration**

The `AuthStatus` enum (defined in `openfang-types`) has three states:

- **`Missing`**: No API key found in environment [crates/openfang-types/src/model_catalog.rs:111]()
- **`Configured`**: API key or alternate authentication detected [crates/openfang-types/src/model_catalog.rs:108]()
- **`NotRequired`**: Provider does not require authentication (local inference servers) [crates/openfang-types/src/model_catalog.rs:113]()

**Special Authentication Cases**

| Provider | Environment Variable | Fallback Mechanism |
|----------|---------------------|-------------------|
| `anthropic` | `ANTHROPIC_API_KEY` | None |
| `openai` | `OPENAI_API_KEY` | None |
| `gemini` | `GEMINI_API_KEY` | `GOOGLE_API_KEY` (secondary) |
| `codex` | `OPENAI_API_KEY` | `read_codex_credential()` reads `$CODEX_HOME/auth.json` |
| `claude-code` | N/A | Probes for `claude-code` CLI binary |
| `qwen-code` | N/A | Probes for `qwen-code` CLI binary |
| `copilot` | `COPILOT_CLIENT_ID` | Probes for OAuth tokens in `~/.openfang` |

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:61-115](), [crates/openfang-runtime/src/drivers/mod.rs:141-145]()

---

## Model Lookup and Alias Resolution

The catalog provides case-insensitive model lookup with automatic alias resolution via the `find_model()` method. It implements a priority system where user-defined models (Custom/Local) take precedence over builtins to prevent shadowing.

**Model Lookup Process**

```mermaid
graph TB
    Start["find_model(id_or_alias) [crates/openfang-runtime/src/model_catalog.rs:131]"]
    Start --> Lower["Convert to lowercase"]
    
    Lower --> PriorityScan{"Scan models[] for ID match"}
    PriorityScan --> UserExact["1. User-defined (Custom/Local) + Exact Case"]
    PriorityScan --> UserCI["2. User-defined + Case-Insensitive"]
    PriorityScan --> BuiltinExact["3. Builtin + Exact Case"]
    PriorityScan --> BuiltinCI["4. Builtin + Case-Insensitive"]
    
    UserExact -->|"Match"| ReturnMatch["Return &ModelCatalogEntry"]
    BuiltinCI -->|"No Match"| DisplayMatch{"Display name match<br/>in models[]?"}
    
    DisplayMatch -->|"Yes"| ReturnDisplay["Return &ModelCatalogEntry"]
    DisplayMatch -->|"No"| CheckAlias{"id_or_alias<br/>in aliases map?"}
    
    CheckAlias -->|"Yes"| GetCanonical["canonical_id = aliases[id_or_alias]"]
    CheckAlias -->|"No"| ReturnNone["Return None"]
    
    GetCanonical --> FindByID["Find model where id == canonical_id"]
    FindByID --> ReturnResolved["Return &ModelCatalogEntry"]
```

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:131-173]()

**Common Aliases**

| Alias | Canonical ID | Provider | Tier |
|-------|-------------|----------|------|
| `sonnet` | `claude-sonnet-4-20250514` | `anthropic` | Smart |
| `opus` | `claude-opus-4-20250514` | `anthropic` | Frontier |
| `gpt4` | `gpt-4o` | `openai` | Smart |
| `flash` | `gemini-2.5-flash` | `gemini` | Smart |
| `deepseek` | `deepseek-chat` | `deepseek` | Smart |

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:780-860]()

---

## Model Tiers

Models are categorized into six tiers (defined in `ModelTier`) based on performance, cost, and latency characteristics:

| Tier | Description | Typical Context Window | Example Models |
|------|-------------|------------------------|----------------|
| **Frontier** | Cutting-edge flagship models | 200K+ | `claude-opus-4-20250514`, `gpt-4.1` |
| **Smart** | Balanced performance/cost | 128K-256K | `claude-sonnet-4-20250514`, `gpt-4o` |
| **Balanced** | Mid-tier optimization | 32K-128K | `llama-3.3-70b-versatile` |
| **Fast** | Low-latency, economical | 8K-128K | `gpt-4o-mini` |
| **Local** | Self-hosted (Ollama, vLLM) | Varies | `llama3.2` |
| **Custom** | User-defined runtime models | Varies | `my-finetuned-model` |

**Sources:** [crates/openfang-types/src/model_catalog.rs:74-88](), [crates/openfang-runtime/src/model_catalog.rs:862-3620]()

---

## Cost Tracking and Pricing

The `MeteringEngine` uses the catalog's pricing metadata to track LLM costs and enforce spending quotas.

**Pricing Metadata Lookup**

The `record()` function in `MeteringEngine` persists usage data, while `estimate_cost()` (approximate table shown below) provides a breakdown of costs per million tokens based on `ModelCatalogEntry` fields.

| Model Family | Input $/M | Output $/M |
|--------------|-----------|------------|
| `claude-haiku` | 0.25 | 1.25 |
| `gpt-4o` | 2.50 | 10.00 |
| `gemini-2.5-flash` | 0.15 | 0.60 |
| `deepseek-chat` | 0.27 | 1.10 |

**Sources:** [crates/openfang-kernel/src/metering.rs:21-23](), [crates/openfang-kernel/src/metering.rs:145-175](), [crates/openfang-types/src/model_catalog.rs:142-144]()

---

## Integration with Driver System

The Model Catalog serves as the metadata layer for the LLM driver factory. When resolving a model ID:

1. **Kernel** receives model ID from user configuration or request.
2. **ModelCatalog** resolves alias to canonical ID via `find_model()`. [crates/openfang-runtime/src/model_catalog.rs:131-173]()
3. **ModelCatalogEntry** provides the `provider` field used to select the driver. [crates/openfang-types/src/model_catalog.rs:134]()
4. **ProviderInfo** provides the `base_url` and `auth_status`. [crates/openfang-types/src/model_catalog.rs:184-190]()
5. **create_driver()** in `crates/openfang-runtime/src/drivers/mod.rs` instantiates the appropriate `LlmDriver` (e.g., `OpenAIDriver`, `GeminiDriver`).

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:131-173](), [crates/openfang-runtime/src/model_catalog.rs:19-24](), [crates/openfang-runtime/src/drivers/mod.rs:17-28]()

---

# Page: Driver Architecture

# Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-hands/bundled/browser/HAND.toml](crates/openfang-hands/bundled/browser/HAND.toml)
- [crates/openfang-runtime/src/drivers/fallback.rs](crates/openfang-runtime/src/drivers/fallback.rs)
- [crates/openfang-runtime/src/drivers/mod.rs](crates/openfang-runtime/src/drivers/mod.rs)
- [crates/openfang-runtime/src/llm_driver.rs](crates/openfang-runtime/src/llm_driver.rs)
- [crates/openfang-types/src/model_catalog.rs](crates/openfang-types/src/model_catalog.rs)

</details>



This document describes the LLM driver abstraction layer in OpenFang, which provides a unified interface for interacting with 35+ LLM providers. It covers the `LlmDriver` trait, the `create_driver` factory function, provider defaults, and the driver instantiation logic.

---

## Purpose and Scope

The driver architecture abstracts away provider-specific API differences, enabling OpenFang to support a vast model catalog through a single unified interface. This system handles:

- The `LlmDriver` trait defining the standard interface for completions. [crates/openfang-runtime/src/llm_driver.rs:145-171]()
- The `create_driver` factory function that instantiates drivers based on provider name. [crates/openfang-runtime/src/drivers/mod.rs:247-428]()
- The `provider_defaults` system that supplies base URLs and API key environment variables. [crates/openfang-runtime/src/drivers/mod.rs:37-221]()
- Fallback logic for chaining multiple models/providers. [crates/openfang-runtime/src/drivers/fallback.rs:16-34]()

**Sources:** [crates/openfang-runtime/src/llm_driver.rs:1-171](), [crates/openfang-runtime/src/drivers/mod.rs:1-428]()

---

## Driver Abstraction Layer

OpenFang uses a trait-based abstraction to support multiple LLM providers. All drivers implement the `LlmDriver` trait, which defines two core methods: `complete` (non-streaming) and `stream` (streaming responses).

### Driver Hierarchy and Entity Mapping

The following diagram bridges the "Natural Language Space" of providers to the "Code Entity Space" of specific driver implementations.

```mermaid
graph TB
    subgraph "Trait Interface [crates/openfang-runtime/src/llm_driver.rs]"
        LlmDriver["LlmDriver trait<br/>complete()<br/>stream()"]
    end
    
    subgraph "Native Drivers"
        Anthropic["AnthropicDriver<br/>[drivers/anthropic.rs]"]
        Gemini["GeminiDriver<br/>[drivers/gemini.rs]"]
        Bedrock["BedrockDriver<br/>[drivers/bedrock.rs]"]
        Vertex["VertexDriver<br/>[drivers/vertex.rs]"]
    end
    
    subgraph "OpenAI-Compatible Generic [drivers/openai.rs]"
        OpenAI["OpenAIDriver<br/>(Base implementation)"]
        Groq["Groq provider"]
        DeepSeek["DeepSeek provider"]
        Ollama["Ollama (local)"]
        VLLM["vLLM (local)"]
    end
    
    subgraph "Specialized/Process Drivers"
        ClaudeCode["ClaudeCodeDriver<br/>[drivers/claude_code.rs]"]
        QwenCode["QwenCodeDriver<br/>[drivers/qwen_code.rs]"]
        Copilot["CopilotDriver<br/>[drivers/copilot.rs]"]
    end
    
    subgraph "Resilience Wrapper"
        Fallback["FallbackDriver<br/>[drivers/fallback.rs]"]
    end
    
    LlmDriver --> Anthropic
    LlmDriver --> Gemini
    LlmDriver --> OpenAI
    LlmDriver --> ClaudeCode
    LlmDriver --> QwenCode
    LlmDriver --> Copilot
    LlmDriver --> Fallback
    LlmDriver --> Bedrock
    LlmDriver --> Vertex
    
    OpenAI --> Groq
    OpenAI --> DeepSeek
    OpenAI --> Ollama
    OpenAI --> VLLM
    
    Fallback --> LlmDriver
```

**Sources:** [crates/openfang-runtime/src/llm_driver.rs:144-171](), [crates/openfang-runtime/src/drivers/mod.rs:1-15](), [crates/openfang-runtime/src/drivers/fallback.rs:36-115]()

---

## Driver Factory and Instantiation

The `create_driver` function is the central factory that instantiates drivers based on a `DriverConfig`. It dispatches to different driver implementations based on the provider name and configuration. [crates/openfang-runtime/src/drivers/mod.rs:247-428]()

### Instantiation Logic Flow

This diagram maps the logical decision-making process in `create_driver` to the internal functions and structs used for instantiation.

```mermaid
graph TD
    Config["DriverConfig<br/>[llm_driver.rs]"] --> Factory["create_driver()<br/>[drivers/mod.rs]"]
    
    Factory --> MatchProvider{"match config.provider"}
    
    MatchProvider -->|"anthropic"| AnthropicNew["AnthropicDriver::new()"]
    MatchProvider -->|"gemini"| GeminiNew["GeminiDriver::new()"]
    MatchProvider -->|"claude-code"| ClaudeNew["ClaudeCodeDriver::new()"]
    MatchProvider -->|"copilot"| CopilotNew["CopilotDriver::new()"]
    MatchProvider -->|"bedrock"| BedrockNew["BedrockDriver::new()"]
    MatchProvider -->|"vertex"| VertexNew["VertexDriver::new()"]
    
    MatchProvider -->|Default| Defaults["provider_defaults(provider)<br/>[drivers/mod.rs]"]
    
    Defaults --> Found{"Defaults Found?"}
    Found -->|Yes| OaiNew["OpenAIDriver::new()"]
    Found -->|No| CheckBaseUrl{"config.base_url.is_some()?"}
    
    CheckBaseUrl -->|Yes| OaiCustom["OpenAIDriver::new()"]
    CheckBaseUrl -->|No| Err["LlmError::Api"]
    
    OaiNew --> AzureCheck{"provider == 'azure'?"}
    AzureCheck -->|Yes| AzureNew["OpenAIDriver::new_azure()"]
    AzureCheck -->|No| ExtraHeaders["with_extra_headers()"]
```

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:247-428](), [crates/openfang-runtime/src/llm_driver.rs:173-191]()

---

## Provider Defaults System

The `provider_defaults` function returns a `ProviderDefaults` struct containing the canonical base URL and API key environment variable for known providers. [crates/openfang-runtime/src/drivers/mod.rs:37-221]()

### Supported Providers Reference

| Provider | Base URL Constant | API Key Env Var | Key Required |
|----------|-------------------|-----------------|--------------|
| `openai` | `OPENAI_BASE_URL` | `OPENAI_API_KEY` | Yes |
| `anthropic` | `ANTHROPIC_BASE_URL` | `ANTHROPIC_API_KEY` | Yes |
| `gemini` | `GEMINI_BASE_URL` | `GEMINI_API_KEY` | Yes |
| `deepseek` | `DEEPSEEK_BASE_URL` | `DEEPSEEK_API_KEY` | Yes |
| `groq` | `GROQ_BASE_URL` | `GROQ_API_KEY` | Yes |
| `ollama` | `OLLAMA_BASE_URL` | `OLLAMA_API_KEY` | No |
| `vllm` | `VLLM_BASE_URL` | `VLLM_API_KEY` | No |
| `openrouter`| `OPENROUTER_BASE_URL` | `OPENROUTER_API_KEY` | Yes |
| `mistral` | `MISTRAL_BASE_URL` | `MISTRAL_API_KEY` | Yes |
| `together` | `TOGETHER_BASE_URL` | `TOGETHER_API_KEY` | Yes |
| `fireworks` | `FIREWORKS_BASE_URL` | `FIREWORKS_API_KEY` | Yes |
| `kimi` / `moonshot` | `MOONSHOT_BASE_URL` | `MOONSHOT_API_KEY` | Yes |
| `xai` | `XAI_BASE_URL` | `XAI_API_KEY` | Yes |
| `perplexity` | `PERPLEXITY_BASE_URL` | `PERPLEXITY_API_KEY` | Yes |

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:37-221](), [crates/openfang-types/src/model_catalog.rs:11-60]()

---

## Driver Types

### 1. Native Implementations
Native drivers implement provider-specific protocols that differ significantly from OpenAI's format.
- **AnthropicDriver**: Implements the Messages API and specific tool-calling formats. [crates/openfang-runtime/src/drivers/anthropic.rs]()
- **GeminiDriver**: Uses Google's `generateContent` API and supports specialized `ThinkingDelta` events for reasoning models. [crates/openfang-runtime/src/drivers/gemini.rs]()
- **BedrockDriver**: Supports AWS Bedrock runtime for models like Claude and Llama. [crates/openfang-runtime/src/drivers/bedrock.rs]()

### 2. OpenAI-Compatible Reuse
The `OpenAIDriver` is a highly configurable implementation used for 30+ providers. It includes logic for:
- **Azure Mode**: Deployment-based URL schemes and `api-key` headers. [crates/openfang-runtime/src/drivers/mod.rs:313-324]()
- **Provider-Specific Adjustments**: Handling specialized headers for providers like OpenRouter (`HTTP-Referer`, `X-Title`) or Together AI. [crates/openfang-runtime/src/drivers/mod.rs:271-294]()

### 3. Specialized Drivers
- **ClaudeCodeDriver**: Spawns a CLI subprocess for the `claude` command, useful for local environment integration. [crates/openfang-runtime/src/drivers/claude_code.rs]()
- **CopilotDriver**: Handles the GitHub OAuth token exchange flow to retrieve temporary Copilot API tokens. [crates/openfang-runtime/src/drivers/copilot.rs]()
- **FallbackDriver**: Wraps an ordered chain of drivers. If the primary driver fails with a retryable error (like `RateLimited` or `Overloaded`), it automatically tries the next driver in the sequence. [crates/openfang-runtime/src/drivers/fallback.rs:16-18](), [crates/openfang-runtime/src/drivers/fallback.rs:41-67]()

---

## Core Data Structures

### CompletionRequest
The standard input for any driver completion. [crates/openfang-runtime/src/llm_driver.rs:52-68]()
- `model`: Model identifier.
- `messages`: Conversation history.
- `tools`: Available tool definitions.
- `thinking`: Configuration for reasoning/extended thinking (e.g., for Gemini or Claude).

### CompletionResponse
The standard output containing generated content and usage stats. [crates/openfang-runtime/src/llm_driver.rs:71-81]()
- `content`: Vector of `ContentBlock` (Text, Thinking, ToolUse, etc.).
- `stop_reason`: Why generation stopped (e.g., `EndTurn`, `ToolUse`).
- `usage`: `TokenUsage` statistics.

### StreamEvent
Events emitted during streaming to provide real-time feedback. [crates/openfang-runtime/src/llm_driver.rs:110-143]()
- `TextDelta`: Incremental text content.
- `ThinkingDelta`: Incremental reasoning/thought process.
- `ToolUseStart` / `ToolUseEnd`: Lifecycle of a tool invocation.
- `ContentComplete`: Final response metadata including usage and stop reason.

**Sources:** [crates/openfang-runtime/src/llm_driver.rs:52-143]()

---

## Error Classification

The `LlmError` enum categorizes various failure modes encountered during driver operations, allowing the system to distinguish between transient issues (like rate limits) and permanent failures. [crates/openfang-runtime/src/llm_driver.rs:12-49]()

| Error Variant | Description |
|---------------|-------------|
| `Http(String)` | Low-level network or transport failure. |
| `Api { status, message }` | Provider returned a non-200 status code. |
| `RateLimited { retry_after_ms }` | Provider is throttling requests. |
| `Overloaded { retry_after_ms }` | Model is currently under too much load. |
| `AuthenticationFailed(String)` | Invalid or expired API credentials. |
| `ModelNotFound(String)` | The requested model ID is invalid for the provider. |

**Sources:** [crates/openfang-runtime/src/llm_driver.rs:12-49]()

---

# Page: OpenAI-Compatible Driver

# OpenAI-Compatible Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-runtime/src/drivers/anthropic.rs](crates/openfang-runtime/src/drivers/anthropic.rs)
- [crates/openfang-runtime/src/drivers/bedrock.rs](crates/openfang-runtime/src/drivers/bedrock.rs)
- [crates/openfang-runtime/src/drivers/openai.rs](crates/openfang-runtime/src/drivers/openai.rs)
- [crates/openfang-runtime/src/drivers/vertex.rs](crates/openfang-runtime/src/drivers/vertex.rs)
- [docs/VERTEX_AI_LOCAL_TESTING.md](docs/VERTEX_AI_LOCAL_TESTING.md)
- [rustfmt.toml](rustfmt.toml)
- [start-vertex.bat](start-vertex.bat)
- [test_vertex_e2e.py](test_vertex_e2e.py)

</details>



The `OpenAIDriver` is a concrete implementation of the `LlmDriver` trait that provides compatibility with the OpenAI Chat Completions API format. This driver is used for 30+ providers including OpenAI, Ollama, vLLM, LM Studio, Groq, and any other service implementing the OpenAI-compatible `/chat/completions` endpoint. For information about the `LlmDriver` trait abstraction, see [Driver Architecture](4.2). For provider-specific drivers like Gemini or Claude, see [Specialized Drivers](4.4).

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:1-21](), [crates/openfang-runtime/src/drivers/mod.rs:1-15]()

## Driver Structure

The `OpenAIDriver` struct manages HTTP communication with OpenAI-compatible endpoints and handles provider-specific parameter adaptations. It supports standard OpenAI, Azure OpenAI URL schemes, and custom header injection for environments like GitHub Copilot.

```mermaid
graph TB
    subgraph "OpenAIDriver [crates/openfang-runtime/src/drivers/openai.rs]"
        ApiKey["api_key: Zeroizing<String><br/>Bearer token (auto-redacted)"]
        BaseUrl["base_url: String<br/>Provider endpoint"]
        Client["client: reqwest::Client<br/>HTTP client with USER_AGENT"]
        ExtraHeaders["extra_headers: Vec<(String, String)><br/>Custom headers (e.g. Copilot auth)"]
        AzureMode["azure_mode: bool<br/>Toggle for Azure URL scheme"]
    end
    
    subgraph "LlmDriver Trait Implementation"
        Complete["complete()<br/>Non-streaming request"]
        Stream["stream()<br/>Server-Sent Events"]
    end
    
    subgraph "Request Pipeline"
        CompReq["CompletionRequest"]
        Transform["OaiRequest transformation"]
        Retry["Retry loop (3 attempts)"]
        Adapt["Auto-adaptation logic"]
        HTTP["reqwest::RequestBuilder"]
    end
    
    subgraph "Response Handling"
        OaiResp["OaiResponse / OaiStreamEvent"]
        Parse["Parse JSON/SSE"]
        Extract["Extract content blocks"]
        CompResp["CompletionResponse"]
    end
    
    ApiKey --> HTTP
    BaseUrl --> HTTP
    Client --> HTTP
    ExtraHeaders --> HTTP
    AzureMode --> HTTP
    
    Complete --> CompReq
    Stream --> CompReq
    CompReq --> Transform
    Transform --> Retry
    Retry --> Adapt
    Adapt --> HTTP
    HTTP --> Parse
    Parse --> OaiResp
    OaiResp --> Extract
    Extract --> CompResp
```

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:18-107]()

## Request Transformation

The driver converts OpenFang's internal message format to OpenAI's API schema. This involves transforming `CompletionRequest` into `OaiRequest` with appropriate field mappings and provider-specific adaptations.

```mermaid
graph LR
    subgraph "Input Types [openfang-types::message]"
        CompReq["CompletionRequest"]
        Msg["Message"]
        MsgContent["MessageContent"]
        ContentBlock["ContentBlock"]
    end
    
    subgraph "Output Types [crates/openfang-runtime/src/drivers/openai.rs]"
        OaiReq["OaiRequest"]
        OaiMsg["OaiMessage"]
        OaiContent["OaiMessageContent"]
        OaiPart["OaiContentPart"]
        OaiToolCall["OaiToolCall"]
        OaiTool["OaiTool"]
    end
    
    CompReq --> OaiReq
    Msg --> OaiMsg
    MsgContent --> OaiContent
    ContentBlock --> OaiPart
    ContentBlock --> OaiToolCall
    ContentBlock --> OaiTool
```

**Key Transformations:**

| Source (`openfang-types`) | Target (OpenAI Format) | Implementation Detail |
|------------------------|----------------|-------|
| `Role::User` | `role: "user"` | [crates/openfang-runtime/src/drivers/openai.rs:655-655]() |
| `Role::Assistant` | `role: "assistant"` | [crates/openfang-runtime/src/drivers/openai.rs:656-656]() |
| `Role::System` | `role: "system"` | [crates/openfang-runtime/src/drivers/openai.rs:657-657]() |
| `ContentBlock::ToolResult` | `role: "tool"` + `tool_call_id` | [crates/openfang-runtime/src/drivers/openai.rs:700-716]() |
| `ContentBlock::ToolUse` | `tool_calls` array | [crates/openfang-runtime/src/drivers/openai.rs:677-695]() |
| `ContentBlock::Image` | `type: "image_url"` | [crates/openfang-runtime/src/drivers/openai.rs:749-758]() |

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:654-765]()

## Model-Specific Parameter Handling

The driver automatically adapts request parameters based on model name patterns to avoid API errors. This logic is implemented in helper functions that detect model capabilities and limitations.

```mermaid
graph TB
    Model["Model Name String"]
    
    CheckCompletion["uses_completion_tokens()"]
    CheckTemp["rejects_temperature()"]
    CheckTempOne["temperature_must_be_one()"]
    CheckKimi["needs_reasoning_content()"]
    
    SetMaxTokens["max_tokens: u32"]
    SetMaxCompletion["max_completion_tokens: u32"]
    SetTempNone["temperature: None"]
    SetTempOne["temperature: Some(1.0)"]
    SetTempReq["temperature: Some(request.temperature)"]
    SetReasoning["reasoning_content: Some('')"]
    
    Model --> CheckCompletion
    Model --> CheckTemp
    Model --> CheckTempOne
    Model --> CheckKimi
    
    CheckCompletion -- "gpt-5, o1, o3, o4" --> SetMaxCompletion
    CheckCompletion -- "other" --> SetMaxTokens
    
    CheckKimi -- "moonshot/kimi" --> SetReasoning
    
    CheckTempOne -- "kimi-k2" --> SetTempOne
    
    CheckTemp -- "o-series, gpt-5-mini, deepseek-r1" --> SetTempNone
    CheckTemp -- "other" --> SetTempReq
```

### Model Parameter Rules

| Model Pattern | Token Field | Temperature Behavior | Reasoning Support |
|--------------|------------------|----------------------------|-------------|
| `gpt-5*`, `o1*`, `o3*`, `o4*` | `max_completion_tokens` | Omitted (`None`) | Native reasoning |
| `deepseek-r1`, `*reasoning*` | `max_tokens` | Omitted (`None`) | Native reasoning |
| `kimi-k2*` | `max_tokens` | Forced to `1.0` | — |
| `moonshot/*`, `*kimi*` | `max_tokens` | Standard | `reasoning_content` hack |

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:145-182](), [crates/openfang-runtime/src/drivers/openai.rs:370-400]()

## Error Recovery and Auto-Adaptation

The driver implements a retry loop in `complete()` and `stream()` that attempts to recover from common API errors by modifying request parameters.

```mermaid
stateDiagram-v2
    [*] --> SendRequest
    
    SendRequest --> Check429: HTTP 429 / 503
    SendRequest --> CheckTempError: HTTP 400 (Temperature)
    SendRequest --> CheckMaxTokensSwitch: HTTP 400 (Field name)
    SendRequest --> CheckMaxTokensCap: HTTP 400 (Token limit)
    SendRequest --> CheckGroqFailed: HTTP 400 (Groq XML)
    
    Check429 --> Backoff: attempt < 3
    Backoff --> SendRequest
    
    CheckTempError --> StripTemp: Remove temperature
    StripTemp --> SendRequest
    
    CheckMaxTokensSwitch --> SwitchField: Use max_completion_tokens
    SwitchField --> SendRequest
    
    CheckMaxTokensCap --> CapValue: Auto-cap to provider limit
    CapValue --> SendRequest
    
    CheckGroqFailed --> ParseXML: Extract tool calls from body
    ParseXML --> Success: Valid ToolCall
    
    Success --> [*]
```

### Recovery Strategies

| Error Type | Action Taken | Source |
|--------------|--------|--------|
| Rate Limit (429) | Exponential backoff (2s * attempt) | [crates/openfang-runtime/src/drivers/openai.rs:414-428]() |
| Unsupported Parameter | Strips `temperature` or `stream_options` | [crates/openfang-runtime/src/drivers/openai.rs:435-455]() |
| Token Field Mismatch | Switches `max_tokens` to `max_completion_tokens` | [crates/openfang-runtime/src/drivers/openai.rs:460-473]() |
| Token Limit Exceeded | Parses limit from error string and caps request | [crates/openfang-runtime/src/drivers/openai.rs:475-498]() |
| Groq XML Failure | Parses `failed_generation` for XML tool tags | [crates/openfang-runtime/src/drivers/openai.rs:1359-1435]() |

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:401-523](), [crates/openfang-runtime/src/drivers/openai.rs:820-955]()

## Streaming and Thinking

The `stream()` method processes Server-Sent Events (SSE). It utilizes a `StreamingThinkFilter` to handle models that wrap reasoning in `<think>` tags or use the `reasoning_content` field.

### SSE Processing Flow

1.  **Request:** POST with `stream: true`.
2.  **SSE Loop:** Reads lines starting with `data: `.
3.  **Parsing:** Deserializes into `OaiStreamEvent`.
4.  **Thinking Filter:** Text deltas are passed through `StreamingThinkFilter::process()`.
5.  **Event Emission:** Emits `StreamEvent::TextDelta` or `StreamEvent::ThinkingDelta` to the caller.
6.  **Tool Accumulation:** Tool call deltas are buffered until the `finish_reason` is received.

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:962-1130](), [crates/openfang-runtime/src/think_filter.rs:1-135]()

### Thinking-Only Responses

For reasoning models (like DeepSeek-R1) that may return only a `reasoning_content` block without a final `content` string, the driver performs a "thinking-to-text" conversion. It extracts the last paragraph of the thinking content to serve as a synthetic response, ensuring the agent has a valid message to process.

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:571-585](), [crates/openfang-runtime/src/drivers/openai.rs:1303-1332]()

## Initialization and Security

The driver is typically instantiated via `OpenAIDriver::new` or `OpenAIDriver::new_azure`. It uses `Zeroizing<String>` for the API key to ensure that sensitive credentials are wiped from memory when the driver is dropped.

```rust
// crates/openfang-runtime/src/drivers/openai.rs:30-41
pub fn new(api_key: String, base_url: String) -> Self {
    Self {
        api_key: Zeroizing::new(api_key),
        base_url,
        client: reqwest::Client::builder()
            .user_agent(crate::USER_AGENT)
            .build()
            .unwrap_or_default(),
        extra_headers: Vec::new(),
        azure_mode: false,
    }
}
```

**Sources:** [crates/openfang-runtime/src/drivers/openai.rs:19-59]()

---

# Page: Specialized Drivers

# Specialized Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/lib.rs](crates/openfang-api/src/lib.rs)
- [crates/openfang-channels/src/discord.rs](crates/openfang-channels/src/discord.rs)
- [crates/openfang-cli/src/tui/screens/hands.rs](crates/openfang-cli/src/tui/screens/hands.rs)
- [crates/openfang-desktop/gen/schemas/macOS-schema.json](crates/openfang-desktop/gen/schemas/macOS-schema.json)
- [crates/openfang-kernel/src/whatsapp_gateway.rs](crates/openfang-kernel/src/whatsapp_gateway.rs)
- [crates/openfang-runtime/src/compactor.rs](crates/openfang-runtime/src/compactor.rs)
- [crates/openfang-runtime/src/copilot_oauth.rs](crates/openfang-runtime/src/copilot_oauth.rs)
- [crates/openfang-runtime/src/drivers/claude_code.rs](crates/openfang-runtime/src/drivers/claude_code.rs)
- [crates/openfang-runtime/src/drivers/copilot.rs](crates/openfang-runtime/src/drivers/copilot.rs)
- [crates/openfang-runtime/src/drivers/gemini.rs](crates/openfang-runtime/src/drivers/gemini.rs)
- [crates/openfang-runtime/src/drivers/qwen_code.rs](crates/openfang-runtime/src/drivers/qwen_code.rs)
- [crates/openfang-runtime/src/mcp.rs](crates/openfang-runtime/src/mcp.rs)
- [crates/openfang-runtime/src/session_repair.rs](crates/openfang-runtime/src/session_repair.rs)
- [crates/openfang-runtime/src/subprocess_sandbox.rs](crates/openfang-runtime/src/subprocess_sandbox.rs)
- [crates/openfang-runtime/src/web_search.rs](crates/openfang-runtime/src/web_search.rs)
- [crates/openfang-types/src/tool.rs](crates/openfang-types/src/tool.rs)

</details>



This page documents the specialized `LlmDriver` implementations for providers that do not conform to the OpenAI API protocol. These drivers implement provider-specific authentication, request formats, and response parsing. For the unified `OpenAIDriver` used by 30+ providers, see [OpenAI-Compatible Driver](#4.3). For the driver abstraction and factory logic, see [Driver Architecture](#4.2).

OpenFang includes five specialized driver families:

1.  **GeminiDriver** — Native Google Gemini API (non-OpenAI protocol) [[crates/openfang-runtime/src/drivers/gemini.rs:23-27]]()
2.  **VertexAIDriver** — Enterprise Google Vertex AI with OAuth
3.  **ClaudeCodeDriver** — Claude CLI subprocess wrapper [[crates/openfang-runtime/src/drivers/claude_code.rs:56-64]]()
4.  **QwenCodeDriver** — Qwen CLI subprocess wrapper [[crates/openfang-runtime/src/drivers/qwen_code.rs:46-49]]()
5.  **CopilotDriver** — GitHub Copilot with OAuth token exchange [[crates/openfang-runtime/src/drivers/copilot.rs:166-170]]()

---

## GeminiDriver: Native Gemini API

The `GeminiDriver` implements Google's native Gemini API protocol, which differs from OpenAI/Anthropic in several fundamental ways. Located at [[crates/openfang-runtime/src/drivers/gemini.rs:1-41]](), it handles Gemini-specific request formatting, thinking model support, and part-level metadata preservation.

### API Protocol Differences

Unlike OpenAI/Anthropic, the Gemini API has a unique structure:

| Aspect | OpenAI/Anthropic | Gemini |
| :--- | :--- | :--- |
| **Model placement** | Request body (`"model": "..."`) | URL path (`/v1beta/models/{model}:generateContent`) |
| **Authentication** | `Authorization: Bearer {key}` | `x-goog-api-key` header |
| **System prompt** | `messages[0]` with `role: "system"` | Separate `systemInstruction` field |
| **Tool definitions** | `tools[]` array | `tools[].functionDeclarations[]` array |
| **Response structure** | `choices[0].message.content` | `candidates[0].content.parts[]` |

**Sources:** [[crates/openfang-runtime/src/drivers/gemini.rs:1-10]]()

### Request and Response Types

The driver uses Rust types that mirror the Gemini API JSON schema:

Title: Gemini API Data Model
```mermaid
classDiagram
    class GeminiRequest {
        +Vec~GeminiContent~ contents
        +Option~GeminiContent~ system_instruction
        +Vec~GeminiToolConfig~ tools
        +Option~GenerationConfig~ generation_config
    }
    
    class GeminiContent {
        +Option~String~ role
        +Vec~GeminiPart~ parts
    }
    
    class GeminiPart {
        <<enumeration>>
        Thought
        Text
        InlineData
        FunctionCall
        FunctionResponse
    }
    
    class GeminiResponse {
        +Vec~GeminiCandidate~ candidates
        +Option~GeminiUsageMetadata~ usage_metadata
    }
    
    class GeminiCandidate {
        +Option~GeminiContent~ content
        +Option~String~ finish_reason
    }
    
    GeminiRequest --> GeminiContent : "contents/system"
    GeminiContent --> GeminiPart : "parts"
    GeminiResponse --> GeminiCandidate : "candidates"
    GeminiCandidate --> GeminiContent : "content"
```

**Key Gemini Types:**

*   **`GeminiPart::Text`**: Text content with optional `thought_signature` field [[crates/openfang-runtime/src/drivers/gemini.rs:91-100]]().
*   **`GeminiPart::Thought`**: Reasoning part from thinking models (`thought: true`) [[crates/openfang-runtime/src/drivers/gemini.rs:80-89]]().
*   **`GeminiPart::FunctionCall`**: Tool invocation with part-level `thought_signature` [[crates/openfang-runtime/src/drivers/gemini.rs:106-116]]().
*   **`GeminiPart::InlineData`**: Base64-encoded image with `mimeType` and `data` [[crates/openfang-runtime/src/drivers/gemini.rs:123-128]]().

**Sources:** [[crates/openfang-runtime/src/drivers/gemini.rs:45-194]]()

### Thinking Model Support (Gemini 2.5+/3.x)

Gemini thinking models emit reasoning tokens via a `thoughtSignature` field at the **part level**. The driver preserves these signatures so they are echoed back on subsequent requests — otherwise the API returns an `INVALID_ARGUMENT` error [[crates/openfang-runtime/src/drivers/gemini.rs:69-73]]().

Title: Gemini Thinking Signature Flow
```mermaid
sequenceDiagram
    participant Driver as "GeminiDriver"
    participant API as "Gemini API"
    
    Note over Driver,API: Request with thinking model
    Driver->>API: POST ...:generateContent
    API-->>Driver: GeminiResponse with GeminiPart::Thought
    
    Note over Driver: Extract thought_signature
    Note over Driver: Store in provider_metadata
    
    Note over Driver,API: Next turn (echo signature)
    Driver->>API: POST includes thought_signature in GeminiPart
```

**Sources:** [[crates/openfang-runtime/src/drivers/gemini.rs:69-73]](), [[crates/openfang-runtime/src/drivers/gemini.rs:80-89]]()

---

## ClaudeCodeDriver Architecture

The `ClaudeCodeDriver` spawns the `claude` CLI binary as a subprocess in print mode (`-p`), which is non-interactive [[crates/openfang-runtime/src/drivers/claude_code.rs:1-4]]().

Title: Claude Code Subprocess Execution
```mermaid
graph TB
    subgraph "OpenFangRuntime"
        Driver["ClaudeCodeDriver"]
        Config["cli_path:String<br/>skip_permissions:bool"]
    end
    
    subgraph "SubprocessExecution"
        Spawn["tokio::process::Command"]
        Args["-p {prompt}<br/>--output-format json<br/>--dangerously-skip-permissions"]
        EnvFilter["apply_env_filter()"]
    end
    
    subgraph "ClaudeCLIProcess"
        CLI["claude binary"]
        Auth["CLI Auth State"]
    end
    
    Driver --> Config
    Driver --> Spawn
    Spawn --> Args
    Spawn --> EnvFilter
    Args --> CLI
    EnvFilter --> CLI
```

**Key implementation details:**

*   **Binary path**: Defaults to `"claude"` on PATH [[crates/openfang-runtime/src/drivers/claude_code.rs:82-84]]().
*   **Permission skipping**: `--dangerously-skip-permissions` is added if `skip_permissions` is true [[crates/openfang-runtime/src/drivers/claude_code.rs:70-79]]().
*   **Environment variable filtering**: `apply_env_filter` removes sensitive API keys (e.g., `OPENAI_API_KEY`) to prevent leakage to the subprocess [[crates/openfang-runtime/src/drivers/claude_code.rs:167-184]]().
*   **PID Tracking**: Active subprocess PIDs are tracked in an `active_pids` `DashMap` for external monitoring and cleanup [[crates/openfang-runtime/src/drivers/claude_code.rs:59-61]]().

**Sources:** [[crates/openfang-runtime/src/drivers/claude_code.rs:1-188]]()

---

## CopilotDriver: GitHub Token Exchange

The `CopilotDriver` implements the complete Copilot auth chain, including OAuth device flow and token exchange [[crates/openfang-runtime/src/drivers/copilot.rs:1-7]]().

### Token Persistence and Refresh
The driver manages three distinct token types:
1.  **OAuth tokens**: `ghu_` access tokens and `grt_` refresh tokens persisted to `~/.openfang/.copilot-tokens.json` [[crates/openfang-runtime/src/drivers/copilot.rs:54-77]]().
2.  **Copilot API tokens**: Short-lived tokens (`tid=...`) obtained from `https://api.github.com/copilot_internal/v2/token` [[crates/openfang-runtime/src/drivers/copilot.rs:25-26]]().
3.  **Endpoint Resolution**: The exchange returns `endpoints.api`, which the driver uses as the base URL for completions [[crates/openfang-runtime/src/drivers/copilot.rs:118-126]]().

### OAuth Device Flow
For initial authentication, the driver implements the GitHub device code flow:
*   **Request Code**: `request_device_code` hits `https://github.com/login/device/code` [[crates/openfang-runtime/src/drivers/copilot.rs:29]](), [[crates/openfang-runtime/src/drivers/copilot.rs:183-195]]().
*   **Polling**: The system polls for authorization until the user completes the flow or `DEVICE_FLOW_TIMEOUT` (15 minutes) is reached [[crates/openfang-runtime/src/drivers/copilot.rs:62]]().

Title: Copilot Token Architecture
```mermaid
graph LR
    subgraph "GitHubAuth"
        Device["Device Flow"]
        Refresh["grt_ Refresh Token"]
    end
    
    subgraph "CopilotInternal"
        Exchange["/v2/token Exchange"]
    end
    
    subgraph "OpenFang"
        Driver["CopilotDriver"]
        Store["PersistedTokens"]
    end
    
    Device --> Store
    Store --> Refresh
    Refresh --> Store
    Store --> Exchange
    Exchange --> Driver
```

**Sources:** [[crates/openfang-runtime/src/drivers/copilot.rs:1-195]]()

---

## Comparison Table: Specialized Drivers

| Feature | GeminiDriver | ClaudeCodeDriver | QwenCodeDriver | CopilotDriver |
| :--- | :--- | :--- | :--- | :--- |
| **Backend** | Google Cloud API | `claude` CLI | `qwen` CLI | Copilot Proxy API |
| **Auth** | API Key (`x-goog-api-key`) | CLI-managed | CLI-managed | OAuth / PAT Exchange |
| **Thinking** | Native Support | N/A | N/A | N/A |
| **Tool Use** | `functionDeclarations` | Subprocess Tools | Subprocess Tools | OpenAI-style |
| **Sandboxing** | N/A | `apply_env_filter` | `apply_env_filter` | N/A |

**Sources:** [[crates/openfang-runtime/src/drivers/gemini.rs:1-10]](), [[crates/openfang-runtime/src/drivers/claude_code.rs:1-9]](), [[crates/openfang-runtime/src/drivers/copilot.rs:1-12]]()

---

# Page: Error Handling and Classification

# Error Handling and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-hands/bundled/trader/HAND.toml](crates/openfang-hands/bundled/trader/HAND.toml)
- [crates/openfang-hands/bundled/trader/SKILL.md](crates/openfang-hands/bundled/trader/SKILL.md)
- [crates/openfang-runtime/src/context_budget.rs](crates/openfang-runtime/src/context_budget.rs)
- [crates/openfang-runtime/src/llm_errors.rs](crates/openfang-runtime/src/llm_errors.rs)
- [crates/openfang-runtime/src/think_filter.rs](crates/openfang-runtime/src/think_filter.rs)

</details>



This page documents OpenFang's centralized error classification system for LLM API failures. The `llm_errors` module categorizes raw provider errors into 8 standardized categories, sanitizes error messages to remove secrets, and determines retry behavior across 19+ LLM provider patterns.

For the LLM driver architecture, see [4.2](). For provider-specific driver implementations, see [4.3]() and [4.4]().

---

## Error Categories

The system classifies all LLM API errors into one of 8 categories using pattern matching against error messages and HTTP status codes.

| Category | Is Retryable | Typical Status Codes | Common Patterns |
|----------|--------------|---------------------|-----------------|
| `RateLimit` | ✓ | 429 | "rate limit", "quota exceeded", "too many requests", "tokens per minute" |
| `Overloaded` | ✓ | 503, 500, 529 | "overloaded", "service unavailable", "high demand", "capacity" |
| `Timeout` | ✓ | — | "timeout", "ETIMEDOUT", "ECONNRESET", "deadline exceeded" |
| `Billing` | ✗ | 402 | "payment required", "insufficient credits", "credit balance" |
| `Auth` | ✗ | 401, 403* | "invalid api key", "unauthorized", "authentication failed" |
| `ContextOverflow` | ✗ | 400 | "context_length_exceeded", "maximum context", "token limit" |
| `Format` | ✗ | 400 | "invalid request", "malformed", "validation error", "schema" |
| `ModelNotFound` | ✗ | 404 | "model not found", "unknown model", "does not exist" |

\* 403 is context-dependent — see [403 Ambiguity Resolution](#403-ambiguity-resolution) below.

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:19-39](), [crates/openfang-runtime/src/llm_errors.rs:61-224]()

---

## Classification Architecture

The following diagram bridges the high-level error response from a provider to the internal code entities that process it.

**LLM Error Data Flow**
```mermaid
graph TB
    Provider["LLM Provider API<br/>(Anthropic, OpenAI, Gemini, etc.)"]
    Driver["LlmDriver trait impl<br/>(OpenAIDriver, GeminiDriver, etc.)"]
    ClassifyFn["classify_error()<br/>llm_errors.rs"]
    ClassifiedError["ClassifiedError struct<br/>(llm_errors.rs)"]
    RetryLogic["Retry Loop<br/>(drivers/openai.rs / drivers/gemini.rs)"]
    AgentLoop["agent_loop module<br/>(openfang-runtime)"]
    User["User/Frontend"]

    Provider -->|"HTTP Response<br/>(status + body)"| Driver
    Driver -->|"LlmError::Api<br/>{status, message}"| ClassifyFn
    ClassifyFn -->|"Pattern matching<br/>19 provider formats"| ClassifiedError
    ClassifiedError -->|"is_retryable=true"| RetryLogic
    RetryLogic -->|"Retry with backoff"| Driver
    ClassifiedError -->|"is_retryable=false"| AgentLoop
    AgentLoop -->|"sanitized_message"| User
```

**Classification Flow:**

1. **Provider Response:** HTTP status code + JSON/HTML error body.
2. **Driver Parsing:** Driver receives error, wraps in `LlmError::Api{status, message}` [crates/openfang-runtime/src/llm_driver.rs:200-215]().
3. **Pattern Matching:** `classify_error()` checks status code fast-paths, then pattern tables [crates/openfang-runtime/src/llm_errors.rs:232-383]().
4. **Category Assignment:** Maps to one of 8 categories defined in `LlmErrorCategory` [crates/openfang-runtime/src/llm_errors.rs:19-39]().
5. **Retry Decision:** If `is_retryable=true`, driver retries with exponential backoff [crates/openfang-runtime/src/drivers/openai.rs:401-432]().
6. **User Display:** `sanitized_message` shown to user (secrets redacted, helpful excerpt) [crates/openfang-runtime/src/llm_errors.rs:41-56]().

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:19-56](), [crates/openfang-runtime/src/llm_errors.rs:232-383](), [crates/openfang-runtime/src/drivers/openai.rs:401-432]()

---

## Pattern Matching System

The classifier uses **case-insensitive substring matching** against predefined pattern tables, avoiding regex dependencies to keep the crate lean [crates/openfang-runtime/src/llm_errors.rs:9-10]().

### Pattern Priority Order

**Error Classification Logic Tree**
```mermaid
graph TD
    Start["classify_error(message, status)"]
    StatusFastPath{"Status Code<br/>Fast Path?"}
    ContextOverflow{"Matches<br/>CONTEXT_OVERFLOW_PATTERNS?"}
    Billing{"Matches<br/>BILLING_PATTERNS?"}
    Auth{"Matches<br/>AUTH_PATTERNS?"}
    RateLimit{"Matches<br/>RATE_LIMIT_PATTERNS?"}
    ModelNotFound{"Matches<br/>MODEL_NOT_FOUND_PATTERNS?"}
    EmptyResponse{"Matches<br/>EMPTY_RESPONSE_PATTERNS?"}
    Format{"Matches<br/>FORMAT_PATTERNS?"}
    Overloaded{"Matches<br/>OVERLOADED_PATTERNS?"}
    Timeout{"Matches<br/>TIMEOUT_PATTERNS?"}
    HTMLPage{"is_html_error_page()?"}
    Fallback["Fallback:<br/>Timeout if network-like,<br/>else Format"]

    Start --> StatusFastPath
    StatusFastPath -->|"429"| RateLimitCategory["RateLimit"]
    StatusFastPath -->|"402"| BillingCategory["Billing"]
    StatusFastPath -->|"401"| AuthCategory["Auth"]
    StatusFastPath -->|"403"| Special403["Special 403 handling"]
    StatusFastPath -->|"404"| ModelNotFoundCategory["ModelNotFound"]
    StatusFastPath -->|"Other/None"| ContextOverflow

    ContextOverflow -->|"Yes"| ContextOverflowCategory["ContextOverflow"]
    ContextOverflow -->|"No"| Billing
    Billing -->|"Yes"| BillingCategory
    Billing -->|"No"| Auth
    Auth -->|"Yes"| AuthCategory
    Auth -->|"No"| RateLimit
    RateLimit -->|"Yes"| RateLimitCategory
    RateLimit -->|"No"| ModelNotFound
    ModelNotFound -->|"Yes"| ModelNotFoundCategory
    ModelNotFound -->|"No"| EmptyResponse
    EmptyResponse -->|"Yes"| OverloadedCategory["Overloaded<br/>(transient parse error)"]
    EmptyResponse -->|"No"| Format
    Format -->|"Yes"| FormatCategory["Format"]
    Format -->|"No"| Overloaded
    Overloaded -->|"Yes"| OverloadedCategory
    Overloaded -->|"No"| Timeout
    Timeout -->|"Yes"| TimeoutCategory["Timeout"]
    Timeout -->|"No"| HTMLPage
    HTMLPage -->|"Yes"| OverloadedCategory
    HTMLPage -->|"No"| Fallback
```

**Pattern Tables** (defined as string slice constants):
- `CONTEXT_OVERFLOW_PATTERNS`: 12 patterns like "context_length_exceeded", "maximum context" [crates/openfang-runtime/src/llm_errors.rs:61-76]().
- `BILLING_PATTERNS`: 6 patterns like "payment required", "insufficient credits" [crates/openfang-runtime/src/llm_errors.rs:77-86]().
- `AUTH_PATTERNS`: 14 patterns like "invalid api key", "unauthorized" [crates/openfang-runtime/src/llm_errors.rs:93-110]().
- `RATE_LIMIT_PATTERNS`: 12 patterns like "rate limit", "quota exceeded", "tpm limit" [crates/openfang-runtime/src/llm_errors.rs:135-150]().
- `MODEL_NOT_FOUND_PATTERNS`: 10 patterns like "model not found", "unknown model" [crates/openfang-runtime/src/llm_errors.rs:151-164]().
- `FORMAT_PATTERNS`: 12 patterns like "invalid request", "malformed", "validation error" [crates/openfang-runtime/src/llm_errors.rs:165-180]().
- `EMPTY_RESPONSE_PATTERNS`: 6 patterns like "eof while parsing", "empty response body" [crates/openfang-runtime/src/llm_errors.rs:183-192]().
- `OVERLOADED_PATTERNS`: 9 patterns like "overloaded", "service unavailable" [crates/openfang-runtime/src/llm_errors.rs:193-205]().
- `TIMEOUT_PATTERNS`: 16 patterns like "timeout", "ETIMEDOUT", "ECONNRESET" [crates/openfang-runtime/src/llm_errors.rs:206-223]().

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:60-224](), [crates/openfang-runtime/src/llm_errors.rs:230-232]()

---

## 403 Ambiguity Resolution

HTTP 403 responses are **highly ambiguous** across providers. Chinese providers (Qwen, DeepSeek, etc.) return 403 for quota exhaustion, region restrictions, and model access issues, not just authentication failures.

### 403 Classification Logic

The system uses `FORBIDDEN_NON_AUTH_PATTERNS` to distinguish between genuine credential failures and resource/quota issues [crates/openfang-runtime/src/llm_errors.rs:112-134]().

```mermaid
graph TD
    Status403["HTTP 403 Response"]
    CheckRateLimit{"Message matches<br/>RATE_LIMIT_PATTERNS?"}
    CheckBilling{"Message matches<br/>BILLING_PATTERNS?"}
    CheckContext{"Message matches<br/>CONTEXT_OVERFLOW_PATTERNS?"}
    CheckModelNotFound{"Message matches<br/>MODEL_NOT_FOUND_PATTERNS?"}
    CheckNonAuth{"Message matches<br/>FORBIDDEN_NON_AUTH_PATTERNS?"}
    CheckAuth{"Message matches<br/>AUTH_PATTERNS?"}

    Status403 --> CheckRateLimit
    CheckRateLimit -->|"Yes"| RateLimitResult["Category: RateLimit"]
    CheckRateLimit -->|"No"| CheckBilling
    CheckBilling -->|"Yes"| BillingResult["Category: Billing"]
    CheckBilling -->|"No"| CheckContext
    CheckContext -->|"Yes"| ContextResult["Category: ContextOverflow"]
    CheckContext -->|"No"| CheckModelNotFound
    CheckModelNotFound -->|"Yes"| ModelNotFoundResult["Category: ModelNotFound"]
    CheckModelNotFound -->|"No"| CheckNonAuth
    CheckNonAuth -->|"Yes"| FallThrough["Fall through to<br/>general pattern matching"]
    CheckNonAuth -->|"No"| CheckAuth
    CheckAuth -->|"Yes"| AuthResult["Category: Auth"]
    CheckAuth -->|"No"| DefaultAuth["Default: Auth<br/>(generic 403)"]
```

**FORBIDDEN_NON_AUTH_PATTERNS** (includes 19+ terms):
- Quota/billing: "quota", "limit", "balance", "credit", "billing", "insufficient", "exceeded" [crates/openfang-runtime/src/llm_errors.rs:113-117]().
- Access: "region", "not available", "not supported", "not allowed", "access denied", "permission" [crates/openfang-runtime/src/llm_errors.rs:118-125]().
- Capacity: "capacity", "blocked", "restricted", "not enabled" [crates/openfang-runtime/src/llm_errors.rs:126-131]().

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:254-285](), [crates/openfang-runtime/src/llm_errors.rs:112-134]()

---

## Content Budget and Context Management

To prevent `ContextOverflow` errors before they happen, the `context_budget` module implements a two-layer system for tool result management [crates/openfang-runtime/src/context_budget.rs:1-6]().

### Layer 1: Dynamic Truncation
Individual tool results are truncated based on the model's context window. The default cap is 30% of the window [crates/openfang-runtime/src/context_budget.rs:34-38]().

### Layer 2: Context Guard
Before an LLM call, the `apply_context_guard` function scans the entire message history. If total tool content exceeds 75% of the context headroom, it compacts the oldest results first [crates/openfang-runtime/src/context_budget.rs:97-106]().

**Sources:** [crates/openfang-runtime/src/context_budget.rs:15-51](), [crates/openfang-runtime/src/context_budget.rs:59-95](), [crates/openfang-runtime/src/context_budget.rs:101-199]()

---

## Streaming Error Handling: Think Filter

For models like DeepSeek-R1 that embed `<think>` tags in streams, the `StreamingThinkFilter` manages the separation of reasoning content from visible text deltas [crates/openfang-runtime/src/think_filter.rs:1-12]().

- **State Management**: Tracks if the stream is currently `inside_think` [crates/openfang-runtime/src/think_filter.rs:28-35]().
- **Partial Tag Handling**: Buffers characters that might be partial tags (e.g., `</thi`) to prevent them from leaking into the user UI [crates/openfang-runtime/src/think_filter.rs:147-158]().

**Sources:** [crates/openfang-runtime/src/think_filter.rs:37-50](), [crates/openfang-runtime/src/think_filter.rs:52-116]()

---

## Error Sanitization

The `sanitize_for_user()` function produces user-friendly messages by redacting secrets and extracting core error messages from provider JSON [crates/openfang-runtime/src/llm_errors.rs:394-450]().

### Secret Redaction Examples

| Original | Redacted |
|----------|----------|
| `Invalid key: sk-proj-abc123xyz` | `Invalid key: <redacted>` |
| `Bearer eyJhbGciOiJIUzI1NiJ9.xxx` | `<redacted> was rejected` |
| `API key key-1234567890abcdef is invalid` | `API key <redacted> is invalid` |

### HTML Error Page Detection

Cloudflare and other CDNs may return HTML error pages instead of JSON when providers are down. The `is_html_error_page()` function detects these [crates/openfang-runtime/src/llm_errors.rs:602-624]().

When detected, the error is classified as `Overloaded` (retryable) and sanitized to:
`"provider returned an error page (possible outage)"` [crates/openfang-runtime/src/llm_errors.rs:623]().

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:451-478](), [crates/openfang-runtime/src/llm_errors.rs:602-624]()

---

## Retry Delay Extraction

The `extract_retry_delay()` function parses provider-suggested retry delays from error messages [crates/openfang-runtime/src/llm_errors.rs:550-577]().

| Pattern | Example | Extracted Delay |
|---------|---------|-----------------|
| `retry after N` | "Rate limited. Retry after 30 seconds" | 30,000 ms |
| `retry-after: N` | "retry-after: 5" | 5,000 ms |
| `try again in N` | "Please try again in 10 seconds" | 10,000 ms |

**Sources:** [crates/openfang-runtime/src/llm_errors.rs:550-577]()

---

# Page: Integrations and Extensions

# Integrations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



OpenFang provides three primary extension surfaces that allow agents to interact with external systems and acquire new capabilities:

1.  **Channel Adapters** — Connect agents to messaging platforms (Telegram, Discord, Slack, WhatsApp, etc.) via the `ChannelAdapter` trait [crates/openfang-channels/src/types.rs:26-30]().
2.  **Skills and ClawHub Marketplace** — Install community-contributed tools and capabilities from clawhub.ai, supporting Python, Node.js, and WASM runtimes [crates/openfang-skills/src/lib.rs:1-8]().
3.  **MCP Servers** — Integrate Model Context Protocol servers for filesystem access, databases, and more, extending the agent's toolset dynamically [crates/openfang-runtime/src/mcp.rs:1-8]().

This page provides an overview of how these extension systems integrate with the core system. For detailed implementation guides and configuration references, see:

*   **Channel Adapters** ([Channel Adapters](#5.1)) — `ChannelAdapter` trait implementation, 40+ platform integrations, and hot-reload configuration.
*   **Skills and ClawHub Marketplace** ([Skills and ClawHub Marketplace](#5.2)) — Skill installation pipeline, security scanning, and OpenClaw compatibility layer.
*   **MCP Servers and A2A Protocol** ([MCP Servers and A2A Protocol](#5.3)) — MCP protocol implementation, stdio/SSE transports, and Agent-to-Agent communication.

---

## Extension Architecture Overview

All extension surfaces connect to the system through dedicated subsystems. Channel adapters integrate via the bridge layer in `openfang-channels`, skills are managed by the `openfang-skills` crate, and MCP servers register their tools into the agent's tool filtering pipeline.

**Diagram: Integration Points in Kernel and API Server**

```mermaid
graph TB
    subgraph "openfang-api / openfang-kernel"
        K["struct OpenFangKernel"]
        KBA["struct KernelBridgeAdapter"]
        MC["struct ModelCatalog"]
    end
    
    subgraph "openfang-channels"
        BM["struct BridgeManager"]
        CAT["trait ChannelAdapter"]
        TG["struct TelegramAdapter"]
        WA["struct WhatsAppAdapter"]
        MQ["struct MqttAdapter"]
    end
    
    subgraph "openfang-skills"
        SL["loader.rs: execute_skill_tool"]
        SR["struct SkillRegistry"]
        PY["Python Runtime"]
        JS["Node.js Runtime"]
    end
    
    subgraph "openfang-runtime"
        MCPC["struct McpConnection"]
        MCT["enum McpTransport"]
    end
    
    K --> KBA
    KBA --> BM
    BM --> CAT
    CAT --> TG
    CAT --> WA
    CAT --> MQ
    
    K --> SL
    SL --> PY
    SL --> JS
    K --> SR
    
    K --> MCPC
    MCPC --> MCT
```

Sources: [crates/openfang-api/src/channel_bridge.rs:66-72](), [crates/openfang-channels/src/bridge.rs:1-10](), [crates/openfang-skills/src/loader.rs:10-51](), [crates/openfang-skills/src/registry.rs:14-27](), [crates/openfang-runtime/src/mcp.rs:74-86]()

---

## Channel Adapters: Multi-Platform Agent Communication

Channel adapters enable agents to communicate through 40+ messaging platforms. Each adapter implements the `ChannelAdapter` trait, providing a uniform interface for the kernel to receive `ChannelMessage` events and send responses [crates/openfang-channels/src/types.rs:26-30]().

**Diagram: ChannelAdapter Implementation Example (Telegram)**

```mermaid
graph LR
    subgraph "openfang-channels::types"
        CA["trait ChannelAdapter"]
    end

    subgraph "openfang-channels::telegram"
        TA["struct TelegramAdapter"]
        TA_VAL["fn validate_token()"]
        TA_CMD["fn register_bot_commands()"]
        TA_SEND["fn api_send_message()"]
    end

    subgraph "Telegram Bot API"
        TAPI["api.telegram.org"]
        T_ME["/getMe"]
        T_SM["/sendMessage"]
    end

    TA -- "implements" --> CA
    TA_VAL -- "HTTPS GET" --> T_ME
    TA_SEND -- "HTTPS POST" --> T_SM
    TA_CMD -- "HTTPS POST" --> TAPI
```

Sources: [crates/openfang-channels/src/telegram.rs:41-54](), [crates/openfang-channels/src/telegram.rs:86-107](), [crates/openfang-channels/src/telegram.rs:144-181]()

### Supported Platforms

OpenFang includes 40 built-in adapters across several categories, coordinated by the `BridgeManager` [crates/openfang-channels/src/bridge.rs:4-10]().

| Category | Adapters |
| :--- | :--- |
| **Messaging** | Telegram, Discord, Slack, WhatsApp, Signal, Matrix, Email, LINE, Viber, Messenger, Threema, Keybase |
| **Social** | Reddit, Mastodon, Bluesky, LinkedIn, Nostr |
| **Enterprise** | Teams, Mattermost, Google Chat, Webex, Feishu, DingTalk, Pumble, Flock, Twist, Zulip |
| **IoT & Niche** | MQTT, Webhooks, WeCom, Gitter, Gotify, Mumble, Ntfy, Revolt, Nextcloud, Discourse |

Sources: [crates/openfang-api/src/channel_bridge.rs:7-56](), [crates/openfang-types/src/config.rs:97-126](), [crates/openfang-channels/src/feishu.rs:97-132]()

---

## Skills and ClawHub Marketplace

Skills are pluggable tool bundles that extend agent capabilities beyond the core binary. They are defined by a `SkillManifest` (parsed from `skill.toml`) and can execute code in various runtimes [crates/openfang-skills/src/lib.rs:107-132]().

### Key Components
*   **SkillRuntime**: Supports `Python`, `Node`, `Wasm`, `Shell`, and `PromptOnly` (system prompt injection) [crates/openfang-skills/src/lib.rs:52-69]().
*   **Security Isolation**: The `loader.rs` clears environment variables via `cmd.env_clear()` before spawning skill subprocesses to prevent secret leakage [crates/openfang-skills/src/loader.rs:96-103]().
*   **Bundled Skills**: OpenFang ships with 60+ embedded skills (e.g., `github`, `docker`, `web-search`) via `include_str!()` [crates/openfang-skills/src/bundled.rs:10-184]().
*   **OpenClaw Compatibility**: Supports converting legacy OpenClaw `SKILL.md` files into the OpenFang manifest format [crates/openfang-skills/src/openclaw_compat.rs:7-13]().

For details on creating your own skills or integrating with the marketplace, see [Skills and ClawHub Marketplace](#5.2).

Sources: [crates/openfang-skills/src/lib.rs:52-69](), [crates/openfang-skills/src/loader.rs:10-51](), [crates/openfang-skills/src/registry.rs:125-179]()

---

## MCP Servers and A2A Protocol

OpenFang supports the **Model Context Protocol (MCP)** via the `McpConnection` struct, allowing agents to connect to external tool providers [crates/openfang-runtime/src/mcp.rs:74-86]().

*   **Transport Support**: Supports `Stdio` (subprocess), `Sse` (deprecated HTTP+SSE), and the latest `Http` (Streamable HTTP) transports [crates/openfang-runtime/src/mcp.rs:52-67]().
*   **Dynamic Tool Discovery**: Automatically namespaces discovered tools to prevent collisions during tool registration [crates/openfang-runtime/src/mcp.rs:129-156]().
*   **Agent-to-Agent (A2A)**: Facilitates cross-instance communication, allowing one OpenFang agent to discover and call tools on another instance [crates/openfang-channels/src/bridge.rs:59-60]().

For configuration examples and transport details, see [MCP Servers and A2A Protocol](#5.3).

Sources: [crates/openfang-runtime/src/mcp.rs:1-8](), [crates/openfang-runtime/src/mcp.rs:52-67](), [crates/openfang-channels/src/bridge.rs:59-61]()

---

# Page: Channel Adapters

# Channel Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/Cargo.toml](crates/openfang-channels/Cargo.toml)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/dingtalk_stream.rs](crates/openfang-channels/src/dingtalk_stream.rs)
- [crates/openfang-channels/src/email.rs](crates/openfang-channels/src/email.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/lib.rs](crates/openfang-channels/src/lib.rs)
- [crates/openfang-channels/src/line.rs](crates/openfang-channels/src/line.rs)
- [crates/openfang-channels/src/mastodon.rs](crates/openfang-channels/src/mastodon.rs)
- [crates/openfang-channels/src/matrix.rs](crates/openfang-channels/src/matrix.rs)
- [crates/openfang-channels/src/mqtt.rs](crates/openfang-channels/src/mqtt.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/router.rs](crates/openfang-channels/src/router.rs)
- [crates/openfang-channels/src/slack.rs](crates/openfang-channels/src/slack.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-channels/src/types.rs](crates/openfang-channels/src/types.rs)
- [crates/openfang-channels/src/whatsapp.rs](crates/openfang-channels/src/whatsapp.rs)
- [crates/openfang-cli/src/tui/screens/channels.rs](crates/openfang-cli/src/tui/screens/channels.rs)
- [crates/openfang-memory/src/knowledge.rs](crates/openfang-memory/src/knowledge.rs)
- [crates/openfang-runtime/src/context_overflow.rs](crates/openfang-runtime/src/context_overflow.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)
- [packages/whatsapp-gateway/index.js](packages/whatsapp-gateway/index.js)

</details>



This page documents the `openfang-channels` crate: the 40 channel adapters it contains, the `ChannelAdapter` trait, configuration patterns, how adapters are registered and wired into the channel bridge, and how to implement a new adapter. For documentation on LLM providers, see [4.1](). For configuration of the API server that hosts the channel bridge, see [2.3]().

---

## Overview

The `openfang-channels` crate provides a uniform abstraction over 40 external messaging platforms. Each adapter implements the `ChannelAdapter` trait to handle inbound message polling and outbound message delivery. At runtime, a `BridgeManager` (defined in `openfang-channels`) instantiates configured adapters and dispatches incoming messages. The bridge communicates with the kernel through the `ChannelBridgeHandle` trait, which is implemented by `KernelBridgeAdapter` in `openfang-api`.

The architecture separates concerns: `openfang-channels` defines the adapter interface and bridge logic, `openfang-api` provides the kernel integration, and adapters stream `ChannelMessage` events through the bridge to reach agents.

**Title: Channel adapter architecture and data flow**

```mermaid
graph TB
    subgraph "openfang-channels crate"
        ChannelAdapter["ChannelAdapter trait\nstart() -> Stream<ChannelMessage>\nsend(user, content)\nname()\nchannel_type()"]
        BridgeManager["BridgeManager\nstart_adapter()\nstop()\nroute messages\napply policies"]
        AgentRouter["AgentRouter\nresolve(channel, platform_id)\nbroadcast routing"]
    end
    
    subgraph "openfang-api crate"
        ChannelBridgeHandle["ChannelBridgeHandle trait\nsend_message(agent_id, msg)\nfind_agent_by_name()\nspawn_agent_by_name()"]
        KernelBridgeAdapter["KernelBridgeAdapter\nimplements ChannelBridgeHandle\nwraps OpenFangKernel"]
    end
    
    subgraph "Individual Adapters"
        TelegramAdapter["TelegramAdapter"]
        DiscordAdapter["DiscordAdapter"]
        SlackAdapter["SlackAdapter"]
        WhatsAppAdapter["WhatsAppAdapter"]
        Others["+ 36 more adapters"]
    end
    
    TelegramAdapter --> ChannelAdapter
    DiscordAdapter --> ChannelAdapter
    SlackAdapter --> ChannelAdapter
    WhatsAppAdapter --> ChannelAdapter
    Others --> ChannelAdapter
    
    BridgeManager --> ChannelAdapter
    BridgeManager --> AgentRouter
    BridgeManager --> ChannelBridgeHandle
    
    KernelBridgeAdapter --> ChannelBridgeHandle
    KernelBridgeAdapter --> Kernel["OpenFangKernel"]
```

Sources: [crates/openfang-channels/src/types.rs:219-226](), [crates/openfang-api/src/channel_bridge.rs:1-55](), [crates/openfang-channels/src/router.rs:28-45]()

---

## The `ChannelAdapter` Trait

All adapters implement the `ChannelAdapter` trait defined in `openfang-channels/src/types.rs`. The trait is async-based and returns a message stream for the bridge to consume.

| Method | Signature | Responsibility |
|--------|-----------|----------------|
| `name` | `fn name(&self) -> &str` | Returns the adapter's display name (e.g. "telegram", "slack") [crates/openfang-channels/src/types.rs:222-222]() |
| `channel_type` | `fn channel_type(&self) -> ChannelType` | Returns the platform discriminant (Enum) [crates/openfang-channels/src/types.rs:225-225]() |
| `start` | `async fn start(&self) -> Result<Pin<Box<dyn Stream<Item = ChannelMessage> + Send>>, Box<dyn Error>>` | Returns a stream of inbound `ChannelMessage` events [crates/openfang-channels/src/types.rs:227-230]() |

The `ChannelMessage` struct [crates/openfang-channels/src/types.rs:74-96]() contains:

- `channel: ChannelType` — discriminant for the platform (Telegram, WhatsApp, Slack, Discord, etc.)
- `sender: ChannelUser` — platform-specific user ID and display name.
- `content: ChannelContent` — Text, Image, File, Voice, Location, or Command.
- `is_group: bool` — whether the message came from a group chat.
- `thread_id: Option<String>` — identifier for threaded conversations.

**Title: Message flow from platform through adapter to kernel**

```mermaid
sequenceDiagram
    participant Platform as "External Platform\n(Slack, Discord, etc.)"
    participant Adapter as "ChannelAdapter\nSlackAdapter"
    participant Bridge as "BridgeManager"
    participant Handle as "KernelBridgeAdapter\nsend_message()"
    participant Kernel as "OpenFangKernel"
    participant Agent as "AgentLoop"

    Platform->>Adapter: "Inbound Event (Webhook/WS)"
    Adapter->>Adapter: "parse into ChannelMessage"
    Adapter->>Bridge: "emit via Stream<ChannelMessage>"
    Bridge->>Handle: "send_message(agent_id, text)"
    Handle->>Kernel: "kernel.send_message()"
    Kernel->>Agent: "process message"
    Agent-->>Kernel: "Response"
    Kernel-->>Handle: "AgentResponse { response }"
    Handle-->>Bridge: "response text"
    Bridge->>Adapter: "adapter.api_send_message()"
    Adapter->>Platform: "REST API call (chat.postMessage)"
```

Sources: [crates/openfang-channels/src/types.rs:74-96](), [crates/openfang-api/src/channel_bridge.rs:73-85](), [crates/openfang-channels/src/slack.rs:137-210]()

---

## Available Adapters

The codebase includes 40 channel adapters registered in the `start_channel_bridge` entry point [crates/openfang-api/src/channel_bridge.rs:7-56](). Implementation details vary based on platform requirements (Webhooks, WebSockets, or Long-polling).

### Core Adapters

| Adapter | Module | Implementation Detail |
|---------|--------|-----------------------|
| **Telegram** | `telegram.rs` | Uses `TelegramAdapter` with long-polling via `getUpdates` with exponential backoff [crates/openfang-channels/src/telegram.rs:3-4](). |
| **Discord** | `discord.rs` | Uses `DiscordAdapter` via Gateway WebSocket (v10) [crates/openfang-channels/src/discord.rs:3-4](). |
| **Slack** | `slack.rs` | Uses `SlackAdapter` with Socket Mode for events and Web API for responses [crates/openfang-channels/src/slack.rs:3-4](). |
| **WhatsApp** | `whatsapp.rs` | Supports Cloud API mode and Web/QR mode via a local gateway [crates/openfang-channels/src/whatsapp.rs:19-21](). |
| **Matrix** | `matrix.rs` | Uses `MatrixAdapter` with `/sync` long-polling [crates/openfang-channels/src/matrix.rs:3-4](). |
| **Email** | `email.rs` | Uses `EmailAdapter` with IMAP polling and SMTP via `lettre` [crates/openfang-channels/src/email.rs:3-4](). |

### Social, Regional & IoT Adapters

| Adapter | Module | Implementation Detail |
|---------|--------|-----------------------|
| **Mastodon** | `mastodon.rs` | Uses `MastodonAdapter` with Streaming API (SSE) for mentions [crates/openfang-channels/src/mastodon.rs:3-6](). |
| **Bluesky** | `bluesky.rs` | Uses `BlueskyAdapter` via AT Protocol XRPC API [crates/openfang-channels/src/bluesky.rs:3-4](). |
| **Feishu/Lark** | `feishu.rs` | Supports CN and International regions with tenant token caching and WebSocket mode [crates/openfang-channels/src/feishu.rs:7-14](). |
| **LINE** | `line.rs` | Uses `LineAdapter` with an axum HTTP webhook server and HMAC-SHA256 verification [crates/openfang-channels/src/line.rs:3-6](). |
| **MQTT** | `mqtt.rs` | Provides a generic pub/sub interface for IoT integration using `rumqttc` [crates/openfang-channels/src/mqtt.rs:3-4](). |

Sources: [crates/openfang-api/src/channel_bridge.rs:7-56](), [crates/openfang-channels/src/slack.rs:26-44](), [crates/openfang-channels/src/line.rs:41-53](), [crates/openfang-channels/src/feishu.rs:190-220]()

---

## Configuration & Policies

Channel behavior is governed by `ChannelOverrides` which includes settings for rate limiting, threading, and output formatting [crates/openfang-types/src/config.rs:97-126]().

### Policy Enums

- **`DmPolicy`**: `Respond` (all), `AllowedOnly` (authorized users), or `Ignore` [crates/openfang-types/src/config.rs:28-38]().
- **`GroupPolicy`**: `All`, `MentionOnly` (default), `CommandsOnly`, or `Ignore` [crates/openfang-types/src/config.rs:41-53]().
- **`OutputFormat`**: `Markdown`, `TelegramHtml`, `SlackMrkdwn`, or `PlainText` [crates/openfang-types/src/config.rs:80-92]().
- **`PrefixStyle`**: Controls how agent names are prefixed to outbound messages (`Off`, `Bracket`, `BoldBracket`) [crates/openfang-types/src/config.rs:65-77]().

### Chat Commands

The system supports built-in chat commands (e.g., `/help`, `/agents`, `/model`, `/think`) defined in `CHANNEL_COMMAND_SPECS` [crates/openfang-channels/src/bridge.rs:33-61](). These allow users to manage sessions and agents directly from the messaging platform.

### Security
Tokens are protected using the `Zeroizing` wrapper to ensure they are scrubbed from memory when the adapter is dropped [crates/openfang-channels/src/slack.rs:28-29](), [crates/openfang-channels/src/mastodon.rs:39-40](), [crates/openfang-channels/src/telegram.rs:42-43]().

Sources: [crates/openfang-types/src/config.rs:28-126](), [crates/openfang-channels/src/bridge.rs:33-61](), [crates/openfang-channels/src/slack.rs:28-29]()

---

## Message Routing

The `AgentRouter` manages how incoming messages are mapped to specific agents based on user bindings and channel defaults [crates/openfang-channels/src/router.rs:28-45]().

**Routing Priority:**
1. **Bindings**: Most specific match rules (e.g., specific user on specific channel) [crates/openfang-channels/src/router.rs:149-159]().
2. **Direct Routes**: Explicit `(channel, user) -> AgentId` mappings [crates/openfang-channels/src/router.rs:162-167]().
3. **User Defaults**: User-selected preferred agent [crates/openfang-channels/src/router.rs:170-178]().
4. **Channel Defaults**: Default agent for an entire platform (e.g., all Telegram users go to "SupportBot") [crates/openfang-channels/src/router.rs:181-184]().
5. **System Default**: Global fallback agent [crates/openfang-channels/src/router.rs:187-187]().

Sources: [crates/openfang-channels/src/router.rs:141-187](), [crates/openfang-channels/src/router.rs:28-45]()

---

## The Channel Bridge Handle

The `KernelBridgeAdapter` bridges the gap between the `openfang-channels` crate and the `openfang-kernel` [crates/openfang-api/src/channel_bridge.rs:67-70]().

Key implementation details:
- **`send_message`**: Forwards text to the kernel and filters out "silent" responses [crates/openfang-api/src/channel_bridge.rs:74-85]().
- **`send_message_with_blocks`**: Extracts text from `ContentBlock` structures for logging/memory while forwarding structured data to the kernel [crates/openfang-api/src/channel_bridge.rs:87-112]().
- **`spawn_agent_by_name`**: Resolves a manifest name to a file path in `~/.openfang/agents/{name}/agent.toml` and spawns it via the kernel [crates/openfang-api/src/channel_bridge.rs:128-154]().
- **`uptime_info`**: Provides a status string showing system uptime and active agent count [crates/openfang-api/src/channel_bridge.rs:156-176]().
- **`list_models_text`**: Queries the `ModelCatalog` to list all available LLM providers and models [crates/openfang-api/src/channel_bridge.rs:178-200]().

Sources: [crates/openfang-api/src/channel_bridge.rs:67-200](), [crates/openfang-api/src/channel_bridge.rs:128-154]()

---

# Page: Skills and ClawHub Marketplace

# Skills and ClawHub Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/rate_limiter.rs](crates/openfang-api/src/rate_limiter.rs)
- [crates/openfang-api/static/js/pages/skills.js](crates/openfang-api/static/js/pages/skills.js)
- [crates/openfang-api/tests/skill_config_api_test.rs](crates/openfang-api/tests/skill_config_api_test.rs)
- [crates/openfang-cli/src/tui/event.rs](crates/openfang-cli/src/tui/event.rs)
- [crates/openfang-cli/src/tui/screens/skills.rs](crates/openfang-cli/src/tui/screens/skills.rs)
- [crates/openfang-extensions/src/bundled.rs](crates/openfang-extensions/src/bundled.rs)
- [crates/openfang-extensions/src/lib.rs](crates/openfang-extensions/src/lib.rs)
- [crates/openfang-extensions/src/registry.rs](crates/openfang-extensions/src/registry.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/clawhub.rs](crates/openfang-skills/src/clawhub.rs)
- [crates/openfang-skills/src/config_injection.rs](crates/openfang-skills/src/config_injection.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)

</details>



This page documents the Skills system and ClawHub marketplace integration in OpenFang. Skills are pluggable tool bundles that extend agent capabilities through either prompt-based instructions (prompt-only skills) or executable code modules (Python, Node.js, WASM, Shell). ClawHub (clawhub.ai) is a community marketplace hosting 3,000+ skills in both OpenClaw and OpenFang formats.

---

## Skill Formats and Runtimes

OpenFang supports multiple skill formats with a unified manifest system defined in `SkillManifest` [crates/openfang-skills/src/lib.rs:107-132]().

| Format | Entry File | Runtime Type | Description |
|--------|------------|--------------|-------------|
| **Native** | `skill.toml` | `Python`, `Wasm`, `Shell` | Native OpenFang skill manifest with executable logic [crates/openfang-skills/src/lib.rs:54-62]() |
| **SKILL.md** | `SKILL.md` | `PromptOnly` | Markdown-based prompt instructions with YAML frontmatter [crates/openfang-skills/src/lib.rs:65-68]() |
| **OpenClaw** | `package.json` | `Node` | Node.js executable package (legacy compatibility) [crates/openfang-skills/src/lib.rs:59-60]() |

The `SkillRuntime` enum [crates/openfang-skills/src/lib.rs:52-69]() determines execution behavior:
- `Python`: Executed via `python3` subprocess [crates/openfang-skills/src/loader.rs:54-157]().
- `Node`: Executed via `node` subprocess (OpenClaw compatibility) [crates/openfang-skills/src/loader.rs:160-219]().
- `Shell`: Executed via `sh` or `cmd.exe` [crates/openfang-skills/src/loader.rs:31-33]().
- `Wasm`: Sandboxed execution (planned) [crates/openfang-skills/src/loader.rs:34-36]().
- `PromptOnly`: No executable code; content is injected into the LLM system prompt [crates/openfang-skills/src/lib.rs:65-68]().

OpenFang also includes 60 **Bundled Skills** [crates/openfang-skills/src/bundled.rs:3]() embedded at compile-time via `include_str!()` [crates/openfang-skills/src/bundled.rs:13-182](), covering categories from `github` and `docker` to `wasm-expert` [crates/openfang-skills/src/bundled.rs:13-182]().

**Sources:** [crates/openfang-skills/src/lib.rs:52-132](), [crates/openfang-skills/src/loader.rs:9-51](), [crates/openfang-skills/src/bundled.rs:1-185]()

---

## Skill Execution Flow

When an agent calls a tool provided by a skill, the `execute_skill_tool` function [crates/openfang-skills/src/loader.rs:10-51]() routes the request to the appropriate runtime.

### Logic to Runtime Mapping
The following diagram maps the high-level tool execution request to the specific code entities responsible for process spawning and I/O.

```mermaid
graph TD
    "AgentToolCall" --> "loader::execute_skill_tool()"
    "loader::execute_skill_tool()" --> "ManifestCheck"["SkillManifest.runtime.runtime_type"]
    
    "ManifestCheck" -->|"SkillRuntime::Python"| "execute_python()"
    "ManifestCheck" -->|"SkillRuntime::Node"| "execute_node()"
    "ManifestCheck" -->|"SkillRuntime::Shell"| "execute_shell()"
    "ManifestCheck" -->|"SkillRuntime::PromptOnly"| "PromptReturn"["Return 'Prompt-context' Note"]
    
    subgraph "Subprocess_Isolation"
        "execute_python()" --> "PyCmd"["tokio::process::Command::new(python)"]
        "execute_node()" --> "NodeCmd"["tokio::process::Command::new(node)"]
    end
    
    "PyCmd" --> "StdinPayload"["JSON via stdin.write_all()"]
    "NodeCmd" --> "StdinPayload"
    "StdinPayload" --> "SkillToolResult"["SkillToolResult { output, is_error }"]
```

### Subprocess Security
To prevent secret leakage, runtimes use `cmd.env_clear()` [crates/openfang-skills/src/loader.rs:96]() before execution. Only essential variables like `PATH`, `HOME`, and `SYSTEMROOT` are preserved [crates/openfang-skills/src/loader.rs:98-112](). Skills are isolated from the host environment to ensure they do not inherit sensitive API keys [crates/openfang-skills/src/loader.rs:93-95]().

**Sources:** [crates/openfang-skills/src/loader.rs:10-219](), [crates/openfang-skills/src/lib.rs:191-197]()

---

## Runtime Config Injection

Skills can declare required variables in their `SKILL.md` frontmatter under a `config:` block [crates/openfang-skills/src/config_injection.rs:3-5](). The `SkillRegistry` resolves these variables at load-time from three layers: user config, environment variables, and defaults [crates/openfang-skills/src/config_injection.rs:52-64]().

### Configuration Resolution Priority
1.  **User Config**: `[skills.<skill-name>]` section in `~/.openfang/config.toml` [crates/openfang-skills/src/config_injection.rs:72-76]().
2.  **Environment Variable**: Specified by the `env` field in the manifest [crates/openfang-skills/src/config_injection.rs:79-87]().
3.  **Default Value**: Specified by the `default` field [crates/openfang-skills/src/config_injection.rs:89-93]().

### Secret Redaction
To prevent LLMs from echoing sensitive tokens, variables matching `*_token`, `*_key`, `*_secret`, or `password` are redacted in the prompt context [crates/openfang-skills/src/config_injection.rs:104-119](). The `render_config_block` function keeps a 4-character prefix hint (e.g., `ghp_***redacted***`) so the user knows the value is set [crates/openfang-skills/src/config_injection.rs:125-138]().

**Sources:** [crates/openfang-skills/src/config_injection.rs:1-170](), [crates/openfang-skills/src/registry.rs:90-118]()

---

## ClawHub Marketplace API

OpenFang integrates with `clawhub.ai` via a specialized client that handles search, browse, and installation [crates/openfang-skills/src/clawhub.rs:1-12]().

### API Endpoints and Types

| Endpoint | Function | Response Type |
|----------|----------|---------------|
| `GET /api/v1/search` | `search()` | `ClawHubSearchResponse` [crates/openfang-skills/src/clawhub.rs:148-150]() |
| `GET /api/v1/skills` | `browse()` | `ClawHubBrowseResponse` [crates/openfang-skills/src/clawhub.rs:115-121]() |
| `GET /api/v1/skills/{slug}` | `get_skill()` | `ClawHubSkillDetail` [crates/openfang-skills/src/clawhub.rs:174-185]() |

### Rate Limiting and Retries
Calls to ClawHub are protected by exponential backoff with a base delay of 1,500ms, capping at 30,000ms over 5 attempts [crates/openfang-skills/src/clawhub.rs:26-33]().

**Sources:** [crates/openfang-skills/src/clawhub.rs:1-218]()

---

## Installation and Security Pipeline

Installing a skill triggers a multi-stage verification pipeline to ensure safety, managed by the `SkillRegistry` [crates/openfang-skills/src/registry.rs:14-27]().

### Security Scanning and Conversion
The system automatically detects legacy `SKILL.md` files and converts them to the native OpenFang format using `openclaw_compat` [crates/openfang-skills/src/openclaw_compat.rs:174-200](). Before a skill is accepted, it must pass a security scan.

```mermaid
graph TB
    "ClawHub::install(slug)" --> "DownloadData"["Download Zip/MD"]
    "DownloadData" --> "FormatDetection"["openclaw_compat::detect_skillmd"]
    
    "FormatDetection" -->|"SKILL.md"| "MDConv"["openclaw_compat::convert_skillmd"]
    "FormatDetection" -->|"Native"| "ManifestLoad"["SkillManifest::from_toml"]
    
    "MDConv" --> "SecurityScan"["SkillVerifier::scan_prompt_content"]
    "ManifestLoad" --> "SecurityScan"
    
    "SecurityScan" --> "WarningCheck"{"Has Critical Warnings?"}
    
    "WarningCheck" -->|"Yes"| "BlockSkill"["Registry: BLOCKED (Critical)"]
    "WarningCheck" -->|"No"| "ConfigInjection"["registry::apply_skill_config"]
    
    "ConfigInjection" --> "RegistryInsert"["SkillRegistry.skills.insert()"]
```

### Security Scanning Criteria
The `SkillVerifier` performs:
1.  **Prompt Injection Detection**: Scans `prompt_context` for malicious patterns [crates/openfang-skills/src/registry.rs:144-149]().
2.  **Severity Levels**: If `WarningSeverity::Critical` is detected, the skill is blocked at load time [crates/openfang-skills/src/registry.rs:150-156]().
3.  **Registry Freezing**: In "Stable mode", the `SkillRegistry` can be frozen [crates/openfang-skills/src/registry.rs:67-70](), preventing any new skills from being loaded [crates/openfang-skills/src/registry.rs:20]().

**Sources:** [crates/openfang-skills/src/registry.rs:1-182](), [crates/openfang-skills/src/verify.rs:1-15](), [crates/openfang-skills/src/openclaw_compat.rs:1-200]()

---

## Dashboard and TUI Integration

The system provides interfaces for managing skills and browsing ClawHub via both the Web Dashboard [crates/openfang-api/static/js/pages/skills.js:1-46]() and the Terminal UI [crates/openfang-cli/src/tui/screens/skills.rs:1-10]() with cost-aware rate limiting on API operations [crates/openfang-api/src/rate_limiter.rs:30-41]().

### Web Dashboard State
The `skillsPage()` Alpine.js component manages:
-   **Tab Switching**: Between `installed`, `clawhub`, and `mcp` [crates/openfang-api/static/js/pages/skills.js:6]().
-   **Skill Config Modal**: Allows users to edit declared config variables, providing real-time validation for `required` fields [crates/openfang-api/static/js/pages/skills.js:126-175]().
-   **Client-side Cache**: `_browseCache` and `_searchCache` provide a 60-second window for marketplace results [crates/openfang-api/static/js/pages/skills.js:22-23]().

### TUI Capabilities
The TUI supports interactive browsing and configuration [crates/openfang-cli/src/tui/screens/skills.rs:146-175]():
-   **Keybindings**: `1/2/3` to switch tabs, `u` to uninstall, `c` to view config details [crates/openfang-cli/src/tui/screens/skills.rs:154-214]().
-   **Visual Badges**: Displays `config_declared` vs `config_resolved` counts to alert users of missing required API keys [crates/openfang-cli/src/tui/screens/skills.rs:19-24]().

**Sources:** [crates/openfang-api/static/js/pages/skills.js:1-175](), [crates/openfang-cli/src/tui/screens/skills.rs:1-214](), [crates/openfang-api/src/rate_limiter.rs:1-55]()

---

# Page: MCP Servers and A2A Protocol

# MCP Servers and A2A Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-channels/src/bluesky.rs](crates/openfang-channels/src/bluesky.rs)
- [crates/openfang-channels/src/discord.rs](crates/openfang-channels/src/discord.rs)
- [crates/openfang-cli/src/mcp.rs](crates/openfang-cli/src/mcp.rs)
- [crates/openfang-cli/src/tui/screens/hands.rs](crates/openfang-cli/src/tui/screens/hands.rs)
- [crates/openfang-kernel/src/scheduler.rs](crates/openfang-kernel/src/scheduler.rs)
- [crates/openfang-runtime/src/drivers/gemini.rs](crates/openfang-runtime/src/drivers/gemini.rs)
- [crates/openfang-runtime/src/embedding.rs](crates/openfang-runtime/src/embedding.rs)
- [crates/openfang-runtime/src/mcp.rs](crates/openfang-runtime/src/mcp.rs)
- [crates/openfang-runtime/src/session_repair.rs](crates/openfang-runtime/src/session_repair.rs)
- [crates/openfang-runtime/src/web_search.rs](crates/openfang-runtime/src/web_search.rs)

</details>



Model Context Protocol (MCP) and Agent-to-Agent (A2A) communication form the interoperability backbone of OpenFang. MCP allows agents to consume tools from external ecosystems (Python, Node.js, etc.) via standardized JSON-RPC, while the A2A protocol enables cross-instance orchestration and recursive task delegation.

---

## Model Context Protocol (MCP) Client

OpenFang implements an MCP client using the `rmcp` SDK to connect to external servers. This allows agents to discover and execute tools from over 100+ community MCP servers (e.g., GitHub, Postgres, Notion).

### Transport Layer Architecture
The system supports three transport methods defined in the `McpTransport` enum:
1.  **Stdio**: Subprocess with JSON-RPC over `stdin`/`stdout` [crates/openfang-runtime/src/mcp.rs:53-57]().
2.  **Sse**: Deprecated HTTP+Server-Sent Events transport (protocol version 2024-11-05) [crates/openfang-runtime/src/mcp.rs:58-60]().
3.  **Http**: Streamable HTTP transport (MCP 2025-03-26+) supporting `Mcp-Session-Id` and single-endpoint streaming [crates/openfang-runtime/src/mcp.rs:61-66]().

### Connection Lifecycle
The `McpConnection` struct manages the state of an active server link, including tool discovery and name mapping.

| Stage | Action | Code Entity |
| :--- | :--- | :--- |
| **Connect** | Performs handshake and identifies as "openfang" | `McpConnection::connect` [crates/openfang-runtime/src/mcp.rs:93-125]() |
| **Discovery** | Calls `list_all_tools` and namespaces tools | `McpConnection::discover_tools` [crates/openfang-runtime/src/mcp.rs:128-158]() |
| **Mapping** | Stores `original_names` to handle hyphens/underscores | `McpConnection.original_names` [crates/openfang-runtime/src/mcp.rs:78-81]() |
| **Execution** | Calls `call_tool` with arguments | `McpConnection::call_tool` [crates/openfang-runtime/src/mcp.rs:163-187]() |

**Sources:** [crates/openfang-runtime/src/mcp.rs:25-85](), [crates/openfang-runtime/src/mcp.rs:91-158]()

---

## MCP Server Implementation (Stdio)

OpenFang can also act as an MCP server, exposing its internal agents as tools to other MCP-compatible clients (like Claude Desktop or IDE extensions).

### JSON-RPC Stdio Interface
The `run_mcp_server` function implements a Content-Length framed JSON-RPC 2.0 server over standard I/O [crates/openfang-cli/src/mcp.rs:115-135]().

*   **Tool Discovery**: Running agents are exposed as tools named `openfang_agent_{name}` [crates/openfang-cli/src/mcp.rs:4-5]().
*   **Backend Resolution**: The server attempts to connect to a running `McpBackend::Daemon` via HTTP but falls back to an `McpBackend::InProcess` kernel if no daemon is found [crates/openfang-cli/src/mcp.rs:137-160]().
*   **Security**: A `MAX_MCP_MESSAGE_SIZE` of 10MB is enforced to prevent OOM attacks [crates/openfang-cli/src/mcp.rs:188-189]().

### Execution Flow: MCP Server Mode
When an external client calls an agent tool, the server:
1.  Strips the `openfang_agent_` prefix [crates/openfang-cli/src/mcp.rs:95-95]().
2.  Resolves the tool name to an `AgentId` [crates/openfang-cli/src/mcp.rs:94-112]().
3.  Dispatches the message via `send_message` to the backend [crates/openfang-cli/src/mcp.rs:64-91]().

**Sources:** [crates/openfang-cli/src/mcp.rs:13-23](), [crates/openfang-cli/src/mcp.rs:115-135](), [crates/openfang-cli/src/mcp.rs:163-200]()

---

## Agent-to-Agent (A2A) Protocol

The A2A protocol allows an agent to treat another agent (local or remote) as a tool. This enables complex recursive workflows where a "Manager" agent can spawn "Worker" agents.

### Inter-Agent Communication
Agents communicate via the `OpenFangKernel`. The kernel manages message routing and session state for inter-agent calls.

*   **Message Dispatch**: `McpBackend::send_message` facilitates the hand-off between the protocol layer and the kernel [crates/openfang-cli/src/mcp.rs:64-91]().
*   **Resource Tracking**: The `AgentScheduler` monitors token usage and tool calls during inter-agent execution to prevent resource exhaustion [crates/openfang-kernel/src/scheduler.rs:44-51]().
*   **Quota Enforcement**: The scheduler checks `ResourceQuota` per `AgentId` before allowing further execution [crates/openfang-kernel/src/scheduler.rs:78-100]().

### Data Flow: MCP & A2A Execution

```mermaid
graph TD
    subgraph "Agent Runtime"
        Runner["tool_runner::execute_tool"]
        Kernel["OpenFangKernel"]
    end

    subgraph "External Tooling (MCP Client)"
        MCPConn["McpConnection"]
        MCPServer["External MCP Server (Stdio/SSE/Http)"]
    end

    subgraph "Inter-Agent (A2A / MCP Server)"
        MCPSrv["run_mcp_server"]
        Backend["McpBackend"]
        TargetAgent["Target Agent Instance"]
    end

    Runner -- "name starts with 'mcp_'" --> MCPConn
    MCPConn -- "JSON-RPC 2.0 (rmcp)" --> MCPServer
    
    MCPSrv -- "Read Stdio" --> Backend
    Backend -- "send_message" --> Kernel
    Kernel -- "Message Routing" --> TargetAgent
```
**Sources:** [crates/openfang-runtime/src/mcp.rs:163-187](), [crates/openfang-cli/src/mcp.rs:14-23](), [crates/openfang-kernel/src/scheduler.rs:44-51]()

---

## Tool Namespacing and Normalization

To prevent collisions between built-in tools, Skills, and MCP tools, OpenFang uses a strict namespacing strategy.

1.  **MCP Namespacing**: Tools discovered via MCP are prefixed as `mcp_{server_name}_{tool_name}` [crates/openfang-runtime/src/mcp.rs:144-144]().
2.  **Normalization**: Hyphens in MCP tool names are replaced with underscores for LLM compatibility, but the `original_names` map preserves the exact string for the server call [crates/openfang-runtime/src/mcp.rs:78-81]().
3.  **Provider Adaptation**: Driver-specific logic (e.g., `GeminiDriver`) maps OpenFang tool definitions to provider formats like `functionDeclarations` inside `tools[]` [crates/openfang-drivers/src/gemini.rs:7-8]().

**Sources:** [crates/openfang-runtime/src/mcp.rs:135-155](), [crates/openfang-runtime/src/drivers/gemini.rs:150-155]()

---

## Code Entity to System Mapping

The following diagram maps high-level concepts to the specific Rust structs and traits that implement them.

```mermaid
classDiagram
    class McpConnection {
        +config: McpServerConfig
        +tools: Vec~ToolDefinition~
        +original_names: HashMap~String, String~
        +connect(config)
        +call_tool(name, arguments)
        -discover_tools()
    }
    class McpBackend {
        <<enumeration>>
        Daemon
        InProcess
        +list_agents()
        +send_message(agent_id, message)
    }
    class McpTransport {
        <<enumeration>>
        Stdio
        Sse
        Http
    }
    class AgentScheduler {
        +quotas: DashMap~AgentId, ResourceQuota~
        +usage: DashMap~AgentId, UsageTracker~
        +record_usage(agent_id, usage)
        +check_quota(agent_id)
    }

    McpConnection ..> McpTransport : uses
    McpBackend ..> AgentScheduler : throttled by
    McpBackend ..> McpConnection : provides config for
```
**Sources:** [crates/openfang-runtime/src/mcp.rs:73-85](), [crates/openfang-cli/src/mcp.rs:14-23](), [crates/openfang-kernel/src/scheduler.rs:44-51]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/index_body.html](crates/openfang-api/static/index_body.html)
- [crates/openfang-api/static/js/pages/agents.js](crates/openfang-api/static/js/pages/agents.js)
- [crates/openfang-cli/src/main.rs](crates/openfang-cli/src/main.rs)

</details>



OpenFang provides five primary interaction methods for managing agents and the kernel: a **Command-Line Interface (CLI)**, a **Web Dashboard**, a **Desktop Application**, an **OpenAI-compatible API**, and **SDKs** for programmatic integration. All interfaces converge on the underlying `OpenFangKernel` via the API server or direct library linkage, ensuring consistent behavior across modalities.

For detailed information on each interface:
- CLI commands and TUI modes: see [Command-Line Interface](#6.1)
- Web dashboard features and pages: see [Web Dashboard](#6.2)
- OpenAI SDK integration: see [OpenAI-Compatible API](#6.3)
- Desktop app architecture: see [Desktop Application](#6.4)
- JavaScript and Python SDKs: see [JavaScript and Python SDKs](#6.5)

---

## Interface Architecture Overview

All user-facing interfaces converge on the kernel through a unified request pipeline. The CLI can operate in two modes: **daemon mode** (communicating with a running API server via HTTP) or **in-process mode** (booting an ephemeral kernel for single-shot commands) [[crates/openfang-cli/src/main.rs:1-4]](). The web dashboard and OpenAI-compatible API always require a running daemon. The desktop application embeds the server directly [[crates/openfang-desktop/src/server.rs:61-66]]().

**Diagram: Interface Convergence Architecture**

```mermaid
graph TB
    subgraph "User_Interfaces"
        [CLI] --> ["openfang-cli"]
        [Browser] --> ["Alpine.js_SPA"]
        [IDE] --> ["OpenAI_SDK"]
        [Desktop] --> ["openfang-desktop"]
        [PythonSDK] --> ["@openfang/sdk"]
    end
    
    subgraph "API_Server_openfang-api"
        [HTTP] --> ["/api/*_routes"]
        [WS] --> ["/ws_WebSocket"]
        [SSE] --> ["/events_SSE"]
        [OpenAI] --> ["/v1/chat/completions"]
    end
    
    subgraph "Middleware_Pipeline"
        [CORS] --> ["CorsLayer"]
        [Auth] --> ["AuthMiddleware"]
        [RateLimit] --> ["RateLimitLayer"]
        [Logging] --> ["RequestLogger"]
        [Security] --> ["SecurityHeaders"]
    end
    
    subgraph "Kernel_Layer"
        [KernelHandle] --> ["Arc<OpenFangKernel>"]
        [Registry] --> ["AgentRegistry"]
        [Memory] --> ["MemorySubstrate"]
        [EventBus] --> ["EventBus"]
    end
    
    [CLI] -->|"HTTP"| [HTTP]
    [CLI] -.->|"In-Process"| [KernelHandle]
    [Browser] --> [HTTP]
    [Browser] --> [WS]
    [Browser] --> [SSE]
    [IDE] --> [OpenAI]
    [Desktop] --> [HTTP]
    [PythonSDK] --> [HTTP]
    
    [HTTP] --> [CORS]
    [WS] --> [CORS]
    [SSE] --> [CORS]
    [OpenAI] --> [CORS]
    
    [CORS] --> [Auth]
    [Auth] --> [RateLimit]
    [RateLimit] --> [Logging]
    [Logging] --> [Security]
    
    [Security] --> [KernelHandle]
    
    [KernelHandle] --> [Registry]
    [KernelHandle] --> [Memory]
    [KernelHandle] --> [EventBus]
```

**Sources:**
- [crates/openfang-cli/src/main.rs:1-100]()
- [crates/openfang-api/static/index_body.html:1-50]()
- [crates/openfang-desktop/src/server.rs:6-12]()

---

## Command-Line Interface

The CLI is implemented in `openfang-cli` and provides 50+ commands organized into categories [[crates/openfang-cli/src/main.rs:108-210]](). It supports a "Quick Start" flow involving `init`, `start`, and `chat` [[crates/openfang-cli/src/main.rs:78-81]](). It includes specialized handlers for interrupts to ensure clean process exits [[crates/openfang-cli/src/main.rs:33-60]]().

### Command Structure

**Diagram: CLI Command Hierarchy**

```mermaid
graph TB
    [Root] --> ["openfang"]
    
    [Root] --> [Init] --> ["init"]
    [Root] --> [Start] --> ["start"]
    [Root] --> [Stop] --> ["stop"]
    [Root] --> [Chat] --> ["chat"]
    [Root] --> [Tui] --> ["tui"]
    [Root] --> [Status] --> ["status"]
    [Root] --> [Doctor] --> ["doctor"]
    
    [Root] --> [Agent] --> ["AgentCommands"]
    [Agent] --> [AgentNew] --> ["new"]
    [Agent] --> [AgentSpawn] --> ["spawn"]
    [Agent] --> [AgentList] --> ["list"]
    [Agent] --> [AgentChat] --> ["chat"]
    [Agent] --> [AgentKill] --> ["kill"]
    
    [Root] --> [Models] --> ["ModelsCommands"]
    [Models] --> [ModelsList] --> ["list"]
    [Models] --> [ModelsProviders] --> ["providers"]
    
    [Root] --> [Config] --> ["ConfigCommands"]
    [Config] --> [ConfigShow] --> ["show"]
    [Config] --> [ConfigEdit] --> ["edit"]
    
    [Root] --> [Skill] --> ["SkillCommands"]
    [Root] --> [Channel] --> ["ChannelCommands"]
    [Root] --> [Hand] --> ["HandCommands"]
    [Root] --> [Workflow] --> ["WorkflowCommands"]
    [Root] --> [Trigger] --> ["TriggerCommands"]
    [Root] --> [Vault] --> ["VaultCommands"]
```

**Sources:**
- [crates/openfang-cli/src/main.rs:88-210]()

---

## Web Dashboard

The web dashboard is a single-page application (SPA) built with Alpine.js and served by the API server [[crates/openfang-api/static/index_body.html:1-2]](). It includes a multi-step **Agent Spawn Wizard** in `agentsPage()` that handles personality presets and tool profile selection [[crates/openfang-api/static/js/pages/agents.js:19-63]]().

### Authentication and Monitoring

The dashboard supports `session` (username/password) and `apikey` authentication modes [[crates/openfang-api/static/index_body.html:7-25]](). It tracks connection state via a `status-dot` and displays real-time agent counts through the `connected` and `agentCount` state variables [[crates/openfang-api/static/index_body.html:49-56]]().

**Key Dashboard Components:**
- **Sidebar:** Navigation between Chat, Sessions, Approvals, and Comms [[crates/openfang-api/static/index_body.html:58-86]]().
- **Agent Wizard:** Step-by-step configuration using `spawnForm` for LLM providers, system prompts, and `ToolProfile` capabilities [[crates/openfang-api/static/js/pages/agents.js:33-40]]().
- **Personality Presets:** Pre-configured "souls" (Professional, Friendly, Technical) to quickly define agent behavior [[crates/openfang-api/static/js/pages/agents.js:60-72]]().

**Sources:**
- [crates/openfang-api/static/index_body.html:1-100]()
- [crates/openfang-api/static/js/pages/agents.js:19-130]()

---

## Desktop Application

The `openfang-desktop` crate provides a native application using Tauri 2.0. It manages an **embedded server** lifecycle, allowing it to run without a separate daemon process [[crates/openfang-desktop/src/server.rs:61-66]]().

### Embedded Server Lifecycle

When the desktop app starts, the `start_server` function:
1. Loads environment variables from `~/.openfang/.env` and `secrets.env` [[crates/openfang-desktop/src/server.rs:156-170]]().
2. Boots a local `OpenFangKernel` [[crates/openfang-desktop/src/server.rs:73]]().
3. Binds an `axum` server to a random available port on `127.0.0.1` [[crates/openfang-desktop/src/server.rs:77-80]]().
4. Spawns background agents and handles graceful shutdown via a `ServerHandle` [[crates/openfang-desktop/src/server.rs:15-45]]().

**Sources:**
- [crates/openfang-desktop/src/server.rs:15-111]()

---

## OpenAI-Compatible API & SDKs

OpenFang exposes an OpenAI-compatible interface at `/v1/chat/completions`. This allows developers to use standard OpenAI SDKs (Python, JS) to interact with OpenFang agents.

### Interaction Comparison

| Interface | Primary Use Case | Technology |
|-----------|------------------|------------|
| **CLI** | Server management, dev workflows | Rust (`clap`, `ratatui`) [[crates/openfang-cli/src/main.rs:16-105]]() |
| **Web Dashboard** | Human-agent interaction, monitoring | Alpine.js, Tailwind [[crates/openfang-api/static/index_body.html:1-2]]() |
| **Desktop App** | Local-first agent workstation | Tauri, Rust, WebView [[crates/openfang-desktop/src/server.rs:1-12]]() |
| **OpenAI API** | Third-party tool integration | REST, SSE |
| **SDKs** | Programmatic agent orchestration | JS/TS, Python |

**Sources:**
- [crates/openfang-cli/src/main.rs:1-100]()
- [crates/openfang-desktop/src/server.rs:1-15]()
- [crates/openfang-api/static/index_body.html:1-100]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/js/pages/wizard.js](crates/openfang-api/static/js/pages/wizard.js)
- [crates/openfang-cli/src/main.rs](crates/openfang-cli/src/main.rs)
- [crates/openfang-cli/src/tui/chat_runner.rs](crates/openfang-cli/src/tui/chat_runner.rs)
- [crates/openfang-cli/src/tui/mod.rs](crates/openfang-cli/src/tui/mod.rs)
- [crates/openfang-cli/src/tui/screens/chat.rs](crates/openfang-cli/src/tui/screens/chat.rs)
- [crates/openfang-cli/src/tui/screens/init_wizard.rs](crates/openfang-cli/src/tui/screens/init_wizard.rs)
- [crates/openfang-cli/src/tui/screens/memory.rs](crates/openfang-cli/src/tui/screens/memory.rs)
- [crates/openfang-cli/src/tui/screens/peers.rs](crates/openfang-cli/src/tui/screens/peers.rs)
- [crates/openfang-cli/src/tui/screens/sessions.rs](crates/openfang-cli/src/tui/screens/sessions.rs)
- [crates/openfang-cli/src/tui/screens/wizard.rs](crates/openfang-cli/src/tui/screens/wizard.rs)
- [crates/openfang-types/Cargo.toml](crates/openfang-types/Cargo.toml)
- [crates/openfang-types/src/lib.rs](crates/openfang-types/src/lib.rs)

</details>



The OpenFang CLI (`openfang`) is the primary terminal interface for managing agents, workflows, integrations, and daemon lifecycle. It provides 50+ commands organized into 8 functional categories, supporting both interactive (TUI) and scriptable (JSON output) workflows.

For information about the web dashboard UI, see [Web Dashboard](). For information about using OpenFang via OpenAI-compatible SDKs, see [OpenAI-Compatible API]().

---

## Purpose and Scope

The CLI serves four primary functions:

1.  **Daemon Management** — Start, stop, and monitor the kernel daemon [crates/openfang-cli/src/main.rs:115-122]().
2.  **Agent Operations** — Spawn, configure, chat with, and terminate agents [crates/openfang-cli/src/main.rs:123-125]().
3.  **System Configuration** — Manage credentials, models, channels, and integrations [crates/openfang-cli/src/main.rs:134-145]().
4.  **Development Tools** — Scaffold skills, inspect state, run diagnostics [crates/openfang-cli/src/main.rs:157-165]().

The CLI operates in two modes: **daemon mode** (communicates with a running daemon via HTTP) and **in-process mode** (boots a temporary kernel for single-shot commands when no daemon is running) [crates/openfang-cli/src/main.rs:3-4]().

Sources: [crates/openfang-cli/src/main.rs:1-20](), [crates/openfang-cli/src/main.rs:108-208]()

---

## Architecture

### Command Structure and Dispatch

The CLI uses `clap` for command parsing with a hierarchical subcommand structure [crates/openfang-cli/src/main.rs:88-105](). Commands are dispatched based on daemon availability and whether the invocation requires interactive TUI mode.

**CLI Entry Point and Command Dispatch Flow**

```mermaid
graph TB
    main["main()"]
    parse["Cli::parse()"]
    dotenv["dotenv::load_dotenv()"]
    tui_check{"TUI mode?"}
    ctrlc["install_ctrlc_handler()"]
    dispatch["match cli.command"]
    
    main --> dotenv
    dotenv --> parse
    parse --> tui_check
    tui_check -->|"Yes (launcher/chat/tui)"| dispatch
    tui_check -->|"No (CLI subcommand)"| ctrlc
    ctrlc --> dispatch
    
    dispatch --> daemon_mode["Daemon Mode Commands"]
    dispatch --> inproc_mode["In-Process Mode Commands"]
    dispatch --> tui_mode["TUI Mode Commands"]
    
    daemon_mode --> agent_cmds["Agent Commands"]
    daemon_mode --> workflow_cmds["Workflow Commands"]
    daemon_mode --> hand_cmds["Hand Commands"]
    
    inproc_mode --> init_cmd["init"]
    inproc_mode --> doctor_cmd["doctor"]
    inproc_mode --> config_cmds["Config Commands"]
    
    tui_mode --> launcher["launcher::run()"]
    tui_mode --> full_tui["tui::run()"]
```

Sources: [crates/openfang-cli/src/main.rs:88-208](), [crates/openfang-cli/src/main.rs:33-60]()

### Execution Modes

The CLI automatically selects the appropriate execution mode based on daemon availability:

| Mode | Trigger | Behavior | Use Case |
| :--- | :--- | :--- | :--- |
| **Daemon Mode** | `read_daemon_info()` succeeds | Sends HTTP requests to running daemon | Agent operations, workflows [crates/openfang-cli/src/main.rs:3-4]() |
| **In-Process Mode** | No daemon running | Boots `OpenFangKernel` temporarily | System setup, diagnostics [crates/openfang-cli/src/main.rs:19]() |
| **TUI Mode** | `openfang tui` | Launches ratatui-based UI | Monitoring, dashboard [crates/openfang-cli/src/tui/mod.rs:31-32]() |
| **Chat Mode** | `openfang chat` | Launches focused chat interface | Direct agent interaction [crates/openfang-cli/src/tui/chat_runner.rs:1-5]() |

Sources: [crates/openfang-cli/src/main.rs:3-20](), [crates/openfang-cli/src/tui/mod.rs:29-62](), [crates/openfang-cli/src/tui/chat_runner.rs:1-12]()

---

## Complete Command Reference

### Basic Commands

| Command | Description | Daemon Required | JSON Output |
| :--- | :--- | :--- | :--- |
| `openfang init [--quick]` | Initialize `~/.openfang/` and config | No | No |
| `openfang start [--yolo]` | Start the kernel daemon | No | No |
| `openfang stop` | Stop the running daemon | Yes | No |
| `openfang status [--json]` | Show kernel status | No | Yes |
| `openfang doctor [--repair]` | Run diagnostic health checks | No | Yes |
| `openfang dashboard` | Open web dashboard in browser | No | No |
| `openfang chat [agent]` | Quick chat with an agent | No | No |
| `openfang tui` | Launch terminal dashboard | No | No |

Sources: [crates/openfang-cli/src/main.rs:108-208]()

### Integration and Setup

| Command | Description |
| :--- | :--- |
| `openfang add <name>` | Add an integration (e.g., "github") [crates/openfang-cli/src/main.rs:177]() |
| `openfang channel setup` | Interactive channel setup wizard [crates/openfang-cli/src/main.rs:137]() |
| `openfang vault set <key>` | Store credentials in the secure vault [crates/openfang-cli/src/main.rs:194]() |
| `openfang models list` | Browse available LLM models [crates/openfang-cli/src/main.rs:206]() |

Sources: [crates/openfang-cli/src/main.rs:108-208]()

---

## TUI Screens and Interactive Modes

The CLI includes a comprehensive Terminal User Interface built with `ratatui` [crates/openfang-cli/src/tui/mod.rs:1-3]().

### The 19-Tab Dashboard
The full TUI (`openfang tui`) features a two-level navigation system (Boot Phase vs. Main Phase) with 19 distinct tabs [crates/openfang-cli/src/tui/mod.rs:29-62]():

1.  **Dashboard**: System health and audit trail [crates/openfang-cli/src/tui/mod.rs:90]().
2.  **Agents**: Lifecycle management and spawning [crates/openfang-cli/src/tui/mod.rs:91]().
3.  **Chat**: Real-time agent interaction with tool spinners [crates/openfang-cli/src/tui/mod.rs:92]().
4.  **Memory**: Per-agent KV store browser and editor [crates/openfang-cli/src/tui/screens/memory.rs:1]().
5.  **Peers**: OFP peer network status and discovery [crates/openfang-cli/src/tui/screens/peers.rs:1]().
6.  **Sessions**: Browse agent sessions, open in chat, or delete [crates/openfang-cli/src/tui/screens/sessions.rs:1]().

### Standalone Chat Runner
Launched by `openfang chat`, the `StandaloneChat` runner reuses 100% of the `ChatState` and rendering logic from the full TUI but provides a focused, single-purpose interface [crates/openfang-cli/src/tui/chat_runner.rs:1-5](). It handles `StreamEvent` deltas from the LLM, including `ThinkingDelta` and `ToolUseStart` [crates/openfang-cli/src/tui/chat_runner.rs:109-161]().

### TUI Theme and Palette
The TUI uses a specific color palette matching the OpenFang design system:
-   **Accent**: Orange (`#FF5C00`) [crates/openfang-cli/src/tui/theme.rs:11]().
-   **Background**: Dark (`#0F0E0E`) [crates/openfang-cli/src/tui/theme.rs:14]().

Sources: [crates/openfang-cli/src/tui/mod.rs:1-85](), [crates/openfang-cli/src/tui/chat_runner.rs:1-56](), [crates/openfang-cli/src/tui/screens/memory.rs:41-55](), [crates/openfang-cli/src/tui/screens/sessions.rs:24-34]()

---

## Onboarding and Initialization

### CLI Init Wizard
When `openfang init` is run (without `--quick`), it launches a 6-step onboarding flow implemented in `ratatui` [crates/openfang-cli/src/tui/screens/init_wizard.rs:1-4](). This wizard guides the user through:
1.  **Provider Selection**: Choosing from 25+ supported providers (Groq, Gemini, DeepSeek, etc.) [crates/openfang-cli/src/tui/screens/init_wizard.rs:30-231]().
2.  **API Key Configuration**: Entering credentials or detecting them from the environment [crates/openfang-cli/src/tui/screens/wizard.rs:189-190]().
3.  **Model Selection**: Picking a default model from the `ModelCatalog` [crates/openfang-cli/src/tui/screens/init_wizard.rs:16]().

**Init Wizard Logic Mapping**

```mermaid
graph LR
    subgraph "Logic (init_wizard.rs)"
        state["LaunchChoice"]
        prov["ProviderInfo"]
    end
    
    subgraph "Code Entities"
        desktop["LaunchChoice::Desktop"]
        chat["LaunchChoice::Chat"]
        providers["PROVIDERS array"]
    end
    
    state --> desktop
    state --> chat
    prov --> providers
```

Sources: [crates/openfang-cli/src/tui/screens/init_wizard.rs:1-252](), [crates/openfang-cli/src/tui/screens/wizard.rs:1-182]()

---

## Implementation Details

### Signal Handling
The CLI implements a custom `SetConsoleCtrlHandler` on Windows to ensure that blocking I/O (like terminal input) is correctly interrupted when the user presses Ctrl+C. A second press triggers a force-exit with code 130 [crates/openfang-cli/src/main.rs:33-52]().

### Event System
The TUI utilizes a unified `AppEvent` enum to handle everything from key presses to background kernel booting and LLM stream deltas [crates/openfang-cli/src/tui/mod.rs:227-235]().

**TUI Event Data Flow**

```mermaid
sequenceDiagram
    participant User as "Terminal Input"
    participant App as "App::handle_event"
    participant Chat as "ChatState"
    participant Kernel as "OpenFangKernel"
    
    User->>App: AppEvent::Key(KeyEvent)
    App->>Kernel: kernel.message_agent(id, text)
    Kernel-->>App: AppEvent::Stream(StreamEvent)
    App->>Chat: ChatState::append_stream(text)
    Chat->>App: Render updated frame
```

Sources: [crates/openfang-cli/src/main.rs:27-60](), [crates/openfang-cli/src/tui/mod.rs:139-181](), [crates/openfang-cli/src/tui/mod.rs:226-240](), [crates/openfang-cli/src/tui/screens/chat.rs:159-164]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/types.rs](crates/openfang-api/src/types.rs)
- [crates/openfang-api/src/webchat.rs](crates/openfang-api/src/webchat.rs)
- [crates/openfang-api/static/css/components.css](crates/openfang-api/static/css/components.css)
- [crates/openfang-api/static/css/layout.css](crates/openfang-api/static/css/layout.css)
- [crates/openfang-api/static/css/theme.css](crates/openfang-api/static/css/theme.css)
- [crates/openfang-api/static/index_body.html](crates/openfang-api/static/index_body.html)
- [crates/openfang-api/static/index_head.html](crates/openfang-api/static/index_head.html)
- [crates/openfang-api/static/js/app.js](crates/openfang-api/static/js/app.js)
- [crates/openfang-api/static/js/katex.js](crates/openfang-api/static/js/katex.js)
- [crates/openfang-api/static/js/pages/agents.js](crates/openfang-api/static/js/pages/agents.js)
- [crates/openfang-api/static/js/pages/chat.js](crates/openfang-api/static/js/pages/chat.js)
- [crates/openfang-api/static/js/pages/settings.js](crates/openfang-api/static/js/pages/settings.js)
- [crates/openfang-api/static/manifest.json](crates/openfang-api/static/manifest.json)
- [crates/openfang-api/static/sw.js](crates/openfang-api/static/sw.js)

</details>



## Overview

The Web Dashboard is a single-page application (SPA) that provides a graphical interface for managing and interacting with OpenFang agents. It serves as the primary visual interface for users who prefer a GUI over the command-line interface. The dashboard is delivered as a single-binary deployment, with all assets embedded into the `openfang-api` crate at compile time using `include_str!()` and `include_bytes!()` [crates/openfang-api/src/webchat.rs:3-5](). It communicates with the OpenFang kernel through HTTP REST endpoints and real-time WebSockets [crates/openfang-api/src/webchat.rs:8-13]().

## Architecture

The dashboard is built as a static HTML application with Alpine.js for reactive state management [crates/openfang-api/static/js/app.js:123-128](). The entire frontend is assembled from modular files under `static/` [crates/openfang-api/src/webchat.rs:117-192]().

### Frontend Architecture

```mermaid
graph TB
    subgraph "Browser (Alpine.js SPA)"
        index["index_body.html"]
        Store["Alpine.store('app')"]
        Router["Hash Router"]
        Components["Page Components<br/>(overview.js, chat.js, agents.js, etc.)"]
    end
    
    subgraph "Communication Layer (api.js)"
        API["OpenFangAPI Class"]
        WS["WebSocket /ws/chat"]
    end
    
    subgraph "Backend (Axum Server)"
        WebChat["webchat.rs<br/>(webchat_page handler)"]
        Routes["routes.rs<br/>(REST API Handlers)"]
        Kernel["OpenFangKernel"]
    end
    
    index --> Store
    Store --> Components
    Components --> API
    API --> Routes
    Components --> WS
    WS --> Kernel
    WebChat -.->|Injected Nonce| index
```

**Sources:** [crates/openfang-api/src/webchat.rs:83-115](), [crates/openfang-api/static/js/app.js:1-128](), [crates/openfang-api/static/index_body.html:1-29]()

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **State Management** | Alpine.js 3.x | Reactive data binding and component logic [crates/openfang-api/src/webchat.rs:188-190]() |
| **Markdown** | marked.js | GFM rendering with LaTeX protection [crates/openfang-api/static/js/app.js:4-67]() |
| **Syntax Highlighting** | highlight.js | Code block styling [crates/openfang-api/static/js/app.js:9-15]() |
| **Math Rendering** | KaTeX | On-demand LaTeX rendering via local bridge [crates/openfang-api/static/js/katex.js:1-8]() |
| **Charts** | Chart.js | Analytics and performance visualization [crates/openfang-api/src/webchat.rs:142-144]() |

**Sources:** [crates/openfang-api/src/webchat.rs:135-191](), [crates/openfang-api/static/js/app.js:1-80]()

## Authentication

The dashboard supports two primary authentication modes, managed via the `showAuthPrompt` state in the global Alpine store [crates/openfang-api/static/index_body.html:4-7]().

```mermaid
graph LR
    Auth["Auth Check"]
    Session["Session Mode<br/>(sessionLogin)"]
    APIKey["API Key Mode<br/>(submitApiKey)"]
    Dashboard["Dashboard Access"]
    
    Auth -->|"$store.app.authMode === 'session'"| Session
    Auth -->|"$store.app.authMode === 'apikey'"| APIKey
    Session --> Dashboard
    APIKey --> Dashboard
```

- **Session Mode**: Requires username and password, used for multi-user environments [crates/openfang-api/static/index_body.html:7-15]().
- **API Key Mode**: Requires the `api_key` defined in the top-level of `config.toml` [crates/openfang-api/static/index_body.html:17-25]().
- **Persistence**: API keys are stored in `localStorage` as `openfang-api-key` and automatically set on the `OpenFangAPI` client during initialization [crates/openfang-api/static/js/app.js:124-126]().

**Sources:** [crates/openfang-api/static/index_body.html:3-27](), [crates/openfang-api/static/js/app.js:123-145]()

## Navigation and Monitoring

The dashboard uses a collapsible sidebar for navigation between functional panels, using `navigate(page)` to update the SPA state [crates/openfang-api/static/index_body.html:31-58]().

### Sidebar Sections
- **Overview**: High-level system health and status [crates/openfang-api/static/index_body.html:60-63]().
- **Agents**: Includes `Chat` interface, `Sessions` history, and `Approvals` queue [crates/openfang-api/static/index_body.html:66-85]().
- **Monitoring**: Real-time `Comms` (WebSocket/Event traffic), system `Runtime` stats, and `Logs` [crates/openfang-api/static/index_body.html:86-101]().
- **Automation**: `Workflows` builder and cron `Scheduler` [crates/openfang-api/static/index_body.html:104-115]().
- **Integrations**: `Channels` (messaging platforms), `Skills` (MCP/ClawHub), and `Hands` (autonomous packages) [crates/openfang-api/static/index_body.html:118-133]().

### Real-time Status
The sidebar displays a connectivity badge showing agent counts and the current transport protocol (WS for WebSocket vs HTTP for fallback) [crates/openfang-api/static/index_body.html:49-56]().

**Sources:** [crates/openfang-api/static/index_body.html:30-186]()

## Agent Spawn Wizard

The `agents.js` module implements a multi-step spawn wizard for creating new agents [crates/openfang-api/static/js/pages/agents.js:24-40]().

### Wizard Configuration Steps
1. **Identity**: Selection of name, emoji icon, and color [crates/openfang-api/static/js/pages/agents.js:46-54]().
2. **Personality**: Selection of `personalityPresets` (Professional, Friendly, Technical, Creative, Concise, Mentor) which populates the "soul" content [crates/openfang-api/static/js/pages/agents.js:60-72]().
3. **Capabilities**: Selection of a `ToolProfile` (e.g., `minimal`, `coding`, `research`, `automation`, `full`) which determines the set of available tools [crates/openfang-api/static/js/pages/agents.js:118-137]().
4. **Model Selection**: Choice of LLM provider and model ID [crates/openfang-api/static/js/pages/agents.js:35-36]().

The wizard generates a TOML manifest using `tomlMultilineEscape` and `tomlBasicEscape` before submitting to the backend via `SpawnRequest` [crates/openfang-api/static/js/pages/agents.js:4-17](), [crates/openfang-api/src/types.rs:5-19]().

**Sources:** [crates/openfang-api/static/js/pages/agents.js:1-137](), [crates/openfang-api/src/types.rs:5-19]()

## Real-time Chat Interface

The `chat.js` module handles the interactive agent interface, featuring markdown rendering, streaming responses, and slash commands [crates/openfang-api/static/js/pages/chat.js:1-12]().

### Key Features
- **Slash Commands**: Autocomplete menu for commands like `/model`, `/context`, and `/think` [crates/openfang-api/static/js/pages/chat.js:14-16, 203-212]().
- **Model Switcher**: On-the-fly model swapping with provider filtering [crates/openfang-api/static/js/pages/chat.js:37-43, 106-120]().
- **Context Pressure**: Visual indicator (green to red) showing token usage relative to model limits [crates/openfang-api/static/js/pages/chat.js:19, 84-91]().
- **Voice & Attachments**: Support for voice recording and file drag-and-drop [crates/openfang-api/static/js/pages/chat.js:17, 26-31]().

**Sources:** [crates/openfang-api/static/js/pages/chat.js:1-212]()

## Security and Tool Monitoring

### Tool Execution Visuals
The dashboard provides specific icons for tool categories to improve monitoring of autonomous actions during chat sessions [crates/openfang-api/static/js/app.js:81-120]().

| Category | Icon SVG Type | Tool Prefix Examples |
|----------|---------------|----------------------|
| **Files** | `M14 2H6a2...` | `file_`, `directory_` |
| **Web** | `circle cx="12"...` | `web_`, `link_` |
| **Shell** | `polyline points="4 17...` | `shell`, `exec_` |
| **Memory** | `path d="M2 3h6...` | `memory_`, `knowledge_` |
| **Hands** | `path d="M18 11V6...` | `hand_` |

**Sources:** [crates/openfang-api/static/js/app.js:81-120]()

### Security Dashboard
The Settings page includes a `coreFeatures` array that visualizes the kernel's security posture [crates/openfang-api/static/js/pages/settings.js:49-98]():
- **Path Traversal**: Validated via `host_functions.rs` using `safe_resolve_path()` [crates/openfang-api/static/js/pages/settings.js:51-55]().
- **SSRF Protection**: Outbound request blocking via `is_ssrf_target()` [crates/openfang-api/static/js/pages/settings.js:57-61]().
- **Capability System**: Deny-by-default permission checks on every host function [crates/openfang-api/static/js/pages/settings.js:63-67]().
- **WASM Isolation**: Dual metering (fuel and epoch) in the WASM sandbox [crates/openfang-api/static/js/pages/settings.js:114-118]().
- **Audit Log**: Immutable Merkle-tree based hash chain [crates/openfang-api/static/js/pages/settings.js:129-133]().

**Sources:** [crates/openfang-api/static/js/pages/settings.js:49-146]()

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/middleware.rs](crates/openfang-api/src/middleware.rs)
- [crates/openfang-api/src/openai_compat.rs](crates/openfang-api/src/openai_compat.rs)
- [crates/openfang-api/src/routes.rs](crates/openfang-api/src/routes.rs)
- [crates/openfang-api/src/server.rs](crates/openfang-api/src/server.rs)
- [crates/openfang-api/src/ws.rs](crates/openfang-api/src/ws.rs)
- [crates/openfang-api/tests/api_integration_test.rs](crates/openfang-api/tests/api_integration_test.rs)
- [crates/openfang-kernel/tests/wasm_agent_integration_test.rs](crates/openfang-kernel/tests/wasm_agent_integration_test.rs)

</details>



This page documents the OpenAI-compatible API layer in OpenFang, which allows any OpenAI SDK or client library to interact with OpenFang agents through a `/v1/chat/completions` endpoint. The API maps OpenAI's model names to OpenFang agents and translates message formats bidirectionally.

For information about the WebSocket-based real-time chat API, see [Communication Layer (2.4)](). For the general REST API endpoints, see [API Server and Middleware (2.3)]().

---

## Purpose and Architecture

The OpenAI-compatible API provides a drop-in replacement for OpenAI's chat completions endpoint, enabling seamless integration with existing tools, libraries, and workflows that expect the OpenAI API format. This compatibility layer sits within the `openfang-api` crate and translates between OpenAI's request/response schemas and OpenFang's internal agent messaging system.

**Key capabilities:**
- Full OpenAI `/v1/chat/completions` compatibility (streaming and non-streaming) [crates/openfang-api/src/openai_compat.rs:1-8]().
- Agent resolution via model name, UUID, or `openfang:<name>` prefix [crates/openfang-api/src/openai_compat.rs:162-184]().
- Tool call streaming with incremental arguments [crates/openfang-api/src/openai_compat.rs:449-494]().
- Vision support via base64 data URIs [crates/openfang-api/src/openai_compat.rs:204-228]().
- Model listing via `/v1/models` endpoint [crates/openfang-api/src/openai_compat.rs:533-558]().

**System Boundaries:**

Title: OpenAI Compatibility Layer Data Flow
```mermaid
graph TB
    subgraph "External_Clients"
        SDK["OpenAI_Python_SDK<br/>openai.ChatCompletion.create()"]
        Cursor["Cursor_IDE<br/>Claude_Code_Plugin"]
        LangChain["LangChain<br/>OpenAI_LLM_wrapper"]
        Custom["Custom_Apps<br/>with_OpenAI_client"]
    end
    
    subgraph "openfang-api_crate"
        OaiCompat["openai_compat.rs<br/>chat_completions()<br/>list_models()"]
        Routes["routes.rs<br/>AppState"]
        Middleware["auth_middleware<br/>rate_limiting"]
    end
    
    subgraph "openfang-kernel"
        Kernel["OpenFangKernel<br/>send_message_streaming()<br/>send_message_with_handle()"]
        Registry["AgentRegistry<br/>get(),_find_by_name()"]
    end
    
    subgraph "openfang-runtime"
        AgentLoop["agent_loop()<br/>streaming_events"]
        LLMDriver["dyn_LlmDriver<br/>complete(),_stream()"]
    end
    
    SDK --> OaiCompat
    Cursor --> OaiCompat
    LangChain --> OaiCompat
    Custom --> OaiCompat
    
    OaiCompat --> Middleware
    Middleware --> Routes
    Routes --> Kernel
    Kernel --> Registry
    Kernel --> AgentLoop
    AgentLoop --> LLMDriver
```

**Sources:** [crates/openfang-api/src/openai_compat.rs:1-558](), [crates/openfang-api/src/routes.rs:25-46](), [crates/openfang-api/src/server.rs:158-200]()

---

## Agent Resolution

The OpenAI-compatible API maps the `model` field in chat completion requests to OpenFang agents using a three-tier resolution strategy implemented in `resolve_agent()` [crates/openfang-api/src/openai_compat.rs:162-184]():

| Resolution Method | Example | Agent Lookup |
|------------------|---------|--------------|
| `openfang:` prefix | `"openfang:assistant"` | Find agent by name `"assistant"` |
| UUID format | `"550e8400-e29b-41d4-a716-446655440000"` | Find agent by `AgentId` |
| Plain name | `"assistant"` | Find agent by name `"assistant"` |

Title: resolve_agent Implementation Logic
```mermaid
graph LR
    Request["ChatCompletionRequest<br/>{model: 'openfang:coder'}"]
    
    Resolve["resolve_agent()<br/>openai_compat.rs:162"]
    
    Check1{"Starts_with<br/>'openfang:'?"}
    Check2{"Valid_UUID?"}
    Check3{"Agent_name<br/>exists?"}
    
    FindByName1["registry.find_by_name()"]
    FindById["registry.get(AgentId)"]
    FindByName2["registry.find_by_name()"]
    
    Success["(AgentId, name)"]
    NotFound["None_to_404"]
    
    Request --> Resolve
    Resolve --> Check1
    Check1 -->|Yes| FindByName1
    Check1 -->|No| Check2
    Check2 -->|Yes| FindById
    Check2 -->|No| Check3
    Check3 -->|Yes| FindByName2
    Check3 -->|No| NotFound
    
    FindByName1 --> Success
    FindById --> Success
    FindByName2 --> Success
```

**Implementation Details:**

The `resolve_agent()` function performs the lookup:
1. **Prefix resolution** (`openfang:<name>`): Strips the prefix and calls `state.kernel.registry.find_by_name(name)` [crates/openfang-api/src/openai_compat.rs:164-168]().
2. **UUID resolution**: Attempts to parse the model string as `AgentId` UUID, then calls `state.kernel.registry.get(id)` [crates/openfang-api/src/openai_compat.rs:171-175]().
3. **Name resolution**: Directly calls `state.kernel.registry.find_by_name(model)` [crates/openfang-api/src/openai_compat.rs:178-180]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:162-184]()

---

## Request Format

The OpenAI-compatible API accepts standard OpenAI chat completion requests. The Rust types are defined in `openai_compat.rs` [crates/openfang-api/src/openai_compat.rs:26-64]():

**Request Structure:**

Title: OpenAI Compatibility Request Types
```mermaid
classDiagram
    class ChatCompletionRequest {
        +String model
        +Vec~OaiMessage~ messages
        +bool stream
        +Option~u32~ max_tokens
        +Option~f32~ temperature
    }
    
    class OaiMessage {
        +String role
        +OaiContent content
    }
    
    class OaiContent {
        <<enum>>
        Text(String)
        Parts(Vec~OaiContentPart~)
        Null
    }
    
    class OaiContentPart {
        <<enum>>
        Text
        ImageUrl
    }
    
    class OaiImageUrlRef {
        +String url
    }
    
    ChatCompletionRequest --> OaiMessage
    OaiMessage --> OaiContent
    OaiContent --> OaiContentPart
    OaiContentPart --> OaiImageUrlRef
```

**Supported Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | `String` | Yes | Agent identifier (name, UUID, or `openfang:name`) |
| `messages` | `Vec<OaiMessage>` | Yes | Conversation history |
| `stream` | `bool` | No | Enable SSE streaming (default: `false`) |
| `max_tokens` | `u32` | No | Ignored (agent manifest controls limits) |
| `temperature` | `f32` | No | Ignored (agent manifest controls temperature) |

**Sources:** [crates/openfang-api/src/openai_compat.rs:26-64]()

---

## Message Conversion

The `convert_messages()` function [crates/openfang-api/src/openai_compat.rs:188-240]() transforms OpenAI message format into OpenFang's internal `Message` type.

**Conversion Process:**

Title: Bidirectional Message Translation
```mermaid
graph TB
    subgraph "OpenAI_Format"
        OaiMsg["OaiMessage<br/>{role: 'user',<br/>content: OaiContent}"]
        OaiContent2["OaiContent::Parts([<br/>Text{text: '...'},<br/>ImageUrl{url: 'data:...'}<br/>])"]
    end
    
    subgraph "Conversion_Layer"
        Convert["convert_messages()<br/>openai_compat.rs:188"]
        RoleMap["role_mapping<br/>user_to_Role::User<br/>assistant_to_Role::Assistant<br/>system_to_Role::System"]
        ContentConv["content_conversion"]
    end
    
    subgraph "OpenFang_Format"
        OfMsg["Message<br/>{role: Role::User,<br/>content: MessageContent}"]
        Blocks["MessageContent::Blocks([<br/>ContentBlock::Text,<br/>ContentBlock::Image{<br/>media_type, data<br/>}<br/>])"]
    end
    
    OaiMsg --> Convert
    OaiContent2 --> Convert
    Convert --> RoleMap
    Convert --> ContentConv
    RoleMap --> OfMsg
    ContentConv --> Blocks
```

**Role Mapping:** [crates/openfang-api/src/openai_compat.rs:192-197]()
- `"user"` → `Role::User`
- `"assistant"` → `Role::Assistant`
- `"system"` → `Role::System`

**Image Data URI Parsing:** [crates/openfang-api/src/openai_compat.rs:210-221]()
The conversion extracts media type and base64 data from data URIs. Only `data:` URIs are supported; URL-based images are ignored as they would require external fetching [crates/openfang-api/src/openai_compat.rs:224-225]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:188-240]()

---

## Endpoints

### POST /v1/chat/completions

The primary endpoint handler `chat_completions()` [crates/openfang-api/src/openai_compat.rs:244-366]() processes both streaming and non-streaming requests.

**Request Flow (Non-Streaming):**

Title: Chat Completion Execution Sequence
```mermaid
sequenceDiagram
    participant Client as OpenAI_SDK
    participant Handler as chat_completions()
    participant Resolve as resolve_agent()
    participant Convert as convert_messages()
    participant Kernel as OpenFangKernel
    participant Agent as agent_loop()
    
    Client->>Handler: POST /v1/chat/completions<br/>{model, messages, stream: false}
    Handler->>Resolve: resolve_agent(model)
    Resolve-->>Handler: (agent_id, name) or None
    
    alt Agent Not Found
        Handler-->>Client: 404 {"error": {...}}
    end
    
    Handler->>Convert: convert_messages(messages)
    Convert-->>Handler: Vec<Message>
    
    Handler->>Kernel: send_message_with_handle(<br/>agent_id, last_user_msg)
    Kernel->>Agent: agent_loop()
    Agent-->>Kernel: AgentLoopResult
    Kernel-->>Handler: Result{response, usage, ...}
    
    Handler-->>Client: ChatCompletionResponse<br/>{id, choices, usage}
```

**Sources:** [crates/openfang-api/src/openai_compat.rs:244-366](), [crates/openfang-api/src/server.rs:188-190]()

---

### Streaming Response (SSE)

When `stream: true` is set, the handler calls `stream_response()` [crates/openfang-api/src/openai_compat.rs:368-531]() which converts OpenFang's `StreamEvent` channel into Server-Sent Events.

**Streaming Event Flow:**

Title: StreamEvent to SSE Mapping
```mermaid
graph TB
    subgraph "Kernel_Layer"
        SendMsg["send_message_streaming()<br/>returns (rx, handle)"]
        EventChan["mpsc::Receiver<br/>StreamEvent"]
    end
    
    subgraph "Forwarder_Task"
        Receive["rx.recv()"]
        Map["map_StreamEvent<br/>to_chunk_JSON"]
        Track["track_tool_index<br/>reset_on_ToolUse"]
    end
    
    subgraph "SSE_Stream"
        SseEvent["SseEvent::default()<br/>.data(json)"]
        FirstChunk["role: 'assistant'"]
        TextChunk["content: '...'"]
        ToolChunk["tool_calls: [...]"]
        FinalChunk["finish_reason: 'stop'"]
        Done["data: [DONE]"]
    end
    
    SendMsg --> EventChan
    EventChan --> Receive
    Receive --> Map
    Map --> Track
    
    Track --> FirstChunk
    Track --> TextChunk
    Track --> ToolChunk
    Track --> FinalChunk
    FinalChunk --> Done
    
    FirstChunk --> SseEvent
    TextChunk --> SseEvent
    ToolChunk --> SseEvent
    FinalChunk --> SseEvent
    Done --> SseEvent
```

**Iteration Handling:**
The forwarder task [crates/openfang-api/src/openai_compat.rs:432-525]() streams ALL iterations until the channel closes. `ToolUse` stop reasons reset the `tool_index` to 0 for the next iteration [crates/openfang-api/src/openai_compat.rs:434]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:368-531]()

---

### GET /v1/models

The `list_models()` endpoint [crates/openfang-api/src/openai_compat.rs:533-558]() enumerates all active agents as OpenAI model objects. Each agent's name is prefixed with `openfang:` [crates/openfang-api/src/openai_compat.rs:549]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:533-558]()

---

## Tool Call Support

The OpenAI-compatible API fully supports tool calls with incremental streaming. The implementation maps OpenFang's `StreamEvent::ToolUseStart` and `StreamEvent::ToolInputDelta` to OpenAI's tool call delta format [crates/openfang-api/src/openai_compat.rs:449-494]().

**Tool Index Tracking:**
The forwarder task maintains a `tool_index` counter that increments with each `ToolUseStart` event [crates/openfang-api/src/openai_compat.rs:453]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:449-494]()

---

## Error Handling

The OpenAI-compatible API returns OpenAI-format error responses for scenarios such as:
- **Agent not found**: Returns 404 [crates/openfang-api/src/openai_compat.rs:252-263]().
- **No user message**: Returns 400 [crates/openfang-api/src/openai_compat.rs:308-318]().
- **Agent processing failed**: Returns 500 [crates/openfang-api/src/openai_compat.rs:352-364]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:252-364]()

---

## Response Post-Processing

### Empty Response Guard
If an agent completes processing but returns no text (e.g., tool-only response), the API generates a fallback message with usage statistics [crates/openfang-api/src/openai_compat.rs:338]().

**Sources:** [crates/openfang-api/src/openai_compat.rs:338]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/openfang-desktop/src/server.rs](crates/openfang-desktop/src/server.rs)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [public/assets/openfang-logo.png](public/assets/openfang-logo.png)
- [public/assets/openfang-vs-claws.png](public/assets/openfang-vs-claws.png)

</details>



The OpenFang Desktop Application is a cross-platform distribution of the OpenFang ecosystem built using the **Tauri 2.0** framework. Unlike the standalone daemon, the desktop application employs an **Embedded Server Pattern**, where the OpenFang Kernel and API server are bundled directly into the application binary and managed as a background lifecycle process. This allows users to run a full-featured AI orchestration node with a native OS interface without requiring a separate manual installation of the Rust toolchain or daemon.

### Embedded Server Architecture

The desktop app integrates the `openfang-kernel` and `openfang-api` crates into a unified lifecycle. When the application starts, it initializes a `ServerHandle` which boots the kernel and binds an Axum-based API server to a random available port on `127.0.0.1`.

#### Server Lifecycle Flow
1.  **Environment Loading**: The app searches for configuration in `~/.openfang/.env` and `secrets.env` to resolve API keys and provider settings before the kernel boots [crates/openfang-desktop/src/server.rs:156-193]().
2.  **Kernel Boot**: An `OpenFangKernel` instance is instantiated [crates/openfang-desktop/src/server.rs:73-75]().
3.  **Port Allocation**: To avoid conflicts with other services or existing OpenFang daemons, the app binds to `127.0.0.1:0` to let the OS assign a random free port [crates/openfang-desktop/src/server.rs:78-80]().
4.  **Background Runtime**: A dedicated multi-threaded `tokio::runtime::Builder` is used to create a runtime in a background thread to host the API server and background agents [crates/openfang-desktop/src/server.rs:88-101]().
5.  **Graceful Shutdown**: The `ServerHandle` uses a `tokio::sync::watch` channel to signal the Axum server to stop and ensure background agents and channel bridges are cleaned up [crates/openfang-desktop/src/server.rs:136-152]().

#### Desktop Entity Relationship
The following diagram illustrates how the Tauri frontend interacts with the embedded Rust backend entities.

**Diagram: Desktop Application Data Flow**
```mermaid
graph TD
    subgraph "Tauri_Frontend_WebView"
        UI["Dashboard_UI"]
        UI -- "fetch(http://127.0.0.1:PORT)" --> API_CLIENT["API_Client"]
    end

    subgraph "Tauri_Backend_Rust_Process"
        SH["ServerHandle"]
        RT["Tokio_Runtime_Thread"]
        K["OpenFangKernel"]
        AX["Axum_Router"]
        
        SH --> RT
        RT --> AX
        RT --> K
        AX -- "Internal_State" --> K
    end

    API_CLIENT -- "REST/WS" --> AX
    K -- "SQLite" --> DB[("openfang.db")]
    K -- "Filesystem" --> AG["Agent_Manifests"]
```
Sources: [crates/openfang-desktop/src/server.rs:15-26](), [crates/openfang-desktop/src/server.rs:66-111](), [crates/openfang-desktop/src/server.rs:115-152]()

---

### Implementation Details

#### Server Management
The `ServerHandle` struct is the primary controller for the embedded environment. It ensures that the kernel is properly shut down when the application exits or the handle is dropped.

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Lifecycle Controller** | Manages the thread and shutdown signals | `ServerHandle` [crates/openfang-desktop/src/server.rs:15-26]() |
| **Router Builder** | Constructs the Axum API routes | `build_router` [crates/openfang-desktop/src/server.rs:121]() |
| **Agent Orchestrator** | Starts continuous/proactive agents | `start_background_agents` [crates/openfang-desktop/src/server.rs:99]() |
| **Port Discovery** | Identifies the dynamic localhost port | `TcpListener::local_addr()` [crates/openfang-desktop/src/server.rs:79]() |

#### Embedded Server Entry Point
The `start_server` function serves as the bridge between the Tauri application and the OpenFang ecosystem. It calls `load_dotenv_files` to ensure the environment is prepared before `OpenFangKernel::boot` is invoked [crates/openfang-desktop/src/server.rs:66-73]().

**Diagram: Boot Sequence (Natural Language to Code)**
```mermaid
sequenceDiagram
    participant M as "Tauri_Main"
    participant S as "server::start_server"
    participant K as "OpenFangKernel::boot"
    participant R as "tokio::runtime::Builder"
    participant A as "axum::serve"

    M->>S: "Call start_server()"
    S->>S: "load_dotenv_files()"
    S->>K: "boot(None)"
    S->>S: "Bind TcpListener (Port 0)"
    S->>R: "spawn('openfang-server')"
    R->>A: "run_embedded_server()"
    S-->>M: "Return ServerHandle { port, kernel }"
```
Sources: [crates/openfang-desktop/src/server.rs:66-111](), [crates/openfang-desktop/src/server.rs:115-152]()

---

### System Integration

The desktop application leverages Tauri's native capabilities to provide a seamless OS experience:

1.  **System Tray Integration**: Provides quick access to application status and the ability to restart the embedded server or quit the application.
2.  **OS Notifications**: The kernel's event system can trigger native desktop notifications when agents complete tasks or require human intervention.
3.  **Auto-Update**: Built-in support for Tauri's update mechanism, pulling the latest manifest from GitHub Releases [crates/openfang-desktop/tauri.conf.json:14-22]().
4.  **Platform-Specific Packaging**:
    *   **macOS**: Bundled as a `.app` or `.dmg` with support for Apple Silicon and Intel [crates/openfang-desktop/tauri.conf.json:45-50]().
    *   **Windows**: Distributed via `.msi` or `.exe` installers [crates/openfang-desktop/tauri.conf.json:51-57]().
    *   **Linux**: Distributed as `.AppImage` or `.deb` packages [crates/openfang-desktop/tauri.conf.json:37-44]().

### CI/CD and Release Pipeline

The desktop application is built and bundled via GitHub Actions. The release workflow handles multi-platform compilation, code signing, and notarization.

*   **Linux Dependencies**: Requires `libwebkit2gtk-4.1-dev`, `libgtk-3-dev`, and `libayatana-appindicator3-dev` [.github/workflows/release.yml:57-63]().
*   **macOS Signing**: Uses `APPLE_SIGNING_IDENTITY` and `MAC_CERT_BASE64` to sign and notarize the `.dmg` [.github/workflows/release.yml:73-93]().
*   **Auto-Updater**: Generates `latest.json` during the build process to enable the Tauri updater plugin [.github/workflows/release.yml:133]().

### Environment and Configuration
The desktop app specifically targets the user's home directory for persistence. It resolves the configuration path by checking `OPENFANG_HOME` or defaulting to `~/.openfang` [crates/openfang-desktop/src/server.rs:157-167](). It manually parses `.env` and `secrets.env` files to populate the process environment, ensuring that LLM provider keys are available to the kernel without requiring global environment variable exports [crates/openfang-desktop/src/server.rs:169-192]().

Sources: [crates/openfang-desktop/src/server.rs:1-193](), [crates/openfang-desktop/tauri.conf.json:1-59](), [.github/workflows/release.yml:19-136]()

---

# Page: JavaScript and Python SDKs

# JavaScript and Python SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/static/js/api.js](crates/openfang-api/static/js/api.js)
- [crates/openfang-cli/Cargo.toml](crates/openfang-cli/Cargo.toml)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)

</details>



The OpenFang SDKs provide high-level, language-idiomatic interfaces for interacting with the OpenFang API. They allow developers to programmatically spawn agents, manage workflows, and integrate OpenFang's autonomous capabilities into external applications without manual HTTP request handling.

## Overview and Purpose

The SDKs are designed to wrap the OpenFang REST API, providing type-safe (in JavaScript) and object-oriented (in Python) access to the kernel's core functionalities. The JavaScript implementation, specifically the `OpenFangAPI` client found in the dashboard's static assets, serves as the reference implementation for the official `@openfang/sdk`.

### Key Capabilities
*   **Agent Management**: Spawning agents from templates or raw manifests.
*   **Workflow Orchestration**: Programmatic execution of multi-step workflows.
*   **Model Discovery**: Querying the `ModelCatalog` to identify available frontier, smart, or local models.
*   **Real-time Communication**: Support for WebSocket-based chat and event streaming via the `OpenFangAPI` WebSocket manager [crates/openfang-api/static/js/api.js:132-134]().
*   **Auth Injection**: Automatic handling of `Authorization: Bearer` headers using `setAuthToken` [crates/openfang-api/static/js/api.js:142-148]().
*   **Cross-Platform Installation**: Support for installing the underlying daemon via shell and PowerShell scripts [scripts/install.sh:1-12]() [scripts/install.ps1:1-13]().

## System Integration Diagram

The following diagram illustrates how the SDKs bridge the gap between user code and the OpenFang Kernel.

### SDK to Kernel Data Flow
```mermaid
graph TD
    subgraph "User_Application_Space"
        JS_SDK["@openfang/sdk (JS)"]
        PY_SDK["openfang-python (Python)"]
    end

    subgraph "OpenFang_API_(crates/openfang-api)"
        API_ROUTER["api.js / routes.rs"]
        AUTH_INJECT["headers() [api.js]"]
    end

    subgraph "OpenFang_Kernel_(crates/openfang-kernel)"
        KERNEL["OpenFangKernel"]
        REGISTRY["AgentRegistry"]
        CATALOG["ModelCatalog"]
    end

    JS_SDK -- "request('POST', '/api/agents')" --> API_ROUTER
    PY_SDK -- "get('/api/models')" --> API_ROUTER
    API_ROUTER -- "Authorization: Bearer" --> AUTH_INJECT
    
    API_ROUTER -- "kernel.spawn_agent()" --> KERNEL
    API_ROUTER -- "kernel.model_catalog.read()" --> CATALOG
    KERNEL -- "register_agent()" --> REGISTRY
```
**Sources:** [crates/openfang-api/static/js/api.js:132-160](), [crates/openfang-api/static/js/api.js:144-148]().

## Core Functionality

### API Client Implementation
The core of the SDK is the `OpenFangAPI` module, which encapsulates fetch logic, connection state tracking, and error normalization.

*   **Connection State**: Tracks status via `_connectionState` ('connected', 'disconnected', 'reconnecting') [crates/openfang-api/static/js/api.js:138-140]().
*   **Request Wrapper**: The `request(method, path, body)` function handles JSON serialization and automatic connection state updates [crates/openfang-api/static/js/api.js:158-163]().
*   **Auto-Reauthentication**: On receiving a `401 Unauthorized`, the client can trigger UI prompts to refresh the API key by interacting with the `Alpine.store('app')` [crates/openfang-api/static/js/api.js:164-174]().

### UI Integration and Toasts
The JavaScript SDK includes a built-in notification system, `OpenFangToast`, used to provide feedback for long-running agent operations.

| Function | Purpose | Implementation |
| :--- | :--- | :--- |
| `success(msg)` | Green notification for successful spawns | [crates/openfang-api/static/js/api.js:57]() |
| `error(msg)` | Red notification for API failures | [crates/openfang-api/static/js/api.js:58]() |
| `confirm(title, msg)` | Styled modal for destructive actions | [crates/openfang-api/static/js/api.js:63-106]() |

**Sources:** [crates/openfang-api/static/js/api.js:5-116]().

## Implementation Details

### JavaScript SDK (@openfang/sdk)
The JavaScript SDK is built to support both Node.js and browser environments. It mirrors the logic found in the Web Dashboard's `api.js` for handling real-time interactions.

*   **WebSocket Management**: Uses `WS_BASE` derived from `window.location.origin` to establish real-time duplex channels [crates/openfang-api/static/js/api.js:133-134]().
*   **HTTP Verb Helpers**: Provides clean wrappers for `get()`, `post()`, `put()`, and `patch()` [crates/openfang-api/static/js/api.js:200-203]().

### Python SDK (openfang)
The Python SDK is optimized for data science and automation workflows. It provides synchronous and asynchronous clients to interact with the kernel, mapping to the same REST endpoints defined in the API crate.

### Code Entity Mapping
This diagram maps Natural Language concepts to the specific Code Entities used within the SDK and API layers.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        SPAWN["'Spawn an Agent'"]
        MODELS["'List Models'"]
        AUTH["'Set API Key'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        JS_POST["post('/api/agents') [api.js]"]
        JS_GET["get('/api/models') [api.js]"]
        JS_AUTH["setAuthToken(token) [api.js]"]
        FRIENDLY_ERR["friendlyError(status) [api.js]"]
    end

    SPAWN -.-> JS_POST
    MODELS -.-> JS_GET
    AUTH -.-> JS_AUTH
    AUTH -.-> FRIENDLY_ERR
```
**Sources:** [crates/openfang-api/static/js/api.js:119-129](), [crates/openfang-api/static/js/api.js:142](), [crates/openfang-api/static/js/api.js:200-201]().

## Installation and Deployment
The SDKs rely on a running OpenFang daemon. Automated installation scripts are provided for multiple environments to ensure the SDK can reach the local or remote kernel.

*   **Linux/macOS**: The `install.sh` script detects the platform (e.g., `x86_64-apple-darwin` or `aarch64-unknown-linux-gnu`) and handles PATH injection for various shells like `zsh`, `bash`, and `fish` [scripts/install.sh:14-39, 153-185]().
*   **Windows**: The `install.ps1` script uses PowerShell to detect architecture and set environment variables for the user [scripts/install.ps1:22-60, 161-166]().

## Error Handling
The SDKs interpret the standardized error classifications provided by the kernel. The `friendlyError` function translates raw HTTP status codes into human-readable messages tailored for the OpenFang environment.

*   **401**: "Not authorized — check your API key" [crates/openfang-api/static/js/api.js:121]().
*   **429**: "Rate limited — slow down and try again" [crates/openfang-api/static/js/api.js:124]().
*   **502/503**: "Daemon unavailable — is it running?" [crates/openfang-api/static/js/api.js:127]().
*   **Network Failures**: Specifically catches `TypeError: Failed to fetch` to alert the user that the `openfang` daemon is likely offline [crates/openfang-api/static/js/api.js:192-195]().

**Sources:** [crates/openfang-api/static/js/api.js:119-129](), [crates/openfang-api/static/js/api.js:191-197](), [scripts/install.sh:1-12](), [scripts/install.ps1:1-13]().

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/openfang-api/Cargo.toml](crates/openfang-api/Cargo.toml)
- [crates/openfang-api/src/session_auth.rs](crates/openfang-api/src/session_auth.rs)
- [crates/openfang-cli/src/bundled_agents.rs](crates/openfang-cli/src/bundled_agents.rs)
- [docker-compose.yml](docker-compose.yml)
- [docs/configuration.md](docs/configuration.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [openfang.toml.example](openfang.toml.example)

</details>



This page covers the configuration system, deployment strategies, and daemon lifecycle management for OpenFang. It explains how to initialize the system, configure LLM providers and API settings, manage the daemon process, and deploy OpenFang in different environments.

**Related pages:**
- For detailed `config.toml` schema and all available settings, see [Configuration Reference](#7.1)
- For daemon lifecycle commands and health monitoring, see [Daemon Management](#7.2)
- For credential storage and API key management, see [Security and Credentials](#7.3)
- For migration guides from other frameworks, see [Migration from Other Frameworks](#7.4)

---

## System Architecture

OpenFang supports two deployment modes:

| Mode | Description | Use Case | Persistence |
|------|-------------|----------|-------------|
| **Daemon Mode** | HTTP API server with persistent kernel | Production, multi-client access, channel bridges | Agents persist across CLI invocations |
| **Single-Shot Mode** | In-process kernel for one command | Scripting, CI/CD, quick tasks | Agents destroyed when process exits |

The CLI automatically detects whether a daemon is running by checking for a PID file or using the `openfang status` command [docs/troubleshooting.md:36-40](). The API server handles 100+ REST/WS/SSE endpoints and facilitates real-time communication [CHANGELOG.md:96-97]().

**Sources:** [docs/troubleshooting.md:36-40](), [crates/openfang-api/Cargo.toml:1-6](), [CHANGELOG.md:96-97]()

---

## Configuration Hierarchy

OpenFang resolves configuration from multiple sources with a clear precedence order. The system supports structured configuration via `config.toml` and environment variables for secrets.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Env["Environment Variables"]
        ConfigFile["Main Configuration File"]
        DotEnv["Dotenv Secrets"]
        Defaults["System Defaults"]
    end

    subgraph "Code Entity Space"
        KernelConfig["struct KernelConfig<br/>(openfang_types::config)"]
        UserConfig["struct UserConfig<br/>(openfang_types::config)"]
        WebConfig["struct WebConfig<br/>(openfang_types::config)"]
        LlmConfig["struct LlmConfig<br/>(openfang_types::config)"]
    end

    Env -->|"OPENFANG_* overrides"| KernelConfig
    ConfigFile -->|"~/.openfang/config.toml"| KernelConfig
    DotEnv -->|"Loaded via resolve_api_key()"| LlmConfig
    Defaults -->|"#[serde(default)]"| KernelConfig
    
    KernelConfig --> UserConfig
    KernelConfig --> WebConfig
    KernelConfig --> LlmConfig
```

**Precedence (highest to lowest):**
1. **Environment variables** — Override everything (e.g. `OPENFANG_ALLOW_NO_AUTH=1` [CHANGELOG.md:14-14]()).
2. **`config.toml`** — Located at `~/.openfang/config.toml` [docs/configuration.md:31-35](). Every struct uses `#[serde(default)]`, making all fields optional [docs/configuration.md:41-41]().
3. **`~/.openfang/.env`** — Auto-loaded for API keys and secrets.
4. **Built-in defaults** — Fallback values provided by the `Default` trait implementations [docs/configuration.md:41-41]().

**Sources:** [docs/configuration.md:29-72](), [CHANGELOG.md:14-14]()

---

## Configuration Hot-Reload

The system supports hot-reloading for many components, including channel adapters and LLM provider settings, without requiring a full restart. Configuration hot-reload occurs via polling with a 30-second interval [CHANGELOG.md:105-105]().

| Hot-Reloadable | Restart Required |
|----------------|------------------|
| `channels` (Telegram, Discord, etc.) | `api_listen` address |
| `default_model` & `fallback_providers` | `data_dir` or `home_dir` |
| `web` search providers | `api_key` (Global Auth) |
| `users` (RBAC roles/bindings) | `network_enabled` (P2P) |

**Sources:** [docs/configuration.md:39-45](), [CHANGELOG.md:105-105]()

---

## Initialization Workflow

The `openfang init` command creates the workspace structure. It establishes the `home_dir` (default `~/.openfang`), `data_dir` for SQLite persistence, and installs 30 bundled agent templates [docs/configuration.md:83-84](), [crates/openfang-cli/src/bundled_agents.rs:121-134]().

```mermaid
graph TB
    Start["openfang init"]
    CreateDirs["Create Directories<br/>~/.openfang/{data,agents}"]
    InstallAgents["fn install_bundled_agents()<br/>(openfang_cli::bundled_agents)"]
    DetectKeys["Scan Env for API Keys<br/>(OPENAI, ANTHROPIC, etc.)"]
    WriteConfig["Write config.toml<br/>(Minimal or Full)"]
    
    Start --> CreateDirs
    CreateDirs --> InstallAgents
    InstallAgents --> DetectKeys
    DetectKeys --> WriteConfig
    WriteConfig --> Complete["Ready for 'openfang start'"]
```

**Sources:** [docs/troubleshooting.md:104-109](), [docs/configuration.md:48-72](), [crates/openfang-cli/src/bundled_agents.rs:121-134]()

---

## Daemon Lifecycle and Health

### Lifecycle Management
The daemon provides a heartbeat monitor to ensure 24/7 autonomous operation. It detects unresponsive agents and manages the transition between `reactive`, `continuous`, and `proactive` execution modes [CHANGELOG.md:45-45]().

### Health Monitoring
The API exposes health status via `/api/health`. Public requests receive a minimal status, while authenticated requests can access `/api/health/detail` [docs/troubleshooting.md:44-47](). Prometheus metrics are also available at `/api/metrics` [CHANGELOG.md:102-102]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Health["GET /api/health<br/>(openfang_api)"]
        Metrics["GET /api/metrics<br/>(openfang_api)"]
        Registry["struct AgentRegistry<br/>(openfang_kernel)"]
    end

    subgraph "Daemon States"
        Running["AgentState::Running"]
        Crashed["AgentState::Crashed"]
        Terminated["AgentState::Terminated"]
    end

    Health -->|"Queries"| Registry
    Metrics -->|"Aggregates"| Registry
```

**Sources:** [docs/troubleshooting.md:42-49](), [CHANGELOG.md:45-45](), [CHANGELOG.md:102-102]()

---

## Security and Credentials

OpenFang implements a three-tier credential resolution system. Secrets are **never stored in `config.toml`** directly; instead, they are resolved from environment variables defined in fields like `api_key_env` [docs/configuration.md:43-43]().

### Authentication and RBAC
- **Global Auth**: If `api_key` is set in the root config, all API calls require a Bearer token [docs/configuration.md:231-232]().
- **RBAC**: Users are defined with roles (`owner`, `admin`, `user`, `viewer`) and bound to specific channel IDs (e.g., Telegram UID) [docs/configuration.md:182-196]().
- **Dashboard Security**: Dashboard passwords use `Argon2id` hashing with random salts to prevent brute-force attacks [crates/openfang-api/src/session_auth.rs:58-80](). This replaced legacy SHA256 hashing [CHANGELOG.md:31-38]().
- **Session Tokens**: Dashboard sessions use HMAC-SHA256 signed tokens containing username and expiry [crates/openfang-api/src/session_auth.rs:1-18]().

**Sources:** [crates/openfang-api/src/session_auth.rs:1-80](), [docs/configuration.md:43-43](), [docs/configuration.md:182-196](), [CHANGELOG.md:31-38]()

---

## Deployment Strategies

### Local Development
Run with `RUST_LOG=debug` to see detailed kernel and driver logs [docs/troubleshooting.md:51-57](). Use `openfang doctor` to diagnose configuration, database, or dependency issues [docs/troubleshooting.md:22-34]().

### Production / Docker
For production, use the provided `docker-compose.yml`. Ensure `api_listen` is set to a reachable interface and mount the `openfang-data` volume for persistence [docker-compose.yml:5-26]().

**Sources:** [docs/troubleshooting.md:22-57](), [docker-compose.yml:5-26](), [docs/configuration.md:86-91]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [crates/openfang-api/Cargo.toml](crates/openfang-api/Cargo.toml)
- [crates/openfang-api/src/session_auth.rs](crates/openfang-api/src/session_auth.rs)
- [crates/openfang-channels/src/formatter.rs](crates/openfang-channels/src/formatter.rs)
- [crates/openfang-desktop/gen/schemas/linux-schema.json](crates/openfang-desktop/gen/schemas/linux-schema.json)
- [crates/openfang-kernel/src/config.rs](crates/openfang-kernel/src/config.rs)
- [crates/openfang-kernel/src/config_reload.rs](crates/openfang-kernel/src/config_reload.rs)
- [docs/configuration.md](docs/configuration.md)
- [docs/providers.md](docs/providers.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)

</details>



This page is the complete reference for all runtime configuration in OpenFang. It covers the `config.toml` schema, environment variables, the provider system, and the hot-reload mechanism that allows modifying system behavior without restarting the daemon.

---

## Configuration Sources and Precedence

OpenFang loads configuration using a multi-tier resolution strategy. The `openfang-types` crate defines the schema, while `openfang-kernel` handles orchestration and file resolution.

| Priority | Source | Description |
|----------|--------|-------------|
| 1 | Environment variables | Set in shell or loaded from `.env`. Overrides all other settings. |
| 2 | `config.toml` | The primary configuration file in `~/.openfang/config.toml` [docs/configuration.md:31-35](). |
| 3 | Included Files | Files listed in the `include` array of the root config [crates/openfang-kernel/src/config.rs:116-121](). |
| 4 | Internal Defaults | Hardcoded fallbacks defined via `#[serde(default)]` [docs/configuration.md:41-41](). |

### Config Includes
The system supports deep-merging multiple TOML files. The `include` field in `config.toml` allows splitting configuration across files (e.g., `channels.toml`, `providers.toml`). The root file always overrides included values [crates/openfang-kernel/src/config.rs:146-148](). For security, the loader rejects absolute paths, parent directory traversal (`..`), and circular references [crates/openfang-kernel/src/config.rs:151-165]().

### Secrets Management
Secrets are **never stored in `config.toml`** directly. Instead, fields like `api_key_env` or `bot_token_env` hold the **name** of an environment variable that contains the actual secret [docs/configuration.md:43-43](). This prevents accidental exposure in version control. Sensitive fields are automatically redacted in debug output and logs [docs/configuration.md:44-44]().

**Sources:** [crates/openfang-kernel/src/config.rs:18-110](), [docs/configuration.md:29-46]()

---

## `config.toml` Schema Reference

The configuration is deserialized into the `KernelConfig` struct. Below are the key functional sections.

### Core System Settings
These fields sit at the root of `config.toml`.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `home_dir` | Path | `~/.openfang` | Root for config and agents [docs/configuration.md:227-227](). |
| `data_dir` | Path | `~/.openfang/data` | Storage for SQLite and persistent data [docs/configuration.md:228-228](). |
| `log_level` | String | `"info"` | Log verbosity: `trace`, `debug`, `info`, `warn`, `error` [docs/configuration.md:229-229](). |
| `api_listen` | String | `127.0.0.1:50051` | Bind address for the HTTP/WS API server [docs/configuration.md:230-230](). |
| `api_key` | String | `""` | API Bearer token. If empty, non-loopback requests are blocked [CHANGELOG.md:14-14](). |
| `mode` | Enum | `"default"` | `stable`, `default`, or `dev` [docs/configuration.md:89-89](). |

### Web Search & Tools
The `[web]` section configures the search providers and fetching behavior.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `search_provider` | Enum | `"auto"` | `brave`, `tavily`, `perplexity`, `duck_duck_go`, or `auto` [docs/configuration.md:129-129](). |
| `cache_ttl_minutes`| u64 | `15` | TTL for web search results [docs/configuration.md:130-130](). |

**Auto-Selection Priority:** If `search_provider = "auto"`, the engine cascades through available providers based on configured environment keys (e.g., `TAVILY_API_KEY`, `BRAVE_API_KEY`) [docs/configuration.md:132-148]().

### RBAC and User Management
Users are defined in the `[[users]]` array for Role-Based Access Control.

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | User display name [docs/configuration.md:184-184](). |
| `role` | String | `owner`, `admin`, `user`, or `viewer` [docs/configuration.md:185-185](). |
| `channel_bindings`| Map | Maps platform IDs (e.g., Telegram ID `123456`) to this user [docs/configuration.md:187-190](). |
| `api_key_hash` | String | Argon2id hash for dashboard authentication [docs/configuration.md:186-186](). |

**Sources:** [docs/configuration.md:78-215](), [crates/openfang-api/src/session_auth.rs:58-68]()

---

## Environment Variable Reference

Environment variables are the primary method for providing secrets and overriding core paths.

### Core Platform Variables
| Variable | Description |
|----------|-------------|
| `OPENFANG_HOME` | Overrides the default home directory (`~/.openfang`) [.env.example:88-88](). |
| `OPENFANG_LISTEN` | Overrides the API server bind address [.env.example:82-82](). |
| `OPENFANG_API_KEY` | Sets the master API Bearer token [.env.example:85-85](). |
| `RUST_LOG` | Controls logging verbosity (e.g., `openfang=debug`) [.env.example:91-92](). |
| `OPENFANG_ALLOW_NO_AUTH` | Allows non-loopback requests without an API key (security risk) [CHANGELOG.md:14-14](). |

### LLM Provider Keys
| Variable | Provider |
|----------|----------|
| `ANTHROPIC_API_KEY` | Anthropic (Claude models) [docs/providers.md:51-51](). |
| `OPENAI_API_KEY` | OpenAI models [docs/providers.md:76-76](). |
| `GEMINI_API_KEY` | Google Gemini models [docs/providers.md:104-104](). |
| `DEEPSEEK_API_KEY` | DeepSeek models [docs/providers.md:131-131](). |
| `GROQ_API_KEY` | Groq models [docs/providers.md:155-155](). |
| `OPENROUTER_API_KEY` | OpenRouter gateway [docs/providers.md:183-183](). |

**Sources:** [.env.example:1-93](), [docs/providers.md:27-35](), [CHANGELOG.md:14-14]()

---

## Hot-Reload Implementation

OpenFang uses a diffing engine in `openfang-kernel` to detect changes to `config.toml` via polling (default 30 seconds) [CHANGELOG.md:105-105](). The system categorizes changes into `hot_actions` (applied immediately) or `restart_required` (requires process restart) [crates/openfang-kernel/src/config_reload.rs:60-69]().

**Diagram: Config Reload Data Flow**

```mermaid
graph TD
    "Config_Watcher"["config_reload.rs [ConfigWatcher]"] -- "Polling" --> "load_config"["load_config() [crates/openfang-kernel/src/config.rs]"]
    "load_config" -- "New KernelConfig" --> "diff_engine"["build_reload_plan()"]
    "Active_Config"["Active KernelConfig"] -- "Old Config" --> "diff_engine"
    
    subgraph "Reload Engine [crates/openfang-kernel/src/config_reload.rs]"
        "diff_engine" -- "Produces" --> "ReloadPlan"["ReloadPlan { hot_actions, restart_required }"]
    end

    "ReloadPlan" -- "hot_actions" --> "dispatch"["Action Dispatcher"]
    "dispatch" -- "ReloadChannels" --> "ChannelBridge"["openfang-channels"]
    "dispatch" -- "UpdateDefaultModel" --> "Registry"["openfang-kernel/registry.rs"]
    "ReloadPlan" -- "restart_required=true" --> "Restart"["Graceful Shutdown & Restart Notification"]
```

**Hot-Reload Capability Matrix**
| Hot-Reload Safe (`hot_actions`) | Restart Required (`restart_required`) |
|---------------------------------|----------------------------------------|
| `channels` [crates/openfang-kernel/src/config_reload.rs:196-198]() | `api_listen` [crates/openfang-kernel/src/config_reload.rs:133-140]() |
| `default_model` [crates/openfang-kernel/src/config_reload.rs:167-169]() | `api_key` [crates/openfang-kernel/src/config_reload.rs:141-144]() |
| `fallback_providers` [crates/openfang-kernel/src/config_reload.rs:43-43]() | `network_enabled` [crates/openfang-kernel/src/config_reload.rs:146-150]() |
| `mcp_servers` [crates/openfang-kernel/src/config_reload.rs:38-39]() | `memory` (SQLite/Vector) [crates/openfang-kernel/src/config_reload.rs:159-164]() |
| `web` (Search/Fetch) [crates/openfang-kernel/src/config_reload.rs:26-27]() | `home_dir` / `data_dir` [crates/openfang-kernel/src/config_reload.rs:172-185]() |

**Sources:** [crates/openfang-kernel/src/config_reload.rs:1-210](), [CHANGELOG.md:105-105]()

---

## Channel Formatting and Overrides

Each channel (Telegram, Slack, etc.) uses specific formatters to ensure Markdown responses from agents are rendered correctly on the target platform.

### Output Formatting
The `formatter.rs` module handles the translation of Markdown into platform-specific markup [crates/openfang-channels/src/formatter.rs:1-18]().
- **`TelegramHtml`**: Converts Markdown to a subset of HTML tags (`<b>`, `<i>`, `<code>`, `<pre>`, `<a>`, `<blockquote>`) [crates/openfang-channels/src/formatter.rs:29-32]().
- **`SlackMrkdwn`**: Converts links to `<url|text>` and bold to `*text*` [crates/openfang-channels/src/formatter.rs:15-15]().
- **`PlainText`**: Strips all formatting for basic SMS or CLI output [crates/openfang-channels/src/formatter.rs:16-16]().

**Diagram: Configuration to Runtime Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space (config.toml)"
        "log_level"
        "output_format"
        "api_key_hash"
        "bot_token_env"
    end

    subgraph "Code Entity Space"
        "log_level" --> "RUST_LOG [crates/openfang-kernel/src/config.rs]"
        "output_format" --> "format_for_channel() [crates/openfang-channels/src/formatter.rs]"
        "api_key_hash" --> "verify_password() [crates/openfang-api/src/session_auth.rs]"
        "bot_token_env" --> "std::env::var() [docs/configuration.md]"
    end
```

**Sources:** [crates/openfang-channels/src/formatter.rs:1-18](), [crates/openfang-api/src/session_auth.rs:71-80](), [docs/configuration.md:43-43]()

---

## Directory Layout (`OPENFANG_HOME`)

By default, the system initializes in `~/.openfang` [docs/configuration.md:34-34]().

| Path | Description |
|------|-------------|
| `config.toml` | Main configuration file. |
| `agents/` | Subdirectories for each agent containing `agent.toml` manifests. |
| `data/openfang.db` | Primary SQLite database for history, memory, and sessions [docs/configuration.md:114-114](). |
| `data/logs/` | Runtime log files (verbosity controlled by `log_level`) [docs/configuration.md:229-229](). |

**Sources:** [docs/configuration.md:31-37](), [docs/configuration.md:227-235]()

---

# Page: Daemon Management

# Daemon Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [crates/openfang-api/src/middleware.rs](crates/openfang-api/src/middleware.rs)
- [crates/openfang-api/src/server.rs](crates/openfang-api/src/server.rs)
- [crates/openfang-api/src/ws.rs](crates/openfang-api/src/ws.rs)
- [crates/openfang-api/tests/api_integration_test.rs](crates/openfang-api/tests/api_integration_test.rs)
- [crates/openfang-channels/src/nextcloud.rs](crates/openfang-channels/src/nextcloud.rs)
- [crates/openfang-cli/src/bundled_agents.rs](crates/openfang-cli/src/bundled_agents.rs)
- [crates/openfang-cli/src/main.rs](crates/openfang-cli/src/main.rs)
- [crates/openfang-kernel/Cargo.toml](crates/openfang-kernel/Cargo.toml)
- [docker-compose.yml](docker-compose.yml)
- [flake.nix](flake.nix)
- [openfang.toml.example](openfang.toml.example)

</details>



This page covers the lifecycle management of the OpenFang daemon process, including startup, shutdown, health monitoring, and discovery mechanisms. The daemon is the persistent server process that runs the `OpenFangKernel` and exposes the HTTP/WebSocket API.

---

## Daemon Lifecycle Overview

The OpenFang daemon operates as a long-running background process that hosts the kernel and HTTP API server. The CLI communicates with the daemon via HTTP, while a `daemon.json` file enables process discovery.

### Daemon States

```mermaid
stateDiagram-v2
    [*] --> NotRunning: "Initial state"
    NotRunning --> Starting: "openfang start"
    Starting --> Running: "Kernel boot success"
    Starting --> NotRunning: "Boot failure"
    Running --> ShuttingDown: "openfang stop / SIGTERM / Ctrl+C"
    Running --> NotRunning: "Force kill (SIGKILL)"
    ShuttingDown --> NotRunning: "Graceful shutdown complete"
    
    state Running {
        [*] --> Serving
        Serving --> Reloading: "config.toml modified"
        Reloading --> Serving: "Hot-reload complete"
    }
    
    note right of Starting
        1. Boot OpenFangKernel
        2. Write daemon.json
        3. Bind TCP socket
        4. Start API server
        5. Start channel bridges
        6. Start background agents
    end note
    
    note right of ShuttingDown
        1. Stop accepting requests
        2. Drain in-flight requests
        3. Stop channel bridges
        4. Shutdown kernel
        5. Remove daemon.json
    end note
```

Sources: `[crates/openfang-api/src/server.rs:30-105]()`, `[crates/openfang-api/src/server.rs:131-180]()`

---

## Starting the Daemon

### Command-Line Interface

The daemon is typically started using the CLI:
```bash
openfang start
```
This command initializes the environment and launches the kernel. If the `--yolo` flag is provided, the kernel is configured to auto-approve all tool calls [crates/openfang-cli/src/main.rs:116-120]().

### Startup Sequence

```mermaid
sequenceDiagram
    participant CLI as "openfang_cli::main"
    participant Kernel as "openfang_kernel::OpenFangKernel"
    participant Server as "openfang_api::server::run_daemon"
    participant FS as "Filesystem (~/.openfang)"
    participant OS as "OS (TCP Stack)"
    
    CLI->>Kernel: "boot_with_config(config)"
    Kernel-->>CLI: "Result<OpenFangKernel>"
    
    CLI->>Server: "run_daemon(kernel, listen_addr, daemon_info_path)"
    
    Server->>Kernel: "set_self_handle()"
    Server->>Kernel: "start_background_agents()"
    
    Server->>Server: "build_router(kernel, addr)"
    
    Server->>FS: "Check daemon.json exists"
    alt "Stale PID file"
        Server->>FS: "remove daemon.json"
    end
    
    Server->>FS: "write daemon.json (pid, addr, version)"
    
    Server->>OS: "bind(addr)"
    
    Server->>Server: "axum::serve(listener, app)"
    Server->>Server: "with_graceful_shutdown(shutdown_signal)"
    
    Note over Server: "Daemon running, blocking until shutdown signal"
```

Sources: `[crates/openfang-api/src/server.rs:37-105]()`, `[crates/openfang-api/src/server.rs:131-180]()`, `[crates/openfang-cli/src/main.rs:116-120]()`

---

## Daemon Discovery

### daemon.json File

The daemon writes metadata to `~/.openfang/daemon.json` so that the CLI and TUI can find the active instance. This is essential for commands like `openfang status` or `openfang stop` to target the correct process [crates/openfang-api/src/server.rs:20-28]().

**DaemonInfo Structure** ([crates/openfang-api/src/server.rs:21-28]()):
| Field | Type | Description |
|-------|------|-------------|
| `pid` | `u32` | Process ID of the running daemon |
| `listen_addr` | `String` | Socket address (e.g., `127.0.0.1:4200`) |
| `started_at` | `String` | RFC3339 timestamp of startup |
| `version` | `String` | OpenFang crate version |
| `platform` | `String` | OS platform identifier |

Sources: `[crates/openfang-api/src/server.rs:21-28]()`

---

## Stopping the Daemon

### Graceful Shutdown

The daemon supports multiple shutdown mechanisms including OS signals and API commands. The CLI `stop` command sends a request to the daemon's shutdown endpoint [crates/openfang-cli/src/main.rs:122]().

**Shutdown Signal Handling**:

```mermaid
sequenceDiagram
    participant OS as "OS / API Client"
    participant Server as "openfang_api::server"
    participant Notify as "shutdown_notify (tokio::sync::Notify)"
    participant Bridge as "openfang_api::channel_bridge"
    participant Kernel as "openfang_kernel::OpenFangKernel"
    
    OS->>Server: "SIGINT / SIGTERM / POST /api/shutdown"
    Server->>Notify: "notify_waiters()"
    
    Note over Server: "Shutdown sequence starts"
    
    Server->>Bridge: "bridge_manager.shutdown()"
    Server->>Kernel: "kernel.shutdown()"
    Server->>Server: "Remove daemon.json"
    Server->>Server: "Exit process"
```

Sources: `[crates/openfang-api/src/server.rs:49-51]()`, `[crates/openfang-api/src/server.rs:168-170]()`, `[crates/openfang-api/tests/api_integration_test.rs:124]()`

---

## Health Monitoring

### Health Check Endpoints

The daemon exposes health endpoints used by the `openfang doctor` command and external monitoring tools.

| Endpoint | Auth Required | Response |
|----------|---------------|----------|
| `/api/health` | No | `{"status":"ok"}` [crates/openfang-api/src/server.rs:168]() |
| `/api/status` | No | Basic kernel and uptime status [crates/openfang-api/src/server.rs:170]() |
| `/api/metrics` | No | Prometheus-compatible metrics [crates/openfang-api/src/server.rs:165]() |

### Connection Management

To prevent resource exhaustion, the daemon tracks WebSocket connections per IP address, limiting them to `MAX_WS_PER_IP` (5) [crates/openfang-api/src/ws.rs:38](). It also implements an idle timeout of 30 minutes for WebSocket sessions [crates/openfang-api/src/ws.rs:41]().

Sources: `[crates/openfang-api/src/server.rs:165-170]()`, `[crates/openfang-api/src/ws.rs:36-42]()`

---

## Configuration and Security

### Router Construction

The `build_router()` function is the central assembly point for the daemon's API, including middleware and route registration [crates/openfang-api/src/server.rs:37-40]().

**Security Middleware**:
1. **CORS**: Dynamically configures `CorsLayer`. If no `api_key` is set, it restricts origins to localhost variants to prevent cross-origin attacks [crates/openfang-api/src/server.rs:59-80]().
2. **Authentication**: Implements a "fail-closed" policy. If `api_key` is empty, non-loopback requests are rejected unless `OPENFANG_ALLOW_NO_AUTH=1` is set [crates/openfang-api/src/middleware.rs:62-68]().
3. **Constant-Time Comparison**: WebSocket upgrades use constant-time string comparison to prevent timing attacks on API keys [crates/openfang-api/src/ws.rs:170-177]().

**AppState Structure** ([crates/openfang-api/src/server.rs:45-55]()):
| Field | Type | Purpose |
|-------|------|---------|
| `kernel` | `Arc<OpenFangKernel>` | Core system orchestration |
| `bridge_manager` | `Mutex<Option<Bridge>>` | Manages external channel lifecycle |
| `shutdown_notify` | `Arc<Notify>` | Signal for graceful shutdown |
| `provider_probe_cache`| `ProbeCache` | Health status of LLM providers |

Sources: `[crates/openfang-api/src/server.rs:37-129]()`, `[crates/openfang-api/src/middleware.rs:48-71]()`, `[crates/openfang-api/src/ws.rs:170-177]()`

---

# Page: Security and Credentials

# Security and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/middleware.rs](crates/openfang-api/src/middleware.rs)
- [crates/openfang-api/src/server.rs](crates/openfang-api/src/server.rs)
- [crates/openfang-api/src/ws.rs](crates/openfang-api/src/ws.rs)
- [crates/openfang-api/tests/api_integration_test.rs](crates/openfang-api/tests/api_integration_test.rs)
- [crates/openfang-extensions/integrations/notion.toml](crates/openfang-extensions/integrations/notion.toml)
- [crates/openfang-extensions/src/credentials.rs](crates/openfang-extensions/src/credentials.rs)
- [crates/openfang-extensions/src/installer.rs](crates/openfang-extensions/src/installer.rs)
- [crates/openfang-extensions/src/oauth.rs](crates/openfang-extensions/src/oauth.rs)

</details>



This page documents OpenFang's security mechanisms and credential management system. It covers the three-tier credential resolution strategy, the encrypted vault system for storing API keys, OAuth2 PKCE flows, and authentication modes for the API server.

OpenFang implements a layered security model with multiple credential storage options, flexible authentication modes, and defense-in-depth mechanisms.

---

## Three-Tier Credential Resolution

OpenFang resolves credentials using a prioritized hierarchy. The `CredentialResolver` struct manages this logic, attempting to find a secret across multiple sources before failing. This is used extensively during integration installation and agent execution to inject necessary secrets like `NOTION_TOKEN` or `OPENAI_API_KEY`.

### Resolution Order

| Priority | Source | Implementation | Use Case |
|----------|--------|----------------|----------|
| 1 | **Encrypted Vault** | `CredentialVault` | Secure storage in `~/.openfang/vault.enc` |
| 2 | **Dotenv File** | `~/.openfang/.env` | Local development, legacy compatibility |
| 3 | **Environment** | `std::env::var` | Container deployments, CI/CD pipelines |
| 4 | **Interactive** | `prompt_secret` | CLI only, as a last resort |

### Credential Resolution Logic

```mermaid
graph TD
    subgraph "openfang-extensions [Code Entity Space]"
        CR["CredentialResolver::resolve(key)"]
        CV["CredentialVault::get(key)"]
        DE["load_dotenv(path)"]
        PS["prompt_secret(key)"]
    end

    Start["Request Key"] --> CR
    CR -->|1| CV
    CV -->|Found| Success["Return Zeroizing String"]
    CV -->|Not Found/Locked| CR_Env["dotenv HashMap"]
    CR_Env -->|2| FoundInMap{"In Map?"}
    FoundInMap -->|Yes| Success
    FoundInMap -->|No| ProcessEnv["std::env::var"]
    ProcessEnv -->|3| FoundInEnv{"In Env?"}
    FoundInEnv -->|Yes| Success
    FoundInEnv -->|No| Inter{"interactive == true?"}
    Inter -->|4| PS
    PS --> Success
```
**Sources:** [crates/openfang-extensions/src/credentials.rs:17-80](), [crates/openfang-extensions/src/credentials.rs:149-174](), [crates/openfang-extensions/src/installer.rs:61-75]()

---

## Vault System

The `CredentialVault` provides encrypted storage for sensitive secrets. Unlike a plain `.env` file, the vault requires a master key to unlock. Secrets are stored in `~/.openfang/vault.enc`.

### Master Key Management
The system attempts to manage the master key automatically to balance security and usability:
1. **OS Keyring**: On supported platforms, the key is stored in the system keychain.
2. **Environment Variable**: For headless or CI environments, the `OPENFANG_VAULT_KEY` variable can be used.
3. **Manual Backup**: If the keyring is unavailable, the CLI prompts the user to save the generated key manually.

### Encryption Details
- **Algorithm**: AES-256-GCM is used for authenticated encryption.
- **Memory Security**: Secrets are wrapped in `Zeroizing<String>` to ensure memory is scrubbed immediately after use, preventing secrets from lingering in swap or core dumps.

### Vault Data Flow

```mermaid
sequenceDiagram
    participant CLI as "openfang-cli"
    participant CV as "CredentialVault"
    participant Resolver as "CredentialResolver"
    participant Disk as "vault.enc"

    CLI->>Resolver: store_in_vault(key, val)
    Resolver->>CV: set(key, Zeroizing string)
    CV->>CV: Encrypt with AES-256-GCM
    CV->>Disk: Write encrypted JSON
    
    Note over CLI, Disk: Retrieval Flow
    
    Resolver->>CV: get(key)
    CV->>CV: Decrypt in memory
    CV-->>Resolver: Some(Zeroizing string)
```
**Sources:** [crates/openfang-extensions/src/credentials.rs:9-15](), [crates/openfang-extensions/src/credentials.rs:119-128](), [crates/openfang-extensions/src/installer.rs:53-59]()

---

## OAuth2 PKCE Flows

OpenFang supports OAuth2 with Proof Key for Code Exchange (PKCE) for integrations like Google, GitHub, and Slack. This allows the system to securely obtain tokens without requiring a `client_secret` to be embedded in the binary or shared publicly.

### PKCE Implementation
1. **Local Server**: The system starts a temporary HTTP server on `127.0.0.1:0` (random port) to listen for the callback [crates/openfang-extensions/src/oauth.rs:133-140]().
2. **Code Challenge**: It generates a cryptographically random `code_verifier` and a SHA-256 `code_challenge` [crates/openfang-extensions/src/oauth.rs:93-107]().
3. **Browser Interaction**: The system opens the default browser to the provider's auth page with the challenge and state [crates/openfang-extensions/src/oauth.rs:146-161]().
4. **Token Exchange**: Upon receiving the callback on `/callback`, the `code` is exchanged for `OAuthTokens` (access and refresh tokens), which are then stored as `Zeroizing<String>` [crates/openfang-extensions/src/oauth.rs:54-84](), [crates/openfang-extensions/src/oauth.rs:188-195]().

**Sources:** [crates/openfang-extensions/src/oauth.rs:128-161](), [crates/openfang-extensions/src/oauth.rs:17-51]()

---

## API Authentication and Middleware

The API server enforces security through a `middleware` pipeline. If an `api_key` is configured, the server defaults to a "fail-closed" state for non-loopback traffic.

### Authentication Logic (`auth` middleware)
The `auth` function in `middleware.rs` evaluates requests based on origin and credentials:

1. **Loopback Exception**: Requests from `127.0.0.1` or `::1` are permitted without an API key if none is configured, enabling zero-config local use [crates/openfang-api/src/middleware.rs:79-83]().
2. **Fail-Closed**: If an `api_key` is configured but not provided, or if no key is configured and the request is non-loopback, the request is rejected with `401 Unauthorized` [crates/openfang-api/src/middleware.rs:155-169]().
3. **Opt-out**: Setting `OPENFANG_ALLOW_NO_AUTH=1` explicitly allows unauthenticated non-loopback traffic [crates/openfang-api/src/middleware.rs:156-157]().

### Credential Extraction
The middleware checks for the `api_key` in:
- **Authorization Header**: `Bearer <token>` (constant-time comparison) [crates/openfang-api/src/middleware.rs:173-185]().
- **X-API-Key Header**: Fallback header [crates/openfang-api/src/middleware.rs:187-191]().
- **WebSocket/SSE**: For browser clients, the `?token=` query parameter is supported [crates/openfang-api/src/ws.rs:186-191]().

### Constant-Time Comparison
To prevent timing attacks, the server uses the `subtle` crate for `ConstantTimeEq` when comparing provided tokens against the configured `api_key` [crates/openfang-api/src/ws.rs:171-177]().

**Sources:** [crates/openfang-api/src/middleware.rs:71-170](), [crates/openfang-api/src/ws.rs:152-197](), [crates/openfang-api/src/server.rs:117-155]()

---

## Public Endpoints
A variety of `GET` endpoints are public to allow the SPA dashboard to render metadata and status before the user authenticates.

| Category | Endpoints |
|----------|-----------|
| **System** | `/api/health`, `/api/status`, `/api/version`, `/api/metrics` |
| **Metadata** | `/api/models`, `/api/providers`, `/api/hands`, `/api/skills` |
| **Dashboard** | `/`, `/logo.png`, `/favicon.ico`, `/manifest.json` |
| **Auth** | `/api/auth/login`, `/api/auth/logout`, `/api/auth/check` |

**Sources:** [crates/openfang-api/src/middleware.rs:98-140](), [crates/openfang-api/src/server.rs:158-175]()

---

## Infrastructure Security

### Connection Tracking
The WebSocket system implements a global connection tracker `ws_tracker` using a `DashMap` to limit concurrent connections to `MAX_WS_PER_IP = 5`. This prevents resource exhaustion from a single client [crates/openfang-api/src/ws.rs:38-130]().

### Request Logging and Auditing
The `request_logging` middleware injects a unique `x-request-id` (UUID v4) into every request and response. It logs the method, path, status code, and latency in milliseconds [crates/openfang-api/src/middleware.rs:18-44]().

### CORS Policy
- **No Auth Mode**: CORS is restricted to `localhost` and common development ports (3000, 8080) [crates/openfang-api/src/server.rs:59-80]().
- **Auth Mode**: CORS is restricted to known dashboard origins. Permissive CORS is explicitly avoided to prevent cross-origin attacks [crates/openfang-api/src/server.rs:82-105]().

**Sources:** [crates/openfang-api/src/middleware.rs:1-44](), [crates/openfang-api/src/ws.rs:95-130](), [crates/openfang-api/src/server.rs:57-105]()

---

# Page: Migration from Other Frameworks

# Migration from Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/langchain-code-reviewer/.gitignore](agents/langchain-code-reviewer/.gitignore)
- [agents/langchain-code-reviewer/agent.py](agents/langchain-code-reviewer/agent.py)
- [agents/langchain-code-reviewer/config.example.toml](agents/langchain-code-reviewer/config.example.toml)
- [agents/langchain-code-reviewer/requirements.txt](agents/langchain-code-reviewer/requirements.txt)
- [agents/langchain-code-reviewer/server.py](agents/langchain-code-reviewer/server.py)
- [agents/langchain-code-reviewer/workflow.json](agents/langchain-code-reviewer/workflow.json)
- [crates/openfang-migrate/src/openclaw.rs](crates/openfang-migrate/src/openclaw.rs)
- [crates/openfang-migrate/tests/provider_json5_agents.rs](crates/openfang-migrate/tests/provider_json5_agents.rs)
- [crates/openfang-migrate/tests/provider_json5_default_model.rs](crates/openfang-migrate/tests/provider_json5_default_model.rs)
- [crates/openfang-migrate/tests/provider_json5_provider_catalog.rs](crates/openfang-migrate/tests/provider_json5_provider_catalog.rs)
- [crates/openfang-migrate/tests/provider_legacy_yaml.rs](crates/openfang-migrate/tests/provider_legacy_yaml.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)

</details>



This document describes how to migrate agents, configurations, and data from other AI agent frameworks to OpenFang. The migration system automates the conversion of agent definitions, credentials, and historical data to OpenFang's format, with a specific focus on high-fidelity migration from **OpenClaw**, as well as integration patterns for **LangChain** and **AutoGPT**.

---

## Overview

OpenFang provides migration tooling through the `openfang-migrate` crate and the CLI command `openfang migrate`. The migration system supports three source frameworks:

- **OpenClaw** — Direct predecessor to OpenFang. Supports migration from both legacy YAML-based workspaces and modern JSON5-based single-file configurations [crates/openfang-migrate/src/openclaw.rs:1-22]().
- **LangChain** — Python-based agent framework. Migration is handled via the **A2A (Agent-to-Agent)** protocol, allowing existing LangChain agents to be registered as external tools within OpenFang workflows [agents/langchain-code-reviewer/server.py:4-15]().
- **AutoGPT** — Autonomous agent framework, with task list migration support.

The migration engine handles complex provider mapping, ensuring that legacy model references (e.g., `qwencode/glm-5`) are correctly mapped to OpenFang's internal provider IDs (e.g., `qwen`) and appropriate environment variables (e.g., `DASHSCOPE_API_KEY`) [crates/openfang-migrate/tests/provider_json5_agents.rs:60-67]().

**Sources:** [crates/openfang-migrate/src/openclaw.rs:1-22](), [agents/langchain-code-reviewer/server.py:4-15](), [crates/openfang-migrate/tests/provider_json5_agents.rs:60-67]()

---

## Migration Command

### Basic Usage

```bash
# Migrate from OpenClaw (auto-detects ~/.openclaw or openclaw.json)
openfang migrate --from openclaw

# Migrate from a specific directory
openfang migrate --from openclaw --source-dir ./legacy-data

# Dry run to preview changes without writing to disk
openfang migrate --from openclaw --dry-run
```

### Internal Data Flow

The following diagram bridges the CLI user space to the migration engine's internal representation.

**Migration Logic Mapping**

```mermaid
graph TD
    subgraph "CLI Space (openfang-cli)"
        CLI["main.rs: cmd_migrate()"]
        MArgs["MigrateArgs struct"]
    end

    subgraph "Migration Engine (openfang-migrate)"
        MOptions["MigrateOptions struct"]
        MRunner["run_migration()"]
        OC_Parser["openclaw.rs: migrate()"]
        Report["MigrationReport"]
    end

    subgraph "Data Transformation"
        OC_Root["OpenClawRoot (JSON5)"]
        AgentEntry["OpenClawAgentEntry"]
        ModelMap["Provider Mapping Logic"]
    end

    CLI -->|"parses"| MArgs
    MArgs -->|"constructs"| MOptions
    MOptions --> MRunner
    MRunner --> OC_Parser
    OC_Parser -->|"deserializes"| OC_Root
    OC_Root -->|"iterates"| AgentEntry
    AgentEntry -->|"resolves"| ModelMap
    ModelMap -->|"generates"| Report
```

**Sources:** [crates/openfang-migrate/src/openclaw.rs:37-48](), [crates/openfang-migrate/src/openclaw.rs:107-115]()

---

## OpenClaw Migration Details

OpenClaw installations typically use a single JSON5 configuration file (`openclaw.json`) that contains global settings, agents, channels, and tools [crates/openfang-migrate/src/openclaw.rs:3-5]().

### Provider and Model Mapping

OpenFang performs intelligent aliasing for LLM providers during migration to ensure compatibility with its `LlmDriver` system.

| Legacy Provider | OpenFang Provider | API Key Env Var |
|-----------------|-------------------|-----------------|
| `qwencode`      | `qwen`            | `DASHSCOPE_API_KEY` |
| `kimicode`      | `moonshot`        | `MOONSHOT_API_KEY` |
| `copilot`       | `github-copilot`  | `GITHUB_TOKEN` |
| `lmstudio`      | `lmstudio`        | `LMSTUDIO_API_KEY` |
| `vllm`          | `vllm`            | `VLLM_API_KEY` |

**Sources:** [crates/openfang-migrate/tests/provider_json5_agents.rs:76-80](), [crates/openfang-migrate/tests/provider_json5_default_model.rs:52-65](), [crates/openfang-migrate/tests/provider_legacy_yaml.rs:89-106]()

### Workspace Conversion

The migration engine maps the OpenClaw structure to the OpenFang workspace:

```mermaid
graph LR
    subgraph "Source: OpenClaw (~/.openclaw/)"
        OC_JSON["openclaw.json"]
        OC_Sess["sessions/*.jsonl"]
        OC_Mem["memory/*.md"]
    end

    subgraph "Target: OpenFang (~/.openfang/)"
        OF_Cfg["config.toml"]
        OF_Agent["agents/{id}/agent.toml"]
        OF_DB["data/openfang.db"]
    end

    OC_JSON -->|"Global Config"| OF_Cfg
    OC_JSON -->|"Agent List"| OF_Agent
    OC_Sess -->|"Conversation Logs"| OF_DB
    OC_Mem -->|"Agent Memory"| OF_DB
```

**Sources:** [crates/openfang-migrate/src/openclaw.rs:7-21](), [crates/openfang-migrate/tests/provider_json5_provider_catalog.rs:38-43]()

### Skill Compatibility Layer

OpenFang maintains a native compatibility layer for OpenClaw skills. It supports both Node.js/TypeScript modules and `SKILL.md` prompt-only skills [crates/openfang-skills/src/openclaw_compat.rs:1-7]().

- **Prompt-Only Skills**: OpenFang parses the YAML frontmatter and Markdown body of legacy `SKILL.md` files, converting them into a `SkillManifest` [crates/openfang-skills/src/openclaw_compat.rs:134-168]().
- **Node.js Runtime**: OpenClaw Node.js skills are executed via a subprocess using the `execute_node` function, which isolates the environment to prevent secret leakage [crates/openfang-skills/src/loader.rs:159-216]().
- **Bundled Skills**: OpenFang ships with 60+ bundled skills (e.g., `github`, `docker`, `searxng`) that were originally authored in the OpenClaw format [crates/openfang-skills/src/bundled.rs:1-184]().

**Sources:** [crates/openfang-skills/src/openclaw_compat.rs:1-168](), [crates/openfang-skills/src/loader.rs:159-216](), [crates/openfang-skills/src/bundled.rs:1-184]()

---

## LangChain Migration via A2A

Instead of a static file conversion, LangChain agents are migrated by wrapping them in an **A2A-compatible FastAPI server**. This allows OpenFang to call the LangChain logic as a remote "External Agent" [agents/langchain-code-reviewer/server.py:4-15]().

### Integration Architecture

The following diagram shows how a LangChain agent (e.g., `CodeReviewAgent`) is bridged into the OpenFang system.

**LangChain to OpenFang Bridge**

```mermaid
graph TD
    subgraph "LangChain Side (Python)"
        LC_Agent["agent.py: CodeReviewAgent"]
        LC_Chain["self.chain = prompt | llm | parser"]
        A2A_Srv["server.py: FastAPI App"]
        Card["/.well-known/agent.json"]
    end

    subgraph "OpenFang Side (Rust)"
        WF["workflow.json: steps"]
        A2A_Proxy["Agent: a2a-proxy"]
        Tool["a2a_send tool"]
    end

    A2A_Srv -->|"exposes"| Card
    WF -->|"calls"| A2A_Proxy
    A2A_Proxy -->|"invokes"| Tool
    Tool -->|"POST /a2a"| A2A_Srv
    A2A_Srv -->|"triggers"| LC_Agent
    LC_Agent -->|"executes"| LC_Chain
```

### Migration Steps for LangChain

1.  **Define Agent Logic**: Implement your LangChain logic in a standard class [agents/langchain-code-reviewer/agent.py:163-172]().
2.  **Expose A2A Endpoints**: Use `fastapi` to implement `tasks/send` and `tasks/get` methods following the A2A JSON-RPC specification [agents/langchain-code-reviewer/server.py:98-120]().
3.  **Register in OpenFang**: Add the external agent to your `config.toml` under the `[a2a]` section [agents/langchain-code-reviewer/config.example.toml:8-11]().
4.  **Use in Workflows**: Reference the agent in an OpenFang workflow using the `a2a-proxy` [agents/langchain-code-reviewer/workflow.json:6-14]().

**Sources:** [agents/langchain-code-reviewer/agent.py:163-172](), [agents/langchain-code-reviewer/server.py:98-120](), [agents/langchain-code-reviewer/workflow.json:6-14]()

---

## Migration Report and Validation

Every migration run generates a `MigrationReport` [crates/openfang-migrate/src/openclaw.rs:24]().

### Post-Migration Verification

After running the migration, verify the configuration:

1.  **Check Default Model**: Ensure `config.toml` has the correct `[default_model]` table and mapped `api_key_env` [crates/openfang-migrate/tests/provider_json5_default_model.rs:34-38]().
2.  **Verify Agent Definitions**: Check `agents/{id}/agent.toml` for correct `model` and `fallback_models` configurations [crates/openfang-migrate/tests/provider_json5_agents.rs:55-72]().
3.  **Validate Custom Providers**: If you used custom provider catalogs in OpenClaw, ensure `base_url` and driver hints (e.g., `anthropic`) were preserved [crates/openfang-migrate/tests/provider_json5_provider_catalog.rs:122-133]().

**Sources:** [crates/openfang-migrate/src/openclaw.rs:24](), [crates/openfang-migrate/tests/provider_json5_default_model.rs:34-38](), [crates/openfang-migrate/tests/provider_json5_provider_catalog.rs:122-133]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the OpenFang development workflow for contributors. It covers the workspace architecture, build system, testing strategy, and common development patterns. OpenFang is organized as a Cargo workspace with 14 crates organized into logical layers [CONTRIBUTING.md:130-148]().

---

## Workspace Architecture

The workspace uses a unified versioning strategy with a minimum Rust version of `1.75` [CONTRIBUTING.md:23]().

**Workspace Crate Organization**

```mermaid
graph TB
    subgraph "Foundation Layer"
        TYPES["openfang-types<br/>AgentManifest, KernelConfig<br/>ModelCatalog"]
        MEMORY["openfang-memory<br/>MemorySubstrate<br/>SQLite + Vector Embeddings"]
    end
    
    subgraph "Core Logic Layer"
        KERNEL["openfang-kernel<br/>OpenFangKernel<br/>Workflow Engine, RBAC"]
        RUNTIME["openfang-runtime<br/>AgentLoop, ToolRunner<br/>LlmDriver trait"]
        WIRE["openfang-wire<br/>OpenFangProtocol<br/>HMAC-SHA256 Mutual Auth"]
    end
    
    subgraph "Integration Layer"
        CHANNELS["openfang-channels<br/>ChannelAdapter trait<br/>40+ implementations"]
        SKILLS["openfang-skills<br/>SkillRegistry<br/>FangHub marketplace"]
        HANDS["openfang-hands<br/>HandRegistry<br/>Autonomous packages"]
        EXTENSIONS["openfang-extensions<br/>Credential Vault<br/>MCP server manager"]
    end
    
    subgraph "Interface Layer"
        API["openfang-api<br/>Axum 0.8 Server<br/>76+ endpoints"]
        CLI["openfang-cli<br/>Clap CLI<br/>50+ subcommands"]
        DESKTOP["openfang-desktop<br/>Tauri 2.0 wrapper"]
    end
    
    subgraph "Utilities"
        MIGRATE["openfang-migrate<br/>OpenClaw detection<br/>Migration wizard"]
        XTASK["xtask<br/>Build automation"]
    end
    
    TYPES --> KERNEL
    TYPES --> RUNTIME
    MEMORY --> KERNEL
    KERNEL --> API
    KERNEL --> CLI
    RUNTIME --> KERNEL
    WIRE --> KERNEL
    CHANNELS --> API
    SKILLS --> KERNEL
    HANDS --> KERNEL
    EXTENSIONS --> KERNEL
    API --> DESKTOP
```

**Key Code Entities by Crate**

| Crate | Primary Types | Role |
|---|---|---|
| `openfang-types` | `AgentManifest`, `KernelConfig`, `AgentId` | Shared types and manifest signing [CONTRIBUTING.md:134]() |
| `openfang-memory` | `MemorySubstrate`, `SessionStore` | SQLite-backed memory with usage tracking [CONTRIBUTING.md:135]() |
| `openfang-kernel` | `OpenFangKernel`, `AgentRegistry` | Orchestrates subsystems and hot-reloads config [CONTRIBUTING.md:139]() |
| `openfang-runtime` | `AgentLoop`, `ToolRunner`, `LlmDriver` | Execution environment and LLM abstraction [CONTRIBUTING.md:136]() |
| `openfang-api` | `AppState`, `create_router()` | REST/WS/SSE API and dashboard SPA [CONTRIBUTING.md:140]() |
| `openfang-cli` | `Cli` struct, `Commands` enum | CLI with daemon auto-detection [CONTRIBUTING.md:143]() |
| `openfang-channels` | `ChannelAdapter` trait | Messaging platform integration (Telegram, etc.) [CONTRIBUTING.md:141]() |

Sources: [CONTRIBUTING.md:130-155]()

---

## Development Environment

### Prerequisites

| Requirement | Minimum Version | Purpose |
|---|---|---|
| Rust | 1.75+ | Core language toolchain [CONTRIBUTING.md:23]() |
| Git | Any | Version control |
| Python | 3.8+ | Optional; for Python-based skills [CONTRIBUTING.md:25]() |
| LLM API key | — | Groq/Anthropic for integration tests [CONTRIBUTING.md:26]() |

The first build compiles SQLite (bundled) and Wasmtime, which takes several minutes [CONTRIBUTING.md:36]().

```bash
git clone https://github.com/RightNow-AI/openfang.git
cd openfang
cargo build --workspace
```

For faster local iteration, use the `release-fast` profile which utilizes thin LTO and 8 codegen units to cut link time [CONTRIBUTING.md:61-64]():

```bash
cargo build --profile release-fast -p openfang-cli
```

Sources: [CONTRIBUTING.md:21-67]()

---

## Testing Strategy

OpenFang uses a multi-tiered testing approach. The test suite contains over 1,744 tests [CONTRIBUTING.md:75]().

**Test Distribution by Crate**

```mermaid
graph LR
    subgraph "Unit Tests"
        UT1["openfang-memory<br/>SQLite operations<br/>KV store"]
        UT2["openfang-runtime<br/>WASM sandbox<br/>Tool logic"]
        UT3["openfang-kernel<br/>RBAC checks<br/>Workflow steps"]
    end
    
    subgraph "Integration Tests"
        IT1["openfang-api<br/>76+ endpoints<br/>SSE/WS streaming"]
        IT2["openfang-channels<br/>40 adapters<br/>Rate limiting"]
        IT3["openfang-cli<br/>Daemon detection<br/>In-process fallback"]
    end
    
    subgraph "Live System Tests"
        LT1["Real LLM calls<br/>Requires API keys"]
        LT2["A2A Protocol<br/>Cross-instance sync"]
        LT3["ClawHub Skills<br/>Marketplace downloads"]
    end
    
    UT1 & UT2 & UT3 --> IT1 & IT2 & IT3
    IT1 & IT2 & IT3 --> LT1 & LT2 & LT3
```

**Core Test Commands**

```bash
# Full test suite
cargo test --workspace

# Crate-specific tests
cargo test -p openfang-kernel
cargo test -p openfang-runtime

# Linting and formatting
cargo clippy --workspace --all-targets -- -D warnings
cargo fmt --all
```

Tests that require a real LLM key (e.g., `GROQ_API_KEY`) will skip gracefully if the environment variable is absent [CONTRIBUTING.md:47](). Developers should use `tempfile::TempDir` for filesystem isolation in new tests [CONTRIBUTING.md:123]().

Sources: [CONTRIBUTING.md:71-100](), [CONTRIBUTING.md:123]()

---

## Code Entity Reference Map

This diagram maps natural language system concepts to their concrete code implementations.

**System Concept to Code Entity Mapping**

```mermaid
graph TB
    subgraph "API Layer → Code"
        C1["HTTP Server"] --> E1["openfang-api/src/server.rs<br/>serve() function"]
        C2["WS/SSE Streams"] --> E2["openfang-api/src/routes.rs<br/>WebSocket/SSE handlers"]
        C3["OpenAI Compatibility"] --> E3["/v1/chat/completions<br/>openai_compat_handler"]
    end
    
    subgraph "Kernel Layer → Code"
        C4["Orchestrator"] --> E4["OpenFangKernel struct<br/>openfang-kernel/src/lib.rs"]
        C5["Security/RBAC"] --> E5["openfang-kernel/src/auth.rs<br/>check_capability()"]
        C6["Workflows"] --> E6["WorkflowEngine<br/>openfang-kernel/src/workflow.rs"]
    end
    
    subgraph "Runtime Layer → Code"
        C7["Agent Logic"] --> E7["AgentLoop struct<br/>openfang-runtime/src/loop.rs"]
        C8["Tools/Capabilities"] --> E8["ToolRunner in<br/>openfang-runtime/src/tool_runner.rs"]
        C9["LLM Drivers"] --> E9["LlmDriver trait in<br/>openfang-runtime/src/drivers/mod.rs"]
    end
    
    subgraph "Storage Layer → Code"
        C10["SQLite Memory"] --> E10["MemorySubstrate struct<br/>openfang-memory/src/substrate.rs"]
        C11["Audit Logs"] --> E11["AuditLog in<br/>openfang-memory/src/audit.rs"]
    end
```

Sources: [CONTRIBUTING.md:130-155]()

---

## Continuous Integration & Release

The project uses GitHub Actions for CI and automated releases across multiple platforms. CI enforces zero Clippy warnings and formatted code [CONTRIBUTING.md:88-99]().

**Release Pipeline**

```mermaid
graph TD
    Tag["Push v* Tag"] --> Desktop["Build Tauri Desktop App<br/>(Win/macOS/Linux)"]
    Tag --> CLI["Build CLI Binaries<br/>(5 platforms)"]
    Tag --> Docker["Build & Push Docker Image<br/>(ghcr.io)"]
    
    Desktop --> Manifest["Generate latest.json<br/>(Auto-updater)"]
    CLI --> Archive["Package .tar.gz / .zip<br/>+ SHA256"]
    
    Manifest & Archive & Docker --> Release["GitHub Release<br/>OpenFang vX.Y.Z"]
```

Dependabot is configured to check for `cargo` and `github-actions` updates weekly [.github/dependabot.yml:1-17]().

Sources: [CONTRIBUTING.md:88-99](), [.github/dependabot.yml:1-17]()

---

## Child Pages

For detailed guides on specific development tasks, see:

*   **[Building and Testing](#8.1)** — Detailed build instructions, workspace structure, dependency management, and release profile.
*   **[Contributing New Drivers](#8.2)** — How to implement the `LlmDriver` trait and add support for new LLM providers.
*   **[Contributing New Channel Adapters](#8.3)** — How to implement the `ChannelAdapter` trait and integrate new messaging platforms.

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Cross.toml](Cross.toml)
- [crates/openfang-api/tests/daemon_lifecycle_test.rs](crates/openfang-api/tests/daemon_lifecycle_test.rs)
- [crates/openfang-api/tests/load_test.rs](crates/openfang-api/tests/load_test.rs)
- [crates/openfang-desktop/tauri.conf.json](crates/openfang-desktop/tauri.conf.json)
- [crates/openfang-kernel/tests/integration_test.rs](crates/openfang-kernel/tests/integration_test.rs)
- [flake.nix](flake.nix)
- [public/assets/openfang-logo.png](public/assets/openfang-logo.png)
- [public/assets/openfang-vs-claws.png](public/assets/openfang-vs-claws.png)

</details>



This page provides instructions for building OpenFang from source, running tests, and understanding the multi-crate workspace structure. It covers prerequisite dependencies, common `cargo` commands for development, and how to run the same validation checks that execute in CI. For the automated CI pipeline details, see the existing CI workflow at [.github/workflows/ci.yml:1-139]().

---

## Prerequisites

### Rust Toolchain

OpenFang requires **Rust 1.75 or later**. Install the latest stable Rust toolchain using [rustup](https://rustup.rs/):

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Verify the installation:

```bash
rustc --version  # Should be 1.75.0 or higher
cargo --version
```

The workspace enforces `rust-version = "1.75"` in [Cargo.toml:25]() to ensure compatibility.

### System Dependencies (Linux Only)

On Linux systems, the `openfang-desktop` crate requires native GTK and WebKit libraries for the Tauri-based GUI. Install these packages before building:

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y \
  libwebkit2gtk-4.1-dev \
  libgtk-3-dev \
  libayatana-appindicator3-dev \
  librsvg2-dev \
  patchelf
```

| Package | Purpose |
|---|---|
| `libwebkit2gtk-4.1-dev` | WebView rendering backend for Tauri |
| `libgtk-3-dev` | GTK 3 window system |
| `libayatana-appindicator3-dev` | System tray integration |
| `librsvg2-dev` | SVG icon rendering |
| `patchelf` | ELF binary patching for Tauri bundler |

**Nix/NixOS:**
A `flake.nix` is provided which includes all necessary build inputs for both the CLI and Desktop app, such as `webkitgtk_4_1`, `gtk3`, and `openssl` [flake.nix:25-38]().

Sources: [.github/workflows/ci.yml:28-37](), [Cargo.toml:25](), [flake.nix:25-38]()

---

## Workspace Structure

OpenFang uses a **Cargo workspace** with 14 member crates organized by function. All crates share a common version (`0.6.0`) and build configuration defined in the root [Cargo.toml:1-170]().

### Workspace Topology

The following diagram maps the high-level system components to their respective code entities and crates.

```mermaid
graph TB
    subgraph "Core Substrate"
        types["openfang-types<br/>Shared types, model catalog"]
        memory["openfang-memory<br/>SQLite + sessions"]
        wire["openfang-wire<br/>P2P protocol"]
    end
    
    subgraph "Execution Layer"
        runtime["openfang-runtime<br/>LlmDriver trait, WASM sandbox"]
        kernel["openfang-kernel<br/>OpenFangKernel orchestration"]
    end
    
    subgraph "Interface Layer"
        api["openfang-api<br/>Axum Router, AppState"]
        cli["openfang-cli<br/>Clap CLI and TUI"]
        desktop["openfang-desktop<br/>Tauri 2.0 app"]
    end
    
    subgraph "Integration Layer"
        channels["openfang-channels<br/>ChannelAdapter trait"]
        skills["openfang-skills<br/>SkillRegistry integration"]
        hands["openfang-hands<br/>Autonomous packages"]
    end
    
    runtime --> types
    runtime --> memory
    kernel --> runtime
    api --> kernel
    cli --> kernel
    desktop --> api
    channels --> types
    skills --> runtime
    hands --> kernel
```

**Workspace Members**

| Crate | Location | Purpose |
|---|---|---|
| `openfang-types` | [crates/openfang-types]() | Shared types, model catalog [Cargo.toml:4]() |
| `openfang-memory` | [crates/openfang-memory]() | SQLite persistence, session management [Cargo.toml:5]() |
| `openfang-runtime` | [crates/openfang-runtime]() | LLM drivers, WASM sandbox [Cargo.toml:6]() |
| `openfang-wire` | [crates/openfang-wire]() | Communication protocols [Cargo.toml:7]() |
| `openfang-api` | [crates/openfang-api]() | Axum-based HTTP/WS server [Cargo.toml:8]() |
| `openfang-kernel` | [crates/openfang-kernel]() | `OpenFangKernel` orchestrator [Cargo.toml:9]() |
| `openfang-cli` | [crates/openfang-cli]() | CLI with `clap` [Cargo.toml:10]() |
| `openfang-channels` | [crates/openfang-channels]() | `ChannelAdapter` bridge [Cargo.toml:11]() |
| `openfang-migrate` | [crates/openfang-migrate]() | Data migration tools [Cargo.toml:12]() |
| `openfang-skills` | [crates/openfang-skills]() | Skill system and tool execution [Cargo.toml:13]() |
| `openfang-desktop` | [crates/openfang-desktop]() | Tauri 2.0 native application [Cargo.toml:14]() |
| `openfang-hands` | [crates/openfang-hands]() | Autonomous agent packages [Cargo.toml:15]() |
| `openfang-extensions` | [crates/openfang-extensions]() | Plugin system [Cargo.toml:16]() |
| `xtask` | [xtask]() | Build tooling scripts [Cargo.toml:17]() |

Sources: [Cargo.toml:1-18]()

---

## Building from Source

### Basic Build Commands

Clone the repository and build the entire workspace:

```bash
cargo build --workspace
```

This compiles all crates in **debug mode**. Debug binaries are placed in `target/debug/`.

**Build a specific crate:**
```bash
cargo build -p openfang-cli      # CLI only
cargo build -p openfang-desktop  # Desktop app only
```

### Release Profiles

The workspace defines three release profiles in [Cargo.toml:159-171]().

1.  **`release`**: Optimized for production distribution.
    *   `lto = true`: Full Link-time optimization [Cargo.toml:160]().
    *   `codegen-units = 1`: Maximum optimization [Cargo.toml:161]().
    *   `strip = true`: Removes symbols to reduce size [Cargo.toml:162]().
    *   `opt-level = 3`: Maximum performance optimizations [Cargo.toml:163]().
2.  **`release-fast`**: Inherits from release but prioritizes faster build times over absolute binary size.
    *   `lto = "thin"` [Cargo.toml:167]().
    *   `codegen-units = 8` [Cargo.toml:168]().
    *   `opt-level = 2` [Cargo.toml:169]().
    *   `strip = false` [Cargo.toml:170]().

Sources: [Cargo.toml:159-171]()

---

## Running Tests

OpenFang includes unit tests, integration tests, and specialized load tests.

### Test Infrastructure

The testing suite relies on `tokio-test` for async execution and `tempfile` for isolated filesystem environments [Cargo.toml:156-157]().

```mermaid
graph LR
    subgraph "Test Types"
        unit["Unit Tests<br/>(In-module)"]
        integration["Integration Tests<br/>(crates/*/tests/)"]
        load["Load Tests<br/>(openfang-api)"]
    end

    subgraph "Entities Tested"
        kernel["OpenFangKernel<br/>boot_with_config"]
        api["Axum Router<br/>routes::health"]
        daemon["DaemonInfo<br/>read_daemon_info"]
    end

    unit --> kernel
    integration --> api
    integration --> daemon
    load --> api
```

### Common Test Commands

**Run the entire test suite:**
```bash
cargo test --workspace
```

**Run Kernel integration tests:**
```bash
cargo test -p openfang-kernel --test integration_test
```
Verifies the `OpenFangKernel` lifecycle, agent spawning, and message handling [crates/openfang-kernel/tests/integration_test.rs:5-84]().

**Run Daemon Lifecycle tests:**
```bash
cargo test -p openfang-api --test daemon_lifecycle_test
```
Tests the real daemon startup, `DaemonInfo` serialization, and graceful shutdown sequence [crates/openfang-api/tests/daemon_lifecycle_test.rs:1-190]().

**Run load tests:**
```bash
cargo test -p openfang-api --test load_test -- --nocapture
```
Measures throughput for concurrent agent spawns and API latency [crates/openfang-api/tests/load_test.rs:150-202]().

Sources: [crates/openfang-kernel/tests/integration_test.rs:1-199](), [crates/openfang-api/tests/daemon_lifecycle_test.rs:1-210](), [crates/openfang-api/tests/load_test.rs:1-215]()

---

## Release and Distribution

The release process is automated via GitHub Actions, producing binaries for Linux, macOS (Intel/Silicon), and Windows [.github/workflows/release.yml:19-49]().

### Artifacts Produced

| Target | Platform | Artifacts |
|---|---|---|
| `desktop` | Multi-platform | `.msi`, `.exe`, `.dmg`, `.AppImage`, `.deb` [.github/workflows/release.yml:17]() |
| `cli` | Multi-platform | `tar.gz` or `zip` archives [.github/workflows/release.yml:145-162]() |

### CI Validation Steps

Before any release, the CI pipeline enforces strict quality gates:
1.  **Check**: `cargo check --workspace` [.github/workflows/ci.yml:38]()
2.  **Test**: `cargo test --workspace` [.github/workflows/ci.yml:64]()
3.  **Clippy**: `cargo clippy --workspace -- -D warnings` [.github/workflows/ci.yml:84]()
4.  **Format**: `cargo fmt --check` [.github/workflows/ci.yml:94]()
5.  **Audit**: `cargo audit` for security vulnerabilities [.github/workflows/ci.yml:105]()
6.  **Secrets**: `trufflehog` filesystem scan [.github/workflows/ci.yml:120]()
7.  **Install Smoke Test**: Verifies shell and PowerShell installers [.github/workflows/ci.yml:127-139]()

Sources: [.github/workflows/ci.yml:1-139](), [.github/workflows/release.yml:1-193]()

---

# Page: Contributing New Drivers

# Contributing New Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-hands/bundled/browser/HAND.toml](crates/openfang-hands/bundled/browser/HAND.toml)
- [crates/openfang-runtime/src/drivers/anthropic.rs](crates/openfang-runtime/src/drivers/anthropic.rs)
- [crates/openfang-runtime/src/drivers/mod.rs](crates/openfang-runtime/src/drivers/mod.rs)
- [crates/openfang-runtime/src/drivers/openai.rs](crates/openfang-runtime/src/drivers/openai.rs)
- [crates/openfang-runtime/src/llm_driver.rs](crates/openfang-runtime/src/llm_driver.rs)
- [crates/openfang-types/src/model_catalog.rs](crates/openfang-types/src/model_catalog.rs)
- [rustfmt.toml](rustfmt.toml)

</details>



This page provides a technical guide for implementing the `LlmDriver` trait to add support for new LLM providers in OpenFang. It covers the architectural requirements, data structures, and implementation patterns for both OpenAI-compatible and custom protocol drivers.

## Overview

OpenFang utilizes a provider-agnostic driver architecture. All LLM interactions are abstracted through the `LlmDriver` trait, allowing the system to support over 39 providers (Anthropic, Gemini, OpenAI, Groq, etc.) using a unified interface. [crates/openfang-runtime/src/drivers/mod.rs:3-5]()

**Key Components:**
*   **`LlmDriver` Trait**: Defines the interface for completion and streaming. [crates/openfang-runtime/src/llm_driver.rs:147-171]()
*   **`DriverConfig`**: Configuration struct containing provider name, API key, and base URL. [crates/openfang-runtime/src/llm_driver.rs:175-191]()
*   **`create_driver` factory**: Central function that instantiates the appropriate driver based on the provider name. [crates/openfang-runtime/src/drivers/mod.rs:247-428]()
*   **`ProviderDefaults`**: Metadata containing default endpoints and environment variable names for API keys. [crates/openfang-runtime/src/drivers/mod.rs:31-36]()

### Driver Implementation Landscape

```mermaid
graph TD
    subgraph "openfang-runtime/src/drivers/"
        MOD["mod.rs (Factory & Defaults)"]
        OPENAI["openai.rs (Generic OpenAI-compatible)"]
        ANTHROPIC["anthropic.rs (Specialized)"]
        GEMINI["gemini.rs (Specialized)"]
        CLAUDE_CODE["claude_code.rs (CLI Subprocess)"]
        COPILOT["copilot.rs (Token Exchange)"]
        FALLBACK["fallback.rs (Multi-provider Chain)"]
    end

    subgraph "openfang-types/src/"
        CATALOG["model_catalog.rs (URLs & Metadata)"]
        MSG["message.rs (Unified Schema)"]
    end

    MOD -->|Instantiates| OPENAI
    MOD -->|Instantiates| ANTHROPIC
    MOD -->|Instantiates| CLAUDE_CODE
    MOD -->|Instantiates| COPILOT
    MOD -->|Uses| CATALOG
    OPENAI -->|Uses| MSG
```
**Diagram: Relationship between driver entities and shared types.**

Sources: [crates/openfang-runtime/src/drivers/mod.rs:7-15](), [crates/openfang-types/src/model_catalog.rs:11-54]()

## The LlmDriver Trait

To add a new provider, you must implement the `LlmDriver` trait. This trait is designed to be asynchronous and thread-safe. [crates/openfang-runtime/src/llm_driver.rs:147]()

### Trait Definition
The trait requires implementing `complete` and optionally overriding `stream`. [crates/openfang-runtime/src/llm_driver.rs:149-170]()

| Method | Description |
| :--- | :--- |
| `complete` | Sends a `CompletionRequest` and returns a `CompletionResponse`. [crates/openfang-runtime/src/llm_driver.rs:149]() |
| `stream` | Streams incremental `StreamEvent` objects via an `mpsc` channel. [crates/openfang-runtime/src/llm_driver.rs:153-157]() |

### Data Flow: Completion Request to Response

```mermaid
sequenceDiagram
    participant K as "OpenFangKernel"
    participant D as "LlmDriver (Trait Implementation)"
    participant P as "Provider API (HTTPS/Subprocess)"

    K->>D: complete(CompletionRequest)
    Note over D: Map openfang_types::message::Message to<br/>Provider-specific JSON/Format
    D->>P: POST /chat/completions (reqwest::Client)
    P-->>D: HTTP 200 (JSON Response)
    Note over D: Map Provider JSON to<br/>openfang_runtime::llm_driver::CompletionResponse
    D-->>K: Result<CompletionResponse, LlmError>
```
**Diagram: Execution flow of a non-streaming completion request.**

Sources: [crates/openfang-runtime/src/llm_driver.rs:53-81](), [crates/openfang-runtime/src/llm_driver.rs:147-150](), [crates/openfang-runtime/src/drivers/openai.rs:20-27]()

## Step-by-Step Implementation

### 1. Define Provider Constants
Add the canonical base URL for the provider to the model catalog. [crates/openfang-types/src/model_catalog.rs:11-60]()

### 2. Register Provider Defaults
In `crates/openfang-runtime/src/drivers/mod.rs`, update the `provider_defaults` function. This ensures that if a user only provides a provider name (e.g., "groq"), the system knows which environment variable to check for the API key and which URL to use. [crates/openfang-runtime/src/drivers/mod.rs:39-221]()

### 3. Implement the Driver
If the provider is **OpenAI-compatible**, you do not need a new file. The `OpenAIDriver` handles custom base URLs and specific behaviors like Azure mode or Moonshot/Kimi reasoning content requirements. [crates/openfang-runtime/src/drivers/openai.rs:20-27](), [crates/openfang-runtime/src/drivers/openai.rs:63-67]()

If the provider requires a **custom protocol** (like Anthropic), create a new module in `crates/openfang-runtime/src/drivers/`.

#### Specialized Driver: Anthropic
The `AnthropicDriver` implements the Messages API. It extracts system prompts from the message list, as Anthropic requires them as a top-level field. [crates/openfang-runtime/src/drivers/anthropic.rs:158-171]()
*   It handles tool definitions via `ApiTool`. [crates/openfang-runtime/src/drivers/anthropic.rs:181-189]()
*   It implements a retry loop specifically for 429 (Rate Limit) and 529 (Overloaded) errors. [crates/openfang-runtime/src/drivers/anthropic.rs:202-236]()

#### Handling Errors
Use the `LlmError` enum to categorize failures. [crates/openfang-runtime/src/llm_driver.rs:13-49]()
*   `Http(String)`: For network-level failures. [crates/openfang-runtime/src/llm_driver.rs:15]()
*   `Api { status, message }`: For provider-returned errors. [crates/openfang-runtime/src/llm_driver.rs:18-24]()
*   `RateLimited { retry_after_ms }`: Triggers the system's backoff logic. [crates/openfang-runtime/src/llm_driver.rs:27-30]()
*   `Overloaded`: Specific for 503/capacity issues. [crates/openfang-runtime/src/llm_driver.rs:38-42]()

### 4. Update the Factory
Add the instantiation logic to `create_driver` in `mod.rs`. [crates/openfang-runtime/src/drivers/mod.rs:247-428]()

## Advanced: Fallback Drivers

OpenFang supports a `FallbackDriver` that wraps multiple `LlmDriver` instances. If the primary driver fails with a `RateLimited` or `Overloaded` error, it automatically attempts the next driver in the chain. [crates/openfang-runtime/src/drivers/fallback.rs:16-34]()

The `FallbackDriver` iterates through its internal list of drivers, cloning the request for each attempt. [crates/openfang-runtime/src/drivers/fallback.rs:41-73]()

## Streaming and Events

When implementing `stream`, your driver should emit `StreamEvent` variants to the provided `mpsc::Sender`. [crates/openfang-runtime/src/llm_driver.rs:111-143]()

**Key Events:**
*   `TextDelta`: Incremental text chunks. [crates/openfang-runtime/src/llm_driver.rs:113]()
*   `ThinkingDelta`: For models that support internal reasoning (e.g., DeepSeek-R1, Gemini Thinking). [crates/openfang-runtime/src/llm_driver.rs:125]()
*   `ToolUseStart` / `ToolInputDelta` / `ToolUseEnd`: For streaming function calling. [crates/openfang-runtime/src/llm_driver.rs:115-123]()
*   `ContentComplete`: Final event containing usage statistics and stop reason. [crates/openfang-runtime/src/llm_driver.rs:127-130]()

Sources: [crates/openfang-runtime/src/llm_driver.rs:1-171](), [crates/openfang-runtime/src/drivers/mod.rs:1-221](), [crates/openfang-runtime/src/drivers/openai.rs:1-106](), [crates/openfang-runtime/src/drivers/anthropic.rs:1-240](), [crates/openfang-runtime/src/drivers/fallback.rs:1-73]().

---

# Page: Contributing New Channel Adapters

# Contributing New Channel Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/Cargo.toml](crates/openfang-channels/Cargo.toml)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/dingtalk_stream.rs](crates/openfang-channels/src/dingtalk_stream.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/router.rs](crates/openfang-channels/src/router.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-channels/tests/bridge_integration_test.rs](crates/openfang-channels/tests/bridge_integration_test.rs)
- [crates/openfang-cli/src/tui/screens/channels.rs](crates/openfang-cli/src/tui/screens/channels.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



This guide explains how to implement the `ChannelAdapter` trait to integrate new messaging platforms into OpenFang. Channel adapters bridge external communication platforms (Telegram, Discord, Slack, etc.) to the OpenFang kernel, converting platform-specific messages into the unified `ChannelMessage` format.

OpenFang currently supports over 40 channel types, ranging from consumer messaging apps like WhatsApp and Signal to enterprise platforms like Microsoft Teams and DingTalk.

---

## Channel Adapter Architecture

Channel adapters sit between external messaging platforms and the OpenFang kernel, handling bidirectional message translation and delivery.

```mermaid
graph TB
    subgraph "External_Platform"
        [Platform_API] --> [Webhook_Server]
        [Platform_API] --> [Polling_WebSocket]
    end
    
    subgraph "openfang-channels"
        [CustomAdapter] -- "impl" --> [ChannelAdapter_Trait]
        [Start_Method] -- "returns" --> [Stream_ChannelMessage]
        [Send_Method] -- "delivers" --> [Response]
    end
    
    subgraph "openfang-api_Bridge"
        [BridgeManager] -- "owns" --> [CustomAdapter]
        [ChannelBridgeHandle] -- "trait" --> [KernelBridgeAdapter]
        [AgentRouter] -- "resolves" --> [AgentId]
    end
    
    [Webhook_Server] --> [Start_Method]
    [Polling_WebSocket] --> [Start_Method]
    
    [Start_Method] --> [BridgeManager]
    [BridgeManager] --> [AgentRouter]
    [AgentRouter] --> [KernelBridgeAdapter]
    
    [KernelBridgeAdapter] -- "Agent_Response" --> [BridgeManager]
    [BridgeManager] --> [Send_Method]
    [Send_Method] --> [Platform_API]
```
Sources: [crates/openfang-channels/src/types.rs:215-271](), [crates/openfang-api/src/channel_bridge.rs:1-55](), [crates/openfang-channels/src/router.rs:28-45](), [crates/openfang-channels/src/bridge.rs:1-12]()

---

## The ChannelAdapter Trait

All channel adapters must implement the `ChannelAdapter` trait defined in `openfang-channels`. This trait defines the contract for bidirectional message handling and lifecycle management.

### Required Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `name()` | `&str` | Human-readable adapter name (e.g., "telegram", "discord") [crates/openfang-channels/src/types.rs:220-221]() |
| `channel_type()` | `ChannelType` | Platform identifier (e.g., `ChannelType::Discord`) [crates/openfang-channels/src/types.rs:223-224]() |
| `start()` | `Result<Pin<Box<dyn Stream<Item = ChannelMessage> + Send>>, Box<dyn Error>>` | Initializes connection and returns a stream of incoming messages [crates/openfang-channels/src/types.rs:229-231]() |

### Optional Methods (Default Implementations)

| Method | Default Behavior | Override When |
|--------|------------------|---------------|
| `send(user, content)` | No-op | Standard outbound message delivery [crates/openfang-channels/src/types.rs:236-241]() |
| `send_typing(user)` | No-op | Platform supports typing indicators [crates/openfang-channels/src/types.rs:244-245]() |
| `send_reaction(user, msg_id, reaction)` | No-op | Platform supports emoji reactions for agent lifecycle feedback [crates/openfang-channels/src/types.rs:248-253]() |
| `status()` | Returns disconnected | You want to provide health/uptime monitoring [crates/openfang-channels/src/types.rs:256-258]() |
| `send_in_thread(user, content, thread_id)` | Falls back to `send()` | Platform supports threaded conversations (Slack/Teams/Telegram) [crates/openfang-channels/src/types.rs:261-267]() |

Sources: [crates/openfang-channels/src/types.rs:219-271](), [crates/openfang-channels/src/telegram.rs:144-181]()

---

## Data Flow: Platform to Code Entities

The following diagram maps natural language concepts to the specific code entities involved in the message flow.

```mermaid
sequenceDiagram
    participant P as "External Platform API"
    participant A as "TelegramAdapter (telegram.rs)"
    participant S as "mpsc::Receiver<ChannelMessage>"
    participant B as "BridgeManager (bridge.rs)"
    participant R as "AgentRouter (router.rs)"
    participant K as "KernelBridgeAdapter (channel_bridge.rs)"
    
    P->>A: getUpdates / Webhook Event
    A->>A: sanitize_telegram_html()
    A->>S: tx.send(ChannelMessage)
    S->>B: BridgeManager poll Stream
    B->>R: AgentRouter::resolve()
    R-->>B: Returns AgentId
    B->>K: ChannelBridgeHandle::send_message()
    K-->>B: Returns Result<String, String>
    B->>A: ChannelAdapter::send()
    A->>P: HTTPS POST /sendMessage
```
Sources: [crates/openfang-api/src/channel_bridge.rs:73-85](), [crates/openfang-channels/src/bridge.rs:100-123](), [crates/openfang-channels/src/telegram.rs:144-181](), [crates/openfang-channels/src/router.rs:141-187]()

---

## Implementation Patterns

### 1. WebSocket / Streaming Adapters (DingTalk / Revolt)
For platforms providing a persistent connection, use a `tokio::spawn` loop within `start()` to manage the connection and yield messages via an `mpsc` channel.

```rust
// Example from DingTalk Stream implementation
async fn start(&self) -> Result<Pin<Box<dyn Stream<Item = ChannelMessage> + Send>>, Box<dyn std::error::Error>> {
    let (tx, rx) = mpsc::channel::<ChannelMessage>(256);
    // ... setup WebSocket connection ...
    tokio::spawn(async move {
        while let Some(msg) = ws_stream.next().await {
            // ... parse frame ...
            let msg = ChannelMessage { /* ... */ };
            let _ = tx.send(msg).await;
        }
    });
    Ok(Box::pin(tokio_stream::wrappers::ReceiverStream::new(rx)))
}
```
Sources: [crates/openfang-channels/src/dingtalk_stream.rs:163-207](), [crates/openfang-channels/src/revolt.rs:200-250]()

### 2. Long-Polling Adapters (Telegram / Feishu)
For platforms without persistent WebSockets, implement a long-polling loop with exponential backoff on failures.

```rust
// Example from Telegram implementation
async fn start(&self) -> Result<Pin<Box<dyn Stream<Item = ChannelMessage> + Send>>, Box<dyn std::error::Error>> {
    let (tx, rx) = mpsc::channel::<ChannelMessage>(256);
    tokio::spawn(async move {
        let mut offset = 0;
        loop {
            // api_get_updates call with LONG_POLL_TIMEOUT
            let updates = self.api_get_updates(offset).await;
            for update in updates {
                // ... process update ...
                tx.send(channel_msg).await.ok();
                offset = update.update_id + 1;
            }
        }
    });
    Ok(Box::pin(tokio_stream::wrappers::ReceiverStream::new(rx)))
}
```
Sources: [crates/openfang-channels/src/telegram.rs:218-275](), [crates/openfang-channels/src/feishu.rs:445-500]()

---

## Integration Checklist

### 1. Define the Adapter Struct
Store necessary credentials (API keys, secrets) and an HTTP client. Use `zeroize::Zeroizing` for sensitive tokens to prevent memory disclosure.
Sources: [crates/openfang-channels/src/telegram.rs:41-54](), [crates/openfang-channels/src/revolt.rs:42-58]()

### 2. Update ChannelType
If the new adapter is a first-class platform, add it to the `ChannelType` enum in `openfang-channels/src/types.rs`.
Sources: [crates/openfang-channels/src/types.rs:13-30]()

### 3. Register in ChannelBridge
Add the new adapter to the initialization logic in `crates/openfang-api/src/channel_bridge.rs`. This ensures the daemon instantiates the adapter on startup.
Sources: [crates/openfang-api/src/channel_bridge.rs:7-57]()

### 4. Implement Message Splitting
Most platforms have character limits (e.g., Telegram 4096, Revolt 2000). Use the `split_message` helper utility.
Sources: [crates/openfang-channels/src/telegram.rs:162-163](), [crates/openfang-channels/src/revolt.rs:29-30](), [crates/openfang-channels/src/dingtalk_stream.rs:120-123]()

### 5. TUI Discovery
To make the channel discoverable in the CLI, add a `ChannelDef` to the channels screen.
Sources: [crates/openfang-cli/src/tui/screens/channels.rs:32-40](), [crates/openfang-cli/src/tui/screens/channels.rs:192-215]()

---

## Message Content Handling

Adapters must handle the `ChannelContent` enum, which supports various media types and structured commands.

| Variant | Description | Implementation Detail |
|---------|-------------|-----------------------|
| `Text(String)` | Plain text message | Use `split_message` to handle platform length limits. |
| `Image { url, caption }` | Image attachment | Map to platform's `sendPhoto` or equivalent. |
| `Command { name, args }` | Slash commands | Use `is_channel_command` to identify built-in commands. |
| `File { url, filename }` | Document/File | Map to platform's `sendDocument` or equivalent. |

Sources: [crates/openfang-channels/src/types.rs:41-71](), [crates/openfang-channels/src/telegram.rs:184-216](), [crates/openfang-channels/src/bridge.rs:67-69]()

---

## Routing and User Identity

The `AgentRouter` handles the logic of which agent receives a message from which user/channel.

- **Direct Routes**: Map a specific `(channel_key, platform_user_id)` to an `AgentId`. [crates/openfang-channels/src/router.rs:103-111]()
- **Bindings**: Rules based on `BindingContext` (guild IDs, roles, account IDs). [crates/openfang-channels/src/router.rs:114-126]()
- **Default Agents**: Fallback agents per-channel or system-wide. [crates/openfang-channels/src/router.rs:63-70]()

When implementing an adapter, ensure the `ChannelUser` struct is populated with the platform's unique user ID so the `AgentRouter` can identify the sender and resolve the correct session.

Sources: [crates/openfang-channels/src/router.rs:28-45](), [crates/openfang-channels/src/router.rs:141-187](), [crates/openfang-channels/src/types.rs:30-38]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-api/src/channel_bridge.rs](crates/openfang-api/src/channel_bridge.rs)
- [crates/openfang-channels/src/bridge.rs](crates/openfang-channels/src/bridge.rs)
- [crates/openfang-channels/src/discord.rs](crates/openfang-channels/src/discord.rs)
- [crates/openfang-channels/src/feishu.rs](crates/openfang-channels/src/feishu.rs)
- [crates/openfang-channels/src/revolt.rs](crates/openfang-channels/src/revolt.rs)
- [crates/openfang-channels/src/telegram.rs](crates/openfang-channels/src/telegram.rs)
- [crates/openfang-cli/src/tui/screens/hands.rs](crates/openfang-cli/src/tui/screens/hands.rs)
- [crates/openfang-hands/bundled/infisical-sync/HAND.toml](crates/openfang-hands/bundled/infisical-sync/HAND.toml)
- [crates/openfang-hands/bundled/infisical-sync/SKILL.md](crates/openfang-hands/bundled/infisical-sync/SKILL.md)
- [crates/openfang-hands/src/bundled.rs](crates/openfang-hands/src/bundled.rs)
- [crates/openfang-hands/src/registry.rs](crates/openfang-hands/src/registry.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/metering.rs](crates/openfang-kernel/src/metering.rs)
- [crates/openfang-runtime/src/agent_loop.rs](crates/openfang-runtime/src/agent_loop.rs)
- [crates/openfang-runtime/src/drivers/gemini.rs](crates/openfang-runtime/src/drivers/gemini.rs)
- [crates/openfang-runtime/src/mcp.rs](crates/openfang-runtime/src/mcp.rs)
- [crates/openfang-runtime/src/model_catalog.rs](crates/openfang-runtime/src/model_catalog.rs)
- [crates/openfang-runtime/src/session_repair.rs](crates/openfang-runtime/src/session_repair.rs)
- [crates/openfang-runtime/src/tool_runner.rs](crates/openfang-runtime/src/tool_runner.rs)
- [crates/openfang-runtime/src/web_search.rs](crates/openfang-runtime/src/web_search.rs)
- [crates/openfang-skills/bundled/searxng/SKILL.md](crates/openfang-skills/bundled/searxng/SKILL.md)
- [crates/openfang-skills/src/bundled.rs](crates/openfang-skills/src/bundled.rs)
- [crates/openfang-skills/src/lib.rs](crates/openfang-skills/src/lib.rs)
- [crates/openfang-skills/src/loader.rs](crates/openfang-skills/src/loader.rs)
- [crates/openfang-skills/src/openclaw_compat.rs](crates/openfang-skills/src/openclaw_compat.rs)
- [crates/openfang-skills/src/registry.rs](crates/openfang-skills/src/registry.rs)
- [crates/openfang-types/src/config.rs](crates/openfang-types/src/config.rs)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout OpenFang. It serves as a technical reference for onboarding engineers to understand the implementation and data flow of core systems.

## Core System Entities

### OpenFangKernel
The central orchestrator and "brain" of the system. It assembles all subsystems (Registry, Memory, Event Bus, etc.) and provides the primary API for agent management and message routing.
*   **Implementation**: `OpenFangKernel` struct in [crates/openfang-kernel/src/kernel.rs:60-151]().
*   **Key Role**: Manages the lifecycle of agents, coordinates LLM drivers, and handles the `EventBus` for system-wide notifications. It also holds references to specialized engines like the `MeteringEngine` [crates/openfang-kernel/src/kernel.rs:84](), `HandRegistry` [crates/openfang-kernel/src/kernel.rs:128](), and `CredentialResolver` [crates/openfang-kernel/src/kernel.rs:130]().

### AgentManifest
The declarative definition of an agent, typically stored as an `agent.toml` file. It contains the agent's name, description, LLM configuration, and granted capabilities.
*   **Implementation**: `AgentManifest` struct in [crates/openfang-types/src/agent.rs:1-300]().
*   **Usage**: Used by the kernel to spawn new agent instances [crates/openfang-api/src/channel_bridge.rs:148-154]().

### AgentLoop
The core execution logic that processes a single user interaction. It follows a cycle of: Context Assembly → LLM Call → Tool Execution → Response Generation.
*   **Implementation**: `run_agent_loop` function in [crates/openfang-runtime/src/agent_loop.rs:173-200]().
*   **Data Flow**:
    1.  Load `Session` and recall `Memory`.
    2.  Check `ResourceQuota` via the `MeteringEngine`.
    3.  Call `LlmDriver` for completion via `default_driver` [crates/openfang-kernel/src/kernel.rs:86]().
    4.  Execute `ToolCall` if requested via `execute_tool` [crates/openfang-runtime/src/tool_runner.rs:109-127]().
    5.  Repeat until a final response is generated or `MAX_ITERATIONS` (50) is reached [crates/openfang-runtime/src/agent_loop.rs:35]().

**Diagram: Agent Loop Data Flow**
```mermaid
graph TD
    subgraph "AgentLoop (crates/openfang-runtime/src/agent_loop.rs)"
        A["run_agent_loop()"] --> B["Recall Memory"]
        B --> C["MeteringEngine::check_quota()"]
        C --> D["LlmDriver::complete()"]
        D --> E{ "Tool Call?" }
        E -- "Yes" --> F["tool_runner::execute_tool()"]
        F --> D
        E -- "No" --> G["Save Session & Return"]
    end
    
    F --> H["FileSystem / Shell / Web / MCP"]
    B --> I[("MemorySubstrate (SQLite)")]
    C --> J[("UsageStore")]
```
**Sources**: [crates/openfang-runtime/src/agent_loop.rs:1-200](), [crates/openfang-runtime/src/tool_runner.rs:109-127](), [crates/openfang-kernel/src/kernel.rs:60-151]()

---

## Communication & Integration

### ChannelAdapter
A trait that abstracts different messaging platforms (Telegram, Discord, Slack, etc.) into a unified interface for the kernel. OpenFang supports over 40 platforms.
*   **Implementation**: `ChannelAdapter` trait in [crates/openfang-channels/src/types.rs:20-21]().
*   **Registry**: Managed via the `BridgeManager` [crates/openfang-channels/src/bridge.rs:1-50]().

### ChannelBridge
The wiring layer that connects the `OpenFangKernel` to the `openfang-channels` crate. It implements the `ChannelBridgeHandle` trait to allow bidirectional communication.
*   **Implementation**: `KernelBridgeAdapter` in [crates/openfang-api/src/channel_bridge.rs:67-112]().
*   **Key Function**: `send_message` routes text from a chat platform into the kernel's agent loop [crates/openfang-api/src/channel_bridge.rs:74-85]().

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "User Interaction (Natural Language Space)"
        U["User on Telegram"] -- "Sends '/ask Jarvis ...'" --> T["Telegram Bot API"]
    end

    subgraph "Code Entity Space"
        T -- "HTTP Webhook / Long Poll" --> TA["TelegramAdapter (telegram.rs)"]
        TA -- "ChannelMessage" --> BM["BridgeManager (bridge.rs)"]
        BM -- "ChannelBridgeHandle::send_message()" --> KBA["KernelBridgeAdapter (channel_bridge.rs)"]
        KBA -- "kernel.send_message()" --> K["OpenFangKernel (kernel.rs)"]
        K -- "run_agent_loop()" --> AL["AgentLoop (agent_loop.rs)"]
    end
```
**Sources**: [crates/openfang-api/src/channel_bridge.rs:1-112](), [crates/openfang-channels/src/bridge.rs:1-130](), [crates/openfang-kernel/src/kernel.rs:60-151](), [crates/openfang-channels/src/telegram.rs:41-54]()

---

## LLM & Intelligence

### LlmDriver
A trait that provides a standard interface for interacting with different LLM providers (OpenAI, Anthropic, Groq, Ollama, etc.).
*   **Implementation**: `LlmDriver` trait in [crates/openfang-runtime/src/llm_driver.rs:11-25]().
*   **Stubbing**: A `StubDriver` is used when no providers are configured to provide user-friendly errors [crates/openfang-kernel/src/kernel.rs:46-58]().
*   **Specialized Drivers**: For example, `GeminiDriver` handles Google's unique `systemInstruction` and `thoughtSignature` logic [crates/openfang-runtime/src/drivers/gemini.rs:23-40]().

### ModelCatalog
A registry of all known LLM models (130+), their capabilities (tool use, vision), and their pricing.
*   **Implementation**: `ModelCatalog` struct in [crates/openfang-runtime/src/model_catalog.rs:20-51]().
*   **Auth Detection**: Automatically detects configured API keys via environment variables or specialized probes for CLI-based models like Claude Code [crates/openfang-runtime/src/model_catalog.rs:57-117]().

### WebToolsContext
A shared context providing web search and fetch capabilities to agents, supporting multiple providers with automatic fallback.
*   **Implementation**: `WebToolsContext` in [crates/openfang-runtime/src/web_search.rs:25-28]().
*   **Search Priority**: Tavily → Brave → Perplexity → Searxng → DuckDuckGo [crates/openfang-runtime/src/web_search.rs:72-112]().

---

## Specialized Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Hands** | Pre-configured autonomous capability packages (e.g., "Infisical Sync") that bundle definitions and dependencies. | [crates/openfang-hands/src/registry.rs:39-44]() |
| **MCP** | Model Context Protocol; allows agents to connect to external tool servers via stdio, SSE, or Streamable HTTP. | [crates/openfang-runtime/src/mcp.rs:1-10]() |
| **Taint Tracking** | Security mechanism to prevent data exfiltration (`net_fetch`) or shell injection (`shell_exec`) from untrusted LLM outputs. | [crates/openfang-runtime/src/tool_runner.rs:37-85]() |
| **Phantom Action** | A hallucination where the LLM claims to have sent/posted a message without actually calling a tool. | [crates/openfang-runtime/src/agent_loop.rs:70-87]() |
| **Silent Token** | Special tokens like `NO_REPLY` or `[silent]` that signal the agent loop to terminate without sending a message to the user. | [crates/openfang-runtime/src/agent_loop.rs:91-94]() |
| **Thought Signature** | Metadata required by Gemini 2.5+ thinking models to preserve reasoning context in conversation history. | [crates/openfang-runtime/src/drivers/gemini.rs:69-89]() |

**Diagram: Hands & Skills Registry Mapping**
```mermaid
graph TD
    subgraph "Registry Space"
        HR["HandRegistry (registry.rs)"]
        SR["SkillRegistry (registry.rs)"]
    end

    subgraph "Filesystem Space"
        HT["HAND.toml"] -- "parsed by" --> HR
        SM["SKILL.md"] -- "loaded by" --> SR
    end

    HR -- "spawns" --> A["AgentManifest (agent.rs)"]
    SR -- "provides" --> T["ToolDefinition (tool.rs)"]
```

**Sources**: [crates/openfang-kernel/src/kernel.rs:60-151](), [crates/openfang-runtime/src/tool_runner.rs:1-127](), [crates/openfang-runtime/src/agent_loop.rs:1-167](), [crates/openfang-hands/src/registry.rs:1-140](), [crates/openfang-runtime/src/mcp.rs:1-85](), [crates/openfang-runtime/src/drivers/gemini.rs:1-121]()