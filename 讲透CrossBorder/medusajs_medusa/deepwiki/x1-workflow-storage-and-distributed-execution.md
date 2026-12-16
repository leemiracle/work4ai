<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · extra page Workflow Storage and Distributed Execution · fetched 2026-11-17 -->

# Workflow Storage and Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/orchestration/src/__tests__/transaction/transaction-orchestrator.ts](packages/core/orchestration/src/__tests__/transaction/transaction-orchestrator.ts)
- [packages/core/orchestration/src/transaction/transaction-orchestrator.ts](packages/core/orchestration/src/transaction/transaction-orchestrator.ts)
- [packages/core/orchestration/src/transaction/transaction-step.ts](packages/core/orchestration/src/transaction/transaction-step.ts)
- [packages/core/orchestration/src/transaction/types.ts](packages/core/orchestration/src/transaction/types.ts)
- [packages/core/orchestration/src/workflow/local-workflow.ts](packages/core/orchestration/src/workflow/local-workflow.ts)
- [packages/core/workflows-sdk/src/helper/workflow-export.ts](packages/core/workflows-sdk/src/helper/workflow-export.ts)
- [packages/modules/cache-inmemory/package.json](packages/modules/cache-inmemory/package.json)
- [packages/modules/cache-redis/package.json](packages/modules/cache-redis/package.json)
- [packages/modules/event-bus-local/package.json](packages/modules/event-bus-local/package.json)
- [packages/modules/event-bus-redis/package.json](packages/modules/event-bus-redis/package.json)
- [packages/modules/file/package.json](packages/modules/file/package.json)
- [packages/modules/order/package.json](packages/modules/order/package.json)
- [packages/modules/payment/package.json](packages/modules/payment/package.json)
- [packages/modules/providers/auth-emailpass/package.json](packages/modules/providers/auth-emailpass/package.json)
- [packages/modules/providers/file-local/package.json](packages/modules/providers/file-local/package.json)
- [packages/modules/providers/file-s3/package.json](packages/modules/providers/file-s3/package.json)
- [packages/modules/providers/fulfillment-manual/package.json](packages/modules/providers/fulfillment-manual/package.json)
- [packages/modules/providers/notification-local/package.json](packages/modules/providers/notification-local/package.json)
- [packages/modules/providers/notification-sendgrid/package.json](packages/modules/providers/notification-sendgrid/package.json)
- [packages/modules/providers/payment-stripe/package.json](packages/modules/providers/payment-stripe/package.json)
- [packages/modules/workflow-engine-inmemory/integration-tests/__tests__/index.spec.ts](packages/modules/workflow-engine-inmemory/integration-tests/__tests__/index.spec.ts)
- [packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts](packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts)
- [packages/modules/workflow-engine-inmemory/src/services/workflows-module.ts](packages/modules/workflow-engine-inmemory/src/services/workflows-module.ts)
- [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts](packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts)
- [packages/modules/workflow-engine-redis/integration-tests/__tests__/index.spec.ts](packages/modules/workflow-engine-redis/integration-tests/__tests__/index.spec.ts)
- [packages/modules/workflow-engine-redis/integration-tests/__tests__/race.spec.ts](packages/modules/workflow-engine-redis/integration-tests/__tests__/race.spec.ts)
- [packages/modules/workflow-engine-redis/integration-tests/__tests__/retry-interval.spec.ts](packages/modules/workflow-engine-redis/integration-tests/__tests__/retry-interval.spec.ts)
- [packages/modules/workflow-engine-redis/package.json](packages/modules/workflow-engine-redis/package.json)
- [packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts](packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts)
- [packages/modules/workflow-engine-redis/src/services/workflows-module.ts](packages/modules/workflow-engine-redis/src/services/workflows-module.ts)
- [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts](packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts)

</details>



This document describes the workflow engine's storage layer and distributed execution capabilities in Medusa. It covers how workflow execution state is persisted, how jobs are scheduled and retried, how concurrency is managed, and how event subscription and notifications operate in a distributed cluster setup.

For details on workflow definitions and step creation, see [2.2. Workflow Engine and Orchestration]().

---

## Storage Architecture Overview

The core workflow execution relies on a pluggable storage layer that implements two key interfaces:

- `IDistributedTransactionStorage`: Manages transaction (workflow execution) state persistence, concurrency control, and consistency.
- `IDistributedSchedulerStorage`: Handles scheduling of delayed jobs such as retries, timeouts, and cron schedules.

Medusa currently provides two implementations of the storage layer:

- **Redis-based storage** with BullMQ queues for distributed locking, job scheduling, and state persistence.
- **In-memory storage** using JavaScript timers and in-process data structures, intended for development or single-instance use.

Both implementations interact with a shared PostgreSQL persistence layer via the `WorkflowExecution` entity.

```mermaid
graph TB
    Orchestrator["TransactionOrchestrator"]
    StorageInterface["IDistributedTransactionStorage<br/>IDistributedSchedulerStorage"]
    
    subgraph "Redis Implementation"
        RedisStorage["RedisDistributedTransactionStorage"]
        BullMQ["BullMQ Queues"]
        RedisDB[("Redis<br/>State & Locks")]
        MainQueue["Main Queue<br/>medusa-workflows-\*"]
        JobQueue["Job Queue<br/>medusa-workflows-jobs-\*"]
        CleanerQueue["Cleaner Queue<br/>medusa-workflows-cleaner"]
    end
    
    subgraph "In-Memory Implementation"
        InMemStorage["InMemoryDistributedTransactionStorage"]
        JSTimers["JS Timers<br/>setTimeout"]
        MemStorage["In-Memory Map<br/>storage: Record"]
    end
    
    subgraph "Shared Components"
        PostgreSQL[("PostgreSQL<br/>workflow_execution table")]
        WorkflowExecutionService["WorkflowExecutionService"]
    end
    
    Orchestrator --> StorageInterface
    StorageInterface -.implements.-> RedisStorage
    StorageInterface -.implements.-> InMemStorage
    
    RedisStorage --> BullMQ
    RedisStorage --> RedisDB
    RedisStorage --> WorkflowExecutionService
    
    BullMQ --> MainQueue
    BullMQ --> JobQueue
    BullMQ --> CleanerQueue
    
    InMemStorage --> JSTimers
    InMemStorage --> MemStorage
    InMemStorage --> WorkflowExecutionService
    
    WorkflowExecutionService --> PostgreSQL
```

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:65-157](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:94-127](), [packages/core/orchestration/src/transaction/transaction-orchestrator.ts:74-143]()

---

## Storage Implementations

### Redis Implementation

The `RedisDistributedTransactionStorage` class uses Redis data structures and BullMQ to track workflow executions and manage scheduled jobs in a horizontally scalable way.

**Key Components**:

| Component                 | Purpose                                            | Configuration Reference                                   |
|---------------------------|---------------------------------------------------|-----------------------------------------------------------|
| `redisClient`             | Redis connection for data reads/writes            | `redisConnection` [line 125]()                            |
| `redisWorkerConnection`   | Dedicated Redis connection for job workers         | `redisWorkerConnection` [line 126]()                      |
| `queue` (Main Queue)      | BullMQ queue handling retries and timeouts        | Initialized with `redisMainQueueOptions` [lines 140-143]()|
| `jobQueue`                | BullMQ repeatable job queue for scheduled workflows| Initialized with `redisJobQueueOptions` [lines 144-149]() |
| `cleanerQueue_`           | BullMQ queue for periodic cleanup jobs             | Initialized with `redisCleanerQueueOptions` [lines 150-155]()|
| `worker`, `jobWorker`, `cleanerWorker_` | BullMQ workers processing each queue         | Created with `redisMainWorkerOptions`, etc. [lines 182-194]()|

Workers are started only in *worker mode* (`#isWorkerMode`), allowing separation of API and job processing instances. The queues use BullMQ's robust job management features including concurrency, rate limiting, and retries.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:65-157](), [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:173-268]()

---

### In-Memory Implementation

`InMemoryDistributedTransactionStorage` is a simple, local implementation using:

- JavaScript timers (`setTimeout`) to handle delayed executions and retries.
- An in-memory object record storing checkpoints keyed by transaction IDs.
- Maps for managing scheduled jobs and locking state.

This implementation is suitable for development or single-node setups where distributed locking and job queues are not required.

| State Component       | Description                                         | Reference                    |
|----------------------|----------------------------------------------------|------------------------------|
| `storage`            | Map storing current TransactionCheckpoint per id  | [line 101]()                 |
| `scheduled`          | Map tracking scheduled cron or interval executions | [lines 102-110]()            |
| `retries`            | Map of timers handling retried steps               | [line 111]()                 |
| `timeouts`           | Map of timers managing step and transaction timeouts| [line 112]()                |
| `isLocked`           | Map to prevent concurrent conflicting saves in one instance | [line 116]()          |

Timers are carefully managed to clear on shutdown and prevent memory leaks.

**Sources**: [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:94-127](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:166-180]()

---

## Transaction Checkpoint Management

Workflows maintain their execution state within a `TransactionCheckpoint` object, which includes:

- The `flow` (a `TransactionFlow` object) detailing the current step states, attempts, and overall transaction state.
- The `context` containing arbitrary data passed along workflow execution.
- An array of `errors` from step executions.

```mermaid
graph LR
    Checkpoint["TransactionCheckpoint"]
    Flow["flow: TransactionFlow"]
    Context["context: TransactionContext"]
    Errors["errors: TransactionStepError[]"]
    
    Checkpoint --> Flow
    Checkpoint --> Context
    Checkpoint --> Errors
    
    Flow --> State["state: TransactionState"]
    Flow --> Steps["steps: Record<string, TransactionStep>"]
    Flow --> Metadata["metadata: { eventGroupId, parentStepIdempotencyKey, ... }"]
    
    Steps --> StepState["invoke and compensate step states"]
    Steps --> Attempts["attempts count, failure count"]
```

Checkpoint persistence uses selective logic to reduce database writes:

- Initial NOT_STARTED state is always saved.
- Final states like DONE, FAILED, REVERTED are saved on transition.
- Waiting to compensate triggers persistence before compensation.
- Async executions trigger version increment and persistence.
- Steps marked with `store: true` and at current execution depth cause persistence.

This mechanism ensures fault tolerance and supports workflow restarts/resumptions.

**Sources**: [packages/core/orchestration/src/transaction/distributed-transaction.ts:5-10](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:182-232](), [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:333-408]()

---

## Distributed Execution Features

### Concurrency Control and Distributed Locking

To avoid race conditions and state corruption during concurrent workflow executions:

- **Redis Implementation** employs Redis locks with a short TTL (~2 seconds):
  - Uses Redis `SET key NX EX` commands to acquire locks by transaction.
  - On lock acquisition, merges current stored state with incoming checkpoint before saving.
  - Releases lock after save completion.
  - Throws if lock acquisition fails to prevent concurrent step executions.

```mermaid
graph TB
    SaveRequest["save() called"]
    CheckAsync{"data.flow._v set?"}
    AcquireLock["#acquireLock(key, ttl=2s)"]
    LockSuccess{"Lock acquired?"}
    GetStored["get() stored data"]
    Merge["TransactionCheckpoint.mergeCheckpoints()"]
    Execute["Execute save pipeline"]
    ReleaseLock["#releaseLock(key)"]
    ThrowError["Throw Error"]
    
    SaveRequest --> CheckAsync
    CheckAsync -->|Yes| AcquireLock
    CheckAsync -->|No| Execute
    AcquireLock --> LockSuccess
    LockSuccess -->|Yes| GetStored
    LockSuccess -->|No| ThrowError
    GetStored --> Merge
    Merge --> Execute
    Execute --> ReleaseLock
```

Lock key pattern: `"workflow_execution:{workflowId}:{transactionId}:lock"`.

- **In-Memory Implementation** uses an in-process `isLocked` map keyed by transactionId to prevent concurrent saves in the same Node process by throwing on conflict.

This locking ensures single-actor mutation of each transaction flow during async or concurrent step executions.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:846-867](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:327-411]()

---

### Race Condition Prevention

Before saving, the storage layer verifies if a step (identified by `stepId`) has already completed on a more recent checkpoint to avoid re-executing completed steps.

```mermaid
graph TB
    Start["#preventRaceConditionExecutionIfNecessary()"]
    CheckInitial{"Is initial checkpoint?"}
    GetLatest["Retrieve latest transaction flow from storage/DB"]
    CheckStepId{"Has stepId option?"}
    GetStepStates["Compare current vs latest step states"]
    CheckDone{"Is latest step in doneStates?"}
    ThrowSkipStep["Throw SkipStepAlreadyFinishedError"]
    CheckFinished{"Is latest flow finished?"}
    ThrowCancelled["Throw SkipCancelledExecutionError"]
    Proceed["Allow save"]
    
    Start --> CheckInitial
    CheckInitial -->|Yes| Proceed
    CheckInitial -->|No| GetLatest
    GetLatest --> CheckStepId
    CheckStepId -->|Yes| GetStepStates
    CheckStepId -->|No| CheckFinished
    GetStepStates --> CheckDone
    CheckDone -->|Yes| ThrowSkipStep
    CheckDone -->|No| CheckFinished
    CheckFinished -->|Yes| ThrowCancelled
    CheckFinished -->|No| Proceed
```

This prevents duplicated work and conflicting state updates.

States considered done include DONE, SKIPPED, FAILED, REVERTED, SKIPPED_FAILURE, and TIMEOUT.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:869-987](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:414-528]()

---

### Retry Scheduling

Failed steps can be retried automatically with delay intervals.

- **Redis Implementation**:
  - Creates delayed BullMQ jobs with a type `JobType.RETRY`.
  - Job IDs encode workflowId, transactionId, stepId, attempt count.
  - Delay is calculated from step retry configuration (interval in seconds).

- **In-Memory Implementation**:
  - Uses `setTimeout` timers scheduled with computed retry delay.
  - Timers are tracked in `retries` map cleansed on shutdown.

Both support precise control of retry intervals per step.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:643-675](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:530-625]()

---

### Timeout Management

Both step-level and overall transaction timeouts are managed.

- **Step Timeout**:
  - Scheduled as a delayed job (`JobType.STEP_TIMEOUT`) per step instance.
  - Redis job ID `step_timeout:{workflowId}:{transactionId}:{stepId}`.

- **Transaction Timeout**:
  - Scheduled as a delayed job (`JobType.TRANSACTION_TIMEOUT`) per transaction.
  - Redis job ID `transaction_timeout:{workflowId}:{transactionId}`.

Timeout jobs trigger compensation or cancellation logic when a step or transaction exceeds allowed time.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:677-730](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:627-716]()

---

### Scheduled Jobs

Workflow scheduling supports:

- CRON expressions or intervals specifying when workflow executions should occur.
- Redis implementation uses BullMQ **repeatable jobs** in the job queue with metadata for limits and patterns.
- In-memory implementation parses CRON expressions and uses timers to schedule execution.

This enables periodic and delayed workflow triggers.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:783-842](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:718-776]()

---

## Database Persistence Strategy

Persistent storage is backed by the `workflow_execution` table in PostgreSQL, saving workflow execution states and metadata:

| Field          | Type   | Purpose                                                       |
|----------------|--------|---------------------------------------------------------------|
| workflow_id    | string | Workflow identifier                                           |
| transaction_id | string | Transaction identifier                                        |
| run_id         | string | Unique run instance id                                        |
| execution      | JSON   | Serialized `TransactionFlow` object containing full state    |
| context        | JSON   | `{ data, errors }` contextual information                     |
| state          | enum   | Current `TransactionState` of workflow                        |
| retention_time | number | Seconds to retain completed executions before deletion       |

Periodic cleanup removes expired entries based on `retention_time`.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:333-416](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:182-264](), [packages/modules/workflow-engine-redis/src/services/workflows-module.ts:85-119]()

---

## Event Subscription System

The `WorkflowOrchestratorService` offers a subscription interface to listen to workflow lifecycle events such as step success, failure, timeout, or workflow finish.

- Subscribers are tracked in a nested map structure:

  ```
  Map<workflowId, Map<transactionId, SubscriberHandler[]>>
  ```

- The Redis-backed implementation uses Redis Pub/Sub channels to propagate notifications across distributed instances:
  - Channels are named like `workflow:<workflowId>`.
  - When a notification is published, all instances subscribed locally to the workflow/transaction are notified.

- Subscribers receive detailed event payloads with step states, error info, and results.

This system allows distributed orchestration components and external services to react to workflow progression asynchronously.

**Sources**: [packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts:108-186](), [packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts:441-501]()

---

## Configuration and Lifecycle

### Application Lifecycle Hooks

Both storage implementations provide startup and shutdown lifecycle methods:

| Hook                    | Redis Implementation                                     | In-Memory Implementation                         |
|-------------------------|---------------------------------------------------------|-------------------------------------------------|
| `onApplicationStart`    | Initializes Redis queues, clears old repeatable jobs, starts workers if `isWorkerMode` | Starts periodic cleanup interval for expired executions   |
| `onApplicationPrepareShutdown` | Closes workers gracefully (waits for running jobs)                | No-op                                             |
| `onApplicationShutdown` | Closes queues, disconnects Redis                          | Clears all timers (`setTimeout`s), clears maps  |

This ensures clean startup and shutdown with no resource leaks.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:159-268](), [packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:129-160]()

---

### Worker Configuration (Redis)

The Redis storage supports configuring three BullMQ queues, each with customizable options:

| Queue Name       | Queue Options Property         | Worker Options Property         |
|------------------|-------------------------------|--------------------------------|
| Main Queue       | `redisMainQueueOptions`        | `redisMainWorkerOptions`        |
| Job Queue        | `redisJobQueueOptions`         | `redisJobWorkerOptions`         |
| Cleaner Queue    | `redisCleanerQueueOptions`     | `redisCleanerWorkerOptions`     |

Options control concurrency limits, backoff strategies, rate limiting, and advanced BullMQ worker behaviors to tune performance and fault tolerance.

**Sources**: [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:84-137](), [packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:173-228]()

---

# Summary Diagram: Workflow Storage and Execution System Entities

```mermaid
graph TD
  subgraph "Medusa Workflow Orchestrator System"
    TransactionOrchestrator["TransactionOrchestrator<br/>(Orchestration Core)"]
    WorkflowOrchestratorServiceRedis["WorkflowOrchestratorService<br/>(Redis Implementation)"]
    WorkflowOrchestratorServiceInMem["WorkflowOrchestratorService<br/>(In-Memory Implementation)"]
    RedisStorage["RedisDistributedTransactionStorage"]
    InMemStorage["InMemoryDistributedTransactionStorage"]
    BullMQQueues["BullMQ Queues (Main, Job, Cleaner)"]
    JSTimers["JavaScript Timers (setTimeout)"]
    WorkflowExecutionService["WorkflowsModuleService (PostgreSQL persistence)"]
    RedisClient["ioredis Redis Client"]
    WorkflowExecutionModel["WorkflowExecution<br/>PostgreSQL Table"]
    SubscribersStorageRedis["Redis Pub/Sub Subscribers"]
    SubscribersStorageInMem["In-Memory Subscribers Map"]
  end

  TransactionOrchestrator -->|Uses Storage Layer| RedisStorage
  TransactionOrchestrator -->|Uses Storage Layer| InMemStorage

  WorkflowOrchestratorServiceRedis --> RedisStorage
  RedisStorage --> BullMQQueues
  RedisStorage --> RedisClient
  BullMQQueues --> RedisClient

  WorkflowOrchestratorServiceInMem --> InMemStorage
  InMemStorage --> JSTimers

  RedisStorage --> WorkflowExecutionService
  InMemStorage --> WorkflowExecutionService
  WorkflowExecutionService --> WorkflowExecutionModel

  WorkflowOrchestratorServiceRedis --> SubscribersStorageRedis
  WorkflowOrchestratorServiceInMem --> SubscribersStorageInMem

  SubscribersStorageRedis --> RedisClient
```

# Summary Diagram: Key Code Entities Mapping to Concepts

```mermaid
graph TD
    // Natural Language Concepts
    StorageImplementation["Storage<br/>(Redis or In-Memory)"]
    JobScheduling["Job Scheduling<br/>(Retries, Timeouts, Cron)"]
    DistributedLocking["Distributed Locking<br/>(Concurrency Control)"]
    TransactionState["Workflow Execution State<br/>(TransactionCheckpoint)"]
    EventSubscriptions["Event Subscription<br/>(Workflow Progress Subscribers)"]
    Persistence["Persistence<br/>(WorkflowExecution Model)"]

    // Code Entities
    RedisStorage["RedisDistributedTransactionStorage<br/>(packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts)"]
    InMemStorage["InMemoryDistributedTransactionStorage<br/>(packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts)"]
    BullMQQueues["BullMQ Queues<br/>(BullMQ)"]
    JSTimers["JS Timers<br/>(setTimeout)"]
    WorkflowExecutionService["WorkflowsModuleService<br/>(packages/modules/workflow-engine-redis/src/services/workflows-module.ts)"]
    WorkflowOrchestratorServiceRedis["WorkflowOrchestratorService (Redis)<br/>(packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts)"]
    WorkflowOrchestratorServiceInMem["WorkflowOrchestratorService (InMem)<br/>(packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts)"]
    SubscribersRedis["Subscribers Map & Redis Pub/Sub"]
    SubscribersInMem["Subscribers Map (in-memory)"]

    StorageImplementation --> RedisStorage
    StorageImplementation --> InMemStorage

    RedisStorage --> BullMQQueues
    InMemStorage --> JSTimers

    RedisStorage --> WorkflowExecutionService
    InMemStorage --> WorkflowExecutionService

    TransactionState --> WorkflowExecutionService
    TransactionState --> RedisStorage
    TransactionState --> InMemStorage

    DistributedLocking --> RedisStorage
    DistributedLocking --> InMemStorage

    JobScheduling --> RedisStorage
    JobScheduling --> InMemStorage

    EventSubscriptions --> WorkflowOrchestratorServiceRedis
    EventSubscriptions --> WorkflowOrchestratorServiceInMem
    EventSubscriptions --> SubscribersRedis
    EventSubscriptions --> SubscribersInMem

    Persistence --> WorkflowExecutionService
```

---

# References

- Redis storage implementation and queue setup: `packages/modules/workflow-engine-redis/src/utils/workflow-orchestrator-storage.ts:65-268`  
- In-memory storage and timers: `packages/modules/workflow-engine-inmemory/src/utils/workflow-orchestrator-storage.ts:94-231`  
- Workflow orchestrator services:  
  - Redis version: `packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts:100-330`  
  - In-memory version: `packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts:102-246`  
- Workflow execution persistence and module service:  
  `packages/modules/workflow-engine-redis/src/services/workflows-module.ts:38-130`  
- Distributed transaction core and orchestrator base class: `packages/core/orchestration/src/transaction/transaction-orchestrator.ts:1-245`  
- Subscription and event notification mechanism:  
  - Redis: `packages/modules/workflow-engine-redis/src/services/workflow-orchestrator.ts:100-186`  
  - In-memory: `packages/modules/workflow-engine-inmemory/src/services/workflow-orchestrator.ts:441-501`  

---

This detailed overview should aid developers and architects working with Medusa's workflow engine internals in understanding the design choices, data flows, and key entities involved in workflow state management and distributed execution.

---

