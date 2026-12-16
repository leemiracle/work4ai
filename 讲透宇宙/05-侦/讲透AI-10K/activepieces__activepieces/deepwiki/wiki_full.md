# Page: Introduction to Activepieces

# Introduction to Activepieces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [package.json](package.json)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This page serves as the entry point to the Activepieces documentation, introducing its purpose, key features, high-level architecture, and deployment model. As a parent page, it provides a broad overview and links to detailed child pages for specific domains.

For detailed coverage of fundamental terms, see [Core Concepts](#1.1). For edition differences, licensing, and billing integration, see [Editions and Licensing](#1.2).

Sources: [README.md:22-55](), [package.json:1-4]()

## What is Activepieces?

Activepieces is an open-source workflow automation platform positioned as an extensible, AI-first alternative to Zapier. It enables users to build automated workflows (called "flows") connecting hundreds of third-party SaaS applications through a visual React-based canvas.

Key platform characteristics include:
- **Type-Safe Extensibility**: All integrations ("pieces") are written in TypeScript as npm packages [README.md:51-68]().
- **Open Ecosystem**: Integrations are versioned and published directly to npmjs.com, with strong community contribution [README.md:63-65]().
- **AI-First Design**: Native support for AI providers and agent runtimes via `@activepieces/ai-providers` and community AI pieces [README.md:71]().
- **MCP Server Support**: Pieces can expose themselves as Model Context Protocol (MCP) servers for LLM tool use in Claude Desktop, Cursor, or Windsurf [README.md:52-65]().
- **Human in the Loop**: Durable pause/resume using waitpoints and built-in human input interfaces like Chat and Forms [README.md:77-79]().

Sources: [README.md:22-80](), [package.json:1-10]()

## High-Level Architecture

Activepieces follows a distributed, horizontally scalable architecture separating API handling, job queuing, and background execution workers.

```mermaid
graph TB
    subgraph "ClientLayer"
        BrowserUI["BrowserUI"]
    end

    subgraph "ApplicationLayer"
        FastifyAPI["FastifyAPI\npackages/server/api"]
        BullMQ["BullMQ\nRedis Broker"]
        WorkerProcess["WorkerProcess\npackages/server/worker"]
        EngineRuntime["EngineRuntime\npackages/server/engine"]
    end

    subgraph "DataLayer"
        TypeORM["TypeORM\nPostgres/PGVector"]
    end

    BrowserUI -- "HTTP/WebSockets" --> FastifyAPI
    FastifyAPI -- "Enqueue Run" --> BullMQ
    WorkerProcess -- "Dequeue Job" --> BullMQ
    WorkerProcess -- "Spawns Sandbox" --> EngineRuntime
    FastifyAPI -- "Persists State" --> TypeORM
    WorkerProcess -- "Persists Logs" --> TypeORM
```
*Diagram 1: System Architecture bridging high-level service roles to codebase entities (`FastifyAPI`, `WorkerProcess`, `EngineRuntime`, `BullMQ`, `TypeORM`).*

Sources: [docker-compose.yml:1-57](), [packages/server/worker/package.json:1-53](), [package.json:115-131]()

## Monorepo Layout and Package Organization

The repository is structured as a Turborepo monorepo managed by `bun` [package.json:4-10,108](). Workspaces and packages are clearly partitioned into core apps, execution libraries, and pieces.

```mermaid
graph TD
    subgraph "CoreApps"
        Web["@activepieces/web\npackages/web"]
        API["api\npackages/server/api"]
        Worker["worker\npackages/server/worker"]
        Engine["@activepieces/engine\npackages/server/engine"]
    end

    subgraph "SharedLibs"
        Shared["@activepieces/shared\npackages/core/shared"]
        CoreUtils["@activepieces/core-utils\npackages/core/utils"]
    end

    subgraph "PiecesEcosystem"
        PiecesFramework["@activepieces/pieces-framework\npackages/pieces/framework"]
        CommunityPieces["community-pieces\npackages/pieces/community/*"]
    end

    API --> Shared
    Worker --> Shared
    CommunityPieces --> PiecesFramework
    API --> CoreUtils
```
*Diagram 2: Monorepo Package Organization linking natural language library concepts to concrete workspace directories.*

Path aliases are configured globally in `tsconfig.base.json` to simplify cross-package imports (e.g. `@activepieces/shared` pointing to `packages/core/shared/src/index.ts`) [tsconfig.base.json:19-25]().

Sources: [package.json:115-131](), [tsconfig.base.json:1-26]()

## Core Concepts and Extensibility Overview

Activepieces models automation around several fundamental entities:
- **Flows & FlowVersions**: Graph representations of triggers and steps.
- **Pieces**: Encapsulated integration plugins containing **Triggers** (events starting a flow) and **Actions** (tasks performed during execution).
- **Flow Runs & Waitpoints**: Execution instances tracking step outputs, logs, and durable pauses.
- **Projects & Platforms**: Multi-tenant containers for resource segregation and user management.

*For detailed definitions, architecture of execution, and terminology, see [Core Concepts](#1.1).*

Sources: [tsconfig.base.json:19-26](), [README.md:51-80]()

## Editions, Licensing, and Deployment

Activepieces is distributed under a dual-license model:
- **Community Edition**: Licensed under MIT, containing core automation features and community pieces [README.md:113-115]().
- **Enterprise Edition**: Commercial license providing advanced security, RBAC, SAML, Git sync, and enterprise integrations [README.md:113-115]().

Feature gating is controlled via feature flags and environment configurations such as `AP_EDITION`. Deployment is fully containerized, supporting single-node setups via `docker-compose.yml` (running app and worker containers backed by PostgreSQL and Redis) as well as horizontal scale-out [docker-compose.yml:1-57]().

*For detailed comparisons of editions, licensing validation, and billing integration, see [Editions and Licensing](#1.2).*

Sources: [README.md:113-118](), [docker-compose.yml:1-57]()

---

**Next Steps:**
- For core terminology and flow execution model, see [Core Concepts](#1.1)
- For editions, licensing, and feature flags, see [Editions and Licensing](#1.2)
- For deep architectural specifications, see [System Architecture](#2)

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [packages/pieces/community/aiprise/package.json](packages/pieces/community/aiprise/package.json)
- [packages/pieces/community/aiprise/src/index.ts](packages/pieces/community/aiprise/src/index.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts](packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts)
- [packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts](packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts)
- [packages/pieces/framework/package.json](packages/pieces/framework/package.json)
- [packages/pieces/framework/src/lib/action/action.ts](packages/pieces/framework/src/lib/action/action.ts)
- [packages/pieces/framework/src/lib/context/versioning.ts](packages/pieces/framework/src/lib/context/versioning.ts)
- [packages/pieces/framework/src/lib/piece-metadata.ts](packages/pieces/framework/src/lib/piece-metadata.ts)
- [packages/pieces/framework/src/lib/piece.ts](packages/pieces/framework/src/lib/piece.ts)
- [packages/pieces/framework/src/lib/trigger/trigger.ts](packages/pieces/framework/src/lib/trigger/trigger.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)

</details>



This page defines the fundamental building blocks of Activepieces: **Flows**, **Pieces**, **Triggers**, **Actions**, **Flow Runs**, **Projects**, and **Platforms**. It explains how flows are executed, how pieces provide extensibility through a plugin architecture, and how state progresses through the execution lifecycle.

For information about the pieces framework and creating custom integrations, see [Pieces Framework](#5). For flow execution internals and the engine architecture, see [Flow Execution Engine](#2.2).

---

## Terminology and Core Entities

The following diagram maps Activepieces concepts to their corresponding TypeScript entities in the codebase:

**Entity Relationships and Type Definitions**

```mermaid
graph TB
    [PlatformEntity] -->|"owns"| [Project]
    [Project] -->|"contains"| [Flow]
    [Flow] -->|"has versions"| [FlowVersion]
    [FlowVersion] -->|"defines"| [Trigger]
    [FlowVersion] -->|"contains"| [Action]
    [Action] -->|"nextAction"| [Action]
    [Flow] -->|"executes as"| [FlowRun]
    [Trigger] -->|"implemented by"| [Piece]
    [Action] -->|"implemented by"| [Piece]

    subgraph "Code Entities"
        [PlatformEntity]
        [Project]
        [Flow]
        [FlowVersion]
        [FlowRun]
        [Trigger]
        [Action]
        [Piece]
    end
```

**Sources**: [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts:21-91](), [packages/shared/src/lib/automation/flow-run/flow-run.ts:26-62]()

---

## Entity Definitions

### Platform and Project

| Entity | Description | Key Properties | File Reference |
|--------|-------------|----------------|----------------|
| **Platform** | Top-level tenant entity representing a customer organization | `id`, `name`, `licenseKey` | [packages/server/api/src/app/database/postgres-connection.ts:22-22]() |
| **Project** | Isolated workspace within a platform (similar to GitHub repositories) | `id`, `platformId`, `displayName` | [packages/shared/src/lib/project/project.ts:1-20]() |

**Projects provide isolation**: Each project has its own flows, connections, and executions. Users can belong to multiple projects within a platform.

**Sources**: [packages/shared/src/lib/project/project.ts:1-20]()

---

### Flow and FlowVersion

A **Flow** is a workflow definition consisting of a trigger and a sequence of actions.

```typescript
// Simplified structure from codebase
Flow {
    id: FlowId
    projectId: ProjectId
    folderId?: string
    status: FlowStatus  // ENABLED | DISABLED
}

FlowVersion {
    id: FlowVersionId
    flowId: FlowId
    displayName: string
    trigger: FlowTrigger
    state: FlowVersionState  // DRAFT | LOCKED
    valid: boolean
}
```

**Key Concepts**:
- **Versioning**: Flows are immutable once published. Each publish creates a new `FlowVersion` with `state: LOCKED` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:158-170]().
- **Draft vs Locked**: `DRAFT` versions can be edited; `LOCKED` versions are immutable and used for production execution [packages/shared/src/lib/automation/flows/flow-version.ts:10-15]().
- **Trigger**: Every flow has exactly one trigger that initiates execution.
- **Actions**: A linked list of steps starting from `trigger.nextAction`.

**Sources**: [packages/shared/src/lib/automation/flows/flow.ts:1-30](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:1-50]()

---

### FlowAction Types

The `FlowAction` type is a discriminated union representing different step types:

| Action Type | TypeScript Type | Description |
|-------------|-----------------|-------------|
| `PIECE` | `PieceAction` | Integration piece action (e.g., send Slack message) |
| `CODE` | `CodeAction` | Custom TypeScript/JavaScript code |
| `LOOP_ON_ITEMS` | `LoopOnItemsAction` | Iterate over array, executing child actions |
| `ROUTER` | `RouterAction` | Conditional branching based on conditions |

**Sources**: [packages/shared/src/lib/automation/flows/actions/action.ts:1-100]()

---

## Flow Execution Lifecycle

**Flow Run State Machine**

```mermaid
stateDiagram-v2
    [*] --> QUEUED: flowRunService.start()
    
    QUEUED --> RUNNING: Worker picks up job
    
    RUNNING --> SUCCEEDED: All steps complete
    RUNNING --> FAILED: Step fails
    RUNNING --> PAUSED: PauseHook called
    RUNNING --> STOPPED: StopHook called
    RUNNING --> INTERNAL_ERROR: Engine error
    RUNNING --> QUOTA_EXCEEDED: Usage limit hit
    RUNNING --> CANCELED: Manual cancellation
    
    PAUSED --> RUNNING: flowRunService.resume()
    
    SUCCEEDED --> [*]
    FAILED --> [*]
    STOPPED --> [*]
    INTERNAL_ERROR --> [*]
    QUOTA_EXCEEDED --> [*]
    CANCELED --> [*]
    
    note right of QUEUED
        Status: FlowRunStatus.QUEUED
        Stored in: FlowRunEntity
        Enqueued in: BullMQ
    end note
```

**Sources**: [packages/shared/src/lib/automation/flow-run/execution/flow-execution.ts:5-20](), [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:24-25]()

---

### FlowRun Entity

The `FlowRun` represents a single execution instance of a flow:

```typescript
// From packages/shared/src/lib/automation/flow-run/flow-run.ts
FlowRun {
    id: FlowRunId
    projectId: ProjectId
    flowId: FlowId
    flowVersionId: FlowVersionId
    status: FlowRunStatus
    environment: RunEnvironment  // PRODUCTION | TESTING
    steps: Record<string, StepOutput> | null
    logsFileId: string | null
}
```

**Key Fields**:
- **`steps`**: Map of step names to their outputs. Stored separately in S3/file storage for production runs [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:260-260]()
- **`logsFileId`**: Reference to serialized execution state in file storage [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts:75-75]()
- **`environment`**: Distinguishes production runs from test runs in the builder [packages/shared/src/lib/automation/flow-run/flow-run.ts:12-15]()

**Sources**: [packages/shared/src/lib/automation/flow-run/flow-run.ts:26-62](), [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts:21-91]()

---

## Pieces: The Plugin Architecture

**Piece Structure and Loading**

```mermaid
graph TB
    [createPiece] --> [PieceAuth]
    [createPiece] --> [ActionsMap]
    [createPiece] --> [TriggersMap]
    
    [ActionsMap] --> [createAction]
    [TriggersMap] --> [createTrigger]
    
    [pieceLoader] --> [PieceCache]
    [pieceLoader] --> [pieceExecutor]
    [pieceExecutor] --> [ActionContext]
    [ActionContext] --> [action.run]

    subgraph "packages/pieces/framework"
        [createPiece]
        [createAction]
        [createTrigger]
    end
```

**Sources**: [packages/pieces/framework/src/lib/piece.ts:1-100](), [packages/pieces/framework/src/lib/action/action.ts:1-100](), [packages/pieces/framework/src/lib/trigger/trigger.ts:1-100]()

---

### Piece Components

A **Piece** is an npm package that exports a standardized structure:

```typescript
// Example Piece Definition
export const myPiece = createPiece({
    displayName: "My Piece",
    auth: myAuth,
    actions: [myAction],
    triggers: [myTrigger],
})
```

**Key Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| **Auth** | `PieceAuth` | Defines authentication (OAuth2, API key, etc.) |
| **Actions** | `PieceAction` | Executable operations (e.g., `sendEmail`) |
| **Triggers** | `PieceTrigger` | Event sources (webhook, polling) |

**Sources**: [packages/pieces/framework/src/lib/piece.ts:1-100](), [packages/pieces/framework/package.json:1-24]()

---

### Action Execution Context

When a piece action runs, it receives an `ActionContext` with services:

```typescript
// Example Context Access
ActionContext {
    auth: processedInput.auth
    propsValue: Record<string, unknown>
    store: Store  // Key-value persistence
    files: FilesService  // Upload/download files
}
```

**Sources**: [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:101-117]()

---

## Trigger Types and Strategies

Activepieces supports multiple trigger strategies to initiate flow execution:

| Strategy | Hook / Behavior | Description |
|----------|-----------------|-------------|
| `WEBHOOK` | `onHandshake`, `run` | Immediate execution via HTTP POST |
| `POLLING` | `setSchedule`, `run` | Periodic execution to check for new data |
| `APP_WEBHOOK` | `events.verify` | Managed webhook integration |
| `EMPTY` | N/A | Manual execution only |

**Sources**: [packages/shared/src/lib/automation/flows/trigger/trigger.ts:1-100](), [packages/pieces/framework/src/lib/trigger/trigger.ts:1-100]()

---

## Pause and Resume Mechanism

Flows can pause execution for delays or external events using `PauseMetadata`:

```typescript
// From packages/shared/src/lib/automation/flow-run/execution/flow-execution.ts
type PauseMetadata = {
    type: PauseType.DELAY
    resumeDateTime: string  // ISO timestamp
} | {
    type: PauseType.WEBHOOK
    requestId: string  // Unique pause ID
}
```

**Lifecycle**:
1. Paused run stored with `status: PAUSED` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:145-148]().
2. Resume calls `flowRunService.resume()` with `ExecutionType.RESUME` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:200-200]().

**Sources**: [packages/shared/src/lib/automation/flow-run/execution/flow-execution.ts:27-55](), [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:145-148]()

---

# Page: Editions and Licensing

# Editions and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-providers.md](brain/knowledge/ai-intelligence/ai-providers.md)
- [brain/knowledge/connections-auth/ce-authentication.md](brain/knowledge/connections-auth/ce-authentication.md)
- [brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md](brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md)
- [brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md](brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md)
- [brain/knowledge/engineering/ci-pr-review-hygiene.md](brain/knowledge/engineering/ci-pr-review-hygiene.md)
- [brain/knowledge/engineering/server-module-anatomy.md](brain/knowledge/engineering/server-module-anatomy.md)
- [brain/knowledge/memory.md](brain/knowledge/memory.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/install/reference/breaking-changes.mdx](docs/install/reference/breaking-changes.mdx)
- [docs/install/reference/environment-variables.mdx](docs/install/reference/environment-variables.mdx)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/core/flag/flag.ts](packages/core/shared/src/lib/core/flag/flag.ts)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/core/utils/test/ai-provider-credentials.test.ts](packages/core/utils/test/ai-provider-credentials.test.ts)
- [packages/server/api/src/app/ai/ai-provider-controller.ts](packages/server/api/src/app/ai/ai-provider-controller.ts)
- [packages/server/api/src/app/ai/ai-provider-service.ts](packages/server/api/src/app/ai/ai-provider-service.ts)
- [packages/server/api/src/app/ai/ai-provider.module.ts](packages/server/api/src/app/ai/ai-provider.module.ts)
- [packages/server/api/src/app/ai/providers/ai-provider.ts](packages/server/api/src/app/ai/providers/ai-provider.ts)
- [packages/server/api/src/app/ai/providers/anthropic-provider.ts](packages/server/api/src/app/ai/providers/anthropic-provider.ts)
- [packages/server/api/src/app/ai/providers/azure-provider.ts](packages/server/api/src/app/ai/providers/azure-provider.ts)
- [packages/server/api/src/app/ai/providers/bedrock-provider.ts](packages/server/api/src/app/ai/providers/bedrock-provider.ts)
- [packages/server/api/src/app/ai/providers/google-provider.ts](packages/server/api/src/app/ai/providers/google-provider.ts)
- [packages/server/api/src/app/ai/providers/index.ts](packages/server/api/src/app/ai/providers/index.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts](packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts](packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts)
- [packages/server/api/src/app/ai/providers/openai-provider.ts](packages/server/api/src/app/ai/providers/openai-provider.ts)
- [packages/server/api/src/app/ai/providers/openrouter-provider.ts](packages/server/api/src/app/ai/providers/openrouter-provider.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/lib/zerobounce.ts](packages/server/api/src/app/authentication/lib/zerobounce.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts](packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts](packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flags/flag.module.ts](packages/server/api/src/app/flags/flag.module.ts)
- [packages/server/api/src/app/flags/flag.service.ts](packages/server/api/src/app/flags/flag.service.ts)
- [packages/server/api/src/app/flags/theme.ts](packages/server/api/src/app/flags/theme.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/helper/system-validator.ts](packages/server/api/src/app/helper/system-validator.ts)
- [packages/server/api/src/app/helper/system/system-props.ts](packages/server/api/src/app/helper/system/system-props.ts)
- [packages/server/api/src/app/helper/system/system.ts](packages/server/api/src/app/helper/system/system.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/test/helpers/describe-with-auth.ts](packages/server/api/test/helpers/describe-with-auth.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/helpers/test-context.ts](packages/server/api/test/helpers/test-context.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/flags/flags.test.ts](packages/server/api/test/integration/ce/flags/flags.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/authn/federated-authn.test.ts](packages/server/api/test/integration/cloud/authn/federated-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/flags/flags.test.ts](packages/server/api/test/integration/ee/flags/flags.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts](packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts)
- [packages/server/api/test/unit/app/authentication/zerobounce.test.ts](packages/server/api/test/unit/app/authentication/zerobounce.test.ts)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts](packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts)
- [packages/web/src/features/agents/ai-model/hooks.ts](packages/web/src/features/agents/ai-model/hooks.ts)
- [packages/web/src/features/agents/ai-providers.ts](packages/web/src/features/agents/ai-providers.ts)
- [packages/web/src/features/platform-admin/api/ai-provider-api.ts](packages/web/src/features/platform-admin/api/ai-provider-api.ts)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)

</details>



Activepieces uses an open-core business model with three distinct editions: Community, Cloud, and Enterprise. These editions share a common codebase but enable different modules, database entities, and limits based on the `ApEdition` enum and system flags.

## Edition Architecture and Runtime Bootstrapping

The system determines its behavior at runtime based on the environment configuration, parsed via `system.getEdition()` into the `ApEdition` enum. This controls module loading in the Fastify server initialization routine (`packages/server/api/src/app/app.ts`) and entity registration in TypeORM (`packages/server/api/src/app/database/database-connection.ts`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        CE["Community Edition (CE)"]
        CLOUD["Cloud Edition (SaaS)"]
        EE["Enterprise Edition (EE)"]
    end

    subgraph "Code Entity Space"
        APP["app.ts: setupApp()"]
        DB_CONN["database-connection.ts: getEntities()"]
        FLAG_SVC["flag.service.ts: flagService()"]
        PLAN_MOD["platform-plan.module.ts: platformPlanModule"]
        SUMO_MOD["appsumo.module.ts: appSumoModule"]
        AUTUMN_BILL["autumn-billing.ts: autumnBillingProvider"]
    end

    CE --> APP
    CLOUD --> APP
    EE --> APP

    APP -- "edition === CLOUD" --> PLAN_MOD
    APP -- "edition === CLOUD" --> SUMO_MOD
    PLAN_MOD --> AUTUMN_BILL
    DB_CONN --> ENTITY_REG["PlatformPlanEntity & AppSumoEntity"]
    FLAG_SVC --> FLAG_HOOKS["enterprise-flags.hooks.ts: enterpriseFlagsHooks"]
```
Sources: [packages/server/api/src/app/app.ts:22-100](), [packages/server/api/src/app/database/database-connection.ts:74-140](), [packages/server/api/src/app/flags/flag.service.ts:23-181]()

## Community Edition (CE)

The Community Edition is the fully open-source version released under the MIT License. It provides the core automation engine, web UI, and access to the community pieces ecosystem.

- **Database Support**: Supports both PostgreSQL (`packages/server/api/src/app/database/postgres-connection.ts`) and SQLite (`packages/server/api/src/app/database/sqlite-connection.ts`), making it suitable for local development or lightweight self-hosted deployments.
- **Module Restriction**: Restricted to foundational modules. It does not load enterprise management or cloud billing packages by default.
- **Feature Limitations**: Advanced security controls, RBAC, audit logging, and multi-tenant platform administration are disabled or omitted based on `system.getEdition()` [packages/server/api/src/app/flags/flag.service.ts:91-101]().

Sources: [packages/server/api/src/app/database/postgres-connection.ts:25-70](), [packages/server/api/src/app/database/sqlite-connection.ts:1-68](), [packages/server/api/src/app/flags/flag.service.ts:91-101]()

## Cloud Edition and Billing Integration (Autumn Provider)

The Cloud Edition is the SaaS platform managed by Activepieces. It includes multi-tenancy via the `PlatformEntity` (`packages/server/api/src/app/platform/platform.entity.ts`) and integrates with modern billing backends for usage tracking and automated metering.

### Billing and Quotas Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        BILLING["Platform Usage & Checkout"]
    end

    subgraph "Code Entity Space"
        CTRL["platform-plan.controller.ts"]
        SVC["platform-plan.service.ts"]
        PROVIDER["autumn-billing.ts: autumnBillingProvider"]
        ENTITY["platform-plan.entity.ts: PlatformPlanEntity"]
    end

    BILLING --> CTRL
    CTRL --> SVC
    SVC --> PROVIDER
    SVC --> ENTITY
```
Sources: [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts:1-50](), [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts:1-60](), [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts:1-30](), [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts:1-35]()

- **Autumn Billing Provider**: The billing abstraction delegates quota checks and subscription management to the Autumn provider (`packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts`), which interfaces with payment rails.
- **AppSumo Plans**: Lifetime deal activations are processed via `appSumoModule` and tracked in `AppSumoEntity` (`packages/server/api/src/app/ee/appsumo/appsumo.entity.ts`), tying license activations directly to project and platform constraints.

Sources: [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts:1-30](), [packages/server/api/src/app/ee/appsumo/appsumo.entity.ts:1-25](), [packages/server/api/src/app/app.ts:46]()

## Enterprise Edition (EE) and License Key Validation

The Enterprise Edition targets self-hosted environments requiring strict security, SAML SSO, platform management, and custom branding. It validates features using cryptographic license keys stored on the platform entity.

- **License Key Storage**: License keys are added to platforms via database migrations (`packages/server/api/src/app/database/migration/common/1728827704109-AddLicenseKeyIntoPlatform.ts`) and validated during platform configuration updates.
- **Enterprise Modules**: Enables advanced modules such as `adminPlatformModule`, `gitRepoModule`, and `auditEventModule` (`packages/server/api/src/app/app.ts`).

Sources: [packages/server/api/src/app/database/migration/common/1728827704109-AddLicenseKeyIntoPlatform.ts:1-15](), [packages/server/api/src/app/app.ts:40-85]()

## Feature Flag System and System Configuration

Activepieces manages runtime feature availability through `flagService` (`packages/server/api/src/app/flags/flag.service.ts`) and enterprise hooks (`packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts`).

- **System Validator**: Environment variables and system properties are validated at startup using robust validators defined in `packages/server/api/src/app/helper/system-validator.ts`.
- **Flag Evaluation**: Flags such as `SHOW_ALERTS`, `SHOW_PROJECT_MEMBERS`, and execution data retention limits are dynamically computed based on the active edition and platform plan [packages/server/api/src/app/flags/flag.service.ts:91-137]().

Sources: [packages/server/api/src/app/flags/flag.service.ts:23-181](), [packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts:1-20](), [packages/server/api/src/app/helper/system-validator.ts:1-55]()

## Edition Comparison Matrix

| Feature | Community (CE) | Cloud | Enterprise (EE) |
| :--- | :--- | :--- | :--- |
| **License** | MIT | Proprietary SaaS | Proprietary Commercial |
| **Multi-tenancy** | Single Platform | Multi-tenant SaaS | Multi-tenant Platform Management |
| **Billing Integration** | N/A | Autumn Provider / Stripe | License Key Activation |
| **SSO / SAML** | No | Paid Plans | Full Support |
| **Git Sync & Releases** | No | Yes | Yes |
| **Audit Logs** | No | Yes | Yes |

Sources: [packages/server/api/src/app/app.ts:22-150](), [packages/server/api/src/app/flags/flag.service.ts:91-137](), [packages/server/api/src/app/database/database-connection.ts:74-140]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [package.json](package.json)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides a technical overview of the Activepieces system architecture, detailing core components, service interactions, and data flow. As a parent page, it introduces high-level concepts and points to detailed child pages for deeper exploration.

## Monorepo Architecture Overview

Activepieces is organized as a Bun/Turborepo workspace where frontend, backend, workers, execution engine, and pieces are decoupled into separate packages [package.json:4](), [package.json:104](). 

**Code Entity Bridge: Service Communication Architecture**
```mermaid
flowchart TD
    subgraph "Frontend Layer"
        Browser["Browser"] --> ReactUI["web<br/>packages/web"]
    end
    
    subgraph "API Server Packages"
        ReactUI --> ServerAPI["api<br/>packages/server/api<br/>setupServer()"]
        ServerAPI --> RedisQueue["BullMQ<br/>Redis-backed Queue"]
        RedisQueue --> ServerWorker["worker<br/>packages/server/worker"]
        ServerWorker --> Engine["@activepieces/engine<br/>packages/server/engine<br/>main.ts"]
    end
    
    subgraph "Data Persistence Layer"
        ServerAPI --> PostgreSQL["PostgreSQL<br/>pgvector DB"]
        ServerAPI --> Redis["Redis Cache<br/>database-connection.ts"]
        Engine --> FileStorage["File Service<br/>Local/S3"]
    end
    
    subgraph "Integration Layer"
        Engine --> PiecesFramework["@activepieces/pieces-framework"]
        PiecesFramework --> CommunityPieces["Community Pieces<br/>packages/pieces/community"]
    end
```

The workspace layout and package categorization are detailed in [Monorepo Structure and Package Organization](#2.1).

Sources: [package.json:4-136](), [tsconfig.base.json:19-26]()

## Service Interactions and Data Flow

The API server (`packages/server/api`) handles client requests, authentication, and job dispatching. When events or schedules trigger a flow, a `FlowRun` is created and pushed to BullMQ.

1. **Ingestion**: Webhooks are ingested by Fastify endpoints [packages/server/api/src/app/server.ts:33-50](), which initialize run tasks.
2. **Queueing**: Tasks are dispatched through Redis-backed queues to worker instances.
3. **Execution**: The `worker` package picks up jobs and invokes the execution engine [tsconfig.base.json:26]().

For queue mechanics, worker machine registration, and distributed locking, see [Queue and Worker Architecture](#2.4).

Sources: [packages/server/api/src/app/server.ts:33-67](), [docker-compose.yml:1-31]()

## Data Persistence Layer

Activepieces utilizes TypeORM to support multiple database adapters, primarily PostgreSQL (with `pgvector` support for AI workloads) and SQLite for lightweight instances [docker-compose.yml:33]().

* **Entities**: Core records such as `Platform`, `Project`, `Flow`, `FlowVersion`, `FlowRun`, and `User` are mapped via TypeORM.
* **Redis**: Used for high-throughput caching, session storage, and BullMQ job scheduling [docker-compose.yml:45-52]().

For schema definitions, relationships, and migration workflows, see [Data Model and Entities](#2.3).

Sources: [docker-compose.yml:33-52]()

## Flow Execution Engine

The engine package is responsible for running individual steps, resolving formulas, and handling branching, loops, and piece actions inside an isolated sandbox.

**Code Entity Bridge: Engine Execution Flow**
```mermaid
flowchart TD
    subgraph "packages/server/engine"
        Entry["main.ts<br/>execute()"] --> Handler["FlowExecutor"]
        Handler --> StepExec["StepExecutor"]
        
        StepExec --> Piece["PieceExecutor"]
        StepExec --> Code["CodeExecutor<br/>isolated-vm"]
        StepExec --> Control["Branch/Loop/Router"]
    end
    
    subgraph "packages/server/api"
        API["flowRunService"] --> Queue["flowRunsQueue.add()"]
    end
    
    Queue --> Worker["Worker Service<br/>packages/server/worker"]
    Worker --> Entry
```

For details on isolated-vm sandboxing, step error handling, and retry mechanisms, see [Flow Execution Engine](#2.2).

Sources: [tsconfig.base.json:26](), [packages/server/worker/package.json:13-44](), [package.json:7-18]()

## Containerization and Deployment

Activepieces provides a modular container architecture via multi-stage Docker builds and `docker-compose` setups. Containers distinguish roles through environment flags like `AP_CONTAINER_TYPE=APP` or `AP_CONTAINER_TYPE=WORKER` [docker-compose.yml:1-57]().

* **Application Container**: Runs the Fastify API server and web UI assets [packages/server/api/src/app/server.ts:33-120]().
* **Worker Containers**: Scaled horizontally to execute asynchronous automation runs [docker-compose.yml:18-31]().

For configuration details, Helm charts, and cloud deployment guides, see [Containerization and Deployment](#2.5).

Sources: [docker-compose.yml:1-57](), [packages/server/api/src/app/server.ts:33-146]()

---

# Page: Monorepo Structure and Package Organization

# Monorepo Structure and Package Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.husky/commit-msg](.husky/commit-msg)
- [.husky/pre-push](.husky/pre-push)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [bun.lock](bun.lock)
- [commitlint.config.js](commitlint.config.js)
- [docker-compose.yml](docker-compose.yml)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [package.json](package.json)
- [packages/core/ai-providers/package.json](packages/core/ai-providers/package.json)
- [packages/ee/embed-sdk/webpack.config.js](packages/ee/embed-sdk/webpack.config.js)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/pieces/community/http-oauth2/package.json](packages/pieces/community/http-oauth2/package.json)
- [packages/pieces/community/http-oauth2/src/i18n/de.json](packages/pieces/community/http-oauth2/src/i18n/de.json)
- [packages/pieces/community/http-oauth2/src/i18n/es.json](packages/pieces/community/http-oauth2/src/i18n/es.json)
- [packages/pieces/community/http-oauth2/src/i18n/fr.json](packages/pieces/community/http-oauth2/src/i18n/fr.json)
- [packages/pieces/community/http-oauth2/src/i18n/ja.json](packages/pieces/community/http-oauth2/src/i18n/ja.json)
- [packages/pieces/community/http-oauth2/src/i18n/nl.json](packages/pieces/community/http-oauth2/src/i18n/nl.json)
- [packages/pieces/community/http-oauth2/src/i18n/pt.json](packages/pieces/community/http-oauth2/src/i18n/pt.json)
- [packages/pieces/community/http-oauth2/src/i18n/ru.json](packages/pieces/community/http-oauth2/src/i18n/ru.json)
- [packages/pieces/community/http-oauth2/src/i18n/translation.json](packages/pieces/community/http-oauth2/src/i18n/translation.json)
- [packages/pieces/community/http-oauth2/src/i18n/zh.json](packages/pieces/community/http-oauth2/src/i18n/zh.json)
- [packages/pieces/community/http-oauth2/src/index.ts](packages/pieces/community/http-oauth2/src/index.ts)
- [packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts](packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts)
- [packages/server/api/package.json](packages/server/api/package.json)
- [packages/server/api/src/app/event-destinations/event-destinations.service.ts](packages/server/api/src/app/event-destinations/event-destinations.service.ts)
- [packages/server/api/src/main.ts](packages/server/api/src/main.ts)
- [packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts](packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts)
- [packages/server/engine/esbuild.config.mjs](packages/server/engine/esbuild.config.mjs)
- [packages/server/engine/package.json](packages/server/engine/package.json)
- [packages/server/engine/vitest.config.ts](packages/server/engine/vitest.config.ts)
- [packages/server/utils/package.json](packages/server/utils/package.json)
- [packages/server/utils/src/index.ts](packages/server/utils/src/index.ts)
- [packages/server/utils/src/system-usage.ts](packages/server/utils/src/system-usage.ts)
- [packages/server/utils/test/system-usage.test.ts](packages/server/utils/test/system-usage.test.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/server/worker/src/lib/main.ts](packages/server/worker/src/lib/main.ts)
- [packages/web/package.json](packages/web/package.json)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tsconfig.base.json](tsconfig.base.json)
- [turbo.json](turbo.json)

</details>



This document details the physical and logical layout of the Activepieces monorepo powered by **Bun** and **Turborepo** [package.json:4,108](). It covers package categorization, dependency rules, module boundaries, TypeScript path aliases configured in `tsconfig.base.json`, and the task orchestration build targets.

## Bun and Turborepo Monorepo Layout

Activepieces uses Bun workspaces combined with Turborepo for dependency management and high-performance task scheduling [package.json:4,108,115-131](). The root workspace defines package routing, dependency resolutions, and shared scripts.

**Key Monorepo Characteristics:**
- **Bun Workspaces**: The workspace layout is explicitly configured in the root `package.json` under `workspaces`, scoping packages into core apps, utilities, pieces, and enterprise components [package.json:115-131]().
- **Turborepo Task Pipelines**: Turborepo manages caching and parallel execution of build, lint, and test tasks across the workspace dependency graph [package.json:17-38]().

**Sources:** [package.json:4-131]()

## Package Categorization and Directory Structure

The monorepo organizes its code into distinct functional categories under `packages/` and workspace directories.

### Package Categories
1. **Core Applications**: Standalone backend and frontend servers (`api`, `worker`, `web`, `engine`) [packages/server/api/package.json:2](), [packages/server/worker/package.json:2](), [packages/web/package.json:2](), [package.json:19]().
2. **Shared Libraries**: Core utilities, formula interpreters, execution models, and backend helpers (`@activepieces/shared`, `@activepieces/core-utils`, `@activepieces/core-formula`) [packages/core/shared/package.json:2](), [packages/core/utils/package.json:24](), [packages/core/formula/package.json:20]().
3. **Pieces Ecosystem**: Integration framework, common piece utils, core pieces, and 400+ community pieces (`@activepieces/pieces-framework`, `@activepieces/pieces-common`, `@activepieces/piece-*`) [packages/pieces/framework/package.json:2](), [packages/pieces/common/package.json:23](), [tsconfig.base.json:27-192]().
4. **Enterprise (EE) Modules**: Advanced authentication, billing UI, and embed SDK modules (`ee-embed-sdk`, `@activepieces/ee-auth`, `@activepieces/ee/billing/ui`) [package.json:124](), [tsconfig.base.json:24-25]().

**Monorepo Component Mapping**
```mermaid
graph TB
    root["activepieces/<br/>(Monorepo Root)"]
    packages["packages/"]
    
    root --> packages
    
    subgraph "Core Apps"
        web["packages/web/<br/>web<br/>React Frontend"]
        api["packages/server/api/<br/>api<br/>Fastify REST API"]
        worker["packages/server/worker/<br/>worker<br/>BullMQ Worker"]
        engine["packages/server/engine/<br/>@activepieces/engine<br/>Flow Execution Sandbox"]
    end
    
    subgraph "Shared Libraries"
        shared["packages/core/shared/<br/>@activepieces/shared<br/>DTOs & Types"]
        coreUtils["packages/core/utils/<br/>@activepieces/core-utils"]
        coreFormula["packages/core/formula/<br/>@activepieces/core-formula"]
    end
    
    subgraph "Pieces"
        piecesFramework["packages/pieces/framework/<br/>@activepieces/pieces-framework"]
        communityPieces["packages/pieces/community/...<br/>Community Pieces"]
    end
    
    packages --> web
    packages --> api
    packages --> worker
    packages --> engine
    packages --> shared
    packages --> coreUtils
    packages --> coreFormula
    packages --> piecesFramework
    packages --> communityPieces
```

**Sources:** [package.json:115-131](), [packages/server/api/package.json:1-10](), [packages/server/worker/package.json:1-10]()

## Package Dependencies and Module Boundaries

To maintain clean module boundaries and avoid circular dependencies, packages follow a strict hierarchical dependency graph. Core foundation packages sit at the base, followed by the piece framework, execution runtime, backend services, and frontend applications.

**Dependency Flow Architecture**
```mermaid
graph LR
    subgraph "Core Foundation"
        coreUtils["@activepieces/core-utils"]
        coreFormula["@activepieces/core-formula"]
        shared["@activepieces/shared"]
    end
    
    subgraph "Piece Framework"
        piecesFramework["@activepieces/pieces-framework"]
        piecesCommon["@activepieces/pieces-common"]
    end
    
    subgraph "Execution & Backend"
        engine["@activepieces/engine"]
        serverAPI["api (Fastify)"]
        serverWorker["worker (BullMQ)"]
    end
    
    subgraph "Frontend"
        web["web (React)"]
    end
    
    shared --> coreUtils
    shared --> coreFormula
    piecesFramework --> shared
    piecesCommon --> piecesFramework
    engine --> shared
    engine --> piecesFramework
    serverAPI --> shared
    serverAPI --> engine
    serverWorker --> shared
    serverWorker --> engine
    web --> shared
```

**Sources:** [packages/core/shared/package.json:8-22](), [packages/server/api/package.json:8-16](), [packages/server/worker/package.json:13-17]()

## TypeScript Path Aliases in `tsconfig.base.json`

The root `tsconfig.base.json` defines global path aliases so packages can reference each other cleanly via workspace package names rather than relative paths [tsconfig.base.json:1-192]().

| Import Alias | Physical Path | Description |
|-------------|--------------|-------------|
| `@activepieces/core-utils` | `packages/core/utils/src/index.ts` | Core shared utilities [tsconfig.base.json:20]() |
| `@activepieces/core-formula` | `packages/core/formula/src/index.ts` | Formula evaluation engine [tsconfig.base.json:21]() |
| `@activepieces/core-piece-types` | `packages/core/piece-types/src/index.ts` | Base piece type definitions [tsconfig.base.json:22]() |
| `@activepieces/core-execution` | `packages/core/execution/src/index.ts` | Flow execution runtime interfaces [tsconfig.base.json:23]() |
| `@activepieces/ee-auth` | `packages/ee/auth/src/index.ts` | Enterprise authentication module [tsconfig.base.json:24]() |
| `@activepieces/engine` | `packages/server/engine/src/main.ts` | Execution engine entrypoint [tsconfig.base.json:26]() |
| `@activepieces/piece-{name}` | `packages/pieces/community/{name}/src/index.ts` | Individual piece integrations [tsconfig.base.json:27-192]() |

**Sources:** [tsconfig.base.json:1-192]()

## Build Targets and Task Orchestration

Turborepo coordinates build, lint, typecheck, and test operations across workspace packages using scripts defined in the root `package.json` [package.json:14-60]().

### Common Turborepo Scripts
- `npm run dev`: Boots the development environment (`web`, `api`, `engine`, `worker`) via Turborepo streaming [package.json:24]().
- `npm run build-piece`: Builds a specified piece via the CLI utility [package.json:48]().
- `npm run test-unit`: Executes unit tests across core packages with concurrency limits [package.json:37]().
- `npm run lint-core`: Runs lint checks across core apps and shared modules [package.json:33]().

**Sources:** [package.json:14-60]()

---

# Page: Flow Execution Engine

# Flow Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous-delivery-rollback.yml](.github/workflows/continuous-delivery-rollback.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md](brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md)
- [brain/knowledge/engineering/architecture-spine.md](brain/knowledge/engineering/architecture-spine.md)
- [brain/knowledge/execution-runtime/workers.md](brain/knowledge/execution-runtime/workers.md)
- [brain/knowledge/flows-execution/flow-runs.md](brain/knowledge/flows-execution/flow-runs.md)
- [brain/knowledge/flows-execution/index.md](brain/knowledge/flows-execution/index.md)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/install/architecture/waitpoints.mdx](docs/install/architecture/waitpoints.mdx)
- [docs/install/configure-operate/worker-groups.mdx](docs/install/configure-operate/worker-groups.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [package.json](package.json)
- [packages/core/execution/src/lib/flow-run/execution/flow-execution.ts](packages/core/execution/src/lib/flow-run/execution/flow-execution.ts)
- [packages/core/execution/src/lib/flow-run/waitpoint/index.ts](packages/core/execution/src/lib/flow-run/waitpoint/index.ts)
- [packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts](packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts](packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue-factory.ts](packages/server/api/src/app/waitpoints/barrier-queue-factory.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue.ts](packages/server/api/src/app/waitpoints/barrier-queue.ts)
- [packages/server/api/src/app/waitpoints/barrier-service.ts](packages/server/api/src/app/waitpoints/barrier-service.ts)
- [packages/server/api/src/app/waitpoints/resume-delay-handler.ts](packages/server/api/src/app/waitpoints/resume-delay-handler.ts)
- [packages/server/api/src/app/waitpoints/resume-page-hooks.ts](packages/server/api/src/app/waitpoints/resume-page-hooks.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-controller.ts](packages/server/api/src/app/waitpoints/waitpoint-controller.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-service.ts](packages/server/api/src/app/waitpoints/waitpoint-service.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-types.ts](packages/server/api/src/app/waitpoints/waitpoint-types.ts)
- [packages/server/api/src/app/workers/job-queue/job-failure-logger.ts](packages/server/api/src/app/workers/job-queue/job-failure-logger.ts)
- [packages/server/api/src/app/workers/machine/worker-capacity.ts](packages/server/api/src/app/workers/machine/worker-capacity.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts](packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts](packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts)
- [packages/server/api/vitest.config.ts](packages/server/api/vitest.config.ts)
- [packages/server/engine/src/lib/piece-context/waitpoint-client.ts](packages/server/engine/src/lib/piece-context/waitpoint-client.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/server/worker/src/lib/config/configs.ts](packages/server/worker/src/lib/config/configs.ts)
- [packages/server/worker/src/lib/execute/jobs/event-destination.ts](packages/server/worker/src/lib/execute/jobs/event-destination.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts](packages/server/worker/src/lib/execute/jobs/execute-flow.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-polling.ts](packages/server/worker/src/lib/execute/jobs/execute-polling.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-property.ts](packages/server/worker/src/lib/execute/jobs/execute-property.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts](packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-validation.ts](packages/server/worker/src/lib/execute/jobs/execute-validation.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-webhook.ts](packages/server/worker/src/lib/execute/jobs/execute-webhook.ts)
- [packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts](packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts)
- [packages/server/worker/src/lib/execute/jobs/renew-webhook.ts](packages/server/worker/src/lib/execute/jobs/renew-webhook.ts)
- [packages/server/worker/src/lib/execute/types.ts](packages/server/worker/src/lib/execute/types.ts)
- [packages/server/worker/src/lib/worker.ts](packages/server/worker/src/lib/worker.ts)
- [packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts](packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts)
- [packages/server/worker/test/lib/worker-settings-override.test.ts](packages/server/worker/test/lib/worker-settings-override.test.ts)
- [packages/server/worker/test/lib/worker.test.ts](packages/server/worker/test/lib/worker.test.ts)
- [packages/server/worker/vitest.config.ts](packages/server/worker/vitest.config.ts)
- [packages/server/worker/vitest.setup.ts](packages/server/worker/vitest.setup.ts)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tools/scripts/check-manifest-migrations.ts](tools/scripts/check-manifest-migrations.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

The Flow Execution Engine is the runtime component responsible for executing flow definitions step-by-step. In the Activepieces architecture, the engine logic is decoupled from the worker's job management. While the worker handles job polling and sandbox lifecycle, the engine performs the actual computation. It operates within an isolated environment, interprets flow versions, executes actions sequentially, and reports progress back to the API server.

This document covers the engine's architecture, execution logic, variable resolution, and the sandboxing mechanism using `isolated-vm` and Deno.

---

## Sandboxing and Isolation

Activepieces uses a multi-layered isolation strategy to ensure security and resource control during flow execution.

### isolated-vm and Deno Integration
For the **Community Edition (CE)** and specific high-performance requirements, the engine utilizes `isolated-vm`, a library that provides access to V8 isolates, alongside Deno support [package.json:7-9](). This allows the engine to run untrusted code (like custom "Code" steps) in a completely separate memory space with strict limits.

```mermaid
graph TD
    subgraph "WorkerProcess[packages/server/worker/src/lib/worker.ts]"
        Worker["worker.ts"]
        SandboxManager["sandboxConfig.ts"]
    end

    subgraph "IsolatedEnvironment[packages/server/sandbox]"
        Engine["Engine Instance"]
        IVM["isolated-vm (V8 Isolate)"]
        Context["JS Context"]
    end

    Worker --> SandboxManager
    SandboxManager -->|"createSandboxRuntime()"| Engine
    Engine -->|"execute()"| IVM
    IVM --> Context
    Context -->|"Piece/Code Logic"| Result["Execution Result"]
```

**Sources:**
- [package.json:7-9]()
- [packages/server/worker/src/lib/worker.ts:4-4]()
- [packages/server/worker/src/lib/worker.ts:15-15]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:56-63]()

### Resource Constraints
The engine enforces several limits during execution to prevent resource exhaustion:
*   **Execution Timeout:** Controlled by `FLOW_TIMEOUT_SECONDS` from worker settings. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:13-13]()
*   **Memory Limits:** Monitored by the sandbox runtime. If a flow exceeds memory, the worker catches `ErrorCode.SANDBOX_MEMORY_ISSUE`. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:96-100]()
*   **Log Size:** The engine and sandbox track execution state size. If it exceeds the limit, execution is terminated with `FlowRunStatus.LOG_SIZE_EXCEEDED`. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:75-78]()

---

## Flow Execution Lifecycle

### 1. Job Reception and Provisioning
When a worker polls a job (e.g., `WorkerJobType.EXECUTE_FLOW`), it first resolves the flow version and provisions the necessary pieces. This involves downloading and installing the specific versions of pieces required by the flow version.

**Sources:**
- [packages/server/worker/src/lib/worker.ts:107-109]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-21]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:62-62]()

### 2. Execution Initialization
The engine supports two primary execution modes defined in `ExecutionType`: `BEGIN` and `RESUME`.

*   **BEGIN:** Starts execution from the trigger.
*   **RESUME:** Used for flows that were paused (e.g., waiting for a webhook or a delay). It requires a `logsFileId` to reconstruct the previous state. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:45-52]()

### 3. The Execution Loop
The engine implements an execution loop that traverses the flow's action tree. It treats the flow as a structure where each action determines the next step.

```mermaid
graph TD
    "ctx.runtime.execute()" --> EngineMain["Engine Main Entry"]
    EngineMain --> GetHandler["getExecutorForAction(currentAction.type)"]
    GetHandler --> RunHandler["handler.handle()"]
    RunHandler --> LogCheck["applyLogSizeLimitIfExceeded()"]
    LogCheck --> CheckVerdict{"Verdict == RUNNING?"}
    CheckVerdict -- "Yes" --> NextAction["currentAction = currentAction.nextAction"]
    NextAction --> GetHandler
    CheckVerdict -- "No" --> End["Return EngineResponseStatus"]
```

**Sources:**
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:56-63]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:89-89]()

---

## Step Executors

The engine delegates logic to specific executors based on the `FlowActionType`.

| Action Type | Executor Responsibility |
| :--- | :--- |
| `PIECE` | Loads piece metadata, resolves properties, and executes the `run` function. |
| `CODE` | Executes custom JavaScript/TypeScript code in the sandbox. |
| `LOOP_ON_ITEMS` | Iterates over an array, executing child actions for each item. |
| `ROUTER` | Evaluates branch conditions and executes the first matching path. |

**Sources:**
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:59-60]()
- [packages/server/worker/src/lib/execute/jobs/execute-property.ts:1-20]()

### Piece Execution Logic
The piece execution is the core of most flows. It handles:
1.  **Property Resolution:** Resolving dynamic values and connections.
2.  **Authentication:** Injecting credentials into the action context.
3.  **Action Execution:** Calling the `run` method defined in the piece framework.

**Sources:**
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-16]()
- [packages/pieces/framework/package.json:1-10]()

---

## Variable Resolution

Variables in Activepieces use the syntax `{{step_name.field}}`. The engine resolves these at runtime before executing each step using a `resolver`.

1.  **Context Construction:** The execution state maintains the output of every previously executed step.
2.  **Resolution:** Before a step runs, the engine resolves the `platformId`, `engineToken`, and flow metadata. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-16]()

---

## Error Handling and Retries

The engine implements a robust error handling system to manage transient failures and execution errors.

### Retry Mechanism
If a step fails, the engine can report status as `INTERNAL_ERROR` or `FAILED`. The system supports exponential backoff for specific operations.

**Sources:**
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:19-19]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:81-85]()

### Error Verdicts
When an error occurs, the engine determines the `FlowRunStatus`:
*   **FAILED:** A step failed or the flow was disabled. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:28-33]()
*   **INTERNAL_ERROR:** The engine itself crashed or failed to provision resources. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:81-85]()
*   **TIMEOUT:** The sandbox execution exceeded the allocated time. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:92-95]()
*   **MEMORY_LIMIT_EXCEEDED:** The execution hit V8 isolate memory limits. [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:97-100]()

---

## Data Flow: Job to Engine Execution

This diagram bridges the gap between the Worker's job polling and the Engine's execution logic.

```mermaid
sequenceDiagram
    participant Worker as "worker.ts"
    participant Handler as "executeFlowJob"
    participant Resolver as "resolver.ts"
    participant Runtime as "sandbox/Runtime"
    participant API as "WorkerToApiContract (RPC)"

    Worker->>Handler: "execute(ctx, data)"
    Handler->>Resolver: "resolve(flowMetadata)"
    Resolver-->>Handler: "provisioningData + flowVersion"
    Handler->>Runtime: "execute(EngineOperationType.EXECUTE_FLOW)"
    Runtime->>Runtime: "Spawn isolated-vm"
    Runtime-->>Handler: "EngineResponse (logs, status, timings)"
    Handler->>API: "uploadRunLog(runId, timings)"
    Handler-->>Worker: "JobResultKind.FIRE_AND_FORGET"
```

**Sources:**
- [packages/server/worker/src/lib/worker.ts:107-109]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:12-16]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:56-63]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:67-73]()

---

# Page: Data Model and Entities

# Data Model and Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)

</details>



This document describes the core data model and entity relationships in Activepieces, including the multi-tenant architecture, edition-specific entities, and database schema design. The data model supports different deployment editions (Community, Cloud, Enterprise) with varying feature sets and billing capabilities through TypeORM schemas and background migration runners.

## Multi-Tenant Architecture

Activepieces uses a hierarchical multi-tenant data model with three primary levels: Platform (`PlatformEntity`), Project (`ProjectEntity`), and User (`UserEntity` and `UserIdentityEntity`). This architecture enables both self-hosted single-tenant deployments and multi-tenant SaaS operations.

Title: Multi-Tenant Hierarchy to Code Entities
```mermaid
graph TB
    subgraph "Platform Level"
        PlatformEntity["PlatformEntity<br/>packages/server/api/src/app/platform/platform.entity.ts"]
        PlatformPlanEntity["PlatformPlanEntity<br/>packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts"]
        PlatformOwner["UserEntity<br/>(PlatformRole.ADMIN)"]
    end
    
    subgraph "Project Level"
        ProjectEntity1["ProjectEntity<br/>packages/server/api/src/app/project/project-entity.ts"]
        ProjectEntity2["ProjectEntity<br/>packages/server/api/src/app/project/project-entity.ts"]
        ProjectPlanEntity["ProjectPlanEntity<br/>packages/server/api/src/app/ee/projects/project-plan/project-plan.entity.ts"]
    end
    
    subgraph "User Level"
        UserEntity1["UserEntity<br/>packages/server/api/src/app/user/user-entity.ts"]
        UserEntity2["UserEntity<br/>packages/server/api/src/app/user/user-entity.ts"]
        UserIdentityEntity["UserIdentityEntity<br/>packages/server/api/src/app/authentication/user-identity/user-identity-entity.ts"]
    end
    
    subgraph "Flow Resources"
        FlowEntity["FlowEntity<br/>packages/server/api/src/app/flows/flow/flow.entity.ts"]
        FlowVersionEntity["FlowVersionEntity<br/>packages/server/api/src/app/flows/flow-version/flow-version-entity.ts"]
        FlowRunEntity["FlowRunEntity<br/>packages/server/api/src/app/flows/flow-run/flow-run-entity.ts"]
        FolderEntity["FolderEntity<br/>packages/server/api/src/app/flows/folder/folder.entity.ts"]
    end
    
    PlatformEntity -->|"platformRepo()"| ProjectEntity1
    PlatformEntity -->|"platformRepo()"| ProjectEntity2
    PlatformEntity -->|"platformPlanService"| PlatformPlanEntity
    PlatformOwner --> PlatformEntity
    
    ProjectEntity1 -->|"userService"| UserEntity1
    ProjectEntity2 -->|"userService"| UserEntity2
    ProjectEntity1 -->|"projectPlan"| ProjectPlanEntity
    
    UserEntity1 --> UserIdentityEntity
    UserEntity2 --> UserIdentityEntity
    
    ProjectEntity1 --> FlowEntity
    ProjectEntity1 --> FolderEntity
    FlowEntity --> FlowVersionEntity
    FlowEntity --> FlowRunEntity
```

Sources: [packages/server/api/src/app/database/database-connection.ts:74-139](), [packages/server/api/src/app/project/project-service.ts:18-24](), [packages/server/api/src/app/user/user-entity.ts:1-65](), [packages/server/api/src/app/platform/platform.entity.ts:1-51]()

## Core Entity Relationships

The following entity relationship diagram maps the foreign key references and cardinalities managed by TypeORM in `database-connection.ts` [packages/server/api/src/app/database/database-connection.ts:74-140]().

Title: Entity Relationship Diagram (ERD)
```mermaid
erDiagram
    PlatformEntity {
        string id PK
        string ownerId FK
        string name
        string primaryColor
        string logoIconUrl
        boolean emailAuthEnabled
        json federatedAuthProviders
        array filteredPieceNames
        array pinnedPieces
        json copilotSettings
        string licenseKey
    }
    
    ProjectEntity {
        string id PK
        string displayName
        string platformId FK
        string ownerId FK
        string externalId
        json metadata
        boolean deleted
    }
    
    UserEntity {
        string id PK
        string platformId FK
        string platformRole
        string status
        string identityId FK
    }
    
    FlowEntity {
        string id PK
        string projectId FK
        string folderId FK
        string status
        string externalId
    }
    
    FlowVersionEntity {
        string id PK
        string flowId FK
        string displayName
        json trigger
        string state
        string updatedBy FK
        array connectionIds
    }
    
    FlowRunEntity {
        string id PK
        string projectId FK
        string flowId FK
        string flowVersionId FK
        string status
        string environment
        integer duration
    }
    
    PlatformPlanEntity {
        string id PK
        string platformId FK
        string plan
        integer tasksLimit
        integer includedAiCredits
        boolean agentsEnabled
        boolean tablesEnabled
        string stripeCustomerId
        string stripeSubscriptionId
    }
    
    PlatformEntity ||--o{ ProjectEntity : "contains"
    PlatformEntity ||--|| PlatformPlanEntity : "has"
    ProjectEntity ||--o{ UserEntity : "contains"
    ProjectEntity ||--o{ FlowEntity : "contains"
    ProjectEntity ||--o{ FlowRunEntity : "executes"
    FlowEntity ||--o{ FlowVersionEntity : "versions"
    FlowEntity ||--o{ FlowRunEntity : "runs"
    FlowVersionEntity ||--o{ FlowRunEntity : "executed_as"
    UserEntity ||--o{ FlowVersionEntity : "updates"
```

Sources: [packages/server/api/src/app/database/database-connection.ts:74-139](), [packages/server/api/src/app/flows/flow/flow.entity.ts:1-40](), [packages/server/api/src/app/platform/platform.service.ts:49-66](), [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts:1-30]()

## Edition-Specific Entity Loading

Activepieces supports different editions (`ApEdition.COMMUNITY`, `ApEdition.CLOUD`, `ApEdition.ENTERPRISE`). The `database-connection.ts` module gathers all relevant `EntitySchema` definitions, while enterprise modules extend features such as billing, signing keys, and project roles.

Title: Edition Entity Mapping to Code Schemas
```mermaid
graph TD
    DataSourceSelection["database-connection.ts<br/>getEntities()"]
    
    subgraph "Community Edition Entities"
        CE_Core["TriggerEventEntity, FlowEntity, FlowVersionEntity, FlowRunEntity, ProjectEntity, UserEntity, AppConnectionEntity, PieceMetadataEntity"]
    end
    
    subgraph "Cloud and Enterprise Additional Entities"
        EE_Billing["PlatformPlanEntity, AppSumoEntity, ProjectPlanEntity"]
        EE_Auth["OAuthAppEntity, OtpEntity, ApiKeyEntity, SigningKeyEntity"]
        EE_Platform["ProjectMemberEntity, EmbedSubdomainEntity, TemplateEntity, AuditEventEntity"]
        EE_Advanced["GitRepoEntity, ProjectReleaseEntity"]
    end
    
    DataSourceSelection --> CE_Core
    DataSourceSelection --> EE_Billing
    DataSourceSelection --> EE_Auth
    DataSourceSelection --> EE_Platform
    DataSourceSelection --> EE_Advanced
```

Sources: [packages/server/api/src/app/database/database-connection.ts:79-140](), [packages/server/api/src/app/app.ts:31-85]()

## Database Architecture and Migration System

Activepieces abstracts persistence via TypeORM, supporting PostgreSQL (`createPostgresDataSource` [packages/server/api/src/app/database/postgres-connection.ts:1-76]()), SQLite (`createSqliteDataSource` [packages/server/api/src/app/database/sqlite-connection.ts:1-68]()), and PGLite (`createPGliteDataSource` [packages/server/api/src/app/database/database-connection.ts:74-74]()).

Title: Migration Architecture Flow
```mermaid
graph LR
    SystemProp["AppSystemProp.DB_TYPE"] --> DataSourceFactory["database-connection.ts"]
    
    DataSourceFactory -->|"POSTGRES"| PostgresConn["createPostgresDataSource()<br/>packages/server/api/src/app/database/postgres-connection.ts"]
    DataSourceFactory -->|"SQLITE3"| SqliteConn["createSqliteDataSource()<br/>packages/server/api/src/app/database/sqlite-connection.ts"]
    DataSourceFactory -->|"PGLITE"| PgliteConn["createPGliteDataSource()<br/>packages/server/api/src/app/database/pglite-connection.ts"]
    
    PostgresConn --> CommonMigrations["Common Migrations<br/>packages/server/api/src/app/database/migration/common/"]
    PostgresConn --> PostgresMigrations["Postgres Migrations<br/>packages/server/api/src/app/database/migration/postgres/"]
    SqliteConn --> CommonMigrations
    SqliteConn --> SqliteMigrations["Sqlite Migrations<br/>packages/server/api/src/app/database/migration/sqlite/"]
```

The migration runner applies sequential database changes. Common migrations like `AddUserSessionId1727130193726` [packages/server/api/src/app/database/postgres-connection.ts:41-41]() and `SwitchToRouter1731019013340` [packages/server/api/src/app/database/postgres-connection.ts:44-44]() maintain structural integrity across database types.

Sources: [packages/server/api/src/app/database/database-connection.ts:73-76](), [packages/server/api/src/app/database/postgres-connection.ts:25-54](), [packages/server/api/src/app/database/sqlite-connection.ts:1-30]()

## Core Data Flows

### Flow Creation and Versioning
When a flow is initialized, `flowService` [packages/server/api/src/app/flows/flow/flow.service.ts:34-84]() creates a `FlowEntity` and hooks into versioning utilities to seed an empty draft `FlowVersionEntity`.

Title: Flow Initialization Data Flow
```mermaid
sequenceDiagram
    participant API as flowService.create
    participant DB as databaseConnection (TypeORM)
    participant V as flowVersionService
    
    API->>DB: save(FlowEntity)
    API->>V: createEmptyVersion(flowId)
    V->>DB: save(FlowVersionEntity)
    API-->>API: return PopulatedFlow
```

Sources: [packages/server/api/src/app/flows/flow/flow.service.ts:47-57]()

### Flow Execution Tracking
Flow runs update state via `FlowRunEntity` lifecycle triggers managed by the queue dispatcher and workers.

Title: Flow Run Status Transition
```mermaid
graph LR
    Start["flowRunService.start()"] --> Queue["BullMQ Runs Queue"]
    Queue --> Worker["Engine Execution Sandbox"]
    Worker --> Update["flowRunService.finish()"]
    Update --> FileStorage["FileEntity (Logs)"]
```

Sources: [packages/server/api/src/app/database/database-connection.ts:87-87](), [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts:1-40]()

## Key Schemas and Metadata

| Entity | Code Class / Reference | Key Fields |
| :--- | :--- | :--- |
| `PlatformEntity` | `PlatformEntity` [packages/server/api/src/app/platform/platform.entity.ts:1-51]() | `id`, `name`, `ownerId`, `licenseKey` |
| `ProjectEntity` | `ProjectEntity` [packages/server/api/src/app/project/project-entity.ts:1-40]() | `id`, `platformId`, `displayName`, `externalId` |
| `FlowEntity` | `FlowEntity` [packages/server/api/src/app/database/database-connection.ts:39-39]() | `id`, `projectId`, `folderId`, `status` |
| `FlowVersionEntity` | `FlowVersionEntity` [packages/server/api/src/app/database/database-connection.ts:41-41]() | `id`, `flowId`, `trigger`, `state` |
| `FlowRunEntity` | `FlowRunEntity` [packages/server/api/src/app/database/database-connection.ts:40-40]() | `id`, `status`, `duration`, `logsFileId` |
| `AppConnectionEntity` | `AppConnectionEntity` [packages/server/api/src/app/database/database-connection.ts:91-91]() | `id`, `projectId`, `name`, `value` (encrypted) |
| `PlatformPlanEntity` | `PlatformPlanEntity` [packages/server/api/src/app/database/database-connection.ts:28-28]() | `id`, `platformId`, `plan`, `tasksLimit` |

Sources: [packages/server/api/src/app/database/database-connection.ts:35-72](), [packages/server/api/src/app/platform/platform.entity.ts:1-51](), [packages/server/api/src/app/project/project-entity.ts:1-40]()

---

# Page: Queue and Worker Architecture

# Queue and Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous-delivery-rollback.yml](.github/workflows/continuous-delivery-rollback.yml)
- [brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md](brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md)
- [brain/knowledge/engineering/architecture-spine.md](brain/knowledge/engineering/architecture-spine.md)
- [brain/knowledge/execution-runtime/workers.md](brain/knowledge/execution-runtime/workers.md)
- [brain/knowledge/flows-execution/flow-runs.md](brain/knowledge/flows-execution/flow-runs.md)
- [brain/knowledge/flows-execution/index.md](brain/knowledge/flows-execution/index.md)
- [docs/install/architecture/waitpoints.mdx](docs/install/architecture/waitpoints.mdx)
- [docs/install/configure-operate/worker-groups.mdx](docs/install/configure-operate/worker-groups.mdx)
- [packages/core/execution/src/lib/flow-run/execution/flow-execution.ts](packages/core/execution/src/lib/flow-run/execution/flow-execution.ts)
- [packages/core/execution/src/lib/flow-run/waitpoint/index.ts](packages/core/execution/src/lib/flow-run/waitpoint/index.ts)
- [packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts](packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts)
- [packages/server/api/src/app/core/websockets.service.ts](packages/server/api/src/app/core/websockets.service.ts)
- [packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts](packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts)
- [packages/server/api/src/app/database/redis/keys.ts](packages/server/api/src/app/database/redis/keys.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts](packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts](packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts](packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts)
- [packages/server/api/src/app/ee/projects/project-replace/project-replace.service.ts](packages/server/api/src/app/ee/projects/project-replace/project-replace.service.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue-factory.ts](packages/server/api/src/app/waitpoints/barrier-queue-factory.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue.ts](packages/server/api/src/app/waitpoints/barrier-queue.ts)
- [packages/server/api/src/app/waitpoints/barrier-service.ts](packages/server/api/src/app/waitpoints/barrier-service.ts)
- [packages/server/api/src/app/waitpoints/resume-delay-handler.ts](packages/server/api/src/app/waitpoints/resume-delay-handler.ts)
- [packages/server/api/src/app/waitpoints/resume-page-hooks.ts](packages/server/api/src/app/waitpoints/resume-page-hooks.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-controller.ts](packages/server/api/src/app/waitpoints/waitpoint-controller.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-service.ts](packages/server/api/src/app/waitpoints/waitpoint-service.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-types.ts](packages/server/api/src/app/waitpoints/waitpoint-types.ts)
- [packages/server/api/src/app/workers/job-queue/interceptors/polling-exclusivity-interceptor.ts](packages/server/api/src/app/workers/job-queue/interceptors/polling-exclusivity-interceptor.ts)
- [packages/server/api/src/app/workers/job-queue/job-broker.ts](packages/server/api/src/app/workers/job-queue/job-broker.ts)
- [packages/server/api/src/app/workers/job-queue/job-failure-logger.ts](packages/server/api/src/app/workers/job-queue/job-failure-logger.ts)
- [packages/server/api/src/app/workers/job-queue/job-queue.ts](packages/server/api/src/app/workers/job-queue/job-queue.ts)
- [packages/server/api/src/app/workers/job-queue/job-reclaim-count.ts](packages/server/api/src/app/workers/job-queue/job-reclaim-count.ts)
- [packages/server/api/src/app/workers/job-queue/queue-dispatcher.ts](packages/server/api/src/app/workers/job-queue/queue-dispatcher.ts)
- [packages/server/api/src/app/workers/machine/machine-cache.ts](packages/server/api/src/app/workers/machine/machine-cache.ts)
- [packages/server/api/src/app/workers/machine/machine-controller.ts](packages/server/api/src/app/workers/machine/machine-controller.ts)
- [packages/server/api/src/app/workers/machine/machine-service.ts](packages/server/api/src/app/workers/machine/machine-service.ts)
- [packages/server/api/src/app/workers/machine/worker-capacity.ts](packages/server/api/src/app/workers/machine/worker-capacity.ts)
- [packages/server/api/test/helpers/flow-generator.ts](packages/server/api/test/helpers/flow-generator.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts](packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-error-propagation.test.ts](packages/server/api/test/integration/ce/workers/job-broker-error-propagation.test.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-reclaim-limit.test.ts](packages/server/api/test/integration/ce/workers/job-broker-reclaim-limit.test.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-seed-cause.test.ts](packages/server/api/test/integration/ce/workers/job-broker-seed-cause.test.ts)
- [packages/server/api/test/integration/cloud/project-replace/project-replace.test.ts](packages/server/api/test/integration/cloud/project-replace/project-replace.test.ts)
- [packages/server/api/test/unit/app/ee/projects/project-release/project-state/diff/flow-diff.test.ts](packages/server/api/test/unit/app/ee/projects/project-release/project-state/diff/flow-diff.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/active-invariant.test.ts](packages/server/api/test/unit/app/workers/job-queue/active-invariant.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/job-broker.test.ts](packages/server/api/test/unit/app/workers/job-queue/job-broker.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts](packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/queue-dispatcher.test.ts](packages/server/api/test/unit/app/workers/job-queue/queue-dispatcher.test.ts)
- [packages/server/api/test/unit/app/workers/machine/machine-list-filter.test.ts](packages/server/api/test/unit/app/workers/machine/machine-list-filter.test.ts)
- [packages/server/api/vitest.config.ts](packages/server/api/vitest.config.ts)
- [packages/server/engine/src/lib/piece-context/waitpoint-client.ts](packages/server/engine/src/lib/piece-context/waitpoint-client.ts)
- [packages/server/worker/src/lib/config/configs.ts](packages/server/worker/src/lib/config/configs.ts)
- [packages/server/worker/src/lib/execute/jobs/event-destination.ts](packages/server/worker/src/lib/execute/jobs/event-destination.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts](packages/server/worker/src/lib/execute/jobs/execute-flow.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-polling.ts](packages/server/worker/src/lib/execute/jobs/execute-polling.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-property.ts](packages/server/worker/src/lib/execute/jobs/execute-property.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts](packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-validation.ts](packages/server/worker/src/lib/execute/jobs/execute-validation.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-webhook.ts](packages/server/worker/src/lib/execute/jobs/execute-webhook.ts)
- [packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts](packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts)
- [packages/server/worker/src/lib/execute/jobs/renew-webhook.ts](packages/server/worker/src/lib/execute/jobs/renew-webhook.ts)
- [packages/server/worker/src/lib/execute/types.ts](packages/server/worker/src/lib/execute/types.ts)
- [packages/server/worker/src/lib/worker.ts](packages/server/worker/src/lib/worker.ts)
- [packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts](packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts)
- [packages/server/worker/test/lib/worker-settings-override.test.ts](packages/server/worker/test/lib/worker-settings-override.test.ts)
- [packages/server/worker/test/lib/worker.test.ts](packages/server/worker/test/lib/worker.test.ts)
- [packages/server/worker/vitest.config.ts](packages/server/worker/vitest.config.ts)
- [packages/server/worker/vitest.setup.ts](packages/server/worker/vitest.setup.ts)
- [tools/scripts/check-manifest-migrations.ts](tools/scripts/check-manifest-migrations.ts)

</details>



Activepieces utilizes a distributed architecture centered around **BullMQ** (a Redis-based queuing system) to manage asynchronous job execution. This design decouples the API server from the execution logic, allowing the system to scale horizontally by adding worker nodes and ensuring reliability through persistent job storage and redis-backed coordination.

## System Overview

The queue and worker subsystem comprises three primary layers: the **API Server Producer** (`packages/server/api`), the **Redis Job Broker** (`BullMQ`), and the **Worker Consumer** (`packages/server/worker`). 

The following diagram bridges the natural language concepts to the exact code entities responsible for queue management and worker communication:

```mermaid
flowchart TD
    subgraph APIServer["API Server [packages/server/api]"]
        JQ["jobQueue() [packages/server/api/src/app/workers/job-queue/job-queue.ts]"]
        JB["jobBroker [packages/server/api/src/app/workers/job-queue/job-broker.ts]"]
        MS["machineService() [packages/server/api/src/app/workers/machine/machine-service.ts]"]
        MC["workerMachineController [packages/server/api/src/app/workers/machine/machine-controller.ts]"]
    end

    subgraph RedisStore["Redis Infrastructure"]
        R[("Redis Instance")]
        BQ["BullMQ Queues"]
    end

    subgraph WorkerNode["Worker Node [packages/server/worker]"]
        W["worker [packages/server/worker/src/lib/worker.ts]"]
        SIO["Socket.IO Client"]
        JR["getHandler() [packages/server/worker/src/lib/execute/job-registry.ts]"]
        SR["createSandboxRuntime() [packages/activepieces/sandbox]"]
    end

    JQ -- "adds jobs" --> BQ
    BQ -- "storage" --> R
    JB -- "dequeue & intercept" --> BQ
    W -- "Socket.IO connect & auth" --> MC
    MC -- "calls" --> MS
    W -- "RPC polling loop" --> JB
    W -- "invokes" --> JR
    JR -- "forks sandbox" --> SR
```

Sources:
- [packages/server/api/src/app/workers/job-queue/job-queue.ts:19-23]()
- [packages/server/api/src/app/workers/job-queue/job-broker.ts:28-50]()
- [packages/server/api/src/app/workers/machine/machine-service.ts:64-90]()
- [packages/server/api/src/app/workers/machine/machine-controller.ts:16-36]()
- [packages/server/worker/src/lib/worker.ts:61-90]()
- [packages/server/worker/src/lib/execute/job-registry.ts:13]()

---

## Job Broker and Queue Dispatcher

Job dispatching is managed by `job-broker.ts` [packages/server/api/src/app/workers/job-queue/job-broker.ts]() and `queue-dispatcher.ts` [packages/server/api/src/app/workers/api/../job-queue/queue-dispatcher.ts](). BullMQ workers maintain a concurrency level of `500` per broker instance, with configured lock durations and stalled check intervals [packages/server/api/src/app/workers/job-queue/job-broker.ts:38-50]().

### Dequeue and Interceptor Pipeline
When a worker requests a job via RPC, `tryDequeue` pulls the next item from BullMQ, validates its schema version using `jobMigrations` and `JobData.safeParse`, and passes it through an interceptor pipeline [packages/server/api/src/app/workers/job-queue/job-broker.ts:87-144]().

```mermaid
sequenceDiagram
    participant W as WorkerNode
    participant JB as jobBroker [job-broker.ts]
    participant QD as QueueDispatcher [queue-dispatcher.ts]
    participant BMQ as BullMQ Queue

    W->>JB: poll() RPC request
    JB->>QD: poll(socket)
    QD->>BMQ: worker.getNextJob(token)
    BMQ-->>QD: BullMQ Job
    QD-->>JB: ConsumeJobRequest
    JB->>JB: jobMigrations().apply() & JobData.safeParse()
    JB->>JB: runInterceptors() (rateLimiter, zombie, exclusivity)
    JB-->>W: Dispatched Job Data
```

Sources:
- [packages/server/api/src/app/workers/job-queue/job-broker.ts:87-151]()
- [packages/server/api/src/app/workers/job-queue/queue-dispatcher.ts:21-34]()

---

## Worker Machine Registration and Lifecycle

Workers identify themselves using a generated `workerId` (`worker-<nanoid()>` protocol) and connect via Socket.IO [packages/server/worker/src/lib/worker.ts:23-74](). 

### Connection Handshake
Upon establishing a connection, the worker emits a settings request caught by `workerMachineController` [packages/server/api/src/app/workers/machine/machine-controller.ts:18-36](). The API server registers the machine state using `machineService().onConnection` and instantiates a remote procedure call (RPC) server contract [packages/server/api/src/app/workers/machine/machine-service.ts:74-90]().

When a worker disconnects unexpectedly (other than an explicit client disconnect), the system triggers `jobBroker().releaseConnectionJobs(socket.id)` to return in-flight jobs back to the BullMQ queue, avoiding orphaned jobs in the `active` state [packages/server/api/src/app/workers/machine/machine-controller.ts:38-48]().

Sources:
- [packages/server/worker/src/lib/worker.ts:23-90]()
- [packages/server/api/src/app/workers/machine/machine-controller.ts:18-48]()
- [packages/server/api/src/app/workers/machine/machine-service.ts:64-90]()

---

## Worker Job Types and Handlers

Activepieces defines several job types handled by specific execution routines registered in `job-registry.ts`.

| Job Type | Description | File Reference |
| :--- | :--- | :--- |
| `EXECUTE_FLOW` | Executes a published or draft flow version via the sandbox. | [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:10-12]() |
| `EXECUTE_POLLING` | Triggers polling hooks for scheduled pieces. | [packages/server/worker/src/lib/execute/jobs/execute-polling.ts:9-11]() |
| `EXECUTE_WEBHOOK` | Processes incoming webhook requests bound to triggers. | [packages/server/worker/src/lib/execute/jobs/execute-webhook.ts]() |
| `EXECUTE_EXTRACT_PIECE_INFORMATION` | Extracts metadata from custom or official pieces. | [packages/server/worker/test/lib/worker.test.ts:80-95]() |

### Flow Execution Flow
The `executeFlowJob` function resolves flow definitions, provisions sandbox runtimes, executes the flow graph, and reports back status metrics [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-64]().

Sources:
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:10-90]()
- [packages/server/worker/src/lib/execute/jobs/execute-polling.ts:9-15]()
- [packages/server/worker/test/lib/worker.test.ts:80-95]()

---

## Metadata Aggregation and Queue Metrics

To reduce database write pressure on PostgreSQL during high-throughput flow executions, Activepieces utilizes dedicated queues for metadata aggregation (such as `runsMetadataQueue`) [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts:22](). 

Queue metrics can be inspected directly via `workerMachineController` endpoints:
- `GET /workers` [packages/server/api/src/app/workers/machine/machine-controller.ts:50-52]()
- `GET /workers/queue-metrics` [packages/server/api/src/app/workers/machine/machine-controller.ts:54-63]()
- `GET /workers/queue-metrics/prometheus/:queueName?` [packages/server/api/src/app/workers/machine/machine-controller.ts:65-73]()

Sources:
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts:22]()
- [packages/server/api/src/app/workers/machine/machine-controller.ts:50-73]()

---

## Distributed Locking with Redis

To prevent race conditions during concurrent operations (such as trigger evaluations, platform provisioning, or repeating job scheduling), Activepieces leverages Redis-backed distributed locks via `redisConnections` and `memoryLock` utilities [packages/server/api/src/app/database/redis-connections.ts:7](). 

BullMQ jobs themselves inherit distributed safety constraints through native Redis job locking mechanisms with configurable `lockDuration` (`120_000` ms) and automatic extension protocols [packages/server/api/src/app/workers/job-queue/job-broker.ts:22-45]().

Sources:
- [packages/server/api/src/app/database/redis-connections.ts:7]()
- [packages/server/api/src/app/workers/job-queue/job-broker.ts:21-49]()

---

## Flow Run Lifecycle Through Queues

The lifecycle of a flow run transitions through distinct queue states from initiation to completion:

```mermaid
flowchart LR
    Create["Creation (API Server)"] --> Enqueue["Queuing (jobQueue.add)"]
    Enqueue --> Dequeue["Broker Dequeue (job-broker.ts)"]
    Dequeue --> Execute["Worker Execution (execute-flow.ts)"]
    Execute --> Complete["Completion / Status Reporting"]
    
    subgraph Retries
        Execute -- "Timeout / Failure" --> Retry["Exponential Backoff Retry"]
        Retry --> Dequeue
    end
```

1. **Creation**: Flow triggers or API calls create a run record and format `ExecuteFlowJobData`.
2. **Queuing**: `jobQueue.add()` pushes the job onto the appropriate shared or dedicated project worker queue with correct priority and delay settings [packages/server/api/src/app/workers/job-queue/job-queue.ts:24-67]().
3. **Broker Processing**: `jobBroker` picks up the job, runs validation interceptors, and dispatches it over Socket.IO to an available worker connection.
4. **Execution**: The worker provisions a sandbox runtime via `executeFlowJob` and invokes the flow engine [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-64]().
5. **Completion / Retry**: Results, logs, and timings are uploaded to the API server, and status is updated in PostgreSQL. Failures trigger configured backoff strategies or dead-letter handling.

Sources:
- [packages/server/api/src/app/workers/job-queue/job-queue.ts:24-67]()
- [packages/server/api/src/app/workers/job-queue/job-broker.ts:87-151]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:15-90]()

---

# Page: Containerization and Deployment

# Containerization and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/codespaces.sh](.devcontainer/codespaces.sh)
- [.devcontainer/default.cf](.devcontainer/default.cf)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/build-cloud-image.yml](.github/workflows/build-cloud-image.yml)
- [.github/workflows/continuous-delivery-cloud.yml](.github/workflows/continuous-delivery-cloud.yml)
- [.github/workflows/continuous-delivery-release.yml](.github/workflows/continuous-delivery-release.yml)
- [.github/workflows/continuous-delivery-stg.yml](.github/workflows/continuous-delivery-stg.yml)
- [.github/workflows/e2e-matrix.yml](.github/workflows/e2e-matrix.yml)
- [.github/workflows/emergency-cloud-deploy.yml](.github/workflows/emergency-cloud-deploy.yml)
- [.github/workflows/release-self-hosted.yml](.github/workflows/release-self-hosted.yml)
- [.github/workflows/upgrade-test.yml](.github/workflows/upgrade-test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [brain/knowledge/engineering/cloud-deployment-paths.md](brain/knowledge/engineering/cloud-deployment-paths.md)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/handbook/engineering/onboarding/release-cycle.mdx](docs/handbook/engineering/onboarding/release-cycle.mdx)
- [docs/handbook/engineering/playbooks/canary-deployment.mdx](docs/handbook/engineering/playbooks/canary-deployment.mdx)
- [docs/handbook/engineering/playbooks/infrastructure.mdx](docs/handbook/engineering/playbooks/infrastructure.mdx)
- [docs/handbook/engineering/playbooks/releases.mdx](docs/handbook/engineering/playbooks/releases.mdx)
- [packages/pieces/community/microsoft-teams-bot/package.json](packages/pieces/community/microsoft-teams-bot/package.json)
- [smoke-test/verify-delay.sh](smoke-test/verify-delay.sh)

</details>



This page documents the containerization strategy, runtime architecture, environment configuration, and cloud deployment pipelines for Activepieces. It details the Docker multi-stage build processes for both the monolith/API container and the specialized unified worker container, container entrypoint management, local development orchestration, Kamal-based cloud staging and production delivery, and helm chart release validation.

---

## 1. Docker Multi-Stage Builds and Unified Worker Images

Activepieces employs a multi-stage Docker build pipeline to minimize runtime image sizes, isolate heavy build toolchains (Bun, Turbo, TypeScript compilers) from production nodes, and pin essential binary runtimes.

```mermaid
graph TB
    subgraph "Stage 1: Base Image [Dockerfile:1-61]"
        NodeBase["node:24.22.1-bookworm-slim"] --> SystemDeps["Install apt-get: python3, g++, build-essential, git, tini, libcap2"]
        SystemDeps --> BunInstall["Download Bun v1.4.4 (/usr/local/bin/bun)"]
        BunInstall --> DenoInstall["Download Deno v2.9.3 (/usr/local/bin/deno)"]
        DenoInstall --> IsolatedVM["Install isolated-vm@6.2.0"]
    end

    subgraph "Stage 2: Build Stage [Dockerfile:75-123]"
        CopySource["COPY packages/ & Lockfiles"] --> TurboRun["npx turbo run build --filter=web --filter=@activepieces/engine --filter=api --filter=worker"]
        TurboRun --> ManifestGen["Generate migration-manifest.json"]
        ManifestGen --> TrimWorkspaces["Trim unused community pieces & packages/ee"]
    end

    subgraph "Stage 3: Run Stage [Dockerfile:126-152]"
        CopyBuiltAssets["COPY dist/packages/web & Engine"] --> ProdInstall["bun install --production"]
        ProdInstall --> EntrypointCopy["COPY docker-entrypoint.sh"]
    end

    BaseImage -.-> CopySource
    TrimWorkspaces -.-> CopyBuiltAssets
```

**Sources**: [Dockerfile:1-152]()

### Base and Build Configuration
*   **Base Runtime**: Built on `node:24.22.1-bookworm-slim` with `LANG=C.UTF-8` and `REDISMS_VERSION=7.4.2` pinned for `redis-memory-server` compatibility when `AP_REDIS_TYPE=MEMORY` [Dockerfile:1-11]().
*   **Sandboxing Dependencies**: Installs `libcap2` (runtime library for `isolate`), `tini` as PID 1 to reap orphaned sandbox child processes, and downloads architecture-specific binaries for **Bun v1.4.4** and **Deno v2.9.3** (`AP_DENO_PATH=/usr/local/bin/deno`) [Dockerfile:16-61]().
*   **Piece Pruning**: During the build stage, the container strips out unused community pieces, retaining only essential modules (e.g., `slack`, `square`, `facebook-leads`, `intercom`, `microsoft-teams-bot`) and generates a `migration-manifest.json` for rollback validation [Dockerfile:100-120]().

### Specialized Worker Container (`Dockerfile.worker`)
In accordance with Activepieces scaling architecture (ADR 0003), a unified worker container (`Dockerfile.worker`) packages a single-process worker model where each worker handles one sandbox/job at a time [Dockerfile.worker:1-7]().
*   **Esbuild Bundling**: Compiles and bundles the worker entry point `packages/server/worker/src/bootstrap.js` into a self-contained file (`/out/worker.js`) [Dockerfile.worker:43-48]().
*   **Zero Workspace Bloat**: The final run stage carries no workspace `node_modules`, relying instead on a root-level `isolated-vm` installation and prebuilt engine bundles [Dockerfile.worker:53-85]().

**Sources**: [Dockerfile.worker:1-85]()

---

## 2. Container Runtime Process Management

Container lifecycle coordination is managed via `docker-entrypoint.sh`, which configures runtime execution modes and environment variables [docker-entrypoint.sh:1-59]().

```mermaid
graph TD
    Start["docker-entrypoint.sh"] --> CheckType{"AP_CONTAINER_TYPE"}
    
    CheckType -- "APP" --> RunApp["node --enable-source-maps packages/server/api/dist/src/bootstrap.js"]
    CheckType -- "WORKER" --> RunWorker["node --enable-source-maps packages/server/worker/dist/src/bootstrap.js"]
    CheckType -- "WORKER_AND_APP" --> SpawnBoth["Fork API and Worker processes in parallel"]
    
    SpawnBoth --> TrapSignals["Trap TERM / INT signals"]
    TrapSignals --> MonitorProcess["Poll PIDs and exit 1 if either process crashes"]
```

**Sources**: [docker-entrypoint.sh:1-59]()

### Container Types and Entrypoint Logic
*   **`AP_CONTAINER_TYPE`**: Defaults to `WORKER_AND_APP` if unspecified [docker-entrypoint.sh:7](). Supported modes are `APP` (API server only), `WORKER` (background queue processor), and `WORKER_AND_APP` (monolithic deployment) [docker-entrypoint.sh:33-54]().
*   **Token Auto-Generation**: If `AP_WORKER_TOKEN` is unset but `AP_JWT_SECRET` is available, the entrypoint automatically signs a 100-year HS256 JWT with issuer `activepieces` and type `WORKER` [docker-entrypoint.sh:14-26]().
*   **Static Serving**: The Fastify API server serves compiled frontend assets from `dist/packages/web` with immutable caching headers for static assets and `no-cache` rules for `index.html` [packages/server/api/src/app/server.ts:103-133]().

**Sources**: [docker-entrypoint.sh:1-59](), [packages/server/api/src/app/server.ts:103-133]()

---

## 3. Local Infrastructure and Development Environment

Local container orchestration uses Docker Compose and DevContainers.

```mermaid
graph LR
    DevClient["VS Code DevContainer [.devcontainer/devcontainer.json]"] --> ComposeFile["docker-compose.dev.yml"]
    ComposeFile --> Postgres["PostgreSQL 14.4 Database"]
    ComposeFile --> Redis["Redis 7.0.7 Broker"]
    DevClient --> SetupScript[".devcontainer/setup.sh"]
    SetupScript --> IsolatedVM["isolated-vm@6.2.0 Setup"]
```

**Sources**: [.devcontainer/devcontainer.json:1-34](), [.devcontainer/Dockerfile:1-38]()

*   **DevContainer Specifications**: The `.devcontainer/Dockerfile` installs Node.js, Bun v1.4.4, `cross-env`, `esbuild`, and `isolated-vm@6.2.0` in `/usr/src` to prevent workspace linkage errors [.devcontainer/Dockerfile:1-38]().
*   **Port Forwarding**: Automatically forwards ports `3000` (API), `4200` (Web UI), and `5432` (PostgreSQL) [.devcontainer/devcontainer.json:20]().

**Sources**: [.devcontainer/devcontainer.json:1-34](), [.devcontainer/Dockerfile:1-38]()

---

## 4. Kamal-Based Cloud Deployment and Staging Architecture

Production and staging environments utilize **Kamal** for container orchestration over SSH, bypassing traditional Kubernetes complexity for direct Docker host management [brain/knowledge/engineering/cloud-deployment-paths.md:1-16]().

```mermaid
graph TB
    PushMain["Push to main / Manual Dispatch"] --> StagingWorkflow["continuous-delivery-stg.yml"]
    StagingWorkflow --> BuildImage["Build version.sha.beta image via Depot"]
    BuildImage --> DeployStg["ssh ops -> kamal deploy --config-file=config/app.yml"]
    DeployStg --> RunE2E["Playwright e2e-staging suite"]
    
    RunE2E --> CloudGate["continuous-delivery-cloud.yml (Cloud Gate)"]
    CloudGate --> UpgradeTest["upgrade-test.yml & e2e-matrix.yml"]
    UpgradeTest --> ApprovalGate["GitHub Environment Approval"]
    ApprovalGate --> PromoteProd["Breaking migration check & Kamal Prod Deploy"]
    PromoteProd --> Canary["Deploy Canary Host"]
    PromoteProd --> Fleet["Deploy Production Fleet"]
```

**Sources**: [.github/workflows/continuous-delivery-stg.yml:1-114](), [brain/knowledge/engineering/cloud-deployment-paths.md:1-11]()

### Staging and Cloud Gate Pipelines
*   **Staging Deployment**: Every push to `main` triggers `continuous-delivery-stg.yml`, which builds images with Depot, deploys app and worker roles via Kamal (`mrsk/stg`), and runs the Playwright `e2e-staging` test suite [docs/handbook/engineering/playbooks/releases.mdx:6-16](), [.github/workflows/continuous-delivery-stg.yml:1-116]().
*   **Cloud Gate (`continuous-delivery-cloud.yml`)**: Selects the newest `main` commit passing staging E2E tests, runs upgrade verification matrices, requires manual approval in the `production` environment, and executes a breaking-migration check before promoting code to the canary and production fleets [brain/knowledge/engineering/cloud-deployment-paths.md:1-11]().
*   **Hotfix Mechanism**: Manual dispatch with `hotfix_prs` cherry-picks specific PRs onto the running cloud commit, builds a `.pick` tag, and routes it through standard validation checks [docs/handbook/engineering/playbooks/releases.mdx:24-30]().

**Sources**: [.github/workflows/continuous-delivery-stg.yml:1-116](), [brain/knowledge/engineering/cloud-deployment-paths.md:1-31](), [docs/handbook/engineering/playbooks/releases.mdx:1-80]()

---

## 5. Release Workflows, Helm Charts, and Supply Chain

Self-hosted and official distribution releases are managed via explicit git tagging and multi-platform build actions [.github/workflows/release-self-hosted.yml:1-114]().

### Self-Hosted Release Pipeline (`release-self-hosted.yml`)
*   **Version Validation**: Verifies that the input release tag matches the version defined in `package.json` and checks that the Helm chart version (`deploy/activepieces-helm/Chart.yaml`) matches the release version exactly [.github/workflows/release-self-hosted.yml:47-64]().
*   **Multi-Platform Artifacts**: Uses Depot to build and push multi-architecture (`linux/amd64`, `linux/arm64`) images to Docker Hub and GitHub Container Registry (`ghcr.io`) [.github/workflows/release-self-hosted.yml:97-114]().
*   **Supply Chain Attestation**: Automatically generates Software Bill of Materials (SBOM) attachments for published container tags [.github/workflows/release-self-hosted.yml:146-149]().

**Sources**: [.github/workflows/release-self-hosted.yml:1-162]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)

</details>



## Purpose and Scope

This document provides an architectural overview of the Activepieces React UI frontend, covering the technology stack, component organization, state management patterns, and key UI systems. The frontend is built with React 18, using TanStack Query for server state, Zustand for client state, and XYFlow for the visual flow builder.

As a parent page, this document provides a high-level overview. For detailed technical information about specific subsystems, refer to the following child pages:
- **Flow Builder UI**: see [Flow Builder UI](#3.1)
- **Dashboard and Navigation**: see [Dashboard and Navigation](#3.2)
- **State Management**: see [State Management](#3.3)
- **Run Details and Debugging**: see [Run Details and Debugging UI](#3.4)
- **Internationalization**: see [Internationalization](#3.5)

Sources: [packages/web/public/locales/en/translation.json:1-5](), [packages/ee/embed-sdk/src/index.ts:134-141]()

---

## Technology Stack

The frontend application is structured around a modern web stack designed for real-time interactivity and type safety across the monorepo packages.

| Technology | Purpose |
|-----------|---------|
| **React 18** | Core UI rendering framework. |
| **TanStack Query** | Server state management, caching, and synchronization. |
| **Zustand** | Client-side state management for the flow builder canvas. |
| **XYFlow (ReactFlow)** | Visual flow canvas for editing automations. |
| **Radix UI** | Accessible, unstyled primitives for UI components. |
| **Tailwind CSS** | Utility-first styling system. |
| **i18next** | Internationalization supporting multiple languages. |
| **React Router v6** | Client-side routing and navigation. |

Sources: [packages/web/public/locales/en/translation.json:1-5](), [packages/ee/embed-sdk/src/index.ts:134-141]()

---

## Application Structure

### High-Level Component Organization

The application bootstraps through `main.tsx` and routes users through authenticated project layouts, dashboards, and the embedded or standalone flow builder.

```mermaid
graph TB
    subgraph "Entry Points"
        Root["Root (main.tsx)"]
    end
    
    subgraph "Application Routes"
        FlowsPage["AutomationsPage<br/>/flows"]
        BuilderPage["BuilderPage<br/>/flows/:flowId"]
        RunsPage["RunsPage<br/>/runs"]
        ConnectionsPage["ConnectionsPage<br/>/connections"]
        TablesPage["TablesPage<br/>/tables"]
        PlatformAdmin["PlatformAdmin<br/>/platform/*"]
    end
    
    subgraph "Layout Wrappers"
        ProjectLayout["ProjectDashboardLayout"]
        Sidebar["ProjectDashboardSidebar"]
        Header["ProjectDashboardLayoutHeader"]
    end
    
    subgraph "Shared Components"
        DataTable["DataTable<br/>Generic table component"]
        UIComponents["UI Components<br/>Radix + Shadcn"]
    end
    
    Root --> ProjectLayout
    ProjectLayout --> Sidebar
    ProjectLayout --> Header
    
    Header --> FlowsPage
    Header --> BuilderPage
    Header --> RunsPage
    Header --> ConnectionsPage
    Header --> TablesPage
    
    FlowsPage --> DataTable
    RunsPage --> DataTable
    ConnectionsPage --> DataTable
    
    DataTable --> UIComponents
```

Sources: [packages/web/src/app/routes/embed/index.tsx:1-20](), [packages/web/src/app/routes/platform-routes.tsx:1-15]()

---

## State Management Layers

The frontend utilizes a multi-layered state management approach to handle different data lifecycles cleanly across components:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Server State** | TanStack Query | Caching API responses (flows, runs, pieces). |
| **Builder State** | Zustand | Real-time state of the visual flow canvas and selected steps. |
| **URL State** | SearchParams | Persisting filters (`folderId`, `status`) and pagination. |
| **Global Context** | React Context | Search state, embedding configuration, and theme. |
| **Identity State** | LocalStorage | JWT session management and current Project ID. |

Sources: [packages/web/src/components/providers/embed-provider.tsx:1-30](), [packages/ee/embed-sdk/src/index.ts:205-208]()

---

## Key UI Systems & Sub-Topics

### 3.1. Flow Builder UI
The visual flow builder is the core editing workspace. It relies on `XYFlow` to render interactive nodes and edges representing triggers and actions. State is managed via `BuilderState` stores which handle operations like adding steps, configuring branches, and managing local mutations.
For full details, see [Flow Builder UI](#3.1).

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-10]()

### 3.2. Dashboard and Navigation
The management areas (flows, runs, connections, and tables) employ standardized UI patterns like the `DataTable` component. Navigation is structured around project-scoped routes with permission-based conditional rendering for enterprise roles.
For full details, see [Dashboard and Navigation](#3.2).

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-15]()

### 3.3. State Management
Client and server state are cleanly separated. TanStack Query manages asynchronous server interactions with optimistic updates, while Zustand coordinates immediate UI feedback inside complex views like the flow builder. URL parameters persist view states such as search queries and active filters.
For full details, see [State Management](#3.3).

Sources: [packages/web/src/components/providers/embed-provider.tsx:1-30]()

### 3.4. Run Details and Debugging UI
When executing flows, the debugging interface overlays execution statuses, input/output payload trees, and loop iteration navigational controls directly onto the canvas nodes, providing real-time feedback during test runs.
For full details, see [Run Details and Debugging UI](#3.4).

Sources: [packages/web/public/locales/en/translation.json:28-55]()

### 3.5. Internationalization
Activepieces integrates `i18next` for multilingual UI support. Localization files are structured as translation dictionaries supporting English (`en`), Chinese (`zh`), Spanish (`es`), French (`fr`), German (`de`), Portuguese (`pt`), Japanese (`ja`), and Dutch (`nl`), complemented by piece-specific i18n bundles.
For full details, see [Internationalization](#3.5).

**Embedding SDK & Communication Flow**
```mermaid
sequenceDiagram
    participant VendorApp as "Vendor Application"
    participant SDK as "ActivepiecesEmbedded (packages/ee/embed-sdk)"
    participant AP as "Activepieces Iframe"

    VendorApp->>SDK: "configure({ jwtToken, instanceUrl })"
    SDK->>AP: "ActivepiecesVendorEventName.VENDOR_INIT"
    AP-->>SDK: "ActivepiecesClientEventName.CLIENT_INIT"
    Note over AP: "User navigates in builder"
    AP->>SDK: "ActivepiecesClientEventName.CLIENT_ROUTE_CHANGED"
    SDK->>VendorApp: "navigation.handler({ route })"
```

Sources: [packages/web/public/locales/en/translation.json:1-20](), [packages/ee/embed-sdk/src/index.ts:3-18](), [packages/ee/embed-sdk/src/index.ts:202-220]()

---

## Performance and Reliability

- **Optimistic Updates:** TanStack Query provides immediate UI feedback for lightweight operations like renaming flows or toggling statuses before server confirmation.
- **Resource Locking:** Version locking mechanisms prevent concurrent editing collisions on published flows.
- **Lazy Loading:** Heavy sub-components and secondary routes are code-split and lazily loaded to maintain optimal bundle performance.

Sources: [packages/web/src/app/routes/platform-routes.tsx:1-10](), [packages/web/src/lib/route-utils.ts:1-20]()

---

# Page: Flow Builder UI

# Flow Builder UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)

</details>



## Purpose and Scope

This page documents the Flow Builder UI, the visual editor for creating and modifying flows in Activepieces. It covers the component architecture, state management with Zustand, canvas rendering using ReactFlow (XYFlow), step configuration forms, and the operation application lifecycle. For information about the backend flow execution engine, see [2.2 Flow Execution Engine](). For details on how pieces are loaded and managed, see [5 Pieces Framework]().

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:1-101](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-129]()

---

## Architecture Overview

The Flow Builder is a React application built on top of ReactFlow (XYFlow) for graph rendering. It uses Zustand for centralized state management and is structured as a resizable panel layout with a central canvas and collapsible sidebars.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Builder Entry Points"
        FlowBuilderPage["FlowBuilderPage<br/>/routes/flows/id/index.tsx"]
        FlowRunPage["FlowRunPage<br/>/routes/runs/id/index.tsx"]
    end
    
    subgraph "State Layer"
        BuilderStateProvider["BuilderStateProvider<br/>builder-state-provider.tsx"]
        BuilderStore["BuilderStore (Zustand)<br/>createBuilderStore()"]
        BuilderState["BuilderState Interface<br/>flow, flowVersion, run, etc."]
    end
    
    subgraph "Layout Components"
        BuilderPage["BuilderPage<br/>builder/index.tsx"]
        ResizablePanelGroup["ResizablePanelGroup<br/>Horizontal layout"]
        BuilderHeader["BuilderHeader<br/>Top bar with actions"]
    end
    
    subgraph "Central Canvas"
        FlowCanvas["FlowCanvas<br/>flow-canvas/index.tsx"]
        ReactFlow["ReactFlow Component<br/>@xyflow/react"]
        Nodes["Custom Nodes<br/>ApStepNode, ApBigAddButton"]
        Edges["Custom Edges<br/>ApStraightLine, ApRouter, ApLoop"]
        CanvasControls["CanvasControls<br/>Zoom, pan, minimap"]
    end
    
    subgraph "Right Sidebar"
        RightPanel["ResizablePanel<br/>Conditional rendering"]
        StepSettings["StepSettingsContainer<br/>step-settings/index.tsx"]
        RunsList["RunsList<br/>run-list/index.tsx"]
        VersionsList["FlowVersionsList<br/>flow-versions/"]
    end
    
    subgraph "Dialogs & Overlays"
        PieceSelector["PieceSelector<br/>pieces-selector/index.tsx"]
        DataSelector["DataSelector<br/>Variable picker"]
        ChatDrawer["ChatDrawer<br/>AI assistant"]
        ContextMenu["CanvasContextMenu<br/>Right-click actions"]
    end
    
    FlowBuilderPage --> BuilderStateProvider
    FlowRunPage --> BuilderStateProvider
    BuilderStateProvider --> BuilderStore
    BuilderStore --> BuilderState
    
    BuilderStateProvider --> BuilderPage
    BuilderPage --> BuilderHeader
    BuilderPage --> ResizablePanelGroup
    
    ResizablePanelGroup --> FlowCanvas
    ResizablePanelGroup --> RightPanel
    
    FlowCanvas --> ReactFlow
    ReactFlow --> Nodes
    ReactFlow --> Edges
    FlowCanvas --> CanvasControls
    FlowCanvas --> ContextMenu
    
    RightPanel --> StepSettings
    RightPanel --> RunsList
    RightPanel --> VersionsList
    
    BuilderPage --> PieceSelector
    BuilderPage --> DataSelector
    BuilderPage --> ChatDrawer
    
    BuilderState -.provides state.-> FlowCanvas
    BuilderState -.provides state.-> StepSettings
    BuilderState -.provides state.-> RunsList
```

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-129]()

---

## BuilderState Management

The builder uses Zustand for centralized state management through the `BuilderState` interface. All state is stored in a single store and accessed via the `useBuilderStateContext` hook.

### BuilderState Structure

```mermaid
graph TB
    subgraph "Core Flow Data"
        flow["flow: PopulatedFlow<br/>Flow metadata"]
        flowVersion["flowVersion: FlowVersion<br/>Current version structure"]
        run["run: FlowRun | null<br/>Execution data"]
    end
    
    subgraph "UI State"
        readonly["readonly: boolean<br/>Edit permissions"]
        selectedStep["selectedStep: string | null<br/>Active step name"]
        rightSidebar["rightSidebar: RightSideBarType<br/>NONE, PIECE_SETTINGS, RUNS, VERSIONS"]
        selectedNodes["selectedNodes: string[]<br/>Multi-selection"]
    end
    
    subgraph "Canvas State"
        panningMode["panningMode: 'grab' | 'pan'<br/>Canvas interaction mode"]
        showMinimap["showMinimap: boolean<br/>Minimap visibility"]
        activeDraggingStep["activeDraggingStep: string | null<br/>Drag-and-drop state"]
    end
    
    subgraph "Piece Selector State"
        openedPieceSelectorId["openedPieceSelectorStepNameOrAddButtonId<br/>string | null"]
        selectedPieceMetadata["selectedPieceMetadataInPieceSelector<br/>PieceMetadataModelSummary | null"]
    end
    
    subgraph "State Mutation Functions"
        applyOperation["applyOperation()<br/>Applies FlowOperationRequest"]
        selectStepByName["selectStepByName()<br/>Selects step and opens settings"]
        setRun["setRun()<br/>Updates run and focuses failed step"]
    end
    
    applyOperation --> flowVersion
    selectStepByName --> selectedStep
    selectStepByName --> rightSidebar
    setRun --> run
```

Sources: [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-129](), [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101]()

### Operation Application Lifecycle

When a user interacts with the UI (e.g., adding a step, renaming a branch, or updating piece settings), the frontend triggers an operation application processed on the backend via `flowVersionService.applyOperation` and `flowService.update`.

| Operation Type | Description | Code Entity |
| :--- | :--- | :--- |
| `IMPORT_FLOW` | Replaces current version with a template or previous version | `FlowOperationType.IMPORT_FLOW` |
| `ADD_ACTION` | Adds a new action to the flow structure | `FlowOperationType.ADD_ACTION` |
| `UPDATE_TRIGGER` | Updates trigger configuration | `FlowOperationType.UPDATE_TRIGGER` |
| `SAVE_SAMPLE_DATA` | Saves tested step output to the database | `FlowOperationType.SAVE_SAMPLE_DATA` |

Sources: [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-129](), [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101]()

---

## Flow Canvas and Graph Conversion

The `FlowCanvas` component transforms the hierarchical `FlowVersion` into a flat list of nodes and edges for ReactFlow.

### Step Node States and Localization

Step nodes display status information based on the current flow version and run state. Labels are localized using `i18next` JSON files across supported locales (en, zh, fr, de, es, pt, ja, nl).

| Key | Description | Translation (EN) |
| :--- | :--- | :--- |
| `Tested` | Step has been tested successfully | "Tested" |
| `Testing...` | Step test is currently in progress | "Testing..." |
| `Failed` | Step execution or test failed | "Step failed" [packages/web/public/locales/en/translation.json:54-55]() |
| `Skipped` | Step is marked as skipped | "Skip" [packages/web/public/locales/en/translation.json:118-118]() |
| `Incomplete` | Step is missing required configuration | "Required" [packages/web/public/locales/en/translation.json:3-3]() |

Sources: [packages/web/public/locales/en/translation.json:3-55](), [packages/web/public/locales/zh/translation.json:3-135]()

---

## Step Configuration Forms

The right sidebar hosts the configuration forms for triggers and actions. These forms are dynamically generated based on the piece metadata retrieved via `pieceMetadataService` and app connections managed by `appConnectionService`.

### Configuration Lifecycle

1. **Selection**: User selects a step on the canvas, updating `selectedStep` in Zustand.
2. **Metadata Loading**: UI fetches piece metadata (properties, actions, triggers).
3. **Form Rendering**: Components render the input fields (Text, Dropdown, OAuth2, etc.).
4. **Validation**: Frontend validates inputs against the piece schema and connection status via `appConnectionService`.
5. **Auto-save**: Valid changes trigger `FlowOperationType.UPDATE_ACTION` or `UPDATE_TRIGGER` through `flowController`.

Sources: [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:35-120](), [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101]()

---

## Piece Selector

The `PieceSelector` component is the entry point for adding new functionality to a flow. It provides a searchable interface for all available pieces, filtered by categories and audience.

### Piece Discovery and Metadata

Pieces are synchronized from the registry and queried via service endpoints. The frontend fetches summaries to populate the selector.

| Function | Role | File |
| :--- | :--- | :--- |
| `upsert()` | Manages connection credentials for selected pieces | `app-connection-service.ts` |
| `create()` | Initializes new flow instances with versioning | `flow.service.ts` |
| `applyOperation()` | Applies individual step or flow mutation requests | `flow-version.service.ts` |

Sources: [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:35-119](), [packages/server/api/src/app/flows/flow/flow.service.ts:43-100](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-129]()

---

## Sample Data and Testing

Generating and viewing sample data is critical for building flows. The UI facilitates this through step-level testing and variable resolution.

### Sample Data Application Flow

1. **Trigger Test**: User triggers a test for a piece or webhook.
2. **Payload Capture**: Backend captures the incoming payload and updates the `FlowVersion`.
3. **Operation**: UI sends `FlowOperationType.SAVE_SAMPLE_DATA` to persist the result via `flowVersionService`.
4. **UI Update**: The captured data becomes available in the Data Selector for subsequent steps.

Sources: [packages/web/public/locales/en/translation.json:79-102](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:82-99]()

### Data Selector Interface

The Data Selector (Variable Picker) allows users to map outputs from previous steps to inputs of the current step.

- **Search**: Users can search for specific keys in the output of previous steps (`Search variables`).
- **Dynamic Values**: Values are wrapped in variable interpolation syntax for engine resolution.
- **Empty State**: Displayed as "No sample data yet — test this step first" when no data is available.

Sources: [packages/web/public/locales/en/translation.json:80-102]()

---

# Page: Dashboard and Navigation

# Dashboard and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



## Purpose and Scope

This document describes the dashboard interface and navigation system in Activepieces. It covers the tabbed dashboard pages (Flows, Runs, Connections, Tables), the routing architecture, data table component patterns, and permission-based UI rendering. The dashboard serves as the central hub for managing project resources and monitoring automation health.

---

## Navigation Architecture Overview

The Activepieces frontend uses React Router with a hierarchical URL structure. Navigation is project-scoped, meaning most routes are prefixed with a `:projectId` to ensure data isolation and correct context loading.

### Route Structure Hierarchy

```mermaid
graph TB
    Root["/""]
    
    subgraph "Authentication Routes"
        SignIn["/sign-in"]
        SignUp["/sign-up"]
    end
    
    subgraph "Project Routes (Scoped)"
        ProjectBase["/projects/:projectId"]
        Flows["/projects/:projectId/flows"]
        SingleFlow["/projects/:projectId/flows/:flowId"]
        Runs["/projects/:projectId/runs"]
        SingleRun["/projects/:projectId/runs/:runId"]
        Connections["/projects/:projectId/connections"]
        Tables["/projects/:projectId/tables"]
    end
    
    subgraph "Platform Administration"
        Platform["/platform"]
        PlatformProjects["/platform/projects"]
        PlatformUsers["/platform/users"]
    end
    
    Root --> ProjectBase
    Root --> Platform
    Root --> SignIn
    
    ProjectBase --> Flows
    ProjectBase --> Runs
    ProjectBase --> Connections
    ProjectBase --> Tables
    
    Flows --> SingleFlow
    Runs --> SingleRun
```

**Sources:**
- [packages/web/src/app/routes/project-routes.tsx:1-100]()
- [packages/web/src/app/routes/platform-routes.tsx:1-80]()

### Project-Based Routing System

All project-scoped routes follow the pattern `/projects/:projectId/<resource>`. The `ProjectDashboardLayout` component handles the core layout, while `ProjectChangedRedirector` ensures the page reloads if the project ID in the session changes relative to the URL.

**Sources:**
- [packages/web/src/app/components/project-layout/index.tsx:34-109]()

---

## Dashboard Pages and Data Patterns

The dashboard pages utilize a consistent `DataTable` pattern combined with TanStack Query for server state management.

### Flow Runs Page and Data Flow Architecture

The Runs page displays execution history. It uses `flowRunService.list` on the backend to fetch paginated results [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-127]().

**Key Components:**
- `RunsTable`: The primary container for the execution list [packages/web/src/features/flow-runs/components/runs-table/index.tsx:1-50]().
- `RunsStatusChart`: Provides a visual breakdown of run success/failure rates [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx:1-40]().
- `FailedStepDialog`: A modal that appears when a user clicks a failed run to see the specific error and step [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx:1-60]().

Below is the code entity mapping for the runs data fetch lifecycle, bridging the user interface action to backend service methods and database entities:

```mermaid
sequenceDiagram
    participant UI as "RunsTable"
    participant API as "flow-runs-api.ts"
    participant Backend as "flowRunService"
    participant DB as "FlowRunEntity"

    UI->>API: "list(projectId, cursor, filters)"
    API->>Backend: "list(params)"
    Backend->>DB: "queryBuilderForFlowRun()"
    DB-->>Backend: "SeekPage<FlowRun>"
    Backend-->>API: "SeekPage<FlowRun>"
    API-->>UI: "data.data[]"
```

**Sources:**
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-127]()
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts:1-40]()
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx:1-100]()

### Sidebar Navigation

The `ProjectDashboardSidebar` is the primary navigation hub. It dynamically renders items based on the current project context.

| Item | Label (Key) | Route |
|------|-------------|-------|
| Flows | `Flows` | `/projects/:projectId/flows` |
| Runs | `Runs` | `/projects/:projectId/runs` |
| Connections | `Connections` | `/projects/:projectId/connections` |
| Tables | `Tables` | `/projects/:projectId/tables` |

**Sources:**
- [packages/web/src/app/components/sidebar/dashboard/index.tsx:1-150]()
- [packages/web/public/locales/en/translation.json:3-3]()

---

## Technical Implementation Details

### Permission-Based UI Rendering

Activepieces uses a granular permission system to show or hide UI elements. The `ProjectDashboardLayoutHeaderTab` interface includes a `hasPermission` field to determine if a tab should be rendered for the current user role [packages/web/src/app/components/project-layout/index.tsx:25-32]().

### Internationalization (i18n)

Navigation labels and dashboard text are managed via `i18next`. Translation files are located in `packages/web/public/locales/`.

- **English**: [packages/web/public/locales/en/translation.json]()
- **French**: [packages/web/public/locales/fr/translation.json]()
- **Chinese**: [packages/web/public/locales/zh/translation.json]()
- **Spanish**: [packages/web/public/locales/es/translation.json]()

Common keys used in navigation:
- `Runs`: Used for the sidebar and page headers [packages/web/public/locales/en/translation.json:29-29]().
- `Step failed`: Used in the Runs table for error states [packages/web/public/locales/en/translation.json:54-54]().

**Sources:**
- [packages/web/public/locales/en/translation.json:1-200]()
- [packages/web/public/locales/fr/translation.json:1-100]()

### Webhook & Engine Integration

The dashboard provides status updates for live runs by communicating with the backend's `engine-controller`. The backend exposes endpoints for workers to report progress:
- `/run-progress`: Updates the overall run status via `engineRunCallbackService.updateRunProgress` [packages/server/api/src/app/workers/engine-controller.ts:74-80]().
- `/step-progress`: Updates individual step status in the UI via `engineRunCallbackService.updateStepProgress` [packages/server/api/src/app/workers/engine-controller.ts:82-88]().

```mermaid
graph TD
    EngineWorker["Worker Engine"] -->|"POST /run-progress"| EngineController["packages/server/api/src/app/workers/engine-controller.ts"]
    EngineWorker -->|"POST /step-progress"| EngineController
    EngineController -->|"updateRunProgress()"| RunCallbackService["engineRunCallbackService"]
    RunCallbackService -->|"Persists state"| RunDatabase["FlowRunEntity"]
```

**Sources:**
- [packages/server/api/src/app/workers/engine-controller.ts:74-88]()
- [packages/server/api/src/app/webhooks/webhook.service.ts:45-58]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/shared/src/lib/ee/agent/tool-skills.ts](packages/core/shared/src/lib/ee/agent/tool-skills.ts)
- [packages/core/shared/test/ee/agent-tool-phases.test.ts](packages/core/shared/test/ee/agent-tool-phases.test.ts)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/server/api/src/app/mcp/tools/solution-validation.ts](packages/server/api/src/app/mcp/tools/solution-validation.ts)
- [packages/server/api/src/assets/prompts/chat-system-prompt.md](packages/server/api/src/assets/prompts/chat-system-prompt.md)
- [packages/server/api/src/assets/prompts/guides/ai.md](packages/server/api/src/assets/prompts/guides/ai.md)
- [packages/server/api/src/assets/prompts/guides/build_flow.md](packages/server/api/src/assets/prompts/guides/build_flow.md)
- [packages/server/api/src/assets/prompts/guides/control_flow.md](packages/server/api/src/assets/prompts/guides/control_flow.md)
- [packages/server/api/src/assets/prompts/guides/error_handling.md](packages/server/api/src/assets/prompts/guides/error_handling.md)
- [packages/server/api/src/assets/prompts/guides/state.md](packages/server/api/src/assets/prompts/guides/state.md)
- [packages/server/api/src/assets/prompts/guides/tables.md](packages/server/api/src/assets/prompts/guides/tables.md)
- [packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts](packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx](packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx](packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx](packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx)
- [packages/web/src/features/chat/lib/chat-store.ts](packages/web/src/features/chat/lib/chat-store.ts)
- [packages/web/src/features/chat/lib/chat-types.ts](packages/web/src/features/chat/lib/chat-types.ts)
- [packages/web/src/features/chat/lib/chat-utils.ts](packages/web/src/features/chat/lib/chat-utils.ts)
- [packages/web/src/features/chat/lib/use-chat.ts](packages/web/src/features/chat/lib/use-chat.ts)

</details>



This page documents the state management architecture in the Activepieces frontend, focusing on the Flow Builder UI and application-wide data synchronization. It covers the **BuilderState** Zustand store, URL-based filter state, React Query for server state management, optimistic updates, and operation listeners for coordinating UI changes.

---

## State Architecture Overview

The frontend partitions state into distinct layers to manage complexity across the application:

| State Layer | Technology | Scope | Examples |
|-------------|-----------|-------|----------|
| **Builder State** | Zustand | Flow builder session state | Selected step, flow version, run data, UI sidebar state [packages/web/src/app/builder/builder-hooks.ts:1-72]() |
| **URL Filter State** | React Router / Search Params | URL routing and search queries | Dashboard search filters, table pagination, active views |
| **Server State** | React Query | Cached server data with automatic revalidation | Pieces list, flow versions, platform config [packages/web/src/features/pieces/lib/pieces-hooks.ts:82-88]() |
| **Form State** | React Hook Form | Step configuration forms | Input values, validation errors [packages/web/src/app/builder/builder-hooks.ts:1-72]() |

Sources: [packages/web/src/app/builder/builder-state-provider.tsx:1-40](), [packages/web/src/app/builder/builder-hooks.ts:1-72]()

---

## BuilderState Zustand Store

### Store Structure

The `BuilderState` is created using Zustand's factory pattern and provides a global store scoped to the flow editing session. It is initialized via `BuilderStateProvider` and consumed throughout builder sub-components using context hooks.

Title: Builder State Architecture
```mermaid
graph TB
    BuilderStateProvider["BuilderStateProvider"]
    createBuilderStore["createBuilderStore()"]
    BuilderStateContext["BuilderStateContext"]
    useBuilderStateContext["useBuilderStateContext()"]
    Components["Flow Builder Components"]
    
    BuilderStateProvider -->|"creates once"| createBuilderStore
    createBuilderStore -->|"store instance"| BuilderStateContext
    Components -->|"read/update state"| useBuilderStateContext
    useBuilderStateContext -->|"subscribes to"| BuilderStateContext
```

Sources: [packages/web/src/app/builder/builder-state-provider.tsx:1-40](), [packages/web/src/app/builder/builder-hooks.ts:65-72]()

### Core State Properties and Persistence

The store holds the populated flow object, current draft version, saving flags, and UI panels. When modifications occur, changes are dispatched to the backend `flowVersionService` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-127]().

Sources: [packages/web/src/app/builder/builder-hooks.ts:1-72](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-127]()

---

## URL-Based Filter State

Activepieces utilizes URL search parameters across list views (such as flows, runs, and connections) to maintain filter criteria, pagination offsets, and sorting configurations. 

- Search parameters synchronize directly with routing state, ensuring that views are shareable, bookmarkable, and persist across browser reloads.
- Parameter changes update the query string instantly without causing full-page reloads, prompting React Query hooks to automatically refetch matching data slices.

Sources: [packages/web/src/app/builder/builder-hooks.ts:1-72]()

---

## Server State with React Query

React Query manages all asynchronous server interactions, providing background refetching, deduplication, and cache invalidation. 

### Query Keys and Metadata Caching

Hierarchical query keys organize the cache. Piece metadata, for instance, utilizes an extended stale time to prevent redundant network requests when opening the piece selector.

| Query Type | Stale Time | Purpose |
|------------|-----------|---------|
| Pieces list | `Infinity` | Available action/trigger pieces [packages/web/src/features/pieces/lib/pieces-hooks.ts:82-88]() |
| Flow runs | `0` | Execution history and step outputs |
| Flow definition | `0` | Current draft or locked version |

Sources: [packages/web/src/features/pieces/lib/pieces-hooks.ts:82-88](), [packages/server/api/src/app/flows/flow/flow.controller.ts:130-143]()

---

## Optimistic Updates via applyOperation

The `applyOperation` method handles mutations to flow structures. It computes changes locally within the Zustand store for immediate UI responsiveness before transmitting a `FlowOperationRequest` to the backend `flowController` and `flowVersionService`.

Title: Optimistic Update Flow
```mermaid
sequenceDiagram
    participant UI as "UserAction"
    participant State as "BuilderState.applyOperation()"
    participant Operations as "flowOperations.apply()"
    participant API as "flowController.post()"
    participant FVService as "flowVersionService.ts"
    
    UI->>State: "applyOperation(operation)"
    State->>Operations: "Calculate new version locally"
    State->>State: "Set saving=true"
    State->>API: "POST FlowOperationRequest"
    API->>FVService: "applyOperation()"
    FVService->>FVService: "Save to FlowVersionEntity"
    FVService-->>API: "MutatedFlowVersion"
    API-->>State: "Success Response"
    State->>State: "Set saving=false"
```

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:59-128](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:40-127](), [packages/web/src/app/builder/builder-hooks.ts:1-72]()

---

## Operation Listeners

Operation listeners allow disparate UI components (such as the visual canvas and telemetry trackers) to react to flow structure alterations without tightly coupling to the core store logic. 

When `applyOperation` executes, all registered listeners receive the mutated flow version and the applied operation before network synchronization completes.

Sources: [packages/web/src/app/builder/builder-hooks.ts:1-72]()

---

## Summary of State Flow

Title: Global State and Persistence Flow
```mermaid
graph LR
    subgraph "Frontend"
        ZS["BuilderState"]
        RQ["React Query"]
        HF["Hook Form"]
    end

    subgraph "Backend"
        FC["flowController.ts"]
        FS["flowService.ts"]
        FVS["flowVersionService.ts"]
    end

    subgraph "Database"
        DB["PostgreSQL"]
    end

    HF -->|"debounced update"| ZS
    ZS -->|"FlowOperationRequest"| FC
    FC -->|"applyOperation"| FVS
    FVS -->|"save()"| DB
    RQ -->|"fetch"| FC
    FC -->|"query"| FS
```

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:1-170](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:1-192](), [packages/web/src/app/builder/builder-hooks.ts:1-72]()

---

# Page: Run Details and Debugging UI

# Run Details and Debugging UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



This leaf page documents the user interface components and backend services responsible for flow run visualization, step status overlays on the canvas, input/output inspection, loop iteration navigation, the run history sidebar (`RunsTable`), and test mode feedback loops.

---

## Run State Management in `BuilderState`

The frontend flow builder relies on the `BuilderState` Zustand store to manage the currently viewed execution context (`FlowRun`) and its related debugging parameters. 

When a user selects a run from the history sidebar, `BuilderState` initializes run-specific view properties, mapping loop indexes via `flowRunUtils` and identifying the final executed or failed step to automatically select it on the canvas.

```mermaid
sequenceDiagram
    participant UI as "RunsTable / History UI"
    participant BS as "BuilderState"
    participant FRU as "flowRunUtils"
    participant API as "flow-runs-api.ts"

    UI->>BS: "setRun(run, flowVersion)"
    BS->>FRU: "findLoopsState(flowVersion, run)"
    FRU-->>BS: "loopsIndexes"
    BS->>FRU: "findLastStepWithStatus(run.status, run.steps)"
    FRU-->>BS: "lastStepWithStatus"
    BS->>BS: "determineInitiallySelectedStep(lastStepWithStatus)"
    BS->>BS: "Update state (run, loopsIndexes, selectedStep, readonly=true)"
```

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3-3()`, `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:115-142()`

---

## Run Visualization on Canvas

When a `FlowRun` is loaded into the builder canvas, each step node renders an `ApStepNodeStatus` component that overlays execution status indicators (succeeded, failed, paused, or running) directly onto the XYFlow canvas nodes.

### Step Output Extraction Architecture

```mermaid
graph TD
    Canvas["FlowCanvas"] --> StepNode["ApStepCanvasNode"]
    StepNode --> StatusOverlay["ApStepNodeStatus"]
    StatusOverlay --> BS["BuilderState"]
    BS --> FRU["flowRunUtils"]
    FRU --> Extract["flowRunUtils.extractStepOutput()"]
    Extract --> Direct["Check run.steps[stepName]"]
    Direct -->|Found| Return["Return StepOutput"]
    Direct -->|Not Found| LoopCheck["Traverse parent LoopOnItemsAction steps"]
    LoopCheck --> Iteration["Lookup iteration via loopsIndexes"]
    Iteration --> Return
```

The `flowRunUtils.extractStepOutput()` utility resolves step outputs across nested execution contexts, ensuring loop iterations correctly surface their isolated step inputs and outputs.

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3-3()`, `packages/web/src/features/flow-runs/components/runs-table/index.tsx:1-50()`

---

## Step Input/Output Display

The `FlowStepInputOutput` panel inspects the execution payload of any selected step across a tabbed layout:
1. **Input Tab**: Displays formatted JSON inputs passed into the step.
2. **Output Tab**: Shows the `StepOutput` result or the captured error object if execution failed.
3. **Timeline Tab**: Visualizes sequential reasoning steps and multi-turn payloads for AI agent executions.

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3-3()`

---

## Loop Iteration Navigation

When inspecting a run containing loop blocks (`LoopOnItemsAction`), users can switch between iterations via navigation controls managed by `BuilderState.loopsIndexes`:

- `loopsIndexes: Record<string, number>` tracks the active index for each loop step identifier.
- Initial loop states are computed by `flowRunUtils.findLoopsState()`, defaulting index `0` or jumping directly to the failing iteration if an error occurred inside the loop block.

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3-3()`

---

## Run History Sidebar and Dashboard (`RunsTable`)

Past executions are surfaced via the `RunsTable` component (`packages/web/src/features/flow-runs/components/runs-table/index.tsx`), which interfaces with TanStack Query and `flowRunsApi` to implement paginated listing, status filters, tags, and date ranges.

### Backend Pagination and Filtering

The backend `flowRunService(log).list` function handles querying `FlowRunEntity` records with cursor-based pagination and flexible filter predicates:

```typescript
// packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-127
async list(params: ListParams): Promise<SeekPage<FlowRun>> {
    const decodedCursor = paginationHelper.decodeCursor(params.cursor)
    const paginator = buildPaginator<FlowRun>({ ... })
    // Applies filters for projectId, flowId, status, tags, and failedStepName
}
```

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-127()`, `packages/web/src/features/flow-runs/components/runs-table/index.tsx:105-151()`

---

## Data Flow and Backend API Endpoints for Debugging

Run details are fetched via REST endpoints defined in `flowRunController` and processed by `flowRunService`.

```mermaid
graph LR
    subgraph "Frontend Space"
        RT["RunsTable Component"]
        FB["Flow Builder UI"]
        API["flow-runs-api.ts"]
    end

    subgraph "Backend Space"
        RC["flowRunController"]
        FRS["flowRunService"]
        DB[("FlowRunEntity / PostgreSQL")]
        FS["fileService"]
        S3[("S3 / File Storage")]
    end

    RT -->|Select Run| FB
    FB -->|GET /v1/flow-runs/:id| API
    API --> RC
    RC --> FRS
    FRS --> DB
    FRS --> FS
    FS --> S3
```

- **Run Retrieval**: `GET /v1/flow-runs/:id` calls `flowRunService(log).getOnePopulatedOrThrow` (`packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:45-57`), which fetches entity data and resolved log payloads from `fileService`.
- **Retry Operations**: `POST /v1/flow-runs/:id/retry` and `/v1/flow-runs/retry` (bulk) execute `flowRunService(log).retry` or `bulkRetry` using strategies like `FlowRetryStrategy.FROM_FAILED_STEP` or `FlowRetryStrategy.ON_LATEST_VERSION` (`packages/server/api/src/app/flows/flow-run/flow-run-service.ts:128-142()`, `packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:59-105()`).

Sources: `packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:17-120()`, `packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-142()`

---

## Test Mode Feedback and Engine Callbacks

When testing flows from the builder, the execution engine streams real-time updates back to the API server via `engine-controller.ts`:

- **Step Progress**: Reported via `POST /step-progress` invoking `engineRunCallbackService(request.log).updateStepProgress` (`packages/server/api/src/app/workers/engine-controller.ts:82-88`).
- **Run Progress**: Reported via `POST /run-progress` invoking `updateRunProgress` (`packages/server/api/src/app/workers/engine-controller.ts:74-80`).
- **Log Uploads**: Final step and console logs are pushed via `POST /run-logs` handled by `engineRunCallbackService(request.log).uploadRunLog` (`packages/server/api/src/app/workers/engine-controller.ts:90-96`).

Sources: `packages/server/api/src/app/workers/engine-controller.ts:74-96()`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin-pr-merger.yml](.github/workflows/crowdin-pr-merger.yml)
- [.github/workflows/e2e-tests-checkly.yml](.github/workflows/e2e-tests-checkly.yml)
- [.github/workflows/generate-translations.yml](.github/workflows/generate-translations.yml)
- [.github/workflows/release-pieces.yml](.github/workflows/release-pieces.yml)
- [.github/workflows/reusable-finalize-translations-pr.yml](.github/workflows/reusable-finalize-translations-pr.yml)
- [.github/workflows/reusable-generate-translations-shard.yml](.github/workflows/reusable-generate-translations-shard.yml)
- [.github/workflows/validate-publishable-packages.yml](.github/workflows/validate-publishable-packages.yml)
- [.npmrc](.npmrc)
- [packages/pieces/community/deepseek/src/i18n/zh.json](packages/pieces/community/deepseek/src/i18n/zh.json)
- [packages/pieces/community/devin/src/i18n/zh.json](packages/pieces/community/devin/src/i18n/zh.json)
- [packages/pieces/community/dimo/src/i18n/zh.json](packages/pieces/community/dimo/src/i18n/zh.json)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/pieces/community/discord/src/i18n/zh.json](packages/pieces/community/discord/src/i18n/zh.json)
- [packages/pieces/community/figma/package.json](packages/pieces/community/figma/package.json)
- [packages/pieces/community/figma/src/i18n/translation.json](packages/pieces/community/figma/src/i18n/translation.json)
- [packages/pieces/community/figma/src/index.ts](packages/pieces/community/figma/src/index.ts)
- [packages/pieces/community/figma/src/lib/actions/comment-reactions.ts](packages/pieces/community/figma/src/lib/actions/comment-reactions.ts)
- [packages/pieces/community/figma/src/lib/actions/delete-comment.ts](packages/pieces/community/figma/src/lib/actions/delete-comment.ts)
- [packages/pieces/community/figma/src/lib/actions/export-node-images.ts](packages/pieces/community/figma/src/lib/actions/export-node-images.ts)
- [packages/pieces/community/figma/src/lib/actions/get-comments.ts](packages/pieces/community/figma/src/lib/actions/get-comments.ts)
- [packages/pieces/community/figma/src/lib/actions/get-current-user.ts](packages/pieces/community/figma/src/lib/actions/get-current-user.ts)
- [packages/pieces/community/figma/src/lib/auth.ts](packages/pieces/community/figma/src/lib/auth.ts)
- [packages/pieces/community/slack/src/i18n/de.json](packages/pieces/community/slack/src/i18n/de.json)
- [packages/pieces/community/slack/src/i18n/es.json](packages/pieces/community/slack/src/i18n/es.json)
- [packages/pieces/community/slack/src/i18n/fr.json](packages/pieces/community/slack/src/i18n/fr.json)
- [packages/pieces/community/slack/src/i18n/ja.json](packages/pieces/community/slack/src/i18n/ja.json)
- [packages/pieces/community/slack/src/i18n/nl.json](packages/pieces/community/slack/src/i18n/nl.json)
- [packages/pieces/community/slack/src/i18n/pt.json](packages/pieces/community/slack/src/i18n/pt.json)
- [packages/pieces/community/slack/src/i18n/ru.json](packages/pieces/community/slack/src/i18n/ru.json)
- [packages/pieces/community/slack/src/i18n/zh.json](packages/pieces/community/slack/src/i18n/zh.json)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [tools/scripts/pieces/check-pieces-heap.ts](tools/scripts/pieces/check-pieces-heap.ts)
- [tools/scripts/pieces/find-changed-pieces.ts](tools/scripts/pieces/find-changed-pieces.ts)
- [tools/scripts/pieces/heap-check-child.mjs](tools/scripts/pieces/heap-check-child.mjs)
- [tools/scripts/pieces/publish-piece.ts](tools/scripts/pieces/publish-piece.ts)
- [tools/scripts/pieces/publish-pieces-to-npm.ts](tools/scripts/pieces/publish-pieces-to-npm.ts)
- [tools/scripts/pieces/update-pieces-metadata.ts](tools/scripts/pieces/update-pieces-metadata.ts)
- [tools/scripts/utils/package-pre-publish-checks.ts](tools/scripts/utils/package-pre-publish-checks.ts)
- [tools/scripts/utils/piece-script-utils.ts](tools/scripts/utils/piece-script-utils.ts)
- [tools/scripts/validate-publishable-packages.ts](tools/scripts/validate-publishable-packages.ts)

</details>



This page documents the internationalization (i18n) system in Activepieces, covering how translations are structured, managed through Crowdin, and integrated into both the core platform and individual pieces. The system leverages `i18next` to provide a localized experience across 17+ languages.

---

## Architecture and Integration

Activepieces utilizes a decentralized translation architecture. The core UI translations reside within the frontend packages, while each piece in the ecosystem manages its own translation strings to maintain modularity.

### System Overview

```mermaid
graph TD
    subgraph "Translation Sources"
        Crowdin["Crowdin Localization Platform"]
        LocalJSON["Local translation.json files"]
    end

    subgraph "Frontend Layer (packages/web)"
        I18nInit["i18next Initialization"]
        LocaleLoader["Locale Loader"]
        UIComponents["React Components (useTranslation)"]
    end

    subgraph "Piece Layer (packages/pieces)"
        PieceMetadata["Piece Metadata Service"]
        PieceI18n["Piece-specific translation.json"]
    end

    Crowdin -- "PR Sync" --> LocalJSON
    LocalJSON --> LocaleLoader
    LocaleLoader --> I18nInit
    I18nInit --> UIComponents
    
    PieceI18n --> PieceMetadata
    PieceMetadata --> UIComponents

    style Crowdin fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I18nInit fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources:
- [packages/web/public/locales/en/translation.json:1-10]()
- [tools/scripts/utils/piece-script-utils.ts:190-190]()

---

## Translation File Structure

Translations are stored in JSON files named `translation.json`. The platform supports standard key-value pairs, variable interpolation, and ICU MessageFormat for complex pluralization.

### Core UI Translations
Core translations are organized by locale code in `packages/web/public/locales/`.

| Locale | File Path | Key Count (Approx) |
| :--- | :--- | :--- |
| **English (Base)** | `packages/web/public/locales/en/translation.json` | 2800+ |
| **Simplified Chinese** | `packages/web/public/locales/zh/translation.json` | 2800+ |
| **Traditional Chinese** | `packages/web/public/locales/zh-TW/translation.json` | 2800+ |
| **Spanish** | `packages/web/public/locales/es/translation.json` | 2800+ |
| **French** | `packages/web/public/locales/fr/translation.json` | 2800+ |
| **Portuguese** | `packages/web/public/locales/pt/translation.json` | 2800+ |
| **German** | `packages/web/public/locales/de/translation.json` | 2800+ |
| **Dutch** | `packages/web/public/locales/nl/translation.json` | 2800+ |
| **Japanese** | `packages/web/public/locales/ja/translation.json` | 2800+ |

Sources:
- [packages/web/public/locales/en/translation.json:1-127]()
- [packages/web/public/locales/zh/translation.json:1-127]()
- [packages/web/public/locales/es/translation.json:1-120]()
- [packages/web/public/locales/pt/translation.json:1-120]()
- [packages/web/public/locales/de/translation.json:1-115]()
- [packages/web/public/locales/nl/translation.json:1-120]()
- [packages/web/public/locales/ja/translation.json:1-120]()

### Piece-Specific Translations
Pieces manage their own translations within their respective source directories. Pieces like **Discord**, **DeepSeek**, **DIMO**, and **Devin** include locale-specific files (e.g., `zh.json`) to support localized property labels, actions, and descriptions.

| Piece | Translation File Path |
| :--- | :--- |
| **Discord** | `packages/pieces/community/discord/src/i18n/zh.json` |
| **DeepSeek** | `packages/pieces/community/deepseek/src/i18n/zh.json` |
| **DIMO** | `packages/pieces/community/dimo/src/i18n/zh.json` |
| **Devin** | `packages/pieces/community/devin/src/i18n/zh.json` |
| **Slack** | `packages/pieces/community/slack/src/i18n/zh.json` |

Sources:
- [packages/pieces/community/discord/src/i18n/zh.json:1-20]()
- [packages/pieces/community/deepseek/src/i18n/zh.json:1-15]()
- [packages/pieces/community/dimo/src/i18n/zh.json:1-20]()
- [packages/pieces/community/devin/src/i18n/zh.json:1-10]()
- [packages/pieces/community/slack/src/i18n/zh.json:1-20]()

---

## Key Structures and Patterns

### Variable Interpolation
Strings often contain placeholders wrapped in curly braces for dynamic data insertion.

```json
{
  "Response from {pieceDisplayName}": "来自 {pieceDisplayName} 的回应",
  "Replace {name}": "更換 {name}"
}
```

Sources:
- [packages/web/public/locales/en/translation.json:49-49]()
- [packages/web/public/locales/zh/translation.json:38-38]()

### Pluralization (ICU Format)
The system uses ICU MessageFormat to handle plural rules across different languages.

```json
{
  "usedInStepsCount": "{count, plural, =1 {Used in 1 step} other {Used in # steps}}",
  "itemCount": "{count, plural, =1 {1 item} other {# items}}"
}
```

Sources:
- [packages/web/public/locales/en/translation.json:34-34]()
- [packages/web/public/locales/en/translation.json:72-72]()

---

## Translation Workflow with Crowdin

Activepieces uses Crowdin to manage community-driven translations. The workflow is automated via GitHub Actions to ensure synchronization between the codebase and the translation platform.

### Workflow Automation

```mermaid
graph LR
    subgraph "GitHub Actions"
        PushTrigger["Push to main"]
        GenTrans["generate-translations.yml"]
        CrowdinSync["Crowdin Sync Action"]
        PRMerger["crowdin-pr-merger.yml"]
    end

    PushTrigger --> GenTrans
    GenTrans --> CrowdinSync
    CrowdinSync -- "Upload Sources" --> CrowdinUI["Crowdin UI"]
    CrowdinUI -- "Download Translations" --> CrowdinSync
    CrowdinSync -- "Create PR" --> PRMerger
    PRMerger -- "Auto-merge" --> MainBranch["main branch"]

    style CrowdinUI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources:
- [.github/workflows/generate-translations.yml:1-10]()
- [.github/workflows/crowdin-pr-merger.yml:1-10]()

### Piece Release and Metadata Update
When pieces are updated, the `Release-Pieces` workflow triggers. It identifies changed pieces using `find-changed-pieces.ts` and updates their metadata (including i18n bundles) via `update-pieces-metadata.ts`.

```mermaid
sequenceDiagram
    participant GH as GitHub Action release-pieces.yml
    participant FCP as find-changed-pieces.ts
    participant UPM as update-pieces-metadata.ts
    participant API as AP Cloud API

    GH->>FCP: Execute script
    FCP-->>GH: Return TURBO_FILTER and CHANGED_DIRS
    GH->>UPM: Run with CHANGED_PIECES env
    UPM->>API: Push updated metadata including translations
```

Sources:
- [.github/workflows/release-pieces.yml:52-60]()
- [.github/workflows/release-pieces.yml:88-94]()
- [tools/scripts/pieces/find-changed-pieces.ts:1-10]()
- [tools/scripts/pieces/update-pieces-metadata.ts:1-10]()

---

## Technical Implementation Details

### Loading Pieces with i18n
The piece utility script `piece-script-utils.ts` handles the initialization of internationalization during the build or release phase.

```typescript
// tools/scripts/utils/piece-script-utils.ts
// initializeI18n is used to load piece-specific translation files
const i18n = await pieceTranslation.initializeI18n(folderPath);
```

Sources:
- [tools/scripts/utils/piece-script-utils.ts:190-190]()

### Validation and Publishing
Before publishing to NPM or updating metadata, pieces undergo validation checks. The `publish-pieces-to-npm.ts` script ensures that only built and validated pieces are released.

Sources:
- [tools/scripts/pieces/publish-pieces-to-npm.ts:1-20]()
- [.github/workflows/release-pieces.yml:78-83]()

### Language Switching Logic
The frontend identifies the user's preferred language via browser settings or platform configuration and loads the corresponding `translation.json` from the `public/locales` directory. If a translation key is missing in the target language, it falls back to the base English (`en`) string.

Sources:
- [packages/web/public/locales/en/translation.json:1-10]()
- [packages/web/public/locales/zh/translation.json:1-10]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)

</details>



This page provides an overview of the Fastify-based API server backend in Activepieces, detailing its middleware stack, module organization, edition-based feature loading, and the core subsystems that power the platform.

The backend is built as a modular Fastify application (`server-api`) designed for scalability, multi-tenancy, and secure execution. It leverages TypeORM for multi-database support, integrates with BullMQ via Redis for asynchronous queuing, and implements a strict middleware stack for authentication, authorization, and role-based access control (RBAC).

---

## System Architecture & Middleware Stack

The API server initialization routine in `packages/server/api/src/app/app.ts` configures global plugins, Fastify hooks, and routes. Incoming HTTP requests pass through a security and validation pipeline before reaching domain modules. Authentication is handled by `authenticationMiddleware` (`packages/server/api/src/app/core/security/v2/authn/authentication-middleware.ts`), followed by authorization checks (`authorizationMiddleware` and `rbacMiddleware`) which enforce project and platform permissions.

Diagram: Middleware and Security Request Pipeline
```mermaid
graph TD
    Request["Incoming HTTP Request"] --> FastifyInstance["Fastify Instance app.ts"]
    FastifyInstance --> Authn["authenticationMiddleware"]
    Authn --> Authz["authorizationMiddleware"]
    Authz --> Rbac["rbacMiddleware"]
    Rbac --> ModuleRouter["Domain Controller / Module Route Handler"]

    subgraph "Code Entities"
        FastifyInstance -->|"initializes"| App["app.ts:1-649"]
        Authn -->|"verifies token"| AuthnMiddleware["authentication-middleware.ts"]
        Rbac -->|"enforces roles"| RbacMiddleware["rbac-middleware.ts"]
    end
```

**Sources:**
*   [packages/server/api/src/app/app.ts:1-648]()
*   [packages/server/api/src/app/core/security/v2/authn/authentication-middleware.ts:1-19]()
*   [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts:1-40]()

---

## Module Organization and Edition-Based Loading

Activepieces supports multiple deployment editions (`ApEdition.COMMUNITY`, `ApEdition.CLOUD`, and `ApEdition.ENTERPRISE`). The server dynamically loads enterprise modules, billing providers, and administrative controllers based on environment flags and the active license key. Core modules (`flowModule`, `projectModule`, `fileModule`) are always loaded, while enterprise extensions are conditionally registered during server startup in `app.ts`.

Diagram: Module Organization and Edition Loading
```mermaid
graph LR
    Startup["server.ts"] --> App["app.ts: setupApp"]
    App --> Edition{"system.getEdition()"}
    
    Edition -->|"COMMUNITY"| CE["Community Modules<br/>flowModule, webhookModule"]
    Edition -->|"CLOUD"| Cloud["Cloud Modules<br/>platformPlanModule, autumnBillingProvider"]
    Edition -->|"ENTERPRISE"| EE["Enterprise Modules<br/>auditEventModule, gitRepoModule, scimModule"]

    subgraph "Code Entities"
        App -->|"calls"| ServerUtils["server-utils"]
        Cloud -->|"imports"| Autumn["autumn-billing.ts:1-120"]
        EE -->|"imports"| GitSync["git-sync.module.ts:1-45"]
    end
```

**Sources:**
*   [packages/server/api/src/app/app.ts:1-85]()
*   [packages/server/api/src/app/server.ts:1-60]()
*   [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts:1-50]()

---

## Subsystem Overviews

The backend functionality is divided into several major subsystems, detailed in their respective child pages:

### 4.1. Database Layer and Migrations
Activepieces uses TypeORM with support for PostgreSQL, SQLite, and PGLite. Entities are centralized in `database-connection.ts`, while migrations are split between common schema updates and engine-specific syntax adjustments. A background migration runner ensures smooth schema evolution.
For details, see [Database Layer and Migrations](#4.1).

**Sources:**
*   [packages/server/api/src/app/database/database-connection.ts:1-218]()
*   [packages/server/api/src/app/database/postgres-connection.ts:1-70]()
*   [packages/server/api/src/app/database/sqlite-connection.ts:1-80]()

### 4.2. Flow Management API
Flows and versions are managed via `flowService` and `flowVersionService`. Modifications follow a strict operation system (`FlowOperationType`), ensuring version locking, atomic updates, and consistent import/export behavior.
For details, see [Flow Management API](#4.2).

**Sources:**
*   [packages/server/api/src/app/flows/flow/flow.entity.ts:1-50]()

### 4.3. Billing and Quota System
Enterprise and Cloud editions manage entitlements and limits via the `PlatformPlan` entity and `billingProvider` abstraction (such as the Autumn billing provider). Credit gating (`CreditCheckSpeed`) and usage metrics enforce project limits.
For details, see [Billing and Quota System](#4.3).

**Sources:**
*   [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts:1-40]()
*   [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts:1-60]()

### 4.4. Webhook Handling
The webhook module ingests incoming requests from external services, handling both synchronous and asynchronous modes, payload offloading, handshake verification, and triggering downstream flow runs through `engineResponseWatcher`.
For details, see [Webhook Handling](#4.4).

**Sources:**
*   [packages/server/api/src/app/app.ts:90-95]()

### 4.5. Platform Administration
Multi-tenancy and platform-level administration are powered by `platformService` and `projectService`, managing user invitations, project creation, SSO/SAML configurations, audit logs, and global connections.
For details, see [Platform Administration](#4.5).

**Sources:**
*   [packages/server/api/src/app/platform/platform.service.ts:1-120]()
*   [packages/server/api/src/app/project/project-service.ts:1-100]()

### 4.6. Tables and Built-in Database
The Tables feature provides relational data storage (`TableEntity`, `FieldEntity`, `RecordEntity`, `CellEntity`) with built-in CRUD operations, CSV imports, and `TableWebhookEntity` triggers that seamlessly invoke automated flows.
For details, see [Tables and Built-in Database](#4.6).

**Sources:**
*   [packages/server/api/src/app/database/database-connection.ts:55-65]()

### 4.7. File Storage and Sample Data
Binary payloads, step logs, and sample data are managed through a storage service abstraction supporting local disks and S3-compatible storage via `s3Helper`, secured by temporary access tokens.
For details, see [File Storage and Sample Data](#4.7).

**Sources:**
*   [packages/server/api/src/app/file/file.entity.ts:1-40]()

### 4.8. System Configuration and Feature Flags
System behavior is governed by `AP_*` environment properties validated through `system-validator`. The `flagService` coordinates runtime flags, enterprise feature hooks, and anti-abuse mechanisms like ZeroBounce during user sign-ups.
For details, see [System Configuration and Feature Flags](#4.8).

**Sources:**
*   [packages/server/api/src/app/authentication/authentication.service.ts:20-35]()
*   [packages/server/api/src/app/flags/flag.service.ts:1-40]()

---

# Page: Database Layer and Migrations

# Database Layer and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/data-storage-observability/database.md](brain/knowledge/data-storage-observability/database.md)
- [brain/knowledge/pieces-engine/pieces.md](brain/knowledge/pieces-engine/pieces.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/handbook/engineering/playbooks/database-migration.mdx](docs/handbook/engineering/playbooks/database-migration.mdx)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/background-migration-runner.ts](packages/server/api/src/app/database/background-migration-runner.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration-helpers.ts](packages/server/api/src/app/database/migration-helpers.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts](packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/rollback-migrations.ts](packages/server/api/src/app/database/rollback-migrations.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/alerts/alerts-service.ts](packages/server/api/src/app/ee/alerts/alerts-service.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-service.ts](packages/server/api/src/app/ee/helper/email/email-service.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts](packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/helper/system-jobs/common.ts](packages/server/api/src/app/helper/system-jobs/common.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts](packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job.ts](packages/server/api/src/app/helper/system-jobs/system-job.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts)
- [packages/server/api/src/app/pieces/metadata/piece-translation-service.ts](packages/server/api/src/app/pieces/metadata/piece-translation-service.ts)
- [packages/server/api/src/app/pieces/piece-sync-service.ts](packages/server/api/src/app/pieces/piece-sync-service.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/src/assets/emails/footer.html](packages/server/api/src/assets/emails/footer.html)
- [packages/server/api/src/assets/emails/invitation-email.html](packages/server/api/src/assets/emails/invitation-email.html)
- [packages/server/api/src/assets/emails/issue-created.html](packages/server/api/src/assets/emails/issue-created.html)
- [packages/server/api/src/assets/emails/reset-password.html](packages/server/api/src/assets/emails/reset-password.html)
- [packages/server/api/src/assets/emails/verify-email.html](packages/server/api/src/assets/emails/verify-email.html)
- [packages/server/api/src/rollback.ts](packages/server/api/src/rollback.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/database/background-migration-runner.test.ts](packages/server/api/test/integration/ce/database/background-migration-runner.test.ts)
- [packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts](packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts)
- [packages/server/api/test/integration/ce/database/rollback.test.ts](packages/server/api/test/integration/ce/database/rollback.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts](packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-translation.test.ts](packages/server/api/test/integration/ce/pieces/piece-translation.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/database/rollback-migrations.test.ts](packages/server/api/test/unit/app/database/rollback-migrations.test.ts)
- [packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts](packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/src/features/pieces/api/pieces-api.ts](packages/web/src/features/pieces/api/pieces-api.ts)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)

</details>



This document describes the database architecture, entity model, and migration strategy used in Activepieces. It covers TypeORM configuration, multi-database support (PostgreSQL, PGLite, and SQLite), entity definitions, and the two-tier migration system that handles both common and database-specific schema changes.

---

## Purpose and Scope

The database layer serves as the persistence foundation for all Activepieces data, including:

- **Platform configuration and branding** (`PlatformEntity`) [packages/server/api/src/app/database/database-connection.ts:96]().
- **Billing and feature flags** (`PlatformPlanEntity`) [packages/server/api/src/app/database/database-connection.ts:135]().
- **Flow definitions and versions** (`FlowEntity`, `FlowVersionEntity`) [packages/server/api/src/app/database/database-connection.ts:85-86]().
- **Execution history** (`FlowRunEntity`) [packages/server/api/src/app/database/database-connection.ts:87]().
- **User and project management** (`UserEntity`, `ProjectEntity`) [packages/server/api/src/app/database/database-connection.ts:88,90]().
- **Integration credentials** (`AppConnectionEntity`) [packages/server/api/src/app/database/database-connection.ts:91]().

The migration system ensures database schema evolution across deployments while supporting multiple database types and edition-specific features.

Sources: [packages/server/api/src/app/database/database-connection.ts:80-140]()

---

## Database Architecture

### Supported Database Types

Activepieces supports multiple database backends through TypeORM, with the active database determined by the `AP_DB_TYPE` environment variable [packages/server/api/src/app/database/database-connection.ts:73-77]():

| Database Type | Support Status | Use Case | Configuration |
|---------------|----------------|----------|---------------|
| **PostgreSQL** | Primary/Production | Cloud, Enterprise, Self-hosted | `DB_TYPE=POSTGRES` [packages/server/api/src/app/database/database-connection.ts:73](). |
| **PGLite** | Embedded | Community Edition, Development | `DB_TYPE=PGLITE` [packages/server/api/src/app/database/database-connection.ts:74](). |
| **SQLite** | Deprecated | Legacy migrations only | Legacy support [packages/server/api/src/app/database/sqlite-connection.ts:7](). |

Sources: [packages/server/api/src/app/database/database-connection.ts:73-77](), [packages/server/api/src/app/database/sqlite-connection.ts:1-7]()

### Database Connection Management

Diagram: Connection Creation Flow (Code Entity Mapping)
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AppStartup[""Application Startup & API Boot""] --> MainAccessor[""Database Connection Accessor""]
    end

    subgraph "CodeEntitySpace"
        MainAccessor --> databaseConnection[""databaseConnection() in database-connection.ts""]
        databaseConnection --> createDataSource[""createDataSource() factory""]
        createDataSource --> dbType[""system.get(AppSystemProp.DB_TYPE)""]
        
        dbType -->|POSTGRES| postgres[""createPostgresDataSource() in postgres-connection.ts""]
        dbType -->|PGLITE| pglite[""createPGliteDataSource() in pglite-connection.ts""]
        
        postgres --> commonProperties[""commonProperties in database-connection.ts""]
        pglite --> commonProperties
        
        commonProperties --> entities[""getEntities() schema loader""]
        commonProperties --> connection[""new DataSource({...}) TypeORM instance""]
    end
```
Sources: [packages/server/api/src/app/database/database-connection.ts:73-140](), [packages/server/api/src/app/database/postgres-connection.ts:4-30](), [packages/server/api/src/app/database/sqlite-connection.ts:4-8]()

The singleton pattern ensures only one `DataSource` instance exists during the application lifecycle by persisting it in global context.

### PostgreSQL Configuration

PostgreSQL connections support SSL/TLS for secure communication, often required in managed cloud environments [packages/server/api/src/app/database/postgres-connection.ts:1-4](). Connection parameters are read from environment variables via the `system` helper [packages/server/api/src/app/database/postgres-connection.ts:25-26]().

Sources: [packages/server/api/src/app/database/postgres-connection.ts:1-27]()

---

## Entity Layer

### Entity Loading Strategy

Entities are defined as `EntitySchema` objects and are centrally loaded in `getEntities()` [packages/server/api/src/app/database/database-connection.ts:79-140](). The list includes core entities, Enterprise-specific entities, and Cloud-specific entities [packages/server/api/src/app/database/database-connection.ts:80-139]().

| Edition Category | Key Entities |
|------------------|--------------|
| **Core** | `FlowEntity`, `FlowRunEntity`, `ProjectEntity`, `UserEntity`, `AppConnectionEntity`, `TableEntity`, `RecordEntity` [packages/server/api/src/app/database/database-connection.ts:85-113]() |
| **Enterprise** | `ProjectMemberEntity`, `PieceSetEntity`, `SigningKeyEntity`, `AuditEventEntity`, `GitRepoEntity` [packages/server/api/src/app/database/database-connection.ts:132-137]() |
| **Cloud** | `AppSumoEntity`, `PlatformPlanEntity`, `EventDestinationEntity` [packages/server/api/src/app/database/database-connection.ts:21-36]() |

Sources: [packages/server/api/src/app/database/database-connection.ts:79-140]()

---

## Migration System

### Two-Tier Migration Architecture

Activepieces utilizes a migration strategy that separates logic into "Common" and "Database-Specific" categories.

Diagram: Migration Architecture and Loading
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        postgresConnection[""postgres-connection.ts connection factory""]
        sqliteConnection[""sqlite-connection.ts connection factory""]
    end

    subgraph "Common Migrations package/server/api/src/app/database/migration/common"
        common_1696245170061[""AddPieceTypeAndPackageTypeToFlowVersion1696245170061""]
        common_1731019013340[""SwitchToRouter1731019013340""]
        common_1748253670449[""UpgradePieceVersionsToLatest1748253670449""]
    end
    
    subgraph "Postgres Specific Migrations package/server/api/src/app/database/migration/postgres"
        pg_1676238396411[""initializeSchema1676238396411""]
        pg_1697717995884[""AddPlatform1697717995884""]
        pg_1688739844617[""AddBillingParameters1688739844617""]
    end

    postgresConnection --> common_1696245170061
    postgresConnection --> common_1731019013340
    postgresConnection --> common_1748253670449
    postgresConnection --> pg_1676238396411
    postgresConnection --> pg_1697717995884
    postgresConnection --> pg_1688739844617

    sqliteConnection --> common_1696245170061
    sqliteConnection --> common_1731019013340
    sqliteConnection --> common_1748253670449
```
Sources: [packages/server/api/src/app/database/postgres-connection.ts:28-55](), [packages/server/api/src/app/database/sqlite-connection.ts:8-30]()

### Migration Loading by Database Type

#### PostgreSQL Migration Loading
PostgreSQL loads a comprehensive set of migrations, including all common migrations and specific migrations for Enterprise features like `AddPlatform1697717995884` and `AddBillingParameters1688739844617` [packages/server/api/src/app/database/postgres-connection.ts:11,22](). It also includes specialized migrations for Cloud features like `AddAppSumo1688943462327` [packages/server/api/src/app/database/postgres-connection.ts:12]().

#### SQLite Migration Loading
SQLite is used primarily in Community Edition and development environments [packages/server/api/src/app/database/sqlite-connection.ts:3](). It includes common migrations and specific SQLite implementations such as `AddStepFileSqlite1692958076906` and `AddIssueEntitySqlite1714900626443` [packages/server/api/src/app/database/sqlite-connection.ts:33,63]().

Sources: [packages/server/api/src/app/database/postgres-connection.ts:5-55](), [packages/server/api/src/app/database/sqlite-connection.ts:8-70]()

---

## Core Domain Entities

### Platform Hierarchy

The platform hierarchy forms the multi-tenancy model. A `PlatformEntity` can have multiple `ProjectEntity` instances, and each `ProjectEntity` contains `FlowEntity` and `AppConnectionEntity`.

Diagram: Core Domain Entity Class Relationships
```mermaid
classDiagram
    class PlatformEntity {
        +string id
        +string name
        +string ownerId
        +boolean emailAuthEnabled
        +boolean cloudAuthEnabled
        +string licenseKey
    }
    class ProjectEntity {
        +string id
        +string platformId
        +string displayName
        +string ownerId
        +ProjectType type
    }
    class FlowEntity {
        +string id
        +string projectId
        +FlowStatus status
        +string publishedVersionId
    }
    class FlowVersionEntity {
        +string id
        +string flowId
        +FlowVersionState state
        +string displayName
    }
    class FlowRunEntity {
        +string id
        +string projectId
        +string flowId
        +FlowRunStatus status
        +number duration
    }

    PlatformEntity "1" -- "*" ProjectEntity : contains
    ProjectEntity "1" -- "*" FlowEntity : contains
    FlowEntity "1" -- "*" FlowVersionEntity : versions
    FlowEntity "1" -- "*" FlowRunEntity : executions
```
Sources: [packages/server/api/src/app/database/database-connection.ts:79-95](), [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](), [packages/server/api/src/app/platform/platform.entity.ts](), [packages/server/api/src/app/project/project-entity.ts](), [packages/server/api/src/app/flows/flow/flow.entity.ts]()

### FlowRun Entity
The `FlowRunEntity` tracks the lifecycle of a flow execution [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](). It stores status, start/finish times, and environment parameters. Migrations such as `AddDurationForRuns1716725027424` added duration and metrics tracking fields [packages/server/api/src/app/database/postgres-connection.ts:38]().

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](), [packages/server/api/src/app/database/postgres-connection.ts:38]()

### PlatformPlan Entity
The `PlatformPlanEntity` manages billing, quotas, and feature flags [packages/server/api/src/app/database/database-connection.ts:135](). It includes fields for subscription status and resource limits [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](). The `licenseKey` field on platforms is managed via migrations like `AddLicenseKeyIntoPlatform1728827704109` [packages/server/api/src/app/database/postgres-connection.ts:42]().

Sources: [packages/server/api/src/app/database/database-connection.ts:135](), [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](), [packages/server/api/src/app/database/postgres-connection.ts:42]()

---

## Repository Pattern and Transactions

Activepieces uses a repository factory pattern (`repoFactory`) to create TypeORM repositories that can be used both within and outside of transactions [packages/server/api/src/app/core/db/repo-factory.ts]().

### Transaction Management
Transactions are handled via the `transaction` helper [packages/server/api/src/app/core/db/transaction.ts](). For instance, platform provisioning and project creation operations utilize transaction scopes to guarantee atomic updates across related entities [packages/server/api/src/app/platform/platform.service.ts:9-10]().

Sources: [packages/server/api/src/app/core/db/repo-factory.ts](), [packages/server/api/src/app/core/db/transaction.ts](), [packages/server/api/src/app/platform/platform.service.ts:9-10]()

---

# Page: Flow Management API

# Flow Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)

</details>



The Flow Management API serves as the central orchestration layer for managing automation workflows within Activepieces. It encompasses the complete lifecycle of a flow from creation and versioning to folder organization, template management, and trigger hook side effects. The system is driven primarily by `flowService` and `flowVersionService`, utilizing a command-pattern approach via the `FlowOperationType` system to maintain database integrity and version locking.

---

## 1. Flow Lifecycle and Versioning

Activepieces implements a strict versioning model to ensure execution stability. Every flow consists of a parent `Flow` entity and multiple `FlowVersion` entities. 

### Version States
- **DRAFT**: The current editable version of the flow. Managed through `flowVersionService.applyOperation` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]().
- **LOCKED**: A read-only snapshot created when a flow version is published via `FlowOperationType.LOCK_AND_PUBLISH`.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> FlowServiceCreate: "flowService.create()"
    FlowServiceCreate --> DraftState: "New FlowVersion (DRAFT)"
    DraftState --> DraftState: "flowVersionService.applyOperation()"
    DraftState --> LockedState: "FlowOperationType.LOCK_AND_PUBLISH"
    LockedState --> DraftState: "New changes fork a DRAFT"
    LockedState --> [*]
```
*Figure 1: Flow Version State Machine bridging operations in `flow.service.ts` and `flow-version.service.ts`.*

Sources:
- [packages/server/api/src/app/flows/flow/flow.service.ts:43-100]()
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]()

---

## 2. Flow Operation System

Modifications to a flow's structure (adding actions, updating triggers, importing templates) are handled through atomic operations rather than direct database updates. The frontend sends a `FlowOperationRequest` to `flowController`, which routes the request to `flowVersionService.applyOperation`.

```mermaid
sequenceDiagram
    autonumber
    participant Client as "Frontend Client"
    participant Ctrl as "flow.controller.ts"
    participant FVS as "flow-version.service.ts"
    participant Repo as "FlowVersionRepository"

    Client->>Ctrl: "POST /v1/flows/:id (FlowOperationRequest)"
    Ctrl->>FVS: "applyOperation({ flowVersion, userOperation, projectId })"
    FVS->>FVS: "applySingleOperation(operation)"
    FVS->>Repo: "save(sanitizeObjectForPostgresql(mutatedFlowVersion))"
    Repo-->>FVS: "Saved FlowVersion"
    FVS-->>Ctrl: "PopulatedFlow / Updated FlowVersion"
    Ctrl-->>Client: "HTTP 200 OK"
```
*Figure 2: Sequence flow for operation application via `flow.controller.ts` and `flow-version.service.ts`.*

### Supported Operation Types
- `ADD_ACTION`: Inserts a step into the execution graph.
- `UPDATE_ACTION`: Modifies parameters or settings of an existing action step.
- `DELETE_ACTION`: Removes an action and cleans up graph linkages.
- `UPDATE_TRIGGER`: Alters the flow's entry point configuration.
- `LOCK_AND_PUBLISH`: Commits the current draft version and updates `publishedVersionId`.
- `IMPORT_FLOW`: Replaces the current version structure with an imported template definition [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:60-67]().
- `USE_AS_DRAFT`: Creates a new draft version copied from a historical locked version [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:53-81]().
- `SAVE_SAMPLE_DATA`: Records step test execution outputs via `sampleDataService` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:82-97]().

Sources:
- [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101]()
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]()

---

## 3. Folder Organization

Flows are organized into hierarchical folders within a project. The `flowFolderService` manages folder CRUD operations, while `flowService` handles folder assignment during flow creation and updates [packages/server/api/src/app/flows/flow/flow.service.ts:46-50]().

- **Uncategorized Flows**: Flows lacking a `folderId` default to `UncategorizedFolderId`, mapped to `IsNull()` in TypeORM queries [packages/server/api/src/app/flows/flow/flow.service.ts:147-149]().
- **Project Scoping**: All folder and flow relations are strictly segregated by `projectId` [packages/server/api/src/app/flows/flow/flow.service.ts:136-139]().

Sources:
- [packages/server/api/src/app/flows/flow/flow.service.ts:43-50]()
- [packages/server/api/src/app/flows/flow/flow.service.ts:147-153]()

---

## 4. Template Import and Export

The API provides mechanisms to serialize flow structures into portable templates and ingest them back into projects.

- **Import Handling**: When `FlowOperationType.IMPORT_FLOW` is dispatched, `flow.controller.ts` invokes `migrateFlowVersionTemplate` to normalize legacy schema versions before application [packages/server/api/src/app/flows/flow/flow.controller.ts:57-73]().
- **Export Handling**: `flowService.getTemplate` constructs a `SharedTemplate` representation containing the flow version metadata and graph definition [packages/server/api/src/app/flows/flow/flow.service.ts:128-136]().

Sources:
- [packages/server/api/src/app/flows/flow/flow.controller.ts:57-74]()
- [packages/server/api/src/app/flows/flow/flow.service.ts:128-136]()

---

## 5. Trigger Sources and Side Effects

Enabling or disabling a flow triggers side effects that manage external webhook registrations and polling schedules. This is coordinated between `flowSideEffects` and `triggerSourceService`.

```mermaid
sequenceDiagram
    autonumber
    participant FlowService as "flow.service.ts"
    participant SideEffects as "flow-service-side-effects.ts"
    participant TriggerSvc as "trigger-source-service.ts"
    participant TriggerHook as "flow-trigger-side-effect.ts"

    FlowService->>SideEffects: "preUpdateStatus({ newStatus: ENABLED, publishedFlowVersion })"
    SideEffects->>TriggerSvc: "enable({ flowVersion, projectId })"
    TriggerSvc->>TriggerHook: "enable({ pieceTrigger, simulate: false })"
    TriggerHook->>TriggerHook: "Submit WorkerJobType.EXECUTE_TRIGGER_HOOK"
    TriggerHook-->>TriggerSvc: "Return scheduleOptions / listener metadata"
    TriggerSvc->>TriggerSvc: "Save TriggerSourceEntity & schedule background job"
    TriggerSvc-->>SideEffects: "ActiveTriggerReturn"
```
*Figure 3: Side-effect architecture bridging `flow-service-side-effects.ts` to `trigger-source-service.ts` and `flow-trigger-side-effect.ts`.*

- **Trigger Registration**: `triggerSourceService.enable` evaluates the piece trigger strategy (`POLLING`, `WEBHOOK`, `APP_WEBHOOK`, or `MANUAL`), registers webhooks or cron schedules via `jobQueue`, and creates a `TriggerSourceEntity` [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:20-75]().
- **Cleanup**: `triggerSourceService` performs soft deletions and unregisters repeating background jobs when a flow is disabled or deleted [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:41-45](), [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts:79-107]().

Sources:
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts:8-40]()
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:20-104]()
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts:18-107]()

---

# Page: Billing and Quota System

# Billing and Quystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)

</details>



This wiki page documents the billing, quota enforcement, and usage tracking system in Activepieces. The system supports multi-tenant platform plan management, billing provider abstractions (including the Autumn billing provider), credit gating strategies (`CreditCheckSpeed`), entitlement flags, and resource limit enforcement.

For a broader architectural overview, refer to [System Architecture](#2) and [Database Layer and Migrations](#41).

---

## 1. PlatformPlan Entity and Data Model

The `PlatformPlanEntity` stores platform-wide configurations, billing subscription statuses, resource limits, and feature entitlements. Every platform is associated with a plan instance managed by `platformPlanService`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PE["PlatformEntity<br/>packages/server/api/src/app/platform/platform.entity.ts"]
        PPE["PlatformPlanEntity<br/>packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts"]
        PPS["platformPlanService<br/>packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts"]
        PPC["platformPlanController<br/>packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts"]
    end

    PE -->|has one| PPE
    PPS -->|manages| PPE
    PPC -->|exposes endpoints for| PPS
```

**Sources:**
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts:1-152]()
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts:1-74]()
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts:1-123]()
- [packages/server/api/src/app/platform/platform.entity.ts:1-30]()

---

## 2. Billing Provider Abstraction and Autumn Billing Provider

Activepieces abstracts external billing engines through the `billingProvider` interface. This allows the platform to support different billing backends (such as Stripe or Autumn) interchangeably.

```mermaid
graph TB
    subgraph "Billing Abstraction Layer"
        BP["billingProvider<br/>packages/server/api/src/app/platform/billing-provider.ts"]
        ABP["autumnBillingProvider<br/>packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts"]
        PPC["platformPlanController<br/>packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts"]
    end

    PPC -->|delegates operations| BP
    BP -.->|implemented by| ABP
```

The `autumnBillingProvider` handles subscription checkouts, portal sessions, and usage reporting directly with the Autumn billing system.

**Sources:**
- [packages/server/api/src/app/platform/billing-provider.ts:1-50]()
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts:1-100]()
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts:50-92]()

---

## 3. Credit Gating and CreditCheckSpeed

During flow execution, the platform evaluates whether the project or platform has remaining credits (such as AI credits or task executions) before permitting steps to run. This mechanism relies on `CreditCheckSpeed`, `assertRunCreditsNotExceeded`, and `shouldBlockRunOnCredits`.

```mermaid
sequenceDiagram
    participant FRS as "flowRunService<br/>packages/server/api/src/app/flows/flow-run/flow-run-service.ts"
    participant BP as "billingProvider<br/>packages/server/api/src/app/platform/billing-provider.ts"
    participant DB as "Database Storage"

    FRS->>BP: shouldBlockRunOnCredits(projectId)
    BP->>DB: Query current usage & limits
    DB-->>BP: Usage stats
    BP-->>FRS: boolean (should block)
    
    alt Credits Exceeded & Strict Check
        FRS->>FRS: Throw credit exceeded error
    else Credits Valid
        FRS->>DB: Proceed with flow execution
    end
```

`CreditCheckSpeed` determines whether credit checks are performed synchronously inline with execution or asynchronously via background workers to optimize throughput.

**Sources:**
- [packages/server/api/src/app/platform/billing-provider.ts:1-60]()
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:1-30]()

---

## 4. Entitlement Flags and Limit Enforcement

Entitlement flags control access to advanced features (e.g., embedding, custom branding, AI router tiers, SAML SSO). These flags are evaluated by enterprise hooks and middleware.

Resource limits (such as `activeFlowsLimit`, `userSeatsLimit`, and `projectsLimit`) are enforced during resource creation:
- **Platform Level**: Validated against `PlatformPlanEntity` limits via platform services.
- **Project Level**: Validated against `ProjectPlanEntity` limits during project provisioning (`platformProjectService`).

**Sources:**
- [packages/server/api/src/app/ee/projects/platform-project-service.ts:71-95]()
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts:1-25]()
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts:1-50]()

---

# Page: Webhook Handling

# Webhook Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



## Purpose and Scope

This document covers the webhook ingestion system in Activepieces, which enables external services to trigger flow executions via HTTP requests. The system supports both synchronous (wait for response) and asynchronous (fire-and-forget) execution modes, webhook handshake verification, payload size validation/offloading, and synchronous response coordination via `engineResponseWatcher`.

For information about flow execution mechanics, see [Flow Execution Engine](#2.2). For trigger management and scheduling, see [Action and Trigger Types](#5.3). For pause-resume patterns in general, see [Pause, Resume and Waitpoints](#7.1).

---

## Webhook Endpoint Architecture

### Endpoint Structure

The webhook system exposes multiple routes per flow to support different execution modes and environments. These are defined in `webhookController` using Fastify `[packages/server/api/src/app/webhooks/webhook-controller.ts:17-135]()`.

| Route Pattern | Mode | Purpose | Environment |
|--------------|------|---------|-------------|
| `/:flowId` | Async | Production webhooks, immediate 200 OK | `PRODUCTION` |
| `/:flowId/sync` | Sync | Production webhooks, wait for response | `PRODUCTION` |
| `/:flowId/draft` | Async | Draft version testing, saves sample data | `TESTING` |
| `/:flowId/draft/sync` | Sync | Draft version testing with response | `TESTING` |
| `/:flowId/test` | Async | Collect sample data without execution | `TESTING` |

**Sources:**
- [packages/server/api/src/app/webhooks/webhook-controller.ts:17-135]()

### Webhook Processing Flow

When a request hits a webhook endpoint, it follows a structured ingestion path from the controller to the service layer.

```mermaid
graph TD
    WC["webhookController (webhook-controller.ts)"] --> WS["webhookService (webhook.service.ts)"]
    WS --> FEC["flowExecutionCache (flow-execution-cache.ts)"]
    WS --> WHS["webhookHandshake (webhook-handshake.ts)"]
    WS -- "if async: handleAsync()" --> JQ["jobQueue (job-queue.ts)"]
    WS -- "if sync: handleSync()" --> ERW["engineResponseWatcher (engine-response-watcher.ts)"]

    subgraph "Fastify Layer"
        WC
    end

    subgraph "Service Layer"
        WS
        WHS
        FEC
    end

    subgraph "Worker/Queue Layer"
        JQ
        ERW
    end
```
**Diagram: Webhook ingestion and routing logic associating system components with code entities.**

**Sources:**
- [packages/server/api/src/app/webhooks/webhook-controller.ts:28-41]()
- [packages/server/api/src/app/webhooks/webhook.service.ts:71-117]()
- [packages/server/api/src/app/webhooks/webhook.service.ts:161-178]()

---

## Synchronous vs Asynchronous Execution

### Asynchronous Mode
In asynchronous mode, the system validates the flow existence, checks for handshakes, checks payload size limits, and then adds a job to `jobQueue`. It returns an immediate response to the caller while execution proceeds in the background `[packages/server/api/src/app/webhooks/webhook.service.ts:161-178]`.

```typescript
// packages/server/api/src/app/webhooks/webhook.service.ts
        if (async) {
            wideEvent.set({ webhook: { mode: 'async' } })
            return handleAsync({
                flow,
                saveSampleData,
                platformId: flowExecutionResult.platformId,
                flowVersionIdToRun,
                payload: resolvedPayload,
                logger: pinoLogger,
                webhookRequestId,
                runEnvironment: flowVersionToRun === WebhookFlowVersionToRun.LOCKED_FALL_BACK_TO_LATEST ? RunEnvironment.PRODUCTION : RunEnvironment.TESTING,
                execute: flow.status === FlowStatus.ENABLED && execute,
                parentRunId,
                failParentOnFailure,
            })
        }
```
**Sources:**
- [packages/server/api/src/app/webhooks/webhook.service.ts:161-178]()

### Synchronous Mode (Wait for Response)
Synchronous webhooks use `engineResponseWatcher` to park the incoming HTTP request and wait for the worker to finish execution. The worker publishes the result back through a Redis-backed watcher.

1. **API Server**: Generates a `webhookRequestId` and calls `engineResponseWatcher.listen`.
2. **Worker/Engine**: During execution, the engine can send a response via the `/flow-response` endpoint handled in `flowEngineWorker` `[packages/server/api/src/app/workers/engine-controller.ts:96-101]()`.
3. **Watcher**: The `engineRunCallbackService.sendFlowResponse` function triggers the `engineResponseWatcher` to resolve the pending HTTP request `[packages/server/api/src/app/flows/flow-run/engine-run-callback-service.ts:1-100]()`.

**Sources:**
- [packages/server/api/src/app/webhooks/webhook.service.ts:179-197]()
- [packages/server/api/src/app/workers/engine-controller.ts:96-101]()
- [packages/server/api/src/app/flows/flow-run/engine-run-callback-service.ts:1-100]()

---

## Handshake Handling

Many services (e.g., GitHub, Slack) send a verification challenge or handshake request when a webhook subscription is first registered. Activepieces handles this via `webhookHandshake`.

If the incoming request matches a handshake configuration defined by the piece trigger, `webhookService` returns the handshake response immediately without triggering a full flow run `[packages/server/api/src/app/webhooks/webhook.service.ts:108-130]()`.

```typescript
// packages/server/api/src/app/webhooks/webhook.service.ts
        if (!isNil(flowExecutionResult.handshakeConfiguration)) {
            const response = await webhookHandshake.handleHandshakeRequest({
                payload: (payload ?? await resolveData()) as TriggerPayload,
                handshakeConfiguration: flowExecutionResult.handshakeConfiguration,
                flowId: flow.id,
                flowVersionId: flowVersionIdToRun,
                projectId: flow.projectId,
                logger: pinoLogger,
            })
            if (!isNil(response)) {
                return {
                    status: response.status,
                    body: response.body,
                    headers: response.headers ?? {},
                }
            }
        }
```

**Sources:**
- [packages/server/api/src/app/webhooks/webhook.service.ts:108-130]()
- [packages/server/api/src/app/webhooks/webhook-handshake.ts:1-30]()

---

## Payload Offloading

If an incoming webhook payload exceeds `MAX_PAYLOAD_SIZE_BYTES` (configured via `AP_MAX_WEBHOOK_PAYLOAD_SIZE_MB`), the request is rejected with `StatusCodes.REQUEST_TOO_LONG` `[packages/server/api/src/app/webhooks/webhook.service.ts:20-21]()`, `[packages/server/api/src/app/webhooks/webhook.service.ts:148-159]()`. Smaller payloads are passed directly or offloaded through `payloadOffloader` when required by the job queue size limits.

**Sources:**
- [packages/server/api/src/app/webhooks/webhook.service.ts:20-21]()
- [packages/server/api/src/app/webhooks/webhook.service.ts:148-159]()

---

## Flow Run Triggering

### Version Selection
Webhooks can target different versions of a flow. Production endpoints typically target `publishedVersionId`, while draft/test endpoints target the latest `FlowVersion`.

- `WebhookFlowVersionToRun.LOCKED_FALL_BACK_TO_LATEST`: Uses `flow.publishedVersionId` if available, otherwise falls back to the latest version `[packages/server/api/src/app/webhooks/webhook.service.ts:30-32]()`.
- `WebhookFlowVersionToRun.LATEST`: Queries `flowVersionRepo` for the most recent version by creation date `[packages/server/api/src/app/webhooks/webhook.service.ts:34-42]()`.

### Job Submission
Once the payload and version are resolved, the system creates a job of type `JobType.ONE_TIME` with `WorkerJobType.EXECUTE_FLOW` `[packages/server/api/src/app/webhooks/webhook.service.ts:228-250]()`.

```mermaid
sequenceDiagram
    participant API as "webhookService (webhook.service.ts)"
    participant JQ as "jobQueue (job-queue.ts)"
    participant W as "Worker (BullMQ)"
    participant E as "Engine (Activepieces Engine)"

    API->>JQ: "add(JobType.ONE_TIME, ExecuteFlowJobData)"
    JQ->>W: "Poll/Process Job"
    W->>E: "Spawn Engine Process"
    E-->>API: "HTTP POST /run-progress /flow-response"
    E->>W: "Execution Finished"
    W->>API: "Final Status Update"
```
**Diagram: End-to-end data flow from webhook ingestion to engine execution.**

**Sources:**
- [packages/server/api/src/app/webhooks/webhook.service.ts:228-250]()
- [packages/server/api/src/app/workers/job-queue/job-queue.ts:1-50]()
- [packages/server/api/src/app/workers/engine-controller.ts:72-101]()

---

# Page: Platform Administration

# Platform Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/data-storage-observability/database.md](brain/knowledge/data-storage-observability/database.md)
- [brain/knowledge/flows-execution/flows.md](brain/knowledge/flows-execution/flows.md)
- [brain/knowledge/pieces-engine/pieces.md](brain/knowledge/pieces-engine/pieces.md)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx](docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx](docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-sent.mdx](docs/admin-guide/security/audit-logs/user-invitation-sent.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/handbook/engineering/playbooks/database-migration.mdx](docs/handbook/engineering/playbooks/database-migration.mdx)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/agent/agent.ts](packages/core/shared/src/lib/ee/agent/agent.ts)
- [packages/core/shared/src/lib/ee/audit-events/index.ts](packages/core/shared/src/lib/ee/audit-events/index.ts)
- [packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts](packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/core/shared/test/ee/sign-in-summary.test.ts](packages/core/shared/test/ee/sign-in-summary.test.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-side-effects.ts](packages/server/api/src/app/authentication/authentication-side-effects.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.controller.ts](packages/server/api/src/app/authentication/authentication.controller.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/passwordless-auth.controller.ts](packages/server/api/src/app/authentication/passwordless-auth.controller.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/background-migration-runner.ts](packages/server/api/src/app/database/background-migration-runner.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration-helpers.ts](packages/server/api/src/app/database/migration-helpers.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts](packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/rollback-migrations.ts](packages/server/api/src/app/database/rollback-migrations.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/agent/agent-controller.ts](packages/server/api/src/app/ee/agent/agent-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-service.ts](packages/server/api/src/app/ee/agent/agent-service.ts)
- [packages/server/api/src/app/ee/alerts/alerts-service.ts](packages/server/api/src/app/ee/alerts/alerts-service.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts](packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-module.ts](packages/server/api/src/app/ee/audit-logs/audit-event-module.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-service.ts](packages/server/api/src/app/ee/audit-logs/audit-event-service.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-service.ts](packages/server/api/src/app/ee/helper/email/email-service.ts)
- [packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts](packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/ee/signing-key/signing-key-controller.ts](packages/server/api/src/app/ee/signing-key/signing-key-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts](packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/helper/application-events.ts](packages/server/api/src/app/helper/application-events.ts)
- [packages/server/api/src/app/helper/system-jobs/common.ts](packages/server/api/src/app/helper/system-jobs/common.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts](packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job.ts](packages/server/api/src/app/helper/system-jobs/system-job.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts)
- [packages/server/api/src/app/pieces/metadata/piece-translation-service.ts](packages/server/api/src/app/pieces/metadata/piece-translation-service.ts)
- [packages/server/api/src/app/pieces/piece-sync-service.ts](packages/server/api/src/app/pieces/piece-sync-service.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/src/assets/emails/footer.html](packages/server/api/src/assets/emails/footer.html)
- [packages/server/api/src/assets/emails/invitation-email.html](packages/server/api/src/assets/emails/invitation-email.html)
- [packages/server/api/src/assets/emails/issue-created.html](packages/server/api/src/assets/emails/issue-created.html)
- [packages/server/api/src/assets/emails/reset-password.html](packages/server/api/src/assets/emails/reset-password.html)
- [packages/server/api/src/assets/emails/verify-email.html](packages/server/api/src/assets/emails/verify-email.html)
- [packages/server/api/src/rollback.ts](packages/server/api/src/rollback.ts)
- [packages/server/api/test/helpers/application-events.ts](packages/server/api/test/helpers/application-events.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/database/background-migration-runner.test.ts](packages/server/api/test/integration/ce/database/background-migration-runner.test.ts)
- [packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts](packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts)
- [packages/server/api/test/integration/ce/database/rollback.test.ts](packages/server/api/test/integration/ce/database/rollback.test.ts)
- [packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts](packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts](packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-translation.test.ts](packages/server/api/test/integration/ce/pieces/piece-translation.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts](packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts](packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/agent/agent-controller.test.ts](packages/server/api/test/integration/ee/agent/agent-controller.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/database/rollback-migrations.test.ts](packages/server/api/test/unit/app/database/rollback-migrations.test.ts)
- [packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts](packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts)
- [packages/server/engine/src/lib/handler/context/test-execution-context.ts](packages/server/engine/src/lib/handler/context/test-execution-context.ts)
- [packages/server/engine/test/handler/context/test-execution-context.test.ts](packages/server/engine/test/handler/context/test-execution-context.test.ts)
- [packages/web/src/app/guards/agents-flag-guard.tsx](packages/web/src/app/guards/agents-flag-guard.tsx)
- [packages/web/src/app/routes/agents/id/configure-panel/index.tsx](packages/web/src/app/routes/agents/id/configure-panel/index.tsx)
- [packages/web/src/app/routes/agents/id/index.tsx](packages/web/src/app/routes/agents/id/index.tsx)
- [packages/web/src/app/routes/agents/id/runs/index.tsx](packages/web/src/app/routes/agents/id/runs/index.tsx)
- [packages/web/src/app/routes/agents/index.tsx](packages/web/src/app/routes/agents/index.tsx)
- [packages/web/src/app/routes/agents/lib/agents-list-state.ts](packages/web/src/app/routes/agents/lib/agents-list-state.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts)
- [packages/web/src/app/routes/platform/security/audit-logs/index.tsx](packages/web/src/app/routes/platform/security/audit-logs/index.tsx)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/src/features/agents/agent-card.tsx](packages/web/src/features/agents/agent-card.tsx)
- [packages/web/src/features/agents/agent-table.tsx](packages/web/src/features/agents/agent-table.tsx)
- [packages/web/src/features/agents/api/agents.ts](packages/web/src/features/agents/api/agents.ts)
- [packages/web/src/features/agents/hooks/agents-hooks.ts](packages/web/src/features/agents/hooks/agents-hooks.ts)
- [packages/web/src/features/agents/index.ts](packages/web/src/features/agents/index.ts)
- [packages/web/src/features/agents/new-blank-agent-button.tsx](packages/web/src/features/agents/new-blank-agent-button.tsx)
- [packages/web/src/features/pieces/api/pieces-api.ts](packages/web/src/features/pieces/api/pieces-api.ts)
- [packages/web/src/features/workspace/lib/rail-collapsed.ts](packages/web/src/features/workspace/lib/rail-collapsed.ts)
- [packages/web/test/app/routes/agents/id/side-panel.test.tsx](packages/web/test/app/routes/agents/id/side-panel.test.tsx)
- [packages/web/test/app/routes/agents/lib/agents-list-state.test.ts](packages/web/test/app/routes/agents/lib/agents-list-state.test.ts)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)

</details>



## Purpose and Scope
Platform Administration encompasses the management of the top-level tenant boundary in Activepieces. A **Platform** serves as an isolated workspace that contains projects, users, and flows, while providing global configurations for branding, authentication (SSO/SAML), custom domains, audit logging, signing keys, alerts, email sending, and global connections.

Sources: [packages/server/api/src/app/platform/platform.service.ts:1-28]()

## Platform and Multi-tenancy Architecture

Activepieces implements a hierarchical multi-tenant architecture. The `PlatformEntity` is the root of this hierarchy, providing the context for all child resources.

Title: Platform Entity Relationship Diagram
```mermaid
graph TD
    subgraph "PlatformEntity Space"
        Platform["PlatformEntity"]
        PlatformPlan["PlatformPlanEntity"]
    end

    subgraph "Project & User Space"
        Project["ProjectEntity"]
        User["UserEntity"]
        UserIdentity["UserIdentityEntity"]
    end

    subgraph "Authentication & Security"
        SAML["SAML Config"]
        SigningKey["SigningKeyEntity"]
        SSO["SSO Domain"]
    end

    Platform -->|1:N| Project
    Platform -->|1:N| User
    Platform -->|1:1| PlatformPlan
    Platform -->|1:1| SAML
    User -->|N:1| UserIdentity
    Project -->|N:1| SigningKey
```

Sources: [packages/server/api/src/app/database/database-connection.ts:51-56](), [packages/server/api/src/app/database/database-connection.ts:27-35](), [packages/server/api/src/app/database/database-connection.ts:66-68]()

## User and Project Management

Platform administrators manage users and projects through `platformService` and platform project services.

### User Lifecycle and Roles
Users are associated with a platform and assigned a `PlatformRole` (e.g., `ADMIN`, `MEMBER`) [packages/server/api/test/helpers/mocks/index.ts:47-47]().
- **Creation**: Users are created via `userService(log)`. In platform environments, `platformService(log).createPlatformWithProject` handles the atomic creation of an identity, a user, a platform, and an initial personal project [packages/server/api/src/app/platform/platform.service.ts:33-102]().
- **Invitations**: The `userInvitationService` handles inviting users to platforms or specific projects using tokens. Invitations track the `platformId`, `projectId`, and assigned roles [packages/server/api/test/helpers/mocks/index.ts:105-117]().
- **Identity Linking**: `UserIdentity` is shared across platforms, but `User` entities are platform-specific [packages/server/api/src/app/platform/platform.service.ts:21-38]().

### Project Management
Projects within a platform can be of type `PERSONAL` or `TEAM`.
- **Project Creation**: `platformProjectService` initializes a project, sets up limits, and links global connections [packages/server/api/src/app/ee/projects/platform-project-service.ts:1-116]().
- **Limits and Quotas**: Projects are enriched with limits and usage data during retrieval.

Sources: [packages/server/api/src/app/platform/platform.service.ts:33-120](), [packages/server/api/src/app/ee/projects/platform-project-service.ts:1-116](), [packages/server/api/test/helpers/mocks/index.ts:41-52]()

## Authentication and SSO/SAML

Activepieces supports complex authentication requirements including Federated Auth (Google, GitHub), SAML SSO, and domain enforcement.

### SAML/SSO Configuration
SAML configuration is stored within the `federatedAuthProviders` field of the `Platform` entity [packages/server/api/src/app/platform/platform.service.ts:76-76]().
- **Cache Invalidation**: Updating SAML settings calls `invalidateSamlClientCache` to ensure the authentication middleware picks up changes immediately [packages/server/api/src/app/platform/platform.service.ts:11-11]().

### Domain Enforcement
Administrators can restrict access to specific email domains by setting `enforceAllowedAuthDomains` and providing a list in `allowedAuthDomains` [packages/server/api/test/integration/cloud/platform/platform.test.ts:73-77]().

| Feature | Code Entity / Function |
|---|---|
| Platform Update | `platformService.update` |
| SAML Cache | `invalidateSamlClientCache` |
| Identity Provider | `UserIdentityProvider` |

Sources: [packages/server/api/src/app/platform/platform.service.ts:8-12](), [packages/server/api/test/integration/cloud/platform/platform.test.ts:54-109]()

## Custom Domains and Branding

Platform branding allows white-labeling the automation experience.

- **Branding Assets**: Platforms store URLs for `logoIconUrl`, `fullLogoUrl`, and `favIconUrl` [packages/server/api/src/app/platform/platform.service.ts:59-62](). These are updated via multipart form data in the platform controller [packages/server/api/test/integration/cloud/platform/platform.test.ts:126-154]().
- **Default Theme**: If not provided, platforms default to the system `defaultTheme` [packages/server/api/src/app/platform/platform.service.ts:68-68]().
- **Custom Domains**: Custom domains are integrated into the database schema via migrations like `AddCustomDomain` [packages/server/api/src/app/database/postgres-connection.ts:23-23]().

Sources: [packages/server/api/src/app/platform/platform.service.ts:54-82](), [packages/server/api/test/integration/cloud/platform/platform.test.ts:112-154]()

## Audit Logging and Signing Keys

Enterprise-level security features include tracking administrative actions and securing embedded communication.

### Audit Logging
The `AuditEventEntity` captures platform-level events. These logs are persisted in the database and associated with the platform via `platformId` [packages/server/api/src/app/database/database-connection.ts:22-22](). The `auditEventModule` provides the API surface for retrieving these logs [packages/server/api/src/app/app.ts:47-47]().

### Signing Keys
Signing keys are managed via `SigningKeyEntity` [packages/server/api/src/app/database/database-connection.ts:35-35](). They are used for **Managed Authentication**, allowing external platforms to generate signed JWTs that Activepieces accepts to authenticate users into specific projects without requiring a standard login flow.

Title: Managed Authentication Data Flow
```mermaid
graph TD
    ExternalApp["External Application"] -- "Sign JWT with Signing Key" --> ActivepiecesUI["Activepieces Embed UI"]
    ActivepiecesUI -- "Bearer Token" --> Backend["Fastify API"]
    Backend -- "signingKeyService.get" --> DB["SigningKeyEntity"]
    DB -- "Verify Signature" --> AuthSuccess["Authenticated Session"]
```

Sources: [packages/server/api/src/app/app.ts:61-61](), [packages/server/api/src/app/database/database-connection.ts:35-35]()

## Alerts and Email Sending

Activepieces provides robust notification and email dispatch capabilities via `emailService` and `emailSender`.

- **Email Templates**: The `emailService` supports sending invitations, project member notifications, SCIM welcomes, platform deletion notices, and issue creation alerts [packages/server/api/src/app/ee/helper/email/email-service.ts:17-188]().
- **Alert Channels**: Issue notifications route through configured alert channels (e.g., email channels via `alertsService`) when flow runs fail [packages/server/api/src/app/ee/helper/email/email-service.ts:116-166]().

Sources: [packages/server/api/src/app/ee/helper/email/email-service.ts:1-189]()

## Global Connections

Global connections (Platform-scoped connections) allow sharing credentials across multiple projects within a platform.

- **Scope**: Connections can be scoped to platform usage.
- **Association**: Project configurations link shared credentials by managing shared entity mappings.

Sources: [packages/server/api/src/app/database/database-connection.ts:11-11]()

---

# Page: Tables and Built-in Database

# Tables and Built-in Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/data-storage-observability/tables.md](brain/knowledge/data-storage-observability/tables.md)
- [packages/pieces/core/tables/package.json](packages/pieces/core/tables/package.json)
- [packages/pieces/core/tables/src/i18n/translation.json](packages/pieces/core/tables/src/i18n/translation.json)
- [packages/pieces/core/tables/src/index.ts](packages/pieces/core/tables/src/index.ts)
- [packages/pieces/core/tables/src/lib/actions/clear-table.ts](packages/pieces/core/tables/src/lib/actions/clear-table.ts)
- [packages/pieces/core/tables/src/lib/actions/create-records.ts](packages/pieces/core/tables/src/lib/actions/create-records.ts)
- [packages/pieces/core/tables/src/lib/actions/create-table.ts](packages/pieces/core/tables/src/lib/actions/create-table.ts)
- [packages/pieces/core/tables/src/lib/actions/delete-record.ts](packages/pieces/core/tables/src/lib/actions/delete-record.ts)
- [packages/pieces/core/tables/src/lib/actions/download-table.ts](packages/pieces/core/tables/src/lib/actions/download-table.ts)
- [packages/pieces/core/tables/src/lib/actions/find-records.ts](packages/pieces/core/tables/src/lib/actions/find-records.ts)
- [packages/pieces/core/tables/src/lib/actions/get-record.ts](packages/pieces/core/tables/src/lib/actions/get-record.ts)
- [packages/pieces/core/tables/src/lib/actions/update-record.ts](packages/pieces/core/tables/src/lib/actions/update-record.ts)
- [packages/pieces/core/tables/src/lib/common/index.ts](packages/pieces/core/tables/src/lib/common/index.ts)
- [packages/pieces/core/tables/src/lib/triggers/deleted-record.ts](packages/pieces/core/tables/src/lib/triggers/deleted-record.ts)
- [packages/pieces/core/tables/src/lib/triggers/new-record.ts](packages/pieces/core/tables/src/lib/triggers/new-record.ts)
- [packages/pieces/core/tables/src/lib/triggers/updated-record.ts](packages/pieces/core/tables/src/lib/triggers/updated-record.ts)
- [packages/pieces/core/tables/test/create-records-retry.test.ts](packages/pieces/core/tables/test/create-records-retry.test.ts)
- [packages/pieces/core/tables/test/trigger-shared-external-id.test.ts](packages/pieces/core/tables/test/trigger-shared-external-id.test.ts)
- [packages/pieces/core/tables/vitest.config.ts](packages/pieces/core/tables/vitest.config.ts)
- [packages/server/api/src/app/mcp/tools/ap-create-table.ts](packages/server/api/src/app/mcp/tools/ap-create-table.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-records.ts](packages/server/api/src/app/mcp/tools/ap-delete-records.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-table.ts](packages/server/api/src/app/mcp/tools/ap-delete-table.ts)
- [packages/server/api/src/app/mcp/tools/ap-find-records.ts](packages/server/api/src/app/mcp/tools/ap-find-records.ts)
- [packages/server/api/src/app/mcp/tools/ap-insert-records.ts](packages/server/api/src/app/mcp/tools/ap-insert-records.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-tables.ts](packages/server/api/src/app/mcp/tools/ap-list-tables.ts)
- [packages/server/api/src/app/mcp/tools/ap-manage-fields.ts](packages/server/api/src/app/mcp/tools/ap-manage-fields.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-record.ts](packages/server/api/src/app/mcp/tools/ap-update-record.ts)
- [packages/server/api/src/app/mcp/tools/table-utils.ts](packages/server/api/src/app/mcp/tools/table-utils.ts)
- [packages/server/api/src/app/tables/field/field.controller.ts](packages/server/api/src/app/tables/field/field.controller.ts)
- [packages/server/api/src/app/tables/field/field.entity.ts](packages/server/api/src/app/tables/field/field.entity.ts)
- [packages/server/api/src/app/tables/field/field.service.ts](packages/server/api/src/app/tables/field/field.service.ts)
- [packages/server/api/src/app/tables/record/cell.entity.ts](packages/server/api/src/app/tables/record/cell.entity.ts)
- [packages/server/api/src/app/tables/record/record.controller.ts](packages/server/api/src/app/tables/record/record.controller.ts)
- [packages/server/api/src/app/tables/record/record.entity.ts](packages/server/api/src/app/tables/record/record.entity.ts)
- [packages/server/api/src/app/tables/record/record.service.ts](packages/server/api/src/app/tables/record/record.service.ts)
- [packages/server/api/src/app/tables/table/table.controller.ts](packages/server/api/src/app/tables/table/table.controller.ts)
- [packages/server/api/src/app/tables/table/table.service.ts](packages/server/api/src/app/tables/table/table.service.ts)
- [packages/server/api/test/integration/ce/tables/field.test.ts](packages/server/api/test/integration/ce/tables/field.test.ts)
- [packages/server/api/test/integration/ce/tables/record.test.ts](packages/server/api/test/integration/ce/tables/record.test.ts)
- [packages/server/api/test/integration/ce/tables/table.test.ts](packages/server/api/test/integration/ce/tables/table.test.ts)
- [packages/server/api/test/integration/cloud/tables/field-rbac.test.ts](packages/server/api/test/integration/cloud/tables/field-rbac.test.ts)

</details>



The Tables feature provides a built-in, structured relational data store within Activepieces, allowing users to manage structured data (typed columns and rows) without external database integrations, edited through a spreadsheet-like UI and wired directly into flows [brain/knowledge/data-storage-observability/tables.md:5-7](). It is available across Community Edition (CE), Enterprise Edition (EE), and Cloud [brain/knowledge/data-storage-observability/tables.md:5-7]().

---

## Core Entities and Data Model

The database schema is implemented using TypeORM [packages/server/api/src/app/tables/table/table.entity.ts](), `FieldEntity` [packages/server/api/src/app/tables/field/field.entity.ts](), `RecordEntity` [packages/server/api/src/app/tables/record/record.entity.ts:11-11](), and `CellEntity` [packages/server/api/src/app/tables/record/cell.entity.ts:13-13](), all scoped to a project [brain/knowledge/data-storage-observability/tables.md:10]().

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Table** | `TableEntity` | The top-level container for data within a project [packages/server/api/src/app/tables/table/table.entity.ts:20-20](). |
| **Field** | `FieldEntity` | Defines the schema (name, type, position) for a column in a table [packages/server/api/src/app/tables/field/field.entity.ts:7-7](). |
| **Record** | `RecordEntity` | Represents a single row in a table [packages/server/api/src/app/tables/record/record.entity.ts:11-11](). |
| **Cell** | `CellEntity` | The intersection of a Record and a Field, storing the actual value as a `varchar` [packages/server/api/src/app/tables/record/cell.entity.ts:13-29](). |

### Entity Relationships

**Table Entity Relationships**
```mermaid
classDiagram
    class ProjectEntity ["ProjectEntity"]
    class TableEntity ["TableEntity"]
    class FieldEntity ["FieldEntity"]
    class RecordEntity ["RecordEntity"]
    class CellEntity ["CellEntity"]

    ProjectEntity "1" -- "*" TableEntity : "owns"
    TableEntity "1" -- "*" FieldEntity : "defines"
    TableEntity "1" -- "*" RecordEntity : "contains"
    RecordEntity "1" -- "*" CellEntity : "composed of"
    FieldEntity "1" -- "*" CellEntity : "values for"
```
Sources: [packages/server/api/src/app/tables/record/record.entity.ts:34-60](), [packages/server/api/src/app/tables/record/cell.entity.ts:38-69](), [packages/server/api/src/app/tables/table/table.service.ts:77-85]()

---

## CRUD Operations and Implementation

CRUD operations are managed through service modules (`tableService`, `fieldService`, and `recordService`) exposed via Fastify controllers (`tablesController`, `fieldController`, and `recordController`) [packages/server/api/src/app/tables/table/table.controller.ts](), [packages/server/api/src/app/tables/field/field.controller.ts](), [packages/server/api/src/app/tables/record/record.controller.ts]().

*   **Table Management**: `tableService.create` creates a table record and configures initial fields [packages/server/api/src/app/tables/table/table.service.ts:30-49](). Field counts are checked against `AppSystemProp.MAX_FIELDS_PER_TABLE` using `fieldService.validateCount` [packages/server/api/src/app/tables/field/field.service.ts:153-162]().
*   **Field Reordering**: `fieldService.reorder` executes a PostgreSQL `UPDATE` query leveraging `unnest($1::text[]) WITH ORDINALITY` to update column positions (`0` to `n-1`) efficiently in a single query scoped by `projectId` and `tableId` [packages/server/api/src/app/tables/field/field.service.ts:132-146]().
*   **Record Batching**: `recordService.create` handles record insertions in chunks up to `MAX_BATCH_SIZE` (50) wrapped in a database `transaction` using TypeORM `EntityManager` [packages/server/api/src/app/tables/record/record.service.ts:15-56]().

Sources: [packages/server/api/src/app/tables/table/table.service.ts:30-49](), [packages/server/api/src/app/tables/field/field.service.ts:132-162](), [packages/server/api/src/app/tables/record/record.service.ts:15-56]()

---

## Side Effects and TableWebhooks

When records are created, updated, or deleted via `recordController`, the system invokes `recordSideEffects.handleRecordsEvent` to trigger associated flows [packages/server/api/src/app/tables/record/record.controller.ts:26-32](), [packages/server/api/src/app/tables/record/record.controller.ts:49-60](), [packages/server/api/src/app/tables/record/record.controller.ts:65-75]().

*   **Record Update Webhook Logic**: `recordService.update` locks the record row (`pessimistic_write`), upserts only modified cells, updates `record.updated`, and returns a `changed` boolean [brain/knowledge/data-storage-observability/tables.md:28, 37](). The controller skips the webhook invocation if `changed` is false [brain/knowledge/data-storage-observability/tables.md:37]().
*   **Trigger Execution**: Matching `TableWebhook` entities associated with the table trigger linked flows with the record payload [brain/knowledge/data-storage-observability/tables.md:13, 17]().

Sources: [packages/server/api/src/app/tables/record/record.controller.ts:26-75](), [brain/knowledge/data-storage-observability/tables.md:13-37]()

---

## CSV Import, Export, and Templates

The Tables module supports full structure and data portability through export and import services:
*   **CSV Export**: `tableService.exportTableCsvToFile` streams table data formatted as CSV and stores it via `fileService` [packages/server/api/src/app/tables/table/table.service.ts:100-108]().
*   **Templates**: `tableService.getTemplate` constructs a `SharedTemplate` containing schema definitions and row states for project release and git sync operations [packages/server/api/src/app/tables/table/table.service.ts:137-175]().

Sources: [packages/server/api/src/app/tables/table/table.service.ts:100-175]()

---

## Tables Piece Integration

The `@activepieces/piece-tables` package integrates the built-in database into automated flows [brain/knowledge/data-storage-observability/tables.md:18]().

*   **API Communication**: The piece communicates with backend REST endpoints using `httpClient` with bearer token authentication [packages/pieces/core/tables/src/lib/common/index.ts:68-82]().
*   **Dynamic Properties**: `tablesCommon.createFieldProperties` queries `v1/fields` to dynamically render input properties matching table schemas in the flow builder [packages/pieces/core/tables/src/lib/common/index.ts:110-164]().
*   **Validation**: `tablesCommon.createFieldValidations` applies `zod` validation schemas based on field types (`NUMBER`, `DATE`, `DATETIME`, `STATIC_DROPDOWN`, `TEXT`) [packages/pieces/core/tables/src/lib/common/index.ts:84-108]().

Sources: [packages/pieces/core/tables/src/lib/common/index.ts:68-164](), [packages/pieces/core/tables/package.json:1-25]()

---

## Data Flow and Code Entity Mapping

The following diagrams map natural language concepts and system operations to exact code entities and functions in the backend and piece architecture.

**System Operation to Code Entity Mapping**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Operations"]
        A["Create Table Record"] --> B["Update Record Cells"]
        C["Trigger Flow on Record Event"] --> D["Export Table as CSV"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["recordController.post '/'"] --> F["recordService.create"]
        G["recordController.post '/:id'"] --> H["recordService.update"]
        I["recordSideEffects.handleRecordsEvent"] --> J["webhookService"]
        K["tablesController.exportTableCsvToFile"] --> L["fileService"]
    end

    A --> E
    B --> G
    C --> I
    D --> K
```
Sources: [packages/server/api/src/app/tables/record/record.controller.ts:19-60](), [packages/server/api/src/app/tables/table/table.controller.ts:93-108](), [packages/server/api/src/app/tables/record/record.service.ts:20-65](), [packages/server/api/src/app/tables/record/record.service.ts:153-195]()

**Webhook Execution Flow to Flow Engine**
```mermaid
sequenceDiagram
    participant User as "User/API Client"
    participant RC as "recordController"
    participant RS as "recordService"
    participant RSE as "recordSideEffects"
    participant WS as "webhookService"
    participant FE as "FlowEngine"

    User->>RC: "POST /v1/records"
    RC->>RS: "recordService.create(request)"
    RS-->>RC: "PopulatedRecord[]"
    RC->>RSE: "recordSideEffects.handleRecordsEvent(records, 'created')"
    RSE->>WS: "triggerTableWebhooks(tableId, event)"
    WS->>FE: "executeFlow(flowId, payload)"
```
Sources: [packages/server/api/src/app/tables/record/record.controller.ts:19-33](), [packages/server/api/src/app/tables/record/record.service.ts:21-65](), [packages/server/api/src/app/tables/record/record-side-effects.ts:14-25]()

---

# Page: File Storage and Sample Data

# File Storage and Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)

</details>



Activepieces utilizes a flexible file storage architecture to manage diverse data types, including flow execution logs, step-specific artifacts, step file uploads, and sample data for development. The system abstracts the underlying storage mechanism, allowing deployments to choose between local database storage and S3-compatible object storage.

## File Service Abstraction

The core of file management is the `fileService`, defined in `packages/server/api/src/app/file/file.service.ts`, which provides a unified interface for storing and retrieving binary data. This abstraction is critical for supporting both simple single-container deployments and distributed cloud architectures.

### Storage Locations
The system supports two primary storage locations defined by `FileLocation` [packages/server/api/src/app/file/file.service.ts:31-37]():
*   **`DB`**: Files are stored as byte arrays (BLOBs) directly in the database using `FileEntity` [packages/server/api/src/app/file/file.service.ts:30-37]().
*   **`S3`**: Files are offloaded to an S3-compatible service (e.g., AWS S3, MinIO, Cloudflare R2) via `s3Helper` [packages/server/api/src/app/file/file.service.ts:61-82]().

### Implementation Logic
The `fileService` handles the lifecycle of `File` entities. When a file is saved via `fileService.save`, it is assigned a `projectId`, `platformId`, and a `type` [packages/server/api/src/app/file/file.service.ts:39-51]() (such as `FileType.FLOW_RUN_LOG_SLICE` or `FileType.FLOW_STEP_FILE`).

| Function / Class | Role |
| :--- | :--- |
| `fileService.save` | Persists a buffer or stream to the configured storage (`FileLocation.DB` or `FileLocation.S3`) and creates a `FileEntity` record [packages/server/api/src/app/file/file.service.ts:39-83](). |
| `fileService.getDataOrThrow` | Retrieves a file's content buffer, performing decompression via `fileCompressor.decompress` if necessary [packages/server/api/src/app/file/file.service.ts:126-152](). |
| `fileService.delete` | Removes the file from S3 (via `s3Helper.deleteFiles`) and deletes the database record [packages/server/api/src/app/file/file.service.ts:153-164](). |
| `s3Helper.constructS3Key` | Generates a deterministic path for S3 storage based on platform/project IDs and file type [packages/server/api/src/app/file/s3-helper.ts:17-31](). |

If an S3 upload fails for a buffered payload, `fileService` falls back gracefully to `FileLocation.DB` [packages/server/api/src/app/file/file.service.ts:68-80]().

Title: File Service Storage Abstraction Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        FS["fileService(log)"]
        SaveFn["fileService.save"]
        GetDataFn["fileService.getDataOrThrow"]
        S3H["s3Helper(log)"]
        FileRepo["fileRepo()"]
        FileEnt["FileEntity"]
    end

    subgraph "Storage Space"
        DB["PostgreSQL DB (BLOB)"]
        S3Bucket["S3 Bucket"]
    end

    FS --> SaveFn
    FS --> GetDataFn
    SaveFn -->|FileLocation.DB| FileRepo
    SaveFn -->|FileLocation.S3| S3H
    FileRepo --> FileEnt
    FileEnt --> DB
    S3H --> S3Bucket
    GetDataFn -->|FileLocation.DB| FileRepo
    GetDataFn -->|FileLocation.S3| S3H
```

Sources:
* [packages/server/api/src/app/file/file.service.ts:1-165]()
* [packages/server/api/src/app/file/s3-helper.ts:1-131]()

## Flow Run Logs and Execution Data

Every flow execution generates logs and execution state slices that must be persisted for debugging, auditing, and real-time frontend visualization.

### Log Storage Flow
1.  **Engine Upload**: During or after execution, the worker engine sends logs and step data back to the backend.
2.  **Persistence**: The logs are saved via `fileService.save` with `FileType.FLOW_RUN_LOG_SLICE`. If S3 is configured, they are streamed directly to the bucket to avoid memory exhaustion [packages/server/api/src/app/file/file.service.ts:61-67]().
3.  **Retention Policy**: Flow run logs and execution data are cleaned up periodically based on the `EXECUTION_DATA_RETENTION_DAYS` system property [packages/server/api/src/app/file/file.service.ts:24](). Stale files are bulk deleted from both the database and S3.

Sources:
* [packages/server/api/src/app/file/file.service.ts:1-165]()
* [packages/server/api/src/app/file/s3-helper.ts:1-131]()

## Sample Data Capture and Retrieval

Sample data allows users to configure steps using real execution payloads from previous test runs or webhook triggers.

### Capture Mechanism
The `sampleDataService` manages sample data persistence, associating payload files with flow versions and steps.
*   **Saving**: When a user tests a step or saves sample data via `FlowOperationType.SAVE_SAMPLE_DATA`, `flowVersionService.applyOperation` delegates to `sampleDataService.saveSampleDataFileIdsInStep` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:82-97]().
*   **Retrieval**: The `sampleDataController` exposes endpoints (such as `GET /v1/step-runs`) which query `sampleDataService.getOrReturnEmpty` to supply step configuration forms with autocomplete data [packages/server/api/src/app/flows/step-run/sample-data.controller.ts:20-33]().

Title: Sample Data and File Storage Flow
```mermaid
sequenceDiagram
    participant FE as "Frontend (React UI)"
    participant API as "Fastify API (sampleDataController)"
    participant Svc as "sampleDataService"
    participant FS as "fileService"
    participant DB as "PostgreSQL (FileEntity)"

    FE->>API: "GET /v1/step-runs?flowId=...&stepName=..."
    API->>Svc: "sampleDataService.getOrReturnEmpty"
    Svc->>FS: "fileService.getDataOrUndefined"
    FS->>DB: "select from file"
    DB-->>FS: "file record & data"
    FS-->>Svc: "Parsed Payload"
    Svc-->>API: "Sample Data JSON"
    API-->>FE: "200 OK (Sample Data)"
```

Sources:
* [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:82-98]()
* [packages/server/api/src/app/flows/step-run/sample-data.controller.ts:1-34]()
* [packages/server/api/src/app/file/file.service.ts:1-165]()

## Access Token Management and File Security

To secure file downloads and uploads, Activepieces implements strict validation and signed URLs.

### Signed URLs and Restrictions
1.  **Signed URLs**: For files stored in S3, `s3Helper.getS3SignedUrl` generates pre-signed URLs valid for 7 days with a `Content-Disposition` header configured for attachment downloads [packages/server/api/src/app/file/s3-helper.ts:107-118](). Similarly, `s3Helper.putS3SignedUrl` generates upload pre-signed URLs [packages/server/api/src/app/file/s3-helper.ts:119-130]().
2.  **Type Validation**: Only specific file types (such as `FileType.FLOW_STEP_FILE` and `FileType.FLOW_RUN_LOG_SLICE`) are permitted for signed access requests to prevent arbitrary file exposure [packages/server/api/src/app/file/file.service.ts:19]().

Title: File Access Security Architecture
```mermaid
graph TD
    subgraph "Request Space"
        User["User (PrincipalType.USER)"]
        Engine["Engine (PrincipalType.ENGINE)"]
    end

    subgraph "Fastify API Layer"
        FileCtrl["fileController / sampleDataController"]
        Auth["authorization.ts & RBAC"]
        FS["fileService(log)"]
    end

    subgraph "Storage Layer"
        S3["s3Helper / S3 Bucket"]
        DB["fileRepo() / PostgreSQL"]
    end

    User -- "HTTP Request" --> Auth
    Auth -- "Project Permission Check" --> FS
    FS -- "s3Helper.getS3SignedUrl" --> S3
    Engine -- "Internal RPC/Engine Call" --> FS
    FS -- "fileService.getDataOrThrow" --> DB
```

Sources:
* [packages/server/api/src/app/file/file.service.ts:18-20]()
* [packages/server/api/src/app/file/s3-helper.ts:107-130]()
* [packages/server/api/src/app/flows/step-run/sample-data.controller.ts:1-34]()

---

# Page: System Configuration and Feature Flags

# System Configuration and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-providers.md](brain/knowledge/ai-intelligence/ai-providers.md)
- [brain/knowledge/connections-auth/ce-authentication.md](brain/knowledge/connections-auth/ce-authentication.md)
- [brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md](brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md)
- [brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md](brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md)
- [brain/knowledge/engineering/ci-pr-review-hygiene.md](brain/knowledge/engineering/ci-pr-review-hygiene.md)
- [brain/knowledge/engineering/server-module-anatomy.md](brain/knowledge/engineering/server-module-anatomy.md)
- [brain/knowledge/memory.md](brain/knowledge/memory.md)
- [docs/install/reference/breaking-changes.mdx](docs/install/reference/breaking-changes.mdx)
- [docs/install/reference/environment-variables.mdx](docs/install/reference/environment-variables.mdx)
- [packages/core/shared/src/lib/core/flag/flag.ts](packages/core/shared/src/lib/core/flag/flag.ts)
- [packages/core/utils/test/ai-provider-credentials.test.ts](packages/core/utils/test/ai-provider-credentials.test.ts)
- [packages/server/api/src/app/ai/ai-provider-controller.ts](packages/server/api/src/app/ai/ai-provider-controller.ts)
- [packages/server/api/src/app/ai/ai-provider-service.ts](packages/server/api/src/app/ai/ai-provider-service.ts)
- [packages/server/api/src/app/ai/ai-provider.module.ts](packages/server/api/src/app/ai/ai-provider.module.ts)
- [packages/server/api/src/app/ai/providers/ai-provider.ts](packages/server/api/src/app/ai/providers/ai-provider.ts)
- [packages/server/api/src/app/ai/providers/anthropic-provider.ts](packages/server/api/src/app/ai/providers/anthropic-provider.ts)
- [packages/server/api/src/app/ai/providers/azure-provider.ts](packages/server/api/src/app/ai/providers/azure-provider.ts)
- [packages/server/api/src/app/ai/providers/bedrock-provider.ts](packages/server/api/src/app/ai/providers/bedrock-provider.ts)
- [packages/server/api/src/app/ai/providers/google-provider.ts](packages/server/api/src/app/ai/providers/google-provider.ts)
- [packages/server/api/src/app/ai/providers/index.ts](packages/server/api/src/app/ai/providers/index.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts](packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts](packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts)
- [packages/server/api/src/app/ai/providers/openai-provider.ts](packages/server/api/src/app/ai/providers/openai-provider.ts)
- [packages/server/api/src/app/ai/providers/openrouter-provider.ts](packages/server/api/src/app/ai/providers/openrouter-provider.ts)
- [packages/server/api/src/app/authentication/lib/zerobounce.ts](packages/server/api/src/app/authentication/lib/zerobounce.ts)
- [packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts](packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts)
- [packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts](packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts)
- [packages/server/api/src/app/flags/flag.module.ts](packages/server/api/src/app/flags/flag.module.ts)
- [packages/server/api/src/app/flags/flag.service.ts](packages/server/api/src/app/flags/flag.service.ts)
- [packages/server/api/src/app/flags/theme.ts](packages/server/api/src/app/flags/theme.ts)
- [packages/server/api/src/app/helper/system-validator.ts](packages/server/api/src/app/helper/system-validator.ts)
- [packages/server/api/src/app/helper/system/system-props.ts](packages/server/api/src/app/helper/system/system-props.ts)
- [packages/server/api/src/app/helper/system/system.ts](packages/server/api/src/app/helper/system/system.ts)
- [packages/server/api/test/helpers/describe-with-auth.ts](packages/server/api/test/helpers/describe-with-auth.ts)
- [packages/server/api/test/helpers/test-context.ts](packages/server/api/test/helpers/test-context.ts)
- [packages/server/api/test/integration/ce/flags/flags.test.ts](packages/server/api/test/integration/ce/flags/flags.test.ts)
- [packages/server/api/test/integration/cloud/authn/federated-authn.test.ts](packages/server/api/test/integration/cloud/authn/federated-authn.test.ts)
- [packages/server/api/test/integration/ee/flags/flags.test.ts](packages/server/api/test/integration/ee/flags/flags.test.ts)
- [packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts](packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts)
- [packages/server/api/test/unit/app/authentication/zerobounce.test.ts](packages/server/api/test/unit/app/authentication/zerobounce.test.ts)
- [packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts](packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts)
- [packages/web/src/features/agents/ai-model/hooks.ts](packages/web/src/features/agents/ai-model/hooks.ts)
- [packages/web/src/features/agents/ai-providers.ts](packages/web/src/features/agents/ai-providers.ts)
- [packages/web/src/features/platform-admin/api/ai-provider-api.ts](packages/web/src/features/platform-admin/api/ai-provider-api.ts)

</details>



This page details the runtime configuration architecture of Activepieces, covering environment property declarations (`AP_*`), validation mechanics, flag distribution (`flagService` and enterprise hooks), platform theming, and anti-abuse verification during user registration.

---

## 1. System Properties (`AP_*`) and Environment Configuration

Activepieces manages server configuration using environment variables prefixed with `AP_`. These properties are parsed, typed, and retrieved via the central `system` utility service and declared within the `AppSystemProp` enumeration.

The configuration keys include options for database connectivity, rate limiting, execution mode, Sentry integration, webhook limits, LLM keys, and security settings.

- **Definition of Properties**: All available environment configuration options are enumerated in `[packages/server/api/src/app/helper/system/system-props.ts:6-149]()`.
- **System Accessor**: The runtime utility `system` (`[packages/server/api/src/app/helper/system/system.ts:74-172]()`) provides typed getters such as `system.get()`, `system.getNumber()`, `system.getBoolean()`, and `system.getList()`. It falls back to preset default values if an environment variable is omitted (`[packages/server/api/src/app/helper/system/system.ts:13-71]()`).

Sources:
- `[packages/server/api/src/app/helper/system/system-props.ts:1-149]()`
- `[packages/server/api/src/app/helper/system/system.ts:1-172]()`

---

## 2. System Validator and Format Checks

To prevent invalid startup configurations, Activepieces runs strict validation logic against defined system properties using `system-validator.ts`. 

### Key Validator Functions
- `enumValidator<T>(enumValues: T[])`: Ensures string properties match allowed enum options (`[packages/server/api/src/app/helper/system-validator.ts:16-21]()`).
- `booleanValidator`: Restricts values to `'true'` or `'false'` (`[packages/server/api/src/app/helper/system-validator.ts:23-26]()`).
- `numberValidator` / `positiveIntegerValidator` / `positiveFiniteNumberValidator`: Enforces numeric boundaries (`[packages/server/api/src/app/helper/system-validator.ts:28-46]()`).
- `boundedNumberValidator`: Validates integers fall within strict minimum and maximum constraints (`[packages/server/api/src/app/helper/system-validator.ts:48-54]()`).
- `urlValidator`: Asserts strings are valid `http:` or `https:` URIs (`[packages/server/api/src/app/helper/system-validator.ts:61-72]()`).
- `assertMcpUrlHasDistinctHost`: Checks that `AP_MCP_URL` and `AP_FRONTEND_URL` do not share overlapping hostnames improperly (`[packages/server/api/src/app/helper/system-validator.ts:74-93]()`).

```mermaid
title: "System Configuration Validation Pipeline"

graph TD
    Env["Process Environment Variables"] --> ValMap["systemPropValidators Map"]
    ValMap --> CheckEnum["enumValidator()"]
    ValMap --> CheckBool["booleanValidator()"]
    ValMap --> CheckNum["numberValidator()"]
    ValMap --> CheckUrl["urlValidator()"]
    CheckUrl --> McpCheck["assertMcpUrlHasDistinctHost()"]
    McpCheck --> Valid["Valid Configuration State"]
```

Sources:
- `[packages/server/api/src/app/helper/system-validator.ts:1-145]()`

---

## 3. Flag Service and Enterprise Flag Hooks

Application flags are exposed to the frontend and workers via `flagService`. These flags determine runtime features such as auth providers enabled, execution data retention days, current platform edition, and UI branding toggles.

### Core Flag Service (`flag.service.ts`)
The `flagService` (`[packages/server/api/src/app/flags/flag.service.ts:23-181]()`) aggregates database-persisted flags with environment variables injected via `system.get(...)`. It compiles core flags including `ApFlagId.EDITION`, `ApFlagId.ENVIRONMENT`, `ApFlagId.THEME`, and execution timeouts.

### Enterprise Flag Hooks (`enterprise-flags.hooks.ts`)
In Enterprise (EE) or Cloud editions, `enterpriseFlagsHooks` intercepts flag requests to dynamically inject tenant-specific platform plans, custom domains, SSO configurations, and appearance overrides based on the request principal's platform context (`[packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts:14-70]()`).

```mermaid
title: "Flag Service and Enterprise Hook Resolution"

graph TD
    Req["API Request for /v1/flags"] --> FlagSvc["flagService.getAll()"]
    FlagSvc --> BaseFlags["Load Base CE Flags"]
    BaseFlags --> HookCheck{"Enterprise Edition Enabled?"}
    HookCheck -->|Yes| EEHook["enterpriseFlagsHooks.modify()"]
    EEHook --> PlatformLookup["platformService.getOneWithPlanOrThrow()"]
    PlatformLookup --> Override["Inject Tenant Plan, Theme & SSO Flags"]
    HookCheck -->|No| ReturnFlags["Return CE Base Flags"]
    Override --> ReturnFlags
```

Sources:
- `[packages/server/api/src/app/flags/flag.service.ts:1-181]()`
- `[packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts:1-71]()`

---

## 4. Theming Architecture

The theming subsystem allows platform administrators to customize the visual appearance of the application. 

- **Default Theme**: Defined in `[packages/server/api/src/app/flags/theme.ts:1-1()]`, providing fallback primary colors, brand names, and logo configurations.
- **Enterprise Appearance**: Enterprise tenants can persist distinct branding configurations stored against the platform entity (e.g., via `appearanceHelper.getTheme()`), which overrides default settings dynamically during flag generation (`[packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts:44-47]()`).

Sources:
- `[packages/server/api/src/app/flags/theme.ts:1-1]()`
- `[packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts:44-47]()`

---

## 5. Anti-Abuse and ZeroBounce Signup Verification

To protect open signups against disposable or fraudulent email accounts, Activepieces integrates with ZeroBounce (`zerobounce.ts`).

- **Verification Logic**: When open signups are enabled (`ALLOW_OPEN_SIGN_UP`), registration endpoints query ZeroBounce using `ZEROBOUNCE_API_KEY` (`[packages/server/api/src/app/helper/system/system-props.ts:137-137]()`) to validate email deliverability and filter out invalid or disposable addresses.

Sources:
- `[packages/server/api/src/app/authentication/lib/zerobounce.ts:1-1]()`
- `[packages/server/api/src/app/helper/system/system-props.ts:135-139]()`

---

# Page: Pieces Framework

# Pieces Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [packages/pieces/community/aiprise/package.json](packages/pieces/community/aiprise/package.json)
- [packages/pieces/community/aiprise/src/index.ts](packages/pieces/community/aiprise/src/index.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts](packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts)
- [packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts](packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/pieces/framework/package.json](packages/pieces/framework/package.json)
- [packages/pieces/framework/src/lib/action/action.ts](packages/pieces/framework/src/lib/action/action.ts)
- [packages/pieces/framework/src/lib/context/versioning.ts](packages/pieces/framework/src/lib/context/versioning.ts)
- [packages/pieces/framework/src/lib/piece-metadata.ts](packages/pieces/framework/src/lib/piece-metadata.ts)
- [packages/pieces/framework/src/lib/piece.ts](packages/pieces/framework/src/lib/piece.ts)
- [packages/pieces/framework/src/lib/trigger/trigger.ts](packages/pieces/framework/src/lib/trigger/trigger.ts)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)

</details>



The Pieces Framework is Activepieces' type-safe TypeScript plugin system that enables extensible integrations with external services. It provides a standardized API for defining authentication schemes, actions (steps that execute operations), and triggers (events that start flows). The framework supports hundreds of community-contributed pieces published as independent npm packages, allowing them to be versioned, distributed, and updated independently of the core platform [README.md:63-65]().

**Scope**: This page provides a high-level overview of the pieces plugin architecture, core APIs (`createPiece`, `createAction`, `createTrigger`), metadata, and installation/sync services. For deep technical details, see the child pages below:
- **Creating Custom Pieces** ([Creating Custom Pieces](#5.1)) — CLI commands, TypeScript implementation, building, publishing, and validation scripts.
- **Authentication and Connection Management** ([Authentication and Connection Management](#5.2)) — `PieceAuth` types (`SecretText`, `OAuth2`, `CustomAuth`), validation, and credential storage.
- **Action and Trigger Types** ([Action and Trigger Types](#5.3)) — Property types, action execution context, and trigger hooks (`onEnable`, `onDisable`, `run`).
- **AI Integration** ([AI Integration](#5.4)) — AI SDK integration, provider strategies, model tiers, and MCP support.
- **Notable Community Pieces** ([Notable Community Pieces](#5.5)) — Real-world patterns from Slack, Google Sheets, Stripe, and other core integrations.

---

## Architecture Overview

The pieces framework acts as an abstraction layer between the flow execution engine and external APIs. Pieces are structured TypeScript packages that declare metadata, authentication requirements, input properties, and execution handlers.

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual integration components to their corresponding TypeScript class and function implementations within the framework codebase.

```mermaid
graph TB
    subgraph "Piece Definition Space"
        PieceDef["createPiece()<br/>(packages/pieces/framework/src/lib/piece.ts)"]
        Auth["PieceAuthProperty<br/>(packages/pieces/framework/src/lib/property/authentication.ts)"]
        Actions["createAction()<br/>(packages/pieces/framework/src/lib/action/action.ts)"]
        Triggers["createTrigger()<br/>(packages/pieces/framework/src/lib/trigger/trigger.ts)"]
    end
    
    subgraph "Framework Package"
        Framework["@activepieces/pieces-framework<br/>(packages/pieces/framework/package.json)"]
        Types["PieceMetadataModel<br/>(packages/pieces/framework/src/lib/piece-metadata.ts)"]
    end
    
    subgraph "Runtime & Installation Services"
        InstallService["pieceInstallService<br/>(packages/server/api/src/app/pieces/piece-install-service.ts)"]
        ExecutionContext["ActionContext / TriggerContext"]
    end
    
    PieceDef --> Framework
    Auth --> Framework
    Actions --> Framework
    Triggers --> Framework
    
    Framework --> Types
    InstallService --> ExecutionContext
```

**Sources**: [packages/pieces/framework/src/lib/piece.ts:78-103](), [packages/pieces/framework/src/lib/piece-metadata.ts:13-29](), [packages/pieces/framework/src/lib/action/action.ts:71-100](), [packages/pieces/framework/src/lib/trigger/trigger.ts:122-151](), [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]()

---

## Core APIs and Abstractions

The framework exposes a set of core builder functions to define pieces in a type-safe manner:

1. **`createPiece`**: Initializes a piece container specifying display metadata, authentication schemas, categories, authors, and arrays of actions and triggers [packages/pieces/framework/src/lib/piece.ts:78-103]().
2. **`createAction`**: Defines an executable unit of work with input properties, error-handling configurations, and a `run` handler [packages/pieces/framework/src/lib/action/action.ts:71-100]().
3. **`createTrigger`**: Defines event-driven or polling triggers, registering lifecycle hooks such as `onEnable`, `onDisable`, and `run` [packages/pieces/framework/src/lib/trigger/trigger.ts:122-151]().

---

## Piece Installation and Synchronization

Pieces can be loaded from official registries or installed dynamically as custom archives via the backend service layer [packages/server/api/src/app/pieces/piece-install-service.ts:13-62](). The `pieceInstallService` manages uploading piece archives, extracting metadata via isolated worker job executions (`WorkerJobType.EXECUTE_EXTRACT_PIECE_INFORMATION`), and registering metadata into the database [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]().

**Sources**: [packages/server/api/src/app/pieces/piece-install-service.ts:13-62]()

---

## Child Pages & Detailed Topics

- **[Creating Custom Pieces](#5.1)**: Step-by-step guide for piece development, CLI commands, building, and publishing workflows.
- **[Authentication and Connection Management](#5.2)**: Details on `PieceAuth` types (`SecretText`, `OAuth2`, `CustomAuth`) and credential storage.
- **[Action and Trigger Types](#5.3)**: Property types, action execution context, and trigger strategies (`POLLING` vs `WEBHOOK`).
- **[AI Integration](#5.4)**: AI SDK integration, model tiers, and Model Context Protocol (MCP) support.
- **[Notable Community Pieces](#5.5)**: Survey of heavily-maintained community pieces illustrating real-world integration patterns.

**Sources**: [README.md:51-67]()

---

# Page: Creating Custom Pieces

# Creating Custom Pieces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/crowdin-pr-merger.yml](.github/workflows/crowdin-pr-merger.yml)
- [.github/workflows/e2e-tests-checkly.yml](.github/workflows/e2e-tests-checkly.yml)
- [.github/workflows/generate-translations.yml](.github/workflows/generate-translations.yml)
- [.github/workflows/release-pieces.yml](.github/workflows/release-pieces.yml)
- [.github/workflows/reusable-finalize-translations-pr.yml](.github/workflows/reusable-finalize-translations-pr.yml)
- [.github/workflows/reusable-generate-translations-shard.yml](.github/workflows/reusable-generate-translations-shard.yml)
- [.github/workflows/validate-publishable-packages.yml](.github/workflows/validate-publishable-packages.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [.npmrc](.npmrc)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/pieces/community/figma/package.json](packages/pieces/community/figma/package.json)
- [packages/pieces/community/figma/src/i18n/translation.json](packages/pieces/community/figma/src/i18n/translation.json)
- [packages/pieces/community/figma/src/index.ts](packages/pieces/community/figma/src/index.ts)
- [packages/pieces/community/figma/src/lib/actions/comment-reactions.ts](packages/pieces/community/figma/src/lib/actions/comment-reactions.ts)
- [packages/pieces/community/figma/src/lib/actions/delete-comment.ts](packages/pieces/community/figma/src/lib/actions/delete-comment.ts)
- [packages/pieces/community/figma/src/lib/actions/export-node-images.ts](packages/pieces/community/figma/src/lib/actions/export-node-images.ts)
- [packages/pieces/community/figma/src/lib/actions/get-comments.ts](packages/pieces/community/figma/src/lib/actions/get-comments.ts)
- [packages/pieces/community/figma/src/lib/actions/get-current-user.ts](packages/pieces/community/figma/src/lib/actions/get-current-user.ts)
- [packages/pieces/community/figma/src/lib/auth.ts](packages/pieces/community/figma/src/lib/auth.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [tools/scripts/pieces/check-pieces-heap.ts](tools/scripts/pieces/check-pieces-heap.ts)
- [tools/scripts/pieces/find-changed-pieces.ts](tools/scripts/pieces/find-changed-pieces.ts)
- [tools/scripts/pieces/heap-check-child.mjs](tools/scripts/pieces/heap-check-child.mjs)
- [tools/scripts/pieces/publish-piece.ts](tools/scripts/pieces/publish-piece.ts)
- [tools/scripts/pieces/publish-pieces-to-npm.ts](tools/scripts/pieces/publish-pieces-to-npm.ts)
- [tools/scripts/pieces/update-pieces-metadata.ts](tools/scripts/pieces/update-pieces-metadata.ts)
- [tools/scripts/utils/package-pre-publish-checks.ts](tools/scripts/utils/package-pre-publish-checks.ts)
- [tools/scripts/utils/piece-script-utils.ts](tools/scripts/utils/piece-script-utils.ts)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)
- [tools/scripts/validate-publishable-packages.ts](tools/scripts/validate-publishable-packages.ts)

</details>



## Purpose and Scope

This document provides a technical guide for developing custom pieces (integrations) for the Activepieces platform. A piece is a self-contained TypeScript module that exposes actions and triggers to the flow builder. This guide covers the development workflow, piece anatomy, authentication patterns, property types, CLI scaffolding commands, validation scripts, and the build/publish pipelines.

Activepieces pieces are self-contained bundles written in TypeScript, offering a type-safe framework and supporting features like hot reloading for local development. Note that `@activepieces/shared`, `pieces-common`, and `pieces-framework` are bundled and inlined at build time rather than published separately to npm. [.github/workflows/release-pieces.yml:51-53](), [tools/scripts/utils/piece-script-utils.ts:28-30]()

---

## Piece Structure and Anatomy

A piece is defined using the `createPiece()` factory function from `@activepieces/pieces-framework`. The structure consists of metadata, authentication configuration, actions array, and triggers array.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        PieceFile["packages/pieces/community/trello/src/index.ts"]
        CreatePiece["createPiece()"]
        Auth["PieceAuth"]
        Actions["actions[]"]
        Triggers["triggers[]"]
        Metadata["PieceMetadata"]
    end
    
    subgraph "NaturalLanguageSpace"
        NaturalPiece["Piece Definition Structure"]
        NaturalAction["Action/Trigger Structure"]
    end
    
    NaturalPiece --> PieceFile
    PieceFile --> CreatePiece
    CreatePiece --> Auth
    CreatePiece --> Actions
    CreatePiece --> Triggers
    CreatePiece --> Metadata
```
Sources: [packages/pieces/framework/src/lib/piece.ts:78-103](), [packages/pieces/framework/src/lib/piece.ts:15-19]()

### Example Piece Structure: Trello

The Trello piece demonstrates the standard structure for a community integration:

| Component | Implementation | Line Reference |
|-----------|---------------|----------------|
| Package Name | `@activepieces/piece-trello` | [packages/pieces/community/trello/package.json:2]() |
| Piece Auth | Defined in `trelloAuth` | [packages/pieces/community/trello/src/index.ts:11]() |
| Actions | `[trelloCreateCard, trelloUpdateCard, ...]` | [packages/pieces/community/trello/src/index.ts:17]() |
| Triggers | `[trelloNewCard, trelloCardMoved, ...]` | [packages/pieces/community/trello/src/index.ts:25]() |

Sources: [packages/pieces/community/trello/package.json:1-20](), [packages/pieces/community/trello/src/index.ts:1-35]()

---

## Development Workflow with CLI

The platform provides a dedicated CLI package located in `packages/cli` for scaffolding and managing pieces, actions, and triggers. These commands are executed via commander-based structures [packages/cli/src/index.ts:1-57]().

### CLI Commands Reference

| Command | Purpose | Code Entity |
|---------|---------|-------------|
| `pieces create` | Scaffold a new piece | `createPieceCommand` [packages/cli/src/lib/commands/create-piece.ts:207-210]() |
| `actions create` | Add an action to existing piece | `createActionCommand` [packages/cli/src/index.ts:29-29]() |
| `triggers create` | Add a trigger to existing piece | `createTriggerCommand` [packages/cli/src/index.ts:34-34]() |
| `pieces sync` | Sync piece registrations | `syncPieceCommand` [packages/cli/src/index.ts:19-19]() |

### Piece Project Scaffolding

When running `pieces create`, the CLI validates the piece and package names against strict naming patterns, ensures the directory does not already exist, and scaffolds the following structure [packages/cli/src/lib/commands/create-piece.ts:7-188]():

```
packages/pieces/community/[piece-name]/
├── src/
│   ├── index.ts              # Main entry point with createPiece()
│   ├── lib/                  # Action and trigger modules
│   └── i18n/                 # Translation dictionaries
├── package.json              # Package metadata and workspace dependencies
├── tsconfig.json             # TypeScript root configuration
├── tsconfig.lib.json         # Library-specific build config
└── .eslintrc.json            # ESLint rules restricting forbidden imports
```
Sources: [packages/cli/src/lib/commands/create-piece.ts:48-187]()

---

## Piece Definition API

The `createPiece` function takes a `CreatePieceParams` object to define the integration.

```mermaid
classDiagram
    class Piece {
        +string displayName
        +string logoUrl
        +string[] authors
        +Action[] actions
        +Trigger[] triggers
        +PieceAuthProperty auth
        +metadata() PieceMetadata
        +getAction(name) Action
        +getTrigger(name) Trigger
    }
    class CreatePieceParams {
        +string displayName
        +string logoUrl
        +string[] authors
        +Action[] actions
        +Trigger[] triggers
        +PieceAuthProperty auth
    }
    Piece <.. createPiece : returns
    CreatePieceParams ..> createPiece : input
```
Sources: [packages/pieces/framework/src/lib/piece.ts:15-76](), [packages/pieces/framework/src/lib/piece.ts:105-120]()

---

## Building, Packaging, and Validation Scripts

Pieces are built using TypeScript and bundled for distribution via TurboRepo and custom scripts located in `tools/scripts`.

### Build Pipeline

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        TSC["tsc -p tsconfig.lib.json"]
        CP["cp package.json dist/"]
        Pack["buildPiece() in packages/cli/src/lib/utils/piece-utils.ts"]
    end
    
    subgraph "NaturalLanguageSpace"
        NatBuild["TypeScript Compilation"]
        NatPack["Package Bundling"]
    end
    
    NatBuild --> TSC
    TSC --> CP
    NatPack --> Pack
```
Sources: [packages/cli/src/lib/commands/create-piece.ts:79-80](), [packages/cli/src/lib/utils/piece-utils.ts:51-66]()

### Validation Scripts

Before publishing or CI merges, publishable packages undergo pre-publish checks defined in `tools/scripts/validate-publishable-packages.ts` and `tools/scripts/utils/package-pre-publish-checks.ts`. These scripts verify package structure, heap usage (`tools/scripts/pieces/check-pieces-heap.ts`), and metadata integrity.

Sources: [tools/scripts/validate-publishable-packages.ts:14-27](), [.github/workflows/validate-publishable-packages.yml:42-72]()

---

## Publishing Workflow and Metadata Synchronization

Activepieces uses the GitHub Action workflow `release-pieces.yml` to automate the publishing of pieces to npmjs.com and synchronizing metadata with the Cloud API [-.github/workflows/release-pieces.yml:1-105]().

### Release Workflow

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions (.github/workflows/release-pieces.yml)"
    participant Script as "find-changed-pieces.ts"
    participant Turbo as "TurboRepo build"
    participant NPM as "publish-pieces-to-npm.ts"
    participant Cloud as "update-pieces-metadata.ts"

    GH->>Script: "Find changed pieces via git diff"
    Script-->>GH: "Return TURBO_FILTER and CHANGED_DIRS"
    GH->>Turbo: "npx turbo run build"
    GH->>NPM: "Publish packages to npm"
    GH->>Cloud: "Update cloud piece metadata"
```
Sources: [.github/workflows/release-pieces.yml:54-97](), [tools/scripts/utils/piece-script-utils.ts:136-150]()

---

## Internationalization (i18n) and Translation Generation

Pieces support localized strings via translation files generated by CLI commands and synchronized through Crowdin.

### Translation Commands and Workflow

- **Generation per piece**: `generate-translation-file` reads compiled modules, extracts translateable paths via `pieceTranslation`, and writes `src/i18n/translation.json` [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts:46-87]().
- **Batch generation**: `generate-translation-file-for-all-pieces` processes community and core pieces sharded across CI runners [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts:96-117]().
- **Crowdin Auto-Merge**: The `crowdin-pr-merger.yml` workflow merges translation PRs from the localization bot [.github/workflows/crowdin-pr-merger.yml:1-193]().

Sources: [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts:1-117](), [.github/workflows/crowdin-pr-merger.yml:1-57]()

---

# Page: Authentication and Connection Management

# Authentication and Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.husky/commit-msg](.husky/commit-msg)
- [.husky/pre-push](.husky/pre-push)
- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [commitlint.config.js](commitlint.config.js)
- [packages/core/ai-providers/package.json](packages/core/ai-providers/package.json)
- [packages/ee/embed-sdk/webpack.config.js](packages/ee/embed-sdk/webpack.config.js)
- [packages/pieces/community/http-oauth2/package.json](packages/pieces/community/http-oauth2/package.json)
- [packages/pieces/community/http-oauth2/src/i18n/de.json](packages/pieces/community/http-oauth2/src/i18n/de.json)
- [packages/pieces/community/http-oauth2/src/i18n/es.json](packages/pieces/community/http-oauth2/src/i18n/es.json)
- [packages/pieces/community/http-oauth2/src/i18n/fr.json](packages/pieces/community/http-oauth2/src/i18n/fr.json)
- [packages/pieces/community/http-oauth2/src/i18n/ja.json](packages/pieces/community/http-oauth2/src/i18n/ja.json)
- [packages/pieces/community/http-oauth2/src/i18n/nl.json](packages/pieces/community/http-oauth2/src/i18n/nl.json)
- [packages/pieces/community/http-oauth2/src/i18n/pt.json](packages/pieces/community/http-oauth2/src/i18n/pt.json)
- [packages/pieces/community/http-oauth2/src/i18n/ru.json](packages/pieces/community/http-oauth2/src/i18n/ru.json)
- [packages/pieces/community/http-oauth2/src/i18n/translation.json](packages/pieces/community/http-oauth2/src/i18n/translation.json)
- [packages/pieces/community/http-oauth2/src/i18n/zh.json](packages/pieces/community/http-oauth2/src/i18n/zh.json)
- [packages/pieces/community/http-oauth2/src/index.ts](packages/pieces/community/http-oauth2/src/index.ts)
- [packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts](packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts)
- [packages/server/api/package.json](packages/server/api/package.json)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/event-destinations/event-destinations.service.ts](packages/server/api/src/app/event-destinations/event-destinations.service.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/src/main.ts](packages/server/api/src/main.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts](packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/esbuild.config.mjs](packages/server/engine/esbuild.config.mjs)
- [packages/server/engine/package.json](packages/server/engine/package.json)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/server/engine/vitest.config.ts](packages/server/engine/vitest.config.ts)
- [packages/server/utils/package.json](packages/server/utils/package.json)
- [packages/server/utils/src/index.ts](packages/server/utils/src/index.ts)
- [packages/server/utils/src/system-usage.ts](packages/server/utils/src/system-usage.ts)
- [packages/server/utils/test/system-usage.test.ts](packages/server/utils/test/system-usage.test.ts)
- [packages/server/worker/src/lib/main.ts](packages/server/worker/src/lib/main.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)
- [packages/web/package.json](packages/web/package.json)
- [turbo.json](turbo.json)

</details>



This document describes how pieces define, validate, and use authentication credentials within the Activepieces platform. It covers the `PieceAuth` API, connection validation patterns, credential storage mechanisms, token refresh routines, and scoping strategies.

---

## Overview

The pieces framework provides a standardized authentication system. When a piece requires credentials (API keys, OAuth2 tokens, custom authentication), it declares its requirements using `PieceAuth` properties in the `createPiece` call [packages/pieces/framework/src/lib/piece.ts:15-30](). These credentials are stored as connections in the database and injected into actions and triggers at runtime via `appConnectionService` [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:34-119]().

### Key Components

| Component | Role | Source |
|-----------|------|--------|
| `PieceAuth` | Framework classes used by piece developers to define auth requirements. | `packages/pieces/framework/src/lib/piece.ts` |
| `AppConnection` | The database entity representing a stored credential. | `packages/server/api/src/app/app-connection/app-connection.entity.ts` |
| `appConnectionService` | Backend service managing CRUD, encryption, and validation. | `packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts` |
| `appConnectionHandler` | Handles complex operations like token refreshing. | `packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts` |
| `oauth2Util` | Specialized logic for building authorization URLs and formatting OAuth2 responses. | `packages/server/api/src/app/app-connection/app-connection-service/oauth2/oauth2-util.ts` |

**Sources**: [packages/pieces/framework/src/lib/piece.ts:15-30](), [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:34-119](), [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts:21-90]()

---

## PieceAuth Types

The framework supports several authentication strategies, defined in `packages/pieces/framework`. A piece can define a single `auth` property or an array of supported auth types.

### Diagram: PieceAuth Code Entity Space

This diagram bridges natural language authentication concepts to specific classes and properties in the `pieces-framework` package.

```mermaid
classDiagram
    class PieceAuthProperty {
        <<interface>>
        +type: PropertyType
        +displayName: string
        +description: string
        +required: boolean
        +validate(auth)
        +getConnectionIdentifier()
    }

    class SecretTextProperty {
        +type: SECRET_TEXT
        +placeholder: string
    }

    class OAuth2Property {
        +type: OAUTH2
        +authUrl: string
        +tokenUrl: string
        +scope: string[]
        +pkce: boolean
        +pkceMethod: "plain" | "S256"
    }

    class CustomAuthProperty {
        +type: CUSTOM_AUTH
        +props: PiecePropertyMap
        +onRefreshToken()
    }

    PieceAuthProperty <|-- SecretTextProperty
    PieceAuthProperty <|-- OAuth2Property
    PieceAuthProperty <|-- CustomAuthProperty

    class Piece {
        +auth: PieceAuthProperty | PieceAuthProperty[]
        +metadata() PieceMetadata
        +getContextInfo()
    }

    Piece o-- PieceAuthProperty
```

**Sources**: [packages/pieces/framework/src/lib/piece-metadata.ts:13-49](), [packages/pieces/framework/src/lib/piece.ts:78-103](), [packages/pieces/framework/src/lib/property/authentication.ts:1-100]()

---

## Connection Validation and Revalidation

When a user saves or updates a connection in the UI, `appConnectionService` invokes validation through the execution engine [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:57-63]().

### Data Flow: Connection Upsert and Validation

```mermaid
sequenceDiagram
    participant UI as "appConnectionController"
    participant Service as "appConnectionService"
    participant SM as "secretManagersService"
    participant Engine as "Engine (Worker)"
    participant DB as "AppConnectionEntity"

    UI->>Service: upsert(params)
    Service->>SM: resolveObject(value)
    Service->>Service: validateConnectionValue()
    Note over Service: Invokes WorkerJobType.VALIDATE_AUTH
    Service->>Engine: submitAndWaitForResponse()
    Engine-->>Service: ExecuteValidateAuthResponse
    Service->>Service: encryptObject(value)
    Service->>DB: upsert(connection, ['id'])
    DB-->>Service: Saved Entity
    Service-->>UI: AppConnectionWithoutSensitiveData
```

**Sources**: [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:35-119](), [packages/server/api/src/app/app-connection/app-connection.controller.ts:17-51]()

### Key Functions
- `upsert`: Resolves secrets, runs `validateConnectionValue`, encrypts values via `encryptUtils`, and persists the connection [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:35-119]().
- `revalidate`: Manually triggers validation checks for an existing connection ID [packages/server/api/src/app/app-connection/app-connection.controller.ts:107-113]().

**Sources**: [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:35-119](), [packages/server/api/src/app/app-connection/app-connection.controller.ts:107-113]()

---

## Encrypted Credential Storage

Credentials are never stored in plain text. 

### Storage Mechanisms
- **Encryption at Rest**: The `appConnectionService` uses `encryptUtils.encryptObject` on connection values before saving them to `AppConnectionEntity` [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:65-68]().
- **Secret Managers Integration**: External secret managers (such as AWS Secrets Manager or 1Password SDK) can be resolved using `secretManagersService.resolveObject` during the upsert phase [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:58]().
- **Sensitive Data Stripping**: `removeSensitiveData` removes passwords, client secrets, and keys before returning objects to the frontend [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:448-463]().

**Sources**: [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:58-68](), [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:448-463]()

---

## Token Refresh and OAuth2 Management

Activepieces handles authorization URL generation, PKCE parameter creation, and token refreshing.

### OAuth2 Utilities
- `oauth2Util.buildAuthorizationUrl`: Generates authorization URLs, incorporating PKCE parameters (`code_challenge`, `code_verifier`) and requested scopes [packages/server/api/src/app/app-connection/app-connection-service/oauth2/oauth2-util.ts:157-168]().
- `appConnectionHandler.refresh`: Handles token renewal. For standard OAuth2, it calls `oauth2Handler`. For `CUSTOM_AUTH`, it delegates to the engine via `WorkerJobType.EXECUTE_TOKEN_REFRESH` to run the piece's `onRefreshToken` logic inside the sandbox [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts:64-118]().

**Sources**: [packages/server/api/src/app/app-connection/app-connection-service/oauth2/oauth2-util.ts:96-182](), [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts:64-118]()

---

## Global vs Project Scope

Connections can be scoped differently depending on accessibility and multi-tenancy rules:
- `AppConnectionScope.PROJECT`: Tied to a specific project and accessible only within that project context [packages/server/api/src/app/app-connection/app-connection.controller.ts:26]().
- `AppConnectionScope.PLATFORM`: Global connections managed by platform administrators that can be shared across multiple projects within the platform [packages/server/api/src/app/app-connection/app-connection.controller.ts:144-151]().

**Sources**: [packages/server/api/src/app/app-connection/app-connection.controller.ts:26-35](), [packages/server/api/src/app/app-connection/app-connection.controller.ts:144-151]()

---

# Page: Action and Trigger Types

# Action and Trigger Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/pieces/community/aiprise/package.json](packages/pieces/community/aiprise/package.json)
- [packages/pieces/community/aiprise/src/index.ts](packages/pieces/community/aiprise/src/index.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/create-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts](packages/pieces/community/aiprise/src/lib/actions/get-additional-user-info.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-documents.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-business-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-input-data.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts](packages/pieces/community/aiprise/src/lib/actions/get-user-profile.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-result.ts)
- [packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts](packages/pieces/community/aiprise/src/lib/actions/get-verification-url.ts)
- [packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts](packages/pieces/community/aiprise/src/lib/actions/search-businesses.ts)
- [packages/pieces/community/google-sheets/package.json](packages/pieces/community/google-sheets/package.json)
- [packages/pieces/community/google-sheets/src/index.ts](packages/pieces/community/google-sheets/src/index.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/clear-sheet.ts](packages/pieces/community/google-sheets/src/lib/actions/clear-sheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/copy-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/copy-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-column.ts](packages/pieces/community/google-sheets/src/lib/actions/create-column.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-spreadsheet.ts](packages/pieces/community/google-sheets/src/lib/actions/create-spreadsheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/create-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-row-by-num.ts](packages/pieces/community/google-sheets/src/lib/actions/find-row-by-num.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/find-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/find-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/get-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/get-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts](packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts](packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/update-multiple-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/update-multiple-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/update-row.ts](packages/pieces/community/google-sheets/src/lib/actions/update-row.ts)
- [packages/pieces/community/google-sheets/src/lib/common/common.ts](packages/pieces/community/google-sheets/src/lib/common/common.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/helpers.ts](packages/pieces/community/google-sheets/src/lib/triggers/helpers.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-spreadsheet.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-spreadsheet.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-worksheet.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-worksheet.ts)
- [packages/pieces/framework/package.json](packages/pieces/framework/package.json)
- [packages/pieces/framework/src/lib/action/action.ts](packages/pieces/framework/src/lib/action/action.ts)
- [packages/pieces/framework/src/lib/context/versioning.ts](packages/pieces/framework/src/lib/context/versioning.ts)
- [packages/pieces/framework/src/lib/piece-metadata.ts](packages/pieces/framework/src/lib/piece-metadata.ts)
- [packages/pieces/framework/src/lib/piece.ts](packages/pieces/framework/src/lib/piece.ts)
- [packages/pieces/framework/src/lib/trigger/trigger.ts](packages/pieces/framework/src/lib/trigger/trigger.ts)

</details>



This page explains the pieces framework API for defining actions and triggers. It covers property types used for user inputs (`LongText`, `Number`, `Dropdown`, `DynamicProperties`), the execution context provided to action handlers, trigger lifecycle hooks (`onEnable`, `onDisable`, `run`), and strategies including polling, webhooks, and app-webhooks.

## Property Types

Properties define the inputs that users configure when adding an action or trigger to a flow. The pieces framework provides several property types for different data input scenarios. All properties are created using static methods on the `Property` object from `@activepieces/pieces-framework` [packages/pieces/framework/package.json:1-24]().

### Basic Property Types & Advanced Inputs

| Property Type | Method | Purpose | Key Options |
|--------------|--------|---------|-------------|
| **ShortText** | `Property.ShortText()` | Single-line text input | `displayName`, `description`, `required` |
| **LongText** | `Property.LongText()` | Multi-line text input | `displayName`, `description`, `required` |
| **Number** | `Property.Number()` | Numeric input | `displayName`, `description`, `required`, `defaultValue` |
| **Dropdown** | `Property.Dropdown()` | Static or dynamic option selector | `options`, `refreshers`, `auth` |
| **DynamicProperties** | `Property.DynamicProperties()` | Conditional field rendering | `refreshers`, `props` |

**Example from Google Sheets Bulk Insert Action:**
[packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:64-93]() demonstrates static dropdown configuration for selecting input types:
```typescript
input_type: Property.StaticDropdown({
    displayName: 'Rows Data Format',
    description: 'Select the format of the input values to be added into the worksheet.',
    required: true,
    defaultValue: 'column_names',
    options: {
        options: [
            { value: 'csv', label: 'CSV' },
            { value: 'json', label: 'JSON' },
            { value: 'column_names', label: 'Column Names' },
        ],
    },
}),
```

**Sources:** [packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:64-93](), [packages/pieces/community/google-sheets/src/lib/actions/get-rows.ts:140-176]()

### Dynamic Properties Configuration

`Property.DynamicProperties()` enables dynamic rendering of form controls based on upstream inputs (such as choosing a spreadsheet or input format).

**Example from Google Sheets Dynamic Values:**
[packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:94-187]() shows how dynamic fields adapt based on `refreshers`:
```typescript
values: Property.DynamicProperties({
    auth: googleSheetsAuth,
    displayName: 'Values',
    required: true,
    refreshers: ['sheetId', 'spreadsheetId', 'input_type', 'headerRow'],
    props: async ({ auth, sheetId, spreadsheetId, input_type, headerRow }) => {
        // dynamically returns property map based on input_type (csv, json, column_names)
        const fields: DynamicPropsValue = {};
        // ...
        return fields;
    },
})
```

**Sources:** [packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:94-187]()

## Action Execution Context

When an action's `run` function is executed by the engine, it receives a `context` object containing the resolved authentication value (`context.auth`), user inputs (`context.propsValue`), and runtime stores.

**Title: Action Execution Data Flow**
```mermaid
graph TB
    subgraph "Code Entity Space"
        Engine["Engine Process"] -->|"Invokes"| ActionRunner["ActionRunner (insertRowAction.run)"]
        ActionRunner -->|"Reads"| CtxAuth["context.auth: GoogleSheetsAuthValue"]
        ActionRunner -->|"Reads"| CtxProps["context.propsValue: InsertRowProps"]
        ActionRunner -->|"Calls"| HttpClient["httpClient.sendRequest()"]
        HttpClient -->|"HTTPS POST"| GoogleAPI["https://sheets.googleapis.com"]
    end

    subgraph "Natural Language Space"
        UserConfig["User Configures Action in Builder UI"] -->|"Generates Payload"| FlowRun["Flow Run Execution"]
        FlowRun --> Engine
    end
```
*Sources:* [packages/pieces/framework/src/lib/action/action.ts:8-10](), [packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts:64-98]()

**Example from Google Sheets Add Row Action:**
[packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts:64-98]() demonstrates handling inputs and auth within `run`:
```typescript
async run({ propsValue, auth }) {
    const { values, spreadsheetId, sheetId, as_string, first_row_headers } = propsValue;
    if (!areSheetIdsValid(spreadsheetId, sheetId)) {
        throw new Error('Please select a spreadsheet and sheet first.');
    }
    const sheetName = await googleSheetsCommon.findSheetName(auth, spreadsheetId, Number(sheetId));
    // ...
    const res = await appendGoogleSheetValues({ auth, range: sheetName, spreadSheetId: spreadsheetId, ... });
    return { ...res.body, row: updatedRowNumber };
}
```

**Sources:** [packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts:64-98](), [packages/pieces/framework/src/lib/action/action.ts:8-10]()

## Trigger Hooks and Strategies

Triggers define flow entry points using lifecycle methods: `onEnable`, `onDisable`, `run`, `onRenew`, and `test`.

### Trigger Lifecycle Hooks
- `onEnable`: Executed when a flow is published. Used to register remote webhook subscriptions, set up polling stores, or configure push channels [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts:49-75]().
- `onDisable`: Executed when a flow is unpublished or disabled. Used to clean up webhook subscriptions [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts:76-87]().
- `run`: Executed when an incoming webhook payload or scheduled poll yields events, returning an array of items that trigger flow runs [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts:88-139]().

### Polling vs Webhook Strategies

Activepieces supports multiple trigger strategies:
1. **Polling**: Executes `run` periodically on a schedule. It compares current remote state against cached state stored via `context.store`.
2. **Webhook**: Registers a unique endpoint URL with an external service provider upon publishing (`onEnable`).
3. **App Webhook**: Uses multi-tenant application-level webhooks configured globally for a service integration.

**Title: Trigger Lifecycle Execution Flow**
```mermaid
sequenceDiagram
    participant Platform as Activepieces Platform
    participant Trigger as createTrigger (newRowAddedTrigger)
    participant Store as context.store
    participant ExtAPI as Google Drive API

    Note over Platform,ExtAPI: Flow Publication (onEnable)
    Platform->>Trigger: onEnable(context)
    Trigger->>ExtAPI: createFileNotification(webhookUrl)
    ExtAPI-->>Trigger: WebhookInformation (id, resourceId)
    Trigger->>Store: put("googlesheets_new_row_added", data)

    Note over Platform,ExtAPI: Webhook Event Arrives (run)
    ExtAPI->>Platform: POST /v1/webhooks/...
    Platform->>Trigger: run(context)
    Trigger->>Store: get(sheetId)
    Trigger->>ExtAPI: getWorkSheetValues()
    Trigger->>Store: put(sheetId, currentRowCount)
    Trigger-->>Platform: Array of New Row Items

    Note over Platform,ExtAPI: Flow Unpublishing (onDisable)
    Platform->>Trigger: onDisable(context)
    Trigger->>Store: get("googlesheets_new_row_added")
    Trigger->>ExtAPI: deleteFileNotification(id, resourceId)
```
*Sources:* [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts:49-165](), [packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts:100-164]()

**Sources:** [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts:49-189](), [packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts:93-165]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [brain/knowledge/ai-intelligence/ai-providers.md](brain/knowledge/ai-intelligence/ai-providers.md)
- [brain/knowledge/connections-auth/ce-authentication.md](brain/knowledge/connections-auth/ce-authentication.md)
- [brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md](brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md)
- [brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md](brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md)
- [brain/knowledge/engineering/ci-pr-review-hygiene.md](brain/knowledge/engineering/ci-pr-review-hygiene.md)
- [brain/knowledge/engineering/server-module-anatomy.md](brain/knowledge/engineering/server-module-anatomy.md)
- [brain/knowledge/memory.md](brain/knowledge/memory.md)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [docs/install/reference/breaking-changes.mdx](docs/install/reference/breaking-changes.mdx)
- [docs/install/reference/environment-variables.mdx](docs/install/reference/environment-variables.mdx)
- [package.json](package.json)
- [packages/core/shared/src/lib/core/flag/flag.ts](packages/core/shared/src/lib/core/flag/flag.ts)
- [packages/core/utils/test/ai-provider-credentials.test.ts](packages/core/utils/test/ai-provider-credentials.test.ts)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/pieces/community/claude/package.json](packages/pieces/community/claude/package.json)
- [packages/pieces/community/claude/src/i18n/de.json](packages/pieces/community/claude/src/i18n/de.json)
- [packages/pieces/community/claude/src/i18n/es.json](packages/pieces/community/claude/src/i18n/es.json)
- [packages/pieces/community/claude/src/i18n/fr.json](packages/pieces/community/claude/src/i18n/fr.json)
- [packages/pieces/community/claude/src/i18n/ja.json](packages/pieces/community/claude/src/i18n/ja.json)
- [packages/pieces/community/claude/src/i18n/nl.json](packages/pieces/community/claude/src/i18n/nl.json)
- [packages/pieces/community/claude/src/i18n/pt.json](packages/pieces/community/claude/src/i18n/pt.json)
- [packages/pieces/community/claude/src/i18n/ru.json](packages/pieces/community/claude/src/i18n/ru.json)
- [packages/pieces/community/claude/src/i18n/translation.json](packages/pieces/community/claude/src/i18n/translation.json)
- [packages/pieces/community/claude/src/i18n/zh.json](packages/pieces/community/claude/src/i18n/zh.json)
- [packages/pieces/community/claude/src/index.ts](packages/pieces/community/claude/src/index.ts)
- [packages/pieces/community/claude/src/lib/actions/count-tokens.ts](packages/pieces/community/claude/src/lib/actions/count-tokens.ts)
- [packages/pieces/community/claude/src/lib/actions/create-message-batch.ts](packages/pieces/community/claude/src/lib/actions/create-message-batch.ts)
- [packages/pieces/community/claude/src/lib/actions/extract-structured-data.ts](packages/pieces/community/claude/src/lib/actions/extract-structured-data.ts)
- [packages/pieces/community/claude/src/lib/actions/get-model.ts](packages/pieces/community/claude/src/lib/actions/get-model.ts)
- [packages/pieces/community/claude/src/lib/actions/send-prompt.ts](packages/pieces/community/claude/src/lib/actions/send-prompt.ts)
- [packages/pieces/community/claude/src/lib/common/common.ts](packages/pieces/community/claude/src/lib/common/common.ts)
- [packages/pieces/community/claude/test/models.test.ts](packages/pieces/community/claude/test/models.test.ts)
- [packages/server/api/src/app/ai/ai-provider-controller.ts](packages/server/api/src/app/ai/ai-provider-controller.ts)
- [packages/server/api/src/app/ai/ai-provider-service.ts](packages/server/api/src/app/ai/ai-provider-service.ts)
- [packages/server/api/src/app/ai/ai-provider.module.ts](packages/server/api/src/app/ai/ai-provider.module.ts)
- [packages/server/api/src/app/ai/providers/ai-provider.ts](packages/server/api/src/app/ai/providers/ai-provider.ts)
- [packages/server/api/src/app/ai/providers/anthropic-provider.ts](packages/server/api/src/app/ai/providers/anthropic-provider.ts)
- [packages/server/api/src/app/ai/providers/azure-provider.ts](packages/server/api/src/app/ai/providers/azure-provider.ts)
- [packages/server/api/src/app/ai/providers/bedrock-provider.ts](packages/server/api/src/app/ai/providers/bedrock-provider.ts)
- [packages/server/api/src/app/ai/providers/google-provider.ts](packages/server/api/src/app/ai/providers/google-provider.ts)
- [packages/server/api/src/app/ai/providers/index.ts](packages/server/api/src/app/ai/providers/index.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts](packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts](packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts)
- [packages/server/api/src/app/ai/providers/openai-provider.ts](packages/server/api/src/app/ai/providers/openai-provider.ts)
- [packages/server/api/src/app/ai/providers/openrouter-provider.ts](packages/server/api/src/app/ai/providers/openrouter-provider.ts)
- [packages/server/api/src/app/authentication/lib/zerobounce.ts](packages/server/api/src/app/authentication/lib/zerobounce.ts)
- [packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts](packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts)
- [packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts](packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts)
- [packages/server/api/src/app/flags/flag.module.ts](packages/server/api/src/app/flags/flag.module.ts)
- [packages/server/api/src/app/flags/flag.service.ts](packages/server/api/src/app/flags/flag.service.ts)
- [packages/server/api/src/app/flags/theme.ts](packages/server/api/src/app/flags/theme.ts)
- [packages/server/api/src/app/helper/system-validator.ts](packages/server/api/src/app/helper/system-validator.ts)
- [packages/server/api/src/app/helper/system/system-props.ts](packages/server/api/src/app/helper/system/system-props.ts)
- [packages/server/api/src/app/helper/system/system.ts](packages/server/api/src/app/helper/system/system.ts)
- [packages/server/api/test/helpers/describe-with-auth.ts](packages/server/api/test/helpers/describe-with-auth.ts)
- [packages/server/api/test/helpers/test-context.ts](packages/server/api/test/helpers/test-context.ts)
- [packages/server/api/test/integration/ce/flags/flags.test.ts](packages/server/api/test/integration/ce/flags/flags.test.ts)
- [packages/server/api/test/integration/cloud/authn/federated-authn.test.ts](packages/server/api/test/integration/cloud/authn/federated-authn.test.ts)
- [packages/server/api/test/integration/ee/flags/flags.test.ts](packages/server/api/test/integration/ee/flags/flags.test.ts)
- [packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts](packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts)
- [packages/server/api/test/unit/app/authentication/zerobounce.test.ts](packages/server/api/test/unit/app/authentication/zerobounce.test.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts](packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts)
- [packages/web/src/features/agents/ai-model/hooks.ts](packages/web/src/features/agents/ai-model/hooks.ts)
- [packages/web/src/features/agents/ai-providers.ts](packages/web/src/features/agents/ai-providers.ts)
- [packages/web/src/features/platform-admin/api/ai-provider-api.ts](packages/web/src/features/platform-admin/api/ai-provider-api.ts)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

This document details the AI integration architecture in Activepieces. It covers the centralized AI provider management system, AI provider strategies, dynamic model catalogs, tiered model selection, the core `@activepieces/piece-ai` package (actions such as `ask-ai`, summarize, classify, extract structured data, generate image, and run agent), native vendor pieces (OpenAI, Claude), and Model Context Protocol (MCP) support for agentic tool use.

For details on custom piece creation, see [Creating Custom Pieces](). For authentication standards, see [Authentication and Connection Management]().

---

## AI Architecture and Data Flow

Activepieces coordinates AI workflows through a centralized server-side provider registry, worker-side execution RPCs, and sandbox/engine runtimes. When a flow step invokes an AI action, the request is validated, authenticated against platform-configured or managed LLM credentials, and metered via the credit system.

```mermaid
graph TB
    subgraph "Engine / Flow Execution"
        EngineStep["Flow Step (AI Action)<br/>packages/server/engine/"]
        AIController["AI Execute Controller<br/>ai-execute-controller.ts"]
    end

    subgraph "Server Core (@activepieces/server-api)"
        AIProviderService["aiProviderService<br/>packages/server/api/src/app/ai/ai-provider-service.ts"]
        AIProviderRepo["AIProviderEntity<br/>PostgreSQL Storage"]
        ModelCatalog["modelCatalog & modelTierCatalog<br/>packages/server/utils/"]
    end

    subgraph "Worker & Sandbox"
        WorkerRpc["Worker AI RPC<br/>packages/server/worker/"]
        AiProviderImpl["AI Providers Strategy<br/>@activepieces/ai-providers"]
    end

    subgraph "External AI Endpoints"
        OpenAIAPI["OpenAI / Claude / OpenRouter API"]
    end

    EngineStep -->|POST /v1/ai/execute| AIController
    AIController --> AIProviderService
    AIProviderService --> AIProviderRepo
    AIProviderService --> ModelCatalog
    AIController -->|Enqueue Job| WorkerRpc
    WorkerRpc --> AiProviderImpl
    AiProviderImpl --> OpenAIAPI
```

**Sources**: [packages/server/api/src/app/ai/ai-provider-service.ts:41-48](), [packages/pieces/community/ai/package.json:7-17](), [brain/knowledge/ai-intelligence/ai-providers.md:10-18]()

---

## AI Provider Management & Strategies

The backend module under `packages/server/api/src/app/ai/` administers multi-tenant LLM keys and provider mappings [brain/knowledge/ai-intelligence/ai-providers.md:10-11]().

### Provider Entities and Scope

Platform administrators can configure global API keys and models stored in the `ai_provider` table via `AIProviderEntity` [brain/knowledge/ai-intelligence/ai-providers.md:10](). 

* **Platform vs Project Scope**: Keys can be scoped globally to a platform or filtered to specific projects using `projectScope` (`all | selected | except`) and `modelScope` (`all | selected`) [brain/knowledge/ai-intelligence/ai-providers.md:10]().
* **Encrypted Storage**: Credentials are encrypted at rest using AES-256 via `EncryptedObject` utilities [brain/knowledge/ai-intelligence/ai-providers.md:10]().
* **Supported Providers**: Activepieces supports over 20 provider adapters, including `openai`, `anthropic`, `google`, `azure`, `openrouter`, `bedrock`, `vertex`, `mistral`, `cohere`, OpenRouter-compatible custom providers, and the auto-provisioned `activepieces` provider [brain/knowledge/ai-intelligence/ai-providers.md:12]().

```mermaid
graph LR
    subgraph "AIProviderSchema"
        Entity["AIProviderEntity"]
        EncryptedAuth["Encrypted Auth Payload"]
        ProjectScoping["Project Scoping Filter"]
        ModelScoping["Model Scoping Filter"]
    end
    
    Entity --> EncryptedAuth
    Entity --> ProjectScoping
    Entity --> ModelScoping
```

**Sources**: [packages/server/api/src/app/ai/ai-provider-service.ts:1-20](), [brain/knowledge/ai-intelligence/ai-providers.md:10-12]()

### Managed Activepieces Provider & Credit Gating

When `aiCreditsEnabled` is active, Activepieces automatically provisions a managed `activepieces` provider backed by OpenRouter [brain/knowledge/ai-intelligence/ai-providers.md:7](). 
* **Credit Gating**: The credit check middleware `assertCreditsAndAppSumoNotExceeded` intercepts AI calls to verify Autumn billing credit balances or AppSumo limits before execution [brain/knowledge/ai-intelligence/ai-providers.md:18]().
* **Spend Guardrails**: Managed keys enforce a monthly spend limit (defaulting to $500/month) managed through `MANAGED_OPENROUTER_KEY_MONTHLY_LIMIT_USD` [brain/knowledge/ai-intelligence/ai-providers.md:23]().

**Sources**: [packages/server/api/src/app/ai/ai-provider-service.ts:29-35](), [brain/knowledge/ai-intelligence/ai-providers.md:7-18]()

---

## Model Catalog and Model Tiers

Activepieces decouples model definitions and tier routing from hardcoded piece definitions through centralized catalogs.

### Model Catalog (`models.dev`)
* **Metadata Caching**: Per-model metadata (context windows, maximum output tokens, release dates, per-million token pricing, tool-calling flags, and vision/reasoning capabilities) is sourced from `models.dev` [brain/knowledge/ai-intelligence/ai-providers.md:33-34]().
* **Single Accessor**: `modelCatalog.lookup({ provider, modelId })` handles asynchronous model resolution, caching results for 24 hours while deduplicating concurrent lookups and backing off for 5 minutes on CDN failures [brain/knowledge/ai-intelligence/ai-providers.md:37-39]().

### Model Tiers
The model tier file (`https://cdn.activepieces.com/ai/pricing.json`) organizes models into two distinct surfaces [brain/knowledge/ai-intelligence/ai-providers.md:48-56]():
1. **Flow Tiers (`tiers`, `defaultTierId`, `fastTierId`)**: Used by flow steps and agents [brain/knowledge/ai-intelligence/ai-providers.md:48]().
2. **Chat Tiers (`chatTiers`, `chatDefaultTierId`, `chatFastTierId`)**: Used by the platform chat assistant and agent builder [brain/knowledge/ai-intelligence/ai-providers.md:50]().

`modelTierCatalog.current(surface)` provides a synchronous accessor that refreshes in the background every 15 minutes [brain/knowledge/ai-intelligence/ai-providers.md:58-60]().

**Sources**: [brain/knowledge/ai-intelligence/ai-providers.md:31-67]()

---

## AI Pieces and Core Capabilities

The community AI piece (`@activepieces/piece-ai`) and dedicated vendor pieces provide high-level abstractions built on top of the Vercel AI SDK [packages/pieces/community/ai/package.json:1-17]().

### Core Actions in `@activepieces/piece-ai`

| Action | Description | Key Parameters |
|--------|-------------|----------------|
| `ask-ai` | General-purpose text generation and chat prompt processing. | `prompt`, `systemPrompt`, `model`, `temperature`, `memoryKey` |
| `summarize` | Summarizes long-form text or documents into structured overviews. | `text`, `maxTokens`, `format` |
| `classify` | Categorizes text into user-defined or automatic discrete labels. | `text`, `categories` |
| `extract-structured-data` | Parses unstructured text, PDFs, or images into typed JSON schemas. | `inputData`, `fieldDefinitions` |
| `generate-image` | Generates images from text descriptions via DALL-E or compatible models. | `prompt`, `size`, `quality` |
| `run-agent` | Executes autonomous multi-step agent turns utilizing tools and MCP servers. | `agentId`, `input`, `conversationId` |

**Sources**: [packages/pieces/community/ai/package.json:7-17](), [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](), [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](), [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts]()

### Vendor Pieces: OpenAI and Claude

Dedicated vendor integrations provide direct access to advanced features:
* **Claude Piece (`@activepieces/piece-claude`)**: Supports native Claude models with features like Extended Thinking Mode, message batching (`Create Message Batch`, `Get Message Batch Results`), token counting, and PDF/image multi-modal analysis [packages/pieces/community/claude/src/i18n/zh.json:1-97]().
* **OpenAI Piece**: Provides similar native bindings for GPT-4o, o1/o3 reasoning models, Assistants API, and fine-tuned endpoints.

**Sources**: [packages/pieces/community/claude/src/i18n/zh.json:1-97](), [packages/pieces/community/claude/src/index.ts]()

---

## Model Context Protocol (MCP) Support

Activepieces integrates the Model Context Protocol (`@ai-sdk/mcp` and `@modelcontextprotocol/sdk`) to allow AI agents and utility actions to discover and interact with dynamic external tool servers [packages/pieces/community/ai/package.json:10-11]().

### MCP Architecture & Data Flow

```mermaid
graph TD
    subgraph "Worker Environment"
        AgentRuntime["Agent Runtime Engine"]
        MCPClient["AI SDK MCP Client<br/>@ai-sdk/mcp"]
    end

    subgraph "External MCP Server"
        MCPServer["Model Context Protocol Server<br/>stdio / SSE transport"]
        ToolsList["Available Tools & Resources"]
    end

    AgentRuntime -->|Initialize Connection| MCPClient
    MCPClient -->|JSON-RPC over Transport| MCPServer
    MCPServer -->|Expose Tool Definitions| ToolsList
    ToolsList -->|Execute Tool Call| AgentRuntime
```

* **Tool Discovery**: Agents dynamically query configured MCP servers to fetch available tools, schemas, and prompts.
* **Secure Execution**: Tool calls initiated by LLMs are validated against project constraints and authorization policies before execution inside the worker sandbox.

**Sources**: [packages/pieces/community/ai/package.json:10-11](), [packages/server/worker/package.json:18-19]()

---

## Technical Specifications and Key Classes

| Class / Service | File Location | Role |
|----------------|---------------|------|
| `aiProviderService` | `packages/server/api/src/app/ai/ai-provider-service.ts` | Manages platform and project-level AI provider configurations and credential encryption. |
| `AIProviderEntity` | `packages/server/api/src/app/ai/ai-provider-entity.ts` | TypeORM entity defining provider records in PostgreSQL. |
| `modelCatalog` | `packages/server/utils/src/model-catalog.ts` | Fetches, caches, and normalizes model specifications from `models.dev`. |
| `modelTierCatalog` | `packages/server/utils/src/model-tier-catalog.ts` | Manages flow and chat tier mappings and default/fast model resolution. |
| `run-agent` | `packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts` | Executes multi-turn agent runs with tool and MCP integration. |

**Sources**: [packages/server/api/src/app/ai/ai-provider-service.ts:1-48](), [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](), [brain/knowledge/ai-intelligence/ai-providers.md:10-60]()

---

# Page: Notable Community Pieces

# Notable Community Pieces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/pieces/community/aircall/.eslintrc.json](packages/pieces/community/aircall/.eslintrc.json)
- [packages/pieces/community/aircall/README.md](packages/pieces/community/aircall/README.md)
- [packages/pieces/community/aircall/package.json](packages/pieces/community/aircall/package.json)
- [packages/pieces/community/bigin-by-zoho/package.json](packages/pieces/community/bigin-by-zoho/package.json)
- [packages/pieces/community/discord/src/lib/actions/send-approval-message.ts](packages/pieces/community/discord/src/lib/actions/send-approval-message.ts)
- [packages/pieces/community/google-drive/package.json](packages/pieces/community/google-drive/package.json)
- [packages/pieces/community/google-drive/src/index.ts](packages/pieces/community/google-drive/src/index.ts)
- [packages/pieces/community/google-drive/src/lib/action/add-permission.action.ts](packages/pieces/community/google-drive/src/lib/action/add-permission.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/create-new-folder.ts](packages/pieces/community/google-drive/src/lib/action/create-new-folder.ts)
- [packages/pieces/community/google-drive/src/lib/action/create-new-text-file.ts](packages/pieces/community/google-drive/src/lib/action/create-new-text-file.ts)
- [packages/pieces/community/google-drive/src/lib/action/delete-file.ts](packages/pieces/community/google-drive/src/lib/action/delete-file.ts)
- [packages/pieces/community/google-drive/src/lib/action/delete-permission.action.ts](packages/pieces/community/google-drive/src/lib/action/delete-permission.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/drive-export-folder-as-zip.ts](packages/pieces/community/google-drive/src/lib/action/drive-export-folder-as-zip.ts)
- [packages/pieces/community/google-drive/src/lib/action/drive-list-files.ts](packages/pieces/community/google-drive/src/lib/action/drive-list-files.ts)
- [packages/pieces/community/google-drive/src/lib/action/duplicate-file.action.ts](packages/pieces/community/google-drive/src/lib/action/duplicate-file.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/get-file-by-id.ts](packages/pieces/community/google-drive/src/lib/action/get-file-by-id.ts)
- [packages/pieces/community/google-drive/src/lib/action/list-files.action.ts](packages/pieces/community/google-drive/src/lib/action/list-files.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/move-file.ts](packages/pieces/community/google-drive/src/lib/action/move-file.ts)
- [packages/pieces/community/google-drive/src/lib/action/read-file.ts](packages/pieces/community/google-drive/src/lib/action/read-file.ts)
- [packages/pieces/community/google-drive/src/lib/action/save-file-as-pdf.action.ts](packages/pieces/community/google-drive/src/lib/action/save-file-as-pdf.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/search-folder-or-file.action.ts](packages/pieces/community/google-drive/src/lib/action/search-folder-or-file.action.ts)
- [packages/pieces/community/google-drive/src/lib/action/send-to-trash.ts](packages/pieces/community/google-drive/src/lib/action/send-to-trash.ts)
- [packages/pieces/community/google-drive/src/lib/action/set-public-access.ts](packages/pieces/community/google-drive/src/lib/action/set-public-access.ts)
- [packages/pieces/community/google-drive/src/lib/action/upload-file.ts](packages/pieces/community/google-drive/src/lib/action/upload-file.ts)
- [packages/pieces/community/google-drive/src/lib/common/get-file-content.ts](packages/pieces/community/google-drive/src/lib/common/get-file-content.ts)
- [packages/pieces/community/google-drive/src/lib/common/index.ts](packages/pieces/community/google-drive/src/lib/common/index.ts)
- [packages/pieces/community/google-drive/src/lib/common/list-drive-files.ts](packages/pieces/community/google-drive/src/lib/common/list-drive-files.ts)
- [packages/pieces/community/google-drive/src/lib/output-schemas.ts](packages/pieces/community/google-drive/src/lib/output-schemas.ts)
- [packages/pieces/community/google-drive/src/lib/triggers/new-file.ts](packages/pieces/community/google-drive/src/lib/triggers/new-file.ts)
- [packages/pieces/community/google-drive/src/lib/triggers/new-folder.ts](packages/pieces/community/google-drive/src/lib/triggers/new-folder.ts)
- [packages/pieces/community/google-drive/src/lib/triggers/new-or-updated-file.ts](packages/pieces/community/google-drive/src/lib/triggers/new-or-updated-file.ts)
- [packages/pieces/community/google-drive/test/list-drive-files.test.ts](packages/pieces/community/google-drive/test/list-drive-files.test.ts)
- [packages/pieces/community/google-drive/vitest.config.ts](packages/pieces/community/google-drive/vitest.config.ts)
- [packages/pieces/community/google-sheets/package.json](packages/pieces/community/google-sheets/package.json)
- [packages/pieces/community/google-sheets/src/index.ts](packages/pieces/community/google-sheets/src/index.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/clear-sheet.ts](packages/pieces/community/google-sheets/src/lib/actions/clear-sheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/copy-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/copy-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-column.ts](packages/pieces/community/google-sheets/src/lib/actions/create-column.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-spreadsheet.ts](packages/pieces/community/google-sheets/src/lib/actions/create-spreadsheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/create-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/create-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-row-by-num.ts](packages/pieces/community/google-sheets/src/lib/actions/find-row-by-num.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/find-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/find-worksheet.ts](packages/pieces/community/google-sheets/src/lib/actions/find-worksheet.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/get-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/get-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts](packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts](packages/pieces/community/google-sheets/src/lib/actions/insert-row.action.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/update-multiple-rows.ts](packages/pieces/community/google-sheets/src/lib/actions/update-multiple-rows.ts)
- [packages/pieces/community/google-sheets/src/lib/actions/update-row.ts](packages/pieces/community/google-sheets/src/lib/actions/update-row.ts)
- [packages/pieces/community/google-sheets/src/lib/common/common.ts](packages/pieces/community/google-sheets/src/lib/common/common.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/helpers.ts](packages/pieces/community/google-sheets/src/lib/triggers/helpers.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-or-updated-row.trigger.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-row-added-webhook.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-spreadsheet.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-spreadsheet.ts)
- [packages/pieces/community/google-sheets/src/lib/triggers/new-worksheet.ts](packages/pieces/community/google-sheets/src/lib/triggers/new-worksheet.ts)
- [packages/pieces/community/help-scout/package.json](packages/pieces/community/help-scout/package.json)
- [packages/pieces/community/hubspot/package.json](packages/pieces/community/hubspot/package.json)
- [packages/pieces/community/hubspot/src/index.ts](packages/pieces/community/hubspot/src/index.ts)
- [packages/pieces/community/hubspot/src/lib/actions/add-contact-to-list-action.ts](packages/pieces/community/hubspot/src/lib/actions/add-contact-to-list-action.ts)
- [packages/pieces/community/hubspot/src/lib/actions/add-contact-to-workflow.ts](packages/pieces/community/hubspot/src/lib/actions/add-contact-to-workflow.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-associations.ts](packages/pieces/community/hubspot/src/lib/actions/create-associations.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-blog-post.ts](packages/pieces/community/hubspot/src/lib/actions/create-blog-post.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-company.ts](packages/pieces/community/hubspot/src/lib/actions/create-company.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-contact.ts](packages/pieces/community/hubspot/src/lib/actions/create-contact.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-custom-object.ts](packages/pieces/community/hubspot/src/lib/actions/create-custom-object.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-deal.ts](packages/pieces/community/hubspot/src/lib/actions/create-deal.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-line-item.ts](packages/pieces/community/hubspot/src/lib/actions/create-line-item.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-or-update-contact.ts](packages/pieces/community/hubspot/src/lib/actions/create-or-update-contact.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-page.ts](packages/pieces/community/hubspot/src/lib/actions/create-page.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-product.ts](packages/pieces/community/hubspot/src/lib/actions/create-product.ts)
- [packages/pieces/community/hubspot/src/lib/actions/create-ticket.ts](packages/pieces/community/hubspot/src/lib/actions/create-ticket.ts)
- [packages/pieces/community/hubspot/src/lib/actions/delete-page.ts](packages/pieces/community/hubspot/src/lib/actions/delete-page.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-associations.ts](packages/pieces/community/hubspot/src/lib/actions/find-associations.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-company.ts](packages/pieces/community/hubspot/src/lib/actions/find-company.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-contact.ts](packages/pieces/community/hubspot/src/lib/actions/find-contact.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-custom-object.ts](packages/pieces/community/hubspot/src/lib/actions/find-custom-object.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-deal.ts](packages/pieces/community/hubspot/src/lib/actions/find-deal.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-line-item.ts](packages/pieces/community/hubspot/src/lib/actions/find-line-item.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-product.ts](packages/pieces/community/hubspot/src/lib/actions/find-product.ts)
- [packages/pieces/community/hubspot/src/lib/actions/find-ticket.ts](packages/pieces/community/hubspot/src/lib/actions/find-ticket.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-company.ts](packages/pieces/community/hubspot/src/lib/actions/get-company.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-contact.ts](packages/pieces/community/hubspot/src/lib/actions/get-contact.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-custom-object.ts](packages/pieces/community/hubspot/src/lib/actions/get-custom-object.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-deal.ts](packages/pieces/community/hubspot/src/lib/actions/get-deal.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-line-item.ts](packages/pieces/community/hubspot/src/lib/actions/get-line-item.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-owner-by-email.ts](packages/pieces/community/hubspot/src/lib/actions/get-owner-by-email.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-owner-by-id.ts](packages/pieces/community/hubspot/src/lib/actions/get-owner-by-id.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-page.ts](packages/pieces/community/hubspot/src/lib/actions/get-page.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-pipeline-stage-details.ts](packages/pieces/community/hubspot/src/lib/actions/get-pipeline-stage-details.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-product.ts](packages/pieces/community/hubspot/src/lib/actions/get-product.ts)
- [packages/pieces/community/hubspot/src/lib/actions/get-ticket.ts](packages/pieces/community/hubspot/src/lib/actions/get-ticket.ts)
- [packages/pieces/community/hubspot/src/lib/actions/remove-associations.ts](packages/pieces/community/hubspot/src/lib/actions/remove-associations.ts)
- [packages/pieces/community/hubspot/src/lib/actions/remove-contact-from-list.ts](packages/pieces/community/hubspot/src/lib/actions/remove-contact-from-list.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-company.ts](packages/pieces/community/hubspot/src/lib/actions/update-company.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-contact.ts](packages/pieces/community/hubspot/src/lib/actions/update-contact.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-custom-object.ts](packages/pieces/community/hubspot/src/lib/actions/update-custom-object.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-deal.ts](packages/pieces/community/hubspot/src/lib/actions/update-deal.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-line-item.ts](packages/pieces/community/hubspot/src/lib/actions/update-line-item.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-product.ts](packages/pieces/community/hubspot/src/lib/actions/update-product.ts)
- [packages/pieces/community/hubspot/src/lib/actions/update-ticket.ts](packages/pieces/community/hubspot/src/lib/actions/update-ticket.ts)
- [packages/pieces/community/hubspot/src/lib/actions/upload-file.ts](packages/pieces/community/hubspot/src/lib/actions/upload-file.ts)
- [packages/pieces/community/hubspot/src/lib/common/constants.ts](packages/pieces/community/hubspot/src/lib/common/constants.ts)
- [packages/pieces/community/hubspot/src/lib/common/props.ts](packages/pieces/community/hubspot/src/lib/common/props.ts)
- [packages/pieces/community/hubspot/src/lib/common/types.ts](packages/pieces/community/hubspot/src/lib/common/types.ts)
- [packages/pieces/community/hubspot/src/lib/triggers/new-blog-article.ts](packages/pieces/community/hubspot/src/lib/triggers/new-blog-article.ts)
- [packages/pieces/community/hubspot/src/lib/triggers/new-contact-in-list.ts](packages/pieces/community/hubspot/src/lib/triggers/new-contact-in-list.ts)
- [packages/pieces/community/hubspot/src/lib/triggers/new-engagement.ts](packages/pieces/community/hubspot/src/lib/triggers/new-engagement.ts)
- [packages/pieces/community/hubspot/src/lib/triggers/new-form-submission.ts](packages/pieces/community/hubspot/src/lib/triggers/new-form-submission.ts)
- [packages/pieces/community/imap/package.json](packages/pieces/community/imap/package.json)
- [packages/pieces/community/imap/src/i18n/ca.json](packages/pieces/community/imap/src/i18n/ca.json)
- [packages/pieces/community/imap/src/i18n/de.json](packages/pieces/community/imap/src/i18n/de.json)
- [packages/pieces/community/imap/src/i18n/es.json](packages/pieces/community/imap/src/i18n/es.json)
- [packages/pieces/community/imap/src/i18n/fr.json](packages/pieces/community/imap/src/i18n/fr.json)
- [packages/pieces/community/imap/src/i18n/hi.json](packages/pieces/community/imap/src/i18n/hi.json)
- [packages/pieces/community/imap/src/i18n/id.json](packages/pieces/community/imap/src/i18n/id.json)
- [packages/pieces/community/imap/src/i18n/ja.json](packages/pieces/community/imap/src/i18n/ja.json)
- [packages/pieces/community/imap/src/i18n/nl.json](packages/pieces/community/imap/src/i18n/nl.json)
- [packages/pieces/community/imap/src/i18n/pt.json](packages/pieces/community/imap/src/i18n/pt.json)
- [packages/pieces/community/imap/src/i18n/ru.json](packages/pieces/community/imap/src/i18n/ru.json)
- [packages/pieces/community/imap/src/i18n/translation.json](packages/pieces/community/imap/src/i18n/translation.json)
- [packages/pieces/community/imap/src/i18n/zh.json](packages/pieces/community/imap/src/i18n/zh.json)
- [packages/pieces/community/imap/src/index.ts](packages/pieces/community/imap/src/index.ts)
- [packages/pieces/community/imap/src/lib/actions/copy-email.ts](packages/pieces/community/imap/src/lib/actions/copy-email.ts)
- [packages/pieces/community/imap/src/lib/actions/delete-email.ts](packages/pieces/community/imap/src/lib/actions/delete-email.ts)
- [packages/pieces/community/imap/src/lib/actions/mark-email-read.ts](packages/pieces/community/imap/src/lib/actions/mark-email-read.ts)
- [packages/pieces/community/imap/src/lib/actions/move-email.ts](packages/pieces/community/imap/src/lib/actions/move-email.ts)
- [packages/pieces/community/imap/src/lib/common/auth.ts](packages/pieces/community/imap/src/lib/common/auth.ts)
- [packages/pieces/community/imap/src/lib/common/imap.ts](packages/pieces/community/imap/src/lib/common/imap.ts)
- [packages/pieces/community/imap/src/lib/common/index.ts](packages/pieces/community/imap/src/lib/common/index.ts)
- [packages/pieces/community/imap/src/lib/common/props.ts](packages/pieces/community/imap/src/lib/common/props.ts)
- [packages/pieces/community/imap/src/lib/triggers/new-email.ts](packages/pieces/community/imap/src/lib/triggers/new-email.ts)
- [packages/pieces/community/metabase/package.json](packages/pieces/community/metabase/package.json)
- [packages/pieces/community/microsoft-onenote/package.json](packages/pieces/community/microsoft-onenote/package.json)
- [packages/pieces/community/odoo/package.json](packages/pieces/community/odoo/package.json)
- [packages/pieces/community/respond-io/package.json](packages/pieces/community/respond-io/package.json)
- [packages/pieces/community/slack/package.json](packages/pieces/community/slack/package.json)
- [packages/pieces/community/slack/src/index.ts](packages/pieces/community/slack/src/index.ts)
- [packages/pieces/community/slack/src/lib/actions/add-reaction-to-message.ts](packages/pieces/community/slack/src/lib/actions/add-reaction-to-message.ts)
- [packages/pieces/community/slack/src/lib/actions/delete-message.ts](packages/pieces/community/slack/src/lib/actions/delete-message.ts)
- [packages/pieces/community/slack/src/lib/actions/get-channel-history.ts](packages/pieces/community/slack/src/lib/actions/get-channel-history.ts)
- [packages/pieces/community/slack/src/lib/actions/get-message.ts](packages/pieces/community/slack/src/lib/actions/get-message.ts)
- [packages/pieces/community/slack/src/lib/actions/invite-user-to-channel.ts](packages/pieces/community/slack/src/lib/actions/invite-user-to-channel.ts)
- [packages/pieces/community/slack/src/lib/actions/request-action-direct-message.ts](packages/pieces/community/slack/src/lib/actions/request-action-direct-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-action-message.ts](packages/pieces/community/slack/src/lib/actions/request-action-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-approval-direct-message.ts](packages/pieces/community/slack/src/lib/actions/request-approval-direct-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-approval-message.ts](packages/pieces/community/slack/src/lib/actions/request-approval-message.ts)
- [packages/pieces/community/slack/src/lib/actions/retrieve-thread-messages.ts](packages/pieces/community/slack/src/lib/actions/retrieve-thread-messages.ts)
- [packages/pieces/community/slack/src/lib/actions/send-direct-message-action.ts](packages/pieces/community/slack/src/lib/actions/send-direct-message-action.ts)
- [packages/pieces/community/slack/src/lib/actions/send-message-action.ts](packages/pieces/community/slack/src/lib/actions/send-message-action.ts)
- [packages/pieces/community/slack/src/lib/actions/set-channel-topic.ts](packages/pieces/community/slack/src/lib/actions/set-channel-topic.ts)
- [packages/pieces/community/slack/src/lib/actions/update-message.ts](packages/pieces/community/slack/src/lib/actions/update-message.ts)
- [packages/pieces/community/slack/src/lib/actions/upload-file.ts](packages/pieces/community/slack/src/lib/actions/upload-file.ts)
- [packages/pieces/community/slack/src/lib/common/props.ts](packages/pieces/community/slack/src/lib/common/props.ts)
- [packages/pieces/community/slack/src/lib/common/request-action.ts](packages/pieces/community/slack/src/lib/common/request-action.ts)
- [packages/pieces/community/slack/src/lib/common/utils.ts](packages/pieces/community/slack/src/lib/common/utils.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-command-in-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-command-in-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-command.ts](packages/pieces/community/slack/src/lib/triggers/new-command.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-mention-in-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-mention-in-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-mention.ts](packages/pieces/community/slack/src/lib/triggers/new-mention.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-message-in-channel.ts](packages/pieces/community/slack/src/lib/triggers/new-message-in-channel.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-message.ts](packages/pieces/community/slack/src/lib/triggers/new-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-reaction-added.ts](packages/pieces/community/slack/src/lib/triggers/new-reaction-added.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-reaction-removed.ts](packages/pieces/community/slack/src/lib/triggers/new-reaction-removed.ts)
- [packages/pieces/community/supabase/package.json](packages/pieces/community/supabase/package.json)

</details>



## Purpose and Scope

This wiki page surveys representative, heavily-maintained community pieces within the Activepieces ecosystem—specifically **Slack**, **Google Sheets**, **Google Drive**, **HubSpot**, **IMAP**, **Telegram**, and **Stripe**. It analyzes real-world implementation patterns across these integrations, including dynamic dropdown props resolution, dynamic schema generation (`DynamicProperties`), webhook verification and event ingestion, asynchronous waitpoints for human approvals, and fallback custom API call handlers.

Sources:
- `packages/pieces/community/slack/src/index.ts:1-104`()
- `packages/pieces/community/google-sheets/src/index.ts:75-90`()
- `packages/pieces/community/hubspot/src/index.ts:83-91`()

---

## 1. Dynamic Dropdown and Property Management

Activepieces community pieces frequently require runtime property evaluation where user input in one field dynamically populates or restructures subsequent form properties. This pattern is heavily utilized in pieces like **Google Sheets** (e.g., fetching worksheet columns when a spreadsheet or worksheet ID changes) and **Slack** (e.g., listing accessible channels or users).

### Implementation Architecture

Dynamic configuration relies on two primary abstractions exposed by `@activepieces/pieces-framework`:
1. `Property.Dropdown`: Evaluates an async `options` function taking context parameters (such as `auth` and `refreshers`) to return a selection list.
2. `Property.DynamicProperties`: Dynamically builds form schemas at design-time based on selected parent parameters (e.g., reading column headers from a specific sheet to present matching text inputs).

For instance, in `insertMultipleRowsAction`, the `values` property uses `Property.DynamicProperties` with `refreshers: ['sheetId', 'spreadsheetId', 'input_type', 'headerRow']` to inspect header rows via `googleSheetsCommon.getGoogleSheetRows` before rendering input fields [packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:94-156]().

```mermaid
graph TD
    UI["Frontend Builder UI"] -->|"Trigger Refresher Event"| Engine["Execution Engine / API"]
    Engine -->|"Evaluate Options Callback"| PropCode["Property.DynamicProperties / Dropdown"]
    PropCode -->|"Call Google API / Slack WebClient"| ExtAPI["External Service API"]
    ExtAPI -->|"Return Metadata (Columns/Channels)"| PropCode
    PropCode -->|"Return Schema JSON"| UI

    sub5["Code Entity Space"]
    classDef codeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class PropCode,Engine codeStyle;
```
*Figure 1: Dynamic Property Evaluation Flow from UI to External API.*

Sources:
- `packages/pieces/community/slack/src/lib/common/props.ts:29-54`()
- `packages/pieces/community/google-sheets/src/lib/actions/insert-multiple-rows.action.ts:94-187`()
- `packages/pieces/community/google-sheets/src/lib/common/common.ts:61-116`()

---

## 2. Webhook Verification and Event Handlers

Community pieces handling incoming webhooks must manage subscription life cycles (enabling and disabling triggers via API calls), payload parsing, and cryptographic verification when required.

### Polling vs. Webhook vs. App Webhook Strategies

Triggers within pieces like Slack, HubSpot, and Google Sheets implement three main event ingestion strategies:
- **Polling Triggers**: Periodically query API endpoints using state stored in execution context (e.g., high-water marks or timestamps) to detect new records.
- **Webhook Triggers**: Register webhook URLs dynamically with the target service during `onEnable` and clean them up during `onDisable`.
- **App Webhooks**: Rely on platform-level app routing where a single global webhook endpoint receives all events for an integration and dispatches them to matching flow versions.

Sources:
- `packages/pieces/community/hubspot/src/index.ts:5-76`()
- `packages/pieces/community/slack/src/lib/common/props.ts:17-27`()

---

## 3. Waitpoints, Approvals, and Interactive Flows

Interactive messaging pieces like **Slack** implement human-in-the-loop workflows through approval actions and direct message prompts. These actions halt flow execution until a user clicks an interactive button in chat.

### Execution Flow for Approvals

When an approval action executes:
1. The action sends a rich message or Block Kit payload containing unique callback identifiers and resume URLs generated by the Activepieces backend engine.
2. The flow enters a paused state (`Waitpoint`) awaiting an external callback [packages/pieces/community/slack/src/index.ts:9-12]().
3. When the user interacts with the Slack message button, Slack posts an event to the platform's interaction endpoint.
4. The backend resolves the corresponding waitpoint run ID and resumes flow execution from the step immediately following the approval action.

```mermaid
sequenceDiagram
    participant Flow as "Flow Execution Engine"
    participant Slack as "Slack API / WebClient"
    participant User as "End User"

    Flow->>Slack: "requestSendApprovalMessageAction (Send Block Kit Message)"
    Slack->>User: "Display Approval Prompt with Action Buttons"
    Note over Flow,User: "Flow Execution Pauses at Waitpoint"
    User->>Slack: "Click Approve / Deny Button"
    Slack->>Engine: "Webhook / Interactivity Event Payload"
    Engine->>Flow: "Resume Flow Run with User Response"
```
*Figure 2: Sequence Diagram for Slack Approval Waitpoints and Interactivity.*

Sources:
- `packages/pieces/community/slack/src/index.ts:9-12`()
- `packages/pieces/community/slack/src/lib/common/props.ts:23-27`()

---

## 4. Custom API Calls and Extensibility

To prevent flow builder limitations when a pre-built action or trigger is missing, Activepieces community pieces standardize a fallback mechanism: `createCustomApiCallAction`.

### Implementation Pattern

Every major piece incorporates `createCustomApiCallAction` configured with the piece's specific authentication schema and base URL. This exposes a generic HTTP request builder inside the flow builder UI, allowing users to execute arbitrary `GET`, `POST`, `PUT`, `DELETE`, or `PATCH` requests against the provider's API while automatically inheriting credential injection and token refreshing from `PieceAuth`.

For example, Google Sheets and HubSpot both inject `createCustomApiCallAction` into their exported actions array, mapping the piece auth configuration directly to `httpClient.sendRequest` calls [packages/pieces/community/google-sheets/src/index.ts:152-154]() [packages/pieces/community/hubspot/src/index.ts:83-91]().

Sources:
- `packages/pieces/community/slack/src/index.ts:1`()
- `packages/pieces/community/google-sheets/src/index.ts:152-154`()
- `packages/pieces/community/hubspot/src/index.ts:83-91`()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [package.json](package.json)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides a practical guide for developers to set up their environment, understand the build system, and contribute to the Activepieces codebase. It serves as a high-level entry point for technical contributors.

For detailed information on specific areas, refer to the child pages:
- [Setup Development Environment](#6.1) — Document Node/bun version requirements, docker-compose.dev for PostgreSQL/Redis, dev scripts, husky git hooks, dev seeds, and DevContainer/Codespaces setup.
- [Build and Deployment](#6.2) — Explain the Turborepo build system, production builds, Docker multi-stage process, CI/CD GitHub Actions (staging, cloud gate, canary, self-hosted release), and release workflow.
- [Flow Operations and Versioning](#6.3) — Document FlowOperationType enum, flowOperations.apply, version state machine (DRAFT vs LOCKED), publish utils/approval, and how UI operations trigger backend updates.
- [Testing Strategy](#6.4) — Document unit tests, API integration tests (ce/ee/cloud), engine and worker tests, Playwright e2e scenarios, smoke-test scripts (S3, memory limits, delay), and benchmark tooling.
- [Knowledge Base and Agent Skills](#6.5) — Document the in-repo engineering knowledge base (brain/knowledge: decisions ADRs, domain notes) and AI coding-agent assets (.agents/skills, .claude rules, .cursor rules), plus CODEOWNERS and contribution/PR review policies.

---

## Codebase Organization

Activepieces is managed as a monorepo using **Bun** (version `1.4.4` specified as `packageManager`) [package.json:4]() and orchestrated via **Turborepo** [package.json:108](). The repository is organized into core applications, shared libraries, and an extensive collection of pieces.

### Logical Component Mapping

The following diagram bridges the natural language concepts of the system to their specific code entities.

**System Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["REST API Server"]
        Execution["Flow Execution Engine"]
        Worker["Background Job Worker"]
        UI["Web Dashboard & Builder"]
        Pieces["Integrations (Pieces)"]
    end

    subgraph "Code Entity Space"
        ServerAPI["packages/server/api"]
        EnginePkg["packages/server/engine"]
        WorkerPkg["packages/server/worker"]
        WebPkg["packages/web"]
        CommunityPieces["packages/pieces/community"]
        FrameworkPkg["packages/pieces/framework"]
    end

    API --- ServerAPI
    Execution --- EnginePkg
    Worker --- WorkerPkg
    UI --- WebPkg
    Pieces --- CommunityPieces
    Pieces --- FrameworkPkg
```

**Sources:** [package.json:4](), [package.json:108]()

---

## Development Environment

The development environment relies on **Bun** as the package manager [package.json:4]() and script runner for tasks like `dev` and testing [package.json:24](). 

### Local Infrastructure
For local development, containerized infrastructure via Docker Compose provisions PostgreSQL (with `pgvector`) and Redis instances [docker-compose.yml:32-52](). The services are structured into application runtime containers (`AP_CONTAINER_TYPE=APP`) and background processing workers (`AP_CONTAINER_TYPE=WORKER`) [docker-compose.yml:13-25]().

For details, see [Setup Development Environment](#6.1).

**Sources:** [package.json:4](), [package.json:24](), [docker-compose.yml:1-52]()

---

## Build and Deployment

The build pipeline relies on Turborepo workspaces and scripts defined in `package.json` [package.json:17-25](). CI/CD workflows coordinate verification gates, smoke tests, and multi-architecture container deployments [.github/workflows/smoke-test.yml:1-35]().

### Production Build Flow
```mermaid
sequenceDiagram
    participant Source as Source Code
    participant Turbo as Turbo Build
    participant Dist as Output Directories
    participant Runtime as Production Image

    Source->>Turbo: bun run dev / build
    Note over Turbo: Filters web, api, worker, engine
    Turbo->>Dist: Generates Bundles
    Dist->>Runtime: COPY artifacts
    Note over Runtime: Production deployment
```

For details, see [Build and Deployment](#6.2).

**Sources:** [package.json:17-25](), [.github/workflows/smoke-test.yml:1-46]()

---

## Flow Operations and Versioning

Flows operate under a version state machine where updates apply to `DRAFT` versions via structured operations (`FlowOperationType`), transitioning to `LOCKED` states upon publishing. UI interactions dispatch these updates to the backend services.

For details, see [Flow Operations and Versioning](#6.3).

**Sources:** [README.md:91-91]()

---

## Testing Strategy

The testing architecture spans unit tests, API integration tests (`test-ce`, `test-ee`, `test-cloud`), engine/worker test suites, and robust Playwright end-to-end scenarios [package.json:28-38](). Specialized smoke tests and memory stability checks run under different sandboxing modes [.github/workflows/smoke-test.yml:17-28]().

For details, see [Testing Strategy](#6.4).

**Sources:** [package.json:28-38](), [.github/workflows/smoke-test.yml:17-35]()

---

## Knowledge Base and Agent Skills

Activepieces maintains an in-repo engineering knowledge base covering architectural decision records (ADRs) and domain notes, alongside AI coding-agent assets (such as `.agents/skills`, `.claude` rules, and `.cursor` rules) to guide development and pull request reviews.

For details, see [Knowledge Base and Agent Skills](#6.5).

**Sources:** [README.md:49-55]()

---

# Page: Setup Development Environment

# Setup Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/codespaces.sh](.devcontainer/codespaces.sh)
- [.devcontainer/default.cf](.devcontainer/default.cf)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/continuous-delivery-cloud.yml](.github/workflows/continuous-delivery-cloud.yml)
- [.github/workflows/continuous-delivery-release.yml](.github/workflows/continuous-delivery-release.yml)
- [.github/workflows/continuous-delivery-stg.yml](.github/workflows/continuous-delivery-stg.yml)
- [.github/workflows/e2e-matrix.yml](.github/workflows/e2e-matrix.yml)
- [.github/workflows/emergency-cloud-deploy.yml](.github/workflows/emergency-cloud-deploy.yml)
- [.github/workflows/release-self-hosted.yml](.github/workflows/release-self-hosted.yml)
- [.github/workflows/upgrade-test.yml](.github/workflows/upgrade-test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [brain/knowledge/engineering/cloud-deployment-paths.md](brain/knowledge/engineering/cloud-deployment-paths.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/embedding/customize-pieces.mdx](docs/embedding/customize-pieces.mdx)
- [docs/embedding/embed-builder.mdx](docs/embedding/embed-builder.mdx)
- [docs/embedding/embed-connections.mdx](docs/embedding/embed-connections.mdx)
- [docs/embedding/navigation.mdx](docs/embedding/navigation.mdx)
- [docs/embedding/overview.mdx](docs/embedding/overview.mdx)
- [docs/embedding/predefined-connection.mdx](docs/embedding/predefined-connection.mdx)
- [docs/embedding/provision-users.mdx](docs/embedding/provision-users.mdx)
- [docs/embedding/sdk-changelog.mdx](docs/embedding/sdk-changelog.mdx)
- [docs/embedding/sdk-server-requests.mdx](docs/embedding/sdk-server-requests.mdx)
- [docs/handbook/engineering/onboarding/release-cycle.mdx](docs/handbook/engineering/onboarding/release-cycle.mdx)
- [docs/handbook/engineering/playbooks/canary-deployment.mdx](docs/handbook/engineering/playbooks/canary-deployment.mdx)
- [docs/handbook/engineering/playbooks/infrastructure.mdx](docs/handbook/engineering/playbooks/infrastructure.mdx)
- [docs/handbook/engineering/playbooks/releases.mdx](docs/handbook/engineering/playbooks/releases.mdx)
- [docs/handbook/engineering/playbooks/run-ee.mdx](docs/handbook/engineering/playbooks/run-ee.mdx)
- [docs/install/options/docker-compose.mdx](docs/install/options/docker-compose.mdx)
- [docs/install/options/docker.mdx](docs/install/options/docker.mdx)
- [docs/install/options/elestio.mdx](docs/install/options/elestio.mdx)
- [docs/install/options/gcp.mdx](docs/install/options/gcp.mdx)
- [docs/resources/screenshots/create-signing-key.png](docs/resources/screenshots/create-signing-key.png)
- [docs/resources/screenshots/embedding-example.png](docs/resources/screenshots/embedding-example.png)
- [docs/resources/screenshots/signing-key-id.png](docs/resources/screenshots/signing-key-id.png)
- [packages/ee/embed-sdk/package.json](packages/ee/embed-sdk/package.json)
- [packages/ee/embed-sdk/src/index.ts](packages/ee/embed-sdk/src/index.ts)
- [packages/pieces/community/microsoft-teams-bot/package.json](packages/pieces/community/microsoft-teams-bot/package.json)
- [packages/server/api/src/app/database/seeds/dev-seeds.ts](packages/server/api/src/app/database/seeds/dev-seeds.ts)
- [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts](packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts)
- [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts](packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts)
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts](packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts)
- [packages/server/api/test/integration/ce/platform/first-platform-provisioning.test.ts](packages/server/api/test/integration/ce/platform/first-platform-provisioning.test.ts)
- [packages/web/src/app/routes/embed/index.tsx](packages/web/src/app/routes/embed/index.tsx)
- [packages/web/src/components/providers/embed-provider.tsx](packages/web/src/components/providers/embed-provider.tsx)
- [smoke-test/verify-delay.sh](smoke-test/verify-delay.sh)

</details>



This document provides step-by-step instructions for setting up a local development environment for Activepieces. It covers prerequisite software installation, database configuration, dependency management, husky git hooks, development seeds, and DevContainer/Codespaces setup.

---

## Prerequisites

### Node.js and Bun Version Requirements

Activepieces requires specific Node.js and Bun runtimes for local development and production. 

- **Node.js:** Activepieces development runs on Node.js v18 or v20 (enforced via `tools/setup-dev.js`), while production Docker containers use `node:24.22.1-bookworm-slim` [Dockerfile:1-1]().
- **Bun Package Manager:** Bun is the primary package manager for managing monorepo workspaces and fast dependency installation. The locked version is specified in `package.json` [package.json:4-4]().

The setup script `tools/setup-dev.js` checks for these tool versions and validates them before proceeding with workspace installation.

**Sources:** [Dockerfile:1-1](), [tools/setup-dev.js:6-45](), [package.json:4-4]()

---

## Development Database Setup (`docker-compose.dev.yml`)

Local storage and queuing are powered by PostgreSQL and Redis. The repository provides a dedicated compose file, `docker-compose.dev.yml`, for development infrastructure [docker-compose.dev.yml:1-23]().

### Data Store Architecture

```mermaid
graph TB
    Dev["Developer Machine"]
    
    subgraph "docker-compose.dev.yml"
        PG["postgres:14.4<br/>Port: 5432<br/>Database: activepieces"]
        Redis["redis:7.0.7<br/>Port: 6379"]
        PGVol[("postgres_data<br/>Docker Volume")]
        RedisVol[("redis_data<br/>Docker Volume")]
    end
    
    subgraph "Activepieces Backend Entities"
        API["packages/server/api/src/bootstrap.ts"]
        PostgresConnection["packages/server/api/src/app/database/postgres-connection.ts"]
        RedisConnection["packages/server/api/src/app/database/redis-connections.ts"]
    end
    
    Dev -->|"docker-compose -f docker-compose.dev.yml up -d"| PG
    Dev -->|"docker-compose -f docker-compose.dev.yml up -d"| Redis
    
    PG --> PGVol
    Redis --> RedisVol
    
    PostgresConnection -->|"TypeORM DataSource"| PG
    RedisConnection -->|"ioredis / bullmq"| Redis
```
Title: Development Database Architecture

### Default Configuration Matrix

| Service | Image | Port | Credentials |
|---------|-------|------|-------------|
| PostgreSQL | `postgres:14.4` | `5432` | User: `postgres`<br/>Password: `A79Vm5D4p2VQHOp2gd5`<br/>Database: `activepieces` [docker-compose.dev.yml:3-7]() |
| Redis | `redis:7.0.7` | `6379` | No authentication required [docker-compose.dev.yml:14-19]() |

Start the development database stack using:
```bash
docker-compose -f docker-compose.dev.yml up -d
```
Data persists using Docker volumes `postgres_data` and `redis_data` [docker-compose.dev.yml:21-23]().

**Sources:** [docker-compose.dev.yml:1-23]()

---

## Development Scripts and Workflow

Dependencies and workspace lifecycles are managed via scripts defined at the root `package.json`.

```mermaid
stateDiagram-v2
    [*] --> SetupDev: "npm run start"
    SetupDev --> ValidateNode: "tools/setup-dev.js"
    ValidateNode --> NodeOK: "v18 or v20"
    ValidateNode --> Exit: "Incompatible version"
    
    NodeOK --> CleanModules: "rm -rf node_modules"
    
    CleanModules --> InstallBun: "tools/scripts/install-bun.js"
    InstallBun --> BunInstall: "bun install"
    
    BunInstall --> DevRun: "npm run dev"
    DevRun --> [*]: "Services Running"
    
    Exit --> [*]: "process.exit(1)"
```
Title: Automated Development Setup Flow

### Common Development Commands

- `npm run start`: Validates environment requirements, cleans module caches, installs dependencies via Bun, and fires up services [package.json:25-25]().
- `npm run dev`: Filters and boots concurrent watch modes for the frontend (`web`), backend API (`api`), flow engine (`@activepieces/engine`), and background task worker (`worker`) [package.json:22-22]().

**Sources:** [package.json:22-25](), [tools/setup-dev.js:1-53]()

---

## Husky Git Hooks

Activepieces uses **Husky** to manage Git hooks, ensuring code quality standards, linting, and formatting checks run automatically prior to commits and pushes. 

Hooks are located within the `.husky/` directory and configure pre-commit checks against staged files using lint-staged scripts.

**Sources:** [.husky/]*

---

## Development Seeds (`dev-seeds.ts`)

To speed up local onboarding, the backend includes automated database seeding logic via `packages/server/api/src/app/database/seeds/dev-seeds.ts`. 

When the API boots up in a development environment, `dev-seeds.ts` provisions:
- A default initial **Platform** and admin user identity.
- Initial project mappings and default settings.
- Essential enterprise or community feature flags required for the UI to load properly.

**Sources:** [packages/server/api/src/app/database/seeds/dev-seeds.ts:1-1]()

---

## DevContainer and Codespaces Setup

For zero-configuration containerized developer environments, Activepieces provides complete **DevContainer** and GitHub Codespaces definitions.

### DevContainer Provisioning Flow

```mermaid
graph TB
    subgraph "VS Code DevContainer"
        Container["Service: app"]
        SetupScript[".devcontainer/setup.sh"]
        Workspace["/workspace"]
    end
    
    subgraph "Environment Provisioning"
        Bun["bun install"]
        MCP["Claude MCP chrome-devtools"]
        Forward["Forward Ports: 3000, 4200, 5432"]
    end
    
    Container --> SetupScript
    SetupScript --> Workspace
    Workspace --> Bun
    Bun --> MCP
    MCP --> Forward
```
Title: DevContainer Provisioning Flow

### Configuration Architecture

- **Orchestration:** Controlled via `.devcontainer/devcontainer.json` linking to root/local compose specifications [.devcontainer/devcontainer.json:1-5]().
- **Container Environment:** Built using `.devcontainer/Dockerfile`, installing system dependencies like `poppler-utils`, `libcap-dev`, `git`, and global binaries (`turbo`, `bun`, `esbuild`, `claude-code`) [.devcontainer/Dockerfile:1-38]().
- **Post-Creation Lifecycle:** Executes `.devcontainer/setup.sh` and runs `bun install` alongside developer AI integrations (such as Claude MCP chrome-devtools bindings) [.devcontainer/devcontainer.json:21-33]().
- **Resource Limits:** Configured with minimum container host requirements of 4 CPUs and 8GB RAM [.devcontainer/devcontainer.json:22-25]().

**Sources:** [.devcontainer/devcontainer.json:1-34](), [.devcontainer/Dockerfile:1-38]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/codespaces.sh](.devcontainer/codespaces.sh)
- [.devcontainer/default.cf](.devcontainer/default.cf)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/build-cloud-image.yml](.github/workflows/build-cloud-image.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/continuous-delivery-cloud.yml](.github/workflows/continuous-delivery-cloud.yml)
- [.github/workflows/continuous-delivery-release.yml](.github/workflows/continuous-delivery-release.yml)
- [.github/workflows/continuous-delivery-stg.yml](.github/workflows/continuous-delivery-stg.yml)
- [.github/workflows/e2e-matrix.yml](.github/workflows/e2e-matrix.yml)
- [.github/workflows/emergency-cloud-deploy.yml](.github/workflows/emergency-cloud-deploy.yml)
- [.github/workflows/release-self-hosted.yml](.github/workflows/release-self-hosted.yml)
- [.github/workflows/upgrade-test.yml](.github/workflows/upgrade-test.yml)
- [.husky/commit-msg](.husky/commit-msg)
- [.husky/pre-push](.husky/pre-push)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [brain/knowledge/engineering/cloud-deployment-paths.md](brain/knowledge/engineering/cloud-deployment-paths.md)
- [commitlint.config.js](commitlint.config.js)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/handbook/engineering/onboarding/release-cycle.mdx](docs/handbook/engineering/onboarding/release-cycle.mdx)
- [docs/handbook/engineering/playbooks/canary-deployment.mdx](docs/handbook/engineering/playbooks/canary-deployment.mdx)
- [docs/handbook/engineering/playbooks/infrastructure.mdx](docs/handbook/engineering/playbooks/infrastructure.mdx)
- [docs/handbook/engineering/playbooks/releases.mdx](docs/handbook/engineering/playbooks/releases.mdx)
- [packages/core/ai-providers/package.json](packages/core/ai-providers/package.json)
- [packages/ee/embed-sdk/webpack.config.js](packages/ee/embed-sdk/webpack.config.js)
- [packages/pieces/community/http-oauth2/package.json](packages/pieces/community/http-oauth2/package.json)
- [packages/pieces/community/http-oauth2/src/i18n/de.json](packages/pieces/community/http-oauth2/src/i18n/de.json)
- [packages/pieces/community/http-oauth2/src/i18n/es.json](packages/pieces/community/http-oauth2/src/i18n/es.json)
- [packages/pieces/community/http-oauth2/src/i18n/fr.json](packages/pieces/community/http-oauth2/src/i18n/fr.json)
- [packages/pieces/community/http-oauth2/src/i18n/ja.json](packages/pieces/community/http-oauth2/src/i18n/ja.json)
- [packages/pieces/community/http-oauth2/src/i18n/nl.json](packages/pieces/community/http-oauth2/src/i18n/nl.json)
- [packages/pieces/community/http-oauth2/src/i18n/pt.json](packages/pieces/community/http-oauth2/src/i18n/pt.json)
- [packages/pieces/community/http-oauth2/src/i18n/ru.json](packages/pieces/community/http-oauth2/src/i18n/ru.json)
- [packages/pieces/community/http-oauth2/src/i18n/translation.json](packages/pieces/community/http-oauth2/src/i18n/translation.json)
- [packages/pieces/community/http-oauth2/src/i18n/zh.json](packages/pieces/community/http-oauth2/src/i18n/zh.json)
- [packages/pieces/community/http-oauth2/src/index.ts](packages/pieces/community/http-oauth2/src/index.ts)
- [packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts](packages/pieces/community/http-oauth2/src/lib/actions/send-oauth2-http-request.ts)
- [packages/pieces/community/microsoft-teams-bot/package.json](packages/pieces/community/microsoft-teams-bot/package.json)
- [packages/server/api/package.json](packages/server/api/package.json)
- [packages/server/api/src/app/event-destinations/event-destinations.service.ts](packages/server/api/src/app/event-destinations/event-destinations.service.ts)
- [packages/server/api/src/main.ts](packages/server/api/src/main.ts)
- [packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts](packages/server/api/test/integration/cloud/event-destinations/event-destination-trigger.test.ts)
- [packages/server/engine/esbuild.config.mjs](packages/server/engine/esbuild.config.mjs)
- [packages/server/engine/package.json](packages/server/engine/package.json)
- [packages/server/engine/vitest.config.ts](packages/server/engine/vitest.config.ts)
- [packages/server/utils/package.json](packages/server/utils/package.json)
- [packages/server/utils/src/index.ts](packages/server/utils/src/index.ts)
- [packages/server/utils/src/system-usage.ts](packages/server/utils/src/system-usage.ts)
- [packages/server/utils/test/system-usage.test.ts](packages/server/utils/test/system-usage.test.ts)
- [packages/server/worker/src/lib/main.ts](packages/server/worker/src/lib/main.ts)
- [packages/web/package.json](packages/web/package.json)
- [smoke-test/verify-delay.sh](smoke-test/verify-delay.sh)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope
This page covers the build system, Docker containerization, CI/CD pipelines, and deployment strategies for Activepieces. It details how the Bun-managed Turborepo monorepo orchestrates compilation, how multi-stage Docker images are produced, and how GitHub Actions workflows automate staging, the Cloud deployment gate, canary rollouts, and self-hosted releases.

Sources: [Dockerfile:1-163](), [.github/workflows/ci.yml:1-236](), [.github/workflows/release-self-hosted.yml:1-287]()

## Turborepo Build System and Package Organization

Activepieces uses a Bun-managed Turborepo monorepo workspace to manage package dependencies, module boundaries, and build targets. The build orchestration tool (`turbo`) analyzes workspace graphs to execute tasks like `build`, `typecheck`, and `lint` concurrently across packages.

```mermaid
graph TD
    subgraph "Turbo Orchestration Space"
        TURBO["npx turbo run build --filter=web --filter=@activepieces/engine --filter=api --filter=worker"]
    end

    subgraph "Code Entity Space"
        WEB["packages/web"]
        ENGINE["packages/server/engine"]
        API["packages/server/api"]
        WORKER["packages/server/worker"]
        SHARED["packages/core/shared"]
        FRAMEWORK["packages/pieces/framework"]
    end

    TURBO --> WEB
    TURBO --> ENGINE
    TURBO --> API
    TURBO --> WORKER

    API -.-> SHARED
    API -.-> FRAMEWORK
    WORKER -.-> ENGINE
    ENGINE -.-> FRAMEWORK
```
*Figure: Turborepo build target filtering mapping to monorepo package entities.*

Sources: [Dockerfile:91-91](), [packages/server/api/package.json:1-120]()

## Production Builds and Docker Multi-Stage Process

Activepieces uses a multi-stage `Dockerfile` to produce optimized, lean production images. The build process is partitioned into three distinct stages: `base`, `build`, and `run`.

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BASE["FROM node:24.22.1-bookworm-slim AS base"]
        BUILD["FROM base AS build"]
        RUN["FROM base AS run"]
    end

    subgraph "Code Entity Space & Operations"
        SYS_DEPS["apt-get install: python3, g++, git, bun, deno"]
        IVM["isolated-vm@6.2.0 install at /usr/src"]
        TURBO_BUILD["turbo run build --filter=web --filter=@activepieces/engine --filter=api --filter=worker"]
        MIG_MANIFEST["Generate migration-manifest.json"]
        TRIM["Remove unneeded workspaces & pieces"]
        PROD_INSTALL["bun install --production"]
        ENTRY["ENTRYPOINT docker-entrypoint.sh"]
    end

    BASE --> SYS_DEPS --> IVM
    IVM --> BUILD
    BUILD --> TURBO_BUILD --> MIG_MANIFEST --> TRIM
    TRIM --> RUN
    RUN --> PROD_INSTALL --> ENTRY
```
*Figure: Multi-stage Docker architecture mapping container stages to build execution steps.*

### Key Implementation Mechanisms
1. **Migration Manifest Generation**: During the build phase, a Node.js script executes `getMigrations()` from `packages/server/api/src/app/database/postgres-connection` to compile an ordered `migration-manifest.json`. This enables image-tag-based rollbacks and schema verification [Dockerfile:100-105]().
2. **Piece Trimming**: To prevent runtime images from bloating with hundreds of community pieces, the build stage removes unused packages under `packages/pieces/community`, retaining only essential ones (e.g., `slack`, `square`, `facebook-leads`, `intercom`, `microsoft-teams-bot`) [Dockerfile:112-120]().
3. **Runtime Entrypoint Management**: The script `docker-entrypoint.sh` manages container runtime behaviors based on `AP_CONTAINER_TYPE` (`APP`, `WORKER`, or `WORKER_AND_APP`). If `AP_JWT_SECRET` is defined and `AP_WORKER_TOKEN` is missing, it auto-generates a long-lived JWT worker token using `jsonwebtoken` [docker-entrypoint.sh:7-26]().

Sources: [Dockerfile:1-152](), [docker-entrypoint.sh:1-59]()

## CI/CD GitHub Actions & Deployment Pipelines

Activepieces employs a robust set of GitHub Actions workflows to govern changes from pull requests to production and self-hosted releases.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        CI[".github/workflows/ci.yml"]
        STG[".github/workflows/continuous-delivery-stg.yml"]
        CLOUD[".github/workflows/continuous-delivery-cloud.yml"]
        RELEASE[".github/workflows/release-self-hosted.yml"]
    end

    subgraph "Deployment Lifecycle"
        PR_CHECK["PR Lint, Typecheck, and Tests"]
        STG_DEPLOY["Staging Deploy & e2e-staging"]
        CLOUD_GATE["Cloud Gate: E2E Matrix, Upgrade Test, Approval"]
        CANARY_FLEET["Canary & Production Fleet Rollout"]
        SELF_HOSTED["Self-Hosted Docker Hub / GHCR Multi-Arch Release"]
    end

    CI --> PR_CHECK
    STG --> STG_DEPLOY
    CLOUD --> CLOUD_GATE --> CANARY_FLEET
    RELEASE --> SELF_HOSTED
```
*Figure: CI/CD workflow orchestration from PR checks to staging, cloud deployment gates, and self-hosted releases.*

### Workflow Breakdown
- **Continuous Integration (`ci.yml`)**: Executes affected package detection via Turborepo, lints core packages, runs unit/integration tests (`test-ce`, `test-ee`, `test-cloud`), and validates database migration rollback safety [packages/server/api/package.json:147-156](), [.github/workflows/ci.yml:19-141]().
- **Staging Deployment (`continuous-delivery-stg.yml`)**: Automatically triggers on pushes to `main`, building a `version.sha.beta` container image and deploying it to `stg.activepieces.com` [docs/handbook/engineering/playbooks/releases.mdx:10-10]().
- **Cloud Gate (`continuous-delivery-cloud.yml`)**: Selects the newest `main` commit with a successful `e2e-staging` check (or a specified hotfix PR set), runs the full E2E matrix and upgrade test, waits for manual approval in the `production` GitHub Environment, and promotes the image to the canary and production fleet [docs/handbook/engineering/playbooks/releases.mdx:11-13,55-73]().
- **Self-Hosted Release (`release-self-hosted.yml`)**: A manual workflow accepting a release tag. It verifies that the tag base matches `package.json` and Helm chart versions, builds multi-architecture images (`linux/amd64`, `linux/arm64`) using Depot, tags git references, pushes to Docker Hub and GHCR via [.github/workflows/release-self-hosted.yml](), and drafts release notes [.github/workflows/release-self-hosted.yml:1-141]().

Sources: [.github/workflows/ci.yml:1-236](), [.github/workflows/release-self-hosted.yml:1-162](), [docs/handbook/engineering/playbooks/releases.mdx:1-80]()

## Development and Testing Environments

For local development and testing, Activepieces provides containerized backing services and standardized dev environments.

- **DevContainer**: Configured in [.devcontainer/devcontainer.json]() and [.devcontainer/Dockerfile](), providing Node.js 24, Bun 1.4.4, Turborepo, and `isolated-vm` setup [.devcontainer/Dockerfile:1-38](), [.devcontainer/devcontainer.json:1-34]().
- **Database Migrations**: The API bootstrap sequence [packages/server/api/src/main.ts:60-66]() acquires a Redis distributed lock (`database-migration-lock`) to safely execute TypeORM schema migrations on startup.

Sources: [.devcontainer/Dockerfile:1-38](), [.devcontainer/devcontainer.json:1-34](), [packages/server/api/src/main.ts:57-78]()

---

# Page: Flow Operations and Versioning

# Flow Operations and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)

</details>



## Purpose and Scope

This document describes how flows are modified through a structured operation system (`FlowOperationType`) and how versioning ensures immutability of published flows. It covers `flowVersionService.applyOperation`, version state transitions between `DRAFT` and `LOCKED`, publish utilities, trigger side effects, and how user interface actions trigger backend updates.

## Flow Version States and State Machine

Every `FlowVersion` exists in one of two states defined by the `FlowVersionState` enum: `DRAFT` or `LOCKED`.

| State | Description | Mutability |
|-------|-------------|------------|
| `DRAFT` | Editable version used during flow design | Mutable — operations modify the current record |
| `LOCKED` | Published version with fixed piece versions | Immutable — no further modifications allowed |

```mermaid
stateDiagram-v2
    [*] --> DRAFT : "flowVersionService.createEmptyVersion()"
    DRAFT --> DRAFT : "FlowOperationType (except LOCK_FLOW)"
    DRAFT --> LOCKED : "FlowOperationType.LOCK_FLOW"
    LOCKED --> [* : "Version archived"
    
    note right of DRAFT
        Mutable state [FlowVersionState.DRAFT]
        Piece versions use "^" syntax
        Modified via flowVersionService.applyOperation
    end note
    
    note right of LOCKED
        Immutable state [FlowVersionState.LOCKED]
        Piece versions locked to exact numbers
        Referenced by Flow.publishedVersionId
    end note
```
Sources: [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129](), [packages/server/api/src/app/flows/flow/flow.service.ts:44-70]()

When a flow version transitions to `LOCKED`, the system ensures piece version constraints are resolved to exact version numbers. This guarantees that published flows execute with consistent piece implementations.

## Flow Operation Types and Application Pipeline

All flow modifications are expressed through the `FlowOperationType` enum. These operations are handled by `flowVersionService.applyOperation`, which delegates structural edits to `flowOperations.apply` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["VisualFlowBuilderUI"]
        APIReq["FlowOperationRequest"]
    end

    subgraph "CodeEntitySpace"
        Controller["flowController [flow.controller.ts]"]
        Service["flowService [flow.service.ts]"]
        VersionService["flowVersionService [flow-version.service.ts]"]
        ApplyOp["flowOperations.apply"]
        Repo["flowVersionRepo [flow-version.service.ts]"]
    end

    UI -->|"HTTP POST /api/v1/flows/:id"| Controller
    Controller -->|"Clean & Validate"| Service
    Service -->|"applyOperation()"| VersionService
    VersionService -->|"JSON Tree Mutation"| ApplyOp
    VersionService -->|"Save Sanitzed Object"| Repo
```
Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]()

### Operation Pipeline Execution Steps

1. **Controller Validation**: `flowController` intercepts requests at `POST /api/v1/flows/:id`, validates permissions using `assertUserHasPermissionToFlow`, and checks plan limits for status changes or publishing [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101]().
2. **Template Migration**: For `IMPORT_FLOW` operations, `migrateFlowVersionTemplate` ensures schema compatibility before reaching services [packages/server/api/src/app/flows/flow/flow.controller.ts:56-74]().
3. **Operation Dispatch**: `flowVersionService.applyOperation` intercepts special types like `USE_AS_DRAFT` (which imports a previous version) or `SAVE_SAMPLE_DATA` (which invokes `sampleDataService`), forwarding standard operations to `applySingleOperation` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-120]().
4. **Persistence**: The mutated `FlowVersion` has its connection IDs and agent IDs re-extracted via `flowStructureUtil`, is sanitized for PostgreSQL, and is committed via `flowVersionRepo(entityManager).save()` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:121-129]().

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:41-129]()

## Publish Utilities and Approval / Side Effects

Publishing a flow or altering its status (`ENABLED` vs `DISABLED`) invokes lifecycle side effects handled by `flowSideEffects` and `triggerSourceService` [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts:9-40]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PublishReq["PublishFlowAction"]
        StatusReq["ToggleFlowStatus"]
    end

    subgraph "CodeEntitySpace"
        FlowController["flow.controller.ts"]
        FlowService["flow.service.ts"]
        SideEffects["flowSideEffects [flow-service-side-effects.ts]"]
        TriggerService["triggerSourceService [trigger-source-service.ts]"]
        TriggerSideEffect["flowTriggerSideEffect [flow-trigger-side-effect.ts]"]
    end

    PublishReq -->|"LOCK_AND_PUBLISH"| FlowController
    StatusReq -->|"CHANGE_STATUS"| FlowController
    FlowController -->|"update()"| FlowService
    FlowService -->|"preUpdateStatus()"| SideEffects
    SideEffects -->|"enable() / disable()"| TriggerService
    TriggerService -->|"execute ON_ENABLE / ON_DISABLE hooks"| TriggerSideEffect
```
Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:81-101](), [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts:9-40](), [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:20-104]()

### Trigger Activation and Rollback

When a flow is enabled, `triggerSourceService.enable` performs the following coordination:
1. Resolves the piece trigger definition using `triggerUtils(log).getPieceTriggerOrThrow` [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:28]()
2. Removes any existing repeating jobs for previous versions via `jobQueue(log).removeRepeatingJob` [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:39]()
3. Soft-deletes prior trigger sources and saves a new `TriggerSource` record [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:41-58]()
4. Submits an `ON_ENABLE` hook worker job via `flowTriggerSideEffect` [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts:32-41]()
5. Rolls back the database state if the trigger activation throws an error [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:76-89]()

Sources: [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts:20-104](), [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts:20-78]()

## UI Operations and Backend Integration

The frontend flow builder communicates changes to the backend through explicit REST endpoints defined in `flow.controller.ts`. Each modification in the canvas constructs a `FlowOperationRequest` payload containing the operation `type` and corresponding parameters.

* **Atomic Updates**: Single-step modifications (e.g., adding an action, updating settings) dispatch an operation object directly to `POST /v1/flows/:id`.
* **Publishing**: The `LOCK_AND_PUBLISH` operation locks the current draft version into a new `LOCKED` flow version, updates `Flow.publishedVersionId`, and turns on trigger side effects if the flow is active [packages/server/api/src/app/flows/flow/flow.controller.ts:84-101]().
* **Audit & Telemetry**: Application events and telemetry trackers (`flowSideEffects.onOperationApplied`) record user interactions and flow state transitions for auditing and analytics [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts:81-105]().

Sources: [packages/server/api/src/app/flows/flow/flow.controller.ts:38-101](), [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts:81-105]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/continuous-delivery-rollback.yml](.github/workflows/continuous-delivery-rollback.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md](brain/knowledge/decisions/000015-fan-in-is-an-event-driven-waitpoint-barrier.md)
- [brain/knowledge/engineering/architecture-spine.md](brain/knowledge/engineering/architecture-spine.md)
- [brain/knowledge/execution-runtime/workers.md](brain/knowledge/execution-runtime/workers.md)
- [brain/knowledge/flows-execution/flow-runs.md](brain/knowledge/flows-execution/flow-runs.md)
- [brain/knowledge/flows-execution/index.md](brain/knowledge/flows-execution/index.md)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/install/architecture/waitpoints.mdx](docs/install/architecture/waitpoints.mdx)
- [docs/install/configure-operate/worker-groups.mdx](docs/install/configure-operate/worker-groups.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [docs/openapi.json](docs/openapi.json)
- [package.json](package.json)
- [packages/core/execution/src/lib/flow-run/execution/flow-execution.ts](packages/core/execution/src/lib/flow-run/execution/flow-execution.ts)
- [packages/core/execution/src/lib/flow-run/waitpoint/index.ts](packages/core/execution/src/lib/flow-run/waitpoint/index.ts)
- [packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts](packages/core/execution/test/flow-run/waitpoint/should-release-barrier.test.ts)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts](packages/server/api/src/app/database/migration/postgres/1821000000000-AddWaitpointSignals.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue-factory.ts](packages/server/api/src/app/waitpoints/barrier-queue-factory.ts)
- [packages/server/api/src/app/waitpoints/barrier-queue.ts](packages/server/api/src/app/waitpoints/barrier-queue.ts)
- [packages/server/api/src/app/waitpoints/barrier-service.ts](packages/server/api/src/app/waitpoints/barrier-service.ts)
- [packages/server/api/src/app/waitpoints/resume-delay-handler.ts](packages/server/api/src/app/waitpoints/resume-delay-handler.ts)
- [packages/server/api/src/app/waitpoints/resume-page-hooks.ts](packages/server/api/src/app/waitpoints/resume-page-hooks.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-controller.ts](packages/server/api/src/app/waitpoints/waitpoint-controller.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-service.ts](packages/server/api/src/app/waitpoints/waitpoint-service.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts](packages/server/api/src/app/waitpoints/waitpoint-signal-entity.ts)
- [packages/server/api/src/app/waitpoints/waitpoint-types.ts](packages/server/api/src/app/waitpoints/waitpoint-types.ts)
- [packages/server/api/src/app/workers/job-queue/job-failure-logger.ts](packages/server/api/src/app/workers/job-queue/job-failure-logger.ts)
- [packages/server/api/src/app/workers/machine/worker-capacity.ts](packages/server/api/src/app/workers/machine/worker-capacity.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts](packages/server/api/test/integration/ce/flows/flow-run/waitpoint.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts](packages/server/api/test/unit/app/workers/job-queue/job-failure-logger.test.ts)
- [packages/server/api/vitest.config.ts](packages/server/api/vitest.config.ts)
- [packages/server/engine/src/lib/piece-context/waitpoint-client.ts](packages/server/engine/src/lib/piece-context/waitpoint-client.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/server/worker/src/lib/config/configs.ts](packages/server/worker/src/lib/config/configs.ts)
- [packages/server/worker/src/lib/execute/jobs/event-destination.ts](packages/server/worker/src/lib/execute/jobs/event-destination.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts](packages/server/worker/src/lib/execute/jobs/execute-flow.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-polling.ts](packages/server/worker/src/lib/execute/jobs/execute-polling.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-property.ts](packages/server/worker/src/lib/execute/jobs/execute-property.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts](packages/server/worker/src/lib/execute/jobs/execute-trigger-hook.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-validation.ts](packages/server/worker/src/lib/execute/jobs/execute-validation.ts)
- [packages/server/worker/src/lib/execute/jobs/execute-webhook.ts](packages/server/worker/src/lib/execute/jobs/execute-webhook.ts)
- [packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts](packages/server/worker/src/lib/execute/jobs/extract-piece-info.ts)
- [packages/server/worker/src/lib/execute/jobs/renew-webhook.ts](packages/server/worker/src/lib/execute/jobs/renew-webhook.ts)
- [packages/server/worker/src/lib/execute/types.ts](packages/server/worker/src/lib/execute/types.ts)
- [packages/server/worker/src/lib/worker.ts](packages/server/worker/src/lib/worker.ts)
- [packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts](packages/server/worker/test/lib/execute/jobs/execute-flow.test.ts)
- [packages/server/worker/test/lib/worker-settings-override.test.ts](packages/server/worker/test/lib/worker-settings-override.test.ts)
- [packages/server/worker/test/lib/worker.test.ts](packages/server/worker/test/lib/worker.test.ts)
- [packages/server/worker/vitest.config.ts](packages/server/worker/vitest.config.ts)
- [packages/server/worker/vitest.setup.ts](packages/server/worker/vitest.setup.ts)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tools/scripts/check-manifest-migrations.ts](tools/scripts/check-manifest-migrations.ts)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

This document details the testing architecture, validation frameworks, and execution strategies used across the Activepieces monorepo. It covers unit testing for core packages, API integration test suites (Community Edition, Enterprise Edition, and Cloud), engine and worker tests, Playwright end-to-end scenarios, smoke-test pipelines (including S3, memory limits, and delay handling), and benchmark tooling.

---

## Test Architecture Overview

Activepieces organizes tests around its workspace boundaries, leveraging `turbo` and `vitest` for fast parallel execution across core modules (`@activepieces/shared`, `api`, `worker`, and `@activepieces/engine`) [package.json:14-41]().

```mermaid
graph TB
    RootPkg["package.json"] --> TestUnit[Workflow: test-unit]
    RootPkg --> TestApi[Workflow: test-api]
    RootPkg --> TestE2E[Workflow: test:e2e]
    
    TestUnit --> CoreShared["@activepieces/shared (vitest)"]
    TestUnit --> WorkerPkg["worker (vitest)"]
    
    TestApi --> CheckMigrations["check-migrations"]
    TestApi --> TestCE["test-ce (api)"]
    TestApi --> TestEE["test-ee (api)"]
    TestApi --> TestCloud["test-cloud (api)"]
    
    TestE2E --> PlaywrightConfig["packages/tests-e2e/playwright.config.ts"]

    subgraph "Code Entities"
        CoreShared --> SharedPkg["packages/core/shared/package.json"]
        WorkerPkg --> WorkerLib["packages/server/worker/src/lib/worker.ts"]
        TestCE --> ApiApp["packages/server/api/src/app/app.ts"]
        ApiApp --> DBConn["packages/server/api/src/app/database/database-connection.ts"]
    end
```

**Sources:**
- [package.json:14-41]()
- [packages/core/shared/package.json:21-25]()
- [packages/server/worker/package.json:7-12]()
- [packages/server/api/src/app/app.ts:1-85]()

---

## Unit Tests and Package Testing

Unit tests validate individual functions, utilities, and components in isolation without database overhead or external network calls. They are executed via `Vitest` configured in individual package manifests.

- **Shared Package Unit Tests**: Run via `vitest run` inside `@activepieces/shared` to check validation rules, core data transformations, and formula parsing [packages/core/shared/package.json:21-25]().
- **Worker Unit and Evaluation Tests**: The `worker` package includes unit tests for worker settings overrides and agent evaluations (`agent-evals:ci`), utilizing `vitest` with worker configurations [package.json:39-40](), [packages/server/worker/package.json:7-12]().

```mermaid
graph LR
    VitestRunner["vitest run"] --> SharedTests["packages/core/shared/src/**/*.test.ts"]
    VitestRunner --> WorkerTests["packages/server/worker/test/lib/worker.test.ts"]
    VitestRunner --> AgentEval["packages/server/worker/test/lib/agent-eval"]

    style VitestRunner fill:none
    style SharedTests fill:none
    style WorkerTests fill:none
    style AgentEval fill:none
```

**Sources:**
- [package.json:37-41]()
- [packages/core/shared/package.json:21-25]()
- [packages/server/worker/package.json:7-12]()

---

## API Integration Tests (CE / EE / Cloud)

API integration tests verify the Fastify API server behavior against real database connections (PostgreSQL or SQLite via TypeORM). These tests exercise controllers, services, security middleware, and database entities.

### Execution Command and Suites
The root `test-api` script runs database migration checks followed by separate suites for Community Edition (`test-ce`), Enterprise Edition (`test-ee`), and Cloud configuration layers (`test-cloud`) [package.json:38]():

```json
"test-api": "turbo run check-migrations test-ce test-ee test-cloud --filter=api --concurrency=1"
```

### Data Flow and Database Setup
Integration tests inject requests directly into the Fastify instance initialized in `app.ts` using `app.inject()` and isolate state via helper fixtures [packages/server/api/test/helpers/mocks/index.ts:1-20]().

```mermaid
sequenceDiagram
    participant TestScript as "cloud.test.ts"
    participant FastifyApp as "app.ts"
    participant DBConn as "database-connection.ts"
    participant DB as "PostgreSQL/SQLite"

    TestScript->>FastifyApp: app.inject({ method: "POST", url: "/api/v1/..." })
    FastifyApp->>DBConn: DataSource initializes entities (database-connection.ts)
    DBConn->>DB: Execute TypeORM migrations / queries
    DB-->>DBConn: Entity records
    DBConn-->>FastifyApp: Response Payload
    FastifyApp-->>TestScript: HTTP 200 / Assertion result
```

**Sources:**
- [package.json:38]()
- [packages/server/api/src/app/database/database-connection.ts:1-76]()
- [packages/server/api/test/helpers/mocks/index.ts:1-20]()

---

## Engine and Worker Tests

Engine and worker tests validate the core execution pipeline where flows are parsed, sandboxed via `isolated-vm` or Deno, and dispatched through BullMQ queues.

- **Worker Execution Tests**: Located under `packages/server/worker/test/lib/worker.test.ts` and `worker-settings-override.test.ts`, these tests verify task scheduling, concurrency limits, and job metadata aggregation handled by `packages/server/worker/src/lib/worker.ts`.
- **Sandbox Integration**: Tests ensure that step inputs and environment configs are securely passed to sandboxed runtimes without leaking host memory or file systems.

```mermaid
graph TB
    WorkerTest["packages/server/worker/test/lib/worker.test.ts"] --> WorkerCore["packages/server/worker/src/lib/worker.ts"]
    WorkerCore --> ExecuteFlow["packages/server/worker/src/lib/execute/jobs/execute-flow.ts"]
    ExecuteFlow --> Sandbox["@activepieces/sandbox"]

    style WorkerTest fill:none
    style WorkerCore fill:none
    style ExecuteFlow fill:none
    style Sandbox fill:none
```

**Sources:**
- [packages/server/worker/package.json:7-12]()
- [packages/server/worker/src/lib/worker.ts:1-10]()
- [packages/server/worker/src/lib/execute/jobs/execute-flow.ts:1-10]()

---

## Playwright End-to-End (E2E) Scenarios

End-to-end tests use Playwright against a running instance of Activepieces to validate critical user journeys in the frontend and backend integration.

### Configuration and Suites
- **Configuration**: Defined in `packages/tests-e2e/playwright.config.ts`, handling browsers, retries, and test server URLs [package.json:28]().
- **Test Execution**: Triggered via `npm run test:e2e` or specialized scripts like `test:sandbox-e2e` [package.json:28-29](). Scenarios include user sign-up, flow creation, step configuration, and dashboard navigation.

**Sources:**
- [package.json:28-29]()
- [packages/tests-e2e/playwright.config.ts:1-50]()

---

## Smoke-Test Scripts and CI Scenarios

Lightweight smoke tests validate targeted infrastructure integrations and failure modes before releases or deployments.

- **S3 Storage and Limits**: Smoke tests verify file storage abstraction layers (DB vs S3), memory limit enforcement, and execution delay / waitpoint mechanisms.
- **Workflow Automation**: CI pipeline workflows (such as `.github/workflows/smoke-test.yml`) orchestrate multi-container deployments via Docker Compose to check connectivity between the application server, PostgreSQL (`pgvector`), and Redis.

```mermaid
graph LR
    CIWorkflow[".github/workflows/smoke-test.yml"] --> DockerCompose["docker-compose.yml"]
    DockerCompose --> AppContainer["app (AP_CONTAINER_TYPE=APP)"]
    DockerCompose --> WorkerContainer["worker (AP_CONTAINER_TYPE=WORKER)"]
    DockerCompose --> RedisStore["redis:7.0.7"]
    DockerCompose --> PostgresDB["pgvector/pgvector"]

    style CIWorkflow fill:none
    style DockerCompose fill:none
    style AppContainer fill:none
    style WorkerContainer fill:none
    style RedisStore fill:none
    style PostgresDB fill:none
```

**Sources:**
- [.github/workflows/smoke-test.yml:1-20]()
- [docker-compose.yml:1-57]()

---

## Benchmark Tooling and Performance Testing

Activepieces includes performance and benchmarking utilities to evaluate execution throughput and API latency under load.

- **CLI Benchmark Command**: The CLI package implements load testing routines utilizing tools like `autocannon` to simulate high volumes of concurrent flow executions [bun.lock:71-85]().
- **Sandbox Infrastructure**: Kubernetes configurations (`benchmark/k8s-sandbox.yaml`) support distributed worker scaling tests.

**Sources:**
- [bun.lock:71-85]()
- [packages/cli/package.json:38]()

---

## Summary of Testing Tools

| Tool | Purpose | Command / Configuration |
|------|-------|-------------------------|
| **Vitest** | Unit and service-level testing | `npx vitest` / `npm run test-unit` [package.json:37]() |
| **TypeORM / Fastify** | API Integration tests (CE/EE/Cloud) | `npm run test-api` [package.json:38]() |
| **Playwright** | Browser-based E2E scenarios | `npm run test:e2e` [package.json:28]() |
| **Turbo** | Monorepo build and test orchestration | `npx turbo run test` [package.json:37]() |
| **Bun** | Package runner and runtime | `bun install` [package.json:4]() |

**Sources:**
- [package.json:4-41]()
- [packages/tests-e2e/playwright.config.ts:1-50]()

---

# Page: Knowledge Base and Agent Skills

# Knowledge Base and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [brain/knowledge/ai-intelligence/ai-providers.md](brain/knowledge/ai-intelligence/ai-providers.md)
- [brain/knowledge/connections-auth/ce-authentication.md](brain/knowledge/connections-auth/ce-authentication.md)
- [brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md](brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md)
- [brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md](brain/knowledge/decisions/000041-ai-model-tiers-are-published-to-the-cdn-from-a-second-console.md)
- [brain/knowledge/engineering/ci-pr-review-hygiene.md](brain/knowledge/engineering/ci-pr-review-hygiene.md)
- [brain/knowledge/engineering/server-module-anatomy.md](brain/knowledge/engineering/server-module-anatomy.md)
- [brain/knowledge/memory.md](brain/knowledge/memory.md)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [docs/install/reference/breaking-changes.mdx](docs/install/reference/breaking-changes.mdx)
- [docs/install/reference/environment-variables.mdx](docs/install/reference/environment-variables.mdx)
- [packages/core/shared/src/lib/core/flag/flag.ts](packages/core/shared/src/lib/core/flag/flag.ts)
- [packages/core/utils/test/ai-provider-credentials.test.ts](packages/core/utils/test/ai-provider-credentials.test.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/ai/ai-provider-controller.ts](packages/server/api/src/app/ai/ai-provider-controller.ts)
- [packages/server/api/src/app/ai/ai-provider-service.ts](packages/server/api/src/app/ai/ai-provider-service.ts)
- [packages/server/api/src/app/ai/ai-provider.module.ts](packages/server/api/src/app/ai/ai-provider.module.ts)
- [packages/server/api/src/app/ai/providers/ai-provider.ts](packages/server/api/src/app/ai/providers/ai-provider.ts)
- [packages/server/api/src/app/ai/providers/anthropic-provider.ts](packages/server/api/src/app/ai/providers/anthropic-provider.ts)
- [packages/server/api/src/app/ai/providers/azure-provider.ts](packages/server/api/src/app/ai/providers/azure-provider.ts)
- [packages/server/api/src/app/ai/providers/bedrock-provider.ts](packages/server/api/src/app/ai/providers/bedrock-provider.ts)
- [packages/server/api/src/app/ai/providers/google-provider.ts](packages/server/api/src/app/ai/providers/google-provider.ts)
- [packages/server/api/src/app/ai/providers/index.ts](packages/server/api/src/app/ai/providers/index.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts](packages/server/api/src/app/ai/providers/openai-compatible-gateway-provider.ts)
- [packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts](packages/server/api/src/app/ai/providers/openai-compatible-vendor.ts)
- [packages/server/api/src/app/ai/providers/openai-provider.ts](packages/server/api/src/app/ai/providers/openai-provider.ts)
- [packages/server/api/src/app/ai/providers/openrouter-provider.ts](packages/server/api/src/app/ai/providers/openrouter-provider.ts)
- [packages/server/api/src/app/authentication/lib/zerobounce.ts](packages/server/api/src/app/authentication/lib/zerobounce.ts)
- [packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts](packages/server/api/src/app/database/migration/postgres/1781206955649-AddThemeColorsToPlatform.ts)
- [packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts](packages/server/api/src/app/ee/flags/enterprise-flags.hooks.ts)
- [packages/server/api/src/app/flags/flag.module.ts](packages/server/api/src/app/flags/flag.module.ts)
- [packages/server/api/src/app/flags/flag.service.ts](packages/server/api/src/app/flags/flag.service.ts)
- [packages/server/api/src/app/flags/theme.ts](packages/server/api/src/app/flags/theme.ts)
- [packages/server/api/src/app/helper/system-validator.ts](packages/server/api/src/app/helper/system-validator.ts)
- [packages/server/api/src/app/helper/system/system-props.ts](packages/server/api/src/app/helper/system/system-props.ts)
- [packages/server/api/src/app/helper/system/system.ts](packages/server/api/src/app/helper/system/system.ts)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/server/api/test/helpers/describe-with-auth.ts](packages/server/api/test/helpers/describe-with-auth.ts)
- [packages/server/api/test/helpers/test-context.ts](packages/server/api/test/helpers/test-context.ts)
- [packages/server/api/test/integration/ce/flags/flags.test.ts](packages/server/api/test/integration/ce/flags/flags.test.ts)
- [packages/server/api/test/integration/cloud/authn/federated-authn.test.ts](packages/server/api/test/integration/cloud/authn/federated-authn.test.ts)
- [packages/server/api/test/integration/ee/flags/flags.test.ts](packages/server/api/test/integration/ee/flags/flags.test.ts)
- [packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts](packages/server/api/test/unit/app/ai/providers/openai-compatible-suggestions.test.ts)
- [packages/server/api/test/unit/app/authentication/zerobounce.test.ts](packages/server/api/test/unit/app/authentication/zerobounce.test.ts)
- [packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts](packages/web/src/app/routes/platform/setup/ai/providers-tab/provider-credentials.ts)
- [packages/web/src/features/agents/ai-model/hooks.ts](packages/web/src/features/agents/ai-model/hooks.ts)
- [packages/web/src/features/agents/ai-providers.ts](packages/web/src/features/agents/ai-providers.ts)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)
- [packages/web/src/features/platform-admin/api/ai-provider-api.ts](packages/web/src/features/platform-admin/api/ai-provider-api.ts)

</details>



## Purpose and Scope

This document specifies the internal engineering knowledge base, architectural decision records (ADRs), domain documentation (`brain/knowledge/`), AI coding-agent configuration assets (`.agents/`, `.claude/`, `.cursor/`), code ownership policies (`CODEOWNERS`), and pull request hygiene frameworks within the Activepieces repository.

Sources: `README.md:1-153` [README.md](), `brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32` [brain/knowledge/engineering/ci-pr-review-hygiene.md]()

---

## 1. Engineering Knowledge Base (`brain/knowledge`)

The repository maintains an in-tree engineering brain under the `brain/knowledge/` directory. This acts as the canonical reference for domain architecture, background context, and design decisions, eliminating tribal knowledge silos.

### Structural Organization

- **`brain/knowledge/decisions/`**: Contains sequential Architectural Decision Records (ADRs) tracking significant system shifts, such as managed AI provider billing migration or sign-up protection mechanisms [brain/knowledge/ai-intelligence/ai-providers.md:1-68] [brain/knowledge/decisions/000032-a-signup-address-is-checked-against-zerobounce-not-a-bundled-blocklist.md]().
- **`brain/knowledge/ai-intelligence/`**: Deep-dives into AI runtime mechanics, model tier catalogs, and provider implementations (`ai-providers.md`) [brain/knowledge/ai-intelligence/ai-providers.md:1-68]().
- **`brain/knowledge/engineering/`**: Engineering procedures, server module anatomy [brain/knowledge/engineering/server-module-anatomy.md](), and pull request review hygiene policies [brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32]().

### Natural Language to Code Entity Mapping

The knowledge base is explicitly coupled to concrete codebase packages, controllers, and services. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ADR & Domain Notes (brain/knowledge/)"]
        B["AI Provider Architecture (ai-providers.md)"]
    end

    subgraph "Code Entity Space"
        C["aiProviderModule (ai-provider.module.ts)"]
        D["aiProviderService (ai-provider-service.ts)"]
        E["systemValidator (system-validator.ts)"]
        F["flagService (flag.service.ts)"]
    end

    A -->|"Documents design"| C
    B -->|"Specifies specs for"| D
    A -->|"Validates config rules"| E
    A -->|"Defines flag behavior"| F
```
*Figure 1: Mapping knowledge base documentation nodes to execution and control entities.*

Sources: `brain/knowledge/ai-intelligence/ai-providers.md:1-68` [brain/knowledge/ai-intelligence/ai-providers.md](), `brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32` [brain/knowledge/engineering/ci-pr-review-hygiene.md]()

---

## 2. AI Coding-Agent Assets and Rules

Activepieces enforces repository-wide coding standards for automated AI assistants (such as Claude Code, Cursor, and Windsurf) via hidden configuration assets placed at the repository root.

### Asset Breakdown

- **`.agents/skills/`**: Encapsulates specific domain instructions, refactoring scripts, and package management workflows for coding agents.
- **`.claude/`**: Configuration rules defining formatting, safety invariants, and architectural boundaries for Claude interactions.
- **`.cursor/`**: Custom workspace rules for the Cursor editor ensuring proper module boundaries across Turborepo packages.

### Agent Workflow Integration

```mermaid
graph TD
    subgraph "Agent Workspace Assets"
        A[".agents/skills/"]
        B[".claude/ rules"]
        C[".cursor/ rules"]
    end

    subgraph "Code Execution & Validation"
        D["pr-size-check.ts"]
        E["system-validator.ts"]
        F["Turborepo build targets"]
    end

    A -->|"Guides task execution"| D
    B -->|"Enforces type invariants"| E
    C -->|"Validates package boundaries"| F
```
*Figure 2: Integration flow between AI coding-agent configuration files and validation harnesses.*

Sources: `README.md:1-153` [README.md](), `packages/server/api/src/app/helper/system-validator.ts:1-93` [packages/server/api/src/app/helper/system-validator.ts]()

---

## 3. Code Ownership and Policies (`CODEOWNERS`)

Repository code ownership is codified in `.github/CODEOWNERS`, delegating reviews to core engineering teams without bot intermediation [brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32]().

### Ownership Matrix

- **`@activepieces/core`**: Catch-all default owner for general monorepo workspace files.
- **`@activepieces/pieces`**: Exclusive owner of all piece implementations under `/packages/pieces/`.
- **`@activepieces/platform`**: Owners of core execution paths, including `/packages/server/engine/`, `/packages/server/worker/`, and `/packages/core/execution/`.
- **Exempt Paths**: Paths such as `/bun.lock` and `/brain/` carry an empty owner column, exempting PRs touching solely documentation or lockfile updates from mandatory code-owner review gating [brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32]().

Sources: `brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32` [brain/knowledge/engineering/ci-pr-review-hygiene.md]()

---

## 4. PR Review Hygiene, Sizing Budgets, and CI Gates

Activepieces enforces strict pull request review hygiene policies governed by automated checks in `.github/workflows/` and sizing logic defined in `tools/scripts/pr-size-check.ts` [brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32]().

### Per-Area Size Gating

Pull requests are evaluated for meaningful lines added or subtracted (ignoring lockfiles, translations, and snapshots). If an area exceeds its budget, the PR size gate fails:
- **Engine, Worker, and Execution combined**: 300 lines limit.
- **`core/shared`**: 250 lines limit.
- **`server/api`**: 600 lines limit.
- **`packages/web`**: 1200 lines limit.

*Test Isolation*: Test files (`TEST_PATTERNS`) are evaluated in their own category and are never charged against the code coverage area they test [brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32]().

Sources: `brain/knowledge/engineering/ci-pr-review-hygiene.md:1-32` [brain/knowledge/engineering/ci-pr-review-hygiene.md]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-agents.md](brain/knowledge/ai-intelligence/ai-agents.md)
- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [brain/knowledge/flows-execution/chat.md](brain/knowledge/flows-execution/chat.md)
- [packages/core/execution/package.json](packages/core/execution/package.json)
- [packages/core/execution/src/lib/workers/job-data.ts](packages/core/execution/src/lib/workers/job-data.ts)
- [packages/core/execution/src/lib/workers/worker-contract.ts](packages/core/execution/src/lib/workers/worker-contract.ts)
- [packages/core/shared/src/lib/ee/agent/index.ts](packages/core/shared/src/lib/ee/agent/index.ts)
- [packages/core/utils/src/lib/ai-provider-health.ts](packages/core/utils/src/lib/ai-provider-health.ts)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts](packages/server/api/src/app/ee/agent/agent-conversation-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-entity.ts](packages/server/api/src/app/ee/agent/agent-conversation-entity.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-service.ts](packages/server/api/src/app/ee/agent/agent-conversation-service.ts)
- [packages/server/api/src/app/ee/agent/agent-helpers.ts](packages/server/api/src/app/ee/agent/agent-helpers.ts)
- [packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts](packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts)
- [packages/server/api/src/app/ee/agent/agent-run-controller.ts](packages/server/api/src/app/ee/agent/agent-run-controller.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
- [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts](packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts)
- [packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts](packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts)
- [packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts](packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts)
- [packages/server/api/src/app/helper/domain-helper.ts](packages/server/api/src/app/helper/domain-helper.ts)
- [packages/server/api/src/app/helper/jwt-utils.ts](packages/server/api/src/app/helper/jwt-utils.ts)
- [packages/server/api/src/app/helper/network-utils.ts](packages/server/api/src/app/helper/network-utils.ts)
- [packages/server/api/src/app/mcp/mcp-entity.ts](packages/server/api/src/app/mcp/mcp-entity.ts)
- [packages/server/api/src/app/mcp/mcp-module.ts](packages/server/api/src/app/mcp/mcp-module.ts)
- [packages/server/api/src/app/mcp/mcp-platform-controller.ts](packages/server/api/src/app/mcp/mcp-platform-controller.ts)
- [packages/server/api/src/app/mcp/mcp-server-builder.ts](packages/server/api/src/app/mcp/mcp-server-builder.ts)
- [packages/server/api/src/app/mcp/mcp-server-controller.ts](packages/server/api/src/app/mcp/mcp-server-controller.ts)
- [packages/server/api/src/app/mcp/mcp-service.ts](packages/server/api/src/app/mcp/mcp-service.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts)
- [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts](packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts)
- [packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts](packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts)
- [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts](packages/server/api/src/app/workers/rpc/worker-rpc-service.ts)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts](packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts](packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts](packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts](packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts](packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts)
- [packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts](packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



This document covers the advanced capabilities and enterprise features available in Activepieces, including execution management, error recovery, observability, AI infrastructure, and white-labeling. These features provide sophisticated platform management capabilities beyond basic flow construction.

## Feature Overview

Advanced features are organized into several specialized domains:

*   **Reliability & Recovery**: Systems for pausing flows, implementing retry strategies, and handling complex execution errors.
*   **Observability**: Instrumentation for monitoring platform health and flow execution performance.
*   **Governance & Release**: Git integration for version control and environment-based release management.
*   **AI & Extensibility**: Model Context Protocol (MCP) server integration, tool provisioning, and AI agent runtime execution.
*   **White-labeling**: Embedding the flow builder into third-party applications, platform branding, and managed authentication.
*   **Human-in-the-loop**: Interactive triggers for forms, chat interfaces, and waitpoint resumption.

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:26-28](), [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-45]()

---

## 7.1 Pause, Resume and Waitpoints

Activepieces allows flows to suspend execution via different pause types (`PauseType.DELAY` and `PauseType.WEBHOOK`), creating waitpoints that can later be resumed via dedicated resume URLs or fan-out dispatcher jobs. Paused run metadata is stored persistently, and the engine coordinates queue scheduling to resume execution seamlessly when triggered.

For details, see [Pause, Resume and Waitpoints](#7.1).

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:26-28](), [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:100-111]()

---

## 7.2 Retry and Error Handling

For handling transient failures and step-level errors, the platform supports exponential backoff retry logic and strategies via `FlowRetryStrategy` (`FROM_FAILED_STEP` or `ON_LATEST_VERSION`). Users can perform bulk retries, configure `continueOnFailure` behaviors on individual steps, and classify execution errors into system, provider, or user faults.

For details, see [Retry and Error Handling](#7.2).

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:115-155](), [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:58-76]()

---

## 7.3 Observability and Monitoring

Production monitoring is powered by OpenTelemetry instrumentation, Sentry error tracking, and structured logging via `Pino`. The platform collects health checks, system usage metrics, and dispatches automated alerting and issue notification emails when runs fail unexpectedly.

For details, see [Observability and Monitoring](#7.3).

Sources: [packages/server/api/src/app/webhooks/webhook.service.ts:9-9](), [packages/server/api/src/app/ee/alerts/alerts-service.ts:29-78]()

---

## 7.4 Git Sync and Releases

Enterprise environments can integrate with Git repositories to synchronize flows, track project state diffs via dedicated diff services, and manage project release pipelines across development, staging, and production environments.

For details, see [Git Sync and Releases](#7.4).

Sources: [packages/server/api/src/app/ee/projects/project-release/project-state/project-state.service.ts:16-140]()

---

## 7.5 MCP Server and AI Agents

Activepieces features an advanced Model Context Protocol (MCP) server and AI agent runtime. The platform bridges natural language prompts and autonomous tool execution with backend entities, supporting per-project MCP endpoints, OAuth PKCE flows, and agent turns executed in worker processes.

### MCP and AI Entity Bridge

```mermaid
graph LR
    subgraph "Natural Language Space (AI Agents)"
        AGENT["AgentEntity (Draft/Published)"]
        PROMPT["System Prompt / Instructions"]
        TOOLS["AgentToolType (Piece, Flow, MCP)"]
    end

    subgraph "Code Entity Space (Backend)"
        AGENT_SERVICE["agentService.ts"]
        MCP_AUTH["McpAuthType (OAuth2, PKCE)"]
        PIECE_MAP["pieceMetadataService"]
        FLOW_MAP["flowService"]
    end

    AGENT --> TOOLS
    TOOLS -- "Piece" --> PIECE_MAP
    TOOLS -- "Flow" --> FLOW_MAP
    AGENT_SERVICE -- "Manages" --> AGENT
    AGENT_SERVICE -- "Validates" --> MCP_AUTH
```

Sources: [packages/server/api/src/app/ee/agent/agent-service.ts:2-23](), [packages/server/api/src/app/mcp/mcp-service.ts:11-30]()

For details, see [MCP Server and AI Agents](#7.5), including:
- [MCP Server and Tools](#7.5.1)
- [Agent Runtime and Conversations](#7.5.2)

Sources: [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-60](), [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-50]()

---

## 7.6 Embedding and White-labeling

The platform provides comprehensive embedding capabilities via the embed SDK, managed authentication through external token exchanges, signing keys, custom domains, platform branding, and Role-Based Access Control (RBAC) middleware designed for embedding the flow builder directly into third-party SaaS applications.

For details, see [Embedding and White-labeling](#7.6).

Sources: [packages/server/api/src/app/mcp/mcp-server-controller.ts:14-35]()

---

## 7.7 Human Input: Forms and Chat

Activepieces supports interactive workflows through `form_submission` and `chat_submission` triggers, exposing public form and chat endpoints with `waitForResponse` behaviors, custom branding, and specialized frontend rendering components.

### Human Input Interaction Flow

```mermaid
sequenceDiagram
    participant User as "End User (Public UI)"
    participant Webhook as "webhookController"
    participant Service as "webhookService"
    participant Engine as "engine-controller"

    User->>Webhook: Submit Form/Chat (POST /:flowId)
    Webhook->>Service: handleWebhook(async: true)
    Service->>Engine: Queue Job (WorkerJobType.EXECUTE_FLOW)
    Note over Service: Returns 200 OK / Accepted
    Engine-->>User: Streaming Response (via run-progress)
```

Sources: [packages/server/api/src/app/webhooks/webhook-controller.ts:51-81](), [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:104-120]()

For details, see [Human Input: Forms and Chat](#7.7).

---

## 7.8 Platform Copilot: Chat with AI

The platform-level AI assistant provides an integrated conversational interface for managing projects using natural language. It manages conversation persistence, streams completions, applies tool approval gates and action previews, and exposes project resources and MCP tools securely.

### Platform Copilot Architecture

```mermaid
graph TD
    USER["User (Web UI)"] --> CONV_CTRL["agentConversationController"]
    CONV_CTRL --> CONV_SERV["agentConversationService"]
    CONV_SERV --> AGENT_ENTITY["AgentEntity (Copilot Config)"]
    CONV_SERV --> TOOL_EXEC["Tool Execution (Flows/Pieces)"]
    CONV_SERV --> DB[("Conversation History")]
```

Sources: [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts:1-20](), [packages/server/api/src/app/ee/agent/agent-service.ts:106-132]()

For details, see [Platform Copilot: Chat with AI](#7.8).

---

# Page: Pause, Resume and Waitpoints

# Pause, Resume and Waitpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/pieces/community/discord/src/lib/actions/send-approval-message.ts](packages/pieces/community/discord/src/lib/actions/send-approval-message.ts)
- [packages/pieces/community/slack/package.json](packages/pieces/community/slack/package.json)
- [packages/pieces/community/slack/src/index.ts](packages/pieces/community/slack/src/index.ts)
- [packages/pieces/community/slack/src/lib/actions/add-reaction-to-message.ts](packages/pieces/community/slack/src/lib/actions/add-reaction-to-message.ts)
- [packages/pieces/community/slack/src/lib/actions/delete-message.ts](packages/pieces/community/slack/src/lib/actions/delete-message.ts)
- [packages/pieces/community/slack/src/lib/actions/get-channel-history.ts](packages/pieces/community/slack/src/lib/actions/get-channel-history.ts)
- [packages/pieces/community/slack/src/lib/actions/get-message.ts](packages/pieces/community/slack/src/lib/actions/get-message.ts)
- [packages/pieces/community/slack/src/lib/actions/invite-user-to-channel.ts](packages/pieces/community/slack/src/lib/actions/invite-user-to-channel.ts)
- [packages/pieces/community/slack/src/lib/actions/request-action-direct-message.ts](packages/pieces/community/slack/src/lib/actions/request-action-direct-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-action-message.ts](packages/pieces/community/slack/src/lib/actions/request-action-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-approval-direct-message.ts](packages/pieces/community/slack/src/lib/actions/request-approval-direct-message.ts)
- [packages/pieces/community/slack/src/lib/actions/request-approval-message.ts](packages/pieces/community/slack/src/lib/actions/request-approval-message.ts)
- [packages/pieces/community/slack/src/lib/actions/retrieve-thread-messages.ts](packages/pieces/community/slack/src/lib/actions/retrieve-thread-messages.ts)
- [packages/pieces/community/slack/src/lib/actions/send-direct-message-action.ts](packages/pieces/community/slack/src/lib/actions/send-direct-message-action.ts)
- [packages/pieces/community/slack/src/lib/actions/send-message-action.ts](packages/pieces/community/slack/src/lib/actions/send-message-action.ts)
- [packages/pieces/community/slack/src/lib/actions/set-channel-topic.ts](packages/pieces/community/slack/src/lib/actions/set-channel-topic.ts)
- [packages/pieces/community/slack/src/lib/actions/update-message.ts](packages/pieces/community/slack/src/lib/actions/update-message.ts)
- [packages/pieces/community/slack/src/lib/actions/upload-file.ts](packages/pieces/community/slack/src/lib/actions/upload-file.ts)
- [packages/pieces/community/slack/src/lib/common/props.ts](packages/pieces/community/slack/src/lib/common/props.ts)
- [packages/pieces/community/slack/src/lib/common/request-action.ts](packages/pieces/community/slack/src/lib/common/request-action.ts)
- [packages/pieces/community/slack/src/lib/common/utils.ts](packages/pieces/community/slack/src/lib/common/utils.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-command-in-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-command-in-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-command.ts](packages/pieces/community/slack/src/lib/triggers/new-command.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-mention-in-direct-message.ts](packages/pieces/community/slack/src/lib/triggers/new-mention-in-direct-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-mention.ts](packages/pieces/community/slack/src/lib/triggers/new-mention.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-message-in-channel.ts](packages/pieces/community/slack/src/lib/triggers/new-message-in-channel.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-message.ts](packages/pieces/community/slack/src/lib/triggers/new-message.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-reaction-added.ts](packages/pieces/community/slack/src/lib/triggers/new-reaction-added.ts)
- [packages/pieces/community/slack/src/lib/triggers/new-reaction-removed.ts](packages/pieces/community/slack/src/lib/triggers/new-reaction-removed.ts)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



## Purpose and Scope

This document details the architecture and implementation of flow pausing, resumption, waitpoints, and fan-out dispatching in Activepieces. This subsystem allows flow executions to pause indefinitely or for specific durations—waiting for delayed timestamps, incoming webhooks, human approvals, or fan-out iterations—and subsequently resume stateful execution via queue-backed dispatchers.

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:1-32](), [packages/server/api/src/app/webhooks/webhook.service.ts:1-26]()

---

## Pause Types and Metadata Storage

When a flow execution encounters a step that requires waiting (such as a delay or an external webhook callback), the engine transitions the run into a paused state. The run's database entity (`FlowRunEntity`) persists this state alongside specialized metadata (`pauseMetadata`) containing all necessary context to resume.

### PauseType Enum

Activepieces defines pause behavior through the `PauseType` discriminator:
- `DELAY`: Pauses execution until a specified `resumeDateTime` is reached.
- `WEBHOOK`: Pauses execution waiting for an external HTTP request to a generated resume endpoint.

```mermaid
graph TB
    subgraph "Code Entity Space"
        FlowRunEntity["FlowRunEntity (TypeORM Entity)"]
        FlowRunService["flowRunService"]
        PauseMetadata["pauseMetadata (JSONB column)"]
    end
    
    subgraph "Natural Language Space"
        ActiveRun["Active Flow Run"] --> EncounterWait["Encounters Wait / Delay / Webhook Step"]
        EncounterWait --> SetPaused["Set Status to PAUSED"]
        SetPaused --> StoreMeta["Serialize and Store pauseMetadata"]
    end
    
    FlowRunEntity -->|stores| PauseMetadata
    FlowRunService -->|updates status & metadata| FlowRunEntity
```
**Diagram: Flow Run Pause Data Flow**

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:28-32]()

---

## Waitpoint Creation and Resume URLs

Waitpoints track specific synchronization points or suspension boundaries in a flow run. When a flow pauses at a waitpoint, `waitpointService` records the suspension context.

### Resume URL Generation and Ingestion

For `WEBHOOK` and interactive approval steps, the platform generates unique resume URLs. External entities (such as human approvers clicking a button or external webhooks firing) invoke these URLs. The `webhookService` receives these requests, matches them against active waitpoints, resolves the correct `FlowVersionId`, and queues the run for resumption.

```mermaid
sequenceDiagram
    participant Ext as "External System / User"
    participant WC as "webhookController"
    participant WS as "webhookService"
    participant FRS as "flowRunService"
    participant DB as "PostgreSQL (flow_run)"
    participant Q as "jobQueue"

    Ext->>WC: POST /v1/webhooks/:flowId or Resume URL
    WC->>WS: handleWebhook({ data, flowId, ... })
    WS->>DB: query Flow and FlowVersion via flowExecutionCache
    WS->>FRS: upsert / queue resumption
    FRS->>DB: UPDATE flow_run SET status = 'QUEUED'
    FRS->>Q: add(WorkerJobType.EXECUTE_FLOW)
    Q-->>Ext: Return HTTP 200 / Accepted
```
**Diagram: Webhook Ingestion and Resume Flow**

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:37-43](), [packages/server/api/src/app/webhooks/webhook.service.ts:45-87](), [packages/server/api/src/app/webhooks/webhook-controller.ts:18-76]()

---

## Fan-Out Dispatcher Jobs

When handling parallel iterations, loops, or batch processing that split into multiple execution branches, Activepieces utilizes fan-out dispatcher jobs. The `fan-out-dispatcher-job.ts` component coordinates spawning sub-runs or individual iteration tasks, maintaining indexing via `dispatchIndex` and `parentWaitpointId` on `FlowRunEntity`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Dispatcher["fan-out-dispatcher-job.ts"]
        JobQueue["jobQueue (BullMQ)"]
        ChildRun["FlowRunEntity (dispatchIndex set)"]
        Waitpoint["waitpointService"]
    end

    Dispatcher -->|dispatches batches| JobQueue
    JobQueue -->|spawns| ChildRun
    ChildRun -->|references| Waitpoint
```
**Diagram: Fan-Out Dispatcher Architecture**

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-62](), [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts:1-20]()

---

## Queueing, Resuming, and Retrying Paused Runs

Paused or failed runs can be resumed or retried through explicit API calls or automated schedules. The `flowRunService` manages retries and queue re-insertion.

### Retry Strategies

When a user or system initiates a retry via `flowRunService.retry()`, the `FlowRetryStrategy` dictates behavior:
- `FROM_FAILED_STEP`: Resumes execution starting from the failed or paused step output.
- `ON_LATEST_VERSION`: Restarts the run from the trigger using the latest published or draft flow version.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant FRC as "flowRunController"
    participant FRS as "flowRunService"
    participant DB as "PostgreSQL"
    participant Q as "jobQueue"
    participant Worker as "Worker Process"

    Client->>FRC: POST /flow-runs/:id/retry
    FRC->>FRS: retry({ flowRunId, strategy, projectId })
    FRS->>DB: SELECT * FROM flow_run WHERE id = :id
    FRS->>DB: UPDATE flow_run SET status = 'QUEUED'
    FRS->>Q: add(WorkerJobType.EXECUTE_FLOW)
    Q->>Worker: Pull job and execute step execution
    Worker->>DB: Save updated run status & logs
```
**Diagram: Flow Run Retry and Queue Execution Sequence**

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:128-156](), [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:59-77]()

---

## Lifecycle Side Effects on Resume and Finish

When a flow run transitions between states (such as starting, pausing, resuming, retrying, or finishing), `flowRunSideEffects` executes hooks to record audit logs, emit application events via `applicationEvents`, and clean up waitpoints.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SideEffects["flowRunSideEffects"]
        WaitpointService["waitpointService"]
        AppEvents["applicationEvents"]
    end

    SideEffects -->|onFinish| WaitpointService
    SideEffects -->|onFinish / onResume / onRetry| AppEvents
```
**Diagram: Lifecycle Side Effects Architecture**

Sources: [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts:11-60]()

---

# Page: Retry and Error Handling

# Retry and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



## Purpose and Scope

This document describes the retry and error handling mechanisms in Activepieces for dealing with failed flow executions. The platform implements multi-layered failure resilience across the API service, background workers, and execution engine:

1.  **Automatic action-level retries and `continueOnFailure`** behavior for handling transient piece or code step errors.
2.  **Manual flow-level retries** via explicit strategies (`FROM_FAILED_STEP`, `ON_LATEST_VERSION`) initiated through the API or frontend dashboard.
3.  **Bulk retry and error management** allowing operators to re-run filtered sets of failed flow executions across projects.
4.  **Execution error classification** and metadata persistence (`failedStep` tracking in `FlowRunEntity`).

---

## Retry Strategies Overview

Activepieces supports two distinct strategies for manually retrying failed flow runs, encapsulated in the `FlowRetryStrategy` enum:

| Strategy | Description | Use Case |
| :--- | :--- | :--- |
| `FROM_FAILED_STEP` | Resumes execution from the step that failed, retaining prior successful step outputs. | Flow logic is correct; failure was due to a transient external outage. |
| `ON_LATEST_VERSION` | Restarts execution on the latest published or drafted version using original trigger data. | Flow logic or configuration was corrected after the failure occurred. |

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3]()

---

## Flow Retry Architecture

The following diagram illustrates how incoming retry requests map from API controller endpoints to service logic and job queue dispatchers.

```mermaid
flowchart TB
    subgraph "API Layer [flow-run-controller.ts]"
        RetryReq["POST /v1/flow-runs/:id/retry"]
        BulkRetryReq["POST /v1/flow-runs/retry"]
    end

    subgraph "Service Layer [flow-run-service.ts]"
        RetryFunc["flowRunService.retry()"]
        BulkRetryFunc["flowRunService.bulkRetry()"]
        Strategy{{"FlowRetryStrategy"}}
        FromFailed["FROM_FAILED_STEP"]
        OnLatest["ON_LATEST_VERSION"]
    end

    subgraph "Worker & Queue [job-queue.ts]"
        UpdateRun["flowRunRepo.save() / update()"]
        QueueJob["jobQueue.add()"]
    end

    RetryReq --> RetryFunc
    BulkRetryReq --> BulkRetryFunc
    BulkRetryFunc --> RetryFunc
    
    RetryFunc --> Strategy
    
    Strategy -->|"FROM_FAILED_STEP"| FromFailed
    Strategy -->|"ON_LATEST_VERSION"| OnLatest

    FromFailed --> UpdateRun
    UpdateRun --> QueueJob

    OnLatest --> QueueJob
```

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:59-77]()
* [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:92-105]()
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:128-198]()
* [packages/server/api/src/app/workers/job-queue/job-queue.ts:19]()

---

## FROM_FAILED_STEP Strategy

The `FROM_FAILED_STEP` strategy resumes an existing flow run from the exact step where failure occurred.

### Implementation Details

1.  **Retention & Validation Check**: `flowRunService.retry` fetches the populated run and ensures it falls within the execution retention window and is not a sub-run dispatched inside a flow loop [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:128-141]().
2.  **Credit Check**: Asserts that project credit limits have not been exhausted via `assertRunCreditsNotExceeded` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:16-16]() [packages/server/api/src/app/platform/billing-provider.ts:129-138]().
3.  **Status Reset**: Resets the run status to `QUEUED` and dispatches a resume job payload to `jobQueue` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:152-198]().

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:128-198]()
* [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts:40-49]()

---

## ON_LATEST_VERSION Strategy

The `ON_LATEST_VERSION` strategy instantiates a fresh flow execution using the trigger payload from the original failed run, mapped against the latest version of the flow.

### Implementation Details

1.  **Version Resolution**: Resolves the latest locked or published flow version [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:158-160]().
2.  **Payload Extraction**: Extracts the original trigger payload from the failed execution [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:161-163]().
3.  **New Execution Start**: Invokes `flowRunService(log).start()` with `ExecutionType.BEGIN` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:164-171]().

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:158-171]()

---

## Automatic Action-Level Retry and Continue on Failure

Automatic retries and failure handling occur inside the isolated execution engine when a step fails.

### Engine Execution & Callback Flow

```mermaid
flowchart TD
    subgraph "Engine & Worker [engine-controller.ts]"
        StepExec["Execute Step Logic"]
        ErrorCheck{{"Error Thrown?"}}
        RetryOpt{{"retryOnFailure Configured?"}}
        Backoff["Exponential Backoff Delay"]
        ContFail{{"continueOnFailure Configured?"}}
        Success["Step Status: SUCCEEDED"]
        Fail["Step Status: FAILED"]
    end

    subgraph "Server Callbacks [engine-run-callback-service.ts]"
        StepProgress["engineController.post('/step-progress')"]
        RunLogs["engineController.post('/run-logs')"]
    end

    StepExec --> ErrorCheck
    ErrorCheck -->|"No"| Success
    ErrorCheck -->|"Yes"| RetryOpt
    RetryOpt -->|"Yes"| Backoff
    Backoff --> StepExec
    RetryOpt -->|"No"| ContFail
    ContFail -->|"Yes"| Success
    ContFail -->|"No"| Fail

    Success --> StepProgress
    Fail --> StepProgress
    StepProgress --> RunLogs
```

Sources:
* [packages/server/api/src/app/workers/engine-controller.ts:74-96]()
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:3]()

---

## Execution Error Types and Metadata

Activepieces tracks failure details via the `failedStep` column stored on `FlowRunEntity`.

| Error / Status Type | Source | Retryable | Description |
| :--- | :--- | :--- | :--- |
| `FLOW_RUN_RETRY_OUTSIDE_RETENTION` | API Service | No | Run is older than the configured data retention window. |
| `ENTITY_NOT_FOUND` | Controller | No | Requested flow run ID does not exist in the project scope. |
| `StepOutputStatus.FAILED` | Engine | Yes | Step execution failed after exhausting retry attempts and `continueOnFailure` was false. |

### Querying Failed Steps

The API service queries failure metadata stored in JSONB columns (`failedStep`) via `flowRunService.list`:

```typescript
// packages/server/api/src/app/flows/flow-run/flow-run-service.ts:109-118
if (!isNil(params.failedStepName)) {
    query = query.andWhere('flow_run."failedStep"->>\'name\' = :failedStepName', {
        failedStepName: params.failedStepName,
    })
}
if (!isNil(params.failedStepMessage)) {
    query = query.andWhere('flow_run."failedStep"->>\'message\' ILIKE :failedStepMessage', {
        failedStepMessage: `%${params.failedStepMessage}%`,
    })
}
```

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:109-118]()
* [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:23-24]()

---

## Bulk Retry Operations

Operators can perform bulk retry actions across multiple flow runs via `POST /v1/flow-runs/retry`.

### Implementation Details

1.  **Criteria Filtering**: `flowRunService.bulkRetry` constructs dynamic TypeORM queries supporting `projectId`, `flowId`, `status`, `tags`, `createdAfter`, `createdBefore`, and `excludeFlowRunIds` [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-127]() [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:92-105]().
2.  **Parallel Execution with Concurrency Limits**: Matching runs are processed using `p-limit` to prevent resource saturation when retrying thousands of runs [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:5]() [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:92-105]().

Sources:
* [packages/server/api/src/app/flows/flow-run/flow-run-service.ts:44-200]()
* [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts:92-105]()
* [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts:24-159]()

---

# Page: Observability and Monitoring

# Observability and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/warm-ci-cache.yml](.github/workflows/warm-ci-cache.yml)
- [benchmark/EXPERIMENTS.md](benchmark/EXPERIMENTS.md)
- [benchmark/k8s-sandbox.yaml](benchmark/k8s-sandbox.yaml)
- [brain/knowledge/data-storage-observability/database.md](brain/knowledge/data-storage-observability/database.md)
- [brain/knowledge/engineering/ci-pipeline.md](brain/knowledge/engineering/ci-pipeline.md)
- [brain/knowledge/pieces-engine/pieces.md](brain/knowledge/pieces-engine/pieces.md)
- [docs/handbook/engineering/playbooks/database-migration.mdx](docs/handbook/engineering/playbooks/database-migration.mdx)
- [docs/install/architecture/benchmark.mdx](docs/install/architecture/benchmark.mdx)
- [docs/install/architecture/latency.mdx](docs/install/architecture/latency.mdx)
- [docs/install/configure-operate/production-setup.mdx](docs/install/configure-operate/production-setup.mdx)
- [docs/install/configure-operate/separate-workers.mdx](docs/install/configure-operate/separate-workers.mdx)
- [docs/resources/diagrams/worker-scaling.html](docs/resources/diagrams/worker-scaling.html)
- [docs/resources/diagrams/worker-scaling.png](docs/resources/diagrams/worker-scaling.png)
- [packages/cli/.eslintrc.json](packages/cli/.eslintrc.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/commands/benchmark.spec.ts](packages/cli/src/lib/commands/benchmark.spec.ts)
- [packages/cli/src/lib/commands/benchmark.ts](packages/cli/src/lib/commands/benchmark.ts)
- [packages/cli/src/lib/commands/build-piece.ts](packages/cli/src/lib/commands/build-piece.ts)
- [packages/cli/src/lib/commands/create-action.ts](packages/cli/src/lib/commands/create-action.ts)
- [packages/cli/src/lib/commands/create-piece.ts](packages/cli/src/lib/commands/create-piece.ts)
- [packages/cli/src/lib/commands/create-trigger.ts](packages/cli/src/lib/commands/create-trigger.ts)
- [packages/cli/src/lib/commands/generate-translation-file-for-piece.ts](packages/cli/src/lib/commands/generate-translation-file-for-piece.ts)
- [packages/cli/src/lib/commands/publish-piece.ts](packages/cli/src/lib/commands/publish-piece.ts)
- [packages/cli/src/lib/commands/sync-pieces.ts](packages/cli/src/lib/commands/sync-pieces.ts)
- [packages/cli/src/lib/utils/files.ts](packages/cli/src/lib/utils/files.ts)
- [packages/cli/src/lib/utils/piece-utils.ts](packages/cli/src/lib/utils/piece-utils.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/cli/tsconfig.spec.json](packages/cli/tsconfig.spec.json)
- [packages/core/shared/src/lib/core/health/index.ts](packages/core/shared/src/lib/core/health/index.ts)
- [packages/server/api/src/app/database/background-migration-runner.ts](packages/server/api/src/app/database/background-migration-runner.ts)
- [packages/server/api/src/app/database/migration-helpers.ts](packages/server/api/src/app/database/migration-helpers.ts)
- [packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts](packages/server/api/src/app/database/migration/postgres/background/1879000000000-RefetchMissingPieceTranslations.ts)
- [packages/server/api/src/app/database/rollback-migrations.ts](packages/server/api/src/app/database/rollback-migrations.ts)
- [packages/server/api/src/app/ee/alerts/alerts-service.ts](packages/server/api/src/app/ee/alerts/alerts-service.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts](packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts)
- [packages/server/api/src/app/ee/helper/email/email-service.ts](packages/server/api/src/app/ee/helper/email/email-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts](packages/server/api/src/app/flows/flow-run/flow-run-hooks.ts)
- [packages/server/api/src/app/health/health.module.ts](packages/server/api/src/app/health/health.module.ts)
- [packages/server/api/src/app/health/health.service.ts](packages/server/api/src/app/health/health.service.ts)
- [packages/server/api/src/app/helper/app-machine-cache.ts](packages/server/api/src/app/helper/app-machine-cache.ts)
- [packages/server/api/src/app/helper/system-jobs/common.ts](packages/server/api/src/app/helper/system-jobs/common.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts](packages/server/api/src/app/helper/system-jobs/system-job-failure-pager.ts)
- [packages/server/api/src/app/helper/system-jobs/system-job.ts](packages/server/api/src/app/helper/system-jobs/system-job.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-controller.ts)
- [packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts](packages/server/api/src/app/pieces/metadata/piece-metadata-service.ts)
- [packages/server/api/src/app/pieces/metadata/piece-translation-service.ts](packages/server/api/src/app/pieces/metadata/piece-translation-service.ts)
- [packages/server/api/src/app/pieces/piece-sync-service.ts](packages/server/api/src/app/pieces/piece-sync-service.ts)
- [packages/server/api/src/app/server.ts](packages/server/api/src/app/server.ts)
- [packages/server/api/src/assets/emails/footer.html](packages/server/api/src/assets/emails/footer.html)
- [packages/server/api/src/assets/emails/invitation-email.html](packages/server/api/src/assets/emails/invitation-email.html)
- [packages/server/api/src/assets/emails/issue-created.html](packages/server/api/src/assets/emails/issue-created.html)
- [packages/server/api/src/assets/emails/reset-password.html](packages/server/api/src/assets/emails/reset-password.html)
- [packages/server/api/src/assets/emails/verify-email.html](packages/server/api/src/assets/emails/verify-email.html)
- [packages/server/api/src/rollback.ts](packages/server/api/src/rollback.ts)
- [packages/server/api/test/integration/ce/database/background-migration-runner.test.ts](packages/server/api/test/integration/ce/database/background-migration-runner.test.ts)
- [packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts](packages/server/api/test/integration/ce/database/refetch-missing-piece-translations.test.ts)
- [packages/server/api/test/integration/ce/database/rollback.test.ts](packages/server/api/test/integration/ce/database/rollback.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts](packages/server/api/test/integration/ce/pieces/piece-metadata.test.ts)
- [packages/server/api/test/integration/ce/pieces/piece-translation.test.ts](packages/server/api/test/integration/ce/pieces/piece-translation.test.ts)
- [packages/server/api/test/unit/app/database/rollback-migrations.test.ts](packages/server/api/test/unit/app/database/rollback-migrations.test.ts)
- [packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts](packages/server/api/test/unit/app/helper/system-jobs/system-job-failure-pager.test.ts)
- [packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx](packages/web/src/app/routes/platform/infra/health/components/status-line-chart.tsx)
- [packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx](packages/web/src/app/routes/platform/infra/health/components/system-health-tab.tsx)
- [packages/web/src/features/pieces/api/pieces-api.ts](packages/web/src/features/pieces/api/pieces-api.ts)
- [packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx](packages/web/test/app/routes/platform/infra/health/components/system-health-tab.test.tsx)
- [tools/scripts/utils/publish-npm-package.ts](tools/scripts/utils/publish-npm-package.ts)

</details>



## Purpose and Scope
This page documents the observability and monitoring infrastructure in Activepieces, covering OpenTelemetry instrumentation, Sentry error tracking, structured logging with Pino, health checks, system usage metrics, and alerting/issue emails.

Sources: [packages/server/api/package.json:48-111](), [packages/server/api/src/app/server.ts:45-50]()

---

## Logging Architecture with Pino

Activepieces utilizes **Pino** for high-performance structured JSON logging across both API and worker components. The logging infrastructure is initialized during server setup and manages correlation IDs and log levels.

### Log Initialization and Levels
- **Levels**: Controlled by the `AP_LOG_LEVEL` environment variable, defaulting to `info`. Supported thresholds include `error`, `warn`, `info`, `debug`, and `trace`.
- **Pretty Printing**: Enabled via `AP_LOG_PRETTY=true` for local development environments.
- **Global Access**: Accessible across services via `system.globalLogger()` and Fastify's native `request.log`.

```mermaid
graph LR
    subgraph "API & Workers"
        A["setupBaseApp()"] --> B["system.globalLogger()"]
        C["systemJobsSchedule()"] --> D["createLogger()"]
    end
    
    subgraph "Log Output Streams"
        B --> E["stdout (JSON)"]
        D --> E
    end
    
    subgraph "Ingestion Platforms"
        E --> F["HyperDX / Loki / Datadog"]
    end
```

Sources: [packages/server/api/src/app/helper/system/system.ts:36-38](), [packages/server/api/src/app/server.ts:148-151]()

---

## Distributed Tracing and Metrics with OpenTelemetry

Activepieces integrates OpenTelemetry (OTel) for distributed tracing and performance metrics collection, governed by the `AP_OTEL_ENABLED` configuration flag.

### Tracing and Queue Metrics
- **OTLP Exporters**: Configured to export telemetry data to OTLP-compatible collectors or HyperDX (`AP_HYPERDX_TOKEN`).
- **BullMQ Monitoring**: Activated via `AP_OTEL_QUEUE_METRICS_ENABLED` to monitor queue latencies, job throughput, and active/waiting/failed states.

```mermaid
sequenceDiagram
    participant API as "apiApp (Fastify)"
    participant Worker as "systemJobWorker (BullMQ)"
    participant OTel as "OpenTelemetry SDK"
    participant Collector as "OTLP Collector"

    API->>OTel: "Trace Context Propagation"
    OTel->>Collector: "Export Span"
    API->>Worker: "Enqueue Job with TraceID"
    Worker->>OTel: "Start Job Span"
    OTel->>Collector: "Export Span"
```

Sources: [packages/server/api/src/app/helper/system-validator.ts:83-85](), [packages/server/api/package.json:48-53]()

---

## Error Tracking with Sentry

Exception management and error aggregation are handled via **Sentry**, supporting separate backend and frontend DSN configurations.

### Implementation Details
- **Backend Tracking**: Configured via `AP_SENTRY_DSN` in `packages/server/api/src/app/helper/exception-handler.ts`. Captures unhandled Fastify router errors, lifecycle exceptions, and worker task failures.
- **Frontend Tracking**: Configured via `AP_FRONTEND_SENTRY_DSN`, injected into the web client through `flagService`.

Sources: [packages/server/api/src/app/helper/system-validator.ts:72-73](), [packages/server/api/src/app/flags/flag.service.ts:77-81]()

---

## Health Checks and System Usage Metrics

The platform exposes system health endpoints and background metrics monitors to track infrastructure availability and worker capacity.

### Health Module and Machine Service
- **Health Module**: Registered at `/api/health` via `healthModule`, invoking `healthService` checks to verify database connectivity, Redis broker responsiveness, and storage health.
- **Worker Capacity**: Managed by `machineService`, tracking heartbeat signals from worker nodes. Workers missing heartbeats beyond 60 seconds are marked offline and pruned from the active pool.

Sources: [packages/server/api/src/app/server.ts:45-50](), [packages/server/api/src/app/workers/machine/machine-service.ts:14-119]()

---

## Alerting and Issue Emails

When execution failures occur in published flows, the system generates automated issue notifications and dispatches emails using configured SMTP parameters.

### Implementation Services
- **Email Service**: `emailService` (`packages/server/api/src/app/ee/helper/email/email-service.ts`) manages issue notifications via `sendIssueCreatedNotification`.
- **Alert Channels**: Retrieves configured alert recipients through `alertsService` and merges them with the flow owner's email.
- **SMTP Delivery**: Rendered using Mustache templates via `smtpEmailSender` (`packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts`).

Sources: [packages/server/api/src/app/ee/helper/email/email-service.ts:116-166](), [packages/server/api/src/app/ee/helper/email/email-sender/smtp-email-sender.ts:18-83]()

---

## Configuration Summary

| Environment Variable | System Prop Enum | Default | Description |
|----------------------|------------------|---------|-------------|
| `AP_LOG_LEVEL` | `AppSystemProp.LOG_LEVEL` | `info` | Logging verbosity threshold |
| `AP_OTEL_ENABLED` | `AppSystemProp.OTEL_ENABLED` | `false` | Enable OpenTelemetry SDK |
| `AP_SENTRY_DSN` | `AppSystemProp.SENTRY_DSN` | `null` | Backend Sentry DSN |
| `AP_FRONTEND_SENTRY_DSN` | `AppSystemProp.FRONTEND_SENTRY_DSN` | `null` | Frontend Sentry DSN |
| `AP_HYPERDX_TOKEN` | `AppSystemProp.HYPERDX_TOKEN` | `null` | HyperDX integration token |
| `AP_LOG_PRETTY` | `AppSystemProp.LOG_PRETTY` | `false` | Enable Pino pretty output |

Sources: [packages/server/api/src/app/helper/system/system.ts:36-38](), [packages/server/api/src/app/helper/system-validator.ts:51-91]()

---

# Page: Git Sync and Releases

# Git Sync and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/api/src/app/core/websockets.service.ts](packages/server/api/src/app/core/websockets.service.ts)
- [packages/server/api/src/app/database/redis/keys.ts](packages/server/api/src/app/database/redis/keys.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts](packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts](packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts)
- [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts](packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts)
- [packages/server/api/src/app/ee/projects/project-replace/project-replace.service.ts](packages/server/api/src/app/ee/projects/project-replace/project-replace.service.ts)
- [packages/server/api/src/app/workers/job-queue/interceptors/polling-exclusivity-interceptor.ts](packages/server/api/src/app/workers/job-queue/interceptors/polling-exclusivity-interceptor.ts)
- [packages/server/api/src/app/workers/job-queue/job-broker.ts](packages/server/api/src/app/workers/job-queue/job-broker.ts)
- [packages/server/api/src/app/workers/job-queue/job-queue.ts](packages/server/api/src/app/workers/job-queue/job-queue.ts)
- [packages/server/api/src/app/workers/job-queue/job-reclaim-count.ts](packages/server/api/src/app/workers/job-queue/job-reclaim-count.ts)
- [packages/server/api/src/app/workers/job-queue/queue-dispatcher.ts](packages/server/api/src/app/workers/job-queue/queue-dispatcher.ts)
- [packages/server/api/src/app/workers/machine/machine-cache.ts](packages/server/api/src/app/workers/machine/machine-cache.ts)
- [packages/server/api/src/app/workers/machine/machine-controller.ts](packages/server/api/src/app/workers/machine/machine-controller.ts)
- [packages/server/api/src/app/workers/machine/machine-service.ts](packages/server/api/src/app/workers/machine/machine-service.ts)
- [packages/server/api/test/helpers/flow-generator.ts](packages/server/api/test/helpers/flow-generator.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-error-propagation.test.ts](packages/server/api/test/integration/ce/workers/job-broker-error-propagation.test.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-reclaim-limit.test.ts](packages/server/api/test/integration/ce/workers/job-broker-reclaim-limit.test.ts)
- [packages/server/api/test/integration/ce/workers/job-broker-seed-cause.test.ts](packages/server/api/test/integration/ce/workers/job-broker-seed-cause.test.ts)
- [packages/server/api/test/integration/cloud/project-replace/project-replace.test.ts](packages/server/api/test/integration/cloud/project-replace/project-replace.test.ts)
- [packages/server/api/test/unit/app/ee/projects/project-release/project-state/diff/flow-diff.test.ts](packages/server/api/test/unit/app/ee/projects/project-release/project-state/diff/flow-diff.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/active-invariant.test.ts](packages/server/api/test/unit/app/workers/job-queue/active-invariant.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/job-broker.test.ts](packages/server/api/test/unit/app/workers/job-queue/job-broker.test.ts)
- [packages/server/api/test/unit/app/workers/job-queue/queue-dispatcher.test.ts](packages/server/api/test/unit/app/workers/job-queue/queue-dispatcher.test.ts)
- [packages/server/api/test/unit/app/workers/machine/machine-list-filter.test.ts](packages/server/api/test/unit/app/workers/machine/machine-list-filter.test.ts)

</details>



## Purpose and Scope

This document explains how Activepieces integrates with Git repositories for version control and how the release management system handles project state diffing, flow synchronization, and environment promotions. Git Sync allows flows and tables to be pushed to and pulled from external Git repositories, while the release system manages deploying project snapshots safely across environments (such as development, staging, and production).

For details on the flow execution engine, see [Flow Execution Engine](2.2). For platform-level environment configuration, see [Platform Administration](4.5).

---

## System Overview

Git Sync and Release Management are Enterprise and Cloud edition features that enable:

1.  **Git Integration**: Syncing project states (flows and built-in tables) to external Git repositories.
2.  **Project State Diffing**: Comparing incoming Git states with current project states using `flowDiffService` and `tableDiffService`.
3.  **Auth Merging**: Preserving destination database credentials and connections via `mergeDestinationAuth` during flow imports.
4.  **Release Deployment**: Applying project operations (`ProjectOperation` and `TableOperation`) through `projectStateHelper`.

**Sources**: [packages/server/api/src/app/ee/projects/project-release/git-sync/git-sync.service.ts:1-20](), [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:1-13](), [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts:1-12]()

---

## Architecture Diagrams

### Project State Diffing Pipeline
This diagram illustrates how `flowDiffService` and `tableDiffService` compare current and incoming project states to generate delta operations.

```mermaid
graph TB
    subgraph "State Input Space"
        CurrentState["ProjectState<br/>currentState"]
        NewState["ProjectState<br/>newState"]
    end
    
    subgraph "Diffing Services [diff]"
        FlowDiff["flowDiffService.diff<br/>packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts"]
        TableDiff["tableDiffService.diff<br/>packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts"]
        
        FindCreate["findFlowsToCreate / findTablesToCreate"]
        FindDelete["findFlowsToDelete / findTablesToDelete"]
        FindUpdate["findFlowsToUpdate / findTablesToUpdate"]
        IsChanged["isFlowChanged / isTableChanged"]
    end
    
    subgraph "Output Operations"
        FlowOps["ProjectOperation[]<br/>(CREATE_FLOW, UPDATE_FLOW, DELETE_FLOW)"]
        TableOps["TableOperation[]<br/>(CREATE_TABLE, UPDATE_TABLE, DELETE_TABLE)"]
    end
    
    CurrentState --> FlowDiff
    NewState --> FlowDiff
    CurrentState --> TableDiff
    NewState --> TableDiff
    
    FlowDiff --> FindCreate
    FlowDiff --> FindDelete
    FlowDiff --> FindUpdate
    FindUpdate --> IsChanged
    
    TableDiff --> FindCreate
    TableDiff --> FindDelete
    TableDiff --> FindUpdate
    
    FlowDiff --> FlowOps
    TableDiff --> TableOps
    
    style FlowDiff fill:#f9f9f9
    style TableDiff fill:#f9f9f9
    style FlowOps fill:#f9f9f9
    style TableOps fill:#f9f9f9
```

**Sources**: [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:6-13](), [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts:5-12]()

### Project State Application and Auth Merging
This diagram shows how project operations are applied to the database using `projectStateHelper` and `mergeDestinationAuth`.

```mermaid
graph LR
    subgraph "Operation Application [projectStateHelper]"
        Helper["projectStateHelper(log)<br/>packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts"]
        CreateFlow["createFlowInProject"]
        UpdateFlow["updateFlowInProject"]
        Republish["republishFlow"]
    end
    
    subgraph "Auth & Version Utility"
        MergeAuth["mergeDestinationAuth<br/>Preserves destination step auth"]
        FlowSvc["flowService(log)<br/>packages/server/api/src/app/flows/flow/flow.service.ts"]
    end
    
    subgraph "Database Store"
        DB["PostgreSQL / SQLite Database"]
    end
    
    Helper --> CreateFlow
    Helper --> UpdateFlow
    Helper --> Republish
    
    CreateFlow --> FlowSvc
    UpdateFlow --> MergeAuth
    UpdateFlow --> FlowSvc
    Republish --> FlowSvc
    
    FlowSvc --> DB
    
    style Helper fill:#f9f9f9
    style MergeAuth fill:#f9f9f9
    style FlowSvc fill:#f9f9f9
```

**Sources**: [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts:6-61]()

---

## Git Repository Integration

### GitRepoEntity Schema

The `GitRepoEntity` stores repository bindings, credentials, and folder mapping configurations. It associates an Activepieces project with an external version control repository.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `ApId` | Primary key identifier |
| `projectId` | `ApId` | Associated project ID |
| `slug` | `string` | Unique repository slug |
| `branchType` | `GitBranchType` | Target branch type (main/feature) |
| `mappingState` | `JSON` | Directory structure mapping rules |
| `remoteUrl` | `string` | Remote Git repository endpoint |
| `sshKey` | `encrypted` | Authentication credentials |

**Sources**: [packages/server/api/src/app/database/database-connection.ts:118-120]()

---

## Project State Diffing Services

When synchronizing or releasing between environments, Activepieces computes precise deltas between the existing project state (`currentState`) and the incoming state (`newState`).

### Flow Diffing (`flowDiffService`)
The `flowDiffService` evaluates flows by comparing their `externalId` identifiers [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:15-33](). 

1. **Creations**: Flows present in `newState` whose `externalId` is missing from `currentState` trigger `FlowProjectOperationType.CREATE_FLOW` [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:15-23]().
2. **Deletions**: Flows present in `currentState` whose `externalId` is missing from `newState` trigger `FlowProjectOperationType.DELETE_FLOW` [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:25-33]().
3. **Updates**: Flows present in both states undergo deep comparison via `isFlowChanged()` [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:35-56]().

The `isFlowChanged` function normalizes flow versions, strips volatile metadata (such as sample data and last updated timestamps), compares piece versions using `isSameVersion()`, and evaluates trigger structures and notes [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:68-106]().

**Sources**: [packages/server/api/src/app/ee/projects/project-release/project-state/diff/flow-diff.service.ts:1-124]()

### Table Diffing (`tableDiffService`)
The `tableDiffService` computes operations for built-in database tables across environments [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts:5-11](). It detects updates (`UPDATE_TABLE`), creations (`CREATE_TABLE`), and deletions (`DELETE_TABLE`) by comparing table schemas against their `externalId` [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts:20-64]().

**Sources**: [packages/server/api/src/app/ee/projects/project-release/project-state/diff/table-diff.service.ts:1-68]()

---

## Project Release Management and Deployment

Once diff operations are generated, the `projectStateHelper` executes them against target projects.

### Auth Merging (`mergeDestinationAuth`)
When updating flows from an incoming state, environment-specific credentials (such as database tokens or step authentication) might differ. The `mergeDestinationAuth` utility inspects the destination version and merges existing step authentication keys into incoming steps if they share the same piece structure and the incoming input lacks auth [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts:108-119]().

### Flow Republishing
The `republishFlow` function validates whether a flow version is valid and attempts to lock and publish it with the specified status (e.g., `FlowStatus.ENABLED`), wrapping execution errors into descriptive synchronization error objects (`FlowSyncError`) [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts:62-97]().

**Sources**: [packages/server/api/src/app/ee/projects/project-release/project-state/project-state-helper.ts:1-130]()

---

# Page: MCP Server and AI Agents

# MCP Server and AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-agents.md](brain/knowledge/ai-intelligence/ai-agents.md)
- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [brain/knowledge/flows-execution/chat.md](brain/knowledge/flows-execution/chat.md)
- [packages/core/execution/package.json](packages/core/execution/package.json)
- [packages/core/execution/src/lib/workers/job-data.ts](packages/core/execution/src/lib/workers/job-data.ts)
- [packages/core/execution/src/lib/workers/worker-contract.ts](packages/core/execution/src/lib/workers/worker-contract.ts)
- [packages/core/shared/src/lib/ee/agent/index.ts](packages/core/shared/src/lib/ee/agent/index.ts)
- [packages/core/utils/src/lib/ai-provider-health.ts](packages/core/utils/src/lib/ai-provider-health.ts)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts](packages/server/api/src/app/ee/agent/agent-conversation-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-entity.ts](packages/server/api/src/app/ee/agent/agent-conversation-entity.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-service.ts](packages/server/api/src/app/ee/agent/agent-conversation-service.ts)
- [packages/server/api/src/app/ee/agent/agent-helpers.ts](packages/server/api/src/app/ee/agent/agent-helpers.ts)
- [packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts](packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts)
- [packages/server/api/src/app/ee/agent/agent-run-controller.ts](packages/server/api/src/app/ee/agent/agent-run-controller.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
- [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts](packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts)
- [packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts](packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts)
- [packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts](packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts)
- [packages/server/api/src/app/helper/domain-helper.ts](packages/server/api/src/app/helper/domain-helper.ts)
- [packages/server/api/src/app/helper/jwt-utils.ts](packages/server/api/src/app/helper/jwt-utils.ts)
- [packages/server/api/src/app/helper/network-utils.ts](packages/server/api/src/app/helper/network-utils.ts)
- [packages/server/api/src/app/mcp/mcp-entity.ts](packages/server/api/src/app/mcp/mcp-entity.ts)
- [packages/server/api/src/app/mcp/mcp-module.ts](packages/server/api/src/app/mcp/mcp-module.ts)
- [packages/server/api/src/app/mcp/mcp-platform-controller.ts](packages/server/api/src/app/mcp/mcp-platform-controller.ts)
- [packages/server/api/src/app/mcp/mcp-server-builder.ts](packages/server/api/src/app/mcp/mcp-server-builder.ts)
- [packages/server/api/src/app/mcp/mcp-server-controller.ts](packages/server/api/src/app/mcp/mcp-server-controller.ts)
- [packages/server/api/src/app/mcp/mcp-service.ts](packages/server/api/src/app/mcp/mcp-service.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts)
- [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts](packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts)
- [packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts](packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts)
- [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts](packages/server/api/src/app/workers/rpc/worker-rpc-service.ts)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts](packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts](packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts](packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts](packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts](packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts)
- [packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts](packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



## Purpose and Scope

This page provides a high-level overview of the Model Context Protocol (MCP) server architecture and the AI agent runtime within Activepieces. Activepieces integrates MCP to expose project resources (flows, pieces, connections, and tables) to AI agents and external clients, while the agent runtime powers autonomous background tasks, chat assistants, and flow steps. 

Because this is a parent page, deep technical dives into server setup, OAuth flows, and execution pipelines are delegated to child pages:
* For MCP server configuration and OAuth internals, see [MCP Server and Tools](#7.5.1).
* For the agent execution pipeline, worker RPCs, and conversation models, see [Agent Runtime and Conversations](#7.5.2).

---

## 1. MCP Server Overview

Activepieces implements a per-project (and per-platform) MCP server that allows external clients and internal agents to interact with project state via standardized tool calls. The server manages server lifecycles, access tokens, and security policies.

### Server Lifecycle and Configuration
MCP server records are stored via `mcpServerRepository` and managed through `mcpServerService` [packages/server/api/src/app/mcp/mcp-service.ts:9-11](). Endpoints are exposed via `mcpServerController` [packages/server/api/src/app/mcp/mcp-server-controller.ts:14-57](), supporting secure token generation, rotating access credentials, and retrieving project-specific tool configurations.

### Tool Classification: Locked vs Controllable
Tools exposed by the MCP server are strictly categorized to balance flexibility with safety:
* **Locked Tools (Read-Only):** Core discovery actions (such as listing flows, inspecting flow structures, and viewing connections) that remain enabled by default.
* **Controllable Tools (Write/Action):** Modifying capabilities (such as `ap_build_flow`, `ap_add_step`, and `ap_execute_action`) that can be toggled per project.

For comprehensive details on per-project setup, `mcp-server-builder`, OAuth PKCE authentication flows (`mcp-oauth.controller.ts`), and `ap-*` flow-building tools, see [MCP Server and Tools](#7.5.1).

**MCP Request and Tool Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserPrompt"]
        LLM["AIModelReasoning"]
    end

    subgraph "Code Entity Space"
        Ctrl["mcpServerController.ts"]
        Svc["mcpServerService.ts"]
        Builder["mcp-server-builder.ts"]
        Tools["ap-add-step / ap-build-flow"]
    end

    User --> Ctrl
    Ctrl --> Svc
    Svc --> Builder
    Builder --> Tools
    LLM --> Tools
```
Sources: [packages/server/api/src/app/mcp/mcp-service.ts:11-85](), [packages/server/api/src/app/mcp/mcp-server-controller.ts:14-57](), [packages/server/api/src/app/mcp/mcp-server-builder.ts:1-20]()

---

## 2. AI Agent Runtime and Conversations

The agent runtime handles autonomous ReAct-style loops, chat assistants, and embedded `run_agent` flow actions. It coordinates LLM streaming, token budgeting, tool authorization, and persistent conversation state.

### Execution Pipeline
Agent runs are dispatched as background jobs (`WorkerJobType.EXECUTE_AGENT_RUN`) handled by `executeAgentRunJob` [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-50](). This handler invokes `runAgentTurn` to interact with model providers using the Vercel AI SDK (`streamText`) [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:4-72]().

### Worker RPC and Configuration
Workers communicate with the core API using the `WorkerToApiContract` definition [packages/core/execution/src/lib/workers/worker-contract.ts:72-120](). Configuration, project bindings, and credentials are fetched via `agentConfigRpc` [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-32]().

For deep dives into the agent execution pipeline, conversation entities (`agent_conversation`), worker tools, skills, and the frontend agents UI, see [Agent Runtime and Conversations](#7.5.2).

**Agent Execution and Worker RPC Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentChat["AgentChatUI"]
        UserTurn["UserMessageInput"]
    end

    subgraph "Code Entity Space"
        Job["executeAgentRunJob.ts"]
        Turn["runAgentTurn.ts"]
        Rpc["agentConfigRpc.ts"]
        Contract["WorkerToApiContract"]
    end

    UserTurn --> Job
    Job --> Rpc
    Rpc --> Contract
    Job --> Turn
    Turn --> AgentChat
```
Sources: [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-51](), [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:71-72](), [packages/core/execution/src/lib/workers/worker-contract.ts:72-120](), [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-35]()

---

---

# Page: MCP Server and Tools

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [docs/mcp/tools.mdx](docs/mcp/tools.mdx)
- [packages/core/shared/src/lib/ee/agent/tool-phases.ts](packages/core/shared/src/lib/ee/agent/tool-phases.ts)
- [packages/pieces/community/mcp/src/i18n/zh.json](packages/pieces/community/mcp/src/i18n/zh.json)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
- [packages/server/api/src/app/helper/domain-helper.ts](packages/server/api/src/app/helper/domain-helper.ts)
- [packages/server/api/src/app/helper/jwt-utils.ts](packages/server/api/src/app/helper/jwt-utils.ts)
- [packages/server/api/src/app/helper/network-utils.ts](packages/server/api/src/app/helper/network-utils.ts)
- [packages/server/api/src/app/mcp/mcp-entity.ts](packages/server/api/src/app/mcp/mcp-entity.ts)
- [packages/server/api/src/app/mcp/mcp-module.ts](packages/server/api/src/app/mcp/mcp-module.ts)
- [packages/server/api/src/app/mcp/mcp-platform-controller.ts](packages/server/api/src/app/mcp/mcp-platform-controller.ts)
- [packages/server/api/src/app/mcp/mcp-server-builder.ts](packages/server/api/src/app/mcp/mcp-server-builder.ts)
- [packages/server/api/src/app/mcp/mcp-server-controller.ts](packages/server/api/src/app/mcp/mcp-server-controller.ts)
- [packages/server/api/src/app/mcp/mcp-service.ts](packages/server/api/src/app/mcp/mcp-service.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts)
- [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts](packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts)
- [packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts](packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts)
- [packages/server/api/src/app/mcp/tools/ap-add-branch.ts](packages/server/api/src/app/mcp/tools/ap-add-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-add-step.ts](packages/server/api/src/app/mcp/tools/ap-add-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-build-flow.ts](packages/server/api/src/app/mcp/tools/ap-build-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-change-flow-status.ts](packages/server/api/src/app/mcp/tools/ap-change-flow-status.ts)
- [packages/server/api/src/app/mcp/tools/ap-create-flow.ts](packages/server/api/src/app/mcp/tools/ap-create-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-branch.ts](packages/server/api/src/app/mcp/tools/ap-delete-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-delete-step.ts](packages/server/api/src/app/mcp/tools/ap-delete-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-flow-structure.ts](packages/server/api/src/app/mcp/tools/ap-flow-structure.ts)
- [packages/server/api/src/app/mcp/tools/ap-get-piece-props.ts](packages/server/api/src/app/mcp/tools/ap-get-piece-props.ts)
- [packages/server/api/src/app/mcp/tools/ap-get-run.ts](packages/server/api/src/app/mcp/tools/ap-get-run.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-connections.ts](packages/server/api/src/app/mcp/tools/ap-list-connections.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-flows.ts](packages/server/api/src/app/mcp/tools/ap-list-flows.ts)
- [packages/server/api/src/app/mcp/tools/ap-list-runs.ts](packages/server/api/src/app/mcp/tools/ap-list-runs.ts)
- [packages/server/api/src/app/mcp/tools/ap-lock-and-publish.ts](packages/server/api/src/app/mcp/tools/ap-lock-and-publish.ts)
- [packages/server/api/src/app/mcp/tools/ap-manage-notes.ts](packages/server/api/src/app/mcp/tools/ap-manage-notes.ts)
- [packages/server/api/src/app/mcp/tools/ap-rename-flow.ts](packages/server/api/src/app/mcp/tools/ap-rename-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-resolve-property-chain.ts](packages/server/api/src/app/mcp/tools/ap-resolve-property-chain.ts)
- [packages/server/api/src/app/mcp/tools/ap-resolve-property-options.ts](packages/server/api/src/app/mcp/tools/ap-resolve-property-options.ts)
- [packages/server/api/src/app/mcp/tools/ap-retry-run.ts](packages/server/api/src/app/mcp/tools/ap-retry-run.ts)
- [packages/server/api/src/app/mcp/tools/ap-run-action.ts](packages/server/api/src/app/mcp/tools/ap-run-action.ts)
- [packages/server/api/src/app/mcp/tools/ap-test-flow.ts](packages/server/api/src/app/mcp/tools/ap-test-flow.ts)
- [packages/server/api/src/app/mcp/tools/ap-test-step.ts](packages/server/api/src/app/mcp/tools/ap-test-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-branch.ts](packages/server/api/src/app/mcp/tools/ap-update-branch.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-step.ts](packages/server/api/src/app/mcp/tools/ap-update-step.ts)
- [packages/server/api/src/app/mcp/tools/ap-update-trigger.ts](packages/server/api/src/app/mcp/tools/ap-update-trigger.ts)
- [packages/server/api/src/app/mcp/tools/flow-run-utils.ts](packages/server/api/src/app/mcp/tools/flow-run-utils.ts)
- [packages/server/api/src/app/mcp/tools/flow-validation.ts](packages/server/api/src/app/mcp/tools/flow-validation.ts)
- [packages/server/api/src/app/mcp/tools/index.ts](packages/server/api/src/app/mcp/tools/index.ts)
- [packages/server/api/src/app/mcp/tools/mcp-utils.ts](packages/server/api/src/app/mcp/tools/mcp-utils.ts)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-tools.test.ts](packages/server/api/test/integration/ce/mcp/mcp-tools.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/mcp/flow-validation.test.ts](packages/server/api/test/unit/app/mcp/flow-validation.test.ts)
- [packages/server/api/test/unit/app/mcp/mcp-utils.test.ts](packages/server/api/test/unit/app/mcp/mcp-utils.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts](packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/features/chat/lib/tool-icons.ts](packages/web/src/features/chat/lib/tool-icons.ts)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



The purpose of this page is to document the technical architecture of the Model Context Protocol (MCP) server within Activepieces. This includes per-project MCP server configuration, `mcp-server-builder`, the OAuth PKCE/authorize/token authentication flow, the classification of locked versus controllable tools, and the implementation of the `ap-*` flow-building and management tool suite (`ap-add-step`, `ap-build-flow`, `ap-update-record`, etc.).

---

## 1. Per-Project MCP Server Architecture and Setup

Activepieces exposes projects as MCP servers so that external AI clients (Claude Desktop, Cursor, Claude Code, Windsurf) can read and manipulate flows, connections, tables, and runs via a typed tool interface. Each project maintains a single `McpServer` database entity (`[packages/server/api/src/app/mcp/mcp-entity.ts]()-`).

The server lifecycle and configuration are managed by `mcpServerService` (`[packages/server/api/src/app/mcp/mcp-service.ts]:11-85`), which handles:
- **Project-Scoped Records**: Automatically creating or fetching the project MCP configuration (`getByProjectId`), including a 72-character bearer token (`token`) and a list of `disabledTools`.
- **Platform-Level Disabled Tools**: Resolving platform-wide tool restrictions (`listPlatformDisabledTools`).
- **Token Rotation**: Generating new bearer tokens (`rotateToken`).

Fastify endpoints are exposed via `mcpServerController` (`[packages/server/api/src/app/mcp/mcp-server-controller.ts]:14-57`), securing routes with project permissions (`Permission.READ_MCP` and `Permission.WRITE_MCP`).

### Diagram: MCP Server Setup and Request Handling Flow

```mermaid
graph TD
    Client["AIClientRequest"] -->|HTTPPOST/mcp| FastifyRoute["server.ts"]
    FastifyRoute -->|VerifyBearerToken| AuthCheck["mcpOAuthTokenService"]
    AuthCheck -->|ValidToken| ServerBuilder["mcpServerService.buildServer"]
    ServerBuilder -->|LoadMcpEntity| McpRepo["mcpServerRepository"]
    ServerBuilder -->|LoadFlows| FlowService["flowService.list"]
    ServerBuilder -->|BuildRegistry| ToolRegistry["activepiecesTools"]
    ToolRegistry -->|ExecuteTool| ToolExecution["McpToolDefinition.execute"]
```

Sources: `[packages/server/api/src/app/mcp/mcp-service.ts:1-120]()`, `[packages/server/api/src/app/mcp/mcp-server-controller.ts:1-67]()`

---

## 2. Server Building and Tool Registration

The core runtime orchestration of the MCP server resides in `buildMcpServer` (`[packages/server/api/src/app/mcp/mcp-server-builder.ts]:41-100`). This function instantiates the `@modelcontextprotocol/sdk` `McpServer` instance, embeds system instructions (`MCP_SERVER_INSTRUCTIONS`), resolves call billing (`mcpUsageTracker`), and registers tools based on project or platform context.

The available tool definitions are returned by `activepiecesTools` (`[packages/server/api/src/app/mcp/tools/index.ts]:119-168`), which gathers static tools, dynamic tool-search integrations, and project-scoped actions.

### Diagram: Natural Language Space to Code Entity Space (Tool Resolution)

```mermaid
graph TD
    NLS["NaturalLanguageRequest: 'Create a Slack flow'"] -->|QueryMCP| MCPClient["McpServerSDK"]
    MCPClient -->|InvokeTool: ap_build_flow| ToolCode["apBuildFlowTool"]
    ToolCode -->|ValidateInput| ZodSchema["buildFlowInputSchema"]
    ZodSchema -->|MutateDatabase| FlowService["flowService.update"]
    FlowService -->|ExecuteEngine| EngineRuntime["IsolatedVM / Worker"]
```

Sources: `[packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100]()`, `[packages/server/api/src/app/mcp/tools/index.ts:1-167]()`

---

## 3. OAuth PKCE, Authorization, and Token Flow

Activepieces MCP authentication relies on an OAuth 2.0 implementation with PKCE support, managed via dedicated controllers and token services (`[packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts]()`).

- **Authorization Request**: Initiated at the authorization endpoint (`[packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts]()`), verifying client identity and rendering the user consent screen (`[packages/web/src/app/routes/mcp-authorize/index.tsx]()`).
- **Token Exchange & Issuance**: Handled by `mcpOAuthTokenService` (`[packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts]()`), issuing JWT access tokens with audience `JwtAudience.MCP_OAUTH_ACCESS`.
- **Revocation**: Maintained via Redis revocation keys (`mcp_oauth:revoked_grant:<grantId>`) checked on every incoming request.

### Diagram: OAuth Authorization and Token Grant Flow

```mermaid
sequenceDiagram
    participant AIClient as AIClient
    participant AuthController as mcpOAuthAuthorizeController
    participant ConsentUI as McpAuthorizePage
    participant TokenService as mcpOAuthTokenService
    
    AIClient->>AuthController: GET /v1/mcp-oauth/authorize (PKCE)
    AuthController->>ConsentUI: Render Grant Consent Screen
    ConsentUI->>AuthController: POST /v1/mcp-oauth/approve
    AuthController->>TokenService: Issue Authorization Code / Access Token
    TokenService-->>AIClient: Return Bearer Access Token
```

Sources: `[packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts:1-150]()`, `[packages/web/src/app/routes/mcp-authorize/index.tsx:1-100]()`

---

## 4. Tool Classification: Locked vs Controllable vs Dynamic Tools

Activepieces categorizes MCP tools into three distinct tiers to balance security, discoverability, and AI agent autonomy (`[packages/server/api/src/app/mcp/tools/index.ts]:56-118`):

| Tool Tier | Description | Examples | Configurability |
| :--- | :--- | :--- | :--- |
| **Locked Tools** | Read-only discovery and schema inspection tools. Always enabled when MCP is active. | `ap_list_flows`, `ap_flow_structure`, `ap_get_piece_props`, `ap_list_connections` | Cannot be disabled. |
| **Controllable Tools** | Write and execution tools capable of modifying flows, tables, and runs. | `ap_build_flow`, `ap_add_step`, `ap_update_step`, `ap_insert_records` | Can be toggled per-project via `disabledTools` in `McpServer`. |
| **Dynamic Flow Tools** | Custom tools exposed by individual flows using the `@activepieces/piece-mcp` trigger. | `{toolName}_{flowId[0..4]}` | Enabled automatically when a flow with an MCP trigger is published in `LOCKED` state. |

Sources: `[packages/server/api/src/app/mcp/tools/index.ts:56-118]`, `[packages/web/src/app/components/project-settings/mcp-server/utils/mcp-tools-metadata.ts:1-215]()`

---

## 5. Flow-Building and Management Tools (`ap-*`)

The `ap-*` tools provide granular or atomic operations for constructing and modifying Activepieces workflows programmatically.

### Key Flow-Building Tools

- **`ap_build_flow`**: Creates a complete flow (trigger and steps) in a single transactional operation (`[packages/server/api/src/app/mcp/tools/ap-build-flow.ts]()`).
- **`ap_add_step`**: Appends a new step (piece, code, or loop) into an existing flow structure at a specified location (`[packages/server/api/src/app/mcp/tools/ap-add-step.ts]()`).
- **`ap_update_step`**: Modifies existing step configurations, input payloads, source code (for code steps), or authentication bindings (`[packages/server/api/src/app/mcp/tools/ap-update-step.ts]:1-109`).
- **`ap_update_record` / `ap_insert_records`**: Interacts directly with the built-in Activepieces Tables data storage layer.

### Utility & Reference Resolution (`mcp-utils.ts`)

`mcpUtils` (`[packages/server/api/src/app/mcp/tools/mcp-utils.ts]:1-143`) provides core validation and transformation routines:
- **Reference Rewriting**: Normalizes mustache variable interpolations (`{{stepName['output'].field}}`).
- **Prop Diagnosis**: Diagnoses missing required inputs (`diagnosePieceProps`) and resolves dynamic property chains and dropdown options.
- **Error Sanitization**: Sanitizes internal sandbox paths (`sanitizeErrorMessage`) before returning error payloads to external MCP clients.

### Diagram: Natural Language Space to Code Entity Space (Step Update Flow)

```mermaid
graph TD
    NLInput["AIClient: 'Update step_1 input'"] -->|InvokeTool| UpdateTool["apUpdateStepTool"]
    UpdateTool -->|ValidateAuth| McpUtilsAuth["mcpUtils.validateAuth"]
    UpdateTool -->|RewriteRefs| McpUtilsRewriter["mcpUtils.rewriteAllReferences"]
    UpdateTool -->|FetchFlow| FlowService["flowService.getOnePopulated"]
    FlowService -->|ApplyOperation| FlowOps["flowOperations.apply"]
    FlowOps -->|PersistDraft| FlowRepo["FlowVersionRepository"]
```

Sources: `[packages/server/api/src/app/mcp/tools/ap-update-step.ts:1-109]`, `[packages/server/api/src/app/mcp/tools/mcp-utils.ts:1-143]()`

---

# Page: Agent Runtime and Conversations

# Agent Runtime and Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/ai-agents.md](brain/knowledge/ai-intelligence/ai-agents.md)
- [brain/knowledge/flows-execution/chat.md](brain/knowledge/flows-execution/chat.md)
- [brain/knowledge/flows-execution/flows.md](brain/knowledge/flows-execution/flows.md)
- [docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx](docs/admin-guide/security/audit-logs/user-invitation-accepted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx](docs/admin-guide/security/audit-logs/user-invitation-deleted.mdx)
- [docs/admin-guide/security/audit-logs/user-invitation-sent.mdx](docs/admin-guide/security/audit-logs/user-invitation-sent.mdx)
- [packages/core/execution/package.json](packages/core/execution/package.json)
- [packages/core/execution/src/lib/workers/job-data.ts](packages/core/execution/src/lib/workers/job-data.ts)
- [packages/core/execution/src/lib/workers/worker-contract.ts](packages/core/execution/src/lib/workers/worker-contract.ts)
- [packages/core/shared/src/lib/ee/agent/agent.ts](packages/core/shared/src/lib/ee/agent/agent.ts)
- [packages/core/shared/src/lib/ee/agent/index.ts](packages/core/shared/src/lib/ee/agent/index.ts)
- [packages/core/shared/src/lib/ee/audit-events/index.ts](packages/core/shared/src/lib/ee/audit-events/index.ts)
- [packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts](packages/core/shared/src/lib/ee/audit-events/mock-event-builder.ts)
- [packages/core/shared/test/ee/sign-in-summary.test.ts](packages/core/shared/test/ee/sign-in-summary.test.ts)
- [packages/core/utils/src/lib/ai-provider-health.ts](packages/core/utils/src/lib/ai-provider-health.ts)
- [packages/server/api/src/app/authentication/authentication-side-effects.ts](packages/server/api/src/app/authentication/authentication-side-effects.ts)
- [packages/server/api/src/app/authentication/authentication.controller.ts](packages/server/api/src/app/authentication/authentication.controller.ts)
- [packages/server/api/src/app/authentication/passwordless-auth.controller.ts](packages/server/api/src/app/authentication/passwordless-auth.controller.ts)
- [packages/server/api/src/app/ee/agent/agent-controller.ts](packages/server/api/src/app/ee/agent/agent-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-controller.ts](packages/server/api/src/app/ee/agent/agent-conversation-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-entity.ts](packages/server/api/src/app/ee/agent/agent-conversation-entity.ts)
- [packages/server/api/src/app/ee/agent/agent-conversation-service.ts](packages/server/api/src/app/ee/agent/agent-conversation-service.ts)
- [packages/server/api/src/app/ee/agent/agent-helpers.ts](packages/server/api/src/app/ee/agent/agent-helpers.ts)
- [packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts](packages/server/api/src/app/ee/agent/agent-rpc-handlers.ts)
- [packages/server/api/src/app/ee/agent/agent-run-controller.ts](packages/server/api/src/app/ee/agent/agent-run-controller.ts)
- [packages/server/api/src/app/ee/agent/agent-service.ts](packages/server/api/src/app/ee/agent/agent-service.ts)
- [packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts](packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts)
- [packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts](packages/server/api/src/app/ee/agent/rpc/rpc-shared.ts)
- [packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts](packages/server/api/src/app/ee/agent/rpc/tool-execution-rpc.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts](packages/server/api/src/app/ee/audit-logs/audit-event-entity.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-module.ts](packages/server/api/src/app/ee/audit-logs/audit-event-module.ts)
- [packages/server/api/src/app/ee/audit-logs/audit-event-service.ts](packages/server/api/src/app/ee/audit-logs/audit-event-service.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-controller.ts)
- [packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts](packages/server/api/src/app/ee/authentication/enterprise-local-authn/enterprise-local-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-module.ts)
- [packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts](packages/server/api/src/app/ee/authentication/federated-authn/federated-authn-service.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-controller.ts)
- [packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts](packages/server/api/src/app/ee/authentication/saml-authn/authn-sso-saml-service.ts)
- [packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts](packages/server/api/src/app/ee/managed-authn/managed-authn-controller.ts)
- [packages/server/api/src/app/ee/signing-key/signing-key-controller.ts](packages/server/api/src/app/ee/signing-key/signing-key-controller.ts)
- [packages/server/api/src/app/helper/application-events.ts](packages/server/api/src/app/helper/application-events.ts)
- [packages/server/api/src/app/workers/rpc/worker-rpc-service.ts](packages/server/api/src/app/workers/rpc/worker-rpc-service.ts)
- [packages/server/api/test/helpers/application-events.ts](packages/server/api/test/helpers/application-events.ts)
- [packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts](packages/server/api/test/integration/ce/agent/agent-run-worker-handoff.test.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-events.test.ts)
- [packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts](packages/server/api/test/integration/ce/flows/flow/flow-lifecycle-events.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts](packages/server/api/test/integration/cloud/agent/agent-resend-race.test.ts)
- [packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts](packages/server/api/test/integration/cloud/agent/agent-run-endpoint.test.ts)
- [packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts](packages/server/api/test/integration/cloud/project-role/project-role-events.test.ts)
- [packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts](packages/server/api/test/integration/cloud/signing-key/signing-key-events.test.ts)
- [packages/server/api/test/integration/ee/agent/agent-controller.test.ts](packages/server/api/test/integration/ee/agent/agent-controller.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts](packages/server/api/test/unit/app/ee/agent/agent-fast-model-provider.test.ts)
- [packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts](packages/server/api/test/unit/app/ee/agent/agent-rpc-handlers.test.ts)
- [packages/server/engine/src/lib/handler/context/test-execution-context.ts](packages/server/engine/src/lib/handler/context/test-execution-context.ts)
- [packages/server/engine/test/handler/context/test-execution-context.test.ts](packages/server/engine/test/handler/context/test-execution-context.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/agent-worker-tools.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/execute-personalization-research.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/personalization-generate.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts)
- [packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts](packages/server/worker/test/lib/agent-eval/agent-turn-credits.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/execute-agent-run-config-failure.test.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/run-agent-turn-guards.test.ts)
- [packages/web/src/app/guards/agents-flag-guard.tsx](packages/web/src/app/guards/agents-flag-guard.tsx)
- [packages/web/src/app/routes/agents/id/configure-panel/index.tsx](packages/web/src/app/routes/agents/id/configure-panel/index.tsx)
- [packages/web/src/app/routes/agents/id/index.tsx](packages/web/src/app/routes/agents/id/index.tsx)
- [packages/web/src/app/routes/agents/id/runs/index.tsx](packages/web/src/app/routes/agents/id/runs/index.tsx)
- [packages/web/src/app/routes/agents/index.tsx](packages/web/src/app/routes/agents/index.tsx)
- [packages/web/src/app/routes/agents/lib/agents-list-state.ts](packages/web/src/app/routes/agents/lib/agents-list-state.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-groups.ts)
- [packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts](packages/web/src/app/routes/platform/infra/event-destinations/lib/event-labels.ts)
- [packages/web/src/app/routes/platform/security/audit-logs/index.tsx](packages/web/src/app/routes/platform/security/audit-logs/index.tsx)
- [packages/web/src/features/agents/agent-card.tsx](packages/web/src/features/agents/agent-card.tsx)
- [packages/web/src/features/agents/agent-table.tsx](packages/web/src/features/agents/agent-table.tsx)
- [packages/web/src/features/agents/api/agents.ts](packages/web/src/features/agents/api/agents.ts)
- [packages/web/src/features/agents/hooks/agents-hooks.ts](packages/web/src/features/agents/hooks/agents-hooks.ts)
- [packages/web/src/features/agents/index.ts](packages/web/src/features/agents/index.ts)
- [packages/web/src/features/agents/new-blank-agent-button.tsx](packages/web/src/features/agents/new-blank-agent-button.tsx)
- [packages/web/src/features/workspace/lib/rail-collapsed.ts](packages/web/src/features/workspace/lib/rail-collapsed.ts)
- [packages/web/test/app/routes/agents/id/side-panel.test.tsx](packages/web/test/app/routes/agents/id/side-panel.test.tsx)
- [packages/web/test/app/routes/agents/lib/agents-list-state.test.ts](packages/web/test/app/routes/agents/lib/agents-list-state.test.ts)

</details>



## Purpose and Scope
This document provides full technical detail on the Enterprise Edition (EE) AI Agent runtime and conversation subsystem in Activepieces. It covers the end-to-end execution pipeline spanning API controllers, BullMQ worker jobs, API-to-worker RPC contracts, LLM loop handling via the Vercel AI SDK wrapper (`runAgentTurn`), agent tools, skills, database persistence entities, and state management.

---

## 1. Agent Entities and Conversations
Activepieces models interactive and autonomous agent workloads using relational database entities that manage conversation history, persistent user-level context, and agent configurations.

### Core Data Models
- **`AgentConversation` (`agent_conversation`)**: Represents an interactive session or execution thread between a user/flow and the agent runtime. It tracks lifecycle states (`STREAMING`, `IDLE`, `ERROR`), the `activeRunId`, compaction metadata (`summary`, `summarizedUpToIndex`), and persisted JSONB message histories (`messages`, `uiMessages`). [brain/knowledge/flows-execution/chat.md:14]()
- **`UserMemory` (`user_memory`)**: Stores cross-session semantic state per user and platform (`instructions` text and `memories` string array). Edits go through pessimistic row locking (`agentHelpers.saveUserMemory`) with an AI reconcile step to prevent stale overwrites or race conditions. [brain/knowledge/flows-execution/chat.md:15]()
- **`Agent` (`agent`)**: Defines reusable, configured agent behaviors (instructions, models, step ceilings, and bound tools) stored in `ee/agent/agent-entity.ts`. Flows can execute agents via the `run_agent` piece action (`@activepieces/piece-ai`). [brain/knowledge/ai-intelligence/ai-agents.md:7-11]()

```mermaid
graph TD
    subgraph "Database Entities"
        AgentConv["AgentConversationEntity"]
        UserMem["UserMemoryEntity"]
        AgentEnt["AgentEntity"]
    end

    AgentConv -->|BelongsTo| Project
    AgentConv -->|PersistsMessages| JSONB["ModelMessage[] JSONB"]
    UserMem -->|ScopedTo| UserPlatform["Platform & User ID"]
    AgentEnt -->|Defines| DraftPublished["Draft & Published Config"]

    Sources: "brain/knowledge/flows-execution/chat.md:12-16", "packages/server/api/src/app/ee/agent/agent-helpers.ts:40-43"
```

Sources: `brain/knowledge/flows-execution/chat.md:12-16`, `packages/server/api/src/app/ee/agent/agent-helpers.ts:40-43`

---

## 2. Worker RPC and Agent Config Resolution (`agent-config-rpc`)
Because the LLM loop executes inside isolated **workers** (decoupled from the Fastify API server via BullMQ), workers communicate back to the API server through a bidirectional JSON-RPC contract (`WorkerToApiContract`).

### Configuration Resolution Flow
When an agent run initializes, the worker invokes `getAgentConfig` via `workerRpcService`. The API handles this request through `agentConfigRpc.getAgentConfig()`, which loads conversation history, user preferences, project context, and AI provider credentials.

```mermaid
sequenceDiagram
    participant Worker as execute-agent-run.ts
    participant RPC as WorkerRpcService (API)
    participant ConfigRPC as agent-config-rpc.ts
    participant DB as PostgreSQL

    Worker->>RPC: getAgentConfig(GetAgentConfigRequest)
    RPC->>ConfigRPC: agentConfigRpc(log).getAgentConfig(input)
    ConfigRPC->>DB: loadOrStartConversation(...)
    ConfigRPC->>DB: aiToolConfigService.getEnabledTools(...)
    ConfigRPC->>DB: agentMcp.getCredentials(...)
    ConfigRPC-->>Worker: AgentConfigResponse (Tools, Model, Prompt)

    Sources: "packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:76-95", "packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-55"
```

Sources: `packages/server/api/src/app/workers/rpc/worker-rpc-service.ts:76-95`, `packages/server/api/src/app/ee/agent/rpc/agent-config-rpc.ts:30-55`, `packages/core/execution/src/lib/workers/worker-contract.ts:90`

---

## 3. Agent Execution Pipeline (`execute-agent-run`)
The central execution unit for any chat turn, agent session, or flow-step agent invocation is the BullMQ job type `WorkerJobType.EXECUTE_AGENT_RUN`, processed by `executeAgentRunJob`.

### Implementation Details
`executeAgentRunJob` orchestrates the execution lifecycle:
1. Validates tool name policies via `agentToolPolicy.withValidNames`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:54-55]()
2. Fetches runtime configuration through `ctx.apiClient.getAgentConfig`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:101]()
3. Establishes MCP client connections if external MCP servers are configured (`agentMcpClient`). [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:7-69]()
4. Executes the ReAct loop via `runAgentTurn`. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:14]()
5. Streams intermediate UI chunks and final responses back to the frontend using `ctx.apiClient.sendAgentEvent` with exponential backoff retry. [packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:60-64]()

### Turn Liveness Management
To prevent wedged runs or premature timeouts during extended reasoning or waiting periods, `execute-agent-run.ts` relies on three synchronized timers:
- **Heartbeat Interval (`HEARTBEAT_INTERVAL_MS` = 15s)**: Regularly updates the conversation timestamp via `heartbeatAgentConversation` RPC and sends keepalive chunks. [brain/knowledge/flows-execution/chat.md:28]()
- **DB Stale Recovery (`STREAMING_STALENESS_TIMEOUT_MS` = 90s)**: Background and on-read sweeps reset conversations stuck in `STREAMING` status with no updates. [brain/knowledge/flows-execution/chat.md:29]()
- **Stream Idle Watchdog**: Monitors output streams, ensuring active tool calls or reasoning reasoning blocks prevent silent timeouts up to the absolute wall-clock ceiling (`MAX_AGENT_TURN_WALL_CLOCK_MS`). [brain/knowledge/flows-execution/chat.md:30]()

Sources: `packages/server/worker/src/lib/execute/jobs/ee/agent/execute-agent-run.ts:48-105`, `brain/knowledge/flows-execution/chat.md:26-31`

---

## 4. The Turn Execution Loop (`run-agent-turn`)
The core reasoning loop is implemented in `runAgentTurn` within `run-agent-turn.ts`. It wraps the Vercel AI SDK `streamText()` method to manage multi-step tool calls, context compaction, and automatic continuations.

```mermaid
flowchart TD
    Start([runAgentTurn]) --> InitModels["Resolve Models & Tiers"]
    InitModels --> BuildSurface["Build Skill & Tool Surface"]
    BuildSurface --> StreamCall["streamText() Execution"]
    StreamCall --> CheckFinish{Finish Reason?}
    
    CheckFinish -->|Length / Truncation| CheckContinuation{"continuations < 3?"}
    CheckContinuation -->|Yes| Nudge["Inject CONTINUE_NUDGE"] --> StreamCall
    CheckContinuation -->|No| Finish["Complete Turn"]

    CheckFinish -->|Tool Call| ExecTools["Execute Tool Calls & Check Gates"] --> StreamCall
    CheckFinish -->|Stop / Complete| Finish

    Sources: "packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:71-115", "packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:28-41"
```

Sources: `packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:71-115`, `packages/server/worker/src/lib/execute/jobs/ee/agent/run-agent-turn.ts:28-41`

---

## 5. Agent Tools, Skills, and Execution Surface
Agents interact with projects and external systems via the `AgentTool` discriminated union.

### Tool Classification Types
- **`PIECE`**: Executes specific piece actions (`pieceName`, `pieceVersion`, `actionName`), optionally locking predefined inputs. [brain/knowledge/ai-intelligence/ai-agents.md:26]()
- **`FLOW`**: Triggers subordinate flows asynchronously via `externalFlowId`. [brain/knowledge/ai-intelligence/ai-agents.md:27]()
- **`MCP`**: Bridges external Model Context Protocol servers over SSE or Streamable HTTP. [brain/knowledge/ai-intelligence/ai-agents.md:28]()
- **`KNOWLEDGE_BASE`**: Performs vector semantic search over uploaded files or database tables using 768-dimensional embeddings. [brain/knowledge/ai-intelligence/ai-agents.md:29]()

### Two-Phase Execution Gating
Agent conversations operate under a two-phase architecture:
1. **Discovery Phase**: The model gathers context, queries metadata, and evaluates available capabilities.
2. **Build Phase**: Triggered automatically when loading specific build skills (`entersBuildPhase`) or executing modifying actions. Destructive actions and flow publications are subject to Redis pub/sub approval gates with a 5-minute timeout. [brain/knowledge/flows-execution/chat.md:20-21]()

Sources: `brain/knowledge/ai-intelligence/ai-agents.md:24-31`, `brain/knowledge/flows-execution/chat.md:19-21`

---

## 6. Agents UI and Client Interaction
The frontend application interfaces with the agent runtime through dedicated routes (`packages/web/src/app/routes/agents/`) and reactive state components.

### Event Streaming & WebSocket Delivery
The web client consumes real-time updates via WebSocket events (such as `CHAT_MESSAGE_CHUNK`). 

```mermaid
sequenceDiagram
    participant UI as React UI (packages/web)
    participant API as Fastify Controller
    participant Worker as execute-agent-run.ts
    participant LLM as Vercel AI SDK streamText

    UI->>API: POST /conversations/:id/messages
    API->>Worker: Enqueue WorkerJobType.EXECUTE_AGENT_RUN
    Worker->>LLM: streamText() loop
    LLM-->>Worker: Text / Reasoning / Tool Deltas
    Worker->>API: sendAgentEvent RPC
    API-->>UI: WebSocket CHAT_MESSAGE_CHUNK
    UI->>UI: Update Zustand Store & Timeline

    Sources: "brain/knowledge/flows-execution/chat.md:10", "packages/core/execution/src/lib/workers/worker-contract.ts:122-127"
```

Sources: `brain/knowledge/flows-execution/chat.md:10`, `packages/core/execution/src/lib/workers/worker-contract.ts:122-127`, `packages/web/src/app/routes/agents/id/index.tsx`

---

# Page: Embedding and White-labeling

# Embedding and White-labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docs/embedding/customize-pieces.mdx](docs/embedding/customize-pieces.mdx)
- [docs/embedding/embed-builder.mdx](docs/embedding/embed-builder.mdx)
- [docs/embedding/embed-connections.mdx](docs/embedding/embed-connections.mdx)
- [docs/embedding/navigation.mdx](docs/embedding/navigation.mdx)
- [docs/embedding/overview.mdx](docs/embedding/overview.mdx)
- [docs/embedding/predefined-connection.mdx](docs/embedding/predefined-connection.mdx)
- [docs/embedding/provision-users.mdx](docs/embedding/provision-users.mdx)
- [docs/embedding/sdk-changelog.mdx](docs/embedding/sdk-changelog.mdx)
- [docs/embedding/sdk-server-requests.mdx](docs/embedding/sdk-server-requests.mdx)
- [docs/handbook/engineering/playbooks/run-ee.mdx](docs/handbook/engineering/playbooks/run-ee.mdx)
- [docs/install/options/docker-compose.mdx](docs/install/options/docker-compose.mdx)
- [docs/install/options/docker.mdx](docs/install/options/docker.mdx)
- [docs/install/options/elestio.mdx](docs/install/options/elestio.mdx)
- [docs/install/options/gcp.mdx](docs/install/options/gcp.mdx)
- [docs/resources/screenshots/create-signing-key.png](docs/resources/screenshots/create-signing-key.png)
- [docs/resources/screenshots/embedding-example.png](docs/resources/screenshots/embedding-example.png)
- [docs/resources/screenshots/signing-key-id.png](docs/resources/screenshots/signing-key-id.png)
- [packages/ee/embed-sdk/package.json](packages/ee/embed-sdk/package.json)
- [packages/ee/embed-sdk/src/index.ts](packages/ee/embed-sdk/src/index.ts)
- [packages/server/api/src/app/database/seeds/dev-seeds.ts](packages/server/api/src/app/database/seeds/dev-seeds.ts)
- [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts](packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts)
- [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts](packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts)
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts](packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts)
- [packages/server/api/test/integration/ce/platform/first-platform-provisioning.test.ts](packages/server/api/test/integration/ce/platform/first-platform-provisioning.test.ts)
- [packages/web/src/app/routes/embed/index.tsx](packages/web/src/app/routes/embed/index.tsx)
- [packages/web/src/components/providers/embed-provider.tsx](packages/web/src/components/providers/embed-provider.tsx)

</details>



Activepieces provides a comprehensive suite for embedding the automation builder and dashboard into third-party applications. This is achieved through a combination of the **Embed SDK**, **Managed Authentication** (JWT-based token exchange), **Signing Keys**, **Platform-level branding**, and **RBAC middleware**.

## Purpose and Scope
This document specifies the technical architecture and data flows of the Activepieces embedding and white-labeling subsystem. It covers client-side initialization via the embed SDK, server-side token extraction and user provisioning, UI customization, navigation synchronization, and enterprise access control via Role-Based Access Control (RBAC).

Sources:
- [packages/ee/embed-sdk/src/index.ts:1-215]()
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts:1-95]()

---

## System Overview & Managed Authentication Flow

The embedding architecture relies on a secure handshake between the host application (Vendor) and the Activepieces instance using asymmetric JWT validation.

### Data Flow: Managed Authentication

The managed authentication flow allows a third-party application to provision users and projects dynamically without requiring manual signup on Activepieces.

```mermaid
sequenceDiagram
    participant V as "VendorApp"
    participant SDK as "ActivepiecesEmbedded (index.ts)"
    participant B as "managedAuthnService (managed-authn-service.ts)"
    participant E as "externalTokenExtractor (external-token-extractor.ts)"
    participant DB as "PostgreSQL (TypeORM)"

    V->>V: "Generate JWT (Signed with RS256 SigningKey)"
    V->>SDK: "Pass JWT to activepieces.configure()"
    SDK->>B: "Request /external-token (JWT)"
    B->>E: "externalTokenExtractor.extract(token)"
    E->>DB: "signingKeyService.get(signingKeyId)"
    B->>DB: "getOrCreateProject (External Project ID)"
    B->>DB: "getOrCreateUser (External User ID)"
    B->>DB: "projectMemberService.upsert (Assign Role)"
    B->>B: "accessTokenManager.generateToken()"
    B-->>SDK: "Return AuthenticationResponse (token)"
    SDK->>SDK: "Initialize Iframe with Session Token"
```

Sources:
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts:18-95]()
- [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts:11-70]()

---

## Embed SDK (JavaScript)

The Embed SDK is a lightweight wrapper around an `<iframe>` that facilitates communication between the parent window and the Activepieces frontend. The SDK is managed in package `ee-embed-sdk` [packages/ee/embed-sdk/package.json:1-19]().

### Key Classes and Interfaces
- **`ActivepiecesEmbedded`**: The main class exposed to the `window` object as `activepieces`, managing iframe lifecycle, navigation, and event routing [packages/ee/embed-sdk/src/index.ts:212-215]().
- **`ActivepiecesVendorInit`**: Interface defining the configuration payload sent from the parent to the iframe to customize UI rendering [packages/ee/embed-sdk/src/index.ts:117-146]().
- **`EmbeddingParam`**: Parameters for container ID, styling (mode, font family), and feature toggles [packages/ee/embed-sdk/src/index.ts:156-194]().

```javascript
activepieces.configure({
  instanceUrl: 'https://your-instance.com',
  jwtToken: 'VENDOR_GENERATED_JWT',
  embedding: {
    containerId: 'automation-container',
    styling: { 
      mode: 'dark',
      fontFamily: 'Inter',
      fontUrl: 'https://fonts.com/inter.css'
    },
    builder: { 
      disableNavigation: true,
      homeButtonIcon: 'back'
    },
    dashboard: { 
      hideSidebar: true,
      hidePageHeader: true
    }
  }
});
```

Sources:
- [packages/ee/embed-sdk/package.json:1-19]()
- [packages/ee/embed-sdk/src/index.ts:117-194]()
- [docs/embedding/embed-builder.mdx:23-53]()

---

## Code Entity Mapping

This diagram maps high-level embedding concepts to specific classes and services in the backend and frontend codebases.

```mermaid
graph TD
    subgraph "FrontendEmbedSDK"
        SDK["ActivepiecesEmbedded (index.ts)"]
        SDK --> Config["configure()"]
        SDK --> Connect["connect()"]
    end

    subgraph "BackendEEAPI"
        AuthService["managedAuthnService.ts"]
        Extractor["externalTokenExtractor.ts"]
        SignKey["signingKeyService.ts"]
        ProjService["projectService.ts"]
    end

    Config --> AuthService
    AuthService --> Extractor
    Extractor --> SignKey
    AuthService --> ProjService
    
    subgraph "DatabaseEntities"
        SK_Entity["SigningKey (Entity)"]
        Proj_Entity["Project (Entity)"]
        User_Entity["User (Entity)"]
    end

    SignKey -.-> SK_Entity
    ProjService -.-> Proj_Entity
```

Sources:
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts:17-95]()
- [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts:11-70]()
- [packages/ee/embed-sdk/src/index.ts:212-215]()

---

## White-labeling and UI Customization

Activepieces supports deep white-labeling through the `embedding` configuration options and platform branding settings.

### UI Visibility Controls
The following configuration properties control the visibility of UI components within the iframe:

| Parameter | Code Entity / Flag | Description |
| :--- | :--- | :--- |
| `hideSidebar` | `embedding.dashboard.hideSidebar` | Hides the main dashboard sidebar [packages/ee/embed-sdk/src/index.ts:175]() |
| `hideTables` | `embedding.hideTables` | Hides the Tables UI (tree view, filters, and routes) [docs/embedding/embed-builder.mdx:81]() |
| `hideFolders` | `embedding.hideFolders` | Hides folder management in the flows table and builder [docs/embedding/embed-builder.mdx:80]() |
| `disableNavigation` | `embedding.builder.disableNavigation` | Hides home button and folder name in the builder header [docs/embedding/embed-builder.mdx:72]() |
| `mode` | `embedding.styling.mode` | Sets `light` or `dark` theme for the embedded session [docs/embedding/embed-builder.mdx:90]() |
| `hideActiveUsers` | `embedding.hideActiveUsers` | Hides presence avatars in the builder and table editor [docs/embedding/embed-builder.mdx:82]() |
| `hideGlobalSearch` | `embedding.hideGlobalSearch` | Disables the CMD+K command palette and global search button [docs/embedding/embed-builder.mdx:83]() |
| `formulasDocsUrl` | `embedding.formulasDocsUrl` | Redirects the "See All" link in the formula editor to a custom URL [docs/embedding/embed-builder.mdx:85]() |

Sources:
- [packages/ee/embed-sdk/src/index.ts:156-194]()
- [docs/embedding/embed-builder.mdx:63-90]()

### Connection Management
The `connect` method allows vendors to trigger connection creation dialogs for specific pieces directly from their UI.
- **Function**: `activepieces.connect({ pieceName: string, connectionName?: string })` [docs/embedding/embed-connections.mdx:34-36]()
- **Result**: Resolves to connection metadata including `id` and `name` (externalId) [docs/embedding/embed-connections.mdx:46-57]().

Sources:
- [docs/embedding/embed-connections.mdx:23-74]()

---

## Navigation and URL Syncing

By default, internal iframe navigation does not alter the parent window's history. The SDK provides helper mechanisms:
- **`navigate({ route })`**: Programs the iframe to move to a specified route [docs/embedding/navigation.mdx:51-66]()
- **`extractActivepiecesRouteFromUrl`**: Parses Activepieces routes from vendor URLs [docs/embedding/navigation.mdx:46-46]()
- **`CLIENT_ROUTE_CHANGED`**: Emitted on route shifts inside the iframe [packages/ee/embed-sdk/src/index.ts:54-59]()

Sources:
- [docs/embedding/navigation.mdx:7-49]()
- [packages/ee/embed-sdk/src/index.ts:3-18]()

---

## Platform Branding, Custom Domains, and RBAC Middleware

Platform-level administration handles enterprise controls:
1. **Signing Keys**: Validated via `signingKeyService` during external token extraction [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts:73-90]().
2. **RBAC Middleware**: `rbacMiddleware` asserts permissions based on project roles in enterprise/cloud editions [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts:15-25](). It verifies that a user principal holds required permissions (e.g. `WRITE_FLOW`, `UPDATE_FLOW_STATUS`) before permitting mutation operations [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts:27-72]().
3. **Custom Domains**: Enterprise platforms can configure domain routing for fully branded deployments.
4. **Concurrency Pools**: Controlled via JWT claims (`concurrencyPoolKey`, `concurrencyPoolLimit`) to limit concurrent executions per tenant [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts:37-45]() and [docs/embedding/provision-users.mdx:76-77]().

Sources:
- [packages/server/api/src/app/ee/managed-authn/lib/external-token-extractor.ts:73-90]()
- [packages/server/api/src/app/ee/authentication/project-role/rbac-middleware.ts:11-86]()
- [packages/server/api/src/app/ee/managed-authn/managed-authn-service.ts:37-45]()
- [docs/embedding/provision-users.mdx:76-77]()

---

# Page: Human Input: Forms and Chat

# Human Input: Forms and Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md](brain/knowledge/decisions/000030-entitlement-flags-are-resolved-from-the-customers-plans-never-from-customer-flags.md)
- [packages/core/shared/src/lib/ee/agent/tool-skills.ts](packages/core/shared/src/lib/ee/agent/tool-skills.ts)
- [packages/core/shared/test/ee/agent-tool-phases.test.ts](packages/core/shared/test/ee/agent-tool-phases.test.ts)
- [packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts](packages/server/api/src/app/database/migration/postgres/1777370308000-AddRunStatusCoverIndex.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-billing.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts](packages/server/api/src/app/ee/platform/platform-plan/billing-providers/autumn-utils.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-controller.ts](packages/server/api/src/app/flows/flow-run/flow-run-controller.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-service.ts](packages/server/api/src/app/flows/flow-run/flow-run-service.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts](packages/server/api/src/app/flows/flow-run/flow-run-side-effects.ts)
- [packages/server/api/src/app/mcp/tools/solution-validation.ts](packages/server/api/src/app/mcp/tools/solution-validation.ts)
- [packages/server/api/src/app/platform/billing-provider.ts](packages/server/api/src/app/platform/billing-provider.ts)
- [packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts](packages/server/api/src/app/waitpoints/fan-out-dispatcher-job.ts)
- [packages/server/api/src/app/webhooks/webhook-controller.ts](packages/server/api/src/app/webhooks/webhook-controller.ts)
- [packages/server/api/src/app/webhooks/webhook.service.ts](packages/server/api/src/app/webhooks/webhook.service.ts)
- [packages/server/api/src/app/workers/engine-controller.ts](packages/server/api/src/app/workers/engine-controller.ts)
- [packages/server/api/src/assets/prompts/chat-system-prompt.md](packages/server/api/src/assets/prompts/chat-system-prompt.md)
- [packages/server/api/src/assets/prompts/guides/ai.md](packages/server/api/src/assets/prompts/guides/ai.md)
- [packages/server/api/src/assets/prompts/guides/build_flow.md](packages/server/api/src/assets/prompts/guides/build_flow.md)
- [packages/server/api/src/assets/prompts/guides/control_flow.md](packages/server/api/src/assets/prompts/guides/control_flow.md)
- [packages/server/api/src/assets/prompts/guides/error_handling.md](packages/server/api/src/assets/prompts/guides/error_handling.md)
- [packages/server/api/src/assets/prompts/guides/state.md](packages/server/api/src/assets/prompts/guides/state.md)
- [packages/server/api/src/assets/prompts/guides/tables.md](packages/server/api/src/assets/prompts/guides/tables.md)
- [packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts](packages/server/api/test/integration/ce/flows/flow-run/bulk-retry-flow-run.test.ts)
- [packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts](packages/server/api/test/integration/ce/flows/flow-run/retry-from-failed-step-status.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts](packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts)
- [packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts](packages/server/api/test/unit/app/ee/platform-plan/credits-gate.test.ts)
- [packages/server/api/test/unit/app/platform/run-credits-gate.test.ts](packages/server/api/test/unit/app/platform/run-credits-gate.test.ts)
- [packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts](packages/server/api/test/unit/app/webhooks/webhook-credit-gate.test.ts)
- [packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts](packages/server/api/test/unit/ee/platform-plan/autumn-entitlement-flags.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts)
- [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx](packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx](packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx](packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx)
- [packages/web/src/features/chat/lib/chat-store.ts](packages/web/src/features/chat/lib/chat-store.ts)
- [packages/web/src/features/chat/lib/chat-types.ts](packages/web/src/features/chat/lib/chat-types.ts)
- [packages/web/src/features/chat/lib/chat-utils.ts](packages/web/src/features/chat/lib/chat-utils.ts)
- [packages/web/src/features/chat/lib/use-chat.ts](packages/web/src/features/chat/lib/use-chat.ts)
- [packages/web/src/features/flow-runs/api/flow-runs-api.ts](packages/web/src/features/flow-runs/api/flow-runs-api.ts)
- [packages/web/src/features/flow-runs/components/runs-table/columns.tsx](packages/web/src/features/flow-runs/components/runs-table/columns.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-retry-runs-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx](packages/web/src/features/flow-runs/components/runs-table/failed-step-dialog.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/index.tsx](packages/web/src/features/flow-runs/components/runs-table/index.tsx)
- [packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx](packages/web/src/features/flow-runs/components/runs-table/runs-status-chart.tsx)
- [packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts](packages/web/src/features/flow-runs/hooks/flow-run-hooks.ts)

</details>



Activepieces provides native capabilities for human-in-the-loop automation through structured Forms and conversational Chat interfaces. These features allow flows to pause for user input or be triggered directly by human interactions via public-facing endpoints.

## Conversational Chat System

The Chat system enables users to interact with an AI agent that has access to project resources (flows, tables, connections) and can perform actions on behalf of the user.

### Data Flow and Architecture

The chat architecture follows a streaming pattern where the backend pipes a UI message stream from the AI SDK directly to the Fastify response, leveraging hooks like `useAgentChat` on the frontend.

Title: Chat Message Execution Flow
```mermaid
sequenceDiagram
    participant FE as "useAgentChat"
    participant API as "webhookController"
    participant CS as "webhookService"
    participant MCP as "chatMcp"
    participant AI as "VercelAI"

    FE->>API: "POST /v1/chat/conversations/:id/messages"
    API->>CS: "sendMessage(params)"
    CS->>MCP: "connectClient(mcpCredentials)"
    CS->>AI: "streamText({ model, tools, systemPrompt })"
    AI-->>CS: "UIMessageStream"
    CS-->>API: "{ stream, closeMcpClient }"
    API->>FE: "pipeUIMessageStreamToResponse()"
    FE->>FE: "update UI via useAgentChat"
```
Sources: `packages/server/api/src/app/workers/engine-controller.ts:98-103]`, `packages/web/src/features/chat/lib/use-chat.ts:1-35`

### Key Components

| Component | Role |
| :--- | :--- |
| `ChatConversationEntity` | Stores metadata, platform/user IDs, and the message history array. |
| `chatService` | Orchestrates conversation CRUD, project context setting, and tool initialization. |
| `chatMcp` | Handles connections to Model Context Protocol (MCP) servers for dynamic tool execution. |
| `useAgentChat` | React hook managing local state, file uploads, and stream transport [packages/web/src/features/chat/lib/use-chat.ts:1-37](). |
| `AssistantMessage` | Frontend component that parses special AI blocks (proposals, connection pickers) [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:67-85](). |

Sources: `packages/web/src/features/chat/lib/use-chat.ts:1-37`, `packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:67-85`

## Forms and Triggering

Activepieces supports two specific trigger types for human input: `form_submission` and `chat_submission`.

### Trigger Types and Public Endpoints
*   **Form Submission:** Allows a flow to start when a user submits a hosted form.
*   **Chat Submission:** Allows a flow to start from a message in a chat interface.
*   **Public Endpoints:** The server provides dedicated controllers for external submissions (`webhookController`). The `webhookService` manages the ingestion of these payloads [packages/server/api/src/app/webhooks/webhook.service.ts:45-58]().

Sources: `packages/server/api/src/app/webhooks/webhook.service.ts:45-58`, `packages/server/api/src/app/webhooks/webhook-controller.ts:18-122`

### Wait For Response Behavior
Flows can be configured to wait for a response after a human input trigger. This is handled by the `engineResponseWatcher`, which holds the HTTP connection open until the flow execution reaches a completion state or returns a specific response payload.

The `webhookService.handleWebhook` function [packages/server/api/src/app/webhooks/webhook.service.ts:45-58]() is central to processing incoming requests. When a flow is configured to `waitForResponse`, the asynchronous or synchronous execution flow is managed via `jobQueue` and the `engineResponseWatcher`. The `flowEngineWorker` provides the `/flow-response` endpoint for the engine to send data back to the waiting HTTP request [packages/server/api/src/app/workers/engine-controller.ts:98-103]().

Title: Wait For Response Data Flow
```mermaid
sequenceDiagram
    participant Client
    participant API as "webhookController"
    participant WS as "webhookService"
    participant JQ as "jobQueue"
    participant Worker as "flowEngineWorker"
    participant ERW as "engineResponseWatcher"

    Client->>API: "POST /webhook/:flowId"
    API->>WS: "handleWebhook(async=false)"
    WS->>JQ: "Add JobType.EXECUTE_FLOW"
    WS->>ERW: "listen(webhookRequestId, timeout)"
    JQ->>Worker: "Process Flow"
    Worker->>API: "POST /flow-response"
    API->>ERW: "publish(webhookRequestId, response)"
    ERW-->>WS: "Return EngineHttpResponse"
    WS-->>API: "Return response"
    API-->>Client: "HTTP 200 + Flow Output"
```
Sources: `packages/server/api/src/app/webhooks/webhook.service.ts:45-58`, `packages/server/api/src/app/workers/engine-controller.ts:98-103`, `packages/server/api/src/app/webhooks/webhook-controller.ts:18-76`

## Frontend Rendering and Branding

The Chat UI is designed to be embeddable and white-labeled, leveraging the platform's localization and theme settings.

### Branding and UI Customization
Platform branding is applied to the Chat interface through the platform configuration.
*   **Localization:** All UI strings, including those for chat actions like opening chat or running flows, are localized using `i18next`.
*   **Translation Keys:** Keys are used across web locales to render the interface in multiple languages seamlessly [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:1-10]().

Sources: `packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:1-10`, `packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:1-10`

### Message Parsing Logic
The frontend uses robust message block builders and parsers (`buildMessageBlocks`) to detect special blocks in AI responses and render them as interactive UI components:
*   **Automation Proposals:** Renders flow build cards (`FlowBuildCard`) [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:43-55]().
*   **Connection Pickers:** Identifies missing connections and prompts the user (`ConnectionPickerCard`).
*   **Action Receipts & Files:** Renders execution receipts, generated images, and produced files (`GeneratedImageCard`, `ProducedFileCard`) [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:45-55]().

Title: Frontend Rendering Entity Map
```mermaid
graph TD
    A["RawAIStream"] --> B["useAgentChat"]
    B --> C["AssistantMessage"]
    C --> D{"Message Parsers"}
    D -- "flow-build" --> E["FlowBuildCard"]
    D -- "connection-picker" --> F["ConnectionPickerCard"]
    D -- "generated-image" --> G["GeneratedImageCard"]
    D -- "Markdown" --> H["Markdown"]
    
    subgraph "Localization Context"
    I["i18next en dictionary"]
    J["i18next zh dictionary"]
    end
    
    C -.-> I
    C -.-> J
```
Sources: `packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:62-110`, `packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:67-118`

## Connection Management in Chat

The chat agent can detect when a user needs to create a connection to an external app during execution.

1.  **Detection:** The AI outputs a tool or action requirement needing user authentication.
2.  **Interaction:** The UI renders an inline connection picker card or modal (`ConnectionPickerCard`) [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:43-45]().
3.  **Upsert:** Clicking the button opens the connection flow, which communicates with the backend to store and validate the credentials securely.
4.  **Error Handling:** If authentication or tool execution fails, localized error messages and retry states are surfaced in the chat container.

Sources: `packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:40-46`, `packages/web/src/features/chat/lib/use-chat.ts:107-161`

---

# Page: Platform Copilot: Chat with AI

# Platform Copilot: Chat with AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brain/knowledge/ai-intelligence/mcp-server.md](brain/knowledge/ai-intelligence/mcp-server.md)
- [brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md](brain/knowledge/decisions/000033-a-revoked-mcp-grant-is-blocked-by-a-redis-revocation-list.md)
- [packages/core/shared/src/lib/ee/agent/tool-skills.ts](packages/core/shared/src/lib/ee/agent/tool-skills.ts)
- [packages/core/shared/test/ee/agent-tool-phases.test.ts](packages/core/shared/test/ee/agent-tool-phases.test.ts)
- [packages/server/api/src/app/authentication/lib/access-token-manager.ts](packages/server/api/src/app/authentication/lib/access-token-manager.ts)
- [packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts](packages/server/api/src/app/database/migration/postgres/1835000000000-WidenMcpOAuthState.ts)
- [packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts](packages/server/api/src/app/ee/agent/mcp/agent-mcp.ts)
- [packages/server/api/src/app/helper/domain-helper.ts](packages/server/api/src/app/helper/domain-helper.ts)
- [packages/server/api/src/app/helper/jwt-utils.ts](packages/server/api/src/app/helper/jwt-utils.ts)
- [packages/server/api/src/app/helper/network-utils.ts](packages/server/api/src/app/helper/network-utils.ts)
- [packages/server/api/src/app/mcp/mcp-entity.ts](packages/server/api/src/app/mcp/mcp-entity.ts)
- [packages/server/api/src/app/mcp/mcp-module.ts](packages/server/api/src/app/mcp/mcp-module.ts)
- [packages/server/api/src/app/mcp/mcp-platform-controller.ts](packages/server/api/src/app/mcp/mcp-platform-controller.ts)
- [packages/server/api/src/app/mcp/mcp-server-builder.ts](packages/server/api/src/app/mcp/mcp-server-builder.ts)
- [packages/server/api/src/app/mcp/mcp-server-controller.ts](packages/server/api/src/app/mcp/mcp-server-controller.ts)
- [packages/server/api/src/app/mcp/mcp-service.ts](packages/server/api/src/app/mcp/mcp-service.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-approve.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-authorize.controller.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.entity.ts)
- [packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts](packages/server/api/src/app/mcp/oauth/code/mcp-oauth-code.service.ts)
- [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts](packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts)
- [packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts](packages/server/api/src/app/mcp/oauth/metadata/mcp-oauth-metadata.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-revocation-list.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token-lifetimes.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.controller.ts)
- [packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts](packages/server/api/src/app/mcp/oauth/token/mcp-oauth-token.service.ts)
- [packages/server/api/src/app/mcp/tools/solution-validation.ts](packages/server/api/src/app/mcp/tools/solution-validation.ts)
- [packages/server/api/src/assets/prompts/chat-system-prompt.md](packages/server/api/src/assets/prompts/chat-system-prompt.md)
- [packages/server/api/src/assets/prompts/guides/ai.md](packages/server/api/src/assets/prompts/guides/ai.md)
- [packages/server/api/src/assets/prompts/guides/build_flow.md](packages/server/api/src/assets/prompts/guides/build_flow.md)
- [packages/server/api/src/assets/prompts/guides/control_flow.md](packages/server/api/src/assets/prompts/guides/control_flow.md)
- [packages/server/api/src/assets/prompts/guides/error_handling.md](packages/server/api/src/assets/prompts/guides/error_handling.md)
- [packages/server/api/src/assets/prompts/guides/state.md](packages/server/api/src/assets/prompts/guides/state.md)
- [packages/server/api/src/assets/prompts/guides/tables.md](packages/server/api/src/assets/prompts/guides/tables.md)
- [packages/server/api/test/helpers/mcp-oauth.ts](packages/server/api/test/helpers/mcp-oauth.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-auth.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-client-profiles.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-code.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-deny.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-discovery.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-revocation.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts](packages/server/api/test/integration/ce/mcp/mcp-oauth-token.test.ts)
- [packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts](packages/server/api/test/integration/ce/mcp/mcp-validate-solution.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-in-app-chat-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-oauth-approve-access.test.ts)
- [packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts](packages/server/api/test/integration/cloud/mcp/mcp-rbac.test.ts)
- [packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts](packages/server/api/test/unit/app/database/redis/distributed-store-batch.test.ts)
- [packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts](packages/server/api/test/unit/app/mcp/oauth/token/mcp-oauth-revocation-list.test.ts)
- [packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts](packages/server/worker/src/lib/execute/jobs/ee/agent/tools/skill-tools.ts)
- [packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts](packages/server/worker/test/lib/execute/jobs/ee/agent/skill-tools.test.ts)
- [packages/web/src/app/components/project-settings/mcp-server/index.tsx](packages/web/src/app/components/project-settings/mcp-server/index.tsx)
- [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx](packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx](packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx](packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-bottom-bar.tsx)
- [packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx](packages/web/src/app/routes/chat-with-ai/components/chat-input.tsx)
- [packages/web/src/app/routes/mcp-authorize/index.tsx](packages/web/src/app/routes/mcp-authorize/index.tsx)
- [packages/web/src/app/routes/platform/setup/mcp/index.tsx](packages/web/src/app/routes/platform/setup/mcp/index.tsx)
- [packages/web/src/features/authentication/components/verify-email.tsx](packages/web/src/features/authentication/components/verify-email.tsx)
- [packages/web/src/features/chat/lib/chat-store.ts](packages/web/src/features/chat/lib/chat-store.ts)
- [packages/web/src/features/chat/lib/chat-types.ts](packages/web/src/features/chat/lib/chat-types.ts)
- [packages/web/src/features/chat/lib/chat-utils.ts](packages/web/src/features/chat/lib/chat-utils.ts)
- [packages/web/src/features/chat/lib/use-chat.ts](packages/web/src/features/chat/lib/use-chat.ts)
- [packages/web/src/lib/navigation-utils.tsx](packages/web/src/lib/navigation-utils.tsx)
- [packages/web/vite.config.mts](packages/web/vite.config.mts)

</details>



The Platform Copilot, or "Chat with AI," is an integrated AI assistant designed to help users manage their Activepieces projects through natural language interactions. It leverages a configured AI provider to understand user requests, execute operations on project resources via tool calls, and provide conversational responses.

## Overview

The AI Chat assistant provides a conversational interface for users to interact with their Activepieces platform. It supports:
*   **Conversation Persistence**: Chat history is saved per user and persisted in the database.
*   **Streaming Responses**: AI responses are streamed in real-time using event streams and state reducers.
*   **Tool Approval Gates**: Certain actions, especially those with side effects (like sending emails or updating flows), require explicit user approval.
*   **Action Previews**: Before execution, users can review the details of an action, including piece name, action name, and input parameters.
*   **Project/Connection Pickers**: The AI can prompt users to select specific projects or connections when needed to perform a task.
*   **Chat Prompt Assets**: System prompts guide the AI's persona, tone, and behavioral constraints.
*   **MCP Tool Integration**: Activepieces resources (flows, connections, runs) are exposed to the AI and external clients as callable tools via the Model Context Protocol (MCP).

Sources: [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:62-110](), [packages/server/api/src/app/mcp/mcp-service.ts:11-85]()

## Architecture

The Chat with AI feature spans the `api` (backend) and `web` (frontend) packages, with core agent execution handled in the `worker` package and exposed through the MCP server builder (`mcp-server-builder.ts`).

### Backend Components

The backend handles conversation management, AI provider integration, MCP server registration, and tool execution orchestration.

#### Module Registration and Controllers
*   `packages/server/api/src/app/ai/ai-provider.module.ts`: Registers AI provider management endpoints.
*   `packages/server/api/src/app/mcp/mcp-server-controller.ts`: Manages project-level MCP server configurations and token generation [packages/server/api/src/app/mcp/mcp-server-controller.ts:16-57]().
*   `packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts`: Implements Streamable HTTP transport and OAuth authentication endpoints for MCP clients [packages/server/api/src/app/mcp/oauth/mcp-oauth.controller.ts:18-95]().

#### Core Logic and Services
*   `packages/server/api/src/app/mcp/mcp-service.ts`: Manages MCP server entities per project or platform, including tool disabling and token rotation [packages/server/api/src/app/mcp/mcp-service.ts:11-85]().
*   `packages/server/api/src/app/mcp/mcp-server-builder.ts`: Dynamically builds MCP server instances with instructions, locked tools, controllable tools, and dynamic flow tools [packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100]().

```mermaid
graph TD
    subgraph "API Server (Natural Language Space)"
        A["mcpServerController"] --> B["mcpServerService"]
        C["mcpOAuthHttpController"] --> D["buildMcpServer"]
        B --> E["McpServerEntity"]
    end

    subgraph "Worker (Code Entity Space)"
        F["executeAgentRunJob"] --> G["runAgentTurn"]
        G --> H["agentWorkerTools"]
        H -- "RPC Call" --> I["agentRpcHandlers"]
    end

    subgraph "Frontend (Web)"
        J["AIChatBox"] --> K["useAgentChat"]
        K -- "HTTP/WS" --> C
        K --> L["ChatStore"]
    end

    D --> M["McpServerInstance"]
    G -- "MCP Protocol" --> M

    Sources: [packages/server/api/src/app/mcp/mcp-service.ts:11-85](), [packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100]()
```

### Worker and Frontend Components

*   `packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx`: The container component providing model options and chat store context [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:62-110]().
*   `packages/web/src/features/chat/lib/use-chat.ts`: Hook managing message submission, streaming states, tool gates, and action previews [packages/web/src/features/chat/lib/use-chat.ts:93-161]().
*   `packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx`: Renders assistant message blocks, markdown text, thinking sections, and interactive cards [packages/web/src/app/routes/chat-with-ai/components/assistant-message.tsx:67-142]().
*   `packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx`: Visualizes thinking steps, tool execution states, and collapsible logs [packages/web/src/app/routes/chat-with-ai/components/activity-accordion.tsx:21-100]().

Sources: [packages/web/src/app/routes/chat-with-ai/ai-chat-box.tsx:62-110](), [packages/web/src/features/chat/lib/use-chat.ts:93-161]()

## Conversation Persistence and Streaming

Conversations are persisted using agent conversation entities and history messages. The `useAgentChat` hook manages message lifecycle and streaming state machine updates.

Streaming responses process incoming chunks and update local UI components via event listeners.

Sources: [packages/web/src/features/chat/lib/use-chat.ts:93-161]()

## Tool Approval Gates and Action Previews

To ensure user safety and control over platform state, specific operations require approval gates and provide structured action previews before execution.

### Approval Gate Mechanism and Previews
When the AI invokes a sensitive operation (such as updating flows, deleting resources, or executing actions without pre-approval), the system halts execution and presents an approval card. The frontend constructs action previews using `buildToolCallMetaFromGate` which extracts piece names, action names, parameters, and batch configuration.

```mermaid
sequenceDiagram
    participant LLM as LLM Agent
    participant Worker as Worker Engine
    participant API as mcpServerController
    participant Web as AIChatBox

    LLM->>Worker: Invoke Tool Call (e.g., ap_execute_action)
    Worker->>API: Send Tool Request & Check Gate
    API-->>Worker: Gate Required (PendingGate)
    Worker->>Web: Send ActionPreviewEvent
    Web->>Web: Render ActionPreviewCard
    Web->>API: approveGate(gateId)
    API-->>Worker: Decision: Approved
    Worker->>Worker: Execute Action & Return Receipt
    
    Sources: [packages/web/src/features/chat/lib/use-chat.ts:113-161](), [packages/server/api/src/app/mcp/mcp-server-controller.ts:16-57]()
```

Sources: [packages/web/src/features/chat/lib/use-chat.ts:113-161]()

## Chat Prompt Assets

The AI persona and system guidelines are defined in markdown prompt files such as `packages/server/api/src/assets/prompts/chat-system-prompt.md` and guides under `packages/server/api/src/assets/prompts/guides/build_flow.md`.

*   **Identity & Voice**: Establishes a high-agency operator persona ("chief-of-staff-grade partner"), directing the AI to take whole jobs off the user's plate without exposing technical jargon (e.g., calling flows "automations" and pieces "apps") [packages/server/api/src/assets/prompts/chat-system-prompt.md:1-32]().
*   **Tool UX Guidelines**: Dictates the usage of thinking statuses (`ap_update_thinking_status`) and concise tool pill labels [packages/server/api/src/assets/prompts/chat-system-prompt.md:28-32]().
*   **Build Guides**: Guides step-by-step automation construction, discovery, property resolution, and testing [packages/server/api/src/assets/prompts/guides/build_flow.md:1-20]().

Sources: [packages/server/api/src/assets/prompts/chat-system-prompt.md:1-32](), [packages/server/api/src/assets/prompts/guides/build_flow.md:1-20]()

## MCP Tools and Resources Exposure

Activepieces exposes projects and platform resources as an MCP server (`McpServer`), enabling AI clients and in-app chat systems to read and manipulate flows, connections, tables, and runs through a typed tool interface [brain/knowledge/ai-intelligence/mcp-server.md:1-25]().

```mermaid
graph TD
    subgraph "MCP Server Layer (Natural Language Space)"
        A["McpServer"] --> B["Locked Tools (ap_list_flows, etc.)"]
        A --> C["Tool-Search Tools (ap_search_actions)"]
        A --> D["Controllable Tools (ap_build_flow, etc.)"]
        A --> E["Dynamic Flow Tools (MCP Trigger Piece)"]
    end

    subgraph "Code Entity Space"
        B --> F["flowService.list"]
        C --> G["pgvector / Semantic Search"]
        D --> H["flowOperations.apply"]
        E --> I["webhookService.handle"]
    end

    Sources: [brain/knowledge/ai-intelligence/mcp-server.md:25-31](), [packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100]()
```

*   **Locked Tools**: Always active when MCP is enabled (e.g., `ap_list_flows`, `ap_flow_structure`, `ap_research_pieces`, `ap_get_piece_props`, `ap_list_connections`, `ap_list_tables`) [brain/knowledge/ai-intelligence/mcp-server.md:27]().
*   **Controllable Tools**: Toggled per-project via `disabledTools` (flow/step management, publish, table/record operations, testing) [brain/knowledge/ai-intelligence/mcp-server.md:29]().
*   **Dynamic Flow Tools**: Flows using the MCP trigger piece become callable tools named `{toolName}_{flowId[0..4]}` [brain/knowledge/ai-intelligence/mcp-server.md:30]().

Sources: [packages/server/api/src/app/mcp/mcp-server-builder.ts:41-100](), [brain/knowledge/ai-intelligence/mcp-server.md:25-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/codespaces.sh](.devcontainer/codespaces.sh)
- [.devcontainer/default.cf](.devcontainer/default.cf)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/continuous-delivery-cloud.yml](.github/workflows/continuous-delivery-cloud.yml)
- [.github/workflows/continuous-delivery-release.yml](.github/workflows/continuous-delivery-release.yml)
- [.github/workflows/continuous-delivery-stg.yml](.github/workflows/continuous-delivery-stg.yml)
- [.github/workflows/e2e-matrix.yml](.github/workflows/e2e-matrix.yml)
- [.github/workflows/emergency-cloud-deploy.yml](.github/workflows/emergency-cloud-deploy.yml)
- [.github/workflows/release-self-hosted.yml](.github/workflows/release-self-hosted.yml)
- [.github/workflows/upgrade-test.yml](.github/workflows/upgrade-test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.worker](Dockerfile.worker)
- [brain/knowledge/engineering/cloud-deployment-paths.md](brain/knowledge/engineering/cloud-deployment-paths.md)
- [brain/knowledge/flows-execution/triggers.md](brain/knowledge/flows-execution/triggers.md)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/admin-guide/guides/sso.mdx](docs/admin-guide/guides/sso.mdx)
- [docs/admin-guide/security/audit-logs/overview.mdx](docs/admin-guide/security/audit-logs/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/handbook/engineering/onboarding/release-cycle.mdx](docs/handbook/engineering/onboarding/release-cycle.mdx)
- [docs/handbook/engineering/playbooks/canary-deployment.mdx](docs/handbook/engineering/playbooks/canary-deployment.mdx)
- [docs/handbook/engineering/playbooks/infrastructure.mdx](docs/handbook/engineering/playbooks/infrastructure.mdx)
- [docs/handbook/engineering/playbooks/releases.mdx](docs/handbook/engineering/playbooks/releases.mdx)
- [docs/openapi.json](docs/openapi.json)
- [packages/core/shared/package.json](packages/core/shared/package.json)
- [packages/core/shared/src/lib/ee/project-members/project-member.ts](packages/core/shared/src/lib/ee/project-members/project-member.ts)
- [packages/pieces/community/discord/src/i18n/translation.json](packages/pieces/community/discord/src/i18n/translation.json)
- [packages/pieces/community/microsoft-teams-bot/package.json](packages/pieces/community/microsoft-teams-bot/package.json)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts)
- [packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts](packages/server/api/src/app/app-connection/app-connection-service/app-connection.handler.ts)
- [packages/server/api/src/app/app-connection/app-connection.controller.ts](packages/server/api/src/app/app-connection/app-connection.controller.ts)
- [packages/server/api/src/app/app.ts](packages/server/api/src/app/app.ts)
- [packages/server/api/src/app/authentication/authentication-utils.ts](packages/server/api/src/app/authentication/authentication-utils.ts)
- [packages/server/api/src/app/authentication/authentication.service.ts](packages/server/api/src/app/authentication/authentication.service.ts)
- [packages/server/api/src/app/authentication/user-identity/user-identity-service.ts](packages/server/api/src/app/authentication/user-identity/user-identity-service.ts)
- [packages/server/api/src/app/database/database-connection.ts](packages/server/api/src/app/database/database-connection.ts)
- [packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts](packages/server/api/src/app/database/migration/postgres/1747819919988-RenameProjectBillingToPlatformPLan.ts)
- [packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts](packages/server/api/src/app/database/migration/postgres/1761570485475-RemoveTasksAndTasksLimit.ts)
- [packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts](packages/server/api/src/app/database/migration/postgres/1764866386989-DropProjectIdFromPieceMetadata.ts)
- [packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts](packages/server/api/src/app/database/migration/postgres/1764867709704-UnifyCommunityWithEnterprise.ts)
- [packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts](packages/server/api/src/app/database/migration/postgres/1765461560795-AddStepsExecutedAndAICreditsToFlowRun.ts)
- [packages/server/api/src/app/database/postgres-connection.ts](packages/server/api/src/app/database/postgres-connection.ts)
- [packages/server/api/src/app/database/sqlite-connection.ts](packages/server/api/src/app/database/sqlite-connection.ts)
- [packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts](packages/server/api/src/app/ee/flows/flow-approval/flow-approval-request.service.ts)
- [packages/server/api/src/app/ee/global-connections/global-connection-module.ts](packages/server/api/src/app/ee/global-connections/global-connection-module.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.controller.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.entity.ts)
- [packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts](packages/server/api/src/app/ee/platform/platform-plan/platform-plan.service.ts)
- [packages/server/api/src/app/ee/projects/platform-project-controller.ts](packages/server/api/src/app/ee/projects/platform-project-controller.ts)
- [packages/server/api/src/app/ee/projects/platform-project-service.ts](packages/server/api/src/app/ee/projects/platform-project-service.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts](packages/server/api/src/app/ee/projects/project-members/project-member.controller.ts)
- [packages/server/api/src/app/ee/projects/project-members/project-member.service.ts](packages/server/api/src/app/ee/projects/project-members/project-member.service.ts)
- [packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts](packages/server/api/src/app/ee/projects/project-plan/project-plan.service.ts)
- [packages/server/api/src/app/file/file.module.ts](packages/server/api/src/app/file/file.module.ts)
- [packages/server/api/src/app/file/file.service.ts](packages/server/api/src/app/file/file.service.ts)
- [packages/server/api/src/app/file/s3-helper.ts](packages/server/api/src/app/file/s3-helper.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-entity.ts](packages/server/api/src/app/flows/flow-run/flow-run-entity.ts)
- [packages/server/api/src/app/flows/flow-run/flow-run-module.ts](packages/server/api/src/app/flows/flow-run/flow-run-module.ts)
- [packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts](packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts)
- [packages/server/api/src/app/flows/flow-version/flow-version.service.ts](packages/server/api/src/app/flows/flow-version/flow-version.service.ts)
- [packages/server/api/src/app/flows/flow/flow-publish-utils.ts](packages/server/api/src/app/flows/flow/flow-publish-utils.ts)
- [packages/server/api/src/app/flows/flow/flow-service-side-effects.ts](packages/server/api/src/app/flows/flow/flow-service-side-effects.ts)
- [packages/server/api/src/app/flows/flow/flow.controller.ts](packages/server/api/src/app/flows/flow/flow.controller.ts)
- [packages/server/api/src/app/flows/flow/flow.entity.ts](packages/server/api/src/app/flows/flow/flow.entity.ts)
- [packages/server/api/src/app/flows/flow/flow.service.ts](packages/server/api/src/app/flows/flow/flow.service.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.controller.ts](packages/server/api/src/app/flows/step-run/sample-data.controller.ts)
- [packages/server/api/src/app/flows/step-run/sample-data.service.ts](packages/server/api/src/app/flows/step-run/sample-data.service.ts)
- [packages/server/api/src/app/platform/platform.controller.ts](packages/server/api/src/app/platform/platform.controller.ts)
- [packages/server/api/src/app/platform/platform.entity.ts](packages/server/api/src/app/platform/platform.entity.ts)
- [packages/server/api/src/app/platform/platform.service.ts](packages/server/api/src/app/platform/platform.service.ts)
- [packages/server/api/src/app/project/project-entity.ts](packages/server/api/src/app/project/project-entity.ts)
- [packages/server/api/src/app/project/project-service.ts](packages/server/api/src/app/project/project-service.ts)
- [packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts](packages/server/api/src/app/trigger/app-event-routing/app-event-routing.service.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-controller.ts)
- [packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts](packages/server/api/src/app/trigger/test-trigger/test-trigger-service.ts)
- [packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts](packages/server/api/src/app/trigger/trigger-events/trigger-event.service.ts)
- [packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts](packages/server/api/src/app/trigger/trigger-source/flow-trigger-side-effect.ts)
- [packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts](packages/server/api/src/app/trigger/trigger-source/trigger-source-service.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.module.ts](packages/server/api/src/app/user-invitations/user-invitation.module.ts)
- [packages/server/api/src/app/user-invitations/user-invitation.service.ts](packages/server/api/src/app/user-invitations/user-invitation.service.ts)
- [packages/server/api/src/app/user/user-service.ts](packages/server/api/src/app/user/user-service.ts)
- [packages/server/api/src/app/workers/user-interaction-watcher.ts](packages/server/api/src/app/workers/user-interaction-watcher.ts)
- [packages/server/api/test/helpers/mocks/index.ts](packages/server/api/test/helpers/mocks/index.ts)
- [packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts](packages/server/api/test/integration/ce/app-connection/app-connection-replace.test.ts)
- [packages/server/api/test/integration/ce/authentication/authentication.test.ts](packages/server/api/test/integration/ce/authentication/authentication.test.ts)
- [packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ce/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ce/trigger/test-trigger.test.ts](packages/server/api/test/integration/ce/trigger/test-trigger.test.ts)
- [packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts](packages/server/api/test/integration/cloud/app-connection/app-connection.test.ts)
- [packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts](packages/server/api/test/integration/cloud/audit-event/authentication-audit-events.test.ts)
- [packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts](packages/server/api/test/integration/cloud/authn/cloud-authn.test.ts)
- [packages/server/api/test/integration/cloud/flow/flow.test.ts](packages/server/api/test/integration/cloud/flow/flow.test.ts)
- [packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts](packages/server/api/test/integration/cloud/global-connection/global-connection.test.ts)
- [packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts](packages/server/api/test/integration/cloud/managed-authn/external-token.test.ts)
- [packages/server/api/test/integration/cloud/otp/otp.test.ts](packages/server/api/test/integration/cloud/otp/otp.test.ts)
- [packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts](packages/server/api/test/integration/cloud/piece-metadata/piece-metadata.test.ts)
- [packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/cloud/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/cloud/platform/platform.test.ts](packages/server/api/test/integration/cloud/platform/platform.test.ts)
- [packages/server/api/test/integration/cloud/project-members/project-members.test.ts](packages/server/api/test/integration/cloud/project-members/project-members.test.ts)
- [packages/server/api/test/integration/cloud/project/project.test.ts](packages/server/api/test/integration/cloud/project/project.test.ts)
- [packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts](packages/server/api/test/integration/cloud/user-invitations/user-invitations.test.ts)
- [packages/server/api/test/integration/cloud/user/platform-user.test.ts](packages/server/api/test/integration/cloud/user/platform-user.test.ts)
- [packages/server/api/test/integration/ee/authn/ee-authn.test.ts](packages/server/api/test/integration/ee/authn/ee-authn.test.ts)
- [packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts](packages/server/api/test/integration/ee/piece-sets/required-actions.test.ts)
- [packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts](packages/server/api/test/integration/ee/platform/last-sign-in-method.test.ts)
- [packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts](packages/server/api/test/integration/ee/sso-domain/sso-domain.test.ts)
- [packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts](packages/server/api/test/unit/app/flows/flow/flow-status-disable-cleanup.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts](packages/server/api/test/unit/app/flows/trigger/flow-trigger-side-effect.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-event-service.test.ts)
- [packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts](packages/server/api/test/unit/app/flows/trigger/trigger-source-enable-rollback.test.ts)
- [packages/server/engine/src/lib/helper/trigger-helper.ts](packages/server/engine/src/lib/helper/trigger-helper.ts)
- [packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts](packages/tests-e2e/scenarios/ce/connections/replace-connection-in-200-flows.spec.ts)
- [packages/web/public/locales/de/translation.json](packages/web/public/locales/de/translation.json)
- [packages/web/public/locales/en/translation.json](packages/web/public/locales/en/translation.json)
- [packages/web/public/locales/es/translation.json](packages/web/public/locales/es/translation.json)
- [packages/web/public/locales/fr/translation.json](packages/web/public/locales/fr/translation.json)
- [packages/web/public/locales/ja/translation.json](packages/web/public/locales/ja/translation.json)
- [packages/web/public/locales/nl/translation.json](packages/web/public/locales/nl/translation.json)
- [packages/web/public/locales/pt/translation.json](packages/web/public/locales/pt/translation.json)
- [packages/web/public/locales/zh-TW/translation.json](packages/web/public/locales/zh-TW/translation.json)
- [packages/web/public/locales/zh/translation.json](packages/web/public/locales/zh/translation.json)
- [packages/web/src/app/routes/platform/security/sso/domain-verification.tsx](packages/web/src/app/routes/platform/security/sso/domain-verification.tsx)
- [packages/web/src/app/routes/platform/security/sso/domains-section.tsx](packages/web/src/app/routes/platform/security/sso/domains-section.tsx)
- [packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx](packages/web/src/app/routes/platform/security/sso/verify-domain-dialog.tsx)
- [packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx](packages/web/test/app/routes/platform/security/sso/sso-page.test.tsx)
- [smoke-test/verify-delay.sh](smoke-test/verify-delay.sh)

</details>



## Purpose and Scope
This wiki page defines codebase-specific terms, jargon, and abbreviations used across the Activepieces monorepo. It bridges high-level architecture and domain concepts with their precise code entities, classes, services, and file locations to aid onboarding engineers.

---

## 1. Automation Core Terms
Fundamental building blocks of automation flows, execution states, and step control.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Flow** | A top-level container for automation logic containing a trigger and sequential steps. | `Flow` [packages/server/api/src/app/database/database-connection.ts:39]() |
| **FlowVersion** | An immutable snapshot of a flow's schema, steps, metadata, and connection mappings. | `FlowVersion` [packages/server/api/src/app/database/database-connection.ts:41]() |
| **FlowRun** | An individual execution instance of a flow tracking status, logs, duration, and output. | `FlowRun` [packages/server/api/src/app/database/database-connection.ts:40]() |
| **Trigger** | The starting step of a flow that listens for events, webhooks, or scheduled intervals. | `FlowTrigger` [packages/server/api/src/app/flows/flow/flow.service.ts:3]() |
| **Action** | An operational step executed within a flow (e.g., calling an API or transforming data). | `Action` [packages/server/api/src/app/database/database-connection.ts:39-41]() |
| **Step** | A generic abstraction representing any node in a flow structure (Trigger or Action). | `flowStructureUtil` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:2]() |
| **Draft** | A flow version state currently being edited in the UI (`FlowVersionState.DRAFT`). | `FlowVersionState` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:2]() |
| **Published** | The active, locked version of a flow (`FlowVersionState.LOCKED`) responding to live events. | `FlowVersionState` [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:2]() |
| **Waitpoint** | A suspended execution state where a flow pauses for external signals, delays, or webhooks. | `WaitpointEntity` [packages/server/api/src/app/database/database-connection.ts:129-130]() |

Sources: [packages/server/api/src/app/database/database-connection.ts:39-41](), [packages/server/api/src/app/flows/flow/flow.service.ts:3](), [packages/server/api/src/app/flows/flow-version/flow-version.service.ts:2]()

---

## 2. Data & Storage Terms
Persistent storage structures for built-in database tables, key-value stores, and file locations.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Table** | A user-defined relational table schema inside a project's built-in database feature. | `TableEntity` [packages/server/api/src/app/database/database-connection.ts:62]() |
| **Field** | Column definitions and types belonging to a Table. | `FieldEntity` [packages/server/api/src/app/database/database-connection.ts:58]() |
| **Record** | A single row entry within a Table. | `RecordEntity` [packages/server/api/src/app/database/database-connection.ts:60]() |
| **Cell** | An individual data value within a Record and Field intersection. | `CellEntity` [packages/server/api/src/app/database/database-connection.ts:59]() |
| **Store Entry** | Key-value store entries used by flows and pieces to persist state across runs. | `StoreEntryEntity` [packages/server/api/src/app/database/database-connection.ts:57]() |
| **FileLocation** | Storage backend configuration distinguishing local disk storage from S3 bucket locations. | `FileEntity` [packages/server/api/src/app/database/database-connection.ts:37]() |

Sources: [packages/server/api/src/app/database/database-connection.ts:37](), [packages/server/api/src/app/database/database-connection.ts:57-62]()

---

## 3. Pieces & Integrations Terms
Extensibility packages, credential management, and dynamic properties.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Piece** | A modular integration package bundling actions, triggers, and authentication metadata. | `PieceMetadata` [packages/server/api/src/app/app.ts:2]() |
| **PackageType** | Defines whether a piece is installed via NPM, local archive, or dynamic registry. | `PackageType` [packages/server/api/test/helpers/mocks/index.ts:3]() |
| **PieceScope** | Determines whether a piece availability is global or restricted to specific platforms. | `PieceMetadataEntity` [packages/server/api/src/app/database/database-connection.ts:52]() |
| **AppConnection** | Encrypted credentials (OAuth2, API keys) stored for authenticating external services. | `AppConnectionEntity` [packages/server/api/src/app/database/database-connection.ts:11]() |
| **Global Connection** | Enterprise platform-level connection shared across multiple projects. | `globalConnectionModule` [packages/server/api/src/app/app.ts:58]() |
| **Dynamic Properties** | Form properties in piece actions/triggers that load dynamically based on previous inputs. | `DynamicProperties` [packages/server/api/src/app/app-connection/app-connection-service/app-connection-service.ts:3]() |

Sources: [packages/server/api/src/app/app.ts:2](), [packages/server/api/src/app/database/database-connection.ts:11-52](), [packages/server/api/test/helpers/mocks/index.ts:3]()

---

## 4. Platform & Multi-tenancy Terms
Hierarchical tenancy organization (`Platform > Project > User`) and RBAC models.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Platform** | The top-level tenant entity representing an enterprise or self-hosted deployment. | `PlatformEntity` [packages/server/api/src/app/database/database-connection.ts:55]() |
| **Project** | An isolated workspace containing flows, connections, tables, and files. | `ProjectEntity` [packages/server/api/src/app/database/database-connection.ts:56]() |
| **PlatformPlan** | Plan configuration governing limits (tasks, AI credits, team members) for a platform. | `PlatformPlanEntity` [packages/server/api/src/app/database/database-connection.ts:28]() |
| **Edition** | Runtime deployment edition flag (`ApEdition`: COMMUNITY, ENTERPRISE, CLOUD). | `ApEdition` [packages/server/api/src/app/app.ts:4]() |
| **License Key** | Cryptographic activation key validating enterprise feature entitlements. | `AddLicenseKeyIntoPlatform1728827704109` [packages/server/api/src/app/database/postgres-connection.ts:42]() |
| **RBAC** | Role-Based Access Control enforcing permissions via request middleware. | `rbacMiddleware` [packages/server/api/src/app/app.ts:50]() |
| **ProjectRole** | User role definition within a specific project context. | `ProjectRole` [packages/server/api/test/helpers/mocks/index.ts:1]() |

### Platform Hierarchy Diagram
Title: "Platform-Project-User Hierarchy"
```mermaid
erDiagram
    PlatformEntity ||--o{ ProjectEntity : "contains"
    PlatformEntity ||--|| PlatformPlanEntity : "governed_by"
    ProjectEntity ||--o{ ProjectMemberEntity : "has_members"
    UserEntity ||--o{ ProjectMemberEntity : "belongs_to"

    PlatformEntity {
        string id
        string name
        string licenseKey
    }
    ProjectEntity {
        string id
        string platformId
        string displayName
    }
    PlatformPlanEntity {
        string id
        int tasksLimit
    }
```
Sources: [packages/server/api/src/app/app.ts:4-50](), [packages/server/api/src/app/database/database-connection.ts:28-56](), [packages/server/api/src/app/database/postgres-connection.ts:42]()

---

## 5. Authentication & Security Terms
User identity management, SSO protocols, tokens, and verification guards.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **SAML** | Security Assertion Markup Language protocol for enterprise Single Sign-On. | `authnSsoSamlModule` [packages/server/api/src/app/app.ts:51]() |
| **SCIM** | System for Cross-domain Identity Management for automated user provisioning. | `scimModule` [packages/server/api/src/app/app.ts:84]() |
| **Managed Auth** | Server-managed token exchange for embedding the flow builder in third-party apps. | `managedAuthnModule` [packages/server/api/src/app/app.ts:61]() |
| **Signing Key** | Cryptographic key used to sign embedded JWT tokens and session headers. | `SigningKeyEntity` [packages/server/api/src/app/database/database-connection.ts:35]() |
| **OTP** | One-Time Password entities used for email verification and passwordless authentication. | `OtpEntity` [packages/server/api/src/app/database/database-connection.ts:12]() |
| **UserIdentity** | Core authentication record containing email, password hash, and provider info. | `UserIdentityEntity` [packages/server/api/src/app/database/database-connection.ts:13]() |
| **ZeroBounce** | Anti-abuse email validation check performed during user registration. | `system` [packages/server/api/src/app/database/database-connection.ts:43]() |

Sources: [packages/server/api/src/app/app.ts:51-84](), [packages/server/api/src/app/database/database-connection.ts:12-43]()

---

## 6. AI & Intelligence Terms
Large Language Model integration, model tiers, agents, and protocol servers.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **AI Credits** | Consumption tracking metric for AI actions, LLM requests, and conversation turns. | `aiUsageService` [packages/server/api/src/app/app.ts:18]() |
| **AI Provider** | Integration abstraction supporting OpenAI, Anthropic, and custom LLM gateways. | `AIProviderEntity` [packages/server/api/src/app/database/database-connection.ts:6]() |
| **Model Tier** | Grouping configuration defining available model lists and thinking budgets. | `PlatformModelTierEntity` [packages/server/api/src/app/database/database-connection.ts:8]() |
| **Agent** | Autonomous AI entity capable of reasoning, tool selection, and task execution. | `AgentEntity` [packages/server/api/src/app/database/database-connection.ts:15]() |
| **AgentTool** | Specialized tool definitions exposed to AI Agents. | `AiToolConfigEntity` [packages/server/api/src/app/database/database-connection.ts:7]() |
| **MCP** | Model Context Protocol server exposing pieces as tools to AI clients. | `McpServerEntity` [packages/server/api/src/app/database/database-connection.ts:48]() |

Sources: [packages/server/api/src/app/app.ts:18](), [packages/server/api/src/app/database/database-connection.ts:6-48]()

---

## 7. Billing & Quota Terms
Subscription management and resource metering integrations.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Autumn** | Cloud billing provider integration managing subscriptions and usage quotas. | `autumnBillingProvider` [packages/server/api/src/app/app.ts:69]() |
| **CreditCheckSpeed** | Throttling and metering check interval for credit consumption. | `platformPlanModule` [packages/server/api/src/app/app.ts:70]() |
| **Entitlement Flags** | Feature flags dictating whether a project/platform can access specific capabilities. | `enterpriseFlagsHooks` [packages/server/api/src/app/app.ts:55]() |

Sources: [packages/server/api/src/app/app.ts:55-70]()

---

## 8. Eventing & Webhook Terms
Event ingestion, routing, handshake validation, and payload offloading.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Webhook** | HTTP request ingestion endpoint triggering flow executions. | `TriggerEventEntity` [packages/server/api/src/app/database/database-connection.ts:66]() |
| **Handshake** | Initial challenge-response verification required by webhook providers. | `appService` [packages/server/api/src/app/app.ts:1]() |
| **App Event Routing** | Dynamic routing rules mapping incoming third-party app events to target flows. | `AppEventRoutingEntity` [packages/server/api/src/app/database/database-connection.ts:65]() |
| **Payload Offloader** | Mechanism storing large webhook payloads in object storage rather than database rows. | `FileEntity` [packages/server/api/src/app/database/database-connection.ts:37]() |

### Webhook Execution Flow Diagram
Title: "Webhook Ingestion and Job Dispatch"
```mermaid
sequenceDiagram
    participant Client as External Webhook Client
    participant API as Fastify API Server
    participant Queue as FlowRunsQueue
    participant Worker as Worker Engine

    Client->>API: POST /v1/webhooks/{id}
    API->>Queue: add(WorkerJobType.FLOW_RUN)
    Note over Queue: packages/server/api/src/app/flows/flow-run/flow-runs-queue.ts
    Queue->>Worker: process(Job)
    Worker->>Worker: executeFlow()
```
Sources: [packages/server/api/src/app/app.ts:1](), [packages/server/api/src/app/database/database-connection.ts:37-66]()

---

## 9. Infrastructure & Release Terms
Containerization, sandboxing, git synchronization, and deployment parameters.

| Term | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **AP_CONTAINER_TYPE** | Environment variable specifying worker vs API server container roles. | `system` [packages/server/api/src/app/helper/system/system.ts:1]() |
| **Kamal** | Deployment tool configuration for cloud infrastructure releases. | `Dockerfile` [Dockerfile:1]() |
| **Canary** | Traffic routing middleware supporting canary deployments. | `canaryRoutingMiddleware` [packages/server/api/src/app/app.ts:30]() |
| **Isolated VM** | Secure V8 isolate sandbox environment for executing custom code steps (`isolated-vm`). | `Dockerfile` [Dockerfile:72]() |
| **Deno sandbox** | Secure Deno runtime environment for executing script steps. | `Dockerfile` [Dockerfile:61]() |
| **Git Sync** | Git repository integration for syncing and version-controlling project flows. | `gitRepoModule` [packages/server/api/src/app/app.ts:80]() |
| **Project Release** | Bundled snapshot of flows and configurations deployed across environments. | `projectReleaseModule` [packages/server/api/src/app/app.ts:81]() |

Sources: [Dockerfile:1-80](), [packages/server/api/src/app/app.ts:30-81]()