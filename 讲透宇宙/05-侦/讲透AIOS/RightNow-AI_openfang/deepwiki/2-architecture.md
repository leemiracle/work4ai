<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 2 Architecture · fetched 2026-11-16 -->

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

