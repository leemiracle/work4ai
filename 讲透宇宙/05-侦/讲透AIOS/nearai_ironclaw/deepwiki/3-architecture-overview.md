<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/reborn-extension-surfaces/SKILL.md](.claude/skills/reborn-extension-surfaces/SKILL.md)
- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/README.md](crates/README.md)
- [crates/app/ironclaw_architecture_tests/Cargo.toml](crates/app/ironclaw_architecture_tests/Cargo.toml)
- [crates/app/ironclaw_architecture_tests/tests/reborn_dependency_boundaries.rs](crates/app/ironclaw_architecture_tests/tests/reborn_dependency_boundaries.rs)
- [crates/app/ironclaw_architecture_tests/tests/reborn_restructure_baselines.rs](crates/app/ironclaw_architecture_tests/tests/reborn_restructure_baselines.rs)
- [crates/app/ironclaw_architecture_tests/tests/telegram_extension_gates.rs](crates/app/ironclaw_architecture_tests/tests/telegram_extension_gates.rs)
- [crates/app/ironclaw_composition/src/runtime.rs](crates/app/ironclaw_composition/src/runtime.rs)
- [crates/app/ironclaw_composition/src/runtime/tests/core.rs](crates/app/ironclaw_composition/src/runtime/tests/core.rs)
- [crates/app/ironclaw_composition/tests/first_party_manifest_v3_parity.rs](crates/app/ironclaw_composition/tests/first_party_manifest_v3_parity.rs)
- [crates/contracts/ironclaw_extension_contracts/src/channel.rs](crates/contracts/ironclaw_extension_contracts/src/channel.rs)
- [crates/domains/ironclaw_notifications/README.md](crates/domains/ironclaw_notifications/README.md)
- [crates/domains/ironclaw_notifications/src/store.rs](crates/domains/ironclaw_notifications/src/store.rs)
- [crates/domains/ironclaw_notifications/src/types.rs](crates/domains/ironclaw_notifications/src/types.rs)
- [crates/domains/ironclaw_notifications/tests/notification_inbox_store_contract.rs](crates/domains/ironclaw_notifications/tests/notification_inbox_store_contract.rs)
- [crates/extensions/ironclaw_extension_host/Cargo.toml](crates/extensions/ironclaw_extension_host/Cargo.toml)
- [crates/extensions/ironclaw_extension_host/src/lifecycle.rs](crates/extensions/ironclaw_extension_host/src/lifecycle.rs)
- [crates/extensions/ironclaw_extension_host/src/test_support.rs](crates/extensions/ironclaw_extension_host/src/test_support.rs)
- [crates/extensions/ironclaw_extension_host/tests/lifecycle_contract.rs](crates/extensions/ironclaw_extension_host/tests/lifecycle_contract.rs)
- [crates/extensions/packages/telegram/manifest.toml](crates/extensions/packages/telegram/manifest.toml)
- [crates/product/ironclaw_assistant/README.md](crates/product/ironclaw_assistant/README.md)
- [crates/product/ironclaw_assistant/src/lib.rs](crates/product/ironclaw_assistant/src/lib.rs)
- [crates/product/ironclaw_assistant/src/run_delivery.rs](crates/product/ironclaw_assistant/src/run_delivery.rs)
- [crates/product/ironclaw_assistant/src/run_delivery/observer.rs](crates/product/ironclaw_assistant/src/run_delivery/observer.rs)
- [crates/product/ironclaw_assistant/src/run_delivery/triggered.rs](crates/product/ironclaw_assistant/src/run_delivery/triggered.rs)
- [crates/product/ironclaw_assistant/src/run_outcome_observer.rs](crates/product/ironclaw_assistant/src/run_outcome_observer.rs)
- [crates/product/ironclaw_assistant/tests/run_delivery_contract.rs](crates/product/ironclaw_assistant/tests/run_delivery_contract.rs)
- [scripts/ci/composition-budget.toml](scripts/ci/composition-budget.toml)
- [tests/integration/delivery_user_journeys.rs](tests/integration/delivery_user_journeys.rs)
- [tests/integration/extension_delivery.rs](tests/integration/extension_delivery.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the IronClaw **Reborn** architecture, describing the major subsystems, crate layering, component relationships, and data flow through the unified runtime. Reborn represents a modular, capability-based microkernel model designed for secure agent execution, state persistence, and dynamic extension hosting `[docs/reborn/target-architecture/PROPOSAL.md:14-20]()`.

This is a parent page. For detailed initialization, see [Application Bootstrap and Initialization](#3.1). For the agent's internal execution model, see [Agent System Architecture](#3.2). For multi-channel input routing, see [Channel System Architecture](#3.3). For capability and tool mechanics, see [Tool System Architecture](#3.4). For storage backends, see [Data and Persistence Architecture](#3.5).

Sources:
- `[docs/reborn/target-architecture/PROPOSAL.md:14-20]()`
- `[crates/app/ironclaw_composition/src/runtime.rs:1-21]()`

---

## The Reborn Composition Root

The `ironclaw_composition` crate serves as the integration root for the workspace, assembling low-level substrates, kernel primitives, and product surfaces into a unified execution handle (`RebornRuntime`) `[crates/app/ironclaw_composition/src/runtime.rs:10-20]`.

### Natural Language to Code Entity Mapping (Composition)

The following diagram bridges high-level system concepts to the specific Rust entities and crate families that implement them within the Reborn runtime assembly.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMessage["User Inbound Message"]
        ToolExecution["Tool Execution & Dispatch"]
        WorkspaceMemory["Workspace Memory & Files"]
        SecurityPolicy["Security & Capability Policy"]
    end

    subgraph "Code Entity Space"
        Runtime["RebornRuntime (ironclaw_composition/runtime.rs)"]
        Coordinator["TurnCoordinator (ironclaw_turns)"]
        Host["HostRuntime (ironclaw_host_runtime)"]
        Substrate["CompositeRootFilesystem (ironclaw_filesystem)"]
        PolicyEngine["BuiltinCapabilityPolicy (ironclaw_composition)"]
    end

    UserMessage -- "inbound routing" --> Runtime
    Runtime -- "submits via" --> Coordinator
    Coordinator -- "triggers" --> Host
    ToolExecution -- "dispatched through" --> Host
    WorkspaceMemory -- "persisted via" --> Substrate
    SecurityPolicy -- "enforced by" --> PolicyEngine
```

Sources:
- `[crates/app/ironclaw_composition/src/runtime.rs:1-21]()`
- `[crates/AGENTS.md:31-44]()`

---

## System Architecture: The Ten Families

IronClaw Reborn organizes its codebase into ten distinct crate families under `crates/`, each representing a defined layer in a strictly enforced dependency matrix `[crates/AGENTS.md:31-31]()`.

### Natural Language to Code Entity Mapping (Layering)

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        ProductWorkflow["Product Assistant & UI"]
        AgentLoop["Autonomous Reasoning Loop"]
        KernelAuthority["Kernel Authority & Mediation"]
        SubstrateMechanisms["Storage, Secrets & Network"]
    end

    subgraph "Code Entity Space"
        Prod["ironclaw_assistant (product/)"]
        Loop["ironclaw_agent_loop (loop/)"]
        Kernel["ironclaw_host_runtime (kernel/)"]
        Turns["ironclaw_turns (kernel/)"]
        Sub["ironclaw_filesystem (substrates/)"]
        Sec["ironclaw_secrets (substrates/)"]
    end

    ProductWorkflow --> Prod
    Prod --> Turns
    Turns --> Loop
    Loop --> Kernel
    Kernel --> Sub
    Kernel --> Sec
```

Sources:
- `[crates/AGENTS.md:31-70]()`
- `[crates/app/ironclaw_architecture_tests/tests/reborn_dependency_boundaries.rs:150-156]()`

---

## Major Subsystems and Child Pages

### 1. Application Bootstrap and Initialization
The startup sequence configures runtime build phases, parses environment and TOML configurations, initializes logging and observability sinks, and constructs the Reborn runtime graph. For details, see [Application Bootstrap and Initialization](#3.1).

Sources:
- `[crates/app/ironclaw_composition/src/runtime.rs:10-16]()`

### 2. Agent System Architecture
Agent execution centers around the core reasoning engine, managing loop states, run profile configuration ports, and driver-host integration contracts. For details, see [Agent System Architecture](#3.2).

Sources:
- `[crates/product/ironclaw_assistant/src/lib.rs:10-22]()`

### 3. Channel System Architecture
Handles multi-channel inbound messages and outbound delivery resolution, supporting adapters for webhooks, messaging platforms, and REPL streams. For details, see [Channel System Architecture](#3.3).

Sources:
- `[tests/integration/extension_delivery.rs:5-18]()`

### 4. Tool System Architecture
Defines the `HostRuntime` abstraction, capability dispatch, tool domains (first-party, WASM, MCP, scripts), and execution plumbing. For details, see [Tool System Architecture](#3.4).

Sources:
- `[crates/app/ironclaw_composition/src/runtime.rs:115-125]()`

### 5. Data and Persistence Architecture
Manages dual database backends (PostgreSQL and libSQL), filesystem substrates, and thread/turn persistence models. For details, see [Data and Persistence Architecture](#3.5).

Sources:
- `[crates/AGENTS.md:35-38]()`

---

## Deployment and Safety Profiles

Reborn uses **Deployment Profiles** to enforce capability constraints and storage policies across environments, managed via composition configuration rules `[crates/app/ironclaw_composition/src/runtime.rs:125-135]()`.

| Profile | Security Enforcement | Primary Storage Backend | Target Environment |
| :--- | :--- | :--- | :--- |
| `LocalDev` | Permissive / Local | libSQL (Local Filesystem) | Local development and testing |
| `Production` | Strict / Isolated | PostgreSQL | Multi-tenant cloud installations |
| `HostedSingleTenant` | Strict / Scoped | libSQL or PostgreSQL | Managed single-user nodes |

Sources:
- `[crates/app/ironclaw_composition/src/runtime.rs:125-135]()`
- `[crates/AGENTS.md:39-40]()`

---

## Data Flow: From Message to Action

The sequence below illustrates how an inbound message transitions through product surfaces, turn coordination, and kernel-mediated tool execution.

```mermaid
sequenceDiagram
    participant Adapter as "Channel Adapter (extensions/)"
    participant Surface as "DefaultProductSurface (ironclaw_assistant)"
    participant TC as "TurnCoordinator (ironclaw_turns)"
    participant HR as "HostRuntime (ironclaw_host_runtime)"
    participant Lane as "WasmLane / Sandbox (lanes/)"

    Adapter->>Surface: submit_inbound_message()
    Surface->>TC: submit_turn(SubmitTurnRequest)
    TC->>TC: Verify ActiveLock & IdempotencyLedger
    TC->>HR: request_capability(CapabilityId)
    HR->>HR: Authorize & Evaluate Policy
    HR->>Lane: Execute invocation
    Lane-->>HR: Return Result
    HR-->>TC: Sanitized Execution Outcome
    TC-->>Surface: Turn Completion & Run Deliveries
    Surface-->>Adapter: Coordinated Reply Publication
```

Sources:
- `[crates/product/ironclaw_assistant/src/run_delivery/observer.rs:2-10]()`
- `[crates/AGENTS.md:46-51]()`

---

