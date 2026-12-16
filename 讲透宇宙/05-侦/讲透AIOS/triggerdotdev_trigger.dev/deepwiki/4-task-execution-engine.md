<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 4 Task Execution Engine · fetched 2026-11-16 -->

# Task Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/env.server.ts](apps/webapp/app/env.server.ts)
- [apps/webapp/app/v3/runEngine.server.ts](apps/webapp/app/v3/runEngine.server.ts)
- [internal-packages/database/prisma/schema.prisma](internal-packages/database/prisma/schema.prisma)
- [internal-packages/run-engine/src/engine/index.ts](internal-packages/run-engine/src/engine/index.ts)
- [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts](internal-packages/run-engine/src/engine/systems/checkpointSystem.ts)
- [internal-packages/run-engine/src/engine/systems/delayedRunSystem.ts](internal-packages/run-engine/src/engine/systems/delayedRunSystem.ts)
- [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts](internal-packages/run-engine/src/engine/systems/dequeueSystem.ts)
- [internal-packages/run-engine/src/engine/systems/enqueueSystem.ts](internal-packages/run-engine/src/engine/systems/enqueueSystem.ts)
- [internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts](internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts)
- [internal-packages/run-engine/src/engine/systems/pendingVersionSystem.ts](internal-packages/run-engine/src/engine/systems/pendingVersionSystem.ts)
- [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts](internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts)
- [internal-packages/run-engine/src/engine/systems/systems.ts](internal-packages/run-engine/src/engine/systems/systems.ts)
- [internal-packages/run-engine/src/engine/systems/ttlSystem.ts](internal-packages/run-engine/src/engine/systems/ttlSystem.ts)
- [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts](internal-packages/run-engine/src/engine/systems/waitpointSystem.ts)
- [internal-packages/run-engine/src/engine/tests/getSnapshotsSince.test.ts](internal-packages/run-engine/src/engine/tests/getSnapshotsSince.test.ts)
- [internal-packages/run-engine/src/engine/tests/helpers/snapshotTestHelpers.ts](internal-packages/run-engine/src/engine/tests/helpers/snapshotTestHelpers.ts)
- [internal-packages/run-engine/src/engine/types.ts](internal-packages/run-engine/src/engine/types.ts)
- [internal-packages/run-engine/src/run-queue/bench/concurrencySweeperScan.bench.test.ts](internal-packages/run-engine/src/run-queue/bench/concurrencySweeperScan.bench.test.ts)
- [internal-packages/run-engine/src/run-queue/index.ts](internal-packages/run-engine/src/run-queue/index.ts)
- [internal-packages/run-engine/src/run-queue/tests/concurrencySweeper.test.ts](internal-packages/run-engine/src/run-queue/tests/concurrencySweeper.test.ts)
- [internal-packages/run-engine/src/run-queue/tests/sweeperKeyspace.ts](internal-packages/run-engine/src/run-queue/tests/sweeperKeyspace.ts)

</details>



The Task Execution Engine forms the core orchestration layer of Trigger.dev responsible for the end-to-end lifecycle management of task runs. It coordinates task triggering, queuing, execution attempts, state transitions, retries, concurrency controls, and advanced asynchronous patterns such as checkpoints, waitpoints, and batch processing. This sophisticated coordination spans the webapp API, Redis-backed queues, PostgreSQL for persistent state, and distributed worker processes that execute user-defined tasks.

For a comprehensive understanding of the class design and its subsystems, refer to the [Run Engine Architecture](#4.1) child page.

---

## Architecture Overview

At the heart of the system lies the `RunEngine` class which aggregates and manages distinct subsystem components. These subsystems handle discrete concerns such as enqueueing runs, dequeuing and assigning them to workers, maintaining execution state, and orchestrating complex runtime behaviors.

Persistent metadata and run state are stored and queried via the Prisma-powered PostgreSQL client. Redis underpins fair queuing, distributed locking, debounce management, and run expiration (TTL).

### RunEngine Subsystem Architecture

```mermaid
%% Title: "RunEngine Subsystem Architecture"
graph TB
    subgraph "RunEngine Core [internal-packages/run-engine/src/engine/index.ts]"
        RE["RunEngine [index.ts:126]"]
        RL["RunLocker [locking.js]"]
        RQ["RunQueue [run-queue/index.ts]"]
        RS["RunStore [run-store]"]
        CPR["ControlPlaneResolver [controlPlaneResolver.js]"]
        EB["EventBus [eventBus.js]"]
        WC["workerCatalog [workerCatalog.js]"]
        TWC["createTtlWorkerCatalog [ttlWorkerCatalog.js]"]
        BC["BillingCache [billingCache.js]"]
    end

    subgraph "Execution & State Systems"
        ENS["EnqueueSystem [systems/enqueueSystem.ts]"]
        DS["DequeueSystem [systems/dequeueSystem.ts]"]
        RAS["RunAttemptSystem [systems/runAttemptSystem.ts]"]
        ESS["ExecutionSnapshotSystem [systems/executionSnapshotSystem.ts]"]
        PVS["PendingVersionSystem [systems/pendingVersionSystem.js]"]
        DRS["DelayedRunSystem [systems/delayedRunSystem.js]"]
    end

    subgraph "Coordination & Complex Flow Systems"
        WPS["WaitpointSystem [systems/waitpointSystem.ts]"]
        CPS["CheckpointSystem [systems/checkpointSystem.ts]"]
        BS["BatchSystem [systems/batchSystem.js]"]
        TTS["TtlSystem [systems/ttlSystem.ts]"]
        DBS["DebounceSystem [systems/debounceSystem.js]"]
        RSS["RaceSimulationSystem [systems/raceSimulationSystem.js]"]
    end

    RE --> RL
    RE --> RQ
    RE --> RS
    RE --> CPR
    RE --> EB
    RE --> WC
    RE --> TWC
    RE --> BC

    RE --> ENS
    RE --> DS
    RE --> RAS
    RE --> ESS
    RE --> PVS
    RE --> DRS

    RE --> WPS
    RE --> CPS
    RE --> BS
    RE --> TTS
    RE --> DBS
    RE --> RSS

    ENS --> RQ
    DS --> RQ
    RAS --> ESS
    RAS --> WPS
    RAS --> DRS
    CPS --> ESS
    CPS --> ENS
    WPS --> ENS
    DRS --> ENS
    TTS --> ENS
    DBS --> ENS
    BS --> ENS
```

Sources:
- [internal-packages/run-engine/src/engine/index.ts:126-165]()
- [internal-packages/run-engine/src/engine/index.ts:173-183]()
- [internal-packages/run-engine/src/engine/index.ts:154-165]()

---

### Task Execution Pipeline Flow

The engine orchestrates task triggering, queuing, execution, and run finalization. The flow spans triggering via the API, enqueueing runs, dequeuing them fairly, executing attempts, managing checkpoints and waitpoints, and completing or retrying runs.

```mermaid
%% Title: "Task Execution Pipeline Flow"
sequenceDiagram
    participant API as "TriggerTaskService"
    participant Engine as "RunEngine [index.ts:126]"
    participant Enqueue as "EnqueueSystem [systems/enqueueSystem.ts]"
    participant Queue as "RunQueue [run-queue/index.ts]"
    participant Dequeue as "DequeueSystem [systems/dequeueSystem.ts]"
    participant Attempt as "RunAttemptSystem [systems/runAttemptSystem.ts]"
    participant Snapshot as "ExecutionSnapshotSystem [systems/executionSnapshotSystem.ts]"
    participant Waitpoint as "WaitpointSystem [systems/waitpointSystem.ts]"
    participant Checkpoint as "CheckpointSystem [systems/checkpointSystem.ts]"
    participant DelayedRun as "DelayedRunSystem [systems/delayedRunSystem.ts]"

    API->>Engine: triggerRun()
    Engine->>Enqueue: enqueueRun()
    Enqueue->>Queue: RunQueue.enqueue()
    Queue-->>Dequeue: RunQueue.dequeueMessageFromWorkerQueues()
    Dequeue->>Attempt: startRunAttempt()
    Attempt->>Snapshot: recordExecutionSnapshot()
    Attempt->>Checkpoint: createCheckpoint()
    Attempt->>Waitpoint: completeWaitpoint()
    Waitpoint->>DelayedRun: enqueueDelayedRun()
    Attempt->>Attempt: completeRunAttempt()
    Attempt->>Engine: notifyRunCompletion()
```

Sources:
- [internal-packages/run-engine/src/engine/index.ts:126-165]()
- [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts:158-165]()
- [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:200-201]()
- [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts:44-50]()
- [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:103-113]()
- [internal-packages/run-engine/src/engine/systems/delayedRunSystem.ts:132-133]()

---

## Subsystem Overview and Child Pages

### Run Engine Architecture

The `RunEngine` class coordinates core subsystems, each responsible for modular concerns in task orchestration, state management, and worker communication. It is initialized with various options including Prisma clients, Redis configurations, and machine presets [internal-packages/run-engine/src/engine/index.ts:168-185](). For details, see [Run Engine Architecture](#4.1).

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165]()

---

### Run Lifecycle and State Machine

Task runs follow a defined state machine progressing from `PENDING` through `QUEUED`, `EXECUTING`, to terminal states like `COMPLETED`, `FAILED`, or `CANCELLED`. The `RunAttemptSystem` manages these transitions and handles the outcomes of execution attempts [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:48-53](). For details, see [Run Lifecycle and State Machine](#4.2).

Sources:
- [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:48-53]()
- [internal-packages/run-engine/src/engine/types.ts:17-18]()

---

### Dequeue and Execution Flow

The `DequeueSystem` pulls runs off worker queues using fair selection, validates run eligibility and environment, and constructs an execution context. It uses `RunQueue.dequeueMessageFromWorkerQueues` to retrieve messages [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts:158-165](). For details, see [Dequeue and Execution Flow](#4.3).

Sources: [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts:123-191]()

---

### Queue Management

The `RunQueue` subsystem implements a sharded queue supporting Deficit Round Robin (DRR) scheduling for fairness across queues and tenants. It uses Redis for its underlying storage and provides mechanisms for enqueueing and dequeuing messages [internal-packages/run-engine/src/run-queue/index.ts:1-163](). For details, see [Queue Management](#4.4).

Sources: [internal-packages/run-engine/src/run-queue/index.ts:1-163]()

---

### Checkpoint and Resume System

`CheckpointSystem` provides persistence of CPU and memory state snapshots within execution snapshots, enabling tasks to pause mid-execution and later resume seamlessly. It ensures that checkpoints are created only on valid snapshots and in checkpointable states [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts:64-128](). For details, see [Checkpoint and Resume System](#4.5).

Sources: [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts:29-200]()

---

### Waitpoint System

Waitpoints serialize run execution waiting either on manual signals, scheduled times, or run completions. The `WaitpointSystem` coordinates the completion of waitpoints and enqueues jobs to continue unblocked runs [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:131-161](). For details, see [Waitpoint System](#4.6).

Sources: [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:65-177]()

---

### Concurrency Management

Concurrency limits apply at environment, queue, and task levels, configurable with burst factors to handle sudden spikes. These limits are configured through `RunEngineOptions` [internal-packages/run-engine/src/engine/types.ts:69-73](). For details, see [Concurrency Management](#4.7).

Sources: [internal-packages/run-engine/src/engine/types.ts:69-73]()

---

### Worker Execution

Workers execute task runs in isolated contexts, managed by the lifecycle of the `TaskRunProcess`. The `workerCatalog` defines the types of jobs workers can process, including `finishWaitpoint`, `heartbeatSnapshot`, and `ensureRunFinalized` [internal-packages/run-engine/src/engine/workerCatalog.js:4-134](). For details, see [Worker Execution](#4.8).

Sources: [internal-packages/run-engine/src/engine/workerCatalog.js:4-134]()

---

### Retry and Error Handling

The engine supports configurable retry policies with exponential backoff and jitter. The `RunAttemptSystem` determines retry outcomes based on completion results [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:45-46](). For details, see [Retry and Error Handling](#4.9).

Sources: [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:45-46]()

---

### Task Triggering Services

`TriggerTaskService` manages the creation and triggering of task runs, conditionally selecting between legacy and new versions. The `RunEngine` itself is instantiated with various configurations from environment variables, including `RUN_ENGINE_WORKER_ENABLED` and `CENTS_PER_RUN` [apps/webapp/app/v3/runEngine.server.ts:45-66](). For details, see [Task Triggering Services](#4.10).

Sources: [apps/webapp/app/v3/runEngine.server.ts:24-134]()

---

### Batch Processing

`BatchQueue` supports two-phase batch task execution, allowing atomic completion and coordination of batch items. The `RunEngine` initializes a `BatchSystem` to manage these operations [internal-packages/run-engine/src/engine/index.ts:70](). For details, see [Batch Processing](#4.11).

Sources: [internal-packages/run-engine/src/engine/index.ts:47-53]()

---

### Execution Snapshots

Execution snapshots maintain immutable chains of runtime state, including checkpoints and completed waitpoints. The `ExecutionSnapshotSystem` is responsible for enhancing snapshots with waitpoint data [internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts:76-134]() and retrieving the latest snapshots [internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts:27-28](). For details, see [Execution Snapshots](#4.12).

Sources: [internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts:1-194]()

---

### TTL System and Run Expiration

TTL expiration employs Redis sorted sets partitioned across shards to track run expiration timestamps. The `TtlSystem` is initialized within the `RunEngine` and configured via `RunEngineOptions` [internal-packages/run-engine/src/engine/types.ts:116-125](). For details, see [TTL System and Run Expiration](#4.13).

Sources: [internal-packages/run-engine/src/engine/index.ts:102]()

---

### Debounce System

The debounce system supports leading and trailing modes via Redis claim tokens to delay or coalesce runs. The `DebounceSystem` is a core component of the `RunEngine` [internal-packages/run-engine/src/engine/index.ts:72](). For details, see [Debounce System](#4.14).

Sources: [internal-packages/run-engine/src/engine/index.ts:72]()

---

### Distributed Locking

To ensure safe concurrent state transitions, `RunLocker` uses Redis-based distributed locks with retry and backoff configurations. The `RunEngine` initializes `RunLocker` with Redis client options [internal-packages/run-engine/src/engine/index.ts:183-185](). For details, see [Distributed Locking](#4.15).

Sources: [internal-packages/run-engine/src/engine/index.ts:68]()

---

### Schedule Engine

The ScheduleEngine subsystem manages time-based CRON schedules for tasks. Its integration with the `RunEngine` involves scheduling tasks for future execution. For details, see [Schedule Engine](#4.16).

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165]()

---

### Run Store and Database Split

Trigger.dev employs a dual-schema `RunStore` abstraction supporting legacy single-DB setups and residency-routed sharded run-ops schemas. The `RunEngine` can be configured with a custom `RunStore` implementation or defaults to `PostgresRunStore` [internal-packages/run-engine/src/engine/index.ts:172-177](). For details, see [Run Store and Database Split](#4.17).

Sources: [internal-packages/run-engine/src/engine/index.ts:90-97]()

---

### Webhook Engine and Webhook Sources

The internal webhook engine and sources packages maintain a catalog of webhook source providers and handle ingestion pipelines, interacting with the engine for triggering tasks based on webhook events. For details, see [Webhook Engine and Webhook Sources](#4.18).

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165]()

---

| Child Page | Description |
|---|---|
| [Run Engine Architecture](#4.1) | Core `RunEngine` class and subsystems overview |
| [Run Lifecycle and State Machine](#4.2) | TaskRun state machine and transitions |
| [Dequeue and Execution Flow](#4.3) | Mechanisms for dequeueing work and assigning to workers |
| [Queue Management](#4.4) | FairQueue scheduling, sharding, and metrics |
| [Checkpoint and Resume System](#4.5) | CPU/memory checkpointing and resumption |
| [Waitpoint System](#4.6) | Waitpoint types, blocking/unblocking, and coordination |
| [Concurrency Management](#4.7) | Limits, burst factors, and concurrency release |
| [Worker Execution](#4.8) | Workers, task run process, and supervisor communication |
| [Retry and Error Handling](#4.9) | Retry behavior, backoff, and failure handling |
| [Task Triggering Services](#4.10) | TriggerTaskService and concerns architecture |
| [Batch Processing](#4.11) | BatchQueue API and batch completion coordination |
| [Execution Snapshots](#4.12) | Snapshot chains with waitpoint enhancements |
| [TTL System and Run Expiration](#4.13) | Redis TTL sorted sets and expiration worker |
| [Debounce System](#4.14) | Debounce modes and scheduling |
| [Distributed Locking](#4.15) | Redis-backed locking for safe state transitions |
| [Schedule Engine](#4.16) | Schedule lifecycle and CRON execution |
| [Run Store and Database Split](#4.17) | RunStore abstraction, multi-DB split, and buffering |
| [Webhook Engine and Webhook Sources](#4.18) | Webhook providers, ingestion, and dashboard |

---

Sources:
- [internal-packages/run-engine/src/engine/index.ts:126-165]()
- [internal-packages/run-engine/src/engine/systems/runAttemptSystem.ts:48-53]()
- [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:65-177]()
- [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts:123-191]()
- [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts:29-200]()
- [internal-packages/run-engine/src/engine/systems/executionSnapshotSystem.ts:1-194]()
- [internal-packages/run-engine/src/engine/types.ts:1-164]()
- [apps/webapp/app/v3/runEngine.server.ts:24-134]()

---

