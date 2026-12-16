<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · extra page Scheduled Runs & Triggers · fetched 2026-11-19 -->

# Scheduled Runs & Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/agents/filterAuthorizedTools.spec.js](api/server/controllers/agents/filterAuthorizedTools.spec.js)
- [api/server/controllers/agents/v1.js](api/server/controllers/agents/v1.js)
- [api/server/controllers/agents/v1.spec.js](api/server/controllers/agents/v1.spec.js)
- [api/server/routes/agents/__tests__/revert.mcp.spec.js](api/server/routes/agents/__tests__/revert.mcp.spec.js)
- [api/server/services/Files/process.integration.spec.js](api/server/services/Files/process.integration.spec.js)
- [api/test/migrate-orphaned-agent-files.spec.js](api/test/migrate-orphaned-agent-files.spec.js)
- [client/src/data-provider/Agents/mutations.ts](client/src/data-provider/Agents/mutations.ts)
- [config/migrate-orphaned-agent-files.js](config/migrate-orphaned-agent-files.js)
- [e2e/specs/mock/scenarios/account-deletion.spec.ts](e2e/specs/mock/scenarios/account-deletion.spec.ts)
- [packages/api/src/agents/background.shutdown.spec.ts](packages/api/src/agents/background.shutdown.spec.ts)
- [packages/api/src/agents/background.spec.ts](packages/api/src/agents/background.spec.ts)
- [packages/api/src/agents/background.ts](packages/api/src/agents/background.ts)
- [packages/api/src/agents/backgroundCompletion.ts](packages/api/src/agents/backgroundCompletion.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.spec.ts](packages/api/src/agents/backgroundCompletionWakeup.spec.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.ts](packages/api/src/agents/backgroundCompletionWakeup.ts)
- [packages/api/src/agents/handlers.background.spec.ts](packages/api/src/agents/handlers.background.spec.ts)
- [packages/api/src/agents/handlers.shutdown.spec.ts](packages/api/src/agents/handlers.shutdown.spec.ts)
- [packages/api/src/agents/harvest.ts](packages/api/src/agents/harvest.ts)
- [packages/api/src/agents/index.ts](packages/api/src/agents/index.ts)
- [packages/api/src/agents/orphans.spec.ts](packages/api/src/agents/orphans.spec.ts)
- [packages/api/src/agents/orphans.ts](packages/api/src/agents/orphans.ts)
- [packages/api/src/agents/restore.spec.ts](packages/api/src/agents/restore.spec.ts)
- [packages/api/src/agents/restore.ts](packages/api/src/agents/restore.ts)
- [packages/api/src/files/finalize.database.spec.ts](packages/api/src/files/finalize.database.spec.ts)
- [packages/data-schemas/src/methods/agent.spec.ts](packages/data-schemas/src/methods/agent.spec.ts)
- [packages/data-schemas/src/methods/agent.ts](packages/data-schemas/src/methods/agent.ts)

</details>



### Purpose and Scope

This page documents the source-neutral agent trigger delivery system: how adapters prepare and enqueue work, how the service connects durable storage to the delivery engine, and how delivery records represent attempts, ordering, retries, and terminal outcomes. The trigger module is designed to accept work from sources such as schedules, webhooks, queue consumers, MCP integrations, and internal event adapters through a shared envelope and enqueue boundary [packages/api/src/agents/triggers/README.md:1-5]().

The trigger architecture provides a unified execution substrate for automated background tasks, scheduled runs, and event-driven continuations [packages/api/src/agents/triggers/README.md:1-5]().

Sources: `packages/api/src/agents/triggers/README.md:1-5`(), `packages/api/src/agents/triggers/service.ts:1-40`()

---

### Backend Trigger Engine and Service

The trigger module is a trusted, source-neutral boundary for asynchronous agent work. An adapter authenticates and authorizes its source, creates a versioned envelope via `createAgentTriggerEnvelope`, and enqueues it rather than invoking the agent runtime directly [packages/api/src/agents/triggers/README.md:3-19](). For `continue` deliveries, the adapter must provide a persisted conversation and exact parent message; the host defers execution while the parent generation is still running or paused [packages/api/src/agents/triggers/README.md:3-19]().

`createAgentTriggerService` functions as the main service factory defined in `packages/api/src/agents/triggers/service.ts`. Its dependency contract includes persistence methods, delivery-engine options, execution-host dependencies, and lifecycle hooks such as generation-settlement subscription [packages/api/src/agents/triggers/service.ts:53-91](). The service exposes initialization, enqueue, and stop operations [packages/api/src/agents/triggers/service.ts:132-156](), [packages/api/src/agents/triggers/service.delivery.spec.ts:149-184]().

The engine's store contract separates claiming and attempt lifecycle operations from dispatch via `claimNext`, `beginAttempt`, `defer`, `complete`, `retry`, and `dead` [packages/api/src/agents/triggers/engine.ts:9-19](). `AgentTriggerDeliveryDeferredError` represents a pre-dispatch condition that should not consume the retry budget [packages/api/src/agents/triggers/engine.ts:54-63](). The engine’s defaults include concurrency 4, a two-minute lease, a maximum of eight attempts, one-second base retry, five-minute retry cap, and one-second polling tick [packages/api/src/agents/triggers/engine.ts:130-190]().

**Trigger path: adapter concepts mapped to code entities**

```mermaid
flowchart LR
    Schedule["ScheduleAdapter"] --> Envelope["createAgentTriggerEnvelope"]
    Webhook["WebhookAdapter"] --> Envelope
    Queue["QueueConsumer"] --> Envelope
    MCP["MCintegration"] --> Envelope
    Envelope --> Service["createAgentTriggerService"]
    Service --> Enqueue["enqueue"]
    Enqueue --> Persistence["AgentTriggerDeliveryPersistence"]
    Persistence --> Engine["createAgentTriggerDeliveryEngine"]
    Engine --> Claim["claimNext"]
    Claim --> Dispatch["dispatch"]
    Dispatch --> Host["AgentTriggerExecutionHost"]
```

Sources: `packages/api/src/agents/triggers/README.md:3-19`(), `packages/api/src/agents/triggers/service.ts:53-91`(), `packages/api/src/agents/triggers/service.ts:132-156`(), `packages/api/src/agents/triggers/engine.ts:130-190`(), `packages/api/src/agents/triggers/engine.spec.ts:64-98`()

**Code entity responsibilities**

| Code entity | Responsibility |
| --- | --- |
| `createAgentTriggerEnvelope` | Builds the versioned, source-neutral envelope used by adapters. [packages/api/src/agents/triggers/service.delivery.spec.ts:15-16](), [packages/api/src/agents/triggers/service.delivery.spec.ts:28-43]() |
| `createAgentTriggerService` | Coordinates service initialization, enqueue, persistence, and delivery-engine setup. [packages/api/src/agents/triggers/service.ts:31-40](), [packages/api/src/agents/triggers/service.delivery.spec.ts:149-184]() |
| `AgentTriggerDeliveryPersistence` | Defines the persistence operations used by the service. [packages/api/src/agents/triggers/service.ts:132-156]() |
| `createAgentTriggerDeliveryEngine` | Creates the worker engine around a `store` and `dispatch` function. [packages/api/src/agents/triggers/engine.ts:192-217]() |
| `AgentTriggerDeliveryDeferredError` | Marks a pre-dispatch deferral that does not consume a retry attempt. [packages/api/src/agents/triggers/engine.ts:54-63]() |

Sources: `packages/api/src/agents/triggers/service.ts:31-40`(), `packages/api/src/agents/triggers/service.ts:132-156`(), `packages/api/src/agents/triggers/engine.ts:54-63`(), `packages/api/src/agents/triggers/engine.ts:192-217`(), `packages/api/src/agents/triggers/service.delivery.spec.ts:15-16`()

---

### Delivery Records and Persistence Schema

`IAgentTriggerDelivery` represents a durable delivery row [packages/data-schemas/src/types/triggerDelivery.ts:110-187](). Its identity and routing fields include `deliveryKey`, `fingerprint`, `orderingKey`, `laneSequence`, `envelope`, `user`, and optional `tenantId` [packages/data-schemas/src/types/triggerDelivery.ts:110-187](). It tracks lifecycle state, attempt count, availability, lease and claim data, failure records, settlement times, and audit history [packages/data-schemas/src/types/triggerDelivery.ts:110-187]().

The schema (`triggerDeliverySchema`) defines delivery status values including `staging`, `batched`, `pending`, `leased`, `succeeded`, and `dead` [packages/data-schemas/src/schema/triggerDelivery.ts:5-53](). `createAgentTriggerDeliveryMethods` provides the storage boundary supporting enqueue, claim, complete, retry, dead-letter, requeue, status lookup, purge, and recovery operations [packages/data-schemas/src/methods/triggerDelivery.ts:121-133]().

**Delivery record persistence path**

```mermaid
flowchart LR
    Input["EnqueueAgentTriggerDeliveryInput"] --> Methods["createAgentTriggerDeliveryMethods"]
    Methods --> Model["createAgentTriggerDeliveryModel"]
    Model --> Schema["triggerDeliverySchema"]
    Schema --> Collection["MongoDeliveryCollection"]
    Methods --> Enqueue["enqueueAgentTriggerDelivery"]
    Enqueue --> Staging["StagingOrPendingRecord"]
    Staging --> Claim["claimNextAgentTriggerDelivery"]
    Claim --> Lease["LeasedRecordWithClaimFence"]
    Lease --> Terminal["SucceededOrDeadTerminal"]
    Lease --> Retry["RetryWithAvailableAt"]
```

Sources: `packages/data-schemas/src/methods/triggerDelivery.ts:135-150`(), `packages/data-schemas/src/methods/triggerDelivery.ts:121-133`(), `packages/data-schemas/src/schema/triggerDelivery.ts:116-150`(), `packages/api/src/agents/triggers/README.md:47-63`()

---

### Schedule Admission & Validation

The shared trigger adapter contract places source authentication and authorization before envelope creation, requires transport credentials and secrets to be stripped from event payloads, and calls for stable event and delivery identifiers to guarantee idempotency [packages/api/src/agents/triggers/README.md:7-19](). Model input is rendered on the host, while infrastructure and routing remain server-controlled [packages/api/src/agents/triggers/README.md:7-19]().

For `continue` work, the contract requires a persisted `conversationId` and exact `parentMessageId`; external sources must not supply child conversation, parent-message, or agent identifiers directly [packages/api/src/agents/triggers/README.md:14-20](). Instead, they register an event binding and address its opaque binding identifier [packages/api/src/agents/triggers/README.md:14-20]().

**Adapter and envelope boundary**

```mermaid
flowchart LR
    Source["ScheduleSource"] --> Auth["AuthenticateAndAuthorizeSource"]
    Auth --> Sanitize["StripTransportSecrets"]
    Sanitize --> Envelope["createAgentTriggerEnvelope"]
    Envelope --> Mode{"TriggerMode"}
    Mode -->|"fire"| Fire["TargetAgentId"]
    Mode -->|"continue"| Bound["PersistedConversationAndParentMessage"]
    Bound --> Binding["OpaqueBindingId"]
    Fire --> Enqueue["enqueueAgentTrigger"]
    Binding --> Enqueue
    Enqueue --> Key["StableDeliveryKeyAndFingerprint"]
    Key --> Ordering["OrderingKeyAndLaneSequence"]
```

Sources: `packages/api/src/agents/triggers/README.md:7-20`(), `packages/api/src/agents/triggers/README.md:22-45`(), `packages/api/src/agents/triggers/service.delivery.spec.ts:28-66`()

---

### Client Schedules Panel & Run-Now Mutations

The backend interface supports enqueueing a prepared trigger envelope and returning a delivery receipt containing an identifier, delivery key, status, availability time, and replay indicator [packages/api/src/agents/triggers/service.ts:99-105](), [packages/api/src/agents/triggers/service.ts:132-142](). This serves as the underlying server-side delivery boundary for scheduled runs and run-now operations.

**Shared enqueue boundary sequence**

```mermaid
sequenceDiagram
    participant Adapter as "ScheduleOrClientAdapter"
    participant Service as "createAgentTriggerService"
    participant Persistence as "AgentTriggerDeliveryPersistence"
    Adapter->>Service: "enqueue(envelope)"
    Service->>Persistence: "enqueueAgentTriggerDelivery"
    Persistence-->>Service: "deliveryReceiptAndReplayed"
    Service-->>Adapter: "AgentTriggerDeliveryReceipt"
```

Sources: `packages/api/src/agents/triggers/service.ts:99-105`(), `packages/api/src/agents/triggers/service.ts:132-142`()

---

