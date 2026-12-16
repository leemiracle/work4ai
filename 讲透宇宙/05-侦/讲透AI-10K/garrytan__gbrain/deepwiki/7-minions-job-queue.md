<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 7 Minions Job Queue · fetched 2026-11-19 -->

# Minions Job Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/key-files/core-minions-1.md](docs/architecture/key-files/core-minions-1.md)
- [docs/architecture/key-files/core-minions-2.md](docs/architecture/key-files/core-minions-2.md)
- [docs/guides/minions-deployment.md](docs/guides/minions-deployment.md)
- [docs/guides/queue-operations-runbook.md](docs/guides/queue-operations-runbook.md)
- [src/core/bounded-child-exec.ts](src/core/bounded-child-exec.ts)
- [src/core/minions/child-worker-supervisor.ts](src/core/minions/child-worker-supervisor.ts)
- [src/core/minions/handler-timeouts.ts](src/core/minions/handler-timeouts.ts)
- [src/core/minions/handlers/supervisor-audit.ts](src/core/minions/handlers/supervisor-audit.ts)
- [src/core/minions/handlers/sync.ts](src/core/minions/handlers/sync.ts)
- [src/core/minions/queue.ts](src/core/minions/queue.ts)
- [src/core/minions/supervisor.ts](src/core/minions/supervisor.ts)
- [src/core/minions/types.ts](src/core/minions/types.ts)
- [src/core/minions/worker.ts](src/core/minions/worker.ts)
- [test/child-worker-supervisor.test.ts](test/child-worker-supervisor.test.ts)
- [test/e2e/s-managed-sync-job-pull-postgres.test.ts](test/e2e/s-managed-sync-job-pull-postgres.test.ts)
- [test/minions.test.ts](test/minions.test.ts)
- [test/pathological/s-managed-sync-job-pull.test.ts](test/pathological/s-managed-sync-job-pull.test.ts)
- [test/supervisor.test.ts](test/supervisor.test.ts)

</details>



The Minions system is a Postgres-native background task queue built for GBrain, inspired by BullMQ to provide durable, transactional background job execution tightly integrated with the Postgres backend [src/core/minions/queue.ts:1-9](). It supports long-running workflows such as repository sync, embedding generation, fact extraction, and various maintenance operations. By embedding the job state machine inside Postgres, Minions ensures strong consistency and robust concurrency control.

## System Architecture Overview

The system primarily consists of two collaborating components:

- **MinionQueue**: An API for submitting, querying, and transitioning jobs recorded in the `minion_jobs` table. It supports advanced features like idempotent inserts, backpressure caps, dependency trees (parent-child DAGs), scheduling with delays, and replay/retry policies [src/core/minions/queue.ts:1-9]().

- **MinionWorker**: A concurrent in-process job worker that claims `waiting` jobs from the queue, runs registered handler functions in a promise pool, manages lock leases and renewal, applies per-job timeouts, and processes job results (completion, failure, cancellations) [src/core/minions/worker.ts:3-13]().

Together, these implement a robust, scalable, and resilient background job execution framework that fits naturally into the Postgres-backed GBrain environment.

### Component Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Job Submission"["Job Submission"]
        "Worker Loop"["Worker Loop"]
        "State Storage"["State Storage"]
        "Task Handler"["Task Handler"]
        "Infrastructure Resilience"["Infrastructure Resilience"]
    end

    subgraph "Code Entity Space"
        "MinionQueue"["Class: MinionQueue"]
        "MinionWorker"["Class: MinionWorker"]
        "minion_jobs"["Table: minion_jobs"]
        "MinionHandler"["Type: MinionHandler"]
        "RetryMatcher"["Module: retry-matcher.ts"]
    end

    "Job Submission" --> "MinionQueue"
    "Worker Loop" --> "MinionWorker"
    "State Storage" --> "minion_jobs"
    "Task Handler" --> "MinionHandler"
    "Infrastructure Resilience" --> "RetryMatcher"

    "MinionQueue" -- "inserts into" --> "minion_jobs"
    "MinionWorker" -- "claims from" --> "minion_jobs"
    "MinionWorker" -- "executes" --> "MinionHandler"
    "MinionWorker" -- "consults" --> "RetryMatcher"
```

**Sources:** [src/core/minions/queue.ts:1-9](), [src/core/minions/worker.ts:3-13](), [src/core/minions/types.ts:19-28](), [src/core/minions/worker.ts:61-62]()

### Execution Subsystems & Code Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Process Supervision"["Process Supervision"]
        "Timeout Management"["Timeout Management"]
        "Job Isolation"["Job Isolation"]
        "Admission Control"["Admission Control"]
    end

    subgraph "Code Entity Space"
        "MinionSupervisor"["Class: MinionSupervisor"]
        "HandlerTimeouts"["Module: handler-timeouts.ts"]
        "ChildJobRunner"["Module: child-job-runner.ts"]
        "AdmissionControl"["Module: admission.ts"]
    end

    "Process Supervision" --> "MinionSupervisor"
    "Timeout Management" --> "HandlerTimeouts"
    "Job Isolation" --> "ChildJobRunner"
    "Admission Control" --> "AdmissionControl"

    "MinionSupervisor" -- "spawns" --> "ChildJobRunner"
    "HandlerTimeouts" -- "provides maps for" --> "MinionQueue"
    "AdmissionControl" -- "guards" --> "MinionQueue"
```

**Sources:** [src/core/minions/supervisor.ts:1-27](), [src/core/minions/handler-timeouts.ts:1-46](), [src/core/minions/queue.ts:30-36](), [src/core/minions/worker.ts:55-59]()

## Job Lifecycle and States

Jobs in Minions move through a defined state machine stored in the `minion_jobs` table. The job transitions are triggered by queue operations and worker actions. Key job states include:

| State | Description |
|---|---|
| `waiting` | Job is ready to be claimed for processing [src/core/minions/types.ts:20]() |
| `active` | Job has been claimed and is currently being worked on; holds a `lock_token` [src/core/minions/types.ts:21]() |
| `completed` | Job finished successfully with a stored `result` [src/core/minions/types.ts:22]() |
| `failed` | Job failed but has remaining retry attempts [src/core/minions/types.ts:23]() |
| `delayed` | Job is postponed until a specific `delay_until` timestamp [src/core/minions/types.ts:25]() |
| `dead` | Job failed and exhausted all retry attempts [src/core/minions/types.ts:26]() |
| `cancelled` | Job was manually cancelled or terminated by a timeout [src/core/minions/types.ts:27]() |
| `waiting-children` | Parent job suspended until all its child jobs reach terminal states [src/core/minions/types.ts:28]() |
| `paused` | Job temporarily suspended, not claimable by workers [src/core/minions/types.ts:29]() |

### State Machine Diagram

The following diagram illustrates valid transitions among job states and the queue operations that cause them:

```mermaid
stateDiagram-v2
    [*] --> waiting : MinionQueue.add()
    waiting --> active : MinionQueue.claim()
    active --> completed : MinionQueue.completeJob()
    active --> failed : MinionQueue.failJob()
    failed --> delayed : Backoff policy
    delayed --> waiting : MinionQueue.promoteDelayed()
    failed --> dead : Max attempts exhausted
    active --> waiting_children : Spawning children
    waiting_children --> waiting : All children terminal
    active --> cancelled : MinionQueue.cancelJob() or timeout
    waiting --> paused : Pause job
    paused --> waiting : Resume job
```

Jobs also support parent-child DAG relationships to model complex job dependencies, allowing coordination of multi-task workflows with failure policies as to whether parent jobs fail or continue on child failures.

**Sources:** [src/core/minions/types.ts:19-29](), [test/minions.test.ts:141-176]()

## Core Features

- **Transactional Idempotency:** Jobs can include an `idempotency_key` to avoid duplicate insertion of similar work, enabling safe retries and backpressure [src/core/minions/types.ts:156](), [src/core/minions/queue.ts:20]().

- **Backpressure Controls:** The queue supports caps such as `maxWaiting` and `maxPending` to limit the number of waiting or active jobs with identical parameters, ensuring graceful load regulation [src/core/minions/types.ts:169-177](), [src/core/minions/queue.ts:30-36]().

- **Stall Detection and Recovery:** Jobs hold `lock_token`s with lock leases that workers must renew. Failure to renew triggers stall recovery where dead or crashed workers’ jobs can be reclaimed without losing attempts [src/core/minions/types.ts:62-63](), [src/core/minions/queue.ts:75-85]().

- **Per-Job Timeouts:** Jobs specify `timeout_ms` for wall-clock execution limits independent of their lock duration, allowing corrective fail/cancel actions on runaway jobs. Defaults vary by handler type (e.g., 30m for `subagent` tasks) [src/core/minions/handler-timeouts.ts:56-81]().

- **Quiet Hours:** Jobs may declare execution windows where processing is deferred to avoid noisy or costly runs during off-hours. This gating occurs at claim time [src/core/minions/worker.ts:151-157](), [src/core/minions/types.ts:95]().

- **Memory Usage Watchdog:** The worker measures accurate resident memory (RSS anon+shmem) to detect leaks or excessive usage via `/proc/self/status`. Surpassing configured limits initiates a graceful shutdown [src/core/minions/worker.ts:100-133]().

- **Infrastructure-Aware Error Handling:** Certain abort reasons such as lock renewal failure or lost DB connection are treated as transient infrastructure issues that do not burn job attempts but rather let the stall detector reclaim jobs cleanly [src/core/minions/worker.ts:82-85]().

- **Priority and Niceness:** Jobs support priority levels, and worker processes can be started with a niceness level to influence OS scheduling [src/core/minions/types.ts:42](), [src/core/minions/supervisor.ts:99-107]().

**Sources:** [src/core/minions/handler-timeouts.ts:56-116](), [src/core/minions/types.ts:42-177](), [src/core/minions/worker.ts:82-157](), [src/core/minions/queue.ts:20-85](), [src/core/minions/queue.ts:30-36]()

## Deployment and Operations

The Minions infrastructure is managed via the `gbrain jobs` CLI commands, primarily:

- `gbrain jobs work`: Runs a `MinionWorker` instance which polls for and processes jobs.

- `gbrain jobs supervisor`: Manages a child worker process with health monitoring, automatic restarts on crash, PID file locking, and signaling behavior for graceful shutdown. It isolates the worker in a subprocess to safeguard from misbehaving handlers [src/core/minions/supervisor.ts:1-27]().

Typical deployment involves the worker running continuously, possibly supervised by the `MinionSupervisor` process for stability. Worker concurrency is configurable (default 2 workers), and long-running jobs benefit from lock lease renewals and stall recovery.

The Minion background system integrates tightly with GBrain maintenance and autopilot routines:

- The `autopilot-cycle` Minion job encapsulates brain-wide maintenance phases such as linting, syncing, embedding, and orphan cleanup [src/core/minions/handlers/sync.ts:7-7]().

- Maintenance phases are split into per-source phases and global phases to prevent redundant work across overlapping runs.

- The worker pre-refreshes AI Gateway provider state ahead of handling work that depends on up-to-date remote API authentication and tokens [src/core/minions/worker.ts:30-30]().

### Subsections

- **MinionQueue & Worker Architecture**: For details on MinionQueue CRUD operations, claim cycles, lock renewal mechanisms, job states, handler timeouts, idempotency keys, parent-child DAGs, token accounting, and backpressure, see [MinionQueue & Worker Architecture](#7.1).
- **Shell Jobs, Plugin Handlers & Deployment**: For details on shell handlers, audit trails, built-in handler registration, the supervisor process lifecycle, auto-restart mechanisms, RSS watchdog, and deployment patterns (systemd, Fly.io, Docker), see [Shell Jobs, Plugin Handlers & Deployment](#7.2).

**Sources:** [src/core/minions/supervisor.ts:1-27](), [src/core/minions/worker.ts:3-30](), [src/core/minions/handlers/sync.ts:7-7](), [src/core/minions/queue.ts:1-9]()

---

