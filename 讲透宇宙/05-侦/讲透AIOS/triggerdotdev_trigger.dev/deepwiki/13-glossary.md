<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 13 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/env.server.ts](apps/webapp/app/env.server.ts)
- [apps/webapp/app/v3/runEngine.server.ts](apps/webapp/app/v3/runEngine.server.ts)
- [docs/ai-chat/actions.mdx](docs/ai-chat/actions.mdx)
- [docs/ai-chat/anatomy.mdx](docs/ai-chat/anatomy.mdx)
- [docs/ai-chat/error-handling.mdx](docs/ai-chat/error-handling.mdx)
- [docs/ai-chat/how-it-works.mdx](docs/ai-chat/how-it-works.mdx)
- [docs/ai-chat/mcp.mdx](docs/ai-chat/mcp.mdx)
- [docs/ai-chat/patterns/branching-conversations.mdx](docs/ai-chat/patterns/branching-conversations.mdx)
- [docs/ai-chat/patterns/human-in-the-loop.mdx](docs/ai-chat/patterns/human-in-the-loop.mdx)
- [docs/ai-chat/patterns/oom-resilience.mdx](docs/ai-chat/patterns/oom-resilience.mdx)
- [docs/ai-chat/patterns/skills.mdx](docs/ai-chat/patterns/skills.mdx)
- [docs/ai-chat/patterns/tool-result-auditing.mdx](docs/ai-chat/patterns/tool-result-auditing.mdx)
- [docs/ai-chat/testing.mdx](docs/ai-chat/testing.mdx)
- [docs/ai-chat/tools.mdx](docs/ai-chat/tools.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/guides/ai-agents/overview.mdx](docs/guides/ai-agents/overview.mdx)
- [docs/guides/example-projects/mastra-agents-with-memory.mdx](docs/guides/example-projects/mastra-agents-with-memory.mdx)
- [docs/guides/example-projects/openai-agent-sdk-guardrails.mdx](docs/guides/example-projects/openai-agent-sdk-guardrails.mdx)
- [docs/guides/example-projects/openai-agents-sdk-typescript-playground.mdx](docs/guides/example-projects/openai-agents-sdk-typescript-playground.mdx)
- [docs/guides/example-projects/smart-spreadsheet.mdx](docs/guides/example-projects/smart-spreadsheet.mdx)
- [docs/guides/introduction.mdx](docs/guides/introduction.mdx)
- [docs/mcp-tools.mdx](docs/mcp-tools.mdx)
- [docs/v3-openapi.yaml](docs/v3-openapi.yaml)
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
- [packages/build/CHANGELOG.md](packages/build/CHANGELOG.md)
- [packages/build/package.json](packages/build/package.json)
- [packages/cli-v3/CHANGELOG.md](packages/cli-v3/CHANGELOG.md)
- [packages/cli-v3/package.json](packages/cli-v3/package.json)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/v3/apiClient/index.ts](packages/core/src/v3/apiClient/index.ts)
- [packages/react-hooks/CHANGELOG.md](packages/react-hooks/CHANGELOG.md)
- [packages/react-hooks/package.json](packages/react-hooks/package.json)
- [packages/rsc/CHANGELOG.md](packages/rsc/CHANGELOG.md)
- [packages/rsc/package.json](packages/rsc/package.json)
- [packages/trigger-sdk/CHANGELOG.md](packages/trigger-sdk/CHANGELOG.md)
- [packages/trigger-sdk/package.json](packages/trigger-sdk/package.json)

</details>





This wiki page defines the technical terminology, internal jargon, and domain-specific concepts used throughout the Trigger.dev codebase. It serves as a comprehensive reference for onboarding engineers to bridge the gap between high-level platform features and their low-level implementations.

## Purpose and Scope
This page covers codebase-specific acronyms, architectural primitives, storage models, and system components with strict pointers to relevant source files and classes across the monorepo workspace.

---

## Core Domain Entities

### Task
The fundamental unit of work defined by the developer. A task is identified by a unique string ID and contains the logic to be executed.
*   **Implementation**: Defined via the `task()` function in the SDK [packages/trigger-sdk/package.json:29-32]().
*   **Validation**: Task options include unique identifiers, schema validation with Zod, and machine presets [apps/webapp/app/env.server.ts:49-60]().

Sources: [apps/webapp/app/env.server.ts:49-60](), [packages/trigger-sdk/package.json:29-32]()

### Run
A single execution instance of a Task. Runs have a lifecycle managed by the `RunEngine` [internal-packages/run-engine/src/engine/index.ts:126-165]().
*   **States**: Managed through status transitions (e.g., `PENDING`, `QUEUED`, `EXECUTING`, `COMPLETED`, `FAILED`) [internal-packages/run-engine/src/engine/types.ts:108-117]().
*   **Storage**: State is stored via the `RunStore` abstraction, which can route between PostgreSQL and dedicated run-ops storage [internal-packages/run-engine/src/engine/index.ts:146-146]().

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165](), [internal-packages/run-engine/src/engine/index.ts:146-146](), [internal-packages/run-engine/src/engine/types.ts:108-117]()

### Attempt
A specific try at executing a Run. A Run can have multiple attempts if retries are configured. The `RunAttemptSystem` manages the lifecycle of these individual tries [internal-packages/run-engine/src/engine/index.ts:153-153]().
*   **Execution**: Handled by worker processes that manage attempt lifecycle hooks and error handling [packages/core/package.json:58-61]().

Sources: [internal-packages/run-engine/src/engine/index.ts:153-153](), [packages/core/package.json:58-61]()

### Waitpoint
A primitive that allows a Run to suspend execution until a condition is met (e.g., a timer expires, another run completes, or a manual trigger occurs).
*   **Implementation**: Managed by the `WaitpointSystem` [internal-packages/run-engine/src/engine/index.ts:161-161]().
*   **Types**: Includes `DATETIME`, `RUN`, and `MANUAL` waitpoints [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:10-12]().

Sources: [internal-packages/run-engine/src/engine/index.ts:161-161](), [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:10-12]()

### AI Agent (Chat)
Durable AI SDK chat completions that survive process restarts. The platform provides managed session state and streaming support.
*   **Chat Agent**: Defined via `chat.agent()` to handle multi-turn conversations [packages/trigger-sdk/package.json:36-36]().
*   **Compaction**: An optimization for long-running sessions to manage context window limits [docs/docs.json:120-120]().
*   **Skills**: Portable instruction sets and tools bundled into the deploy image via `skills.define()` [packages/build/CHANGELOG.md:221-222]().

Sources: [docs/docs.json:120-120](), [packages/build/CHANGELOG.md:221-222](), [packages/trigger-sdk/package.json:36-36]()

---

## Execution Engine Concepts

### RunEngine
The core orchestration class that coordinates all subsystems (Enqueue, Dequeue, Waitpoints, etc.) to process task runs [internal-packages/run-engine/src/engine/index.ts:126-165](). It utilizes specialized systems like `EnqueueSystem` [internal-packages/run-engine/src/engine/index.ts:158-158]() and `DequeueSystem` [internal-packages/run-engine/src/engine/index.ts:155-155]().

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165](), [internal-packages/run-engine/src/engine/index.ts:155-158]()

### Checkpoint
A serialized state of a running process (CPU and memory) that allows it to be paused and resumed later.
*   **System**: `CheckpointSystem` [internal-packages/run-engine/src/engine/index.ts:159-159]().

Sources: [internal-packages/run-engine/src/engine/index.ts:159-159]()

### Execution Snapshot
A record of a run's state at a specific point in time, including its environment and progress, forming a linked list chain.
*   **System**: `ExecutionSnapshotSystem` [internal-packages/run-engine/src/engine/index.ts:153-153]().

Sources: [internal-packages/run-engine/src/engine/index.ts:153-153]()

### Fair Queue (MARQS)
The "Multitenant Asynchronous Reliable Queueing System". It uses a Fair Queueing strategy to ensure that no single environment or project can starve others of resources.
*   **Strategy**: Uses `FairQueueSelectionStrategy` for cross-tenant fairness [internal-packages/run-engine/src/engine/index.ts:54-54]().
*   **Implementation**: Uses Redis for sharded queue management and concurrency limits [internal-packages/run-engine/src/engine/index.ts:1-5]().

Sources: [internal-packages/run-engine/src/engine/index.ts:1-5](), [internal-packages/run-engine/src/engine/index.ts:54-54]()

### Debounce
A mechanism to delay the execution of a run if multiple triggers occur within a short window.
*   **System**: `DebounceSystem` [internal-packages/run-engine/src/engine/index.ts:161-161]().

Sources: [internal-packages/run-engine/src/engine/index.ts:161-161]()

### TTL (Time To Live)
A system that automatically expires and cleans up enqueued runs that haven't been claimed within a certain timeframe.
*   **System**: `TtlSystem` [internal-packages/run-engine/src/engine/index.ts:163-163]().
*   **Worker**: Uses a specialized `ttlWorker` to process expirations [internal-packages/run-engine/src/engine/index.ts:129-129]().

Sources: [internal-packages/run-engine/src/engine/index.ts:129-129](), [internal-packages/run-engine/src/engine/index.ts:163-163]()

---

## System Architecture Entities

### Supervisor
The service that manages workload execution, abstracting container management for Kubernetes or Docker.
*   **Managed Supervisor**: The app responsible for pod/container lifecycle [packages/core/package.json:1-50]().
*   **Workload Manager**: Internal abstraction for resource monitoring and pod cleaning [packages/core/package.json:1-50]().

Sources: [packages/core/package.json:1-50]()

### Background Worker
The actual process or container that executes the task code provided by the user.
*   **Worker Catalog**: Schema defining the available tasks and their configurations [internal-packages/run-engine/src/engine/workerCatalog.ts:1-10]().

Sources: [internal-packages/run-engine/src/engine/workerCatalog.ts:1-10]()

### Run-Ops DB Split
A scaling architecture where run execution state is moved to a dedicated database, separate from the control-plane metadata.
*   **Implementation**: Configured via environment variables and routing run stores [apps/webapp/app/env.server.ts:11-11]().

Sources: [apps/webapp/app/env.server.ts:11-11]()

---

## Infrastructure & Protocols

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OTLP** | OpenTelemetry Line Protocol, used for traces and metrics | [internal-packages/run-engine/src/engine/index.ts:2-9]() |
| **S2 Streamstore** | High-performance log storage used for deployment logs and realtime streams | [packages/cli-v3/package.json:86-86]() |
| **RunLocker** | Redis-based distributed locking mechanism to prevent race conditions | [internal-packages/run-engine/src/engine/index.ts:68-68]() |
| **Depot** | Remote build service for Docker images | [packages/cli-v3/package.json:81-81]() |
| **MARQS** | Multitenant Asynchronous Reliable Queueing System | [internal-packages/run-engine/src/engine/index.ts:54-54]() |
| **MCP** | Model Context Protocol, used for AI assistant integration | [packages/cli-v3/package.json:15-15]() |

Sources: [internal-packages/run-engine/src/engine/index.ts:2-9](), [internal-packages/run-engine/src/engine/index.ts:54-54](), [internal-packages/run-engine/src/engine/index.ts:68-68](), [packages/cli-v3/package.json:15-15](), [packages/cli-v3/package.json:81-81](), [packages/cli-v3/package.json:86-86]()

---

## Code Entity Mapping

### Run Execution Flow Mapping

Diagram: Run Execution Flow Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TriggerTask["TriggerTask"] --> WaitCondition["WaitCondition"]
        WaitCondition --> ResumeExecution["ResumeExecution"]
    end

    subgraph CodeEntitySpace
        SDK["packages/trigger-sdk/package.json::task()"]
        RunEngine["internal-packages/run-engine/src/engine/index.ts::RunEngine"]
        WaitpointSystem["internal-packages/run-engine/src/engine/systems/waitpointSystem.ts::WaitpointSystem"]
        CheckpointSystem["internal-packages/run-engine/src/engine/systems/checkpointSystem.ts::CheckpointSystem"]
        EnqueueSystem["internal-packages/run-engine/src/engine/systems/enqueueSystem.ts::EnqueueSystem"]
    end

    SDK --> EnqueueSystem
    EnqueueSystem --> RunEngine
    RunEngine --> WaitpointSystem
    WaitpointSystem --> CheckpointSystem
    ResumeExecution --> WaitpointSystem
```

Sources: [internal-packages/run-engine/src/engine/index.ts:126-165](), [internal-packages/run-engine/src/engine/systems/checkpointSystem.ts:1-10](), [internal-packages/run-engine/src/engine/systems/enqueueSystem.ts:1-10](), [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:1-10](), [packages/trigger-sdk/package.json:29-32]()

### Infrastructure Component Interaction

Diagram: Infrastructure Component Interaction
```mermaid
graph LR
    subgraph SDK_CLI_Space
        SDK["packages/trigger-sdk/package.json"]
        CLI["packages/cli-v3/package.json"]
    end

    subgraph Platform_Space
        RunQueue["internal-packages/run-engine/src/run-queue/index.ts::RunQueue"]
        RunEngine["internal-packages/run-engine/src/engine/index.ts::RunEngine"]
        DequeueSystem["internal-packages/run-engine/src/engine/systems/dequeueSystem.ts::DequeueSystem"]
    end

    subgraph Storage_Infrastructure
        PrismaClient["internal-packages/database/prisma/schema.prisma::PrismaClient"]
        RedisClient["internal-packages/run-engine/src/engine/index.ts::createRedisClient"]
    end

    SDK --> RunQueue
    CLI --> PrismaClient
    RunQueue --> RedisClient
    DequeueSystem --> RunQueue
    RunEngine --> PrismaClient
```

Sources: [internal-packages/database/prisma/schema.prisma:1-13](), [internal-packages/run-engine/src/engine/index.ts:1-5](), [internal-packages/run-engine/src/engine/index.ts:126-170](), [internal-packages/run-engine/src/engine/systems/dequeueSystem.ts:1-10](), [internal-packages/run-engine/src/run-queue/index.ts:1-10](), [packages/cli-v3/package.json:1-1](), [packages/trigger-sdk/package.json:1-1]()

---

## Abbreviations
*   **MARQS**: Multitenant Asynchronous Reliable Queueing System [internal-packages/run-engine/src/engine/index.ts:54-54]()
*   **OTEL**: OpenTelemetry [internal-packages/run-engine/src/engine/index.ts:2-9]()
*   **WP**: Waitpoint [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:10-12]()
*   **RQ**: Run Queue [internal-packages/run-engine/src/engine/index.ts:54-54]()
*   **S2**: Streamstore (Log storage) [packages/cli-v3/package.json:86-86]()
*   **MCP**: Model Context Protocol [packages/cli-v3/package.json:15-15]()

Sources: [internal-packages/run-engine/src/engine/index.ts:2-9](), [internal-packages/run-engine/src/engine/index.ts:54-54](), [internal-packages/run-engine/src/engine/systems/waitpointSystem.ts:10-12](), [packages/cli-v3/package.json:15-15](), [packages/cli-v3/package.json:86-86]()