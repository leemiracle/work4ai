<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 5 Coordination: Queues, Messaging and Gateways · fetched 2026-11-13 -->

# Coordination: Queues, Messaging and Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/as-built/architecture/content-surfaces.md](docs/as-built/architecture/content-surfaces.md)
- [docs/as-built/architecture/coordination-primitive.md](docs/as-built/architecture/coordination-primitive.md)
- [docs/as-built/architecture/living-notes-review.md](docs/as-built/architecture/living-notes-review.md)
- [docs/as-built/architecture/mission-control.md](docs/as-built/architecture/mission-control.md)
- [docs/as-built/architecture/workflow-runtime.md](docs/as-built/architecture/workflow-runtime.md)
- [docs/as-built/architecture/workspace-primitive.md](docs/as-built/architecture/workspace-primitive.md)
- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of work coordination primitives, durable queues, inter-agent messaging, human gateway integrations, and cross-host routing within OpenRig. Coordination subsystems ensure that asynchronous agent tasks, handoffs, and human interventions execute transactionally without state divergence or lost wakes. 

This is a **PARENT** page. Detailed implementation mechanics, state machines, and deep algorithmic references are maintained in the respective child pages. For detailed specifications, refer to:
- [Queue Repository and Hot-Potato Contract](#5.1)
- [Wakes, Outbox, Parking and Delivery Policies](#5.2)
- [Agent Messaging: send, broadcast, ask, chatroom](#5.3)
- [Gateway and Slack Integration](#5.4)
- [Cross-Host Operation](#5.5)

---

## 5.1. Queue Repository and Hot-Potato Contract

Work items within OpenRig are managed via durable queue entities (`QueueItem`) governed by strict lifecycle rules [packages/daemon/src/domain/queue-repository.ts:33-42](). The core data layer is implemented in `QueueRepository`, which manages state transitions from `pending` through `in-progress` to terminal states like `done` or `handed-off` [packages/daemon/src/domain/queue-repository.ts:33-52]().

To prevent abandoned work, OpenRig enforces a **Hot-Potato Contract**. Any queue item transitioning to `done` must carry a validated `closure_reason` selected from a strict enumeration [packages/daemon/src/domain/hot-potato-enforcer.ts:1-28](). Validation is executed via `validateClosure()`, ensuring required targets accompany specific closure types [packages/daemon/src/domain/hot-potato-enforcer.ts:20-22](). Additionally, queue creation supports `target_repo` scoping validated against the source rig's typed workspace configuration [packages/daemon/src/routes/queue.ts:98-125]().

Diagram: Queue Coordination and Hot-Potato Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
  NL_Create["Create Work Item"] --> Code_Create["QueueRepository.create() (queue-repository.ts)"]
  Code_Create --> State_Pending["State: pending"]
  State_Pending --> Code_Claim["QueueRepository.claim() (queue-repository.ts)"]
  Code_Claim --> State_Active["State: in-progress"]
  State_Active --> Code_Close["QueueRepository.update() (queue-repository.ts)"]
  Code_Close --> Code_Validate["validateClosure() (hot-potato-enforcer.ts)"]
  Code_Validate --> CheckReason{"Valid closureReason?"}
  CheckReason -->|Yes| State_Terminal["State: done / handed-off"]
  CheckReason -->|No| Err_Reject["QueueRepositoryError (400)"]
```
Sources: [packages/daemon/src/domain/queue-repository.ts:33-52](), [packages/daemon/src/domain/hot-potato-enforcer.ts:1-28](), [packages/daemon/src/routes/queue.ts:98-125]()

For detailed transition rules, claim/handoff semantics, and target repository scoping, see [Queue Repository and Hot-Potato Contract](#5.1).

---

## 5.2. Wakes, Outbox, Parking and Delivery Policies

Reliable inter-agent delivery relies on transactional closure between state transitions and external notification intents. The `OutboxHandler` records durable wake intents inside the database transaction that closes or hands off a queue item [packages/daemon/src/domain/outbox-handler.ts:1-16](). This guarantees that an executed work item cannot be closed without a corresponding delivery intent [packages/daemon/src/domain/queue-repository.ts:1-10]().

Outbox entries transition through delivery states (`pending`, `sending`, `delivered`, `failed`, `indeterminate`, `retained`, `retired`) [packages/daemon/src/domain/outbox-handler.ts:28-29](). The inbox mailbox subsystem (`InboxHandler`) provides drop-and-go semantics where receiver sessions can inspect, absorb into their main queue via `absorb()`, or deny pending items [packages/daemon/src/domain/inbox-handler.ts:1-15](). Delivery policies manage backoffs, wake ladders, and digest deferrals for parked owners.

Diagram: Outbox Transactional Closure (Natural Language to Code Entity Space)
```mermaid
graph TD
  NL_Handoff["Complete / Handoff QItem"] --> Code_Handoff["QueueRepository.handoff() (queue-repository.ts)"]
  Code_Handoff --> Txn_Start["SQLite Transaction Start (better-sqlite3)"]
  Txn_Start --> Update_Queue["Update Queue State to handed-off"]
  Txn_Start --> Stage_Outbox["OutboxHandler.record() (outbox-handler.ts)"]
  Txn_Start --> Txn_Commit["Transaction Commit (Atomic)"]
  Txn_Commit --> Drain_Outbox["Background Drainer / Transport Send"]
```
Sources: [packages/daemon/src/domain/queue-repository.ts:1-10](), [packages/daemon/src/domain/outbox-handler.ts:1-29](), [packages/daemon/src/domain/inbox-handler.ts:1-15]()

For complete details on durable wake intents, the wake ladder, and delivery deferral policies, see [Wakes, Outbox, Parking and Delivery Policies](#5.2).

---

## 5.3. Agent Messaging: send, broadcast, ask, chatroom

Inter-agent communication allows seats and operator tools to exchange messages, broadcast alerts, and hold structured chatroom conversations. Daemon routes enforce sender identity provenance by requiring transport-level headers (such as `X-OpenRig-Session`) rather than trusting request body claims [packages/daemon/src/routes/queue.ts:11-12]().

Messaging actions integrate with CLI verbs, MCP (Model Context Protocol) server tools, and the underlying chat repository to maintain auditable conversation threads across rigs and pods.

Sources: [packages/daemon/src/routes/queue.ts:11-14]()

For details on CLI commands, sender identity headers, and MCP tools, see [Agent Messaging: send, broadcast, ask, chatroom](#5.3).

---

## 5.4. Gateway and Slack Integration

The gateway subsystem bridges internal agent topologies with external communication channels, primarily Slack. It manages a human registry (`human-registry.js`), destination resolution (`destination-resolver.js`), and external admission policies (`external-admission.js`) to route notifications and human inputs securely [packages/daemon/src/domain/queue-repository.ts:5-6]().

Inbound messages from Slack trigger thread routing, session mapping, and delivery confirmation, allowing human operators to interact directly with running seats.

Sources: [packages/daemon/src/domain/queue-repository.ts:5-6]()

For detailed architecture of the human registry, destination resolution, and Slack threading, see [Gateway and Slack Integration](#5.4).

---

## 5.5. Cross-Host Operation

When openrig operates across multiple hosts or daemon nodes, the cross-host subsystem coordinates execution, state synchronization, and fanout contracts. The host registry (`hosts-registry-reader.js`) tracks available daemon instances, while fanout contracts (`fanout-contract.js`) manage secure remote forwarding and file transfers [packages/daemon/src/routes/queue.ts:19-20]().

Remote HTTP requests (`remoteJsonRequest`) enforce strict timeout budgets and record cross-host provenance tags (such as `cross-host` and `from-host:<name>`) to preserve auditability when work transitions between distinct host daemons [packages/daemon/src/routes/queue.ts:20-54]().

Sources: [packages/daemon/src/routes/queue.ts:19-54]()

For specifications on host registries, cross-host executors, and fanout contracts, see [Cross-Host Operation](#5.5).

---

