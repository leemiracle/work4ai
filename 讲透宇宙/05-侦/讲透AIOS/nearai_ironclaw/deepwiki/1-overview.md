<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.githooks/pre-commit](.githooks/pre-commit)
- [CLAUDE.md](CLAUDE.md)
- [FEATURE_PARITY.md](FEATURE_PARITY.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/README.md](crates/README.md)

</details>



This document provides a high-level introduction to IronClaw: its purpose, design philosophy, core architecture, and key capabilities. IronClaw is a secure, self-expanding personal AI assistant implemented in Rust, designed to operate as a single binary with defense-in-depth security and dynamic extensibility [README.md:5-9]().

The project operates entirely on the **Reborn** architecture, a unified runtime that replaces legacy monolithic structures with a contract-driven, multi-crate workspace focused on kernel-mediated security and robust background execution [crates/README.md:3-7]().

Sources: [README.md:1-10](), [crates/README.md:1-15]()

## What is IronClaw

IronClaw acts as an agentic AI orchestrator that protects user data while expanding its capabilities through a robust tool and channel ecosystem [README.md:70-79](). It supports multiple LLM backends [.env.example:5-7](), provides a sandboxed environment for untrusted code execution [README.md:85-88](), and features a unified **Reborn** runtime based on durable event logs and state-machine-driven turns [crates/README.md:15-37]().

**Core Architecture Components:**

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| CLI Entrypoint | `ironclaw_cli` (`crates/app/ironclaw_cli`) | The primary binary providing the `ironclaw` command and subcommands [crates/README.md:62](). |
| Composition Root | `ironclaw_composition` (`crates/app/ironclaw_composition`) | Assembles the runtime, storage, and identity layers into a unified orchestrator [crates/README.md:62](). |
| Turn Coordinator | `TurnCoordinator` (`crates/kernel/ironclaw_turns`) | Manages the lifecycle of agentic turns via process journaling [crates/README.md:57](). |
| Capability Host | `CapabilityHost` (`crates/kernel/ironclaw_capabilities`) | Dispatches tool calls to specific runtime lanes (WASM, MCP, Scripts) [crates/README.md:57](). |
| Agent Loop | `AgentLoopExecutor` (`crates/loop/ironclaw_agent_loop`) | Implements the reasoning engine and tool-selection logic [crates/README.md:59](). |
| Persistence | `RootFilesystem` (`crates/substrates/ironclaw_filesystem`) | Provides a virtualized path-based substrate for workspace storage [crates/README.md:54](). |
| Safety & Sanitization | `ironclaw_safety` (`crates/substrates/ironclaw_safety`) | Pattern detection, leak prevention, and input validation [crates/README.md:54](). |
| Sandbox | `wasmtime` / `ironclaw_wasm` (`crates/lanes/ironclaw_wasm`) | Isolated WebAssembly runtime for untrusted tools [crates/README.md:58](). |

Sources: [crates/README.md:43-63](), [.env.example:5-10]()

## Core Design Principles

### Data Sovereignty
All user data is stored locally in an encrypted database [README.md:74-75](). Secrets are managed via `SecretsStore` (`crates/substrates/ironclaw_secrets`), which integrates with the OS keychain or local encrypted storage [crates/README.md:54]().

### Security in Depth
- **Kernel Perimeter**: The `ironclaw_host_api` (`crates/contracts/host_api`) defines the security boundary, ensuring capabilities are granted via explicit leases [crates/README.md:53]().
- **WASM Sandbox**: Tools run in `wasmtime` containers with restricted filesystem and network access [README.md:85-88]().
- **Credential Firewall**: Secrets are never exposed to LLMs or tools; they are injected at the host boundary just-in-time [README.md:86-87]().
- **Safety Layer**: The `ironclaw_safety` crate implements leak detection to protect against accidental PII and secret exposure [crates/README.md:54]().

### Self-Expanding Capabilities
IronClaw supports dynamic extension through:
- **Extension Host**: Hot-loads WASM tools and channels without restarts [crates/README.md:60]().
- **MCP Integration**: Connects to Model Context Protocol servers via `ironclaw_mcp` (`crates/lanes/mcp`) [crates/README.md:58]().
- **Skill System**: Injects specialized instructions from discovered skill definitions (`ironclaw_skills` under `crates/domains/ironclaw_skills`) [crates/README.md:56]().

Sources: [README.md:70-111](), [crates/README.md:15-63]()

## System Architecture Overview

The Reborn architecture unifies all components into a durable, event-driven runtime mapped across ten family directories under `crates/` [crates/README.md:3-7]().

Title: "System Architecture and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Product Surface [crates/product/]"
        CLI["ironclaw_cli<br/>(crates/app/ironclaw_cli)"]
        WEB["ironclaw_webui<br/>(crates/product/ironclaw_webui)"]
        INGRESS["ironclaw_host_ingress<br/>(crates/product/ironclaw_host_ingress)"]
    end
    
    subgraph "Composition & Kernel [crates/kernel/]"
        COMP["ironclaw_composition<br/>(crates/app/ironclaw_composition)"]
        TC["TurnCoordinator<br/>(crates/kernel/ironclaw_turns)"]
        CH["CapabilityHost<br/>(crates/kernel/ironclaw_capabilities)"]
    end
    
    subgraph "Agent Reasoning [crates/loop/]"
        LOOP["AgentLoopExecutor<br/>(crates/loop/ironclaw_agent_loop)"]
        LLM["ProviderGateway<br/>(crates/domains/ironclaw_llm)"]
    end
    
    subgraph "Execution Lanes [crates/lanes/]"
        WASM_LANE["ironclaw_wasm<br/>(crates/lanes/ironclaw_wasm)"]
        MCP_LANE["ironclaw_mcp<br/>(crates/lanes/ironclaw_mcp)"]
        SANDBOX["ironclaw_sandbox<br/>(crates/lanes/ironclaw_sandbox)"]
    end
    
    subgraph "Substrates & Storage [crates/substrates/]"
        FS["RootFilesystem<br/>(crates/substrates/ironclaw_filesystem)"]
        SEC["SecretsStore<br/>(crates/substrates/ironclaw_secrets)"]
        DB["LibsqlRuntime<br/>(crates/substrates/ironclaw_libsql_runtime)"]
    end

    CLI --> COMP
    WEB --> COMP
    INGRESS --> COMP
    
    COMP --> TC
    TC --> LOOP
    LOOP --> LLM
    LOOP --> CH
    
    CH --> WASM_LANE
    CH --> MCP_LANE
    CH --> SANDBOX
    
    COMP --> FS
    COMP --> SEC
    COMP --> DB
```

Sources: [crates/README.md:43-63](), [crates/AGENTS.md:31-45]()

## Component Initialization Flow

IronClaw follows a guided onboarding and component wire-up sequence to provision the local environment and bind execution ports.

Title: "Runtime Initialization and Onboarding Flow"
```mermaid
graph TD
    START["ironclaw onboard"] --> WIZARD["Interactive Wizard<br/>(ironclaw_cli)"]
    
    subgraph "Provisioning Phase"
        DB_SETUP["Initialize Database<br/>(ironclaw_libsql_runtime)"]
        SEC_SETUP["Generate Master Key<br/>(ironclaw_secrets)"]
        LLM_SETUP["Configure LLM Provider<br/>(ironclaw_llm)"]
        WEB_SETUP["Generate WebUI Token<br/>(ironclaw_webui)"]
    end
    
    WIZARD --> DB_SETUP --> SEC_SETUP --> LLM_SETUP --> WEB_SETUP
    
    WEB_SETUP --> RUNTIME_START["ironclaw serve / run"]
    
    subgraph "Runtime Bootstrap"
        LOAD_CONFIG["Load Configuration<br/>(ironclaw_config)"]
        WIRE_SUBSTRATE["Assemble Substrate<br/>(ironclaw_composition)"]
        BOOT_EXT["Load First-Party Extensions<br/>(crates/extensions/)"]
        START_LOOPS["Start Heartbeat & Triggers<br/>(ironclaw_triggers)"]
    end
    
    RUNTIME_START --> LOAD_CONFIG --> WIRE_SUBSTRATE --> BOOT_EXT --> START_LOOPS
```

Sources: [README.md:40-66](), [crates/README.md:43-63]()

## Key Capabilities and Crate Families

IronClaw organizes its codebase into ten distinct family directories under `crates/`, ensuring clean separation of concerns and mechanical layer enforcement [crates/AGENTS.md:31-45]():

1. **`contracts/`**: Neutral vocabulary and port definitions (`host_api`, `common`, `prompt_envelope`, `loop_contracts`) [crates/README.md:53]().
2. **`substrates/`**: Privileged mechanisms mediated by the kernel (`filesystem`, `libsql_runtime`, `secrets`, `network`, `safety`, `observability`) [crates/README.md:54]().
3. **`events/`**: Append-only evidence logs, stores, and projections (`event_log`, `event_store`, `event_projections`, `event_streams`) [crates/README.md:55]().
4. **`domains/`**: Typed record and service owners (`threads`, `conversations`, `triggers`, `memory`, `skills`, `auth`, `llm`, `outbound`) [crates/README.md:56]().
5. **`kernel/`**: The authority perimeter managing trust, authorization, approvals, capabilities, processes, and turns [crates/README.md:57]().
6. **`lanes/`**: Execution mechanisms for already-authorized work (`wasm`, `wasm_limiter`, `mcp`, `sandbox`) [crates/README.md:58]().
7. **`loop/`**: Agent reasoning behavior and hosting (`agent_loop`, `loop_host`, `turn_runner`, `hooks`) [crates/README.md:59]().
8. **`extensions/`**: Package management, generic host, and packaged integrations under `packages/` [crates/README.md:60]().
9. **`product/`**: User-facing services and transports (`assistant`, `operator`, `openai_compat`, `webui`, `host_ingress`) [crates/README.md:61]().
10. **`app/`**: Composition root, CLI binary (`ironclaw`), configuration, and architecture boundary tests [crates/README.md:62]().

Sources: [crates/AGENTS.md:31-45](), [crates/README.md:43-63]()

---

