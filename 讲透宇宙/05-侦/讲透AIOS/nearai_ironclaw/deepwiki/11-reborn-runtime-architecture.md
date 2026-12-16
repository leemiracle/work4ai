<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 11 Reborn Runtime Architecture · fetched 2026-11-16 -->

# Reborn Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app/ironclaw_architecture_tests/tests/reborn_restructure_baselines.rs](crates/app/ironclaw_architecture_tests/tests/reborn_restructure_baselines.rs)
- [crates/app/ironclaw_composition/src/runtime.rs](crates/app/ironclaw_composition/src/runtime.rs)
- [crates/app/ironclaw_composition/src/runtime/tests/core.rs](crates/app/ironclaw_composition/src/runtime/tests/core.rs)
- [crates/domains/ironclaw_notifications/README.md](crates/domains/ironclaw_notifications/README.md)
- [crates/domains/ironclaw_notifications/src/store.rs](crates/domains/ironclaw_notifications/src/store.rs)
- [crates/domains/ironclaw_notifications/src/types.rs](crates/domains/ironclaw_notifications/src/types.rs)
- [crates/domains/ironclaw_notifications/tests/notification_inbox_store_contract.rs](crates/domains/ironclaw_notifications/tests/notification_inbox_store_contract.rs)
- [crates/product/ironclaw_assistant/README.md](crates/product/ironclaw_assistant/README.md)
- [crates/product/ironclaw_assistant/src/lib.rs](crates/product/ironclaw_assistant/src/lib.rs)
- [crates/product/ironclaw_assistant/src/run_delivery.rs](crates/product/ironclaw_assistant/src/run_delivery.rs)
- [crates/product/ironclaw_assistant/src/run_delivery/observer.rs](crates/product/ironclaw_assistant/src/run_delivery/observer.rs)
- [crates/product/ironclaw_assistant/src/run_delivery/triggered.rs](crates/product/ironclaw_assistant/src/run_delivery/triggered.rs)
- [crates/product/ironclaw_assistant/src/run_outcome_observer.rs](crates/product/ironclaw_assistant/src/run_outcome_observer.rs)
- [crates/product/ironclaw_assistant/tests/run_delivery_contract.rs](crates/product/ironclaw_assistant/tests/run_delivery_contract.rs)
- [scripts/ci/composition-budget.toml](scripts/ci/composition-budget.toml)

</details>



The Reborn runtime represents the unified, active execution environment for IronClaw. It is designed to be a narrow, stable public surface for downstream callers, abstracting away the complexities of its internal components. This page provides a high-level overview of the Reborn runtime's architecture, focusing on its composition layer, host runtime, turn coordination, capability dispatch, and event system.

The `ironclaw_composition` crate serves as the integration root, assembling various services and components into a cohesive runtime [crates/app/ironclaw_composition/src/runtime.rs:1-21](). It exposes a simplified API through the `RebornRuntime` handle, ensuring that callers interact with the system at a task level rather than directly managing internal components like `TurnCoordinator` or `SessionThreadService` [crates/app/ironclaw_composition/src/runtime.rs:10-20]().

### Reborn Runtime Architecture and Entity Map
```mermaid
graph TD
    subgraph "App Layer [ironclaw_composition]"
        RR["RebornRuntime"]
        BRR["build_reborn_runtime"]
    end

    subgraph "Turn Runner Layer"
        TR["TurnRunner"]
        LH["HostManagedModelGateway"]
    end

    subgraph "Kernel Layer"
        TC["TurnCoordinator"]
        HR["DefaultHostRuntime"]
        CH["CapabilityHost"]
    end

    subgraph "Product / Assistant Layer"
        PS["DefaultProductSurface"]
        IS["RunOutcomeProcessCommitObserver"]
    end

    BRR --> RR
    RR --> TC
    TC --> TR
    TR --> HR
    HR --> CH
    RR -.-> PS
    PS -.-> IS
```
**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:1-21]()

## Composition Layer and Runtime Wiring

The composition layer, primarily implemented within the `ironclaw_composition` crate, is responsible for assembling and wiring together the various services that constitute the Reborn runtime. This includes storage, authentication, identity management, and the core agent runner loop [crates/app/ironclaw_composition/src/runtime.rs:1-8](). The `build_reborn_runtime` factory function is the main entry point for constructing and starting the runtime [crates/app/ironclaw_composition/src/runtime.rs:10-16]().

The composition layer also handles different deployment profiles, runtime input configurations, and composition budget ratchets enforced by build checks [scripts/ci/composition-budget.toml:1-12]().

For details, see [Composition Layer and Runtime Wiring](#11.1).

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:1-21](), [scripts/ci/composition-budget.toml:1-12]()

## Host Runtime and Capability Dispatch

The Host Runtime (`ironclaw_host_runtime`) provides the stable contract that upper Reborn services build against. It surfaces the `HostRuntime` trait, which defines the interface for interacting with capabilities, tool execution, and resource gating. The `DefaultHostRuntime` implementation wraps the core `CapabilityHost` and coordinates suspension gates for approvals, authentication, and resource quotas [crates/app/ironclaw_composition/src/runtime.rs:117-123]().

Capability dispatch enforces trust classes, handles runtime obligations, and validates wiring parity across execution lanes before invocation.

For details, see [Host Runtime and Capability Dispatch](#11.2).

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:117-123]()

## Turn Coordinator and Process Journal

The `TurnCoordinator` and `TurnRunner` components manage the lifecycle of agent turns, supporting submission, resumption, retry, and cancellation actions [crates/app/ironclaw_composition/src/runtime.rs:109-114](). 

The `ProcessJournalStore` acts as the durable lifecycle authority (`ironclaw_processes`), maintaining state machines, active locks, lease expiration timers, and idempotency guarantees, while projecting states into `ironclaw_turns` [crates/app/ironclaw_composition/src/runtime.rs:81-84]().

For details, see [Turn Coordinator and Process Journal](#11.3).

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:81-114]()

## Event System and Projections

The Reborn runtime incorporates a robust event system (`crates/events`) for durable logging and real-time updates. The event log records all significant runtime transitions, feeding event streams and projections that power UI updates and operational monitoring.

Projections use replay cursors to process historical and live events concurrently, ensuring consistency across distributed surfaces.

For details, see [Event System and Projections](#11.4).

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:44-46]()

## Product Services and Assistant Layer

The `ironclaw_assistant` crate implements the assistant layer and product services (`reborn_services`), handling thread scopes, run artifacts, the operator inspector, conversation bindings, and run outcome observers [crates/product/ironclaw_assistant/src/lib.rs:1-24]().

It bridges inbound messages and background workflow drivers to ensure reliable run delivery, suggestion generation, and notification handling through components like `RunOutcomeProcessCommitObserver` [crates/product/ironclaw_assistant/src/run_outcome_observer.rs:25-32]().

For details, see [Product Services and Assistant Layer](#11.5).

**Sources:** [crates/product/ironclaw_assistant/src/lib.rs:1-24](), [crates/product/ironclaw_assistant/src/run_outcome_observer.rs:25-32]()

---

