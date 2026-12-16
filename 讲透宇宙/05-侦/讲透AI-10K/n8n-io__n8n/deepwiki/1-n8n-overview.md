<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 1 n8n Overview · fetched 2026-11-19 -->

# n8n Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-stack/SKILL.md](.agents/skills/gh-stack/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [packages/@n8n/agents/package.json](packages/@n8n/agents/package.json)
- [packages/@n8n/ai-utilities/package.json](packages/@n8n/ai-utilities/package.json)
- [packages/@n8n/ai-workflow-builder.ee/package.json](packages/@n8n/ai-workflow-builder.ee/package.json)
- [packages/@n8n/api-types/package.json](packages/@n8n/api-types/package.json)
- [packages/@n8n/backend-common/package.json](packages/@n8n/backend-common/package.json)
- [packages/@n8n/backend-test-utils/package.json](packages/@n8n/backend-test-utils/package.json)
- [packages/@n8n/db/AGENTS.md](packages/@n8n/db/AGENTS.md)
- [packages/@n8n/db/package.json](packages/@n8n/db/package.json)
- [packages/@n8n/db/src/repositories/base-repository.ts](packages/@n8n/db/src/repositories/base-repository.ts)
- [packages/@n8n/decorators/package.json](packages/@n8n/decorators/package.json)
- [packages/@n8n/instance-ai/package.json](packages/@n8n/instance-ai/package.json)
- [packages/@n8n/module-cli/README.md](packages/@n8n/module-cli/README.md)
- [packages/@n8n/module-cli/package.json](packages/@n8n/module-cli/package.json)
- [packages/@n8n/module-cli/src/backend.mjs](packages/@n8n/module-cli/src/backend.mjs)
- [packages/@n8n/module-cli/src/backend.test.mjs](packages/@n8n/module-cli/src/backend.test.mjs)
- [packages/@n8n/module-cli/src/frontend.mjs](packages/@n8n/module-cli/src/frontend.mjs)
- [packages/@n8n/module-cli/src/frontend.test.mjs](packages/@n8n/module-cli/src/frontend.test.mjs)
- [packages/@n8n/module-cli/src/main.mjs](packages/@n8n/module-cli/src/main.mjs)
- [packages/@n8n/module-cli/src/templates/backend/README.md.template](packages/@n8n/module-cli/src/templates/backend/README.md.template)
- [packages/@n8n/module-cli/src/templates/backend/index.ts.template](packages/@n8n/module-cli/src/templates/backend/index.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/module.test.ts.template](packages/@n8n/module-cli/src/templates/backend/module.test.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/module.ts.template](packages/@n8n/module-cli/src/templates/backend/module.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/oxlint.config.mts.template](packages/@n8n/module-cli/src/templates/backend/oxlint.config.mts.template)
- [packages/@n8n/module-cli/src/templates/backend/package.json.template](packages/@n8n/module-cli/src/templates/backend/package.json.template)
- [packages/@n8n/module-cli/src/templates/frontend/README.md.template](packages/@n8n/module-cli/src/templates/frontend/README.md.template)
- [packages/@n8n/module-cli/src/templates/frontend/design-system-icons.test.ts.template](packages/@n8n/module-cli/src/templates/frontend/design-system-icons.test.ts.template)
- [packages/@n8n/module-cli/src/templates/frontend/package.json.template](packages/@n8n/module-cli/src/templates/frontend/package.json.template)
- [packages/@n8n/module-cli/src/templates/frontend/setup.ts.template](packages/@n8n/module-cli/src/templates/frontend/setup.ts.template)
- [packages/@n8n/module-cli/src/templates/frontend/stylelint.config.mjs.template](packages/@n8n/module-cli/src/templates/frontend/stylelint.config.mjs.template)
- [packages/@n8n/module-cli/src/templates/frontend/vite.config.ts.template](packages/@n8n/module-cli/src/templates/frontend/vite.config.ts.template)
- [packages/@n8n/node-cli/package.json](packages/@n8n/node-cli/package.json)
- [packages/@n8n/nodes-langchain/package.json](packages/@n8n/nodes-langchain/package.json)
- [packages/@n8n/task-runner/package.json](packages/@n8n/task-runner/package.json)
- [packages/cli/AGENTS.md](packages/cli/AGENTS.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/modules/inbound-auth-core/__tests__/trusted-source.gate.test.ts](packages/cli/src/modules/inbound-auth-core/__tests__/trusted-source.gate.test.ts)
- [packages/cli/src/modules/inbound-auth-core/trusted-source.gate.ts](packages/cli/src/modules/inbound-auth-core/trusted-source.gate.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/frontend/@n8n/chat/package.json](packages/frontend/@n8n/chat/package.json)
- [packages/frontend/@n8n/design-system/package.json](packages/frontend/@n8n/design-system/package.json)
- [packages/frontend/@n8n/i18n/package.json](packages/frontend/@n8n/i18n/package.json)
- [packages/frontend/@n8n/rest-api-client/package.json](packages/frontend/@n8n/rest-api-client/package.json)
- [packages/frontend/@n8n/stores/package.json](packages/frontend/@n8n/stores/package.json)
- [packages/frontend/AGENTS.md](packages/frontend/AGENTS.md)
- [packages/frontend/editor-ui/package.json](packages/frontend/editor-ui/package.json)
- [packages/frontend/editor-ui/src/app/constants/durations.ts](packages/frontend/editor-ui/src/app/constants/durations.ts)
- [packages/frontend/editor-ui/src/app/stores/pushConnection.store.test.ts](packages/frontend/editor-ui/src/app/stores/pushConnection.store.test.ts)
- [packages/frontend/editor-ui/src/app/stores/pushConnection.store.ts](packages/frontend/editor-ui/src/app/stores/pushConnection.store.ts)
- [packages/nodes-base/package.json](packages/nodes-base/package.json)
- [packages/workflow/package.json](packages/workflow/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/backend-module/backend-module-guide.md](scripts/backend-module/backend-module-guide.md)

</details>



This document provides a high-level introduction to n8n's architecture, monorepo structure, and core packages. It explains how the codebase is organized into distinct packages with clear dependency boundaries and how the system operates in different runtime modes.

For detailed information about specific subsystems, see:  
- Monorepo organization: [Monorepo Structure and Core Packages](#1.1)  
- Execution modes and scaling: [Runtime Architecture and Process Models](#1.2)  
- Build pipeline and dependencies: [Package Dependencies and Build System](#1.3)  

---

## What is n8n

n8n is a **workflow automation platform** that enables users to create, execute, and monitor workflows composed of interconnected nodes. Each node typically represents an integration with an external service or a data transformation operation. The key components of the platform include:

- **Workflow Canvas**: A Vue 3-based visual editor where users design workflows by connecting nodes, enabling intuitive flow construction [packages/frontend/editor-ui/package.json:2-6]().
- **Execution Engine**: A Node.js backend service that runs workflows either locally or distributed across worker processes [packages/core/package.json:2-6]().
- **Node Ecosystem**: Over 500 built-in node integrations covering diverse APIs and protocols, plus support for custom community nodes [packages/nodes-base/package.json:2-4]().
- **AI Features**: Includes LangChain-based AI nodes, Chat Hub for conversational workflows, and the Instance AI autonomous agent system [packages/@n8n/nodes-langchain/package.json:2-4](), [packages/@n8n/instance-ai/package.json:2-3]().

The entire system is implemented in TypeScript and managed as a **monorepo** using pnpm workspaces and Turbo build orchestration, carefully separating frontend, backend, and shared packages to maintain modularity and clear concerns [package.json:2-3]().

Sources: [packages/cli/package.json:2-4](), [package.json:2-3](), [packages/frontend/editor-ui/package.json:2-6](), [packages/core/package.json:2-6](), [packages/nodes-base/package.json:2-4](), [packages/@n8n/nodes-langchain/package.json:2-4](), [packages/@n8n/instance-ai/package.json:2-3]()

---

## Monorepo Structure

The n8n project is structured as a pnpm workspace comprising multiple packages categorized by their roles and responsibilities. The monorepo uses **Turbo** to orchestrate incremental builds and manage the dependency graph efficiently [pnpm-workspace.yaml:46-55]().

### Package Organization Diagram

```mermaid
graph TD
    subgraph "Root"
        Root["package.json<br/>Monorepo root"]
        Workspace["pnpm-workspace.yaml<br/>Workspace config"]
    end
    
    subgraph "Foundation Packages"
        Workflow["packages/workflow/<br/>n8n-workflow"]
        Config["packages/@n8n/config"]
        DI["packages/@n8n/di"]
        Errors["packages/@n8n/errors"]
    end
    
    subgraph "Backend Packages"
        Core["packages/core/<br/>n8n-core"]
        CLI["packages/cli/<br/>n8n"]
        DB["packages/@n8n/db"]
        BackendCommon["packages/@n8n/backend-common"]
        Permissions["packages/@n8n/permissions"]
        ApiTypes["packages/@n8n/api-types"]
    end
    
    subgraph "Node & AI Packages"
        NodesBase["packages/nodes-base/<br/>n8n-nodes-base"]
        NodesLangchain["packages/@n8n/nodes-langchain"]
        InstanceAI["packages/@n8n/instance-ai"]
        NodeDev["packages/@n8n/node-cli"]
        AiNodeSDK["@n8n/ai-node-sdk"]
        ExtensionSDK["@n8n/extension-sdk"]
        McpApps["@n8n/mcp-apps"]
        ChatHub["@n8n/chat-hub"]
        Tournament["@n8n/tournament"]
        JsonSchemaToZod["@n8n/json-schema-to-zod"]
        BackendNetwork["@n8n/backend-network"]
        McpBrowserExt["@n8n/mcp-browser-extension"]
    end
    
    subgraph "Frontend Packages"
        EditorUI["packages/frontend/editor-ui/<br/>n8n-editor-ui"]
        DesignSystem["packages/frontend/@n8n/design-system"]
        Chat["@n8n/chat"]
        I18n["@n8n/i18n"]
        RestApiClient["@n8n/rest-api-client"]
    end
    
    subgraph "Supporting"
        TaskRunner["packages/@n8n/task-runner"]
        BackendModuleScripts["scripts/backend-module/ tooling"]
    end
    
    Root --> Workspace
    Workspace --> Workflow
    Workspace --> Config
    Workspace --> Core
    Workspace --> CLI
    Workspace --> NodesBase
    Workspace --> EditorUI
    Workspace --> TaskRunner
    Workspace --> BackendModuleScripts
```

Sources: [pnpm-workspace.yaml:44-52](), [package.json:1-113](), [packages/cli/package.json:2-68](), [packages/workflow/package.json:1-102]()

### Key Package Roles

| Package Name              | Path                             | Purpose                                                      | Entry Point Reference                                 |
|---------------------------|---------------------------------|--------------------------------------------------------------|------------------------------------------------------|
| `n8n-workflow`            | `packages/workflow/`             | Core workflow abstractions, types, and expression engine     | [packages/workflow/package.json:5-13]()              |
| `n8n-core`                | `packages/core/`                 | Workflow execution engine, node loading, and credentials      | [packages/core/package.json:5-6]()                    |
| `n8n` (CLI)               | `packages/cli/`                  | Main application server with REST API, database, webhooks    | [packages/cli/package.json:5-6]()                     |
| `n8n-nodes-base`          | `packages/nodes-base/`           | 500+ built-in node integrations                               | [packages/nodes-base/package.json:5-5]()              |
| `@n8n/nodes-langchain`    | `packages/@n8n/nodes-langchain/` | AI and LLM nodes using LangChain                              | [packages/@n8n/nodes-langchain/package.json:5-22]()  |
| `n8n-editor-ui`           | `packages/frontend/editor-ui/`   | Vue 3 workflow canvas and UI frontend app                     | [packages/frontend/editor-ui/package.json:2-6]()     |
| `@n8n/config`             | `packages/@n8n/config/`           | Configuration schema and validation                           | [packages/core/package.json:66-66]()                  |
| `@n8n/di`                 | `packages/@n8n/di/`               | Dependency injection framework                                | [packages/core/package.json:69-69]()                  |
| `@n8n/instance-ai`        | `packages/@n8n/instance-ai/`      | Deep agent orchestrator and autonomous agent system          | [packages/@n8n/instance-ai/package.json:2-122]()      |
| `@n8n/task-runner`        | `packages/@n8n/task-runner/`      | Sandboxed JavaScript and Python code execution                | [pnpm-lock.yaml:79-79]()                               |
| `@n8n/backend-common`     | `packages/@n8n/backend-common/`   | Shared backend utilities, logging, and helper functions       | [packages/core/package.json:62-62]()                  |
| `@n8n/db`                 | `packages/@n8n/db/`               | Database schema, entities, and repository layer               | [packages/core/package.json:62-62]()                  |
| `@n8n/permissions`        | `packages/@n8n/permissions/`      | Authorization logic and role-based access control             | [packages/cli/package.json:150-150]()                 |
| `@n8n/api-types`          | `packages/@n8n/api-types/`        | API data transfer objects (DTOs) and shared types             | [packages/cli/package.json:62-62]()                   |

Sources: [pnpm-workspace.yaml:44-52](), [packages/cli/package.json:1-150](), [packages/workflow/package.json:1-102]()

---

## Architectural Layers

n8n employs a **layered architecture** design to separate concerns across the system. This conceptual layering aligns business concepts and user-facing components with the underlying code entities and packages:

### System Architecture Diagram: Mapping Natural Language to Code Entities

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
        CLIClient["n8n CLI Client (bin/n8n)"]
    end
    
    subgraph "Presentation Layer"
        EditorUI["n8n-editor-ui (Vue 3 + Vite)"]
        PiniaStores["Pinia Stores<br/>packages/frontend/editor-ui/src/app/stores"]
        DesignSys["@n8n/design-system"]
    end
    
    subgraph "API Layer"
        RESTControllers["REST Controllers<br/>packages/cli/src/controllers/"]
        WebhookServer["WebhookServer<br/>packages/cli/src/webhooks/"]
        PushService["PushService (WebSocket server)"]
    end
    
    subgraph "Business Logic Layer"
        WorkflowService["WorkflowService (Business Logic)"]
        ExecutionService["ExecutionService (Execution management)"]
        CredentialService["CredentialsHelper"]
        LicenseSvc["License Service"]
    end
    
    subgraph "Execution Layer"
        WorkflowRunner["WorkflowRunner.ts<br/>packages/cli/src/workflow-runner.ts"]
        ActiveWFMgr["ActiveExecutions.ts"]
        TaskRunnerJS["@n8n/task-runner (JavaScript sandbox)"]
        ScalingSvc["ScalingService.ts (Bull + Redis)"]
    end
    
    subgraph "Data Access Layer"
        Repositories["Repositories and Entities<br/>@n8n/db"]
        TypeORM["@n8n/typeorm"]
        Database["SQL DB (SQLite/Postgres/MySQL)"]
    end
    
    subgraph "Node Ecosystem"
        NodeTypes["INodeType Implementations<br/>packages/nodes-base"]
        LangchainNodes["@n8n/nodes-langchain"]
    end
    
    CLIClient --> RESTControllers
    Browser --> EditorUI
    EditorUI --> PiniaStores
    EditorUI --> DesignSys
    PiniaStores --> RESTControllers
    
    RESTControllers --> WorkflowService
    RESTControllers --> ExecutionService
    WebhookServer --> WorkflowRunner
    
    WorkflowService --> Repositories
    ExecutionService --> Repositories
    
    WorkflowRunner --> TaskRunnerJS
    WorkflowRunner --> ScalingSvc
    WorkflowRunner --> NodeTypes
    WorkflowRunner --> LangchainNodes
    
    Repositories --> TypeORM
    TypeORM --> Database
    
    ActiveWFMgr --> WorkflowRunner
```

This diagram illustrates how user-facing systems and business logic map to concrete classes, packages, and modules in the codebase, bridging the gap between conceptual understanding and implementation.

Sources: [packages/cli/src/workflow-runner.ts:78-98](), [packages/cli/src/webhooks/webhook-helpers.ts:88-88](), [packages/frontend/editor-ui/package.json:26-131]()

---

## Package Dependency Graph

This diagram highlights major package dependencies, emphasizing the layered flow from foundational packages through backend core to applications:

```mermaid
graph TD
    subgraph "Foundation"
        Workflow["n8n-workflow<br/>Workflow abstractions"]
        Config["@n8n/config<br/>Configuration schema"]
        DI["@n8n/di<br/>Dependency injection"]
    end
    
    subgraph "Backend Core"
        Core["n8n-core<br/>Node loading, execution engine"]
        BackendCommon["@n8n/backend-common<br/>Utilities, logging"]
        DB["@n8n/db<br/>Entities & repos"]
    end

    subgraph "Applications"
        CLI["n8n CLI<br/>Main server"]
        NodesBase["n8n-nodes-base<br/>500+ node integrations"]
        EditorUI["n8n-editor-ui<br/>Frontend app"]
    end

    Workflow --> Core
    Config --> Core
    DI --> Core
    
    Workflow --> CLI
    Core --> CLI
    DB --> CLI
    BackendCommon --> CLI
    
    Core --> NodesBase
    Workflow --> NodesBase
    
    Workflow --> EditorUI
    Workflow --> DB
    Config --> DB
```

**Principles:**

- Foundation packages (`n8n-workflow`, `@n8n/config`, `@n8n/di`) form the base with minimal dependencies.
- The `n8n-core` package builds on the foundation to provide node loading and execution capabilities.
- The main application server (`n8n` CLI) depends on core, database, and backend utilities.
- The frontend depends on workflow abstractions for types and interaction models.

Sources: [packages/core/package.json:60-95](), [packages/cli/package.json:127-291](), [packages/workflow/package.json:71-98]()

---

## Runtime Modes and Process Architecture

n8n executes in multiple runtime modes controlled by the CLI entrypoint but using different runtime classes and servers:

### Process Modes Overview

```mermaid
graph TB
    subgraph "CLI Entrypoint"
        Bin["packages/cli/bin/n8n"]
        BaseCmd["BaseCommand.ts"]
    end
    
    subgraph "Main Process Mode"
        MainSvr["Server.ts (Start command)"]
        WebhookSvr["WebhookServer"]
        RestAPI["REST Controllers"]
    end
    
    subgraph "Worker Mode"
        WorkerSvr["Worker command"]
        JobProc["Bull queue job processor"]
        WorkerRunner["WorkflowRunner"]
    end
    
    subgraph "Webhook Mode"
        WebhookOnlySvr["Webhook command"]
        ProdWH["Production webhook handling"]
    end
    
    Bin --> BaseCmd
    BaseCmd -->|"n8n start"| MainSvr
    BaseCmd -->|"n8n worker"| WorkerSvr
    BaseCmd -->|"n8n webhook"| WebhookOnlySvr
    
    MainSvr --> WebhookSvr
    MainSvr --> RestAPI
    
    WorkerSvr --> JobProc
    WorkerSvr --> WorkerRunner
    
    WebhookOnlySvr --> ProdWH
```

**Modes:**

| Mode    | Command        | Purpose                                          | Key Classes/Files                                                |
|---------|----------------|-------------------------------------------------|-----------------------------------------------------------------|
| Main    | `n8n start`    | Full server with UI, REST API, webhook management| `Server.ts`, `ActiveExecutions.ts` (manages scheduled workflows)|
| Worker  | `n8n worker`   | Queue job processing, distributed workflow execution | `WorkerServer`, `ScalingService.ts` (Bull + Redis integration) |
| Webhook | `n8n webhook`  | Dedicated webhook receiver with minimal API      | `WebhookServer`                                                 |

**Execution Models:**

- In **regular mode**, workflows run synchronously inside the main process using `WorkflowRunner`.
- In **queue mode** (enabled by configuration), workflow jobs are enqueued on Redis via Bull and processed asynchronously by distributed worker processes.

Sources: [packages/cli/package.json:40-50](), [package.json:59-78](), [packages/cli/src/workflow-runner.ts:120-140]()

---

## Build System

n8n uses modern TypeScript infrastructure and tools to compile and build the monorepo:

- **Turbo**: orchestrates incremental compilation and caching of builds, leveraging the dependency graph [package.json:13-14]().
- **pnpm**: manages workspace-aware package installation and linking [package.json:7-9]().
- **TypeScript**: the main language, compiled with `tsc` and project references for efficient builds [packages/cli/package.json:9-10]().
- **tsc-alias**: rewrites TypeScript path aliases to relative paths in the emitted JavaScript during build [packages/cli/package.json:10-10]().
- **Vite**: primarily used for bundling and serving frontend packages such as `n8n-editor-ui` with optimized ESM output [packages/frontend/editor-ui/package.json:9-9]().

The root `package.json` defines multiple scripts such as `build`, `build:docker`, and `test` to coordinate these steps for development, CI, and production builds [package.json:13-22]().

Sources: [package.json:13-23](), [packages/cli/package.json:10-17](), [packages/workflow/package.json:30-32](), [packages/frontend/editor-ui/package.json:8-11]()

---

## Summary

This overview presents n8n as a scalable workflow automation platform designed with a layered architecture and developed within a TypeScript monorepo. The architecture cleanly separates concerns into foundation, backend, node integrations, frontend UI, and supporting systems. Multiple runtime modes enable flexible deployment with local or distributed execution.

For further details, please explore the following child pages:

- **[Monorepo Structure and Core Packages](#1.1)**: In-depth documentation of package organization, dependency hierarchy, and package responsibilities.
- **[Runtime Architecture and Process Models](#1.2)**: Detailed explanation of runtime execution modes, server initialization, process lifecycle, and communication protocols.
- **[Package Dependencies and Build System](#1.3)**: Technical overview of build orchestration, TypeScript compilation, dependency flows, and scripting utilities.

These resources are designed to impart knowledge essential for new contributors and maintainers to understand and extend the n8n codebase.

---

