<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/agentflow/package.json](packages/agentflow/package.json)
- [packages/components/package.json](packages/components/package.json)
- [packages/components/src/utils.ts](packages/components/src/utils.ts)
- [packages/observe/package.json](packages/observe/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/index.ts](packages/server/src/index.ts)
- [packages/server/src/utils/index.ts](packages/server/src/utils/index.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This document provides a high-level overview of Flowise's system architecture, describing the major architectural components, their interactions, and execution models. It covers monorepo structure, core application flow, execution modes (standard and queue-based), data persistence, and high-level component organization.

As a parent page, this section introduces key architectural pillars and links to detailed child pages:
- **Server Runtime & Initialization** — Explain the Express.js server startup process, `App` class lifecycle, middleware configuration, `NodesPool` initialization, `CachePool`, `AbortControllerPool`, `RateLimiterManager`, and `DataSource` setup. For details, see [Server Runtime & Initialization](#2.1).
- **Component Plugin System** — Detail how `NodesPool` dynamically discovers and loads components from `packages/components`, including filtering by `DISABLED_NODES`, community node settings, icon resolution, and credential mapping. For details, see [Component Plugin System](#2.2).
- **Package Dependencies & Infrastructure** — Document the extensive dependency tree including LangChain ecosystem, AI provider SDKs, vector stores, observability tools, and pnpm override strategy for version consistency. For details, see [Package Dependencies & Infrastructure](#2.3).
- **UI Architecture** — Explain the React-based UI structure, ReactFlow canvas, node rendering components, state management via Redux, and the relationship between the legacy UI package and the new agentflow package. For details, see [UI Architecture](#2.4).
- **Security & Access Control** — Cover authentication methods (JWT, API keys, OAuth/SSO), authorization, multi-tenancy via `workspaceId`, XSS sanitization, domain validation, file validation, and path traversal safety. For details, see [Security & Access Control](#2.5).

---

## Monorepo Organization

Flowise is organized as a monorepo using **PNPM workspaces** and **Turbo** for build orchestration [package.json:6-12](). The codebase contains several primary packages with distinct responsibilities:

```mermaid
graph TB
    Root["Root<br/>(Monorepo Root)"]
    
    subgraph "packages/"
        Server["packages/server<br/>Node.js + Express<br/>API & Execution Engine"]
        UI["packages/ui<br/>React + Vite<br/>Visual Canvas"]
        Components["packages/components<br/>LangChain Integration<br/>Node Implementations"]
        Agentflow["packages/agentflow<br/>New UI Package<br/>Domain-Driven React"]
        APIDocs["packages/api-documentation<br/>Swagger UI"]
        Observe["packages/observe<br/>Observability SDK"]
    end
    
    Root -->|"manages workspace"| Server
    Root -->|"manages workspace"| UI
    Root -->|"manages workspace"| Components
    Root -->|"manages workspace"| APIDocs
    Root -->|"manages workspace"| Agentflow
    Root -->|"manages workspace"| Observe
    
    UI -->|"HTTP API calls"| Server
    Server -->|"imports & loads"| Components
    Components -->|"extends"| Server
```
Sources: [package.json:1-15](), [packages/server/src/index.ts:63-158](), [packages/components/package.json:1-33](), [packages/ui/package.json:1-80]()

**Package Responsibilities:**

| Package | Technology Stack | Primary Role | Entry Point |
|---------|-----------------|--------------|-------------|
| `packages/server` | Express, TypeORM, BullMQ | REST API, workflow execution, database management | [packages/server/src/index.ts:63-158]() |
| `packages/ui` | React, Vite, ReactFlow, MUI | Legacy visual flow builder, chat interface | [packages/ui/package.json:1-131]() |
| `packages/components` | LangChain, AI SDKs | Node implementations (chains, agents, models, tools) | [packages/components/package.json:1-189]() |
| `packages/agentflow` | React, Domain-Driven | New modular UI for stateful agentic graphs | [packages/agentflow/package.json:1-10]() |
| `packages/api-documentation` | Swagger UI Express | Auto-generated API docs | [package.json:11-11]() |
| `packages/observe` | React, Domain-Driven | Runtime observability SDK for execution tracking | [packages/observe/package.json:1-15]() |

---

## Core Application Flow

The system processes requests through a multi-stage pipeline from HTTP ingress to AI provider invocation:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Express as "App"
    participant Auth as "verifyToken"
    participant Router as "flowiseApiV1Router"
    participant Executor as "executeFlow"
    participant NodesPool as "NodesPool"
    participant Component as "INode"
    participant LLM as "BaseChatModel"
    participant DB as "DataSource"
    
    Client->>Express: "POST /api/v1/prediction/{id}"
    Express->>Auth: "verifyToken() or validateAPIKey()"
    Auth->>Router: "attach LoggedInUser"
    Router->>DB: "Load ChatFlow Entity"
    DB-->>Router: "flowData JSON"
    Router->>Executor: "executeFlow()"
    
    Executor->>NodesPool: "componentNodes[nodeName]"
    NodesPool-->>Executor: "Node Class Definition"
    Executor->>Component: "new nodeModule.nodeClass()"
    Executor->>Component: "node.init(nodeData, question)"
    Component->>LLM: "API call"
    LLM-->>Component: "Response stream"
    Component-->>Executor: "Execution Result"
    
    Executor->>DB: "Save ChatMessage"
    Executor-->>Router: "Response Data"
    Router-->>Client: "JSON + SSE stream"
```
Sources: [packages/server/src/index.ts:63-158](), [packages/server/src/utils/index.ts:95-106](), [packages/components/package.json:34-188]()

---

## Execution Modes

Flowise supports two deployment architectures controlled by the `MODE` environment variable [packages/server/src/index.ts:19-19]():

### Standard Mode (`MODE=main` or default)

Single-process execution where the Express server handles both HTTP requests and workflow execution:

```mermaid
graph LR
    Client["Client Requests"]
    
    subgraph "Single Process"
        Express["App"]
        Executor["Execution Engine"]
        DB[("AppDataSource")]
        Storage[("StorageProviderFactory")]
    end
    
    Client -->|"HTTP"| Express
    Express --> Executor
    Executor --> DB
    Executor --> Storage
```
Sources: [packages/server/src/index.ts:137-157](), [packages/server/.env.example:1-1]()

### Queue Mode (`MODE=queue`)

Distributed architecture with main server and separate worker processes communicating via Redis:

```mermaid
graph TB
    Client["Client Requests"]
    
    subgraph "Main Process"
        MainServer["Express Server"]
        QueueManager["QueueManager"]
    end
    
    subgraph "Redis Infrastructure"
        Redis[("Redis Queues")]
        PubSub[("RedisEventSubscriber")]
    end
    
    subgraph "Worker Process"
        Worker["Worker Instance"]
        Executor["Execution Engine"]
    end
    
    subgraph "Shared Resources"
        DB[("Shared AppDataSource")]
        Storage[("Shared Blob Storage")]
    end
    
    Client -->|"HTTP"| MainServer
    MainServer --> QueueManager
    QueueManager -->|"enqueue job"| Redis
    Redis -->|"dequeue"| Worker
    
    Worker --> Executor
    Executor -->|"publish event"| PubSub
    PubSub -->|"subscribe"| MainServer
    
    Executor --> DB
    Executor --> Storage
    
    MainServer -.->|"SSE stream"| Client
```
Sources: [packages/server/src/index.ts:137-157](), [packages/server/package.json:29-30](), [packages/server/.env.example:121-121]()

---

## Data Persistence & Storage Layer

Flowise uses a multi-tier persistence architecture backed by TypeORM and pluggable blob storage:

- **Database Tier**: Managed via `AppDataSource` [packages/server/src/index.ts:70-70](), storing entities such as `ChatFlow`, `ChatMessage`, `Credential`, `Tool`, `Variable`, and `DocumentStore` [packages/server/src/utils/index.ts:95-106]().
- **Storage Tier**: Abstracted via `StorageProviderFactory` [packages/components/src/utils.ts:41-41](), supporting local files, AWS S3, Google Cloud Storage, and Azure Blob Storage [packages/server/.env.example:52-69]().
- **Encryption**: Credentials are encrypted at rest using `crypto-js` AES-256 [packages/components/src/utils.ts:11-11](), with optional integration with AWS Secrets Manager [packages/components/src/utils.ts:31-50]().

Sources: [packages/server/src/utils/index.ts:95-106](), [packages/components/src/utils.ts:11-50](), [packages/server/src/index.ts:106-112]()

---

## Component Plugin System

The heart of Flowise is the dynamic loading of nodes from `packages/components` managed by `NodesPool` [packages/server/src/index.ts:98-100]().

```mermaid
graph TB
    NodesPool["NodesPool"]
    CompDir["packages/components/nodes"]
    
    NodesPool -->|"scans"| CompDir
    NodesPool -->|"filters"| DISABLED_NODES["DISABLED_NODES"]
    NodesPool -->|"instantiates"| NodeInstance["INode Implementation"]
    
    subgraph "INode Interface"
        Init["init"]
        Run["run"]
        Inputs["inputs"]
        Outputs["outputs"]
    end
    
    NodeInstance --- Init
    NodeInstance --- Run
```
Sources: [packages/server/src/index.ts:98-100](), [packages/components/src/utils.ts:127-145](), [packages/components/package.json:62-86]()

---

