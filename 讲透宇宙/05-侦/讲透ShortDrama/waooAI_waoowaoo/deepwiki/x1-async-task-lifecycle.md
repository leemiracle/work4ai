<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · extra page Async Task Lifecycle · fetched 2026-11-12 -->

# Async Task Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/async-task-lifecycle.md

</details>



This page details the asynchronous task lifecycle within the waoowaoo platform, focusing on how tasks are submitted, executed, and managed, particularly concerning retries, provider interactions, and terminal states. It covers the core components in `src/lib/task` responsible for task submission, idempotency, execution checkpoints, and the terminal outbox, as well as handlers for various media types and associated integration tests.

## Why This Design

Tasks are the sole business facts for long-running executions. Execution permits (attempts, retries, timeouts, cancellations, capacity) are managed by Temporal, while business facts (Task, Billing, Resource, FollowUp) are owned by the MySQL database. These two systems do not interpret each other's state.

This design avoids using systems like BullMQ, Outbox, DB claim/lease/heartbeat, reconcilers, or Redis concurrency gates, which historically led to stale windows when interpreting "who is running." The shared boundary is detailed in the Temporal Durable Execution documentation.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:5-12]()

## Invariants

The task lifecycle adheres to several critical invariants to ensure consistency, reliability, and correctness:

*   **TL-01 — Task creation has a single transactional entry point.** Validation, billing freezes, task rows, pending resources, and FollowUp members are committed within the same transaction. Execution is scheduled only after this commit. Routes, Workers, and callers must not construct task rows independently or initiate execution out-of-band after commit.
*   **TL-05 — An attempt has only one owner.** Business attempts are created by the Workflow and projected onto the Task. Database status, lease, heartbeat freshness, or queue jobs do not have the authority to claim an attempt otherwise.
*   **TL-06 — Infrastructure retries do not consume business attempts.** The same attempt identity is reused. A new business attempt is only advanced if the enclosed operation registry and committed side-effect facts allow replay. Error codes, messages, and exception types do not authorize replay. If retries are still possible, the Task/Resource/Billing must not be written as finally failed.
*   **TL-08 — Provider invocations have an independent idempotency fence.** The ledger freezes the logical identity, input fingerprint, route, external ID, and result. Re-submission is only allowed if explicitly unaccepted, or if the Provider supports the same idempotent identity. If the acceptance result is unclear, `outcome_unknown` is written, and automatic submission stops. Billing handlers must read the actually accepted route from the ledger to write the final state and provenance – the primary model in the request is not the source of truth for success.
*   **TL-09 — The terminal writer is unique.** Task final state, billing settlement, Resource/Lineage materialization, and FollowUp member updates are committed in the same transaction. Exact replay returns the same receipt. Long-running Activities do not directly write the final state.
*   **TL-10 — Committed results take precedence over late cancellations.** Once a handler result checkpoint is committed, even if a cancellation arrives later, the system must conclude based on that result and must not rewrite it to canceled/failed/refund. A Task's final state cannot be reopened. Provider compensation can only be triggered by a committed canceled receipt.
*   **TL-12 — Batch members are frozen in the creation transaction.** When creating multiple Tasks in a single call, all must be created or all rolled back, and the complete set of members must be frozen in the same transaction. There is no collecting/seal phase. Early, duplicate, or out-of-order final states are reconciled idempotently by member identity.
*   **TL-16 — Results are materialized only once.** Each media Task is pointed to a unique materializer by the registry. Replaying the same Task/result must be idempotent. The Task result is a handover input, not a secondary domain database.
*   **TL-22 — If the execution plane is unavailable, submission fails closed.** If execution cannot be confirmed as durably accepted, the caller must not claim the Task has been submitted. Fire-and-forget, side-channel queues, or periodic scanning for fallback are prohibited.
*   **TL-23 — Failure, retry, and cancellation are three distinct facts.** When retries are still possible, only "retrying" is projected. Final failure only persists native evidence, product explanation, context, and recovery facts as a single `FailureRecord`. The Task is the sole owner of this fact. Resource only saves the lifecycle and reads failure via the current `taskId`. User cancellation only writes "canceled," and the failure must be empty. Public exports can only project allow-list details; consumers must not infer status from messages.
*   **TL-24 — Workers only execute frozen plans.** The payload carries the planner-validated model, canonical parameters, and precise Resource version. Handlers do not read current project configurations, do not supplement capability defaults, do not change models, and do not silently discard frozen fields.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-46]()

## Authoritative Entry Points

The core components governing the async task lifecycle are located in the following areas:

*   **Task Definition, Registry, and Atomic Creation:** `src/lib/task/**`
*   **Execution Scheduling and Workflow/Activity:** `src/lib/temporal/**`
*   **Provider Submission Fence:** `src/lib/task/provider-invocation.ts`
*   **Terminal State and Materialization:** `src/lib/task/terminal/**`, `src/lib/workspace-resource/task-materializer.ts`

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:48-52]()

## Task Lifecycle Overview

The following diagram illustrates the high-level flow of an asynchronous task, from submission to its terminal state.

```mermaid
graph TD
    subgraph "Client/API"
        A[Task Submission] --> B{Validate & Freeze Billing}
    end

    subgraph "Database (MySQL)"
        B --> C[Create Task Record]
        C --> D[Create Pending Resource/FollowUp]
        D -- "Transactional Commit" --> E[Task Created]
    end

    subgraph "Temporal Workflow"
        E --> F(Schedule Workflow)
        F --> G(Workflow Execution)
        G -- "Activity Invocation" --> H[Provider Invocation Fence]
    end

    subgraph "Provider Gateway"
        H --> I{Provider Call (Idempotent)}
        I -- "Success/Failure" --> J[Provider Response]
    end

    subgraph "Temporal Activity"
        J --> K[Process Provider Response]
        K -- "Checkpoint" --> L[Update Task State]
    end

    subgraph "Database (MySQL)"
        L --> M[Terminal Writer]
        M -- "Transactional Commit" --> N[Update Task Final State]
        N --> O[Materialize Resource/Lineage]
        N --> P[Settle Billing]
        N --> Q[Update FollowUp Members]
    end

    subgraph "Client/API"
        N --> R[Notify Client]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
```
Title: "Async Task High-Level Flow"

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-46]()

## Task Submission and Atomic Creation

Task submission begins with a single transactional entry point. This ensures that all related entities—task records, billing freezes, pending resources, and follow-up members—are created and committed atomically. Only after a successful commit is the task scheduled for execution. This prevents partial states and ensures data consistency.

The core logic for task definition, registration, and atomic creation resides in `src/lib/task/**`.

```mermaid
graph TD
    subgraph "Client Request"
        A[API Call: Create Task]
    end

    subgraph "Application Layer"
        A --> B{Validate Task Request}
        B --> C{Freeze Billing Credits}
        C --> D{Prepare Task Data}
        D --> E{Prepare Pending Resources}
        E --> F{Prepare FollowUp Members}
    end

    subgraph "Database Transaction (Prisma)"
        F -- "Start Transaction" --> G[Create Task Record]
        G --> H[Create Pending Workspace Resources]
        H --> I[Create FollowUp Records]
        I -- "Commit Transaction" --> J[Task Created & Persisted]
        J -- "On Failure: Rollback" --> K[Transaction Rolled Back]
    end

    subgraph "Temporal Scheduling"
        J --> L(Schedule Temporal Workflow)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Title: "Task Submission and Atomic Creation Flow"

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:14-18]()
- `src/lib/task/**`

## Provider Idempotency and Invocation Fence

The system employs a robust idempotency fence for provider invocations, managed by `src/lib/task/provider-invocation.ts`. This ensures that external provider calls are not duplicated unnecessarily and that billing is accurate. The ledger records the logical identity, input fingerprint, route, external ID, and result of each invocation. Re-submission to a provider is only permitted if the previous attempt was explicitly unaccepted or if the provider natively supports idempotent retries with the same identity. If the outcome of a provider call is ambiguous, `outcome_unknown` is recorded, and automatic submission ceases.

Billing handlers are critical here; they must consult the ledger to determine the *actually accepted route* from the provider, rather than relying on the primary model specified in the initial request. This ensures that the final state and provenance are correctly recorded, adhering to invariant TL-08.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:26-30]()
- `src/lib/task/provider-invocation.ts`

## Execution Checkpoints and Terminal Outbox

During task execution, checkpoints are established to track progress and enable recovery. The final state of a task, including billing settlement, resource materialization, lineage updates, and follow-up member updates, is handled by a unique terminal writer. This process is transactional, ensuring atomicity.

The `src/lib/task/terminal/**` module and `src/lib/workspace-resource/task-materializer.ts` are responsible for managing the terminal state and materializing results. A key invariant (TL-09) states that the terminal writer is unique, and exact replay of a task should yield the same receipt. Long-running activities do not directly write the final state; instead, they report back to the workflow, which then orchestrates the terminal writer.

Crucially, once a handler result checkpoint is committed, it takes precedence over any subsequent cancellation requests (TL-10). This means a task's final state cannot be reopened, and provider compensation can only be triggered by a committed canceled receipt.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:31-34]()
- [docs/architecture/modules/async-task-lifecycle.md:51-52]()
- `src/lib/task/terminal/**`
- `src/lib/workspace-resource/task-materializer.ts`

## Handlers for Workspace-Resource Image/Video/Voice/Audio

The platform supports various media types, each with specific handlers for task execution and materialization. These handlers are responsible for interacting with AI providers to generate or process media and then materializing the results into workspace resources.

*   **Image & Video Production:** `src/lib/image-generation`, `src/lib/video-generation`, `src/lib/video-compose`. These modules handle image and video task processing, including video merging, composition, ratio policies, and managing edit scripts and video groups within the schema.
*   **Audio Production (Music, Voice, Mixing):** `src/lib/music`, `src/lib/voice`. These modules manage audio artifacts and their handlers, integrating with providers like ElevenLabs, Fal, and Google. They also support music direction skills and deterministic mixing.

A critical lesson learned (from `docs/architecture/modules/async-task-lifecycle.md:56-57`) is that all charged media types (image, video, music, voice) must consistently use the same handover entry point and read the *actual accepted route* from the ledger for billing. Previously, some media types incorrectly relied on the primary model specified in the request, leading to discrepancies.

The `src/lib/workspace-resource/task-materializer.ts` plays a central role in ensuring that the results of these media tasks are correctly materialized into the workspace resource tree. Each media task type is mapped to a unique materializer via the registry (TL-16), ensuring idempotent result materialization.

Sources:
- [docs/architecture/modules/async-task-lifecycle.md:35-38]()
- [docs/architecture/modules/async-task-lifecycle.md:56-57]()
- `src/lib/image-generation`
- `src/lib/video-generation`
- `src/lib/video-compose`
- `src/lib/music`
- `src/lib/voice`
- `src/lib/workspace-resource/task-materializer.ts`

## Tests and Integration

The robustness of the async task lifecycle is validated through comprehensive integration tests, particularly within `tests/integration/task`. These tests cover various scenarios, including task submission, retry mechanisms, provider interactions, and terminal state handling.

Specific areas of testing include:

*   **Retry Progress:** Ensuring that retry progress activities are correctly registered and that auxiliary projections do not indefinitely block external tasks (from `docs/architecture/modules/async-task-lifecycle.md:70-71`).
*   **Concurrency and Race Conditions:** Addressing issues like race conditions between cancellation and completion, ensuring that "committed results take precedence" (TL-10) is upheld even with transport changes (from `docs/architecture/modules/async-task-lifecycle.md:60-62`).
*   **Failure Handling:** Verifying that failures and cancellations consume only the registry, target, and canonical error, while full payloads are reserved for successful paths (from `docs/architecture/modules/async-task-lifecycle.md:65-68`). Also, ensuring that `FailureRecord` ownership and projection via `taskId` are correct (TL-23) (from `docs/architecture/modules/async-task-lifecycle.md:69-70`).
*   **Provider Integration:** Testing provider idempotency and ensuring that actual accepted routes are used for billing (TL-08) (from `docs/architecture/modules/async-task-lifecycle.md:56-57`).

Sources:
- `tests/integration/task`
- [docs/architecture/modules/async-task-lifecycle.md:56-73]()

---

