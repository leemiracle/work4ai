<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 3 Rust Core Engine · fetched 2026-11-16 -->

# Rust Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-full.yml](.github/workflows/ci-full.yml)
- [.github/workflows/ci-lite.yml](.github/workflows/ci-lite.yml)
- [.github/workflows/e2e-reusable.yml](.github/workflows/e2e-reusable.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [app/package.json](app/package.json)
- [crates/openhuman-app/src/lib.rs](crates/openhuman-app/src/lib.rs)
- [crates/openhuman-app/src/main.rs](crates/openhuman-app/src/main.rs)
- [crates/openhuman-core/src/agent/README.md](crates/openhuman-core/src/agent/README.md)
- [crates/openhuman-core/src/agent/harness_init/mod.rs](crates/openhuman-core/src/agent/harness_init/mod.rs)
- [crates/openhuman-core/src/agent/harness_init/ops.rs](crates/openhuman-core/src/agent/harness_init/ops.rs)
- [crates/openhuman-core/src/agent/harness_init/registry.rs](crates/openhuman-core/src/agent/harness_init/registry.rs)
- [crates/openhuman-core/src/agent/tinyagents/README.md](crates/openhuman-core/src/agent/tinyagents/README.md)
- [crates/openhuman-core/src/core/jsonrpc.rs](crates/openhuman-core/src/core/jsonrpc.rs)
- [crates/openhuman-core/src/core/runtime/builder.rs](crates/openhuman-core/src/core/runtime/builder.rs)
- [crates/openhuman-core/src/core/runtime/context.rs](crates/openhuman-core/src/core/runtime/context.rs)
- [crates/openhuman-core/src/inference/README.md](crates/openhuman-core/src/inference/README.md)
- [crates/openhuman-core/src/inference/mod.rs](crates/openhuman-core/src/inference/mod.rs)
- [crates/openhuman-core/src/inference/provider/mod.rs](crates/openhuman-core/src/inference/provider/mod.rs)
- [crates/openhuman-core/src/memory/guard/mod.rs](crates/openhuman-core/src/memory/guard/mod.rs)
- [crates/openhuman-core/src/security/README.md](crates/openhuman-core/src/security/README.md)
- [crates/openhuman-core/src/skills/catalog/README.md](crates/openhuman-core/src/skills/catalog/README.md)
- [crates/openhuman-core/src/skills/catalog/mod.rs](crates/openhuman-core/src/skills/catalog/mod.rs)
- [crates/openhuman-core/src/skills/catalog/stub.rs](crates/openhuman-core/src/skills/catalog/stub.rs)
- [crates/openhuman-core/src/web_chat/event_bus.rs](crates/openhuman-core/src/web_chat/event_bus.rs)
- [crates/openhuman-core/src/web_chat/mod.rs](crates/openhuman-core/src/web_chat/mod.rs)
- [crates/openhuman-core/src/web_chat/run_task.rs](crates/openhuman-core/src/web_chat/run_task.rs)
- [crates/openhuman-core/src/web_chat/types.rs](crates/openhuman-core/src/web_chat/types.rs)
- [crates/openhuman-embed/README.md](crates/openhuman-embed/README.md)
- [crates/openhuman-embed/src/harness/error.rs](crates/openhuman-embed/src/harness/error.rs)
- [crates/openhuman-embed/src/harness/mod.rs](crates/openhuman-embed/src/harness/mod.rs)
- [crates/openhuman-embed/tests/harness_embed.rs](crates/openhuman-embed/tests/harness_embed.rs)
- [package.json](package.json)
- [scripts/kernel-floor.limits](scripts/kernel-floor.limits)

</details>



The Rust Core Engine (`openhuman-core`, package `openhuman`) is the central intelligence, CLI entrypoint, and backend orchestration layer of the OpenHuman system [AGENTS.md:17-20](). It provides a transport-agnostic controller framework, enabling domain logic to be executed via an Axum-based JSON-RPC 2.0 server, a terminal Command-Line Interface (CLI), or an embedded library facade [crates/openhuman-core/src/core/jsonrpc.rs:1-17](), [crates/openhuman-core/src/core/cli.rs:1-25]().

The core manages the agent harness, memory knowledge tree, inference provider factory, security policies, and encrypted credentials [crates/openhuman-core/src/inference/README.md:1-4](), [crates/openhuman-core/src/agent/tinyagents/README.md:1-5](). It acts as the process-wide backend for the Tauri desktop shell, mobile clients, and terminal UI [AGENTS.md:3-8]().

## Architectural Overview & Runtime Composition

The core engine is built around runtime composition via `CoreBuilder`, `ServiceSet`, and `DomainSet` [crates/openhuman-core/src/core/runtime/builder.rs:1-30](), utilizing a controller-dispatcher pattern where domain features register their schemas and handlers into a central registry [crates/openhuman-core/src/core/all.rs:1-50]().

Title: Core Dispatch and Runtime Architecture
```mermaid
graph TD
    subgraph "Interface_Layer"
        CLI["crates/openhuman-core/src/core/cli.rs"] -- "run_from_cli_args()" --> DISPATCH["crates/openhuman-core/src/core/dispatch.rs"]
        RPC["crates/openhuman-core/src/core/jsonrpc.rs"] -- "rpc_handler()" --> DISPATCH
    end

    subgraph "Runtime_Composition"
        DISPATCH --> BUILDER["crates/openhuman-core/src/core/runtime/builder.rs"]
        BUILDER --> SERVICES["ServiceSet"]
        BUILDER --> DOMAINS["DomainSet"]
    end

    subgraph "Domain_Registry"
        SERVICES --> ALL_REG["crates/openhuman-core/src/core/all.rs"]
        ALL_REG --> AGENT_DOMAIN["agent_*"]
        ALL_REG --> MEMORY_DOMAIN["memory_*"]
        ALL_REG --> CONFIG_DOMAIN["config_*"]
    end
```
Sources: [crates/openhuman-core/src/core/dispatch.rs:1-50](), [crates/openhuman-core/src/core/jsonrpc.rs:1-40](), [crates/openhuman-core/src/core/runtime/builder.rs:1-35](), [crates/openhuman-core/src/core/all.rs:1-60]()

## JSON-RPC Server, Controller Registry & RPC Contracts

The core exposes an HTTP server handling JSON-RPC 2.0 requests (`POST /rpc`), Server-Sent Events (`GET /events`), schema inspection (`/schema`), and health checks (`/health`) [crates/openhuman-core/src/core/jsonrpc.rs:1-30](). Controllers are registered in `crates/openhuman-core/src/core/all.rs` using `ControllerSchema` and `RegisteredController` definitions [crates/openhuman-core/src/core/all.rs:1-45](). 

Parameter validation is handled through `validate_params` returning structured `RpcOutcome` results, backed by shared DTO contracts in `openhuman-rpc` [AGENTS.md:21-22]().

For details, see [JSON-RPC Server, Controller Registry & RPC Contracts](#3.1).

Sources: [crates/openhuman-core/src/core/jsonrpc.rs:1-50](), [crates/openhuman-core/src/core/all.rs:1-50]()

## Configuration System

Configuration is managed via `Config::load_or_init()`, supporting multi-user workspace scoping, environment-variable overlays, and atomic TOML persistence [AGENTS.md:126-133](). Configuration operations handle loading, snapshots, and resets, exposing a safe client configuration snapshot to the user interface.

For details, see [Configuration System](#3.2).

Sources: [AGENTS.md:126-133]()

## Security, Autonomy Policy, Credentials & Sandboxing

The security subsystem enforces `SecurityPolicy` rules, command classification, autonomy approval gates, and sandbox backends [AGENTS.md:134-144](). It manages credential profiles within an encrypted keyring store, PII scrubbing, egress control, and prompt-injection defense mechanisms.

For details, see [Security, Autonomy Policy, Credentials & Sandboxing](#3.3).

Sources: [AGENTS.md:134-144]()

## Event Bus, Socket.IO, HTTP Host & Platform Services

Process-wide communication relies on the centralized `BUS` for `DomainEvent` publish/subscribe patterns and typed request/response handling [crates/openhuman-core/src/web_chat/event_bus.rs:1-25](). The hosting layer includes Socket.IO communication loops, HTTP hosting surfaces, platform services (health checks, diagnostics, cost accounting, updates, connectivity), and the notifications bus.

For details, see [Event Bus, Socket.IO, HTTP Host & Platform Services](#3.4).

Sources: [crates/openhuman-core/src/web_chat/event_bus.rs:1-30]()

---

