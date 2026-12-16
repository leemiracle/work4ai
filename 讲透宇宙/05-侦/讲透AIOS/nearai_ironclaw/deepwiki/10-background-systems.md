<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 10 Background Systems · fetched 2026-11-16 -->

# Background Systems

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



This page documents the autonomous background systems that run continuously in IronClaw to maintain system health, execute scheduled tasks, manage resource constraints, and handle notifications. These systems operate independently of user interactions and provide resilience, automation, and housekeeping capabilities.

For details about the main agent execution loop, see [Agent Loop and Message Processing](#5.1). For information about job scheduling and execution, see [Job Scheduling and Parallel Execution](#5.2).

---

## Overview

IronClaw runs four primary background systems that coordinate via asynchronous workers and durable state machines. 

| System | Purpose | Implementation Reference |
|--------|---------|--------------------------|
| **Self-Repair** | Detects and recovers stuck jobs via lease expiry | [crates/app/ironclaw_composition/src/runtime.rs:1-15]() |
| **Heartbeat & Notifications** | Periodic health checks and notification inbox management | [crates/domains/ironclaw_notifications/README.md:1-12]() |
| **Triggers Engine** | Scheduled (cron) and event-driven task execution | [crates/product/ironclaw_assistant/src/lib.rs:30-40]() |
| **Context Compaction** | Manages LLM context window limits via summarization | [crates/app/ironclaw_composition/src/runtime.rs:50-75]() |

These systems are typically initialized during application bootstrap and run as independent tasks within the Reborn runtime [crates/app/ironclaw_composition/src/runtime.rs:1-15]().

### Background Task Relationships

The following diagram illustrates how background runtimes interact with core agent state and persistence layers, mapping natural language concepts to their underlying code entities.

```mermaid
graph TB
    subgraph "BackgroundRuntimes"
        TPW["TriggerPollerWorker"]
        SRL["ScopeRecoveryDriver"]
    end

    subgraph "CoreRebornSystems"
        TC["TurnCoordinator"]
        TR["NotificationInboxStore"]
        DB[("RootFilesystem")]
    end

    TPW -->|"submit_trusted_trigger_fire"| TC
    SRL -->|"recover_expired_leases"| TC
    TR -->|"cas_update"| DB
    TC -->|"journal"| DB
```

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:1-15](), [crates/domains/ironclaw_notifications/README.md:1-12]()

---

## Self-Repair and Lease Recovery

The self-repair system automatically detects and recovers from failure modes like stuck jobs (long-running executions without progress). It monitors turn states and intervenes when a lease expires.

For details, see [Self-Repair and Lease Recovery](#10.1).

### Stuck Job Detection and Recovery
A turn is tracked via its execution lease [crates/app/ironclaw_composition/src/runtime.rs:81-84](). If an active worker crashes or fails to heartbeat, the `ScopeRecoveryDriver` routine transitions the affected scope to a recovery-required state, allowing the system to resume or fail the turn gracefully [crates/app/ironclaw_composition/src/runtime.rs:105-107]().

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:81-107]()

---

## Heartbeat and Notifications

The heartbeat and notification system manages proactive messaging, health tracking, and the user notification inbox. It persists records securely through filesystem-backed stores and dispatches updates via run delivery observers [crates/product/ironclaw_assistant/src/run_delivery.rs:1-22]().

For details, see [Heartbeat and Notifications](#10.2).

### Notification Architecture and Delivery
The `NotificationInboxStore` handles idempotent publication of user-visible events such as approvals, authentication requests, and run outcomes [crates/domains/ironclaw_notifications/src/store.rs:146-155](). The `RunOutcomeProcessCommitObserver` watches committed process journal states to populate the inbox asynchronously [crates/product/ironclaw_assistant/src/run_outcome_observer.rs:25-33]().

### Notification Code Entity Map
```mermaid
classDiagram
    class NotificationInboxStorePort {
        <<Interface>>
        +publish(PublishNotificationRequest)
        +list(ListNotificationsRequest)
    }
    class NotificationInboxStore {
        <<crates/domains/ironclaw_notifications/src/store.rs>>
        -filesystem: Arc<ScopedFilesystem<F>>
        -capacity: usize
        +get_snapshot()
    }
    class RunOutcomeProcessCommitObserver {
        <<crates/product/ironclaw_assistant/src/run_outcome_observer.rs>>
        -inbox: Arc<NotificationInboxStorePort>
        -thread_service: Arc<SessionThreadService>
    }
    NotificationInboxStorePort <|-- NotificationInboxStore
    RunOutcomeProcessCommitObserver --> NotificationInboxStorePort : "publishes outcomes"
```

**Sources:** [crates/domains/ironclaw_notifications/src/store.rs:106-126](), [crates/product/ironclaw_assistant/src/run_outcome_observer.rs:25-44]()

---

## Triggers and Automations Engine

The triggers engine handles automated, scheduled, and event-driven tasks. It supports cron-based execution and converts due triggers into synthetic inbound turns that feed directly into the turn coordinator [crates/product/ironclaw_assistant/src/lib.rs:30-40]().

For details, see [Triggers and Automations Engine](#10.3).

### Execution Flow
Triggers are periodically evaluated by polling workers that claim due items from the persistence layer and submit them as high-trust system events.

**Sources:** [crates/product/ironclaw_assistant/src/lib.rs:30-40]()

---

## Session Pruning and Context Compaction

To prevent memory exhaustion and LLM context window overflows, IronClaw implements automated session pruning and context compaction.

For details, see [Session Pruning and Context Compaction](#10.4).

### Compaction Strategies
The compaction framework monitors token usage against defined budgets and applies summarization or truncation strategies at validated cut-points, maintaining cumulative barrier summaries across agent turns [crates/app/ironclaw_composition/src/runtime.rs:50-75]().

**Sources:** [crates/app/ironclaw_composition/src/runtime.rs:50-75]()

---

